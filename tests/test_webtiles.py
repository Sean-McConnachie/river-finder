"""Viewport tiles for the web map (river_finder.webtiles, bead rf-7e7): tile grid and owners, the cut (every reach in
one tile, raw values kept, lines from one region per tile), the index, overview and network files, the port of the
map's LINZ line directions, and the page's decoder writing tiles into partial regions (node)."""

import base64
import gzip
import json
import math
import re
import shutil
import subprocess

import numpy as np
import pytest
from PIL import Image

from river_finder import webapp, webtiles
from river_finder.viewer_nz import PACK, pack_segments

E = 6378137.0


def _merc(lon, lat):
    return E * math.radians(lon), E * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def _region(d, rid, lon0, lat0, rivers=3, per=6, seed=0, models=("v6",)):
    """A synthetic national region: `rivers` parallel rivers of `per` reaches (~250 m) flowing east, with an area grid,
    x / model / LINZ / road / section / waterfall / no-go files. Returns its regions_index entry."""
    rng = np.random.default_rng(seed)
    n = rivers * per
    S = {k: [0] * n for k in PACK}
    S |= {"features": ["gradient", "maf"], "z": [[0.5, -1.0]] * n, "c": [],
          "rivers": [f"{rid} river {k}" for k in range(rivers)], "listed": [], "sections": []}
    for k in range(rivers):
        for j in range(per):
            i = k * per + j
            lon, lat = lon0 + 0.003 * j, lat0 + 0.01 * k
            S["c"].append([[lon, lat], [lon + 0.0015, lat + 0.0002], [lon + 0.003, lat]])
            S["d"][i] = i + 1 if j < per - 1 else -1
            S["u"][i] = i - 1 if j else -1
            S["r"][i] = k
            S["a"][i] = 5.0 * (j + 1) * (k + 1)
            S["maf"][i] = 3.0 * (j + 1)
            S["g"][i] = 40.0 - 3 * j
            S["zt"][i] = 300.0 - 20 * j
            S["zb"][i] = 280.0 - 20 * j
            S["len"][i] = 250
            S["mel"][i] = 0.1
            S["reg"][i] = float(rng.integers(0, 100))
    blob, head = pack_segments(S)
    (d / f"{rid}_seg.txt").write_text(base64.b64encode(blob).decode())
    lons = [p[0] for c in S["c"] for p in c]
    lats = [p[1] for c in S["c"] for p in c]
    b = [[min(lats) - 0.02, min(lons) - 0.02], [max(lats) + 0.02, max(lons) + 0.02]]
    m0, m1 = _merc(b[0][1], b[0][0]), _merc(b[1][1], b[1][0])
    W, H = 80, 60
    area = np.zeros((H, W), np.uint8)
    for i, c in enumerate(S["c"]):   # the reach's own area code along it
        for lon, lat in c:
            x, y = _merc(lon, lat)
            q, r = int((x - m0[0]) / (m1[0] - m0[0]) * W), int((m1[1] - y) / (m1[1] - m0[1]) * H)
            if 0 <= q < W and 0 <= r < H:
                area[r, q] = max(area[r, q], 20 + 10 * (i % per))
    Image.fromarray(area, "L").save(d / f"{rid}_area.png")
    Image.fromarray(np.full((H, W), 120, np.uint8), "L").save(d / f"{rid}_hs.jpg")
    meta = {"id": rid, "title": rid.title(), "bounds": b, "merc": [m0[0], m0[1], m1[0], m1[1]], "width": W, "height": H,
            "pixel_m": 30.0, "hillshade": f"{rid}_hs.jpg", "area": f"{rid}_area.png", "trunc": f"{rid}_trunc.png",
            "catch": f"{rid}_catch.png", "code": {"log_min": -4.7, "step": 0.036}, "segB64": f"{rid}_seg.txt",
            "segHead": head, "segInfo": {k: S[k] for k in ("rivers", "listed", "features", "sections")}}
    (d / f"{rid}.json").write_text(json.dumps(meta))
    x = np.concatenate([np.arange(n, dtype="<u2") * 3, np.zeros(n, "<u2"), np.full(n, 7, "<u2")]).tobytes() \
        + np.arange(n, dtype="u1").tobytes() + np.full(n, 4, "u1").tobytes()
    (d / f"{rid}_x.txt").write_text(base64.b64encode(x).decode())
    for mi, m in enumerate(models):
        pct = (np.arange(n) * 100 * (mi + 1)) % 10000
        raw = pct.astype("<u2").tobytes() + np.full(n, 1, "u1").tobytes()
        (d / f"{rid}_m_{m}.txt").write_text(base64.b64encode(raw).decode())
    # a LINZ line drawn upstream (west) along river 0, and one shared with the neighbour's file (same coordinates)
    q = 1e-5
    up = [[S["c"][per - 1][2][0], lat0], [S["c"][0][0][0], lat0]]
    shared = [[lon0 + 0.05, lat0 + 0.05], [lon0 + 0.06, lat0 + 0.05]]
    flat = lambda pts: webtiles.flat_steps(np.round(np.asarray(pts) / q).astype(np.int64))  # noqa: E731
    linz = {"names": [f"{rid} river 0", "Shared Stream"], "types": ["river_cl", "canal_cl"], "q": q,
            "lines": [[0, 0, 11, flat(up)], [0, 1, 99, flat(shared)]]}
    (d / f"{rid}_linz.json").write_text(json.dumps(linz))
    road = [lon0, lat0 - 0.005, lon0 + 0.3, lat0 - 0.005]
    acc = {"classes": ["road", "track", "foot", "restricted"], "names": ["Main Road"], "osm": ["w1"],
           "lines": [[0, 0, 1, 0, road]]}
    (d / f"{rid}_access.json").write_text(json.dumps(acc))
    sec = {"id": f"{rid}:s1", "river": f"{rid} river 1", "section": "Gorge", "grade": "3", "gnum": 3,
           "src": "riverguide", "m": [per + 1, per + 2, per + 4], "gap": [per + 3]}
    (d / f"{rid}_sections.json").write_text(json.dumps([sec]))
    (d / f"{rid}_falls.json").write_text(json.dumps([[lon0 + 0.004, lat0, "Big Falls", 12, 1, "w", "n42", 0, "", {}],
                                                     [lon0 + 0.05, lat0 + 0.05, "", None, -1, "w", "n77", 0, "", {}]]))
    nogo = {"id": f"{rid}:p", "river": "x", "m": [2, 3], "spot": [lat0, lon0 + 0.007]}
    (d / f"{rid}_nogo.json").write_text(json.dumps({"v": 1, "r": [nogo]}))
    return {"id": rid, "title": rid.title(), "group": "Regions", "src": f"{rid}.json", "bounds": b, "segments": n}, S


