"""Per-region files the web app reads in addition to the viewer files (``viewer_nz``, ``models
viewer``, ``external attach``). Written into the viewer data directory (default ``data/viewer_nz``):

| file | contents |
|---|---|
| ``<vid>_sections.json`` | known whitewater sections placed on the region's viewer reaches |
| ``<vid>_access.json`` | roads, private / permit-only roads, 4WD tracks and closed roads, foot tracks (OSM) |
| ``gauges.json`` | national river-flow gauges (NIWA flood-statistics sites) and rain gauges (NIWA CliFlo) |
| ``<vid>_hydro.json`` | hydro-diverted, regulated and reservoir reaches (``hydro.py``, ``config/hydro.toml``) |
| ``<vid>_aerial.json`` | LINZ aerial photo survey over each viewer reach (``aerial.py``; ``write_aerial``) |
| ``<vid>_geo.json`` | rock type of each viewer reach: bed, valley walls, upstream (``geology.py``; ``write_geology``) |
| ``<vid>_nogo.json`` | known not-runnable stretches (portages, spots nobody runs; ``nogo.py``; ``write_nogo``) |

Sections come from ``labels/known_runs.toml`` (local knowledge) and ``labels/guide_research.json``
(NZ RiverGuide, packraftingtrips.nz and others), placed with ``models.map_section``. Each record:
``id, river, section, grade, gnum`` (stated grade as a number), ``gmin, gmax`` (incl. hardest
rapid), ``src`` (riverguide | packrafting | other | local),
``srcName, desc, putIn, takeOut`` ([lat, lon]), ``putInDesc, takeOutDesc, coords`` (sourced |
inferred | none), ``gauge, flow, len`` (km), ``time, hazards, deaths, popularity, links``
([{t, u}]), ``how`` (placement method, e.g. "put-in to take-out" or "name (1 of 3 pieces)"),
``dropped``, ``gap`` and ``m`` (viewer reach indices).

``dropped`` flags a section placed by river name whose name match was not one downstream path: null
when nothing was dropped, else ``{pieces, branches, km}``: how many other pieces (same-name reaches
that do not join this one down the river, e.g. a stream with the same name in another valley) and
other branches (the other fork, where the river's branches share its name) were left out, and their
length. The section is the one path kept (``labels.one_path``); ``gap`` (viewer reach indices, often
empty) are the flatter or smaller reaches between its steep pieces along that path: not part of the
section, but they join its pieces into one line down the river.
"""

from __future__ import annotations

import base64
import json
import re
from dataclasses import replace
from pathlib import Path

import numpy as np

from . import country
from .labels import Section, load_sections, parse_grade
from .names import slug as name_slug
from .regions import REPO_ROOT, list_regions, load_region

RESEARCH = REPO_ROOT / "labels" / "guide_research.json"


def source_group(s: Section) -> str:
    """riverguide | packrafting | local | other: the Known-rivers layer's "by source" groups. A known_runs.toml entry is
    "local" also when its ``extra`` holds the file's own keys (``put_in_river`` ..., ``coords``): only a research
    record (``research.load_research``: ``id``, ``primary_source``, ``region_raw``) is grouped by its source."""
    ex = s.extra or {}
    p = str(ex.get("primary_source") or "").lower()
    if not {"id", "primary_source", "region_raw"} & set(ex):
        return "local"
    if "riverguide" in p:
        return "riverguide"
    if "packrafting" in p:
        return "packrafting"
    return "other"


def _research_records() -> dict:
    if not RESEARCH.exists():
        return {}
    return {r["id"]: r for r in json.loads(RESEARCH.read_text())["sections"]}


def _slug(text: str) -> str:
    return name_slug(text)


def _num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return round(f, 2) if np.isfinite(f) else None


def dropped_record(info: dict | None) -> dict | None:
    """``{pieces, branches, km}`` left out by the name rule (``labels.one_path``), None if nothing was."""
    if not info or not info.get("dropped_reaches"):
        return None
    return {"pieces": max(int(info.get("pieces", 1)) - 1, 0), "branches": max(int(info.get("branches", 1)) - 1, 0),
            "km": round(float(info.get("dropped_km", 0.0)), 2)}


def section_record(s: Section, members: list[int], how: str, research: dict | None = None,
                   info: dict | None = None, gap: list[int] | None = None) -> dict:
    ex = s.extra or {}
    rec = (research or {}).get(ex.get("id"), {})
    grp = source_group(s)
    latlon = lambda p: [round(p[1], 6), round(p[0], 6)] if p else None  # noqa: E731 (lon, lat) -> [lat, lon]
    return {
        "id": ex.get("id") or f"local:{s.region}:{_slug(s.river)}",
        "river": s.river, "section": ex.get("section") or "", "grade": s.grade or "",
        "gnum": _num(parse_grade(s.grade)),
        "gmin": _num(ex.get("grade_min")), "gmax": _num(ex.get("grade_max")),
        "src": grp,
        "srcName": ex.get("primary_source") or ("Local knowledge (known_runs.toml)" if grp == "local" else "Other"),
        "desc": ex.get("description") or (s.source if grp == "local" else ""),
        "putIn": latlon(s.put_in), "takeOut": latlon(s.take_out),
        "putInDesc": ex.get("put_in_description") or "", "takeOutDesc": ex.get("take_out_description") or "",
        "coords": s.coords, "gauge": ex.get("gauge") or "", "flow": ex.get("flow_notes") or "",
        "len": _num(ex.get("length_km")), "time": ex.get("time") or "",
        "hazards": list(ex.get("hazards") or []), "deaths": len(ex.get("deaths") or []),
        "popularity": ex.get("popularity") or "", "status": s.status,
        "links": [{"t": x.get("title") or x.get("url"), "u": x["url"]} for x in rec.get("sources", []) if x.get("url")],
        "how": how, "dropped": dropped_record(info), "gap": [int(v) for v in (gap or [])],
        "m": [int(v) for v in members],
    }


