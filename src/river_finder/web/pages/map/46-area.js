/* Areas on the map (bead rf-7e7 part B): choose the area the predicted runs, the reach scores, "Include runs already in
   the guides" and Top rivers work on (RF.state.area, core/area.js). The Area button (right, under the fit button) opens a
   menu: draw a box (drag, mouse or finger), draw a shape (tap its corners), this map view, a region; a shaded catchment
   offers "Use as area" on its card (45-catchment.js). The area is outlined and the map outside it dimmed; a chip at the
   top names it, counts its runs and has Top rivers, Change and Clear. Its runs are whole (core/area.js loads every tile
   they need) and ranked within the area; they draw at every zoom from their own lines (50-rivers.js). The site only:
   the artifact keeps its one region at a time. Owner: map agent.
   Used by: 50-rivers.js and 52-score.js (M.area.active, result, test), 40-select.js (M.area.drawing), 90-page.js
   (M.area.fit, openMenu, startBounds). */
(() => {
  "use strict";
  const RF = window.RF, M = RF.mapkit, { el, icon, fmt } = RF.util;
  const EMPTY = { type: "FeatureCollection", features: [] };
  const ON = M.tiled && !!RF.area?.enabled;
  M.area = { active: () => false, result: () => null, test: () => null, drawing: () => null, fit() {}, openMenu() {}, startBounds: () => null };
  if (!ON) return;

  const A = () => RF.state.area;
  const ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    + '<path d="M4 8V5a1 1 0 0 1 1-1h3M16 4h3a1 1 0 0 1 1 1v3M20 16v3a1 1 0 0 1-1 1h-3M8 20H5a1 1 0 0 1-1-1v-3" />'
    + '<path d="M11 4h2M11 20h2M4 11v2M20 11v2" /></svg>';
  let btn = null, menu = null, chip = null, bar = null;
  let mode = null;            // drawing: "box" | "poly" | null
  let pts = [], hover = null; // the shape's corners, the pointer (rubber band)
  let state = { key: "", status: "idle", result: null, error: null, progress: null };

  // ---------- area outline and the dimmed map outside it ----------
  const WORLD = [[-180, -85], [180, -85], [180, 85], [-180, 85], [-180, -85]];
  const signed = (r) => { let s = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) s += (r[j][0] - r[i][0]) * (r[j][1] + r[i][1]); return s; };
  const close = (r) => (r.length && (r[0][0] !== r[r.length - 1][0] || r[0][1] !== r[r.length - 1][1]) ? [...r, r[0]] : r);
  const boxRing = (b) => [[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]], [b[0], b[1]]];
  /** The area's outer rings ([[lon, lat], ...] closed), or null while a catchment's outline is still being traced. */
  function rings(a) {
    if (!a) return [];
    if (a.kind === "box" || a.kind === "view") return [boxRing(a.box)];
    if (a.kind === "poly") return [close(a.ring)];
    if (a.kind === "region") {
      const r = RF.data.tiles.info()?.regions?.find((x) => x.id === a.region);
      const out = (r?.outline || []).map((f) => close(RF.data.tiles.unflat(f))).filter((x) => x.length >= 4);
      return out.length ? out : [boxRing(RF.area.bbox(a))];
    }
    const g = a.geometry?.features?.[0]?.geometry || a.geometry;
    if (g?.type === "MultiPolygon") return g.coordinates.map((p) => p[0]);
    if (g?.type === "Polygon") return [g.coordinates[0]];
    return null;
  }
  function drawOutline() {
    const src = M.map?.getSource("area"); if (!src) return;
    const rs = rings(A());
    if (!rs || !rs.length) { src.setData(EMPTY); return; }
    const outer = signed(WORLD) > 0 ? WORLD : WORLD.slice().reverse();
    const holes = rs.map((r) => (signed(r) > 0 ? r.slice().reverse() : r));   // holes wound against the outer ring
    src.setData({ type: "FeatureCollection", features: [
      { type: "Feature", properties: { k: "mask" }, geometry: { type: "Polygon", coordinates: [outer, ...holes] } },
      { type: "Feature", properties: { k: "line" }, geometry: { type: "MultiLineString", coordinates: rs } }] });
  }
  const paint = () => {
    const map = M.map; if (!map?.getLayer("area-mask")) return;
    map.setPaintProperty("area-mask", "fill-color", M.isDark() ? "rgba(0,0,0,0.38)" : "rgba(28,32,30,0.16)");
    map.setPaintProperty("area-casing", "line-color", M.casing?.() || "#fff");
    map.setPaintProperty("area-line", "line-color", M.token("--accent"));
    ["draw-line", "draw-pt"].forEach((l) => map.getLayer(l) && map.setPaintProperty(l, l === "draw-pt" ? "circle-stroke-color" : "line-color", M.token("--accent")));
    map.getLayer("draw-fill") && map.setPaintProperty("draw-fill", "fill-color", M.token("--accent"));
  };
  M.layerInits.push(() => {
    const map = M.map;
    map.addSource("area", { type: "geojson", data: EMPTY, tolerance: 0.2 });
    map.addSource("area-draw", { type: "geojson", data: EMPTY });
    M.addLayer({ id: "area-mask", type: "fill", source: "area", filter: ["==", ["get", "k"], "mask"], paint: { "fill-color": "rgba(0,0,0,0.16)" } }, "regions");
    const line = ["==", ["get", "k"], "line"];
    M.addLayer({ id: "area-casing", type: "line", source: "area", filter: line, layout: { "line-join": "round" },
      paint: { "line-color": "#fff", "line-width": 5, "line-opacity": 0.85 } }, "select", "sel-gap-casing");
    M.addLayer({ id: "area-line", type: "line", source: "area", filter: line, layout: { "line-join": "round" },
      paint: { "line-color": "#888", "line-width": 2.2, "line-dasharray": [3, 2] } }, "select", "sel-gap-casing");
    M.addLayer({ id: "draw-fill", type: "fill", source: "area-draw", filter: ["==", ["geometry-type"], "Polygon"], paint: { "fill-color": "#888", "fill-opacity": 0.12 } }, "labels");
    M.addLayer({ id: "draw-line", type: "line", source: "area-draw", filter: ["!=", ["geometry-type"], "Point"], layout: { "line-join": "round", "line-cap": "round" },
      paint: { "line-color": "#888", "line-width": 2.5, "line-dasharray": [2, 1.5] } }, "labels");
    M.addLayer({ id: "draw-pt", type: "circle", source: "area-draw", filter: ["==", ["geometry-type"], "Point"],
      paint: { "circle-radius": ["case", ["==", ["get", "first"], 1], 7, 5], "circle-color": "#fff", "circle-stroke-width": 2.5, "circle-stroke-color": "#888" } }, "labels");
    paint();
    M.onTheme(paint);
    drawOutline();
  });

  // ---------- runs in the area (core/area.js) ----------
  const runKey = () => `${RF.area.key(A())}|${RF.state.model || ""}|${RF.runs.rankOf(RF.state.runParams, !!RF.state.model)}`;
  M.area.active = () => !!A();
  /** The area's runs for the current model and settings, or null while they load (or with no area). */
  M.area.result = () => (A() ? RF.area.result() : null);
  /** (i) => whether reach i of R is in the area; null with no area. */
  M.area.test = (R) => (A() ? RF.area.test(A(), R) : null);
  M.area.state = () => state;

  /** Find the area's runs (cached in core/area.js: a model or settings switched back is instant), then redraw. */
  function refresh() {
    const a = A();
    if (!a) { state = { key: "", status: "idle", result: null, error: null, progress: null }; renderChip(); M.dataChanged(true); return; }
    const k = runKey();
    const done = RF.area.result();
    if (done) { state = { key: k, status: "ok", result: done, error: null, progress: null }; renderChip(); M.dataChanged(true); return; }
    if (state.key === k && state.status === "loading") return;
    state = { key: k, status: "loading", result: null, error: null, progress: RF.area.progress() };
    renderChip();
    M.dataChanged(true);   // the old runs go (a stale area's runs never show)
    RF.area.runs(a).then((res) => {
      if (state.key !== k) return;
      state = { key: k, status: "ok", result: res, error: null, progress: null };
      if (a.kind === "catch" && !a.geometry) traceCatchment(a);
      M.evictTiles?.();   // first (phones, large areas): the map then draws only what it keeps
      renderChip(); M.dataChanged(true);
      M.loader.log.push({ at: Math.round(performance.now()), event: "area", area: RF.area.key(a), runs: res.runs.length, ...res.stats });
    }, (e) => {
      if (state.key !== k) return;
      state = { key: k, status: "error", result: null, error: e, progress: null };
      renderChip(); M.dataChanged(true);
    });
  }
  RF.on("area-runs", (e) => {
    if (e.status !== "loading" || state.status !== "loading" || e.key !== state.key) return;
    state.progress = e; renderChip();
  });
  /** A catchment area from a link: its river's name (the network file) and its outline (45-catchment.js), once its
   *  reaches are loaded. */
  function traceCatchment(a) {
    const same = () => RF.area.key(A()) === RF.area.key(a);
    if (!a.name) {
      RF.data.net(a.region).then((N) => {
        const rivers = RF.data.tiles.info()?.regions?.find((r) => r.id === a.region)?.rivers || [];
        const top = a.outlets.slice().sort((x, y) => N.a[y] - N.a[x])[0], name = rivers[N.r[top]];
        if (name && same()) { RF.setArea(Object.assign({}, A(), { name })); renderChip(); syncBtn(); }
      }).catch(() => {});
    }
    M.catchment?.outline?.(a.region, a.outlets).then((o) => {
      if (!o || !same()) return;
      RF.setArea(Object.assign({}, A(), { geometry: o.geojson, bounds: o.bounds }));
      drawOutline();
    }).catch(() => {});
  }

  RF.on("area", () => {
    drawOutline(); refresh(); syncBtn(); M.updateHint?.();
  });
  RF.on("model", () => { if (A()) refresh(); });
  RF.on("runs", () => { if (A()) refresh(); });
  M.onIndex(() => { drawOutline(); if (A()) refresh(); });

  /** Fit the map to the area. */
  M.area.fit = (opts = {}) => {
    const b = M.area.startBounds(); if (!b || !M.map) return;
    M.map.fitBounds(b, Object.assign({ padding: M.padding(), duration: 600, maxZoom: 13 }, opts));
  };
  /** [[w, s], [e, n]] of the area (a catchment's once traced or its runs found; else its region's), or null. */
  M.area.startBounds = () => {
    const a = A(); if (!a) return null;
    const b = RF.area.bbox(a) || state.result?.bounds || (a.region ? RF.area.bbox({ kind: "region", region: a.region }) : null);
    return b ? [[b[0], b[1]], [b[2], b[3]]] : null;
  };

  // ---------- choosing an area ----------
  /** Set the area (and fit to it when it is not drawn in view). */
  function use(a, fit) {
    closeMenu();
    const next = RF.setArea(a);
    if (next && fit) M.area.fit();
  }
  /** The part of the map not under the side panel (desktop), as [w, s, e, n]. */
  function visibleBox() {
    const map = M.map, { clientWidth: w, clientHeight: h } = map.getContainer();
    const panel = !M.isPhone() ? document.querySelector(".map-panel:not([data-collapsed])") : null;
    const left = panel ? Math.min(w - 40, panel.offsetLeft + panel.offsetWidth) : 0;
    const a = map.unproject([left, 0]), b = map.unproject([w, h]);
    return [a.lng, b.lat, b.lng, a.lat];
  }
  function regionSelect() {
    const groups = {};
    RF.data.regions().forEach((r) => { (groups[r.group] ||= []).push(r); });
    const cur = A()?.kind === "region" ? A().region : M.focus?.id || "";
    const sel = el("select", { class: "rf-select", id: "map-area-region", "aria-label": "Use a region as the area" },
      el("option", { value: "", text: "Choose a region…" }),
      ...Object.entries(groups).map(([g, rs]) => el("optgroup", { label: g }, ...rs.map((r) => el("option", { value: r.id, text: r.title, selected: r.id === cur && A()?.kind === "region" })))));
    sel.addEventListener("change", () => { if (sel.value) use({ kind: "region", region: sel.value }, true); });
    return sel;
  }
  function menuItem(text, sub, fn, extra = {}) {
    return el("button", Object.assign({ type: "button", class: "map-area-item", role: "menuitem", onclick: fn }, extra),
      el("strong", { text }), sub ? el("span", { text: sub }) : null);
  }
  function openMenu() {
    if (!M.map) return;
    if (menu) { closeMenu(); return; }
    cancelDraw();
    const shaded = M.catchment?.current?.();
    const coarse = window.matchMedia("(pointer: coarse)").matches;
    menu = el("div", { class: "map-area-menu", role: "menu", "aria-label": "Choose an area" },
      el("div", { class: "map-area-menu-head" }, el("strong", { text: "Rank runs in an area" }),
        el("button", { type: "button", class: "rf-btn rf-btn--quiet rf-iconbtn map-area-x", "aria-label": "Close", html: icon("close"), onclick: closeMenu })),
      el("p", { class: "rf-note", text: "Predicted runs, reach scores and Top rivers then cover only this area, with each run whole." }),
      menuItem("Draw a box", coarse ? "Drag a finger across the map" : "Drag across the map", () => startBox()),
      menuItem("Draw a shape", "Tap its corners, then Done", () => startPoly()),
      menuItem("This map view", "Everything in view now", () => use({ kind: "view", box: visibleBox() }, false)),
      shaded ? menuItem("The shaded catchment", shaded.name ? `Everything draining to ${shaded.name}` : "Everything draining to the selection",
        () => use({ kind: "catch", region: shaded.region, outlets: shaded.outlets, name: shaded.name, geometry: shaded.geojson, bounds: shaded.bounds }, false)) : null,
      el("label", { class: "map-area-reg", for: "map-area-region" }, el("strong", { text: "A region" }), regionSelect()),
      A() ? menuItem("Clear the area", "Back to the runs of the rivers in view", () => clear(), { "data-act": "clear" }) : null);
    M.map.getContainer().parentElement.append(menu);
    menu.querySelector("button.map-area-item")?.focus({ preventScroll: true });
    btn?.setAttribute("aria-expanded", "true");
    setTimeout(() => document.addEventListener("pointerdown", outside, true), 0);
  }
  function outside(e) { if (menu && !menu.contains(e.target) && !btn.contains(e.target)) closeMenu(); }
  function closeMenu() {
    if (!menu) return;
    menu.remove(); menu = null;
    document.removeEventListener("pointerdown", outside, true);
    btn?.setAttribute("aria-expanded", "false");
  }
  M.area.openMenu = openMenu;
  function clear() { closeMenu(); RF.setArea(null); }

  // ---------- drawing: a box (drag) or a shape (tap the corners) ----------
  let ended = 0;   // when a drawing ended: the click that follows the last pointer up must not select anything
  M.area.drawing = () => mode || (performance.now() - ended < 350 ? "ended" : null);
  const container = () => M.map.getCanvasContainer();
  const px = (e) => { const r = container().getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  let down = null, touchAction = "";
  function showDraw(features) { M.map.getSource("area-draw")?.setData({ type: "FeatureCollection", features }); }
  function setBar(text, buttons) {
    bar?.remove();
    bar = el("div", { class: "map-area-draw", role: "status" }, el("span", { class: "map-area-draw-text", text }), el("span", { class: "rf-row map-area-draw-acts" }, ...buttons));
    M.map.getContainer().parentElement.append(bar);
  }
  function lockMap(on) {
    const m = M.map;
    // touchZoomRotate keeps its rotation off when enabled again (disableRotation in 90-page.js)
    ["dragPan", "boxZoom", "doubleClickZoom", "touchZoomRotate"].forEach((h) => { if (m[h]) { if (on) m[h].disable(); else m[h].enable(); } });
  }
  function startBox() {
    closeMenu(); cancelDraw();
    mode = "box";
    lockMap(true);
    const c = container();
    touchAction = c.style.touchAction; c.style.touchAction = "none"; c.style.cursor = "crosshair"; M.map.getCanvas().style.cursor = "crosshair";
    c.addEventListener("pointerdown", boxDown);
    setBar(window.matchMedia("(pointer: coarse)").matches ? "Drag a finger across the area" : "Drag across the area",
      [el("button", { type: "button", class: "rf-btn", onclick: cancelDraw }, "Cancel")]);
  }
  function boxDown(e) {
    if (mode !== "box" || (e.pointerType === "mouse" && e.button !== 0)) return;
    e.preventDefault(); e.stopPropagation();
    down = { id: e.pointerId, p: px(e) };
    try { container().setPointerCapture(e.pointerId); } catch (er) { /* old browsers */ }
    container().addEventListener("pointermove", boxMove);
    container().addEventListener("pointerup", boxUp);
    container().addEventListener("pointercancel", boxUp);
  }
  const boxOf = (a, b) => { const p = M.map.unproject(a), q = M.map.unproject(b); return [Math.min(p.lng, q.lng), Math.min(p.lat, q.lat), Math.max(p.lng, q.lng), Math.max(p.lat, q.lat)]; };
  function boxMove(e) {
    if (!down || e.pointerId !== down.id) return;
    e.preventDefault();
    const b = boxOf(down.p, px(e));
    showDraw([{ type: "Feature", properties: {}, geometry: { type: "Polygon", coordinates: [boxRing(b)] } }]);
  }
  function boxUp(e) {
    if (!down || e.pointerId !== down.id) return;
    const p = px(e), far = Math.hypot(p[0] - down.p[0], p[1] - down.p[1]) >= 10, b = boxOf(down.p, p);
    const c = container();
    c.removeEventListener("pointermove", boxMove); c.removeEventListener("pointerup", boxUp); c.removeEventListener("pointercancel", boxUp);
    down = null;
    if (e.type === "pointercancel" || !far) { showDraw([]); return; }   // a tap: keep drawing
    endDraw();
    use({ kind: "box", box: b }, false);
  }

  function startPoly() {
    closeMenu(); cancelDraw();
    mode = "poly"; pts = []; hover = null;
    M.map.doubleClickZoom.disable();
    M.map.getCanvas().style.cursor = "crosshair";
    M.map.on("click", polyClick); M.map.on("mousemove", polyMove); M.map.on("dblclick", polyDbl);
    polyBar();
  }
  function polyBar() {
    const n = pts.length;
    setBar(n < 3 ? `Tap the corners of the area (${n} of at least 3)` : `${n} corners: tap more, the first one or Done`, [
      el("button", { type: "button", class: "rf-btn", disabled: !n, onclick: () => { pts.pop(); drawPoly(); polyBar(); } }, "Undo"),
      el("button", { type: "button", class: "rf-btn rf-btn--primary", disabled: n < 3, onclick: finishPoly }, "Done"),
      el("button", { type: "button", class: "rf-btn", onclick: cancelDraw }, "Cancel")]);
  }
  function drawPoly() {
    const f = [], line = hover && pts.length ? [...pts, hover] : pts.slice();
    if (pts.length >= 3) f.push({ type: "Feature", properties: {}, geometry: { type: "Polygon", coordinates: [close(line)] } });
    else if (line.length >= 2) f.push({ type: "Feature", properties: {}, geometry: { type: "LineString", coordinates: line } });
    pts.forEach((p, i) => f.push({ type: "Feature", properties: { first: i === 0 ? 1 : 0 }, geometry: { type: "Point", coordinates: p } }));
    showDraw(f);
  }
  const near = (a, b, tol) => { const p = M.map.project(a), q = M.map.project(b); return Math.hypot(p.x - q.x, p.y - q.y) <= tol; };
  function polyClick(e) {
    if (mode !== "poly") return;
    const ll = [e.lngLat.lng, e.lngLat.lat], tol = window.matchMedia("(pointer: coarse)").matches ? 22 : 12;
    if (pts.length >= 3 && near(pts[0], ll, tol)) { finishPoly(); return; }
    if (pts.length && near(pts[pts.length - 1], ll, 4)) return;   // the second click of a double click
    if (pts.length >= 199) return;
    pts.push(ll); drawPoly(); polyBar();
  }
  function polyMove(e) { if (mode === "poly" && pts.length) { hover = [e.lngLat.lng, e.lngLat.lat]; drawPoly(); } }
  function polyDbl(e) { if (mode === "poly") { e.preventDefault(); if (pts.length >= 3) finishPoly(); } }
  function finishPoly() {
    if (pts.length < 3) return;
    const ring = pts.slice();
    endDraw();
    use({ kind: "poly", ring }, false);
  }

  function endDraw() {
    if (!mode) return;
    const c = container();
    if (mode === "box") { c.removeEventListener("pointerdown", boxDown); c.style.touchAction = touchAction; lockMap(false); }
    if (mode === "poly") { M.map.off("click", polyClick); M.map.off("mousemove", polyMove); M.map.off("dblclick", polyDbl); M.map.doubleClickZoom.enable(); }
    c.style.cursor = ""; M.map.getCanvas().style.cursor = "";
    mode = null; pts = []; hover = null; down = null; ended = performance.now();
    showDraw([]);
    bar?.remove(); bar = null;
  }
  function cancelDraw() { endDraw(); }
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    if (mode) { cancelDraw(); e.stopPropagation(); } else if (menu) { closeMenu(); btn?.focus(); }
  });

  // ---------- the button and the chip ----------
  function syncBtn() {
    if (!btn) return;
    btn.classList.toggle("is-on", !!A());
    btn.setAttribute("aria-label", A() ? `Area: ${RF.area.label(A())}. Change or clear it` : "Choose an area to rank runs in");
    btn.title = A() ? `Area: ${RF.area.label(A())}` : "Rank runs in an area";
  }
  function chipStatus() {
    if (state.status === "loading") {
      const p = state.progress;
      return p?.total ? `Loading the area: ${fmt.int(p.done)} of ${fmt.int(p.total)} tiles${p.bytes ? ` (${(p.bytes / 1e6).toFixed(1)} MB)` : ""}…` : "Finding the runs…";
    }
    if (state.status === "error") return state.error?.code === "large" ? `Too large (${(state.error.bytes / 1e6).toFixed(0)} MB to load): choose a smaller area` : "Could not load the area";
    if (state.status === "ok") {
      const rs = state.result.runs, cand = rs.filter((r) => r.status !== "listed").length;
      return `${fmt.int(rs.length)} run${rs.length === 1 ? "" : "s"}, ${fmt.int(cand)} not in the guides`;
    }
    return "";
  }
  function renderChip() {
    const a = A();
    if (!chip) return;
    chip.hidden = !a;
    if (!a) { chip.replaceChildren(); return; }
    chip.dataset.status = state.status;
    chip.replaceChildren(
      el("span", { class: "map-area-chip-ic", html: ICON }),
      el("span", { class: "map-area-chip-text" }, el("strong", { text: RF.area.label(a) }), el("span", { class: "map-area-chip-st", role: "status", text: chipStatus() })),
      el("span", { class: "map-area-chip-acts" },
        el("button", { type: "button", class: "rf-btn", onclick: () => RF.go("top"), disabled: state.status === "error", title: "Rank this area's runs on Top rivers" }, "Top rivers"),
        el("button", { type: "button", class: "rf-btn rf-btn--quiet", onclick: openMenu, "aria-haspopup": "menu" }, "Change"),
        el("button", { type: "button", class: "rf-btn rf-btn--quiet rf-iconbtn map-area-clear", "aria-label": "Clear the area", title: "Clear the area", html: icon("close"), onclick: clear })));
  }
  M.area.build = (root) => {
    btn = el("button", { type: "button", class: "rf-btn rf-iconbtn map-area-btn", "aria-haspopup": "menu", "aria-expanded": "false", html: ICON, onclick: openMenu });
    chip = el("div", { class: "map-area-chip", role: "region", "aria-label": "Area", hidden: true });
    root.append(btn, chip);
    syncBtn(); renderChip();
  };
  M.onData(() => { if (A() && state.status === "idle") refresh(); });
})();
