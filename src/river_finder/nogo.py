"""Known not-runnable stretches ("no-go"): portages and unrunnable spots, to measure the models' precision.

New Zealand had no labelled not-runnable reaches (docs/new-region/10-model-transfer.md §2, §3.3; 03-known-runs.md
§3.5), so a model's precision was unknown. This module builds a short list of stretches that paddlers carry round or
do not run, from sources already used here, places each on the live national network (``national.nz_dir()``) with the
known runs' placement code (``models.map_section``) and measures how the model cards score them
(``models.evaluate``: ``not_runnable`` block). Docs: ``docs/not-runnable-labels.md``.

Sources, most reliable first:

1. **Guide records** (``labels/guide_research.json``): the NZ RiverGuide markers of each riverguide section
   (``api.riverguide.co.nz/guides/<id>``, ``marker_list``; CC BY-SA 3.0 NZ) whose category is *Portage*, or whose name
   or note says the spot is not run ("unrunnable", "compulsory portage", "(P)", grade 6 ...), and the grade parser's
   not-runnable signal (``labels.grade_info``: "X", "U", "portage", "unfahrbar" ...; ``research._section`` sets
   ``status = "not_runnable"``). Portages that the text calls optional ("portageable", "portage options"), past
   ("old portage"), caused by wood, or only at some flows are listed in the audit but are not labels. Guide text
   that names a carry but gives no place for it is listed as "no location".
2. **OpenStreetMap** portage ways and nodes (``whitewater=portage_way``, ``canoe=portage``, ``portage=*``) from one
   national Overpass query (``overpass-api.de``), with put-ins and egresses (``whitewater=put_in`` / ``egress``) and
   weirs and dams near them for context. A portage round a weir or a dam is not a label (03 §3.5: weirs are man-made).
3. **Waterfalls** stay hazards, not labels (one fall does not make a reach unrunnable); the audit counts how many guide
   portages lie within ``FALL_NEAR_M`` of a mapped fall (``<root>/waterfalls.gpkg``).

Legal closures and weirs are never not-runnable labels.

The labels go to ``labels/not_runnable.toml`` (``[[section]]`` entries in the ``labels/known_runs.toml`` layout,
``status = "not_runnable"``, put-in and take-out = the spot or the portage's ends, with provenance), which
``labels.load_not_runnable`` reads. They are **not** in ``models.all_sections``, so no card's training and no CV
changes: they are used to measure only. The reaches upstream and downstream of a portage stay positive.

Local caches (not committed) in ``data/labels/nogo/``: ``riverguide.json`` (the API records, markers and text),
``osm.json`` (the Overpass answer), ``placed.csv`` (the placement audit).
"""

from __future__ import annotations

import datetime as dt
import json
import re
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from .regions import REPO_ROOT

LABELS = REPO_ROOT / "labels" / "not_runnable.toml"
CACHE = REPO_ROOT / "data" / "labels" / "nogo"
RIVERGUIDE_API = "https://api.riverguide.co.nz/guides"
OVERPASS = "https://overpass-api.de/api/interpreter"
UA = {"User-Agent": "river-finder (research; one request at a time)"}
SNAP_MAX_M = 400.0       # a spot whose nearest placed reach midpoint is further than this is not placed
FALL_NEAR_M = 300.0      # a guide portage this close to a mapped waterfall "coincides" with it
PATH_MAX_KM = 3.0        # a stretch longer than this along the network is not placed (a spot, not a run)
WAY_RATIO = 3.0          # ... nor an OSM portage path whose river path is this many times its own length (+ 0.5 km)
WEIR_NEAR_M = 200.0      # an OSM portage this close to a mapped weir or dam goes round it: not a label
NEIGHBOURS = 4           # reaches each side of a stretch for the local contrast (about 1 km)


# ---------------------------------------------------------------------------- fetching
def _get(url: str, data: bytes | None = None, timeout: float = 120.0, tries: int = 3) -> bytes:
    req = urllib.request.Request(url, data=data, headers=UA)
    for k in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(5.0 * (k + 1))
    raise RuntimeError("unreachable")


def research_records(path: Path | None = None) -> list[dict]:
    p = Path(path or REPO_ROOT / "labels" / "guide_research.json")
    return json.loads(p.read_text())["sections"] if p.exists() else []


def fetch_riverguide(cache: Path = CACHE, refresh: bool = False, log=print) -> dict:
    """Every NZ RiverGuide record (markers ``marker_list``, grade, text) in one request (``/guides?_limit=2000``; the
    list holds the same fields as ``/guides/<id>``), cached in ``<cache>/riverguide.json`` ({id: record}; each record
    gets ``_fetched``, the retrieval date)."""
    out_p = Path(cache) / "riverguide.json"
    if out_p.exists() and not refresh:
        return json.loads(out_p.read_text())
    day = dt.date.today().isoformat()
    have = {r["_id"]: r | {"_fetched": day} for r in json.loads(_get(f"{RIVERGUIDE_API}?_limit=2000"))}
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(have, ensure_ascii=False))
    log(f"riverguide: {len(have)} records, {sum(1 for r in have.values() if r.get('marker_list'))} with markers "
        f"-> {out_p}")
    return have


# One national query: portage ways and nodes, put-ins and egresses, rapids with a grade, and the weirs and dams near
# any of them (a portage round a weir or a dam is not a label).
OVERPASS_QUERY = """[out:json][timeout:300];
area["ISO3166-1"="NZ"][admin_level=2]->.nz;
(
  nwr["whitewater"](area.nz);
  nwr["canoe"="portage"](area.nz);
  nwr["portage"](area.nz);
  nwr["whitewater:rapid_grade"](area.nz);
)->.ww;
.ww out tags geom;
(
  nwr(around.ww:200)["waterway"~"^(weir|dam|lock_gate)$"];
  nwr(around.ww:200)["man_made"="dam"];
);
out tags center;
"""


def fetch_osm(cache: Path = CACHE, refresh: bool = False, log=print) -> dict:
    """The Overpass answer to ``OVERPASS_QUERY`` (one national query), cached in ``<cache>/osm.json``."""
    out_p = Path(cache) / "osm.json"
    if out_p.exists() and not refresh:
        return json.loads(out_p.read_text())
    body = urllib.parse.urlencode({"data": OVERPASS_QUERY}).encode()
    d = json.loads(_get(OVERPASS, body, timeout=400.0, tries=2))
    d["_fetched"] = dt.date.today().isoformat()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(d, ensure_ascii=False))
    log(f"osm: {len(d.get('elements', []))} elements -> {out_p}")
    return d


