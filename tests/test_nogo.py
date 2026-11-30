"""Known not-runnable stretches (nogo.py, rf-zmy.6): the guide-text reader, the label files, placement of a synthetic
portage, OSM portages, the precision metrics and the map's decoder (pages/map/51-nogo.js)."""

import json
import shutil
import subprocess

import numpy as np
import pandas as pd
import pytest
from pyproj import Transformer

from river_finder import models as M
from river_finder import nogo as NG
from river_finder import webapp
from river_finder.labels import Section, load_not_runnable, status_of
from river_finder.research import load_research

_LL = Transformer.from_crs("EPSG:2193", "EPSG:4326", always_xy=True)


@pytest.mark.parametrize("text, want", [
    ("Then as you turn the corner there is Wolf's Rocks, a compulsory portage, on the left is easiest.", "label"),
    ("A manky rapid just above the obvious Slot Gorge which is a mandatory portage.", "label"),
    ("There is one class V (P) rapid which has yet to be run.", "label"),
    ("From the lake outlet the river offers 3.5 km of boating before the sump and falls.", "label"),
    ("Nice class IV boating with a couple of portages around sumps.", "label"),
    ("One larger fall, about an hour from the put in, is normally portaged.", "label"),
    ("Then you are at the mandatory meltdown called Chernobyl.", ""),          # mandatory, but no portage
    ("Rapids reach IV but are easily portaged.", "optional"),
    ("Both rapids can be portaged if you get there and dont feel up for it.", "optional"),
    ("Before cyclone Gabrielle, the entrance was a portage. Now all runnable.", "past"),
    ("Lunch Rapid, a class VI teaser: there is a line and it has been run.", "past"),
    ("There has been a log stuck in the bottom for a while rendering it unrunnable.", "transient"),
    ("Once at the dam, take-out on the left and carry around it.", "man-made"),
    ("Head High Tackle, a sump which is unpaddleable at lower flows.", "flow"),
    ("Portage on river right.", "mention"),
    ("A lovely grade 3 run through native bush.", ""),
])
def test_judge_reads_what_a_guide_says_about_a_portage(text, want):
    got, words = NG.judge(text)
    assert got == want
    assert len(words.split()) <= 7   # a few words only, never the guide's text


def test_not_runnable_file_and_status_from_the_grade(tmp_path):
    p = tmp_path / "nr.toml"
    p.write_text('version = "t"\n'
                 '[[section]]\nid = "a"\nregion = "Otago"\nriver = "Alpha River"\nstatus = "not_runnable"\n'
                 'put_in = [170.0, -45.0]\ntake_out = [170.0, -45.0]\ncoords = "inferred"\nname = "Spot"\n'
                 '[[section]]\nid = "b"\nregion = "Otago"\nriver = "Beta River"\ngrade = "X"\nput_in = [170.1, -45.1]\n'
                 '[[section]]\nid = "c"\nregion = "Otago"\nriver = "Gamma River"\nstatus = "not_runnable"\n'
                 '[[section]]\nid = "d"\nregion = "Otago"\nriver = "Delta River"\nstatus = "runnable"\n'
                 'put_in = [170.2, -45.2]\n')
    got = load_not_runnable(p)
    assert [s.extra["id"] for s in got] == ["a", "b"]     # no point (c) or runnable (d): left out
    assert got[0].coords == "inferred" and got[0].extra["name"] == "Spot"
    assert got[1].status == "not_runnable" and got[1].coords == "sourced"
    assert status_of(None, "3") == "runnable" and status_of(None, "unfahrbar") == "not_runnable"
    assert status_of("runnable", "X") == "runnable"       # a stated status wins


