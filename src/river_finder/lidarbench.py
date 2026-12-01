"""Benchmark of the 1 m LiDAR pipeline on one national tile (rf-lxa.2, ``docs/lidar-pipeline.md``).

``river-finder lidar bench stream | speed | route | tiling | seam | lakes``, outputs in ``data/analysis/lidar-bench/``.
Every step reads only the nz-elevation STAC (1 m mosaic, 8 m contour DEM) and the national root's ``rec2.gpkg`` and
``linz/``, or the outputs of ``stream`` / ``route``; ``stream`` peaks at ~11 GB and writes ~2.5 GB of rasters.

- **stream**: the tile's box (core + 3 km halo) read at full 1 m resolution from the national mosaic in parallel
  windows and aggregated on the fly: 5 m block mean and block minimum, 8 m block mean, the flattened / interpolated
  water share per cell; the 1 m DEM is kept only for the sub-area ``SUB`` (and 2 m block mean / minimum made from
  it). Also the 8 m contour DEM of the same box.
- **speed**: read throughput of full-resolution windows for several thread counts.
- **route**: each variant (``VARIANTS``: 8 m contour, LiDAR at 8 / 5 / 2 / 1 m by block mean or minimum, LINZ lines
  burnt in) routed with ``lidarpipe.route_lean`` as the retired 8 m national run routed a tile (REC2 border outlets
  and inflows, lake fill, 8 m fallback with the seam correction), cut into ~250 m reaches, checked against REC2 and
  traced along the guide sections. Time and peak memory per step.
- **tiling**: the 5 m tile cut into 2 x 2 sub-tiles of 32 km with a 3 km halo, each routed with REC2 inflows, and
  compared with the whole tile at its internal edges.
- **seam**: a block of the tile treated as a LiDAR gap filled from the 8 m DEM, with and without the seam
  correction, against the true LiDAR; and a lake interior removed and filled back at the rim's water level
  (**lakes**: the lake part only, Lake Ianthe and Lake Rotorua).

Retired in rf-ek5.2 (the last version is in commit 362dda9): ``compare`` (offsets, REC2, flats, guide profiles,
corridor cost, LINZ quality -> ``eval.json``), ``profiles`` and ``report`` (``tables.md``). ``compare`` read the
8 m national tile ``x05y07``'s reaches (``tiles/x05y07/segments_core.gpkg`` of the retired 8 m scan, gone), and
``profiles`` and ``report`` read its ``eval.json``.
"""

from __future__ import annotations

import json
import math
import os
import threading
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pandas as pd

from . import country
from . import lidarpipe as P
from .regions import REPO_ROOT

NZTM = "EPSG:2193"   # NZ-only benchmark: LINZ 1 m data (stac.NZTM), tile x05y07 and its boxes in NZTM2000
TILE_ID = "x05y07"
SUB = (1_437_000, 5_229_000, 1_457_000, 5_250_000)  # 1 m / 2 m sub-area: Hokitika gorge, Toaroha, Kokatahi
MIN_AREA_KM2 = 0.5
SEG_LEN_M = 250.0
# variant -> (source raster, cell m, box: tile | sub, LINZ burn depth m)
VARIANTS = {
    "c8": ("dem8_contour", 8, "tile", 0.0),     # the 8 m contour DEM (the national product before the 1 m switch)
    "l8": ("dem8_mean", 8, "tile", 0.0),        # LiDAR, 8 m block mean
    "l5mean": ("dem5_mean", 5, "tile", 0.0),
    "l5min": ("dem5_min", 5, "tile", 0.0),
    "l5min_b1": ("dem5_min", 5, "tile", 1.0),   # LINZ river lines burnt 1 m
    "l5min_b3": ("dem5_min", 5, "tile", 3.0),
    "s5min": ("dem5_min", 5, "sub", 0.0),       # 5 m on the sub-area box (same box as the 1-2 m runs)
    "s2mean": ("s2_mean", 2, "sub", 0.0),
    "s2min": ("s2_min", 2, "sub", 0.0),
    "s1": ("s1_dem", 1, "sub", 0.0),
}


def out_dir() -> Path:
    d = REPO_ROOT / "data" / "analysis" / "lidar-bench"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _tile():
    from .nz import Tile

    return Tile.parse(TILE_ID)


def box_of(which: str) -> tuple[float, float, float, float]:
    return _tile().box if which == "tile" else SUB


# ---------------------------------------------------------------------------------------------- resources
def _rss() -> int:
    with open("/proc/self/statm") as f:
        return int(f.read().split()[1]) * os.sysconf("SC_PAGE_SIZE")


class Meter:
    """Wall time and peak resident memory per named step (RSS sampled every 50 ms by a thread)."""

    def __init__(self):
        self.steps: dict[str, dict] = {}
        self._peak = 0
        self._run = True
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        while self._run:
            self._peak = max(self._peak, _rss())
            time.sleep(0.05)

    @contextmanager
    def step(self, name: str):
        self._peak = _rss()
        t = time.time()
        yield
        self.steps[name] = {"s": round(time.time() - t, 1), "peak_gb": round(max(self._peak, _rss()) / 1e9, 2)}

    def close(self):
        self._run = False


def _du(p: Path) -> int:
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) if p.exists() else 0


# ---------------------------------------------------------------------------------------------- rasters
def _profile(box, cell: float, dtype="float32", nodata=np.nan, compress="zstd"):
    from rasterio.transform import from_origin

    x0, y0, x1, y1 = box
    p = dict(driver="GTiff", width=int(round((x1 - x0) / cell)), height=int(round((y1 - y0) / cell)), count=1,
             dtype=dtype, crs=NZTM, transform=from_origin(x0, y1, cell, cell), nodata=nodata,
             tiled=True, blockxsize=512, blockysize=512, compress=compress, BIGTIFF="IF_SAFER")
    if dtype.startswith("float"):
        p["predictor"] = 3
    return p


def write(path: Path, a: np.ndarray, box, cell: float, nodata=np.nan, **tags) -> None:
    import rasterio

    p = _profile(box, cell, str(a.dtype), nodata)
    with rasterio.open(path, "w", **p) as dst:
        dst.write(a, 1)
        if tags:
            dst.update_tags(**{k: str(v) for k, v in tags.items()})


def read(path: Path, box=None) -> tuple[np.ndarray, object]:
    import rasterio
    from rasterio.windows import from_bounds

    with rasterio.open(path) as ds:
        w = None if box is None else from_bounds(*box, ds.transform).round_offsets().round_lengths()
        a = ds.read(1, window=w)
        tf = ds.transform if w is None else ds.window_transform(w)
        nd = ds.nodata
    if nd is not None and np.isfinite(nd) and a.dtype.kind == "f":
        a[a <= nd + 1 if nd < -1000 else a == nd] = np.nan
    return a, tf


def rasters() -> Path:
    d = out_dir() / "rasters"
    d.mkdir(exist_ok=True)
    return d


