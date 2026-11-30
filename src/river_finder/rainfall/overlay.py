"""Rain maps (rf-3kq): the hourly rain field itself, summed over each window, as small PNG overlays for the site.

The river layer of the site shows upstream rain per reach (:mod:`.live`). The rain map shows the field those totals
come from: the ECMWF IFS grid (``[grids.ecmwf]``, 0.1°), past and next 1/3/6/12/24 h, like a radar map, but model
rain. Two pieces:

Grid store (``rain ecmwf``)
---------------------------
The buffers (:mod:`.buffer`) keep mm per catchment, not the grid. :class:`GridStore` keeps the hourly grids beside a
buffer: one (ny, nx) float32 field per slot (``h % 24``, as the buffer), with the slot's valid hour, product, run and
lead. :func:`.pipeline.ingest` writes a field only where the buffer took it (status new, replaced or updated), and
:meth:`GridStore.align` clears every slot that no longer matches the buffer's (hours the buffer dropped or replaced),
so the store always holds the same hours from the same runs as the buffer. Files: ``<rain>/grid_obs_<family>.npz``
and ``grid_fc_<family>.npz`` (``RainConfig.grids_path``; ~0.3-1 MB each; never published).

Overlay images (``rain publish``)
---------------------------------
For every window and kind of ``totals.npz``, the hours that window summed (its ``slots``: hour, product, run, lead)
are summed again on the grid, from the store fields with the same hour, product, run and lead; an hour the store does
not hold that way counts as missing (``missing_hours``) and adds nothing, as in the totals. Cell values are the raw
(unscaled) ECMWF sums, rounded to 0.01 mm, then put into the classes of :data:`BREAKS_MM`:

- pixel value (= palette index) 0: under 0.2 mm, or no value in any hour of the window: transparent;
- ``k`` = 1..8: ``BREAKS_MM[k - 1] <= mm < BREAKS_MM[k]`` (8: 100 mm and more).

One PNG per kind and window, ``rainmap_<obs|fc>_<x>h.png``: 8-bit palette (colour type 3), not interlaced, one pixel
per grid cell, rows north to south (uniform in latitude, not in Web Mercator: a web map must place each row by its
latitude), the palette :data:`PALETTE` (the light-theme ramp of the river layer) with index 0 fully transparent
(``tRNS``). The sea is not masked. About 1-4 kB each, 10 files.

``index.json`` ``overlay`` (``rain publish``; :func:`overlay_block`)::

    {"format": "river-finder rain overlay v1", "family": "ecmwf", "crs": "EPSG:4326",
     "grid": {"name", "lon0", "lat0", "dlon", "dlat", "nx", "ny"},        # lon0/lat0: centre of cell [0, 0]
     "bounds": [165.75, -47.85, 179.05, -33.75],                       # outer cell edges: west, south, east, north
     "corners": [[165.75, -33.75], [179.05, -33.75], [179.05, -47.85], [165.75, -47.85]],   # TL TR BR BL (lon, lat)
     "width": 133, "height": 141, "rows": "north to south, one 0.1° row each (uniform in latitude)",
     "breaks_mm": [0.2, 0.5, 2, 5, 10, 25, 50, 100], "palette": ["#c9efd9", ...],   # colours of classes 1..8
     "classes": "...", "values": "raw", "scaled": false, "rounding_mm": 0.01, "note": "...",
     "images": {"obs": {"24": {"file": "rainmap_obs_24h.png", "start", "end", "hours", "hours_with_data",
                               "missing_hours": [...], "runs": [...], "leads": [lo, hi], "products": {...},
                               "max_mm", "wet_cells", "cells", "bytes", "sha256"}, ...},
                "fc": {...}}}

Times as in the rest of ``index.json``: UTC hours named by their end; a window is ``(start, end]``. ``obs`` window
``x`` ends at ``observed.window_end``; ``fc`` window ``x`` starts at ``forecast.start``. ``runs`` are the ECMWF runs
whose hours the window holds (the past window: the first hours of recent runs, the model's short-range forecast
standing in for observed rain; the next window: one run).
"""

from __future__ import annotations

import hashlib
import json
import os
import struct
import zlib
from pathlib import Path

import numpy as np

from .buffer import SLOTS, HourlyBuffer, PutResult
from .grid import GridSpec, hour_time
from .sources import BY_CODE, HourlyField, product