def test_research_grade_marks_only_a_placed_stretch_not_runnable(tmp_path):
    p = tmp_path / "r.json"
    p.write_text(json.dumps({"sections": [
        {"id": "x1", "river": "Alpha River", "region": "Otago", "grade": "X",
         "put_in_coords": [-45.0, 170.0], "take_out_coords": [-45.01, 170.01]},
        {"id": "x2", "river": "Beta River", "region": "Otago", "grade": "unfahrbar"},
        {"id": "x3", "river": "Gamma River", "region": "Otago", "grade": "WW III (X)", "put_in_coords": [-45.0, 170.0]},
        {"id": "x4", "river": "Delta River", "region": "Otago", "grade": "4"}]}))
    got = {s.extra["id"]: s for s in load_research(p)}
    assert set(got) == {"x1", "x3", "x4"}                 # x2 has no extent: the name rule would take the river
    assert got["x1"].status == "not_runnable" and got["x1"].extra["status_from"] == "grade"
    assert got["x3"].status == "runnable" and got["x3"].extra["portage_spot"] is True
    assert got["x4"].status == "runnable" and "status_from" not in got["x4"].extra


def _river(n: int = 12):
    """One river draining east, 'Alpha River', reaches of 250 m."""
    x0, y0 = 1_850_000.0, 5_800_000.0
    xs, ys = np.array([x0 + 250.0 * i for i in range(n)]), np.full(n, y0)
    f = pd.DataFrame({"river": "Alpha River", "area_km2": np.linspace(3.0, 20.0, n), "length_m": 250.0,
                      "grad_s": 30.0, "down": [*range(1, n), -1], "guide_region": "Otago"})
    return M._finish(f, xs, ys), xs, ys


def test_a_synthetic_portage_places_like_a_known_run(tmp_path):
    """A spot snaps to one reach; one too far from the river is not placed; an OSM path's two ends give the reaches
    between them on the river nearest its middle; a distance below the put-in gives those reaches. Written to the
    labels file and read back, every stretch lands on the same reaches."""
    f, xs, ys = _river()
    cand = lambda cid, src, river, pts, **kw: NG.Candidate(cid, src, river, kw.pop("region", "Otago"), cid,  # noqa: E731
                                                           "portage", "label", points=pts, coords="sourced", **kw)
    spot = cand("rg:spot", "riverguide marker", "Alpha River", [_LL.transform(xs[5] + 30, ys[5] + 60)])
    far = cand("rg:far", "riverguide marker", "Alpha River", [_LL.transform(xs[5], ys[5] + 1500)])
    path = cand("osm:w1", "osm", "", [_LL.transform(xs[3], ys[3] + 40), _LL.transform(xs[4] + 100, ys[4] - 40)],
                region="")
    below = cand("rg:gorge", "riverguide text", "Alpha River", [_LL.transform(xs[0], ys[0])], below_km=(1.0, 1.5))
    NG.place([spot, far, path, below], f, log=lambda m: None)
    assert spot.decision == "label" and list(spot.rows) == [5] and spot.snap_m < 100
    assert far.decision.startswith("not placed: snapped")
    assert path.decision == "label" and list(path.rows) == [3, 4]
    assert path.river == "Alpha River" and path.region == "Otago"
    assert below.decision == "label" and list(below.rows) == [4, 5]   # reach midpoints at 1.125 and 1.375 km
    p = NG.write_labels([spot, far, path, below], tmp_path / "nr.toml", version="t")
    secs = load_not_runnable(p)
    assert sorted(s.extra["id"] for s in secs) == ["osm:w1", "rg:gorge", "rg:spot"]
    got = {s.extra["id"]: list(r) for s, r in NG.stretches(f, secs)}
    assert got == {"rg:spot": [5], "osm:w1": [3, 4], "rg:gorge": [4, 5]}


