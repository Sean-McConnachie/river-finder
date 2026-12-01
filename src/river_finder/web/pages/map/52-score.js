/* Reach scores: every modelled reach coloured by its score under the ranking in use (RF.runs.rankOf: the current
   model's national percentile from the per-model score files the predicted runs use, by default; or the weighted
   score, the similarity to known runs or the user's feature weights: RF.runs.scores), red (low) through amber to
   green (high) from the score tokens. Off by default; "From" hides the lower reaches and stretches the ramp over the rest.
   Drawn from the modelled-channel features (M.netData, source src-net: one per loaded reach, property j = its position)
   with the scores handed to MapLibre as one literal array read by ["at", ["get", "j"], …]: a model or ranking switch only
   repaints, and no feature is built or re-sent per reach. Below zoom 8 a source of the larger rivers (from 30 km², as
   the rain layer) stands in, because the tiler drops reaches shorter than its tolerance at region scale.
   With an area (46-area.js) only its reaches are coloured, every one of them once its runs are found: the area's result
   lists them with their scores (core/area.js, res.all), the loaded ones are coloured on the network features and the
   others (the map unloads the tiles it loaded only to find the runs) from a source of their own, drawn from each reach's
   first, middle and last points where its tile is not loaded. Before that, the loaded reaches in the area.
   Owner: map agent. */