GRIDS_FORMAT = "river-finder rain grids v1"
OVERLAY_FORMAT = "river-finder rain overlay v1"
# Lower class bounds, mm. Under the first: transparent. The river layer (pages/map/57-rain.js) uses the same steps
# from 0.5 mm up (its first step, a trace, starts at 0.1 mm on a catchment mean).
BREAKS_MM = (0.2, 0.5, 2.0, 5.0, 10.0, 25.0, 50.0, 100.0)
# Colours of classes 1..8: the light-theme ramp of the river layer (RAMP.light in 57-rain.js). The site repaints the
# classes with the ramp of its theme; the palette makes each file readable on its own.
PALETTE = ("#c9efd9", "#8ddabf", "#4ec3bd", "#00a4bd", "#067fbb", "#1a5ea7", "#1f4184", "#16255c")
ROUND_MM = 0.01
FILE = "rainmap_{p}_{x}h.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
CLASSES_DOC = ("pixel value (palette index) 0: under breaks_mm[0], or no value in any hour of the window "
               "(transparent); k = 1..8: breaks_mm[k-1] <= mm < breaks_mm[k] (8: 100 mm and more)")
NOTE = ("ECMWF IFS model rain on its 0.1 degree grid (about 8 x 11 km cells), not radar and not rain gauges. The past "
        "hours are the first hours of recent IFS runs (the model's short-range forecast), standing in for observed "
        "rain; the next hours are one run's forecast. Raw model values: no gauge scaling.")


def _hour(h: int) -> str:
    return hour_time(int(h)).strftime("%Y-%m-%d %H:00Z")


