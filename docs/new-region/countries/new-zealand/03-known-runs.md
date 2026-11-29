# New Zealand: known runs, guidebooks and sources of new rivers (axis 03, the reference)

This file records what river-finder actually uses in New Zealand for known runs, how the labels were obtained, which
fields matter, and what went wrong. It is the reference for every other country. Research date 2026-11-29. Facts come
from this repository (file and line given) unless marked otherwise. The cross-country playbook is
[../../03-known-runs.md](../../03-known-runs.md).

## 1. Recommended sources and why

| Rank | Source | Why |
|---|---|---|
| 1 | **NZ RiverGuide** (Whitewater NZ), riverguide.co.nz, public API `api.riverguide.co.nz/guides` | Covers every region with sections (269 of 339 research records). Licensed **CC BY-SA 3.0 NZ**: training labels, map display and a published label file are all allowed with credit and ShareAlike. One put-in point per section, usually published. |
| 2 | **packraftingtrips.nz** | Remote and multi-day runs RiverGuide lacks (62 records). Owner's copyright: stored as summaries in our own words with links. Points were often rounded to 0.1°. |
| 3 | Local knowledge (`labels/known_runs.toml`) | The reference runs and the held-out discovery test (Mangakarengorengo), which no guide lists. |
| 4 | Others: FurtherFaster beginner article (5), Ruahine Whitewater Club (1), NZ Herald (1), Pyranha blog / DOC (1) | Fill single gaps. Summaries + links. |
| Print | Graham Charles, *New Zealand Whitewater* (4th ed., 2006) | The origin of the RiverGuide content (credited). |
| History | NZ Canoeing Association 1981 North Island river survey (NIWA Water & Soil misc. publications 14 and 15) | Old runs; covers the Wairoa and Mangakahia. |

## 2. Source table

| Name | URL | Coverage | Fields | Grade scale | Access / format | Terms: ML labels / map display | Activity |
|---|---|---|---|---|---|---|---|
| NZ RiverGuide (Whitewater NZ) | https://www.riverguide.co.nz/ ; API https://api.riverguide.co.nz/guides | All regions with whitewater (none in Auckland or Nelson); 269 sections of grade 2+ used | Section name, grade, one point (normally the put-in), description, markers, gauge in text, length, gradient | NZ grade 1-6 with +/- and ranges | React app; per-guide markers from a GraphQL API; JSON records with an `attribution` field | CC BY-SA 3.0 NZ. Credit: "Credits: WWNZ and Graham Charles (NZ Whitewater 4th Edition 2006). CC BY-SA 3.0 NZ." (`web/core/credits.js:67-70`). Labels and display allowed; the adapted file is shared under the same licence. | Active |
| packraftingtrips.nz | https://www.packraftingtrips.nz/ | 62 sections, many remote | Grade (packraft), access, time, put-in/take-out descriptions | Packraft grade (`grading_note`) | HTML | Owner's copyright. Used as summaries in our own words with links (`credits.js:71-73`). | Active |
| FurtherFaster beginner rivers | https://www.furtherfaster.co.nz/blogs/furtherfaster/13-beginner-friendly-rivers-for-whitewater-paddling | 5 grade 2-3 runs with stated coordinates | Points, grade | 1-6 | HTML | Owner's copyright; summaries + links | n/a |
| Ruahine Whitewater Club | https://www.rwwc.org.nz/our-rivers.html | Club rivers | Descriptions | 1-6 | HTML | Owner's copyright; summaries + links | n/a |
| RiverApp NZ | https://www.riverapp.net/en/country/nz | NZ gauges (whitewater sections only in the app) | Gauge names | n/a | Web + app | Used only to look up gauge names | Active |
| News, NZ Police, coroner findings, AW accident database | various | 26 deaths linked to sections; 2 unattached incidents | Date, place, cause | n/a | HTML | Facts; people are never named | n/a |
| OSM waterfalls and rapids (via Overture Maps) | s3://overturemaps-us-west-2/release/2026-10-21.0/ | 2,095 waterfalls (997 with height), 252 rapids | Point, height | n/a | GeoParquet | ODbL; credit "© OpenStreetMap contributors" | Release 2026-10-21 |
| *New Zealand Whitewater* (G. Charles) | print | National | Full sections | 1-6 | Book | All rights reserved; credited as the RiverGuide origin | 4th ed. 2006 |

## 3. Fields river-finder uses per run

The label file is `labels/guide_research.json` (339 records, `metadata` with licence, sources and field notes) plus
`labels/known_runs.toml` (7 local runs). Counts below are from the file (2026-11-29).

