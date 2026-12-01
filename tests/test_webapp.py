"""The web app build: bundle order, both outputs, data linking, and that the bundled JS parses."""

import json
import re
import shutil
import subprocess

import pytest

from river_finder import webapp


def _payload(**kw):
    p = {"app": {"target": "site", "built": "2026-11-18", "commit": "", "basemapsKey": ""}, "regions": [],
         "model": None, "registry": None}
    p.update(kw)
    return p


def test_bundle_order_core_first_pages_then_start():
    js = webapp.js_files()
    assert js[: len(webapp.CORE_JS)] == list(webapp.CORE_JS)
    assert js[-1] == webapp.START_JS
    for page in webapp.PAGES:
        assert any(f.startswith(f"pages/{page}/") for f in js), f"page {page} has no script"
    css = webapp.css_files()
    assert css[:2] == list(webapp.CORE_CSS)


def test_render_inlines_everything_and_data_round_trips():
    page = webapp.render(_payload(regions=[{"id": "x", "title": "</script> X", "bounds": [[0, 0], [1, 1]]}]))
    for marker in ("/*%%CSS%%*/", "/*%%JS%%*/", "%%DATA%%", "<!--%%LIBS%%-->"):
        assert marker not in page
    assert "<html" not in page  # the artifact host adds the skeleton
    blob = re.search(r'<script type="application/json" id="rf-data">(.*?)</script>', page, re.S).group(1)
    assert json.loads(blob)["regions"][0]["title"] == "</script> X"
    for f in webapp.js_files():
        assert f"--- {f} ---" in page


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_bundled_js_parses(tmp_path):
    js = webapp._bundle(webapp.js_files(), ("/*", "*/"))
    f = tmp_path / "bundle.js"
    f.write_text(js)
    r = subprocess.run(["node", "--check", str(f)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_build_writes_site_and_artifact_and_links_data(tmp_path):
    data = tmp_path / "viewer_nz"
    data.mkdir()
    (data / "regions_index.json").write_text(json.dumps([{"id": "r1", "title": "R1", "src": "r1.json",
                                                          "bounds": [[-38, 175], [-37, 176]]}]))
    (data / "r1.json").write_text("{}")
    (data / "index.html").write_text("legacy page")
    out = tmp_path / "web"
    res = webapp.build(out, data, basemaps_key="k123")
    site, art = res["site"].read_text(), res["artifact"].read_text()
    assert site.startswith("<!doctype html>") and "viewport-fit=cover" in site
    assert not art.startswith("<!doctype")
    assert (out / "r1.json").exists() and res["regions"] == 1
    assert "legacy page" not in (out / "index.html").read_text()
    assert '"basemapsKey":"k123"' in site and "k123" not in art  # keys only in the standalone site
    # a data file the source no longer has (an earlier build's) is removed; the page and icons stay
    (out / "r1_m_v4.txt").write_text("8 m scores")
    webapp.build(out, data, basemaps_key="k123")
    assert not (out / "r1_m_v4.txt").exists() and (out / "r1.json").exists() and (out / "favicon.svg").exists()


def test_build_gives_the_site_the_logo_icon(tmp_path):
    res = webapp.build(tmp_path / "web", None, basemaps_key="")
    site, art = res["site"].read_text(), res["artifact"].read_text()
    for name in webapp.ICON_FILES:
        assert (tmp_path / "web" / name).stat().st_size > 0
    assert '<link rel="icon" href="favicon.svg" type="image/svg+xml">' in site
    assert '<link rel="apple-touch-icon" href="apple-touch-icon.png">' in site
    assert "favicon" not in art   # the artifact host gives its own icon
    svg = (tmp_path / "web" / "favicon.svg").read_text()
    logo = re.search(r"logo: '(.*?)',", (webapp.web_root() / "core" / "rf.js").read_text()).group(1)
    for d in re.findall(r'd="([^"]+)"', logo):   # the icon draws the header logo's paths
        assert f'd="{d}"' in svg


def test_site_counts_page_views_with_goatcounter_and_the_artifact_does_not(tmp_path):
    res = webapp.build(tmp_path / "web", None, basemaps_key="")
    site, art = res["site"].read_text(), res["artifact"].read_text()
    head, body = site.split("</head>", 1)
    assert 'data-goatcounter="https://stats.jmcc.nz/count"' in head
    assert 'src="https://stats.jmcc.nz/count.js"' in head and "async" in head
    assert "location.host + p" in head   # one dashboard for several apps: every path starts with the host
    # page changes: counted after the app started (RF exists), as host + path + "#<page>" only (no map view or area)
    assert body.index("window.RF._start()") < body.index('RF.on("page"')
    assert 'location.host + location.pathname + "#" + e.id' in body
    assert "location.hash" not in webapp.GOATCOUNTER_HEAD + webapp.GOATCOUNTER_PAGES
    assert "goatcounter" not in art and "stats.jmcc.nz" not in art


def test_redirect_stub_keeps_path_query_and_hash_and_counts_nothing():
    stub = (webapp.web_root() / "redirect" / "index.html").read_text()
    assert 'location.replace(to)' in stub
    assert '"https://" + HOST + path + location.search + location.hash' in stub
    assert 'replace(/^\\/river-finder(?=\\/|$)/, "")' in stub
    assert "if (location.host === HOST) return;" in stub   # deployed on the new host by mistake: no loop
    assert '<meta name="robots" content="noindex">' in stub and '<link rel="canonical"' in stub
    assert "<noscript><meta http-equiv=\"refresh\"" in stub   # a bare refresh would loop on the new host
    assert "goatcounter" not in stub.lower()


def test_pages_push_the_site_branch_not_gh_pages():
    import inspect

    assert webapp.SITE_BRANCH == "site"
    assert inspect.signature(webapp.deploy_pages).parameters["branch"].default == "site"


def test_stage_pages_keeps_only_the_site(tmp_path):
    out = tmp_path / "web"
    (out / "glyphs").mkdir(parents=True)
    for name in ("index.html", "artifact.html", "index_fragment.html", "ml.html", "ml_fragment.html", "r1.json",
                 "r1_sat.jpg", "glyphs/a.txt"):
        (out / name).write_text("x")
    stage = webapp.stage_pages(out, tmp_path / "pages")
    got = sorted(str(p.relative_to(stage)) for p in stage.rglob("*") if p.is_file())
    assert got == [".nojekyll", "glyphs/a.txt", "index.html", "ml.html", "r1.json"]


def test_section_record_shapes_a_research_section():
    from river_finder.labels import Section
    from river_finder.webdata import section_record, source_group

    s = Section(region="Bay of Plenty", river="Kaituna River", status="runnable", grade="4-4+",
                put_in=(176.38, -37.88), take_out=(176.39, -37.84), coords="inferred",
                extra={"id": "riverguide:x", "primary_source": "riverguide", "section": "Lowers", "grade_max": 5,
                       "description": "Pushy gorge.", "hazards": ["wood"]})
    rec = section_record(s, [3, 4], "put-in to take-out",
                         {"riverguide:x": {"sources": [{"title": "NZ RiverGuide", "url": "https://www.riverguide.co.nz/x"}]}})
    assert source_group(s) == "riverguide" and rec["src"] == "riverguide"
    assert rec["putIn"] == [-37.88, 176.38]  # [lat, lon]
    assert 4 <= rec["gnum"] < 5 and rec["gmax"] == 5
    assert rec["links"] == [{"t": "NZ RiverGuide", "u": "https://www.riverguide.co.nz/x"}] and rec["m"] == [3, 4]
    local = Section(region="kaimai", river="Tuakopae Stream", status="runnable", source="Sean: top run")
    assert source_group(local) == "local" and section_record(local, [1], "name")["desc"] == "Sean: top run"
    local.extra = {"take_out_river": "Kaukaumoutiti Stream", "coords": "inferred"}   # known_runs.toml's own keys
    assert source_group(local) == "local" and section_record(local, [1], "name")["desc"] == "Sean: top run"


def test_area_code_covers_every_land_cell():
    import numpy as np

    from river_finder.areacode import CODE_STEP, decode_area, encode_area

    a = np.array([np.nan, -1.0, 2.5e-5, 6.4e-5, 0.0014, 1.0, 120.0, 25_000.0])  # sea, nodata, 5 m and 8 m cells, ...
    c = encode_area(a)
    assert c[0] == 0 and c[1] == 0 and (c[2:] >= 2).all()  # one cell already has an area code
    back = decode_area(c[2:])
    assert np.all(np.abs(np.log10(back) - np.log10(a[2:])) <= CODE_STEP / 2 + 1e-9)


def test_site_payload_has_the_rain_url_and_the_artifact_none(tmp_path, monkeypatch):
    monkeypatch.delenv(webapp.RAIN_ENV, raising=False)
    assert webapp.rain_base() == webapp.RAIN_BASE and webapp.RAIN_BASE.startswith("https://raw.githubusercontent.com/")
    assert webapp.rain_base("http://localhost:8891") == "http://localhost:8891/" and webapp.rain_base("") == ""
    monkeypatch.setenv(webapp.RAIN_ENV, "http://localhost:9/rain/")
    assert webapp.rain_base() == "http://localhost:9/rain/"
    res = webapp.build(tmp_path / "web", None, basemaps_key="", rain="http://localhost:8891/")
    assert '"rainBase":"http://localhost:8891/"' in res["site"].read_text()
    assert '"rainBase":""' in res["artifact"].read_text()  # the artifact host blocks other hosts


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_rain_decoder_matches_the_reference_decoder(tmp_path):
    """core/rain.js reads what rainfall/live.py writes: nulls, constant fields, log areas, u8 bits; gzip or plain."""
    import gzip

    import numpy as np

    from river_finder.rainfall import live

    n = 7

    def mm(k, x):
        return {"k": f"{k}_mm_{x}h", "kind": "u16null", "scale": 0.1, "add": 0.0, "of": k, "x": x}

    cols = [({"k": "area_km2", "kind": "u16log", "scale": live.AREA_SCALE, "add": live.AREA_ADD},
             live.quantize_area(np.array([1e-5, 0.3, 2, 45, 300, 3000, 1e5]))),
            (mm("obs", 24), live.quantize_mm(np.array([0, 0.1, 0.5, 12.34, np.nan, 250, 6553.4]))),
            (mm("fc", 24), live.quantize_mm(np.full(n, np.nan))),  # constant: no forecast
            (mm("fc", 6), live.quantize_mm(np.full(n, 2.5))),
            ({"k": "flags", "kind": "u8"}, np.array([0, 1, 2, 8, 16, 0, 1], np.uint8)),
            ({"k": "obs_prod_24h", "kind": "u8", "of": "observed", "x": 24}, np.ones(n, np.uint8))]
    raw = live.encode_region({"schema": 1, "region": "r1", "n": n, "generated": "2026-11-20T21:52:26Z",
                              "windows": [6, 24]}, cols)
    (tmp_path / "r1.bin.gz").write_bytes(gzip.compress(raw, mtime=0))
    (tmp_path / "r1.bin").write_bytes(raw)
    head, want = live.decode_region(raw)
    rain = webapp.web_root().joinpath("core/rain.js").read_text()
    (tmp_path / "run.mjs").write_text(
        "import fs from 'node:fs';\n"
        "globalThis.window = { RF: { config: { target: 'site', rainBase: 'x/' }, state: {}, emit() {} } };\n"
        "globalThis.document = { visibilityState: 'visible', addEventListener() {} };\n"
        f"(0, eval)({json.dumps(rain)});\n"
        "const out = {};\n"
        "for (const f of ['r1.bin.gz', 'r1.bin']) {\n"
        "  const { head, cols } = await window.RF.rain.decode(fs.readFileSync(new URL(f, import.meta.url)));\n"
        "  out[f] = Object.fromEntries(head.fields.map((x) => { const c = cols[x.k];\n"
        "    return [x.k, c == null || typeof c === 'number' ? { const: c }\n"
        "      : Array.from(c, (v) => (Number.isNaN(v) ? null : v))]; }));\n"
        "}\n"
        "out.m3 = [850, 3400, 120000, 4.1e6, 1.2e8].map(window.RF.rain.fmt.m3);\n"
        "console.log(JSON.stringify(out));\n")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    for f in ("r1.bin.gz", "r1.bin"):
        for spec in head["fields"]:
            k, g = spec["k"], got[f][spec["k"]]
            if "const" in g:
                a = np.full(n, np.nan if g["const"] is None else g["const"], dtype=float)
            else:
                a = np.array([np.nan if v is None else v for v in g], dtype=float)
            np.testing.assert_allclose(a, want[k].astype(float), rtol=1e-6, equal_nan=True, err_msg=f"{f} {k}")
    assert got["m3"] == ["850", "3.4k", "120k", "4.1M", "120M"]


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
@pytest.mark.parametrize("target,key", [("site", ""), ("site", "DUMMY"), ("artifact", "")])
def test_aerial_basemap_only_with_a_basemaps_key(tmp_path, target, key):
    """pages/map/20-basemaps.js: the Aerial option and its tile source exist only on a site built with a key
    (like Topo50); on the artifact the option shows but cannot be chosen (the host blocks tile servers)."""
    js = webapp.web_root().joinpath("pages/map/20-basemaps.js").read_text()
    (tmp_path / "run.mjs").write_text(
        "const out = { sources: {}, layers: {}, vis: {} };\n"
        f"const RF = {{ config: {{ target: {json.dumps(target)}, basemapsKey: {json.dumps(key)} }},\n"
        "  util: { debounce: (f) => f, toast() {} }, data: { regions: () => [] },\n"
        "  credits: { map: { satellite: 'SAT' } } };\n"
        "globalThis.window = { RF };\n"
        "globalThis.document = { querySelector: () => null };\n"
        "const M = RF.mapkit = { prefs: { basemap: 'linz-aerial', catch: {} }, onData() {}, onIndex() {},\n"
        "  onTheme() {},\n"
        "  token: () => '#888', isDark: () => false,\n"
        "  addLayer: (def) => { out.layers[def.id] = def; }, vis: (id, on) => { out.vis[id] = on; },\n"
        "  map: { addSource: (id, s) => { out.sources[id] = s; }, on() {}, getLayer: () => null,\n"
        "         getSource: () => null } };\n"
        f"(0, eval)({json.dumps(js)});\n"
        "M.initBasemaps();\n"
        "out.picker = M.BASEMAPS.filter((b) => !M.basemapHidden(b)).map((b) => [b.id, M.basemapAvailable(b)]);\n"
        "console.log(JSON.stringify(out));\n")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    picker = dict(got["picker"])
    if target == "site" and not key:
        assert "linz-aerial" not in picker and "topo" not in picker
        assert "bm-aerial" not in got["sources"] and got["vis"]["terrain-nz"] and not got["vis"]["bm-aerial"]
    elif target == "site":
        assert picker["linz-aerial"] and picker["topo"]
        src = got["sources"]["bm-aerial"]
        assert src["tiles"] == ["https://basemaps.linz.govt.nz/v1/tiles/aerial/WebMercatorQuad/{z}/{x}/{y}.webp?api=DUMMY"]
        assert "minzoom" not in src and "minzoom" not in got["layers"]["bm-aerial"] and "LINZ" in src["attribution"]
        assert got["vis"]["bm-aerial"] and not got["vis"]["bm-sat"]  # the LINZ layer at every zoom, on its own
        assert got["sources"]["bm-sat"]["attribution"] == "SAT"   # the EOX credit while the satellite map is in view
    else:
        assert picker["linz-aerial"] is False and "bm-aerial" not in got["sources"] and not got["vis"]["bm-aerial"]


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
@pytest.mark.parametrize("target,key,prefs,want", [
    ("site", "DUMMY", {}, "bm-aerial"),                                   # a new visitor: the LINZ aerial photos
    ("site", "DUMMY", {"basemap": "terrain"}, "bm-aerial"),               # an old saved default, never picked
    ("site", "DUMMY", {"basemap": "topo", "basemapChosen": True}, "bm-topo"),   # a picked base map stays
    ("site", "", {}, "terrain-nz"),                                       # no key: no aerial, terrain
    ("artifact", "", {}, "terrain-nz"),
])
def test_default_basemap_is_linz_aerial_where_the_site_has_it(tmp_path, target, key, prefs, want):
    js = webapp.web_root().joinpath("pages/map/20-basemaps.js").read_text()
    (tmp_path / "run.mjs").write_text(
        "const out = { vis: {} };\n"
        f"const RF = {{ config: {{ target: {json.dumps(target)}, basemapsKey: {json.dumps(key)} }},\n"
        "  util: { debounce: (f) => f, toast() {} }, data: { regions: () => [] },\n"
        "  credits: { map: { satellite: 'SAT' } } };\n"
        "globalThis.window = { RF };\n"
        "globalThis.document = { querySelector: () => null };\n"
        f"const M = RF.mapkit = {{ prefs: Object.assign({{ basemap: 'terrain', catch: {{}} }}, {json.dumps(prefs)}),\n"
        "  onData() {}, onIndex() {}, onTheme() {}, token: () => '#888', isDark: () => false, savePrefs() {},\n"
        "  addLayer() {}, vis: (id, on) => { out.vis[id] = on; },\n"
        "  map: { addSource() {}, on() {}, getLayer: () => null, getSource: () => null } };\n"
        f"(0, eval)({json.dumps(js)});\n"
        "M.initBasemaps();\n"
        "out.on = Object.keys(out.vis).filter((k) => out.vis[k] && k !== 'catch');\n"
        "out.basemap = M.prefs.basemap;\n"
        "console.log(JSON.stringify(out));\n")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert got["on"] == [want]


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_score_layer_colours_every_reach_from_one_expression(tmp_path):
    """pages/map/52-score.js: off by default, placed after Predicted runs; on, the model's percentiles go to MapLibre
    once as a literal array indexed by the drawn reach (j; no per-reach features); "From" makes lower reaches
    transparent and
    a tap on one is declined; a model switch repaints with that model's scores."""
    panel = webapp.web_root().joinpath("pages/map/30-panel.js").read_text()
    js = webapp.web_root().joinpath("pages/map/52-score.js").read_text()
    (tmp_path / "run.mjs").write_text(
        "const out = { paint: [], vis: {}, sources: {}, clicks: [] };\n"
        "const handlers = {};\n"
        "const scores = { v1: [10.2, 55.5, 71, 99.6], v2: [90, 80, 20, 0.4] };\n"
        "const RF = { state: { model: 'v1', runParams: {} },\n"
        "  util: { el: () => ({}), fmt: { int: String }, css: () => '' },\n"
        "  runs: { rankOf: (p, m) => (p && p.rankBy) || (m ? 'model' : 'pareto'),\n"
        "    scores: (R, o) => (o.rankBy === 'model' ? o.model.pct : [5, 6, 7, 8]) },\n"
        "  on: (e, f) => { handlers[e] = f; }, models: { get: (id) => ({ title: `${id}: test` }) },\n"
        "  data: { scores: async (r, m) => ({ pct: scores[m], role: null }) } };\n"
        "globalThis.window = { RF };\n"
        "const feats = [0, 1, 2, 3].map((i) => ({ type: 'Feature', properties: { rk: 0, i, j: i, w: i / 3 },\n"
        "  geometry: null }));\n"
        "const layers = {};\n"
        "const M = RF.mapkit = { prefs: { layers: {}, colors: {} }, savePrefs() {}, layerInits: [],\n"
        "  card: { reach: () => ({ lines: [] }) },\n"
        "  onData() {}, onTheme() {}, renderTree() {}, renderLegend() {}, updateNote() {},\n"
        "  rk: () => 0, ridOf: () => 'r', has: () => true,\n"
        "  addLayer: (def) => { layers[def.id] = def; }, vis: (id, on) => { out.vis[id] = on; },\n"
        "  clickable: (c) => { out.clicks.push(c); }, reachFeature: (i) => ({ kind: 'reach', seg: i }),\n"
        "  map: { addSource: (id, s) => { out.sources[id] = s; }, getLayer: (id) => layers[id],\n"
        "    getSource: (id) => ({ setData: (d) => { out.sources[id].n = d.features.length; } }),\n"
        "    setPaintProperty: (id, k, v) => out.paint.push([id, k, v]) } };\n"
        f"(0, eval)({json.dumps(panel)});\n"
        "M.colorOf = (id, k) => `#${k}`;\n"
        "M.defineLayer({ id: 'pred', label: 'Predicted runs' });\n"
        "M.defineLayer({ id: 'pred-listed', parent: 'pred' });\n"
        "M.defineLayer({ id: 'linz', label: 'LINZ' });\n"
        f"(0, eval)({json.dumps(js)});\n"
        "out.order = M.order.slice(); out.defaultOn = M.nodes.get('score').defaultOn;\n"
        "M.layerInits.forEach((f) => f());\n"
        "M.ready = true; const R = { id: 'r', segments: { g: [1, 1, 1, 1], reg: [1, 2, 3, 4] } };\n"
        "M.view = { regions: [R], version: 1 }; M.Rof = () => R;\n"
        "M.netData = { features: feats };\n"
        "const tick = () => new Promise((r) => setTimeout(r, 0));\n"
        "M.nodes.get('score').apply(); out.offVis = out.vis['score-line'];\n"
        "M.prefs.layers.score = true; M.nodes.get('score').apply(); await tick();\n"
        "const last = () => out.paint.filter((p) => p[0] === 'score-line').pop()[2];\n"
        "out.first = last(); out.lo = out.sources['src-score-lo'].n; out.onVis = out.vis['score-line'];\n"
        "const n0 = out.paint.length; M.nodes.get('score').apply(); out.repaints = out.paint.length - n0;\n"
        "M.prefs.score.min = 70; M.nodes.get('score').apply(); out.cut = last();\n"
        "const c = out.clicks[0], pr = (i) => ({ properties: { i, j: i, rk: 0 } });\n"
        "const hit = (i) => c.feature(pr(i), null, [pr(i)]);\n"
        "out.tap = [hit(0), hit(3)];\n"
        "RF.state.model = 'v2'; handlers.model(); await tick(); out.v2 = last();\n"
        "const n1 = out.paint.length; RF.state.runParams = {}; handlers.runs(); await tick();\n"
        "out.sameScores = out.paint.length - n1;\n"
        "RF.state.runParams = { rankBy: 'wsum' }; handlers.runs(); await tick(); out.wsum = last();\n"
        "console.log(JSON.stringify(out));\n")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert got["order"] == ["pred", "score", "pred-listed", "linz"] and got["defaultOn"] is False
    assert got["offVis"] is False and got["onVis"] is True
    assert got["lo"] == 2  # the zoomed-out source: reaches with w >= 0.422 (30 km²)
    let, var, value, ramp = got["first"]
    assert let == "let" and var == "v" and value == ["at", ["get", "j"], ["literal", [10, 56, 71, 100]]]
    assert ramp == ["interpolate", ["linear"], ["var", "v"], 0, "#lo", 50, "#mid", 100, "#hi"]
    assert got["repaints"] == 0  # another layer toggled: same scores, same colours, nothing re-sent
    case = got["cut"][3]
    assert case[:3] == ["case", ["<", ["var", "v"], 70], "rgba(0,0,0,0)"] and case[3][3:5] == [70, "#lo"]
    assert got["tap"] == [None, {"kind": "reach", "seg": 3}]
    assert got["v2"][2] == ["at", ["get", "j"], ["literal", [90, 80, 20, 0]]]
    assert got["sameScores"] == 0  # new run-finder settings, same model percentiles: nothing repainted
    assert got["wsum"][2] == ["at", ["get", "j"], ["literal", [5, 6, 7, 8]]]  # follows the ranking in use


# pages/map/52-score.js with an area's result (rf-7e7.1): the area's list has reaches 1 and 3 of region r (tile 7,
# loaded) and 0 and 2 of region s (tile 9, not loaded)
AREA_SCORE_JS = """
const out = { paint: {}, vis: {}, sources: {}, clicks: [], filters: {}, moved: [] };
const handlers = {};
const RF = { state: { model: 'v1', runParams: {}, area: { kind: 'region', region: 'r' } },
  util: { el: () => ({}), fmt: { int: String }, css: () => '' },
  runs: { rankOf: () => 'model', scores: (R, o) => o.model.pct },
  on: (e, f) => { handlers[e] = f; }, models: { get: (id) => ({ title: id }) },
  data: { scores: async () => ({ pct: [10, 20, 30, 40], role: null }), tiles: { loaded: () => [{ ti: 7 }] } } };
const all = { n: 4, regions: [{ id: 'r', start: 0, end: 2 }, { id: 's', start: 2, end: 4 }],
  ri: Int32Array.from([1, 3, 0, 2]), tile: Uint16Array.from([7, 7, 9, 9]),
  w: Float64Array.from([0.1, 0.5, 0.3, 0.9]), s: Uint8Array.from([61, 62, 83, 84]),
  xy: Int32Array.from([17200000, -4300000, 17200100, -4300100, 17200200, -4300200,
    17200000, -4300000, 17200100, -4300100, 17200200, -4300200, 1, 2, 1, 2, 1, 2, 5, 6, 7, 8, 9, 10]) };
const res = { key: 'k', all, fallback: false };
RF.area = { key: () => 'region:r', indexOf: (rs, id, i) => {
  const g = rs.all.regions.find((x) => x.id === id); if (!g) return -1;
  for (let k = g.start; k < g.end; k++) if (rs.all.ri[k] === i) return k;
  return -1;
} };
globalThis.window = { RF };
const feats = [0, 1, 2, 3].map((i) => ({ type: 'Feature', properties: { rk: 0, i, j: i, w: i / 3 }, geometry: null }));
const layers = {};
const M = RF.mapkit = { prefs: { layers: {}, colors: {} }, savePrefs() {}, layerInits: [],
  card: { reach: () => ({ lines: [] }) }, area: { active: () => true, result: () => res, test: () => () => true },
  onData() {}, onTheme() {}, renderTree() {}, renderLegend() {}, updateNote() {},
  rk: () => 0, ridOf: () => 'r', has: () => true,
  addLayer: (def) => { layers[def.id] = def; }, vis: (id, on) => { out.vis[id] = on; },
  clickable: (c) => { out.clicks.push(c); }, reachFeature: (i, rid) => ({ kind: 'reach', seg: i, region: rid }),
  map: { addSource: (id, s) => { out.sources[id] = s; },
    getLayer: (id) => layers[id] || (id === 'ov-line' ? {} : null),
    getSource: (id) => ({ setData: (d) => { out.sources[id].data = d; } }),
    getLayersOrder: () => ['score-line', 'ov-line', 'x'],
    moveLayer: (id, before) => out.moved.push([id, before]), setFilter: (id, f) => { out.filters[id] = f; },
    setPaintProperty: (id, k, v) => { out.paint[id] = v; } } };
(0, eval)(%%PANEL%%);
M.colorOf = (id, k) => `#${k}`;
M.defineLayer({ id: 'pred', label: 'Predicted runs' });
(0, eval)(%%SCORE%%);
M.layerInits.forEach((f) => f());
M.ready = true; const R = { id: 'r', segments: { g: [1, 1, 1, 1], reg: [1, 2, 3, 4] } };
M.view = { regions: [R], version: 1 }; M.Rof = () => R;
M.netData = { features: feats };
const tick = () => new Promise((r) => setTimeout(r, 0));
M.prefs.layers.score = true; M.nodes.get('score').apply(); await tick();
out.net = out.paint['score-line'][2][2][1]; out.area = out.paint['score-area'][2][2][1];
const src = (id) => out.sources[id].data.features;
out.n = src('src-score-area').length; out.nlo = src('src-score-area-lo').length;
out.line0 = src('src-score-area')[0].geometry.coordinates;
out.count = M.nodes.get('score').count();
const hit = (k) => out.clicks[1].feature({ properties: { j: k } }, null, [{ properties: { j: k } }]);
out.tap = hit(2); out.visOn = Object.assign({}, out.vis);
M.prefs.layers.score = false; M.nodes.get('score').apply();
out.off = [src('src-score-area').length, out.vis['score-area']];
console.log(JSON.stringify(out));
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_score_layer_colours_every_reach_of_an_area(tmp_path):
    """pages/map/52-score.js with an area whose runs are found (rf-7e7.1): every reach in the area's list is coloured
    with the list's score, the loaded ones on the network features (the others transparent), the rest from the area
    source (first, middle and last points), which hides the loaded tiles and replaces the zoomed-out layer; a tap on it
    gives the reach in its region; the layer turned off lets go of the area's lines."""
    root = webapp.web_root()
    js = AREA_SCORE_JS.replace("%%PANEL%%", json.dumps(root.joinpath("pages/map/30-panel.js").read_text()))
    score = root.joinpath("pages/map/52-score.js").read_text()
    (tmp_path / "run.mjs").write_text(js.replace("%%SCORE%%", json.dumps(score)))
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert got["net"] == [-1, 61, -1, 62]                   # loaded reaches: in the area by its list, with its scores
    assert got["area"] == [61, 62, 83, 84]                  # the area source: every reach in the list
    assert got["n"] == 4 and got["nlo"] == 2                # zoomed out: w >= 0.422
    assert got["line0"] == [[172, -43], [172.001, -43.001], [172.002, -43.002]]
    assert got["filters"]["score-area"][2] == ["!", ["in", ["get", "t"], ["literal", [7]]]]   # loaded tiles: hidden
    on = got["visOn"]
    assert on["score-line"] and on["score-area"] and on["score-area-lo"] and on["score-line-lo"] is False
    assert got["moved"] == [["score-area-lo", "x"], ["score-area", "x"]]   # over the national overview
    assert got["count"] == 4
    assert got["tap"] == {"kind": "reach", "seg": 0, "region": "s"}
    assert got["off"] == [0, False]


# Three rivers of six 250 m reaches: A big and steep, B smaller, C small and flat-sided (core/runs.js ranking test).
RUNS_RANKING_JS = """
const legacy = { run_params: { threshold: 0.5 }, default_weights: { gradient: 1, maf: 0.5 },
  descriptions: { gradient: 'Gradient' } };
const RF = { state: {}, models: { legacy, descriptions: { maf: 'Flood' } } };
globalThis.window = { RF };
(0, eval)(%%RUNS%%);
const riv = [{ maf: 50, g: 40, mel: 0.2, sig: 10, z: [0, 1], pct: 30 },
  { maf: 10, g: 60, mel: 0.15, sig: 90, z: [1, 0], pct: 20 },
  { maf: 5, g: 25, mel: 0.05, sig: 50, z: [-1, -1], pct: 99 }];
const S = { d: [], u: [], len: [], g: [], s50: [], maf: [], mel: [], hw: [], a: [], zt: [], zb: [], r: [],
  sig: [], reg: [], z: [], lab: [], ho: [], rivers: ['A', 'B', 'C'], listed: [], features: ['gradient', 'maf'], c: [] };
const pct = [];
riv.forEach((v, k) => {
  for (let j = 0; j < 6; j++) {
    const i = 6 * k + j;
    S.d.push(j < 5 ? i + 1 : -1); S.u.push(j ? i - 1 : -1); S.len.push(250); S.g.push(v.g); S.s50.push(v.g);
    S.maf.push(v.maf); S.mel.push(v.mel); S.hw.push(1); S.a.push(10); S.zt.push(100 - 10 * j); S.zb.push(90 - 10 * j);
    S.r.push(k); S.sig.push(v.sig); S.reg.push(1); S.z.push(v.z); S.lab.push(0); S.ho.push(0);
    S.c.push([[0, 0], [1, 1]]); pct.push(v.pct);
  }
});
const R = { id: 'r', segments: S, sections: [] }, model = { pct, role: null };
const P = (x) => Object.assign(RF.runs.defaults(), x);
const find = (x, o = {}) => RF.runs.find(R, Object.assign({ params: P(x), model }, o));
const names = (runs) => runs.map((r) => r.name).join('');
const out = {
  rankOf: [RF.runs.rankOf(P(), true), RF.runs.rankOf(P(), false), RF.runs.rankOf(P({ rankBy: 'sig' }), true),
    RF.runs.rankOf(null, true)],
  ids: RF.runs.rankings.map((r) => r.id), defRank: RF.runs.defaults().rankBy,
  model: names(find()),
  pareto: find({ rankBy: 'pareto' }).map((r) => [r.name, r.layer, Math.round(r.score)]),
  wsum: names(find({ rankBy: 'wsum' })),
  sig: find({ rankBy: 'sig' }).map((r) => [r.name, r.score]),
  compG: names(find({ rankBy: 'comp', featureWeights: { gradient: 1, maf: 0 } })),
  compQ: names(find({ rankBy: 'comp', featureWeights: { gradient: 0, maf: 1 } })),
  override: names(find({ rankBy: 'sig' }, { rankBy: 'model' })),
  layers: find().map((r) => [r.name, r.layer]),
  measure: Math.round(RF.runs.measure(R, [6, 7], { params: P({ rankBy: 'sig' }), model }).score),
  scoresModel: RF.runs.scores(R, { params: P(), model }) === pct,
  scoresWsum: Array.from(RF.runs.scores(R, { params: P({ rankBy: 'wsum' }), model }))
    .filter((v, i) => i % 6 === 0).map(Math.round),
  features: RF.runs.features(),
};
// a partial region (map tiles: has marks the loaded reaches, feature rows packed in zq times zs): the same scores as
// the rows; a reach not loaded ends a run instead of being bridged as a gap (rf-7e7.1)
const part = (has) => ({ id: 'r', sections: [], segments: Object.assign({}, S, { has, z: undefined, nf: 2, zs: 0.5,
  zq: Int8Array.from(S.z.flat().map((v) => v / 0.5)) }) });
const comp = { params: P({ rankBy: 'comp', featureWeights: { gradient: 1, maf: 0.5 } }), model };
out.packed = JSON.stringify(Array.from(RF.runs.reachScores(part(new Uint8Array(18).fill(1)), comp)))
  === JSON.stringify(Array.from(RF.runs.scores(R, comp)));
const holed = new Uint8Array(18).fill(1); holed[2] = 0;
const short = { params: P({ minLen: 0.3 }), model };
out.gap = [RF.runs.find(R, short), RF.runs.find(part(holed), short)]
  .map((rs) => rs.filter((r) => r.name === 'A').map((r) => r.members).sort((a, b) => a[0] - b[0]));
console.log(JSON.stringify(out));
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_runs_follow_the_ranking_in_the_run_params(tmp_path):
    """core/runs.js: params.rankBy ranks and scores runs (model, Pareto layer, weighted score, similarity, feature
    weights) unless rankBy is given; Pareto layers whatever the ranking; per-reach scores; the feature list."""
    js = webapp.web_root().joinpath("core/runs.js").read_text()
    (tmp_path / "run.mjs").write_text(RUNS_RANKING_JS.replace("%%RUNS%%", json.dumps(js)))
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert got["rankOf"] == ["model", "pareto", "sig", "model"] and got["defRank"] is None
    assert got["ids"] == ["model", "pareto", "wsum", "sig", "comp"]
    assert got["model"] == "CAB"                                  # by the model's percentiles
    assert got["pareto"] == [["A", 1, 100], ["B", 2, 100], ["C", 3, 65]]   # A beats B and C on all three
    assert got["wsum"][2] == "C"                                  # A and B have full credit, C does not
    assert got["sig"] == [["B", 90], ["C", 50], ["A", 10]]
    assert got["compG"][0] == "B" and got["compQ"][0] == "A"     # your weights: gradient favours B, flood A
    assert got["override"] == "CAB"                               # opts.rankBy wins over params.rankBy
    assert got["layers"] == [["C", 3], ["A", 1], ["B", 2]]        # layers whatever the ranking
    assert got["measure"] == 90
    assert got["scoresModel"] is True and got["scoresWsum"] == [100, 100, 65]
    assert got["features"] == [{"id": "gradient", "label": "Gradient", "weight": 1},
                               {"id": "maf", "label": "Flood", "weight": 0.5}]
    assert got["packed"] is True
    assert got["gap"] == [[[0, 1, 2, 3, 4, 5]], [[0, 1], [3, 4, 5]]]


def test_site_carries_every_credit_and_the_disclaimer(tmp_path):
    """core/credits.js: the built site holds each data source's credit as its licence asks for it, the licences as
    the providers state them (NIWA flood statistics and REC2 are non-commercial), and the safety disclaimer."""
    res = webapp.build(tmp_path / "web", None, basemaps_key="")
    site = res["site"].read_text()
    for credit in ("© Toitū Te Whenua Land Information New Zealand (LINZ), CC BY 4.0", "Geographx",
                   "LINZ CC BY 4.0", "Sourced from the LINZ Data Service and licensed for reuse under CC BY 4.0",
                   "EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2025)",
                   "REC2 © NIWA 2019", "Flood statistics © NIWA 2016", "CC BY-NC 4.0", "© Stats NZ, CC BY 4.0",
                   "© GNS Science 2023", "Open-Meteo.com", "European Centre for Medium-Range Weather Forecasts",
                   "© OpenStreetMap contributors, Overture Maps Foundation", "Open Database License",
                   "Credits: WWNZ and Graham Charles (NZ Whitewater 4th Edition 2006). CC BY-SA 3.0 NZ",
                   "© Electricity Authority, CC BY 4.0", "no reuse licence is stated", "BSD-3-Clause"):
        assert credit in site, credit
    for text in ("Leads only", "expert whitewater knowledge", "entirely at your own risk",
                 "accept no liability for any injury, death, loss or damage"):
        assert text in site, text


# ---------------------------------------------------------------------------- rock type (<region>_geo.json)
def _geo_frame():
    """Five viewer reaches: hard greywacke bedrock; river gravel with granite 120 m away; river gravel with no rock
    within 500 m; glacial till; a reach the side table lacks."""
    import numpy as np
    import pandas as pd

    nan = np.nan
    return pd.DataFrame({
        "rf_lith": ["S_strong", "U_alluvial", "U_alluvial", "U_glacial", nan],
        "bed_strength": [4, 1, 1, 1, nan], "bed_consolidated": [1, 0, 0, 0, nan], "bed_karst": [0, 0, 0, 0, nan],
        "wall_rf_lith": ["S_strong", "I_plutonic", "X_none", "M_foliated", nan], "wall_strength": [4, 5, 0, 4, nan],
        "wall_dist_m": [0.0, 121.4, 500.0, 40.0, nan],
        "upstream_s4_frac": [0.9, 0.64, 0.5, 0.2, nan], "upstream_karst_rf_frac": [0.0, 0.12, 0.0, 0.0, nan],
        "upstream_cons_frac": [1.0, 0.9, 0.8, 0.5, nan],
        "up_lith_1": ["S_strong", "S_strong", "U_alluvial", "U_glacial", nan],
        "up_lith_1_frac": [0.9, 0.55, 0.5, 0.8, nan],
        "up_lith_2": ["", "I_plutonic", "S_strong", "M_foliated", nan], "up_lith_2_frac": [0.0, 0.09, 0.5, 0.2, nan],
        "up_lith_3": ["", "U_alluvial", "", "", nan], "up_lith_3_frac": [0.0, 0.3, 0.0, 0.0, nan],
        "bed_rock": ["greywacke", "gravel", "gravel", "till", ""],
        "bed_unit_name": ["basement (eastern province) sedimentary rocks", "holocene river deposits",
                          "late pleistocene river deposits", "late pleistocene glacier deposits", ""],
        "wall_rock": ["greywacke", "granite", "", "pelite", ""],
        "length_m": [250.0, 250.0, 250.0, 250.0, 250.0]})


def test_gns_name_writes_the_map_s_capitals():
    from river_finder.webdata import gns_name

    assert gns_name("late pleistocene river deposits") == "Late Pleistocene river deposits"
    assert gns_name("basement (eastern province) sedimentary rocks") == "Basement (Eastern Province) sedimentary rocks"
    assert gns_name("early pleistocene - middle pleistocene undifferentiated estuary, river and swamp deposits") == (
        "Early Pleistocene - Middle Pleistocene undifferentiated estuary, river and swamp deposits")
    assert gns_name("late cretaceous - paleogene sedimentary rocks") == "Late Cretaceous - Paleogene sedimentary rocks"
    assert gns_name("unknown") == "" and gns_name("") == ""


def test_geology_record_packs_one_byte_per_value():
    import base64

    import numpy as np

    from river_finder import geology as G
    from river_finder.webdata import GEO_FIELDS, GEO_NONE, geology_record

    classes = list(G.load_classes().index)
    rec = geology_record(_geo_frame(), classes)
    n = rec["n"]
    blob = base64.b64decode(rec["data"])
    assert n == 5 and len(blob) == n * sum(2 if k == "u16" else 1 for _, k, _ in GEO_FIELDS)
    assert [f["k"] for f in rec["fields"]] == [k for k, _, _ in GEO_FIELDS] and rec["fields"][0]["kind"] == "u16"
    col = {f["k"]: np.frombuffer(blob, "<u2" if f["kind"] == "u16" else "u1", n, f["off"]) for f in rec["fields"]}
    assert [rec["classes"][i][0] if i != GEO_NONE else None for i in col["bed"]] == [
        "S_strong", "U_alluvial", "U_alluvial", "U_glacial", None]
    assert col["bedS"].tolist() == [4, 1, 1, 1, GEO_NONE] and col["bedF"].tolist() == [1, 0, 0, 0, GEO_NONE]
    assert col["wallD"].tolist() == [0, 121, 500, 40, 65535]               # 0 on rock, the cap: none found
    assert col["hardUp"].tolist() == [90, 64, 50, 20, GEO_NONE] and col["karstUp"].tolist()[:2] == [0, 12]
    assert col["up2f"].tolist() == [GEO_NONE, 9, 50, 20, GEO_NONE]       # "" past the classes present: none
    assert [rec["rocks"][i] for i in col["bedRock"][:4]] == ["greywacke", "gravel", "gravel", "till"]
    assert col["bedRock"][4] == GEO_NONE and col["wallRock"][2] == GEO_NONE
    assert rec["units"][col["bedUnit"][0]] == "Basement (Eastern Province) sedimentary rocks"
    assert rec["stats"] == {"reaches": 5, "mapped": 4, "bedrock_km": 0.2, "cover_km": 0.8}
    assert rec["classes"][classes.index("I_plutonic")] == ["I_plutonic", 5, 1, 0] and rec["cap"] == G.WALL_CAP_M


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_rock_block_reads_the_geology_file(tmp_path):
    """pages/map/48-geology.js decodes what webdata.geology_record writes and words the details' Rock block: the bed,
    the nearest bedrock where the bed is loose, the catchment, length-weighted over the reaches shown."""
    from river_finder import geology as G
    from river_finder.webdata import geology_record

    rec = geology_record(_geo_frame(), list(G.load_classes().index))
    js = webapp.web_root().joinpath("pages/map/48-geology.js").read_text()
    (tmp_path / "geo.json").write_text(json.dumps(rec))
    (tmp_path / "run.mjs").write_text(
        "import fs from 'node:fs';\n"
        "const RF = { util: { b64bytes: (t) => Uint8Array.from(atob(t), (c) => c.charCodeAt(0)) } };\n"
        "globalThis.window = { RF }; RF.mapkit = {};\n"
        f"(0, eval)({json.dumps(js)});\n"
        "const G = RF.mapkit.geology;\n"
        "const g = G.decode(JSON.parse(fs.readFileSync(new URL('geo.json', import.meta.url))));\n"
        "const S = { len: [250, 250, 250, 250, 250] }, out = {};\n"
        "out.labels = [0, 1, 2, 3, 4].map((i) => [G.bedLabel(g, i), G.wallLabel(g, i)]);\n"
        "out.gorge = G.rows(g, S, [0], 0, { whole: 'section' });\n"
        "out.gravel = G.rows(g, S, [1], 1);\n"
        "out.open = G.rows(g, S, [2], 2);\n"
        "out.mixed = G.rows(g, S, [0, 1, 2, 3], 1, { reach: 1 });\n"
        "out.none = G.rows(g, S, [4], 4);\n"
        "out.mismatch = G.rows(g, { len: [1, 2] }, [0], 0);\n"
        "out.sum = G.of(g, S, [0, 1, 2, 3, 4], 1);\n"
        "console.log(JSON.stringify(out));\n")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert got["labels"] == [["hard greywacke", "hard greywacke"], ["loose river gravel", "very hard granite"],
                             ["loose river gravel", None], ["loose glacial till", "hard schist"],
                             ["not mapped (water, ice)", None]]
    rows = {k: {x["k"]: x for x in v} for k, v in got.items() if isinstance(v, list) and k != "labels"}
    gorge = rows["gorge"]
    assert gorge["River bed"]["v"] == "hard greywacke (bedrock)"
    assert "the whole section" in gorge["River bed"]["note"]
    assert "Basement (Eastern Province)" in gorge["River bed"]["note"]
    assert gorge["Valley walls"]["v"] == "The river runs on bedrock" and gorge["Upstream"]["v"] == "90% hard rock"
    assert "greywacke and hard sandstone 90%" in gorge["Upstream"]["note"]
    gravel = rows["gravel"]
    assert gravel["River bed"]["v"] == "loose river gravel" and "Holocene river deposits" in gravel["River bed"]["note"]
    assert gravel["Valley walls"]["v"] == "very hard granite, 120 m away"
    assert gravel["Upstream"]["v"] == "64% hard rock"
    assert gravel["Upstream"]["note"] == (
        "Catchment above the bottom of the stretch: greywacke and hard sandstone 55%; granite and similar rock 9%; "
        "river gravel and sand 30%. 12% is limestone or marble (karst: water can sink underground).")
    assert rows["open"]["Valley walls"]["v"] == "No bedrock within 500 m"
    mixed = rows["mixed"]
    assert mixed["River bed"]["v"] == "25% bedrock, 75% loose"
    assert mixed["River bed"]["note"] == ("Bedrock: mostly hard greywacke. Loose: mostly loose river gravel. Hard "
                                          "bedrock (50 MPa or more) along 25% of the stretch.")
    assert mixed["Valley walls"]["note"].startswith("Where the bed is loose: nearest bedrock")
    assert mixed["Valley walls"]["note"].endswith(
        "mostly this rock (50%; also hard schist 50%); within 500 m along 67% of the loose length.")
    assert gravel["Valley walls"]["note"] == "Nearest bedrock to the channel (median distance)."
    assert mixed["The reach you selected"]["v"] == "Loose river gravel"
    assert mixed["The reach you selected"]["note"] == "Nearest bedrock: very hard granite, 120 m away."
    assert rows["none"]["River bed"]["v"] == "Not on the map" and "Upstream" not in rows["none"]
    assert got["mismatch"] is None   # a file from another build (other reach count) is not used
    s = got["sum"]
    assert abs(s["rock"] - 0.2) < 1e-9 and abs(s["cover"] - 0.6) < 1e-9 and abs(s["none"] - 0.2) < 1e-9
    assert abs(s["hardBed"] - 0.2) < 1e-9


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_rock_block_calls_a_bed_hard_only_from_strength_4(tmp_path):
    """The Rock block says "hard" only where the bed unit's strength band is the file's `strong` (4) or more, as the
    model's hard_up_s4: band 3 is "medium-strength", and a bed of hard and softer rock gives the hard share."""
    from river_finder import geology as G
    from river_finder.webdata import geology_record

    f = _geo_frame()
    f.loc[1, ["rf_lith", "bed_strength", "bed_consolidated", "bed_rock", "wall_rf_lith", "wall_strength",
              "wall_dist_m"]] = ["C_carbonate", 3, 1, "limestone", "C_carbonate", 3, 0.0]
    f.loc[3, ["rf_lith", "bed_strength", "bed_consolidated", "bed_rock"]] = ["S_weak", 2, 1, "mudstone"]
    rec = geology_record(f, list(G.load_classes().index))
    js = webapp.web_root().joinpath("pages/map/48-geology.js").read_text()
    (tmp_path / "geo.json").write_text(json.dumps(rec))
    (tmp_path / "run.mjs").write_text(
        "import fs from 'node:fs';\n"
        "const RF = { util: { b64bytes: (t) => Uint8Array.from(atob(t), (c) => c.charCodeAt(0)) } };\n"
        "globalThis.window = { RF }; RF.mapkit = {};\n"
        f"(0, eval)({json.dumps(js)});\n"
        "const G = RF.mapkit.geology;\n"
        "const g = G.decode(JSON.parse(fs.readFileSync(new URL('geo.json', import.meta.url))));\n"
        "const S = { len: [250, 250, 250, 250, 250] };\n"
        "console.log(JSON.stringify({labels: [0, 1, 3].map((i) => G.bedLabel(g, i)),\n"
        "  words: [0, 1, 2, 3, 4, 5].map((s) => G.strengthWord(g, s)), hard: [3, 4, 5].map((s) => G.isHard(g, s)),\n"
        "  rock: G.rows(g, S, [0, 1], 1, { whole: 'section' }), soft: G.rows(g, S, [1, 3], 3)}));\n")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert got["labels"] == ["hard greywacke", "medium-strength limestone", "soft mudstone"]
    assert got["words"] == ["", "very soft", "soft", "medium-strength", "hard", "very hard"]
    assert got["hard"] == [False, True, True] and not any("hard" in w for w in got["words"][:4])
    bed = {x["k"]: x for x in got["rock"]}["River bed"]
    assert bed["v"] == "hard greywacke (bedrock)"   # the longest label; half of the bed is not hard
    assert bed["note"].endswith("Hard bedrock (50 MPa or more) along 50% of the section.")
    soft = {x["k"]: x for x in got["soft"]}["River bed"]
    assert "hard" not in soft["v"] and "Hard bedrock" not in soft["note"]


def test_write_geology_writes_the_national_regions(tmp_path, monkeypatch):
    import numpy as np
    import pandas as pd

    from river_finder import geology as G
    from river_finder import models, national, webdata

    f = _geo_frame().iloc[:4]
    side = f.drop(columns=["bed_rock", "bed_unit_name", "wall_rock", "length_m"]).assign(
        gid=[11, 12, 13, 14], bed_unit=[0, 1, 2, 3], wall_unit=[0, 4, -1, 5])
    side.to_parquet(tmp_path / G.SIDE_TABLE)
    units = pd.DataFrame({"mainrock": ["greywacke", "gravel", "gravel", "till", "granite", "pelite"],
                          "simplename": ["basement (eastern province) sedimentary rocks", "holocene river deposits",
                                         "late pleistocene river deposits", "late pleistocene glacier deposits",
                                         "basement (median batholith) igneous rocks",
                                         "basement (eastern province) metamorphic rocks"]})
    t = pd.DataFrame({"gid": [10, 11, 12, 13, 14, 15], "region": ["West Coast"] * 3 + ["Otago"] * 3,
                      "vi": [-1, 0, 1, 1, 0, 2], "length_m": [100.0, 250, 250, 250, 250, 250]})
    monkeypatch.setattr(national, "nz_dir", lambda: tmp_path)
    monkeypatch.setattr(models, "national_table", lambda: t)
    monkeypatch.setattr(G, "nz_units", lambda path=None, lookup=None, geometry=True: units)
    data = tmp_path / "viewer"
    data.mkdir()
    (data / "regions_index.json").write_text(json.dumps([
        {"id": "west-coast", "segments": 2}, {"id": "otago", "segments": 3}, {"id": "kaimai", "segments": 9}]))
    counts = webdata.write_geology(data, log=lambda m: None)
    assert set(counts) == {"west-coast", "otago"} and not (data / "kaimai_geo.json").exists()
    wc = json.loads((data / "west-coast_geo.json").read_text())
    ot = json.loads((data / "otago_geo.json").read_text())
    assert wc["n"] == 2 and ot["n"] == 3 and ot["stats"]["mapped"] == 2   # gid 15 is not in the side table
    import base64

    b = base64.b64decode(ot["data"])
    bed = np.frombuffer(b, "u1", 3, next(x["off"] for x in ot["fields"] if x["k"] == "bed"))
    assert [ot["classes"][i][0] if i < 255 else None for i in bed] == ["U_glacial", "U_alluvial", None]  # viewer order
    assert "granite" not in ot["rocks"] and "pelite" in ot["rocks"] and "Holocene river deposits" in wc["units"]


def _access_frame():
    import geopandas as gpd
    from shapely.geometry import LineString

    rows = [("road", "primary", "SH 1"), ("restricted", "service", ""), ("restricted", "unclassified", "Farm Road"),
            ("road", "unclassified", "Farm Road"), ("track", "track", ""), ("foot", "path", "Ridge Track"),
            ("road", "service", ""), ("foot", "footway", "")]
    lines = [LineString([(1_800_000 + 100 * i, 5_800_000), (1_800_050 + 100 * i, 5_800_000)]) for i in range(len(rows))]
    return gpd.GeoDataFrame({"cls": [r[0] for r in rows], "osm_class": [r[1] for r in rows],
                             "name": [r[2] for r in rows], "osm": [f"w{i}" for i in range(len(rows))]},
                            geometry=lines, crs=2193)


def test_access_lines_keep_restricted_roads_as_their_own_class():
    """webdata.access_lines: restricted roads (private, permit-only ...) get class index 3, after the three
    older classes; unnamed restricted service roads are dropped like public ones; a restricted and a public
    road with the same name are not merged."""
    from river_finder.webdata import access_lines

    out = access_lines(_access_frame())
    assert out["classes"] == ["road", "track", "foot", "restricted"]
    got = sorted((out["classes"][k], out["names"][n] if n >= 0 else "", m) for k, n, m, o, flat in out["lines"])
    assert got == [("foot", "Ridge Track", 0), ("restricted", "Farm Road", 0), ("road", "Farm Road", 0),
                   ("road", "SH 1", 1), ("track", "", 0)]


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_access_layer_draws_restricted_roads_with_a_note(tmp_path):
    """pages/map/80-access.js reads webdata.access_lines output: class 3 goes to its own layer ("Private or
    permit-only road", long dashes) with its own count, label filter and details note; unknown classes are skipped."""
    from river_finder.webdata import access_lines

    data = access_lines(_access_frame())
    data["lines"].append([7, -1, 0, -1, [175.0, -39.0, 175.1, -39.0]])   # a class this page does not know
    js = webapp.web_root().joinpath("pages/map/80-access.js").read_text()
    (tmp_path / "run.mjs").write_text(
        "const out = { layers: {}, data: null, filters: {}, vis: {} };\n"
        f"const DATA = {json.dumps(data)};\n"
        "globalThis.fetch = async () => ({ ok: true, json: async () => DATA });\n"
        "const det = {}, nodes = {};\n"
        "const el = (tag, a, ...kids) => ({ tag, ...(a || {}), kids });\n"
        "const util = { el, fmt: { coord: () => '' }, icon: () => '', copyable: (t) => t, toNZTM: () => [0, 0] };\n"
        "const RF = { util,\n"
        "  credits: { map: { osm: '' } }, detail: { register: (k, f) => { det[k] = f; } },\n"
        "  data: { entry: () => ({ title: 'Region' }) }, go() {} };\n"
        "globalThis.window = { RF };\n"
        "const M = RF.mapkit = { layerInits: [], geometry: {}, card: {}, FONT_LABEL: [],\n"
        "  defineGroup() {}, defineLayer: (d) => { nodes[d.id] = d; }, isVisible: () => true, colorOf: () => '#000',\n"
        "  vis: (id, on) => { out.vis[id] = on; }, renderTree() {}, onTheme() {}, isDark: () => false,\n"
        "  clickable() {},\n"
        "  onData() {}, addLayer: (d) => { out.layers[d.id] = d; },\n"
        "  map: { addSource() {}, getLayer: (id) => out.layers[id], setPaintProperty() {},\n"
        "    setFilter: (id, f) => { out.filters[id] = f; },\n"
        "    getSource: () => ({ setData: (d) => { out.data = d; } }) } };\n"
        f"(0, eval)({json.dumps(js)});\n"
        "M.layerInits.forEach((f) => f());\n"
        "M.ready = true; M.R = { id: 'r' };\n"
        "nodes['acc-road'].apply(); await new Promise((r) => setTimeout(r, 0));\n"
        "out.kinds = out.data.features.map((f) => f.properties.k).sort();\n"
        "const counted = Object.entries(nodes).filter(([, n]) => n.count);\n"
        "out.counts = Object.fromEntries(counted.map(([id, n]) => [id, n.count()]));\n"
        "out.legend = Object.fromEntries(Object.entries(nodes).map(([id, n]) => [id, n.legend || null]));\n"
        "out.restrictedFilter = out.layers['acc-restricted-line'].filter;\n"
        "out.dash = out.layers['acc-restricted-line'].paint['line-dasharray'];\n"
        "const f = { kind: 'restricted', region: 'r', name: 'Farm Road', named: true, osm: 'w2',\n"
        "  lat: -39, lon: 175 };\n"
        "const d = det.restricted(f, { actions: { append() {} }, close() {} });\n"
        "out.eyebrow = d.eyebrow; out.note = d.body[0].text; out.card = M.card.restricted(f).eyebrow;\n"
        "console.log(JSON.stringify(out));\n")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert got["kinds"] == [0, 0, 1, 2, 3]
    assert got["counts"] == {"acc-road": 2, "acc-restricted": 1, "acc-track": 1, "acc-foot": 1}
    assert got["legend"]["acc-restricted"] == "Private or permit-only road (long dashes)"
    assert got["legend"]["acc-track"] == "4WD track or closed road (dashed)"
    assert got["restrictedFilter"] == ["==", ["get", "k"], 3] and got["dash"] == [6, 1.5]
    assert got["filters"]["acc-label"][2] == ["in", ["get", "k"], ["literal", [0, 3, 1, 2]]]
    assert got["eyebrow"] == got["card"] == "Private or permit-only road"
    assert "Ask permission" in got["note"]


def _png_filtered(q, depth=8):
    """A palette PNG of ``q`` with the five row filters in turn (0 none, 1 sub, 2 up, 3 average, 4 Paeth) and the
    pixels packed at ``depth`` bits: the cases a PNG writer may choose, for the decoder in 58-rainmap.js."""
    import struct
    import zlib

    import numpy as np

    h, w = q.shape
    per = 8 // depth
    stride = -(-w * depth // 8)
    packed = np.zeros((h, stride), np.uint8)
    for c in range(w):
        packed[:, c // per] |= (q[:, c].astype(np.uint8) << ((per - 1 - c % per) * depth)).astype(np.uint8)
    out, prev = bytearray(), np.zeros(stride, np.int64)
    for r in range(h):
        x, f = packed[r].astype(np.int64), r % 5
        a = np.concatenate([[0], x[:-1]])
        c = np.concatenate([[0], prev[:-1]])
        if f == 1:
            y = x - a
        elif f == 2:
            y = x - prev
        elif f == 3:
            y = x - (a + prev) // 2
        elif f == 4:
            p = a + prev - c
            pa, pb, pc = abs(p - a), abs(p - prev), abs(p - c)
            y = x - np.where((pa <= pb) & (pa <= pc), a, np.where(pb <= pc, prev, c))
        else:
            y = x
        out += bytes([f]) + bytes((y % 256).astype(np.uint8))
        prev = x

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    pal = bytes(range(48))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, depth, 3, 0, 0, 0))
            + chunk(b"PLTE", pal) + chunk(b"IDAT", zlib.compress(bytes(out))) + chunk(b"IEND", b""))


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_rain_map_reads_the_overlay_files(tmp_path):
    """pages/map/58-rainmap.js reads what rainfall/overlay.py writes: the palette PNG (and any filter or bit depth a
    writer may use), each canvas row placed by its latitude in Web Mercator, the classes painted with the theme's
    ramp (class 0 clear, a trace faint), index.json's overlay block with the 12 h staleness rule of the river layer,
    and its place in the layer tree (a child of Rain, after the river layer, on by default)."""
    import math

    import numpy as np

    from river_finder.rainfall import overlay as ov

    rng = np.random.default_rng(5)
    q8 = rng.integers(0, 9, (141, 133)).astype(np.uint8)
    q8[:40, :50] = 0
    (tmp_path / "a.png").write_bytes(ov.png_palette(q8))
    q4 = rng.integers(0, 16, (7, 13)).astype(np.uint8)
    (tmp_path / "b.png").write_bytes(_png_filtered(q4, 4))
    (tmp_path / "c.png").write_bytes(_png_filtered(q8[:9, :11], 8))
    q2 = rng.integers(0, 4, (5, 9)).astype(np.uint8)
    (tmp_path / "d.png").write_bytes(_png_filtered(q2, 2))
    rain = webapp.web_root().joinpath("core/rain.js").read_text()
    js = webapp.web_root().joinpath("pages/map/58-rainmap.js").read_text()
    (tmp_path / "run.mjs").write_text(
        "import fs from 'node:fs';\n"
        "globalThis.window = { RF: { config: { target: 'site', rainBase: 'x/' }, state: {}, emit() {},\n"
        "  util: { el: () => ({}) } } };\n"
        "globalThis.document = { visibilityState: 'visible', addEventListener() {} };\n"
        f"(0, eval)({json.dumps(rain)});\n"
        "const nodes = {};\n"
        "const M = window.RF.mapkit = { prefs: { rain: { mode: 'past', x: 24 } },\n"
        "  defineLayer: (d) => { nodes[d.id] = d; }, isVisible: () => false, savePrefs() {}, onTheme() {},\n"
        "  hexRgb: (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)),\n"
        "  rain: { ramp: () => [1, 2, 3, 4, 5, 6, 7, 8].map((k) => `#00000${k}`) } };\n"
        f"(0, eval)({json.dumps(js)});\n"
        "const R = M.rainMap, out = { png: {} };\n"
        "for (const f of ['a.png', 'b.png', 'c.png', 'd.png']) {\n"
        "  const img = await R.decodePng(fs.readFileSync(new URL(f, import.meta.url)));\n"
        "  out.png[f] = { w: img.width, h: img.height, index: Array.from(img.index) };\n"
        "}\n"
        "try { await R.decodePng(new Uint8Array(40)); } catch (e) { out.bad = e.code; }\n"
        "out.rows = Array.from(R.mercRows(-33.75, -47.85, 141, 141 * 8));\n"
        "const px = new Uint8ClampedArray(3 * 2 * 4).fill(9);\n"
        "const ramp = [[10, 11, 12], [20, 21, 22], ...Array(5).fill([0, 0, 0]), [80, 81, 82]];\n"
        "out.paint = Array.from(R.paintRgba(Uint8Array.from([0, 1, 8, 2, 9, 3]), 3, [1, 0], ramp, px));\n"
        "const T = Date.now(), ago = (h) => new Date(T - h * 3600e3).toISOString();\n"
        "const ov = { format: R.FORMAT, bounds: [165.75, -47.85, 179.05, -33.75], width: 133, height: 141,\n"
        "  breaks_mm: [0.2, 0.5], images: { obs: { '24': { file: 'rainmap_obs_24h.png' } },\n"
        "    fc: { '6': { file: 'rainmap_fc_6h.png', start: '2026-11-30 08:00Z', runs: ['2026-11-30 00:00Z'] } } } };\n"
        "const ix = (gen, o = ov) => ({ schema: 1, generated: gen, overlay: o });\n"
        "const pick = (s) => ({ status: s.status, code: s.code || null, message: s.message || null });\n"
        "out.state = {\n"
        "  ok: pick(R.fromIndex(ix(ago(11.9)), T)),\n"
        "  stale: pick(R.fromIndex(ix(ago(13)), T)),\n"
        "  staleOld: pick(R.fromIndex(ix(ago(13), undefined), T)),\n"
        "  missing: pick(R.fromIndex(ix(ago(0.1), null), T)),\n"
        "  format: pick(R.fromIndex(ix(ago(0.1), { ...ov, format: 'v9' }), T)),\n"
        "  none: pick(R.fromIndex(null, T)) };\n"
        "out.entry = [R.entry(ov, 'past', 24)?.file, R.entry(ov, 'next', 6)?.file, R.entry(ov, 'next', 24)];\n"
        "out.label = R.label(ov.images.fc['6'], 'next', 6);\n"
        "out.between = [R.between(new Date('2026-11-29T08:00Z'), new Date('2026-11-30T08:00Z')),\n"
        "  R.between(new Date('2026-11-30T05:00Z'), new Date('2026-11-30T08:00Z'))];\n"
        "const n = nodes['rain-map'];\n"
        "out.node = { parent: n.parent, after: n.after, on: n.defaultOn, mini: n.mini, label: n.label };\n"
        "console.log(JSON.stringify(out));\n")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    for f, q in (("a.png", q8), ("b.png", q4), ("c.png", q8[:9, :11]), ("d.png", q2)):
        g = got["png"][f]
        assert (g["h"], g["w"]) == q.shape and g["index"] == q.ravel().tolist(), f
    assert got["bad"] == "format"
    # each canvas row shows the 0.1 degree row under its centre, rows evenly spaced in Web Mercator
    y = lambda lat: math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))   # noqa: E731
    yn, ys, H = y(-33.75), y(-47.85), 141 * 8
    want = [min(140, int((-33.75 - math.degrees(2 * math.atan(math.exp(yn + (ys - yn) * (r + 0.5) / H)) - math.pi / 2))
                         // 0.1)) for r in range(H)]
    assert got["rows"] == want and got["rows"][0] == 0 and got["rows"][-1] == 140
    counts = np.bincount(got["rows"])
    assert counts[0] < counts[-1] and abs(counts.sum() - H) == 0      # southern rows are taller on the map
    linear = [int(r / H * 141) for r in range(H)]
    assert max(abs(a - b) for a, b in zip(got["rows"], linear, strict=True)) >= 3  # a plain stretch: cells off
    assert got["paint"] == [20, 21, 22, 255, 0, 0, 0, 0, 0, 0, 0, 255,      # canvas row 0 = image row 1: classes 2,
                            0, 0, 0, 0, 10, 11, 12, 153, 80, 81, 82, 255]     # 9 (none: clear), 3; row 1: 0, 1 faint, 8
    s = got["state"]
    assert s["ok"] == {"status": "ok", "code": None, "message": None}
    assert s["stale"] == {"status": "error", "code": "stale",
                          "message": "Rain map unavailable: the last update was 13 h ago."}
    assert s["staleOld"]["code"] == "stale"                                  # stale first, whatever the format
    assert s["missing"]["code"] == "missing" and "not in the published rain files" in s["missing"]["message"]
    assert s["format"]["code"] == "format" and s["none"]["code"] == "network"
    assert got["entry"] == ["rainmap_obs_24h.png", "rainmap_fc_6h.png", None]
    assert got["label"].startswith("Next 6 h from ") and got["label"].endswith("NZDT")
    assert got["between"] == ["Sun 21:00 to Mon 21:00 NZDT", "Mon 18:00 to 21:00 NZDT"]
    assert got["node"] == {"parent": "rain", "after": "rain-net", "on": True, "mini": True, "label": "Rain map"}


# ------------------------------------------------------------------------------------- areas in links (rf-7e7 B)
LINK_JS = """
const DATA = %%DATA%%;
let replaced = [], pushed = [];
globalThis.document = { getElementById: () => ({ textContent: JSON.stringify(DATA) }) };
globalThis.location = { hash: %%HASH%% };
globalThis.history = { state: null, replaceState: (s, t, h) => { replaced.push(h); location.hash = h; },
  pushState: (s, t, h) => { pushed.push(h); location.hash = h; } };
globalThis.window = { addEventListener() {} };
for (const f of %%FILES%%) (0, eval)(f);
const RF = window.RF, A = RF.area, out = {};
out.start = { page: RF.link.start.page, path: RF.link.start.path, area: A.encode(RF.state.area),
  at: RF.link.start.q.get('at') };
out.enabled = A.enabled;
const kinds = [
  { kind: 'box', box: [172.123456789, -43.5, 171.9, -43.1] },
  { kind: 'view', box: [170, -44, 171, -43] },
  { kind: 'poly', ring: [[172.1, -43.2], [172.3, -43.2], [172.2, -43.0], [172.1, -43.2]] },
  { kind: 'region', region: 'alpha' },
  { kind: 'catch', region: 'beta', outlets: [12, 3, 3], name: 'Side Creek' },
];
out.codes = kinds.map((k) => A.encode(k));
out.back = out.codes.map((c) => A.encode(A.decode(c)));
out.labels = kinds.map((k) => A.label(A.decode(A.encode(k)) && k));
out.bad = ['', 'box:1,2,3', 'box:a,b,c,d', 'poly:1,2,3,4', 'region:nowhere', 'catch:alpha:x', 'circle:1,2,3',
  'box:0,0,0,0', 'poly:' + Array.from({ length: 402 }, (_, i) => i % 2 ? -40 - i / 1000 : 170 + i / 1000).join(',')]
  .map((c) => A.decode(c));
const B0 = A.decode(out.codes[0]), P2 = A.decode(out.codes[2]);
out.contains = [A.contains(B0, 172, -43.3), A.contains(B0, 172.2, -43.3), A.contains(P2, 172.2, -43.1),
  A.contains(P2, 172.29, -43.01)];
const ring = kinds[2].ring;
out.boxMeets = [[172.15, -43.15, 172.16, -43.14], [171, -42, 171.5, -41.5], [172.0, -43.3, 172.4, -42.9]]
  .map((b) => A.geo.boxMeetsRing(b, ring));
out.regionIds = [A.regionIds(A.decode('box:172.5,-43.5,172.6,-43.4')), A.regionIds(A.decode('region:beta'))];
// links: parse and write
const P = (h) => { const L = RF.link.parse(h); return [L.page, L.path, [...L.q.entries()]]; };
out.parse = [P('#map/canterbury'), P('#map?area=box:1,2,3,4&at=172.1,-43.2,9.5'), P('#top?r=all'), P('#info'), P('')];
RF.link.params.map = () => ({ area: RF.area.param(), at: '172.1,-43.2,9.5', empty: '', none: null });
RF.state.area = null; out.noArea = RF.link.hash('map');
RF.setArea(kinds[3]); out.withArea = RF.link.hash('map'); out.event = 0;
RF.on('area', () => { out.event++; });
RF.setArea({ kind: 'region', region: 'alpha' }); RF.setArea({ kind: 'region', region: 'nowhere' });
// a new area is a new history entry (Back returns to the one before, whose URL is brought up to date first)
RF.state.page = 'map'; RF.setArea(kinds[0]); out.replaced = replaced.slice(-1)[0]; out.pushed = pushed.slice();
// the map moving replaces the entry; the same area again adds none
RF.link.params.map = () => ({ area: RF.area.param(), at: '172.3,-43.2,10' }); RF.link.update(); RF.setArea(kinds[0]);
out.moved = [replaced.slice(-1)[0], pushed.length];
// Back / Forward (popstate) to an entry: its area comes back, and no entry is written
const n0 = [replaced.length, pushed.length];
const pop = (h) => RF.emit('link', { link: RF.link.parse(h), page: 'map', source: 'popstate' });
pop(out.replaced); out.popBack = A.encode(RF.state.area);
pop(pushed[0]); out.popForward = A.encode(RF.state.area);
out.written = [replaced.length - n0[0], pushed.length - n0[1]];
RF.link.params.map = () => ({ area: RF.area.param(), at: '172.1,-43.2,9.5', empty: '', none: null });
out.escaped = (RF.link.params.x = () => ({ q: 'a&b=c#d e+f' }), RF.link.hash('x'));
out.roundTrip = A.encode(A.decode(RF.link.parse(out.pushed[0]).q.get('area')));
// a pasted link with another area (or none) on the map replaces the current one; elsewhere it leaves it
const paste = (h, page) => RF.emit('link', { link: RF.link.parse(h), page, source: 'hashchange' });
paste('#map?area=region:beta', 'map'); out.pasted = A.encode(RF.state.area);
paste('#info', 'info'); out.info = A.encode(RF.state.area);
paste('#top', 'top'); out.cleared = RF.state.area;
console.log(JSON.stringify(out));
"""


def _link_run(tmp_path, hash_, target="site"):
    root = webapp.web_root()
    files = [root.joinpath(f).read_text() for f in ("core/rf.js", "core/data.js", "core/runs.js", "core/area.js")]
    regions = [{"id": "alpha", "title": "Alpha", "group": "Regions", "bounds": [[-44.0, 171.0], [-43.0, 172.6]]},
               {"id": "beta", "title": "Beta", "group": "Regions", "bounds": [[-43.6, 172.4], [-42.5, 173.0]]}]
    data = {"app": {"target": target}, "regions": regions, "tiles": {"base": "tiles/"} if target == "site" else None}
    js = LINK_JS.replace("%%DATA%%", json.dumps(data)).replace("%%HASH%%", json.dumps(hash_))
    (tmp_path / "run.mjs").write_text(js.replace("%%FILES%%", json.dumps(files)))
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_area_links_encode_decode_and_round_trip(tmp_path):
    """core/area.js and the links of core/rf.js: every kind of area encodes compactly (5 decimals, a closed ring opened,
    outlets sorted and unique) and decodes back; bad links decode to no area; the page's start link gives the area;
    pages write their params into #<page>?k=v; a pasted link on the map or Top rivers replaces the area."""
    got = _link_run(tmp_path, "#map?area=poly:172.1,-43.2,172.3,-43.2,172.2,-43&at=172.2,-43.1,10.25")
    assert got["enabled"] is True
    poly = "poly:172.1,-43.2,172.3,-43.2,172.2,-43"
    assert got["start"] == {"page": "map", "path": "", "area": poly, "at": "172.2,-43.1,10.25"}
    assert got["codes"] == ["box:171.9,-43.5,172.12346,-43.1", "view:170,-44,171,-43", poly, "region:alpha",
                            "catch:beta:3_12"]
    assert got["back"] == got["codes"]
    lab = got["labels"]
    assert lab[0].startswith("Box ") and lab[1].startswith("Map view ") and "km²" in lab[2]
    assert got["labels"][3:] == ["Alpha", "Catchment of Side Creek"]
    assert got["bad"] == [None] * 9
    assert got["contains"] == [True, False, True, False]
    assert got["boxMeets"] == [True, False, True]
    assert got["regionIds"] == [["alpha", "beta"], ["beta"]]
    assert got["parse"] == [["map", "canterbury", []],
                            ["map", "", [["area", "box:1,2,3,4"], ["at", "172.1,-43.2,9.5"]]],
                            ["top", "", [["r", "all"]]], ["info", "", []], ["", "", []]]
    assert got["noArea"] == "#map?at=172.1,-43.2,9.5"
    assert got["withArea"] == "#map?area=region:alpha&at=172.1,-43.2,9.5"
    assert got["event"] == 5   # new box, Back, Forward, pasted region, none (not the same area or an unknown region)
    assert got["replaced"] == "#map?area=region:alpha&at=172.1,-43.2,9.5"
    assert got["pushed"] == ["#map?area=box:171.9,-43.5,172.12346,-43.1&at=172.1,-43.2,9.5"]
    assert got["moved"] == ["#map?area=box:171.9,-43.5,172.12346,-43.1&at=172.3,-43.2,10", 1]
    assert got["popBack"] == "region:alpha" and got["popForward"] == "box:171.9,-43.5,172.12346,-43.1"
    assert got["written"] == [0, 0]
    assert got["escaped"] == "#x?q=a%26b%3Dc%23d%20e%2Bf"
    assert got["roundTrip"] == "box:171.9,-43.5,172.12346,-43.1"
    assert got["pasted"] == "region:beta" and got["info"] == "region:beta" and got["cleared"] is None


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_old_links_and_the_artifact_have_no_area(tmp_path):
    """#map/<region> (older links) still parse; the artifact (no tiles) ignores an area in its link."""
    got = _link_run(tmp_path, "#map/alpha")
    assert got["start"] == {"page": "map", "path": "alpha", "area": "", "at": None}
    art = _link_run(tmp_path, "#map?area=region:alpha", target="artifact")
    assert art["enabled"] is False and art["start"]["area"] == ""
