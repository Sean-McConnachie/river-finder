# Inventory of river-finder data and knowledge usable by a paddler-facing chatbot (repo state 2026-12-02)

Source conventions used below. A link to `/srv/dev/river-finder/<path>` is a file in the working tree (branch
`main`, commit 8290f17). A link written `git-show:<ref>:<path>` is a file read with `git show <ref>:<path>` in
`/srv/dev/river-finder` from the local remote-tracking branches (`origin/site` at 7f60517, built 2026-12-01;
`origin/rain` at 6415012, 2026-12-01 16:08Z; `origin/rain-inputs` at 535d214, 2026-12-01 00:39Z). No fetch was
run, so the rain branch snapshot may be older than the live one. Numbers marked "(counted)" were computed here
with light reads of small JSON files. No CLI command, test, or heavy load was run.

## 1. Weather data: observed and forecast rain (the hourly live-rain feed and the gauge side)

### Takeaway
The only live data in the project is rain. Every hour, a stateless GitHub Actions job publishes ECMWF IFS rain
(0.1° grid). For each viewer reach (667,435 reaches of 2 km² or more, in 16 region files of 24-405 KB gzipped), it
gives the mean depth (mm) over the whole upstream catchment and the rain volume (m³) for the past and next
1/3/6/12/24 h. It also publishes ten small rain-map PNGs. The "observed" rain is model short-lead hours, not gauge
or radar data. The council-gauge scaling exists only locally and is not published. Gauges cover only WCRC, TDC and
ECan (South Island).

### Cited Findings
**Pipeline and freshness**
- Started every hour at :07 UTC by a Cloudflare Worker. `rain.yml` has no schedule of its own. Steps: check out
  `rain-inputs` (~35 MB) → `rain ecmwf` (~36 MB fetched, ~1 min) → `rain totals` (~8 s) → `rain publish` (~4 s) →
  force-push one orphan commit to the `rain` branch, which "only ever holds the latest files" — [docs/live-rain.md](/srv/dev/river-finder/docs/live-rain.md)
