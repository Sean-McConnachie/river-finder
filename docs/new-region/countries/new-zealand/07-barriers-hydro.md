# New Zealand: dams, weirs and hydro schemes (axis 07, reference)

What river-finder actually uses in New Zealand for hydro schemes, dams and weirs, the fields it reads, what it
writes, and what went wrong on the way. It is the reference for the other countries. Researched 2026-11-29 from the
repository and its data; the cross-country playbook is [`../../07-barriers-hydro.md`](../../07-barriers-hydro.md).

**Evidence marks.** **V-repo**: read in this repository (code, config, docs, issue tracker, `data/` outputs) on
2026-11-29. **V-probe**: read from the data source itself in this session. **V-doc**: from the source as recorded
in `docs/hydro.md` (checked in rf-6u2, 2026-11-27). **UNVERIFIED**: not checked.

## 1. Recommended sources and why

| need | source used | why | fallback used |
|---|---|---|---|
| scheme layout (intakes, dams, tailraces, which water goes where) | **Electricity Authority, Hydrological Modelling Dataset, Report 4: Hydro-power Schemes Background and Descriptions** (WSP, 11 July 2025), its attributes table, Report 2 and the Electricity Commission's *Lake Level History* (Opus 2009) | the only national, cited description of every major scheme; CC BY 4.0 | operator pages, Te Ara, Wikipedia (search excerpts only: their hosts were not reachable) |
| intake rates, residual flows, intake positions | **regional council consents**: Environment Canterbury Open Data Portal (consent details with WGS84 positions, conditions, allocations) | the only source with numbers and positions; machine-readable | consent documents in re-consenting applications (Kaimai fast-track PDFs, read through search excerpts only) |
| structure positions | **OpenStreetMap via Overture Maps** `2026-10-21.0`, `base/infrastructure` (`water/dam`, `water/weir`, `power/plant`, `power/generator` with a hydro source tag) | positions to a few metres where mapped; many from the LINZ Topo50 import | placement on the named river from the scheme description, the LiDAR DEM (weir crest level) or a catchment area: marked `approx` |
| snapping | the reach network with REC2 river names (`models._Index.nearest`) | points go to the named river, not the nearest creek | nearest reach ≥ 1 km² within 700 m |
| release runs | NZ RiverGuide sections tagged `dam_release` (guide research) and the Whitewater NZ events calendar | known runs and their release days | operator pages (not read) |

## 2. Dataset table