def _in_box(s: Section, box, pad: float = 0.02) -> bool:
    x0, y0, x1, y1 = box
    pts = [p for p in (s.put_in, s.take_out, s.outlet) if p]
    return any(x0 - pad <= p[0] <= x1 + pad and y0 - pad <= p[1] <= y1 + pad for p in pts)


def reference_sections(rid: str) -> list[Section]:
    """Sections that belong to a 5 m reference area: its known_runs.toml entries (name rule limited
    to its box) and research sections with a point inside its box."""
    from .research import load_research

    box = tuple(load_region(rid).bbox_wgs84)
    local = [replace(s, bbox=box) for s in load_sections() if s.region == rid]
    research = [replace(s, bbox=box) for s in load_research() if _in_box(s, box)]
    return local + research


def _records(frame, sections: list[Section], research: dict) -> list[dict]:
    from .models import _Index, map_section

    idx = _Index(frame)
    vi = frame["vi"].to_numpy()
    out = []
    for s in sections:
        info: dict = {}
        rows, how = map_section(frame, s, idx, info)
        members = [int(vi[r]) for r in rows if vi[r] >= 0]
        gap = [int(vi[r]) for r in info.get("gap_rows", []) if vi[r] >= 0]
        if members:
            out.append(section_record(s, members, how, research, info, gap))
    return out


def write_sections(data_dir: Path, log=print) -> dict:
    """``<vid>_sections.json`` for every region in ``regions_index.json``."""
    from .models import all_sections, national_table, reference_frame
    from .nzscore import slug

    index = json.loads((data_dir / "regions_index.json").read_text())
    ids = {e["id"] for e in index}
    research = _research_records()
    counts = {}
    refs = [r for r in list_regions() if r in ids]
    for rid in refs:
        recs = _records(reference_frame(rid, guide_regions=False), reference_sections(rid), research)
        (data_dir / f"{rid}_sections.json").write_text(json.dumps(recs, ensure_ascii=False, separators=(",", ":")))
        counts[rid] = len(recs)
        log(f"sections: {rid} {len(recs)}")
    national = [e["id"] for e in index if e["id"] not in refs]
    if national:
        t = national_table()
        sections = all_sections()
        from .models import _Index, map_section

        idx = _Index(t)
        infos: list[dict] = [{} for _ in sections]
        mapped = [(s, *map_section(t, s, idx, info), info) for s, info in zip(sections, infos, strict=True)]
        reg, vi = t["region"].to_numpy(), t["vi"].to_numpy()
        by_vid: dict[str, list[dict]] = {}
        for s, rows, how, info in mapped:
            for name in sorted({str(reg[r]) for r in rows}):
                members = [int(vi[r]) for r in rows if reg[r] == name and vi[r] >= 0]
                gap = [int(vi[r]) for r in info.get("gap_rows", []) if reg[r] == name and vi[r] >= 0]
                if members:
                    by_vid.setdefault(slug(name), []).append(section_record(s, members, how, research, info, gap))
        for vid in national:
            recs = by_vid.get(vid, [])
            (data_dir / f"{vid}_sections.json").write_text(json.dumps(recs, ensure_ascii=False, separators=(",", ":")))
            counts[vid] = len(recs)
            log(f"sections: {vid} {len(recs)}")
    return counts


# ---------------------------------------------------------------------------- known not-runnable stretches
NOGO_SOURCES = {"riverguide": "NZ RiverGuide (Whitewater NZ)", "osm": "OpenStreetMap", "other": "Run labels"}


def nogo_record(s: Section, members: list[int]) -> dict:
    """One known not-runnable stretch (``labels.load_not_runnable``, ``nogo.py``) for ``<vid>_nogo.json``: ``id, river,
    name, kind, src`` (riverguide | osm | other), ``srcName, summary`` (our own words), ``snippet`` (a few words of the
    source), ``links`` ([{t, u}]), ``spot`` ([lat, lon]: the point, or the upstream end of a portage path), ``ends``
    (both ends of a path, null for one spot), ``coords`` (sourced | inferred), ``method`` (how it was located),
    ``section`` (the guide section it lies on), ``retrieved``, ``reviewed`` and ``m`` (viewer reach indices)."""
    ex = s.extra or {}
    src = str(s.source or "")
    grp = "riverguide" if src.startswith("riverguide") else "osm" if src == "osm" else "other"
    ll = lambda p: [round(p[1], 6), round(p[0], 6)] if p else None  # noqa: E731 (lon, lat) -> [lat, lon]
    url = ex.get("url") or ""
    sec = f" - {ex['section_title']}" if ex.get("section_title") else ""
    title = {"riverguide": f"NZ RiverGuide: {s.river}{sec}", "osm": "OpenStreetMap feature"}.get(grp, "Source")
    return {"id": ex.get("id") or f"nogo:{_slug(s.river)}", "river": s.river, "name": ex.get("name") or "",
            "kind": ex.get("kind") or "", "src": grp, "srcName": NOGO_SOURCES[grp], "summary": ex.get("summary") or "",
            "snippet": ex.get("snippet") or "", "links": [{"t": title, "u": url}] if url else [],
            "spot": ll(s.put_in), "ends": [ll(s.put_in), ll(s.take_out)] if s.put_in != s.take_out else None,
            "coords": s.coords, "method": ex.get("method") or "", "section": ex.get("section_title") or "",
            "retrieved": ex.get("retrieved") or "", "reviewed": ex.get("reviewed") or "",
            "m": [int(v) for v in members]}