# --- the grid store -------------------------------------------------------------------------------
class GridStore:
    """The hourly grids behind one :class:`.buffer.HourlyBuffer` (see the module doc)."""

    def __init__(self, grid: GridSpec, kind: str, slots: int = SLOTS):
        if kind not in ("observed", "forecast"):
            raise ValueError(f"grid store kind must be observed or forecast, not {kind!r}")
        self.grid, self.kind, self.slots = grid, kind, int(slots)
        self.hour = np.full(self.slots, -1, dtype=np.int64)
        self.product = np.zeros(self.slots, dtype=np.uint8)
        self.run_hour = np.full(self.slots, -1, dtype=np.int64)
        self.lead = np.full(self.slots, -1, dtype=np.int16)
        self.mm = np.full((self.slots, *grid.shape), np.nan, dtype=np.float32)

    def _clear(self, s: int) -> None:
        self.hour[s], self.product[s], self.run_hour[s], self.lead[s] = -1, 0, -1, -1
        self.mm[s] = np.nan

    def put(self, f: HourlyField, result: PutResult) -> bool:
        """Keep ``f`` where its buffer took it (``result`` of the buffer's ``put``); returns whether it was kept."""
        if result.status not in ("new", "replaced", "updated"):
            return False
        if not f.grid.same_cells(self.grid):
            raise ValueError(f"field grid {f.grid.name} != grid store {self.grid.name}")
        h = int(result.hour)
        s = h % self.slots
        self.hour[s], self.product[s] = h, product(f.product).code
        self.run_hour[s] = -1 if f.run is None else int(f.run_hour)
        self.lead[s] = -1 if f.lead_hours is None else int(f.lead_hours)
        self.mm[s] = f.mm
        return True

    def align(self, buf: HourlyBuffer) -> int:
        """Clear the slots whose hour, product, run or lead differ from ``buf``'s; returns how many were cleared."""
        if buf.slots != self.slots or buf.kind != self.kind:
            raise ValueError(f"grid store ({self.kind}, {self.slots} slots) and buffer ({buf.kind}, {buf.slots}) "
                             f"do not pair")
        n = 0
        for s in range(self.slots):
            if self.hour[s] < 0:
                continue
            if (int(self.hour[s]), int(self.product[s]), int(self.run_hour[s]), int(self.lead[s])) != (
                    int(buf.hour[s]), int(buf.product[s]), int(buf.run_hour[s]), int(buf.lead[s])):
                self._clear(s)
                n += 1
        return n

    def field(self, hour: int, code: int, run_hour: int, lead: int) -> np.ndarray | None:
        """The grid of ``hour`` if the store holds it from that product, run and lead, else None."""
        s = int(hour) % self.slots
        if (int(self.hour[s]), int(self.product[s]), int(self.run_hour[s]), int(self.lead[s])) != (
                int(hour), int(code), int(run_hour), int(lead)):
            return None
        return self.mm[s]

    def hours_held(self) -> list[int]:
        return sorted(int(h) for h in self.hour if h >= 0)

    def save(self, path: Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        meta = {"format": GRIDS_FORMAT, "kind": self.kind, "slots": self.slots, "grid": self.grid.to_dict()}
        tmp = path.with_name(path.name + ".tmp")
        with open(tmp, "wb") as fh:
            np.savez_compressed(fh, meta=np.array(json.dumps(meta)), hour=self.hour, product=self.product,
                                run_hour=self.run_hour, lead=self.lead, mm=self.mm)
        os.replace(tmp, path)
        return path

    @classmethod
    def load(cls, path: Path) -> GridStore:
        with np.load(path, allow_pickle=False) as z:
            meta = json.loads(str(z["meta"]))
            if meta.get("format") != GRIDS_FORMAT:
                raise ValueError(f"{path}: not a {GRIDS_FORMAT} file")
            g = cls(GridSpec.from_dict(meta["grid"]), meta["kind"], meta["slots"])
            for k in ("hour", "product", "run_hour", "lead", "mm"):
                setattr(g, k, z[k].astype(getattr(g, k).dtype))
        return g


def open_store(path: Path, grid: GridSpec, kind: str, log=print) -> GridStore:
    """The saved store at ``path`` when it is for ``grid`` and ``kind``, else a new empty one."""
    path = Path(path)
    if path.exists():
        try:
            g = GridStore.load(path)
        except (ValueError, KeyError, OSError) as e:
            log(f"{path.name}: unreadable ({e}); starting a new grid store")
        else:
            if g.grid.same_cells(grid) and g.kind == kind:
                return g
            log(f"{path.name}: for another grid or kind; starting a new grid store")
    return GridStore(grid, kind)


# --- window sums ----------------------------------------------------------------------------------
def window_hours(kind: str, slots_hour: np.ndarray, x: int) -> np.ndarray:
    """Positions in the (oldest-first) totals slot arrays of the hours of window ``x`` (as the totals sum them)."""
    m = slots_hour.size
    return np.arange(m - x, m) if kind == "observed" else np.arange(min(x, m))


def window_sum(store: GridStore, slots: dict, kind: str, x: int) -> tuple[np.ndarray, dict]:
    """Rain over window ``x`` on the grid, from the hours of the totals ``slots`` (``KindTotals.slots``):
    (mm (ny, nx) float32, NaN where no hour had a value; info: start, end, hours, missing hours, runs, leads,
    products)."""
    pos = window_hours(kind, slots["hour"], x)
    acc = np.zeros(store.grid.shape, dtype=np.float64)
    has = np.zeros(store.grid.shape, dtype=bool)
    missing, runs, leads, prods = [], set(), [], {}
    for j in pos:
        h, code = int(slots["hour"][j]), int(slots["product"][j])
        f = store.field(h, code, int(slots["run_hour"][j]), int(slots["lead"][j])) if code else None
        if f is None:
            missing.append(h)
            continue
        ok = np.isfinite(f)
        acc += np.where(ok, f, 0.0)
        has |= ok
        if slots["run_hour"][j] >= 0:
            runs.add(int(slots["run_hour"][j]))
        if slots["lead"][j] >= 0:
            leads.append(int(slots["lead"][j]))
        tag = BY_CODE[code].tag
        prods[tag] = prods.get(tag, 0) + 1
    hs = [int(slots["hour"][j]) for j in pos]
    mm = np.where(has, acc, np.nan).astype(np.float32)
    info = {"start": _hour(hs[0] - 1) if hs else None, "end": _hour(hs[-1]) if hs else None, "hours": len(hs),
            "hours_with_data": len(hs) - len(missing), "missing_hours": [_hour(h) for h in missing],
            "runs": [_hour(r) for r in sorted(runs)], "leads": [min(leads), max(leads)] if leads else None,
            "products": prods}
    return mm, info


def classify(mm: np.ndarray, breaks=BREAKS_MM) -> np.ndarray:
    """mm -> uint8 class (see the module doc): 0 under ``breaks[0]`` or NaN; values rounded to 0.01 mm first."""
    v = np.asarray(mm, dtype=np.float64)
    ok = np.isfinite(v)
    r = np.round(np.where(ok, v, 0.0) / ROUND_MM) * ROUND_MM
    k = np.searchsorted(np.asarray(breaks, dtype=np.float64) - ROUND_MM / 2, r, side="right")
    return np.where(ok, k, 0).astype(np.uint8)


def north_up(a: np.ndarray, grid: GridSpec) -> np.ndarray:
    """Grid rows as image rows, north first (the grids' rows already run north to south when ``dlat < 0``)."""
    return a if grid.dlat < 0 else a[::-1]


# --- PNG ------------------------------------------------------------------------------------------
def _hex(c: str) -> tuple[int, int, int]:
    c = c.lstrip("#")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def _chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def png_palette(classes: np.ndarray, palette=PALETTE) -> bytes:
    """An 8-bit palette PNG of ``classes`` (rows top to bottom): index 0 transparent, 1.. the ``palette`` colours."""
    q = np.ascontiguousarray(classes, dtype=np.uint8)
    if q.ndim != 2:
        raise ValueError("classes must be a 2-d array")
    if q.size and int(q.max()) > len(palette):
        raise ValueError(f"class {int(q.max())} has no palette colour ({len(palette)} colours)")
    h, w = q.shape
    raw = np.zeros((h, w + 1), dtype=np.uint8)   # filter type 0 (none) before each row
    raw[:, 1:] = q
    plte = bytes([255, 255, 255]) + b"".join(bytes(_hex(c)) for c in palette)
    return (PNG_SIGNATURE + _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 3, 0, 0, 0)) + _chunk(b"PLTE", plte)
            + _chunk(b"tRNS", b"\x00") + _chunk(b"IDAT", zlib.compress(raw.tobytes(), 9)) + _chunk(b"IEND", b""))


