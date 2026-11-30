/* Map page (#map): mounts MapLibre, the panel, the card and the floating controls; starts the tile loading (site,
   15-view.js) or opens a region (artifact). #map/<region> zooms to that region.
   Public: RF.go("map", {select: feature, aerial?}) (aerial: true also switches to the Aerial base map, where the
   site has it) and RF.map.{instance, select, zoomTo, region}. Owner: map agent. */
(() => {
  "use strict";
  const RF = window.RF, M = RF.mapkit, { el, icon } = RF.util;
  let root = null, statusEl = null, pending = null;

  M.setStatus = (msg) => { if (!statusEl) return; statusEl.textContent = msg || ""; statusEl.hidden = !msg; };
  let hashRegion = null; // #map/<region>: zoom to it once the map is up

  /** Members of a feature reference (the reaches to have loaded before selecting it). */
  const membersOf = (f) => [...(f.members || f.sec?.m || f.rec?.m || []), ...(f.sec?.gap || []), ...(f.seg >= 0 ? [f.seg] : [])];
  async function handleParams(params) {
    if (!params?.select || !M.ready) return;
    const f = params.select;
    if (M.tiled) { if (f.region) await RF.data.ensure(f.region, membersOf(f)).catch((e) => console.warn(e)); }
    else if (f.region && (!M.R || M.R.id !== f.region)) await M.openRegion(f.region, { fit: false });
    if (params.aerial && M.aerial?.available()) M.setBasemap("linz-aerial");
    // The map may have been created while its page was hidden (0 x 0): size it before fitting, or fitBounds
    // computes the camera for an empty canvas and the view lands far from the feature.
    M.map.resize();
    M.select(f, { fit: true });
  }

  function mountMap(container) {
    if (!window.maplibregl) {
      container.replaceChildren(el("div", { class: "rf-empty map-error" }, el("strong", { text: "The map library did not load." }),
        el("span", { text: "Check the connection (MapLibre GL loads from cdnjs.cloudflare.com) and reload." })));
      return;
    }
    M.initGlyphs();
    const map = (M.map = new window.maplibregl.Map({
      container,
      style: { version: 8, glyphs: "rfglyph://{fontstack}/{range}", sources: {},
        layers: [{ id: "bg", type: "background", paint: { "background-color": M.token("--surface-2") } }] },
      ...startView(),
      minZoom: 4, maxZoom: 17.5, dragRotate: false, pitchWithRotate: false, touchPitch: false,
      attributionControl: false, fadeDuration: 150,
    }));
    map.touchZoomRotate.disableRotation();
    map.keyboard.disableRotation();
    map.addControl(new window.maplibregl.NavigationControl({ showCompass: false }), "top-right");
    map.addControl(new window.maplibregl.ScaleControl({ unit: "metric", maxWidth: 110 }), "bottom-right");
    // credits (core/credits.js): the base list always; the layers' own sources add theirs while they are in view.
    // Collapsed to an (i) button only on narrow maps (MapLibre's default), open on wider ones.
    map.addControl(new window.maplibregl.AttributionControl({ customAttribution: [
      ...RF.credits.map.base, RF.rain?.enabled ? RF.credits.map.rain : null,
    ].filter(Boolean) }), "bottom-right");
    map.on("load", () => {
      M.initSlots();
      M.initBasemaps();
      M.initSelection();
      M.layerInits?.forEach((fn) => { try { fn(); } catch (e) { console.error(e); } });
      M.ready = true;
      M.applyLayers();
      let go;
      if (M.tiled) {
        if (hashRegion && !pending?.select) M.fitRegion(RF.data.entry(hashRegion), { duration: 0 });
        go = M.startTiles();
      } else {
        const first = (hashRegion && RF.data.entry(hashRegion) ? hashRegion : null) || RF.state.region || RF.data.defaultRegion();
        go = first ? M.openRegion(first, { fit: !pending?.select }) : Promise.resolve();
      }
      go.then(() => { if (pending) { const p = pending; pending = null; handleParams(p); } });
    });
  }
  /** Where the map opens (site): a #map/<region> link, else the last view, else all of New Zealand. */
  function startView() {
    if (!M.tiled) return { bounds: M.NZ_BOUNDS, fitBoundsOptions: { padding: 20 } };
    const v = RF.store.get("map-view");
    if (!hashRegion && v && Array.isArray(v.c) && isFinite(v.z)) return { center: v.c, zoom: v.z };
    return { bounds: M.NZ_BOUNDS, fitBoundsOptions: { padding: 20 } };
  }

  RF.page("map", {
    title: "Map",
    mount(pageEl) {
      // a link to a region (#map/<region id>, as the region picker writes it) zooms to it
      const hm = /^#map\/([a-z0-9-]+)$/i.exec(location.hash || "");
      if (hm && RF.data.entry(hm[1])) hashRegion = hm[1];
      root = el("div", { class: "map-root", "data-basemap": M.prefs.basemap });
      const canvas = el("div", { class: "map-canvas", id: "map-canvas" });
      statusEl = el("div", { class: "map-status", role: "status", hidden: true });
      const chip = el("button", { type: "button", class: "map-chip", "aria-label": "Region and layers", onclick: () => M.openPanel(true) },
        el("span", { html: icon("layers") }), el("span", { class: "map-chip-label", text: M.tiled ? "Layers" : RF.data.entry(RF.data.defaultRegion())?.title || "Layers" }));
      const layersBtn = el("button", { type: "button", class: "rf-btn map-layers-btn", "aria-expanded": "true", onclick: () => M.openPanel() },
        el("span", { html: icon("layers") }), "Layers");
      const fitLabel = M.tiled ? "Zoom out to all of New Zealand" : "Zoom to the region";
      const fitBtn = el("button", { type: "button", class: "rf-btn rf-iconbtn map-fit-btn", "aria-label": fitLabel, title: fitLabel,
        html: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>',
        onclick: () => (M.tiled ? M.map?.fitBounds(M.NZ_BOUNDS, { padding: 20, duration: 600 }) : M.R && M.fitRegion(M.R)) });
      root.append(canvas, chip, layersBtn, fitBtn, el("div", { class: "map-minilegend", hidden: true }), statusEl,
        el("div", { class: "map-hint", role: "note", hidden: true }));
      pageEl.replaceChildren(root);
      M.buildPanel(root);
      M.buildCard(root);
      if (!RF.data.regions().length) {
        root.append(el("div", { class: "map-empty rf-empty" }, el("strong", { text: "No regions in this build." }),
          el("span", { text: "Run the pipeline and river-finder web build (see Info)." })));
      }
      mountMap(canvas);
    },
    show(params) {
      if (M.map) requestAnimationFrame(() => M.map.resize());
      if (params?.select) { if (M.ready) handleParams(params); else pending = params; }
    },
    hide() {},
  });

  RF.map = {
    get instance() { return M.map; },
    get region() { return M.R || (M.focus ? M.Rof(M.focus.id) : null); },
    /** What the map has loaded and when (tiles, bytes, times): for checks and the console. */
    loader: () => M.loader?.state(),
    select: (f) => RF.go("map", { select: f }),
    zoomTo: (f) => M.zoomTo(f),
  };
})();
