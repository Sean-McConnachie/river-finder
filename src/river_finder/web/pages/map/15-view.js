/* What the map has loaded (bead rf-7e7): the rivers of whatever is in view, at every zoom, with no region to choose.
   Site: the national overview (RF.data.tiles.overview, 49-overview.js) at every zoom, and from DETAIL_ZOOM the detail
   tiles of the view (RF.data.tiles: every reach, LINZ rivers, roads), while the tiles in view total at most BUDGET
   bytes; tiles out of view are kept (most recently used) up to CAP reaches, then unloaded. The reaches of the loaded
   tiles fill partial regions (RF.data.part), so per-region data keep joining by (region, reach). Artifact: no tiles;
   the region picker opens one whole region (the old per-region mode). Either way the layers draw M.view.regions and
   redraw on M.onData. M.openRegion zooms to a region (and on the artifact loads it). Owner: map agent. */
(() => {
  "use strict";
  const RF = window.RF, M = RF.mapkit;
  const DETAIL_ZOOM = 9;                       // detail tiles from this zoom...
  const BUDGET = 3.5e6;                        // ...when the tiles in view total at most this (bytes, compressed)
  const CAP = () => (M.isPhone() ? 60000 : 140000);   // reaches kept loaded
  M.DETAIL_ZOOM = DETAIL_ZOOM;
  M.TILE_BUDGET = BUDGET;

  // ---------- the view: regions drawn, hooks ----------
  let fireTimer = null;
  function fire() {
    fireTimer = null;
    // tiles loaded before the map is up (Top rivers ranking an area, details from another page): drawn once it starts
    if (!M.ready) return;
    // an area's tiles arriving (core/area.js): draw once they are all in, not with every tile
    if (M.tiled && RF.area?.busy?.()) { fireTimer = setTimeout(fire, 400); return; }
    const regions = M.tiled ? RF.data.parts().filter((R) => R.count > 0).sort((a, b) => M.rk(a.id) - M.rk(b.id)) : (M.R ? [M.R] : []);
    M.view = { regions, version: M.view.version + 1 };
    if (M.tiled) RF.rain?.use?.(regions.map((R) => R.id));
    M.dataHooks.forEach((fn) => { try { fn(M.view); } catch (e) { console.error(e); } });
    focusRegion();
    M.applyLayers?.();
    M.renderTree?.();
    M.loader.log.push({ at: Math.round(performance.now()), event: "drawn", regions: regions.length, reaches: regions.reduce((t, R) => t + (R.count ?? R.segments.g.length), 0) });
  }
  /** Redraw from the loaded data soon (tiles arriving together are drawn once). */
  M.dataChanged = (now = false) => {
    clearTimeout(fireTimer);
    if (now) fire(); else fireTimer = setTimeout(fire, 120);
  };

  // ---------- site: tiles for the view ----------
  const want = new Set();   // tiles in view while detail is on
  let pending = 0, mode = "idle"; // idle | overview | budget | detail
  M.loader = {
    log: [],                  // [{at, event, ...}]: what was loaded when (the Playwright checks read it)
    state: () => ({ mode, pending, want: [...want], loaded: RF.data.tiles.loaded().length, stats: RF.data.tiles.stats() }),
  };

  function viewBox() {
    const b = M.map.getBounds();
    return [[b.getWest(), b.getSouth()], [b.getEast(), b.getNorth()]];
  }

  /** Decide what the view needs and load it. */
  function update() {
    if (!M.tiled || !M.ready) return;
    const ix = RF.data.tiles.info();
    if (!ix) return;
    const z = M.map.getZoom(), ids = z >= DETAIL_ZOOM ? RF.data.tiles.inView(viewBox()) : [];
    const bytes = ids.reduce((t, i) => t + ix.tiles[i][3], 0);
    want.clear();
    if (z < DETAIL_ZOOM) mode = "overview";
    else if (bytes > BUDGET) mode = "budget";
    else { mode = "detail"; ids.forEach((i) => want.add(i)); }
    const todo = [...want].filter((i) => !RF.data.tiles.get(i) || RF.data.tiles.get(i).light);   // light: loaded for an area's runs only
    if (todo.length) {
      M.loader.log.push({ at: Math.round(performance.now()), event: "load", tiles: todo.length, bytes: todo.reduce((t, i) => t + ix.tiles[i][3], 0), zoom: +z.toFixed(2) });
      pending += todo.length;
      todo.forEach((i) => RF.data.tiles.load(i).then((r) => { if (r) r.viewed = true; }, () => {}).finally(() => { pending--; if (!pending) evict(); status(); }));
    }
    ids.forEach((i) => { const r = RF.data.tiles.get(i); if (r) { r.used = performance.now(); if (want.has(i)) r.viewed = true; } });
    evict(!pending);   // e.g. zoomed out after an area's runs were found: its tiles go
    status();
    hint();
    focusRegion();
  }

  /** Unload tiles out of view: first those loaded only to find an area's runs (rec.area, never in view since: its runs
   *  keep their own lines and the score layer the area's reaches, core/area.js), so a large area is never drawn in
   *  detail all at once (Canterbury would take the page from about 200 to 450 MB); then the least recently used while
   *  more than CAP reaches are loaded. The tiles of an area whose runs are being found (RF.area.held, busy) stay. */
  function evict(lru = true) {
    const held = RF.area?.held?.(), keep = held?.busy ? held.tiles : null;
    let n = 0, total = 0;
    RF.data.tiles.loaded().forEach((r) => {
      if (r.area && !r.viewed && !want.has(r.ti) && !keep?.has(r.ti)) { RF.data.tiles.drop(r.ti); n++; } else total += r.n;
    });
    if (lru && total > CAP()) {
      const old = RF.data.tiles.loaded().filter((r) => !want.has(r.ti) && !keep?.has(r.ti)).sort((a, b) => a.used - b.used);
      for (const r of old) { if (total <= CAP()) break; total -= r.n; RF.data.tiles.drop(r.ti); n++; }
    }
    if (n) M.loader.log.push({ at: Math.round(performance.now()), event: "unload", tiles: n });
  }
  M.evictTiles = () => { if (M.tiled) evict(!pending); };   // while the view's tiles load, only an area's go
  // an area's runs found (on the map or Top rivers): the tiles loaded only for them go before the map draws again
  RF.on("area-runs", (e) => { if (e.status === "ok") M.evictTiles(); });

  function status() { M.setStatus?.(pending ? "Loading the rivers here…" : ""); }
  function hint() {
    const el = document.querySelector(".map-hint"); if (!el) return;
    // with an area (46-area.js) its runs draw at every zoom and its chip takes the top of the map
    const text = !M.tiled || RF.state.area ? "" : mode === "overview" ? "Zoomed out: larger rivers by score. Zoom in for every river and the predicted runs."
      : mode === "budget" ? "Zoom in a little to load every river and the predicted runs here." : "";
    el.textContent = text; el.hidden = !text;
  }

  M.updateHint = hint;

  /** The region under the middle of the map (zoomed in): the picker and the chip show it, other pages start from it. */
  function focusRegion() {
    if (!M.tiled || !M.ready) return;
    const z = M.map.getZoom(), c = M.map.getCenter();
    // the region of the loaded reach nearest the middle; else (overview) the region whose box it lies deepest in
    let best = null;
    if (z >= 7) {
      const near = M.view.regions.length && M.nearestReachAll ? M.nearestReachAll(c.lng, c.lat, 20000) : null;
      if (near) best = RF.data.entry(near.R.id);
      else {
        let depth = 0;
        RF.data.regions().forEach((r) => {
          const [[la0, lo0], [la1, lo1]] = r.bounds, d = Math.min(c.lat - la0, la1 - c.lat, c.lng - lo0, lo1 - c.lng);
          if (d > depth) { best = r; depth = d; }
        });
      }
    }
    M.focus = best;
    if (best) { RF.state.region = best.id; RF.store.set("region", best.id); }
    M.syncRegionPicker?.();
    RF.store.set("map-view", { c: [+c.lng.toFixed(5), +c.lat.toFixed(5)], z: +z.toFixed(2) });
    linkSoon();
  }
  // the view goes into the URL (#map?...&at=lon,lat,zoom: 90-page.js), once the map has settled
  const linkSoon = RF.util.debounce(() => { if (RF.state.page === "map") RF.link.update(); }, 400);

  RF.on("tiles", () => M.dataChanged());

  /** Start (site): the index, the overview and the tiles of the first view. */
  M.startTiles = async () => {
    if (!M.tiled) return;
    M.loader.log.push({ at: Math.round(performance.now()), event: "start" });
    try {
      await RF.data.tiles.index();
      M.loader.log.push({ at: Math.round(performance.now()), event: "index", bytes: RF.data.tiles.info().size });
    } catch (e) { console.error(e); RF.util.toast("Could not load the river index."); return; }
    M.map.on("moveend", update);
    update();
    M.indexHooks.forEach((fn) => { try { fn(RF.data.tiles.info()); } catch (e) { console.error(e); } });
  };
  M.updateTiles = update;

  // ---------- regions: zoom to one (and on the artifact, open it) ----------
  /** Zoom to a region; on the artifact also load it (the old per-region mode). Resolves to the region (artifact) or null. */
  M.openRegion = async (id, opts = {}) => {
    const entry = RF.data.entry(id); if (!entry) return null;
    if (M.tiled) {
      if (opts.fit !== false) M.fitRegion(entry);
      if (opts.pick) { RF.state.region = id; RF.store.set("region", id); RF.emit("region", { id, region: null }); }
      return null;
    }
    if (M.R && M.R.id === id && !opts.force) { if (opts.fit) M.fitRegion(M.R); return M.R; }
    M.setStatus?.(`Loading ${entry.title}…`);
    const my = (opening = id);
    try {
      const R = await RF.setRegion(id);
      if (opening !== my) return R;
      const changed = M.R !== R;
      M.R = R;
      if (changed) M.clearSelection?.();
      M.syncRegionPicker?.();
      M.dataChanged(true);
      if (opts.fit) M.fitRegion(R);
      return R;
    } catch (e) {
      console.error(e); RF.util.toast(e.message || "Could not load the region."); return null;
    } finally { if (opening === my) M.setStatus?.(""); }
  };
  let opening = null;
})();