# ---------------------------------------------------------------------------------------------- stream
def run_stream(threads: int = 32, log=print) -> dict:
    """Stream the tile box at 1 m into the 5 m / 8 m aggregates and the sub-area's 1 m / 2 m rasters."""
    from .nz import DEM_8M, Tile
    from .stac import mosaic

    box = _tile().box
    bx0, by0, bx1, by1 = (int(v) for v in box)
    H, W = by1 - by0, bx1 - bx0
    meter = Meter()
    rd = rasters()
    cache = REPO_ROOT / "data" / "_stac"
    with meter.step("sheets"):
        sheets = P.mosaic_sheets(box, cache)
        jobs = P.sheet_windows(sheets, box, win=2048)
    log(f"bench: {len(sheets)} sheets, {len(jobs)} windows over {box}")
    sx0, sy0, sx1, sy1 = SUB
    sr0, sc0, sh, sw = by1 - sy1, sx0 - bx0, sy1 - sy0, sx1 - sx0
    a5 = P.Agg((H, W), 5)
    a8 = P.Agg((H, W), 8)
    z1 = np.full((sh, sw), np.nan, np.float32)
    n_nan = [0]

    def consume(z, br, bc):
        fl = P.water_flags(z)
        a5.add(z, br, bc, fl)
        a8.add(z, br, bc, fl)
        n_nan[0] += int(np.isnan(z).sum())
        h, w = z.shape
        r0, r1 = max(br, sr0), min(br + h, sr0 + sh)
        c0, c1 = max(bc, sc0), min(bc + w, sc0 + sw)
        if r0 < r1 and c0 < c1:
            z1[r0 - sr0:r1 - sr0, c0 - sc0:c1 - sc0] = z[r0 - br:r1 - br, c0 - bc:c1 - bc]

    with meter.step("stream_1m"):
        st = P.stream(jobs, consume, threads=threads, log=log, every=400)
    log(f"bench: streamed {st['cells'] / 1e9:.2f} G cells in {st['seconds']} s ({st['mcells_s']} M cells/s)")
    with meter.step("write_5m_8m"):
        write(rd / "dem5_mean.tif", a5.mean(), box, 5)
        write(rd / "dem5_min.tif", a5.minimum(), box, 5)
        write(rd / "flat5.tif", np.round(a5.share("flat") * 100).astype(np.uint8), box, 5, nodata=None)
        write(rd / "planar5.tif", np.round(a5.share("planar") * 100).astype(np.uint8), box, 5, nodata=None)
        write(rd / "dem8_mean.tif", a8.mean(), box, 8)
        write(rd / "flat8.tif", np.round(a8.share("flat") * 100).astype(np.uint8), box, 8, nodata=None)
        valid5 = int((a5.cnt > 0).sum())
        a5 = a8 = None  # free before the sub-area step
    with meter.step("sub_1m_2m"):
        write(rd / "s1_dem.tif", z1, SUB, 1)
        f1 = P.water_flags(z1)
        write(rd / "s1_water.tif", f1, SUB, 1, nodata=None)
        a2 = P.Agg((sh, sw), 2)
        a2.add(z1, 0, 0, f1)
        z1 = f1 = None
        write(rd / "s2_mean.tif", a2.mean(), SUB, 2)
        write(rd / "s2_min.tif", a2.minimum(), SUB, 2)
        write(rd / "flat2.tif", np.round(a2.share("flat") * 100).astype(np.uint8), SUB, 2, nodata=None)
        del a2
    with meter.step("contour_8m"):
        p = rd / "dem8_contour.tif"
        if not p.exists():
            mosaic(DEM_8M, Tile.parse(TILE_ID).region().bbox_wgs84, box, 8.0, p, cache)
    meter.close()
    res = {"box": list(box), "sub": list(SUB), "sheets": [s["id"] for s in sheets], "stream": st,
           "nan_cells_1m": n_nan[0], "valid_cells_5m": valid5, "steps": meter.steps,
           "disk_bytes": {f.name: f.stat().st_size for f in sorted(rd.glob("*.tif"))}}
    (out_dir() / "stream.json").write_text(json.dumps(res, indent=1))
    return res