def read_png_palette(blob: bytes) -> tuple[np.ndarray, list[tuple[int, int, int]], bytes]:
    """Reference reader of :func:`png_palette` files: (palette indices (h, w), palette, tRNS alphas)."""
    if blob[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file")
    p, idat, plte, trns, ihdr = 8, b"", b"", b"", None
    while p < len(blob):
        n = struct.unpack(">I", blob[p:p + 4])[0]
        kind, data = blob[p + 4:p + 8], blob[p + 8:p + 8 + n]
        if kind == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", data)
        elif kind == b"PLTE":
            plte = data
        elif kind == b"tRNS":
            trns = data
        elif kind == b"IDAT":
            idat += data
        p += 12 + n
    w, h, depth, ctype, _, filt, inter = ihdr
    if (depth, ctype, inter) != (8, 3, 0):
        raise ValueError("expected an 8-bit palette PNG, not interlaced")
    rows = np.frombuffer(zlib.decompress(idat), dtype=np.uint8).reshape(h, w + 1)
    if rows[:, 0].any():
        raise ValueError("expected filter type 0 on every row")
    pal = [tuple(plte[i:i + 3]) for i in range(0, len(plte), 3)]
    return rows[:, 1:].copy(), pal, trns


# --- publish --------------------------------------------------------------------------------------
def grid_block(grid: GridSpec) -> dict:
    w, s, e, n = (round(v, 6) for v in grid.bounds)
    return {"crs": "EPSG:4326", "grid": grid.to_dict(), "bounds": [w, s, e, n],
            "corners": [[w, n], [e, n], [e, s], [w, s]], "width": grid.nx, "height": grid.ny,
            "rows": f"north to south, one {abs(grid.dlat):g} degree row each (uniform in latitude, not in Web "
                    f"Mercator: place each row by its latitude)"}


def overlay_block(cfg, totals, out_dir: Path, log=print) -> dict | None:
    """Write the rain-map PNGs of every window of ``totals`` into ``out_dir``; the ``overlay`` block of
    ``index.json`` (see the module doc), or None when no grid store matches the totals."""
    from .upstream import PREFIX

    out_dir = Path(out_dir)
    images, family, grid = {}, None, None
    for kind, k in totals.kinds.items():
        fam = k.info.get("family") or (cfg.observed_source if kind == "observed" else cfg.forecast_source)
        path = cfg.grids_path(kind, fam)
        if not path.exists():
            log(f"rain map: no {path.name} (rain ecmwf writes it): no {kind} images")
            continue
        store = GridStore.load(path)
        if grid is not None and not store.grid.same_cells(grid):
            raise SystemExit(f"{path.name} is on another grid than the other grid store")
        family, grid = fam, store.grid
        p = PREFIX[kind]
        images[p] = {}
        for x in totals.windows:
            mm, info = window_sum(store, k.slots, kind, x)
            q = north_up(classify(mm), store.grid)
            blob = png_palette(q)
            name = FILE.format(p=p, x=x)
            tmp = out_dir / (name + ".tmp")
            tmp.write_bytes(blob)
            os.replace(tmp, out_dir / name)
            fin = np.isfinite(mm)
            images[p][str(x)] = {"file": name, **info,
                                 "max_mm": round(float(mm[fin].max()), 1) if fin.any() else None,
                                 "wet_cells": int(np.count_nonzero(q)), "cells": int(q.size),
                                 "bytes": len(blob), "sha256": hashlib.sha256(blob).hexdigest()}
        miss = {x: len(v["missing_hours"]) for x, v in images[p].items() if v["missing_hours"]}
        if miss:
            log(f"rain map {kind}: hours with no grid, counted as no rain (window: hours): {miss}")
    if not images:
        return None
    total = sum(v["bytes"] for d in images.values() for v in d.values())
    log(f"rain map -> {out_dir}: {sum(len(d) for d in images.values())} images, {total / 1e3:.1f} kB; "
        + "; ".join(f"{p} {x} h max {v['max_mm']} mm" for p, d in images.items() for x, v in d.items()
                    if x == str(max(totals.windows))))
    return {"format": OVERLAY_FORMAT, "family": family, **grid_block(grid), "breaks_mm": list(BREAKS_MM),
            "palette": list(PALETTE), "classes": CLASSES_DOC, "values": "raw", "scaled": False,
            "rounding_mm": ROUND_MM, "note": NOTE, "bytes": total, "images": images}
