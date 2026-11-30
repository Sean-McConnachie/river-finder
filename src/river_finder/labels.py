"""Known runnability labels (labels/known_runs.toml) mapped onto reach segments."""

from __future__ import annotations

import functools
import math
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Transformer

from . import country
from .names import fold, plain
from .regions import REPO_ROOT

CRS = country.crs()   # the working CRS (config/country.toml)

UNKNOWN, RUNNABLE, NOT_RUNNABLE = 0, 1, 2
_ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6}


@dataclass
class Section:
    region: str
    river: str
    status: str
    grade: str | None = None
    held_out: bool = False
    put_in: tuple | None = None
    take_out: tuple | None = None
    outlet: tuple | None = None
    upstream_km: float | None = None
    source: str = ""
    bbox: tuple | None = None  # WGS84 box limiting the name-only rule (national frames)
    coords: str = "sourced"    # put-in/take-out provenance: sourced | inferred | unstated | none
    extra: dict = field(default_factory=dict)


# ---------------------------------------------------------------------------- grades
# Three notations (rf-hyg.13 step 2; docs/new-region/03-known-runs.md §3.4):
# - International (NZ, AU, AW classes): "3", "4-4+", "III+", "V". A range is the mean of its ends ("3-4" -> 3.5),
#   + and - are a third of a grade. Read exactly as before rf-hyg.13, words and parentheses included ("3 (4 in high
#   water)" stays NaN), so New Zealand's labels do not change.
# - European WW (DKV guides, Rivermap, Czech guides), recognised by "WW" (or a ZW class): "WW III", "WW II+",
#   "WW III-IV (V)". Ranges and signs as above ("WW III-IV" -> 3.5); a grade in parentheses is a harder spot,
#   kept apart as ``Grade.hardest`` ("(V)" -> 5), not in the value; "(X)" / "(U)" is a spot to carry (``portage``).
# - Zahmwasser (touring water: ZW, ZWA, ZWB, ZWC) has no value on the 1-6 scale: NaN with reason "touring water"
#   and the class in ``Grade.touring``, until the owner decides whether touring water counts (03-known-runs Q7;
#   ZWA ~0.3, ZWB ~0.6, ZWC ~0.9 would be the mapping). A range from touring water up ("ZWC-WW I") takes its WW end.
# Unrunnable markers ("X", "U", "unfahrbar", "nesjízdné", "portage" as the whole grade, or "WW X") give no grade
# but ``Grade.not_runnable``: a negative record for that stretch (``status = "not_runnable"``), not a grade.
_SIGN = {"+": 1 / 3, "-": -1 / 3, "": 0.0}
_WW_MARK = re.compile(r"\bWW|\bZW[ABC]?\b")
_WW_PREFIX = re.compile(r"\bWW\s*")
# a grade token and its sign; a "-" followed by another grade separates a range ("III-IV"), else it is a minus
_WW_TOKEN = re.compile(r"(?<![A-Z0-9.])(ZW[ABC]?|VI|IV|V|III|II|I|X|U|[1-6](?:\.\d)?)"
                       r"(\+|-(?![\s\-–—]*(?:ZW|VI|IV|V|III|II|I|X|U|\d)))?(?![A-Z0-9])")
_WW_GAP = re.compile(r"[\s\-–—/,;]*")
_PARENS = re.compile(r"\(([^)]*)\)")
UNRUNNABLE = frozenset({"x", "u", "unfahrbar", "nicht fahrbar", "nesjizdne", "nesjizdny", "nesjizdna", "portage",
                        "unrunnable", "not runnable"})   # a whole grade string, folded (names.fold)


@dataclass(frozen=True)
class Grade:
    """A grade string read by :func:`grade_info`.

    ``value``: the grade on river-finder's 1-6 scale (what :func:`parse_grade` returns), NaN when there is none;
    ``hardest``: the harder spot a WW grade gives in parentheses ("WW III-IV (V)" -> 5), NaN none; ``not_runnable``:
    the string says the stretch cannot be paddled; ``portage``: a spot to carry on a graded stretch ("WW III (X)");
    ``touring``: the Zahmwasser class ("ZW", "ZWA", "ZWB" or "ZWC"; "" none); ``scale``: "ww" for the European
    notation, "" otherwise; ``reason``: why ``value`` is NaN ("missing", "unreadable", "touring water",
    "not runnable"), "" when it is not."""
    value: float = math.nan
    hardest: float = math.nan
    not_runnable: bool = False
    portage: bool = False
    touring: str = ""
    scale: str = ""
    reason: str = ""


