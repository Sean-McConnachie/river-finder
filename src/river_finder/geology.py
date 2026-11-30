"""Cross-country lithology classes (``rf_lith``) of a national geology map, and the geology features built on them
(rf-hyg.14, ``docs/geology-rf-lith.md``).

The class set (``config/geology/rf_lith.csv``; ``docs/new-region/06-geology-channel.md`` section 3.2) is the same in
every country. Each national map gets a per-unit decision table (``config/geology/<country>_<map>.csv``;
``nz_gns.csv`` for the GNS 1:250k map) that maps its own legend fields to a class, an intact-strength band
``strength`` (ISRM 1981, 1-5; 0 no data), ``consolidated``, ``karst`` and ``glim_l1`` (GLiM first level). A model that
reads only these columns can score another country; the national legend stays out of it.

Per reach (the side table ``<root>/geology_rf.parquet``, key ``gid``; ``build``):

- ``rf_lith``, ``bed_strength``, ``bed_consolidated``, ``bed_karst``: the unit under the reach midpoint (as
  ``ml.add_geology``: the first polygon that holds it, ``X_none`` outside the map);
- ``wall_dist_m``, ``wall_strength``, ``wall_rf_lith``: for a midpoint that is not on a consolidated unit (cover,
  water, no data), the nearest consolidated unit within ``WALL_CAP_M`` (distance to its boundary); 0 m and the bed's
  own values on rock; the cap, 0 and ``X_none`` when none is within it;
- ``upstream_s4_frac`` (feature ``hard_up_s4``), ``upstream_karst_rf_frac`` (``karst_up_rf``) and
  ``upstream_cons_frac``: catchment shares. Each reach's local catchment is read from the 1 m rebuild's 10 m
  ``local_catchment_core.tif`` (gid of the reach each cell drains to first) with the map rasterised on the same
  grid, so the share is of area, as ``upstream_hard_frac`` of the tiles' 2 m pass; the local area on each class
  (``local_km2`` x the local cell share) is accumulated down the national network and divided by the accumulated
  ``local_km2``. ``upstream_hard10_frac`` does the same with the old ``hard_rock`` flag: a check of the method against
  the tiles' ``upstream_hard_frac``;
- ``up_lith_<k>``, ``up_lith_<k>_frac`` (``UP_COLS``, k = 1-3): the three ``rf_lith`` classes with the largest
  catchment shares, the same way (``upstream_classes``); not model inputs: the web app's river details
  (``webdata.write_geology``).

Adopted as card v6 (2026-11-29): the features (``FEATURES_RF``) are in ``ml.EXTRA`` and ``rf_lith`` in
``ml.CATEGORICAL``; ``ml.ml_table`` joins the side table (``ml.join_geology_rf``), recipe ``gbm_xsec_geo2`` is in
``ml.ZOO`` and ``nz1m finish`` builds the side table in its ``geology`` step. ``experiment`` ran the v5 recipe's
grouped CV and held-out test with the old and the new geology (``specs``, ``SPEC_IDS``).
"""

from __future__ import annotations

import json
import re
import time
import warnings
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from .regions import REPO_ROOT

GEOLOGY_DIR = REPO_ROOT / "config" / "geology"
CLASSES_PATH = GEOLOGY_DIR / "rf_lith.csv"
NZ_LOOKUP = GEOLOGY_DIR / "nz_gns.csv"
GLIM_L1 = ("su", "ss", "sm", "py", "sc", "ev", "mt", "pa", "pi", "pb", "va", "vi", "vb", "wb", "ig", "nd")
OUT_COLS = ("rf_lith", "strength", "consolidated", "karst", "glim_l1")
META_COLS = ("rule", "age_ge", "age_lt", "note")
NONE = "X_none"
STRONG = 4                   # hard = strength >= STRONG (ISRM "strong": UCS 50-100 MPa and more)
WALL_CAP_M = 500.0           # wall bedrock searched this far from the midpoint
PIECE_VERTICES = 64          # boundary pieces for the wall search: short lines keep the tree's boxes tight
SIDE_TABLE = "geology_rf.parquet"
ANALYSIS_DIR = REPO_ROOT / "data" / "analysis" / "geology-rf_lith"
GNS_FIELDS = ("rockgroup", "rockclass", "simplename", "lithology", "mainrock")
SIDE_COLS = ("rf_lith", "bed_strength", "bed_consolidated", "bed_karst", "wall_dist_m", "wall_strength",
             "wall_rf_lith", "upstream_s4_frac", "upstream_karst_rf_frac", "upstream_cons_frac")
UP_TOP = 3                   # upstream classes kept per reach (the web app's river details; upstream_classes)
UP_COLS = tuple(c for k in range(1, UP_TOP + 1) for c in (f"up_lith_{k}", f"up_lith_{k}_frac"))


# ---------------------------------------------------------------------------------------------- the lookup
def load_classes(path: Path | None = None) -> pd.DataFrame:
    """The class table (index ``rf_lith``; ``glim_l1``, ``strength``, ``consolidated``, ``karst``, ``description``)."""
    c = pd.read_csv(path or CLASSES_PATH, comment="#", dtype={"rf_lith": str, "glim_l1": str, "description": str})
    if c["rf_lith"].duplicated().any():
        raise ValueError(f"rf_lith: duplicate classes {sorted(c.loc[c['rf_lith'].duplicated(), 'rf_lith'])}")
    if NONE not in set(c["rf_lith"]):
        raise ValueError(f"rf_lith: the class table needs {NONE}")
    for k, lo, hi in (("strength", 0, 5), ("consolidated", 0, 1), ("karst", 0, 1)):
        v = pd.to_numeric(c[k], errors="coerce")
        if v.isna().any() or (v < lo).any() or (v > hi).any() or (v != v.round()).any():
            raise ValueError(f"rf_lith: {k} must be an integer {lo}-{hi}")
        c[k] = v.astype(np.int8)
    bad = set(c["glim_l1"]) - set(GLIM_L1)
    if bad:
        raise ValueError(f"rf_lith: unknown GLiM codes {sorted(bad)}")
    return c.set_index("rf_lith")


@dataclass(frozen=True)
class Lookup:
    """A per-unit decision table: ``rules`` (strings as read; the first rule that matches a unit wins), its match
    columns ``match`` (the first one must match a unit's value whole, the others are searched in it) and the class
    table it maps to."""
    rules: pd.DataFrame
    match: tuple[str, ...]
    classes: pd.DataFrame
    path: str = ""