- Stateless: each run rebuilds both 24 h buffers from scratch. The observed window is the 24 h up to the latest
  whole hour. Each hour comes from the newest IFS run that has it (leads 1-6 of earlier runs, then the latest
  run's leads up to now; `obs_leads = [1, 18]`, `obs_runs = 6`) — [docs/live-rain.md](/srv/dev/river-finder/docs/live-rain.md); [config/rainfall.toml](/srv/dev/river-finder/config/rainfall.toml)
- Failure modes: exit 75/124 keeps the old files. The job fails once the files are `STALE_HOURS` (12) old. The
  browser refuses to draw an index more than 12 h old (`RF.rain.staleHours`) — [docs/live-rain.md](/srv/dev/river-finder/docs/live-rain.md); [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md)
- Snapshot example: `generated` 2026-12-01T16:08:34Z, `now` 16:00Z. Observed from ECMWF runs 2026-11-30 12Z,
  18Z, 2026-12-01 00Z and 06Z. Forecast from run 06Z, 10.1 h old (`newest_run_age_hours`). Reader `openmeteo-s3`
  — [git-show:origin/rain:index.json](git-show:origin/rain:index.json)
- Source grid: ECMWF IFS open data 0.1° (lon0 165.8, lat0 -33.8, 133 × 141 cells), read through Open-Meteo's
  S3 copy. A GSMaP satellite grid (132 × 140) is configured but is not the observed source (`[observed] source =
  "ecmwf"`) — [config/rainfall.toml](/srv/dev/river-finder/config/rainfall.toml)

**Published files (branch `rain`; the site reads them from raw.githubusercontent.com with CORS `*`, cached 5 min)**
- `index.json` (18.6 KB): schema 1, format "river-finder live rain v1.1". It holds `windows` [1,3,6,12,24], the
  `observed`/`forecast` blocks (per window: start, end, hours_with_data, missing_hours, products, runs, leads,
  reaches_incomplete), `ecmwf` run ages, `units`, `flags`, `attribution`, `licences`, `regions` (file, n, bytes,
  sha256), `totals` (rows 1,237,584 national reaches), `scaling` (`publish: false`, "no gauge scale factor
  applied"), `overlay`, `inputs` (national build and digests) and `job` — [git-show:origin/rain:index.json](git-show:origin/rain:index.json)
- `<region>.bin.gz` (16 files, 2.3 MB in all, counted; from 23.9 KB for Auckland to 405 KB for Southland). Binary
  layout: magic `RFR1`, uint32 header length, uint32 data offset, JSON header, then little-endian columns. Element
  `j` is the region's viewer reach `j`, and `n` must equal the site's reach count — [src/river_finder/rainfall/live.py](/srv/dev/river-finder/src/river_finder/rainfall/live.py); [git-show:origin/rain-inputs:rain/viewer.json](git-show:origin/rain-inputs:rain/viewer.json)
- Per-reach fields (`<p>` = `obs` | `fc`, `<x>` = 1, 3, 6, 12, 24 h) — [src/river_finder/rainfall/live.py](/srv/dev/river-finder/src/river_finder/rainfall/live.py):
  - `area_km2` (u16log): the upstream pixel area the depths are averaged over;
  - `<p>_mm_<x>h` (u16null, 0.1 mm steps): mean upstream rain depth, mm; null = no value;
  - `flags` (u8 bits): 1 outlet, 2 tile-edge outlet, 4 tile-edge outlet > 200 km², 8 drains to a tile edge,
    16 area short (the total misses ≥ 5 % and ≥ 1 km² of the catchment);
  - `<p>_miss_<x>h`: most hours missing upstream;
  - `<p>_prod_<x>h`: products used (bits);
  - `<p>_scale_<x>h`: 1 raw, 2 gauge-scaled, 3 mixed, 0 no value.
- Volume is derived as `m3 = mm × area_km2 × 1000`. It is rain volume, not runoff — [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md)
- Rain map: `rainmap_<obs|fc>_<x>h.png`, 10 files of 0.65-2.6 KB. Each is an 8-bit palette PNG with one pixel per
  0.1° cell, classes at `breaks_mm` 0.2, 0.5, 2, 5, 10, 25, 50, 100. Raw ECMWF values: the page must say "model
  rain, not radar" — [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md); [git-show:origin/rain](git-show:origin/rain)
- Reference decoders exist in Python (`rainfall.live.decode_region`) and JS (`RF.rain.decode`, `RF.rain.at(data,
  reach)` → `{area, flags, past:{x:{mm,m3,miss,products,scale}}, next:{…}}`) — [src/river_finder/rainfall/live.py](/srv/dev/river-finder/src/river_finder/rainfall/live.py); [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md)

**Inputs branch `rain-inputs` (fixed between national builds)**
- `rain/weights_ecmwf.npz` (20.9 MB: grid cell → local-catchment weights), `rain/network.npz` (20.2 MB: reach
  network), `rain/scaling_zones.npz` (0.56 MB), `viewer.json`, `manifest.json` (national build 2026-11-30T22:16Z,
  rows_digest 175bdf581cd9b566, 17 scaling zones) — [git-show:origin/rain-inputs:manifest.json](git-show:origin/rain-inputs:manifest.json)

**Local-only rain products (need the national root `<root>/rain/`; not present on this box now)**
- `rain totals` writes `<root>/rain/totals.npz` + `.json`: upstream mm and m³ per reach and window, for all ~1.24 M
  national reaches (not only the viewer reaches) — [CLAUDE.md](/srv/dev/river-finder/CLAUDE.md)
- `rain gauges`: hourly gauge totals from WCRC and TDC (Hilltop) and ECan (Open Data Portal) →
  `gauges/gauges_hourly.npz` + `.json`, `sites.json` and per-gauge series cached 60 days. Each hour has a state:
  0 good, 1 raw, 2 suspect, 3 missing. Status on 2026-11-21: 358 sites listed, 251 active (WCRC 60, TDC 81,
  ECan 110). Regions: Canterbury 111, Tasman 80, West Coast 57, Marlborough 2, Otago 1 — [docs/rain-gauges.md](/srv/dev/river-finder/docs/rain-gauges.md)
- `rain scale`: per-zone factor = gauge rain / ECMWF rain over 30 days. Factors on 2026-11-22: Canterbury divide
  1.195, Canterbury east 0.800 (target 0.508), West Coast 0.906 (→ 1.007), Tasman 1.037, the 11 other zones 1
  (no gauges). "The North Island and Southland have no gauge councils yet" — [docs/rainfall-scaling.md](/srv/dev/river-finder/docs/rainfall-scaling.md)
- Gauge scaling in the hourly job: "design, not built" — [docs/live-rain.md](/srv/dev/river-finder/docs/live-rain.md)

**Reliability evidence**
- Two West Coast storms (14-17 Nov and 24-27 Oct 2026). Over the gauges, raw ECMWF had 94-95 % of the gauge rain.
  Per gauge, the ratio ranged 0.46-2.27 (RMS log ratio 0.33). Per catchment the error was ±30-50 % (Hokitika
  ~70 % of gauge-based rain; Ahaura, Buller, Haast 125-160 %). Timing was good (hourly r 0.98 at lag 0), and the
  peak was lower and broader (8.3 vs 10.1 mm/h) — [docs/rainfall-validation-westcoast-2026-11.md](/srv/dev/river-finder/docs/rainfall-validation-westcoast-2026-11.md)
- "Raw ECMWF is close to the gauges in total and wrong in where the rain fell". A single zone factor cannot fix the
  spatial error — [docs/rainfall-validation-westcoast-2026-11.md](/srv/dev/river-finder/docs/rainfall-validation-westcoast-2026-11.md)
- ECMWF is a 9 km model that "misses part of the orographic rain" over steep terrain and "elsewhere it can
  over-forecast" — [docs/rainfall-scaling.md](/srv/dev/river-finder/docs/rainfall-scaling.md)

**Static rain-station metadata on the site**
- `gauges.json` (78 KB) `rain`: 238 NIWA CliFlo stations `[agent, name, lat, lon, owner]`, location only, no
  readings. Licence: "none stated" — [git-show:origin/site:gauges.json](git-show:origin/site:gauges.json); [docs/data-sources.md](/srv/dev/river-finder/docs/data-sources.md)

### Inferences
- At query time a chatbot can cheaply answer "how much rain fell / is forecast over the catchment above reach X in
  the last/next N hours". It needs `index.json` plus one region file (≤ 0.4 MB gz), and it can resolve the reach
  through the site's region data and the viewer index. Every answer should give the window times and the run age,
  and should say that the rain is model rain, as the site does.
- The feed has no memory beyond 24 h. Antecedent wetness ("it rained 80 mm two days ago") is not available
  without archiving the hourly branch (each push overwrites it) or using the local gauge or Open-Meteo archive
  readers.
- Gauge-scaled values would improve Canterbury east and the divide most. They cannot be published until the
  council licences are confirmed (rf-t26.14).

### Gaps
- No rainfall-to-flow model. A search for "runoff", "unit hydrograph" and "antecedent" in `src` found nothing.
  "Is the river running now" cannot be answered from rain alone.
- No temperature, freezing level, snowmelt or wind data, and no radar.
- Local gauge and scaling outputs are not on this box now (the rebuild root has no `rain/`), so their current
  state is unknown.
- The rain branch snapshot was not refreshed (no fetch), so I could not confirm the job is still running hourly
  today.

## 2. Existing river information: known runs, grades, names, hazards (the labels that seed a QA dataset)

### Takeaway
Three committed label files carry the paddling knowledge:
- `labels/guide_research.json`: 339 whitewater sections (grade 2 and up), mostly from NZ RiverGuide, with grades,
  put-in/take-out coordinates with accuracy grades, short descriptions, hazard tags, fatalities, gauge names, flow
  notes, access type and popularity. Licence CC BY-SA 3.0 NZ.
- `labels/known_runs.toml`: 8 local or reference sections.
- `labels/not_runnable.toml`: 3 placed no-go stretches.

The site already publishes 353 placed sections per region. Audits (leads check, section audit) add human-checked
facts. These are the most direct seed for a labelled QA set.

### Cited Findings
**`labels/guide_research.json` (764 KB; generated 2026-11-13, edited 2026-12-01)**
- `metadata`: title "New Zealand whitewater sections (grade 2 and up)", `record_count` 339. Licence CC BY-SA 3.0
  NZ, attribution "Contains information adapted from the NZ RiverGuide … Credits: WWNZ and Graham Charles (NZ
  Whitewater 4th Edition 2006)". Sources used: the NZ RiverGuide API (primary), packraftingtrips.nz, FurtherFaster,
  Ruahine WWC, RiverApp (gauge lookup), and news/coroner/AW accident database for fatalities. There is also an
  `unattached_incidents` list (deaths not tied to a section) and a disclaimer "compiled from public sources, not
  current beta" — [labels/guide_research.json](/srv/dev/river-finder/labels/guide_research.json)
- Per-section fields: `id, river, section, region, region_riverguide, island, grade, grade_hardest, grade_min,
  grade_max, length_km, gradient_m_per_km, time, put_in_description, put_in_coords [lat, lon],
  inferred_put_in_coords, put_in_coord_source, put_in_coord_accuracy, take_out_* (same), put_in_river,
  take_out_river, gauge, flow_notes, description, other_source_notes, hazards[], deaths[], tags[], popularity,
  access_type[], commercially_rafted, riverguide_markers, sources[{title,url}], primary_source, attribution,
  licence, data_notes, grading_note, straight_line_km, distance_check` — [labels/guide_research.json](/srv/dev/river-finder/labels/guide_research.json)
- Distributions (counted):
  - primary source: riverguide 269, packraftingtrips.nz 62, FurtherFaster 5, other 3;
  - region: West Coast 75, Canterbury 44, Tasman 37, Otago 34, Southland 25, Waikato 24, BoP 23,
    Manawatū-Whanganui 23, Hawke's Bay 19, Wellington 15, Taranaki 9, Marlborough 6, Northland 4, Gisborne 1;
  - grade_max: 2 → 71, 3 → 95, 4 → 108, 5 → 57, 6 → 7, 1 → 1;
  - popularity: standard 203, niche 71, classic 65 — [labels/guide_research.json](/srv/dev/river-finder/labels/guide_research.json)
- Hazard tags (counted): wood/strainers 96, portages 66, holes/hydraulics 47, remote/committing 39, sieves 23,
  cold/glacial water 22, undercuts 17, private land/access 14, slips/rockfall 12, weir/hydraulic 12, willows 10,
  flash floods 10, fences/wire 9, jet boats 9, didymo 4, acidic water 2, bungy 2, siphons 1 — [labels/guide_research.json](/srv/dev/river-finder/labels/guide_research.json)
- Tags (counted): walk_in 125, waterfalls 68, packraft_beta 62, multi_day 56, flood_run 52, steep_creek 44,
  heli_access 38, park_and_play 21, commercially_rafted 18, dam_release 13, roadside 11, big_volume 11,
  glacier_fed 5. access_type: roadside/short shuttle 175, walk-in 125, multi-day 56, heli 38 — [labels/guide_research.json](/srv/dev/river-finder/labels/guide_research.json)
- Coverage of the free-text and numeric fields (counted):
  - `gauge` named in 127 sections, as IDs ("FL334833") or names ("Mohaka River at Raupunga");
  - `flow_notes` in 69 (e.g. "~6.3 cumecs on Ohau at Rongomatane for II-II+", "Flood only.");
  - `time` in 232, `length_km` in 210, `gradient_m_per_km` in 149;
  - descriptions are short (median 140 characters);
  - deaths: 26 incidents on 19 sections, people not named — [labels/guide_research.json](/srv/dev/river-finder/labels/guide_research.json)
- Coordinate quality (counted): put-in "as published" 271, low 38, high 20, medium 8. Take-out low 151, high 91,
  medium 60, as published 26. The metadata says that low accuracy (~5 km or worse) is "for orientation only" — [labels/guide_research.json](/srv/dev/river-finder/labels/guide_research.json)
- `ml.py`: guide fields such as tags, portages, deaths, popularity, access type, gauge and flow notes "are never
  features". Only extents, status, held_out and grade (for reporting) are used — [src/river_finder/ml.py](/srv/dev/river-finder/src/river_finder/ml.py)

**`labels/known_runs.toml` (8 sections)**
- Schema: `region, river (REC2 name), status (runnable|not_runnable), grade, held_out, put_in/take_out [lon, lat]
  or outlet + upstream_km or name-only, *_river snap names, coords (sourced|inferred), source` (free text). The
  entries are Wairoa (5, dam release), Tuakopae (4+), Mangakarengorengo (3, hardest 5; held out as the test river),
  Ohinemuri (4-4+), Mangakahia (3+), Waima and Waipoua (no grade), and Mikonui (packraft 2) — [labels/known_runs.toml](/srv/dev/river-finder/labels/known_runs.toml)

**`labels/not_runnable.toml` (version 2026-12-01; 3 stretches, 4 reaches)**
- Tarawera Falls and the sump above them (BoP, inferred), Nevis Slot Gorge (Otago, mandatory portage, inferred)
  and Teviot Wolfs Portage (Otago, sourced marker). Fields: `id, kind, name, put_in/take_out, coords, method,
  source, record, section_title, url, snippet, summary` (own words), `retrieved, reviewed` — [labels/not_runnable.toml](/srv/dev/river-finder/labels/not_runnable.toml)
- "Only 3 stretches (4 reaches of 2 km² or more) could be placed. The guides name 15 more … but they give no place
  for them. The OpenStreetMap portages could not be fetched." The labels measure the models only and are not used
  in training — [docs/not-runnable-labels.md](/srv/dev/river-finder/docs/not-runnable-labels.md)

**Published placed sections (site branch)**
- `<region>_sections.json`: 353 sections over 16 regions (counted: riverguide 275, packrafting 62, local 8,
  other 8). Each record: `{id, river, section, grade, gnum, gmin, gmax, src, srcName, desc, putIn, takeOut,
  putInDesc, takeOutDesc, coords, gauge, flow, len, time, hazards, deaths, popularity, status, links:[{t,u}], how,
  dropped, gap, m:[reach indices]}` — [git-show:origin/site:bay-of-plenty_sections.json](git-show:origin/site:bay-of-plenty_sections.json); [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md)
- `<region>_nogo.json`: the 3 stretches, with `summary` in own words, a `snippet` of a few source words, `spot`,
  `ends`, `coords`, `m` reaches (BoP 882 B, Otago 1.6 KB; the other regions are empty) — [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md); [git-show:origin/site](git-show:origin/site)
- Packed per-reach label columns in `<region>_seg.txt`: `sta` (0 unknown, 1 runnable, 2 not runnable), `gr`
  (highest stated grade), `lho` (held out). `segInfo.listed` lists the rivers named in the guides — [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md); [git-show:origin/site:bay-of-plenty.json](git-show:origin/site:bay-of-plenty.json)

**Names**
- Reach names: REC2 name (nearest REC2 reach within 150 m, area 0.6-1.6×), else the LINZ river name (LDS 103632,
  within 30 m). `river_rec2` and `river_linz` are kept separately — [docs/lidar-extraction-spec.md](/srv/dev/river-finder/docs/lidar-extraction-spec.md)
- Name matching folds diacritics (Ōhau = Ohau) and drops kind words (river, stream, creek, awa) through
  `names.norm_river` — [src/river_finder/names.py](/srv/dev/river-finder/src/river_finder/names.py)
- `<region>.json` `rec2`: NIWA REC2 main rivers `{n, o (order), a (km²), c (coords)}` — [git-show:origin/site:bay-of-plenty.json](git-show:origin/site:bay-of-plenty.json)

**Human-checked audits (ready-made QA-style facts)**
- Leads check (2026-11-30). 22 model leads were checked against public sources: 2 documented as paddled grade 2+,
  6 packraft-only easy water, 14 with no evidence found ("does not mean not runnable"). It also produced 4 proposed
  run labels and 4 low-accuracy no-go spots, plus fixes to `guide_research.json` — [docs/audits/leads-check-2026-11.md](/srv/dev/river-finder/docs/audits/leads-check-2026-11.md)
- Proposed (not yet applied) labels: `docs/audits/proposed/known_runs-2026-11.toml`,
  `not_runnable-2026-11.toml` — [docs/audits/proposed](/srv/dev/river-finder/docs/audits/proposed)
- Section audit after the 1 m switch: of 346 sections, 247 placed the same, 82 changed, 16 moved, 1 new. Rakaia
  Gorge, Waihou near Putaruru and the Cascade fall back to the name rule — [docs/nz1m-finish.md](/srv/dev/river-finder/docs/nz1m-finish.md)
- Other audits: `sections-bl3-2026-11.md`, `maf-outliers-2026-11.md`, `not-runnable-2026-11.md`,
  `v3-top-runs-2026-11-18.md` — [docs/audits](/srv/dev/river-finder/docs/audits)
- 1 m LiDAR coverage of guide sections: 337 runnable sections placed; 288 fully under LiDAR, 16 partly, 33 not at
  all (mostly Queenstown Lakes, Fiordland, Taieri, Rangitikei, Mangahao) — [docs/lidar-coverage.md](/srv/dev/river-finder/docs/lidar-coverage.md)

### Inferences
- `guide_research.json` can generate a first QA set directly, as templated questions with the record as the gold
  answer. Examples: grade of section S; put-in/take-out and how good the points are; known hazards; walk-in or
  heli; dam release or flood run; gauge named; fatalities. The deaths and hazard fields support safety-oriented
  questions. The site's `_sections.json` links each section to reach indices, so questions can join to the rain and
  terrain data.
- The audits contain question/answer pairs with provenance ("is lead X documented? → no evidence / packraft I-II").
  These suit "unknown/uncertain" answer classes, which a chatbot must learn to express.
- Any QA dataset derived from the riverguide-sourced records inherits CC BY-SA 3.0 NZ (share-alike plus
  attribution). The packraftingtrips/FurtherFaster summaries are own-words summaries whose originals stay under
  their owners' copyright.

### Gaps
- No structured flow ranges (min/optimal/max per gauge) and no gauge-to-site ID mapping. The gauge field mixes
  IDs and names, and the RiverApp IDs are not resolved to the NIWA site numbers in `gauges.json`.
- Hazard information is tags plus short text. There is no dated condition report (new wood, slips after floods)
  and no rapid-by-rapid beta, except for 15 sections with riverguide markers.
- Only 3 placed no-go stretches, so precision questions ("what is not runnable here") have very thin ground truth.
- Grade semantics are mixed: packraft grades differ from hardshell grades (`grading_note`), and some records lack
  a grade (Waima, Waipoua).
- No photos or video of sections, and no seasonality per section beyond free text.

## 3. Predicted river information: model scores, ML predictions, reach metrics

### Takeaway
"Predicted river information" means three things here:
1. A national 0-100 percentile per reach from LightGBM cards. v6 is the site default since 2026-11-29; v5 and a
   flood-size baseline can also be chosen.
2. A run finder that joins high-scoring reaches into "runs" with length, drop, gradient, flood flow, Pareto layer,
   access distance and falls.
3. About 30 measured terrain, hydraulic and geology metrics per reach from the 1 m LiDAR rebuild.

The model target is "looks like a reach on a known guide section" (positive-unlabelled learning). It is not
"runnable today", not difficulty, and not safety.

### Cited Findings
**Cards (`models/*.json`, frozen; boosters `*.lgb.txt`)**
- v6 "LightGBM with the cross-country rf_lith geology": recipe `gbm_xsec_geo2`, created 2026-11-29, `data` "1m".
  - 31 numeric features: gradient, steep50, ksn, power, maf, gorge, head, plateau, hard_up_s4, bed_strength,
    bed_consolidated, wall_dist_m, wall_strength, knick, melton, h_to_w, valley_w, confine, bed_karst,
    karst_up_rf, rock_age, x1_w10, x1_w20, x1_wall, x1_vf, x1_b, x1_ffbf, x1_bank, x1_steep, x1_rough,
    x1_dropconc. One categorical: rf_lith.
  - Gain importance led by maf 0.342, then hard_up_s4 0.099, melton 0.089, power 0.078, plateau 0.077,
    head 0.052.
  - LightGBM with 400 trees, 31 leaves, neg_sample 0.3 — [models/v6.json](/srv/dev/river-finder/models/v6.json)
- v5 "LightGBM on the 1 m LiDAR rebuild": recipe `gbm_xsec`, 28 features plus GNS rockclass/rockgroup categoricals.
  Default from 2026-11-28 to 2026-11-29 — [models/v5.json](/srv/dev/river-finder/models/v5.json); [docs/PLAN.md](/srv/dev/river-finder/docs/PLAN.md)
- `baseline-flow-1m`: flood size only (log MAF), 1 m pool quantiles. v1-v4 are archived 8 m history (the site
  registry carries `archived` and `archived_evaluations`) — [docs/nz1m-finish.md](/srv/dev/river-finder/docs/nz1m-finish.md); [git-show:origin/site:index.html](git-show:origin/site:index.html)
- Labels the cards saw: "labels/known_runs.toml + labels/guide_research.json", split `guides-v1`, 9,882 positive
  reaches, 662,979 training reaches. The split is by whole rivers, 25 % test, stratified by guide region × grade
  band — [models/v6.json](/srv/dev/river-finder/models/v6.json); [models/evaluations-1m.json](/srv/dev/river-finder/models/evaluations-1m.json)
- Score semantics: each card stores `pool_quantiles` (1001 quantiles of its logit over every NZ reach of 2 km² or
  more), "so any national reach gets a 0-100 national percentile" — [src/river_finder/models.py](/srv/dev/river-finder/src/river_finder/models.py)
- Labels are positive-unlabelled: "a reach not on a known run is 'unlabelled', not 'not runnable'". AUC and recall
  are therefore lower bounds — [src/river_finder/models.py](/srv/dev/river-finder/src/river_finder/models.py); [src/river_finder/ml.py](/srv/dev/river-finder/src/river_finder/ml.py)
- Access never enters a model: "access correlates with being in a guide, which would reward documentation over
  terrain" — [src/river_finder/ml.py](/srv/dev/river-finder/src/river_finder/ml.py)

**Metrics**

| model | split / coords | AUC | style-matched | size-matched | recall top 10 % / 5 % | median pct |
|---|---|---|---|---|---|---|
| baseline-flow-1m | guides-v1 / any (48 rivers, 4,326 reaches) | 0.9386 | 0.9309 | 0.6171 | 0.85 / 0.629 | 96.0 |
| v5 | guides-v1 / any | 0.971 | 0.9577 | 0.8773 | 0.917 / 0.803 | 99.4 |
| v6 | guides-v1 / any | 0.9757 | 0.9659 | 0.9003 | 0.928 / 0.85 | 99.5 |
| v6 | guides-v1 / sourced (35 rivers) | 0.9849 | 0.9749 | 0.9371 | 0.963 / 0.916 | 99.7 |

— [models/evaluations-1m.json](/srv/dev/river-finder/models/evaluations-1m.json)
- v6 cross-validation (5 folds × 5 repeats, outlet-catchment folds): AUC 0.9637, style 0.9471, style × size
  0.8486, recall top 10 % 0.9119. Leave-one-region-out style AUC 0.9365 — [models/v6.json](/srv/dev/river-finder/models/v6.json)
- Not-runnable check: "Few stretches: read the numbers as anecdotes, not as a precision estimate" (3 stretches,
  4 reaches) — [models/evaluations-1m.json](/srv/dev/river-finder/models/evaluations-1m.json)
- Lead quality in practice: among 22 checked leads, 14 had no evidence and 6 were easy packraft water. "The model
  rewards big rivers in confined valleys" — [docs/audits/leads-check-2026-11.md](/srv/dev/river-finder/docs/audits/leads-check-2026-11.md)
- Top-run audits: `models/audits/v{3,4,5,6}_top_runs.csv` (60 rows each). Columns: rank, river, region,
  length_km, reaches, median/min/oof/national pct, grad, steep50_max, drop_m, area top/bottom, maf_bottom_m3s,
  gorge_m, valley_w_m, style, rockgroup, rf_lith, falls_n, falls_max_h_m, road_min_m, river_in_guides, hydro*,
  lat/lon top/bottom — [models/audits/v6_top_runs.csv](/srv/dev/river-finder/models/audits/v6_top_runs.csv)

**Published score files (site)**
- `<region>_m_<model>.txt` for baseline-flow-1m, v5 and v6: base64 of uint16 percentile × 100 plus uint8 flags per
  viewer reach. Role bits: 1 trained on, 2 test river, 4 on a guide section. Sizes 36-502 KB per region per model — [src/river_finder/models.py](/srv/dev/river-finder/src/river_finder/models.py); [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md); [git-show:origin/site](git-show:origin/site)
- Packed reach columns also carry `reg` (pooled-regression percentile) and `sig` (similarity to known runs) — [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md)
- `tiles/overview.bin.gz` (1.7 MB): 216,435 reaches of 20 km² or more with each model's score `s:<model>` — [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md)

**Run finder (client side and in `nz score`)**
- Default `run_params`: flow band [2, 8, 300, 2000] m³/s, gradient band [5, 20, 80, 150] m/km, ha_measure melton,
  threshold 0.7, gate on, flow_scaled, min_length 1 km, max gap 1 reach — [git-show:origin/site:index.html](git-show:origin/site:index.html)
- Run fields (`RF.runs.find`): `members, river, len km, drop m, grad, s50, aTop, aBot km², maf, ha, score 0-100,
  status (listed|heldout|candidate), layer (Pareto), acc, falls, fallsH`. Rankings: model, pareto, wsum, sig,
  comp — [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md)
- Server side: `runs.geojson` per region and a national `candidates.csv` (run_id, length_km, drop_m,
  mean_gradient, max_steep50, area top/bottom, maf_bottom_m3s, gorge_depth_m, melton, height_to_width,
  eff_gradient, wscore, hard_bed_frac, river). These need the national root — [src/river_finder/scoring.py](/srv/dev/river-finder/src/river_finder/scoring.py); [src/river_finder/nzscore.py](/srv/dev/river-finder/src/river_finder/nzscore.py)

**Per-reach metrics already on the site (`Region.segments`, packed in `<region>_seg.txt`)**
- All of these come from the 1 m rebuild (2 m routing) — [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md); [git-show:origin/site:bay-of-plenty.json](git-show:origin/site:bay-of-plenty.json):
  - geometry and network: `c` line (upstream→downstream), `d`/`u` down/up reach, `len` m;
  - gradient: `g` gradient m/km (smoothed), `s50` steepest 50 m m/km, `s100` steepest 100 m;
  - size and flood: `a` catchment km², `maf` mean annual flood m³/s;
  - elevation and relief: `zt`/`zb` m NZVD2016, `mel` Melton ratio, `hw` gorge depth / valley width, `gorge` m,
    `head` m;
  - power and rock: `ksn`, `pow` stream power kW/m, `hard` (bed strength ≥ 4);
  - name and labels: `r` REC2/LINZ name index;
  - 1 m steps: `stp` bed steps ≥ 1 m, `smax` tallest step m, `f1m` steps ≥ 5 m (waterfall candidates);
  - data source: `lake`, `dsrc` (0 LiDAR, 1 mixed, 2 8 m fallback, 3 lake fill), `ly` LiDAR survey end year;
  - features: `z` standardised features (`segInfo.features`: 13 names).
- `<region>_x.txt`: `dRoad`, `dTrack`, `dFoot` (m), `fallsN`, `fallsH` (OSM) — [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md)
- Feature descriptions with units (e.g. "x1_b: shape exponent b of w ~ h^b … 1 V, 0.5 parabola, 0 box") are
  embedded in the site's `rf-data` registry `descriptions` — [git-show:origin/site:index.html](git-show:origin/site:index.html)

**Metrics only in the national root (not published)**
- The full spec (≈150+ fields) includes, among others:
  - profile: `steepest_200m`, `longest_flat_m`, `steps_drop_m`, `drops_n`, `falls3_n/max_m` (spread drops),
    `sinuosity`;
  - valley and catchment: HAND widths, `relief_m`, `upstream_lake_frac`, `catch_lidar_share`, `seam_dist_m`,
    `water_flat_share`;
  - cross-sections: the 1 m cross-section summaries `x1_*` (widths at 15 stages, bankfull width/area, bank angles,
    entrenchment);
  - flood hydraulics: `x1_h_q`, `x1_w_q`, `x1_v_q` (Manning flood stage, width and velocity at MAF);
  - reach type: Montgomery & Buffington probabilities and paddling `style` (too small/unrunnable, bedrock slides &
    gorges, boulder-garden creek, pool-drop steep creek, continuous read-and-run, easy pool-riffle) — [docs/lidar-extraction-spec.md](/srv/dev/river-finder/docs/lidar-extraction-spec.md); [src/river_finder/reachtype.py](/srv/dev/river-finder/src/river_finder/reachtype.py)
- National file sizes:
  - `reaches.parquet` ~1.5 GB;
  - `x1.arrow` ~300 MB;
  - `steps.arrow` ~55 MB;
  - scored regions plus segment, ML, external and hydro tables ~3.5 GB;
  - `segments_table.pkl` 680 MB in the 2026-11-30 build — [docs/lidar-extraction-spec.md](/srv/dev/river-finder/docs/lidar-extraction-spec.md); [git-show:origin/rain-inputs:manifest.json](git-show:origin/rain-inputs:manifest.json)
- The 1 m profile, sections and step positions are stored per tile (`profiles.arrow`, `xsec.arrow`, `steps.arrow`,
  `x1_reach.arrow`) — [docs/lidar-extraction-spec.md](/srv/dev/river-finder/docs/lidar-extraction-spec.md)

### Inferences
- For a chatbot the honest wording of a score is "this reach ranks in the top X % of NZ reaches for resembling
  guidebook whitewater (model v6)". It is not "runnable", not "grade N", and not "safe". Its strongest single
  driver is flood size (maf gain 0.34), and the baseline alone gets AUC 0.94. Size-matched AUC (0.90) is the fairer
  skill measure.
- The leads-check result (most leads either undocumented or easy water) should calibrate how confidently new leads
  are described.
- Reach-type "style" would be valuable for answers ("pool-drop steep creek"), but it is not in the site's data
  files. Exposing it needs the national root or a new web-data field.

### Gaps
- No grade or difficulty prediction, no flow-dependent prediction (the score is static per build), and no
  per-reach uncertainty.
- Model explanations per reach (e.g. SHAP) are not stored. The registry only has global gain importance.
- The national root that holds the richer metrics is being rebuilt. 67 of 378 tiles were done at 2026-12-02T00:24Z
  (`data/rebuild/run.log`), so the merged tables are not on this box now — [data/rebuild/run.log](/srv/dev/river-finder/data/rebuild/run.log)

## 4. Baseline knowledge layers: geology, geography/terrain, hydrology, hydro schemes, access, imagery

### Takeaway
Each reach is joined to:
- GNS 1:250k geology (harmonised into rf_lith classes);
- NIWA flood statistics (natural MAF, corrected);
- curated hydro-scheme flags (24 schemes);
- OSM waterfalls, rapids, roads and tracks (via Overture);
- the LINZ LiDAR survey and year;
- the LINZ aerial-photo survey;
- REC2/LINZ names and regions.

Most of these are published per region on the site in small JSON files. All are static per national build.

### Cited Findings
**Geology**
- Source: GNS Geological Map of NZ 1:250 000, 4th ed. (2023), CC BY 4.0, ~250 m positional accuracy — [docs/data-sources.md](/srv/dev/river-finder/docs/data-sources.md); [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md)
- rf_lith: cross-country classes (`config/geology/rf_lith.csv`: 14 classes, C_carbonate … X_none) through a
  per-unit NZ lookup (`nz_gns.csv`, 68 rows). Per reach:
  - bed: `rf_lith`, `bed_strength` (ISRM bands 1-5), `bed_consolidated`, `bed_karst`;
  - valley wall: `wall_dist_m` (≤ 500), `wall_strength`;
  - catchment: `upstream_s4_frac`, `upstream_karst_rf_frac`, and the top-3 upstream classes with shares — [docs/lidar-extraction-spec.md](/srv/dev/river-finder/docs/lidar-extraction-spec.md); [models/v6.json](/srv/dev/river-finder/models/v6.json)
- Site file `<region>_geo.json` (0.2-3.0 MB per region, 16 MB national, 3 MB gzipped):
  - per viewer reach: `wallD`, `bed`, `bedS`, `bedF`, `bedRock` (GNS main rock), `bedUnit` (GNS simple name),
    `wall`, `wallS`, `wallRock`, `hardUp`, `karstUp`, `up1..3` with shares;
  - lookups `classes`, `rocks`, `units`;
  - the details text says that small outcrops and the actual bed may differ — [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md)
- Limits: strength is intact strength, not erodibility. The wall is measured from the reach midpoint on a 1:250k
  map — [docs/geology-rf-lith.md](/srv/dev/river-finder/docs/geology-rf-lith.md)

**Terrain / LiDAR**
- 85 % of NZ has 1 m LiDAR (88 % of guide-section km). Coverage is weak in Otago (31 %), Southland (63 %),
  Wanganui (73 %) and Manawatu (80 %). Capture years 2008-2026; 61 % of covered reach km were flown 2023-2026. The
  8 m contour DEM fills the gaps, with a seam correction (median |offset| 2.8 m) — [docs/lidar-coverage.md](/srv/dev/river-finder/docs/lidar-coverage.md)
- "Water in the 1 m DEM is never a bed". Lakes and rivers are flattened or interpolated, so gradients and steps on
  wide water are unreliable. This is flagged per reach (`water_flat_share`, `steep50_water`) — [docs/lidar-coverage.md](/srv/dev/river-finder/docs/lidar-coverage.md); [docs/lidar-extraction-spec.md](/srv/dev/river-finder/docs/lidar-extraction-spec.md)
- National counts: 1,238,220 merged reaches. 667,435 viewer reaches (≥ 2 km²) over 16 river-guide regions
  (counted from `regions_index.json`) — [docs/nz1m-finish.md](/srv/dev/river-finder/docs/nz1m-finish.md); [git-show:origin/site:regions_index.json](git-show:origin/site:regions_index.json)
- Per-region rasters on the site (Web Mercator): `_hs.jpg` hillshade, `_area.png` catchment-area code, `_catch.png`
  local catchments, `_trunc.png` truncation mask — [src/river_finder/viewer_nz.py](/srv/dev/river-finder/src/river_finder/viewer_nz.py)

**Hydrology / floods**
- NIWA Henderson & Collins (2018) flood statistics on REC1 (MAF, Q10, Q100), CC BY-NC 4.0. Joined as specific
  MAF × our area. 11 % of reaches ≥ 2 km² are unmatched (30 % over 1,000 km²) and get refilled. The values are
  capped at a gauge envelope 27.2·A^-0.25 — [src/river_finder/maf.py](/srv/dev/river-finder/src/river_finder/maf.py); [docs/new-region/04-flow-floods.md](/srv/dev/river-finder/docs/new-region/04-flow-floods.md)
- Accuracy at 528 matched gauges: 75.9 % within 1.5× (H&C itself 78 %) — [docs/new-region/04-flow-floods.md](/srv/dev/river-finder/docs/new-region/04-flow-floods.md)
- Static flow-gauge table on the site: `gauges.json` `flow` lists 634 NIWA flood-statistic sites `[site, name, lat,
  lon, council, operator, funder, area km², record years, maf, q10, q100]`. These are statistics, not readings — [git-show:origin/site:gauges.json](git-show:origin/site:gauges.json)
- Other national layers (in the root, not on the site): REC2 reaches + names (CC BY-NC), NIWA large catchments
  (90 basins), Stats NZ regional councils (generalised) — [docs/data-sources.md](/srv/dev/river-finder/docs/data-sources.md)

**Hydro schemes**
- `config/hydro.toml`: 24 schemes, 82 points (intake / dam / return), each with operator, notes and cited sources
  (EA Hydrological Modelling Dataset Report 4, operator pages). Per reach: class `diverted` | `regulated` |
  `reservoir` | "", plus scheme, point and share — [config/hydro.toml](/srv/dev/river-finder/config/hydro.toml); [docs/hydro.md](/srv/dev/river-finder/docs/hydro.md)
- Site file `<region>_hydro.json` (0.4-31.5 KB): `classes, exclude, notes, schemes[{id,name,operator,note,src}],
  r[[reach, class, scheme, share %]]` — [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md); [git-show:origin/site:bay-of-plenty_hydro.json](git-show:origin/site:bay-of-plenty_hydro.json)
- Release days appear only as free text in scheme notes, e.g. the Kaimai Wairoa "runs on release days (about 26 a
  year)" — [config/hydro.toml](/srv/dev/river-finder/config/hydro.toml)