# ---------------------------------------------------------------------------- reading the guide text
# A sentence that names a portage or a spot nobody runs, and what it says about it. Exclusions first: a portage that
# was (before a flood), a man-made obstacle (weir, dam, ford, fence: not terrain, 03 §3.5), a transient one (wood, a
# landslide) or one only at some flows is not a label; then the hard words (compulsory, unrunnable, sump, (P), class
# VI); then the soft ones (portageable, portage options); else a plain mention.
_PAST = re.compile(r"\b(?:old|former|formerly|used to be(?: a)?)\s+portage|\bbefore cyclone|\bnow (?:all )?runnable"
                   r"|\bhas been run\b|\bfirst (?:paddled|run)\b|\bregarded as unrunnable|\bremained unpaddled", re.I)
_MANMADE = re.compile(r"\b(?:weirs?|dams?|fords?|intakes?|culverts?|fences?)\b", re.I)
_TRANSIENT = re.compile(r"\b(?:logs?|log ?jams?|wood|trees?|tree-choked|strainers?|willows?|slips?)\b(?! rapid)"
                        r"|\bas at (?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w* \d{4}", re.I)
_FLOW = re.compile(r"\b(?:at|in) (?:very )?(?:low|lower|high|higher)(?: flows?| water| levels?)?\b"
                   r"|\b(?:above|below) \d+ ?cumecs\b|\bvery low\b|\blow flows mean\b"
                   r"|\bdep[ae]nd[ae]nt on (?:the )?flow", re.I)
_HARD = re.compile(r"\b(?:compulsory|mandatory)\s+(?:\w+\s+){0,2}portages?\b"
                   r"|\bportages?\s+(?:is\s+)?(?:compulsory|mandatory)"
                   r"|\b(?:always|usually|normally|generally)\s+portaged\b|\bforces? a portage\b"
                   r"|\bun-?run(?:nable)?\b|\byet to be run\b|\b(?:not|never) (?:yet )?been run\b|\bunpaddleable\b"
                   r"|\bcan(?:'|no)?t be run\b|\(p\)|\bsumps?\b|\b(?:class|grade) (?:vi|6)\b", re.I)
_SOFT = re.compile(r"portage?able|portagable|can be portaged|could be portaged|portage options?|\bor portage"
                   r"|portage if|easily portaged|scout(?:ing)?\s*(?:and|or|/)\s*portag|portag\w*\s*(?:and|or|/)\s*scout"
                   r"|possible to portage|portaging is (?:easy|fine|possible|no problem)|if you need|if necessary"
                   r"|\bsneak route|chicken chute", re.I)
_MENTION = re.compile(r"portag|carry (?:it )?a?round|walk a?round", re.I)
STRENGTH = ("label", "optional", "flow", "transient", "man-made", "past", "mention")   # strongest first


def _words(s: str, n: int = 6) -> str:
    w = str(s).split()
    return " ".join(w[:n]) + (" ..." if len(w) > n else "")


def judge(text: str) -> tuple[str, str]:
    """What a guide sentence says about a portage or a spot: ("label" | "optional" | "flow" | "transient" |
    "man-made" | "past" | "mention" | "", the few words that decided). Only "label" (compulsory, always or usually
    portaged, unrunnable, un-run, sump, (P), class VI) can become a not-runnable stretch."""
    t = " ".join(str(text or "").split())
    hard, mention = _HARD.search(t), _MENTION.search(t)
    if not (hard or mention):
        return "", ""
    for name, pat in (("past", _PAST), ("man-made", _MANMADE), ("transient", _TRANSIENT), ("flow", _FLOW)):
        m = pat.search(t)
        if m:
            return name, _words(m.group(0))
    if hard:
        return "label", _words(hard.group(0))
    soft = _SOFT.search(t)
    if soft:
        return "optional", _words(soft.group(0))
    return "mention", _words(mention.group(0))


def plain_text(html_text: str) -> str:
    import html as H

    return " ".join(H.unescape(re.sub(r"<[^>]+>", " ", str(html_text or ""))).split())


def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", plain_text(text)) if s]


def record_text(rec: dict, rg: dict | None = None) -> str:
    """The guide text of a research record: the full NZ RiverGuide text (description, entry and exit details) when the
    record is a riverguide one and the cache has it, else the research summary (description and other notes)."""
    gid = rec["id"].split(":", 1)[1] if rec["id"].startswith("riverguide:") else None
    r = (rg or {}).get(gid) if gid else None
    if r:
        return " ".join(plain_text(r.get(k)) for k in ("description", "entry_details", "exit_details"))
    return " ".join(str(rec.get(k) or "") for k in ("description", "other_source_notes"))


# ---------------------------------------------------------------------------- candidates
@dataclass
class Candidate:
    """A possible not-runnable stretch and what became of it. ``points``: [(lon, lat)], one spot or a path's two
    ends; ``coords``: "sourced" (the source gives the place: a guide marker, an OSM way) or "inferred" (a named
    feature or a distance in the text); ``decision``: "label" (placed: written to the labels file), one of the
    ``judge`` exclusions, "no location", or why placing failed."""
    id: str
    source: str            # "riverguide marker" | "riverguide text" | "guide text" | "osm" | "grade" | "known_runs"
    river: str
    region: str
    name: str
    kind: str
    decision: str
    why: str = ""
    points: list = field(default_factory=list)
    coords: str = "none"
    method: str = ""
    record: str = ""       # research record id ("riverguide:<id>", "packraftingtrips:<slug>", ...)
    section: str = ""      # the research section's title
    url: str = ""
    snippet: str = ""      # a few words of the source, never more
    summary: str = ""      # what it is, in our own words
    retrieved: str = ""
    below_km: tuple = ()   # placed this many km below the record's published put-in
    snap_river: str | None = None   # the name the points snap to ("" = nearest reach whatever its name)
    rows: np.ndarray = field(default_factory=lambda: np.array([], dtype=np.int64))
    how: str = ""
    snap_m: float = float("nan")
    km: float = float("nan")
    fall_m: float = float("nan")    # distance from the spot to the nearest mapped waterfall


@dataclass(frozen=True)
class Spot:
    """A not-runnable spot that a guide names in its text without a point, located by hand (reviewed 2026-11-30):
    at the mapped waterfall ``fall`` (OpenStreetMap name, within 5 km of the section's points) or ``below_km`` along the
    network below the section's published put-in. ``phrase`` (a regex) picks the sentence."""
    record: str
    phrase: str
    name: str
    kind: str
    summary: str
    fall: str = ""
    below_km: tuple = ()


TEXT_SPOTS = (
    Spot("riverguide:5d16ba7b7b83b60017c668ec", r"sump and falls", "Tarawera Falls and the sump above them",
         "sump and waterfall",
         "The guide's run ends where the river drops into a sump and then over Tarawera Falls. Placed at the falls "
         "as OpenStreetMap maps them.", fall="Tarawera Falls"),
    Spot("riverguide:5d16ba7b7b83b60017c668ac", r"Slot Gorge", "Slot Gorge", "gorge portage",
         "The guide calls Slot Gorge a mandatory portage, about 2.5 km below the Nevis Crossing put-in. Placed by "
         "that distance along the river, so the spot is approximate.", below_km=(2.25, 2.75)),
)
MARKER_SUMMARY = {   # marker id -> our own words (default: "The NZ RiverGuide marks a portage here.")
    "c6a53fb6-018c-42e6-b2d8-18fe88b6e453":
        "The guide marks Wolf's Rocks as a portage everyone makes; the left bank is the easiest way round.",
}


