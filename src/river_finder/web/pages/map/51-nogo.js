/* Known no-go stretches, drawn red: portages and spots nobody runs, from the guides and OpenStreetMap
   (<id>_nogo.json = {v, version, r: [record]}, river_finder.webdata.write_nogo; labels/not_runnable.toml,
   docs/not-runnable-labels.md). They measure the models' precision and warn on the map; the run around a portage
   stays a run. A card and a detail view (kind "nogo"), and M.nogo.on / M.nogo.section for the river details
   (60-detail.js). Owner: map agent. */
(() => {
  "use strict";
  const RF = window.RF, M = RF.mapkit, { el, fmt, icon } = RF.util;
  const EMPTY = { type: "FeatureCollection", features: [] };
  const KIND = { portage: "Portage", "gorge portage": "Portage round a gorge", "sump and waterfall": "Sump and waterfall",
    "portage path": "Portage path", "portage point": "Portage", "not runnable": "Not runnable" };
  const SRC_NOTE = {
    riverguide: "From the NZ RiverGuide (Whitewater NZ; WWNZ and Graham Charles, NZ Whitewater 4th ed.), CC BY-SA 3.0 NZ. Summary in our own words; follow the link for the guide.",
    osm: "From OpenStreetMap (© OpenStreetMap contributors, ODbL): a portage mapped there.",
    other: "From the run labels (labels/known_runs.toml or the guide research).",
  };
  const ext = (href, text) => el("a", { href, target: "_blank", rel: "noopener", class: "det-link" }, el("span", { text }), el("span", { html: icon("external"), "aria-hidden": "true" }));
  const files = new Map(); // region id -> Promise<file | null>

  /** A record's reaches are all inside a region of n reaches (a file from another build is ignored). */
  const fits = (rec, n) => Array.isArray(rec?.m) && rec.m.length > 0 && rec.m.every((i) => Number.isInteger(i) && i >= 0 && i < n);
  const kindLabel = (rec) => KIND[rec.kind] || (rec.kind ? rec.kind[0].toUpperCase() + rec.kind.slice(1) : "Not runnable");
  const placeNote = (rec) => (rec.coords === "inferred"
    ? `Approximate place: ${rec.method || "worked out from the guide text"}.`
    : `Placed from the source: ${rec.method || (rec.src === "osm" ? "the OpenStreetMap feature" : "the guide's marker")}.`);

  M.nogo = {
    data: null, // the file of the region open on the map (artifact)
    region: null,
    /** <id>_nogo.json, fetched once; null when the region has none. Never rejects. */
    file(id) {
      if (!files.has(id)) {
        files.set(id, fetch(`${id}_nogo.json`).then((res) => (res.ok ? res.json() : null)).then((N) => (N && Array.isArray(N.r) ? N : null)).catch(() => null));
      }
      return files.get(id);
    },
    /** The records of file N on any of the reaches `members` (region reaches S). */
    on(N, S, members) {
      if (!N?.r?.length || !S) return [];
      const n = S.d.length, set = new Set(members);
      return N.r.filter((rec) => fits(rec, n) && rec.m.some((i) => set.has(i)));
    },
    kindLabel,
    /** The river details' block: each no-go stretch on these reaches, with its source. */
    section(recs, R) {
      return el("section", { class: "det-sec det-nogo" }, el("h3", { text: recs.length > 1 ? `Known no-go stretches (${recs.length})` : "Known no-go stretch" }),
        el("ul", { class: "det-nogo-list" }, ...recs.map((rec) => el("li", { class: "det-nogo-item" },
          el("div", { class: "rf-row" }, el("span", { class: "rf-pill rf-pill--crit", text: kindLabel(rec) }), el("strong", { text: rec.name || rec.river })),
          rec.summary ? el("p", { text: rec.summary }) : null,
          el("p", { class: "rf-note", text: `${placeNote(rec)} Source: ${rec.srcName}${rec.retrieved ? `, read ${rec.retrieved}` : ""}.` }),
          el("div", { class: "rf-row" }, ...(rec.links || []).map((l) => ext(l.u, l.t)),
            el("button", { type: "button", class: "rf-btn rf-btn--quiet", onclick: () => RF.detail.open(feature(rec, R)) }, "Details"))))),
        el("p", { class: "rf-note", text: "A portage or a spot that is not run: carry round it. The river above and below it can still be a run. These stretches also measure how often the model ranks a spot nobody runs as highly as a run." }));
    },
  };

  function feature(rec, R) {
    return { kind: "nogo", region: R.id, id: rec.id, name: rec.name ? `${rec.river}: ${rec.name}` : rec.river, members: rec.m, rec,
      lat: rec.spot?.[0], lon: rec.spot?.[1] };
  }
  M.nogoFeature = feature;

  // ---------- layer tree ----------
  M.defineLayer({ id: "nogo", parent: "rivers", after: "known-src-local", label: "Known no-go stretches",
    note: "Portages and spots nobody runs, from the guides and OpenStreetMap", defaultOn: true,
    colors: [{ key: "c", token: "--crit" }], legend: "Known portage or unrunnable stretch",
    count: () => drawnRecs().length, apply: applyNogo });

  /** The no-go records drawn: [{rid, i, rec}]: every region's on the site (the tile index), the open region's on the
   *  artifact (its file, records whose reaches fit it). */
  function drawnRecs() {
    if (M.tiled) {
      const ix = RF.data.tiles.info(); if (!ix) return [];
      return Object.entries(ix.nogo || {}).flatMap(([rid, N]) => (N?.r || []).map((rec, i) => ({ rid, i, rec }))
        .filter(({ rec }) => Array.isArray(rec.m) && rec.m.length && (rec.l?.length || rec.spot)));
    }
    const n = M.R?.segments?.d.length || 0;
    return (M.nogo.data?.r || []).map((rec, i) => ({ rid: M.R?.id, i, rec })).filter(({ rec }) => fits(rec, n));
  }
  const recOf = (rid, i) => (M.tiled ? RF.data.tiles.info()?.nogo?.[rid]?.r?.[i] : M.R?.id === rid ? M.nogo.data?.r?.[i] : null) || null;

  // ---------- map layers ----------
  const width = (base, add = 0) => ["interpolate", ["linear"], ["zoom"], 7, base * 0.45 + add, 10, base * 0.8 + add, 13, base * 1.3 + add, 16, base * 2.2 + add];
  const LINES = ["in", ["geometry-type"], ["literal", ["LineString", "MultiLineString"]]];
  M.layerInits = M.layerInits || [];
  M.layerInits.push(() => {
    const map = M.map;
    map.addSource("src-nogo", { type: "geojson", data: EMPTY, tolerance: 0.2 });
    M.addLayer({ id: "nogo-casing", type: "line", source: "src-nogo", filter: LINES, layout: { "line-cap": "round", "line-join": "round" },
      paint: { "line-color": M.casing ? M.casing() : "#fff", "line-width": width(5.5, 3), "line-opacity": 0.95 } }, "rivers");
    M.addLayer({ id: "nogo-line", type: "line", source: "src-nogo", filter: LINES, layout: { "line-cap": "round", "line-join": "round" },
      paint: { "line-color": "#c53030", "line-width": width(5.5) } }, "rivers");
    // a ring at the spot, so a stretch of a few hundred metres can be found at regional zoom
    M.addLayer({ id: "nogo-dot", type: "circle", source: "src-nogo", maxzoom: 12.5, filter: ["==", ["geometry-type"], "Point"],
      paint: { "circle-radius": ["interpolate", ["linear"], ["zoom"], 7, 3.5, 12, 6], "circle-color": "rgba(0,0,0,0)",
        "circle-stroke-color": "#c53030", "circle-stroke-width": 2.5 } }, "points");
    M.onTheme(() => { if (map.getLayer("nogo-casing")) map.setPaintProperty("nogo-casing", "line-color", M.casing ? M.casing() : "#fff"); });
    M.clickable({ layers: ["nogo-line", "nogo-casing", "nogo-dot"], priority: 92,
      feature: (f) => { const rid = M.ridOf(f.properties.rk), rec = recOf(rid, f.properties.i); return rec ? feature(rec, { id: rid }) : null; } });
  });

  const smoothAll = (ls) => ls.map((c) => RF.runs.smooth(c));
  function build() {
    const feats = [];
    drawnRecs().forEach(({ rid, i, rec }) => {
      const props = { rk: M.rk(rid), i };
      let lines = null;
      if (rec.l) lines = smoothAll(RF.data.tiles.lines(rec, "l"));
      else { const S = M.Rof(rid)?.segments; if (S) lines = RF.runs.chains(S, rec.m); }
      if (lines?.length) feats.push({ type: "Feature", properties: props, geometry: { type: "MultiLineString", coordinates: lines } });
      if (rec.spot) feats.push({ type: "Feature", properties: props, geometry: { type: "Point", coordinates: [rec.spot[1], rec.spot[0]] } });
    });
    return { type: "FeatureCollection", features: feats };
  }
  const draw = () => { M.map?.getSource("src-nogo")?.setData(build()); applyNogo(); M.renderTree?.(); };

  // site: every region's stretches from the tile index, once; artifact: the open region's file
  M.onIndex(draw);
  M.onData(() => {
    if (M.tiled) return;
    const R = M.R; if (!R || M.nogo.region === R.id) return;
    M.nogo.data = null; M.nogo.region = R.id;
    M.map?.getSource("src-nogo")?.setData(EMPTY);
    M.nogo.file(R.id).then((N) => { if (M.R !== R) return; M.nogo.data = N; draw(); });
  });

  function applyNogo() {
    if (!M.ready || !M.map.getLayer("nogo-line")) return;
    const on = M.isVisible("nogo");
    ["nogo-line", "nogo-casing", "nogo-dot"].forEach((l) => M.vis(l, on));
    const c = M.colorOf("nogo");
    M.map.setPaintProperty("nogo-line", "line-color", c);
    M.map.setPaintProperty("nogo-dot", "circle-stroke-color", c);
  }

  // ---------- card and details ----------
  M.geometry.nogo = (f) => {
    if (f.rec?.l?.length) return { type: "MultiLineString", coordinates: smoothAll(RF.data.tiles.lines(f.rec, "l")) };
    const S = M.Rof(f.region)?.segments;
    return S && f.members?.every((m) => !S.has || S.has[m]) ? { type: "MultiLineString", coordinates: RF.runs.chains(S, f.members) } : null;
  };
  const km = (S, ms) => ms.reduce((t, i) => t + S.len[i], 0) / 1000;
  M.card.nogo = (f) => {
    const rec = f.rec, R = M.Rof(f.region), S = R && rec.m.every((m) => M.has(R, m)) ? R.segments : null;
    return { eyebrow: `Known no-go stretch · ${rec.srcName}`, title: f.name,
      lines: [el("span", { class: "rf-row" }, el("span", { class: "rf-pill rf-pill--crit", text: kindLabel(rec) }),
        rec.coords === "inferred" ? el("span", { class: "rf-pill rf-pill--warn", text: "Approximate place" }) : null),
      rec.summary ? el("span", { class: "rf-note", text: rec.summary }) : null,
      S ? el("span", { class: "num", text: `${rec.m.length} reach${rec.m.length > 1 ? "es" : ""} · ${km(S, rec.m).toFixed(2)} km` }) : null] };
  };

  async function nogoDetail(f, ctx) {
    const rec = f.rec, R = await RF.data.ensure(f.region, rec.m || []), S = R.segments;
    ctx.actions.append(el("button", { type: "button", class: "rf-btn det-show", "aria-label": "Show on map", onclick: () => { ctx.close(); RF.go("map", { select: f }); } },
      el("span", { html: icon("pin"), "aria-hidden": "true" }), el("span", { class: "det-show-label", text: "Show on map" })));
    const ms = (rec.m || []).filter((i) => M.has(R, i));
    const top = ms[0], bot = ms[ms.length - 1];
    const rows = [["What", kindLabel(rec)], ["River", rec.river]];
    if (rec.section) rows.push(["Guide section", rec.section]);
    rows.push(["Place", placeNote(rec)]);
    if (ms.length) {
      rows.push(["Mapped", `${ms.length} reach${ms.length > 1 ? "es" : ""}, ${km(S, ms).toFixed(2)} km`]);
      rows.push(["Here", `${fmt.grad(S.g[top])} m/km · flood ${fmt.flow(S.maf[bot])} m³/s · ${fmt.km2(S.a[bot])} km²`]);
    }
    rows.push(["Source", `${rec.srcName}${rec.retrieved ? `, read ${rec.retrieved}` : ""}`]);
    if (rec.snippet) rows.push(["In its words", `“${rec.snippet}”`]);
    const river = ms.length ? { kind: "reach", region: R.id, id: `${R.id}:reach:${top}`, seg: top, name: S.r[top] >= 0 ? S.rivers[S.r[top]] : rec.river } : null;
    const body = [
      RF.safety?.block ? RF.safety.block("short") : null,
      rec.summary ? el("p", { class: "det-desc", text: rec.summary }) : null,
      el("p", { class: "rf-note", text: SRC_NOTE[rec.src] || "" }),
      el("div", { class: "rf-tablewrap" }, el("table", { class: "rf-table det-stats" }, el("tbody", {}, ...rows.map(([k, v]) => el("tr", {}, el("th", { scope: "row", text: k }), el("td", { text: v })))))),
      rec.spot ? el("section", { class: "det-sec" }, el("h3", { text: "Location" }), el("div", { class: "det-coord" },
        el("div", { class: "rf-row" }, el("span", { class: "rf-muted det-k", text: "Lat, lon" }), RF.util.copyable(fmt.coord(rec.spot[0], rec.spot[1]))),
        rec.ends ? el("p", { class: "rf-note", text: `Stretch from ${fmt.coord(rec.ends[0][0], rec.ends[0][1])} to ${fmt.coord(rec.ends[1][0], rec.ends[1][1])} (upstream end first).` }) : null)) : null,
      el("section", { class: "det-sec" }, el("h3", { text: "Source" }), el("div", { class: "det-linklist" }, ...(rec.links || []).map((l) => ext(l.u, l.t)))),
      river ? el("div", { class: "rf-row" }, el("button", { type: "button", class: "rf-btn", onclick: () => RF.detail.open(river) }, `Open the river (${river.name})`)) : null,
      el("p", { class: "rf-note det-foot", text: "A portage or a spot that is not run: carry round it. The river above and below can still be a run, and conditions change: check the guide. River Finder uses these stretches to measure how often a model ranks a spot nobody runs as highly as a run." }),
    ].filter(Boolean);
    return { eyebrow: "Known no-go stretch", title: f.name, subtitle: RF.data.entry(R.id)?.title || R.title, body };
  }
  RF.detail.register("nogo", nogoDetail);
})();
