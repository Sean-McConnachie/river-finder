/* RF.area: the area the run finder, the model scores, Top rivers and "hide runs in the guides" work on (bead rf-7e7
   part B). Owner: core. Contract in web/README.md ("Areas").

   An area (RF.state.area, set with RF.setArea) is null (no area: the map's runs are those of the tiles in view) or
     {kind: "view" | "box", box: [west, south, east, north]}   a snapshot of the map view, or a drawn rectangle
     {kind: "poly", ring: [[lon, lat], ...]}                  a drawn shape (open ring, 3 to 200 corners)
     {kind: "region", region: id}                             a region's reaches
     {kind: "catch", region: id, outlets: [reach, ...]}       every reach draining to these reaches (a catchment)
   plus, for a catchment, an optional name and geometry (its shaded outline; neither goes into the URL).
   A reach is in a box or shape when its middle vertex is (the vertex the tiles file it by).

   RF.area.runs(area) finds the whole runs in it: on the site it loads every viewport tile that meets the area (within
   a budget), runs RF.runs.find over the regions there, keeps the runs with a reach in the area and, while one of those
   (or a run flowing into one) reaches past the loaded tiles (upstream, downstream within the gap allowance, or a
   tributary at any reach), loads the tiles holding the next reaches (the region network files say which) and finds
   again; so a run is the same as in the whole region, never cut at a tile edge. Each reach is in one tile and one
   region, so no run appears twice. The runs are ranked within the area (Pareto layers over the area's runs). On the
   artifact (no tiles) it loads the whole regions the area meets. Pure data: nothing here touches the DOM.
   Memory (bead rf-7e7.1): the tiles load light (only the area's regions' reaches, no lines: RF.data.tiles.load with
   only), each run keeps its line packed (run.line; run.path smooths it when read) and the result lists every reach in
   the area compactly (res.all, for the score layer), so the map can unload the tiles it loaded only for the runs as soon
   as they are found (15-view.js) and a large area is never drawn in detail all at once. */