def _rec_url(rec: dict | None, gid: str | None = None) -> str:
    for x in (rec or {}).get("sources", []):
        if x.get("url") and "api.riverguide" not in x["url"]:
            return x["url"]
    return f"{RIVERGUIDE_API}/{gid}" if gid else ""


def _ll(rec_pt) -> tuple | None:
    """[lat, lon] (research file) -> (lon, lat)."""
    return (float(rec_pt[1]), float(rec_pt[0])) if rec_pt else None


def marker_candidates(rg: dict, research: dict[str, dict]) -> list[Candidate]:
    """NZ RiverGuide markers that are portages (category *Portage*) or whose name, note or the guide sentences naming
    them say the spot is not run. A Portage marker is a label unless the text calls the carry optional, past,
    man-made, transient or flow-dependent. Other markers that mention a portage are kept for the audit."""
    out, seen = [], set()
    for gid, r in rg.items():
        rec = research.get(f"riverguide:{gid}")
        text = sentences(" ".join(str(r.get(k) or "") for k in ("description", "entry_details", "exit_details")))
        for m in r.get("marker_list") or []:
            cat, name = str(m.get("category") or "").strip(), plain_text(m.get("name"))
            note = plain_text(m.get("description"))
            same = (name.lower(), round(float(m["lng"]), 4), round(float(m["lat"]), 4))
            if same in seen:   # the same marker on two copies of a guide
                continue
            seen.add(same)
            key = next((w for w in re.findall(r"[A-Za-z]{4,}", name) if w.lower() not in ("rapid", "portage", "falls")),
                       "")
            named = [s for s in text if key and re.search(rf"\b{re.escape(key[:4])}", s, re.I)]
            votes = [judge(x) for x in [f"{name}. {note}", *named]]
            votes = [v for v in votes if v[0]]
            if cat.lower() != "portage" and not any(d == "label" for d, _ in votes):
                if votes:   # a marker that mentions a portage (e.g. a former one): audit only
                    d, w = min(votes, key=lambda v: STRENGTH.index(v[0]))
                    out.append(Candidate(f"riverguide:{gid}:{m.get('id', '')[:8]}", "riverguide marker",
                                         r.get("river_name", ""), r.get("region", ""), name or cat, cat.lower(), d,
                                         f"{cat} marker: {w}", [(float(m["lng"]), float(m["lat"]))], "sourced",
                                         record=f"riverguide:{gid}", section=r.get("section_name", ""),
                                         url=_rec_url(rec, gid), snippet=w, retrieved=r.get("_fetched", "")))
                continue
            excl = [v for v in votes if v[0] in ("past", "man-made", "transient", "flow", "optional")]
            hard = [v for v in votes if v[0] == "label"]
            dec, why = (hard[0] if hard else excl[0] if excl else ("label", "portage marker"))
            if hard and excl and excl[0][0] in ("past", "man-made", "transient"):
                dec, why = excl[0]
            out.append(Candidate(f"riverguide:{gid}:{m.get('id', '')[:8]}", "riverguide marker",
                                 r.get("river_name", ""), r.get("region", ""), name or "Portage", "portage", dec,
                                 f"{cat} marker" + (f": {why}" if why != "portage marker" else ""),
                                 [(float(m["lng"]), float(m["lat"]))], "sourced", "NZ RiverGuide marker",
                                 record=f"riverguide:{gid}", section=r.get("section_name", ""), url=_rec_url(rec, gid),
                                 snippet=why if why != "portage marker" else f"{cat} marker",
                                 summary=MARKER_SUMMARY.get(m.get("id", ""), "The NZ RiverGuide marks a portage here."),
                                 retrieved=r.get("_fetched", "")))
    return out


def text_candidates(research: dict[str, dict], rg: dict, falls=None, markers: list[Candidate] = ()
                    ) -> tuple[list[Candidate], list[dict]]:
    """Guide sentences that name a portage or an unrunnable spot. Returns the candidates (one per "label" sentence:
    located by ``TEXT_SPOTS``, else "no location"; a sentence about a spot a marker already gives is left out) and one
    audit row per record that mentions a portage (its strongest sentence, the counts per decision)."""
    marked = {(c.record, c.name.split()[0][:4].lower()) for c in markers if c.name}
    cands, rows = [], []
    for rid, rec in research.items():
        text = record_text(rec, rg)
        judged = [(s, *judge(s)) for s in sentences(text)]
        judged = [j for j in judged if j[1]]
        hazard = "portages" in (rec.get("hazards") or [])
        if not judged and not hazard:
            continue
        counts = {d: sum(1 for j in judged if j[1] == d) for d in STRENGTH}
        best = min(judged, key=lambda j: STRENGTH.index(j[1])) if judged else ("", "", "")
        gid = rid.split(":", 1)[1] if rid.startswith("riverguide:") else None
        src = "riverguide text" if gid and gid in rg else "guide text"
        located = 0
        for k, (s, d, w) in enumerate(judged):
            if d != "label":
                continue
            if any(rec_id == rid and re.search(rf"\b{re.escape(key)}", s, re.I) for rec_id, key in marked):
                continue   # the spot a guide marker already places
            spot = next((sp for sp in TEXT_SPOTS if sp.record == rid and re.search(sp.phrase, s, re.I)), None)
            c = Candidate(f"{rid}:t{k}", src, rec["river"], rec.get("region") or "",
                          spot.name if spot else _words(s, 8), spot.kind if spot else "",
                          "label" if spot else "no location", w, record=rid,
                          section=rec.get("section") or "", url=_rec_url(rec, gid), snippet=w,
                          summary=spot.summary if spot else "",
                          retrieved=(rg.get(gid) or {}).get("_fetched", "") if gid else "")
            if spot and spot.fall:
                pt = _named_fall(falls, spot.fall, [_ll(rec.get("put_in_coords")), _ll(rec.get("take_out_coords"))])
                if pt is None:
                    c.decision, c.why = "no location", f"no mapped waterfall named {spot.fall}"
                else:
                    c.points, c.coords, c.method = [pt, pt], "inferred", f"the mapped waterfall '{spot.fall}' (OSM)"
            elif spot and spot.below_km:
                pi = _ll(rec.get("put_in_coords"))
                if pi is None or rec.get("inferred_put_in_coords"):
                    c.decision, c.why = "no location", "no published put-in to measure from"
                else:
                    c.points, c.coords, c.below_km = [pi], "inferred", tuple(spot.below_km)
                    c.method = f"{spot.below_km[0]}-{spot.below_km[1]} km below the published put-in"
            located += c.decision == "label"
            cands.append(c)
        rows.append({"record": rid, "river": rec["river"], "section": rec.get("section") or "", "source": src,
                     "hazard_portages": hazard, **{f"n_{d}": counts[d] for d in STRENGTH},
                     "strongest": best[1], "words": best[2], "located": located})
    return cands, rows