| dataset | provider | URL | coverage | attributes used | access | licence and attribution | date | status |
|---|---|---|---|---|---|---|---|---|
| HMD Report 4: Hydro-power Schemes Background and Descriptions | Electricity Authority (WSP) | https://www.emi.ea.govt.nz/Environment/Datasets/HydrologicalModellingDataset/1_InfrastructureAndHydroConstraintAttributes/HMD%20Report%204%20-%20Hydro-power%20Schemes%20Background%20and%20Descriptions.pdf | all major NZ schemes | layout text and figures, flow-site numbers; **no** intake rates, residual flows, shares or intake positions for the Kaimai intakes, Wilberforce, the Rangitata Diversion Race or Piriaka | PDF on EMI (files served from `emidatasets.blob.core.windows.net`) | CC BY 4.0; credit "© Electricity Authority" (`web/core/credits.js:74-76`) | final report 11 Jul 2025, EMI file 30 Oct 2025 | V-doc |
| HMD attributes table | Electricity Authority | `20241231_InfrastructureAndHydroConstraintAttributes.csv`, same EMI folder | schemes, reservoirs | reservoir type (e.g. Wakatipu run-of-river, Hawea controlled) | CSV | CC BY 4.0 | 2024-12-31 | V-doc |
| HMD Report 2: Flow Series Description and Methodology | Electricity Authority | EMI folder `2_Flows_20241231` | flow sites | flow series method; washout of the Harper and Wilberforce bunds | PDF | CC BY 4.0 | 2025 | V-doc |
| Lake Level History | Electricity Commission (Opus) | EMI archive | controlled lakes | gate history (Kawarau gates used 1926-38 and 1941-56) | PDF | as EMI | 27 Feb 2009 | V-doc |
| Consents (data/2 details, data/4 conditions, data/80 allocations) | Environment Canterbury | https://data.ecan.govt.nz/ | Canterbury | consent number, WGS84 position, take rate, residual-flow conditions | open data portal | ECan terms (not recorded in `credits.js`) | read 2026-11-27 | V-doc |
| Kaimai re-consenting documents (Appendix A conditions, F existing consents, H Tonkin & Taylor hydrology, panel presentation) | Manawa Energy via fasttrack.govt.nz | https://www.fasttrack.govt.nz/ | Kaimai scheme | intake rates, residual flows, crest levels, catchments, spill days | PDFs behind a Cloudflare script challenge | — | 2025-26 | search excerpts only; values marked unconfirmed |
| OSM dams, weirs, hydro plants and generators | OpenStreetMap contributors via Overture Maps | `s3://overturemaps-us-west-2/release/2026-10-21.0/theme=base/type=infrastructure` | NZ | position, name, `waterway`, `plant:source`, `plant:method`, `generator:source`, operator, rare `height` | anonymous S3 GeoParquet | ODbL 1.0, "© OpenStreetMap contributors, Overture Maps Foundation" (`web/core/credits.js:64-66`) | release 2026-10-21.0 | V-probe |
| OSM waterfalls and rapids | as above, `base/water` | same release | NZ: 2,356 waterfall features in the box (2,095 in `external fetch`), 252 rapids | `kind`, `name`, `height_m`, `grade`, LINZ flag, OSM id, photo tags | as above | as above | as above | V-repo, V-probe |
| LiDAR 1 m and 5 m DEMs | LINZ | https://registry.opendata.aws/nz-elevation/ | NZ | weir crest and lake levels for placing approximate points | S3 | CC BY 4.0 | 2008-2026 surveys | V-repo |
| REC2 river names | NIWA | https://niwa.co.nz/freshwater/river-environment-classification-2 | NZ | names for snapping | download | CC BY-NC 4.0 | 2019/2021 | V-repo |
| NZ RiverGuide release sections | Whitewater NZ | https://www.riverguide.co.nz/ | NZ | 13 sections tagged `dam_release` in `labels/guide_research.json` | API | CC BY-SA 3.0 NZ | 2026 | V-repo |
| Whitewater NZ events calendar | Whitewater NZ | https://whitewater.nz/wp-json/tribe/events/v1/events | NZ | release events with date, time, flow in the title (e.g. "Tongariro Poutū release – 30 cumecs") | WordPress *The Events Calendar* REST API, JSON, no key | site terms not checked (dates are facts) | 25 release events 2024-2026 | **V-probe** (2026-11-29) |

## 3. Fields, model and outputs

### 3.1 The config (`config/hydro.toml`, read by `src/river_finder/hydro.py`)

| level | field | meaning | code |
|---|---|---|---|
| scheme | `id`, `name`, `operator`, `note`, `sources` | provenance, shown on the map and Top rivers | `hydro.py:86-93` |
| point | `id`, `name`, `river`, `lon`, `lat` | position and the REC2 river it must snap to | `hydro.py:65-72` |
| point | `role` = `intake` / `dam` / `return` | intake removes `take` of the natural flow; dam controls the flow below; return gives diverted water back | `hydro.py:8-13`, `hydro.py:54` |
| point | `take` (default 1) | share of the natural flow taken (by catchment area) | `hydro.py:74` |
| point | `reservoir`, `reservoir_km` | mark the lake behind and the dam | `hydro.py:75-76`, `hydro.py:354-378` |
| point | `until`, `km` | stop the marking at a named confluence or a distance | `hydro.py:77-78` |
| point | `returns`, `regulates` | which intakes a return carries; `false` for a run-of-river bypass | `hydro.py:79-80` |
| point | `area_km2` | natural catchment where the network is wrong | `hydro.py:81` |
| point | `note` | `osm`, consent map reference or `approx` with the reason | config |
| settings | `diverted_share` 0.5, `regulated_share` 0.5, `snap_named_m` 3000, `snap_any_m` 700, `max_km` 400, `reservoir_grad` 0.5 m/km, `reservoir_km` 30, `dam_m` 300, `dam_up_m` 1500 | thresholds | `config/hydro.toml:36-44`, `hydro.py:96-109` |
| audit | `exclude = ["diverted", "reservoir"]` | classes left out of candidate runs | `config/hydro.toml:46-49` |