(() => {
  "use strict";
  const RF = window.RF, M = RF.mapkit, { el, fmt } = RF.util;
  const EMPTY = { type: "FeatureCollection", features: [] };
  const CUTS = [0, 50, 70, 90];
  const LO_MAXZOOM = 8, W_LO = 0.422, W_MID = 0.258;   // w = log10(km²) / 3.5: 30 km² below zoom 8, 8 km² below zoom 9
  const LINES = ["score-line-lo", "score-line"], AREA_LINES = ["score-area-lo", "score-area"];
  M.prefs.score = Object.assign({ min: 0 }, M.prefs.score || {});
  if (!CUTS.includes(M.prefs.score.min)) M.prefs.score.min = 0;
  const cut = () => M.prefs.score.min;

  // cur: {version (M.view.version), mid, p (run params), rank, fallback, srcs (the score arrays it came from, per region),
  // q: per-feature score 0-100 (integers, in the order of M.netData; -1 outside the area), area (its key), res (the
  // area's result: every reach in it, res.all), shown: reaches at or above the cut}
  let cur = null;
  let token = 0, want = null;  // the (view, model, params) being loaded
  let loInto = null;           // the M.netData written into the zoomed-out source
  let areaInto = null;         // the area result whose reaches the area sources hold
  let painted = { q: null, sig: "", aq: null, asig: "" }, hiddenTiles = null, lifted = false;

  // with an area (46-area.js) only its reaches are coloured: the others are transparent (and not a tap target)
  const areaKey = () => (M.area?.active?.() ? RF.area.key(RF.state.area) : "");
  const areaRes = () => (M.area?.active?.() ? M.area.result() || null : null);
  const fresh = () => !!cur && cur.version === M.view.version && cur.net === M.netData && cur.mid === RF.state.model && cur.p === RF.state.runParams
    && cur.area === areaKey() && cur.res === areaRes();
  const short = (id) => (RF.models.get(id)?.title || id || "").split(":")[0];
  const rank = () => (fresh() ? cur.rank : RF.runs.rankOf(RF.state.runParams, !!RF.state.model));
  /** What the colours show: "Model v4" / "Pooled regression" / "Weighted score" / ... */
  function source() {
    const r = rank();
    if (r !== "model") return { pareto: "Weighted score", wsum: "Weighted score", sig: "Similarity to known runs", comp: "Your feature weights" }[r];
    return !cur || cur.fallback || !cur.mid ? "Pooled regression" : `Model ${short(cur.mid)}`;
  }
  const KIND = { model: "national percentile", pareto: "0 to 100", wsum: "0 to 100", sig: "percentile", comp: "percentile" };
  const ABOUT = {
    model: "National percentile among reaches of 2 km² or more: 100 is most like the known runs.",
    pareto: "The run finder's weighted mean of the three part scores (flood flow, gradient, height-to-area), × 100. Pareto layers rank whole runs, not reaches.",
    wsum: "The run finder's weighted mean of the three part scores (flood flow, gradient, height-to-area), × 100.",
    sig: "How close each reach's terrain is to the average reach of the known runs, as a percentile.",
    comp: "Your feature weights (Models page) on the standardised features, as a percentile among reaches of 2 km² or more.",
  };
  const colors = () => ["lo", "mid", "hi"].map((k) => M.colorOf("score", k));

  // ---------- layer tree, legend ----------
  M.defineLayer({ id: "score", parent: "rivers", after: "pred", label: "Every reach by its score", defaultOn: false,
    note: () => (M.isVisible("score") && !fresh() ? "Loading the scores…" : `${source()}: ${KIND[rank()]}, red (low) to green (high)`),
    colors: [{ key: "lo", token: "--score-lo", label: "low score" }, { key: "mid", token: "--score-mid", label: "middle" }, { key: "hi", token: "--score-hi", label: "high score" }],
    count: () => (fresh() ? cur.shown : null), legendBlock: legend, mini: true, controls, apply: sync });

  function controls() {
    return el("div", { class: "map-score-ctl" }, el("span", { class: "map-score-k", id: "map-score-from", text: "From" }),
      el("div", { class: "map-seg", role: "radiogroup", "aria-labelledby": "map-score-from" },
        ...CUTS.map((v) => el("button", { type: "button", role: "radio", "aria-checked": String(v === cut()), "aria-label": v ? `Score ${v} and up` : "All reaches",
          dataset: { v: String(v) }, onclick: () => setCut(v) }, v ? `${v}+` : "All"))));
  }
  function setCut(v) {
    M.prefs.score.min = v; M.savePrefs();
    document.querySelectorAll(".map-score-ctl .map-seg button").forEach((b) => b.setAttribute("aria-checked", String(+b.dataset.v === v)));
    if (fresh()) cur.shown = shownOf(cur, v);
    sync(); M.renderTree(); M.renderLegend();
  }

  /** The colour ramp with its stops: the cut, the middle of the rest, 100. */
  function legend() {
    const c = colors(), lo = cut(), title = el("div", { class: "map-legend-title",
      text: `Every reach: ${source().replace(/^(Weighted|Similarity|Your)/, (w) => w.toLowerCase())}${rank() === "model" ? " score" : ""}${lo ? `, ${lo} and up` : ""}` });
    return el("div", { class: "map-legend-block map-score-legend" }, title,
      el("span", { class: "map-score-bar", role: "img", "aria-label": `Colour ramp from ${lo} (red) through ${(lo + 100) / 2} (amber) to 100 (green)`,
        style: `--lo:${c[0]};--mid:${c[1]};--hi:${c[2]}` }),
      el("span", { class: "map-score-ticks num", "aria-hidden": "true" }, el("span", { text: String(lo) }), el("span", { text: String((lo + 100) / 2) }), el("span", { text: "100" })),
      el("p", { class: "map-rain-note map-score-note", text: ABOUT[rank()] }));
  }

  // ---------- on the map ----------
  // "zoom" must be the input of a top-level interpolate, so the data terms go into each stop (w: 0..1 by catchment area).
  const width = ["interpolate", ["linear"], ["zoom"], 7, ["+", 0.6, ["*", 1, ["get", "w"]]], 10, ["+", 0.8, ["*", 1.4, ["get", "w"]]],
    13, ["+", 1.2, ["*", 2.2, ["get", "w"]]], 16, ["+", 2, ["*", 3, ["get", "w"]]]];
  M.layerInits.push(() => {
    const map = M.map;
    map.addSource("src-score-lo", { type: "geojson", data: EMPTY, tolerance: 0.15, maxzoom: LO_MAXZOOM });
    // over the LINZ lines and modelled channels, under known rivers and predicted runs (they keep their own colours)
    const def = (id, lo) => Object.assign({ id, type: "line", source: lo ? "src-score-lo" : "src-net",
      layout: { visibility: "none", "line-cap": "round", "line-join": "round", "line-sort-key": ["get", "w"] },
      paint: { "line-color": "rgba(0,0,0,0)", "line-width": width, "line-opacity": 0.95 } },
    lo ? { maxzoom: LO_MAXZOOM } : { minzoom: LO_MAXZOOM, filter: ["any", [">=", ["zoom"], 9], [">=", ["get", "w"], W_MID]] });
    M.addLayer(def("score-line-lo", true), "network");
    M.addLayer(def("score-line", false), "network");
    // an area's reaches whose tiles are not loaded (first, middle and last points; j: position in the area's list);
    // moved over the national overview once it is on the map (lift), so its larger rivers do not cover them
    map.addSource("src-score-area-lo", { type: "geojson", data: EMPTY, tolerance: 0.15, maxzoom: LO_MAXZOOM });
    map.addSource("src-score-area", { type: "geojson", data: EMPTY, tolerance: 0.4 });
    M.addLayer(Object.assign(def("score-area-lo", true), { source: "src-score-area-lo" }), "network");
    M.addLayer(Object.assign(def("score-area", false), { source: "src-score-area" }), "network");
    // a tap on a coloured reach selects it, before the LINZ line under it (reaches below the cut are transparent: not a target)
    M.clickable({ layers: LINES, priority: 46, feature: (f, e, hits) => {
      const h = fresh() && (hits || [f]).find((x) => (cur.q[x.properties.j] ?? -1) >= cut());
      return h ? M.reachFeature(h.properties.i, M.ridOf(h.properties.rk)) : null;
    } });
    M.clickable({ layers: AREA_LINES, priority: 46, feature: (f, e, hits) => {
      const L = fresh() ? cur.res?.all : null, h = L && (hits || [f]).find((x) => (L.s[x.properties.j] ?? -1) >= cut());
      if (!h) return null;
      const k = h.properties.j, g = L.regions.find((r) => k >= r.start && k < r.end);
      return g ? M.reachFeature(L.ri[k], g.id) : null;
    } });
  });

  const countFrom = (q, lo) => { let n = 0; for (let i = 0; i < q.length; i++) if (q[i] >= lo) n++; return n; };
  /** Reaches at or above the cut: every reach of the area once its result is in, else the coloured network features. */
  const shownOf = (c, lo) => (c.res ? countFrom(c.res.all.s, lo) : countFrom(c.q, lo));

  /** Each drawn reach's score for the regions on the map, the current model and the run-finder settings (with them
   *  the ranking): the model's scores fetched once per region and model, recomputed when the settings change. */
  async function load() {
    const version = M.view.version, net = M.netData, mid = RF.state.model, p = RF.state.runParams, area = areaKey(), res = areaRes();
    if (!net || (want && want.version === version && want.net === net && want.mid === mid && want.p === p && want.area === area && want.res === res)) return;
    want = { version, net, mid, p, area, res };
    const my = ++token, regions = M.view.regions;
    const models = new Map();
    if (mid) await Promise.all(regions.map(async (R) => { try { models.set(R.id, await RF.data.scores(R.id, mid)); } catch (e) { /* none */ } }));
    if (my !== token || version !== M.view.version || net !== M.netData || mid !== RF.state.model || p !== RF.state.runParams || area !== areaKey()
      || res !== areaRes()) return;
    want = null;
    const rk = RF.runs.rankOf(p, !!mid), srcs = new Map();
    let fallback = !mid;
    regions.forEach((R) => {
      const sc = models.get(R.id), model = sc?.pct?.length === R.segments.g.length ? sc : null;
      if (!model || model.fallback) fallback = true;
      srcs.set(M.rk(R.id), RF.runs.scores(R, { params: p, model, rankBy: rk }));
    });
    // the same scores as before (a settings change that leaves the model's percentiles as they were): keep the array,
    // so nothing is repainted
    const same = cur && cur.net === net && cur.area === area && cur.res === res && cur.srcs.size === srcs.size && [...srcs].every(([k, a]) => cur.srcs.get(k) === a);
    // an area's reaches: with its result, membership and score from its list (the scores its runs were ranked by);
    // before that, the loaded reaches in it
    const tests = area && !res ? new Map(regions.map((R) => [M.rk(R.id), M.area.test(R)])) : null;
    const q = same ? cur.q : net.features.map((f) => {
      if (res) { const k = RF.area.indexOf(res, M.ridOf(f.properties.rk), f.properties.i); return k < 0 ? -1 : res.all.s[k]; }
      if (tests && !tests.get(f.properties.rk)?.(f.properties.i)) return -1;   // outside the area
      const a = srcs.get(f.properties.rk); const v = a ? a[f.properties.i] : 0; return Math.max(0, Math.min(100, Math.round(v || 0)));
    });
    if (res && res.fallback) fallback = true;
    cur = { version, net, mid, p, area, res, rank: rk, fallback, srcs, q };
    cur.shown = shownOf(cur, cut());
    sync(); M.renderTree(); M.renderLegend();
  }

  /** The area sources: every reach in the area's list as a line through its first, middle and last points. */
  function writeArea(res) {
    areaInto = res;
    const L = res?.all, feats = [], lo = [];
    for (let k = 0; L && k < L.n; k++) {
      const o = 6 * k, pts = [[L.xy[o] / 1e5, L.xy[o + 1] / 1e5]];
      for (let m = 1; m < 3; m++) {
        const x = L.xy[o + 2 * m] / 1e5, y = L.xy[o + 2 * m + 1] / 1e5, last = pts[pts.length - 1];
        if (x !== last[0] || y !== last[1]) pts.push([x, y]);
      }
      if (pts.length < 2) pts.push(pts[0]);
      // w to 3 decimals: shorter text for MapLibre's worker (it sends the source as JSON)
      const f = { type: "Feature", properties: { j: k, t: L.tile[k], w: Math.round(L.w[k] * 1000) / 1000 }, geometry: { type: "LineString", coordinates: pts } };
      feats.push(f);
      if (L.w[k] >= W_LO) lo.push(f);
    }
    M.map.getSource("src-score-area")?.setData({ type: "FeatureCollection", features: feats });
    M.map.getSource("src-score-area-lo")?.setData({ type: "FeatureCollection", features: lo });
    hiddenTiles = null; painted.aq = null;
  }
  /** Over the national overview (added after this layer), so the area's larger rivers are not drawn under it. */
  function lift() {
    if (lifted || !M.map.getLayer("ov-line")) return;
    const ids = M.map.getLayersOrder(), before = ids[ids.indexOf("ov-line") + 1];
    AREA_LINES.forEach((id) => M.map.moveLayer(id, before));
    lifted = true;
  }
  /** The area source draws where the tiles are not loaded (the loaded reaches are coloured on the network). */
  function hideLoaded() {
    const ts = RF.data.tiles.loaded().map((r) => r.ti).sort((a, b) => a - b), sig = ts.join(",");
    if (sig === hiddenTiles) return;
    hiddenTiles = sig;
    const base = ["any", [">=", ["zoom"], 9], [">=", ["get", "w"], W_MID]];
    M.map.setFilter("score-area", ts.length ? ["all", base, ["!", ["in", ["get", "t"], ["literal", ts]]]] : base);
  }

  /** The zoomed-out source: the larger modelled channels (the same features, so the same reach index i). */
  function writeLo() {
    const fc = M.netData; loInto = fc;
    M.map.getSource("src-score-lo")?.setData(fc ? { type: "FeatureCollection", features: fc.features.filter((f) => f.properties.w >= W_LO) } : EMPTY);
  }

  /** Colour each reach by its score: one expression, the scores as a literal array by reach index. Repaints only
   *  when the scores, the cut or the colours changed (applyLayers calls this for every layer toggle). */
  function paint() {
    const c = colors(), lo = cut(), sig = `${lo}|${c.join()}|${cur.area}`;
    const ramp = ["interpolate", ["linear"], ["var", "v"], lo, c[0], (lo + 100) / 2, c[1], 100, c[2]];
    // -1: outside the area (transparent, as reaches under the cut)
    const color = (q) => ["let", "v", ["at", ["get", "j"], ["literal", q]], lo > 0 || cur.area ? ["case", ["<", ["var", "v"], lo], "rgba(0,0,0,0)", ramp] : ramp];
    if (painted.q !== cur.q || painted.sig !== sig) {
      LINES.forEach((id) => M.map.setPaintProperty(id, "line-color", color(cur.q)));
      painted.q = cur.q; painted.sig = sig;
    }
    const all = cur.res?.all;
    if (all && (painted.aq !== all || painted.asig !== sig)) {
      const q = Array.from(all.s);
      AREA_LINES.forEach((id) => M.map.setPaintProperty(id, "line-color", color(q)));
      painted.aq = all; painted.asig = sig;
    }
  }

  /** Show the layer when it is on and the scores of this region, model and settings are in (asks for them otherwise). */
  function sync() {
    if (!M.ready || !M.map.getLayer("score-line")) return;
    const on = M.isVisible("score");
    if (on && (M.view.regions.length || areaRes()) && !fresh()) load();
    const show = on && fresh() && !!M.netData, withArea = show && !!cur.res;
    if (show && loInto !== M.netData) writeLo();
    // with an area's list, the zoomed-out layer draws the area's larger reaches from it, loaded or not
    M.vis("score-line", show); M.vis("score-line-lo", show && !withArea);
    if (withArea) { lift(); if (areaInto !== cur.res) writeArea(cur.res); hideLoaded(); }
    else if (areaInto) writeArea(null);   // off, or no area: the area sources let go of their lines
    AREA_LINES.forEach((id) => M.vis(id, withArea));
    if (show) paint();
    M.updateNote("score");
  }

  M.onData(() => { want = null; if (M.isVisible("score")) sync(); });
  RF.on("area", () => { want = null; if (M.ready && M.isVisible("score")) { sync(); M.renderTree(); } });
  const follow = () => { if (M.ready && M.isVisible("score")) { sync(); M.renderLegend(); } };
  RF.on("model", follow);
  RF.on("runs", follow);

  // a reach card says its score while the layer is on
  const reachCard = M.card.reach;
  M.card.reach = (f) => {
    const d = reachCard(f);
    const on = M.isVisible("score") && fresh(), k = on && cur.res ? RF.area.indexOf(cur.res, f.region, f.seg) : -1;
    const a = on && !cur.res ? cur.srcs.get(M.rk(f.region)) : null, v = k >= 0 ? cur.res.all.s[k] : a ? a[f.seg] : null;
    if (v != null && (k >= 0 || M.has(M.Rof(f.region), f.seg))) {
      d.lines.push(el("span", { class: "num", text: `${source()}${rank() === "model" ? " score" : ""} ${fmt.int(Math.round(v))} (${KIND[rank()]})` }));
    }
    return d;
  };

  M.score = { sync, values: () => (fresh() ? cur.q : null) };
})();