def write_nogo(data_dir: Path, log=print) -> dict:
    """``<vid>_nogo.json`` for every region in ``regions_index.json``: the known not-runnable stretches (portages and
    spots nobody runs; ``labels/not_runnable.toml``) placed on its viewer reaches with ``nogo.place_section`` (the
    known runs' placement code). ``{"v": 1, "version": <labels version>, "r": [nogo_record, ...]}``; the map draws them
    red and the river details name them (``pages/map/51-nogo.js``)."""
    from . import nogo as NG
    from .models import _Index, national_table, reference_frame
    from .nzscore import slug

    index = json.loads((data_dir / "regions_index.json").read_text())
    secs = NG.all_not_runnable()
    head = {"v": 1, "version": NG.labels_version()}
    refs = set(list_regions())
    by_vid: dict[str, list[dict]] = {}
    national = [e["id"] for e in index if e["id"] not in refs]
    if national and secs:
        t = national_table()
        reg, vi = t["region"].to_numpy(), t["vi"].to_numpy()
        for s, rows in NG.stretches(t, secs):
            for name in sorted({str(reg[r]) for r in rows}):
                members = [int(vi[r]) for r in rows if reg[r] == name and vi[r] >= 0]
                if members:
                    by_vid.setdefault(slug(name), []).append(nogo_record(s, members))
    for e in index:
        if e["id"] in refs and secs:
            box = tuple(load_region(e["id"]).bbox_wgs84)
            inside = [s for s in secs if _in_box(s, box)]
            if inside:
                f = reference_frame(e["id"], guide_regions=False)
                idx, vi = _Index(f), f["vi"].to_numpy()
                for s in inside:
                    rows, _, _, problem = NG.place_section(f, idx, s)
                    members = [int(vi[r]) for r in rows if vi[r] >= 0]
                    if not problem and members:
                        by_vid.setdefault(e["id"], []).append(nogo_record(s, members))
    counts = {}
    for e in index:
        recs = by_vid.get(e["id"], [])
        (data_dir / f"{e['id']}_nogo.json").write_text(json.dumps(head | {"r": recs}, ensure_ascii=False,
                                                                   separators=(",", ":")))
        counts[e["id"]] = len(recs)
    log("nogo: " + (", ".join(f"{k} {v}" for k, v in counts.items() if v) or "no stretches") + " known not-runnable "
        "stretches")
    return counts


# ---------------------------------------------------------------------------- hydro-affected reaches
def hydro_record(h, vi, cfg) -> dict:
    """``<vid>_hydro.json`` for one region: ``h`` the ``hydro.classify`` columns of its reaches, ``vi`` their viewer
    index (-1 not shown). Layout: ``{"classes": ["", "diverted", "regulated", "reservoir"], "exclude": [classes the
    lists leave out of new leads], "notes": {class: text}, "schemes": [{id, name, operator, note, src: [url]}],
    "r": [[viewer reach, class index, scheme index, share %], ...]}``, flagged reaches only."""
    from . import hydro as H

    cls = h["hydro"].astype(str).to_numpy()
    sch = h["hydro_scheme"].astype(str).to_numpy()
    share = h["hydro_share"].to_numpy(dtype=float)
    vi = np.asarray(vi)
    rows = np.flatnonzero((cls != "") & (vi >= 0))
    ids = sorted({sch[r] for r in rows})
    sidx = {s: i for i, s in enumerate(ids)}
    by_id = {s.id: s for s in cfg.schemes}
    rows = rows[np.argsort(vi[rows])]
    schemes = [{"id": s, "name": by_id[s].name, "operator": by_id[s].operator, "note": " ".join(by_id[s].note.split()),
                "src": list(by_id[s].sources)} for s in ids]
    return {"classes": list(H.CLASSES), "exclude": list(cfg.audit_exclude), "notes": dict(H.NOTES), "schemes": schemes,
            "r": [[int(vi[r]), H.CLASSES.index(cls[r]), sidx[sch[r]], round(100 * min(float(share[r]), 1.0))]
                  for r in rows]}


def write_hydro(data_dir: Path, log=print) -> dict:
    """``<vid>_hydro.json`` (see ``hydro_record``) for every region in ``regions_index.json``: national regions from
    ``data/nz/hydro.pkl`` (``hydro attach``; computed now if it is missing or stale), 5 m reference areas
    classified on their own network. Off with ``[web] enabled = false`` in ``config/hydro.toml``."""
    from . import hydro as H
    from .models import national_table, reference_frame
    from .nzscore import slug

    cfg = H.load_config()
    if not cfg.web:
        log("hydro: [web] enabled = false in config/hydro.toml; no <region>_hydro.json written")
        return {}
    index = json.loads((data_dir / "regions_index.json").read_text())
    refs = set(list_regions())
    counts = {}
    nat = [e["id"] for e in index if e["id"] not in refs]
    if nat:
        t = national_table()
        h = H.columns(t)
        reg = t["region"].map({r: slug(r) for r in t["region"].unique()}).to_numpy()
        for vid in nat:
            sel = np.flatnonzero(reg == vid)
            rec = hydro_record(h.iloc[sel], t["vi"].to_numpy()[sel], cfg)
            (data_dir / f"{vid}_hydro.json").write_text(json.dumps(rec, ensure_ascii=False, separators=(",", ":")))
            counts[vid] = len(rec["r"])
    for e in index:
        if e["id"] in refs:
            f = reference_frame(e["id"], guide_regions=False)
            rec = hydro_record(H.classify(f, cfg), f["vi"].to_numpy(), cfg)
            (data_dir / f"{e['id']}_hydro.json").write_text(json.dumps(rec, ensure_ascii=False, separators=(",", ":")))
            counts[e["id"]] = len(rec["r"])
    log("hydro: " + ", ".join(f"{k} {v}" for k, v in counts.items()) + " flagged viewer reaches")
    return counts