### 3.2 The method

1. Snap each point to the nearest reach of its named river within 3 km, else the nearest reach of ≥ 1 km² within
   700 m (`hydro.py:218-236`).
2. Walk downstream from each point, upstream points first: an intake adds `take` × (area not yet taken) to the
   diverted area until a return of its scheme, an `until` confluence or `km`; a dam or return adds to the regulated
   area (`hydro.py:239-331`).
3. Shares = those areas / the reach's own catchment area; classes: `reservoir` (lake and dam), else `diverted`
   (diverted share ≥ 0.5), else `regulated` (diverted + regulated ≥ 0.5) (`hydro.py:333-346`).

### 3.3 Outputs and where they are used

| output | consumer | code |
|---|---|---|
| `data/nz1m/hydro.pkl` (per reach: `region`, `seg_id`, `hydro`, `hydro_scheme`, `hydro_point`, `hydro_share`, `div_share`, `reg_share`) and `hydro_summary.json` | `hydro attach`; the 1 m finish step `hydro` | `hydro.py:417-437`, `nz1mfinish.py:389` |
| candidate runs: excluded classes never start, join or bridge a run; CSV gains `hydro`, `hydro_scheme`, `hydro_frac` | `ml audit` | `ml.py:989-1107` |
| `<region>_hydro.json` | Top rivers: "Hydro-affected" status and pills; map details: pill, note, scheme source link | `webdata.py:183-237`, `web/pages/top/top.js:13-18`, `top.js:84-103`, `web/pages/map/60-detail.js:164-206` |
| not used | ML features and labels | `docs/hydro.md:153` |

## 4. Coverage and counts

| item | value | source |
|---|---|---|
| schemes / points | 24 / 82 (63 OSM positions; 20 `approx`) | `config/hydro.toml` (V-repo) |
| classes on the 1 m network (2026-11-28) | diverted 2,163 reaches / 532 km; regulated 3,388 / 831 km; reservoir 2,445 / 592 km (488 km on reaches ≥ 2 km²) | `data/nz1m/hydro_summary.json` |
| snapping on the 1 m network | all 82 points on their named river; median snap distance 104 m, maximum 1,338 m | same |
| classes on the 8 m network (rf-6u2) | diverted 2,069 / 505 km; regulated 3,441 / 836 km; reservoir 2,593 / 629 km; 8 points off their named river | `data/nz/hydro_summary.json` |
| largest diverted lengths (1 m) | Tongariro 139 km, Manapouri 100 km, Waitaki 97 km, Kaimai 43 km, Wheao 28 km, Coleridge 27 km, Kumara 18 km, Mangahao 17 km | `data/nz1m/hydro_summary.json` |
| OSM in the NZ box (Overture 2026-10-21.0) | 469 dams, 496 weirs, 113 plants (36 hydro: 24 untyped, 9 `water-storage`, 2 `run-of-the-river`, 1 pumped), 163 hydro generators; `height` on 9 dams and 4 weirs; 6 canals `usage=headrace`, 3 `tailrace`, 23 `derivation`, 40 `spillway`; about 107 pipelines `usage=penstock` | V-probe |
| not modelled | the 22 Whangaehu-side intakes of the Eastern Diversion, Waihohonu, Taurewa and Tawhitikuri intakes, Kaimai's Tauwharawhara take, Lake Matariki, Lower Mangapapa bypass and Kaimai 5, the Acheron diversion, Mangorei, Motukawa, Hinemaiaia, Kuratau, Wairere, Matiri, Paerau and Patearoa, Teviot, Fraser, Wye Creek, Amethyst, Wahapo, Inchbonnie, irrigation storages (Falls Dam, Waimea) | `docs/hydro.md:109-115` |

