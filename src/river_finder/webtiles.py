"""Viewport tiles for the web map (``river-finder web tiles``; bead rf-7e7 part A): the map loads the rivers of
whatever is in view instead of one region at a time. Cut from the region data files the web app already reads
(``regions_index.json`` and the per-region files of ``nz viewer``, ``models viewer``, ``external attach`` and
``web data``), into ``<data>/tiles/``:

- ``index.json.gz``: the tile list (slippy-map tiles at zoom ``TILE_Z``, each with its reach count, its size and the
  box of everything in it), the regions (image grids, river names, feature list), every known section and no-go
  stretch with its line (unsmoothed reach chains, as ``RF.runs.chains`` joins them) and the tiles holding its reaches,
  the waterfalls and rapids (deduplicated across regions), the model ids and the national hillshade;
- ``overview.bin.gz``: the national overview drawn when zoomed out: reaches of ``OVERVIEW_KM2`` or more, simplified
  by ``OVERVIEW_TOL_M``, with each model's score (0-100), their width class, (region, reach) and detail tile;
- ``r<z>_<x>_<y>.bin.gz``: the detail of one tile: every reach whose middle vertex lies in it, in the packed format of
  ``<region>_seg.txt`` (``viewer_nz.pack_segments``) plus the region of each reach and its index there (``rk``,
  ``ri``: the joins to per-region data such as live rain), road and track distances and waterfalls (``<region>_x.txt``)
  and each model's percentile and role (``<region>_m_<model>.txt``); and the LINZ river lines and the roads and tracks
  of the tile (the ``<region>_linz.json`` / ``<region>_access.json`` formats, clipped at the tile edge, LINZ lines
  turned to run downstream with ``line_directions``, the port of the map's ``lineDirections``);
- ``<region>.net.bin.gz``: the region's network (downstream, main upstream, river name, catchment area and tile of
  every reach, and ``cut``: 1 where the reach's catchment is cut off by the region edge, ``catchment_cut``) for the
  catchment tool, river details, areas (``core/area.js``: whole runs in an area) and "load the tiles of these reaches".

The index also gives each region an approximate ``outline`` (``region_outlines``: cells of about 500 m within 2.5 km
of a reach, each going to the region of the nearest reach, so neighbours part along the line between their rivers;
closed, grown and simplified by a cell), drawn when a region is the area the run finder works on.

Every reach is in exactly one tile, so tiles never duplicate a reach. Region boxes overlap and their LINZ and road
files repeat lines there (merged per region), so each tile takes its lines from one region: the one whose box holds the
tile, deepest inside (``tile_owner``). Binary files are ``MAGIC`` (4 bytes), the header length (uint32 LE), the header
(JSON) and, from the next multiple of 4, the little-endian arrays at the header's offsets; then gzip (the page unpacks
them with ``DecompressionStream``). Format and sizes: ``web/README.md``.
"""

from __future__ import annotations

import base64
import gzip
import io
import json
import math
import time
from pathlib import Path

import numpy as np

TILE_Z = 11                 # slippy-map zoom of the detail tiles: about 15 km across at 41 degrees south
OVERVIEW_KM2 = 20.0         # reaches drawn in the national overview: catchment from this area
OVERVIEW_TOL_M = 40.0       # their simplification (Douglas-Peucker), metres
FORMAT = "river-finder tiles v1.1"   # v1.1: region outlines (index), cut flags (network)
OUTLINE_CELL = 0.005        # region outline: grid cell, degrees (about 500 m; region_outlines)
OUTLINE_REACH_KM = 2.5      # ...the land: within this of a reach
MAGIC = {"tile": b"RFT1", "overview": b"RFO1", "net": b"RFN1"}
DT = {"i32": "<i4", "u8": "u1", "u16": "<u2", "u16log": "<u2", "u16null": "<u2", "i16": "<i2"}
Q = 1e-5                    # coordinate step of the packed reaches and the LINZ / road lines, degrees
E = 6378137.0


# ---------------------------------------------------------------------------------------------- tile grid
def tile_xy(lon, lat, z: int = TILE_Z):
    """Slippy-map tile (x, y) of points (arrays) at zoom ``z``."""
    lon = np.asarray(lon, dtype=float)
    lat = np.clip(np.asarray(lat, dtype=float), -85.0511, 85.0511)
    n = 2 ** z
    x = np.floor((lon + 180.0) / 360.0 * n).astype(np.int64)
    y = np.floor((1.0 - np.log(np.tan(np.radians(lat)) + 1.0 / np.cos(np.radians(lat))) / math.pi) / 2.0 * n)
    return np.clip(x, 0, n - 1), np.clip(y.astype(np.int64), 0, n - 1)


def tile_box(x: int, y: int, z: int = TILE_Z) -> tuple[float, float, float, float]:
    """(west, south, east, north) of a slippy-map tile, degrees."""
    n = 2 ** z
    lat = lambda t: math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * t / n))))  # noqa: E731
    return x / n * 360.0 - 180.0, lat(y + 1), (x + 1) / n * 360.0 - 180.0, lat(y)


def inset(box, lon: float, lat: float) -> float:
    """How far a point lies inside a region box ``[[lat0, lon0], [lat1, lon1]]`` (degrees; negative outside)."""
    (la0, lo0), (la1, lo1) = box
    return min(lon - lo0, lo1 - lon, lat - la0, la1 - lat)


def tile_owner(boxes: list, x: int, y: int, z: int = TILE_Z) -> int:
    """The region (index into ``boxes``) whose lines a tile takes: of the region boxes holding the whole tile, the one
    whose box the tile's centre is deepest inside; when none holds all of it, the deepest of those overlapping it;
    -1 when none does."""
    w, s, e, n = tile_box(x, y, z)
    cx, cy = (w + e) / 2, (s + n) / 2
    best, key = -1, None
    for k, ((la0, lo0), (la1, lo1)) in enumerate(boxes):
        if lo1 <= w or lo0 >= e or la1 <= s or la0 >= n:
            continue
        full = lo0 <= w and lo1 >= e and la0 <= s and la1 >= n
        kk = (full, inset(boxes[k], cx, cy))
        if key is None or kk > key:
            best, key = k, kk
    return best