# ---------------------------------------------------------------------------- aerial photo coverage
def unpack_coords(blob: bytes, head: dict) -> list[np.ndarray]:
    """The reach lines (``[[lon, lat], ...]`` arrays, viewer order) of a ``viewer_nz.pack_segments`` buffer."""
    n, C = int(head["n"]), head["coords"]
    cnt = np.frombuffer(blob, "<u2", n, C["count"]).astype(np.int64)
    first = np.frombuffer(blob, "<i4", 2 * n, C["first"]).reshape(n, 2).astype(np.int64)
    d = np.frombuffer(blob, "<i2", 2 * int(C["ndelta"]), C["delta"]).reshape(-1, 2).astype(np.int64)
    out, p = [], 0
    for i in range(n):
        k = int(cnt[i]) - 1
        out.append(np.vstack([first[i], first[i] + np.cumsum(d[p:p + k], axis=0)]) * C["scale"])
        p += k
    return out


def reach_lines(data_dir: Path, entry: dict) -> list[np.ndarray] | None:
    """A region's viewer reaches as ``[[lon, lat], ...]`` arrays in viewer order (``Region.segments.c``): inline
    in ``<vid>.json`` (5 m reference areas) or packed in ``<vid>_seg.txt``; None when the files are missing."""
    import base64

    src = data_dir / entry.get("src", f"{entry['id']}.json")
    if not src.exists():
        return None
    meta = json.loads(src.read_text())
    S = meta.get("segments")
    if isinstance(S, dict) and "c" in S:
        return [np.asarray(c, dtype=float).reshape(-1, 2) for c in S["c"]]
    if meta.get("segB64") and meta.get("segHead") and (data_dir / meta["segB64"]).exists():
        return unpack_coords(base64.b64decode((data_dir / meta["segB64"]).read_text()), meta["segHead"])
    return None


def _to_nztm(lines: list[np.ndarray]) -> list[np.ndarray]:
    from pyproj import Transformer

    if not lines:
        return []
    from .aerial import NZTM

    tr = Transformer.from_crs("EPSG:4326", NZTM, always_xy=True)   # the aerial footprints' CRS
    allc = np.concatenate(lines)
    x, y = tr.transform(allc[:, 0], allc[:, 1])
    return np.split(np.column_stack([x, y]), np.cumsum([len(c) for c in lines])[:-1])


def write_aerial(data_dir: Path, refresh: bool = False, log=print) -> dict:
    """``<vid>_aerial.json`` for every region in ``regions_index.json``: the LINZ aerial photo survey over each
    viewer reach (``aerial.py``; the file format is in ``web/README.md``). Needs no key; the STAC survey table,
    the Basemaps layer list and the footprints are cached in ``data/nz/aerial/`` (``refresh`` fetches the tables
    again)."""
    from . import aerial as A

    country.require_nz("the LINZ aerial photo coverage (aerial.py)")
    ranked, rule = A.rank(A.surveys(refresh, log), A.basemaps_layers(refresh, log), log=log)
    log(f"aerial: {len(ranked)} surveys can be on top at zoom {A.ZOOM} (ranked by {rule})")
    index = json.loads((data_dir / "regions_index.json").read_text())
    boxes = [[e["bounds"][0][1], e["bounds"][0][0], e["bounds"][1][1], e["bounds"][1][0]] for e in index]
    need = [r for r in ranked if any(A.overlaps(r["bbox"], b) for b in boxes)]
    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(8) as ex:
        fps = dict(zip([r["slug"] for r in need], ex.map(A.footprint, need), strict=True))
    counts = {}
    for e, box in zip(index, boxes, strict=True):
        lines = reach_lines(data_dir, e)
        if lines is None:
            log(f"aerial: {e['id']} skipped (no viewer reaches)")
            continue
        sub = [r for r in need if A.overlaps(r["bbox"], box)]
        rec = A.region_record(_to_nztm(lines), sub, [fps.get(r["slug"]) for r in sub], rule)
        path = data_dir / f"{e['id']}_aerial.json"
        path.write_text(json.dumps(rec, ensure_ascii=False, separators=(",", ":")))
        st = rec["stats"]
        counts[e["id"]] = st
        log(f"aerial: {e['id']} {st['covered']}/{st['reaches']} reaches ({st['kmCovered']:.0f} of {st['km']:.0f} km) "
            f"under {len(rec['surveys'])} surveys, {path.stat().st_size / 1e3:.0f} kB")
    return counts