def _international(text: str) -> float:
    """The grade before rf-hyg.13, unchanged: parts split at - / –, each a Roman or Arabic grade with an optional
    sign; parts that are not (words, parentheses) are skipped; the mean of the rest."""
    vals = []
    for part in re.split(r"\s*[-/–]\s*", str(text).strip().upper()):
        m = re.fullmatch(r"(VI|V|IV|III|II|I|\d(?:\.\d)?)\s*([+-]?)", part)
        if not m:
            continue
        base = float(_ROMAN.get(m.group(1), m.group(1)))
        vals.append(base + _SIGN[m.group(2)])
    return float(np.mean(vals)) if vals else math.nan


def _ww_tokens(s: str) -> list[tuple[str, str]] | None:
    """The grade tokens of a WW string (prefix removed) with their signs; None if anything else is in it."""
    out, pos = [], 0
    for m in _WW_TOKEN.finditer(s):
        if not _WW_GAP.fullmatch(s, pos, m.start()):
            return None
        out.append((m.group(1), m.group(2) or ""))
        pos = m.end()
    return out if _WW_GAP.fullmatch(s, pos) else None


def _ww_value(tok: str, sign: str) -> float:
    return float(_ROMAN.get(tok, tok)) + _SIGN[sign]


def _ww(u: str) -> Grade:
    hard, portage = [], False
    for inner in _PARENS.findall(u):
        toks = _ww_tokens(_WW_PREFIX.sub(" ", inner)) or []   # words in parentheses are not read
        portage |= any(t in ("X", "U") for t, _ in toks)
        hard += [_ww_value(t, s) for t, s in toks if t not in ("X", "U") and not t.startswith("ZW")]
    hardest = max(hard) if hard else math.nan
    toks = _ww_tokens(_WW_PREFIX.sub(" ", _PARENS.sub(" ", u)))
    if toks is None:
        return Grade(hardest=hardest, portage=portage, scale="ww", reason="unreadable")
    vals = [_ww_value(t, s) for t, s in toks if t not in ("X", "U") and not t.startswith("ZW")]
    touring = max((t for t, _ in toks if t.startswith("ZW")), default="")
    x = any(t in ("X", "U") for t, _ in toks)
    if vals:
        return Grade(float(np.mean(vals)), hardest, portage=portage or x, touring=touring, scale="ww")
    if touring:
        return Grade(hardest=hardest, portage=portage or x, touring=touring, scale="ww", reason="touring water")
    if x:
        return Grade(hardest=hardest, not_runnable=True, portage=portage, scale="ww", reason="not runnable")
    return Grade(hardest=hardest, portage=portage, scale="ww", reason="unreadable")


def grade_info(text: str | None) -> Grade:
    """Read a grade string in any of the notations above: international ('3' -> 3, '4-4+' -> 4.17, 'III+' -> 3.33),
    European WW ('WW III' -> 3, 'WW III-IV (V)' -> 3.5 with ``hardest`` 5), Zahmwasser ('ZWC': no value,
    ``touring`` 'ZWC') or an unrunnable marker ('unfahrbar': ``not_runnable``)."""
    if not text or not str(text).strip():
        return Grade(reason="missing")
    if fold(text) in UNRUNNABLE:
        return Grade(not_runnable=True, reason="not runnable")
    u = plain(text).upper()
    if _WW_MARK.search(u):
        return _ww(u)
    v = _international(text)
    return Grade(v, reason="" if math.isfinite(v) else "unreadable")


def parse_grade(text: str | None) -> float:
    """'3' -> 3, '4-4+' -> 4.17, 'III+' -> 3.33, 'V' -> 5, 'WW III-IV (V)' -> 3.5 (:func:`grade_info`'s value). NaN if
    missing, unreadable, touring water (ZW) or not runnable; :func:`grade_info` says which."""
    return grade_info(text).value


NOT_RUNNABLE_STATUS = "not_runnable"
NOT_RUNNABLE_PATH = REPO_ROOT / "labels" / "not_runnable.toml"


def status_of(status: str | None, grade: str | None) -> str:
    """A label's status: as written ("runnable" | "not_runnable"), else "not_runnable" when the grade is an unrunnable
    marker (``grade_info(...).not_runnable``: "X", "U", "portage", "unfahrbar" ...), else "runnable"."""
    if status:
        return str(status)
    return NOT_RUNNABLE_STATUS if grade_info(grade).not_runnable else "runnable"


