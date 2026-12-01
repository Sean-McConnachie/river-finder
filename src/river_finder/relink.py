"""Reconnect reaches that leave their tile's core and find no reach to stitch to, along REC2 (rf-t26.8).

Written for the 8 m scan's tile merge (retired in rf-ek5; the last version, with the table relink ``nz relink`` and
its checks, is in the commit before rf-ek5), where about 640 of the 7,300 national outlets left a tile although the
river goes on: the reach joined a much bigger river just across the edge, the two tiles routed the river along
different lines (lakes, flat valley floors), or the next tile's version of the river had much less area. The 1 m merge
(``nz1mmerge``) uses it as its last fallback (``relink_rec2``, stitch kind 3), and its REC2 path stitch borrows
``RelinkParams`` and ``Rec2Graph``.

The fix follows REC2. For each outlet that left its tile's core:

1. find the REC2 reach at its end point (or, where our line and REC2's part on a flat, further up the
   outlet's own river);
2. walk REC2 downstream from there (through lakes and across tile edges) and take the first reach of
   ours on that path that drains at least (1 - ``area_tol``) of the outlet's area and still lacks at
   least half of it: its ``area_km2`` counts area that no reach upstream of it supplies, the REC2 inflow
   its tile added at the edge in place of the outlet's catchment. A reach that is already complete is
   skipped (the outlet joins further down, or the next tile lost the inflow and joining would count the
   outlet's catchment twice);
3. climb from that reach to the top of the continuation, following the missing area, to the reach
   where the inflow came in.

"Lacks" uses the pixel local areas (``local_km2``: area of the cells that first drain into each reach):
missing(x) = area_km2(x) - local areas summed over x's catchment. A link is never made into the outlet's own
catchment (no cycles), and every link and every refusal is logged with its reason.

Areas do not change: each tile already added the REC2 inflow at its edge, so a reach's ``area_km2``
includes its whole catchment. What was wrong is only which reach drains into which.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import shapely
from numba import njit
from scipy.spatial import cKDTree


@dataclass(frozen=True)
class RelinkParams:
    match_m: float = 150.0                    # REC2 reach within this of the outlet's end point ...
    match_m_per_sqrt_km2: float = 20.0        # ... or, for big rivers, within this x sqrt(area)
    match_max_m: float = 1_000.0              # (wide flat valleys: our line and REC2's can be far apart)
    match_ratio: tuple[float, float] = (1 / 3, 3.0)   # REC2 cumulative area / outlet area
    snap_m: float = 100.0                     # a reach of ours this close to the REC2 path is on it
    step_m: float = 20.0                      # spacing of the points along the REC2 path
    max_walk_m: float = 10_000.0              # how far down REC2 to look
    area_tol: float = 0.05                    # target area >= (1 - area_tol) x outlet area
    missing_frac: float = 0.5                 # the target must lack at least this share of the outlet's area
    max_up_m: float = 5_000.0                 # how far up the continuation to climb to its top
    max_chain_m: float = 3_000.0              # no REC2 reach at the end point: try the outlet's own river this
                                              # far upstream (our line and REC2's can part on flats)


# ---------------------------------------------------------------------------- network helpers
def roots(down: np.ndarray) -> np.ndarray:
    """The outlet each reach drains to (pointer doubling); -1 for reaches on a cycle."""
    n = len(down)
    r = np.where(down >= 0, down, np.arange(n))
    for _ in range(64):
        nr = r[r]
        if np.array_equal(nr, r):
            break
        r = nr
    return np.where(down[r] < 0, r, -1)


def local_area(down: np.ndarray, area: np.ndarray) -> np.ndarray:
    """Each reach's area minus the areas of the reaches draining into it."""
    ok = down >= 0
    return area - np.bincount(down[ok], weights=area[ok], minlength=len(down))