**Waterfalls, rapids, access**
- OSM via Overture 2026-10-21.0 (ODbL): 2,095 NZ waterfalls (997 with height), 252 rapids, ~760k road, track and
  path segments — [docs/data-sources.md](/srv/dev/river-finder/docs/data-sources.md)
- Site file `<region>_falls.json` (1-21 KB): `[lon, lat, name, height_m|null, reach, kind, osm id, …]` — [git-show:origin/site:bay-of-plenty_falls.json](git-show:origin/site:bay-of-plenty_falls.json)
- Road access classes (2026-11-30): `road`, `restricted` (private or permit-only: 52,694 lines), `track` (4WD or
  closed). Per-reach distances `d_road_m`, `d_track_m`, `d_foot_m` are crow-fly to any point of the reach, capped
  at 20 km. The median `d_road_m` is 812 m, and 39.6 % of reaches lie within 500 m of a public road — [docs/data-sources.md](/srv/dev/river-finder/docs/data-sources.md); [docs/new-region/countries/new-zealand/08-access-law.md](/srv/dev/river-finder/docs/new-region/countries/new-zealand/08-access-law.md)
- "The classes are OSM highway classes, not legal access". There is no tenure layer (DOC conservation land is
  planned, not built). 26 of 339 researched sections mention permission, fees, permits or closures — [docs/new-region/countries/new-zealand/08-access-law.md](/srv/dev/river-finder/docs/new-region/countries/new-zealand/08-access-law.md)