# ---------------------------------------------------------------------------- rock type (rf_lith geology)
# <vid>_geo.json (web/README.md): per viewer reach one byte per class, band, share and name index, the wall distance
# as uint16 m, packed plane by plane (uint16 planes first) and base64-encoded in "data"; 255 = no value.
GEO_NONE = 255
GEO_FIELDS = (
    ("wallD", "u16", "distance from the midpoint to the nearest consolidated unit, m (0 on rock; cap: none)"),
    ("bed", "u8", "rf_lith class at the midpoint (index into classes)"),
    ("bedS", "u8", "its strength band (ISRM 1981: 1 < 5 MPa ... 5 > 100 MPa; 0 no data)"),
    ("bedF", "u8", "bits: 1 consolidated, 2 karst"),
    ("bedRock", "u8", "GNS main rock of the unit (index into rocks)"),
    ("bedUnit", "u8", "GNS simple name of the unit (index into units)"),
    ("wall", "u8", "rf_lith class of the nearest consolidated unit within the cap (on rock: the bed's own)"),
    ("wallS", "u8", "its strength band"),
    ("wallRock", "u8", "its GNS main rock (index into rocks)"),
    ("hardUp", "u8", "catchment share on strength >= 4, % (hard_up_s4)"),
    ("karstUp", "u8", "catchment share on karst units, % (karst_up_rf)"),
    ("up1", "u8", "rf_lith class with the largest catchment share"), ("up1f", "u8", "its share, %"),
    ("up2", "u8", "second class upstream"), ("up2f", "u8", "its share, %"),
    ("up3", "u8", "third class upstream"), ("up3f", "u8", "its share, %"),
)
GEO_SOURCE = {"id": "geology", "title": "Geological Map of New Zealand 1:250 000, 4th ed. (2023)", "scale": 250000,
              "accuracy_m": 250}
_TIME_WORDS = ("holocene|pleistocene|pliocene|miocene|oligocene|eocene|paleocene|neogene|paleogene|quaternary|"
               "tertiary|cretaceous|jurassic|triassic|permian|carboniferous|devonian|silurian|ordovician|cambrian")
_NO_ROCK = {"", "none", "unknown", "nan"}


def gns_name(text: str) -> str:
    """A GNS simple name (stored lower case) written as the map writes it: "late pleistocene river deposits" ->
    "Late Pleistocene river deposits", "basement (eastern province) sedimentary rocks" -> "Basement (Eastern Province)
    sedimentary rocks"."""
    t = " ".join(str(text or "").split())
    if t.lower() in _NO_ROCK:
        return ""
    t = re.sub(rf"\b(?:(early|middle|late)\s+)?({_TIME_WORDS})\b",
               lambda m: " ".join(w.capitalize() for w in m.group(0).split()), t, flags=re.I)
    t = re.sub(r"\(([^)]*)\)", lambda m: "(" + " ".join(w.capitalize() for w in m.group(1).split()) + ")", t)
    return t[:1].upper() + t[1:]


def _names(values: np.ndarray, limit: int = GEO_NONE) -> tuple[list[str], np.ndarray]:
    """Distinct non-empty strings of ``values``, most frequent first (at most ``limit``), and each value's index
    (``GEO_NONE`` for an empty one or one past the limit)."""
    v = np.asarray(values, dtype=object).astype(str)
    keys, inv, cnt = np.unique(v, return_inverse=True, return_counts=True)
    order = [i for i in np.argsort(-cnt, kind="stable") if keys[i] not in _NO_ROCK][:limit]
    lut = np.full(len(keys), GEO_NONE, np.uint8)
    lut[order] = np.arange(len(order), dtype=np.uint8)
    return [str(keys[i]) for i in order], lut[inv.ravel()]


