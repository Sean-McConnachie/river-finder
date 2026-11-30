/* Roads, private / permit-only roads, 4WD tracks and closed roads, and walking tracks (OpenStreetMap via
   Overture Maps), with names along the lines from zoom 13. Class index k in <region>_access.json: 0 road,
   1 track, 2 foot, 3 restricted (river_finder.external.access_class). The file loads only when one of these
   layers is on. Owner: map agent. */
(() => {
  "use strict";
  const RF = window.RF, M = RF.mapkit, { el, fmt, icon } = RF.util;
  const EMPTY = { type: "FeatureCollection", features: [] };
  const KIND = ["road", "track", "foot", "restricted"];
  const LABEL = { road: "Road", restricted: "Private or permit-only road", track: "4WD track or closed road", foot: "Walking track" };
  const NOTE = {
    road: "Public road in OpenStreetMap.",
    restricted: "Private or permit-only road in OpenStreetMap: open to vehicles only for some people (owners, permit holders, visitors to a place, customers, deliveries, farm or forestry traffic). Ask permission before using it.",
    track: "4WD or farm track, or a road closed to the public's vehicles, in OpenStreetMap: check access and permission before using it.",
    foot: "Walking track in OpenStreetMap. Check DOC for closures and conditions.",
  };
  const LAYERS = [["acc-road", "acc-road-line", 0], ["acc-restricted", "acc-restricted-line", 3], ["acc-track", "acc-track-line", 1], ["acc-foot", "acc-foot-line", 2]];
  const none = () => ({ road: null, restricted: null, track: null, foot: null });
  const cache = new Map();
  let shown = null, counts = none();
  const ext = (href, text) => el("a", { href, target: "_blank", rel: "noopener", class: "det-link" }, el("span", { text }), el("span", { html: icon("external"), "aria-hidden": "true" }));

  M.defineGroup({ id: "access", label: "Roads and tracks", link: "https://www.openstreetmap.org/copyright" });
  M.defineLayer({ id: "acc-road", parent: "access", label: "Roads", note: "Major roads drawn wider", defaultOn: true,
    colors: [{ key: "c", token: "--road" }], legend: "Road", count: () => counts.road, apply: applyAccess });
  M.defineLayer({ id: "acc-restricted", parent: "access", label: "Private and permit-only roads", note: "Long dashes", defaultOn: true,
    colors: [{ key: "c", token: "--road" }], legend: "Private or permit-only road (long dashes)", count: () => counts.restricted, apply: applyAccess });
  M.defineLayer({ id: "acc-track", parent: "access", label: "4WD tracks and closed roads", note: "Dashed", defaultOn: true,
    colors: [{ key: "c", token: "--road" }], legend: "4WD track or closed road (dashed)", count: () => counts.track, apply: applyAccess });
  M.defineLayer({ id: "acc-foot", parent: "access", label: "Walking tracks", note: "Dotted; most DOC tracks", defaultOn: true,
    colors: [{ key: "c", token: "--track" }], legend: "Walking track (dotted)", count: () => counts.foot, apply: applyAccess });
  M.defineLayer({ id: "acc-names", parent: "access", label: "Road and track names", note: "From zoom 13", defaultOn: true, swatch: "none", apply: applyAccess });

  M.layerInits.push(() => {
    const map = M.map;
    map.addSource("src-access", { type: "geojson", data: EMPTY, tolerance: 0.5, attribution: RF.credits.map.osm });
    const w = (base) => ["interpolate", ["linear"], ["zoom"], 9, ["*", base, 0.4], 13, base, 16, ["*", base, 2.2]];
    M.addLayer({ id: "acc-road-line", type: "line", source: "src-access", minzoom: 8, filter: ["==", ["get", "k"], 0],
      layout: { "line-cap": "round", "line-join": "round" }, paint: { "line-color": "#6b5a4a", "line-width": w(["case", ["==", ["get", "m"], 1], 2.4, 1.3]),
        "line-opacity": ["interpolate", ["linear"], ["zoom"], 9.5, ["case", ["==", ["get", "m"], 1], 0.85, 0], 11, 0.85] } }, "access");
    M.addLayer({ id: "acc-restricted-line", type: "line", source: "src-access", minzoom: 10.5, filter: ["==", ["get", "k"], 3],
      layout: { "line-join": "round" }, paint: { "line-color": "#6b5a4a", "line-width": w(1.3), "line-dasharray": [6, 1.5], "line-opacity": 0.85 } }, "access");
    M.addLayer({ id: "acc-track-line", type: "line", source: "src-access", minzoom: 10.5, filter: ["==", ["get", "k"], 1],
      layout: { "line-join": "round" }, paint: { "line-color": "#6b5a4a", "line-width": w(1.3), "line-dasharray": [3, 2], "line-opacity": 0.85 } }, "access");
    M.addLayer({ id: "acc-foot-line", type: "line", source: "src-access", minzoom: 10.5, filter: ["==", ["get", "k"], 2],
      layout: { "line-cap": "round", "line-join": "round" }, paint: { "line-color": "#a0642c", "line-width": w(1.4), "line-dasharray": [0.6, 1.8], "line-opacity": 0.95 } }, "access");
    M.addLayer({ id: "acc-label", type: "symbol", source: "src-access", minzoom: 13, filter: ["!=", ["get", "n"], ""],
      layout: { "symbol-placement": "line", "text-field": ["get", "n"], "text-font": M.FONT_LABEL, "text-size": ["interpolate", ["linear"], ["zoom"], 13, 10.5, 16, 13],
        "symbol-spacing": 300, "text-max-angle": 40, "text-padding": 2 },
      paint: { "text-color": "#4a3f35", "text-halo-color": "#ffffff", "text-halo-width": 1.6 } }, "labels");
    const theme = () => {
      if (!map.getLayer("acc-label")) return;
      map.setPaintProperty("acc-label", "text-color", M.isDark() ? "#e0d6ca" : "#4a3f35");
      map.setPaintProperty("acc-label", "text-halo-color", M.isDark() ? "#111513" : "#ffffff");
    };
    M.onTheme(theme); theme();
    M.clickable({ layers: LAYERS.map(([, layer]) => layer), priority: 30, feature: (f, e) => accessFeature(f, e) });
  });

  async function load(R) {
    if (!cache.has(R.id)) {
      cache.set(R.id, fetch(`${R.id}_access.json`).then((r) => (r.ok ? r.json() : null)).catch(() => null));
    }
    return cache.get(R.id);
  }

  /** Line features of an access file ({classes, names, osm, q?, lines: [[class, name, major, osm, flat]]}; flat: lon/lat,
   *  or with q integer steps of q degrees from the point before, as the site's tiles hold them). */
  function featuresOf(A, feats) {
    const q = A.q || 0;
    A.lines.forEach(([k, n, m, o, flat]) => {
      const c = [];
      if (q) for (let j = 0, x = 0, y = 0; j < flat.length; j += 2) { x += flat[j]; y += flat[j + 1]; c.push([x * q, y * q]); }
      else for (let j = 0; j < flat.length; j += 2) c.push([flat[j], flat[j + 1]]);
      if (c.length < 2 || !KIND[k]) return;
      counts[KIND[k]]++;
      feats.push({ type: "Feature", properties: { i: feats.length, k, m, n: n >= 0 ? A.names[n] : "", o: o >= 0 ? A.osm[o] : "" }, geometry: { type: "LineString", coordinates: c } });
    });
  }

  async function show(R) {
    const anyOn = LAYERS.some(([id]) => M.isVisible(id));
    if (M.tiled) {
      // the site: the roads of the loaded tiles
      if (!anyOn || shown === M.view.version) return;
      shown = M.view.version;
      const feats = [];
      counts = { road: 0, restricted: 0, track: 0, foot: 0 };
      RF.data.tiles.loaded().forEach((rec) => { if (rec.access?.lines) featuresOf(rec.access, feats); });
      M.map.getSource("src-access").setData({ type: "FeatureCollection", features: feats });
      M.renderTree();
      return;
    }
    if (!R || !anyOn || shown === R.id) return;
    const A = await load(R);
    if (M.R !== R) return;
    shown = R.id;
    if (!A) { M.map.getSource("src-access").setData(EMPTY); counts = { road: 0, restricted: 0, track: 0, foot: 0 }; M.renderTree(); return; }
    const feats = [];
    counts = { road: 0, restricted: 0, track: 0, foot: 0 };
    featuresOf(A, feats);
    M.map.getSource("src-access").setData({ type: "FeatureCollection", features: feats });
    M.renderTree();
  }

  M.onData(() => {
    if (!M.tiled && shown === M.R?.id) return;
    if (!M.tiled) { shown = null; counts = none(); M.map.getSource("src-access")?.setData(EMPTY); }
    show(M.R);
  });

  function applyAccess() {
    if (!M.ready || !M.map.getLayer("acc-road-line")) return;
    LAYERS.forEach(([id, layer]) => { M.vis(layer, M.isVisible(id)); M.map.setPaintProperty(layer, "line-color", M.colorOf(id)); });
    const kinds = LAYERS.filter(([id]) => M.isVisible(id)).map(([, , k]) => k);
    M.vis("acc-label", M.isVisible("acc-names") && kinds.length > 0);
    M.map.setFilter("acc-label", ["all", ["!=", ["get", "n"], ""], ["in", ["get", "k"], ["literal", kinds]]]);
    show(M.R);
  }

  function accessFeature(f, e) {
    const p = f.properties, kind = KIND[p.k];
    const rid = M.R?.id || M.focus?.id || null;
    return { kind, region: rid, id: `${p.o || `${rid}:${p.i}`}:${kind}:${e.lngLat.lng.toFixed(4)},${e.lngLat.lat.toFixed(4)}`, name: p.n || `Unnamed ${LABEL[kind][0].toLowerCase()}${LABEL[kind].slice(1)}`, named: !!p.n,
      osm: p.o || "", lat: e.lngLat.lat, lon: e.lngLat.lng, geometry: f.geometry };
  }
  KIND.forEach((k) => {
    M.geometry[k] = (f) => f.geometry || null;
    M.card[k] = (f) => ({ eyebrow: LABEL[f.kind], title: f.name, lines: [RF.util.copyable(fmt.coord(f.lat, f.lon))] });
  });

  const osmUrl = (id) => { const m = /^([nwr])(\d+)$/.exec(id || ""); return m ? `https://www.openstreetmap.org/${{ n: "node", w: "way", r: "relation" }[m[1]]}/${m[2]}` : null; };
  function accessDetail(f, ctx) {
    const [E, N] = RF.util.toNZTM(f.lat, f.lon);
    ctx.actions.append(el("button", { type: "button", class: "rf-btn det-show", "aria-label": "Show on map", onclick: () => { ctx.close(); RF.go("map", { select: f }); } },
      el("span", { html: icon("pin"), "aria-hidden": "true" }), el("span", { class: "det-show-label", text: "Show on map" })));
    const links = [];
    if (osmUrl(f.osm)) links.push(ext(osmUrl(f.osm), "OpenStreetMap feature"));
    if (f.kind === "foot" && f.named) links.push(ext(`https://www.google.com/search?q=${encodeURIComponent(`${f.name} DOC track`)}`, "Track information (search, DOC)"));
    links.push(ext(`https://basemaps.linz.govt.nz/@${f.lat.toFixed(5)},${f.lon.toFixed(5)},z16`, "LINZ Basemaps"));
    links.push(ext(`https://www.google.com/maps/search/?api=1&query=${f.lat.toFixed(5)},${f.lon.toFixed(5)}`, "Google Maps"));
    const note = NOTE[f.kind] || NOTE.road;
    return {
      eyebrow: LABEL[f.kind], title: f.name, subtitle: RF.data.entry(f.region)?.title || "",
      body: [
        el("p", { class: "det-desc", text: note }),
        el("section", { class: "det-sec" }, el("h3", { text: "Where you tapped" }), el("div", { class: "det-coord" },
          el("div", { class: "rf-row" }, el("span", { class: "rf-muted det-k", text: "Lat, lon" }), RF.util.copyable(fmt.coord(f.lat, f.lon))),
          el("div", { class: "rf-row" }, el("span", { class: "rf-muted det-k", text: "NZTM" }), RF.util.copyable(`${Math.round(E)} E, ${Math.round(N)} N`)))),
        el("section", { class: "det-sec" }, el("h3", { text: "Sources" }), el("div", { class: "det-linklist" }, ...links)),
        el("p", { class: "rf-note det-foot", text: "© OpenStreetMap contributors, Overture Maps Foundation; available under the ODbL." }),
      ],
    };
  }
  KIND.forEach((k) => RF.detail.register(k, accessDetail));
})();