def load_sections(path: Path | None = None) -> list[Section]:
    """The ``[[section]]`` entries of a label file (default ``labels/known_runs.toml``). ``status`` may be left out:
    it is then read from the grade (``status_of``). ``coords`` is "sourced" when the entry has a point, else "none";
    a ``coords`` field in the file ("sourced" | "inferred") overrides it."""
    path = path or REPO_ROOT / "labels" / "known_runs.toml"
    if not path.exists():
        return []
    out = []
    for d in tomllib.loads(path.read_text()).get("section", []):
        known = {f for f in Section.__dataclass_fields__ if f not in ("extra", "bbox", "coords")}
        kw = {k: (tuple(v) if isinstance(v, list) else v) for k, v in d.items() if k in known}
        kw["status"] = status_of(kw.get("status"), kw.get("grade"))
        s = Section(**kw, extra={k: v for k, v in d.items() if k not in known})
        s.coords = "sourced" if (s.put_in or s.take_out or s.outlet) else "none"
        if s.coords != "none" and d.get("coords") in ("sourced", "inferred"):
            s.coords = d["coords"]
        out.append(s)
    return out


def load_not_runnable(path: Path | None = None) -> list[Section]:
    """The known not-runnable stretches (``labels/not_runnable.toml``, written by ``nogo.build``; docs/not-runnable-
    labels.md): portages and spots paddlers do not run, each with a point (or the ends of a portage path) and its
    provenance. They are used to *measure* the models (``models.evaluate``'s ``not_runnable`` block) and are drawn red
    on the map; ``models.all_sections`` leaves them out, so no card's training changes. Entries without a point, or
    whose status is not "not_runnable", are dropped."""
    out = []
    for s in load_sections(path or NOT_RUNNABLE_PATH):
        if s.status == NOT_RUNNABLE_STATUS and (s.put_in or s.take_out):
            out.append(s)
    return out


# ---------------------------------------------------------------------------- name-rule pieces
# A section placed by river name picks up every steep reach with that name, which can be several pieces:
# steep bits of one river split by flatter or smaller reaches, but also a stream with the same name in
# another valley, or the other fork of a river whose branches share its name. ``one_path`` joins the
# pieces that follow each other down the river and keeps one downstream path.
GAP_REACHES = 2          # a gap of at most this many reaches joins two pieces, whatever the gap reaches are,
GAP_M = 1000.0           # and so does a gap of at most this length;
RIVER_GAP_M = 10_000.0   # a longer gap joins them only while it stays on the river (same name or unnamed)


def _links(rows: np.ndarray, down, length_m, names, name: str) -> np.ndarray:
    """For each reach of ``rows``, the position in ``rows`` of the first reach of ``rows`` below it, if the
    reaches in between pass the gap rule (``GAP_REACHES``, ``GAP_M``, ``RIVER_GAP_M``); -1 otherwise."""
    pos = {int(r): i for i, r in enumerate(rows)}
    par = np.full(len(rows), -1, dtype=np.int64)
    for i, r in enumerate(rows):
        cur, n, m, river = int(down[r]), 0, 0.0, True
        while cur >= 0 and cur not in pos:
            n += 1
            m += float(length_m[cur])
            river = river and (not names[cur] or names[cur] == name)
            if not (n <= GAP_REACHES or m <= GAP_M or (river and m <= RIVER_GAP_M)) or n > 5000:
                cur = -1
                break
            cur = int(down[cur])
        if cur >= 0:
            par[i] = pos[cur]
    return par


def _components(par: np.ndarray) -> list[np.ndarray]:
    parent = np.arange(len(par))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, j in enumerate(par):
        if j >= 0:
            parent[find(i)] = find(j)
    roots = np.array([find(i) for i in range(len(par))])
    return [np.flatnonzero(roots == r) for r in np.unique(roots)]