def geology_record(g, classes: list[str]) -> dict:
    """``<vid>_geo.json`` for one region (format in ``web/README.md``): ``g`` the side-table columns of its viewer
    reaches in viewer order (``geology.SIDE_COLS``, ``geology.UP_COLS`` when present, and the unit names ``bed_rock``,
    ``bed_unit_name``, ``wall_rock``; a reach the side table lacks has ``rf_lith`` NaN and gets no values)."""
    from . import geology as G

    n = len(g)
    cid = {c: i for i, c in enumerate(classes)}

    def cls(col):
        v = g[col].astype(object).where(g[col].notna(), "").astype(str).to_numpy() if col in g else np.full(n, "")
        return np.array([cid.get(x, GEO_NONE) for x in v], np.uint8)

    def band(col):
        x = g[col].to_numpy(float) if col in g else np.full(n, np.nan)
        return np.where(np.isfinite(x), np.clip(np.nan_to_num(x), 0, 254), GEO_NONE).astype(np.uint8)

    def pct(col):
        x = g[col].to_numpy(float) if col in g else np.full(n, np.nan)
        return np.where(np.isfinite(x), np.clip(np.round(100 * np.nan_to_num(x)), 0, 100), GEO_NONE).astype(np.uint8)

    have = g["rf_lith"].notna().to_numpy()
    cons = np.nan_to_num(g["bed_consolidated"].to_numpy(float)) > 0
    karst = np.nan_to_num(g["bed_karst"].to_numpy(float)) > 0
    flags = np.where(have, cons.astype(np.uint8) | (karst.astype(np.uint8) << 1), GEO_NONE).astype(np.uint8)
    rocks, rock_ix = _names(np.concatenate([g["bed_rock"].fillna("").to_numpy(object),
                                            g["wall_rock"].fillna("").to_numpy(object)]))
    units, unit_ix = _names(g["bed_unit_name"].fillna("").to_numpy(object))
    dist = g["wall_dist_m"].to_numpy(float)
    planes = {
        "wallD": np.where(np.isfinite(dist), np.clip(np.round(np.nan_to_num(dist)), 0, 65535), 65535).astype("<u2"),
        "bed": cls("rf_lith"), "bedS": band("bed_strength"), "bedF": flags,
        "bedRock": rock_ix[:n], "bedUnit": unit_ix,
        "wall": cls("wall_rf_lith"), "wallS": band("wall_strength"), "wallRock": rock_ix[n:],
        "hardUp": pct("upstream_s4_frac"), "karstUp": pct("upstream_karst_rf_frac"),
    }
    for k in range(1, 4):
        planes[f"up{k}"] = cls(f"up_lith_{k}")
        planes[f"up{k}f"] = np.where(planes[f"up{k}"] == GEO_NONE, GEO_NONE, pct(f"up_lith_{k}_frac")).astype(np.uint8)
    for k in ("bedS", "bedRock", "bedUnit", "wall", "wallS", "wallRock"):
        planes[k] = np.where(have, planes[k], GEO_NONE).astype(np.uint8)
    blob, fields = bytearray(), []
    for k, kind, _ in GEO_FIELDS:
        fields.append({"k": k, "kind": kind, "off": len(blob)})
        blob += np.ascontiguousarray(planes[k]).tobytes()
    clt = G.load_classes()
    lens = g["length_m"].to_numpy(float) if "length_m" in g else np.ones(n)
    on = have & (planes["bed"] != cid.get(G.NONE, -1))
    stats = {"reaches": n, "mapped": int(on.sum()), "bedrock_km": round(float(lens[on & cons].sum()) / 1000, 1),
             "cover_km": round(float(lens[on & ~cons].sum()) / 1000, 1)}
    return {"v": 1, "n": n, "source": GEO_SOURCE, "strong": G.STRONG, "cap": G.WALL_CAP_M,
            "classes": [[c, int(clt.loc[c, "strength"]), int(clt.loc[c, "consolidated"]), int(clt.loc[c, "karst"])]
                        for c in classes],
            "rocks": rocks, "units": [gns_name(u) for u in units], "fields": fields, "stats": stats,
            "data": base64.b64encode(bytes(blob)).decode("ascii")}


def write_geology(data_dir: Path, log=print) -> dict:
    """``<vid>_geo.json`` (``geology_record``) for every national region in ``regions_index.json``, from the rf_lith
    side table ``<root>/geology_rf.parquet`` (``geology features``; the 1 m rebuild) and the GNS unit names of
    ``<root>/geology.gpkg``. The 5 m reference areas have no side table and get no file (the details say so)."""
    import pandas as pd

    from . import geology as G
    from .models import national_table
    from .national import nz_dir
    from .nzscore import slug

    root = nz_dir()
    side_p = root / G.SIDE_TABLE
    if not side_p.exists():
        log(f"geology: no {side_p} (run river-finder geology features); no <region>_geo.json written")
        return {}
    import pyarrow.parquet as pq

    have = set(pq.read_schema(side_p).names)
    cols = ["gid", "bed_unit", "wall_unit", *G.SIDE_COLS, *[c for c in G.UP_COLS if c in have]]
    if not set(G.UP_COLS) <= have:
        log(f"geology: {side_p.name} has no upstream classes (run river-finder geology features again); left out")
    side = pd.read_parquet(side_p, columns=cols).drop_duplicates("gid").set_index("gid")
    units = G.nz_units(root / "geology.gpkg", geometry=False)
    rock = units["mainrock"].to_numpy(object)
    simple = units["simplename"].to_numpy(object)
    classes = list(G.load_classes().index)
    index = json.loads((data_dir / "regions_index.json").read_text())
    refs = set(list_regions())
    nat = [e for e in index if e["id"] not in refs]
    if not nat:
        return {}
    t = national_table()[["gid", "region", "vi", "length_m"]]
    reg = t["region"].map({r: slug(r) for r in t["region"].unique()}).to_numpy()
    vi_all = t["vi"].to_numpy()
    counts = {}
    for e in nat:
        sel = np.flatnonzero((reg == e["id"]) & (vi_all >= 0))
        sel = sel[np.argsort(vi_all[sel], kind="stable")]
        if e.get("segments") is not None and len(sel) != int(e["segments"]):
            log(f"geology: {e['id']} has {len(sel)} viewer reaches in the table, the index {e['segments']}; skipped")
            continue
        g = side.reindex(t["gid"].to_numpy(np.int64)[sel]).reset_index(drop=True)
        g["length_m"] = t["length_m"].to_numpy(float)[sel]
        for col, names, out in (("bed_unit", rock, "bed_rock"), ("bed_unit", simple, "bed_unit_name"),
                                ("wall_unit", rock, "wall_rock")):
            u = g[col].fillna(-1).to_numpy(np.int64)
            g[out] = np.where(u >= 0, names[np.maximum(u, 0)], "")
        rec = geology_record(g, classes)
        path = data_dir / f"{e['id']}_geo.json"
        path.write_text(json.dumps(rec, ensure_ascii=False, separators=(",", ":")))
        counts[e["id"]] = rec["stats"]
        st = rec["stats"]
        log(f"geology: {e['id']} {st['mapped']}/{st['reaches']} reaches on the map ({st['bedrock_km']:.0f} km on "
            f"bedrock, {st['cover_km']:.0f} km on cover), {path.stat().st_size / 1e3:.0f} kB")
    for e in index:
        if e["id"] in refs:
            log(f"geology: {e['id']} (5 m reference area) has no rf_lith side table; no file")
    return counts