def load_lookup(path: Path | None = None, classes: pd.DataFrame | None = None) -> Lookup:
    """Read and check a decision table (default ``config/geology/nz_gns.csv``): known classes, strength 0-5, 0/1 flags,
    GLiM codes, numeric age bounds, regular expressions that compile, unique rule ids."""
    path = Path(path or NZ_LOOKUP)
    classes = classes if classes is not None else load_classes()
    r = pd.read_csv(path, comment="#", dtype=str, keep_default_na=False)
    r.columns = [c.strip() for c in r.columns]
    for c in ("rule", "rf_lith"):
        if c not in r.columns:
            raise ValueError(f"{path.name}: no column {c}")
    for c in (*OUT_COLS, *META_COLS):
        if c not in r.columns:
            r[c] = ""
    r = r.apply(lambda s: s.str.strip())
    match = tuple(c for c in r.columns if c not in OUT_COLS + META_COLS)
    if not match:
        raise ValueError(f"{path.name}: no match columns")
    if r["rule"].duplicated().any() or (r["rule"] == "").any():
        raise ValueError(f"{path.name}: rule ids must be unique and given")
    errs = []
    for i, row in r.iterrows():
        tag = f"{path.name} rule {row['rule']!r} (row {i + 1})"
        if row["rf_lith"] not in classes.index:
            errs.append(f"{tag}: unknown class {row['rf_lith']!r}")
        for k, lo, hi in (("strength", 0, 5), ("consolidated", 0, 1), ("karst", 0, 1)):
            if row[k] and (not row[k].isdigit() or not lo <= int(row[k]) <= hi):
                errs.append(f"{tag}: {k} {row[k]!r} is not an integer {lo}-{hi}")
        if row["glim_l1"] and row["glim_l1"] not in GLIM_L1:
            errs.append(f"{tag}: unknown GLiM code {row['glim_l1']!r}")
        for k in ("age_ge", "age_lt"):
            try:
                if row[k]:
                    float(row[k])
            except ValueError:
                errs.append(f"{tag}: {k} {row[k]!r} is not a number")
        for c in match:
            try:
                re.compile(row[c])
            except re.error as e:
                errs.append(f"{tag}: {c} {row[c]!r}: {e}")
    if errs:
        raise ValueError("; ".join(errs))
    return Lookup(r, match, classes, str(path))


def classify(units: pd.DataFrame, lookup: Lookup | None = None) -> pd.DataFrame:
    """Every unit (row of ``units``: the lookup's match columns and ``age_min_ma``) -> ``rf_lith``, ``strength``,
    ``consolidated``, ``karst``, ``glim_l1`` and ``rule`` (the id of the rule that matched; "" none, then
    ``X_none``). Values are compared lower case and stripped; a rule's empty output cell takes its class's default."""
    lk = lookup or load_lookup()
    n = len(units)
    vals = {c: (units[c].fillna("").astype(str).str.strip().str.lower() if c in units else pd.Series([""] * n))
            .reset_index(drop=True) for c in lk.match}
    age = (pd.to_numeric(units["age_min_ma"], errors="coerce").to_numpy(float) if "age_min_ma" in units
           else np.full(n, np.nan))
    hit = np.full(n, -1, np.int32)
    left = np.ones(n, bool)
    for i, row in enumerate(lk.rules.itertuples(index=False)):
        row = row._asdict()
        m = left.copy()
        for j, c in enumerate(lk.match):
            pat = row[c]
            if not pat or not m.any():
                continue
            s = vals[c][m]
            with warnings.catch_warnings():     # groups in a pattern are only alternatives here
                warnings.simplefilter("ignore", UserWarning)
                ok = s.str.fullmatch(pat, case=False) if j == 0 else s.str.contains(pat, case=False, regex=True)
            m[m] = ok.fillna(False).to_numpy(bool)
        if row["age_ge"]:
            m &= age >= float(row["age_ge"])
        if row["age_lt"]:
            m &= age < float(row["age_lt"])
        hit[m] = i
        left &= ~m
    cl = lk.classes
    rules = lk.rules
    lith = np.r_[rules["rf_lith"].to_numpy(object), [NONE]]

    def resolved(k, cast):
        own = rules[k].to_numpy(object)
        dflt = cl.loc[rules["rf_lith"], k].to_numpy(object)
        v = np.where(own != "", own, dflt)
        return np.r_[v, [cl.loc[NONE, k]]].astype(cast)

    pick = np.where(hit >= 0, hit, len(rules))
    out = pd.DataFrame({"rf_lith": lith[pick].astype(str),
                        "strength": resolved("strength", np.int8)[pick],
                        "consolidated": resolved("consolidated", np.int8)[pick],
                        "karst": resolved("karst", np.int8)[pick],
                        "glim_l1": resolved("glim_l1", str)[pick],
                        "rule": np.r_[rules["rule"].to_numpy(object), [""]][pick].astype(str)},
                       index=units.index)
    return out


def nz_units(path: Path | None = None, lookup: Lookup | None = None, geometry: bool = True):
    """The GNS geology units (``<root>/geology.gpkg``) with their classes (``classify``), ages as ``age_min_ma`` /
    ``age_max_ma``, the old ``hard_rock`` flag and ``cgi_lith`` (the CGI SimpleLithology URI of the unit's
    representative lithology, GNS ``replith_uri``; "" when the layer has no such field: ``fetch_cgi``); a
    GeoDataFrame (``geometry``) or a DataFrame."""
    import pyogrio

    from .national import nz_dir

    p = Path(path or nz_dir() / "geology.gpkg")
    have = set(pyogrio.read_info(p)["fields"])
    cgi = [CGI_FIELD] if CGI_FIELD in have else []
    g = pyogrio.read_dataframe(p, columns=[*GNS_FIELDS, "mapname", "absmin_ma", "absmax_ma", "hard_rock", *cgi],
                               read_geometry=geometry)
    g = g.rename(columns={"absmin_ma": "age_min_ma", "absmax_ma": "age_max_ma"}).reset_index(drop=True)
    for c in GNS_FIELDS:
        g[c] = g[c].fillna("unknown").astype(str).str.strip().str.lower()
    c = classify(g, lookup)
    for k in c.columns:
        g[k] = c[k].to_numpy()
    g["hard_rock"] = g["hard_rock"].fillna(0).astype(np.int8)
    g["cgi_lith"] = g.pop(CGI_FIELD).fillna("").astype(str).str.strip() if cgi else ""
    return g