**Imagery**
- `<region>_aerial.json`: per viewer reach, the LINZ survey Basemaps draws on top at zoom 16 (title, GSD, capture
  dates, category), plus partial coverage. 99 % of 612,000 reaches are covered; the gap is 12 % of West Coast
  reaches — [docs/data-sources.md](/srv/dev/river-finder/docs/data-sources.md); [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md)

### Inferences
- A chatbot can give a geology or hydro sentence per reach from small published JSON: "bed on Holocene river
  gravels; greywacke walls 120 m away; 64 % of the catchment on strong rock; Kaimai scheme diverts ~95 % of the
  natural flow here". No national root is needed.
- MAF is a natural flood statistic. Below hydro intakes the chatbot must use the hydro flag to avoid overstating
  the flow.

### Gaps
- No mean flow, low flow, flow duration or seasonality per reach. REC2 modelled flows and HOTRUNZ monthly rainfall
  are listed as sources but are not fetched.
- No land tenure, legal access, closures, campsites or shuttle info, and no bank-specific access.
- No canopy or logjam layer: the DSM is not used, and wood hazards are invisible to the data.
- Release calendars are not structured.

## 5. The web app's data contract: what the browser loads, and query-time cost

### Takeaway
The published site (branch `site`, 381 MB in all, counted) is a static set of per-region files plus viewport
tiles that a chatbot could reuse as its retrieval layer. The small JSONs (sections, no-go, hydro, falls, gauges,
aerial, geo, index) and the live-rain files are cheap. The packed reach file (`_seg.txt`, 1.3-17.8 MB per region)
and the tiles are the heavy part. Decoders exist in Python and JS. Anything beyond the packed columns needs the
national root, which is not on this box today.

