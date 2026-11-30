"""Spread drops: falls the 1 m DEM spreads over 20-50 m (rf-lxa.9, ``docs/step-rule.md``).

The tile job's step rule (``lidarpipe.profile_steps``: >= 1 m in a 4 m window, 1 m above the 100 m gradient) misses
falls whose face the lowest-cell profile smears into a ramp: Tutea Falls (7 m, Kaituna) is a 5.2 m drop over ~35 m,
at most 0.8 m in any 4 m. The second rule (``lidarpipe.spread_drops``: >= 3 m over 20-50 m, at least 3 times what
the 200 m background gradient predicts) is run here on the tiles' **stored** 1 m profiles (``profiles.arrow``,
``lidarspec.PROFILE_STORE``): no re-read of the DEM (user decision 10).

Per tile (``tile_pass``): the profiles are decoded and chained per link (a tile's core reaches of one link, in
order, where each drains into the next), both rules run on each chain, each drop goes to the reach holding its
middle, and its position comes from the stored reach line (``station_xy``: the 1 m stations are every metre of
20 m-smoothed distance; median 2 m from the tile job's own positions). ``build`` runs every tile (``WORKERS``
processes, 2-3 min, < 1 GB each) and writes, in the national root:

- ``spread.arrow`` (``SPREAD_STORE``): one row per spread drop, every kind, with ``new`` (the step rule holds less
  than half of it) and ``step_h`` (the bed steps inside it);
- ``falls1m.parquet`` (key ``gid``; ``SIDE_COLS``): per reach ``spread_n``, ``spread_max_m`` (bed spread drops the
  step rule misses) and ``falls3_n``, ``falls3_max_m`` (drops of 3 m or more of either rule), which ``ml.ml_table``
  joins (``join``) for the ML features of group ``steps1m``;
- ``analysis/steprule/summary.json``: the evaluation below.

Evaluation (``evaluate``): OSM waterfalls (``<root>/waterfalls.gpkg``, kind ``waterfall``) within 30 m of a reach
line, and the guide markers of ``labels/guide_research.json`` (rapids, a waterfall, a portage) and the spots of
``labels/not_runnable.toml``: the share with a drop of the old rule, the new rule or either within ``HIT_M`` of the
drop's extent; and false-positive proxies: drops per km of channel by 200 m background gradient (a drop in channel
otherwise flatter than 5 m/km is mostly a weir, a dam or a survey artefact), drops on flattened or planar water
(kinds riser and planar), and the chance level: the share of random points along the channels with a drop within
``HIT_M``. ``sweep`` runs the same on a grid of rule settings (the tuning in the doc).
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd

from . import lidarpipe as P
from .regions import REPO_ROOT

SPREAD_FILE = "spread.arrow"
SIDE_TABLE = "falls1m.parquet"
SIDE_COLS = ("spread_n", "spread_max_m", "falls3_n", "falls3_max_m")
ANALYSIS = Path("analysis") / "steprule"
WORKERS = 3
HIT_M = 20.0             # a mapped fall is found when a drop's extent is this close
ON_REACH_M = 30.0        # ... and counted when a reach line is this close
NEAR_M = 120.0           # points this far outside a tile's core are looked at from it too
NAMED = ("Tutea Falls", "McLaren Falls", "Ōkere Falls", "Trout Pool Falls", "Wairere Falls", "Kakahi Falls",
         "Marshalls Falls", "Price Falls")   # mapped falls listed one by one in the summary
GRAD_BINS = (0.005, 0.02, 0.05, 0.1)   # 200 m gradient classes (m/m): < 5, 5-20, 20-50, 50-100, >= 100 m/km
KINDS = {P.STEP_BED: "bed", P.STEP_RISER: "riser", P.STEP_PLANAR: "planar", P.STEP_COARSE: "coarse"}
SPREAD_STORE = {
    "file": f"<root>/{SPREAD_FILE} (Feather v2, zstd 9; one row per spread drop, every kind)",
    "columns": [("gid", "int64", "reach holding the drop's middle"), ("s0", "float32", "m from the reach top"),
                ("x_cm", "int64", "NZTM x of the drop's middle, cm"), ("y_cm", "int64", "NZTM y, cm"),
                ("h", "float32", "drop of its window, m"), ("h_excess", "float32", "m above the background gradient"),
                ("len", "float32", "extent (central 90 % of the drop), m"), ("win", "float32", "window, m"),
                ("bg", "float32", "background gradient over 200 m without the drop, m/m"),
                ("slope_max", "float32", "steepest 4 m, m/m"), ("z_top", "float32", "height at the window's top, m"),
                ("kind", "uint8", "lidarpipe.STEP_*"), ("step_h", "float32", "bed steps (step rule) inside, m"),
                ("new", "bool", "the step rule holds less than half of the drop")],
    "definition": "lidarpipe.spread_drops on each link's stored profile (lidarpipe.SPREAD: windows 20-50 m every "
                  "5 m, drop >= 3 m and >= 3 x the 200 m background gradient's, greedy by excess)",
}


# ---------------------------------------------------------------------------------------------- stored profiles
def load_tile(tile_dir: Path):
    """A tile's core reaches in the order of its stored profiles (``gid``, ``seg_id``, ``link``, ``down_seg``,
    ``length_m``, ``area_tile_km2``, the line), the decoded stations (``lidarpipe.decode_profiles``), stations per
    reach and the chain of each reach: consecutive reaches of one link where each drains into the next (a link that
    leaves the core and comes back is two chains)."""
    import pyarrow.feather as pf
    import pyogrio

    g = pyogrio.read_dataframe(tile_dir / "segments_core.gpkg",
                               columns=["gid", "seg_id", "link", "down_seg", "length_m", "area_tile_km2"])
    t = pf.read_table(tile_dir / "profiles.arrow").to_pydict()
    dec = P.decode_profiles(t)
    gid = np.asarray(t["gid"], np.int64)
    n = np.asarray(t["n"], np.int64)
    g = g.set_index("gid").loc[gid].reset_index()
    seg, lk, dn = g["seg_id"].to_numpy(), g["link"].to_numpy(), g["down_seg"].to_numpy()
    brk = np.r_[True, (lk[1:] != lk[:-1]) | (dn[:-1] != seg[1:])] if len(g) else np.zeros(0, bool)
    return g, dec, n, np.cumsum(brk) - 1


def chains(dec: dict, n: np.ndarray, chain: np.ndarray):
    """Per chain: (first reach row, z (float64), w, reach row of each station, station of each reach's top)."""
    if not len(n):
        return
    off = np.r_[0, np.cumsum(n)]
    cut = np.flatnonzero(np.r_[True, chain[1:] != chain[:-1], True])
    for a, b in zip(cut[:-1], cut[1:], strict=True):
        s0, s1 = off[a], off[b]
        yield (int(a), dec["z"][s0:s1].astype(np.float64), dec["w"][s0:s1], np.repeat(np.arange(a, b), n[a:b]),
               off[a:b] - s0)


def station_xy(line, length_m: float, s) -> np.ndarray:
    """NZTM position of the stations ``s`` (m of 20 m-smoothed distance from the reach top, as the tile job places
    them) on a stored reach line (the 2 m cell path simplified at 1 m): the line densified to 2 m, its distance
    smoothed as ``lidarpipe.smooth_distance`` and scaled to ``length_m``, then interpolated."""
    xy = np.asarray(line.coords)[:, :2]
    cum = np.r_[0.0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
    s = np.asarray(s, float)
    if cum[-1] <= 0:
        return np.repeat(xy[:1], len(s), axis=0)
    u = np.linspace(0.0, cum[-1], max(2, int(np.ceil(cum[-1] / 2.0)) + 1))
    d = np.column_stack([np.interp(u, cum, xy[:, 0]), np.interp(u, cum, xy[:, 1])])
    sm = P.smooth_distance(d, 20.0, 2.0)
    sm = sm * (length_m / sm[-1]) if sm[-1] > 0 and length_m > 0 else u
    return np.column_stack([np.interp(s, sm, d[:, 0]), np.interp(s, sm, d[:, 1])])


def _bg200(c: np.ndarray, a: int, b: int, ht: int = 100) -> float:
    """Background gradient (per station) over ``2 ht`` stations around ``a``-``b``, its own drop left out."""
    n = len(c)
    lo, hi = max((a + b - 2 * ht) // 2, 0), min((a + b + 2 * ht + 1) // 2, n - 1)
    span = hi - lo - (b - a)
    if span >= 20:
        return max((c[hi] - c[lo] - (c[b] - c[a])) / span, 0.0)
    return (c[hi] - c[lo]) / max(hi - lo, 1)


# ---------------------------------------------------------------------------------------------- one tile
ROW_COLS = ["rule", "r0", "s0", "rm", "sm", "r1", "s1", "s_top", "h", "len", "bg", "kind", "new", "step_h", "win",
            "h_excess", "slope_max", "z_top"]


def _row(rule: int, d: dict, own: np.ndarray, s_in: np.ndarray, bg: float, new: bool, step_h: float) -> tuple:
    """One drop (a ``profile_steps`` or ``spread_drops`` dict) as a ``ROW_COLS`` row: reach row and station of its
    top (``i0``), middle and bottom (``i1``) from the chain's ``own`` and ``s_in``."""
    a, b = d["i0"], d["i1"]
    m = (a + b) // 2
    return (rule, own[a], s_in[a], own[m], s_in[m], own[b], s_in[b], s_in[m] - (m - a), d["h"], b - a, bg, d["kind"],
            new, step_h, d.get("win", np.nan), d["h_excess"], d["slope_max"], d["z_top"])


def tile_pass(tile_dir: Path, rules: list[dict] | None = None, points: np.ndarray | None = None,
              chance_per_km: float = 1.0) -> dict:
    """Both rules on every chain of a tile's stored profiles. ``rules``: settings for ``spread_drops`` (default:
    ``lidarpipe.SPREAD`` alone). Returns ``drops`` (one row per drop: ``rule`` -1 for the step rule, else the index
    in ``rules``; ``ROW_COLS``: reach row and station of its top, middle and bottom, ``s_top`` (its top from the top
    of the middle's reach, as ``steps.arrow`` ``s0``), ``h``, ``bg``, ``kind``, ``new``, ``step_h``, and the
    positions), ``reaches`` (the reach frame), ``km`` and ``km_by_grad`` (channel km by 200 m gradient class) and,
    with ``points`` (rows ``id, x, y``), the distance of each point to the nearest reach line and to each rule's
    nearest drop (``dist``), and the chance hits of random points (``chance``)."""
    import shapely
    from scipy.spatial import cKDTree

    rules = rules if rules is not None else [dict(P.SPREAD)]
    g, dec, n, chain = load_tile(Path(tile_dir))
    import pyogrio

    lines = pyogrio.read_dataframe(Path(tile_dir) / "segments_core.gpkg", columns=["gid"])
    pos = pd.Series(np.arange(len(lines)), index=lines["gid"].to_numpy())
    geom = lines.geometry.values[pos.reindex(g["gid"].to_numpy()).to_numpy()] if len(g) else lines.geometry.values
    L = g["length_m"].to_numpy(float)
    rows, km_cls = [], np.zeros(len(GRAD_BINS) + 1)
    for first, z, w, own, starts in chains(dec, n, chain):
        zf = P._ffill(P.running_min(P._ffill(z)))
        if len(zf) < 2 or not np.isfinite(zf).all():
            continue
        c = np.r_[0.0, np.cumsum(np.maximum(zf[:-1] - zf[1:], 0.0))]
        i = np.arange(len(c))
        lo, hi = np.maximum(i - 100, 0), np.minimum(i + 100, len(c) - 1)
        km_cls += np.bincount(np.searchsorted(GRAD_BINS, (c[hi] - c[lo]) / np.maximum(hi - lo, 1), side="right"),
                              minlength=len(GRAD_BINS) + 1) / 1000.0
        s_in = np.arange(len(c)) - starts[own - first]
        steps = P.profile_steps(z, w)
        bed = [s for s in steps if s["kind"] == P.STEP_BED]
        mids = np.array([(s["i0"] + s["i1"]) / 2 for s in bed], float)
        hs = np.array([s["h"] for s in bed], float)

        for s in steps:
            rows.append(_row(-1, s, own, s_in, _bg200(c, s["i0"], s["i1"]), True,
                             s["h"] if s["kind"] == P.STEP_BED else 0.0))
        for k, rule in enumerate(rules):
            sp = P.spread_drops(z, w, **rule)
            for d, new in zip(sp, P.spread_new(sp, steps), strict=True):
                inside = (mids >= d["i0"]) & (mids <= d["i1"])
                rows.append(_row(k, d, own, s_in, d["bg"], new, float(hs[inside].sum())))
    D = pd.DataFrame(rows, columns=ROW_COLS)
    D = D.astype({"rule": np.int16, "r0": np.int64, "rm": np.int64, "r1": np.int64, "kind": np.uint8, "new": bool,
                  "s0": float, "sm": float, "s1": float, "h": float, "len": float, "bg": float, "step_h": float})
    for q in ("0", "m", "1"):
        x, y = np.full(len(D), np.nan), np.full(len(D), np.nan)
        for r, idx in D.groupby("r" + q).indices.items():
            xy = station_xy(geom[r], L[r], D["s" + q].to_numpy()[idx])
            x[idx], y[idx] = xy[:, 0], xy[:, 1]
        D["x" + q], D["y" + q] = x, y
    D["gid"] = g["gid"].to_numpy()[D["rm"].to_numpy()] if len(D) else np.zeros(0, np.int64)
    out = {"drops": D, "reaches": g, "km": float(n.sum() / 1000.0), "km_by_grad": km_cls}
    if points is None:
        return out

    def samples(f: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
        """Points every ~1/12 of the two halves of each drop's extent (top-middle-bottom): (xy, drop row)."""
        t = np.linspace(0.0, 1.0, 13)
        parts = [np.stack([f[f"x{a}"].to_numpy()[:, None] + t * (f[f"x{b}"] - f[f"x{a}"]).to_numpy()[:, None],
                           f[f"y{a}"].to_numpy()[:, None] + t * (f[f"y{b}"] - f[f"y{a}"]).to_numpy()[:, None]],
                          axis=-1).reshape(-1, 2) for a, b in (("0", "m"), ("m", "1"))]
        owner = np.tile(np.repeat(np.arange(len(f)), len(t)), 2)
        return np.vstack(parts), owner

    lens = np.array([ln.length for ln in lines.geometry.values], float)
    pts = np.asarray(points, float).reshape(-1, 3)
    dist = {}
    if len(pts) and len(lines):
        samp = [shapely.get_coordinates(shapely.line_interpolate_point(ln, np.minimum(np.arange(0, ln.length + 2, 4.0),
                                                                                       ln.length)))
                for ln in lines.geometry.values]
        dist["reach"] = cKDTree(np.vstack(samp)).query(pts[:, 1:])[0]
    rng = np.random.default_rng(int(Path(tile_dir).name[1:3]) * 100 + int(Path(tile_dir).name[4:6]))
    chance = {}
    rp = np.zeros((0, 2))
    if len(lines) and lens.sum() > 0:
        m = max(1, int(round(lens.sum() / 1000.0 * chance_per_km)))
        pick = rng.choice(len(lines), size=m, p=lens / lens.sum())
        rp = shapely.get_coordinates(shapely.line_interpolate_point(lines.geometry.values[pick],
                                                                    rng.random(m) * lens[pick]))
    # the step rule (-1), each spread rule (k) and its new bed drops only ("<k>n": what it adds to the step rule)
    sets = {-1: D["rule"] == -1}
    for k in range(len(rules)):
        sets[k] = D["rule"] == k
        sets[f"{k}n"] = (D["rule"] == k) & D["new"] & (D["kind"] == P.STEP_BED)
    rd = {}
    for key, m in sets.items():
        f = D[m]
        if not len(f):
            if len(pts):
                dist[key] = (np.full(len(pts), np.inf), np.full(len(pts), -1))
            rd[key] = np.full(len(rp), np.inf)
            continue
        xy, owner = samples(f)
        tree = cKDTree(xy)
        if len(pts):
            dd, kk = tree.query(pts[:, 1:])
            dist[key] = (dd, f.index.to_numpy()[owner[kk]])
        rd[key] = tree.query(rp)[0] if len(rp) else np.zeros(0)
    for key, d in rd.items():
        chance[key] = int((d <= HIT_M).sum())
        if key != -1 and not str(key).endswith("n"):
            chance[f"{key}u"] = int((np.minimum(d, rd[-1]) <= HIT_M).sum())   # either rule
    out.update(dist=dist, chance=chance, chance_n=len(rp), point_ids=pts[:, 0].astype(np.int64))
    return out


# ---------------------------------------------------------------------------------------------- points
def points(root: Path) -> pd.DataFrame:
    """The points the rules are scored on: OSM waterfalls and rapids (``<root>/waterfalls.gpkg``), the rapid,
    waterfall and portage markers of the guide research (``labels/guide_research.json``) and the no-go spots
    (``labels/not_runnable.toml``): ``id``, ``x``, ``y`` (working CRS), ``kind``, ``name``, ``height_m``."""
    import tomllib

    import geopandas as gpd
    from pyproj import Transformer

    from . import country

    rows = []
    wp = Path(root) / "waterfalls.gpkg"
    if wp.exists():
        w = gpd.read_file(wp).to_crs(country.crs())
        rows += [(i, p.x, p.y, k, nm or "", h) for i, (p, k, nm, h) in
                 enumerate(zip(w.geometry, w["kind"], w["name"], w["height_m"], strict=True))]
    tr = Transformer.from_crs("EPSG:4326", country.crs(), always_xy=True)
    j = 1_000_000
    gp = REPO_ROOT / "labels" / "guide_research.json"
    for s in json.loads(gp.read_text())["sections"] if gp.exists() else []:
        for m in s.get("riverguide_markers") or []:
            if m.get("category") in ("Rapid", "Waterfall", "Portage") and m.get("coords"):
                x, y = tr.transform(m["coords"][1], m["coords"][0])
                rows.append((j, x, y, f"guide_{m['category'].lower()}", m.get("name") or "", np.nan))
                j += 1
    nr = REPO_ROOT / "labels" / "not_runnable.toml"
    for s in tomllib.loads(nr.read_text()).get("section", []) if nr.exists() else []:
        for p in sorted({tuple(s["put_in"]), tuple(s["take_out"])}):
            x, y = tr.transform(*p)
            rows.append((j, x, y, "nogo", s.get("name", ""), np.nan))
            j += 1
    return pd.DataFrame(rows, columns=["id", "x", "y", "kind", "name", "height_m"])


def _tile_core(tid: str) -> tuple[float, float, float, float]:
    from . import nz

    q = nz.Tile.parse(tid)
    return q.core


def _job(args):
    tid, tile_dir, rules, pts, keep = args
    t0 = time.time()
    r = tile_pass(Path(tile_dir), rules, pts)
    D = r.pop("drops")
    g = r.pop("reaches")
    r["tid"], r["seconds"] = tid, round(time.time() - t0, 2)
    # per rule: counts by kind, bed drops by background gradient class, heights
    agg = {}
    for rule, f in D.groupby("rule"):
        bed = f[f["kind"] == P.STEP_BED]
        agg[int(rule)] = {"n": int(len(f)), "by_kind": np.bincount(f["kind"], minlength=4).tolist(),
                          "bed": int(len(bed)), "bed_new": int(bed["new"].sum()),
                          "bed_by_grad": np.bincount(np.searchsorted(GRAD_BINS, bed["bg"], side="right"),
                                                     minlength=len(GRAD_BINS) + 1).tolist()}
    r["agg"] = agg
    if keep:
        r["drops"], r["reaches"] = D, g[["gid"]]
    return r


# ---------------------------------------------------------------------------------------------- national
def run_tiles(root: Path, rules: list[dict], tiles: list[str] | None = None, keep: bool = False,
              workers: int = WORKERS, log=print) -> tuple[list[dict], pd.DataFrame]:
    """``tile_pass`` on every done tile of ``root`` (or ``tiles``) in ``workers`` processes, with the points near each
    tile's core. Returns the per-tile results and the points."""
    from multiprocessing import get_context

    root = Path(root)
    tdir = root / "tiles"
    tids = sorted(tiles or [p.name for p in tdir.iterdir() if (p / "profiles.arrow").exists()])
    pts = points(root)
    jobs = []
    for t in tids:
        x0, y0, x1, y1 = _tile_core(t)
        m = ((pts.x >= x0 - NEAR_M) & (pts.x < x1 + NEAR_M) & (pts.y >= y0 - NEAR_M) & (pts.y < y1 + NEAR_M))
        jobs.append((t, str(tdir / t), rules, pts.loc[m, ["id", "x", "y"]].to_numpy(float), keep))
    t0 = time.time()
    out = []
    pool = get_context("fork").Pool(workers) if workers > 1 else None
    try:
        it = pool.imap_unordered(_job, jobs, chunksize=1) if pool else map(_job, jobs)
        for k, r in enumerate(it):
            out.append(r)
            if (k + 1) % 50 == 0 or k + 1 == len(jobs):
                log(f"steprule: {k + 1}/{len(jobs)} tiles ({time.time() - t0:.0f} s)")
    finally:
        if pool:
            pool.close()
            pool.join()
    out.sort(key=lambda r: r["tid"])   # tile order, so the written tables do not depend on which process ended first
    return out, pts


def evaluate(results: list[dict], pts: pd.DataFrame, rules: list[dict], tiles: list[str] | None = None,
             hit_m: float = HIT_M) -> dict:
    """Hit rates and false-positive proxies of the step rule (-1) and each spread rule (and their union with the step
    rule) over ``results`` (or the tiles ``tiles`` of them). Point sets: OSM waterfalls (``waterfall``), OSM rapids
    (``rapids``), the guide markers and no-go spots (``guide``)."""
    sel = [r for r in results if tiles is None or r["tid"] in tiles]
    ids = pts["id"].to_numpy()
    reach = {}
    keys = [-1, *range(len(rules)), *(f"{k}n" for k in range(len(rules)))]
    best = {k: {} for k in keys}
    for r in sel:
        if "reach" not in r["dist"]:
            continue
        pid = r["point_ids"]
        for p, d in zip(pid, r["dist"]["reach"], strict=True):
            reach[p] = min(reach.get(p, np.inf), float(d))
        for k in best:
            dd, _ = r["dist"][k]
            for p, d in zip(pid, dd, strict=True):
                best[k][p] = min(best[k].get(p, np.inf), float(d))
    km = float(sum(r["km"] for r in sel))
    kmg = np.sum([r["km_by_grad"] for r in sel], axis=0) if sel else np.zeros(len(GRAD_BINS) + 1)
    chn = sum(r["chance_n"] for r in sel)
    kinds = {"waterfall": ("waterfall",), "rapids": ("rapids",),
             "guide": ("guide_rapid", "guide_waterfall", "guide_portage", "nogo")}
    if tiles is not None:   # the points in these tiles' cores only
        inside = np.zeros(len(pts), bool)
        for t in tiles:
            x0, y0, x1, y1 = _tile_core(t)
            inside |= ((pts["x"] >= x0) & (pts["x"] < x1) & (pts["y"] >= y0) & (pts["y"] < y1)).to_numpy()
        keep = set(ids[inside])
        reach = {p: d for p, d in reach.items() if p in keep}
    kind_of = dict(zip(ids, pts["kind"], strict=True))
    kind_of_name = dict(zip(ids, pts["name"].fillna("").astype(str), strict=True))
    named = set(pts.loc[pts["name"].fillna("").astype(str).isin(NAMED), "id"])
    out = {"tiles": len(sel), "km": round(km, 1), "hit_m": hit_m, "on_reach_m": ON_REACH_M,
           "km_by_grad": [round(float(k), 1) for k in kmg], "grad_bins_m_per_km": [1000 * b for b in GRAD_BINS],
           "points": {}, "rules": {}}
    for name, ks in kinds.items():
        on = [p for p, d in reach.items() if kind_of.get(p) in ks and d <= ON_REACH_M]
        allp = [p for p in reach if kind_of.get(p) in ks]
        e = {"points": len(allp), "on_reach": len(on)}
        for k in best:
            hit = [p for p in on if best[k].get(p, np.inf) <= hit_m]
            e[str(k)] = {"hit": len(hit), "rate": round(len(hit) / len(on), 3) if on else None}
            if isinstance(k, int) and k >= 0:
                u = [p for p in on if min(best[-1].get(p, np.inf), best[k].get(p, np.inf)) <= hit_m]
                e[f"{k}_union"] = {"hit": len(u), "rate": round(len(u) / len(on), 3) if on else None}
        e["named"] = {f"{kind_of_name[p]} #{p}": {"reach_m": round(reach[p], 1),
                                                   **{str(k): round(best[k].get(p, np.inf), 1) for k in best}}
                      for p in on if p in named}
        out["points"][name] = e
    for k in [-1, *range(len(rules))]:
        ag = [r["agg"].get(k) for r in sel if r["agg"].get(k)]
        n = sum(a["n"] for a in ag)
        bk = np.sum([a["by_kind"] for a in ag], axis=0) if ag else np.zeros(4)
        bg = np.sum([a["bed_by_grad"] for a in ag], axis=0) if ag else np.zeros(len(GRAD_BINS) + 1)
        bed = sum(a["bed"] for a in ag)
        out["rules"][str(k)] = {
            "settings": "step rule (profile_steps)" if k < 0 else rules[k], "drops": int(n),
            "by_kind": {KINDS[i]: int(v) for i, v in enumerate(bk)}, "bed": int(bed),
            "bed_new": int(sum(a["bed_new"] for a in ag)),
            "bed_per_km": round(bed / km, 3) if km else None,
            "water_share": round(float((bk[P.STEP_RISER] + bk[P.STEP_PLANAR]) / max(n, 1)), 4),
            "bed_per_km_by_grad": [round(float(b / k_), 3) if k_ > 0 else None for b, k_ in zip(bg, kmg, strict=True)],
            "chance": round(sum(r["chance"].get(k, 0) for r in sel) / chn, 4) if chn else None}
        if k >= 0 and chn:
            out["rules"][str(k)] |= {
                "chance_new": round(sum(r["chance"].get(f"{k}n", 0) for r in sel) / chn, 4),
                "chance_union": round(sum(r["chance"].get(f"{k}u", 0) for r in sel) / chn, 4)}
    return out


def build(root: Path | None = None, workers: int = WORKERS, analysis_dir: Path | None = None, log=print) -> dict:
    """The spread drops of every tile of ``root`` (default the national root) with ``lidarpipe.SPREAD``: writes
    ``<root>/spread.arrow``, ``<root>/falls1m.parquet`` and ``<analysis_dir>/summary.json`` (default
    ``<root>/analysis/steprule``). Returns the summary."""
    from .national import nz_dir
    from .nz1m import write_arrow

    t0 = time.time()
    root = Path(root or nz_dir())
    rules = [dict(P.SPREAD)]
    res, pts = run_tiles(root, rules, keep=True, workers=workers, log=log)
    D = pd.concat([r["drops"] for r in res], ignore_index=True)
    G = pd.concat([r["reaches"] for r in res], ignore_index=True)
    # per reach: the step rule's bed steps of 3 m or more and the spread drops the step rule misses
    st = D[(D["rule"] < 0) & (D["kind"] == P.STEP_BED)]
    sp = D[D["rule"] == 0]
    spn = sp[(sp["kind"] == P.STEP_BED) & sp["new"]]
    f3 = pd.concat([st.loc[st["h"] >= P.FALLS_MIN_M, ["gid", "h"]], spn[["gid", "h"]]])
    side = pd.DataFrame({"gid": G["gid"].to_numpy(np.int64)}).drop_duplicates("gid").set_index("gid")
    side["spread_n"] = spn.groupby("gid").size().reindex(side.index).fillna(0).astype(np.int16)
    side["spread_max_m"] = spn.groupby("gid")["h"].max().reindex(side.index).fillna(0.0).astype(np.float32)
    side["falls3_n"] = f3.groupby("gid").size().reindex(side.index).fillna(0).astype(np.int16)
    side["falls3_max_m"] = f3.groupby("gid")["h"].max().reindex(side.index).fillna(0.0).astype(np.float32)
    side = side.reset_index()
    side.to_parquet(root / SIDE_TABLE, index=False)
    write_arrow(root / SPREAD_FILE, {
        "gid": sp["gid"].to_numpy(np.int64), "s0": sp["s_top"].to_numpy(np.float32),   # from the top of that reach
        "x_cm": np.round(sp["xm"].to_numpy() * 100).astype(np.int64),
        "y_cm": np.round(sp["ym"].to_numpy() * 100).astype(np.int64),
        **{k: sp[k].to_numpy(np.float32) for k in ("h", "h_excess", "len", "win", "bg", "slope_max", "z_top")},
        "kind": sp["kind"].to_numpy(np.uint8), "step_h": sp["step_h"].to_numpy(np.float32),
        "new": sp["new"].to_numpy(bool)})
    summ = evaluate(res, pts, rules)
    summ.update(created=time.strftime("%Y-%m-%dT%H:%M"), root=str(root), seconds=round(time.time() - t0, 1),
                settings=dict(P.SPREAD), reaches=int(len(side)),
                with_spread=int((side["spread_n"] > 0).sum()), with_falls3=int((side["falls3_n"] > 0).sum()),
                test_tiles={t: evaluate(res, pts, rules, tiles=[t]) for t in ("q11y15", "q24y33", "q25y32")
                            if any(r["tid"] == t for r in res)})
    ad = Path(analysis_dir or root / ANALYSIS)
    ad.mkdir(parents=True, exist_ok=True)
    (ad / "summary.json").write_text(json.dumps(summ, indent=1, default=float) + "\n")
    log(f"steprule: {len(sp)} spread drops ({int(spn.shape[0])} bed, new), {summ['with_spread']} reaches with one, "
        f"{summ['with_falls3']} with a drop of 3 m or more -> {root / SIDE_TABLE}, {root / SPREAD_FILE} "
        f"({time.time() - t0:.0f} s)")
    return summ


def sweep(grid: list[dict], root: Path | None = None, workers: int = WORKERS, out: Path | None = None,
          log=print) -> dict:
    """``evaluate`` for every rule setting of ``grid`` (each a ``spread_drops`` keyword set) on every tile, nationally
    and on the three test tiles: the tuning table of ``docs/step-rule.md``. Nothing but ``out`` (default
    ``<root>/analysis/steprule/sweep.json``) is written."""
    from .national import nz_dir

    root = Path(root or nz_dir())
    res, pts = run_tiles(root, grid, workers=workers, log=log)
    summ = {"created": time.strftime("%Y-%m-%dT%H:%M"), "grid": grid, "national": evaluate(res, pts, grid),
            "test_tiles": {t: evaluate(res, pts, grid, tiles=[t]) for t in ("q11y15", "q24y33", "q25y32")},
            "hit_40m": evaluate(res, pts, grid, hit_m=40.0)}
    p = Path(out or root / ANALYSIS / "sweep.json")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(summ, indent=1, default=float) + "\n")
    log(f"steprule: sweep of {len(grid)} settings -> {p}")
    return summ


def join(t: pd.DataFrame, path: Path | None = None, log=print) -> pd.DataFrame:
    """``t`` with the side table's columns (``SIDE_COLS``) joined by ``gid`` (0 for a reach not in it: no profile)."""
    from .national import nz_dir

    p = Path(path or nz_dir() / SIDE_TABLE)
    s = pd.read_parquet(p, columns=["gid", *SIDE_COLS]).drop_duplicates("gid").set_index("gid")
    j = s.reindex(t["gid"].to_numpy(np.int64))
    j.index = t.index
    miss = int(j["spread_n"].isna().sum())
    if miss:
        log(f"steprule: {miss} reaches of the table are not in {p} (no stored profile): 0")
    j = j.fillna(0).astype({"spread_n": np.int16, "falls3_n": np.int16, "spread_max_m": np.float32,
                            "falls3_max_m": np.float32})
    return pd.concat([t.drop(columns=[c for c in SIDE_COLS if c in t]), j], axis=1)


if __name__ == "__main__":     # pragma: no cover
    print(json.dumps(build(workers=int(os.environ.get("WORKERS", WORKERS))), indent=1, default=float)[:2000])


# ---------------------------------------------------------------------------------------------- the v7 experiment
V7_RECIPE = "gbm_xsec_geo3"
TIDY_DROP = ("bed_consolidated", "bed_karst")   # zero gain in v6 (docs/geology-rf-lith.md 4.4)
SPEC_IDS = ("gbm_xsec_geo2", "gbm_xsec_geo2t", V7_RECIPE, "gbm_xsec_geo3s")
CV_KEYS = ("auc", "auc_style", "auc_size", "auc_style_size", "recall_top10", "recall_top5")
HELD_KEYS = ("auc", "auc_style_matched", "auc_size_matched", "auc_style_size_matched", "recall_top10", "recall_top5")
HEADLINE = {"auc": "auc", "auc_style_matched": "auc_style", "auc_size_matched": "auc_size",
            "recall_top10": "recall_top10"}   # held-out key -> CV key: what v7 must beat v6 on


def specs(ids=None):
    """The experiment's recipes: (a) v6's ``gbm_xsec_geo2``; ``gbm_xsec_geo2t``, v6 without the zero-gain geology
    (``TIDY_DROP``); (b) ``gbm_xsec_geo3``, the v7 candidate: that plus the spread-drop features (``ml.STEPS1M``);
    ``gbm_xsec_geo3s``, a diagnostic: (b) plus the step rule's own fields (``ml.STEPS1M_OLD``)."""
    from . import ml

    v6 = ml.spec_by_id("gbm_xsec_geo2")
    tidy = [f for f in v6.features if f not in TIDY_DROP]
    out = [v6,
           ml.Spec("gbm_xsec_geo2t", "gbm", "LightGBM, v6 without bed_consolidated and bed_karst", tidy, ["rf_lith"],
                   description="Diagnostic: gbm_xsec_geo2 without the two geology inputs with no gain "
                               "(bed_consolidated, bed_karst)."),
           ml.Spec(V7_RECIPE, "gbm", "LightGBM, terrain + rf_lith geology + 1 m sections + spread drops",
                   tidy + ml.STEPS1M, ["rf_lith"],
                   description="gbm_xsec_geo2 without bed_consolidated and bed_karst (no gain), plus the drops of the "
                               "1 m long profile (rf-lxa.9, docs/step-rule.md): spread drops the step rule misses "
                               "(count, tallest) and drops of 3 m or more of either rule (count, tallest)."),
           ml.Spec("gbm_xsec_geo3s", "gbm", "LightGBM, v7 candidate + the step rule's fields",
                   tidy + ml.STEPS1M + ml.STEPS1M_OLD, ["rf_lith"],
                   description="Diagnostic: gbm_xsec_geo3 plus the step rule's bed steps (count, tallest).")]
    return [s for s in out if ids is None or s.id in ids]


def _paired(per: dict, a: str, b: str) -> dict:
    out = {}
    for k in CV_KEYS:
        d = per[a][k] - per[b][k]
        out[k] = {"mean": round(float(d.mean()), 4), "sd": round(float(d.std()), 4),
                  "better": int((d > 0).sum()), "repeats": len(d)}
    return out


def decide(res: dict, cand: str = V7_RECIPE, base: str = "gbm_xsec_geo2") -> dict:
    """The adoption rule: ``cand`` beats ``base`` on every headline metric (``HEADLINE``) of the held-out test (the
    card's own seed, ``ml.SEED``) and of the CV mean, and is better in most CV repeats (style-matched AUC) and most
    leave-one-region-out regions (style-matched AUC)."""
    c, b = res["specs"][cand], res["specs"][base]
    held = {}
    for k in HEADLINE:
        x, y = c["heldout"][k]["first"], b["heldout"][k]["first"]
        held[k] = (x, y, x > y)
    cv = {}
    for v in HEADLINE.values():
        x, y = c["cv"][v]["mean"], b["cv"][v]["mean"]
        cv[v] = (x, y, x > y)
    pr = c["cv_vs_v6"]["auc_style"]
    lo = {r["region"]: r["auc_style"] for r in b["loro"] if r.get("auc_style") is not None}
    lw = [r["region"] for r in c["loro"] if r.get("auc_style") is not None and r["region"] in lo
          and r["auc_style"] > lo[r["region"]]]
    ok = (all(v[2] for v in held.values()) and all(v[2] for v in cv.values()) and pr["better"] * 2 > pr["repeats"]
          and len(lw) * 2 > len(lo))
    return {"candidate": cand, "base": base, "heldout": held, "cv": cv,
            "cv_repeats_better": f"{pr['better']}/{pr['repeats']}", "loro_better": f"{len(lw)}/{len(lo)}",
            "loro_better_regions": lw, "adopt": bool(ok)}


def experiment(ids=None, repeats: int = 5, seeds: int = 5, split_name: str = "guides-v1", out_dir: Path | None = None,
               compact: Path | None = None, log=print) -> dict:
    """v6's evaluation, unchanged, for the recipes of ``specs(ids)``: grouped repeated 5-fold OOF CV and LORO
    (``ml.run_cv`` / ``run_loro``: the same folds, labels and LightGBM settings) and the held-out test of the split
    (``ml.train_card`` on its training rivers, ``models.evaluate`` on its 49 test rivers; ``seeds`` LightGBM seeds, the
    first the cards' own, so recipe ``gbm_xsec_geo2`` reproduces card v6). Nothing goes to the registry. Writes
    ``<out_dir>`` (``cv_results.json``, ``heldout.json``, ``oof.npz``; default ``data/analysis/steprule``) and the
    compact ``models/cv-1m/steprule.json`` with ``decide``'s verdict."""
    from . import ml
    from . import models as M

    t0 = time.time()
    out_dir = Path(out_dir or REPO_ROOT / "data" / "analysis" / "steprule")
    out_dir.mkdir(parents=True, exist_ok=True)
    t = ml.ml_table(log=log)
    if not all(c in t.columns for c in SIDE_COLS):
        raise SystemExit(f"no spread-drop columns: run `river-finder nz1m finish --steps spread` first ({SIDE_TABLE})")
    sp = specs(ids)
    L = ml.labels(t)
    log(f"labels: {int(L.pos.sum())} positive reaches ({len(set(L.river[L.pos]))} rivers), {int(L.bg.sum())} "
        f"background")
    res: dict = {"created": time.strftime("%Y-%m-%dT%H:%M"), "repeats": repeats, "folds": ml.FOLDS, "seed": ml.SEED,
                 "gbm_params": ml.GBM_PARAMS, "neg_sample": ml.NEG_SAMPLE, "split": split_name,
                 "spread_rule": dict(P.SPREAD), "specs": {}}
    cv = ml.run_cv(t, L, sp, repeats=repeats, log=log)
    loro = ml.run_loro(t, L, sp, log=log)
    full = ml.summarise(t, L, cv, loro, sp)
    st = ml.strata(t, L.bg)
    per = {s.id: {k: np.array([ml.metrics(cv["oof"][s.id][r], t, L, st, detail=False)[k] for r in range(repeats)])
                  for k in CV_KEYS} for s in sp}
    log(f"cv + loro done ({time.time() - t0:.0f} s)")
    mapped = M.map_sections(t, M.all_sections())
    split = M.load_split(split_name)
    held = {}
    for s in sp:
        runs = []
        for k in range(seeds):
            card, _ = ml.train_card(t, mapped, split, f"exp-{s.id}-{k}", s.title, s.description, spec=s,
                                    order=999, seed=ml.SEED + k)
            e = M.evaluate(card, t, mapped, split, "any")
            runs.append({"seed": ml.SEED + k, "booster_sha256": card["booster_sha256"],
                         **{m: e.get(m) for m in ("test_rivers", "test_reaches", *HELD_KEYS)},
                         "importance": card["importance"],
                         "rivers": [{k2: r[k2] for k2 in ("key", "median_pct", "median_pct_style_matched")}
                                    for r in e.get("rivers", [])]})
            log(f"held-out {s.id} seed {k}: auc {e.get('auc')} style {e.get('auc_style_matched')} size "
                f"{e.get('auc_size_matched')} recall@10 {e.get('recall_top10')} ({time.time() - t0:.0f} s)")
        held[s.id] = runs
    if M.card_path("v6").exists() and "gbm_xsec_geo2" in held:
        res["v6_reproduced"] = held["gbm_xsec_geo2"][0]["booster_sha256"] == M.load_card("v6")["booster_sha256"]
    for s in sp:
        m = next(x for x in full["models"] if x["id"] == s.id)
        hr = held[s.id]
        res["specs"][s.id] = {
            "title": s.title, "description": s.description, "features": s.features, "categorical": s.categorical,
            "cv": {k: {"mean": round(float(per[s.id][k].mean()), 4), "sd": round(float(per[s.id][k].std()), 4)}
                   for k in CV_KEYS},
            "cv_per_repeat": {k: [round(float(v), 4) for v in per[s.id][k]] for k in CV_KEYS},
            "cv_vs_v6": _paired(per, s.id, "gbm_xsec_geo2") if "gbm_xsec_geo2" in per else None,
            "loro": [{k: r[k] for k in ("region", "positives", "auc", "auc_style", "recall_top10")} for r in m["loro"]],
            "importance_cv": m["importance"],
            "heldout": {k: {"first": hr[0][k], "mean": round(float(np.mean([r[k] for r in hr])), 4),
                            "sd": round(float(np.std([r[k] for r in hr])), 4)} for k in HELD_KEYS},
            "heldout_rivers": hr[0]["test_rivers"],
            "importance_heldout": {k: round(float(np.mean([r["importance"][k] for r in hr])), 5)
                                   for k in hr[0]["importance"]},
        }
    if V7_RECIPE in res["specs"] and "gbm_xsec_geo2" in res["specs"]:
        res["decision"] = decide(res)
    res["seconds"] = round(time.time() - t0, 1)
    (out_dir / "cv_results.json").write_text(json.dumps(full, ensure_ascii=False, separators=(",", ":")) + "\n")
    (out_dir / "heldout.json").write_text(json.dumps(held, ensure_ascii=False, indent=1) + "\n")
    np.savez_compressed(out_dir / "oof.npz", **{f"cv_{k}": v for k, v in cv["oof"].items()},
                        **{f"loro_{k}": v for k, v in loro["scores"].items()})
    compact = Path(compact or M.MODELS_DIR / "cv-1m" / "steprule.json")
    compact.parent.mkdir(parents=True, exist_ok=True)
    compact.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n")
    log(f"steprule: experiment -> {compact}, {out_dir}; decision {res.get('decision', {}).get('adopt')} "
        f"({time.time() - t0:.0f} s)")
    return res


# the tuning grid of docs/step-rule.md (``sweep``): the chosen setting (lidarpipe.SPREAD) first
SWEEP = [{"min_h": 3.0, "ratio": 3.0}, {"min_h": 3.0, "ratio": 2.0}, {"min_h": 2.0, "ratio": 3.0},
         {"min_h": 3.0, "ratio": 3.0, "wins": (20.0, 80.0)}, {"min_h": 4.0, "ratio": 3.0}, {"min_h": 3.0, "ratio": 5.0}]