| Field | Present in | Use | Code |
|---|---|---|---|
| `id` (e.g. `packraftingtrips:kaituna-below-smokey-falls-iii`) | 339 | Deduplication, audit notes | `models._same` (`models.py:481`) |
| `river`, `section`, `region`, `island` | 339 | Name matching, grouping, split strata, filters | `models.norm_river` (`models.py:90`), `research.guide_region` (`research.py:72`) |
| `grade`, `grade_hardest`, `grade_min`, `grade_max` | 339 graded | Grade bands (≤3, 3-4, 4+), map colours | `labels.parse_grade` (`labels.py:39`), `models.grade_band` (`models.py:556`) |
| `put_in_coords` `[lat, lon]`, `inferred_put_in_coords`, `put_in_coord_source`, `put_in_coord_accuracy` | 339 (274 published, 65 inferred) | Extent start; provenance | `research._section` (`research.py:201-238`) |
| `take_out_coords`, `inferred_take_out_coords`, `take_out_coord_source`, `take_out_coord_accuracy` | 339 (37 published, 302 inferred; accuracy: 26 as published, 90 high, 59 medium, 153 low) | Extent end | same |
| `put_in_river` / `take_out_river` | 3 / 5 | Snap overrides | `models.snap_river` (`models.py:308`) |
| `length_km`, `gradient_m_per_km`, `straight_line_km`, `distance_check` | 210 / 149 | Put-in + length fallback; checks | `models.map_section` (`models.py:384-405`) |
| `gauge`, `flow_notes` | 127 / 69 | River card only | `webdata.write_sections` (`webdata.py:142`) |
| `hazards` | wood 96, portages 66, holes 47, remote 39, sieves 23, ... | River card only | not a feature |
| `tags` | walk_in 125, waterfalls 68, packraft_beta 62, multi_day 56, flood_run 52, steep_creek 44, heli_access 38, park_and_play 21, commercially_rafted 18, dam_release 13 | River card; never a feature | PLAN.md "ML evaluation" decisions |
| `popularity` | classic 65, standard 203, niche 71 | Bias checks | not a feature |
| `deaths` | 26 | Safety notes (no names) | |
| `sources`, `primary_source`, `attribution`, `licence` | 339 | Credits and links | `credits.js:67-73` |
| `data_notes` | re-placement notes (rf-bl3, rf-kfe) | Audit trail | `docs/audits/sections-bl3-2026-11.md` |
| `status` | absent (all runnable) | Positive label | `research._status` (`research.py:171`) |
| `held_out` (known_runs.toml) | Mangakarengorengo | Discovery test | `labels/known_runs.toml:32-37` |

Extent rules (`labels/known_runs.toml:7-15`, `models.map_section`): put-in to take-out down the flow path; put-in
walked towards a take-out that snapped to another branch; put-in + stated length; outlet + upstream km; the river's
steep reaches (≥ 10 m/km, ≥ 2 km²) on one downstream path (`labels.one_path`), marked approximate.

How the sections were placed at 8 m before the rf-bl3 fixes: 236 put-in to take-out, 31 put-in towards take-out,
24 put-in + length, 47 name near the points, 11 unmapped. After the fixes: 271 put-in to take-out, 18 fallbacks,
1 with no reach, 34 more than 50 % off the stated length, 17 with pieces dropped (`docs/audits/sections-bl3-2026-11.md`).

## 4. Results this label set supports

| Item | Value | Source |
|---|---|---|
| Split | `guides-v1`: 144 train / 49 test rivers, region x grade band, seed 20261113, Mangakarengorengo forced to test | `models/splits/guides-v1.json` |
| v5 training | 250 sections on 141 rivers, 9,882 positive reaches, 662,979 training reaches | `models/v5.json` `labels` |
| v5 test (49 rivers, 4,373 reaches) | AUC 0.971, size-matched 0.879, style x size 0.880, recall@10 % 0.917 | `models/evaluations-1m.json` |
| v5 test, published coordinates (35 rivers) | AUC 0.979, style x size 0.909, recall@10 % 0.945 | same |
| Flood size alone (baseline) | AUC 0.938, size-matched 0.617, recall@10 % 0.842 | same |
| Mangakarengorengo (held out, not in guides) | median 99.7th percentile, all 12 reaches in the top 10 % | same, split "reference" |

## 5. Lead sources used for new rivers

| Source | Used how | Result |
|---|---|---|
| Model audit of the top 1 % unlisted reaches (`river-finder ml audit`) | Ranked leads by river | v3: 43 of the top 60 were other stretches of guide rivers, 11 flat big rivers, 3 hydro-affected; plausible new leads mostly in South Westland and Fiordland (`docs/audits/v3-top-runs-2026-11-18.md`) |
| Human check against guides and aerial photos | Open (beads rf-eeu) | Pending |
| OSM waterfalls and rapids | Map layer and a feature test | No gain in the model (OSM coverage is patchy) |
| LINZ aerial photos | Survey and year on river cards; a check by eye | In use |
| Packrafting and club sites | Labels (packraftingtrips.nz) | 62 sections |

## 6. Gotchas found in NZ