@pytest.fixture
def two_regions(tmp_path):
    """Two regions whose boxes overlap (their files both hold the shared LINZ line, road and waterfall n77)."""
    d = tmp_path / "viewer"
    d.mkdir()
    a, Sa = _region(d, "alpha", 172.00, -42.00, seed=1)
    b, Sb = _region(d, "beta", 172.03, -42.00, seed=2)
    (d / "regions_index.json").write_text(json.dumps([a, b]))
    return d, {"alpha": Sa, "beta": Sb}


def test_tile_grid_and_owner():
    x, y = webtiles.tile_xy(np.array([172.5]), np.array([-42.5]), 11)
    w, s, e, n = webtiles.tile_box(int(x[0]), int(y[0]), 11)
    assert w <= 172.5 < e and s <= -42.5 < n
    assert e - w == pytest.approx(360 / 2048)
    boxes = [[[-43.0, 172.0], [-42.0, 173.0]], [[-42.6, 172.4], [-42.4, 172.6]]]
    # the tile lies in both; the small box holds it all and its centre is deeper inside the large one: the large wins
    assert webtiles.tile_owner(boxes, int(x[0]), int(y[0]), 11) == 0
    assert webtiles.tile_owner([[[-40.0, 170.0], [-39.0, 171.0]]], int(x[0]), int(y[0]), 11) == -1