def one_path(rows, down, length_m, area, names, name: str, xy=None, points=(), outlet=None
             ) -> tuple[np.ndarray, dict]:
    """Keep one downstream path of a name-rule match.

    ``rows`` are the name-matched reaches (frame row indices); ``down``, ``length_m``, ``area`` and
    ``names`` are whole-frame arrays (``names`` as compared with ``name``; "" for unnamed reaches).
    Reaches are joined into pieces down the network (gap rule in ``_links``). The piece kept is the one
    nearest the section's ``points`` (NZTM x, y; needs ``xy``, the reach midpoints, shape (n, 2)); then,
    if the river's mouth is known (``outlet``, NZTM x, y), one whose water flows past it (so a stream
    with the same name in another catchment loses); then the longest (ties: larger catchment). If that
    piece forks (two branches with the name), only one branch is kept: the path from one top reach down
    to the piece's bottom, chosen by the points, then length. Returns the kept rows (sorted) and
    ``{"pieces", "branches", "dropped_reaches", "dropped_km", "gap_rows"}``: pieces and branches as
    found, before dropping; ``gap_rows`` are the reaches between kept reaches that the gap rule bridged
    (on the path, not in the match).
    """
    rows = np.unique(np.asarray(rows, dtype=np.int64))
    info = {"pieces": 0, "branches": 0, "dropped_reaches": 0, "dropped_km": 0.0,
            "gap_rows": np.array([], dtype=np.int64)}
    if not len(rows):
        return rows, info
    L = np.asarray(length_m, dtype=float)
    A = np.asarray(area, dtype=float)
    par = _links(rows, down, L, names, name)
    pts = np.asarray(points, dtype=float).reshape(-1, 2) if xy is not None else np.zeros((0, 2))

    def rank(members: np.ndarray, top: int | None = None):
        r = rows[members]
        near = mouth = 0.0
        if len(pts):   # summed distance from each point to its nearest reach, to 50 m
            d = np.hypot(xy[r, 0][:, None] - pts[None, :, 0], xy[r, 1][:, None] - pts[None, :, 1]).min(axis=0)
            near = float(np.round(d / 50.0).sum())
        if outlet is not None and xy is not None and top is None:
            # how close the piece's water passes to the river's mouth (the walk down to the network's end), to 100 m
            walk = [int(r[np.argmax(A[r])])]
            cur = int(down[walk[0]])
            while cur >= 0 and len(walk) < 50_000:
                walk.append(cur)
                cur = int(down[cur])
            mouth = float(np.round(np.hypot(xy[walk, 0] - outlet[0], xy[walk, 1] - outlet[1]).min() / 100.0))
        return (near, mouth, -float(L[r].sum()), -float(A[rows[top]] if top is not None else A[r].max()))

    pieces = _components(par)
    best = min(pieces, key=rank)
    inside = set(best.tolist())
    fed = {int(par[i]) for i in best if par[i] >= 0}
    heads = [int(i) for i in best if int(i) not in fed]
    paths = []
    for h in heads:
        p, j, seen = [], h, set()
        while j >= 0 and j in inside and j not in seen:
            seen.add(j)
            p.append(j)
            j = int(par[j])
        paths.append((np.array(p, dtype=np.int64), h))
    if len(paths) > 1:
        keep = min(paths, key=lambda ph: rank(ph[0], ph[1]))[0]
    else:
        keep = best   # one top reach: the piece is one path already (or a loop in a broken network)
    kept = np.sort(rows[keep])
    gone = np.setdiff1d(rows, kept)
    # the reaches the gap rule bridged between kept reaches (on the path, but not part of the match)
    within, gap = set(keep.tolist()), []
    for i in keep:
        if par[i] >= 0 and int(par[i]) in within:
            cur = int(down[rows[i]])
            while cur >= 0 and cur != rows[par[i]] and len(gap) < 100_000:
                gap.append(cur)
                cur = int(down[cur])
    info.update(pieces=len(pieces), branches=max(len(heads), 1), dropped_reaches=int(len(gone)),
                dropped_km=round(float(L[gone].sum()) / 1000.0, 2), gap_rows=np.unique(np.array(gap, dtype=np.int64)))
    return kept, info


@functools.cache
def _river_outlets() -> dict:
    from .regions import list_regions, load_region

    out = {}
    for rid in list_regions():
        for k in load_region(rid).known_runs:
            if len(k.outlet_wgs84) == 2 and all(math.isfinite(v) for v in k.outlet_wgs84):
                out[(rid, k.river)] = tuple(float(v) for v in k.outlet_wgs84)
    return out


def river_outlet(s: Section) -> tuple | None:
    """NZTM (x, y) of the river's mouth for a reference river (``regions/<region>.toml`` known_runs
    ``outlet_wgs84``; ``extra["reference_region"]`` when the section was moved to a national region), else
    None. The name rule uses it to tell the river from same-name streams in other catchments."""
    p = _river_outlets().get(((s.extra or {}).get("reference_region", s.region), s.river))
    return Transformer.from_crs("EPSG:4326", CRS, always_xy=True).transform(*p) if p else None


def pieces_note(info: dict) -> str:
    """'' for a match that was one path, else e.g. '1 of 3 pieces' or '1 of 3 pieces, 1 of 2 branches'."""
    parts = []
    if info.get("pieces", 0) > 1:
        parts.append(f"1 of {info['pieces']} pieces")
    if info.get("branches", 0) > 1:
        parts.append(f"1 of {info['branches']} branches")
    return ", ".join(parts)