| # | Gotcha | Fix in the code |
|---|---|---|
| 1 | Scripted RiverGuide API access was refused by the session's safety classifier (2026-11-11). The data came through a separate research agent's JSON. | Plan acquisition with the owner (beads rf-70u.3, rf-zmy.7). |
| 2 | 0.1°-rounded points 10-30 km off (Thomas on Mather Creek, Nina on Goings Creek; Huxley, Windley, Winton Burn off any river). | Re-placed from DOC grid refs, LINZ waterfalls, OSM crossings (rf-bl3). |
| 3 | Guessed take-outs on side creeks (Ngamuwahine on the Mangatarata, Waitara on the Parahaki). | `walk_towards`, re-placement. |
| 4 | Take-outs on the main river below a confluence snapped up the section's own river. | `put_in_river` / `take_out_river` (`models.snap_river`). |
| 5 | REC2 names differ or are missing (Tuakopae/Tuakopai, Windon Burn, Manganui-o-te-ao, Route Burn, Stony/Hangatuha, the Mōkau at Wairere Falls unnamed). | `RIVER_ALIASES` (`models.py:73-81`); `""` snap override. |
| 6 | Name-only labels took same-name streams in other valleys (Wairoa drawn in 3+ valleys). | `labels.one_path`; Kaimai Wairoa moved to its guide section (rf-aq6.27). |
| 7 | Fork words were stripped, so East and West Branches matched. | `models.river_side`, `same_side` (rf-r4a). |
| 8 | A put-in + length walked up a tributary (Manganui-a-te-ao on the Orautoha). | `models._from_river` starts at the confluence (rf-kfe). |
| 9 | RiverGuide stores one point per section; sometimes the car park. | Treated as the put-in; flagged in `field_notes`. |
| 10 | Grade text with parentheses ("3 (4 in high water)", "3+ (4 above 120 cumecs)") parses to NaN. | Open: extend `labels.parse_grade`. |
| 11 | Hydro-diverted reaches ranked as leads; a dam-release run is a training label (Kaimai Wairoa). | `config/hydro.toml` + `hydro.py` exclude diverted and reservoir reaches from leads; labels unchanged (rf-8x2). |
| 12 | Guides favour big rivers: flood size alone gets AUC 0.92-0.94. | Size-matched and style x size metrics. |
| 13 | Coordinates as features learn the guide authors' areas. | x/y excluded from ranking models. |
| 14 | No negatives: precision cannot be measured. | Open (beads rf-zmy.6). |
| 15 | Reference runs with no points (Waima, Mangakahia, Waipoua, Tuakopae, Mangakarengorengo) are placed by name only: Waima keeps 3.9 of 16.3 km. | Open: put-in and take-out from Sean (rf-zmy.6). |
| 16 | Region names: the research's "Manawatū-Whanganui" spans two river-guide regions. | Region from the put-in point (`national.assign_regions`). |
| 17 | NC data elsewhere (NIWA CC BY-NC) and CC BY-SA labels: the site stays non-commercial, the label file is separate and CC BY-SA. | `credits.js:112-115`. |

## 7. Open questions (NZ)

| # | Question |
|---|---|
| 1 | Put-in and take-out (or outlet + length) for the reference runs placed by name (rf-zmy.6). |
| 2 | Known not-runnable reaches (gorges always portaged, siphoned boulder chokes) to measure precision. |
| 3 | The human check of the v3 audit leads (rf-eeu). |
| 4 | Would Whitewater NZ accept the placement audit as a contribution back (corrected points)? |

## 8. Sources (accessed 2026-11-29)

- Repository: `labels/known_runs.toml`, `labels/guide_research.json`, `src/river_finder/labels.py`,
  `src/river_finder/research.py`, `src/river_finder/models.py`, `src/river_finder/web/core/credits.js`,
  `docs/PLAN.md`, `docs/data-sources.md`, `docs/audits/sections-bl3-2026-11.md`,
  `docs/audits/v3-top-runs-2026-11-18.md`, `models/v5.json`, `models/evaluations-1m.json`,
  `models/splits/guides-v1.json`, `.beads/issues.jsonl`, `.beads/memories.jsonl`.
- NZ RiverGuide: https://www.riverguide.co.nz/ ; https://api.riverguide.co.nz/guides (as cited in the label file's metadata)
- Whitewater NZ announcement: https://whitewater.nz/nzrca-river-guide-now-online/
- packraftingtrips.nz: https://www.packraftingtrips.nz/
- FurtherFaster: https://www.furtherfaster.co.nz/blogs/furtherfaster/13-beginner-friendly-rivers-for-whitewater-paddling
- Ruahine Whitewater Club: https://www.rwwc.org.nz/our-rivers.html
- RiverApp NZ: https://www.riverapp.net/en/country/nz
- NZCA 1981 survey: https://webstatic.niwa.co.nz/library/w&smp14.pdf ; https://webstatic.niwa.co.nz/library/w&smp15.pdf
- CC BY-SA 3.0 NZ: https://creativecommons.org/licenses/by-sa/3.0/nz/