def test_osm_portages_leave_out_weirs_and_rapids():
    osm = {"elements": [
        {"type": "way", "id": 1, "tags": {"whitewater": "portage_way"},
         "geometry": [{"lat": -45.0, "lon": 170.0}, {"lat": -45.001, "lon": 170.002}]},
        {"type": "way", "id": 2, "tags": {"canoe": "portage"},
         "geometry": [{"lat": -44.0, "lon": 171.0}, {"lat": -44.001, "lon": 171.001}]},
        {"type": "node", "id": 3, "lat": -43.0, "lon": 172.0, "tags": {"whitewater": "rapid", "portage": "yes"}},
        {"type": "node", "id": 4, "lat": -44.0005, "lon": 171.0005, "tags": {"waterway": "weir"}},
        {"type": "node", "id": 5, "lat": -42.0, "lon": 172.0, "tags": {"whitewater": "put_in;egress"}},
        {"type": "node", "id": 6, "lat": -42.1, "lon": 172.0, "tags": {"portage": "no"}}]}
    cands, ctx = NG.osm_candidates(osm)
    assert {c.id: c.decision for c in cands} == {"osm:w1": "label", "osm:w2": "man-made", "osm:n3": "optional"}
    w1 = next(c for c in cands if c.id == "osm:w1")
    assert w1.points == [(170.0, -45.0), (170.002, -45.001)] and w1.url == "https://www.openstreetmap.org/way/1"
    assert ctx == {"put_in": 1, "egress": 1, "rapid": 1, "hazard": 0, "weir_or_dam": 1}


def test_metrics_rank_runs_against_the_no_go_reaches():
    n = 20
    score = np.arange(n, dtype=float)                   # reach i scores i; reaches run 0 -> 19 down one river
    score[[10, 11]] = 0.5                               # a portage the model scores low
    bg = np.arange(10)                                  # background: reaches 0-9
    pct = 100.0 * np.searchsorted(np.sort(score[bg]), score, "right") / len(bg)
    pos = np.arange(12, 20)                             # a known run, reaches 12-19
    dom = np.ones(n, dtype=bool)
    up, down = np.arange(-1, n - 1), np.r_[np.arange(1, n), -1]
    sec = lambda i: Section("Otago", "Alpha River", "not_runnable", extra={"id": i, "name": i})  # noqa: E731
    placed = [(sec("low"), np.array([10, 11])), (sec("in-run"), np.array([15]))]
    m = NG.metrics(score, pct, pos, placed, dom, up=up, down=down)
    assert (m["stretches"], m["reaches"], m["positives"]) == (2, 3, 7)    # reach 15 is no longer a positive
    assert m["auc_vs_not_runnable"] == pytest.approx(6 / 7, abs=1e-4)     # 12-14 beat 2 of 3, 16-19 all 3
    assert m["share_top10"] == pytest.approx(1 / 3, abs=1e-3) and m["median_pct"] == 10.0
    assert m["precision_top10_labelled"] == pytest.approx(7 / 8, abs=1e-4)
    assert m["precision_top10_balanced"] == pytest.approx(1 / (1 + 1 / 3), abs=1e-3)
    assert m["below_neighbours"] == 0.5                                     # the low portage, not the one in the run
    per = {p["id"]: p for p in m["per_stretch"]}
    assert per["low"]["pct"] == 10.0 and per["low"]["neighbours_pct"] == 100.0
    trained = np.zeros(n, dtype=bool)
    trained[15] = True                                  # a model that trained on reach 15 as runnable: left out
    t = NG.metrics(score, pct, pos, placed, dom, trained=trained)
    assert (t["reaches"], t["reaches_trained_on"]) == (2, 1) and t["auc_vs_not_runnable"] == 1.0


