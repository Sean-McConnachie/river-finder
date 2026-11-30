/* Selection on the map: tap anything drawn to highlight it and get a short card; "Details" opens the
   full-screen detail view (RF.detail), which closes back to the same map view; "Show catchment" shades
   what drains into the river (45-catchment.js) until the selection changes; the card names the LINZ aerial
   survey over the river (47-aerial.js).
   Layer files register:
     M.clickable({layers: [layerIds], priority, feature(mapFeature, event, allHits) → feature reference | null})
     M.card[kind] = (feature) → {eyebrow, title, lines: [Node|string]}
     M.geometry[kind] = (feature) → GeoJSON geometry (for highlight and zoom)
   Owner: map agent. */
(() => {
  "use strict";
  const RF = window.RF, M = RF.mapkit, { el, icon, fmt } = RF.util;
  const clickables = [];
  M.card = {};
  M.geometry = {};
  M.clickable = (c) => { clickables.push(Object.assign({ priority: 50 }, c)); clickables.sort((a, b) => b.priority - a.priority); };

  // ---------- geometry of feature references ----------
  // Lines follow each connected downstream chain of reaches (never joined out of order), smoothed.
  // A feature's reaches come from its region as the map has it (M.Rof: the loaded tiles' partial region on the site);
  // known sections and no-go stretches carry their own lines on the site (the tile index), so they draw anywhere.
  const segsOf = (f) => M.Rof(f.region)?.segments || null;
  const allIn = (S, ms) => !!S && (ms || []).every((m) => !S.has || S.has[m]);
  const smoothAll = (ls) => ls.map((c) => RF.runs.smooth(c));
  // a run of an area (core/area.js) carries its own line, so it highlights even when its tiles were unloaded since
  M.geometry.run = (f) => {
    const S = segsOf(f);
    if (S && allIn(S, f.members)) return { type: "MultiLineString", coordinates: RF.runs.chains(S, f.members) };
    return f.path?.length > 1 ? { type: "LineString", coordinates: f.path } : null;
  };
  M.geometry.section = (f) => {
    if (f.sec?.l) return { type: "MultiLineString", coordinates: smoothAll(RF.data.tiles.lines(f.sec, "l")) };
    return M.geometry.run(f);
  };
  /** The reaches bridged between a section's pieces (sec.gap, 50-rivers.js M.sectionLine), drawn dashed; null if none. */
  M.gapGeometry = (f) => {
    if (f?.kind !== "section" || !f.sec?.gap?.length) return null;
    if (f.sec.gl) { const ls = RF.data.tiles.lines(f.sec, "gl"); return ls.length ? { type: "MultiLineString", coordinates: smoothAll(ls) } : null; }
    const S = segsOf(f); if (!S) return null;
    const { gap } = M.sectionLine(S, f.sec);
    return gap.length && allIn(S, gap) ? { type: "MultiLineString", coordinates: RF.runs.chains(S, gap) } : null;
  };
  M.geometry.reach = (f) => { if (f.geometry) return f.geometry; const S = segsOf(f); return S && S.c[f.seg] ? { type: "LineString", coordinates: RF.runs.smooth(S.c[f.seg]) } : null; };
  M.geometry["linz-river"] = (f) => f.geometry || null;
  M.card["linz-river"] = (f) => ({ eyebrow: `LINZ ${f.linz.type}`, title: f.name,
    lines: [f.km2 ? el("span", { class: "num", text: `Catchment area here: ${M.fmtArea(f.km2)}` }) : null,
      el("span", { class: "rf-note", text: "Smaller than the modelled reaches (from 1 km²), so no gradient or flow here." }),
      RF.util.copyable(fmt.coord(f.lat, f.lon))], noDetails: true });
  M.geometryOf = (f) => {
    if (M.geometry[f.kind]) return M.geometry[f.kind](f);
    if (f.lon !== undefined && f.lat !== undefined) return { type: "Point", coordinates: [f.lon, f.lat] };
    if (f.geometry) return f.geometry;
    return null;
  };
  const coordsOf = (g) => !g ? [] : g.type === "Point" ? [g.coordinates] : g.type === "LineString" ? g.coordinates
    : g.type === "MultiLineString" ? g.coordinates.flat() : [];

  const CASING_W = ["interpolate", ["linear"], ["zoom"], 8, 7, 14, 12], SEL_W = ["interpolate", ["linear"], ["zoom"], 8, 3, 14, 6];
  const GAP_CASING_W = ["interpolate", ["linear"], ["zoom"], 8, 5, 14, 8], GAP_W = ["interpolate", ["linear"], ["zoom"], 8, 2, 14, 4];
  M.initSelection = () => {
    const map = M.map;
    // lines: the feature (gap 0) and, for a section, the bridged reaches between its pieces (gap 1, dashed)
    const lines = (gap) => ["all", ["in", ["geometry-type"], ["literal", ["LineString", "MultiLineString"]]], ["==", ["coalesce", ["get", "gap"], 0], gap]];
    map.addSource("sel", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
    M.addLayer({ id: "sel-gap-casing", type: "line", source: "sel", filter: lines(1),
      layout: { "line-cap": "butt", "line-join": "round" }, paint: { "line-color": "#ffffff", "line-width": GAP_CASING_W, "line-opacity": 0.9 } }, "select");
    M.addLayer({ id: "sel-gap", type: "line", source: "sel", filter: lines(1),
      layout: { "line-cap": "butt", "line-join": "round" }, paint: { "line-color": M.token("--accent"), "line-width": GAP_W, "line-dasharray": [2, 1.5] } }, "select");
    M.addLayer({ id: "sel-casing", type: "line", source: "sel", filter: lines(0),
      layout: { "line-cap": "round", "line-join": "round" }, paint: { "line-color": "#ffffff", "line-width": CASING_W, "line-opacity": 0.9 } }, "select");
    M.addLayer({ id: "sel-line", type: "line", source: "sel", filter: lines(0),
      layout: { "line-cap": "round", "line-join": "round" }, paint: { "line-color": M.token("--accent"), "line-width": SEL_W } }, "select");
    M.addLayer({ id: "sel-point", type: "circle", source: "sel", filter: ["in", ["geometry-type"], ["literal", ["Point", "MultiPoint"]]],
      paint: { "circle-radius": 9, "circle-color": "rgba(0,0,0,0)", "circle-stroke-color": M.token("--accent"), "circle-stroke-width": 3 } }, "select");
    M.onTheme(() => {
      if (!map.getLayer("sel-line")) return;
      ["sel-line", "sel-gap"].forEach((l) => map.setPaintProperty(l, "line-color", M.token("--accent")));
      map.setPaintProperty("sel-point", "circle-stroke-color", M.token("--accent"));
    });
    // On the aerial photos a selected river is drawn as two rails either side of its line, so the channel itself shows.
    const gap = ["interpolate", ["linear"], ["zoom"], 12, 0, 14, 8, 17, 30];
    const selStyle = (use) => {
      if (!map.getLayer("sel-line")) return;
      const photo = use === "linz-aerial";
      map.setPaintProperty("sel-line", "line-gap-width", photo ? gap : 0);
      map.setPaintProperty("sel-casing", "line-gap-width", photo ? gap : 0);
      map.setPaintProperty("sel-line", "line-width", photo ? 2.5 : SEL_W);
      map.setPaintProperty("sel-casing", "line-width", photo ? 5 : CASING_W);
      map.setPaintProperty("sel-gap", "line-gap-width", photo ? gap : 0);
      map.setPaintProperty("sel-gap-casing", "line-gap-width", photo ? gap : 0);
      map.setPaintProperty("sel-gap", "line-width", photo ? 2 : GAP_W);
      map.setPaintProperty("sel-gap-casing", "line-width", photo ? 4 : GAP_CASING_W);
    };
    M.onBasemap(selStyle);
    selStyle(document.querySelector(".map-root")?.dataset.basemap);

    map.on("click", (e) => { if (!M.area?.drawing?.()) onClick(e); });   // a tap while drawing an area adds a corner (46-area.js)
    map.on("mousemove", RF.util.debounce((e) => {
      if (!M.ready || M.area?.drawing?.()) return;
      const hit = query(e.point, 4).length > 0;
      map.getCanvas().style.cursor = hit ? "pointer" : "";
    }, 30));
  };

  /** The clickables with something drawn near the point, highest priority first: [[clickable, hits], ...]
   *  (all: every one, else only the first). */
  function query(point, tol, all = false) {
    const map = M.map, box = [[point.x - tol, point.y - tol], [point.x + tol, point.y + tol]], out = [];
    for (const c of clickables) {
      const layers = c.layers.filter((l) => map.getLayer(l) && map.getLayoutProperty(l, "visibility") !== "none");
      if (!layers.length) continue;
      const hits = map.queryRenderedFeatures(box, { layers });
      if (hits.length) { out.push([c, hits]); if (!all) break; }
    }
    return out;
  }

  async function onClick(e) {
    const tol = window.matchMedia("(pointer: coarse)").matches ? 14 : 6;
    // a layer may decline a hit (a transparent reach of the score or rain layer): then the next one down gets it
    for (const [c, hits] of query(e.point, tol, true)) {
      const f = await c.feature(hits[0], e, hits);
      if (f) { M.select(f, { fit: false }); return; }
    }
    // nothing drawn here: zoomed out, the region under the tap (artifact: another region opens; site: zoom to it),
    // else the catchment area at this land point
    const reg = M.map.queryRenderedFeatures(e.point, { layers: ["regions-fill"] }).find((r) => r.properties.id !== M.R?.id);
    if (reg && M.map.getZoom() < (M.tiled ? 7 : 10)) { M.openRegion(reg.properties.id, { fit: true }); return; }
    const a = await M.areaAtAsync(e.lngLat);
    if (a) { M.select(Object.assign({ kind: "point", id: `pt:${e.lngLat.lng},${e.lngLat.lat}`, name: "This point", lon: e.lngLat.lng, lat: e.lngLat.lat }, a), { fit: false }); return; }
    M.clearSelection();
  }

  // ---------- highlight + card ----------
  let cardEl = null, shown = null;
  M.buildCard = (root) => { cardEl = el("div", { class: "map-card", hidden: true, role: "region", "aria-label": "Selected feature" }); root.append(cardEl); };

  M.card.point = (f) => ({
    eyebrow: "Catchment area at this point", title: M.fmtArea(f.km2),
    lines: [
      f.trunc ? el("span", { class: "rf-pill rf-pill--warn", text: "Cut off by the region edge: the true area is larger" }) : null,
      f.channel ? el("span", { class: "rf-row" }, el("span", { text: `Nearest channel: ${M.fmtArea(f.channel.km2)}` }),
        el("button", { type: "button", class: "rf-btn", onclick: () => { M.map.easeTo({ center: [f.channel.lon, f.channel.lat], duration: 300 }); M.select(Object.assign({}, f, { lon: f.channel.lon, lat: f.channel.lat, km2: f.channel.km2, trunc: f.channel.trunc, channel: null }), { fit: false }); } }, "Go to it")) : null,
      RF.util.copyable(fmt.coord(f.lat, f.lon), "Copy"),
      el("span", { class: "rf-note", text: `Area draining through this point (map cell about ${f.pixelM} m).` })],
    noDetails: true,
  });
  // what a run's score is under the ranking in use (RF.runs.rankOf; set on the Models page)
  const SCORE_NAME = { model: "score", pareto: "weighted score", wsum: "weighted score", sig: "similarity", comp: "your weights" };
  M.scoreName = () => SCORE_NAME[RF.runs.rankOf(RF.state.runParams, !!RF.state.model)] || "score";
  /** The numbers line of a run card, also used for known sections (RF.runs.measure); score left out when null. */
  M.runLine = (r, opts = {}) => el("span", { class: "num", text: [`${r.len.toFixed(1)} km${opts.mapped ? " mapped" : ""}`, `${fmt.grad(r.grad)} m/km`,
    `flood ${fmt.flow(r.maf)} m³/s`, `${fmt.km2(r.aBot)} km²`, r.score == null ? "" : `${M.scoreName()} ${r.score.toFixed(0)}`].filter(Boolean).join(" · ") });
  /** The run's Pareto layer: a pill on the frontier; the layer number when the runs are ranked by it. */
  M.layerLine = (r) => (r.layer === 1 ? el("span", { class: "rf-pill", title: "No other run here has more flood flow, a steeper gradient and a higher height-to-area at once", text: "Pareto frontier" })
    : r.layer && RF.runs.rankOf(RF.state.runParams, !!RF.state.model) === "pareto" ? el("span", { class: "rf-note", text: `Pareto layer ${r.layer}` }) : null);
  M.card.run = (f) => ({
    eyebrow: f.status === "listed" ? "Known river · in guides" : f.status === "heldout" ? "Predicted run · test river" : "Predicted run · not in guides",
    title: f.name,
    lines: [M.runLine(f), M.layerLine(f)],
  });

  const RIVER_KINDS = new Set(["section", "run", "reach"]);
  function renderCard(f) {
    shown = f;
    const def = (M.card[f.kind] || ((x) => ({ eyebrow: x.kind, title: x.name || x.kind, lines: [] })))(f);
    const close = el("button", { type: "button", class: "rf-btn rf-btn--quiet rf-iconbtn map-card-close", "aria-label": "Clear selection", html: icon("close"), onclick: () => M.clearSelection() });
    const actions = el("div", { class: "rf-row map-card-actions" });
    if (!def.noDetails) actions.append(el("button", { type: "button", class: "rf-btn rf-btn--primary", onclick: (e) => RF.detail.open(f, { opener: e.currentTarget }) }, "Details"));
    if (M.geometryOf(f)) actions.append(el("button", { type: "button", class: "rf-btn", onclick: () => M.zoomTo(f) }, "Zoom to"));
    if (M.catchment?.offers(f)) actions.append(M.catchment.button(f)); // 45-catchment.js
    cardEl.replaceChildren(el("div", { class: "map-card-head" },
      el("div", { class: "map-card-titles" }, el("span", { class: "rf-eyebrow", text: def.eyebrow || "" }), el("strong", { class: "map-card-title", text: def.title || "" })), close),
    ...[...(def.lines || []), ...(M.aerial?.lines(f) || []), ...(M.rain?.lines(f) || []), ...(M.catchment?.lines(f) || [])].filter(Boolean)
      .map((l) => el("div", { class: "map-card-line" }, l)),
    // replaceChildren writes a null as the text "null": leave the safety line out for other kinds instead
    ...(RIVER_KINDS.has(f.kind) ? [el("div", { class: "map-card-line map-card-safety" }, el("strong", { text: "Leads only: " }),
      "not safety advice. ", el("a", { href: "#info", onclick: (e) => { e.preventDefault(); RF.go("info"); } }, "Disclaimer"))] : []),
    actions);
    cardEl.hidden = false;
  }
  /** Draw the open card again (e.g. once the model scores it shows have loaded). kind: only a card of that kind. */
  M.refreshCard = (kind) => {
    if (!shown || !cardEl || cardEl.hidden || (kind && shown.kind !== kind)) return;
    // a predicted run found again (new model or ranking): the same run's new numbers
    if (shown.kind === "run") { const again = M.runs?.().find((r) => r.id === shown.id); if (again) shown = again; }
    if (shown.kind === "section") { const again = M.sectionFeatureById?.(shown.region, shown.id); if (again) shown = again; }
    const btns = () => [...cardEl.querySelectorAll("button")], at = btns().indexOf(document.activeElement);
    renderCard(shown);
    if (at >= 0) btns()[at]?.focus(); // keep keyboard focus on the same button
  };

  M.zoomTo = (f) => {
    const cs = [...coordsOf(M.geometryOf(f)), ...coordsOf(M.gapGeometry(f))]; if (!cs.length) return;
    const pad = M.padding(); if (M.isPhone()) pad.bottom = Math.max(pad.bottom, (cardEl?.offsetHeight || 0) + 24);
    if (cs.length === 1) M.map.easeTo({ center: cs[0], zoom: Math.max(M.map.getZoom(), 14), padding: pad, duration: 600 });
    else M.map.fitBounds(M.bboxOf(cs), { padding: pad, maxZoom: 15, duration: 600 });
  };

  /** Highlight a feature, show its card, and optionally zoom to it. */
  M.select = (f, opts = {}) => {
    if (!M.catchment?.shown(f)) M.catchment?.clear(); // a shaded catchment belongs to its selection
    const g = M.geometryOf(f), gap = M.gapGeometry(f);
    M.map.getSource("sel")?.setData({ type: "FeatureCollection", features: [g ? { type: "Feature", properties: { gap: 0 }, geometry: g } : null,
      gap ? { type: "Feature", properties: { gap: 1 }, geometry: gap } : null].filter(Boolean) });
    renderCard(f);
    RF.select(f);
    if (opts.fit) M.zoomTo(f);
  };
  M.clearSelection = () => {
    M.catchment?.clear();
    M.map?.getSource("sel")?.setData({ type: "FeatureCollection", features: [] });
    if (cardEl) cardEl.hidden = true;
    shown = null;
    RF.select(null);
  };
})();