# ---------------------------------------------------------------------------- roads and tracks
# class index in <vid>_access.json; "restricted" (private, permit-only, destination ... roads: external.access_class)
# comes last so that the first three indices keep their meaning for older readers
ACCESS_CLASSES = ("road", "track", "foot", "restricted")
MAJOR = {"motorway", "trunk", "primary", "secondary"}


TRAIL = {"path", "bridleway", "track"}   # OSM classes kept for unnamed foot lines (walking tracks, not footpaths)


def access_lines(g, simplify_m: float = 4.0) -> dict:
    """Compact JSON for the map. Unnamed service roads (public or restricted) and unnamed urban footways are
    dropped; connected lines with the same class and name are merged (longer lines label better). Layout:
    ``{"classes", "names", "osm", "lines": [[class, name | -1, major 0/1, osm | -1, [lon, lat, ...]]]}``, class =
    index into ``classes`` (``ACCESS_CLASSES``: road, track, foot, restricted)."""
    import shapely
    from pyproj import Transformer

    to_ll = Transformer.from_crs(country.crs(), "EPSG:4326", always_xy=True)
    names: list[str] = []
    nidx: dict[str, int] = {}
    osm: list[str] = []
    lines = []
    g = g.assign(major=g["osm_class"].isin(MAJOR).astype(int), osm=g.get("osm", ""))
    named = g["name"].astype(bool)
    service = g["cls"].isin(("road", "restricted")) & (g["osm_class"] == "service")
    footpath = (g["cls"] == "foot") & ~g["osm_class"].isin(TRAIL)
    drop = ~named & (service | footpath)
    g = g[~drop]
    for (cls, name, major), part in g.groupby(["cls", "name", "major"], sort=False):
        merged = shapely.line_merge(shapely.union_all(part.geometry.to_numpy()))
        geoms = list(getattr(merged, "geoms", [merged]))
        first_osm = next((o for o in part["osm"] if o), "")
        for geom in geoms:
            if geom is None or geom.is_empty or geom.geom_type != "LineString":
                continue
            geom = geom.simplify(simplify_m)
            x, y = to_ll.transform(*np.asarray(geom.coords).T)
            flat = np.round(np.column_stack([x, y]).ravel(), 5).tolist()
            if name and name not in nidx:
                nidx[name] = len(names)
                names.append(name)
            oi = -1
            if first_osm:
                oi = len(osm)
                osm.append(first_osm)
            lines.append([ACCESS_CLASSES.index(cls), nidx[name] if name else -1, int(major), oi, flat])
    return {"classes": list(ACCESS_CLASSES), "names": names, "osm": osm, "lines": lines}