def test_evaluate_reports_the_no_go_reaches(monkeypatch):
    """models.evaluate with the no-go stretches: those on the card's training river are counted as trained on and
    measured apart (``including_trained_on``); those on the test river are measured; the other numbers are as
    without them."""
    x0, y0 = 1_850_000.0, 5_800_000.0   # as test_models._frame: Alpha River rows 0-5, Beta Stream rows 6-9
    xs = [x0 + 250 * i for i in range(6)] + [x0 + 250 * i for i in range(4)]
    ys = [y0] * 6 + [y0 + 20_000] * 4
    f = M._finish(pd.DataFrame({"river": ["Alpha River"] * 6 + ["Beta Stream"] * 4,
                                "area_km2": [3, 4, 5, 6, 7, 8, 3, 4, 5, 6.0], "length_m": 250.0, "grad_s": [30.0] * 10,
                                "down": [1, 2, 3, 4, 5, -1, 7, 8, 9, -1], "guide_region": "Waikato"}),
                  np.array(xs), np.array(ys))
    for c in M._RAW:
        if c not in f:
            f[c] = np.linspace(1, 2, len(f))
    f["maf_m3s"] = np.linspace(1, 20, len(f))
    mapped = M.map_sections(f, [Section("Waikato", "Alpha River", "runnable", put_in=_LL.transform(xs[0], ys[0]),
                                        take_out=_LL.transform(xs[2], ys[2])),
                                Section("Waikato", "Beta Stream", "runnable", put_in=_LL.transform(xs[6], ys[6]),
                                        take_out=_LL.transform(xs[7], ys[7]))])   # rows 3-5 and 8-9: background
    split = {"name": "t", "train": [mapped[0].key], "test": [mapped[1].key]}
    monkeypatch.setattr(M, "list_cards", lambda: [])
    card = M.train(f, mapped, split, "vt", "t", "")
    nr = lambda i: Section("Waikato", "x", "not_runnable", coords="sourced", extra={"id": i})  # noqa: E731
    nogo = [(nr("on-train"), np.array([1])), (nr("on-test"), np.array([7]))]
    plain, e = M.evaluate(card, f, mapped, split), M.evaluate(card, f, mapped, split, nogo=nogo)
    assert {k: v for k, v in e.items() if k != "not_runnable"} == plain
    b = e["not_runnable"]
    assert (b["reaches"], b["reaches_trained_on"], b["positives"]) == (1, 1, 1)
    assert b["including_trained_on"]["reaches"] == 2 and "auc_vs_not_runnable" in b