### Cited Findings
- Site build: 2026-12-01, commit 1dcd9c1. Registry default `v6`, `data` "1m", models baseline-flow-1m, v5, v6.
  The `rf-data` JSON embedded in `index.html` (1.07 MB) holds:
  - `app` (target, built, commit, rainBase, Basemaps key);
  - `regions`;
  - `model` (legacy run params, feature descriptions, holdout, LORO CV);
  - `registry` (models, evaluations 128 KB, cv, descriptions, archived 8 m cards and evaluations) — [git-show:origin/site:index.html](git-show:origin/site:index.html)
- Per-region files on the site (16 regions), with sizes from `git ls-tree -l`:

| file | content | size range |
|---|---|---|
| `<r>.json` | metadata, bounds, REC2 main rivers, reference markers, `segHead` (31 packed fields), `segInfo` (rivers, listed, features, sections) | 0.18-2.6 MB |
| `<r>_seg.txt` | packed reach columns (base64) | 1.3-17.8 MB |
| `<r>_x.txt` | road/track/foot distances, OSM falls | 97 KB-1.3 MB |
| `<r>_m_<model>.txt` | model percentiles + role flags | 36-502 KB each |
| `<r>_sections.json` | placed guide sections | 2 B-103 KB |
| `<r>_nogo.json` | no-go stretches | 37 B-1.6 KB |
| `<r>_hydro.json` | hydro flags | 0.4-31.5 KB |
| `<r>_falls.json` | waterfalls/rapids | 1.1-21 KB |
| `<r>_aerial.json` | aerial survey per reach | 19-376 KB |
| `<r>_geo.json` | rock type per reach | 0.2-3.0 MB |
| `<r>_hs.jpg`, `_area.png`, `_catch.png`, `_trunc.png` | rasters | up to 8.7 MB |