# ---------------------------------------------------------------------------------------------- binary files
def pack_file(magic: bytes, header: dict, arrays: list[tuple[str, np.ndarray]]) -> tuple[bytes, dict]:
    """``magic`` + header length + header JSON + the arrays (each at a multiple of 4 from the start of the blob).
    ``header["offsets"]`` gets each array's offset in the blob. Returns (file bytes before gzip, header)."""
    blob = io.BytesIO()
    offs = {}
    for name, arr in arrays:
        blob.write(b"\0" * ((-blob.tell()) % 4))
        offs[name] = blob.tell()
        blob.write(np.ascontiguousarray(arr).tobytes())
    header = dict(header, offsets=offs)
    hb = json.dumps(header, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    pre = magic + np.uint32(len(hb)).tobytes() + hb
    pre += b"\0" * ((-len(pre)) % 4)
    return pre + blob.getvalue(), header


def read_file(data: bytes) -> tuple[bytes, dict, int]:
    """The (magic, header, blob start) of an unzipped tile-system file (``pack_file``)."""
    magic = data[:4]
    hl = int(np.frombuffer(data, "<u4", 1, 4)[0])
    header = json.loads(data[8:8 + hl].decode("utf-8"))
    return magic, header, 8 + hl + ((-(8 + hl)) % 4)


def gz(data: bytes) -> bytes:
    return gzip.compress(data, compresslevel=9, mtime=0)


def read_gz(path: Path) -> tuple[bytes, dict, bytes]:
    """(magic, header, blob) of a tile-system file on disk."""
    data = gzip.decompress(Path(path).read_bytes())
    magic, header, start = read_file(data)
    return magic, header, data[start:]


def array(blob: bytes, header: dict, name: str, dtype: str, count: int) -> np.ndarray:
    return np.frombuffer(blob, dtype, count, header["offsets"][name])


# ---------------------------------------------------------------------------------------------- one region
class RegionData:
    """A region's packed reaches (raw, as stored), their coordinates and the side files the tiles carry."""

    def __init__(self, data_dir: Path, entry: dict, k: int):
        self.k, self.id, self.entry = k, entry["id"], entry
        meta = json.loads((data_dir / entry["src"]).read_text())
        self.meta = meta
        H = meta["segHead"]
        self.n = n = int(H["n"])
        blob = base64.b64decode((data_dir / meta["segB64"]).read_text())
        self.fields = [(f, np.frombuffer(blob, DT[f["kind"]], n, f["off"])) for f in H["fields"]]
        self.raw = {f["k"]: a for f, a in self.fields}
        self.nf = int(H["z"]["nf"])
        self.z = np.frombuffer(blob, np.int8, n * self.nf, H["z"]["off"]).reshape(n, self.nf)
        self.zscale = H["z"]["scale"]
        C = H["coords"]
        self.cnt = np.frombuffer(blob, "<u2", n, C["count"]).astype(np.int64)
        self.first = np.frombuffer(blob, "<i4", 2 * n, C["first"]).reshape(n, 2).astype(np.int64)
        self.delta = np.frombuffer(blob, "<i2", 2 * int(C["ndelta"]), C["delta"]).reshape(-1, 2)
        self.dstart = np.concatenate([[0], np.cumsum(self.cnt - 1)])          # each reach's first delta
        self.pstart = np.concatenate([[0], np.cumsum(self.cnt)])              # each reach's first point
        # every point as integer steps of Q (running sums of the deltas from each reach's first point)
        steps = np.zeros((int(self.cnt.sum()), 2), np.int64)
        rows = np.ones(len(steps), bool)
        rows[self.pstart[:-1]] = False
        steps[rows] = self.delta
        steps[self.pstart[:-1]] = self.first
        csum = np.cumsum(steps, axis=0)
        base = np.repeat(csum[self.pstart[:-1]] - self.first, self.cnt, axis=0)
        self.pts = csum - base                                                # (points, 2) int, lon/lat / Q
        mid = self.pstart[:-1] + self.cnt // 2
        self.mid = self.pts[mid] * Q                                          # middle vertex of each reach
        f = {f["k"]: f for f in H["fields"]}
        dec = lambda k: self.raw[k] * f[k]["scale"] + f[k]["add"]  # noqa: E731
        self.a = 10 ** dec("a")
        self.zt, self.zb = dec("zt"), dec("zb")
        self.d, self.u, self.r = (self.raw[k].astype(np.int64) for k in ("d", "u", "r"))
        self.x = self._b64(data_dir / f"{self.id}_x.txt", n * 8)
        self.models: dict[str, bytes] = {}
        for p in sorted(data_dir.glob(f"{self.id}_m_*.txt")):
            b = self._b64(p, n * 3)
            if b is not None:
                self.models[p.name[len(self.id) + 3:-4]] = b

    @staticmethod
    def _b64(path: Path, size: int) -> bytes | None:
        if not path.exists():
            return None
        b = base64.b64decode(path.read_text())
        return b if len(b) == size else None   # a file from another build: left out

    def coords(self, i: int) -> np.ndarray:
        """Reach i as [[lon, lat], ...] (floats, as the page decodes them)."""
        return self.pts[self.pstart[i]:self.pstart[i + 1]] * Q

    def json(self, data_dir: Path, suffix: str, default=None):
        p = data_dir / f"{self.id}{suffix}"
        if not p.exists():
            return default
        try:
            return json.loads(p.read_text())
        except ValueError:
            return default


# ---------------------------------------------------------------------------------------------- reach chains
def chains(R: RegionData, members) -> list[np.ndarray]:
    """``RF.runs.chains`` without the smoothing (the page smooths): one line per connected downstream chain of the
    reaches, never joined out of order, as integer steps of Q."""
    n = R.n
    ms = [int(m) for m in members if 0 <= int(m) < n]
    s = set(ms)
    fed = {int(R.d[m]) for m in ms if int(R.d[m]) in s}
    seen: set[int] = set()
    out = []

    def walk(start):
        chain, cur = [], start
        while cur >= 0 and cur in s and cur not in seen:
            seen.add(cur)
            chain.append(cur)
            cur = int(R.d[cur])
        if not chain:
            return
        pts: list = []
        for m in chain:
            c = R.pts[R.pstart[m]:R.pstart[m + 1]]
            if pts and (c[0] == pts[-1]).all():
                c = c[1:]
            pts.extend(c)
        if cur >= 0 and cur in seen:
            pts.append(R.pts[R.pstart[cur]])
        out.append(np.asarray(pts, dtype=np.int64).reshape(-1, 2))

    for m in ms:
        if m not in fed:
            walk(m)
    for m in ms:
        if m not in seen:
            walk(m)
    return out


def flat_steps(line: np.ndarray) -> list[int]:
    """Integer points -> ``[x0, y0, dx, dy, ...]`` (the LINZ file encoding: running sums times Q)."""
    line = np.asarray(line, dtype=np.int64).reshape(-1, 2)
    if not len(line):
        return []
    d = np.diff(line, axis=0, prepend=np.zeros((1, 2), np.int64))
    return d.ravel().tolist()


def unflat(flat, q: float | None) -> np.ndarray:
    """A file line (``[x0, y0, dx, dy, ...]`` steps of q, or plain lon/lat when q is falsy) -> integer steps of Q."""
    a = np.asarray(flat, dtype=float).reshape(-1, 2)
    if q:
        a = np.cumsum(a, axis=0) * q
    return np.round(a / Q).astype(np.int64)


# ---------------------------------------------------------------------------------------------- LINZ directions
def _roundjs(x):
    """JavaScript Math.round (halves up)."""
    return np.floor(np.asarray(x, dtype=float) + 0.5)


def _merc(p: np.ndarray) -> np.ndarray:
    rad = math.pi / 180
    return np.column_stack([E * p[:, 0] * rad, E * np.log(np.tan(math.pi / 4 + p[:, 1] * rad / 2))])


def line_directions(grid: dict, area: np.ndarray, reaches: list[np.ndarray], zt, zb, lines: list[np.ndarray],
                    skip) -> np.ndarray:
    """Port of ``lineDirections`` (``web/pages/map/55-flow.js``; the rules are documented there): the direction of each
    LINZ line (``[[lon, lat], ...]``), 1 downstream as digitised, -1 upstream (reverse it), 0 unclear, from the modelled
    reaches (``[[lon, lat], ...]`` upstream to downstream, with top / bottom elevations ``zt`` / ``zb``) drawn into the
    region's heat-map grid (``grid``: width, height, merc) and its area code (``area``, uint8, rows x columns)."""
    from scipy.ndimage import maximum_filter

    W, H = int(grid["width"]), int(grid["height"])
    x0, y1 = grid["merc"][0], grid["merc"][3]
    pw, ph = (grid["merc"][2] - x0) / W, (y1 - grid["merc"][1]) / H
    NS, step = 32, 0.75 * pw
    A = np.asarray(area, dtype=np.uint8).reshape(H, W)

    def cell(x, y):
        q = np.floor((x - x0) / pw)
        r = np.floor((y1 - y) / ph)
        ok = (q >= 0) & (r >= 0) & (q < W) & (r < H)
        return np.where(ok, r * W + q, -1).astype(np.int64)

    # the reaches drawn into the grid: direction sector (0 = none) and elevation per cell, the last drawn winning
    sector = np.zeros(W * H, np.uint8)
    elev = np.full(W * H, np.nan)
    segs = []
    for i, c in enumerate(reaches):
        if len(c) < 2:
            continue
        P = _merc(np.asarray(c, dtype=float))
        dx, dy = P[1:, 0] - P[:-1, 0], P[1:, 1] - P[:-1, 1]
        L = np.hypot(dx, dy)
        total = L.sum() or 1.0
        segs.append((P[:-1, 0], P[:-1, 1], dx, dy, L, np.cumsum(L) - L, np.full(len(L), total),
                     np.full(len(L), float(zt[i])), np.full(len(L), float(zb[i]))))
    if segs:
        ax, ay, dx, dy, L, done, total, z0, z1 = (np.concatenate(v) for v in zip(*segs, strict=True))
        n = np.maximum(1, np.ceil(L / (0.5 * pw))).astype(np.int64)
        s = (1 + np.mod(_roundjs(np.arctan2(dy, dx) / (2 * math.pi) * NS), NS)).astype(np.uint8)
        rep = n + 1
        k = np.repeat(np.arange(len(n)), rep)
        t = (np.arange(int(rep.sum())) - np.repeat(np.cumsum(rep) - rep, rep)).astype(float)
        nk = n[k].astype(float)
        j = cell(ax[k] + dx[k] * t / nk, ay[k] + dy[k] * t / nk)
        ev = z0[k] + (z1[k] - z0[k]) * (done[k] + L[k] * t / nk) / total[k]
        ok = j >= 0
        j, sk, ev = j[ok], s[k[ok]], ev[ok]
        if len(j):
            last = len(j) - 1 - np.unique(j[::-1], return_index=True)[1]
            sector[j[last]] = sk[last]
            elev[j[last]] = ev[last]
    S2 = sector.reshape(H, W)
    amax = maximum_filter(A, size=3, mode="constant", cval=0).ravel()
    # the first drawn sector among the 3 x 3 cells (rows, then columns), where the cell itself has none
    pad = np.pad(S2, 1)
    fill = np.zeros_like(S2)
    for dr, dq in reversed([(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 0), (0, 1), (1, -1), (1, 0), (1, 1)]):
        nb = pad[1 + dr:1 + dr + H, 1 + dq:1 + dq + W]
        fill = np.where(nb != 0, nb, fill)
    sect = np.where(S2 != 0, S2, fill).ravel()
    Ev = elev.reshape(H, W)

    def elev_at(x, y):
        i = int(cell(np.array([x]), np.array([y]))[0])
        if i < 0:
            return None
        r, q = divmod(i, W)
        win = Ev[max(r - 1, 0):r + 2, max(q - 1, 0):q + 2]
        win = win[np.isfinite(win)]
        return float(win.mean()) if len(win) else None

    out = np.zeros(len(lines), np.int8)
    for li, line in enumerate(lines):
        line = np.asarray(line, dtype=float).reshape(-1, 2)
        if skip[li] or len(line) < 2:
            continue
        m = _merc(line)
        dx, dy = m[1:, 0] - m[:-1, 0], m[1:, 1] - m[:-1, 1]
        n = np.maximum(1, np.ceil(np.hypot(dx, dy) / step)).astype(np.int64)
        k = np.repeat(np.arange(len(n)), n)
        t = (np.arange(int(n.sum())) - np.repeat(np.cumsum(n) - n, n)).astype(float)
        sx = np.append(m[:-1, 0][k] + dx[k] * t / n[k], m[-1, 0])
        sy = np.append(m[:-1, 1][k] + dy[k] * t / n[k], m[-1, 1])
        ang = np.append(np.arctan2(dy, dx)[k], np.nan)
        i = cell(sx, sy)
        ok = i >= 0
        seen = int(ok.sum())
        i, ang = i[ok], ang[ok]
        a = amax[i]
        codes = a[a >= 2].astype(np.int64)
        sv = sect[i]
        use = (sv > 0) & np.isfinite(ang)
        cs = np.cos(ang[use] - (sv[use].astype(float) - 1) * 2 * math.pi / NS)
        along, against = int((cs > 0.5).sum()), int((cs < -0.5).sum())
        votes = along + against
        cover = votes / max(seen, 1)
        if votes < 4 or cover < 0.25:
            by_reach = 0
        elif along >= 0.8 * votes:
            by_reach = 1
        elif against >= 0.8 * votes:
            by_reach = -1
        else:
            continue  # follows reaches both ways
        z0, z1 = elev_at(*m[0]), elev_at(*m[-1])
        dz = 0.0 if z0 is None or z1 is None else z0 - z1
        by_elev = 1 if dz >= 3 else -1 if dz <= -3 else 0
        by_area, ends, nc = 0, 0, len(codes)
        if nc >= 2:
            ends = int(codes[-1] - codes[0])
            kk = max(1, int(_roundjs(nc / 3)))
            first, last = int(codes[:kk].max()), int(codes[nc - kk:].max())
            T = min(nc, 48)
            v = codes[_roundjs(np.arange(T) * (nc - 1) / (T - 1)).astype(np.int64)]
            trend = int(np.sign(v[None, :] - v[:, None])[np.triu_indices(T, 1)].sum())
            by_area = 1 if last - first >= 2 and trend > 0 else -1 if first - last >= 2 and trend < 0 else 0
        d = by_reach or by_elev or by_area
        area_counts = not (by_reach and cover >= 0.5)
        if by_elev == -d or (area_counts and (by_area == -d or ends * d < 0)):
            continue
        out[li] = d
    return out


def _png(path: Path, mode: str, w: int, h: int) -> np.ndarray | None:
    from PIL import Image

    if not path.is_file():
        return None
    a = np.asarray(Image.open(path).convert(mode))
    return a if a.shape[:2] == (h, w) else None


def catchment_cut(R: RegionData, data_dir: Path) -> np.ndarray | None:
    """Per reach, 1 when its catchment is cut off by the region edge: the flag the map's catchment tool shows ("Cut off
    by the region edge", ``45-catchment.js``), worked out once here so the tool needs no area grid. A reach r is cut off
    when a pixel of its catchment is marked truncated (``<region>_trunc.png``) and has an area code (``_area.png``)
    between the codes of a_r / 2 and 1.5 a_r: a truncated stream of about its own size, not a cut-off neighbour along
    the divide (the page's rule, on the same grids). The pixels belong to reaches by ``<region>_catch.png`` (1 + reach);
    each truncated pixel lies in the catchment of its reach and of every reach below it. None when a grid is missing."""
    m = R.meta
    W, H = int(m.get("width", 0)), int(m.get("height", 0))
    if not (W and H and m.get("code") and m.get("catch") and m.get("trunc") and m.get("area")):
        return None
    tr = _png(data_dir / m["trunc"], "L", W, H)
    if tr is None:
        return None
    cut = np.zeros(R.n, np.uint8)
    sel = tr > 0
    if not sel.any():
        return cut
    rgb = _png(data_dir / m["catch"], "RGB", W, H)
    area = _png(data_dir / m["area"], "L", W, H)
    if rgb is None or area is None:
        return None
    px = rgb[sel].astype(np.int64)
    lab = (px[:, 0] << 16) | (px[:, 1] << 8) | px[:, 2]
    ok = (lab > 0) & (lab <= R.n)
    reach, code = lab[ok] - 1, area[sel][ok].astype(np.int64)
    if not len(reach):
        return cut
    pairs = np.unique(reach * 256 + code)
    reach, code = pairs // 256, pairs % 256
    lo_c, step = float(m["code"]["log_min"]), float(m["code"]["step"])

    def code_of(km2: float) -> int:   # the page's code(): Math.round((log10(km2) - log_min) / step) + 2
        return int(math.floor((math.log10(max(km2, 1e-12)) - lo_c) / step + 0.5)) + 2

    starts = np.flatnonzero(np.r_[True, reach[1:] != reach[:-1]])
    ends = np.r_[starts[1:], len(reach)]
    for a, b in zip(starts, ends, strict=True):
        codes = code[a:b]                     # sorted (np.unique)
        top, r, guard = int(codes[-1]), int(reach[a]), 0
        while r >= 0 and guard < R.n:
            lo, hi = code_of(R.a[r] / 2), code_of(R.a[r] * 1.5)
            if lo > top:
                break
            i = int(np.searchsorted(codes, lo))
            if i < len(codes) and codes[i] <= hi:
                cut[r] = 1
            r, guard = int(R.d[r]), guard + 1
    return cut


def region_outlines(regions: list[RegionData], cell: float = OUTLINE_CELL,
                    reach_km: float = OUTLINE_REACH_KM) -> dict[str, list[list[int]]]:
    """Approximate outlines of the land the regions' reaches cover, drawn when a region is the area the run finder works
    on (bead rf-7e7.1). Grid cells of ``cell`` degrees within ``reach_km`` of a reach vertex (every other vertex) go to
    the region of the nearest one (longitude scaled by the cosine of 41°), so neighbouring regions part along the line
    between their rivers instead of overlapping; a region also keeps the cells of its own reaches' middle vertices.
    Each region's cells are closed by half a cell, then grown by a cell and simplified by a cell (smooth, no spikes,
    never into its cells), holes dropped. Outer rings as ``flat_steps`` of integer steps of Q (largest first), by region
    id."""
    import shapely
    from rasterio import features
    from rasterio.transform import from_origin
    from scipy.spatial import cKDTree

    regions = [R for R in regions if R.n]
    if not regions:
        return {}
    k0 = math.cos(math.radians(41.0))
    pts = [R.pts[::2] * Q for R in regions]
    lab_of = np.concatenate([np.full(len(p), i, np.int16) for i, p in enumerate(pts)])
    pts = np.concatenate(pts)
    tree = cKDTree(np.column_stack([pts[:, 0] * k0, pts[:, 1]]))
    w, s = pts.min(axis=0) - 2 * cell - reach_km / 111.0
    e, n = pts.max(axis=0) + 2 * cell + reach_km / 111.0
    nx, ny = int(math.ceil((e - w) / cell)), int(math.ceil((n - s) / cell))
    xs = w + (np.arange(nx) + 0.5) * cell
    ys = n - (np.arange(ny) + 0.5) * cell                       # row 0 at the north edge
    lab = np.full((ny, nx), -1, np.int16)
    for r0 in range(0, ny, 256):
        yy, xx = np.meshgrid(ys[r0:r0 + 256], xs, indexing="ij")
        dist, j = tree.query(np.column_stack([xx.ravel() * k0, yy.ravel()]), distance_upper_bound=reach_km / 111.0)
        near = np.isfinite(dist)
        out = np.full(len(dist), -1, np.int16)
        out[near] = lab_of[j[near]]
        lab[r0:r0 + 256] = out.reshape(yy.shape)
    tr = from_origin(w, n, cell, cell)
    result = {}
    for i, R in enumerate(regions):
        m = (lab == i).astype(np.uint8)
        q = np.clip(np.floor((R.mid[:, 0] - w) / cell).astype(np.int64), 0, nx - 1)
        r = np.clip(np.floor((n - R.mid[:, 1]) / cell).astype(np.int64), 0, ny - 1)
        m[r, q] = 1
        polys = [shapely.Polygon(g["coordinates"][0]) for g, v in features.shapes(m, mask=m.astype(bool), transform=tr)
                 if v == 1]
        g = shapely.union_all(polys).buffer(cell / 2, join_style="mitre").buffer(-cell / 2, join_style="mitre")
        g = g.buffer(cell, join_style="bevel").simplify(cell)   # smooth, outside the cells, never into them
        out = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area >= 4 * cell * cell]
        out.sort(key=lambda p: -p.area)
        result[R.id] = [flat_steps(np.round(np.asarray(p.exterior.coords) / Q).astype(np.int64)) for p in out]
    return result