def test_build_puts_every_reach_in_one_tile_with_its_raw_values(two_regions):
    d, S = two_regions
    out = webtiles.build(d, log=lambda *a: None)
    T = d / "tiles"
    ix = json.loads(gzip.decompress((T / "index.json.gz").read_bytes()))
    assert ix["format"] == webtiles.FORMAT and ix["z"] == webtiles.TILE_Z and out["tiles"] == len(ix["tiles"])
    seen = {}
    linz_keys, roads = [], 0
    for t in ix["tiles"]:
        magic, h, blob = webtiles.read_gz(T / f"r{ix['z']}_{t[0]}_{t[1]}.bin.gz")
        assert magic == b"RFT1" and h["n"] == t[2]
        n = h["n"]
        rk = webtiles.array(blob, h, "rk", "u1", n)
        ri = webtiles.array(blob, h, "ri", "<i4", n)
        g = webtiles.array(blob, h, "g", "<u2", n)
        mv = webtiles.array(blob, h, "m:v6", "<u2", n)
        droad = webtiles.array(blob, h, "dRoad", "<u2", n)
        w, s, e, nn = t[4:8]
        for j in range(n):
            rid = h["regions"][rk[j]]
            key = (rid, int(ri[j]))
            assert key not in seen, "a reach in two tiles"
            seen[key] = (int(g[j]), int(mv[j]), int(droad[j]))
        for ln in h["linz"]["lines"]:
            pts = np.cumsum(np.asarray(ln[3]).reshape(-1, 2), axis=0) * 1e-5
            assert (pts[:, 0] >= w - 1e-4).all() and (pts[:, 0] <= e + 1e-4).all()   # clipped at the tile edge
            linz_keys.append((h["linz"]["names"][ln[1]], ln[2]))
        roads += len(h["access"]["lines"])
    for rid, Sr in S.items():
        n = len(Sr["g"])
        assert {i for (r, i) in seen if r == rid} == set(range(n))
        for i in range(n):
            g, m, dr = seen[(rid, i)]
            assert g == round(Sr["g"][i] / 0.1) and m == (i * 100 * 1) % 10000 and dr == i * 3
    # the shared LINZ line is drawn once (from one region's file), not once per region; each river line once
    assert linz_keys.count(("Shared Stream", 99)) == 1
    assert roads >= 1
    # sections and no-go stretches carry their lines and tiles; the waterfall in both files is kept once
    sec = ix["sections"]["alpha"][0]
    assert sec["t"] and len(sec["l"]) == 2 and len(sec["gl"]) == 1   # two pieces, one bridged reach
    assert ix["nogo"]["beta"]["r"][0]["l"]
    osm = [p[6] for F in ix["falls"].values() for p in F]
    assert sorted(osm) == ["n42", "n42", "n77"] or osm.count("n77") == 1
    assert osm.count("n77") == 1
    assert [r["id"] for r in ix["regions"]] == ["alpha", "beta"] and ix["regions"][0]["rivers"][0] == "alpha river 0"
    assert ix["hillshade"]["file"] == "nz_hs.jpg" and (T / "nz_hs.jpg").exists()
    assert not webtiles.stale(d)
    (d / "alpha_x.txt").write_text((d / "alpha_x.txt").read_text())   # touched: newer than the tiles
    assert webtiles.stale(d)


def test_overview_and_network_files(two_regions):
    d, S = two_regions
    webtiles.build(d, overview_km2=42.0, log=lambda *a: None)
    T = d / "tiles"
    ix = json.loads(gzip.decompress((T / "index.json.gz").read_bytes()))
    magic, h, blob = webtiles.read_gz(T / "overview.bin.gz")
    n = h["n"]
    assert magic == b"RFO1" and h["models"] == ["v6"]
    want = sum(int((np.asarray(Sr["a"]) >= 42.0).sum()) for Sr in S.values())
    assert n == want
    ri = webtiles.array(blob, h, "ri", "<i4", n)
    rk = webtiles.array(blob, h, "rk", "u1", n)
    s = webtiles.array(blob, h, "s:v6", "u1", n)
    t = webtiles.array(blob, h, "t", "<u2", n)
    for j in range(n):
        Sr = S[["alpha", "beta"][rk[j]]]
        assert Sr["a"][ri[j]] >= 42.0 and s[j] == round(((ri[j] * 100) % 10000) / 100) and t[j] < len(ix["tiles"])
    magic, h, blob = webtiles.read_gz(T / "beta.net.bin.gz")
    nb = len(S["beta"]["g"])
    assert magic == b"RFN1" and h["n"] == nb
    assert list(webtiles.array(blob, h, "d", "<i4", nb)) == S["beta"]["d"]
    tt = webtiles.array(blob, h, "t", "<u2", nb)
    assert (tt < len(ix["tiles"])).all()