def stream_speed(threads=(8, 16, 32, 48), win=2048, cells_m: int = 300, log=print) -> list[dict]:
    """Read throughput of full-resolution windows for several thread counts (each on a fresh part of the tile)."""
    box = _tile().box
    sheets = P.mosaic_sheets(box, REPO_ROOT / "data" / "_stac")
    jobs = P.sheet_windows(sheets, box, win=win)
    per = max(1, int(cells_m * 1e6 // (win * win)))
    out, k = [], len(jobs) // 2
    for t in threads:
        part = jobs[k:k + per]
        k += per
        st = P.stream(part, lambda z, br, bc: None, threads=t)
        st["win"] = win
        out.append(st)
        log(f"bench: {t} threads x {win}: {st['mcells_s']} M cells/s")
    return out


# ---------------------------------------------------------------------------------------------- inputs
def linz_lines(box, kinds=("river_cl",)):
    """LINZ NZ River Name Lines (Topo50 centrelines; cached per region in <root>/linz/) inside a box."""
    import geopandas as gpd
    import shapely

    from .national import nz_dir

    parts = []
    for name in ("west-coast", "canterbury"):
        p = nz_dir() / "linz" / f"{name}.gpkg"
        if p.exists():
            g = gpd.read_file(p, bbox=tuple(box))
            parts.append(g[g["feat_type"].isin(kinds)])
    g = pd.concat(parts, ignore_index=True)
    g = gpd.GeoDataFrame(g, geometry="geometry", crs=NZTM)
    g = g[~g["river_section_id"].duplicated()].reset_index(drop=True)
    g["geometry"] = shapely.clip_by_rect(g.geometry.values, *box)
    return g[~g.geometry.is_empty].reset_index(drop=True)


def rec2_near(box, pad: float = 5e4):
    import geopandas as gpd

    from .national import nz_dir

    x0, y0, x1, y1 = box
    return gpd.read_file(nz_dir() / "rec2.gpkg", bbox=(x0 - pad, y0 - pad, x1 + pad, y1 + pad))


def guide_sections(box) -> list[dict]:
    """Runnable guide sections with a put-in or take-out inside ``box``: river, grade, put-in / take-out in NZTM."""
    from pyproj import Transformer

    from .models import all_sections

    t = Transformer.from_crs(4326, NZTM, always_xy=True)
    out = []
    for s in all_sections():
        if s.status != "runnable":
            continue
        pi = t.transform(*s.put_in) if s.put_in else None
        to = t.transform(*s.take_out) if s.take_out else None
        if not any(p and box[0] <= p[0] < box[2] and box[1] <= p[1] < box[3] for p in (pi, to)):
            continue
        out.append({"river": s.river, "grade": s.grade or "", "put_in": pi, "take_out": to,
                    "key": f"{s.river} {s.grade} ({s.put_in[0]:.3f},{s.put_in[1]:.3f})" if s.put_in else s.river})
    return out


# ---------------------------------------------------------------------------------------------- route
def prepare_dem(name: str, log=print) -> tuple[np.ndarray, object, dict]:
    """The variant's routing DEM: LiDAR aggregate, lake holes filled at the rim's water level, the remaining land
    holes from the 8 m contour DEM with the seam correction, LINZ lines burnt when the variant says so."""
    import rasterio
    from rasterio.warp import Resampling, reproject

    src, cell, which, depth = VARIANTS[name]
    box = box_of(which)
    rd = rasters()
    z, tf = read(rd / f"{src}.tif", box)
    z = np.ascontiguousarray(z, np.float32)
    info: dict = {"cells": int(z.size), "nan_before": int(np.isnan(z).sum())}
    if src != "dem8_contour" and np.isnan(z).any():
        flat_src = {5: "flat5", 8: "flat8", 2: "flat2"}.get(cell)
        if flat_src:
            fs, _ = read(rd / f"{flat_src}.tif", box)
            fs = fs.astype(np.float32) / 100.0
        else:
            w, _ = read(rd / "s1_water.tif", box)
            fs = (w == 1).astype(np.uint8)
            del w
        z8 = np.full(z.shape, np.nan, np.float32)
        with rasterio.open(rd / "dem8_contour.tif") as ds:
            reproject(rasterio.band(ds, 1), z8, dst_transform=tf, dst_crs=NZTM,
                      resampling=Resampling.bilinear, src_nodata=ds.nodata, dst_nodata=np.nan)
        info["lakes"] = [r for r in P.fill_lakes(z, fs, land=np.isfinite(z8)) if r["cells"] >= 20]
        del fs
        hole = np.isnan(z)
        if hole.any():
            land = hole & np.isfinite(z8)
            info["fallback_cells"] = int(land.sum())
            if land.any():
                z, info["seam"] = P.seam_correct(z, z8, float(cell))
                z = np.ascontiguousarray(z, np.float32)
        del z8
    if src != "dem8_contour":
        info["nan_after"] = int(np.isnan(z).sum())
    if depth:
        info["burnt_cells"] = P.burn(z, list(linz_lines(box).geometry), tf, depth)
    return z, tf, info


def trace(d: np.ndarray, acc: np.ndarray, tf, p0, p1, search_m: float = 150.0, min_km2: float = 1.0):
    """Flow path from the channel cell of largest area within ``search_m`` of ``p0`` down to the closest approach to
    ``p1`` (None when ``p0`` has no channel nearby). Returns flat cell indices."""
    nr, nc = d.shape
    cs = tf.a
    r, c = int((tf.f - p0[1]) // cs), int((p0[0] - tf.c) // cs)
    k = int(round(search_m / cs))
    r0, r1, c0, c1 = max(0, r - k), min(nr, r + k + 1), max(0, c - k), min(nc, c + k + 1)
    if r0 >= r1 or c0 >= c1:
        return None
    rr, cc = np.mgrid[r0:r1, c0:c1]
    win = np.where(np.hypot(rr - r, cc - c) <= k, acc[r0:r1, c0:c1], 0.0)
    j = int(np.argmax(win))
    if win.flat[j] < min_km2 * 1e6:
        return None
    v = (r0 + j // win.shape[1]) * nc + (c0 + j % win.shape[1])
    off = P.offsets(nc)
    df = d.ravel()
    path, best, bd = [v], 0, np.inf
    straight = math.dist(p0, p1)
    while df[v] < 8 and len(path) * cs < 3 * straight + 5000:
        v = v + off[df[v]]
        path.append(v)
        x, y = tf.c + (v % nc + 0.5) * cs, tf.f - (v // nc + 0.5) * cs
        dd = math.hypot(x - p1[0], y - p1[1])
        if dd < bd:
            best, bd = len(path) - 1, dd
        elif dd > bd + 2000:
            break
    return np.asarray(path[:best + 1], np.int64), bd


def _lines(geom):
    return [geom["coordinates"]] if geom["type"] == "LineString" else geom["coordinates"]


def _point_upstream(line, down_xy, dist):
    """Walk ``dist`` metres upstream along ``line`` from its downstream end."""
    pts = line if math.dist(line[-1], down_xy) <= math.dist(line[0], down_xy) else line[::-1]
    pts = pts[::-1]  # now ordered downstream -> upstream
    remaining = dist
    for (x0, y0), (x1, y1) in zip(pts, pts[1:], strict=False):
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg >= remaining:
            f = remaining / seg
            return x0 + f * (x1 - x0), y0 + f * (y1 - y0)
        remaining -= seg
    return pts[-1]


def sample_max(area, transform, x, y, radius_cells):
    """The largest area within ``radius_cells`` of the cell at (x, y) (NaN off the grid or with no finite value)."""
    from rasterio.transform import rowcol

    r, c = rowcol(transform, x, y)
    r0, r1 = max(r - radius_cells, 0), min(r + radius_cells + 1, area.shape[0])
    c0, c1 = max(c - radius_cells, 0), min(c + radius_cells + 1, area.shape[1])
    if r0 >= r1 or c0 >= c1:
        return math.nan
    win = area[r0:r1, c0:c1]
    return float(np.nanmax(win)) if np.isfinite(win).any() else math.nan


def snap_tolerant(area, transform, x, y, target_km2, radii_m=(32, 64, 128, 256)):
    """Grow the search radius until a cell carrying >= half the REC2 area is found.

    Measures catchment-area agreement independently of small channel-position offsets (REC2
    lines and our contour-DEM channels can sit 100-300 m apart on low-relief floodplains).
    Returns (model_km2, radius_used_m).
    """
    v = math.nan
    for rad in radii_m:
        v = sample_max(area, transform, x, y, max(1, round(rad / transform.a)))
        if math.isfinite(v) and v >= 0.5 * target_km2:
            return v, rad
    return v, radii_m[-1]


class _Km2:
    """km2 view of an m2 accumulation grid for ``sample_max`` (no full-size copy)."""

    def __init__(self, acc_m2):
        self.a = acc_m2
        self.shape = acc_m2.shape

    def __getitem__(self, k):
        return self.a[k] / 1e6


def rec2_check(area_km2: np.ndarray, tf, rec2, boxes: dict, min_km2: float = 1.0) -> pd.DataFrame:
    """REC2 cumulative area against the modelled area 100 m above each REC2 reach's down end (strict: max within
    32 m; tolerant: growing radius until half the REC2 area is found, as the retired per-region ``validate.py``)."""
    rows = []
    shp = area_km2.shape
    x0, y1 = tf.c, tf.f
    x1, y0 = x0 + shp[1] * tf.a, y1 - shp[0] * tf.a
    for f in rec2.iterfeatures(na="null"):
        p = f["properties"]
        if p["cum_area_km2"] < min_km2 or f["geometry"] is None:
            continue
        line = max(_lines(f["geometry"]), key=len)
        length = sum(math.dist(a, b) for a, b in zip(line, line[1:], strict=False))
        x, y = _point_upstream(line, (p["downcoordX"], p["downcoordY"]), min(100.0, 0.3 * length))
        if not (x0 + 50 < x < x1 - 50 and y0 + 50 < y < y1 - 50):
            continue
        inside = {k: b[0] <= x < b[2] and b[1] <= y < b[3] for k, b in boxes.items()}
        if not any(inside.values()):
            continue
        strict = sample_max(area_km2, tf, x, y, max(1, round(32.0 / tf.a)))
        tol, rad = snap_tolerant(area_km2, tf, x, y, p["cum_area_km2"])
        rows.append({"nzsegment": int(p["nzsegment"]), "name": p.get("name") or "", "rec2_km2": p["cum_area_km2"],
                     "model_km2": strict, "model_tolerant_km2": tol, "tolerant_radius_m": rad, **inside})
    return pd.DataFrame(rows)


def product_sizes(d, acc, zf, tf, seg, od: Path) -> dict:
    """Compressed size of the per-tile rasters a 5 m national tile would keep (written to the core, measured, then
    deleted): area code (uint8), D8 directions (uint8), filled DEM (float32, LERC 1 mm and lossless), local
    catchment (int32) and hillshade 24 m; plus the reach lines at full 5 m vertex density."""
    import rasterio

    from .areacode import encode_area
    from .lidarpipe import hillshade

    core = _tile().core
    r0, c0 = int(round((tf.f - core[3]) / tf.a)), int(round((core[0] - tf.c) / tf.a))
    n = int(round((core[2] - core[0]) / tf.a))
    win = (slice(r0, r0 + n), slice(c0, c0 + n))
    valid = d[win] != P.NODATA
    tmp = od / "_sizes"
    tmp.mkdir(exist_ok=True)
    out = {}

    def w(name, a, nodata, **kw):
        p = dict(_profile(core, tf.a, str(a.dtype), nodata), **kw)
        if not str(a.dtype).startswith("float") or p["compress"] == "lerc":
            p.pop("predictor", None)
            if a.dtype.itemsize > 1 and p["compress"] != "lerc":
                p["predictor"] = 2
        with rasterio.open(tmp / f"{name}.tif", "w", **p) as dst:
            dst.write(a, 1)
        out[name] = (tmp / f"{name}.tif").stat().st_size

    code = np.zeros(valid.shape, np.uint8)
    for k in range(0, n, 1024):                                     # in row blocks: no full-size float64 copies
        code[k:k + 1024] = encode_area(np.where(valid[k:k + 1024], acc[win][k:k + 1024] / 1e6, np.nan))
    w("area_code_deflate", code, 0, compress="deflate")
    del code
    w("dir_uint8_deflate", d[win].copy(), 255, compress="deflate")
    w("dir_uint8_zstd", d[win].copy(), 255, compress="zstd")
    zc = np.where(valid, zf[win], np.nan).astype(np.float32)
    w("filled_lerc_1mm", zc, np.nan, compress="lerc", max_z_error=0.001)
    w("filled_zstd", zc, np.nan, compress="zstd")
    del zc
    lc = P.local_catchment(d, seg)[win].copy()
    w("local_catchment_int32", lc, -1, compress="deflate")
    del lc
    f = 5                                                            # hillshade of the 25 m block mean
    m = (n // f) * f
    z25 = np.where(valid, zf[win], np.nan)[:m, :m].reshape(m // f, f, m // f, f)
    with np.errstate(all="ignore"):
        z25 = np.nanmean(z25, axis=(1, 3))
    hs = hillshade(z25, np.isfinite(z25), tf.a * f)
    w("hillshade_25m", hs, 0, compress="deflate", transform=rasterio.transform.from_origin(core[0], core[3], tf.a * f,
                                                                                         tf.a * f),
      width=m // f, height=m // f)
    del hs, z25
    mid = seg.geometry.interpolate(0.5, normalized=True)
    inc = ((mid.x >= core[0]) & (mid.x < core[2]) & (mid.y >= core[1]) & (mid.y < core[3])).to_numpy()
    seg[inc].drop(columns=["cells"]).to_file(tmp / "segments_core.gpkg", driver="GPKG")
    out["segments_core_gpkg_5m_vertices"] = (tmp / "segments_core.gpkg").stat().st_size
    for f_ in tmp.iterdir():
        f_.unlink()
    tmp.rmdir()
    return out


def run_route(name: str, log=print) -> dict:
    """Route one variant; writes ``variants/<name>/`` (segments.gpkg, rec2.csv, paths.npz, route.json)."""
    from .nz import border_outlets, inflow_points

    src, cell, which, depth = VARIANTS[name]
    box = box_of(which)
    od = out_dir() / "variants" / name
    od.mkdir(parents=True, exist_ok=True)
    meter = Meter()
    with meter.step("load"):
        z, tf, info = prepare_dem(name, log)
    near = rec2_near(box)
    with meter.step("route"):
        seed = border_outlets(near, box, tf, z.shape, half_cells=max(1, round(96 / cell)))
        if not seed.any() and not np.isnan(z).any():
            seed = None
        tim: dict = {}
        d = P.route_lean(z, float(cell), border_seed=seed, timings=tim)
        del seed
    with meter.step("accumulate"):
        acc, fl = P.accumulate_lean(d, float(cell))
        used = P.inject(d, acc, fl, tf, inflow_points(near, box), radius_cells=max(1, round(48 / cell)))
    with meter.step("rec2"):
        boxes = {"core": _tile().core, "sub": SUB}
        rc = rec2_check(_Km2(acc), tf, near, boxes)
        rc.to_csv(od / "rec2.csv", index=False)
    with meter.step("segments"):
        seg = P.segments(d, acc, z, tf, MIN_AREA_KM2, SEG_LEN_M, trunc=fl)
        seg.drop(columns=["cells"]).to_file(od / "segments.gpkg", layer="segments", driver="GPKG")
    if name == "l5min":
        with meter.step("products"):
            sizes = product_sizes(d, acc, z, tf, seg, od)
    with meter.step("paths"):
        paths = {}
        for s in guide_sections(box):
            if not (s["put_in"] and s["take_out"]):
                continue
            t = trace(d, acc, tf, s["put_in"], s["take_out"])
            if t is None:
                continue
            cells, gap = t
            r, c = np.divmod(cells, d.shape[1])
            xy = np.column_stack([tf.c + (c + 0.5) * cell, tf.f - (r + 0.5) * cell])
            paths[s["key"]] = {"xy": xy, "z": z.ravel()[cells].astype(np.float64),
                               "area": acc.ravel()[cells] / 1e6, "end_gap_m": gap}
        np.savez_compressed(od / "paths.npz", **{f"{k}|{f}": v[f] for k, v in paths.items()
                                                for f in ("xy", "z", "area")})
        (od / "paths.json").write_text(json.dumps({k: {"end_gap_m": round(v["end_gap_m"], 1)}
                                                   for k, v in paths.items()}, indent=1))
    meter.close()
    res = {"variant": name, "source": src, "cell_m": cell, "box": list(box), "burn_m": depth, "dem": info,
           "product_bytes": sizes if name == "l5min" else None,
           "routing": tim, "inflows": len(used), "segments": len(seg),
           "truncated_segments": int(seg["truncated"].sum()),
           "steps": meter.steps, "peak_gb": max(v["peak_gb"] for v in meter.steps.values()),
           "seconds": round(sum(v["s"] for v in meter.steps.values()), 1), "disk_bytes": _du(od)}
    (od / "route.json").write_text(json.dumps(res, indent=1, default=str))
    log(f"bench: {name}: {res['seconds']} s, peak {res['peak_gb']} GB, {len(seg)} segments, {len(used)} inflows, "
        f"{tim}")
    return res


# ---------------------------------------------------------------------------------------------- helpers
def _samples(g, step: float = 10.0):
    """Points every ``step`` m along each line: (xy, owner row)."""
    import shapely

    xs, own = [], []
    for i, ln in enumerate(g.geometry.values):
        L = ln.length
        s = np.arange(step / 2, L, step) if L > step else np.array([L / 2])
        xs.append(shapely.get_coordinates(shapely.line_interpolate_point(ln, s)))
        own.append(np.full(len(s), i))
    return np.vstack(xs), np.concatenate(own)


def _in(xy, box):
    return (xy[:, 0] >= box[0]) & (xy[:, 0] < box[2]) & (xy[:, 1] >= box[1]) & (xy[:, 1] < box[3])


# ---------------------------------------------------------------------------------------------- tiling
def _stitch(g, core_of: dict, tol: float = 8.0) -> np.ndarray:
    """Downstream links across sub-tile edges: a core segment whose downstream neighbour is not kept (it left the
    core) links to the segment of another sub-tile whose line passes within ``tol`` m of its end point and whose
    area is similar. Returns the down index (-1 none) over ``g`` (rows of all sub-tiles)."""
    import shapely
    from scipy.spatial import cKDTree

    down = g["down_row"].to_numpy().copy()
    xy, own = shapely.get_coordinates(g.geometry.values, return_index=True)
    tree = cKDTree(xy)
    sub = g["sub"].to_numpy()
    area = g["area_km2"].to_numpy()
    ends = np.array([ln.coords[-1] for ln in g.geometry.values])
    for i in np.flatnonzero(g["exits"].to_numpy()):
        best, bd = -1, np.inf
        for k in tree.query_ball_point(ends[i], tol):
            j = own[k]
            if sub[j] == sub[i]:
                continue
            ratio = area[j] / max(area[i], 1e-6)
            if not 0.7 <= ratio <= 3.0:
                continue
            dd = math.dist(xy[k], ends[i]) + abs(math.log(ratio)) * 10
            if dd < bd:
                best, bd = j, dd
        down[i] = best
    return down


def _net_accumulate(local: np.ndarray, down: np.ndarray) -> np.ndarray:
    n = len(local)
    indeg = np.zeros(n, int)
    for j in down[down >= 0]:
        indeg[j] += 1
    tot = local.astype(float).copy()
    q = list(np.flatnonzero(indeg == 0))
    k = 0
    while k < len(q):
        i = q[k]
        k += 1
        j = down[i]
        if j >= 0:
            tot[j] += tot[i]
            indeg[j] -= 1
            if indeg[j] == 0:
                q.append(j)
    if k != n:
        raise RuntimeError("cycle in the stitched network")
    return tot


def run_tiling(log=print, halo: float = 3000.0, sub_tile: float = 32_000.0, variant: str = "l5min") -> dict:
    """The 5 m tile routed as 2 x 2 sub-tiles (``sub_tile`` cores, ``halo``) and compared with the whole tile:

    - *inflow* areas: each sub-tile with REC2 inflows and border outlets, as the retired 8 m ``nz.route_tile`` did;
    - *network* areas: each sub-tile counts the cells of its box (core and halo) whose first reach is one of its
      core reaches (each cell then counts once: in the overlap both sub-tiles route it the same way), reaches are
      stitched across the core edges, and areas are accumulated down the stitched network (no REC2).
    """
    import geopandas as gpd
    from rasterio.transform import from_origin
    from scipy.spatial import cKDTree

    from .nz import border_outlets, inflow_points

    cell = float(VARIANTS[variant][1])
    core = _tile().core
    zt, tft, _ = prepare_dem(variant)      # the same DEM as the whole-tile run (lake fill, 8 m fallback)
    near = rec2_near(_tile().box)
    meter = Meter()
    # the whole tile again, with the same local-area rule (cells whose first reach is in the core), as the reference
    # for the network areas: halo cells that drain to halo reaches belong to the neighbour tiles in both
    with meter.step("full"):
        z = zt.copy()
        d = P.route_lean(z, cell, border_seed=border_outlets(near, _tile().box, tft, z.shape,
                                                             half_cells=max(1, round(96 / cell))))
        acc, fl = P.accumulate_lean(d, cell)
        P.inject(d, acc, fl, tft, inflow_points(near, _tile().box), radius_cells=max(1, round(48 / cell)))
        full = P.segments(d, acc, z, tft, MIN_AREA_KM2, SEG_LEN_M, trunc=fl)
        floc, _ = P.local_areas(d, full, cell)
        del z, d, acc, fl
    fmid = full.geometry.interpolate(0.5, normalized=True)
    fkeep = ((fmid.x >= core[0]) & (fmid.x < core[2]) & (fmid.y >= core[1]) & (fmid.y < core[3])).to_numpy()
    fds = full["down_seg"].to_numpy()
    fdown = np.where((fds >= 0) & fkeep[np.maximum(fds, 0)], fds, -1)
    fdown[~fkeep] = -1
    full["area_net_km2"] = _net_accumulate(np.where(fkeep, floc, 0.0), fdown)
    full = full.drop(columns=["cells"])
    parts = []
    n = int(round((core[2] - core[0]) / sub_tile))
    offset = 0
    for i in range(n):
        for j in range(n):
            c = (core[0] + i * sub_tile, core[1] + j * sub_tile, core[0] + (i + 1) * sub_tile,
                 core[1] + (j + 1) * sub_tile)
            b = (c[0] - halo, c[1] - halo, c[2] + halo, c[3] + halo)
            r0, c0 = int(round((tft.f - b[3]) / cell)), int(round((b[0] - tft.c) / cell))
            h, w = int(round((b[3] - b[1]) / cell)), int(round((b[2] - b[0]) / cell))
            z = np.ascontiguousarray(zt[r0:r0 + h, c0:c0 + w], np.float32).copy()
            tf = from_origin(b[0], b[3], cell, cell)
            with meter.step(f"sub_{i}{j}"):
                seed = border_outlets(near, b, tf, z.shape, half_cells=max(1, round(96 / cell)))
                d = P.route_lean(z, cell, border_seed=seed if seed.any() else None)
                acc, fl = P.accumulate_lean(d, cell)
                used = P.inject(d, acc, fl, tf, inflow_points(near, b), radius_cells=max(1, round(48 / cell)))
                g = P.segments(d, acc, z, tf, MIN_AREA_KM2, SEG_LEN_M, trunc=fl)
                loc, lost = P.local_areas(d, g, cell)
            g["local_km2"] = loc
            mid = g.geometry.interpolate(0.5, normalized=True)
            keep = ((mid.x >= c[0]) & (mid.x < c[2]) & (mid.y >= c[1]) & (mid.y < c[3])).to_numpy()
            ds = g["down_seg"].to_numpy()
            newpos = np.full(len(g), -1)
            newpos[keep] = offset + np.arange(keep.sum())
            g["down_row"] = np.where(ds >= 0, newpos[np.maximum(ds, 0)], -1)
            g["exits"] = (ds < 0) | ~keep[np.maximum(ds, 0)]
            g.loc[g["exits"], "down_row"] = -1
            g = g[keep].drop(columns=["cells"]).assign(sub=f"{i}{j}", inflows=len(used), lost_km2=lost)
            offset += len(g)
            parts.append(g)
            del z, d, acc, fl
    meter.close()
    sub = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), geometry="geometry", crs=NZTM)
    sub["down_net"] = _stitch(sub, {})
    sub["area_net_km2"] = _net_accumulate(sub["local_km2"].to_numpy(), sub["down_net"].to_numpy())
    sub.to_file(out_dir() / "tiling_segments.gpkg", layer="segments", driver="GPKG")
    # whole-tile reaches (core) matched to sub-tile reaches by line proximity
    fm = full.geometry.interpolate(0.5, normalized=True)
    fxy = np.column_stack([fm.x, fm.y])
    infull = _in(fxy, core)
    sxy, sown = _samples(sub, 5.0)
    tree = cKDTree(sxy)
    dd, ii = tree.query(fxy[infull], k=8, distance_upper_bound=15.0)
    fa = full["area_km2"].to_numpy()[infull]
    cand = {"inflow": sub["area_km2"].to_numpy(), "network": sub["area_net_km2"].to_numpy()}
    mid_x, mid_y = core[0] + sub_tile, core[1] + sub_tile
    dist_edge = np.minimum(np.abs(fxy[infull, 0] - mid_x), np.abs(fxy[infull, 1] - mid_y))
    rec = {"variant": variant, "sub_tile_m": sub_tile, "halo_m": halo, "steps": meter.steps,
           "full_reaches_core": int(infull.sum()), "sub_reaches": int(len(sub)),
           "exits": int(sub["exits"].sum()), "stitched": int((sub["exits"] & (sub["down_net"] >= 0)).sum()),
           "lost_km2_per_sub": [round(float(x), 2) for x in sub.groupby("sub")["lost_km2"].first()]}
    for how, sa in cand.items():
        # network areas against the whole tile under the same rule; inflow areas against the whole-tile run
        ref = full["area_net_km2"].to_numpy()[infull] if how == "network" else fa
        best = np.full(len(fa), np.nan)
        for k in range(8):
            ok = np.isfinite(dd[:, k]) & np.isnan(best)
            jj = sown[np.minimum(ii[:, k], len(sown) - 1)]
            ratio = sa[jj] / np.maximum(ref, 1e-9)
            ok &= (ratio > 0.3) & (ratio < 3.0)
            best[ok] = sa[jj[ok]]
        err = np.abs(best - ref) / np.maximum(ref, 1e-9)
        r = {}
        base = np.ones(len(fa), bool)
        r["reaches_compared"] = int(base.sum())
        for lo in (2.0, 10.0, 100.0):
            m = (fa >= lo) & base
            ne = m & (dist_edge < 2000)
            r[f"ge{lo:g}km2"] = {"n": int(m.sum()), "unmatched": round(float(np.isnan(best[m]).mean()), 4),
                                 "err_gt1pct": round(float((err[m] > 0.01).mean()), 4),
                                 "err_gt5pct": round(float((err[m] > 0.05).mean()), 4),
                                 "near_edge_n": int(ne.sum()),
                                 "near_edge_err_gt5pct": round(float((err[ne] > 0.05).mean()), 4) if ne.any()
                                 else None,
                                 "max_err": round(float(np.nanmax(err[m])), 3) if m.any() else None}
        rec[how] = r
    rec["truncated_core"] = {"full": int(full["truncated"].to_numpy()[infull].sum()),
                             "sub_inflow": int(sub["truncated"].sum())}
    (out_dir() / "tiling.json").write_text(json.dumps(rec, indent=1))
    log(f"bench: tiling {json.dumps(rec)}")
    return rec


# ---------------------------------------------------------------------------------------------- seam and lake
SEAM_GAP = (1_440_000, 5_195_000, 1_452_000, 5_215_000)  # pretend gap: Whitcombe / upper Hokitika headwaters
SEAM_BOX = (1_430_000, 5_185_000, 1_459_000, 5_225_000)


SEAM_RULES = {"hard": None, "smooth150": dict(sigma_m=150.0, work_m=25.0),
              "smooth50_5m": dict(sigma_m=50.0, work_m=5.0), "edge25_5m": dict(sigma_m=150.0, work_m=5.0, edge_m=25.0)}


def run_seam(log=print) -> dict:
    """Pretend ``SEAM_GAP`` has no LiDAR: fill it from the 8 m contour DEM by a hard switch or one of the seam
    corrections (``SEAM_RULES``), route at 5 m and compare with the true LiDAR on the same box: the elevation step
    across the seam (merged minus true difference between the two cells either side), depressions the seam makes,
    and the reaches crossing it."""
    import rasterio
    from rasterio.warp import Resampling, reproject

    zt, tf = read(rasters() / "dem5_min.tif", SEAM_BOX)
    zt = np.ascontiguousarray(zt, np.float32)
    z8 = np.full(zt.shape, np.nan, np.float32)
    with rasterio.open(rasters() / "dem8_contour.tif") as ds:
        reproject(rasterio.band(ds, 1), z8, dst_transform=tf, dst_crs=NZTM, resampling=Resampling.bilinear,
                  src_nodata=ds.nodata, dst_nodata=np.nan)
    r0, c0 = int(round((tf.f - SEAM_GAP[3]) / 5)), int(round((SEAM_GAP[0] - tf.c) / 5))
    r1, c1 = int(round((tf.f - SEAM_GAP[1]) / 5)), int(round((SEAM_GAP[2] - tf.c) / 5))
    gap = np.zeros(zt.shape, bool)
    gap[r0:r1, c0:c1] = True
    fine = zt.copy()
    fine[gap] = np.nan
    near = rec2_near(SEAM_BOX)
    # cell pairs across the seam: (inside, outside) on the four sides of the rectangle
    pairs = [((slice(r0, r1), c0), (slice(r0, r1), c0 - 1)), ((slice(r0, r1), c1 - 1), (slice(r0, r1), c1)),
             ((r0, slice(c0, c1)), (r0 - 1, slice(c0, c1))), ((r1 - 1, slice(c0, c1)), (r1, slice(c0, c1)))]
    ring = np.zeros(zt.shape, bool)
    ring[r0 - 2:r1 + 2, c0 - 2:c1 + 2] = True
    ring[r0 + 2:r1 - 2, c0 + 2:c1 - 2] = False
    true = route_box(zt.copy(), tf, near, SEAM_BOX)
    chan = true["acc"] >= 2e6
    out = {"gap": list(SEAM_GAP), "box": list(SEAM_BOX),
           "d_seam_median_m": round(float(np.nanmedian((z8 - zt)[ring])), 2),
           "d_seam_abs_p90_m": round(float(np.nanpercentile(np.abs(z8 - zt)[ring], 90)), 2),
           "lidar": {"fill_cells_gt0p5m_ring": int((true["fill"][ring] > 0.5).sum()),
                     "reaches": len(true["seg"])}}
    segs = {"lidar": true["seg"]}
    for name, kw in SEAM_RULES.items():
        t = time.time()
        if kw is None:
            z = np.where(gap, z8, zt).astype(np.float32)
            st = {}
        else:
            z, st = P.seam_correct(fine, z8, 5.0, **kw)
        dt = time.time() - t
        steps, steps_ch = [], []
        for a, b in pairs:
            dd = np.abs((z[a] - z[b]) - (zt[a] - zt[b]))
            steps.append(dd)
            steps_ch.append(dd[chan[a] | chan[b]])
        steps, steps_ch = np.concatenate(steps), np.concatenate(steps_ch)
        r = route_box(np.ascontiguousarray(z, np.float32), tf, near, SEAM_BOX)
        g = r["seg"]
        cross = np.array([bool(ring.ravel()[c].any()) for c in g["cells"]])
        big = cross & (g["area_km2"].to_numpy() >= 2)
        rec = {"seconds": round(dt, 1), "stats": st,
               "seam_step_m": {"p50": round(float(np.median(steps)), 2),
                               "p90": round(float(np.percentile(steps, 90)), 2),
                               "share_gt1m": round(float((steps > 1).mean()), 3)},
               "seam_step_channels_m": {"p50": round(float(np.median(steps_ch)), 2),
                                        "p90": round(float(np.percentile(steps_ch, 90)), 2), "n": int(len(steps_ch))},
               "fill_cells_gt0p5m_ring": int((r["fill"][ring] > 0.5).sum()),
               "crossing_reaches_ge2": int(big.sum()),
               "crossing_steep50_median": round(float(np.median(g["steepest_50m_m_per_km"][big])), 1) if big.any()
               else None, "reaches": len(g)}
        out[name] = rec
        segs[name] = g
        log(f"bench: seam {name}: {rec}")
    import geopandas as gpd

    tg = true["seg"]
    tb = np.array([bool(ring.ravel()[c].any()) for c in tg["cells"]]) & (tg["area_km2"].to_numpy() >= 2)
    out["lidar"]["crossing_reaches_ge2"] = int(tb.sum())
    out["lidar"]["crossing_steep50_median"] = round(float(np.median(tg["steepest_50m_m_per_km"][tb])), 1)
    gpd.GeoDataFrame(pd.concat([v.drop(columns=["cells"]).assign(run=k) for k, v in segs.items()], ignore_index=True),
                     geometry="geometry", crs=NZTM).to_file(out_dir() / "seam_segments.gpkg", driver="GPKG")
    (out_dir() / "seam.json").write_text(json.dumps(out, indent=1, default=str))
    return out


def route_box(z: np.ndarray, tf, near, box, cell: float = 5.0) -> dict:
    """Route a DEM over a box as an 8 m national tile was routed (REC2 border outlets and inflows); filled-minus-raw
    depth, accumulation and the segments with their cells."""
    from .nz import border_outlets, inflow_points

    zin = z.copy()
    seed = border_outlets(near, box, tf, z.shape, half_cells=max(1, round(96 / cell)))
    d = P.route_lean(z, cell, border_seed=seed if seed.any() else None)
    acc, fl = P.accumulate_lean(d, cell)
    P.inject(d, acc, fl, tf, inflow_points(near, box), radius_cells=max(1, round(48 / cell)))
    g = P.segments(d, acc, z, tf, MIN_AREA_KM2, SEG_LEN_M, trunc=fl)
    return {"fill": z - zin, "acc": acc, "seg": g}


def _leave_points(d: np.ndarray, zf: np.ndarray, cells: np.ndarray, level: float, tol: float = 0.01) -> np.ndarray:
    """For each of ``cells``, the first cell downstream whose filled elevation is below ``level - tol`` (where the
    flow leaves the lake), or -1 when it reaches an outlet first."""
    nc = d.shape[1]
    off = P.offsets(nc)
    df, zz = d.ravel(), zf.ravel()
    memo: dict[int, int] = {}
    out = np.empty(len(cells), np.int64)
    for k, c in enumerate(cells):
        path, v = [], int(c)
        while True:
            if v in memo:
                res = memo[v]
                break
            if zz[v] < level - tol:
                res = v
                break
            if df[v] >= 8:
                res = -1
                break
            path.append(v)
            v = v + int(off[df[v]])
        for u in path:
            memo[u] = res
        out[k] = res
    return out


def lake_runs(z: np.ndarray, fs: np.ndarray, z8: np.ndarray, tf) -> dict:
    """The largest no-data lake hole of ``z`` (5 m; ``fs`` flattened share; ``z8`` the 8 m contour DEM on the same
    grid) filled two ways, flat at the rim's LiDAR water level (``fill_lakes``) and from the 8 m DEM, then routed:
    where the lake drains, how much of it reaches the outlet, and the steps each fill leaves at the shore."""
    from pyproj import Transformer
    from scipy import ndimage

    to_ll = Transformer.from_crs(NZTM, 4326, always_xy=True)
    land8 = np.isfinite(z8)
    hole = np.isnan(z)
    lab, _ = ndimage.label(hole, structure=np.ones((3, 3), bool))
    sizes = np.bincount(lab.ravel(), weights=land8.ravel().astype(float))   # land (8 m) cells per hole: not the sea
    sizes[0] = 0
    lake = lab == int(np.argmax(sizes))
    res = {"hole_km2": round(lake.sum() * 25e-6, 2), "z8_in_hole_median": round(float(np.nanmedian(z8[lake])), 2)}
    z_l = z.copy()
    recs = P.fill_lakes(z_l, fs, land=land8)
    res["fill"] = max(recs, key=lambda r: r["cells"] * (r.get("land_share", 1) >= 0.5))
    z_8 = z.copy()
    z_8[lake] = z8[lake]
    # the whole lake: the hole and the hydro-flattened water connected to it
    wl, _ = ndimage.label(lake | (fs >= 0.5), structure=np.ones((3, 3), bool))
    region = wl == np.bincount(wl[lake]).argmax()
    res["lake_km2"] = round(region.sum() * 25e-6, 2)
    runs = {}
    for name, zz in (("lidar_level", z_l), ("fill_8m", z_8)):
        zz = np.ascontiguousarray(zz, np.float32)
        other = np.isnan(zz) & land8
        zz[other] = z8[other]                                     # other land gaps (no seam correction here)
        zin = zz.copy()
        d = P.route_lean(zz, 5.0)
        acc, _ = P.accumulate_lean(d, 5.0)
        a = np.where(lake, acc, 0)
        j = int(np.argmax(a))
        r, c = divmod(j, z.shape[1])
        off = P.offsets(z.shape[1])
        dfl = d.ravel()
        idx = np.flatnonzero(lake.ravel())
        nxt = idx + off[np.minimum(dfl[idx], 7)]
        leaving = idx[(dfl[idx] < 8) & ~lake.ravel()[np.clip(nxt, 0, lake.size - 1)]]
        lon, lat = to_ll.transform(tf.c + (c + .5) * 5, tf.f - (r + .5) * 5)
        ridx = np.flatnonzero(region.ravel())
        rn = ridx + off[np.minimum(dfl[ridx], 7)]
        ex = ridx[(dfl[ridx] < 8) & ~region.ravel()[np.clip(rn, 0, region.size - 1)]]
        ex_acc = acc.ravel()[ex]
        jo = ex[int(np.argmax(ex_acc))] if len(ex) else j
        olon, olat = to_ll.transform(tf.c + (jo % z.shape[1] + .5) * 5, tf.f - (jo // z.shape[1] + .5) * 5)
        gy, gx = np.gradient(np.where(np.isfinite(zin), zin, 0.0), 5.0)
        step = np.hypot(gx, gy) * 5.0
        shore = ndimage.binary_dilation(lake, iterations=3) & ~ndimage.binary_erosion(lake, iterations=3)
        shore &= np.isfinite(zin) & ndimage.binary_erosion(np.isfinite(zin), iterations=2)
        lev = float(res["fill"].get("level", np.nanmedian(zin[lake])))   # the LiDAR water level, both runs
        lp = _leave_points(d, zz, ridx, lev, tol=0.25)
        u, cnt = np.unique(lp, return_counts=True)
        top = u[int(np.argmax(cnt))]
        ur, uc = np.divmod(np.maximum(u, 0), z.shape[1])
        same = (u >= 0) & (np.hypot(ur - top // z.shape[1], uc - top % z.shape[1]) * 5 <= 100)   # one outlet: 100 m
        tl = to_ll.transform(tf.c + (top % z.shape[1] + .5) * 5, tf.f - (top // z.shape[1] + .5) * 5) if top >= 0 \
            else (np.nan, np.nan)
        runs[name] = {"lake_level": round(float(np.nanmedian(zin[lake])), 2),
                      "leaves_lake_at": [round(tl[0], 4), round(tl[1], 4)],
                      "lake_share_leaving_there": round(float(cnt[same].sum() / len(lp)), 4),
                      "leave_points": int(len(u)),
                      "leave_area_km2": round(float(acc.ravel()[u[same]].sum() / 1e6), 1) if top >= 0 else None,
                      "lake_outlet_lonlat": [round(olon, 4), round(olat, 4)],
                      "lake_outlet_area_km2": round(float(acc.ravel()[jo] / 1e6), 1),
                      "lake_exits_gt1km2": int((ex_acc > 1e6).sum()),
                      "hole_max_lonlat": [round(lon, 4), round(lat, 4)],
                      "hole_max_area_km2": round(float(acc.ravel()[j] / 1e6), 1),
                      "lake_cells_draining_out": int(len(leaving)),
                      "lake_share_reaching_outlet": round(float(min(1.0, acc.ravel()[j] / 25.0 / lake.sum())), 3),
                      "shore_cells_step_gt0p5m": int((step[shore] > 0.5).sum()),
                      "fill_depth_gt0p5m_km2": round(float(((zz - zin) > 0.5).sum() * 25e-6), 3)}
        del d, acc, zz, zin
    res["runs"] = runs
    return res


def lake_test(log=print) -> dict:
    """The benchmark tile's own lake hole (the largest no-data hole over 8 m land: Lake Ianthe's interior)."""
    import rasterio
    from rasterio.transform import from_origin
    from rasterio.warp import Resampling, reproject
    from scipy import ndimage

    zt, tf = read(rasters() / "dem5_min.tif")
    z8 = np.full(zt.shape, np.nan, np.float32)
    with rasterio.open(rasters() / "dem8_contour.tif") as ds:
        reproject(rasterio.band(ds, 1), z8, dst_transform=tf, dst_crs=NZTM, resampling=Resampling.bilinear,
                  src_nodata=ds.nodata, dst_nodata=np.nan)
    lab, _ = ndimage.label(np.isnan(zt), structure=np.ones((3, 3), bool))
    sizes = np.bincount(lab.ravel(), weights=np.isfinite(z8).ravel().astype(float))
    sizes[0] = 0
    sl = ndimage.find_objects(lab)[int(np.argmax(sizes)) - 1]
    pad = 1200                                                      # 6 km around the hole
    sl = (slice(max(0, sl[0].start - pad), sl[0].stop + pad), slice(max(0, sl[1].start - pad), sl[1].stop + pad))
    fs, _ = read(rasters() / "flat5.tif")
    tfw = from_origin(tf.c + sl[1].start * 5, tf.f - sl[0].start * 5, 5, 5)
    res = lake_runs(np.ascontiguousarray(zt[sl]), (fs[sl] / 100).astype(np.float32), np.ascontiguousarray(z8[sl]), tfw)
    res["window"] = [tfw.c, tfw.f - (sl[0].stop - sl[0].start) * 5, tfw.c + (sl[1].stop - sl[1].start) * 5, tfw.f]
    (out_dir() / "lake.json").write_text(json.dumps(res, indent=1, default=str))
    log(f"bench: lake {json.dumps(res, default=str)}")
    return res


ROTORUA_BOX = (1_876_000, 5_770_000, 1_896_000, 5_792_000)  # Lake Rotorua (tile x12y16): a no-data lake interior


def rotorua_test(log=print) -> dict:
    """A big real lake hole: Lake Rotorua's interior is no data in the mosaic. The box is streamed at 1 m into 5 m
    and the hole filled and routed as in ``lake_runs`` (outlet: the Ohau Channel to Lake Rotoiti)."""
    import rasterio
    from pyproj import Transformer
    from rasterio.transform import from_origin
    from rasterio.warp import Resampling, reproject

    from .nz import DEM_8M
    from .stac import mosaic

    box = ROTORUA_BOX
    H, W = box[3] - box[1], box[2] - box[0]
    a5 = P.Agg((H, W), 5)
    sheets = P.mosaic_sheets(box, REPO_ROOT / "data" / "_stac")
    t = time.time()
    st = P.stream(P.sheet_windows(sheets, box, 2048), lambda z, br, bc: a5.add(z, br, bc, P.water_flags(z)),
                  threads=32)
    z = np.ascontiguousarray(a5.minimum(), np.float32)
    fs = a5.share("flat")
    a5 = None
    tf = from_origin(box[0], box[3], 5, 5)
    p8 = rasters() / "rotorua_dem8_contour.tif"
    if not p8.exists():
        bb = Transformer.from_crs(NZTM, 4326, always_xy=True).transform_bounds(*box, densify_pts=21)
        mosaic(DEM_8M, bb, box, 8.0, p8, REPO_ROOT / "data" / "_stac")
    z8 = np.full(z.shape, np.nan, np.float32)
    with rasterio.open(p8) as ds:
        reproject(rasterio.band(ds, 1), z8, dst_transform=tf, dst_crs=NZTM, resampling=Resampling.bilinear,
                  src_nodata=ds.nodata, dst_nodata=np.nan)
    res = {"box": list(box), "stream": st, "read_s": round(time.time() - t, 1)} | lake_runs(z, fs, z8, tf)
    (out_dir() / "rotorua.json").write_text(json.dumps(res, indent=1, default=str))
    log(f"bench: rotorua {json.dumps(res, default=str)}")
    return res


STEPS = ("stream", "speed", "route", "tiling", "seam", "lakes")


def run(step: str, variants: list[str] | None = None, threads: int = 32, log=print):
    country.require_crs(NZTM, f"the 1 m pipeline benchmark (tile {TILE_ID})")
    if step == "stream":
        return run_stream(threads=threads, log=log)
    if step == "speed":
        r = stream_speed(log=log)
        (out_dir() / "speed.json").write_text(json.dumps(r, indent=1))
        return r
    if step == "route":
        return [run_route(n, log) for n in (variants or list(VARIANTS))]
    if step == "tiling":
        return run_tiling(log)
    if step == "seam":
        return {"seam": run_seam(log), "lake": lake_test(log), "rotorua": rotorua_test(log)}
    if step == "lakes":
        return {"lake": lake_test(log), "rotorua": rotorua_test(log)}
    raise ValueError(f"{step}: not a bench step ({' | '.join(STEPS)}; compare, profiles and report were retired in "
                     f"rf-ek5.2: they read the 8 m tile x05y07's reaches)")