(() => {
  "use strict";
  const RF = window.RF;
  const KINDS = ["view", "box", "poly", "region", "catch"];
  const MAX_RING = 200;
  const TILED = !!RF.data?.tiled;
  const isPhone = () => { try { return window.matchMedia("(max-width: 720px)").matches; } catch (e) { return false; } };
  /** Compressed bytes of tiles an area may load (Canterbury, the largest region, is about 13 MB). */
  const budget = () => (isPhone() ? 16e6 : 24e6);
  const MAX_ROUNDS = 8;

  // ---------- encoding (the URL's area=) ----------
  const r5 = (v) => String(+(+v).toFixed(5));
  const num = (s) => (s !== "" && s !== null && isFinite(+s) ? +s : NaN);
  const okLon = (x) => isFinite(x) && x >= -180 && x <= 360;
  const okLat = (y) => isFinite(y) && y >= -90 && y <= 90;
  const regionOk = (id) => !!id && /^[a-z0-9-]+$/i.test(id) && (!RF.data?.entry || !!RF.data.entry(id));

  /** A clean copy of an area (null when it is not a valid one). Keeps a catchment's name and geometry. */
  function normalize(A) {
    if (!A || !KINDS.includes(A.kind)) return null;
    if (A.kind === "box" || A.kind === "view") {
      const b = (A.box || []).map(Number);
      if (b.length !== 4 || !okLon(b[0]) || !okLon(b[2]) || !okLat(b[1]) || !okLat(b[3])) return null;
      const box = [Math.min(b[0], b[2]), Math.min(b[1], b[3]), Math.max(b[0], b[2]), Math.max(b[1], b[3])].map((v) => +r5(v));
      return box[2] > box[0] && box[3] > box[1] ? { kind: A.kind, box } : null;
    }
    if (A.kind === "poly") {
      let ring = (A.ring || []).map((p) => [+r5(p[0]), +r5(p[1])]).filter((p) => okLon(p[0]) && okLat(p[1]));
      ring = ring.filter((p, i) => i === 0 || p[0] !== ring[i - 1][0] || p[1] !== ring[i - 1][1]);
      if (ring.length > 1 && ring[0][0] === ring[ring.length - 1][0] && ring[0][1] === ring[ring.length - 1][1]) ring.pop();
      return ring.length >= 3 && ring.length <= MAX_RING && Math.abs(ringArea(ring)) > 0 ? { kind: "poly", ring } : null;
    }
    if (!regionOk(A.region)) return null;
    if (A.kind === "region") return { kind: "region", region: A.region };
    const outlets = [...new Set((A.outlets || []).map(Number).filter((m) => Number.isInteger(m) && m >= 0))].sort((a, b) => a - b);
    if (!outlets.length || outlets.length > 50) return null;
    const out = { kind: "catch", region: A.region, outlets };
    if (A.name) out.name = String(A.name);
    if (A.geometry) out.geometry = A.geometry;
    if (A.bounds) out.bounds = A.bounds;
    return out;
  }
  /** The compact text of an area for a URL: "box:w,s,e,n", "view:w,s,e,n", "poly:lon,lat,lon,lat,...",
   *  "region:<id>", "catch:<region>:<reach>_<reach>"; "" for none. Coordinates rounded to 5 decimals (about 1 m). */
  function encode(A) {
    const a = normalize(A);
    if (!a) return "";
    if (a.kind === "box" || a.kind === "view") return `${a.kind}:${a.box.map(r5).join(",")}`;
    if (a.kind === "poly") return `poly:${a.ring.flat().map(r5).join(",")}`;
    if (a.kind === "region") return `region:${a.region}`;
    return `catch:${a.region}:${a.outlets.join("_")}`;
  }
  /** The area of a URL's area= text, or null (unknown kind, bad numbers, a region this build does not have). */
  function decode(s) {
    const t = String(s || "").trim(), i = t.indexOf(":");
    if (i < 0) return null;
    const kind = t.slice(0, i), rest = t.slice(i + 1);
    if (kind === "box" || kind === "view") return normalize({ kind, box: rest.split(",").map(num) });
    if (kind === "poly") {
      const v = rest.split(",").map(num), ring = [];
      if (v.length % 2) return null;
      for (let k = 0; k < v.length; k += 2) ring.push([v[k], v[k + 1]]);
      return ring.every((p) => isFinite(p[0]) && isFinite(p[1])) ? normalize({ kind, ring }) : null;
    }
    if (kind === "region") return normalize({ kind, region: rest });
    if (kind === "catch") {
      const j = rest.lastIndexOf(":");
      if (j < 0) return null;
      const outlets = rest.slice(j + 1).split("_").map(num);
      return outlets.every(Number.isInteger) ? normalize({ kind, region: rest.slice(0, j), outlets }) : null;
    }
    return null;
  }
  const key = (A) => encode(A);

  // ---------- geometry ----------
  function ringArea(ring) {   // shoelace, degrees² (sign: orientation)
    let s = 0;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) s += (ring[j][0] - ring[i][0]) * (ring[j][1] + ring[i][1]);
    return s / 2;
  }
  function inRing(ring, x, y) {
    let inside = false;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const [xi, yi] = ring[i], [xj, yj] = ring[j];
      if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) inside = !inside;
    }
    return inside;
  }
  const ringBox = (ring) => ring.reduce((b, [x, y]) => [Math.min(b[0], x), Math.min(b[1], y), Math.max(b[2], x), Math.max(b[3], y)],
    [Infinity, Infinity, -Infinity, -Infinity]);
  const segCross = (a, b, c, d) => {
    const o = (p, q, r) => Math.sign((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]));
    return o(a, b, c) !== o(a, b, d) && o(c, d, a) !== o(c, d, b);
  };
  /** Whether a box [w, s, e, n] meets a ring (either holds a corner of the other, or their edges cross). */
  function boxMeetsRing(b, ring) {
    const rb = ringBox(ring);
    if (rb[0] > b[2] || rb[2] < b[0] || rb[1] > b[3] || rb[3] < b[1]) return false;
    if (ring.some(([x, y]) => x >= b[0] && x <= b[2] && y >= b[1] && y <= b[3])) return true;
    const cs = [[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]]];
    if (cs.some(([x, y]) => inRing(ring, x, y))) return true;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      for (let k = 0; k < 4; k++) if (segCross(ring[j], ring[i], cs[k], cs[(k + 1) % 4])) return true;
    }
    return false;
  }
  const regionBox = (id) => { const e = RF.data?.entry?.(id); if (!e) return null; const [[la0, lo0], [la1, lo1]] = e.bounds; return [lo0, la0, lo1, la1]; };
  /** [west, south, east, north] of an area: its box, its shape's box, its region's box, a catchment's (once known). */
  function bbox(A) {
    if (!A) return null;
    if (A.kind === "box" || A.kind === "view") return A.box.slice();
    if (A.kind === "poly") return ringBox(A.ring);
    if (A.kind === "catch") return A.bounds || found.get(key(A)) || null;
    return regionBox(A.region);
  }
  /** Whether a point lies in a box or shape area (regions and catchments go by reach: RF.area.test). */
  function contains(A, lon, lat) {
    if (!A) return true;
    if (A.kind === "box" || A.kind === "view") return lon >= A.box[0] && lon <= A.box[2] && lat >= A.box[1] && lat <= A.box[3];
    if (A.kind === "poly") return inRing(A.ring, lon, lat);
    return false;
  }
  const km = (b) => { const k = Math.cos(((b[1] + b[3]) / 2) * Math.PI / 180); return [(b[2] - b[0]) * 111.32 * k, (b[3] - b[1]) * 110.57]; };
  const kmText = (v) => (v >= 10 ? Math.round(v) : v.toFixed(1));
  /** What to call an area: "Box 24 × 18 km", "Map view 40 × 31 km", "Shape, 320 km²", "Canterbury", "Catchment of ...". */
  function label(A) {
    if (!A) return "All of New Zealand";
    if (A.kind === "box" || A.kind === "view") { const [w, h] = km(A.box); return `${A.kind === "box" ? "Box" : "Map view"} ${kmText(w)} × ${kmText(h)} km`; }
    if (A.kind === "poly") {
      const b = ringBox(A.ring), k = Math.cos(((b[1] + b[3]) / 2) * Math.PI / 180), a = Math.abs(ringArea(A.ring)) * 111.32 * k * 110.57;
      return `Shape, ${a >= 100 ? Math.round(a).toLocaleString("en-NZ") : a.toFixed(1)} km²`;
    }
    if (A.kind === "region") return RF.data?.entry?.(A.region)?.title || A.region;
    return `Catchment of ${A.name || "the river"}`;
  }

  // ---------- which reaches are in the area ----------
  /** Children of every reach (CSR over the downstream links d): {start, list}. */
  function children(N) {
    if (N._kids) return N._kids;
    const n = N.d.length, start = new Int32Array(n + 1), list = new Int32Array(n);
    for (let i = 0; i < n; i++) if (N.d[i] >= 0 && N.d[i] < n) start[N.d[i] + 1]++;
    for (let i = 0; i < n; i++) start[i + 1] += start[i];
    const fill = start.slice(0, n);
    for (let i = 0; i < n; i++) if (N.d[i] >= 0 && N.d[i] < n) list[fill[N.d[i]]++] = i;
    return (N._kids = { start, list });
  }
  /** Mask of every reach draining to one of the outlets (the outlets too). */
  function upMask(N, outlets) {
    const n = N.d.length, K = children(N), mask = new Uint8Array(n), stack = outlets.filter((m) => m < n);
    while (stack.length) {
      const s = stack.pop(); if (mask[s]) continue; mask[s] = 1;
      for (let j = K.start[s]; j < K.start[s + 1]; j++) stack.push(K.list[j]);
    }
    return mask;
  }
  const masks = new Map();   // catchment key -> mask (region reach order)
  /** Load what deciding membership needs (a catchment's network). Resolves to the area. */
  async function prepare(A) {
    if (A?.kind === "catch" && !masks.has(key(A))) {
      const N = TILED ? await RF.data.net(A.region) : (await RF.data.region(A.region)).segments;
      masks.set(key(A), upMask(N, A.outlets));
      while (masks.size > 4) masks.delete(masks.keys().next().value);
    }
    return A;
  }
  /** (i) => whether reach i of region R is in the area (sync; a catchment once prepared). Box and shape areas test the
   *  middle vertex of the reach, so only loaded reaches can be in them. */
  function test(A, R) {
    const S = R?.segments;
    if (!S) return () => false;
    if (!A) return () => true;
    if (A.kind === "region") return R.id === A.region ? (i) => !S.has || S.has[i] === 1 : () => false;
    if (A.kind === "catch") {
      if (R.id !== A.region) return () => false;
      let m = masks.get(key(A));
      if (!m && !R.partial) { m = upMask(S, A.outlets); masks.set(key(A), m); }
      return m ? (i) => m[i] === 1 && (!S.has || S.has[i] === 1) : () => false;
    }
    const b = bbox(A), poly = A.kind === "poly";
    return (i) => {
      const c = S.c[i]; if (!c || !c.length) return false;
      const [x, y] = c[c.length >> 1];
      return x >= b[0] && x <= b[2] && y >= b[1] && y <= b[3] && (!poly || inRing(A.ring, x, y));
    };
  }
  /** The ids of the regions whose reaches can be in the area. */
  function regionIds(A) {
    const all = RF.data.regions();
    if (A.kind === "region" || A.kind === "catch") return all.some((r) => r.id === A.region) ? [A.region] : [];
    const b = bbox(A);
    return all.filter((r) => { const [[la0, lo0], [la1, lo1]] = r.bounds; return lo0 <= b[2] && lo1 >= b[0] && la0 <= b[3] && la1 >= b[1]; })
      .filter((r) => A.kind !== "poly" || boxMeetsRing([r.bounds[0][1], r.bounds[0][0], r.bounds[1][1], r.bounds[1][0]], A.ring))
      .map((r) => r.id);
  }

  // ---------- whole runs in the area ----------
  const found = new Map();  // catchment key -> bounds found when its runs were computed
  const err = (code, message, extra = {}) => Object.assign(new Error(message), { code }, extra);
  const now = () => (typeof performance !== "undefined" ? performance.now() : Date.now());
  const uniq = (a) => [...new Set(a)];

  /** The tiles to start from: the region's or the catchment's reaches' (network files), else the tiles meeting the box
   *  or shape. */
  async function firstTiles(A, ix) {
    if (A.kind === "region") return uniq(Array.from((await RF.data.net(A.region)).t));
    if (A.kind === "catch") {
      const N = await RF.data.net(A.region), m = masks.get(key(A)), out = new Set();
      for (let i = 0; i < m.length; i++) if (m[i]) out.add(N.t[i]);
      return [...out];
    }
    const b = bbox(A), ids = RF.data.tiles.inView([[b[0], b[1]], [b[2], b[3]]]);
    return A.kind === "poly" ? ids.filter((t) => boxMeetsRing(ix.tiles[t].slice(4, 8), A.ring)) : ids;
  }

  /** The tiles holding reaches the runs to check reach into but are not loaded: above a run's top reach, a tributary
   *  joining any of its reaches, and the next reaches down (within the gap allowance). Checked: the area's runs and
   *  the runs flowing into them (they decide where an area run starts at a confluence). */
  function missing(R, N, all, sel, p, need) {
    const S = R.segments, has = S.has, n = has.length, K = children(N), inSel = new Uint8Array(n), mine = new Set(sel);
    sel.forEach((r) => r.members.forEach((m) => { inSel[m] = 1; }));
    const check = sel.slice();
    all.forEach((r) => {
      if (mine.has(r)) return;
      let cur = S.d[r.members[r.members.length - 1]];
      for (let k = 0; k <= p.maxGap + 1 && cur >= 0 && cur < n && has[cur]; k++) { if (inSel[cur]) { check.push(r); return; } cur = S.d[cur]; }
    });
    const want = (i) => { if (i >= 0 && i < n && !has[i]) need.add(N.t[i]); };
    check.forEach((r) => {
      const ms = r.members;
      want(S.u[ms[0]]);
      ms.forEach((m) => { for (let j = K.start[m]; j < K.start[m + 1]; j++) want(K.list[j]); });
      let cur = S.d[ms[ms.length - 1]];
      for (let k = 0; k <= p.maxGap && cur >= 0 && cur < n; k++) { if (!has[cur]) { want(cur); break; } cur = S.d[cur]; }
    });
  }

  async function compute(A, p, model, rankBy, ctl) {
    const t0 = now(), st = { tiles: ctl.tiles, bytes: 0, loaded: 0, requests: 0, rounds: 0, cut: false };
    const tell = (x) => {
      const e = Object.assign({ key: ctl.key, status: "loading" }, x);
      ctl.progress = e;
      ctl.listeners.forEach((fn) => { try { fn(e); } catch (er) { console.error(er); } });
      RF.emit("area-runs", e);
    };
    await prepare(A);
    const ids = regionIds(A);
    const scoreOf = async (id) => { if (!model) return null; try { return await RF.data.scores(id, model); } catch (e) { return null; } };
    const regionOf = (id) => RF.data.loaded(id) || (TILED ? RF.data.part(id) : null);
    const ix = TILED ? await RF.data.tiles.index() : null;
    // the run finder needs only these regions' reaches: a tile loaded for it alone skips the others and the lines
    const only = new Set(ids);
    /** Load tiles (once each) within the budget; false when they would pass it (first: throw instead). */
    const load = async (list, first) => {
      const todo = uniq(list).filter((t) => !st.tiles.has(t));
      if (!todo.length) return false;
      const fresh = todo.filter((t) => !RF.data.tiles.get(t)), bytes = fresh.reduce((s, t) => s + ix.tiles[t][3], 0);
      if (st.bytes + bytes > ctl.budget) {
        if (first) throw err("large", "This area is too large to load at once: choose a smaller one.", { bytes: st.bytes + bytes, budget: ctl.budget });
        st.cut = true;   // runs reaching out further stay as found (rare: the budget is far above a region)
        return false;
      }
      todo.forEach((t) => st.tiles.add(t));
      st.requests += fresh.length;
      let done = 0;
      tell({ done, total: fresh.length, bytes: st.bytes, round: st.rounds });
      await Promise.all(todo.map((t) => RF.data.tiles.load(t, { only }).then((rec) => {
        if (!fresh.includes(t)) return;
        // loaded only to find the runs: the map unloads it once they are found, unless it is in view (15-view.js)
        if (rec && !rec.viewed) rec.area = true;
        done++; st.bytes += ix.tiles[t][3]; st.loaded++;
        if (done % 8 === 0 || done === fresh.length) tell({ done, total: fresh.length, bytes: st.bytes, round: st.rounds });
      })));
      return true;
    };
    if (TILED) {
      // whole regions already loaded (Top rivers) need no tiles
      if (ids.some((id) => !RF.data.loaded(id))) await load(await firstTiles(A, ix), true);
    } else {
      for (const id of ids) { tell({ done: 0, total: ids.length, region: id }); await RF.data.region(id); }
    }
    let sel = new Map();
    for (;;) {
      st.rounds++;
      const need = new Set();
      sel = new Map();
      for (const id of ids) {
        const R = regionOf(id); if (!R?.segments) continue;
        const sc = await scoreOf(id), inArea = test(A, R);
        const all = RF.runs.find(R, { params: p, model: sc, rankBy });
        const mine = all.filter((r) => r.members.some(inArea));
        sel.set(id, { R, runs: mine, sc, fallback: !!sc?.fallback });
        if (TILED && R.partial && mine.length) missing(R, await RF.data.net(id), all, mine, p, need);
      }
      if (!need.size) break;
      if (st.rounds >= MAX_ROUNDS) { st.cut = true; break; }
      if (!(await load([...need], false))) break;
    }
    // the area's runs: one list, each run once, Pareto layers among them, ranked within the area
    const runs = [], seen = new Set(), regions = [], within = [];
    let fallback = !model, reaches = 0, bounds = null;
    sel.forEach(({ R, runs: rs, fallback: fb }, id) => {
      const S = R.segments, inArea = test(A, R), idx = R.partial ? R.idx : null, n = S.g.length, ms = [];
      for (let q = 0, N = idx ? idx.length : n; q < N; q++) {
        const i = idx ? idx[q] : q;
        if (!inArea(i)) continue;
        ms.push(i);
        if (A.kind === "catch" && S.c[i]) S.c[i].forEach(([x, y]) => { bounds = bounds ? [Math.min(bounds[0], x), Math.min(bounds[1], y), Math.max(bounds[2], x), Math.max(bounds[3], y)] : [x, y, x, y]; });
      }
      const here = ms.length;
      if (here) within.push([id, ms]);
      reaches += here;
      if (here || rs.length) regions.push(id);
      if (rs.length && fb) fallback = true;
      rs.forEach((r) => {
        if (seen.has(r.id)) return;
        seen.add(r.id);
        linePath(r, S);
        r.lens = r.members.map((m) => S.len[m]);   // reach lengths (hydro shares), kept if the tiles are unloaded later
        runs.push(r);
      });
    });
    if (A.kind === "catch" && bounds) found.set(key(A), bounds);
    const layers = RF.runs.paretoLayers(runs.map((r) => [Math.log10(Math.max(r.maf, 1e-3)), r.effG, r.ha]));
    runs.forEach((r, i) => { r.layer = layers[i]; });
    if (rankBy === "pareto") runs.sort((a, b) => a.layer - b.layer || b.ws - a.ws); else runs.sort((a, b) => b.score - a.score);
    const all = await reachList(within, sel, p, rankBy);
    return { key: ctl.key, area: A, params: p, model, rankBy, runs, regions, reaches, all, fallback, bounds: bbox(A) || bounds, cut: st.cut,
      size: runs.reduce((t, r) => t + (r.line ? r.line.length / 2 : 4 * r.members.length), 0) + all.n,
      stats: { tiles: st.tiles.size, loaded: st.loaded, requests: st.requests, bytes: st.bytes, rounds: st.rounds, ms: Math.round(now() - t0) } };
  }

  /** A run's smoothed line (run.path, RF.runs.path) without holding it: its reaches' points joined, packed as integer
   *  steps of 1e-5° (run.line; the map may unload the reaches), smoothed each time it is read: the same numbers, a
   *  quarter of the points kept, none drawn until the map asks (Canterbury's 2 300 runs: 1.1 million points). */
  function linePath(r, S) {
    const pts = RF.runs.joined(S, r.members), line = new Int32Array(2 * pts.length);
    for (let k = 0; k < pts.length; k++) {
      const x = Math.round(pts[k][0] * 1e5), y = Math.round(pts[k][1] * 1e5);
      if (x * 1e-5 !== pts[k][0] || y * 1e-5 !== pts[k][1]) { r.path = RF.runs.smooth(pts); return; }   // off the grid: kept
      line[2 * k] = x; line[2 * k + 1] = y;
    }
    r.line = line;
    Object.defineProperty(r, "path", { enumerable: true, configurable: true, get() {
      const out = new Array(line.length / 2);
      for (let k = 0; k < out.length; k++) out[k] = [line[2 * k] * 1e-5, line[2 * k + 1] * 1e-5];
      return RF.runs.smooth(out);
    } });
  }

  /** Every reach in the area, compact, so the map's score layer can colour them all after it unloads their tiles:
   *  {n, regions: [{id, start, end}] (reaches grouped by region, in reach order), ri (reach in its region), tile, w (width
   *  0..1 from the catchment area, as the map's network), s (the score runs take their best reach's, 0-100, under the
   *  area's model and ranking), xy (the first, middle and last points of each reach: 6 integer steps of 1e-5°)}. */
  async function reachList(within, sel, p, rankBy) {
    const n = within.reduce((t, [, ms]) => t + ms.length, 0);
    const L = { n, regions: [], ri: new Int32Array(n), tile: new Uint16Array(n), w: new Float64Array(n), s: new Uint8Array(n), xy: new Int32Array(6 * n) };
    let o = 0;
    for (const [id, ms] of within) {
      const { R, sc } = sel.get(id), S = R.segments, N = TILED ? await RF.data.net(id).catch(() => null) : null;
      const v = RF.runs.reachScores(R, { params: p, model: sc, rankBy });
      L.regions.push({ id, start: o, end: o + ms.length });
      for (const i of ms) {
        const c = S.c[i], pts = [c[0], c[c.length >> 1], c[c.length - 1]];
        L.ri[o] = i; L.tile[o] = N ? N.t[i] : 0;
        L.w[o] = Math.min(1, Math.max(0, Math.log10(Math.max(S.a[i], 1)) / 3.5));
        L.s[o] = Math.max(0, Math.min(100, Math.round(v[i] || 0)));
        for (let k = 0; k < 3; k++) { L.xy[6 * o + 2 * k] = Math.round(pts[k][0] * 1e5); L.xy[6 * o + 2 * k + 1] = Math.round(pts[k][1] * 1e5); }
        o++;
      }
    }
    return L;
  }
  /** Index of reach i of region id in a result's reach list (res.all), or -1. */
  function indexOf(res, id, i) {
    const L = res?.all, g = L?.regions.find((x) => x.id === id);
    if (!g) return -1;
    let lo = g.start, hi = g.end;
    while (lo < hi) { const m = (lo + hi) >> 1; if (L.ri[m] < i) lo = m + 1; else hi = m; }
    return lo < g.end && L.ri[lo] === i ? lo : -1;
  }

  // ---------- runs: cached per area, model, ranking and run-finder settings ----------
  const runsCache = new Map();   // runKey -> ctl {key, params, promise, result, busy, tiles, listeners}, oldest first
  const CACHE_SIZE = 2e6;
  const runKey = (A, model, rankBy) => `${key(A)}|${model || ""}|${rankBy}`;
  let dflt = null;   // one defaults object while no settings are chosen (results are cached by the settings object)
  const settings = (opts = {}) => {
    const p = opts.params || RF.state.runParams || (dflt ||= RF.runs.defaults());
    const model = "model" in opts ? opts.model : RF.state.model;
    return { p, model, rankBy: opts.rankBy || RF.runs.rankOf(p, !!model) };
  };
  /** The whole runs in an area, ranked within it. Resolves to {runs (feature references as RF.runs.find gives, plus
   *  path: their smoothed line), regions, reaches (in the area, loaded), fallback, bounds, cut, stats: {tiles, bytes,
   *  requests, rounds, ms}}. Rejects with {code: "large" | "none", message}. opts: {params, model, rankBy, onProgress,
   *  budget (bytes; default RF.area.budget())}. */
  function runs(A = RF.state.area, opts = {}) {
    const a = normalize(A);
    if (!a) return Promise.reject(err("none", "No area."));
    if (A.geometry) a.geometry = A.geometry;
    const { p, model, rankBy } = settings(opts), k = runKey(a, model, rankBy);
    const hit = runsCache.get(k);
    if (hit && hit.params === p) {
      if (opts.onProgress && hit.busy) hit.listeners.add(opts.onProgress);
      return hit.promise;
    }
    const ctl = { key: k, area: key(a), params: p, busy: true, tiles: new Set(), listeners: new Set(opts.onProgress ? [opts.onProgress] : []), result: null,
      budget: opts.budget || budget() };
    ctl.promise = compute(a, p, model, rankBy, ctl).then((res) => {
      ctl.busy = false; ctl.result = res; ctl.listeners.clear();
      trim(ctl);
      RF.emit("area-runs", { key: k, status: "ok", result: res });
      return res;
    }, (e) => {
      ctl.busy = false; ctl.listeners.clear();
      if (runsCache.get(k) === ctl) runsCache.delete(k);
      RF.emit("area-runs", { key: k, status: "error", error: e });
      throw e;
    });
    runsCache.set(k, ctl);
    trim(ctl);
    return ctl.promise;
  }
  /** Forget the oldest finished results (never `keep` or one being found) while more than 4 are cached or they hold more
   *  than CACHE_SIZE packed path points and listed reaches together (a Canterbury result holds about 0.4 million). */
  function trim(keep) {
    const size = () => [...runsCache.values()].reduce((t, c) => t + (c.result?.size || 0), 0);
    for (const c of [...runsCache.values()]) {
      if (runsCache.size <= 4 && size() <= CACHE_SIZE) break;
      if (c !== keep && !c.busy) runsCache.delete(c.key);
    }
  }
  /** The finished runs of an area for the current (or given) model and settings, or null (sync; starts nothing). */
  function result(A = RF.state.area, opts = {}) {
    const a = normalize(A); if (!a) return null;
    const { p, model, rankBy } = settings(opts), hit = runsCache.get(runKey(a, model, rankBy));
    return hit && hit.params === p && hit.result ? hit.result : null;
  }
  /** Progress of the area's runs being found ({status, done, total, bytes}), or null when none is under way. */
  function progress(A = RF.state.area, opts = {}) {
    const a = normalize(A); if (!a) return null;
    const { p, model, rankBy } = settings(opts), hit = runsCache.get(runKey(a, model, rankBy));
    return hit && hit.params === p && hit.busy ? hit.progress || { status: "loading", done: 0, total: 0, bytes: 0 } : null;
  }
  /** The tiles the area uses ({tiles: Set, busy, reaches}): the map keeps them while its runs are being found (busy);
   *  after that it unloads the ones it loaded only for them and keeps the rest as any other tile (15-view.js). */
  function held() {
    const tiles = new Set(), cur = key(RF.state.area);
    let busy = false;
    runsCache.forEach((c) => { if (c.busy || (cur && c.area === cur)) { c.tiles.forEach((t) => tiles.add(t)); busy = busy || c.busy; } });
    const ix = TILED ? RF.data.tiles.info() : null;
    let reaches = 0;
    if (ix) tiles.forEach((t) => { reaches += ix.tiles[t]?.[2] || 0; });
    return { tiles, busy, reaches };
  }
  const busy = () => [...runsCache.values()].some((c) => c.busy);

  RF.area = {
    /** Areas can be chosen here: the site with viewport tiles (the artifact keeps its one region at a time). */
    enabled: TILED,
    kinds: KINDS.slice(),
    budget,
    normalize, encode, decode, key, label, bbox, contains, test, prepare, regionIds,
    runs, result, progress, held, busy, indexOf,
    /** The URL text of the current area ("" when none). */
    param: () => (TILED ? encode(RF.state.area) : ""),
    /** Pure helpers (tests): point in ring, box meets ring, reach masks. */
    geo: { inRing, boxMeetsRing, ringArea, ringBox, upMask, children },
  };

  /** Make an area current (null: none). Emits "area" and writes it into the URL as a new history entry, so Back returns
   *  to the area (and view) before; the entry before is brought up to date first (the view's URL lags the map by a
   *  moment). Not when it came from the URL (opts.fromLink: a pasted link, Back / Forward), which keeps its entry. */
  RF.setArea = (A, opts = {}) => {
    const a = A ? normalize(A) : null;
    if (A && !a) return RF.state.area;
    if (key(a) === key(RF.state.area)) {   // the same area: keep, take a catchment's name or outline if new
      const cur = RF.state.area;
      if (a && cur && a.kind === "catch") Object.assign(cur, { name: a.name || cur.name, geometry: a.geometry || cur.geometry, bounds: a.bounds || cur.bounds });
      return RF.state.area;
    }
    if (!opts.fromLink) RF.link?.update();
    RF.state.area = a;
    if (!opts.fromLink) { if (RF.link?.push) RF.link.push(); else RF.link?.update(); }
    RF.emit("area", { area: a });
    return a;
  };

  // the URL the page opened with: its area (map and Top rivers carry it)
  if (TILED && RF.link?.start) {
    const L = RF.link.start;
    if (L.page === "map" || L.page === "top") RF.state.area = decode(L.q.get("area"));
  }
  // a pasted or edited URL (or Back / Forward) on the Map or Top rivers: its area (none when it has none)
  RF.on("link", ({ link, page }) => {
    if (!TILED || (page !== "map" && page !== "top")) return;
    const a = decode(link.q.get("area"));
    if (key(a) !== key(RF.state.area)) RF.setArea(a, { fromLink: true });
  });
})();