def _decode_area(path: Path, w: int, h: int) -> np.ndarray | None:
    from PIL import Image

    if not path.exists():
        return None
    a = np.asarray(Image.open(path).convert("L"))
    return a if a.shape == (h, w) else None


# ---------------------------------------------------------------------------------------------- lines into tiles
def clip_into_tiles(pts: np.ndarray, z: int, want) -> list[tuple[tuple[int, int], np.ndarray]]:
    """Cut a line (integer steps of Q) at the tile edges: [((x, y), piece)] for the tiles ``want(x, y)`` accepts."""
    import shapely

    ll = pts * Q
    tx, ty = tile_xy(ll[:, 0], ll[:, 1], z)
    x0, x1, y0, y1 = int(tx.min()), int(tx.max()), int(ty.min()), int(ty.max())
    if x0 == x1 and y0 == y1:
        return [((x0, y0), pts)] if want(x0, y0) else []
    line = shapely.LineString(ll)
    out = []
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            if not want(x, y):
                continue
            w, s, e, n = tile_box(x, y, z)
            g = shapely.clip_by_rect(line, w, s, e, n)
            if g.is_empty:
                continue
            for part in getattr(g, "geoms", [g]):
                if part.geom_type != "LineString" or part.is_empty:
                    continue
                p = np.round(np.asarray(part.coords) / Q).astype(np.int64)
                keep = np.ones(len(p), bool)
                keep[1:] = (np.diff(p, axis=0) != 0).any(axis=1)
                p = p[keep]
                if len(p) >= 2:
                    out.append(((x, y), p))
    return out