def _named_fall(falls, name: str, near: list, max_m: float = 5000.0) -> tuple | None:
    """(lon, lat) of the mapped waterfall called ``name`` nearest the points ``near`` (within ``max_m``), else None."""
    if falls is None or not len(falls):
        return None
    from pyproj import Transformer

    from . import country

    to_m = Transformer.from_crs("EPSG:4326", country.crs(), always_xy=True)
    sel = falls[falls["name"].fillna("").str.lower() == name.lower()]
    pts = [to_m.transform(*p) for p in near if p]
    if sel.empty or not pts:
        return None
    x, y = sel.geometry.x.to_numpy(), sel.geometry.y.to_numpy()
    d = np.min([np.hypot(x - px, y - py) for px, py in pts], axis=0)
    k = int(np.argmin(d))
    if d[k] > max_m:
        return None
    return Transformer.from_crs(country.crs(), "EPSG:4326", always_xy=True).transform(float(x[k]), float(y[k]))


def label_candidates(sections) -> list[Candidate]:
    """Sections already labelled not runnable (``known_runs.toml`` ``status``, or a research grade that is an
    unrunnable marker: ``research._section``), with their own extent."""
    out = []
    for s in sections:
        if s.status != "not_runnable":
            continue
        ex = s.extra or {}
        src = "grade" if ex.get("status_from") == "grade" else "known_runs"
        out.append(Candidate(ex.get("id") or f"{src}:{s.region}:{s.river}", src, s.river, s.region,
                             ex.get("section") or s.river, "not runnable", "label", f"grade {s.grade!r}"
                             if src == "grade" else "status not_runnable",
                             [p for p in (s.put_in, s.take_out) if p], s.coords, "the section's own extent",
                             record=ex.get("id") or "", section=ex.get("section") or "", snippet=s.grade or "",
                             summary="Listed as not runnable." if src == "known_runs" else
                             "The guide grades this stretch as not runnable."))
    return out


def osm_candidates(osm: dict) -> tuple[list[Candidate], dict]:
    """OSM portage ways and points (``whitewater=portage_way``, ``canoe=portage``, ``portage=*``) from the Overpass
    answer: a way gives its two ends, a node one spot. A portage within ``WEIR_NEAR_M`` of a mapped weir or dam, or
    on one, goes round a man-made obstacle and is not a label; ``portage=*`` on a rapid only says a portage is
    possible ("optional"). Also returns counts of the context tags (put-ins, egresses, rapids, hazards)."""
    from pyproj import Transformer

    from . import country

    els = osm.get("elements", [])
    to_m = Transformer.from_crs("EPSG:4326", country.crs(), always_xy=True)

    def pts(e):
        if e.get("type") == "node":
            return [(float(e["lon"]), float(e["lat"]))]
        if e.get("geometry"):
            return [(float(p["lon"]), float(p["lat"])) for p in e["geometry"] if p]
        c = e.get("center")
        return [(float(c["lon"]), float(c["lat"]))] if c else []

    def manmade(t):
        return t.get("waterway") in ("weir", "dam", "lock_gate") or t.get("man_made") == "dam"

    obstacles = np.array([to_m.transform(*pts(e)[0]) for e in els if manmade(e.get("tags", {})) and pts(e)]
                         ).reshape(-1, 2)
    ctx = {"put_in": 0, "egress": 0, "rapid": 0, "hazard": 0, "weir_or_dam": int(len(obstacles))}
    out = []
    for e in els:
        t = e.get("tags", {})
        ww = str(t.get("whitewater", ""))
        for k in ("put_in", "egress", "rapid", "hazard"):
            ctx[k] += k in ww.split(";")
        port = ww == "portage_way" or t.get("canoe") == "portage" or str(t.get("portage", "no")) != "no"
        if not port or not pts(e):
            continue
        p = pts(e)
        typ = {"node": "node", "way": "way", "relation": "relation"}[e["type"]]
        ends = [p[0], p[-1]] if len(p) > 1 else [p[0], p[0]]
        xy = np.array([to_m.transform(*q) for q in p])
        near = (np.min(np.hypot(obstacles[:, 0][:, None] - xy[None, :, 0], obstacles[:, 1][:, None] - xy[None, :, 1]))
                if len(obstacles) else np.inf)
        if manmade(t) or near <= WEIR_NEAR_M:
            dec = "man-made"
            why = f"on a {t.get('waterway') or 'dam'}" if manmade(t) else "on or next to a mapped weir or dam"
        elif typ != "way" and ("rapid" in ww.split(";") or t.get("waterway") == "rapids"):
            dec, why = "optional", "a rapid where a portage is possible"
        else:
            dec, why = "label", "portage path" if typ == "way" else "portage point"
        tagtxt = ", ".join(f"{k}={t[k]}" for k in ("whitewater", "canoe", "portage") if k in t)
        out.append(Candidate(f"osm:{typ[0]}{e['id']}", "osm", t.get("name", ""), "", t.get("name") or
                             ("Portage path" if typ == "way" else "Portage"), "portage path" if typ == "way" else
                             "portage point", dec, why, ends, "sourced", f"OSM {typ} ({tagtxt})",
                             url=f"https://www.openstreetmap.org/{typ}/{e['id']}", snippet=tagtxt,
                             summary="Mapped in OpenStreetMap as a portage path round this stretch." if typ == "way"
                             else "Mapped in OpenStreetMap as a portage.", retrieved=osm.get("_fetched", ""),
                             snap_river=None))
    return out, ctx


# ---------------------------------------------------------------------------- placement
def to_section(c: Candidate):
    """The candidate as a ``labels.Section`` for ``models.map_section``: put-in and take-out = its two points (the
    spot twice for a single point)."""
    from .labels import Section

    p = list(c.points) + list(c.points[-1:]) if len(c.points) == 1 else list(c.points)
    ex = {"id": c.id, "kind": c.kind, "name": c.name}
    if c.snap_river is not None:
        ex |= {"put_in_river": c.snap_river, "take_out_river": c.snap_river}
    return Section(region=c.region, river=c.river, status="not_runnable", put_in=tuple(p[0]) if p else None,
                   take_out=tuple(p[-1]) if p else None, source=c.source, coords=c.coords, extra=ex)