def test_build_links_the_tiles_and_the_site_loads_by_tile(two_regions, tmp_path):
    d, _ = two_regions
    out = tmp_path / "web"
    res = webapp.build(out, d, basemaps_key="", rain="", log=lambda *a: None)
    assert res["tiled"] and (out / "tiles" / "index.json.gz").exists()
    assert (out / "tiles" / "overview.bin.gz").stat().st_ino == (d / "tiles" / "overview.bin.gz").stat().st_ino
    site = (out / "index.html").read_text()
    data = json.loads(re.search(r'id="rf-data"[^>]*>(.*?)</script>', site, re.S).group(1))
    assert data["tiles"] == {"base": "tiles/"}
    art = json.loads(re.search(r'id="rf-data"[^>]*>(.*?)</script>', (out / "artifact.html").read_text(), re.S).group(1))
    assert art["tiles"] is None   # the artifact keeps one region at a time
    stage = webapp.stage_pages(out, tmp_path / "stage")
    assert (stage / "tiles" / "index.json.gz").exists() and not (stage / "alpha_linz.json").exists()
    assert not (stage / "alpha_access.json").exists() and (stage / "alpha_seg.txt").exists()


# the map's lineDirections (55-flow.js) and the build's port must agree
FLOW_JS = """
const RF = { util: { el: () => ({}) } };
globalThis.window = { RF };
const M = RF.mapkit = { defineLayer() {}, layerInits: [], onAreaGrid() {} };
(0, eval)(%%FLOW%%);
const inp = JSON.parse(%%INPUT%%);
console.log(JSON.stringify(M.flow.lineDirections(inp.R, Uint8Array.from(inp.A), inp.lines, inp.skip)));
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_line_directions_port_matches_the_map(tmp_path):
    rng = np.random.default_rng(3)
    lon0, lat0 = 172.0, -42.0
    m0, m1 = _merc(lon0 - 0.01, lat0 - 0.01), _merc(lon0 + 0.06, lat0 + 0.04)
    W, H = 70, 50
    grid = {"width": W, "height": H, "merc": [m0[0], m0[1], m1[0], m1[1]]}
    reaches, zt, zb = [], [], []
    for k in range(4):                     # rivers flowing east, south-east, west and north
        ang = [0.0, -0.6, math.pi, math.pi / 2][k]
        x, y = lon0 + 0.01 * k, lat0 + 0.008 * k
        for j in range(5):
            c = [[x, y]]
            for _ in range(4):
                x += 0.0012 * math.cos(ang) + rng.normal(0, 1e-4)
                y += 0.0012 * math.sin(ang) + rng.normal(0, 1e-4)
                c.append([x, y])
            reaches.append(c)
            zt.append(500 - 30 * j)
            zb.append(470 - 30 * j)
    area = rng.integers(0, 4, size=W * H).astype(np.uint8)
    lines, skip = [], []
    for c in reaches[::2]:                 # along the reaches, either way, shifted a little, and a canal
        ln = [[p[0] + rng.normal(0, 5e-5), p[1] + rng.normal(0, 5e-5)] for p in c]
        lines.append(ln if rng.random() < 0.5 else ln[::-1])
        skip.append(False)
    lines.append([[lon0, lat0 + 0.03], [lon0 + 0.03, lat0 + 0.03]])
    skip.append(False)
    lines.append(reaches[0])
    skip.append(True)
    py = webtiles.line_directions(grid, area.reshape(H, W), [np.asarray(c) for c in reaches], zt, zb,
                                  [np.asarray(c) for c in lines], skip)
    inp = json.dumps({"R": {**grid, "segments": {"c": reaches, "zt": zt, "zb": zb}}, "A": area.tolist(), "lines": lines,
                      "skip": skip})
    js = webapp.web_root().joinpath("pages/map/55-flow.js").read_text()
    (tmp_path / "run.mjs").write_text(FLOW_JS.replace("%%FLOW%%", json.dumps(js)).replace("%%INPUT%%", json.dumps(inp)))
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert py.tolist() == json.loads(r.stdout)
    assert (py[:-2] != 0).sum() >= len(py) // 2   # most lines along reaches get a direction
    assert py[-1] == 0                            # canals: none


# core/data.js: a tile's reaches land in their partial regions at their region index; the national overview decodes
DATA_JS = """
import fs from 'node:fs';
const root = %%ROOT%%;
globalThis.fetch = async (u) => { const p = root + '/' + u; if (!fs.existsSync(p)) return { ok: false, status: 404 };
  const b = fs.readFileSync(p);
  return { ok: true, status: 200, arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) }; };