## 5. Scheduled release sources

| run (guide section) | release pattern | source | status |
|---|---|---|---|
| Wairoa (BoP), McLaren Falls to Powerstation (grade 4) | summer Sunday releases, about 26 days a year; "recreational flows into the Wairoa River on set days each year" (EA Report 4); 150 l/s residual under the 2026 consents | guide research; EA Report 4 2.8; Whitewater NZ event "Wairoa Release Dates 23/24" | V-repo / V-doc / V-probe |
| Tongariro, Rangipō Dam to Tree Trunk Gorge (3+) and Poutū | releases of 30 cumecs, two or three weekends a year (2024: Feb, May; 2025: Mar, Apr, Sep; 2026: Jan/Feb, Apr, Sep) | Whitewater NZ events API | V-probe |
| Whakapapa, Whakapapa Dam to Owhango (4) | "natural flow release if flows are over 16 cumecs" (intake closed on set days, with back-up dates) | Whitewater NZ events API | V-probe |
| Waikaretaheke: Piripaua (2+) and Whakamarino (4) | release weekends (April and October 2024); Whakamarino about four days a year at about 20 cumecs, organised by clubs with Genesis Energy | guide research; Whitewater NZ events | V-repo / V-probe |
| Waipori | "Waipori Spring Release 2023" | Whitewater NZ events | V-probe |
| Mangahao Gorge (4) | twice-yearly releases, otherwise spill | guide research | V-repo |
| Waikato, Aratiatia (5+) | water released several times daily (Mercury) | guide research; Mercury timetable not read | V-repo / UNVERIFIED |
| Rangitaiki, Aniwhenua run (2) | dam releases allow runs from the dam base | guide research | V-repo |
| Kaituna below Smokey Falls (3) | Okere control gates | guide research | V-repo |
| Pukaki below SH8 (2), Tekapo SH8 to Tekapo A (2), Tekapo Whitewater Course (3, artificial), Hawea Control Gates to Camp Hill Road (2) | a few releases a year; check Contact Energy (Hawea) and operator notices | guide research | V-repo; operator calendars UNVERIFIED |

The Whitewater NZ calendar is the only machine-readable release source found for any of the four countries: it
answers `GET /wp-json/tribe/events/v1/events?search=release&start_date=...&end_date=...` with JSON (title with the
flow, start and end time, time zone, description, URL). It covers the club-organised releases, not the operators'
daily or seasonal patterns.

## 6. Gaps and fallbacks

| gap | effect | fallback used or proposed |
|---|---|---|
| no intake rates or residual flows in the national report | partial takes are estimates (Wilberforce 0.85, Rangitata Diversion Race 0.25, Piriaka 0.6) | consents where open (ECan); `take` with the reason in the note |
| about 20 small schemes and 25+ minor intakes not modelled | small diverted reaches can still lead the list | generate points automatically from OSM plants and weirs (playbook 3.2) and validate against this config |
| intake positions without an OSM feature | ±100-200 m | LiDAR crest level, catchment area; `approx` |
| flows by catchment area, not flow | floods overstated in diverted reaches (intakes spill) | accepted: the class describes normal flows |
| release runs only as labels and notes | no "release run" status in the web app | Whitewater NZ events API as a source if a status is added |
| ML ignores hydro | release-run labels teach terrain that runs only on release days | open (playbook Q6, known-runs axis) |

## 7. Gotchas