def place_section(t: pd.DataFrame, idx, s) -> tuple[np.ndarray, str, float, str]:
    """Rows of ``t`` a not-runnable stretch covers (``models.map_section``: the points snap to the nearest reach of
    the river's name within 3 km, else any reach within 700 m, and the stretch follows the network between them),
    how, the snap distance (m: the farthest of the points from its nearest placed reach midpoint) and the problem
    ("" when placed): no reach, the path did not join, snapped more than ``SNAP_MAX_M`` away, longer than
    ``PATH_MAX_KM``."""
    from .models import _TO_NZTM, map_section

    rows, how = map_section(t, s, idx, {})
    rows = np.asarray(rows, dtype=np.int64)
    if not len(rows):
        return rows, how, float("nan"), "no reach"
    if how != "put-in to take-out":
        return rows, how, float("nan"), f"the ends did not join down the network ({how})"
    x, y = t["x"].to_numpy()[rows], t["y"].to_numpy()[rows]
    snap = max(float(np.min(np.hypot(x - px, y - py)))
               for px, py in (_TO_NZTM.transform(*p) for p in (s.put_in, s.take_out) if p))
    km = float(t["length_m"].to_numpy()[rows].sum()) / 1000.0
    if snap > SNAP_MAX_M:
        return rows, how, snap, f"snapped {snap:.0f} m from the point"
    if km > PATH_MAX_KM:
        return rows, how, snap, f"{km:.1f} km along the network"
    return rows, how, snap, ""


def _below(t: pd.DataFrame, idx, c: Candidate) -> np.ndarray:
    """Rows between ``c.below_km`` km below the put-in (reach midpoints), down the network from the reach the put-in
    snaps to (``models._Index.nearest`` with the river's name)."""
    a = idx.nearest(c.points[0], c.river)
    if a < 0:
        return np.array([], dtype=np.int64)
    L = t["length_m"].to_numpy()
    out, cur, km = [], a, 0.0
    while cur >= 0 and km < c.below_km[1] + 1.0 and len(out) < 4000:
        mid = km + L[cur] / 2000.0
        if c.below_km[0] <= mid <= c.below_km[1]:
            out.append(cur)
        km += L[cur] / 1000.0
        cur = int(idx.down[cur])
    return np.array(out, dtype=np.int64)


def place(cands: list[Candidate], t: pd.DataFrame, falls=None, log=print) -> list[Candidate]:
    """Place every "label" candidate on ``t`` (a national table): fills ``rows``, ``how``, ``snap_m``, ``km`` and the
    distance to the nearest mapped waterfall; a candidate that does not place gets the problem as its decision.
    OSM candidates without a river name take the name of the reach nearest their middle (``snap_river`` "" when it
    is unnamed). A ``below_km`` candidate is turned into the two midpoints of its reaches, so that loading it again
    (``labels.load_not_runnable``) places the same reaches."""
    from .models import _TO_LL, _TO_NZTM, _Index

    idx = _Index(t)
    fx = fy = None
    if falls is not None and len(falls):
        fx, fy = falls.geometry.x.to_numpy(), falls.geometry.y.to_numpy()
    X, Y = t["x"].to_numpy(), t["y"].to_numpy()
    for c in cands:
        if c.decision != "label":
            continue
        if c.below_km:
            rows = _below(t, idx, c)
            if not len(rows):
                c.decision = "no reach at that distance"
                continue
            c.points = [tuple(float(v) for v in _TO_LL.transform(X[r], Y[r])) for r in (rows[0], rows[-1])]
        elif c.source == "osm":
            mx, my = _TO_NZTM.transform(*np.mean(np.asarray(c.points, dtype=float), axis=0))
            d, k = idx.tree.query([mx, my], k=1)
            if d > SNAP_MAX_M:
                c.decision = f"no reach within {SNAP_MAX_M:.0f} m"
                continue
            nm = t["river"].iloc[int(idx.ok[k])]
            c.river = str(nm) if isinstance(nm, str) and nm else ""
            c.snap_river = None if c.river else ""
        rows, how, snap, problem = place_section(t, idx, to_section(c))
        c.rows, c.how, c.snap_m = rows, how, snap
        c.km = float(t["length_m"].to_numpy()[rows].sum()) / 1000.0 if len(rows) else float("nan")
        if c.source == "osm" and not problem and len(c.points) == 2 and c.points[0] != c.points[1]:
            way_km = float(np.hypot(*np.subtract(_TO_NZTM.transform(*c.points[0]), _TO_NZTM.transform(*c.points[1]))))
            if c.km > WAY_RATIO * way_km / 1000.0 + 0.5:
                problem = f"river path {c.km:.1f} km for a {way_km / 1000.0:.1f} km portage"
        if problem:
            c.decision = f"not placed: {problem}"
            continue
        if not c.region:
            v, n = np.unique(t["guide_region"].to_numpy()[rows].astype(str), return_counts=True)
            c.region = str(v[np.argmax(n)])
        if fx is not None:
            c.fall_m = float(min(np.min(np.hypot(fx - px, fy - py)) for px, py in
                                 (_TO_NZTM.transform(*p) for p in c.points)))
    n = sum(c.decision == "label" for c in cands)
    log(f"nogo: {n} stretches placed of {len(cands)} candidates")
    return cands


# ---------------------------------------------------------------------------- the labels file
def _toml(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int | float):
        return repr(round(float(v), 6)) if isinstance(v, float) else str(v)
    if isinstance(v, list | tuple):
        return "[" + ", ".join(_toml(x) for x in v) + "]"
    return json.dumps(str(v), ensure_ascii=False)


HEADER = """# Known not-runnable stretches in New Zealand (rf-zmy.6, rf-hyg.14): portages and spots paddlers do not run.
# Written by `river-finder nogo build` (src/river_finder/nogo.py) from the sources below, then reviewed; edit by hand
# freely (a new build overwrites the file: move hand edits into nogo.py's TEXT_SPOTS / MARKER_SUMMARY first).
# Used to MEASURE the models (models.evaluate "not_runnable"; docs/not-runnable-labels.md) and drawn red on the map.
# Not in models.all_sections: no card's training and no cross-validation changes. The reaches upstream and downstream
# of each stretch stay positive. Same layout as known_runs.toml ([lon, lat] WGS84; put_in = take_out for one spot).
# coords: "sourced" = the source gives the place (a guide marker, an OSM way); "inferred" = from a named feature or
# a distance in the guide text (approximate). snippet: a few words of the source; summary: our own words.
# Licences: NZ RiverGuide CC BY-SA 3.0 NZ (credit: WWNZ and Graham Charles, NZ Whitewater 4th ed. 2006);
# OpenStreetMap ODbL (© OpenStreetMap contributors).
"""