— [git-show:origin/site](git-show:origin/site); [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md)
- National files on the site:
  - `gauges.json` (78 KB), `regions_index.json` (3.6 KB);
  - `ml.html` (1.66 MB, the ML page);
  - `tiles/index.json.gz` (0.48 MB: tile list, regions, every known section and no-go line, waterfalls, model ids);
  - `tiles/overview.bin.gz` (1.7 MB);
  - 1,534 `tiles/r11_<x>_<y>.bin.gz` (70 MB, median 48 KB);
  - 16 `tiles/<r>.net.bin.gz` (3.5 MB: network d/u/r/a, tile, cut flags) — [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md); [git-show:origin/site](git-show:origin/site)
- Join keys: everything per region joins by (region, viewer reach index `vi`). Each reach is in exactly one tile
  and one region. Rain files use the same `vi` order and refuse a reach-count mismatch — [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md); [src/river_finder/rainfall/live.py](/srv/dev/river-finder/src/river_finder/rainfall/live.py)
- `RF` JS API (stable contract):
  - `RF.data.region/scores/hydro/gauges/net/tiles`;
  - `RF.rain.region/at/span/index`;
  - `RF.runs.find/findMany/measure/upstream/pieces`;
  - feature kinds `run, reach, section, waterfall, gauge-flow, gauge-rain, rapids, road, track, foot, nogo`;
  - deep links `#map?area=…&at=lon,lat,zoom`, `#top?area=…` (area texts `box:`, `poly:`, `region:`, `catch:`) — [src/river_finder/web/README.md](/srv/dev/river-finder/src/river_finder/web/README.md)