1. **Bypassed gorges and dam faces top the list** with natural flows: Waikaremoana outlet, Waipori, lower Wairoa (v3
   audit), Rangitaiki at Aniwhenua (v4 number 1).
2. **One snap decides a class.** McLaren dam took 114 km² instead of 167 km² because REC2 names the lake outflow
   "Ruahihi Canal" and the Mangakarengorengo "Wairoa River": `river = ""` fixed it.
3. **The network must be right first.** Lake Taupo's catchment did not reach the Taupo gates on the 8 m network
   (`area_km2 = 3300`); Monowai was misrouted until the 1 m network (rf-73f).
4. **Gates that seldom act.** The Kawarau Falls gates were mining-era and "very seldom used": `take` 0.3 → 0.
5. **Intakes spill.** The Mangakarengorengo weir takes everything but 40 l/s on most days and spills on about 103.
6. **Some sources refuse scripts** (fasttrack.govt.nz, Cloudflare); EA files only after the owner allowed the host.
7. **Shares can exceed 1** below chains of stations (Kaimai); `hydro_share` is capped.
8. **Rebuilds:** rerun `hydro attach` after any network change (`hydro.py:440-452`).
9. **OSM has positions, not roles**, and almost no heights (9 of 469 dams).
10. **Regulated is not dead.** Most NZ release runs sit on `regulated` reaches; only `diverted` and `reservoir` leave
    the new leads.

## 8. Open questions

| # | question |
|---|---|
| 1 | Generate points for the ~20 unmodelled small schemes automatically (OSM plants + weirs), keeping this config as the override and as the validation set? |
| 2 | Add a "release run" status or note fed by the Whitewater NZ events API (and operator notices)? |
| 3 | Read the Kaimai fast-track PDFs by hand (owner) to confirm the excerpt values, or keep them as marked? |
| 4 | Model the Waihohonu, Taurewa and Tawhitikuri intakes if a position source appears? |
| 5 | Record ECan's licence for the consent data in `credits.js` (the class uses it, the credits list only EA and OSM)? |

## 9. Sources

All accessed 2026-11-29 unless stated.

- Repository: `docs/hydro.md`; `config/hydro.toml`; `src/river_finder/hydro.py`; `src/river_finder/external.py`;
  `src/river_finder/ml.py`; `src/river_finder/webdata.py`; `src/river_finder/nz1mfinish.py`;
  `src/river_finder/web/core/credits.js`; `src/river_finder/web/pages/top/top.js`;
  `src/river_finder/web/pages/map/60-detail.js`; `src/river_finder/web/README.md`; `docs/data-sources.md`;
  `docs/audits/v3-top-runs-2026-11-18.md`; `labels/guide_research.json`; `labels/known_runs.toml`;
  `.beads/issues.jsonl` (rf-8x2, rf-6u2, rf-73f); `data/nz1m/hydro_summary.json` (2026-11-28);
  `data/nz/hydro_summary.json` (2026-11-27).
- Electricity Authority EMI, Hydrological Modelling Dataset:
  https://www.emi.ea.govt.nz/Environment/Datasets/HydrologicalModellingDataset (read in rf-6u2, 2026-11-27).
- Environment Canterbury Open Data Portal: https://data.ecan.govt.nz/ (read in rf-6u2).
- Overture Maps `2026-10-21.0`: `s3://overturemaps-us-west-2/release/2026-10-21.0/` (V-probe).
- Whitewater NZ events API: https://whitewater.nz/wp-json/tribe/events/v1/events?search=release&per_page=50&start_date=2024-01-01&end_date=2027-12-31 (V-probe).
- Te Ara, Hydroelectricity: https://teara.govt.nz/mi/hydroelectricity/print; Wikipedia, Hydroelectric power in New
  Zealand: https://en.wikipedia.org/wiki/Hydroelectric_power_in_New_Zealand (cited in the config; not reachable).
- Operator pages per scheme: listed in `config/hydro.toml` `sources` (not reachable in rf-6u2).