def write_labels(cands: list[Candidate], path: Path = LABELS, version: str | None = None) -> Path:
    """The placed "label" candidates as ``[[section]]`` entries (``labels.load_not_runnable`` reads them)."""
    version = version or dt.date.today().isoformat()
    lines = [HEADER, f'version = "{version}"', ""]
    for c in sorted((c for c in cands if c.decision == "label"), key=lambda c: (c.region, c.river, c.id)):
        p = list(c.points) + list(c.points[-1:]) if len(c.points) == 1 else list(c.points)
        d = {"id": c.id, "region": c.region, "river": c.river, "status": "not_runnable", "kind": c.kind,
             "name": c.name, "put_in": [round(p[0][0], 6), round(p[0][1], 6)],
             "take_out": [round(p[-1][0], 6), round(p[-1][1], 6)], "coords": c.coords, "method": c.method,
             "source": c.source, "record": c.record, "section_title": c.section, "url": c.url, "snippet": c.snippet,
             "summary": c.summary, "retrieved": c.retrieved,
             "reviewed": "2026-11-30 (agent, from the source text; needs a check by Sean)"}
        if c.snap_river is not None:
            d |= {"put_in_river": c.snap_river, "take_out_river": c.snap_river}
        lines.append("[[section]]")
        lines += [f"{k} = {_toml(v)}" for k, v in d.items() if v not in ("", None)]
        lines.append("")
    path.write_text("\n".join(lines))
    return path


def labels_version(path: Path = LABELS) -> str | None:
    import tomllib

    return tomllib.loads(path.read_text()).get("version") if path.exists() else None


# ---------------------------------------------------------------------------- stretches for evaluation and the map
def all_not_runnable(sections=None) -> list:
    """Every known not-runnable stretch: ``labels/not_runnable.toml`` and any ``not_runnable`` section of the run
    labels (``models.all_sections``: none in New Zealand on 2026-11-30)."""
    from .labels import load_not_runnable

    out = load_not_runnable()
    if sections is None:
        from .models import all_sections

        sections = all_sections()
    ids = {(s.extra or {}).get("id") for s in out}
    return out + [s for s in sections if s.status == "not_runnable" and (s.extra or {}).get("id") not in ids]


def stretches(t: pd.DataFrame, sections=None) -> list[tuple]:
    """``[(section, rows)]``: each known not-runnable stretch placed on ``t`` with ``place_section`` (the stretches
    that do not place are left out)."""
    from .models import _Index

    idx = _Index(t)
    out = []
    for s in (sections if sections is not None else all_not_runnable()):
        rows, _, _, problem = place_section(t, idx, s)
        if not problem:
            out.append((s, rows))
    return out


def _walk(start: int, links: np.ndarray, k: int, skip: set) -> list[int]:
    out, cur = [], int(links[start]) if start >= 0 else -1
    while cur >= 0 and len(out) < k:
        if cur not in skip:
            out.append(cur)
        cur = int(links[cur])
    return out


def metrics(score: np.ndarray, pct: np.ndarray, pos: np.ndarray, placed: list[tuple], domain: np.ndarray,
            trained: np.ndarray | None = None, up: np.ndarray | None = None, down: np.ndarray | None = None) -> dict:
    """How a model ranks the known not-runnable reaches (N: domain rows of the stretches ``placed``, without the rows
    it trained on as positives, ``trained``) against the known-run reaches (``pos`` without N) and the background
    (``pct``: each row's national percentile, 0-100, among the background).

    - ``auc_vs_not_runnable``: chance that a known-run reach outranks a not-runnable one (ties half); 0.5 = no
      separation, 1 = every run above every no-go reach;
    - ``median_pct``, ``share_top10``, ``share_top5``: where the no-go reaches sit nationally (a random reach: 50,
      10 %, 5 %);
    - ``precision_top10_labelled``: of the labelled reaches in the national top 10 %, the share on known runs (it
      depends on how many of each there are); ``precision_top10_balanced``: the same as if runs and no-go reaches were
      equally many (recall at 10 % / (recall + no-go share at 10 %));
    - ``below_neighbours``, ``median_contrast_pct``: per stretch, its median percentile minus that of the
      ``NEIGHBOURS`` reaches above and below it (the river around the portage); below 0 = the model marks the portage
      lower than the river around it;
    - ``per_stretch``: id, river, name, reaches, median percentile and its neighbours'."""
    n = len(score)
    tr = trained if trained is not None else np.zeros(n, dtype=bool)
    rows_all = [np.asarray(r, dtype=np.int64) for _, r in placed]
    allN = np.unique(np.concatenate(rows_all)) if rows_all else np.array([], dtype=np.int64)
    allN = allN[domain[allN]]
    N = allN[~tr[allN]]
    P = np.setdiff1d(np.asarray(pos, dtype=np.int64), allN)
    use = [(s, r[domain[r] & ~tr[r]]) for s, r in zip((s for s, _ in placed), rows_all, strict=True)]
    out = {"stretches": int(sum(1 for _, r in use if len(r))), "reaches": int(len(N)),
           "reaches_trained_on": int(tr[allN].sum()), "positives": int(len(P))}
    if not len(N) or not len(P):
        return out
    neg = np.sort(score[N])
    lo, hi = np.searchsorted(neg, score[P], "left"), np.searchsorted(neg, score[P], "right")
    share = float(np.mean(pct[N] >= 90.0))
    r10 = float(np.mean(pct[P] >= 90.0))
    tp, fp = int((pct[P] >= 90.0).sum()), int((pct[N] >= 90.0).sum())
    out |= {"auc_vs_not_runnable": round(float(np.mean((lo + hi) / 2.0) / len(neg)), 4),
            "median_pct": round(float(np.median(pct[N])), 1),
            "share_top10": round(share, 3), "share_top5": round(float(np.mean(pct[N] >= 95.0)), 3),
            "recall_top10": round(r10, 3),
            "precision_top10_labelled": round(tp / max(tp + fp, 1), 4),
            "precision_top10_balanced": round(r10 / (r10 + share), 3) if r10 + share > 0 else None}
    per, skip = [], set(allN.tolist())
    for s, r in use:
        if not len(r):
            continue
        nb = []
        if up is not None and down is not None:
            top = r[0]
            bottom = r[-1]
            nb = _walk(top, up, NEIGHBOURS, skip) + _walk(bottom, down, NEIGHBOURS, skip)
            nb = [i for i in nb if domain[i]]
        ex = s.extra or {}
        per.append({"id": ex.get("id", ""), "river": s.river, "name": ex.get("name", ""), "source": s.source,
                    "coords": s.coords, "reaches": int(len(r)), "pct": round(float(np.median(pct[r])), 1),
                    "neighbours_pct": round(float(np.median(pct[nb])), 1) if nb else None})
    con = [p["pct"] - p["neighbours_pct"] for p in per if p["neighbours_pct"] is not None]
    if con:
        out |= {"below_neighbours": round(float(np.mean(np.asarray(con) < 0)), 3),
                "median_contrast_pct": round(float(np.median(con)), 1)}
    out["per_stretch"] = per
    return out


