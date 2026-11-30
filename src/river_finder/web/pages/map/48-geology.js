/* Rock type of a river: the river bed, the valley walls and the catchment upstream (owner request 2026-11-29).
   Data: <id>_geo.json next to the page (river_finder.webdata.write_geology; format in web/README.md), the rf_lith
   classes of the GNS 1:250 000 geological map per viewer reach (river_finder.geology, docs/geology-rf-lith.md).
   The plain-language names of the classes and the strength words are in CLASS and STRENGTH below: the one place the
   wording comes from. 60-detail.js draws the "Rock" block from rows(); the functions here touch no DOM.
   Owner: map agent. M.geology.{file, decode, of, rows, bedLabel, wallLabel, isHard, strengthWord, CLASS, STRENGTH, NOTE}. */
(() => {
  "use strict";
  const RF = window.RF, M = RF.mapkit;
  const NONE = 255;

  // rf_lith class (config/geology/rf_lith.csv) -> name: in lists ("Upstream: ... schist 20 %"); rock: the rock word
  // when the GNS unit gives none; loose: unconsolidated cover, with the material it is mostly made of.
  const CLASS = {
    U_alluvial: { name: "river gravel and sand", loose: "gravel and sand" },
    U_glacial: { name: "glacial till and moraine", loose: "till and gravel" },
    U_other: { name: "scree, slip and swamp deposits", loose: "gravel and silt" },
    S_weak: { name: "mudstone and soft sandstone", rock: "mudstone or sandstone" },
    S_strong: { name: "greywacke and hard sandstone", rock: "greywacke" },
    C_carbonate: { name: "limestone and marble", rock: "limestone" },
    E_evaporite: { name: "gypsum and salt", rock: "gypsum" },
    V_felsic: { name: "rhyolite and welded ignimbrite", rock: "rhyolite" },
    V_mafic: { name: "basalt and andesite", rock: "volcanic rock" },
    P_pyroclastic: { name: "tuff, pumice and soft ignimbrite", rock: "tuff" },
    I_plutonic: { name: "granite and similar rock", rock: "granite" },
    M_foliated: { name: "schist", rock: "schist" },
    M_massive: { name: "gneiss and quartzite", rock: "gneiss" },
    T_tectonic: { name: "melange and serpentinite", rock: "melange" },
    X_none: { name: "not mapped (water, ice)", none: true },
  };
  // strength band (ISRM 1981 intact strength, the class table's 1-5; 0 no data) -> word. "hard" only from the file's
  // `strong` band up (4: 50 MPa or more, as hard_up_s4 and the model), so band 3 is "medium-strength", never "hard".
  const STRENGTH = [
    { word: "", mpa: "no data" }, { word: "very soft", mpa: "under 5 MPa" }, { word: "soft", mpa: "5-25 MPa" },
    { word: "medium-strength", mpa: "25-50 MPa" }, { word: "hard", mpa: "50-100 MPa" }, { word: "very hard", mpa: "over 100 MPa" },
  ];
  // GNS main-rock words for loose material, and the ones a paddler needs in plainer words
  const LOOSE = new Set(["gravel", "sand", "silt", "mud", "clay", "boulders", "peat", "till", "loess", "pumice", "tephra", "fill"]);
  const ROCK_WORDS = { pelite: "schist", psammite: "schist", metavolcanics: "metavolcanic rock", ultramafics: "ultramafic rock",
    pyroclastics: "pyroclastic rock", granitoid: "granite", "broken formation": "broken greywacke", micrite: "limestone",
    biosparite: "limestone", coquina: "shell limestone", spilite: "altered basalt", keratophyre: "altered lava" };
  // where a loose deposit came from, from its GNS name ("Holocene river deposits"): the first one named
  const ORIGIN = [[/\briver\b/, "river"], [/\bfan\b/, "fan"], [/\bglacier\b/, "glacial"], [/\bhill slope\b/, "slope"],
    [/\bswamp\b/, "swamp"], [/\bwindblown\b/, "windblown"], [/\bshoreline\b|\bbeach\b/, "beach"], [/\bestuar/, "estuary"],
    [/\blake\b/, "lake"], [/\blahar\b/, "lahar"], [/\bhuman-made\b/, "human-made"]];
  const NOTE = "From the GNS geological map at 1:250,000 (QMAP): its boundaries are placed to about 250 m, so small "
    + "outcrops, a thin gravel cover over bedrock and the actual channel bed can differ from it. Hard: intact strength "
    + "of 50 MPa or more (ISRM 1981); loose: unconsolidated gravel, sand, till or slip debris.";

  const files = new Map(); // region id -> Promise<G | null>
  /** <id>_geo.json decoded: {n, classes, rocks, units, cap, strong, cols: {field: typed array}}; null when the file is
   *  missing or unreadable (the 5 m reference areas have none). */
  function decode(J) {
    if (!J || J.v !== 1 || !Array.isArray(J.fields) || typeof J.data !== "string") return null;
    const b = RF.util.b64bytes(J.data), n = J.n, cols = {};
    J.fields.forEach((f) => { cols[f.k] = f.kind === "u16" ? new Uint16Array(b.buffer, f.off, n) : new Uint8Array(b.buffer, f.off, n); });
    return { n, classes: J.classes.map((c) => c[0]), rocks: J.rocks || [], units: J.units || [], cap: J.cap ?? 500,
      strong: J.strong ?? 4, source: J.source || null, stats: J.stats || null, cols };
  }
  function file(id) {
    if (!files.has(id)) {
      files.set(id, fetch(`${id}_geo.json`).then((res) => (res.ok ? res.json() : null)).then(decode).catch(() => null));
    }
    return files.get(id);
  }

  const cls = (G, k) => (k === NONE ? null : G.classes[k] || null);
  const rockWord = (G, k) => { const w = k === NONE ? "" : G.rocks[k] || ""; return ROCK_WORDS[w] || w; };
  /** Is band s hard? Only from the file's `strong` band (4) up: the bed is called hard nowhere else. */
  const isHard = (G, s) => s >= (G?.strong ?? 4) && s <= 5;
  /** The strength word of band s: "hard" / "very hard" only where isHard, else the soft words (no "hard" in them). */
  function strengthWord(G, s) {
    if (!(s >= 1 && s <= 5)) return "";
    if (isHard(G, s)) return s >= 5 ? STRENGTH[5].word : STRENGTH[4].word;
    return STRENGTH[Math.min(s, 3)].word;
  }
  /** Plain words for a consolidated unit: "hard greywacke", "soft mudstone", "very hard granite". */
  function rockLabel(G, c, s, word) {
    const C = CLASS[c] || {}, r = word && !LOOSE.has(word) ? word : word ? `cemented ${word}` : C.rock || C.name || "rock";
    return [strengthWord(G, s), r].filter(Boolean).join(" ");
  }
  /** The bed at reach i: "loose river gravel", "hard greywacke", or "not mapped (water, ice)". */
  function bedLabel(G, i) {
    const c = cls(G, G.cols.bed[i]);
    if (!c || CLASS[c]?.none) return CLASS.X_none.name;
    const word = rockWord(G, G.cols.bedRock[i]);
    if (G.cols.bedF[i] & 1) return rockLabel(G, c, G.cols.bedS[i], word);
    const u = (G.units[G.cols.bedUnit[i]] || "").toLowerCase(), o = ORIGIN.map(([re, w]) => [u.search(re), w]).filter(([p]) => p >= 0).sort((a, b) => a[0] - b[0])[0];
    return ["loose", o ? o[1] : "", LOOSE.has(word) ? word : CLASS[c]?.loose || "deposits"].filter(Boolean).join(" ");
  }
  /** The nearest consolidated unit to reach i (its own bed on rock): "hard granite"; null when none within the cap. */
  function wallLabel(G, i) {
    const c = cls(G, G.cols.wall[i]);
    if (!c || CLASS[c]?.none) return null;
    return rockLabel(G, c, G.cols.wallS[i], rockWord(G, G.cols.wallRock[i]));
  }

  const add = (map, key, L, extra) => { const v = map.get(key); if (v) v.len += L; else map.set(key, { key, len: L, ...extra }); };
  /** The longest entry of a Map(label -> {len, unit}): {label, share of total, unit, next: the second {label, share}}. */
  function top(map, total) {
    const v = [...map.values()].sort((a, b) => b.len - a.len), f = (x) => (total ? x.len / total : 0);
    return v.length ? { label: v[0].key, share: f(v[0]), unit: v[0].unit || "", next: v[1] ? { label: v[1].key, share: f(v[1]) } : null } : null;
  }
  function wmedian(pairs) {
    const p = pairs.slice().sort((a, b) => a[0] - b[0]), half = p.reduce((t, x) => t + x[1], 0) / 2;
    let c = 0;
    for (const [v, w] of p) { c += w; if (c >= half) return v; }
    return p.length ? p[p.length - 1][0] : NaN;
  }

  /**
   * Over reaches ms (length-weighted, S = Region.segments): {km, rock, hardBed (bedrock with isHard), cover, none (shares
   * of the length), rockTop,
   * coverTop ({label, share of that part, unit: GNS name}), wallTop (the nearest bedrock where the bed is loose),
   * wallShare (part of the loose length with bedrock within the cap), wallM (its length-weighted median distance),
   * up (at reach `bottom`: {hard %, karst %, classes: [{cls, name, pct}]})}; null without data for this build's reaches.
   */
  function of(G, S, ms, bottom) {
    if (!G || !S || G.n !== S.len.length || !ms?.length) return null;
    let all = 0, rock = 0, hardL = 0, cover = 0, none = 0, wallL = 0;
    const rockBy = new Map(), coverBy = new Map(), wallBy = new Map(), dist = [];
    ms.forEach((m) => {
      const L = S.len[m] || 0, c = cls(G, G.cols.bed[m]);
      if (!L) return;
      all += L;
      if (!c || CLASS[c]?.none) { none += L; return; }
      const unit = G.units[G.cols.bedUnit[m]] || "";
      if (G.cols.bedF[m] & 1) {
        rock += L;
        if (isHard(G, G.cols.bedS[m])) hardL += L;
        add(rockBy, bedLabel(G, m), L, { unit });
        return;
      }
      cover += L; add(coverBy, bedLabel(G, m), L, { unit });
      const w = wallLabel(G, m);
      if (w && G.cols.wallD[m] < G.cap) { wallL += L; add(wallBy, w, L); dist.push([G.cols.wallD[m], L]); }
    });
    if (!all) return null;
    const b = bottom >= 0 && bottom < G.n ? bottom : ms[ms.length - 1], up = [];
    for (let k = 1; k <= 3; k++) {
      const c = cls(G, G.cols[`up${k}`]?.[b] ?? NONE), p = G.cols[`up${k}f`]?.[b];
      if (c && p !== NONE && p > 0) up.push({ cls: c, name: CLASS[c]?.name || c, pct: p });
    }
    const hard = G.cols.hardUp[b], karst = G.cols.karstUp[b];
    return { km: all / 1000, rock: rock / all, hardBed: hardL / all, cover: cover / all, none: none / all,
      rockTop: top(rockBy, rock), coverTop: top(coverBy, cover), wallTop: top(wallBy, wallL),
      wallShare: cover ? wallL / cover : 0, wallM: dist.length ? wmedian(dist) : NaN,
      up: { hard: hard === NONE ? null : hard, karst: karst === NONE ? null : karst, classes: up } };
  }

  const pct = (x) => `${Math.round(100 * x)}%`;
  /** ", mostly this rock (63%; also hard semischist 30%)" when the top label covers less than 90 %. */
  const mostly = (t, what) => (t.share < 0.9 ? `, mostly this ${what} (${pct(t.share)}${t.next ? `; also ${t.next.label} ${pct(t.next.share)}` : ""})` : "");
  const away = (m) => (m < 15 ? "beside the channel" : `${Math.round(m / 10) * 10} m away`);
  const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);

  /**
   * The "Rock" rows for the details: [{k, v, note}] (plain text). opts: {reach: the selected reach (kind reach), whole:
   * what the reaches are, e.g. "stretch" or "section"}. Null without data.
   */
  function rows(G, S, ms, bottom, opts = {}) {
    const g = of(G, S, ms, bottom);
    if (!g) return null;
    const whole = opts.whole || "stretch", out = [], mapped = g.rock + g.cover;
    const gns = (t) => (t?.unit ? ` GNS unit: ${t.unit}.` : "");
    const along = (x) => (x >= 0.995 ? `the whole ${whole}` : `${pct(x)} of the ${whole}`);
    // the bed (the shares are of the whole length; the unmapped part is said apart)
    if (!mapped) {
      out.push({ k: "River bed", v: "Not on the map", note: `The geological map shows water, ice or no rock unit under the ${whole}.` });
    } else if (g.rock / mapped >= 0.95) {
      out.push({ k: "River bed", v: `${g.rockTop.label} (bedrock)`, note: `Bedrock along ${along(g.rock)}${mostly(g.rockTop, "rock")}.${gns(g.rockTop)}` });
    } else if (g.cover / mapped >= 0.95) {
      out.push({ k: "River bed", v: g.coverTop.label, note: `Loose cover, not bedrock, along ${along(g.cover)}${mostly(g.coverTop, "cover")}.${gns(g.coverTop)}` });
    } else {
      out.push({ k: "River bed", v: `${pct(g.rock)} bedrock, ${pct(g.cover)} loose`,
        note: `Bedrock: mostly ${g.rockTop.label}. Loose: mostly ${g.coverTop.label}.` });
    }
    // hard only where the bed unit's strength band is the file's `strong` (4) or more, as the model's hard_up_s4: said
    // when the bed mixes rock and cover, or hard and softer rock (a bed all on one kind says it in its label)
    const mixedBed = mapped && g.rock / mapped < 0.95 && g.cover / mapped < 0.95;
    if (g.rock > 0 && (mixedBed || (g.hardBed > 0 && g.rock - g.hardBed > 0.005))) {
      out[0].note += g.hardBed > 0 ? ` Hard bedrock (50 MPa or more) along ${along(g.hardBed)}.` : " None of the bedrock is hard (all under 50 MPa).";
    }
    if (mapped && g.none >= 0.05) out[0].note += ` ${pct(g.none)} is not on the map (water or ice).`;
    // the valley walls: the nearest bedrock where the bed is loose
    if (mapped && g.cover / mapped >= 0.05) {
      const where = g.rock / mapped >= 0.05 ? "Where the bed is loose: " : "";
      if (g.wallTop) {
        out.push({ k: "Valley walls", v: `${g.wallTop.label}, ${away(g.wallM)}`,
          note: cap(`${where}nearest bedrock to the channel (median distance)${mostly(g.wallTop, "rock")}`
            + `${g.wallShare < 0.95 ? `; within ${G.cap} m along ${pct(g.wallShare)} of the loose length` : ""}.`) });
      } else {
        out.push({ k: "Valley walls", v: `No bedrock within ${G.cap} m`, note: cap(`${where}no rock is mapped within ${G.cap} m of the channel: an open valley or wide flats.`) });
      }
    } else if (g.rock > 0) {
      out.push({ k: "Valley walls", v: "The river runs on bedrock", note: "No loose cover is mapped under the river: the bed and the walls are rock." });
    }
    // upstream: the catchment above the bottom of the stretch
    if (g.up.hard !== null) {
      const list = g.up.classes.map((c) => `${c.name} ${c.pct}%`).join("; ");
      out.push({ k: "Upstream", v: `${g.up.hard}% hard rock`, note: `Catchment above the bottom of the ${whole}${list ? `: ${list}` : ""}.`
        + `${g.up.karst >= 5 ? ` ${g.up.karst}% is limestone or marble (karst: water can sink underground).` : ""}` });
    }
    if (opts.reach !== undefined && opts.reach !== null && opts.reach >= 0 && opts.reach < G.n && ms.length > 1) {
      const i = opts.reach, bed = bedLabel(G, i), w = wallLabel(G, i), loose = !(G.cols.bedF[i] & 1) && cls(G, G.cols.bed[i]) !== "X_none";
      out.push({ k: "The reach you selected", v: cap(bed),
        note: loose ? (w && G.cols.wallD[i] < G.cap ? `Nearest bedrock: ${w}, ${away(G.cols.wallD[i])}.` : `No bedrock within ${G.cap} m.`) : `${G.units[G.cols.bedUnit[i]] ? `GNS unit: ${G.units[G.cols.bedUnit[i]]}.` : ""}` });
    }
    return out;
  }

  M.geology = { file, decode, of, rows, bedLabel, wallLabel, isHard, strengthWord, CLASS, STRENGTH, NOTE };
})();