# ---------------------------------------------------------------------------------------------- the build
def _overview_order(R: RegionData, sel: np.ndarray) -> np.ndarray:
    """The overview reaches of a region in chain order (down each main stem from its top), so each reach's first point
    is mostly the one before's last: their start steps are then mostly zero."""
    insel = np.zeros(R.n, bool)
    insel[sel] = True
    seen = np.zeros(R.n, bool)
    order = []
    for s in sel:
        up = R.u[s]
        if seen[s] or (up >= 0 and insel[up] and R.d[up] == s):
            continue
        cur = int(s)
        while cur >= 0 and insel[cur] and not seen[cur]:
            seen[cur] = True
            order.append(cur)
            nxt = int(R.d[cur])
            if nxt < 0 or R.u[nxt] != cur:
                break
            cur = nxt
    order.extend(int(i) for i in sel if not seen[i])
    return np.asarray(order, dtype=np.int64)


def _hillshade(data_dir: Path, regions: list[RegionData], max_px: int = 2048) -> dict | None:
    """The national hillshade drawn when zoomed out: every region's ``<id>_hs.jpg`` on one Web Mercator grid."""
    from PIL import Image

    boxes = [R.meta["merc"] for R in regions if (data_dir / R.meta.get("hillshade", "")).is_file()]
    if not boxes:
        return None
    mx0, my0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    mx1, my1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    px = max(mx1 - mx0, my1 - my0) / max_px
    w, h = int(math.ceil((mx1 - mx0) / px)), int(math.ceil((my1 - my0) / px))
    out = np.zeros((h, w), np.uint8)
    for R in sorted(regions, key=lambda R: -R.meta.get("pixel_m", 0)):   # finer grids last
        p = data_dir / R.meta.get("hillshade", "")
        if not p.is_file():
            continue
        b = R.meta["merc"]
        c0, r0 = int(round((b[0] - mx0) / px)), int(round((my1 - b[3]) / px))
        cw, rh = max(1, int(round((b[2] - b[0]) / px))), max(1, int(round((b[3] - b[1]) / px)))
        img = np.asarray(Image.open(p).convert("L").resize((cw, rh), Image.BILINEAR))
        sub = out[r0:r0 + rh, c0:c0 + cw]
        img = img[:sub.shape[0], :sub.shape[1]]
        np.copyto(sub, img, where=img > 0)
    name = "nz_hs.jpg"
    buf = io.BytesIO()
    Image.fromarray(out, "L").save(buf, format="JPEG", quality=80, optimize=True)
    to_ll = lambda x, y: (x / E * 180 / math.pi, math.degrees(math.atan(math.sinh(y / E))))  # noqa: E731
    (lo0, la0), (lo1, la1) = to_ll(mx0, my1 - h * px), to_ll(mx0 + w * px, my1)
    return {"file": name, "bytes": buf.getvalue(), "merc": [mx0, my1 - h * px, mx0 + w * px, my1], "width": w,
            "height": h, "bounds": [[la0, lo0], [la1, lo1]]}