def sourced(placed: list[tuple]) -> list[tuple]:
    return [(s, r) for s, r in placed if s.coords == "sourced"]


def cv_metrics(t: pd.DataFrame, mapped, placed: list[tuple], oof_path: Path | None = None,
               recipes: tuple | None = None) -> dict | None:
    """``metrics`` for the out-of-fold CV scores of every recipe in ``<root>/ml_oof.npz`` (``ml cv``), averaged over
    the repeats: no reach is scored by a model that saw its catchment, so the no-go reaches inside training rivers
    count too. Positives: the CV's (``ml.labels``: every guide reach of the domain); background as in the CV."""
    from . import ml
    from .national import nz_dir

    p = Path(oof_path or nz_dir() / "ml_oof.npz")
    if not p.exists() or not placed:
        return None
    L = ml.labels(t, mapped)
    z = np.load(p)
    keys = [k for k in z.files if k.startswith("cv_") and (recipes is None or k[3:] in recipes)]
    up, down = t["up"].to_numpy(), t["down"].to_numpy()
    P = np.flatnonzero(L.pos_eval)
    out = {}
    for k in keys:
        S = z[k]
        reps = []
        for r in range(S.shape[0]):
            sc = S[r].astype(float)
            fin = np.isfinite(sc)
            bg = np.sort(sc[L.bg & fin])
            pct = np.where(fin, 100.0 * np.searchsorted(bg, np.nan_to_num(sc, nan=-np.inf), "right") / max(len(bg), 1),
                           np.nan)
            reps.append(metrics(np.nan_to_num(sc, nan=-np.inf), pct, P[fin[P]], placed, L.domain & fin, up=up,
                                down=down))
        counts = ("stretches", "reaches", "reaches_trained_on", "positives")
        num = [x for x in reps[0] if isinstance(reps[0][x], int | float) and not isinstance(reps[0][x], bool)]
        m = {x: (reps[0][x] if x in counts else round(float(np.mean([q[x] for q in reps if q.get(x) is not None])), 4)
                 if any(q.get(x) is not None for q in reps) else None) for x in num}
        m["repeats"] = len(reps)
        if "per_stretch" in reps[0]:
            m["per_stretch"] = [dict(a, pct=round(float(np.mean([q["per_stretch"][i]["pct"] for q in reps])), 1),
                                     neighbours_pct=(round(float(np.mean([q["per_stretch"][i]["neighbours_pct"]
                                                                          for q in reps])), 1)
                                                     if a["neighbours_pct"] is not None else None))
                                for i, a in enumerate(reps[0]["per_stretch"])]
        out[k[3:]] = m
    return out


def summary_block(placed: list[tuple], t: pd.DataFrame) -> dict:
    """What the evaluations file says about the label set: file, version, stretches, reaches (domain), by source."""
    from collections import Counter

    dom = (t["area_km2"] >= 2.0).to_numpy()
    rows = [r[dom[r]] for _, r in placed]
    return {"labels": "labels/not_runnable.toml", "version": labels_version(), "stretches": len(placed),
            "reaches": int(len(np.unique(np.concatenate(rows)))) if rows else 0,
            "by_source": dict(Counter(s.source for s, _ in placed)),
            "by_coords": dict(Counter(s.coords for s, _ in placed)),
            "note": "Not-runnable stretches measure the models only (not in training). Few stretches: read the "
                    "numbers as anecdotes, not as a precision estimate."}


# ---------------------------------------------------------------------------- build: candidates -> labels + audit
AUDIT = REPO_ROOT / "docs" / "audits" / "not-runnable-2026-11.md"


def _falls_on_sections(t: pd.DataFrame, record_ids: set) -> dict:
    """Of the guide sections (``models.all_sections`` placed on ``t``), how many have a mapped waterfall on a reach
    (``<root>/external.pkl`` ``falls_n``): the portage records (``record_ids``) against all of them."""
    from .models import all_sections, map_sections
    from .national import nz_dir

    p = nz_dir() / "external.pkl"
    if not p.exists():
        return {}
    falls_n = pd.read_pickle(p)["falls_n"].to_numpy()
    if len(falls_n) != len(t):
        return {}
    has, port = {}, {}
    for m in map_sections(t, all_sections(), group=False):
        rid = (m.section.extra or {}).get("id")
        if rid and len(m.rows):
            has[rid] = bool((falls_n[m.rows] > 0).any())
    port = {r: v for r, v in has.items() if r in record_ids}
    return {"sections": len(has), "with_fall": int(sum(has.values())),
            "portage_sections": len(port), "portage_with_fall": int(sum(port.values())), "by_record": has}


def build(write: bool = True, refresh: bool = False, osm: bool = True, log=print) -> dict:
    """Fetch (cached), find the candidates, place them on the live national table and, with ``write``, write
    ``labels/not_runnable.toml``, the audit (``docs/audits/not-runnable-2026-11.md``) and the candidate tables
    (``data/labels/nogo/candidates.csv``, ``records.csv``). OSM is skipped (and said so) when Overpass cannot be
    reached."""
    import pyogrio

    from .models import all_sections, national_table
    from .national import nz_dir

    rg = fetch_riverguide(refresh=refresh, log=log)
    research = {r["id"]: r for r in research_records()}
    osm_d, osm_err = None, None
    if osm:
        try:
            osm_d = fetch_osm(refresh=refresh, log=log)
        except Exception as e:   # noqa: BLE001 - Overpass is often unreachable from the build machine
            osm_err = f"{type(e).__name__}: {e}"
            log(f"osm: Overpass not reachable ({osm_err}); OSM portages left out")
    fp = nz_dir() / "waterfalls.gpkg"
    falls = pyogrio.read_dataframe(fp) if fp.exists() else None
    t = national_table(log=log)
    mk = marker_candidates(rg, research)
    tx, recs = text_candidates(research, rg, falls, mk)
    gr = label_candidates(all_sections())
    oc, ctx = osm_candidates(osm_d) if osm_d else ([], {})
    cands = place(mk + tx + gr + oc, t, falls, log)
    fos = _falls_on_sections(t, {r["record"] for r in recs})
    for r in recs:
        r["fall_on_section"] = fos.get("by_record", {}).get(r["record"])
    from collections import Counter

    placed = [c for c in cands if c.decision == "label"]
    dom = (t["area_km2"] >= 2.0).to_numpy()
    summary = {
        "built": dt.datetime.now().isoformat(timespec="minutes"),
        "root": str(nz_dir().relative_to(REPO_ROOT) if nz_dir().is_relative_to(REPO_ROOT) else nz_dir()),
        "riverguide_records": len(rg), "riverguide_with_markers": sum(1 for r in rg.values() if r.get("marker_list")),
        "osm": "fetched" if osm_d else f"not reachable: {osm_err}" if osm_err else "skipped",
        "osm_context": ctx, "candidates": dict(Counter(c.source for c in cands)),
        "decisions": {s: dict(Counter(c.decision.split(":")[0] for c in cands if c.source == s))
                      for s in sorted({c.source for c in cands})},
        "placed": dict(Counter(c.source for c in placed)), "stretches": len(placed),
        "reaches": int(len(np.unique(np.concatenate([c.rows for c in placed])))) if placed else 0,
        "domain_reaches": int(len(np.unique(np.concatenate([c.rows[dom[c.rows]] for c in placed])))) if placed else 0,
        "records_mentioning_portages": len(recs),
        "records_hazard_portages": sum(1 for r in recs if r["hazard_portages"]),
        "records_by_strongest": dict(Counter(r["strongest"] or "hazard tag only" for r in recs)),
        "falls": {k: v for k, v in fos.items() if k != "by_record"},
        "placed_near_fall": sum(1 for c in placed if np.isfinite(c.fall_m) and c.fall_m <= FALL_NEAR_M),
    }
    if write:
        CACHE.mkdir(parents=True, exist_ok=True)
        cols = ["id", "source", "river", "region", "name", "kind", "decision", "why", "coords", "method", "record",
                "section", "url", "snippet", "how", "snap_m", "km", "fall_m"]
        pd.DataFrame([{k: getattr(c, k) for k in cols} | {"reaches": len(c.rows), "points": json.dumps(c.points)}
                      for c in cands]).to_csv(CACHE / "candidates.csv", index=False)
        pd.DataFrame(recs).to_csv(CACHE / "records.csv", index=False)
        write_labels(cands)
        write_audit(cands, recs, summary)
        (CACHE / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False))
        log(f"nogo: {len(placed)} stretches -> {LABELS}; audit -> {AUDIT}")
    return {"summary": summary, "candidates": cands, "records": recs}