# ---------------------------------------------------------------------------------------------- CGI lithology
CGI_FIELD = "replith_uri"     # GNS: the CGI SimpleLithology URI of the unit's representative lithology
CGI_PREFIX = "http://resource.geosciml.org/classifier/cgi/lithology/"
CGI_CHECK = ("mapsymbol", "simplename", "lithology")   # fields that must agree between the fetch and the layer


def cgi_term(uri) -> str:
    """The CGI SimpleLithology term of a URI (``.../lithology/clastic_sediment`` -> ``clastic_sediment``)."""
    s = "" if uri is None or (isinstance(uri, float) and np.isnan(uri)) else str(uri).strip()
    return s[len(CGI_PREFIX):] if s.startswith(CGI_PREFIX) else s


def fetch_cgi(path: Path | None = None, rows: list[dict] | None = None, log=print) -> dict:
    """Add the GNS ``replith_uri`` field (``cgi_lith``) to a national ``geology.gpkg`` fetched before it was in
    ``context.GEOLOGY_FIELDS``, in place: the field of every unit from the GNS feature service (attributes only, no
    geometry; ``rows`` given: those records instead), matched to the layer's rows by object id order
    (``national.fetch_geology`` writes the units in that order) and checked on ``CGI_CHECK``. A new fetch of the
    layer (``nz fetch``) carries the field itself. Returns the counts per CGI term."""
    import sqlite3

    import pyogrio

    from .context import GEOLOGY
    from .national import fetch_layer, nz_dir

    p = Path(path or nz_dir() / "geology.gpkg")
    if rows is None:
        rows = [f["properties"] for f in fetch_layer(GEOLOGY, ",".join(("objectid", *CGI_CHECK, CGI_FIELD)),
                                                       geometry=False, page=2000, workers=2, log=log)]
    r = pd.DataFrame(rows).sort_values("objectid").reset_index(drop=True)
    g = pyogrio.read_dataframe(p, columns=list(CGI_CHECK), read_geometry=False)
    if len(r) != len(g):
        raise ValueError(f"geology cgi: {len(r)} units fetched, {len(g)} in {p}: fetch the layer again (nz fetch)")
    for c in CGI_CHECK:
        bad = int((r[c].fillna("").astype(str) != g[c].fillna("").astype(str)).sum())
        if bad:
            raise ValueError(f"geology cgi: {bad} units differ in {c} between the service and {p}: fetch the layer "
                             f"again (nz fetch)")
    uri = r[CGI_FIELD].where(r[CGI_FIELD].notna(), None).tolist()
    con = sqlite3.connect(p)

    def no_geometry(*_):      # the GeoPackage's r-tree triggers name these; an attribute update never runs them
        raise sqlite3.OperationalError("geology cgi: a geometry trigger ran on an attribute update")

    # names only: the triggers are compiled for every UPDATE, but run (WHEN) only when the fid or geometry changes
    con.create_function("ST_IsEmpty", 1, lambda g: 0 if g is not None else 1)
    for fn in ("ST_MinX", "ST_MaxX", "ST_MinY", "ST_MaxY"):
        con.create_function(fn, 1, no_geometry)
    try:
        layer = con.execute("SELECT table_name FROM gpkg_contents WHERE data_type = 'features'").fetchone()[0]
        cols = [x[1] for x in con.execute(f'PRAGMA table_info("{layer}")')]
        if CGI_FIELD not in cols:
            con.execute(f'ALTER TABLE "{layer}" ADD COLUMN "{CGI_FIELD}" TEXT')
        fid = [x[0] for x in con.execute(f'SELECT fid FROM "{layer}" ORDER BY fid')]
        con.executemany(f'UPDATE "{layer}" SET "{CGI_FIELD}" = ? WHERE fid = ?', zip(uri, fid, strict=True))
        con.commit()
    finally:
        con.close()
    terms = pd.Series([cgi_term(u) for u in uri]).value_counts()
    log(f"geology cgi: {CGI_FIELD} of {len(uri)} units -> {p} ({len(terms)} CGI terms; "
        + ", ".join(f"{k} {v}" for k, v in terms.head(5).items()) + ")")
    return {k: int(v) for k, v in terms.items()}


def lookup_summary(units: pd.DataFrame) -> pd.DataFrame:
    """Per GNS rock group: units, the old ``hard_rock`` share, the share with strength >= 4, the main class and rule,
    and every class it maps to (units)."""
    rows = []
    for rg, g in units.groupby("rockgroup"):
        vc = g["rf_lith"].value_counts()
        rows.append({"rockgroup": rg, "units": len(g), "hard_old": round(float(g["hard_rock"].mean()), 3),
                     "strong_new": round(float((g["strength"] >= STRONG).mean()), 3),
                     "consolidated": round(float(g["consolidated"].mean()), 3),
                     "rf_lith": vc.index[0], "strength_median": float(g["strength"].median()),
                     "classes": "; ".join(f"{k} {v}" for k, v in vc.items()),
                     "rules": "; ".join(f"{k} {v}" for k, v in g["rule"].value_counts().items())})
    return pd.DataFrame(rows).sort_values("units", ascending=False).reset_index(drop=True)


def write_lookup_audit(out_dir: Path | None = None, path: Path | None = None, log=print) -> Path:
    """The lookup applied to every GNS unit, for review: ``lookup_summary.csv`` (per rock group: old and new hard
    share, classes, rules) and ``units.csv`` (one row per distinct unit description and class) in
    ``data/analysis/geology-rf_lith/``."""
    out_dir = Path(out_dir or ANALYSIS_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)
    u = nz_units(path, geometry=False)
    lookup_summary(u).to_csv(out_dir / "lookup_summary.csv", index=False)
    cols = ["rockgroup", "rockclass", "simplename", "mainrock", "lithology", "rf_lith", "strength", "consolidated",
            "karst", "glim_l1", "rule", "hard_rock", "cgi_lith"]
    d = (u.groupby(cols, dropna=False).agg(polygons=("mapname", "size"), age_min_ma=("age_min_ma", "min"),
                                           age_max_ma=("age_max_ma", "max"), example=("mapname", "first"))
         .reset_index().sort_values(["rockgroup", "polygons"], ascending=[True, False]))
    d.to_csv(out_dir / "units.csv", index=False)
    changed = int(((u["strength"] >= STRONG).astype(int) != u["hard_rock"]).sum())
    log(f"geology: {len(u)} units, {len(d)} distinct descriptions; {changed} units change hardness "
        f"(old hard_rock vs strength >= {STRONG}) -> {out_dir}")
    return out_dir