def _nearest_segment(g: pd.DataFrame, lonlat, river: str | None = None, max_m: float = 400.0) -> int:
    x, y = Transformer.from_crs("EPSG:4326", CRS, always_xy=True).transform(*lonlat)
    cand = g[(g["area_km2"] >= 1.0) & ((g["river"] == river) if river else True)]
    if cand.empty:
        return -1
    from shapely.geometry import Point

    p = Point(x, y)
    d = cand.geometry.distance(p)
    i = d.idxmin()
    return int(i) if d[i] <= max_m else -1


def section_placement(g: pd.DataFrame, s: Section) -> tuple[list[int], str, dict]:
    """Row indices (positional == seg_id) of the segments a section covers, how they were placed ("put-in
    to take-out", "outlet + length", "name" or e.g. "name (1 of 3 pieces)") and, for the name rule, what
    ``one_path`` dropped."""
    down = g["down_seg"].to_numpy()
    up = g["up_seg"].to_numpy() if "up_seg" in g else None
    if s.put_in and s.take_out:
        a, b = _nearest_segment(g, s.put_in), _nearest_segment(g, s.take_out)
        out, cur = [], a
        while 0 <= cur and len(out) < 2000:
            out.append(cur)
            if cur == b:
                return out, "put-in to take-out", {}
            cur = down[cur]
        return [], "put-in to take-out", {}
    if s.outlet and s.upstream_km and up is not None:
        a = _nearest_segment(g, s.outlet, s.river)
        out, cur, km = [], a, 0.0
        L = g["length_m"].to_numpy()
        while cur >= 0 and km < s.upstream_km:
            out.append(cur)
            km += L[cur] / 1000.0
            cur = up[cur]
        return out, "outlet + length", {}
    grad = g["grad_s"] if "grad_s" in g else g["gradient_m_per_km"]
    m = ((g["river"] == s.river) & (grad >= 10.0) & (g["area_km2"] >= 2.0)).to_numpy().copy()
    pts = [p for p in (s.put_in, s.take_out, s.outlet) if p]
    mouth = river_outlet(s)
    need_xy = bool(pts) or mouth is not None
    mid = g.geometry.interpolate(0.5, normalized=True) if m.any() and (s.bbox is not None or need_xy) else None
    if s.bbox is not None and m.any():
        lon, lat = Transformer.from_crs(CRS, "EPSG:4326", always_xy=True).transform(
            mid.x.to_numpy(), mid.y.to_numpy())
        x0, y0, x1, y1 = s.bbox
        m &= (lon >= x0) & (lon <= x1) & (lat >= y0) & (lat <= y1)
    to_m = Transformer.from_crs("EPSG:4326", CRS, always_xy=True)
    xy = np.column_stack([mid.x.to_numpy(), mid.y.to_numpy()]) if need_xy and mid is not None else None
    rows, info = one_path(np.flatnonzero(m), down, g["length_m"].to_numpy(), g["area_km2"].to_numpy(),
                          g["river"].fillna("").to_numpy(), s.river, xy=xy,
                          points=[to_m.transform(*p) for p in pts], outlet=mouth)
    note = pieces_note(info)
    return [int(r) for r in rows], f"name ({note})" if note else "name", info


def section_segments(g: pd.DataFrame, s: Section) -> list[int]:
    """Row indices (positional == seg_id) of the segments a section covers (``section_placement``)."""
    return section_placement(g, s)[0]


def segment_labels(g: pd.DataFrame, region: str, sections: list[Section] | None = None):
    """Per-segment arrays: status (0 unknown / 1 runnable / 2 not runnable), grade (NaN if unknown),
    held_out flag, and label index into the region's sections (-1 none)."""
    g = g.reset_index(drop=True)
    secs = [s for s in (sections if sections is not None else load_sections()) if s.region == region]
    status = np.zeros(len(g), dtype=int)
    grade = np.full(len(g), np.nan)
    held = np.zeros(len(g), dtype=bool)
    lab = np.full(len(g), -1)
    for k, s in enumerate(secs):
        idx = section_segments(g, s)
        code = NOT_RUNNABLE if s.status == NOT_RUNNABLE_STATUS else RUNNABLE
        status[idx] = np.maximum(status[idx], code)
        gr = parse_grade(s.grade)
        if math.isfinite(gr):
            grade[idx] = np.fmax(grade[idx], gr)
        held[idx] |= s.held_out
        lab[idx] = k
    return status, grade, held, lab, secs
