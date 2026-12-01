/* RF.data and RF.models: the regions index, region loading (JSON + packed reaches + optional
   waterfalls/access), per-model scores, hydro-affected reaches and the model registry. Owner: core.
   Files are the ones `river-finder nz viewer` / `models viewer` / `external attach` write
   (see viewer_nz.py, models.py, external.py); this reads them unchanged. */
(() => {
  "use strict";
  const RF = window.RF, P = RF.payload;
  const INDEX = (P.regions || []).map((r) => Object.assign({ group: "Regions" }, r));
  const cache = new Map(), done = new Map();

  // Packed reaches: one little-endian buffer + header (viewer_nz.pack_segments).
  function decodeSegments(buf, H, info) {
    const n = H.n, S = Object.assign({}, info);
    H.fields.forEach((f) => {
      const out = new Array(n);
      if (f.kind === "i32") { const a = new Int32Array(buf, f.off, n); for (let i = 0; i < n; i++) out[i] = a[i]; }
      else if (f.kind === "u8") { const a = new Uint8Array(buf, f.off, n); for (let i = 0; i < n; i++) out[i] = a[i]; }
      else {
        const a = new Uint16Array(buf, f.off, n);
        for (let i = 0; i < n; i++) {
          const q = a[i];
          out[i] = f.kind === "u16log" ? 10 ** (q * f.scale + f.add)
            : f.kind === "u16null" ? (q === 0 ? null : (q - 1) * f.scale + f.add) : q * f.scale + f.add;
        }
      }
      S[f.k] = out;
    });
    const nf = H.z.nf, z = new Int8Array(buf, H.z.off, n * nf);
    S.z = new Array(n);
    for (let i = 0; i < n; i++) { const row = new Array(nf); for (let k = 0; k < nf; k++) row[k] = z[i * nf + k] * H.z.scale; S.z[i] = row; }
    const C = H.coords, cnt = new Uint16Array(buf, C.count, n), first = new Int32Array(buf, C.first, 2 * n),
      del = new Int16Array(buf, C.delta, 2 * C.ndelta), sc = C.scale;
    S.c = new Array(n);
    for (let i = 0, p = 0; i < n; i++) {
      let x = first[2 * i], y = first[2 * i + 1];
      const pts = [[x * sc, y * sc]];
      for (let k = 1; k < cnt[i]; k++, p++) { x += del[2 * p]; y += del[2 * p + 1]; pts.push([x * sc, y * sc]); }
      S.c[i] = pts;
    }
    return S;
  }

  async function getText(url, what) {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`Could not load ${what} (HTTP ${res.status}).`);
    return res.text();
  }

  // Waterfalls, rapids and access (river_finder.external): <id>_x.txt holds per reach three uint16
  // distances in 10 m (road, 4WD/private road, foot track), then uint8 waterfall count and uint8
  // tallest height (m). <id>_falls.json = [lon, lat, name, height m | null, reach index | -1, kind ("r" = rapids)].
  async function loadExternal(R) {
    const S = R.segments; if (!S) return;
    try {
      const [xr, fr] = await Promise.all([fetch(`${R.id}_x.txt`), fetch(`${R.id}_falls.json`)]);
      if (xr.ok) {
        const b = RF.util.b64bytes(await xr.text()), buf = b.buffer, n = S.g.length;
        const d = (k) => Array.from(new Uint16Array(buf, 2 * n * k, n), (v) => v * 10);
        S.dRoad = d(0); S.dTrack = d(1); S.dFoot = d(2);
        S.fallsN = Array.from(new Uint8Array(buf, 6 * n, n)); S.fallsH = Array.from(new Uint8Array(buf, 7 * n, n));
      }
      R.falls = fr.ok ? await fr.json() : [];
    } catch (e) { R.falls = R.falls || []; /* optional layer */ }
  }

  // Known sections placed on this region's reaches (river_finder.webdata): <id>_sections.json.
  async function loadSections(R) {
    R.sections = [];
    try { const res = await fetch(`${R.id}_sections.json`); if (res.ok) R.sections = await res.json(); } catch (e) { /* optional */ }
  }

  async function load(entry) {
    const R = Object.assign({}, entry);
    if (R.src) {
      Object.assign(R, JSON.parse(await getText(R.src, R.title)));
      if (R.segB64) R.segments = decodeSegments(RF.util.b64bytes(await getText(R.segB64, `the ${R.title} reaches`)).buffer, R.segHead, R.segInfo);
    }
    R.falls = R.falls || [];
    await Promise.all([loadExternal(R), loadSections(R)]);
    R.loaded = true;
    return R;
  }


  // ---------- viewport tiles (site build; river_finder.webtiles, web/README.md "Viewport tiles") ----------
  // The map loads the rivers of whatever is in view: tiles/index.json.gz (tile list, regions, sections, no-go
  // stretches, waterfalls), tiles/overview.bin.gz (the national overview) and one tiles/r<z>_<x>_<y>.bin.gz per tile.
  // A tile's reaches are written into the partial region they belong to (full-length arrays with a mask, S.has), so
  // every per-region join (sections, scores, hydro, aerial, rock type, live rain) keeps its region index.
  const TB = P.tiles || null;
  const canGunzip = typeof DecompressionStream === "function" && typeof Response === "function" && typeof Blob === "function";
  const TILED = !!TB && RF.config.target !== "artifact" && canGunzip;
  const TBASE = TB ? (TB.base || "tiles/") : "";
  const Q = 1e-5;

  async function gunzip(bytes) {
    const ds = new DecompressionStream("gzip");
    return new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(ds)).arrayBuffer());
  }
  /** An unzipped tile-system file -> {magic, head, view: Uint8Array (aligned), start: blob offset}. */
  function readFile(b) {
    if (b.byteOffset % 8) b = b.slice();
    const magic = String.fromCharCode(b[0], b[1], b[2], b[3]), dv = new DataView(b.buffer, b.byteOffset, b.byteLength);
    const L = dv.getUint32(4, true), head = JSON.parse(new TextDecoder().decode(b.subarray(8, 8 + L)));
    return { magic, head, bytes: b, start: b.byteOffset + 8 + L + ((4 - ((8 + L) % 4)) % 4) };
  }
  const tstats = { requests: 0, bytes: 0, ms: 0 };
  /** Fetch a tile-system file and unpack it: {magic, head, bytes, start, size (bytes transferred), ms}. */
  async function fetchBin(name) {
    const t0 = performance.now(), res = await fetch(`${TBASE}${name}`);
    if (!res.ok) throw new Error(`Could not load ${name} (HTTP ${res.status}).`);
    let b = new Uint8Array(await res.arrayBuffer());
    const size = b.length;
    if (b[0] === 0x1f && b[1] === 0x8b) b = await gunzip(b);
    const out = readFile(b), ms = performance.now() - t0;
    tstats.requests++; tstats.bytes += size; tstats.ms += ms;
    return Object.assign(out, { size, ms });
  }
  const view = (F, kind, off, n) => (kind === "i32" ? new Int32Array(F.bytes.buffer, F.start + off, n)
    : kind === "i16" ? new Int16Array(F.bytes.buffer, F.start + off, n)
      : kind === "u8" ? new Uint8Array(F.bytes.buffer, F.start + off, n) : new Uint16Array(F.bytes.buffer, F.start + off, n));
  /** Steps of Q ([x0, y0, dx, dy, ...]) -> [[lon, lat], ...]. */
  function unflat(flat, q = Q) {
    const out = [];
    for (let j = 0, x = 0, y = 0; j < flat.length; j += 2) { x += flat[j]; y += flat[j + 1]; out.push([x * q, y * q]); }
    return out;
  }

  const T = { ix: null, ixP: null, ovP: null, tiles: new Map(), parts: new Map(), nets: new Map(), version: 0 };
  /** tiles/index.json.gz, decoded once: {z, tiles: [[x, y, n, bytes, w, s, e, n]], regions, sections, nogo, falls,
   *  models, overview, hillshade}. */
  function tileIndex() {
    if (!TILED) return Promise.reject(new Error("No tiles in this build."));
    if (!T.ixP) {
      T.ixP = (async () => {
        const t0 = performance.now(), res = await fetch(`${TBASE}index.json.gz`);
        if (!res.ok) throw new Error(`Could not load the tile index (HTTP ${res.status}).`);
        let b = new Uint8Array(await res.arrayBuffer());
        const size = b.length;
        if (b[0] === 0x1f && b[1] === 0x8b) b = await gunzip(b);
        const ix = JSON.parse(new TextDecoder().decode(b));
        tstats.requests++; tstats.bytes += size; tstats.ms += performance.now() - t0;
        ix.size = size;
        ix.rk = new Map(ix.regions.map((r, k) => [r.id, k]));
        T.ix = ix;
        return ix;
      })();
      T.ixP.catch(() => { T.ixP = null; });
    }
    return T.ixP;
  }

  /** The national overview: {n, rk, ri, t, w (Uint8Arrays / Int32Array), s: {model: Uint8Array 0-100, 255 none},
   *  xy / off (flat lon, lat of every point; reach i from point off[i] to off[i + 1]), line(i) -> [[lon, lat], ...]
   *  (simplified, chain order), brk (1: a reach that starts a new chain), size, ms}. */
  function overview() {
    if (!T.ovP) {
      T.ovP = tileIndex().then(async (ix) => {
        const F = await fetchBin(ix.overview.file), H = F.head, n = H.n, o = H.offsets;
        const cnt = view(F, "u8", o.count, n), st = view(F, "i32", o.start, 2 * n), dl = view(F, "i16", o.delta, 2 * H.ndelta);
        // flat geometry (memory): reach i's points are xy[2 * off[i]] .. xy[2 * off[i + 1] - 1]
        const off = new Uint32Array(n + 1), xy = new Float64Array(2 * (n + H.ndelta)), brk = new Uint8Array(n); // brk 1: starts a new chain
        for (let i = 0, p = 0, q = 0, x = 0, y = 0; i < n; i++) {
          brk[i] = i === 0 || st[2 * i] !== 0 || st[2 * i + 1] !== 0 ? 1 : 0;
          x += st[2 * i]; y += st[2 * i + 1];
          off[i] = q; xy[2 * q] = x * Q; xy[2 * q + 1] = y * Q; q++;
          for (let k = 1; k < cnt[i]; k++, p++) { x += dl[2 * p]; y += dl[2 * p + 1]; xy[2 * q] = x * Q; xy[2 * q + 1] = y * Q; q++; }
          off[i + 1] = q;
        }
        const s = {};
        (H.models || []).forEach((m) => { s[m] = view(F, "u8", o[`s:${m}`], n).slice(); });
        return { n, rk: view(F, "u8", o.rk, n).slice(), ri: view(F, "i32", o.ri, n).slice(), t: view(F, "u16", o.t, n).slice(),
          w: view(F, "u8", o.w, n).slice(), s, xy, off, brk, models: H.models || [], size: F.size, ms: F.ms,
          line(i) { const out = []; for (let k = off[i]; k < off[i + 1]; k++) out.push([xy[2 * k], xy[2 * k + 1]]); return out; } };
      });
      T.ovP.catch(() => { T.ovP = null; });
    }
    return T.ovP;
  }

  /** A section's or no-go stretch's lines from the index ([[[lon, lat], ...]], unsmoothed reach chains). */
  const recLines = (rec, key = "l") => (rec[`_${key}`] ||= (rec[key] || []).map((f) => unflat(f)));

  /** The partial region of index region k (created empty: n reaches, none loaded). Memory (a region area loads a whole
   *  region and the edges of its neighbours): the feature rows are one Int8Array (zq: nf values per reach, times zs)
   *  instead of an array per reach (RF.runs reads either) and columns with whole values (len, distances) are Int32Arrays. */
  function makePart(ix, k) {
    const m = ix.regions[k], n = m.n;
    const S = { n, has: new Uint8Array(n), c: new Array(n), zq: null, zs: 0, nf: 0, rivers: m.rivers || [],
      listed: m.listed || [], features: m.features || [], sections: m.secNames || [] };
    const R = Object.assign({}, INDEX.find((e) => e.id === m.id) || {}, m, { k, partial: true, loaded: true, segments: S, runs: [],
      sections: ix.sections?.[m.id] || [], falls: ix.falls?.[m.id] || [], nogo: ix.nogo?.[m.id] || null,
      count: 0, mscore: {}, _ver: 0, _idxVer: -1, _idx: null, alloc: false });
    Object.defineProperty(R, "idx", { get() { // loaded reach indices, ascending
      if (R._idxVer !== R._ver) {
        const out = new Int32Array(R.count); let j = 0; const h = S.has;
        for (let i = 0; i < n; i++) if (h[i]) out[j++] = i;
        R._idx = out; R._idxVer = R._ver;
      }
      return R._idx;
    } });
    return R;
  }
  function alloc(R, fields) {
    const S = R.segments, n = S.n;
    fields.forEach((f) => {
      if (f.k === "rk" || f.k === "ri") return;
      if (f.k.startsWith("m:")) { const id = f.k.slice(2); (R.mscore[id] ||= { pct: new Float64Array(n), role: new Uint8Array(n), missing: 0 }); return; }
      if (f.k.startsWith("mr:")) return;
      if (S[f.k]) return;
      // whole numbers (u16 times a whole scale plus a whole offset: lengths, road distances) fit an Int32Array exactly
      const whole = f.kind === "u16" && Number.isInteger(f.scale) && Number.isInteger(f.add ?? 0);
      S[f.k] = f.kind === "i32" ? new Int32Array(n).fill(-1) : f.kind === "u8" ? new Uint8Array(n)
        : f.kind === "u16null" ? new Array(n).fill(null) : whole ? new Int32Array(n) : new Float64Array(n);
    });
    R.alloc = true;
  }

  /** Write a tile's reaches into their partial regions (only: just these regions'); returns [{id, ri: Int32Array}] for
   *  unloading. Reaches already there (an earlier load of the tile with `only`) are skipped. */
  function writeTile(ix, F, only = null) {
    const H = F.head, n = H.n, o = H.offsets;
    const rk = view(F, "u8", o.rk, n), ri = view(F, "i32", o.ri, n), out = [];
    H.regions.forEach((id, slot) => {
      const k = ix.rk.get(id); if (k === undefined || (only && !only.has(id))) return;
      let R = T.parts.get(id); if (!R) { R = makePart(ix, k); T.parts.set(id, R); }
      if (!R.alloc) alloc(R, H.fields);
      const S = R.segments, js = [];
      for (let j = 0; j < n; j++) if (rk[j] === slot && !S.has[ri[j]]) js.push(j);
      if (!js.length) return;
      for (const f of H.fields) {
        if (f.k === "rk" || f.k === "ri" || f.k.startsWith("mr:")) continue;
        const a = view(F, f.kind, o[f.k], n);
        if (f.k.startsWith("m:")) {
          const M = R.mscore[f.k.slice(2)], role = view(F, "u8", o[`mr:${f.k.slice(2)}`], n);
          for (const j of js) { M.pct[ri[j]] = a[j] * f.scale; M.role[ri[j]] = role[j]; if (role[j] === 255) M.missing++; }
          continue;
        }
        const col = S[f.k];
        if (f.kind === "u16log") for (const j of js) col[ri[j]] = 10 ** (a[j] * f.scale + f.add);
        else if (f.kind === "u16null") for (const j of js) col[ri[j]] = a[j] === 0 ? null : (a[j] - 1) * f.scale + f.add;
        else if (f.kind === "u16") for (const j of js) col[ri[j]] = a[j] * f.scale + f.add;
        else for (const j of js) col[ri[j]] = a[j];
      }
      const nf = H.nf, zz = new Int8Array(F.bytes.buffer, F.start + o.z, n * nf), cnt = view(F, "u16", o.count, n),
        first = view(F, "i32", o.first, 2 * n), dl = view(F, "i16", o.delta, 2 * H.ndelta), sc = H.scale || Q, zs = H.zscale || 0.1;
      if (!S.zq || S.nf !== nf) { S.zq = new Int8Array(S.n * nf); S.nf = nf; }
      S.zs = zs;
      // coordinates: each reach's deltas start after those of the reaches before it in the tile
      const dstart = new Int32Array(n + 1);
      for (let j = 0; j < n; j++) dstart[j + 1] = dstart[j] + cnt[j] - 1;
      for (const j of js) {
        const i = ri[j]; let x = first[2 * j], y = first[2 * j + 1];
        const pts = [[x * sc, y * sc]];
        for (let k = 1, p = dstart[j]; k < cnt[j]; k++, p++) { x += dl[2 * p]; y += dl[2 * p + 1]; pts.push([x * sc, y * sc]); }
        S.c[i] = pts;
        S.zq.set(zz.subarray(j * nf, (j + 1) * nf), i * nf);
        S.has[i] = 1;
      }
      R.count += js.length; R._ver++;
      out.push({ id, ri: Int32Array.from(js, (j) => ri[j]) });
    });
    return out;
  }

  /** Load tile ti (index into the tile list) once: resolves to its record {ti, x, y, n, size, ms, regions, linz, access}.
   *  opts.only (a Set of region ids; an area's run finder): write only those regions' reaches and keep no LINZ lines or
   *  roads (rec.light); a later load without it (the map, ensure) fetches the tile again for the rest. */
  function loadTile(ti, opts) {
    const only = opts?.only || null;
    let rec = T.tiles.get(ti);
    if (rec) {
      rec.used = performance.now();
      if (rec.light && (!only || [...only].some((id) => !rec.only.has(id)))) {   // the whole tile wanted now (or other regions)
        const had = rec.only;
        rec.light = false; rec.only = null;
        rec.p = rec.p.then(() => fill(rec, null)).catch((e) => { rec.light = true; rec.only = had; console.warn(e); return rec; });
      }
      return rec.p;
    }
    rec = { ti, status: "loading", used: performance.now(), light: !!only, only, regions: [] };
    rec.p = tileIndex().then(() => fill(rec, only));
    rec.p.catch((e) => { if (T.tiles.get(ti) === rec) T.tiles.delete(ti); console.warn(e); });
    T.tiles.set(ti, rec);
    return rec.p;
  }
  async function fill(rec, only) {
    const ix = T.ix, ti = rec.ti, [x, y] = ix.tiles[ti];
    const F = await fetchBin(`r${ix.z}_${x}_${y}.bin.gz`);
    if (T.tiles.get(ti) !== rec) return rec; // dropped while loading
    Object.assign(rec, { x, y, n: F.head.n, size: F.size, ms: F.ms, status: "ok" });
    if (!only) Object.assign(rec, { linz: F.head.linz || null, access: F.head.access || null });
    rec.regions = rec.regions.concat(writeTile(ix, F, only));
    T.version++;
    RF.emit("tiles", { loaded: ti });
    return rec;
  }
  /** Unload tile ti: its reaches leave their partial regions (a region with none left is forgotten). */
  function dropTile(ti) {
    const rec = T.tiles.get(ti); if (!rec) return;
    T.tiles.delete(ti);
    (rec.regions || []).forEach(({ id, ri }) => {
      const R = T.parts.get(id); if (!R) return;
      const S = R.segments;
      for (const i of ri) { if (!S.has[i]) continue; S.has[i] = 0; delete S.c[i]; R.count--; }
      R._ver++;
      if (R.count <= 0) T.parts.delete(id);
    });
    if (rec.status === "ok") { T.version++; RF.emit("tiles", { dropped: ti }); }
  }

  /** A region's network (tiles/<id>.net.bin.gz): {n, d, u, r (Int32Array), a (Float64Array, km²), t (tile of each reach),
   *  cut (Uint8Array, 1: the reach's catchment is cut off by the region edge; null in tiles from before v1.1)}. */
  function net(id) {
    if (!T.nets.has(id)) {
      const p = fetchBin(`${id}.net.bin.gz`).then((F) => {
        const H = F.head, n = H.n, o = H.offsets, fa = H.fields.find((f) => f.k === "a");
        const q = view(F, "u16", o.a, n), a = new Float64Array(n);
        for (let i = 0; i < n; i++) a[i] = 10 ** (q[i] * fa.scale + fa.add);
        return { n, d: view(F, "i32", o.d, n).slice(), u: view(F, "i32", o.u, n).slice(), r: view(F, "i32", o.r, n).slice(), a, t: view(F, "u16", o.t, n).slice(),
          cut: o.cut !== undefined ? view(F, "u8", o.cut, n).slice() : null };
      });
      p.catch(() => T.nets.delete(id));
      T.nets.set(id, p);
    }
    return T.nets.get(id);
  }

  RF.data = {
    /** Index of every region: [{id, title, group, bounds: [[lat0, lon0], [lat1, lon1]], segments}]. */
    regions: () => INDEX.slice(),
    /** Region id to open when nothing else says which: last used, else the first. */
    defaultRegion: () => { const r = RF.store.get("region"); return INDEX.some((e) => e.id === r) ? r : INDEX[0]?.id ?? null; },
    entry: (id) => INDEX.find((r) => r.id === id) || null,
    /** Load a region once (cached). Resolves to R: the index entry plus
     *  segments (S, columnar: see README), falls, runs (reference markers), rec2, stats, image fields. */
    region(id) {
      const entry = RF.data.entry(id);
      if (!entry) return Promise.reject(new Error(`Unknown region "${id}".`));
      if (!cache.has(id)) {
        const p = load(entry);
        p.then((R) => done.set(id, R), () => cache.delete(id));
        cache.set(id, p);
      }
      return cache.get(id);
    },
    /** The already-loaded region, or null (no fetch). */
    loaded: (id) => done.get(id) || null,
    /** Forget a loaded region so its memory can be freed (a later region(id) loads it again). The region open
     *  on the map (RF.state.region) is kept. For pages that scan many regions and keep only summaries. */
    release(id) {
      if (!id || id === RF.state.region) return false;
      const had = cache.delete(id); done.delete(id);
      return had;
    },
    /** Per-model reach scores: {pct: number[] (percentile 0-100), role: number[] | null}.
     *  role bits 0-1: 1 = the model trained on this reach's river, 2 = test river; bit 2: on a guide section.
     *  Falls back to the scores packed with the reaches when a model file is missing. */
    async scores(regionId, modelId) {
      // the map's partial region when the whole region is not loaded (never fetches the whole region for the map)
      if (TILED && !done.has(regionId) && T.parts.has(regionId)) return RF.data.scoresOf(T.parts.get(regionId), modelId);
      const R = await RF.data.region(regionId), S = R.segments;
      if (!S) return { pct: [], role: null };
      R.mscore = R.mscore || {};
      if (!R.mscore[modelId]) {
        try {
          if (!modelId) throw new Error("no model");
          const b = RF.util.b64bytes(await getText(`${R.id}_m_${modelId}.txt`, "model scores")), n = S.g.length;
          R.mscore[modelId] = { pct: Array.from(new Uint16Array(b.buffer, 0, n), (v) => v / 100), role: Array.from(new Uint8Array(b.buffer, 2 * n, n)) };
        } catch (e) { R.mscore[modelId] = { pct: S.reg.slice(), role: null, fallback: true }; }
      }
      return R.mscore[modelId];
    },
    /** National gauges (river_finder.webdata): {flow: [[site, name, lat, lon, council, operator, funder,
     *  area km², years, mean annual flood, Q10, Q100]], rain: [[agent, name, lat, lon, owner]], sources}. */
    gauges() {
      if (!gaugesP) gaugesP = fetch("gauges.json").then((r) => (r.ok ? r.json() : { flow: [], rain: [] })).catch(() => ({ flow: [], rain: [] }));
      return gaugesP;
    },
    /** Hydro-affected reaches of a region (river_finder.webdata.write_hydro): <id>_hydro.json, optional, fetched once.
     *  Resolves to the file ({classes, exclude, notes, schemes, r: [[reach, class, scheme, share %]]}) plus
     *  at: Map(reach → [class name, scheme record, share %]); null when the region has no file. Never rejects. */
    hydro(id) {
      if (!hydroP.has(id)) {
        hydroP.set(id, fetch(`${id}_hydro.json`).then((res) => (res.ok ? res.json() : null)).then((H) => {
          if (!H || !Array.isArray(H.r)) return null;
          H.at = new Map(H.r.map(([m, c, s, share]) => [m, [H.classes[c], H.schemes[s], share ?? 100]]));
          return H;
        }).catch(() => null));
      }
      return hydroP.get(id);
    },
    /** The hydro class over most of the flagged length of a set of reaches (S = Region.segments, H from hydro()):
     *  {cls, scheme, frac (flagged share of the length, 0-1), note, out (class in H.exclude: not a new lead)}; null
     *  when none is flagged. Pages pick their own threshold on frac (Top rivers and the details pill: 0.5). */
    hydroOf(H, S, members) {
      if (!H?.at?.size || !S) return null;
      const by = new Map(); let all = 0, hit = 0;
      (members || []).forEach((m) => {
        const L = S.len[m] || 0; all += L;
        const h = H.at.get(m); if (!h) return;
        hit += L; const key = `${h[0]}|${h[1]?.id}`, cur = by.get(key);
        if (cur) cur.len += L; else by.set(key, { cls: h[0], scheme: h[1], len: L });
      });
      if (!hit || !all) return null;
      const top = [...by.values()].sort((a, b) => b.len - a.len)[0];
      return { cls: top.cls, scheme: top.scheme, frac: hit / all, note: H.notes?.[top.cls] || "", out: (H.exclude || []).includes(top.cls) };
    },
    decodeSegments,

    // ---------- viewport tiles (site build): see web/README.md "Viewport tiles" ----------
    /** The map loads rivers by tile (a site build with tiles and a browser that can unpack them). */
    tiled: TILED,
    tiles: {
      index: tileIndex,
      /** The index if already loaded (sync), else null. */
      info: () => T.ix,
      overview,
      load: loadTile,
      drop: dropTile,
      get: (ti) => T.tiles.get(ti) || null,
      /** Loaded tile records (status "ok"). */
      loaded: () => [...T.tiles.values()].filter((r) => r.status === "ok"),
      /** Tiles whose content box meets [[west, south], [east, north]]. */
      inView(b) {
        const ix = T.ix; if (!ix) return [];
        const [[w, s0], [e, n]] = b, out = [];
        ix.tiles.forEach((t, i) => { if (t[4] < e && t[6] > w && t[5] < n && t[7] > s0) out.push(i); });
        return out;
      },
      /** Bytes, requests and time of every tile-system file fetched so far. */
      stats: () => Object.assign({}, tstats),
      version: () => T.version,
      unflat, lines: recLines,
    },
    /** The map's partial region (reaches of the loaded tiles; S.has marks them), or null. */
    part: (id) => T.parts.get(id) || null,
    parts: () => [...T.parts.values()],
    /** The region as the map has it: the whole region when loaded (Top rivers, Models, the artifact), else the partial one. */
    regionOf: (id) => done.get(id) || T.parts.get(id) || null,
    net,
    /** A region with these reaches loaded: the tiles holding them (site), else the whole region (artifact, no tiles). */
    async ensure(id, members = []) {
      if (!TILED) return RF.data.region(id);
      if (done.has(id)) return done.get(id);
      const ms = (members || []).filter((m) => Number.isInteger(m) && m >= 0);
      const have = T.parts.get(id);
      if (have && ms.every((m) => m < have.segments.n && have.segments.has[m])) return have;
      const N = await net(id), need = new Set();
      ms.forEach((m) => { if (m < N.n && !(have && have.segments.has[m])) need.add(N.t[m]); });
      await Promise.all([...need].map(loadTile));
      const R = T.parts.get(id);
      if (!R) { const ix = await tileIndex(), k = ix.rk.get(id); if (k === undefined) throw new Error(`Unknown region "${id}".`); return makePart(ix, k); }
      return R;
    },
    /** Per-model scores of a loaded or partial region (sync): {pct, role, fallback}; the packed pooled-regression
     *  scores when the model has none here. */
    scoresOf(R, modelId) {
      const S = R?.segments; if (!S) return { pct: [], role: null };
      R.mscore = R.mscore || {};
      const m = modelId ? R.mscore[modelId] : null;
      if (m && R.partial) return m.missing && m.missing >= R.count ? { pct: S.reg, role: null, fallback: true } : m;
      if (m) return m;
      return { pct: S.reg, role: null, fallback: true };
    },
  };
  let gaugesP = null;
  const hydroP = new Map();   // region id → Promise<hydro file | null>

  // ---------- model registry (models/*.json cards, models/evaluations.json) ----------
  const REG = P.registry || null, CARDS = REG ? REG.models : [];
  RF.models = {
    /** Model cards: [{id, title, description, created, kind, coef, intercept, variant, split, train_rivers, test_rivers, ...}]. */
    list: () => CARDS.slice(),
    get: (id) => CARDS.find((m) => m.id === id) || null,
    default: REG ? REG.default : null,
    /** {splits, evaluations} from models/evaluations.json, or null. */
    evaluations: REG ? REG.evaluations : null,
    /** Feature descriptions keyed by feature name. */
    descriptions: REG ? REG.descriptions : {},
    /** Cross-validated model zoo (models.cv_summary of models/cv/results.json): {created, folds, repeats,
     *  domain_km2, spec_version, models: [{id, kind, title, description, inputs, cv: {auc, auc_style, auc_size,
     *  auc_style_size, recall_top10, recall_top5, median_pct: {mean, sd, fold_sd}}, loro_auc_style}]}, or null. */
    cv: REG ? REG.cv || null : null,
    /** Pooled regression and run-finder defaults from model.json (coef, holdout, lorocv, run_params, ...), or null. */
    legacy: P.model || null,
  };
})();
