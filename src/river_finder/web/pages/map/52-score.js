/* Reach scores: every modelled reach coloured by its score under the ranking in use (RF.runs.rankOf: the current
   model's national percentile from the per-model score files the predicted runs use, by default; or the weighted
   score, the similarity to known runs or the user's feature weights: RF.runs.scores), red (low) through amber to
   green (high) from the score tokens. Off by default; "From" hides the lower reaches and stretches the ramp over the rest.
   Drawn from the modelled-channel features (M.netData, source src-net: one per loaded reach, property j = its position)
   with the scores handed to MapLibre as one literal array read by ["at", ["get", "j"], …]: a model or ranking switch only
   repaints, and no feature is built or re-sent per reach. Below zoom 8 a source of the larger rivers (from 30 km², as
   the rain layer) stands in, because the tiler drops reaches shorter than its tolerance at region scale.
   Owner: map agent. */
(() => {
  "use strict";
  const RF = window.RF, M = RF.mapkit, { el, fmt } = RF.util;
  const EMPTY = { type: "FeatureCollection", features: [] };
  const CUTS = [0, 50, 70, 90];
  const LO_MAXZOOM = 8, W_LO = 0.422, W_MID = 0.258;   // w = log10(km²) / 3.5: 30 km² below zoom 8, 8 km² below zoom 9
  const LINES = ["score-line-lo", "score-line"];
  M.prefs.score = Object.assign({ min: 0 }, M.prefs.score || {});
  if (!CUTS.includes(M.prefs.score.min)) M.prefs.score.min = 0;
  const cut = () => M.prefs.score.min;

  // cur: {version (M.view.version), mid, p (run params), rank, fallback, srcs (the score arrays it came from, per region),
  // q: per-feature score 0-100 (integers, in the order of M.netData), shown: reaches at or above the cut}
  let cur = null;
  let token = 0, want = null;  // the (view, model, params) being loaded
  let loInto = null;           // the M.netData written into the zoomed-out source
  let painted = { q: null, sig: "" };

  // with an area (46-area.js) only its reaches are coloured: the others are transparent (and not a tap target)
  const areaKey = () => (M.area?.active?.() ? RF.area.key(RF.state.area) : "");
  const fresh = () => !!cur && cur.version === M.view.version && cur.net === M.netData && cur.mid === RF.state.model && cur.p === RF.state.runParams
    && cur.area === areaKey();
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
    if (fresh()) cur.shown = countFrom(cur.q, v);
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
    // a tap on a coloured reach selects it, before the LINZ line under it (reaches below the cut are transparent: not a target)
    M.clickable({ layers: LINES, priority: 46, feature: (f, e, hits) => {
      const h = fresh() && (hits || [f]).find((x) => (cur.q[x.properties.j] ?? -1) >= cut());
      return h ? M.reachFeature(h.properties.i, M.ridOf(h.properties.rk)) : null;
    } });
  });

  const countFrom = (q, lo) => { let n = 0; for (let i = 0; i < q.length; i++) if (q[i] >= lo) n++; return n; };

  /** Each drawn reach's score for the regions on the map, the current model and the run-finder settings (with them
   *  the ranking): the model's scores fetched once per region and model, recomputed when the settings change. */
  async function load() {
    const version = M.view.version, net = M.netData, mid = RF.state.model, p = RF.state.runParams, area = areaKey();
    if (!net || (want && want.version === version && want.net === net && want.mid === mid && want.p === p && want.area === area)) return;
    want = { version, net, mid, p, area };
    const my = ++token, regions = M.view.regions;
    const models = new Map();
    if (mid) await Promise.all(regions.map(async (R) => { try { models.set(R.id, await RF.data.scores(R.id, mid)); } catch (e) { /* none */ } }));
    if (my !== token || version !== M.view.version || net !== M.netData || mid !== RF.state.model || p !== RF.state.runParams || area !== areaKey()) return;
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
    const same = cur && cur.net === net && cur.area === area && cur.srcs.size === srcs.size && [...srcs].every(([k, a]) => cur.srcs.get(k) === a);
    const tests = area ? new Map(regions.map((R) => [M.rk(R.id), M.area.test(R)])) : null;
    const q = same ? cur.q : net.features.map((f) => {
      if (tests && !tests.get(f.properties.rk)?.(f.properties.i)) return -1;   // outside the area
      const a = srcs.get(f.properties.rk); const v = a ? a[f.properties.i] : 0; return Math.max(0, Math.min(100, Math.round(v || 0)));
    });
    cur = { version, net, mid, p, area, rank: rk, fallback, srcs, q, shown: countFrom(q, cut()) };
    sync(); M.renderTree(); M.renderLegend();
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
    if (painted.q === cur.q && painted.sig === sig) return;
    const ramp = ["interpolate", ["linear"], ["var", "v"], lo, c[0], (lo + 100) / 2, c[1], 100, c[2]];
    // -1: outside the area (transparent, as reaches under the cut)
    const color = ["let", "v", ["at", ["get", "j"], ["literal", cur.q]], lo > 0 || cur.area ? ["case", ["<", ["var", "v"], lo], "rgba(0,0,0,0)", ramp] : ramp];
    LINES.forEach((id) => M.map.setPaintProperty(id, "line-color", color));
    painted = { q: cur.q, sig };
  }

  /** Show the layer when it is on and the scores of this region, model and settings are in (asks for them otherwise). */
  function sync() {
    if (!M.ready || !M.map.getLayer("score-line")) return;
    const on = M.isVisible("score");
    if (on && M.view.regions.length && !fresh()) load();
    const show = on && fresh() && !!M.netData;
    if (show && loInto !== M.netData) writeLo();
    LINES.forEach((id) => M.vis(id, show));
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
    const a = M.isVisible("score") && fresh() ? cur.srcs.get(M.rk(f.region)) : null, v = a ? a[f.seg] : null;
    if (v != null && M.has(M.Rof(f.region), f.seg)) {
      d.lines.push(el("span", { class: "num", text: `${source()}${rank() === "model" ? " score" : ""} ${fmt.int(Math.round(v))} (${KIND[rank()]})` }));
    }
    return d;
  };

  M.score = { sync, values: () => (fresh() ? cur.q : null) };
})();