@njit(cache=True)
def upstream_order(rec):
    """Kahn topological order of all nodes (``rec``: the downstream node of each, -1 none), upstream first; nodes on a
    cycle are left out."""
    n = rec.size
    indeg = np.zeros(n, dtype=np.int32)
    for i in range(n):
        if rec[i] >= 0:
            indeg[rec[i]] += 1
    order = np.empty(n, dtype=np.int64)
    head = 0
    tail = 0
    for i in range(n):
        if indeg[i] == 0:
            order[tail] = i
            tail += 1
    while head < tail:
        v = order[head]
        head += 1
        r = rec[v]
        if r >= 0:
            indeg[r] -= 1
            if indeg[r] == 0:
                order[tail] = r
                tail += 1
    return order[:tail]


def accumulate(down: np.ndarray, values: np.ndarray) -> np.ndarray:
    """``values`` summed over each reach's catchment (the reach and everything upstream of it)."""
    acc = np.asarray(values, dtype=float).copy()
    for i in upstream_order(np.asarray(down, dtype=np.int64)):
        if down[i] >= 0:
            acc[down[i]] += acc[i]
    return acc


def upstream_main(down: np.ndarray, area: np.ndarray, key: np.ndarray) -> np.ndarray:
    """For each reach, the upstream neighbour with the largest area (ties: smallest ``key``)."""
    up = np.full(len(down), -1, dtype=np.int64)
    i = np.flatnonzero(down >= 0)
    o = i[np.lexsort((key[i], -area[i], down[i]))]
    first = np.ones(len(o), dtype=bool)
    first[1:] = down[o[1:]] != down[o[:-1]]
    up[down[o[first]]] = o[first]
    return up


# ---------------------------------------------------------------------------- REC2
class Rec2Graph:
    """REC2 reaches as a downstream graph, with a spatial index on the lines."""

    def __init__(self, geoms, hydro_id, next_down_id, cum_area_km2, nzsegment):
        self.geoms = np.asarray(geoms, dtype=object)
        self.cum = np.asarray(cum_area_km2, dtype=float)
        self.nzseg = np.asarray(nzsegment, dtype=np.int64)
        pos = pd.Series(np.arange(len(self.geoms)), index=np.asarray(hydro_id))
        self.next = pos.reindex(np.asarray(next_down_id)).fillna(-1).astype(np.int64).to_numpy()
        self.length = shapely.length(self.geoms)
        self.tree = shapely.STRtree(self.geoms)

    @classmethod
    def from_frame(cls, rec2) -> Rec2Graph:
        return cls(rec2.geometry.to_numpy(), rec2["HydroID"].to_numpy(), rec2["NextDownID"].to_numpy(),
                   rec2["cum_area_km2"].to_numpy(), rec2["nzsegment"].to_numpy())

    @classmethod
    def read(cls, path: Path) -> Rec2Graph:
        import pyogrio

        return cls.from_frame(pyogrio.read_dataframe(path, columns=["nzsegment", "HydroID", "NextDownID",
                                                                     "cum_area_km2"]))

    def match(self, xy: np.ndarray, area: np.ndarray, radius_m, ratio: tuple[float, float]):
        """Index of the REC2 reach at each point (-1 none): within ``radius_m`` (one value or one per
        point), cumulative area within ``ratio`` of ``area``, scored by distance and by how far the areas
        differ."""
        pts = shapely.points(xy)
        pi, gi = self.tree.query(pts, predicate="dwithin", distance=radius_m)
        out = np.full(len(xy), -1, dtype=np.int64)
        if not len(pi):
            return out
        d = shapely.distance(pts[pi], self.geoms[gi])
        r = self.cum[gi] / np.maximum(area[pi], 1e-9)
        ok = (r >= ratio[0]) & (r <= ratio[1])
        score = np.where(ok, d ** 2 + (300.0 * np.log(np.where(ok, r, 1.0))) ** 2, np.inf)
        o = np.lexsort((self.nzseg[gi], score, pi))
        first = np.ones(len(o), dtype=bool)
        first[1:] = pi[o[1:]] != pi[o[:-1]]
        best = o[first & np.isfinite(score[o])]
        out[pi[best]] = gi[best]
        return out

    def path(self, r0: int, start_xy, step_m: float, max_m: float):
        """Points every ``step_m`` down REC2 from the point of reach ``r0`` nearest ``start_xy``, for up to
        ``max_m``. Returns (points (k, 2), distance along (k,), reached the sea: bool)."""
        s = float(shapely.line_locate_point(self.geoms[r0], shapely.Point(start_xy)))
        pts, along, done, r = [], [], 0.0, r0
        while True:
            L = float(self.length[r])
            d = np.append(np.arange(s, L, step_m), L)
            p = shapely.get_coordinates(shapely.line_interpolate_point(self.geoms[r], d))
            pts.append(p)
            along.append(done + d - s)
            done += L - s
            r, s = int(self.next[r]), 0.0
            if r < 0 or done >= max_m:
                break
        pts, along = np.concatenate(pts), np.concatenate(along)
        keep = along <= max_m
        return pts[keep], along[keep], r < 0 and done <= max_m