# ---------------------------------------------------------------------------------------------- per reach
def bed(x, y, units) -> pd.DataFrame:
    """The unit under each point (first polygon that holds it; ``ml.add_geology``'s rule): ``bed_unit`` (row of
    ``units``, -1 none), ``rf_lith``, ``bed_strength``, ``bed_consolidated``, ``bed_karst``."""
    import shapely

    x, y = np.asarray(x, float), np.asarray(y, float)
    tree = shapely.STRtree(np.asarray(units.geometry.values))
    pi, ui = tree.query(shapely.points(x, y), predicate="within")
    unit = np.full(len(x), -1, np.int64)
    unit[pi[::-1]] = ui[::-1]              # the first polygon (lowest row) of a point on several
    return _unit_cols(unit, units, "bed_unit", {"rf_lith": "rf_lith", "strength": "bed_strength",
                                                 "consolidated": "bed_consolidated", "karst": "bed_karst"})


def _unit_cols(unit: np.ndarray, units, key: str, names: dict) -> pd.DataFrame:
    ok = unit >= 0
    out = {key: unit.astype(np.int32)}
    for src, dst in names.items():
        v = units[src].to_numpy()
        fill = NONE if src == "rf_lith" else 0
        col = np.full(len(unit), fill, dtype=object if src == "rf_lith" else np.int8)
        col[ok] = v[unit[ok]]
        out[dst] = col.astype(str) if src == "rf_lith" else col
    return pd.DataFrame(out)