def write_access(data_dir: Path, log=print) -> dict:
    """``<vid>_access.json`` for every region in ``regions_index.json`` (needs ``external fetch``)."""
    import pyogrio
    from pyproj import Transformer

    from .national import nz_dir

    src = nz_dir() / "access.gpkg"
    if not src.exists():
        log("access: data/nz/access.gpkg missing (run river-finder external fetch)")
        return {}
    to_m = Transformer.from_crs("EPSG:4326", country.crs(), always_xy=True)
    counts = {}
    for e in json.loads((data_dir / "regions_index.json").read_text()):
        (la0, lo0), (la1, lo1) = e["bounds"]
        box = to_m.transform_bounds(lo0, la0, lo1, la1, densify_pts=21)
        g = pyogrio.read_dataframe(src, bbox=box)
        out = access_lines(g)
        (data_dir / f"{e['id']}_access.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
        counts[e["id"]] = len(out["lines"])
        log(f"access: {e['id']} {len(g)} OSM lines -> {len(out['lines'])} map lines")
    return counts


# ---------------------------------------------------------------------------- gauges
ARC = "https://services3.arcgis.com/fp1tibNcN9mbExhG/ArcGIS/rest/services"
FLOW_GAUGES = f"{ARC}/NZ_Flood_Statistics_Henderson_Collins_V2_FlowGauges_Layer_WFL2/FeatureServer/0"
RAIN_GAUGES = f"{ARC}/Cliflo_Rain_Stations_WFL1/FeatureServer/0"


def fetch_gauges(log=print) -> dict:
    """River-flow gauges (the 634 sites behind NIWA's Henderson & Collins flood statistics, with
    operator and flood quantiles) and NIWA CliFlo rain stations, as compact lists.

    ``flow``: ``[site no, name, lat, lon, council, operator, funder, area km2, years, mean annual flood,
    Q10, Q100]``; ``rain``: ``[agent no, name, lat, lon, owner]``."""
    from pyproj import Transformer

    from .national import NZTM, fetch_layer

    to_ll = Transformer.from_crs(NZTM, "EPSG:4326", always_xy=True)   # the NIWA layer's NZTM_E, NZTM_N fields
    flow = []
    for f in fetch_layer(f"{FLOW_GAUGES}/query", "Siteno,Name,NZTM_E,NZTM_N,Region,Operator,Funder,Area_km2,No_years,"
                         "Data_2_33y,Data_10y,Data_100y", geometry=False, log=log):
        a = f["properties"]
        lon, lat = to_ll.transform(a["NZTM_E"], a["NZTM_N"])
        flow.append([a["Siteno"], a["Name"], round(lat, 5), round(lon, 5), a["Region"] or "", a["Operator"] or "",
                     a["Funder"] or "", _num(a["Area_km2"]), a["No_years"], _num(a["Data_2_33y"]), _num(a["Data_10y"]),
                     _num(a["Data_100y"])])
    rain = [[a["AGENT_NO"], a["NAME"], round(a["LAT"], 5), round(a["LONGT"], 5), a["OWNER"] or ""]
            for a in (f["properties"] for f in fetch_layer(f"{RAIN_GAUGES}/query", "AGENT_NO,NAME,LAT,LONGT,OWNER",
                                                           geometry=False, log=log))]
    out = {"flow": flow, "rain": rain, "sources": {"flow": FLOW_GAUGES, "rain": RAIN_GAUGES}}
    log(f"gauges: {len(flow)} river-flow gauges, {len(rain)} rain gauges")
    return out


def write_gauges(data_dir: Path, refresh: bool = False, log=print) -> int:
    """``gauges.json`` into the viewer data directory (cached in ``data/nz/gauges.json``)."""
    from .national import nz_dir

    cache = nz_dir() / "gauges.json"
    if refresh or not cache.exists():
        cache.write_text(json.dumps(fetch_gauges(log), ensure_ascii=False, separators=(",", ":")))
    (data_dir / "gauges.json").write_text(cache.read_text())
    return len(json.loads(cache.read_text())["flow"])


# ---------------------------------------------------------------------------- satellite
# EOxCloudless (Sentinel-2 cloudless) by EOX, the 2025 edition: the newest cloud-free mosaic, ~10 m (zoom 14),
# CC BY-NC-SA 4.0 (attribution, non-commercial, share-alike; 2016 is CC BY but too old for rivers that move).
# Tiles are Web Mercator, {z}/{row}/{col}.
S2_LAYER = "s2cloudless-2025_3857"
S2_TILES = "https://tiles.maps.eox.at/wmts/1.0.0/{layer}/default/g/{z}/{y}/{x}.jpg"
S2_ATTRIBUTION = ("EOxCloudless 2025 (https://cloudless.eox.at) by EOX IT Services GmbH, contains modified "
                  "Copernicus Sentinel data 2025, CC BY-NC-SA 4.0")
_ORIGIN = 20037508.342789244


def _tile(z: int, x: int, y: int, layer: str, cache: Path):
    import urllib.request

    from PIL import Image

    p = cache / layer / str(z) / str(x) / f"{y}.jpg"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        url = S2_TILES.format(layer=layer, z=z, x=x, y=y)
        req = urllib.request.Request(url, headers={"User-Agent": "river-finder"})
        for k in range(4):
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    p.write_bytes(r.read())
                break
            except Exception:  # noqa: BLE001 (retry, then leave the tile blank)
                if k == 3:
                    return None
    try:
        return Image.open(p).convert("RGB")
    except OSError:
        return None


def satellite_image(merc, max_px: int = 4000, layer: str = S2_LAYER, max_zoom: int = 14, cache: Path | None = None,
                    workers: int = 6):
    """A satellite mosaic exactly covering a Web-Mercator box ``(x0, y0, x1, y1)``, at most ``max_px``
    on its long side (tiles at the zoom whose pixels are just finer than the output's)."""
    import math
    from concurrent.futures import ThreadPoolExecutor

    from PIL import Image

    from .national import nz_dir

    cache = cache or nz_dir() / "s2tiles"
    x0, y0, x1, y1 = merc
    scale = max(x1 - x0, y1 - y0) / max_px
    out = (max(1, round((x1 - x0) / scale)), max(1, round((y1 - y0) / scale)))
    z = int(min(max_zoom, max(0, math.ceil(math.log2(2 * _ORIGIN / 256 / scale)))))
    ts = 2 * _ORIGIN / 2 ** z
    tx0, tx1 = int((x0 + _ORIGIN) // ts), int((x1 + _ORIGIN) // ts)
    ty0, ty1 = int((_ORIGIN - y1) // ts), int((_ORIGIN - y0) // ts)
    mosaic = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    jobs = [(x, y) for x in range(tx0, tx1 + 1) for y in range(ty0, ty1 + 1)]
    with ThreadPoolExecutor(workers) as ex:
        for (x, y), im in zip(jobs, ex.map(lambda j: _tile(z, j[0], j[1], layer, cache), jobs), strict=True):
            if im is not None:
                mosaic.paste(im, ((x - tx0) * 256, (y - ty0) * 256))
    px = 256 / ts
    box = ((x0 + _ORIGIN) * px - tx0 * 256, (_ORIGIN - y1) * px - ty0 * 256,
           (x1 + _ORIGIN) * px - tx0 * 256, (_ORIGIN - y0) * px - ty0 * 256)
    return mosaic.resize(out, Image.Resampling.LANCZOS, box=box), z, len(jobs)


def write_satellite(data_dir: Path, max_px: int = 4000, log=print) -> dict:
    """``<vid>_sat.jpg`` per region: the satellite base map for hosts that block tile servers (the
    claude.ai artifact), on the same Web-Mercator box as the region's terrain images."""
    counts = {}
    for e in json.loads((data_dir / "regions_index.json").read_text()):
        meta = json.loads((data_dir / e.get("src", f"{e['id']}.json")).read_text())
        img, z, n = satellite_image(meta["merc"], max_px)
        img.save(data_dir / f"{e['id']}_sat.jpg", format="JPEG", quality=80, optimize=True, progressive=True)
        counts[e["id"]] = img.size
        log(f"satellite: {e['id']} {img.size[0]}x{img.size[1]} px from {n} tiles at zoom {z}")
    return counts