const events = [];
const RF = { payload: %%PAYLOAD%%, config: { target: 'site' }, state: {}, emit: (e, p) => events.push(e),
  store: { get: () => null }, util: { b64bytes: (t) => Uint8Array.from(Buffer.from(t, 'base64')) } };
globalThis.window = { RF };
(0, eval)(%%DATA%%);
const D = RF.data, ix = await D.tiles.index();
const out = { tiled: D.tiled, tiles: ix.tiles.length };
await Promise.all(ix.tiles.map((t, i) => D.tiles.load(i)));
const A = D.part('alpha'), B = D.part('beta');
out.count = [A.count, B.count]; out.idx = Array.from(A.idx);
out.g = Array.from(A.segments.g); out.d = Array.from(A.segments.d); out.a = Array.from(B.segments.a);
out.c0 = A.segments.c[0]; out.z0 = A.segments.z[0]; out.dRoad = Array.from(A.segments.dRoad);
const sc = D.scoresOf(A, 'v6'); out.pct = Array.from(sc.pct); out.fallback = !!sc.fallback;
out.sections = A.sections.length; out.secLines = D.tiles.lines(A.sections[0], 'l').length;
// unload one tile: its reaches leave the region
const first = D.tiles.loaded()[0]; const before = A.count + B.count; D.tiles.drop(first.ti);
out.dropped = before - ((D.part('alpha')?.count || 0) + (D.part('beta')?.count || 0)); out.n0 = first.n;
// ensure() loads them again through the network file
const R2 = await D.ensure('alpha', [0, 1, 2]); out.ensured = [0, 1, 2].map((i) => R2.segments.has[i]);
const ov = await D.tiles.overview();
out.ov = { n: ov.n, ri: Array.from(ov.ri), rk: Array.from(ov.rk), line0: ov.line(0) };
out.events = events.filter((e) => e === 'tiles').length;
console.log(JSON.stringify(out));
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_page_decodes_tiles_into_partial_regions(two_regions, tmp_path):
    d, S = two_regions
    webtiles.build(d, overview_km2=42.0, log=lambda *a: None)
    js = webapp.web_root().joinpath("core/data.js").read_text()
    index = json.loads((d / "regions_index.json").read_text())
    payload = json.dumps({"regions": index, "tiles": {"base": "tiles/"}})
    (tmp_path / "run.mjs").write_text(DATA_JS.replace("%%ROOT%%", json.dumps(str(d))).replace("%%PAYLOAD%%", payload)
                                      .replace("%%DATA%%", json.dumps(js)))
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    Sa, Sb = S["alpha"], S["beta"]
    assert got["tiled"] and got["count"] == [len(Sa["g"]), len(Sb["g"])] and got["idx"] == list(range(len(Sa["g"])))
    np.testing.assert_allclose(got["g"], Sa["g"], atol=0.051)
    assert got["d"] == Sa["d"]
    np.testing.assert_allclose(got["a"], Sb["a"], rtol=5e-4)
    np.testing.assert_allclose(got["c0"], Sa["c"][0], atol=1e-5)
    np.testing.assert_allclose(got["z0"], [0.5, -1.0])
    assert got["dRoad"] == [i * 30 for i in range(len(Sa["g"]))]
    np.testing.assert_allclose(got["pct"], [(i * 100 % 10000) / 100 for i in range(len(Sa["g"]))])
    assert got["fallback"] is False and got["sections"] == 1 and got["secLines"] == 2
    assert got["dropped"] == got["n0"] and got["ensured"] == [1, 1, 1]
    want = [(k, i) for k, Sr in enumerate([Sa, Sb]) for i in range(len(Sr["a"])) if Sr["a"][i] >= 42.0]
    assert sorted(zip(got["ov"]["rk"], got["ov"]["ri"], strict=True)) == sorted(want)
    assert got["events"] >= got["tiles"]