def _md(rows: list[list], head: list[str]) -> list[str]:
    esc = lambda v: str(v).replace("|", "\\|").replace("\n", " ")  # noqa: E731
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(esc(v) for v in r) + " |"
                                                                        for r in rows]


def _m(v) -> str:
    return "" if v is None or (isinstance(v, float) and not np.isfinite(v)) else f"{v:.0f}"


def write_audit(cands: list[Candidate], recs: list[dict], summary: dict, path: Path = AUDIT) -> Path:
    """The placement audit (markdown): the stretches placed, the candidates left out and why, the guide records that
    mention portages (strongest sentence, a few words only) and whether a mapped waterfall is on their section."""
    s = summary
    out = [f"# Audit: known not-runnable stretches (rf-zmy.6, rf-hyg.14, {s['built'][:10]})", "",
           "Written by `uv run river-finder nogo build` (`src/river_finder/nogo.py`); the method and the metric "
           "results are in [docs/not-runnable-labels.md](../not-runnable-labels.md). Placement: `models.map_section` "
           f"on the live national table (`{s['root']}`): each point snaps to the nearest reach of the river's name "
           "within 3 km, else any reach within 700 m; a stretch follows the network between its points. A stretch is "
           f"placed only when every point is within {SNAP_MAX_M:.0f} m of a placed reach midpoint and it is at most "
           f"{PATH_MAX_KM:.0f} km long.", "",
           f"Sources: {s['riverguide_records']} NZ RiverGuide records ({s['riverguide_with_markers']} with markers), "
           f"{len(recs)} guide records that mention a portage ({s['records_hazard_portages']} tagged `portages` in the "
           f"research file), the run labels' not-runnable statuses and grades, and OpenStreetMap portages: "
           + (f"not reachable on {s['built'][:10]} (`{s['osm'][15:]}`), so none yet." if s["osm"].startswith("not")
              else f"{s['osm']}."), ""]
    out += ["## Counts", ""]
    srcs = sorted(s["decisions"])
    decs = sorted({d for v in s["decisions"].values() for d in v}, key=lambda d: (d != "label", d))
    out += _md([[src] + [s["decisions"][src].get(d, 0) for d in decs] for src in srcs], ["source"] + decs)
    out += ["", f"Placed: **{s['stretches']} stretches**, {s['reaches']} reaches ({s['domain_reaches']} of 2 km² or "
            "more, the model domain).", ""]
    out += ["## Placed stretches", ""]
    rows = [[c.river, c.name, c.kind, c.source, c.coords, c.method, len(c.rows), f"{c.km:.2f}", _m(c.snap_m),
             _m(c.fall_m), c.region, f"[link]({c.url})" if c.url else ""]
            for c in sorted((c for c in cands if c.decision == "label"), key=lambda c: (c.region, c.river))]
    out += _md(rows, ["river", "spot", "kind", "source", "coords", "located by", "reaches", "km", "snap m",
                      "nearest mapped fall m", "region", "source page"]) if rows else ["None."]
    out += ["", "## Candidates not used", "",
            "Guide sentences that call a spot compulsory, unrunnable or un-run but give no place for it are "
            "\"no location\" (a distance or a named feature in the text is needed: `nogo.TEXT_SPOTS`). Optional, past, "
            "man-made (weirs, dams, fences), transient (wood, slips) and flow-dependent portages are not labels.", ""]
    rows = [[c.river, c.section, c.source, c.decision, c.snippet or c.why, f"[link]({c.url})" if c.url else ""]
            for c in sorted((c for c in cands if c.decision != "label"), key=lambda c: (c.decision, c.river))]
    out += _md(rows, ["river", "section", "source", "decision", "words", "source page"]) if rows else ["None."]
    out += ["", "## Guide records that mention a portage", "",
            "One row per record: the strongest sentence (label > optional > flow > transient > man-made > past > "
            "mention), a few of its words, how many sentences fell in each class, and whether a mapped waterfall "
            "(OpenStreetMap via Overture) lies on the section as placed.", ""]
    f = s.get("falls") or {}
    if f:
        out += [f"Mapped waterfalls: {f['portage_with_fall']} of {f['portage_sections']} placed portage sections have "
                f"one on a reach, against {f['with_fall']} of {f['sections']} guide sections overall. Of the placed "
                f"stretches, {s['placed_near_fall']} {'lies' if s['placed_near_fall'] == 1 else 'lie'} within "
                f"{FALL_NEAR_M:.0f} m of a mapped fall.", ""]
    rows = [[r["river"], r["section"], r["strongest"] or "(tag only)", r["words"],
             " ".join(f"{d[:3]} {r['n_' + d]}" for d in STRENGTH if r["n_" + d]), "yes" if r["located"] else "",
             {True: "yes", False: "no"}.get(r.get("fall_on_section"), "?")]
            for r in sorted(recs, key=lambda r: (STRENGTH.index(r["strongest"]) if r["strongest"] else 9, r["river"]))]
    out += _md(rows, ["river", "section", "strongest", "words", "sentences", "placed", "fall on section"])
    path.write_text("\n".join(out) + "\n")
    return path