def test_nogo_record_shape():
    from river_finder.webdata import nogo_record

    s = Section("Otago", "Teviot River", "not_runnable", put_in=(169.58, -45.55), take_out=(169.58, -45.55),
                source="riverguide marker", coords="sourced",
                extra={"id": "rg:1", "name": "Wolfs Portage", "kind": "portage", "url": "https://rg/1",
                       "summary": "A portage.", "snippet": "compulsory portage", "section_title": "Teviot",
                       "method": "NZ RiverGuide marker", "retrieved": "2026-11-30"})
    r = nogo_record(s, [5, 6])
    assert r["src"] == "riverguide" and r["srcName"] == "NZ RiverGuide (Whitewater NZ)"
    assert r["spot"] == [-45.55, 169.58] and r["ends"] is None and r["m"] == [5, 6]
    assert r["links"] == [{"t": "NZ RiverGuide: Teviot River - Teviot", "u": "https://rg/1"}]
    o = nogo_record(Section("Otago", "", "not_runnable", put_in=(170.0, -45.0), take_out=(170.1, -45.1), source="osm",
                            extra={"id": "osm:w1", "url": "https://osm/w1"}), [1])
    assert o["src"] == "osm" and o["ends"] == [[-45.0, 170.0], [-45.1, 170.1]]


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_map_draws_the_no_go_file_in_red(tmp_path):
    """pages/map/51-nogo.js reads <id>_nogo.json (webdata.write_nogo): one red line and one ring per stretch whose
    reaches are in the region (a record from another build is skipped), the legend entry, the card, the details and
    the stretches on a set of reaches (the river details' block)."""
    rec = {"id": "rg:1", "river": "Teviot River", "name": "Wolfs Portage", "kind": "portage", "src": "riverguide",
           "srcName": "NZ RiverGuide (Whitewater NZ)", "summary": "A portage.", "snippet": "compulsory portage",
           "links": [{"t": "Guide", "u": "https://rg/1"}], "spot": [-45.5, 169.5], "ends": None, "coords": "sourced",
           "method": "NZ RiverGuide marker", "section": "Teviot", "retrieved": "2026-11-30", "m": [1, 2]}
    stale = dict(rec, id="rg:2", m=[7])
    js = webapp.web_root().joinpath("pages/map/51-nogo.js").read_text()
    (tmp_path / "run.mjs").write_text(
        "const out = { layers: {}, data: null, vis: {} };\n"
        f"const FILE = {json.dumps({'v': 1, 'version': 't', 'r': [rec, stale]})};\n"
        "globalThis.fetch = async () => ({ ok: true, json: async () => FILE });\n"
        "const det = {}, nodes = {}, hooks = [];\n"
        "const el = (tag, a, ...kids) => ({ tag, ...(a || {}),\n"
        "  kids: kids.flat().filter((k) => k != null && k !== false) });\n"
        "const util = { el, icon: () => '', copyable: (t) => t,\n"
        "  fmt: { coord: (a, b) => `${a},${b}`, grad: String, flow: String, km2: String } };\n"
        "const S = { d: [1, 2, -1], len: [250, 250, 250], g: [10, 20, 30], maf: [5, 6, 7], a: [3, 4, 5],\n"
        "  r: [0, 0, 0],\n"
        "  rivers: ['Teviot River'], c: [[[0, 0], [1, 1]], [[1, 1], [2, 2]], [[2, 2], [3, 3]]] };\n"
        "const R = { id: 'r', title: 'Region', segments: S };\n"
        "const RF = { util, detail: { register: (k, f) => { det[k] = f; }, open() {} }, go() {},\n"
        "  runs: { chains: (S, m) => [m.flatMap((i) => S.c[i])] },\n"
        "  data: { region: async () => R, ensure: async () => R, entry: () => null } };\n"
        "globalThis.window = { RF };\n"
        "const M = RF.mapkit = { layerInits: [], geometry: {}, card: {}, defineLayer: (d) => { nodes[d.id] = d; },\n"
        "  isVisible: () => true, colorOf: () => '#c53030', vis: (id, on) => { out.vis[id] = on; }, renderTree() {},\n"
        "  onTheme() {}, casing: () => '#fff', clickable() {}, onData: (f) => hooks.push(f), onIndex() {},\n"
        "  rk: () => 0, ridOf: () => 'r', Rof: () => R, has: (R, i) => i >= 0 && i < 3,\n"
        "  addLayer: (d) => { out.layers[d.id] = d; },\n"
        "  map: { addSource() {}, getLayer: (id) => out.layers[id], setPaintProperty() {},\n"
        "    getSource: () => ({ setData: (d) => { out.data = d; } }) } };\n"
        f"(0, eval)({json.dumps(js)});\n"
        "M.layerInits.forEach((f) => f());\n"
        "M.ready = true; M.R = R;\n"
        "hooks.forEach((h) => h(R));\n"
        "await new Promise((r) => setTimeout(r, 0)); await new Promise((r) => setTimeout(r, 0));\n"
        "out.feats = out.data.features.map((f) => f.geometry.type);\n"
        "out.count = nodes.nogo.count(); out.legend = nodes.nogo.legend; out.token = nodes.nogo.colors[0].token;\n"
        "const N = await M.nogo.file('r');\n"
        "out.on = M.nogo.on(N, S, [2]).map((r) => r.id); out.off = M.nogo.on(N, S, [0]).length;\n"
        "const f = M.nogoFeature(N.r[0], R);\n"
        "out.card = M.card.nogo(f).eyebrow; out.geom = M.geometry.nogo(f).type;\n"
        "const d = await det.nogo(f, { actions: { append() {} }, close() {} });\n"
        "out.title = d.title; out.eyebrow = d.eyebrow;\n"
        "out.block = M.nogo.section(M.nogo.on(N, S, [1, 2]), R).kids[0].text;\n"
        "console.log(JSON.stringify(out));\n")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert got["feats"] == ["MultiLineString", "Point"]          # the stale record (reach 7 of 3) is skipped
    assert got["count"] == 1 and got["legend"] == "Known portage or unrunnable stretch" and got["token"] == "--crit"
    assert got["on"] == ["rg:1"] and got["off"] == 0
    assert got["card"] == "Known no-go stretch · NZ RiverGuide (Whitewater NZ)" and got["geom"] == "MultiLineString"
    assert got["title"] == "Teviot River: Wolfs Portage" and got["eyebrow"] == "Known no-go stretch"
    assert got["block"] == "Known no-go stretch"
    assert got["vis"] == {"nogo-line": True, "nogo-casing": True, "nogo-dot": True}
