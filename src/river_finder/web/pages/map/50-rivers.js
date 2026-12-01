/* River layers: known rivers (guide sections, by grade and by source), predicted runs (ranked as the Models page
   sets: the current model by default, red low to green high; by Pareto layer the frontier is green; the frontier is
   outlined), the river network (grey/white) and river names along the lines.
   Owner: map agent. */
(() => {
  "use strict";
  const RF = window.RF, M = RF.mapkit, { el, fmt } = RF.util;
  const EMPTY = { type: "FeatureCollection", features: [] };
  const GRADES = [2, 3, 4, 5, 6];
  const SOURCES = [
    ["riverguide", "NZ RiverGuide", "https://www.riverguide.co.nz/"],
    ["packrafting", "packraftingtrips.nz", "https://www.packraftingtrips.nz/"],
    ["other", "Other guides and reports", null],
    ["local", "Local knowledge", null],
  ];
  const ROMAN = { 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI" };
  // Colour by the section's stated grade (gnum), not its hardest rapid.
  M.gradeBin = (sec) => { const g = sec.gnum ?? sec.gmin ?? sec.gmax; return g == null ? 0 : Math.max(2, Math.min(6, Math.floor(g + 1e-6))); };
  M.gradeColor = (bin) => bin ? M.colorOf(`known-g${bin}`) : M.colorOf("known-g0");
  let runs = [], runToken = 0, scored = null; // scored: {models: Map(region id -> scores)} the predicted runs were found with
  /** Every known section drawn: [{R (region id), i (index in its region's list), sec}]: all of them on the site (the
   *  tile index), the open region's on the artifact. */
  M.sectionsDrawn = () => {
    if (M.tiled) {
      const ix = RF.data.tiles.info(); if (!ix) return [];
      return Object.entries(ix.sections || {}).flatMap(([rid, list]) => list.map((sec, i) => ({ rid, i, sec })));
    }
    return (M.R?.sections || []).map((sec, i) => ({ rid: M.R.id, i, sec }));
  };
  const secCount = (fn) => M.sectionsDrawn().filter(({ sec }) => fn(sec)).length;

  /**
   * A known section's reaches (sec.m) and the reaches bridged between its pieces (sec.gap: flatter or smaller
   * reaches on its path, not part of the section; webdata.py). line: both, so pieces are drawn and counted as one
   * line down the river; gapKm: the bridged length. Indices outside the region's reaches are dropped.
   */
  M.sectionLine = (S, sec) => {
    const n = S.d.length, members = (sec.m || []).filter((i) => i >= 0 && i < n), own = new Set(members);
    const gap = [...new Set(sec.gap || [])].filter((i) => i >= 0 && i < n && !own.has(i));
    return { members, gap, line: gap.length ? members.concat(gap) : members, gapKm: gap.reduce((t, i) => t + S.len[i], 0) / 1000 };
  };
  /** "Approximate: placed by river name, 1 of 3 pieces kept, 2.4 km left out (...)" for a section whose name match
   *  was cut to one path (sec.dropped = {pieces, branches, km}); "" when nothing was left out. */
  M.approxText = (sec) => {
    const d = sec?.dropped; if (!d) return "";
    const kept = [d.pieces ? `1 of ${d.pieces + 1} pieces` : "", d.branches ? `1 of ${d.branches + 1} branches` : ""].filter(Boolean).join(" and ");
    const why = [d.pieces ? `${d.pieces > 1 ? "stretches" : "a stretch"} with the same name that ${d.pieces > 1 ? "do" : "does"} not join this one` : "",
      d.branches ? `${d.branches > 1 ? "other forks" : "another fork"} with the name` : ""].filter(Boolean).join("; ");
    return `Approximate: placed by river name, ${kept || "one path"} kept, ${(+d.km || 0).toFixed(1)} km left out${why ? ` (${why})` : ""}.`;
  };

  // ---------- layer tree ----------
  M.defineGroup({ id: "rivers", label: "Rivers" });
  M.defineGroup({ id: "known", parent: "rivers", label: "Known rivers", note: "Sections in the guides (dashed: the reaches between the pieces of one)" });
  M.defineGroup({ id: "known-grade", parent: "known", label: "By grade" });
  GRADES.forEach((g) => M.defineLayer({ id: `known-g${g}`, parent: "known-grade", label: `Grade ${ROMAN[g]}`, defaultOn: true,
    colors: [{ key: "c", token: `--grade-${g}` }], legend: `Known river, grade ${ROMAN[g]}`,
    count: () => secCount((s) => M.gradeBin(s) === g), apply: applyKnown }));
  M.defineLayer({ id: "known-g0", parent: "known-grade", label: "Grade not recorded", defaultOn: true,
    colors: [{ key: "c", token: "--muted" }], legend: "Known river, grade not recorded",
    count: () => secCount((s) => !M.gradeBin(s)), apply: applyKnown });
  M.defineGroup({ id: "known-src", parent: "known", label: "By source" });
  SOURCES.forEach(([k, label, link]) => M.defineLayer({ id: `known-src-${k}`, parent: "known-src", label, link, defaultOn: true, swatch: "none",
    count: () => secCount((s) => s.src === k), apply: applyKnown }));

  // the ranking in use (Models page: RF.runs.rankOf), for the note and the legend
  const ranking = () => RF.runs.rankOf(RF.state.runParams, !!RF.state.model);
  const PRED_NOTE = { pareto: "Ranked by Pareto layer: green is the frontier, red the deepest layer", wsum: "Ranked by the weighted score, red (low) to green (high)",
    sig: "Ranked by similarity to known runs, red (low) to green (high)", comp: "Ranked by your feature weights, red (low) to green (high)" };
  const predNote = () => (M.area?.active() ? "In the area, whole, ranked within it. " : "") + (PRED_NOTE[ranking()] || "Current model, red (low) to green (high)");
  M.defineLayer({ id: "pred", parent: "rivers", label: "Predicted runs", note: predNote, defaultOn: true,
    colors: [{ key: "lo", token: "--score-lo", label: "low score" }, { key: "mid", token: "--score-mid", label: "middle" }, { key: "hi", token: "--score-hi", label: "high score" }],
    legend: "Predicted run: low to high score", count: () => runs.filter((r) => r.status !== "listed").length, apply: applyPred });
  M.defineLayer({ id: "pred-listed", parent: "pred", label: "Include runs already in the guides", defaultOn: false, swatch: "none",
    count: () => runs.filter((r) => r.status === "listed").length, apply: applyPred });
  M.defineLayer({ id: "pred-front", parent: "pred", label: "Outline the Pareto frontier", defaultOn: true,
    note: "Runs that no other run beats on flood flow, gradient and height-to-area at once",
    colors: [{ key: "c", token: "--fg", label: "outline" }], legend: "Pareto frontier: no other run beats it on flood, gradient and height-to-area",
    legendKey: () => el("span", { class: "map-key map-key--front", style: `--sw:${M.colorOf("pred-front")}` }),
    count: () => runs.filter((r) => r.layer === 1 && (r.status !== "listed" || M.isVisible("pred-listed"))).length, apply: applyPred });

  M.defineLayer({ id: "linz", parent: "rivers", label: "LINZ rivers", note: "NZ Topo50 river lines with LINZ names (not unnamed headwaters under 2 km²)", defaultOn: true,
    link: "https://data.linz.govt.nz/layer/103632-nz-river-name-lines-pilot/",
    colors: [{ key: "c", token: "--river-linz" }], legend: "LINZ river (NZ River Name Lines)", count: () => M.linzFeats?.length ?? null, apply: applyLinz });
  M.defineLayer({ id: "net", parent: "rivers", label: "Modelled channels", note: "From the LINZ elevation model (shown when LINZ lines are missing)", defaultOn: false,
    colors: [{ key: "c", token: "--muted" }], legend: "Modelled channel (LINZ DEM)", count: () => (M.netData ? M.netData.features.length : null), apply: applyNet });
  M.defineLayer({ id: "names", parent: "rivers", label: "River names", note: "From zoom 11", defaultOn: true, swatch: "none", apply: applyNames });

  // ---------- map layers ----------
  // "zoom" must be the input of a top-level interpolate, so extra width goes into each stop.
  const width = (base, add = 0) => ["interpolate", ["linear"], ["zoom"], 7, base * 0.45 + add, 10, base * 0.8 + add, 13, base * 1.3 + add, 16, base * 2.2 + add];
  const byScore = ["+", 0.6, ["*", 0.6, ["get", "t"]]];
  const predWidth = (add = 0) => ["interpolate", ["linear"], ["zoom"], 8, ["+", add, ["*", 2, byScore]], 13, ["+", add, ["*", 4, byScore]], 16, ["+", add, ["*", 7, byScore]]];
  const casing = () => (M.isDark() ? "#0b0f0d" : "#ffffff");
  M.casing = casing;

  M.layerInits = M.layerInits || [];
  M.layerInits.push(() => {
    const map = M.map;
    ["net", "linz", "known", "pred", "names"].forEach((id) => map.addSource(`src-${id}`, { type: "geojson", data: EMPTY, tolerance: 0.4,
      ...(id === "linz" ? { attribution: RF.credits.map.linzRivers } : {}) }));
    M.addLayer({ id: "linz-line", type: "line", source: "src-linz", layout: { "line-cap": "round", "line-join": "round" },
      paint: { "line-color": "#888", "line-opacity": 0.95,
        "line-width": ["interpolate", ["linear"], ["zoom"], 8, ["case", ["get", "named"], 1.1, 0.5], 12, ["case", ["get", "named"], 2, 1], 16, ["case", ["get", "named"], 4, 2]] } }, "network");
    M.addLayer({ id: "net-line", type: "line", source: "src-net", layout: { "line-cap": "round", "line-join": "round" },
      paint: { "line-color": "#888", "line-width": ["interpolate", ["linear"], ["zoom"], 8, ["interpolate", ["linear"], ["get", "w"], 0, 0.4, 1, 1.6], 14, ["interpolate", ["linear"], ["get", "w"], 0, 1, 1, 4]], "line-opacity": 0.9 } }, "network");
    // the Pareto frontier: an outline round the casing of frontier runs
    M.addLayer({ id: "pred-front", type: "line", source: "src-pred", layout: { "line-cap": "round", "line-join": "round" },
      paint: { "line-color": "#888", "line-width": predWidth(5), "line-opacity": 0.95 } }, "rivers");
    M.addLayer({ id: "pred-casing", type: "line", source: "src-pred", layout: { "line-cap": "round", "line-join": "round" },
      paint: { "line-color": casing(), "line-width": predWidth(2), "line-opacity": 0.85 } }, "rivers");
    M.addLayer({ id: "pred-line", type: "line", source: "src-pred", layout: { "line-cap": "round", "line-join": "round" },
      paint: { "line-color": "#888", "line-width": predWidth() } }, "rivers");
    // the reaches bridged between the pieces of a section (sec.gap): dashed and thinner, under the sections
    M.addLayer({ id: "known-gap-casing", type: "line", source: "src-known", filter: ["==", ["get", "gap"], 1], layout: { "line-cap": "butt", "line-join": "round" },
      paint: { "line-color": casing(), "line-width": width(2.2, 2), "line-opacity": 0.9 } }, "rivers");
    M.addLayer({ id: "known-gap", type: "line", source: "src-known", filter: ["==", ["get", "gap"], 1], layout: { "line-cap": "butt", "line-join": "round" },
      paint: { "line-color": "#888", "line-width": width(2.2), "line-dasharray": [2, 1.5] } }, "rivers");
    M.addLayer({ id: "known-casing", type: "line", source: "src-known", layout: { "line-cap": "round", "line-join": "round" },
      paint: { "line-color": casing(), "line-width": width(4, 2.5), "line-opacity": 0.9 } }, "rivers");
    M.addLayer({ id: "known-line", type: "line", source: "src-known", layout: { "line-cap": "round", "line-join": "round" },
      paint: { "line-color": "#888", "line-width": width(4) } }, "rivers");
    M.addLayer({ id: "names-label", type: "symbol", source: "src-names", minzoom: 11,
      layout: { "symbol-placement": "line", "text-field": ["get", "n"], "text-font": M.FONT_WATER, "text-size": ["interpolate", ["linear"], ["zoom"], 11, 11, 15, 14],
        "symbol-spacing": 350, "text-max-angle": 50, "text-padding": 4, "text-letter-spacing": 0.03, "text-offset": [0, -0.8] },
      paint: { "text-color": "#1f5fa8", "text-halo-color": "#fff", "text-halo-width": 1.6 } }, "labels");
    M.onTheme(() => {
      ["pred-casing", "known-casing", "known-gap-casing"].forEach((l) => map.getLayer(l) && map.setPaintProperty(l, "line-color", casing()));
      if (map.getLayer("names-label")) {
        map.setPaintProperty("names-label", "text-color", M.isDark() ? "#9cc4f2" : "#1f5fa8");
        map.setPaintProperty("names-label", "text-halo-color", M.isDark() ? "#111513" : "#ffffff");
      }
    });
    if (M.isDark()) { map.setPaintProperty("names-label", "text-color", "#9cc4f2"); map.setPaintProperty("names-label", "text-halo-color", "#111513"); }
    // On the LINZ aerial photos the river lines fade from zoom 13, so the channel shows through them (still a guide).
    const OPACITY = { "linz-line": 0.95, "net-line": 0.9, "pred-front": 0.95, "pred-casing": 0.85, "pred-line": 1, "known-casing": 0.9, "known-line": 1, "known-gap-casing": 0.9, "known-gap": 1 };
    const fade = (use) => Object.entries(OPACITY).forEach(([l, o]) => map.getLayer(l) && map.setPaintProperty(l, "line-opacity",
      use === "linz-aerial" ? ["interpolate", ["linear"], ["zoom"], M.AERIAL_MIN_ZOOM, o, 16, +(o * 0.3).toFixed(2)] : o));
    M.onBasemap(fade);
    fade(document.querySelector(".map-root")?.dataset.basemap);

    M.clickable({ layers: ["known-line", "known-casing", "known-gap", "known-gap-casing"], priority: 90, feature: (f) => sectionFeature(M.ridOf(f.properties.rk), f.properties.i) });
    M.clickable({ layers: ["pred-line", "pred-casing", "pred-front"], priority: 80, feature: (f) => runs[f.properties.i] || null });
    M.clickable({ layers: ["net-line"], priority: 40, feature: (f) => reachFeature(f.properties.i, M.ridOf(f.properties.rk)) });
    M.clickable({ layers: ["linz-line"], priority: 45, feature: (f, e) => linzFeature(f, e) });
  });

  // ---------- data: the regions on the map (M.view.regions; M.onData) ----------
  const multi = (S, members) => ({ type: "MultiLineString", coordinates: RF.runs.chains(S, members) });
  const smoothAll = (ls) => ls.map((c) => RF.runs.smooth(c));

  // Each section's reaches (gap 0), then the reaches bridged between its pieces (gap 1, drawn dashed). Site: every
  // section of the country from its own lines (the tile index); artifact: the open region's, from its reaches.
  function buildKnown() {
    const feats = [];
    M.sectionsDrawn().forEach(({ rid, i, sec }) => {
      const props = { rk: M.rk(rid), i, g: M.gradeBin(sec), src: sec.src };
      let line, gap;
      if (sec.l) { line = smoothAll(RF.data.tiles.lines(sec, "l")); gap = smoothAll(RF.data.tiles.lines(sec, "gl")); }
      else {
        const S = M.Rof(rid)?.segments; if (!S) return;
        const L = M.sectionLine(S, sec);
        line = multi(S, L.members).coordinates; gap = L.gap.length ? multi(S, L.gap).coordinates : [];
      }
      if (line.length) feats.push({ type: "Feature", properties: Object.assign({ gap: 0 }, props), geometry: { type: "MultiLineString", coordinates: line } });
      if (gap.length) feats.push({ type: "Feature", properties: Object.assign({ gap: 1 }, props), geometry: { type: "MultiLineString", coordinates: gap } });
    });
    return { type: "FeatureCollection", features: feats };
  }

  /** One feature per loaded reach of every region on the map: rk (region), i (reach), j (position: the score and rain
   *  layers index arrays by it), w (width 0..1 from the catchment area on a log scale, 1 km² to about 3000 km²). */
  function buildNet() {
    const feats = [];
    M.view.regions.forEach((R) => {
      const S = R.segments, rk = M.rk(R.id);
      for (const i of M.reaches(R)) {
        feats.push({ type: "Feature", properties: { rk, i, j: feats.length, w: Math.min(1, Math.max(0, Math.log10(Math.max(S.a[i], 1)) / 3.5)) },
          geometry: { type: "LineString", coordinates: S.c[i] } });
      }
    });
    return { type: "FeatureCollection", features: feats };
  }

  // Moving average (half-window k): the D8 staircase bends too sharply for labels to follow it.
  function smooth(c, k) {
    if (c.length < 2 * k + 2) return c;
    const out = [c[0]];
    for (let i = 1; i < c.length - 1; i++) {
      const a = Math.max(0, i - k), b = Math.min(c.length - 1, i + k);
      let x = 0, y = 0; for (let j = a; j <= b; j++) { x += c[j][0]; y += c[j][1]; }
      if (i % 2 === 0) out.push([x / (b - a + 1), y / (b - a + 1)]);
    }
    out.push(c[c.length - 1]);
    return out;
  }

  // Named rivers as long lines: chain reaches downstream while the name stays the same, so labels fit (a region with
  // no LINZ file: the 5 m reference areas on the artifact).
  function buildNames(R) {
    const S = R.segments; if (!S) return EMPTY;
    const n = S.c.length, name = (i) => (S.r[i] >= 0 ? S.rivers[S.r[i]] : ""), feats = [];
    for (let i = 0; i < n; i++) {
      const nm = name(i); if (!nm) continue;
      const up = S.u[i];
      if (up >= 0 && name(up) === nm && S.d[up] === i) continue; // not the top of a chain
      const coords = []; let cur = i, guard = 0;
      while (cur >= 0 && name(cur) === nm && guard++ < 5000) {
        S.c[cur].forEach((p, k) => { if (k === 0 && coords.length) return; coords.push(p); });
        const d = S.d[cur];
        if (d < 0 || S.u[d] !== cur) break;
        cur = d;
      }
      if (coords.length > 1) feats.push({ type: "Feature", properties: { n: nm }, geometry: { type: "LineString", coordinates: smooth(coords, 6) } });
    }
    return { type: "FeatureCollection", features: feats };
  }

  /** The current model's scores for each region on the map (the partial regions' come with their tiles). */
  async function modelScores(regions) {
    const out = new Map();
    if (!RF.state.model) return out;
    await Promise.all(regions.map(async (R) => { try { out.set(R.id, await RF.data.scores(R.id, RF.state.model)); } catch (e) { /* none */ } }));
    return out;
  }

  let drawn = null; // {list, pareto}: the runs on the map (an area's list is drawn once, not again with every tile)
  async function buildPred() {
    const my = ++runToken, regions = M.view.regions, version = M.view.version;
    // an area (46-area.js, core/area.js): its whole runs, ranked within it, drawn from their own lines at every zoom
    if (M.area?.active()) {
      const res = M.area.result();
      runs = res ? res.runs : [];
      // the section cards' numbers: the view's scores, as without an area (sync: they come with the tiles)
      scored = { models: new Map(RF.state.model ? regions.map((R) => [R.id, RF.data.scoresOf(R, RF.state.model)]) : []), version };
      drawPred(runs);
      return;
    }
    const models = await modelScores(regions);
    if (my !== runToken || version !== M.view.version || M.area?.active()) return;
    runs = RF.runs.findMany(regions, { models });
    scored = { models, version };
    drawPred(runs);
  }
  /** Draw a list of runs: colour (t, 0..1) by Pareto layer when ranking by it (the frontier green), else by score among
   *  them. */
  function drawPred(list) {
    const pareto = ranking() === "pareto";
    M.nodes.get("pred").legend = pareto ? "Predicted run: deepest Pareto layer to the frontier" : "Predicted run: low to high score";
    if (!(drawn && drawn.list === list && drawn.pareto === pareto)) {
      const deepest = Math.max(1, ...list.map((r) => r.layer));
      const sc = list.map((r) => r.score), lo = Math.min(...sc), hi = Math.max(...sc);
      const t = (r) => (pareto ? (deepest > 1 ? 1 - (r.layer - 1) / (deepest - 1) : 1) : hi > lo ? (r.score - lo) / (hi - lo) : 1);
      // coordinates to 1e-6° (0.1 m): MapLibre sends the source to its worker as JSON text, and the smoothed lines' full
      // doubles would make that text twice as long (an area's runs: Canterbury's hold about a million points)
      const r6 = (v) => Math.round(v * 1e6) / 1e6;
      M.map.getSource("src-pred")?.setData({ type: "FeatureCollection", features: list.map((r, i) => {
        const line = r.path || RF.runs.path(M.Rof(r.region).segments, r.members);
        return { type: "Feature", properties: { i, t: t(r), listed: r.status === "listed" ? 1 : 0, front: r.layer === 1 ? 1 : 0 },
          geometry: { type: "LineString", coordinates: line.map((p) => [r6(p[0]), r6(p[1])]) } };
      }) });
      drawn = { list, pareto };
    }
    applyPred(); M.renderTree(); M.renderLegend(); M.refreshCard("section"); M.refreshCard("run");
  }
  M.runs = () => runs;

  // LINZ river lines (river_finder.linz): <id>_linz.json = {names, types, q, lines: [[type, name | -1, section id, flat]]}.
  // flat: integer lon/lat steps of q degrees, each point relative to the one before (the first to 0, 0);
  // files without q hold plain lon/lat. Unnamed headwater lines under 2 km² are left out of the file.
  // Site: the lines come with the tiles (river_finder.webtiles: clipped at the tile edge, already turned downstream,
  // with [.., lid, dir] where lid = [region, line] joins the pieces of one line); artifact: the open region's file.
  M.linz = null;      // {types} once LINZ lines are on the map
  M.linzFeats = null; // the line features drawn
  const linzLine = (L, ln) => {
    const [t, n, sid, flat] = ln, q = L.q || 0, c = [];
    if (q) for (let j = 0, x = 0, y = 0; j < flat.length; j += 2) { x += flat[j]; y += flat[j + 1]; c.push([x * q, y * q]); }
    else for (let j = 0; j < flat.length; j += 2) c.push([flat[j], flat[j + 1]]);
    return { t, n: n >= 0 ? L.names[n] : "", sid, c };
  };
  function showLinz(feats, types, names) {
    M.linzFeats = feats;
    M.linz = feats.length || types ? { types: types || ["river_cl", "canal_cl"] } : null;
    M.map.getSource("src-linz").setData({ type: "FeatureCollection", features: feats });
    // labels: LINZ names (their lines are smooth Topo50 centrelines); REC2 chains when there is no LINZ file
    M.map.getSource("src-names").setData(names || { type: "FeatureCollection", features: feats.filter((f) => f.properties.named).map((f) => ({ type: "Feature", properties: { n: f.properties.n }, geometry: f.geometry })) });
    applyLinz(); applyNet(M.isVisible("net"), (k) => M.colorOf("net", k)); M.renderTree();
  }
  function tileLinz() {
    const feats = [];
    RF.data.tiles.loaded().forEach((rec) => {
      const L = rec.linz; if (!L?.lines) return;
      L.lines.forEach((ln) => {
        const { t, n, sid, c } = linzLine(L, ln);
        if (c.length < 2) return;
        feats.push({ type: "Feature", properties: { i: feats.length, t, n, named: !!n, sid, lid: (ln[4] || []).join(":"), dir: ln[5] ? 1 : 0 },
          geometry: { type: "LineString", coordinates: c } });
      });
    });
    showLinz(feats, ["river_cl", "canal_cl"]);
  }
  async function loadLinz(R) {
    let L = null;
    try { const r = await fetch(`${R.id}_linz.json`); if (r.ok) L = await r.json(); } catch (e) { L = null; }
    if (M.R !== R) return;
    const feats = (L?.lines || []).map((ln, i) => {
      const { t, n, sid, c } = linzLine(L, ln);
      return { type: "Feature", properties: { i, t, n, named: !!n, sid, lid: String(i) }, geometry: { type: "LineString", coordinates: c } };
    });
    showLinz(feats, L?.types, L ? null : buildNames(R));
    if (!L) M.linz = null;
    M.linzFile = L;
    M.flow?.orientLinz(); // 55-flow.js: turn the lines to run downstream
  }

  let linzOf = null; // the artifact region whose LINZ file is drawn
  M.onData(() => {
    if (!M.map.getSource("src-known")) return;
    if (!M.tiled) M.map.getSource("src-known").setData(buildKnown()); // the site's are national, drawn once
    M.netData = buildNet(); // 57-rain.js adds the rain of each reach to these features
    M.map.getSource("src-net").setData(M.netData);
    if (M.tiled) tileLinz();
    else if (M.R && linzOf !== M.R) { linzOf = M.R; M.linzFeats = null; M.linz = null; showLinz([], null, EMPTY); loadLinz(M.R); }
    buildPred();
  });
  M.onIndex(() => { M.map.getSource("src-known")?.setData(buildKnown()); applyKnown(); M.renderTree(); });
  RF.on("model", () => { if (M.ready) buildPred(); });
  RF.on("runs", () => { if (M.ready) buildPred(); });

  // ---------- styling (visibility, colours, filters) ----------
  function applyKnown() {
    if (!M.ready || !M.map.getLayer("known-line")) return;
    const bins = [0, ...GRADES].filter((g) => M.isVisible(`known-g${g}`));
    const srcs = SOURCES.map(([k]) => k).filter((k) => M.isVisible(`known-src-${k}`));
    const filter = (gap) => ["all", ["in", ["get", "g"], ["literal", bins]], ["in", ["get", "src"], ["literal", srcs]], ["==", ["get", "gap"], gap]];
    const color = ["match", ["get", "g"], ...GRADES.flatMap((g) => [g, M.gradeColor(g)]), M.gradeColor(0)];
    const on = M.isVisible("known") && bins.length > 0 && srcs.length > 0;
    ["known-line", "known-casing"].forEach((l) => { M.map.setFilter(l, filter(0)); M.vis(l, on); });
    ["known-gap", "known-gap-casing"].forEach((l) => { M.map.setFilter(l, filter(1)); M.vis(l, on); });
    M.map.setPaintProperty("known-line", "line-color", color);
    M.map.setPaintProperty("known-gap", "line-color", color);
    M.flow?.sync();
  }
  function applyPred() {
    if (!M.ready || !M.map.getLayer("pred-line")) return;
    const on = M.isVisible("pred"), listed = M.isVisible("pred-listed");
    const f = listed ? ["all"] : ["==", ["get", "listed"], 0];
    ["pred-line", "pred-casing"].forEach((l) => { M.map.setFilter(l, f); M.vis(l, on); });
    M.map.setFilter("pred-front", ["all", f, ["==", ["get", "front"], 1]]);
    M.vis("pred-front", on && M.isVisible("pred-front"));
    M.map.setPaintProperty("pred-front", "line-color", M.colorOf("pred-front"));
    M.map.setPaintProperty("pred-line", "line-color", ["interpolate", ["linear"], ["get", "t"], 0, M.colorOf("pred", "lo"), 0.5, M.colorOf("pred", "mid"), 1, M.colorOf("pred", "hi")]);
    M.flow?.sync();
  }
  function applyNet(on, colorOf) {
    if (!M.ready || !M.map.getLayer("net-line")) return;
    // stand in for the LINZ lines where a region has none (no LDS key at build time)
    M.vis("net-line", on || (M.isVisible("linz") && !M.linz && !!M.netData?.features.length));
    M.map.setPaintProperty("net-line", "line-color", on ? colorOf("c") : M.colorOf("linz"));
    M.flow?.sync();
  }
  function applyLinz() {
    if (!M.ready || !M.map.getLayer("linz-line")) return;
    M.vis("linz-line", M.isVisible("linz"));
    M.map.setPaintProperty("linz-line", "line-color", M.colorOf("linz"));
    M.flow?.sync();
  }
  function applyNames(on) { if (M.ready) M.vis("names-label", on); }

  // ---------- feature references, cards ----------
  const sectionsOf = (rid) => (M.tiled ? RF.data.tiles.info()?.sections?.[rid] : M.R?.id === rid ? M.R.sections : M.Rof(rid)?.sections) || [];
  function sectionFeature(rid, i) {
    const sec = sectionsOf(rid)[i]; if (!sec) return null;
    return { kind: "section", region: rid, id: sec.id, name: sec.river, section: sec.section, grade: sec.grade, src: sec.src, members: sec.m, sec };
  }
  /** The section with this id in a region (a card shown again after the data changed). */
  M.sectionFeatureById = (rid, id) => { const i = sectionsOf(rid).findIndex((s) => s.id === id); return i >= 0 ? sectionFeature(rid, i) : null; };
  /** The modelled reach nearest a point (within maxM metres) among the loaded reaches of R, or -1. */
  function nearestReach(S, lon, lat, maxM = 300, idx = null) {
    const k = Math.cos(lat * Math.PI / 180), lim = (maxM / 111200) ** 2;
    let best = lim, bi = -1;
    const look = (i) => {
      const c = S.c[i]; if (!c) return;
      for (let j = 0; j < c.length; j++) {
        const dx = (c[j][0] - lon) * k, dy = c[j][1] - lat, d = dx * dx + dy * dy;
        if (d < best) { best = d; bi = i; }
      }
    };
    if (idx) for (const i of idx) look(i); else for (let i = 0; i < S.c.length; i++) look(i);
    return bi;
  }
  M.nearestReach = nearestReach;
  /** The loaded reach nearest a point over every region on the map: {R, seg} or null. */
  M.nearestReachAll = (lon, lat, maxM = 300) => {
    let out = null, bestD = Infinity;
    M.view.regions.forEach((R) => {
      const [[la0, lo0], [la1, lo1]] = R.bounds; if (lat < la0 - 0.01 || lat > la1 + 0.01 || lon < lo0 - 0.01 || lon > lo1 + 0.01) return;
      const seg = nearestReach(R.segments, lon, lat, maxM, M.reaches(R));
      if (seg < 0) return;
      const k = Math.cos(lat * Math.PI / 180), d = Math.min(...R.segments.c[seg].map((p) => ((p[0] - lon) * k) ** 2 + (p[1] - lat) ** 2));
      if (d < bestD) { bestD = d; out = { R, seg }; }
    });
    return out;
  };
  const LINZ_TYPE = { river_cl: "river", canal_cl: "canal" };
  function linzFeature(f, e) {
    const p = f.properties, type = LINZ_TYPE[M.linz?.types?.[p.t]] || "river";
    // the whole LINZ line (rendered features are clipped to map tiles; on the site its pieces in every loaded tile)
    const pieces = (M.linzFeats || []).filter((x) => x.properties.lid === p.lid && p.lid !== "");
    const geometry = pieces.length > 1 ? { type: "MultiLineString", coordinates: pieces.map((x) => x.geometry.coordinates) }
      : pieces[0]?.geometry || M.linzFeats?.[p.i]?.geometry || f.geometry;
    const linz = { name: p.n || "", sid: p.sid, type };
    const near = M.nearestReachAll(e.lngLat.lng, e.lngLat.lat);
    if (near) {
      const S = near.R.segments, seg = near.seg;
      const name = p.n || (S.r[seg] >= 0 ? S.rivers[S.r[seg]] : `Unnamed ${type}`);
      return { kind: "reach", region: near.R.id, id: `${near.R.id}:reach:${seg}`, seg, name, linz, geometry };
    }
    const a = M.areaAt(e.lngLat);
    return { kind: "linz-river", region: a?.region || M.R?.id || M.focus?.id || null, id: `linz:${p.sid}`, name: p.n || `Unnamed ${type}`, linz,
      lat: e.lngLat.lat, lon: e.lngLat.lng, geometry, km2: a ? Math.max(a.km2, a.channel?.km2 || 0) : null };
  }

  function reachFeature(i, rid = M.R?.id) {
    const S = M.Rof(rid)?.segments; if (!S) return null;
    return { kind: "reach", region: rid, id: `${rid}:reach:${i}`, seg: i, name: S.r[i] >= 0 ? S.rivers[S.r[i]] : "Unnamed stream" };
  }
  M.sectionFeature = sectionFeature; M.reachFeature = reachFeature;

  const SRC_LABEL = Object.fromEntries(SOURCES.map(([k, l]) => [k, l]));
  // The numbers a predicted run shows, from the section's reaches and the model the runs were found with
  // (no score until those scores have loaded). A section placed by river name can be separate pieces; the
  // bridged reaches between them (sec.gap) join them into one line but are not counted.
  const asked = new Map(); // section -> its tiles are in (the card asked for them)
  M.card.section = (f) => {
    const s = f.sec, R = M.Rof(f.region), L = R?.segments ? M.sectionLine(R.segments, s) : null;
    // the section's reaches may not all be loaded (site): load their tiles, then draw the card again
    const missing = L && L.line.some((m) => !M.has(R, m)), key = `${f.region}:${s.id}`;
    if (M.tiled && (missing || !R) && !asked.has(key)) {
      asked.set(key, false); // once per section and page; true once its tiles are in
      RF.data.ensure(f.region, [...(s.m || []), ...(s.gap || [])]).catch(() => {}).finally(() => { asked.set(key, true); M.refreshCard("section"); });
    }
    const model = scored?.models?.get(f.region) || null, ready = !!scored && (!RF.state.model || !!model);
    const st = R && !missing ? RF.runs.measure(R, s.m, { model: ready ? model : null }) : null;
    const apart = st && L ? RF.runs.pieces(R.segments, L.line).length : 0;
    const approx = M.approxText(s);
    return {
      eyebrow: `Known river · ${SRC_LABEL[s.src] || s.srcName}`, title: s.section ? `${s.river}: ${s.section}` : s.river,
      lines: [el("span", { class: "rf-row" },
        el("span", { class: "rf-pill", style: `background:${M.gradeColor(M.gradeBin(s))};color:#fff;border-color:transparent`, text: s.grade ? `Grade ${s.grade}` : "Grade not recorded" }),
        approx ? el("span", { class: "rf-pill rf-pill--warn", text: "Approximate" }) : null),
      st ? M.runLine(ready ? st : Object.assign(st, { score: null }), { mapped: true })
        : el("span", { class: "rf-note", text: M.tiled && (missing || !R) && !asked.get(key) ? "Loading the section's numbers…" : "No modelled reaches here." }),
      apart > 1 ? el("span", { class: "rf-note", text: `Mapped as ${apart} separate pieces: length is their total, flow and area are for the largest.` })
        : st?.pieces > 1 && L.gapKm ? el("span", { class: "rf-note", text: `Mapped as ${st.pieces} pieces along one line; the ${L.gapKm.toFixed(1)} km between them (dashed) is not counted.` }) : null,
      approx ? el("span", { class: "rf-note", text: approx }) : null],
    };
  };
  M.card.reach = (f) => {
    const R = M.Rof(f.region), S = R?.segments, i = f.seg;
    const head = f.linz ? `LINZ ${f.linz.type} · numbers from the nearest modelled reach` : "Modelled channel · one reach";
    if (!M.has(R, i)) return { eyebrow: head, title: f.name, lines: [el("span", { class: "rf-note", text: "Zoom in here to see this reach's numbers." })] };
    return { eyebrow: head, title: f.name,
      lines: [el("span", { class: "num", text: `${fmt.grad(S.g[i])} m/km · flood ${fmt.flow(S.maf[i])} m³/s · ${fmt.km2(S.a[i])} km² · ${Math.round(S.zt[i])} m` })] };
  };
})();