def inputs(data_dir: Path) -> dict:
    """Size and time of every input file (the index keeps them: ``stale`` compares)."""
    names = ["regions_index.json"]
    idx = json.loads((data_dir / "regions_index.json").read_text())
    for e in idx:
        names += [e["src"]] + [p.name for p in sorted(data_dir.glob(f"{e['id']}_*"))
                               if p.suffix in (".txt", ".json") or p.name.endswith(("_hs.jpg", "_area.png"))]
    out = {}
    for nm in names:
        p = data_dir / nm
        if p.is_file():
            st = p.stat()
            out[nm] = [st.st_size, st.st_mtime_ns]
    return out


def stale(data_dir: Path) -> bool:
    """The tiles are missing or older than their inputs."""
    p = data_dir / "tiles" / "index.json.gz"
    if not (data_dir / "regions_index.json").exists():
        return False
    if not p.exists():
        return True
    try:
        ix = json.loads(gzip.decompress(p.read_bytes()))
    except (OSError, ValueError):
        return True
    return ix.get("format") != FORMAT or ix.get("inputs") != inputs(data_dir)


def build(data_dir: Path, out_dir: Path | None = None, z: int = TILE_Z, overview_km2: float = OVERVIEW_KM2,
          overview_tol_m: float = OVERVIEW_TOL_M, log=print) -> dict:
    """Cut ``<data>/tiles/`` (or ``out_dir``) from the region data files; returns a summary (sizes, counts)."""
    import shapely

    t0 = time.time()
    data_dir = Path(data_dir)
    out = Path(out_dir) if out_dir is not None else data_dir / "tiles"
    out.mkdir(parents=True, exist_ok=True)
    index = json.loads((data_dir / "regions_index.json").read_text())
    entries = [e for e in index]
    boxes = [e["bounds"] for e in entries]
    tiled = [k for k, e in enumerate(entries) if e.get("src") and (data_dir / e["src"]).exists()]

    # per tile: reaches [(k, idx)], LINZ pieces, road pieces
    reach_parts: dict[tuple, list] = {}
    linz_parts: dict[tuple, list] = {}
    acc_parts: dict[tuple, list] = {}
    owners: dict[tuple, int] = {}

    def owner(x, y):
        key = (x, y)
        if key not in owners:
            owners[key] = tile_owner(boxes, x, y, z)
        return owners[key]

    regions: dict[int, RegionData] = {}
    models: list[str] = []
    ov_parts = []          # per region: (k, order, simplified integer lines)
    reach_tile = {}        # k -> (tx, ty) per reach
    fields0 = None
    stats = {"reaches": 0, "linz_lines": 0, "road_lines": 0}
    for k in tiled:
        e = entries[k]
        meta = json.loads((data_dir / e["src"]).read_text())
        if not meta.get("segB64") or not meta.get("segHead"):
            log(f"tiles: {e['id']} has no packed reaches (a 5 m reference area?): left out of the tiles")
            continue
        R = RegionData(data_dir, e, k)
        regions[k] = R
        if fields0 is None:
            fields0 = [f["k"] for f, _ in R.fields]
        for mid in R.models:
            if mid not in models:
                models.append(mid)
        tx, ty = tile_xy(R.mid[:, 0], R.mid[:, 1], z)
        reach_tile[k] = (tx, ty)
        for key, idx in _group(tx, ty):
            reach_parts.setdefault(key, []).append((k, idx))
        stats["reaches"] += R.n

        # LINZ lines of the tiles this region owns, turned downstream with this region's grid and reaches
        L = R.json(data_dir, "_linz.json")
        if L and L.get("lines"):
            q = L.get("q") or 0
            lines = [unflat(ln[3], q) for ln in L["lines"]]
            mids = np.array([ln[len(ln) // 2] for ln in lines], dtype=float) * Q
            mx, my = tile_xy(mids[:, 0], mids[:, 1], z)
            touch = [i for i, ln in enumerate(lines) if _touches_owned(ln, z, owner, k)]
            area = _decode_area(data_dir / R.meta.get("area", ""), R.meta["width"], R.meta["height"])
            dirs = np.zeros(len(lines), np.int8)
            if area is not None and touch:
                types = L.get("types") or []
                skip = [types[L["lines"][i][0]] == "canal_cl" if L["lines"][i][0] < len(types) else True for i in touch]
                reaches = [R.coords(i) for i in range(R.n)]
                dirs[touch] = line_directions(R.meta, area, reaches, R.zt, R.zb, [lines[i] * Q for i in touch], skip)
            for i in touch:
                ln = L["lines"][i]
                pts = lines[i][::-1] if dirs[i] < 0 else lines[i]
                name = L["names"][ln[1]] if ln[1] >= 0 else ""
                tname = (L.get("types") or ["river_cl"])[ln[0]] if ln[0] < len(L.get("types") or []) else "river_cl"
                for key, piece in clip_into_tiles(pts, z, lambda x, y, k=k: owner(x, y) == k):
                    linz_parts.setdefault(key, []).append((tname, name, ln[2], [k, i], 1 if dirs[i] else 0, piece))
                    stats["linz_lines"] += 1
            del mids, mx, my
        # roads and tracks of the tiles this region owns
        A = R.json(data_dir, "_access.json")
        if A and A.get("lines"):
            classes = A.get("classes") or ["road", "track", "foot", "restricted"]
            for kk, nm, major, o, flat in A["lines"]:
                pts = unflat(flat, A.get("q"))
                if len(pts) < 2:
                    continue
                rec = (classes[kk] if kk < len(classes) else "road", A["names"][nm] if nm >= 0 else "", int(major),
                       A["osm"][o] if o >= 0 else "")
                for key, piece in clip_into_tiles(pts, z, lambda x, y, k=k: owner(x, y) == k):
                    acc_parts.setdefault(key, []).append(rec + (piece,))
                    stats["road_lines"] += 1

        # overview: the larger reaches, simplified, in chain order
        sel = np.flatnonzero(R.a >= overview_km2)
        order = _overview_order(R, sel)
        tol = overview_tol_m / 111320.0
        lines = np.array([shapely.LineString(R.coords(i) if R.cnt[i] > 1 else np.repeat(R.coords(i), 2, 0))
                          for i in order] or [], dtype=object)
        geoms = shapely.simplify(lines, tol, preserve_topology=False) if len(lines) else []
        simp = [np.round(shapely.get_coordinates(g) / Q).astype(np.int64) for g in geoms]
        ov_parts.append((k, order, simp))
        log(f"tiles: {e['id']} {R.n} reaches, {len(order)} in the overview")

    if not regions:
        log("tiles: no region with packed reaches (5 m reference areas only): no tiles; the site keeps one region "
            "at a time")
        return {"tiles": 0, "reaches": 0}
    keys = sorted(set(reach_parts) | set(linz_parts) | set(acc_parts), key=lambda t: (t[1], t[0]))
    tid = {key: i for i, key in enumerate(keys)}

    # ---- detail tiles
    tiles_meta = []
    total_bytes = 0
    for key in keys:
        x, y = key
        header, data, box = _tile_file(key, z, regions, entries, reach_parts.get(key, []), linz_parts.get(key, []),
                                       acc_parts.get(key, []), models, fields0)
        b = gz(data)
        (out / f"r{z}_{x}_{y}.bin.gz").write_bytes(b)
        total_bytes += len(b)
        tiles_meta.append([x, y, header["n"], len(b), *[round(v, 4) for v in box]])
    # tiles no longer cut (another build) are removed
    keep = {f"r{z}_{x}_{y}.bin.gz" for x, y in keys}
    for p in out.glob("r*_*_*.bin.gz"):
        if p.name not in keep:
            p.unlink()

    # ---- region networks
    net_bytes = 0
    for k, R in regions.items():
        tx, ty = reach_tile[k]
        t = np.array([tid[(int(a), int(b))] for a, b in zip(tx, ty, strict=True)], dtype="<u2")
        f = {f["k"]: f for f, _ in R.fields}
        fa = f["a"]
        hdr = {"v": 1, "format": FORMAT, "kind": "net", "region": R.id, "n": R.n,
               "fields": [{"k": "d", "kind": "i32"}, {"k": "u", "kind": "i32"}, {"k": "r", "kind": "i32"},
                          {"k": "a", "kind": "u16log", "scale": fa["scale"], "add": fa["add"]},
                          {"k": "t", "kind": "u16"}]}
        arrays = [("d", R.raw["d"]), ("u", R.raw["u"]), ("r", R.raw["r"]), ("a", R.raw["a"]), ("t", t)]
        cut = catchment_cut(R, data_dir)
        if cut is not None:
            hdr["fields"].append({"k": "cut", "kind": "u8"})
            arrays.append(("cut", cut))
            stats["cut_reaches"] = stats.get("cut_reaches", 0) + int(cut.sum())
        data, _ = pack_file(MAGIC["net"], hdr, arrays)
        b = gz(data)
        (out / f"{R.id}.net.bin.gz").write_bytes(b)
        net_bytes += len(b)

    # ---- overview
    ov = _overview_file(ov_parts, regions, reach_tile, tid, models)
    ov_gz = gz(ov[0])
    (out / "overview.bin.gz").write_bytes(ov_gz)

    # ---- national hillshade
    hs = _hillshade(data_dir, [regions[k] for k in sorted(regions)])
    if hs:
        (out / hs["file"]).write_bytes(hs.pop("bytes"))

    # ---- index: tiles, regions, sections, no-go stretches, waterfalls
    secs, nogo, falls = {}, {}, {}
    seen_falls: dict[str, tuple] = {}
    for k, R in regions.items():
        tx, ty = reach_tile[k]
        def tile_of(ms, tx=tx, ty=ty, n=R.n):
            return sorted({tid[(int(tx[m]), int(ty[m]))] for m in ms if 0 <= m < n})
        recs = R.json(data_dir, "_sections.json", []) or []
        for s in recs:
            own = [m for m in s.get("m", []) if 0 <= m < R.n]
            ownset = set(own)
            gap = [m for m in dict.fromkeys(s.get("gap") or []) if 0 <= m < R.n and m not in ownset]
            s["t"] = tile_of(own + gap)
            s["l"] = [flat_steps(c) for c in chains(R, own)]
            s["gl"] = [flat_steps(c) for c in chains(R, gap)] if gap else []
        secs[R.id] = recs
        N = R.json(data_dir, "_nogo.json", None)
        if N and isinstance(N.get("r"), list):
            for rec in N["r"]:
                ms = [m for m in rec.get("m", []) if 0 <= m < R.n]
                rec["t"] = tile_of(ms)
                rec["l"] = [flat_steps(c) for c in chains(R, ms)] if len(ms) == len(rec.get("m", [])) else []
            nogo[R.id] = N
        F = R.json(data_dir, "_falls.json", []) or []
        keep_f = []
        for p in F:
            key = p[6] if len(p) > 6 and p[6] else f"{p[0]:.5f},{p[1]:.5f},{p[5] if len(p) > 5 else ''}"
            prev = seen_falls.get(key)
            if prev is None:
                seen_falls[key] = (R.id, len(keep_f), p[4] if len(p) > 4 else -1)
                keep_f.append(p)
            elif prev[2] < 0 <= (p[4] if len(p) > 4 else -1):
                # the same fall, on a reach here and on none in the region that had it first: keep this one
                falls[prev[0]][prev[1]] = None
                seen_falls[key] = (R.id, len(keep_f), p[4])
                keep_f.append(p)
        falls[R.id] = keep_f
    falls = {rid: [p for p in F if p is not None] for rid, F in falls.items()}
    outlines = region_outlines([regions[k] for k in sorted(regions)])
    region_meta = []
    for k, e in enumerate(entries):
        R = regions.get(k)
        m = R.meta if R else {}
        si = m.get("segInfo", {})
        region_meta.append({"id": e["id"], "title": e["title"], "group": e.get("group"), "bounds": e["bounds"],
                            "n": R.n if R else 0, "tiled": R is not None,
                            "outline": outlines.get(R.id, []) if R else [],
                            **{kk: m[kk] for kk in ("merc", "width", "height", "pixel_m", "code", "hillshade", "area",
                                                     "trunc", "catch", "description") if kk in m},
                            "rivers": si.get("rivers", []), "listed": si.get("listed", []),
                            "features": si.get("features", []), "secNames": si.get("sections", [])})
    ix = {"v": 1, "format": FORMAT, "built": time.strftime("%Y-%m-%d %H:%M"), "z": z,
          "overview": {"file": "overview.bin.gz", "km2": overview_km2, "tol_m": overview_tol_m,
                       "reaches": ov[1]["n"], "bytes": len(ov_gz)},
          "hillshade": hs, "models": models, "fields": fields0,
          "tiles": tiles_meta, "regions": region_meta, "sections": secs, "nogo": nogo, "falls": falls,
          "stats": {**stats, "tiles": len(tiles_meta), "tile_bytes": total_bytes, "net_bytes": net_bytes,
                    "seconds": round(time.time() - t0, 1)},
          "inputs": inputs(data_dir)}
    ix_gz = gz(json.dumps(ix, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
    (out / "index.json.gz").write_bytes(ix_gz)
    sizes = sorted(t[3] for t in tiles_meta)
    summary = {"tiles": len(tiles_meta), "reaches": stats["reaches"], "tile_bytes": total_bytes,
               "largest_tile": sizes[-1] if sizes else 0, "median_tile": sizes[len(sizes) // 2] if sizes else 0,
               "overview_bytes": len(ov_gz), "overview_reaches": ov[1]["n"], "index_bytes": len(ix_gz),
               "net_bytes": net_bytes, "hillshade_bytes": (out / hs["file"]).stat().st_size if hs else 0,
               "seconds": round(time.time() - t0, 1)}
    log("tiles: " + ", ".join(f"{k} {v}" for k, v in summary.items()))
    return summary


def _group(tx: np.ndarray, ty: np.ndarray):
    """(tile key, reach indices) for every tile the reaches fall in."""
    key = tx * (1 << 24) + ty
    order = np.argsort(key, kind="stable")
    ks = key[order]
    cuts = np.flatnonzero(np.diff(ks)) + 1
    for part in np.split(order, cuts):
        if len(part):
            yield (int(tx[part[0]]), int(ty[part[0]])), np.sort(part)


def _touches_owned(pts: np.ndarray, z: int, owner, k: int) -> bool:
    ll = pts * Q
    tx, ty = tile_xy(ll[:, 0], ll[:, 1], z)
    return any(owner(x, y) == k for x in range(int(tx.min()), int(tx.max()) + 1)
               for y in range(int(ty.min()), int(ty.max()) + 1))


def _tile_file(key, z, regions, entries, parts, linz, acc, models, fields0):
    """One detail tile: (header, unzipped bytes, content box [w, s, e, n])."""
    x, y = key
    w, s, e, n = tile_box(x, y, z)
    box = [w, s, e, n]
    rids = sorted({k for k, _ in parts})
    slot = {k: i for i, k in enumerate(rids)}
    cols: dict[str, list] = {f: [] for f in fields0 or []}
    spec = {}
    rk, ri, zrows, cnt, first, deltas = [], [], [], [], [], []
    xs = {nm: [] for nm in ("dRoad", "dTrack", "dFoot", "fallsN", "fallsH")}
    mcols = {m: ([], []) for m in models}
    for k, idx in parts:
        R = regions[k]
        for f, a in R.fields:
            spec.setdefault(f["k"], f)
            if f["k"] not in cols:
                cols[f["k"]] = []
            cols[f["k"]].append(a[idx])
        rk.append(np.full(len(idx), slot[k], np.uint8))
        ri.append(idx.astype("<i4"))
        zrows.append(R.z[idx])
        cnt.append(R.cnt[idx].astype("<u2"))
        first.append(R.first[idx].astype("<i4"))
        deltas.extend(R.delta[R.dstart[i]:R.dstart[i + 1]] for i in idx)
        nn = R.n
        if R.x is not None:
            for j, nm in enumerate(("dRoad", "dTrack", "dFoot")):
                xs[nm].append(np.frombuffer(R.x, "<u2", nn, 2 * nn * j)[idx])
            xs["fallsN"].append(np.frombuffer(R.x, "u1", nn, 6 * nn)[idx])
            xs["fallsH"].append(np.frombuffer(R.x, "u1", nn, 7 * nn)[idx])
        else:
            for nm in xs:
                xs[nm].append(np.zeros(len(idx), "<u2" if nm.startswith("d") else "u1"))
        for m in models:
            b = R.models.get(m)
            if b is None:
                mcols[m][0].append(np.zeros(len(idx), "<u2"))
                mcols[m][1].append(np.full(len(idx), 255, "u1"))
            else:
                mcols[m][0].append(np.frombuffer(b, "<u2", nn, 0)[idx])
                mcols[m][1].append(np.frombuffer(b, "u1", nn, 2 * nn)[idx])
        c = np.concatenate([R.pts[R.pstart[i]:R.pstart[i + 1]] for i in idx]) * Q
        box = [min(box[0], c[:, 0].min()), min(box[1], c[:, 1].min()),
               max(box[2], c[:, 0].max()), max(box[3], c[:, 1].max())]
    cat = lambda v, dt: np.concatenate(v).astype(dt) if v else np.zeros(0, dt)  # noqa: E731
    nreach = int(sum(len(i) for _, i in parts))
    nf = max((regions[k].nf for k in rids), default=0)
    arrays, fields = [], []
    for kname, vs in cols.items():
        f = spec.get(kname)
        if f is None:
            continue
        arrays.append((kname, cat(vs, DT[f["kind"]])))
        fields.append({"k": kname, "kind": f["kind"], "scale": f["scale"], "add": f["add"]})
    for kname, kind, scale, vs in (("rk", "u8", 1, rk), ("ri", "i32", 1, ri), ("dRoad", "u16", 10.0, xs["dRoad"]),
                                   ("dTrack", "u16", 10.0, xs["dTrack"]), ("dFoot", "u16", 10.0, xs["dFoot"]),
                                   ("fallsN", "u8", 1, xs["fallsN"]), ("fallsH", "u8", 1, xs["fallsH"])):
        arrays.append((kname, cat(vs, DT[kind])))
        fields.append({"k": kname, "kind": kind, "scale": scale, "add": 0})
    for m in models:
        arrays.append((f"m:{m}", cat(mcols[m][0], "<u2")))
        fields.append({"k": f"m:{m}", "kind": "u16", "scale": 0.01, "add": 0})
        arrays.append((f"mr:{m}", cat(mcols[m][1], "u1")))
        fields.append({"k": f"mr:{m}", "kind": "u8", "scale": 1, "add": 0})
    zarr = np.concatenate([zz.reshape(-1, nf) for zz in zrows]).ravel() if zrows else np.zeros(0, np.int8)
    darr = np.concatenate(deltas).astype("<i2").ravel() if deltas else np.zeros(0, "<i2")
    arrays += [("z", zarr), ("count", cat(cnt, "<u2")), ("first", np.concatenate(first).ravel() if first
                                                                   else np.zeros(0, "<i4")), ("delta", darr)]
    # LINZ lines: the region-file layout plus the line key [region, line] (pieces of one line share it) and dir
    lnames: dict[str, int] = {}
    types = ["river_cl", "canal_cl"]
    lines = []
    for tname, name, sid, lid, d, piece in linz:
        ni = -1
        if name:
            ni = lnames.setdefault(name, len(lnames))
        lines.append([types.index(tname) if tname in types else 0, ni, sid, flat_steps(piece), lid, d])
    anames: dict[str, int] = {}
    aosm: list[str] = []
    classes = ["road", "track", "foot", "restricted"]
    alines = []
    for cls, name, major, osm, piece in acc:
        ni = anames.setdefault(name, len(anames)) if name else -1
        oi = -1
        if osm:
            oi = len(aosm)
            aosm.append(osm)
        alines.append([classes.index(cls) if cls in classes else 0, ni, major, oi, flat_steps(piece)])
    header = {"v": 1, "format": FORMAT, "kind": "tile", "z": z, "x": x, "y": y, "n": nreach,
              "regions": [entries[k]["id"] for k in rids], "fields": fields, "nf": nf,
              "zscale": regions[rids[0]].zscale if rids else 0.1, "ndelta": int(len(darr) // 2), "scale": Q,
              "linz": {"names": list(lnames), "types": types, "q": Q, "lines": lines},
              "access": {"classes": classes, "names": list(anames), "osm": aosm, "q": Q, "lines": alines}}
    data, header = pack_file(MAGIC["tile"], header, arrays)
    return header, data, box


def _overview_file(parts, regions, reach_tile, tid, models):
    """The national overview: (unzipped bytes, header)."""
    rk, ri, t, w, cnt, start, deltas = [], [], [], [], [], [], []
    sc = {m: [] for m in models}
    prev = np.zeros(2, np.int64)
    for k, order, simp in parts:
        R = regions[k]
        tx, ty = reach_tile[k]
        for i, p in zip(order, simp, strict=True):
            if len(p) < 2:
                p = np.vstack([p, p])
            rk.append(k)
            ri.append(i)
            t.append(tid[(int(tx[i]), int(ty[i]))])
            w.append(int(round(255 * min(1.0, max(0.0, math.log10(max(R.a[i], 1.0)) / 3.5)))))
            cnt.append(min(len(p), 255))
            p = p[:255]
            start.append(p[0] - prev)
            deltas.append(np.diff(p, axis=0))
            prev = p[-1]
            for m in models:
                b = R.models.get(m)
                sc[m].append(255 if b is None else int(round(np.frombuffer(b, "<u2", R.n, 0)[i] / 100)))
    n = len(rk)
    d = np.concatenate(deltas) if deltas else np.zeros((0, 2), np.int64)
    if len(d) and np.abs(d).max() > 32767:
        raise ValueError("overview vertex step too long for int16")
    arrays = [("rk", np.asarray(rk, "u1")), ("ri", np.asarray(ri, "<i4")), ("t", np.asarray(t, "<u2")),
              ("w", np.asarray(w, "u1")), ("count", np.asarray(cnt, "u1")),
              ("start", np.asarray(start, "<i4").reshape(-1)), ("delta", d.astype("<i2").reshape(-1))]
    for m in models:
        arrays.append((f"s:{m}", np.asarray(sc[m], "u1")))
    header = {"v": 1, "format": FORMAT, "kind": "overview", "n": n, "models": models, "scale": Q, "ndelta": int(len(d))}
    return pack_file(MAGIC["overview"], header, arrays)
