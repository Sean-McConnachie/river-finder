/* Rain map (rf-3kq): the rain field itself, past or next 1 to 24 h, over the base map like a radar map; but model
   rain: ECMWF IFS on its 0.1° grid (via Open-Meteo), and the past hours are the model's short-range forecast.
   Files (the standalone site only, as the river layer): index.json `overlay` and rainmap_<obs|fc>_<x>h.png from the
   hourly job (format: src/river_finder/rainfall/overlay.py): 8-bit palette PNGs, one pixel per cell (palette index =
   colour class of overlay.breaks_mm, 0 = transparent), rows north to south and uniform in latitude. They are decoded
   here (inflate through DecompressionStream), each canvas row is taken from the cell row under its latitude (MapLibre
   stretches an image linearly in Web Mercator between its corners) and painted with the theme's ramp of the river
   layer (57-rain.js) into a canvas source under the region outlines, cells drawn sharp ("nearest").
   A child of the Rain group: the group's Past / Next and hours steer it and the river layer together; its own
   opacity. Same 12 h staleness rule as the river layer (RF.rain.staleHours). Owner: map agent. */
(() => {
  "use strict";
  const RF = window.RF, M = RF.mapkit, Rn = RF.rain, { el } = RF.util;
  const FORMAT = "river-finder rain overlay v1";
  const SRC = "src-rainmap", LAYER = "rainmap", ID = "rain-map";
  const ROWS_PER_CELL = 8, TRACE_ALPHA = 153, TIMEOUT_MS = 20e3, TICK_MS = 60e3, KEEP = 24;
  const UNAVAILABLE = "Rain map unavailable";
  const MSG = {
    missing: "Rain map: not in the published rain files yet (the next hourly update adds it).",
    format: `${UNAVAILABLE}: the rain map files have an unknown format.`,
    network: `${UNAVAILABLE}: the rain map files did not load.`,
    window: `${UNAVAILABLE} for this window.`,
  };
  const CAVEAT = "ECMWF model rain, not radar";

  M.prefs.rainMap = Object.assign({ opacity: 0.7 }, M.prefs.rainMap || {});
  const opacity = () => Math.min(1, Math.max(0.1, +M.prefs.rainMap.opacity || 0.7));
  const W = () => M.prefs.rain || { mode: "past", x: 24 }; // the Rain group's window (57-rain.js)
  const fail = (code, message) => Object.assign(new Error(message || MSG[code] || UNAVAILABLE), { code });

  // ---------- PNG (8-bit or packed palette, not interlaced) ----------
  const SIG = [137, 80, 78, 71, 13, 10, 26, 10];
  async function inflate(bytes) {
    const ds = new DecompressionStream("deflate"); // zlib-wrapped, as PNG's IDAT
    return new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(ds)).arrayBuffer());
  }
  /** A palette PNG -> {width, height, index}: the palette index of every pixel, rows top to bottom. */
  async function decodePng(input) {
    const b = input instanceof Uint8Array ? input : new Uint8Array(input);
    if (b.length < 20 || SIG.some((v, i) => b[i] !== v)) throw fail("format");
    const dv = new DataView(b.buffer, b.byteOffset, b.byteLength), parts = [];
    let p = 8, w = 0, h = 0, depth = 0, type = -1, lace = 0, size = 0;
    while (p + 12 <= b.length) {
      const n = dv.getUint32(p), t = String.fromCharCode(b[p + 4], b[p + 5], b[p + 6], b[p + 7]);
      if (p + 12 + n > b.length) throw fail("format");
      if (t === "IHDR") { w = dv.getUint32(p + 8); h = dv.getUint32(p + 12); depth = b[p + 16]; type = b[p + 17]; lace = b[p + 20]; }
      else if (t === "IDAT") { parts.push(b.subarray(p + 8, p + 8 + n)); size += n; }
      else if (t === "IEND") break;
      p += 12 + n;
    }
    if (type !== 3 || lace !== 0 || ![1, 2, 4, 8].includes(depth) || !w || !h || !size) throw fail("format");
    const z = new Uint8Array(size);
    parts.reduce((o, x) => { z.set(x, o); return o + x.length; }, 0);
    const raw = await inflate(z), stride = Math.ceil((w * depth) / 8);
    if (raw.length < h * (stride + 1)) throw fail("format");
    const out = new Uint8Array(w * h), cur = new Uint8Array(stride), prev = new Uint8Array(stride);
    const per = 8 / depth, mask = (1 << depth) - 1;
    for (let r = 0; r < h; r++) {
      const at = r * (stride + 1), f = raw[at];
      if (f > 4) throw fail("format");
      for (let i = 0; i < stride; i++) { // filters with 1 byte per pixel (bit depth <= 8)
        const x = raw[at + 1 + i], a = i ? cur[i - 1] : 0, u = prev[i], c = i ? prev[i - 1] : 0;
        let v = x;
        if (f === 1) v = x + a;
        else if (f === 2) v = x + u;
        else if (f === 3) v = x + ((a + u) >> 1);
        else if (f === 4) { const q = a + u - c, pa = Math.abs(q - a), pb = Math.abs(q - u), pc = Math.abs(q - c); v = x + (pa <= pb && pa <= pc ? a : pb <= pc ? u : c); }
        cur[i] = v & 255;
      }
      if (depth === 8) out.set(cur.subarray(0, w), r * w);
      else for (let q = 0; q < w; q++) out[r * w + q] = (cur[(q / per) | 0] >> ((per - 1 - (q % per)) * depth)) & mask;
      prev.set(cur);
    }
    return { width: w, height: h, index: out };
  }

  // ---------- placing and painting ----------
  const mercY = (lat) => Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360));
  const latOf = (y) => ((2 * Math.atan(Math.exp(y)) - Math.PI / 2) * 180) / Math.PI;
  /** For each of H canvas rows, evenly spaced in Web Mercator from the north edge to the south edge, the image row
   *  (ny rows evenly spaced in latitude) under the row's centre. */
  function mercRows(north, south, ny, H) {
    const yN = mercY(north), yS = mercY(south), step = (north - south) / ny, rows = new Int32Array(H);
    for (let r = 0; r < H; r++) rows[r] = Math.min(ny - 1, Math.max(0, Math.floor((north - latOf(yN + ((yS - yN) * (r + 0.5)) / H)) / step)));
    return rows;
  }
  /** RGBA (w x rows.length) from the classes: canvas row r shows image row rows[r]; ramp[k - 1] = colour of class k
   *  ([r, g, b]); class 0 (and any class past the ramp) transparent, class 1 (a trace) faint. */
  function paintRgba(index, w, rows, ramp, out) {
    for (let r = 0; r < rows.length; r++) {
      const src = rows[r] * w;
      for (let q = 0; q < w; q++) {
        const k = index[src + q], o = (r * w + q) * 4, c = k ? ramp[k - 1] : null;
        if (!c) { out[o] = out[o + 1] = out[o + 2] = out[o + 3] = 0; continue; }
        out[o] = c[0]; out[o + 1] = c[1]; out[o + 2] = c[2]; out[o + 3] = k === 1 ? TRACE_ALPHA : 255;
      }
    }
    return out;
  }

  // ---------- the index ----------
  /** The rain map's state from index.json: {status: "ok", ov, generated} or {status: "error", code, message}. */
  function fromIndex(ix, now = Date.now()) {
    const err = (code, message) => ({ status: "error", code, message: message || MSG[code] });
    if (!ix) return err("network");
    const gen = Rn.parseTime(ix.generated), ov = ix.overlay;
    if (!gen) return err("format");
    if ((now - gen.getTime()) / 3600e3 > Rn.staleHours) return err("stale", `${UNAVAILABLE}: the last update was ${Rn.age(gen)}.`);
    if (ov == null) return err("missing");
    const b = ov.bounds;
    if (ov.format !== FORMAT || !ov.images || !Array.isArray(b) || b.length !== 4 || !(b[3] > b[1] && b[2] > b[0])
      || !Array.isArray(ov.breaks_mm) || !ov.width || !ov.height) return err("format");
    return { status: "ok", ov, generated: gen };
  }
  /** The image of a window: mode "past" | "next", x hours (null when not published). */
  const entry = (ov, mode, x) => ov?.images?.[mode === "next" ? "fc" : "obs"]?.[String(x)] || null;

  // ---------- words ----------
  const zone = (t) => t.replace(/ (NZ[DS]T|UTC)$/, "");
  /** "Sun 21:00 to Mon 21:00 NZDT"; "Mon 18:00 to 21:00 NZDT" within one day. */
  function between(a, b) {
    const s = Rn.time(a, { day: true }), e = Rn.time(b, { day: true });
    return `${zone(s)} to ${s.split(" ")[0] === e.split(" ")[0] && /^\D/.test(e) ? e.slice(e.indexOf(" ") + 1) : e}`;
  }
  const hoursOld = (t) => { const h = Math.max(0, (Date.now() - t.getTime()) / 3600e3); return `${h < 10 ? h.toFixed(1).replace(/\.0$/, "") : Math.round(h)} h old`; };
  /** "Past 24 h to 21:00 NZDT" / "Next 6 h from 21:00 NZDT". */
  function label(e, mode = W().mode, x = W().x) {
    const t = Rn.parseTime(mode === "next" ? e?.start : e?.end);
    return mode === "next" ? `Next ${x} h${t ? ` from ${Rn.time(t)}` : ""}` : `Past ${x} h${t ? ` to ${Rn.time(t)}` : ""}`;
  }
  /** The ECMWF run behind a window: "run 13:00 NZDT, 8 h old" (past: the newest of its runs). */
  function runText(e, mode = W().mode) {
    const r = Rn.parseTime((e?.runs || []).slice(-1)[0]);
    return r ? `${mode === "next" ? "" : "newest "}run ${Rn.time(r)}, ${hoursOld(r)}` : "";
  }

  // ---------- state ----------
  let st = { status: "idle" }, indexP = null, painted = "", canvas = null, ctx = null, coords = null, timer = null;
  const images = new Map(); // file|sha -> Promise<{width, height, index}>
  const keyOf = (e) => `${e.file}|${e.sha256 || ""}`;

  async function get(url) {
    const ctl = typeof AbortController === "function" ? new AbortController() : null;
    const t = ctl ? setTimeout(() => ctl.abort(), TIMEOUT_MS) : 0;
    try {
      const res = await fetch(url, { cache: "no-cache", credentials: "omit", signal: ctl?.signal });
      if (!res.ok) throw fail("network", `${MSG.network} (HTTP ${res.status})`);
      return new Uint8Array(await res.arrayBuffer());
    } catch (e) { throw e.code ? e : fail("network"); } finally { clearTimeout(t); }
  }
  function image(e, ov) {
    const k = keyOf(e);
    if (!images.has(k)) {
      const p = get(`${Rn.base}${encodeURIComponent(e.file)}`).then(decodePng).then((img) => {
        if (img.width !== ov.width || img.height !== ov.height) throw fail("format");
        return img;
      });
      p.catch(() => images.delete(k)); // tried again next time
      images.set(k, p);
      while (images.size > KEEP) images.delete(images.keys().next().value);
    }
    return images.get(k);
  }

  /** Read the index (RF.rain.index: cached, refetched once 15 min old) and redraw when the state changed. */
  function refresh() {
    if (indexP) return indexP;
    indexP = Rn.index().then((ix) => fromIndex(ix), (e) => ({ status: "error", code: e.code || "network",
      message: ["host", "off", "browser"].includes(e.code) ? e.message : MSG.network })).then((s) => {
      const changed = s.status !== st.status || s.code !== st.code || s.generated?.getTime() !== st.generated?.getTime() || s.ov !== st.ov;
      st = s;
      if (changed) { painted = ""; draw(); notify(); }
    }).finally(() => { indexP = null; });
    return indexP;
  }

  function notify() { M.updateNote(ID); M.updateNote("rain"); M.renderLegend(); }

  /** Paint the wanted window into the canvas source (adding source and layer the first time) and show it. */
  async function draw() {
    const map = M.map;
    if (!M.ready || !map) return;
    const on = M.isVisible(ID), e = st.status === "ok" ? entry(st.ov, W().mode, W().x) : null;
    if (!on || !e) { M.vis(LAYER, false); return; }
    const ov = st.ov, theme = M.isDark() ? "dark" : "light", want = `${keyOf(e)}|${theme}`;
    if (want === painted && map.getLayer(LAYER)) { M.vis(LAYER, true); return; }
    let img;
    try { img = await image(e, ov); } catch (err) {
      if (st.ov === ov) { st = { status: "error", code: err.code || "network", message: err.message }; notify(); }
      M.vis(LAYER, false);
      return;
    }
    const now = st.status === "ok" ? entry(st.ov, W().mode, W().x) : null;
    if (!now || keyOf(now) !== keyOf(e) || !M.isVisible(ID)) return; // another window or state meanwhile
    const H = img.height * ROWS_PER_CELL, [w, s, east, n] = ov.bounds;
    if (!canvas) canvas = document.createElement("canvas");
    if (canvas.width !== img.width || canvas.height !== H) { canvas.width = img.width; canvas.height = H; ctx = null; }
    ctx ||= canvas.getContext("2d");
    const px = ctx.createImageData(img.width, H);
    paintRgba(img.index, img.width, mercRows(n, s, img.height, H), M.rain.ramp().map(M.hexRgb), px.data);
    ctx.putImageData(px, 0, 0);
    const c = [[w, n], [east, n], [east, s], [w, s]], src = map.getSource(SRC);
    if (!src) {
      map.addSource(SRC, { type: "canvas", canvas, coordinates: c, animate: false });
      M.addLayer({ id: LAYER, type: "raster", source: SRC, layout: { visibility: "none" },
        paint: { "raster-opacity": opacity(), "raster-resampling": "nearest", "raster-fade-duration": 0 } }, "regions", "regions-fill");
    } else {
      if (JSON.stringify(c) !== coords) src.setCoordinates(c);
      src.play(); src.pause(); // upload the new pixels
    }
    coords = JSON.stringify(c);
    painted = want;
    M.vis(LAYER, true);
    map.triggerRepaint();
    // the other windows of the hour are a few kB each: fetch them now so switching is instant
    for (const k of ["obs", "fc"]) for (const x of Rn.windows) { const o = entry(ov, k === "fc" ? "next" : "past", x); if (o) image(o, ov).catch(() => {}); }
  }

  /** The layer's apply (and the Rain group's window buttons, 57-rain.js): show, hide or repaint. */
  function sync() {
    if (!M.ready) return;
    if (!M.isVisible(ID)) { M.vis(LAYER, false); return; }
    if (st.status === "idle" || !indexP) refresh();
    draw();
    startTimer();
  }

  function startTimer() {
    if (timer) return;
    timer = setInterval(tick, TICK_MS);
    document.addEventListener("visibilitychange", tick);
  }
  function tick() {
    if (document.visibilityState === "hidden" || !M.isVisible(ID)) return;
    refresh().then(() => {
      document.querySelectorAll("[data-rainmap-age]").forEach((x) => { x.textContent = Rn.age(x.dataset.rainmapAge); });
      M.updateNote(ID); M.updateNote("rain"); // ages moved on
    });
  }

  // ---------- panel ----------
  /** Its row in the tree: what it is, or why it is not drawn. With the river layer off, the Rain group's note is this
   *  with the window and age (57-rain.js); with it on, the group's note gives them (same files, same window). */
  function note(full = false) {
    if (!M.isVisible(ID)) return "ECMWF model rain on 0.1° cells";
    if (st.status === "error") return st.message;
    if (st.status !== "ok") return "Loading the rain map…";
    const e = entry(st.ov, W().mode, W().x);
    if (!e) return MSG.window;
    return full ? `${label(e)} · updated ${Rn.age(st.generated)}` : `${CAVEAT} · 0.1° cells`;
  }

  function rowKey() {
    const r = M.rain.ramp();
    return el("span", { class: "map-rainmap-key", "aria-hidden": "true" }, ...[1, 4, 6, 2, 5, 3].map((k) => el("span", { style: `--c:${r[k]}` })));
  }

  function controls() {
    const v = Math.round(opacity() * 100), out = el("output", { class: "num", for: "map-rainmap-op", text: `${v}%` });
    const input = el("input", { type: "range", id: "map-rainmap-op", min: 10, max: 100, step: 5, value: v });
    input.addEventListener("input", () => {
      M.prefs.rainMap.opacity = +input.value / 100; M.savePrefs();
      out.textContent = `${input.value}%`;
      if (M.map?.getLayer(LAYER)) M.map.setPaintProperty(LAYER, "raster-opacity", opacity());
    });
    return el("div", { class: "map-slider map-rainmap-ctl" },
      el("div", { class: "map-slider-row" }, el("label", { for: "map-rainmap-op", text: "Rain map opacity" }), out), input);
  }

  function scale(breaks) {
    const r = M.rain.ramp(), labs = breaks.map((b, k) => `${+b}${k === breaks.length - 1 ? "+" : ""}`);
    return el("span", { class: "map-rain-scale", role: "img", "aria-label": `Colour steps from ${labs.join(", ")} mm` },
      ...r.slice(0, breaks.length).map((c, k) => el("span", { class: "map-rain-step" },
        el("span", { class: `map-rain-sw${k === 0 ? " map-rain-sw--trace" : ""}`, style: `--c:${c}` }), el("span", { class: "map-rain-lab num", text: labs[k] }))));
  }

  function legend() {
    const title = (t) => el("div", { class: "map-legend-title", text: t }), box = (...k) => el("div", { class: "map-legend-block map-rain-legend" }, ...k);
    const e = st.status === "ok" ? entry(st.ov, W().mode, W().x) : null;
    if (!e) return box(title("Rain map"), el("p", { class: "map-rain-note", text: st.status === "error" ? st.message : st.status === "ok" ? MSG.window : "Loading the rain map…" }));
    const next = W().mode === "next", a = Rn.parseTime(e.start), b = Rn.parseTime(e.end), run = runText(e);
    const miss = (e.missing_hours || []).length;
    return box(title(`Rain map, ${label(e).replace(/^./, (c) => c.toLowerCase())}, mm`), scale(st.ov.breaks_mm),
      el("p", { class: "map-rain-note" }, `${CAVEAT}${run ? ` · ${run}` : ""}`),
      el("p", { class: "rf-note" }, `${a && b ? `${between(a, b)}` : ""}${e.max_mm != null ? ` · wettest cell ${Rn.fmt.mm(e.max_mm)} mm` : ""}${miss ? ` · ${miss} h without data (counted as no rain)` : ""}. Updated `,
        el("span", { dataset: { rainmapAge: st.generated.toISOString() }, text: Rn.age(st.generated) }), "."),
      el("p", { class: "rf-note" }, next
        ? "The forecast of one ECMWF IFS run, on its 0.1° grid (cells about 8 by 11 km), raw model values, not adjusted to rain gauges."
        : "Not measured rain: the past hours are the model's short-range forecast (the first hours of recent ECMWF IFS runs), on its 0.1° grid (cells about 8 by 11 km), raw model values, not adjusted to rain gauges."));
  }

  // ---------- registration ----------
  if (Rn.enabled) {
    M.defineLayer({ id: ID, parent: "rain", after: "rain-net", label: "Rain map", note, defaultOn: true, swatch: "none",
      rowKey, controls, legendBlock: legend, mini: true, apply: sync });
  }

  M.rainMap = { sync, note, decodePng, mercRows, paintRgba, fromIndex, entry, label, between, FORMAT, ROWS_PER_CELL,
    get state() { return st; } };
})();
