/* Base maps: none, terrain (own LINZ-DEM hillshade), NZ Topo50 (LINZ Basemaps; standalone site only,
   needs a Basemaps key), satellite (Sentinel-2 cloudless 2025 by EOX, CC BY-NC-SA 4.0: live tiles on the
   standalone site, a pre-rendered image per region on the artifact host, which blocks tile servers),
   aerial (the LINZ Basemaps aerial layer at every zoom: LINZ photos, with LINZ's own satellite where it has no
   photos; standalone site with a key, like Topo50; the survey under each river in 47-aerial.js), catchment area (linear) and catchment area (log), plus region
   outlines. Owner: map agent. */
(() => {
  "use strict";
  const RF = window.RF, M = RF.mapkit;
  const SITE = RF.config.target !== "artifact";
  const KEY = RF.config.basemapsKey || "";
  const linz = (set) => `https://basemaps.linz.govt.nz/v1/tiles/${set}/WebMercatorQuad/{z}/{x}/{y}.webp${KEY ? `?api=${encodeURIComponent(KEY)}` : ""}`;
  const LINZ_ATTR = '<a href="https://basemaps.linz.govt.nz/" target="_blank" rel="noopener">LINZ Basemaps</a> CC BY 4.0';
  const LINZ_AERIAL_ATTR = 'Aerial photos <a href="https://basemaps.linz.govt.nz/" target="_blank" rel="noopener">LINZ Basemaps</a> CC BY 4.0';
  // EOxCloudless (Sentinel-2 cloudless) 2025: the newest cloud-free mosaic, CC BY-NC-SA 4.0
  const S2_TILES = "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/g/{z}/{y}/{x}.jpg";

  M.BASEMAPS = [
    { id: "none", label: "None", note: "Plain background" },
    { id: "terrain", label: "Terrain", note: "Shaded relief from the LINZ elevation model" },
    { id: "topo", label: "Topographic", note: "NZ Topo50 maps (LINZ)", site: true, key: true },
    { id: "satellite", label: "Satellite", note: "Sentinel-2 cloudless 2025 (EOX), 10 m pixels" },
    { id: "linz-aerial", label: "Aerial", site: true, key: true,
      note: "LINZ aerial photos of all of New Zealand (mostly 0.075 to 0.3 m pixels)" },
    { id: "catch", label: "Catchment area", note: "Upstream area at every point, linear colour scale" },
    { id: "catch-log", label: "Catchment area (log)", note: "Upstream area, logarithmic colour scale" },
  ];
  // Topographic and aerial need a LINZ Basemaps key built into the site (web build --basemaps-key); without
  // one LINZ answers 400 for most tiles, so those options are left out.
  M.basemapAvailable = (b) => (!b.site || SITE) && (!b.key || !!KEY);
  /** Left out of the picker: topographic and aerial on a site built without a key (nothing to enable them). */
  M.basemapHidden = (b) => SITE && !!b.key && !KEY;
  /** The base map a visitor starts on: the LINZ aerial photos where the site has them (built with a key), else the
      terrain. A base map picked in the panel (prefs.basemapChosen) is kept from then on. */
  M.defaultBasemap = () => (SITE && KEY ? "linz-aerial" : "terrain");
  if (!M.prefs.basemapChosen) M.prefs.basemap = M.defaultBasemap();
  /** Photo base maps (dark imagery: overlays take a stronger tint). */
  M.isImagery = (id) => id === "satellite" || id === "linz-aerial";
  M.AERIAL_MIN_ZOOM = 13; // the zoom from which river lines fade on the aerial photos (50-rivers.js)
  /** Two significant figures, no trailing zeros: 0.05, 0.5, 3.2, 45, 1200. */
  M.nice = (v) => v <= 0 ? "0" : String(+v.toPrecision(2));

  // Sequential blue, small to large catchment. Every land point is coloured, so the ramp spans the full
  // range: ridges pale, channels dark in light mode; in dark mode the largest rivers are brightest.
  const RAMP_LIGHT = ["#f4f8fd", "#dceafb", "#bcd6f6", "#94bdf0", "#6aa1e8", "#3f84dc", "#2a6cc0", "#1d5299", "#123a70", "#0a2550"];
  const RAMP_DARK = ["#101b28", "#152b44", "#1b3d61", "#225181", "#2c67a3", "#3f82c6", "#62a0e2", "#93c0f0", "#c5dcf8", "#eef5fd"];
  M.ramp = () => (M.isDark() ? RAMP_DARK : RAMP_LIGHT).map(M.hexRgb);
  M.rampAt = (t) => {
    const R = M.ramp(), x = Math.min(Math.max(t, 0), 1) * (R.length - 1), i = Math.min(Math.floor(x), R.length - 2), f = x - i;
    return [0, 1, 2].map((k) => Math.round(R[i][k] + (R[i + 1][k] - R[i][k]) * f));
  };

  // Catchment settings (per browser): smallest area shown, opacity, linear range, fade truncated.
  // minKm2 2e-5 = every land cell (the area code starts below one 5 m or 8 m cell)
  M.catchDefaults = { minKm2: 2e-5, opacity: 0.85, linMax: 100, fadeTrunc: true };
  /** Area for people: m² under 0.01 km², else km². */
  M.fmtArea = (km2) => !isFinite(km2) ? "–" : km2 < 0.01 ? `${Math.round(km2 * 1e6).toLocaleString("en-NZ")} m²` : `${RF.util.fmt.km2(km2)} km²`;
  M.catchSettings = () => Object.assign({}, M.catchDefaults, M.prefs.catch || {});

  function initBaseSources() {
    const map = M.map;
    if (SITE) {
      if (KEY) map.addSource("bm-topo", { type: "raster", tiles: [linz("topo-raster")], tileSize: 256, maxzoom: 17, attribution: LINZ_ATTR });
      map.addSource("bm-sat", { type: "raster", tiles: [S2_TILES], tileSize: 256, maxzoom: 14, attribution: RF.credits.map.satellite });
      // The LINZ aerial layer at every zoom: full coverage (LINZ fills gaps in its photos with its own satellite imagery)
      if (KEY) map.addSource("bm-aerial", { type: "raster", tiles: [linz("aerial")], tileSize: 256, maxzoom: 20, attribution: LINZ_AERIAL_ATTR });
      if (KEY) M.addLayer({ id: "bm-topo", type: "raster", source: "bm-topo", layout: { visibility: "none" }, paint: { "raster-fade-duration": 150 } }, "base");
      M.addLayer({ id: "bm-sat", type: "raster", source: "bm-sat", layout: { visibility: "none" }, paint: { "raster-fade-duration": 150 } }, "base");
      if (KEY) M.addLayer({ id: "bm-aerial", type: "raster", source: "bm-aerial", layout: { visibility: "none" }, paint: { "raster-fade-duration": 150 } }, "base");
    }
    let warned = false;
    map.on("error", (e) => {
      if (e?.sourceId && String(e.sourceId).startsWith("bm-")) {
        if (!warned) { warned = true; RF.util.toast(e.sourceId === "bm-sat" ? "Satellite tiles did not load. Check the connection." : "LINZ Basemaps tiles did not load. Check the connection or the API key."); }
        return;
      }
      console.warn("map:", e?.error?.message || e);
    });
    // region outlines (every region in the index)
    const feats = RF.data.regions().map((r) => {
      const [[la0, lo0], [la1, lo1]] = r.bounds;
      return { type: "Feature", properties: { id: r.id, title: r.title }, geometry: { type: "Polygon", coordinates: [[[lo0, la0], [lo1, la0], [lo1, la1], [lo0, la1], [lo0, la0]]] } };
    });
    map.addSource("regions", { type: "geojson", data: { type: "FeatureCollection", features: feats } });
    M.addLayer({ id: "regions-fill", type: "fill", source: "regions", paint: { "fill-color": "#000", "fill-opacity": 0 } }, "regions");
    M.addLayer({ id: "regions-line", type: "line", source: "regions", paint: { "line-color": M.token("--muted"), "line-width": 1, "line-dasharray": [3, 2], "line-opacity": 0.7 } }, "regions");
    M.addLayer({ id: "regions-label", type: "symbol", source: "regions", maxzoom: 9,
      layout: { "text-field": ["get", "title"], "text-font": M.FONT_LABEL, "text-size": 12, "text-allow-overlap": false },
      paint: { "text-color": M.token("--muted"), "text-halo-color": M.token("--surface"), "text-halo-width": 1.5 } }, "labels");
    M.onTheme(() => {
      if (!M.map.getLayer("regions-line")) return;
      M.map.setPaintProperty("regions-line", "line-color", M.token("--muted"));
      M.map.setPaintProperty("regions-label", "text-color", M.token("--muted"));
      M.map.setPaintProperty("regions-label", "text-halo-color", M.token("--surface"));
      M.map.setPaintProperty("bg", "background-color", M.token("--surface-2"));
      paintHillshade(); redrawCatch();
    });
  }
  // ---------- terrain and catchment images, per region ----------
  // Each region has a hillshade, an area code and a truncation mask on one Web Mercator grid (<id>_hs.jpg, _area.png,
  // _trunc.png). Artifact: those of the open region, decoded when it opens. Site: those of the regions in view from
  // IMG_ZOOM, only what the base map needs (the hillshade for terrain, all three for the catchment maps), at most
  // KEEP_IMG regions; below IMG_ZOOM the national hillshade (tiles/nz_hs.jpg). The area grid of the region under a
  // tap is loaded when the tap needs it (M.areaAtAsync). One canvas source per region and kind.
  const IMG_ZOOM = 8, KEEP_IMG = 3;
  const imgs = new Map(); // region id -> C {R, hs, area, trunc, disp, dispTrunc, canvas, ctx, hsCanvas, hsCtx, maxLog, p}
  let NZ = null;          // the national hillshade {meta, hs, canvas, ctx}
  const metaOf = (id) => (M.tiled ? RF.data.tiles.info()?.regions?.find((r) => r.id === id) : M.R?.id === id ? M.R : null) || null;
  const imgCorners = (R) => { const [lo0, my0, lo1, my1] = R.merc, E = 20037508.342789244;
    const lon = (x) => x / E * 180, lat = (y) => Math.atan(Math.sinh(y / E * Math.PI)) * 180 / Math.PI;
    return [[lon(lo0), lat(my1)], [lon(lo1), lat(my1)], [lon(lo1), lat(my0)], [lon(lo0), lat(my0)]]; };
  const cornersOf = (R) => (R.merc ? imgCorners(R) : M.corners(R));

  // Hillshade drawn on a canvas so the nodata margin is transparent and the tint follows the theme
  // (and lightens under the catchment colours).
  const HS = { light: ["#8c928d", "#f7f8f5"], dark: ["#0d110f", "#545d58"], lightCatch: ["#c3c8c3", "#fafbf9"], darkCatch: ["#0a0d0b", "#323a35"] };
  function hsLut() {
    const dark = M.isDark(), catchOn = M.prefs.basemap.startsWith("catch");
    const [lo, hi] = HS[(dark ? "dark" : "light") + (catchOn ? "Catch" : "")].map(M.hexRgb);
    const L = new Uint32Array(256);
    for (let v = 1; v < 256; v++) {
      const t = v / 255, c = [0, 1, 2].map((k) => Math.round(lo[k] + (hi[k] - lo[k]) * t));
      L[v] = (255 << 24) | (c[2] << 16) | (c[1] << 8) | c[0];
    }
    return L;
  }
  function paintOne(X, srcId, L) {
    if (!X?.hs) return;
    const img = X.hsCtx.createImageData(X.w, X.h), px = new Uint32Array(img.data.buffer), h = X.hs;
    for (let i = 0; i < px.length; i++) px[i] = L[h[i]];
    X.hsCtx.putImageData(img, 0, 0);
    const src = M.map.getSource(srcId);
    if (src && src.play) { src.play(); src.pause(); }
  }
  function paintHillshade() {
    if (!NZ?.hs && ![...imgs.values()].some((C) => C.hs)) return;
    const L = hsLut();
    if (NZ) paintOne(NZ, "terrain-nz", L);
    imgs.forEach((C, id) => paintOne(C, `terrain-${id}`, L));
    M.map?.triggerRepaint();
  }

  /** Decode a region's images (what is asked: hs, area) once; resolves to its C. */
  function loadImages(R, want) {
    let C = imgs.get(R.id);
    if (!C) { C = { R, w: R.width, h: R.height }; imgs.set(R.id, C); }
    imgs.delete(R.id); imgs.set(R.id, C); // most recent last
    const jobs = [];
    if (want.hs && !C.hsP) {
      C.hsP = RF.util.decodeGray(R.hillshade, R.width, R.height).then((hs) => {
        C.hs = hs;
        C.hsCanvas = document.createElement("canvas"); C.hsCanvas.width = C.w; C.hsCanvas.height = C.h;
        C.hsCtx = C.hsCanvas.getContext("2d");
        if (!imgs.has(R.id)) return C;
        M.setSource(`terrain-${R.id}`, { type: "canvas", canvas: C.hsCanvas, coordinates: cornersOf(R), animate: false });
        M.addLayer({ id: `terrain-${R.id}`, type: "raster", source: `terrain-${R.id}`, layout: { visibility: "none" }, paint: { "raster-fade-duration": 0 } }, "terrain");
        paintOne(C, `terrain-${R.id}`, hsLut());
        applyBasemap();
        return C;
      });
      C.hsP.catch(() => { C.hsP = null; });
      jobs.push(C.hsP);
    }
    if (want.area && !C.areaP) {
      C.areaP = Promise.all([RF.util.decodeGray(R.area, R.width, R.height), RF.util.decodeGray(R.trunc, R.width, R.height)]).then(([area, trunc]) => {
        const W = R.width, H = R.height;
        let maxCode = 0; for (let i = 0; i < area.length; i++) if (area[i] > maxCode) maxCode = area[i];
        // Display copy with channels widened by size (1 px; 3 px above 10 km²; 5 px above 100 km²), so
        // rivers stay visible zoomed out. Point readouts use the unwidened grid.
        const disp = area.slice(), dispTrunc = trunc.slice();
        const code = (km2) => Math.round((Math.log10(km2) - R.code.log_min) / R.code.step) + 2;
        const c10 = code(10), c100 = code(100);
        for (let i = 0; i < area.length; i++) {
          const c = area[i]; if (c < c10) continue;
          const rad = c >= c100 ? 2 : 1, r0 = (i / W) | 0, q0 = i - r0 * W;
          for (let dr = -rad; dr <= rad; dr++) for (let dq = -rad; dq <= rad; dq++) {
            const r = r0 + dr, q = q0 + dq; if (r < 0 || q < 0 || r >= H || q >= W) continue;
            const j = r * W + q; if (area[j] !== 0 && c > disp[j]) { disp[j] = c; dispTrunc[j] = trunc[i]; }
          }
        }
        Object.assign(C, { area, trunc, disp, dispTrunc, maxLog: R.code.log_min + (maxCode - 2) * R.code.step });
        if (!imgs.has(R.id)) return C;
        if (M.prefs.basemap.startsWith("catch")) showCatch(C);
        areaHooks.forEach((fn) => { try { fn(R); } catch (e) { console.error(e); } });
        return C;
      });
      C.areaP.catch(() => { C.areaP = null; });
      jobs.push(C.areaP);
    }
    trim();
    return Promise.all(jobs).then(() => C);
  }
  /** The catchment colours of a region (a canvas drawn from its area grid). */
  function showCatch(C) {
    if (!C.area) return;
    if (!C.canvas) { C.canvas = document.createElement("canvas"); C.canvas.width = C.w; C.canvas.height = C.h; C.ctx = C.canvas.getContext("2d"); }
    drawCatch(C);
    const id = `catch-${C.R.id}`;
    if (!M.map.getSource(id)) {
      M.setSource(id, { type: "canvas", canvas: C.canvas, coordinates: cornersOf(C.R), animate: false });
      M.addLayer({ id, type: "raster", source: id, layout: { visibility: "none" }, paint: { "raster-fade-duration": 0, "raster-opacity": M.catchSettings().opacity } }, "overlay");
    }
    applyBasemap();
    M.drawCatchLegend?.();
  }
  /** Keep the images of the KEEP_IMG most recent regions (and the open one on the artifact). */
  function trim() {
    for (const id of [...imgs.keys()]) {
      if (imgs.size <= KEEP_IMG) break;
      if (M.R && M.R.id === id) continue;
      imgs.delete(id);
      [`terrain-${id}`, `catch-${id}`].forEach((l) => { if (M.map.getLayer(l)) M.map.removeLayer(l); if (M.map.getSource(l)) M.map.removeSource(l); });
    }
  }
  const areaHooks = [];
  /** Run fn(R) whenever a region's area grid is decoded (M.areaGrid(R.id) is then ready). */
  M.onAreaGrid = (fn) => areaHooks.push(fn);

  /** The national hillshade (site, zoomed out): tiles/nz_hs.jpg once the terrain base map is used. */
  function loadNational() {
    const hs = RF.data.tiles.info()?.hillshade;
    if (!hs || NZ) return;
    NZ = { meta: hs, w: hs.width, h: hs.height };
    RF.util.decodeGray(`tiles/${hs.file}`, hs.width, hs.height).then((g) => {
      NZ.hs = g;
      NZ.hsCanvas = document.createElement("canvas"); NZ.hsCanvas.width = NZ.w; NZ.hsCanvas.height = NZ.h; NZ.hsCtx = NZ.hsCanvas.getContext("2d");
      M.setSource("terrain-nz", { type: "canvas", canvas: NZ.hsCanvas, coordinates: imgCorners(hs), animate: false });
      // under the regions' own hillshades
      M.addLayer({ id: "terrain-nz", type: "raster", source: "terrain-nz", layout: { visibility: "none" }, paint: { "raster-fade-duration": 0 } }, "terrain");
      M.map.moveLayer("terrain-nz", M.map.getStyle().layers.find((l) => l.id.startsWith("terrain-") && l.id !== "terrain-nz")?.id || "slot-terrain");
      paintOne(NZ, "terrain-nz", hsLut());
      applyBasemap();
    }).catch((e) => { NZ = null; console.warn(e); });
  }

  /** Site: the images the base map needs for the regions in view. */
  function syncImages() {
    if (!M.tiled || !M.ready) return;
    const use = M.prefs.basemap, terrain = use === "terrain" || use.startsWith("catch"), catchOn = use.startsWith("catch");
    if (terrain) loadNational();
    if (!terrain || M.map.getZoom() < IMG_ZOOM) return;
    const b = M.map.getBounds(), c = M.map.getCenter(), ix = RF.data.tiles.info(); if (!ix) return;
    // region boxes overlap and each region's images cover its whole box (neighbours' land too): the region whose box the
    // middle of the view lies deepest in, and a second only where the view crosses the edge of the first's box
    const half = Math.max(b.getEast() - b.getWest(), b.getNorth() - b.getSouth()) / 2;
    const under = ix.regions.filter((r) => r.n && r.merc).map((r) => [r, inset(r, c)]).filter(([, d]) => d > 0).sort((p, q) => q[1] - p[1]);
    const pick = under.slice(0, under.length && under[0][1] < half ? 2 : 1).map(([r]) => r);
    pick.forEach((r) => loadImages(r, { hs: true, area: catchOn }).catch((e) => console.warn(e)));
  }
  M.onData(() => {
    if (M.tiled) return;
    // artifact: the open region's images, all three, as before
    const R = M.R; if (!R || imgs.get(R.id)?.R === R) return;
    for (const id of [...imgs.keys()]) if (id !== R.id) { imgs.delete(id); [`terrain-${id}`, `catch-${id}`].forEach((l) => { if (M.map.getLayer(l)) M.map.removeLayer(l); if (M.map.getSource(l)) M.map.removeSource(l); }); }
    if (M.map.getLayer("regions-line")) M.map.setFilter("regions-line", ["!=", ["get", "id"], R.id]);
    loadImages(R, { hs: true, area: true }).catch((e) => { console.error(e); RF.util.toast("Could not draw the terrain for this region."); });
    M.setSource("sat-img", { type: "image", url: `${R.id}_sat.jpg`, coordinates: M.corners(R), attribution: RF.credits.map.satellite });
    M.addLayer({ id: "sat-img", type: "raster", source: "sat-img", layout: { visibility: M.prefs.basemap === "satellite" ? "visible" : "none" }, paint: { "raster-fade-duration": 0 } }, "base");
  });

  /** Colour lookup per area code (256 entries, RGBA packed little-endian). */
  function lut(C, s, mode) {
    const R = C.R, out = new Uint32Array(256), minLog = Math.max(Math.log10(Math.max(s.minKm2, 1e-9)), R.code.log_min), maxLog = Math.max(C.maxLog, minLog + 0.5);
    const a = Math.round(255);
    for (let c = 2; c < 256; c++) {
      const lg = R.code.log_min + (c - 2) * R.code.step;
      if (lg < minLog) continue;
      const t = mode === "catch-log" ? (lg - minLog) / (maxLog - minLog) : Math.min(10 ** lg / s.linMax, 1);
      const [r, g, b] = M.rampAt(t);
      out[c] = (a << 24) | (b << 16) | (g << 8) | r;
    }
    return out;
  }

  function drawCatch(C) {
    if (!C?.area || !C.ctx) return;
    const s = M.catchSettings(), mode = M.prefs.basemap === "catch" ? "catch" : "catch-log";
    const L = lut(C, s, mode), W = C.w, H = C.h;
    const img = C.ctx.createImageData(W, H), px = new Uint32Array(img.data.buffer), d = C.disp, tr = C.dispTrunc;
    const fade = s.fadeTrunc;
    for (let i = 0; i < px.length; i++) {
      const v = L[d[i]];
      if (!v) continue;
      px[i] = fade && tr[i] ? (v & 0x00ffffff) | (90 << 24) : v;
    }
    C.ctx.putImageData(img, 0, 0);
  }
  function redrawCatch() {
    imgs.forEach((C, id) => {
      if (!C.area) return;
      if (!C.ctx) { showCatch(C); return; }
      drawCatch(C);
      const src = M.map.getSource(`catch-${id}`);
      if (src && src.play) { src.play(); src.pause(); }
    });
    M.map.triggerRepaint();
    M.drawCatchLegend?.();
  }
  M.redrawCatch = RF.util.debounce(redrawCatch, 60);
  M.setCatch = (patch) => {
    M.prefs.catch = Object.assign({}, M.prefs.catch, patch); M.savePrefs();
    if ("opacity" in patch) imgs.forEach((C, id) => { if (M.map.getLayer(`catch-${id}`)) M.map.setPaintProperty(`catch-${id}`, "raster-opacity", patch.opacity); });
    if (Object.keys(patch).some((k) => k !== "opacity")) M.redrawCatch();
  };

  /** A region's decoded grids once loaded: {R, area (8-bit log code), trunc (0/255)} on its heat-map grid, or null.
   *  With no id: the open region (artifact) or the first region with a grid. */
  M.areaGrid = (id) => {
    const C = id ? imgs.get(id) : (M.R ? imgs.get(M.R.id) : [...imgs.values()].find((x) => x.area));
    return C?.area ? { R: C.R, area: C.area, trunc: C.trunc } : null;
  };
  /** Load a region's area grid (resolves to M.areaGrid(id), null when it has none). */
  M.loadAreaGrid = (id) => {
    const R = imgs.get(id)?.R || metaOf(id) || M.Rof(id);
    if (!R?.area || !R.merc) return Promise.resolve(null);
    return loadImages(R, { area: true }).then(() => M.areaGrid(id)).catch(() => null);
  };
  /** Index of the heat-map grid pixel (row * width + column) under a map point, or -1 outside the region. */
  M.pixelOf = (R, lngLat) => {
    const p = window.maplibregl.MercatorCoordinate.fromLngLat(lngLat);
    const E = 20037508.342789244, x = p.x * 2 * E - E, y = E - p.y * 2 * E;
    const pw = (R.merc[2] - R.merc[0]) / R.width, ph = (R.merc[3] - R.merc[1]) / R.height;
    const q = Math.floor((x - R.merc[0]) / pw), r = Math.floor((R.merc[3] - y) / ph);
    return q < 0 || r < 0 || q >= R.width || r >= R.height ? -1 : r * R.width + q;
  };

  /** Catchment area at a map point from a loaded grid: {km2, trunc, channel: {km2, lon, lat} | null, region}, or null
   *  off land or where no grid is loaded. Every land point has an area (down to one cell); a much larger channel within
   *  ~3 px is also given, because a finger rarely lands exactly on a 1 px stream. */
  M.areaAt = (lngLat) => {
    for (const C of [...imgs.values()].reverse()) {
      if (!C.area) continue;
      const a = areaIn(C, lngLat);
      if (a) return a;
    }
    return null;
  };
  /** As M.areaAt, loading the area grid of the region under the point first when needed (site). */
  M.areaAtAsync = async (lngLat) => {
    const a = M.areaAt(lngLat); if (a || !M.tiled) return a;
    const ix = RF.data.tiles.info(); if (!ix) return null;
    const at = ix.regions.filter((r) => r.n && r.merc && lngLat.lat >= r.bounds[0][0] && lngLat.lat <= r.bounds[1][0] && lngLat.lng >= r.bounds[0][1] && lngLat.lng <= r.bounds[1][1])
      .sort((p, q) => inset(q, lngLat) - inset(p, lngLat))[0];
    if (!at) return null;
    await M.loadAreaGrid(at.id);
    const C = imgs.get(at.id);
    return C?.area ? areaIn(C, lngLat) : null;
  };
  const inset = (r, ll) => { const [[la0, lo0], [la1, lo1]] = r.bounds; return Math.min(ll.lng - lo0, lo1 - ll.lng, ll.lat - la0, la1 - ll.lat); };
  function areaIn(C, lngLat) {
    const R = C.R, E = 20037508.342789244, i0 = M.pixelOf(R, lngLat);
    if (i0 < 0) return null;
    const pw = (R.merc[2] - R.merc[0]) / R.width, ph = (R.merc[3] - R.merc[1]) / R.height;
    const q = i0 % R.width, r = (i0 - q) / R.width, c0 = C.area[i0];
    if (c0 < 1) return null;
    const km2 = (c) => 10 ** (R.code.log_min + (c - 2) * R.code.step);
    const here = c0 >= 2 ? km2(c0) : 0;
    let best = c0, bi = i0;
    for (let dr = -3; dr <= 3; dr++) for (let dq = -3; dq <= 3; dq++) {
      const rr = r + dr, qq = q + dq; if (rr < 0 || qq < 0 || rr >= R.height || qq >= R.width) continue;
      const i = rr * R.width + qq; if (C.area[i] > best) { best = C.area[i]; bi = i; }
    }
    let channel = null;
    if (bi !== i0 && best >= 2 && km2(best) >= 0.5 && km2(best) >= 20 * Math.max(here, 1e-6)) {
      const bq = bi % R.width, br = (bi - bq) / R.width;
      const mx = R.merc[0] + (bq + 0.5) * pw, my = R.merc[3] - (br + 0.5) * ph;
      const ll = new window.maplibregl.MercatorCoordinate((mx + E) / (2 * E), (E - my) / (2 * E)).toLngLat();
      channel = { km2: km2(best), lon: ll.lng, lat: ll.lat, trunc: C.trunc[bi] > 0 };
    }
    return { km2: here, trunc: C.trunc[i0] > 0, channel, region: R.id, pixelM: Math.round(pw * Math.cos(lngLat.lat * Math.PI / 180)) };
  }

  const basemapHooks = [];
  /** Run fn(id) whenever the base map in use changes (e.g. to adapt an overlay's paint). */
  M.onBasemap = (fn) => basemapHooks.push(fn);
  /** Show the chosen base map. */
  function applyBasemap() {
    const id = M.prefs.basemap, map = M.map; if (!map) return;
    const b = M.BASEMAPS.find((x) => x.id === id);
    const use = b && M.basemapAvailable(b) ? id : "terrain";
    M.vis("bm-topo", use === "topo");
    M.vis("bm-sat", use === "satellite");
    M.vis("bm-aerial", use === "linz-aerial");
    M.vis("sat-img", use === "satellite");
    const terrain = use === "terrain" || use.startsWith("catch");
    M.vis("terrain-nz", terrain);
    imgs.forEach((C, rid) => { M.vis(`terrain-${rid}`, terrain); M.vis(`catch-${rid}`, use.startsWith("catch")); });
    paintHillshade();
    document.querySelector(".map-root")?.setAttribute("data-basemap", use);
    basemapHooks.forEach((fn) => { try { fn(use); } catch (e) { console.error(e); } });
  }
  M.setBasemap = (id) => {
    const prevCatch = M.prefs.basemap.startsWith("catch");
    M.prefs.basemap = id; M.prefs.basemapChosen = true; M.savePrefs();
    applyBasemap();
    syncImages();
    if (id.startsWith("catch") && (prevCatch || true)) redrawCatch();
    M.renderLegend?.();
    M.renderBasemapControls?.();
  };
  M.initBasemaps = () => {
    initBaseSources(); applyBasemap();
    if (M.tiled) { M.map.on("moveend", syncImages); M.onIndex(syncImages); }
  };

  /** Legend content for the active base map (gradient bar for the catchment maps). */
  M.basemapLegend = () => {
    const id = M.prefs.basemap, { el } = RF.util;
    const C = [...imgs.values()].filter((x) => x.area).sort((a, b) => b.maxLog - a.maxLog)[0];
    if (!id.startsWith("catch") || !C) return id.startsWith("catch") && M.tiled ? RF.util.el("p", { class: "rf-note", text: "Catchment colours load for the regions in view from zoom 8." }) : null;
    const s = M.catchSettings(), log = id === "catch-log", minLog = Math.max(Math.log10(s.minKm2), C.R.code.log_min), maxLog = Math.max(C.maxLog, minLog + 0.5);
    const cv = el("canvas", { width: 240, height: 10, class: "map-ramp", "aria-hidden": "true" });
    const ctx = cv.getContext("2d");
    for (let x = 0; x < 240; x++) {
      const t = x / 239, [r, g, b] = M.rampAt(t);
      ctx.fillStyle = `rgb(${r},${g},${b})`; ctx.fillRect(x, 0, 1, 10);
    }
    const ticks = el("div", { class: "map-ticks" });
    if (log) {
      const decades = []; for (let e = Math.ceil(minLog); e <= Math.floor(maxLog); e++) decades.push(e);
      const stride = Math.ceil(decades.length / 5);
      decades.filter((e, k) => k % stride === 0).forEach((e) => {
        const pos = (e - minLog) / (maxLog - minLog) * 100;
        const v = 10 ** e;
        ticks.append(el("span", { style: `left:${pos}%`, text: v < 0.01 ? `${Math.round(v * 1e6)} m²` : String(+v.toPrecision(1)) }));
      });
    } else {
      [0, 0.25, 0.5, 0.75, 1].forEach((t) => ticks.append(el("span", { style: `left:${t * 100}%`, text: t === 1 ? `${M.nice(s.linMax)}+` : M.nice(s.linMax * t) })));
    }
    return el("div", { class: "map-legend-block" }, el("div", { class: "map-legend-title", text: `Catchment area${log ? ", log scale (km² unless marked m²)" : ", km²"}` }), cv, ticks,
      el("p", { class: "rf-note", text: `${s.minKm2 > 3e-5 ? `Areas under ${M.fmtArea(s.minKm2)} are not coloured. ` : "Every land point is coloured. "}Tap the map for the area at any point.${s.fadeTrunc ? " Faded: catchments cut off by the region edge." : ""}` }));
  };
})();