# ---------------------------------------------------------------------------- relinking
def _radius(p: RelinkParams, area):
    return np.clip(p.match_m_per_sqrt_km2 * np.sqrt(area), p.match_m, p.match_max_m)


def relink_outlets(down: np.ndarray, area: np.ndarray, end_xy: np.ndarray, eligible: np.ndarray,
                   seg_xy: np.ndarray, seg_row: np.ndarray, rec2: Rec2Graph, local_km2: np.ndarray | None = None,
                   key: np.ndarray | None = None, length: np.ndarray | None = None,
                   params: RelinkParams | None = None) -> tuple[np.ndarray, pd.DataFrame]:
    """New ``down`` (row indices, -1 outlet) with eligible outlets reconnected, and a log with one row per
    eligible outlet (``status`` "linked" or why not).

    ``end_xy``: each reach's downstream end (NZTM). ``seg_xy`` / ``seg_row``: the vertices of every reach
    line and the row each belongs to. ``local_km2``: pixel local area of each reach; without it every
    reach counts as lacking its whole area and the target is the top of the continuation by area alone.
    ``key``: a stable id per row (``gid``) so the result does not depend on row order. ``length``: reach
    lengths in m (how far to climb).
    """
    p = params or RelinkParams()
    down = np.asarray(down, dtype=np.int64)
    area = np.asarray(area, dtype=float)
    n = len(down)
    key = np.arange(n) if key is None else np.asarray(key)
    length = np.full(n, 250.0) if length is None else np.asarray(length, dtype=float)
    new = down.copy()
    root = roots(down)
    parent = np.arange(n)            # union-find over outlets: the outlet a former outlet now drains to

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    # inflow[x]: area of x that neither its upstream reaches nor its own cells supply (a REC2 inflow added
    # at a tile edge); missing[x]: the same summed over x's catchment.
    inflow = local_area(down, area) - (np.asarray(local_km2, dtype=float) if local_km2 is not None else 0.0)
    missing = accumulate(down, inflow)
    ups = pd.Series(np.flatnonzero(down >= 0)).groupby(down[down >= 0]).agg(list).to_dict()
    up = upstream_main(down, area, key)
    tree = cKDTree(seg_xy)
    todo = np.flatnonzero(np.asarray(eligible, bool) & (down < 0))
    todo = todo[np.lexsort((key[todo], -area[todo]))]          # biggest first: they get the best targets
    # Where each outlet is on REC2: at its end point or, failing that, further up its own river.
    chain_o, chain_x, chain_m = [], [], []
    for o in todo:
        x, m = int(o), 0.0
        while x >= 0 and m <= p.max_chain_m:
            chain_o.append(o)
            chain_x.append(x)
            chain_m.append(m)
            m += length[x]
            x = int(up[x])
    chain_x = np.array(chain_x, dtype=np.int64)
    hit = rec2.match(end_xy[chain_x], area[chain_x], _radius(p, area[chain_x]), p.match_ratio)
    start = {}
    for o, x, m, r in zip(chain_o, chain_x.tolist(), chain_m, hit.tolist(), strict=True):
        if r >= 0 and o not in start:
            start[o] = (x, m, r)
    lo = 1.0 - p.area_tol
    recs = []
    for o in todo.tolist():
        A = area[o]
        need = p.missing_frac * A
        x0, m0, r0 = start.get(o, (-1, np.nan, -1))
        rec = {"row": int(o), "area_km2": float(A), "end_x": float(end_xy[o, 0]), "end_y": float(end_xy[o, 1]),
               "rec2_nzsegment": int(rec2.nzseg[r0]) if r0 >= 0 else -1, "rec2_from_m": m0, "status": "",
               "target": -1, "first_hit": -1, "along_m": np.nan, "snap_m": np.nan, "up_m": 0.0, "via_head": False,
               "area_ratio": np.nan, "target_missing_km2": np.nan, "rec2_sea_m": np.nan,
               "largest_too_small_km2": np.nan, "largest_complete_km2": np.nan}
        recs.append(rec)
        if r0 < 0:
            rec["status"] = "no REC2 reach near the outlet's river"
            continue
        pts, along, sea = rec2.path(int(r0), end_xy[x0], p.step_m, p.max_walk_m + m0)
        if sea:
            rec["rec2_sea_m"] = float(along[-1] - m0)
        # Only path points at or below the outlet's end: the walk may start upstream, on the outlet's river.
        k0 = int(np.argmin(np.hypot(pts[:, 0] - end_xy[o, 0], pts[:, 1] - end_xy[o, 1]))) if x0 != o else 0
        hits = tree.query_ball_point(pts, p.snap_m)
        chosen, cycle, small, complete = None, False, 0.0, 0.0
        for k, h in enumerate(hits):
            if not h or k < k0:
                continue
            h = np.asarray(h)
            d = np.hypot(seg_xy[h, 0] - pts[k, 0], seg_xy[h, 1] - pts[k, 1])
            best = {}
            for j, dj in zip(seg_row[h].tolist(), d.tolist(), strict=True):
                if j != o and dj < best.get(j, np.inf):
                    best[j] = dj
            cands = []
            for j, dj in best.items():
                if area[j] < lo * A:
                    small = max(small, area[j])
                elif find(root[j]) == o:        # in the outlet's own catchment
                    cycle |= root[j] != o       # ... through an earlier link
                elif missing[j] < need:
                    complete = max(complete, area[j])
                else:
                    cands.append((dj + 100.0 * abs(math.log(area[j] / A)), key[j], j, dj))
            if cands:
                chosen = (k, *min(cands))
                break
        rec["largest_too_small_km2"] = small if small > 0 else np.nan
        rec["largest_complete_km2"] = complete if complete > 0 else np.nan
        if chosen is None:
            # too small: the next tile has the river but with much less area (its REC2 inflow went astray);
            # complete: the reaches there already have all their area (the outlet's would count twice)
            rec["status"] = ("would make a cycle" if cycle else
                             "reaches on the REC2 path too small" if small >= 0.1 * A and small >= complete else
                             "reaches on the REC2 path already complete" if complete > 0 else
                             "REC2 reaches the sea first" if sea else "no reach on the REC2 path")
            continue
        k, _, _, j, dj = chosen
        # The top of the continuation: upstream of j, along reaches that still lack the area, the reach
        # where an inflow of about the outlet's area came in. None found (the continuation joined a bigger
        # river before the edge of the next tile's core): j itself.
        head, stack, seen = None, [(j, 0.0)], {j}
        while stack and len(seen) < 2000:
            x, w = stack.pop()
            if need <= inflow[x] <= A / p.missing_frac:
                head = min(head or (np.inf,), (abs(math.log(inflow[x] / A)), w, key[x], x))
                continue
            for u in ups.get(x, ()):
                wu = w + length[u]
                if (u not in seen and area[u] >= lo * A and missing[u] >= need and new[u] == down[u]
                        and wu <= p.max_up_m):
                    seen.add(u)
                    stack.append((u, wu))
        target, walked = (head[3], head[1]) if head else (j, 0.0)
        new[o] = target
        parent[o] = find(root[target])
        claimed = A - missing[o]              # the outlet supplies its area, less what it lacks itself
        inflow[target] -= A
        x = target
        while x >= 0:
            missing[x] -= claimed
            x = new[x]
        ups.setdefault(target, []).append(o)
        rec.update(status="linked", target=int(target), first_hit=int(j), along_m=float(along[k] - along[k0]),
                   snap_m=float(dj), up_m=float(walked), via_head=bool(target != j), area_ratio=float(area[target] / A),
                   target_missing_km2=float(missing[target] + claimed))
    return new, pd.DataFrame(recs)