def boundary_pieces(geoms, k: int = PIECE_VERTICES):
    """The rings of polygons ``geoms`` cut into lines of at most ``k`` segments: (lines, polygon index per line).
    For a point outside every polygon, the distance to the nearest line is the distance to the nearest polygon."""
    import shapely

    parts, pidx = shapely.get_parts(shapely.boundary(np.asarray(geoms)), return_index=True)
    xy, ridx = shapely.get_coordinates(parts, return_index=True)
    counts = np.bincount(ridx, minlength=len(parts))
    keep = counts >= 2
    starts = np.r_[0, np.cumsum(counts)[:-1]]
    nseg = np.maximum(counts - 1, 1)
    npc = np.where(keep, -(-nseg // k), 0)
    ring = np.repeat(np.arange(len(parts)), npc)
    first = np.repeat(np.cumsum(npc) - npc, npc)
    a = starts[ring] + (np.arange(len(ring)) - first) * k
    b = np.minimum(a + k, starts[ring] + counts[ring] - 1)
    lens = b - a + 1
    off = np.repeat(np.cumsum(lens) - lens, lens)
    vidx = np.repeat(a, lens) + (np.arange(int(lens.sum())) - off)
    lines = shapely.linestrings(xy[vidx], indices=np.repeat(np.arange(len(a)), lens))
    return lines, pidx[ring]


def wall(x, y, need, units, cap_m: float = WALL_CAP_M) -> pd.DataFrame:
    """For the points ``need`` (not on a consolidated unit), the nearest consolidated unit within ``cap_m``:
    ``wall_unit`` (-1 none), ``wall_dist_m`` (to its boundary; ``cap_m`` when none), ``wall_strength`` (0 none),
    ``wall_rf_lith`` (``X_none`` none). Other points: unit -1, 0 m, strength 0, ``X_none`` (``reach_columns`` puts
    the bed's own values there)."""
    import shapely

    x, y, need = np.asarray(x, float), np.asarray(y, float), np.asarray(need, bool)
    n = len(x)
    unit = np.full(n, -1, np.int64)
    dist = np.where(need, cap_m, 0.0)
    cons = np.flatnonzero(units["consolidated"].to_numpy() == 1)
    rows = np.flatnonzero(need)
    if len(cons) and len(rows):
        lines, owner = boundary_pieces(units.geometry.values[cons])
        tree = shapely.STRtree(lines)
        (qi, ti), d = tree.query_nearest(shapely.points(x[rows], y[rows]), max_distance=cap_m,
                                         return_distance=True, all_matches=False)
        unit[rows[qi]] = cons[owner[ti]]
        dist[rows[qi]] = np.minimum(d, cap_m)
    out = _unit_cols(unit, units, "wall_unit", {"rf_lith": "wall_rf_lith", "strength": "wall_strength"})
    out["wall_dist_m"] = dist.astype(np.float32)
    return out


def local_counts(tiles_dir: Path, units, workers: int = 3, log=print, classes=None) -> pd.DataFrame:
    """Per gid, the 10 m cells of its local catchment (``<tile>/local_catchment_core.tif`` of every tile) in total
    (``n``), on strength >= 4 (``n_s4``), consolidated (``n_cons``), karst (``n_karst``) and old ``hard_rock``
    (``n_hard``) units: the map rasterised on each tile's grid (cell centres). ``classes`` (``rf_lith`` names): also
    the cells of each class, ``c_<class>`` (outside the map: ``X_none``)."""
    from concurrent.futures import ThreadPoolExecutor

    import rasterio
    import shapely
    from rasterio.features import rasterize

    flags = np.column_stack([units["strength"].to_numpy() >= STRONG, units["consolidated"].to_numpy() == 1,
                             units["karst"].to_numpy() == 1, units["hard_rock"].to_numpy() == 1]).astype(np.int8)
    flags = np.vstack([flags, np.zeros((1, 4), np.int8)])          # row -1: outside the map
    classes = list(classes or [])
    nc = len(classes)
    ckeys = [f"c_{c}" for c in classes]
    if nc:
        cid = {c: i for i, c in enumerate(classes)}
        if NONE not in cid:
            raise ValueError(f"local_counts: the classes need {NONE}")
        cls_of = np.array([cid.get(str(c), cid[NONE]) for c in units["rf_lith"]] + [cid[NONE]], np.int64)
    empty = ["gid", "n", "n_s4", "n_cons", "n_karst", "n_hard", *ckeys]
    geoms = np.asarray(units.geometry.values)
    tree = shapely.STRtree(geoms)
    paths = sorted(Path(tiles_dir).glob("*/local_catchment_core.tif"))

    def one(p: Path) -> pd.DataFrame:
        with rasterio.open(p) as r:
            lc = r.read(1)
            tf, b = r.transform, r.bounds
        ok = lc >= 0
        if not ok.any():
            return pd.DataFrame(columns=empty)
        idx = tree.query(shapely.box(b.left, b.bottom, b.right, b.top))
        u = (rasterize(((geoms[i], int(i) + 1) for i in idx), out_shape=lc.shape, transform=tf, fill=0,
                       dtype="int32") if len(idx) else np.zeros(lc.shape, np.int32))
        g = lc[ok]
        uu = u[ok].astype(np.int64) - 1
        g0 = g.min()
        off = g - g0
        cnt = np.bincount(off)
        have = np.flatnonzero(cnt)
        cols = {"gid": have + g0, "n": cnt[have]}
        f = flags[uu]
        for j, k in enumerate(("n_s4", "n_cons", "n_karst", "n_hard")):
            cols[k] = np.bincount(off, weights=f[:, j], minlength=len(cnt))[have].astype(np.int64)
        if nc:
            pos = np.full(len(cnt), -1, np.int64)
            pos[have] = np.arange(len(have))
            m = np.bincount(pos[off] * nc + cls_of[uu], minlength=len(have) * nc).reshape(len(have), nc)
            for j, k in enumerate(ckeys):
                cols[k] = m[:, j].astype(np.int64)
        return pd.DataFrame(cols)

    t0 = time.time()
    parts = []
    with ThreadPoolExecutor(workers) as ex:
        for i, df in enumerate(ex.map(one, paths)):
            parts.append(df)
            if (i + 1) % 50 == 0 or i + 1 == len(paths):
                log(f"geology: local catchments of {i + 1} of {len(paths)} tiles ({time.time() - t0:.0f} s)")
    out = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=empty)
    return out.groupby("gid", sort=True).sum()


def _local_sums(t: pd.DataFrame, counts: pd.DataFrame, keys, merged: list | None = None):
    """The local cell counts (``local_counts``) on the rows of ``t`` (by ``gid``; a zero-length reach the merge
    dropped counts for the reach that took it): (total cells per row, {key: cells per row})."""
    n = len(t)
    pos = pd.Index(t["gid"].to_numpy(np.int64))
    c = counts.copy()
    if merged:
        remap = {int(a): int(b) for a, b in merged if b is not None and int(b) >= 0}
        g = c.index.to_numpy(np.int64)
        c.index = pd.Index([remap.get(int(v), int(v)) for v in g], name="gid")
        c = c.groupby(level=0).sum()
    rows = pos.get_indexer(c.index.to_numpy(np.int64))
    ok = rows >= 0
    tot = np.zeros(n)
    sums = {k: np.zeros(n) for k in keys}
    np.add.at(tot, rows[ok], c["n"].to_numpy(float)[ok])
    for k in sums:
        np.add.at(sums[k], rows[ok], c[k].to_numpy(float)[ok])
    return tot, sums


def catchment_shares(t: pd.DataFrame, counts: pd.DataFrame, bed_cols: pd.DataFrame,
                     merged: list | None = None) -> pd.DataFrame:
    """Catchment shares of ``t`` (national table: ``gid``, ``down`` rows, ``local_km2``) from the local cell counts
    (``local_counts``; a zero-length reach the merge dropped counts for the reach that took it, ``merged`` =
    [[dropped gid, receiving gid], ...]). A reach without cells (local catchment below one 10 m cell) takes its bed
    unit's flags. Returns ``upstream_s4_frac``, ``upstream_cons_frac``, ``upstream_karst_rf_frac``,
    ``upstream_hard10_frac`` and ``local_cells_10m``."""
    from .ml import _accumulate, _kahn

    n = len(t)
    tot, sums = _local_sums(t, counts, ("n_s4", "n_cons", "n_karst", "n_hard"), merged)
    bedf = {"n_s4": bed_cols["bed_strength"].to_numpy() >= STRONG,
            "n_cons": bed_cols["bed_consolidated"].to_numpy() == 1, "n_karst": bed_cols["bed_karst"].to_numpy() == 1,
            "n_hard": bed_cols["bed_hard_old"].to_numpy() == 1 if "bed_hard_old" in bed_cols else
            bed_cols["bed_strength"].to_numpy() >= STRONG}
    down = t["down"].to_numpy().astype(np.int64)
    down = np.where((down >= 0) & (down < n), down, -1)
    order = _kahn(down)
    la = t["local_km2"].to_numpy(float)
    aacc = _accumulate(down, order, la)
    out = {"local_cells_10m": tot.astype(np.int32)}
    names = {"n_s4": "upstream_s4_frac", "n_cons": "upstream_cons_frac", "n_karst": "upstream_karst_rf_frac",
             "n_hard": "upstream_hard10_frac"}
    with np.errstate(invalid="ignore", divide="ignore"):
        for k, name in names.items():
            frac = np.where(tot > 0, sums[k] / np.maximum(tot, 1), bedf[k].astype(float))
            acc = _accumulate(down, order, la * frac)
            out[name] = np.where(aacc > 0, acc / np.maximum(aacc, 1e-12), frac).clip(0, 1).astype(np.float32)
    return pd.DataFrame(out, index=t.index)


def upstream_classes(t: pd.DataFrame, counts: pd.DataFrame, bed_cols: pd.DataFrame, merged: list | None = None,
                     classes=None, top: int = UP_TOP) -> pd.DataFrame:
    """The ``top`` ``rf_lith`` classes with the largest catchment shares of each reach of ``t``, as
    ``catchment_shares`` takes them (local cell shares ``c_<class>`` of ``local_counts(..., classes=)`` x
    ``local_km2``, accumulated down the network / accumulated ``local_km2``; a reach without cells takes its bed
    class, ``bed_cols["rf_lith"]``): ``up_lith_<k>`` (class; "" once the classes present run out) and
    ``up_lith_<k>_frac`` (share 0-1), largest first, k = 1 .. ``top`` (``UP_COLS``)."""
    from .ml import _accumulate, _kahn

    classes = list(classes or load_classes().index)
    n, nc = len(t), len(classes)
    tot, sums = _local_sums(t, counts, [f"c_{c}" for c in classes], merged)
    bed = bed_cols["rf_lith"].to_numpy().astype(str)
    down = t["down"].to_numpy().astype(np.int64)
    down = np.where((down >= 0) & (down < n), down, -1)
    order = _kahn(down)
    la = t["local_km2"].to_numpy(float)
    aacc = _accumulate(down, order, la)
    share = np.zeros((n, nc), np.float32)
    with np.errstate(invalid="ignore", divide="ignore"):
        for j, c in enumerate(classes):
            frac = np.where(tot > 0, sums[f"c_{c}"] / np.maximum(tot, 1), (bed == c).astype(float))
            acc = _accumulate(down, order, la * frac)
            share[:, j] = np.where(aacc > 0, acc / np.maximum(aacc, 1e-12), frac).clip(0, 1)
    pick = np.argsort(-share, axis=1, kind="stable")[:, :top]
    names = np.asarray(classes, dtype=object)
    out = {}
    for k in range(top):
        j = pick[:, k] if k < nc else np.zeros(n, np.int64)
        f = share[np.arange(n), j] if k < nc else np.zeros(n, np.float32)
        out[f"up_lith_{k + 1}"] = np.where(f > 0, names[j], "").astype(str)
        out[f"up_lith_{k + 1}_frac"] = np.where(f > 0, f, 0).astype(np.float32)
    return pd.DataFrame(out, index=t.index)


def reach_columns(t: pd.DataFrame, units, cap_m: float = WALL_CAP_M) -> pd.DataFrame:
    """Bed and wall columns for every reach midpoint of ``t`` (``x``, ``y``); on consolidated rock the wall is the
    bed itself (0 m, its strength and class)."""
    b = bed(t["x"], t["y"], units)
    w = wall(t["x"], t["y"], b["bed_consolidated"].to_numpy() == 0, units, cap_m=cap_m)
    on = b["bed_consolidated"].to_numpy() == 1
    w.loc[on, "wall_strength"] = b.loc[on, "bed_strength"].to_numpy()
    w.loc[on, "wall_rf_lith"] = b.loc[on, "rf_lith"].to_numpy()
    w.loc[on, "wall_unit"] = b.loc[on, "bed_unit"].to_numpy()
    out = pd.concat([b, w], axis=1)
    out["bed_hard_old"] = np.where(out["bed_unit"] >= 0,
                                   units["hard_rock"].to_numpy()[np.maximum(out["bed_unit"], 0)], 0).astype(np.int8)
    if "cgi_lith" in units:      # the CGI SimpleLithology URI of the bed unit ("" outside the map or not fetched)
        cg = units["cgi_lith"].to_numpy(object)
        out["cgi_lith"] = np.where(out["bed_unit"] >= 0, cg[np.maximum(out["bed_unit"], 0)], "").astype(str)
    out.index = t.index
    return out


def build(root: Path | None = None, out: Path | None = None, analysis_dir: Path | None = None, log=print) -> Path:
    """The side table ``<root>/geology_rf.parquet`` (key ``gid``; ``SIDE_COLS``, ``UP_COLS``, the unit rows and
    checks) for the national table of ``root`` (default ``national.nz_dir()``), and ``features.json`` (counts, the
    old-flag check) in ``analysis_dir`` (default ``data/analysis/geology-rf_lith/``; ``nz1m finish``: the root's
    ``analysis/geology-rf_lith``). Needs ``<root>/geology.gpkg``, ``segments_table.pkl`` and, for the catchment
    shares, ``tiles/*/local_catchment_core.tif`` and ``merge.json`` (the 1 m rebuild)."""
    from .models import national_table
    from .national import nz_dir, using_root

    t0 = time.time()
    root = Path(root or nz_dir())
    with using_root(root):
        t = national_table(log=log)
    units = nz_units(root / "geology.gpkg")
    log(f"geology: {len(units)} units classified ({time.time() - t0:.0f} s)")
    rc = reach_columns(t, units)
    log(f"geology: bed and wall of {len(t)} reaches ({time.time() - t0:.0f} s)")
    tiles = root / "tiles"
    if not any(tiles.glob("*/local_catchment_core.tif")):
        raise FileNotFoundError(f"no {tiles}/*/local_catchment_core.tif: the catchment shares need the 1 m rebuild")
    classes = list(load_classes().index)
    counts = local_counts(tiles, units, log=log, classes=classes)
    mj = root / "merge.json"
    merged = json.loads(mj.read_text()).get("zero_length", {}).get("merged") if mj.exists() else None
    sh = catchment_shares(t, counts, rc, merged)
    up = upstream_classes(t, counts, rc, merged, classes)
    log(f"geology: catchment shares ({time.time() - t0:.0f} s)")
    side = pd.concat([t[["gid"]].reset_index(drop=True), rc.reset_index(drop=True), sh.reset_index(drop=True),
                      up.reset_index(drop=True)], axis=1)
    side["bed_unit"] = side["bed_unit"].astype(np.int32)
    side["wall_unit"] = side["wall_unit"].astype(np.int32)
    p = Path(out or root / SIDE_TABLE)
    side.to_parquet(p, index=False)
    dom = (t["area_km2"] >= 2.0).to_numpy()
    hu = t["upstream_hard_frac"].to_numpy(float)
    h10 = side["upstream_hard10_frac"].to_numpy(float)
    okh = dom & np.isfinite(hu)
    cover = side["bed_consolidated"].to_numpy() == 0
    summ = {"created": time.strftime("%Y-%m-%dT%H:%M"), "root": str(root), "reaches": len(t),
            "domain_reaches": int(dom.sum()), "units": len(units), "lookup": str(NZ_LOOKUP.relative_to(REPO_ROOT)),
            "seconds": round(time.time() - t0, 1),
            "check_old_flag": {"pearson": round(float(np.corrcoef(hu[okh], h10[okh])[0, 1]), 4),
                               "mean_abs_diff": round(float(np.abs(hu[okh] - h10[okh]).mean()), 4),
                               "p99_abs_diff": round(float(np.quantile(np.abs(hu[okh] - h10[okh]), 0.99)), 4)},
            "domain": {"on_cover": round(float(cover[dom].mean()), 4),
                       "cover_with_wall": round(float((side["wall_unit"].to_numpy()[dom & cover] >= 0).mean()), 4),
                       "wall_dist_median_m": round(float(np.median(side["wall_dist_m"].to_numpy()[dom & cover])), 1),
                       "hard_up_old_mean": round(float(np.nanmean(hu[dom])), 4),
                       "hard_up_s4_mean": round(float(side["upstream_s4_frac"].to_numpy()[dom].mean()), 4),
                       "bed_hard_old": round(float(side["bed_hard_old"].to_numpy()[dom].mean()), 4),
                       "bed_strong_new": round(float((side["bed_strength"].to_numpy()[dom] >= STRONG).mean()), 4),
                       "rf_lith": {k: int(v) for k, v in side.loc[dom, "rf_lith"].value_counts().items()}},
            "local_cells_10m_zero": int((side["local_cells_10m"].to_numpy() == 0).sum())}
    ad = Path(analysis_dir or ANALYSIS_DIR)
    ad.mkdir(parents=True, exist_ok=True)
    (ad / "features.json").write_text(json.dumps(summ, indent=1) + "\n")
    log(f"geology: side table {len(side)} reaches -> {p}; check against upstream_hard_frac: {summ['check_old_flag']}")
    return p


def join(t: pd.DataFrame, path: Path | None = None, log=print) -> pd.DataFrame:
    """``t`` with the side table's columns joined by ``gid`` (replacing any already there)."""
    from .national import nz_dir

    p = Path(path or nz_dir() / SIDE_TABLE)
    s = pd.read_parquet(p, columns=["gid", *SIDE_COLS]).drop_duplicates("gid").set_index("gid")
    j = s.reindex(t["gid"].to_numpy(np.int64))
    j.index = t.index
    miss = int(j["rf_lith"].isna().sum())
    j["rf_lith"] = j["rf_lith"].fillna(NONE)
    j["wall_rf_lith"] = j["wall_rf_lith"].fillna(NONE)
    if miss:
        log(f"geology: {miss} reaches of the table are not in {p}")
    return pd.concat([t.drop(columns=[c for c in SIDE_COLS if c in t]), j], axis=1)


# ---------------------------------------------------------------------------------------------- features, recipes
# the per-reach features on the side table (their builders and descriptions are in ml.EXTRA, group "geology_rf")
FEATURES_RF = ("hard_up_s4", "bed_strength", "bed_consolidated", "wall_dist_m", "wall_strength", "bed_karst",
               "karst_up_rf")
CATEGORICAL_RF = ("rf_lith",)   # ml.CATEGORICAL
NEW = ["hard_up_s4", "bed_strength", "bed_consolidated", "wall_dist_m", "wall_strength"]   # + rf_lith (categorical)
OLD_NZ = ["hard_up", "bed_hard", "karst_bed", "karst_up"]   # + rockclass, rockgroup: the NZ-legend geology of v5


def _specs():
    from . import ml

    v5 = ml.BASE + ml.TERRAIN + ml.XSEC
    return [
        ml.spec_by_id("gbm_xsec"),
        ml.spec_by_id("gbm_xsec_geo2"),   # (b), adopted: in the zoo, card v6
        ml.Spec("gbm_xsec_geo2plus", "gbm", "LightGBM, v5 + the rf_lith geology", v5 + NEW,
                ["rockclass", "rockgroup", "rf_lith"],
                description="gbm_xsec plus hard_up_s4, bed_strength, bed_consolidated, wall_dist_m, wall_strength and "
                            "rf_lith, the old geology kept."),
        ml.Spec("gbm_xsec_s4", "gbm", "LightGBM, v5 with hard_up_s4", [("hard_up_s4" if f == "hard_up" else f)
                                                                          for f in v5], ["rockclass", "rockgroup"],
                description="Diagnostic: gbm_xsec with only the catchment share swapped (hard_up -> hard_up_s4)."),
        ml.Spec("gbm_xsec_wall", "gbm", "LightGBM, v5 + wall bedrock", v5 + ["wall_dist_m", "wall_strength"],
                ["rockclass", "rockgroup"], description="Diagnostic: gbm_xsec plus wall_dist_m and wall_strength."),
        ml.Spec("gbm_xsec_nogeo", "gbm", "LightGBM, v5 without geology",
                [f for f in v5 if f not in OLD_NZ + ["rock_age"]], [],
                description="Diagnostic: gbm_xsec without any geology input (what geology adds at all)."),
    ]


SPEC_IDS = ("gbm_xsec", "gbm_xsec_geo2", "gbm_xsec_geo2plus", "gbm_xsec_s4", "gbm_xsec_wall", "gbm_xsec_nogeo")


def specs(ids=None):
    """The experiment's recipes (``SPEC_IDS``): (a) v5's ``gbm_xsec``, (b) ``gbm_xsec_geo2``, (c)
    ``gbm_xsec_geo2plus`` and three diagnostics."""
    s = _specs()
    return [x for x in s if ids is None or x.id in ids]


# ---------------------------------------------------------------------------------------------- the experiment
CV_KEYS = ("auc", "auc_style", "auc_size", "auc_style_size", "recall_top10", "recall_top5")
HELD_KEYS = ("auc", "auc_style_matched", "auc_size_matched", "auc_style_size_matched", "recall_top10", "recall_top5")


def _paired(per: dict, a: str, b: str) -> dict:
    out = {}
    for k in CV_KEYS:
        d = per[a][k] - per[b][k]
        out[k] = {"mean": round(float(d.mean()), 4), "sd": round(float(d.std()), 4),
                  "better": int((d > 0).sum()), "repeats": len(d)}
    return out


def experiment(ids=None, repeats: int = 5, seeds: int = 5, split_name: str = "guides-v1", out_dir: Path | None = None,
               compact: Path | None = None, log=print) -> dict:
    """Grouped repeated 5-fold CV and LORO (``ml.run_cv`` / ``run_loro``: the same folds, labels and LightGBM settings
    as v5's recipe) and the held-out test of the split (``ml.train_card`` on its training rivers, ``models.evaluate``
    on its test rivers; ``seeds`` LightGBM seeds, the first v5's own) for every recipe of ``specs(ids)``. Nothing is
    written to the registry. Writes ``data/analysis/geology-rf_lith/`` (``cv_results.json``, ``heldout.json``,
    ``oof.npz``, ``summary.md``) and the compact ``models/cv-1m/geology-rf_lith.json``."""
    from . import ml
    from . import models as M

    t0 = time.time()
    out_dir = Path(out_dir or ANALYSIS_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)
    t = ml.ml_table(log=log)
    t = t if all(c in t.columns for c in SIDE_COLS) else join(t, log=log)
    sp = specs(ids)
    L = ml.labels(t)
    log(f"labels: {int(L.pos.sum())} positive reaches ({len(set(L.river[L.pos]))} rivers), {int(L.bg.sum())} "
        f"background")
    res: dict = {"created": time.strftime("%Y-%m-%dT%H:%M"), "repeats": repeats, "folds": ml.FOLDS, "seed": ml.SEED,
                 "gbm_params": ml.GBM_PARAMS, "neg_sample": ml.NEG_SAMPLE, "split": split_name,
                 "lookup": str(NZ_LOOKUP.relative_to(REPO_ROOT)), "specs": {}}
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
    v5 = M.load_card("v5") if M.card_path("v5").exists() else None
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
            log(f"held-out {s.id} seed {k}: auc {e.get('auc')} style {e.get('auc_style_matched')} "
                f"style x size {e.get('auc_style_size_matched')} ({time.time() - t0:.0f} s)")
        held[s.id] = runs
    if v5 is not None and "gbm_xsec" in held:
        res["v5_reproduced"] = held["gbm_xsec"][0]["booster_sha256"] == v5["booster_sha256"]
    for s in sp:
        m = next(x for x in full["models"] if x["id"] == s.id)
        hr = held[s.id]
        res["specs"][s.id] = {
            "title": s.title, "description": s.description, "features": s.features, "categorical": s.categorical,
            "cv": {k: {"mean": round(float(per[s.id][k].mean()), 4), "sd": round(float(per[s.id][k].std()), 4)}
                   for k in CV_KEYS},
            "cv_vs_v5": _paired(per, s.id, "gbm_xsec") if s.id != "gbm_xsec" and "gbm_xsec" in per else None,
            "loro": [{k: r[k] for k in ("region", "positives", "auc", "auc_style", "recall_top10")} for r in m["loro"]],
            "importance_cv": m["importance"],
            "heldout": {k: {"first": hr[0][k], "mean": round(float(np.mean([r[k] for r in hr])), 4),
                            "sd": round(float(np.std([r[k] for r in hr])), 4)} for k in HELD_KEYS},
            "heldout_rivers": hr[0]["test_rivers"],
            "importance_heldout": {k: round(float(np.mean([r["importance"][k] for r in hr])), 5)
                                   for k in hr[0]["importance"]},
        }
    res["seconds"] = round(time.time() - t0, 1)
    (out_dir / "cv_results.json").write_text(json.dumps(full, ensure_ascii=False, separators=(",", ":")) + "\n")
    (out_dir / "heldout.json").write_text(json.dumps(held, ensure_ascii=False, indent=1) + "\n")
    np.savez_compressed(out_dir / "oof.npz", **{f"cv_{k}": v for k, v in cv["oof"].items()},
                        **{f"loro_{k}": v for k, v in loro["scores"].items()})
    compact = Path(compact or M.MODELS_DIR / "cv-1m" / "geology-rf_lith.json")
    compact.parent.mkdir(parents=True, exist_ok=True)
    compact.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n")
    (out_dir / "summary.md").write_text(summary_md(res))
    log(f"geology: experiment -> {compact}, {out_dir} ({time.time() - t0:.0f} s)")
    return res


def summary_md(res: dict) -> str:
    """A short markdown summary of ``experiment``'s result."""
    names = {"auc": "AUC", "auc_style": "style", "auc_size": "size", "auc_style_size": "style x size",
             "recall_top10": "recall@10%"}
    hnames = {"auc": "AUC", "auc_style_matched": "style", "auc_size_matched": "size",
              "auc_style_size_matched": "style x size", "recall_top10": "recall@10%"}
    lines = [f"# Geology rf_lith experiment ({res['created']})", "",
             f"Grouped {res['folds']}-fold CV x {res['repeats']} repeats (v5's folds, labels and LightGBM settings) "
             f"and the held-out test rivers of split `{res['split']}` (mean of the LightGBM seeds; first seed = v5's).",
             f"v5 reproduced bit for bit: {res.get('v5_reproduced')}.", "",
             "## OOF CV (mean, sd over repeats; paired gain vs gbm_xsec, repeats better)", "",
             "| recipe | " + " | ".join(names.values()) + " |", "|---" * (len(names) + 1) + "|"]
    for sid, s in res["specs"].items():
        cells = []
        for k in names:
            c = f"{s['cv'][k]['mean']:.4f}"
            if s["cv_vs_v5"]:
                d = s["cv_vs_v5"][k]
                c += f" ({d['mean']:+.4f}, {d['better']}/{d['repeats']})"
            cells.append(c)
        lines.append(f"| {sid} | " + " | ".join(cells) + " |")
    lines += ["", "## Held-out test rivers (first seed; mean +- sd over seeds)", "",
              "| recipe | " + " | ".join(hnames.values()) + " |", "|---" * (len(hnames) + 1) + "|"]
    for sid, s in res["specs"].items():
        lines.append(f"| {sid} | " + " | ".join(f"{s['heldout'][k]['first']:.4f} ({s['heldout'][k]['mean']:.4f} +- "
                                                  f"{s['heldout'][k]['sd']:.4f})" for k in hnames) + " |")
    lines += ["", "## Gain share of the geology inputs (CV mean; held-out mean)", ""]
    geo = [*FEATURES_RF, *CATEGORICAL_RF, *OLD_NZ, "rock_age", "rockclass", "rockgroup"]
    for sid, s in res["specs"].items():
        imp = s["importance_cv"]
        lines.append(f"- {sid}: " + ", ".join(f"`{k}` {imp[k]:.4f} / {s['importance_heldout'].get(k, 0):.4f}"
                                              for k in geo if k in imp))
    return "\n".join(lines) + "\n"
