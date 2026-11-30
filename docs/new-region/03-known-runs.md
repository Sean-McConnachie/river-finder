# 03 Known runs, guidebooks and sources of new rivers

Axis 03 of the new-country playbook. It covers the rivers people already paddle (the training and test labels, the
"Known rivers" map layer, and the "not in the guides" filter on Top rivers) and the data sets that can point to rivers
nobody has written up yet. Research date: 2026-11-29. The country files hold the details per pilot:

- [New Zealand (the reference)](countries/new-zealand/03-known-runs.md)
- [Australia](countries/australia/03-known-runs.md)
- [Germany](countries/germany/03-known-runs.md)
- [Czechia](countries/czechia/03-known-runs.md)

**How the facts were checked.** This session could not open most web pages: the network allowlist blocked direct
fetches of americanwhitewater.org, rivermap.org, wiki.openstreetmap.org and others. The evidence labels are:

| Label | Meaning |
|---|---|
| **V-s** | Seen in a web-search result for that page on 2026-11-29 (the search tool's summary of the page). The page itself was not opened, so wording can be paraphrased. |
| **V-q** | Checked by a direct query on 2026-11-29 (Overpass API counts, the repository's own files). |
| **V-r** | Read in this repository (file and line given). |
| **UNVERIFIED** | Background knowledge, not checked in this session. Treat it as a lead. |

The web-search budget for this session (shared by all the agents running at the same time) ran out before the Czech
sources were searched. Most of the Czech facts are therefore UNVERIFIED, and they are the first follow-up
(open question Q1).

---

## 1. What river-finder needs from this axis

One known section becomes a set of labelled reaches. `labels.Section` (`src/river_finder/labels.py:22-36`) holds
it, `research.load_research` (`src/river_finder/research.py:241-255`) imports a guide dump into it, and
`models.map_section` (`src/river_finder/models.py:355-430`) places it on the reach network. The table lists the
fields per run, in the order the pipeline uses them.

| Field | Type | Unit / format | Why river-finder needs it | NZ code |
|---|---|---|---|---|
| `river` | text | name as on the national river-name table | The name rule and point snapping both match on the normalised name. A point snaps to the nearest reach *with that name* within 3 km, otherwise to any reach within 700 m. | `models.norm_river` (`models.py:90-101`), `_Index.nearest` (`models.py:259-269`), `RIVER_ALIASES` (`models.py:73-81`) |
| `section` | text | guide's section title | Shown on the map. A fork named in the title ("West Branch ...") limits matching to that fork. | `models.section_side` (`models.py:319-329`) |
| `region` | enum | guide or admin region | Stratifies the train/test split. Region filters in the web app. | `research.guide_region` (`research.py:72-82`), `national.FILTER_ORDER` (`national.py:303`) |
| `put_in` | point | WGS84 lon, lat, decimal degrees | Start of the extent. | `research.parse_point` (`research.py:116-137`) |
| `take_out` | point | WGS84 lon, lat | End of the extent. The pipeline walks the flow path from put-in to take-out. | `models.map_section` (`models.py:366-382`) |
| point provenance | enum | `sourced` / `inferred` / `unstated`, plus an accuracy class (as published, high < 0.5 km, medium 1-2 km, low >= 5 km) | Train on all points, test on published points only. Inferred points are the main source of misplaced labels. | `Section.coords`, `research._provenance` (`research.py:154-168`), `research.sourced_only` (`research.py:276-293`) |
| `length_km` | number | km (stated by the guide) | Fallback extent "put-in + length" when the take-out is missing or inferred. Used to check the placed length (flag when off by more than 50 %). | `models.map_section` (`models.py:385-405`) |
| `outlet` + `upstream_km` | point + number | lon, lat; km | Extent for local-knowledge runs with no put-in or take-out. | `labels.section_placement` (`labels.py:245-253`) |
| `put_in_river` / `take_out_river` | text | name, or `""` for any reach | Override for a point that sits on another river, such as a take-out on the main river below a confluence. | `models.snap_river` (`models.py:308-313`) |
| `grade` | text | as written ("3", "4-4+", "III+") | Parsed to 1-6 for grade bands (split strata), map colours and grade filters. | `labels.parse_grade` (`labels.py:39-50`), `models.grade_band` (`models.py:556-559`) |
| `grade_min` / `grade_max` / `grade_hardest` | number | 1-6 | Used for filtering. The split's grade band reads `grade_max` first. | `models.grade_band` |
| `status` | enum | `runnable` / `not_runnable` | Positive label. `not_runnable` exists in the schema, but no NZ section uses it. | `labels.segment_labels` (`labels.py:279-297`), `models.section_labels` (`models.py:1006-1028`) |
| `held_out` | bool | | Keeps a local-knowledge run (not in any guide) out of training as the discovery test (the Mangakarengorengo). | `labels/known_runs.toml:6`, `models.make_split` (`models.py:562-588`) |
| `gauge`, `flow_notes` | text | gauge name; m³/s or level range | Shown on the river card. Not a model feature (PLAN.md decision). Needed later for flow windows. | `webdata.write_sections` (`webdata.py:142`) |
| `gradient_m_per_km` | number | m/km (stated) | Quality check only. Never a feature. | `research._GRADIENT` (`research.py:41`) |
| hazards, portages, deaths, tags (`dam_release`, `flood_run`, `steep_creek`, `walk_in`, ...), `access_type`, `popularity`, `commercially_rafted` | lists / enums | | Shown on the map. Popularity and access are kept for bias checks. All are **excluded from features**, so the model does not learn where guide authors go. | PLAN.md "ML evaluation" decisions; `labels/guide_research.json` field notes |
| `sources` (URL list), `primary_source`, `licence`, `attribution` | text | | The credit line (`web/core/credits.js:67-73`) and the ShareAlike duty on the published label file. Links back to the guide. | `labels/guide_research.json` `metadata.licence` |
| `id` | text | stable, e.g. `riverguide:<api id>` | Deduplication, audits and re-placement notes (`data_notes` "rf-bl3"). | `models._same` (`models.py:481-482`) |

What the pipeline derives from the labels:

- **Grouping by river.** Sections with the same normalised name in the same region, or sharing any reach, form one river key. A river is either all train or all test (`models.map_sections`, `models.py:433-478`).
- **A frozen split.** `models/splits/guides-v1.json` holds 144 train and 49 test rivers, stratified by region x grade band, seed 20261113 (V-q). Splits are never overwritten (`models.save_split`, `models.py:591-600`).
- **Positive-unlabelled training.** Every unlabelled reach is background, so every metric is a lower bound (PLAN.md "Results on the 49 held-out guide rivers").
- **The "In guides" mask.** `models.guide_mask` (`models.py:997-1003`) excludes held-out runs, so a local-knowledge run still shows as a lead.

---

## 2. NZ baseline and lessons

Full detail: [countries/new-zealand/03-known-runs.md](countries/new-zealand/03-known-runs.md).

**What NZ has (V-q, `labels/guide_research.json` and `labels/known_runs.toml`):**

| Item | Value |
|---|---|
| Sections | 339 research + 7 local = 346 (195 rivers at 8 m) |
| Primary sources | NZ RiverGuide API 269, packraftingtrips.nz 62, FurtherFaster 5, 3 others |
| Licence | CC BY-SA 3.0 NZ for the RiverGuide-derived records (269). The other 70 are summaries in our own words, linked only. |
| Put-ins published / inferred | 274 / 65 |
| Take-outs published / inferred | 37 / 302 |
| Grade coverage | 339/339 graded, grade 2 and up only (grade 1 dropped). 66 are "2", 67 are "4". |
| Stated length / gradient | 210 / 149 |
| Gauge named / flow notes | 127 / 69 |
| Status `not_runnable` | 0 (positive-unlabelled) |
| Model v5 (live) | 250 train sections on 141 rivers, 85 test sections on 49 rivers, 9,882 positive reaches (`models/v5.json` `labels`) |
| v5 on the held-out guide rivers | AUC 0.971, style x size 0.880, recall in the top 10 % 0.917. Published-coordinate test sections: 0.979 / 0.909 / 0.945 (`models/evaluations-1m.json`) |

**How the labels were obtained.** Scripted access to the riverguide.co.nz GraphQL API was refused by the session's
safety classifier in November 2026 ("website access circumvention", beads rf-70u.3, memory `phase9-findings`). A
separate research agent compiled the JSON from the public API records (`api.riverguide.co.nz/guides`) and saved it
as an artifact. It was then copied into `labels/` (rf-zmy.7). The licence was read from each API record's
`attribution` field (`docs/data-sources.md` "Licences").

**Lessons (each is a requirement for a new country):**

| # | Lesson | Evidence | What a new country needs |
|---|---|---|---|
| L1 | Points rounded to 0.1° (packraftingtrips.nz) were 10-30 km off, on another river or on no river at all. | `docs/audits/sections-bl3-2026-11.md` §"What was wrong" 1 | An accuracy class per point. Rounded points go to training only, never to test. |
| L2 | Most take-outs were guessed. Guessed take-outs on side creeks break the put-in-to-take-out walk. | same, item 2; 302 of 339 take-outs inferred | Prefer sources with published take-outs. Keep the "put-in towards take-out" and "put-in + length" fallbacks. |
| L3 | A take-out on the main river below a confluence snapped back up the section's own river (Whakapapa: 2.6 km placed instead of 6 km). | same, item 3 | The `put_in_river` / `take_out_river` overrides. |
| L4 | The national name table leaves reaches unnamed or spells them differently (Tuakopae/Tuakopai, Windon Burn, Manganui-o-te-ao, Route Burn, Stony/Hangatuha). | `models.RIVER_ALIASES` (`models.py:73-81`), memory `rec2-verified` | An alias table per country, plus diacritics handling (see §6). |
| L5 | The name rule took same-name streams in other valleys (the Wairoa was drawn as 3+ pieces in different valleys). | beads rf-aq6.27 | `labels.one_path` keeps one downstream path (`labels.py:113-184`). Avoid name-only labels. |
| L6 | Fork words ("East Branch") were stripped, so forks matched each other. | beads rf-r4a | Fork-word lists per language. German and Czech use colour or adjective forks (Weiße/Rote, Divoká/Tichá): §6. |
| L7 | Many RiverGuide sections store one point (usually the put-in, sometimes the car park). | guide_research `field_notes` "riverguide put-in" | Flag one-point sections. Place them by put-in + length. |
| L8 | Placed lengths far from the stated length (Grey 4.9 vs 50 km, Acheron 30 vs 10 km). After the fixes, 34 of 346 sections are still off by more than 50 %. | rf-bl3 notes | An automatic length check and an audit table per country. |
| L9 | Hydro-diverted reaches ranked as top leads (Waikaremoana outlet, Waipori, lower Wairoa). A dam-release run (Kaimai Wairoa) is a training label. | beads rf-8x2, `labels/known_runs.toml:17-24` | A `dam_release` tag and a policy on release-only runs. Cross-axis: dams/hydro. |
| L10 | The national top 1 % is 97 % guide reaches. 43 of the top 60 unlisted leads are other stretches of guide rivers. Coordinates as features learn "where guide authors paddled" (LORO falls). | PLAN.md "v3 ... audit", "ML evaluation" | Never use x/y or guide attributes as features. Report leads by river, not by reach. |
| L11 | Flood size alone gets AUC 0.92 against all reaches of 2 km² or more, because guides favour big rivers. | PLAN.md "Results on the 49 held-out guide rivers" | Size-matched and style x size metrics (needs MAF: cross-axis flow/floods). |
| L12 | No reliable negatives exist, so precision cannot be measured. | PLAN.md, beads rf-zmy.6 (open) | Collect explicit not-runnable reaches (§3.5). |
| L13 | More, noisier labels beat fewer, cleaner ones for training (v2 > v2-published). Published-only test sections give the cleaner test (v5: 0.979 vs 0.971 AUC). | PLAN.md, `models/evaluations-1m.json` | Train on everything and test on published points. Report both. |
| L14 | A local-knowledge run that no guide lists (the Mangakarengorengo) is the only direct test of discovery. v5 puts it at the 99.7th percentile. | `models/evaluations-1m.json` split "reference" | At least one held-out unlisted run per country, from a local paddler. |
| L15 | Grade text such as "3 (4 in high water)" parses to NaN (3 NZ records). | §6 test of `labels.parse_grade` | A grade parser per scale (§3.4). |
| L16 | Licence first: CC BY-SA content means the published label file must be CC BY-SA too. NC data elsewhere in the site keeps the whole site non-commercial. | `web/core/credits.js:112-115` | Licence checklist before any import (§3.6). |

---

## 3. Evaluation criteria for a new region

### 3.1 Checklist

**Must-have** (without these, do not train a country model; at most transfer the NZ model and show leads)

- [ ] A **primary label source** whose licence or written permission covers all three uses: (a) training labels,
      (b) drawing the sections on a public map with a link back, (c) publishing the derived label file.
- [ ] **Enough distinct rivers** (whole rivers, not sections). Proposed thresholds, scaled from NZ:
      - country-trained model: at least 100 rivers (NZ: 195 rivers, 141 in training), across at least 4 regions;
      - test-only (scoring the transferred NZ model): at least 40 rivers (NZ tests on 49 rivers / 4,373 reaches) and
        at least 25 with published put-in and take-out (NZ: 35 published-coordinate test rivers);
      - per paddling style (Montgomery & Buffington type) for style-matched metrics: at least 10 rivers. NZ's
        steep styles had only 69 and 33 known-run reaches, and their AUC (0.73-0.76) was the least stable;
      - per region for leave-one-region-out (LORO): at least 5 rivers. NZ's Gisborne region has 1 guide section,
        and its per-region CV was the least stable (0.70 for `gbm_xy`, PLAN.md "ML evaluation").
- [ ] **Coordinates**: a published put-in for at least 70 % of sections (NZ 81 %) and a take-out *or* a stated length
      for at least 60 %. Each point must be stored with its provenance.
- [ ] A **grade per section** on a stated scale that converts to 1-6 (§3.4).
- [ ] **River names that match** the country's national river-name layer (cross-axis: hydrography), or a stable
      external id (Wikidata QID, national water-body code) per river.
- [ ] **At least one unlisted local-knowledge run** held out as the discovery test (L14).
- [ ] **A legal-status flag** (closed, seasonal or permit) per section wherever the country restricts paddling
      (Germany, Czech national parks). Cross-axis: access/law.

**Nice-to-have**

- [ ] Gauge id plus min/optimum/max level or flow, with its unit (cm or m³/s). Gives flow windows later and checks MAF.
- [ ] Stated length and gradient, used for quality checks.
- [ ] Portages, unrunnable drops, weirs, sieves, explicit "not runnable" stretches: the negative labels (§3.5).
- [ ] Tags for dam release, flood run, steep creek, multi-day, heli or walk-in access.
- [ ] Popularity (classic / standard / niche), last-update date and an author per section: for bias checks.
- [ ] Machine-readable access (API, GeoJSON/GPX/KML export or a dump) under an open licence.
- [ ] Historical guides (old editions and surveys) listing runs that newer guides dropped. These are leads, and
      sometimes rivers closed or dammed since.

**Red flags** (stop and ask the owner)

- ToS that forbid automated retrieval or "data harvesting" (American Whitewater) or that reserve all rights with no
  contact for permission.
- A licence chain that cannot be followed: an aggregator republishing another guide (RiverApp imports Rivermap; some
  club sites copy DKV guides). Use the original source.
- Non-commercial *and* ShareAlike licences on different inputs that must be combined in one published file.
- Coordinates rounded (0.1°), geocoded from place names, or one point per section.
- Grades for a different craft (packraft, open canoe, raft) with no hardshell grade.
- Closed rivers or dam-release-only rivers mixed in with no flag.
- A single author for most sections (one person's style dominates the labels).
- Sections that describe the river by name only ("the Murg") with no extent.

### 3.2 How to score a source (fill one row per source in the country file)

| Criterion | Weight | Scoring |
|---|---|---|
| Licence fit (training + display + publish) | gate | open licence or written permission = pass; unclear = ask; forbids = fail |
| Distinct rivers in the country | high | count; less than 40 is too few to test |
| Coordinates: share of published put-in and take-out | high | share; accuracy class |
| Grade on a convertible scale | high | yes / partly / no |
| Section extent explicit (put-in and take-out or km markers) | high | yes / partly / no |
| Machine access | medium | API / export / HTML only / print only |
| Update activity | medium | last edit year; active editors |
| Flow / gauge fields | medium | yes / partly / no |
| Negative records (portages, unrunnable) | medium | yes / partly / no |
| Overlap with other sources | low | share of rivers also in the primary source (for dedup and cross-checks) |

### 3.3 From a guide entry to a reach label (recipe)

1. **Keep the raw record** with a stable id, the source URL, the licence and the retrieval date. Store each point's
   provenance and accuracy (`research.py` accepts `inferred_put_in_coords`, `*_coord_accuracy`).
2. **Normalise the name** (Unicode NFKD, strip diacritics, ß -> ss, lowercase). Strip the kind words for that
   language (river/stream/creek; Fluss/Bach/Ache; řeka/potok). Keep the fork words (north/south; Weiße/Schwarze,
   Große/Kleine; Divoká/Tichá, Teplá/Studená, Bílá/Černá). Map known spellings through an alias table.
3. **Snap the points** to the reach network: the nearest reach with the same name within 3 km, else any reach of at
   least 1 km² within 700 m (`models.py:259-269`). In Europe, first remove mill races, canals and diversion channels
   from the candidate reaches (a put-in next to a weir often lies nearer the mill race than the river).
4. **Walk downstream** from put-in to take-out. If the walk misses, walk towards the take-out within
   max(1.5 km, 0.35 x the straight-line distance), then fall back to put-in + stated length, then to the river's steep
   reaches near the points (`models.py:366-430`).
5. **Check** the placed length against the stated length (flag when off by more than 50 %), the number of name
   pieces dropped, and a side-stream start (`info["side_km"]`). Log each flag in an audit table per country
   (as `docs/audits/sections-bl3-2026-11.md` does).
6. **Group into rivers** and split by river, stratified by region x grade band, with a fixed seed. Freeze the split.
7. **Do not copy descriptions.** Store short summaries in our own words with a link, unless the licence allows reuse
   (NZ did this for the non-RiverGuide records).

Flow and season fields: keep the gauge and the min/max with their unit and the gauge datum. Kilometre-log guides
(German DKV, Czech "kilometráž") give river kilometres instead of coordinates. Convert them with the national
river-km stationing where one exists (cross-axis: hydrography). Otherwise digitise the named bridges and weirs.

### 3.4 Grade scales and conversion

| Scale | Used by | Values | Map to river-finder 1-6 | Notes |
|---|---|---|---|---|
| International (NZ, AU) | NZ RiverGuide; PaddleNSW Waterways Guide ("Grade 1 to Grade 6", V-s) | 1-6 with +/- | as is | NZ guides add "(4 in high water)". WikiRiver writes "5 (p)" (portage) (V-s). |
| AW Class | American Whitewater | I-VI with +/- | Roman -> 1-6 | Same definitions (the "International Scale of River Difficulty", V-s). |
| European WW | DKV guides, Rivermap, Czech guides | WW I-VI with +/-, ranges "WW III-IV (V)" | strip "WW", parse the range, keep the hardest in parentheses as `grade_hardest` | **The current parser fails**: "WW III" -> NaN and "WW III-IV" -> 4.0 (the "WW III" half is dropped). See §6. |
| Zahmwasser (flatwater) | German and Czech guides | ZW, or ZWA / ZWB / ZWC | below WW I: ZWA ~0.3, ZWB ~0.6, ZWC ~0.9, or drop | Usually out of scope (NZ dropped grade 1). Needs an owner decision (Q7). |
| Packraft grade | packraftingtrips.nz | 1-6 | as is, with `grading_note` | Can differ from the hardshell grade (62 NZ records). |
| Rafting class | operators | I-V | as is, low confidence | Commercial grades describe raftable flows and can be inflated. |
| "X", "U", "unfahrbar", "nesjízdné", "portage" | many | | `status = not_runnable` for that stretch | A separate negative record, not a grade (§3.5). |

Grades depend on flow: PaddleNSW says "the grade of a river may change with the level of flow" (V-s), and WikiRiver
gives grades at medium water (V-s). Store the grade with its flow condition where the guide states one.

### 3.5 Negative labels

NZ had none (L12); since 2026-11-30 it has 3 stretches (4 reaches) for measuring only, from the guide markers and text ([../not-runnable-labels.md](../not-runnable-labels.md); OSM portages were not reachable). Candidate negatives, from most to least reliable:

| Kind | Example sources | Use |
|---|---|---|
| Guide stretches marked unrunnable or always portaged | hazards "portages" (66 NZ records), WikiRiver "(p)", Czech kilometráž "nesjízdný" (UNVERIFIED) | `not_runnable` on the stretch only; the reaches upstream and downstream stay positive |
| OSM portage ways (`whitewater=portage_way`, `canoe=portage`, `portage=*`) | OSM (V-s) | Short negative stretches; check them by eye |
| Waterfalls too high to run (OSM `waterway=waterfall` with height) | OSM via Overture (NZ already reads 2,095 falls) | Treat as a hazard, not a reach label: one fall does not make the reach unrunnable for its whole length |
| Canyoning-only gorges (abseils, siphons) | canyoning databases | Weak negative: unrunnable *for kayaks* at canyoning flows |
| **Not negatives:** legal closures (German Befahrungsverbote, national-park bans) | DKV Befahrungsregelungen (V-s), Saxony's year-round closure of the Rote Weißeritz (V-s) | A separate `access` flag. A closed river can be perfect whitewater. |
| **Not negatives:** weirs | DKV, Czech kilometráž | Man-made, not terrain. Mask or flag them. |

Use negatives only to measure precision, and to down-weight reaches in training. Do not add them as hard negatives
until they cover more than a handful of rivers.

### 3.6 Getting permission (data-sharing agreement)

| Step | Content |
|---|---|
| 1. Identify the rights holder | The association (Whitewater NZ, PaddleNSW, DKV), the editor collective (Rivermap's RCSD) or the author (books). |
| 2. Ask for exactly what is needed | Fields: river, section name, put-in/take-out points, grade, length, gauge and range, portages. No descriptions or photos. |
| 3. State the uses | (a) training and test labels for a non-commercial model; (b) section lines and pins on a public map, with credit and a link to each original page; (c) whether the derived label file may be published, and under which licence. |
| 4. Offer something back | The placement audit (misplaced points found), candidate leads for their editors, a credit line in the agreed wording, and no reproduction of descriptions. |
| 5. Record it | Store the written answer (email) in the repository's docs (not the address), with the date, scope and credit wording, and add a row to `credits.js`. |
| 6. Agree a take-down path | How to remove a section on request, and how often to refresh. |

The owner (Sean) must be the one who asks: agents must not contact anyone (session rule).

---

## 4. Global and multi-country sources

### 4.1 Label sources

| Source | URL | Coverage | Fields | Format / access | Terms (labels / map) | Activity | Evidence |
|---|---|---|---|---|---|---|---|
| American Whitewater National Whitewater Inventory | americanwhitewater.org/content/River/view/river-index | About 5,500-6,000 runs, "the United States and beyond"; a few international pages (e.g. Dominican Republic). No AU/DE/CZ coverage found. | Class I-VI, put-in/take-out, gauges with ranges, gradient, length, rapids | HTML only. "American Whitewater does not provide an API for access to our river data. We don't intend to add an API." | ToS: content is for "personal, non-commercial reference use only"; prohibits "mass reproduction, data harvesting, crawling, indexing, use of automated retrieval systems"; "harvesting any information or data ... is strictly prohibited, regardless of its intended use". **No labels without written permission.** | Active | V-s (ToS page dated March 2019 in the result) |
| AW International Scale of River Difficulty | americanwhitewater.org/?p=593 | Global definitions | Class definitions | Text | Cite it; definitions only | Revised 2024 PDF exists | V-s |
| AW accident database | americanwhitewater.org | Global incidents | Date, river, cause | HTML | Reading for safety notes is fine; no bulk copying | Active | V-r (NZ used it, guide_research `sources_used`) |
| **Rivermap Collaborative Section Database (RCSD)** (rivermap.org / rivermap.ch; merged with Riverzone) | rivermap.org/rcd.php, /reuse.php, api.rivermap.org | Europe, Alps-centred. Region index (date unknown, about 2 years old): DE Allgäu 25, Bayerischer Wald 17, Erzgebirge 12, Nordbayern 7, Schwarzwald 55, Karwendel 1; CZ 58 + Beskiden 4, Böhmerwald 2, Waldviertel 2; AT 286 in 11 regions. About 1,800 sections in the merged database (it4paddlers, undated). | Section start and end coordinates, river name, section name, grade (+ `spotGrades`), reference gauge id and calibration, POIs (`putIn` types), `riverOrdinal` (upper to lower) | **CC BY-SA 4.0 extract** (includes Riverzone and Jonathan Riddell data) and an **ODbL extract** via the reuse page; API v2 with a key on request ("please contact us for an API key") | Open licence for the extracts. CC BY-SA 4.0 / ODbL means the derived label file must be share-alike. Contributor notes and visual station readings are CC BY 4.0. Rivermap "reserves the right to modify the licenses ... without notice". Disclaimer: grades "merely non-binding guidance". | Active (notes, station readings) | V-s |
| rivermap.online | rivermap.online | "Interactive river map of the world" (a different, private site in Elbe-Parey, DE) | Descriptions, maps | HTML | AGB: all texts, photos and maps are copyrighted; reuse needs the source stated and a link back; private and non-commercial. **Do not confuse with rivermap.org.** | Unknown | V-s |
| whitewater.guide | whitewater.guide | Many regions; some "complete", some "medium quality"; premium regions copyrighted (Norway, Scotland, Georgia, Kyrgyzstan, Uganda per it4paddlers). AU/DE/CZ coverage UNVERIFIED. | Sections, grades, gauges | App; no public API found; its gauge harvester "gorge" is MIT-licensed | "User content is covered by an open Creative Commons license ... some is copyrighted." The licence is stated per region description. | Active | V-s |
| RiverApp | riverapp.net | About 40,000 gauge stations; "4,000+ whitewater sections" worldwide, community-added; AU 1,371 and DE 1,341 water bodies | Grade, length, gradient, put-in/take-out, dams, impassable rapids, parking | App + web; premium tier | Imports Rivermap data under CC BY-SA 4.0 and says the data is "automatically imported and the validity and quality are not checked". Own terms at riverapp.net/terms_and_conditions (not read). Secondary source: use Rivermap directly. | Active | V-s |
| PeakFlows | peakflows.app | 430+ curated rivers in 34 countries, incl. AU | Grade, live level, go/no-go | App (Peak Media Limited) | ToS not found | New (2025-2026) | V-s |
| rivers.run | rivers.run | 10,000+ rivers, US, Canada, UK and Ireland | Grade, gauges | App | Not a pilot country | Active | V-s |
| Rainchasers | developer.rainchasers.com | UK | Section, km, grade (text, float, max) | Developer API | UK only | Unknown | V-s |
| OpenStreetMap whitewater tags | wiki.openstreetmap.org/wiki/Whitewater_sports | Global, sparse. About 100 uses each of `whitewater:section_grade` and `whitewater:rapid_grade` in 2020. Czechia on 2026-11-29: 64 ways with `whitewater:section_grade`, 87 nodes with `whitewater=*`. WikiProject progress mostly UK, Germany, Slovenia, Switzerland. | `whitewater=put_in` / `egress` / `put_in;egress` / `rapid` / `portage_way`; `whitewater:section_grade`, `whitewater:rapid_grade`, `whitewater:section_name`; newer `rapids=*` proposed as the replacement | Overpass, planet extracts, Overture (NZ path) | ODbL: a label table built from OSM is a derivative database (ODbL if published); maps and scores need the attribution. The wiki warns sections "may be graded inaccurately/incorrectly". | Low | V-s, V-q |
| OSM canoe tags (`canoe=*`, `route=canoe`, `portage=*`) | wiki.openstreetmap.org/wiki/DE:WikiProject_Canoe_Maps | Germany strongest (DE WikiProject Canoe Maps) | Navigability, portages, put-ins | as above | ODbL | Medium | V-s (page exists); counts not measured (Overpass reset) |
| Wikipedia "List of whitewater rivers" | en.wikipedia.org/wiki/List_of_whitewater_rivers | River level, many countries | River, class, place | Wiki text | CC BY-SA 4.0 (Wikipedia text licence, UNVERIFIED this session); river names only, no extents | Low | V-s (page exists) |
| Wikidata | wikidata.org | All rivers have QIDs | No whitewater grade property found | SPARQL | CC0 | n/a | UNVERIFIED |
| Guidebook publishers | DKV-Verlag (kanu-verlag.de), Pollner (older Nordalpen), La Ola, Greco (Greece/Turkey), Rivers Publishing UK (UNVERIFIED) | Regional | Full sections, grades, km logs, gauges | Print / e-book | All rights reserved. Facts may be used under permission only; EU database right in DE/CZ (§6). | Active (DKV: Flusswanderbuch 28th ed. 2022) | V-s |
| Rafting operator lists | rafting.com, tourism boards (e.g. Visit Gippsland) | Commercial runs | Section, class, put-in/take-out (sometimes) | HTML | Facts only; low-confidence grades | Active | V-s |
| Canoe slalom / wildwater race venues | ICF and national calendars | Natural race venues = runnable at race flows | Venue, river, km | HTML | Facts | Active | UNVERIFIED |
| it4paddlers.org | it4paddlers.org | A directory of paddling IT projects (RiverZone, whitewater.guide, ...) | Project descriptions | HTML | n/a | Unknown | V-s |
| Academic data sets | | No open data set of whitewater section geometries was found. HydroRIVERS is a river network, not runs. | | | | | UNVERIFIED (search budget ran out) |

### 4.2 Lead sources for new rivers

These sources do not give labels. They point a person at rivers to check. No lead source may feed training without
the same licence check as a label source.

| Source | What it reveals | How to use it | Legal constraint | Signal quality | Evidence |
|---|---|---|---|---|---|
| OSM `waterway=rapids`, `whitewater=*`, `waterway=waterfall` not on a guide river | Mapped rapids and falls | Overlay on leads (NZ: `external fetch` via Overture) | ODbL attribution | Low coverage (NZ: OSM falls/rapids add 0 to the model) | V-r (PLAN.md "Waterfalls and access") |
| Rivermap contributor notes | Recent trip notes per section | Watch for notes on sections not in other guides | CC BY 4.0 | Medium | V-s |
| YouTube / Vimeo | Videos titled with river names ("<river> kayak", "creeking", "Erstbefahrung", "prvosjezd") | Manual search of the top leads; keep the URL as evidence of a descent | Viewing and linking are fine; downloading or scraping breaks the platform terms (UNVERIFIED wording); the YouTube Data API has its own developer policies | High when found (proof of a descent) | UNVERIFIED |
| Wikiloc, GPS-tour.info, komoot (kayak / canoe / rafting / packraft activities) | GPS tracks on rivers | Manual look-ups per lead; no bulk download | Platform terms usually forbid scraping (UNVERIFIED); tracks are users' personal data | Medium (tracks may be hikes along the river) | gps-tour.info and komoot "Wildwater Canoe Course" (Zschopau) pages exist: V-s |
| Strava Global Heatmap (water sports), Garmin Connect heatmaps | Where people paddle | Look by eye only | Login needed for detail; the Strava API agreement forbids AI/ML training on its data (UNVERIFIED this session; reported change of late 2024) | Medium-high on popular runs, near zero on remote creeks | UNVERIFIED |
| Facebook groups, forums (bushwalk.com, seabreeze.com.au, paddling.com, kanu forums) | Trip reports, "has anyone run X?" | Ask the owner to search manually; never scrape | Meta terms forbid automated collection (UNVERIFIED wording); posts are personal data | High but sparse | V-s (forums exist) |
| Club newsletters and trip lists | Club trips (e.g. MUMC "Friends of the Mitta", UQ Canoe Club PDFs) | Read per lead | Copyright of the club | High for local runs | V-s |
| Packrafting sites | Remote multi-day runs (NZ: packraftingtrips.nz gave 62 sections) | Second label source (summaries + links) | Owner's copyright | High | V-r; AU: packraftaustralia.com.au (V-s) |
| Canyoning databases (canyoning.org.au for AU; European canyon databases UNVERIFIED) | Steep gorges with water, access and abseils | Mark gorges as "canyon, probably unrunnable" or as a lead for low-flow creeking | Owner's copyright | Medium (canyoning flows are low) | V-s (AU forum exists) |
| Dam-release calendars (Hydro Tasmania, Czech river-basin companies, German dam operators) | Release-only runs | Label with `dam_release` | Facts | High | V-s (Hydro Tasmania) |
| Historical surveys and old guide editions (NZ: 1981 NZCA river survey) | Runs dropped from modern guides | Leads, and checks for rivers dammed since | Copyright of the publisher | Medium | V-r (`docs/data-sources.md` §5) |
| Government recreation and water-management plans | Rivers with recreational flow requirements (e.g. Hydro Tasmania's Mersey-Forth review lists canoeing releases) | Leads + `dam_release` tag | Usually open government licences | High | V-s |
| Accident and coroner reports | Rivers people run, incl. unlisted ones (NZ: 2 unattached incidents) | Safety notes; leads | Personal data: do not name people | Medium | V-r |
| Aerial and satellite imagery | Rapids, boulders, gorge walls | Human check of leads (NZ: LINZ aerial layer) | Imagery licence (cross-axis: imagery) | High for checking, not for finding | V-r |

---

## 5. Pilot countries (summary)

Full tables, notes and open questions are in the country files.

| | Australia | Germany | Czechia |
|---|---|---|---|
| Country file | [australia/03-known-runs.md](countries/australia/03-known-runs.md) | [germany/03-known-runs.md](countries/germany/03-known-runs.md) | [czechia/03-known-runs.md](countries/czechia/03-known-runs.md) |
| Recommended primary source | **PaddleNSW Waterways Guide** (with permission), then **WikiRiver** (owner and licence unknown) | **Rivermap RCSD CC BY-SA 4.0 extract** + **DKV central water database** (needs permission) | **Rivermap RCSD extract** (CZ 58+ sections) + **raft.cz kilometráže** (needs permission; UNVERIFIED) |
| Licence position | Waterways Guide: "copyright © Paddle NSW Inc.", no copying without consent; user contributions CC (NC-SA or BY-SA, the pages disagree); commercial use needs permission; programmatic access "must be made through the ... API" (V-s) | Rivermap open (CC BY-SA 4.0 / ODbL); DKV guides all rights reserved; EU database right | Rivermap open; Czech sites UNVERIFIED; EU database right |
| Grade scale | Grade 1-6 (PaddleNSW, V-s); WikiRiver "5 (p)" | WW I-VI, ZW | WW I-VI, ZWA-ZWC (UNVERIFIED) |
| Size of the labelled set (estimate) | NSW + VIC + QLD sections on WikiRiver and the Waterways Guide: likely 100+ rivers (UNVERIFIED count) | Rivermap DE about 117 (index) + DKV thousands of waters (mostly flatwater); whitewater rivers likely 150-300 (UNVERIFIED) | Rivermap CZ about 66 (index); Czech guides cover most rivers but mostly ZW/WW I-II (UNVERIFIED) |
| Biggest trap | Release-only runs (Hydro Tasmania, Snowy, Mitta below Dartmouth); seasonal and ephemeral rivers; licence of the Waterways Guide | Legal closures (Befahrungsregeln) and weirs; ZW-dominated guides; compound names and umlauts | Weirs (jezy) on almost every river; dam-release events; national-park closures; diacritics |
| Lead sources | WikiRiver levels pages, bushwalk.com, canyoning.org.au, Packraft Australia, Hydro Tasmania releases, club trip lists | Rivermap notes, DE WikiProject Canoe Maps (OSM), kanu-info-isar.de, kajaktour.de, YouTube "Erstbefahrung" | raft.cz forum, YouTube "prvosjezd" / "sjezd", river-basin release calendars (UNVERIFIED) |

---

## 6. Gotchas and traps

### 6.1 Legal

| # | Trap | Detail | Mitigation |
|---|---|---|---|
| G1 | "Public" is not "licensed" | AW pages are public, but its ToS forbids harvesting "regardless of its intended use" (V-s). PaddleNSW content is "copyright © Paddle NSW Inc." (V-s). | Written permission, or an open licence (Rivermap extracts, RiverGuide CC BY-SA). |
| G2 | ShareAlike spreads | CC BY-SA 4.0 (Rivermap) and CC BY-SA 3.0 NZ (RiverGuide) require the adapted label file under the same licence. ODbL requires a derivative database to stay ODbL. Combining CC BY-SA and ODbL rows in one file is a licence conflict (UNVERIFIED legal reading: they are not compatible with each other). | One label file per source licence; publish each under its own licence. |
| G3 | NC + SA | The NZ site is non-commercial because of NIWA CC BY-NC data (`credits.js:114`). A share-alike label file cannot add the NC term. | Keep the labels in a separate file from NC-derived data (as NZ does with `guide_research.json`). |
| G4 | Are model scores an adaptation? | Unsettled law whether a model trained on CC BY-SA labels is "adapted material". Conservative reading: credit the sources on every score page and say which labels trained the model. | Ask rights holders explicitly (§3.6, use (a)). |
| G5 | EU database right (Germany, Czechia) | The sui generis right (Directive 96/9/EC) protects a substantial part of a database even when the single facts (a put-in point, a grade) are not copyrighted. Scraping most of a German or Czech guide database is risky. (UNVERIFIED legal detail; check with the access/law axis.) | Permission, or open extracts only. |
| G6 | EU text-and-data-mining exception | The DSM Directive (2019/790, Art. 4; German UrhG §44b) allows TDM of lawfully accessible works unless the rights holder opts out in machine-readable form. It covers analysis, not republishing on a map. (UNVERIFIED this session.) | Do not rely on it for display. Check robots.txt / opt-out notices first. |
| G7 | Australia: no fair use, no TDM exception | Australian copyright has fair dealing only (research or study, criticism, ...), no general TDM exception (UNVERIFIED). Facts alone are weakly protected (UNVERIFIED case-law reading). | Permission from PaddleNSW and others. |
| G8 | Session and agent rules | Scripted access to a guide API can be refused by the session's safety classifier (NZ, rf-70u.3). Agents must not log in or contact anyone. | Plan the acquisition with the owner: official export, API key, or a manual copy he makes. |
| G9 | Personal data | Trip reports, GPS tracks and accident reports name people. | Never store names; link only (NZ `deaths` field names nobody). |
| G10 | Closed rivers on a public map | Showing a legally closed river as a "lead" can encourage illegal paddling (German nature reserves, Czech national parks). | An `access` flag from the access/law axis; decide display policy (Q4). |

### 6.2 Label quality

| # | Trap | Detail | Mitigation |
|---|---|---|---|
| Q-a | The grade parser drops European grades | Tested on a copy of `labels.parse_grade`: "WW III" -> NaN, "WW II+" -> NaN, "WW III-IV" -> 4.0 (wrong: the "WW III" half is dropped), "III-IV (V)" -> 3.0, "5 (p)" -> NaN, "Class IV" -> NaN, "ZWC" -> NaN. NZ's "3 (4 in high water)" -> NaN. | Per-scale parser: strip prefixes (WW, Class, Grade, G), parse ranges and parentheses, map ZW, "(p)", X/U. |
| Q-b | NZ-only coordinate check | `research._lonlat` accepts only NZ latitudes (-53 to -29) and longitudes (165-180 or -180 to -175) (`research.py:101-113`). Every AU, DE or CZ point would be dropped silently. | A country bounding box from config. AU, DE and CZ coordinates do not mix up lat and lon. |
| Q-c | NZ-only names | `_plain` maps only macrons (āēīōū); other letters become spaces ("Müglitz" -> "m glitz", "Úpa" -> " pa"). `_KIND` (`models.py:70`) knows river/stream/creek/burn/awa only; `_SIDE` (`models.py:71`) knows compass words only. | Unicode normalisation; kind and fork words per language (§3.3). |
| Q-d | NZ-only regions | `research._REGION_ALIASES` (`research.py:54-64`) and `national.FILTER_ORDER` (`national.py:303`) list NZ regions. | Regions from config per country (states; Länder; kraje or river basins). |
| Q-e | Name-rule thresholds | Name-only placement takes reaches of at least 10 m/km and 2 km² (`labels.py:255`, `models._name_rows`). These are NZ steep-river values. Big alpine-foreland rivers (Isar, Lech) and low-gradient Czech whitewater (WW I-II) fall below them. | Avoid name-only labels; tune per country. |
| Q-f | Kilometre logs, not coordinates | DKV guides and Czech kilometráž give river kilometres (UNVERIFIED for current editions). | Convert with the national river-km stationing (hydrography axis), or digitise named bridges and weirs. |
| Q-g | Mill races and canals | A put-in next to a weir snaps to the mill race if the canal is in the reach network. | Remove artificial channels before snapping (hydrography axis). |
| Q-h | Duplicates across sources | The same run appears in Rivermap, RiverApp (which imports Rivermap), the DKV guides and club sites. | Deduplicate by shared reaches (`models.map_sections` already merges rivers sharing a reach); keep the original source. |
| Q-i | Release-only and regulated runs | Hydro Tasmania releases are discretionary and can be cancelled ("reserves the right to cancel releases at any time", V-s); the Mersey and Forth were off in 2026 (V-s). Natural MAF says nothing about them. | `dam_release` tag; decide whether to train on them (Q5). Cross-axis: dams/hydro. |
| Q-j | Seasonal and ephemeral rivers (Australia, WA in particular) | "Most canoeing in Western Australia is done in our winter months" (V-s, older DBCA article). | Season field; a flow-regime feature (flow/floods axis). |
| Q-k | Craft-specific grades | Packraft grades (62 NZ records) and rafting grades differ from kayak grades. | Store the craft; prefer kayak grades. |
| Q-l | Grades vary with flow | PaddleNSW: "the grade of a river may change with the level of flow"; WikiRiver grades are at medium water (V-s). | Store the flow condition with the grade. |
| Q-m | One point per section | NZ RiverGuide stores one point (L7). Rivermap's put-in and take-out "can be null if coordinates are missing" (V-s). | Treat one-point sections as put-in + length; never as test sections. |

### 6.3 Bias

| # | Bias | Effect | Mitigation |
|---|---|---|---|
| B1 | Guides cover popular, accessible, big rivers | Flood size alone gets AUC 0.92 in NZ (L11). Top unlisted leads are other stretches of guide rivers (L10). | Size-matched and style x size metrics; rank leads by river; a gradient floor (rf-76c). |
| B2 | Guides drop legally closed rivers (DE, CZ national parks) | Closed rivers look "unlisted", so they show as top leads. | Join the closure list before ranking; label them "closed", not "new". |
| B3 | Guide authors' home areas | x/y features learned "where guide authors paddled" (L10). | Never use coordinates; report LORO per region. |
| B4 | Steep creeks are under-represented | NZ steep styles: 69 and 33 known-run reaches. | Target creek guides (club sites, packrafting) and local paddlers for creek labels. |
| B5 | Flatwater-dominated European guides | DKV and Czech guides are mostly touring rivers (ZW, WW I-II). | Filter to WW II and up (or the owner's threshold) before training. |
| B6 | Dam releases and artificial courses | Race venues and release runs over-represent regulated rivers. | Tag them; exclude artificial courses from labels. |

### 6.4 Cross-axis dependencies

| Axis | Dependency |
|---|---|
| Hydrography | River-name table and aliases; canal / mill-race masking; river-km stationing for km-log guides. |
| Flow / floods | MAF for the size-matched metrics; gauge ids and ranges in guides to check flood statistics. |
| Dams / hydro | Release-only runs; diverted reaches below dams (NZ `config/hydro.toml`). |
| Access / law | Befahrungsregeln (DE), national-park closures (CZ, AU), the closed-river display policy, copyright and database law. |
| Imagery | Human checks of leads. |
| Model transfer | How many labelled rivers a test-only evaluation needs (§3.1). |

---

## 7. Open questions for the project owner

| # | Question | Why it matters |
|---|---|---|
| Q1 | May the next session search the Czech sources (raft.cz, Czech guide books, Český svaz kanoistů, release calendars of the river-basin companies)? This session's search budget ran out first. | The Czech section is mostly UNVERIFIED. |
| Q2 | Train a model per country, or transfer the NZ model and use each country's guides as a test set only? | A test-only role needs about 40 rivers and a narrower permission (no published label file). |
| Q3 | Will you ask the rights holders for permission (Rivermap API key; PaddleNSW Waterways Guide; DKV for its central water database; raft.cz), using the points in §3.6? Agents cannot contact anyone. | Without it, AU and DE have no licensed primary source beyond Rivermap's extract. |
| Q4 | How should legally closed rivers show on the map: hidden, flagged "closed", or shown as normal leads? | Germany and Czech national parks; safety and legal exposure. |
| Q5 | Should release-only runs (Hydro Tasmania, Lipno/Čertova stěna, Snowy) be training positives? NZ kept the dam-release Wairoa. | Natural flow statistics do not describe them. |
| Q6 | Weirs: flag them as hazards, or treat a run with a big weir as a lower-quality label? | European rivers have many weirs. |
| Q7 | Which grades count as whitewater: grade 2 and up (as NZ), or also WW I / ZWC? | Most German and Czech guide kilometres are ZW / WW I. |
| Q8 | Can you find one or two local paddlers per pilot country who would name 1-3 unlisted runs as held-out tests (the Mangakarengorengo test)? | The only direct test of discovery. |
| Q9 | Is a CC BY-SA 4.0 (Rivermap) or ODbL (OSM) published label file acceptable for the new countries? | ShareAlike obligations; one file per licence. |
| Q10 | Are video and heatmap leads to be looked up by hand only (no automated collection)? | Platform terms. |
| Q11 | Australia: which states first? Tasmania, NSW, Victoria and Queensland hold the steep rivers; WA, SA and NT are mostly seasonal. | Scope of the label set. |

---

## 8. Sources

All accessed 2026-11-29. "(search)" = seen in a web-search result, page not opened. "(query)" = direct API query.
"(repo)" = this repository.

**Repository (repo)**
- `labels/known_runs.toml`, `labels/guide_research.json`, `src/river_finder/labels.py`, `src/river_finder/research.py`,
  `src/river_finder/models.py`, `src/river_finder/national.py`, `src/river_finder/web/core/credits.js`,
  `src/river_finder/web/README.md`, `docs/PLAN.md`, `docs/data-sources.md`, `docs/audits/sections-bl3-2026-11.md`,
  `models/v5.json`, `models/evaluations-1m.json`, `models/splits/guides-v1.json`, `.beads/memories.jsonl`,
  `.beads/issues.jsonl` (rf-70u.1, rf-70u.3, rf-zmy.6, rf-zmy.7, rf-bl3, rf-kfe, rf-r4a, rf-aq6.27, rf-aq6.30, rf-8x2,
  rf-76c, rf-7km, rf-eeu).

**Global (search unless noted)**
- American Whitewater Terms of Service: https://www.americanwhitewater.org/?p=800
- AW National Whitewater Inventory: https://www.americanwhitewater.org/content/Wiki/help:rivers:database ; https://www.americanwhitewater.org/content/River/view/river-index
- AW International Scale of River Difficulty: https://www.americanwhitewater.org/?p=593
- AW StreamTeam forum, "Can you download data from the River Index?": https://groups.google.com/g/american-whitewater-streamteam-forum/c/z2Ke7lt3tvw
- Rivermap Public Licenses: https://rivermap.org/reuse.php
- Rivermap Collaborative Database: https://rivermap.org/rcd.php
- Rivermap Contributor Agreement: https://rivermap.org/contributorAgreement.php
- Rivermap API v2: https://api.rivermap.org/ ; https://api.rivermap.ch/doc/v2/ ; http://api.riverzone.eu/
- Rivermap Region Index: https://rivermap.org/mobile/
- Rivermap disclaimer: https://rivermap.org/haftungsausschluss.php
- Rivermap stations: https://system.rivermap.org/stations
- rivermap.online imprint and terms: https://rivermap.online/en/impressum ; https://rivermap.online/en/agb
- RiverZone at it4paddlers: https://www.it4paddlers.org/node/6 ; whitewater.guide at it4paddlers: http://it4paddlers.org/whitewater-guide
- whitewater.guide: https://whitewater.guide/
- whitewater-guide/gorge source list (fetched directly from raw.githubusercontent.com): https://github.com/whitewater-guide/gorge/blob/HEAD/scripts/README.md
- RiverApp: https://www.riverapp.net ; https://www.riverapp.net/en/rivers ; https://www.riverapp.net/station/647f2c4e0c31075056bc77dd ; https://apps.apple.com/app/id667012473
- PeakFlows: https://mwm.ai/apps/peakflows-river-levels/6760589612 ; https://peakflows.app/rivers/australia
- rivers.run: https://apps.apple.com/us/app/rivers-run/id1552809249
- Rainchasers: http://developer.rainchasers.com/
- OSM wiki: https://wiki.openstreetmap.org/wiki/Whitewater_sports ; https://wiki.openstreetmap.org/wiki/Key:whitewater ; https://wiki.openstreetmap.org/wiki/Key:whitewater:section_grade ; https://wiki.openstreetmap.org/wiki/Key:rapids ; https://wiki.openstreetmap.org/wiki/Proposal:Whitewater ; https://wiki.openstreetmap.org/wiki/WikiProject_Whitewater_Maps ; https://wiki.openstreetmap.org/wiki/DE:WikiProject_Canoe_Maps
- OSM tagging list, rapids (Dec 2020): https://lists.openstreetmap.org/pipermail/tagging/2020-December/056938.html
- OSM community forum, portages and rapids: https://community.openstreetmap.org/t/new-tagging-scheme-for-portages-and-rapids/111814
- Overpass API (query, Czechia counts): https://overpass-api.de/api/interpreter
- Wikipedia, List of whitewater rivers: https://en.wikipedia.org/wiki/List_of_whitewater_rivers
- Rafting directory: https://www.rafting.com/australia/north-queensland/
- GPS-tour.info track pages: https://www.gps-tour.info/fr/tracks/detail.174270.html ; komoot highlight (Zschopau wildwater course): https://www.komoot.com/highlight/4430355

**Country sources:** listed in each country file.
