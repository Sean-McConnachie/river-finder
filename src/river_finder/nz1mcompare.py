"""Checks of the 1 m rebuild against the 8 m scan it replaced (rf-lxa.8; ``docs/nz1m-finish.md``).

``section_audit``: the guide sections placed on the 8 m table (``data/nz/segments_table.pkl``, read only) and on the
1 m table (``models.map_sections``), per section: placed or not, km, method, overlap, and whether the 1 m placement
rests on LINZ-only names.

The comparison with the 5 m reference areas (``compare_references``, the finish's ``compare`` step) ran once before
their outputs were deleted (results in ``docs/nz1m-finish.md``) and was retired with them in rf-ek5; the last version
is in the commit before rf-ek5.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

OVERLAP_M = 150.0       # section audit: a placement's reach midpoint within this of the other placement's


def covered(root: Path):
    """The union of the merged tiles' cores (``merge.json``), a shapely geometry in NZTM."""
    import shapely

    from .nz import Tile

    tiles = json.loads((Path(root) / "merge.json").read_text())["tiles"]
    return shapely.union_all([shapely.box(*Tile.parse(t).core) for t in tiles])


# ---------------------------------------------------------------------------------------------- sections
def subset(t: pd.DataFrame, keep: np.ndarray) -> pd.DataFrame:
    """Rows ``keep`` of a national table, ``down`` / ``up`` renumbered (links out of the subset end there)."""
    idx = np.flatnonzero(keep)
    new = np.full(len(t), -1, np.int64)
    new[idx] = np.arange(len(idx))
    f = t.iloc[idx].reset_index(drop=True).copy()
    for c in ("down", "up"):
        if c in f:
            v = f[c].to_numpy(np.int64)
            f[c] = np.where(v >= 0, new[np.maximum(v, 0)], -1)
    return f


def _placement(t: pd.DataFrame, rows) -> dict:
    rows = np.asarray(rows, np.int64)
    if not len(rows):
        return {"n": 0, "km": 0.0}
    L = t["length_m"].to_numpy(float)[rows]
    return {"n": int(len(rows)), "km": round(float(L.sum() / 1000), 2),
            "x": float(np.average(t["x"].to_numpy(float)[rows], weights=L + 1e-9)),
            "y": float(np.average(t["y"].to_numpy(float)[rows], weights=L + 1e-9))}


def _overlap(ta, ra, tb, rb) -> float | None:
    """Share of placement ``a``'s length whose reach midpoints lie within ``OVERLAP_M`` of a midpoint of ``b``."""
    from scipy.spatial import cKDTree

    ra, rb = np.asarray(ra, np.int64), np.asarray(rb, np.int64)
    if not len(ra) or not len(rb):
        return None
    tree = cKDTree(np.column_stack([tb["x"].to_numpy(float)[rb], tb["y"].to_numpy(float)[rb]]))
    d, _ = tree.query(np.column_stack([ta["x"].to_numpy(float)[ra], ta["y"].to_numpy(float)[ra]]))
    L = ta["length_m"].to_numpy(float)[ra]
    return round(float(L[d <= OVERLAP_M].sum() / max(L.sum(), 1e-9)), 3)


def section_audit(root: Path, ref8m: Path, log=print) -> tuple[dict, pd.DataFrame]:
    """The placement of every guide section on the 8 m table (``ref8m/segments_table.pkl``, only its reaches inside
    the merged tiles) and on the 1 m table (the current root). Returns the summary and one row per section."""
    import shapely

    from .models import all_sections, map_sections, national_table

    t1 = national_table(log=log)
    t8 = pd.read_pickle(Path(ref8m) / "segments_table.pkl")
    cov = covered(root)
    shapely.prepare(cov)
    t8 = subset(t8, shapely.contains_xy(cov, t8["x"].to_numpy(float), t8["y"].to_numpy(float)))
    secs = all_sections()
    m8 = map_sections(t8, secs, group=False)
    m1 = map_sections(t1, secs, group=False)
    rec2 = t1["river_rec2"].fillna("").to_numpy(object) if "river_rec2" in t1 else None
    rows = []
    for s, a, b in zip(secs, m8, m1, strict=True):
        if not len(a.rows) and not len(b.rows):
            continue
        p8, p1 = _placement(t8, a.rows), _placement(t1, b.rows)
        o81, o18 = _overlap(t8, a.rows, t1, b.rows), _overlap(t1, b.rows, t8, a.rows)
        if not p8["n"]:
            cat = "new"
        elif not p1["n"]:
            cat = "lost"
        elif (o81 or 0) >= 0.8 and (o18 or 0) >= 0.8 and 0.8 <= p1["km"] / max(p8["km"], 1e-9) <= 1.25:
            cat = "same"
        elif (o81 or 0) >= 0.3 or (o18 or 0) >= 0.3:
            cat = "changed"
        else:
            cat = "moved"
        linz_only = None
        if rec2 is not None and p1["n"]:
            br = np.asarray(b.rows, np.int64)
            named = t1["river"].fillna("").to_numpy(object)[br] != ""
            linz_only = round(float((named & (rec2[br] == "")).mean()), 3)
        dist = (math.hypot(p8["x"] - p1["x"], p8["y"] - p1["y"]) if p8["n"] and p1["n"] else None)
        rows.append({"river": s.river, "section": str(s.extra.get("section") or s.extra.get("name") or ""),
                     "region": s.region, "source": s.source,
                     "status": s.status, "grade": s.grade or "", "category": cat,
                     "km_8m": p8["km"], "km_1m": p1["km"], "reaches_8m": p8["n"], "reaches_1m": p1["n"],
                     "how_8m": a.method, "how_1m": b.method, "overlap_8m_on_1m": o81, "overlap_1m_on_8m": o18,
                     "centre_shift_m": None if dist is None else round(dist), "linz_only_name_share": linz_only})
    df = pd.DataFrame(rows)
    summ = {"sections_considered": len(secs), "placed_either": len(df)}
    if len(df):
        summ["by_category"] = df["category"].value_counts().to_dict()
        summ["km_8m"] = round(float(df["km_8m"].sum()), 1)
        summ["km_1m"] = round(float(df["km_1m"].sum()), 1)
        summ["how_changed"] = int((df["how_8m"] != df["how_1m"]).sum())
        summ["placed_by_linz_names"] = int((df["linz_only_name_share"].fillna(0) > 0.5).sum())
        summ["rivers"] = df.sort_values(["category", "river"]).head(400).to_dict("records")
    log(f"sections: {summ.get('placed_either')} placed on either table: {summ.get('by_category')}")
    return summ, df