- Page briefs: Top rivers ranks runs per region or area, with filters for grade band, length, gradient, flow,
  access, falls and not-in-guides. Models shows cards, evaluations and run-finder tuning — [docs/ui/top-rivers.md](/srv/dev/river-finder/docs/ui/top-rivers.md); [docs/ui/models.md](/srv/dev/river-finder/docs/ui/models.md)
- Safety text used site-wide: "Leads only. Not safety advice … It does not say that any river is safe, runnable or
  open to the public", with points on scouting, flow checks, invisible hazards, access, and data errors — [src/river_finder/web/core/credits.js](/srv/dev/river-finder/src/river_finder/web/core/credits.js)
- What is on this box now:
  - `data/nz1m/` holds the input layers (access.gpkg 321 MB, flood.gpkg 328 MB, geology.gpkg 154 MB, rec2.gpkg
    249 MB, councils, large_catchments, waterfalls 0.4 MB, plan.json) and 66 finished tile directories;
  - `data/nz/` is empty;
  - there is no `viewer_nz/`, `rain/`, `reaches.parquet` or `segments_table.pkl`;
  - `data/analysis/lidar/` holds the coverage gpkg and the STAC cache — counted via `ls`/`du` on [data/](/srv/dev/river-finder/data)

### Inferences
- Cheap at query time:
  - the site's small JSONs per region (sections, no-go, hydro, falls, aerial; geo for rock);
  - `gauges.json`;
  - the rain `index.json` plus one region `.bin.gz`;
  - one model score file.
- Needs a decode step or a cache: `_seg.txt` (to map a name or point to reaches and read gradient, area and MAF).
  A chatbot backend should decode it once per build into a compact per-reach table keyed by (region, vi). It would
  be about 92 MB nationally per the spec's estimate for packed reaches.
- Needs the full root: cross-sections, reach type/style, step positions, long profiles, spread drops, OOF CV
  scores, candidates.csv, and the ~1.24 M reaches below 2 km².
