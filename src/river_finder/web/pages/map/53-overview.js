/* National overview (site, bead rf-7e7): the larger rivers of all New Zealand (catchment from 20 km², simplified;
   tiles/overview.bin.gz, river_finder.webtiles) coloured by the current model's score (national percentile, red low to
   green high), drawn wherever the detail tiles are not loaded: zoomed out everywhere, zoomed in outside the loaded
   tiles. Each overview reach carries its detail tile (t), and a filter hides the reaches of the loaded tiles, so a reach
   is never drawn twice and the overview and the detail meet without a gap. A tap gives a reach of the piece (its card
   says to zoom in for its numbers; Details loads its tiles). Owner: map agent. */
(() => {
  "use strict";
  const RF = window.RF, M = RF.mapkit;
  if (!M.tiled) return;
  const EMPTY = { type: "FeatureCollection", features: [] };
  let OV = null, models = [], hidden = "";

  const short = (id) => (RF.models.get(id)?.title || id || "").split(":")[0];
  const modelIdx = () => { const k = models.indexOf(RF.state.model); return k >= 0 ? k : models.indexOf(RF.models.default) >= 0 ? models.indexOf(RF.models.default) : 0; };
  const modelName = () => (models.length ? `Model ${short(models[modelIdx()])}` : "Score");

  M.defineLayer({ id: "overview", parent: "rivers", after: "score", label: "Larger rivers when zoomed out", defaultOn: true,
    note: () => `Rivers from 20 km², by ${modelName()} (national percentile), where the detail is not loaded`,
    colors: [{ key: "lo", token: "--score-lo", label: "low score" }, { key: "mid", token: "--score-mid", label: "middle" }, { key: "hi", token: "--score-hi", label: "high score" }],
    legend: "Larger river (zoomed out): low to high score", count: () => OV?.n ?? null, apply: paint });

  // "zoom" must be the input of a top-level interpolate, so the data terms go into each stop (w: 0..1 by catchment area).
  const width = ["interpolate", ["linear"], ["zoom"], 5, ["+", 0.35, ["*", 1.1, ["get", "w"]]], 8, ["+", 0.6, ["*", 1.8, ["get", "w"]]],
    11, ["+", 1, ["*", 2.6, ["get", "w"]]], 15, ["+", 1.6, ["*", 3.4, ["get", "w"]]]];
  // A reach of ~250 m is far under a pixel zoomed out and MapLibre's tiler drops it, so the overview draws pieces: the
  // reaches of one river (chain order) within one detail tile and one score class of the current model (quarters)
  // joined into a line, coloured by their mean score. Rebuilt when the model changes. A tap gives the piece's first reach.
  const CLASS = (v) => (v > 100 ? 4 : Math.min(3, Math.floor(v / 25)));
  M.layerInits.push(() => {
    M.map.addSource("src-ov", { type: "geojson", data: EMPTY, tolerance: 0.5 });
    M.addLayer({ id: "ov-line", type: "line", source: "src-ov", layout: { "line-cap": "round", "line-join": "round", "line-sort-key": ["get", "w"] },
      paint: { "line-color": "#888", "line-width": width, "line-opacity": 0.9 } }, "network");
    M.clickable({ layers: ["ov-line"], priority: 42, feature: (f) => {
      const p = f.properties, rid = M.ridOf(p.rk), R = M.Rof(rid);
      const name = R?.segments && M.has(R, p.i) && R.segments.r[p.i] >= 0 ? R.segments.rivers[R.segments.r[p.i]] : "River";
      return { kind: "reach", region: rid, id: `${rid}:reach:${p.i}`, seg: p.i, name, geometry: f.geometry, overview: true };
    } });
  });

  /** The pieces for model index k: consecutive reaches of one chain, region, tile and score class; mean score, widest. */
  function pieces(k) {
    const out = [], m = models[k], S = m ? OV.s[m] : null, xy = OV.xy, off = OV.off;
    let cur = null;
    const close = () => {
      if (!cur) return;
      out.push({ type: "Feature", properties: { rk: cur.rk, i: cur.i, t: cur.t, w: cur.w / 255, s: cur.n ? Math.round(cur.sum / cur.n) : 255 },
        geometry: { type: "LineString", coordinates: cur.c } });
      cur = null;
    };
    for (let j = 0; j < OV.n; j++) {
      const v = S ? S[j] : 255, c = CLASS(v);
      if (!cur || OV.brk[j] || OV.rk[j] !== cur.rk || OV.t[j] !== cur.t || c !== cur.cls) {
        // a new piece starts where the last one ended (no gap in the line)
        const join = cur && !OV.brk[j] ? cur.c[cur.c.length - 1] : null;
        close();
        cur = { rk: OV.rk[j], i: OV.ri[j], t: OV.t[j], cls: c, w: 0, c: join ? [join] : [], sum: 0, n: 0 };
      }
      for (let q = off[j] + (cur.c.length ? 1 : 0); q < off[j + 1]; q++) cur.c.push([xy[2 * q], xy[2 * q + 1]]);
      if (cur.c.length === 1) cur.c.push(cur.c[0]);
      if (OV.w[j] > cur.w) cur.w = OV.w[j];
      if (v <= 100) { cur.sum += v; cur.n++; }
    }
    close();
    return out;
  }
  let drawnModel = -1;
  function draw() {
    if (!OV) return;
    const k = modelIdx(); if (k === drawnModel) return;
    drawnModel = k;
    const feats = pieces(k);
    M.map.getSource("src-ov")?.setData({ type: "FeatureCollection", features: feats });
    return feats.length;
  }

  async function load() {
    try { OV = await RF.data.tiles.overview(); } catch (e) { console.error(e); RF.util.toast("Could not load the national overview."); return; }
    models = OV.models;
    const n = draw();
    M.loader?.log.push({ at: Math.round(performance.now()), event: "overview", bytes: OV.size, ms: Math.round(OV.ms), reaches: OV.n, pieces: n });
    paint(); filter(); M.renderTree(); M.renderLegend();
  }
  M.onIndex(load);

  /** Hide the overview reaches whose detail tile is loaded. */
  function filter() {
    if (!M.map?.getLayer("ov-line")) return;
    const ts = RF.data.tiles.loaded().map((r) => r.ti).sort((a, b) => a - b), sig = ts.join(",");
    if (sig === hidden) return;
    hidden = sig;
    M.map.setFilter("ov-line", ts.length ? ["!", ["in", ["get", "t"], ["literal", ts]]] : null);
  }
  M.onData(filter);

  function paint() {
    if (!M.ready || !M.map.getLayer("ov-line")) return;
    const v = ["get", "s"], c = ["lo", "mid", "hi"].map((x) => M.colorOf("overview", x));
    M.vis("ov-line", M.isVisible("overview"));
    M.map.setPaintProperty("ov-line", "line-color", ["case", [">", v, 100], M.token("--muted"), ["interpolate", ["linear"], v, 0, c[0], 50, c[1], 100, c[2]]]);
    M.updateNote("overview");
  }
  RF.on("model", () => { draw(); paint(); M.renderLegend(); M.updateNote("overview"); });

  // an overview reach's card: its numbers come with the tiles
  const reachCard = M.card.reach;
  M.card.reach = (f) => {
    const d = reachCard(f);
    if (f.overview && OV && !M.has(M.Rof(f.region), f.seg)) d.eyebrow = "River (zoomed out) · one reach";
    return d;
  };
  M.overview = { get: () => OV, filter, paint, pieces: (k = modelIdx()) => (OV ? pieces(k) : []) };
})();