- Freshness classes:
  - hourly: the rain branch;
  - per national build: the site data (last 2026-11-30/12-01) and rain-inputs;
  - per label edit: labels/*.toml|json;
  - per upstream release: Overture (2026-10-21.0), GNS 2023, H&C 2018, REC2 2019, LiDAR surveys to 2026,
    aerial (new surveys every 1-2 months).

### Gaps
- No API or server. Everything is static files, so a chatbot needs its own index (name → reaches; point →
  nearest reach).
- The site has no text search over river names beyond `segInfo.rivers` per region. Unnamed reaches dominate.
- GoatCounter counts page views only. There are no logs of user questions to mine for a QA set.

## 6. Licences and attribution constraints relevant to a chatbot and a labelled dataset

### Takeaway
Several inputs are non-commercial (NIWA REC2 and flood statistics, EOX imagery), so the site and its derived data
are non-commercial only. Guide-derived content is CC BY-SA 3.0 NZ (share-alike). OSM data is ODbL. Some rain sources
have no stated licence (NIWA CliFlo stations, WCRC/TDC gauges). A chatbot answer must carry the matching credits.

### Cited Findings
- Licence table:
  - CC BY 4.0: LINZ LiDAR, 8 m DEM, Basemaps, LINZ names, GNS 2023, NIWA Large Catchments, Stats NZ councils,
    ECMWF and Open-Meteo, the Electricity Authority dataset;
  - CC BY-NC 4.0: NIWA REC2 and REC2 names, flood statistics, HIRDS;
  - CC BY-NC-SA 4.0: EOxCloudless;
  - ODbL 1.0: OSM via Overture;
  - CC BY-SA 3.0 NZ: NZ RiverGuide (credit WWNZ and Graham Charles);
  - owners' copyright: packraftingtrips.nz, FurtherFaster, Ruahine WWC and DOC ("summaries in our own words,
    linked only");
  - no licence stated: NIWA CliFlo stations.
  - "several are non-commercial, so the site and its derived data are for non-commercial use only" — [docs/data-sources.md](/srv/dev/river-finder/docs/data-sources.md)
- Credits live in `src/river_finder/web/core/credits.js` (Info page, map attribution, ML page) — [docs/data-sources.md](/srv/dev/river-finder/docs/data-sources.md)
- Rain attribution string: "Rain: ECMWF IFS open data, © ECMWF, CC BY 4.0; modified: regridded and summed over the
  river catchments; hourly fields via Open-Meteo (CC BY 4.0)" — [git-show:origin/rain:index.json](git-show:origin/rain:index.json)
- Gauges: WCRC licence not stated (data is raw, unverified); TDC not stated; ECan CC BY 4.0 with terms (name ECan,
  no logos, no advertising without permission). Scaled rain stays unpublished (`[scaling] publish = false`) until
  rf-t26.14 is resolved — [docs/rain-gauges.md](/srv/dev/river-finder/docs/rain-gauges.md)
- LINZ Basemaps key: public by design, but must be read from the deployed page and never committed. LINZ terms
  forbid bulk caching of tiles (beads memory `basemaps-key`) — [/srv/dev/river-finder/.beads/memories.jsonl](/srv/dev/river-finder/.beads/memories.jsonl)

### Inferences
- A labelled QA dataset built from `guide_research.json` riverguide records must itself be CC BY-SA 3.0 NZ (or
  compatible) with WWNZ/Graham Charles credit. Answers quoting packraftingtrips text should stay summaries plus
  links.
- A chatbot that serves answers built from REC2/MAF/REC2 names inherits the non-commercial restriction.

### Gaps
- The CliFlo licence (rf-325) and the WCRC/TDC terms (rf-t26.14) are open questions, so gauge readings cannot yet
  be quoted publicly.

## 7. Explicit gaps for a paddler-facing chatbot (summary across sections)

### Takeaway
The repository can answer "where", "what is it like in terrain and rock", "is it in a guide and at what grade",
"what hazards does the guide list", "how wet has it been or will it be over the catchment (model rain)", and "how
does the model rank it". It cannot answer "is it running right now and at what level", "is it legal or permitted
to get there", or "what does it look like on the ground", and its predictions are similarity-to-guides, not
runnability.

### Cited Findings
- Live flow: "none yet (placeholder)". The detail view's "Flow rate" and the gauge "Live readings" are To-do
  placeholders. The candidates (council Hilltop, ECan portal, NIWA Aquarius, LAWA) are not implemented — [docs/new-region/countries/new-zealand/04-flow-floods.md](/srv/dev/river-finder/docs/new-region/countries/new-zealand/04-flow-floods.md)
- No per-reach mean/low flow, flow duration or regulated-flow statistics; "No per-reach uncertainty (flat ±50 %)" — [docs/new-region/countries/new-zealand/04-flow-floods.md](/srv/dev/river-finder/docs/new-region/countries/new-zealand/04-flow-floods.md)
- Canopy, water width on small reaches, capture month per reach, point density, and bridges, pools and braids are
  not fields — [docs/lidar-extraction-spec.md](/srv/dev/river-finder/docs/lidar-extraction-spec.md)
- Access is OSM distance only, with no tenure or legal status. The disclaimer tells users to check permission — [docs/new-region/countries/new-zealand/08-access-law.md](/srv/dev/river-finder/docs/new-region/countries/new-zealand/08-access-law.md); [src/river_finder/web/core/credits.js](/srv/dev/river-finder/src/river_finder/web/core/credits.js)
- Not-runnable ground truth: 3 stretches, plus 15 unplaced guide-named spots — [docs/not-runnable-labels.md](/srv/dev/river-finder/docs/not-runnable-labels.md)
- Model labels are PU, "background still holds unknown runs" — [src/river_finder/ml.py](/srv/dev/river-finder/src/river_finder/ml.py)
- The project's open bead for this work: rf-4ht "Investigate a chatbot reasoning system (possibly built on
  something like Palimpzest), with learnings transferable to the Mosaic project …; requires a lot of human input"
  (status open) — [/srv/dev/river-finder/.beads/issues.jsonl](/srv/dev/river-finder/.beads/issues.jsonl)

### Inferences
Gap list for the chatbot design (my synthesis of the findings above):
1. **Flow now**: no live flow or level. Upstream model rain is the only "conditions" signal, and there is no
   rain-to-flow conversion, no antecedent history beyond 24 h, and no snowmelt.
2. **Flow ranges**: guide gauges and flow notes are free text on ≤ 127 and 69 of 339 sections. There is no
   min/optimal/max table and no mapping to the 634 NIWA gauge sites.
3. **Hazards**: keyword tags and short descriptions; no current conditions (wood, slips), no rapid-level beta
   beyond 15 marker sets, and waterfalls only from OSM and 1 m step detection (`f1m`, `falls3`, which are model
   candidates).
4. **Grades**: known only for guide sections. No predicted grade. Packraft and hardshell grades are mixed.
5. **Access and legality**: crow-fly distances to OSM roads; no tenure, permits, closures or shuttle info, except
   free text in 26 records.
6. **Photos**: no ground photos or video. Aerial survey metadata only, and the tiles need a Basemaps key.
7. **Names**: many reaches are unnamed or carry REC2/LINZ spellings that differ from local names (Tuakopai vs
   Tuakopae). The chatbot needs alias handling (`names.norm_river` is a start).
8. **Dam releases**: hydro classes exist, but release calendars do not.
9. **Weather beyond rain**: none.
10. **Labelled QA data**: none exists. The seeds are guide_research (339 records), known_runs (8), not_runnable
    (3), proposed labels (4 + 4), the audits (leads check: 22 leads with verdicts), and the model top-run CSVs
    (leads with metrics).
11. **Infrastructure**: static files only, and the full national root is being rebuilt on this box (≈67/378
    tiles). Development against the richer tables must wait for the rebuild, or use the published site and rain
    files.

### Gaps
- I did not open `ml.html`, `models/cv-1m/explore.json` or `models/cv-1m/steprule.json` in detail. They hold
  feature-separation and step-rule statistics that might support "why" answers.
- I did not verify the live rain job's current status (no fetch).
- The proposed audit labels (`docs/audits/proposed/*.toml`) and `sections-bl3-2026-11.md` were only listed, not
  read in full.
