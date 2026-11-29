# New Zealand: 01 Terrain (DEMs and LiDAR): the reference implementation

Axis 01 of the new-region playbook. This file records what river-finder uses in New Zealand on this axis, how,
and what went wrong, so that other countries can be measured against it. Main axis report:
[`../../01-terrain.md`](../../01-terrain.md). Written 2026-11-29 from the repository docs and code, plus direct probes
of the LINZ STAC on that date.

Verification marks: **[probe]** = read directly from the source in this session (2026-11-29); **[repo]** = measured
and recorded in this repository (doc named); **[UNVERIFIED]** = not checked in this session, reason given.

## 1. Recommended sources and why

| Role | Source | Why |
|---|---|---|
| Primary terrain | LINZ national LiDAR 1 m DEM mosaic, `s3://nz-elevation/new-zealand/new-zealand/dem_1m/2193/` | Bare-earth, 1 m, one collection with LINZ's choice of the newest survey per place, CC BY 4.0, COG + STAC on public S3 (no key), NZVD2016 heights, per-survey footprints with capture dates. 85 % of reach km, 88 % of guide-section km [repo: `docs/lidar-coverage.md`]. |
| Fallback (15 % of land) | LINZ contour-interpolated 8 m DEM, `new-zealand/new-zealand-contour/dem_8m/2193/` | The only national full-coverage bare-earth DEM in the same CRS and datum. Poor in exactly the places it is needed (see gotchas), seam-corrected towards the LiDAR. |
| Not used | `dsm_1m` collections (106), Copernicus GLO-30 and other global DEMs | DSM never for routing (user decision 2026-11-27, `docs/lidar-extraction-spec.md`). Global DEMs were never needed. |

## 2. Datasets

| Name | Provider | URL / path | Coverage | Resolution / accuracy | CRS / vertical datum | Format / access | Licence + attribution | Dates | Notes |
|---|---|---|---|---|---|---|---|---|---|
| New Zealand LiDAR 1m DEM (national mosaic) | Toitū Te Whenua LINZ (host, licensor, processor, producer) | `https://nz-elevation.s3-ap-southeast-2.amazonaws.com/new-zealand/new-zealand/dem_1m/2193/collection.json` (STAC id `01JE4ZZWAG19KPKRHYJJP02HC9`) [probe] | 424 Topo50 sheets (24 x 36 km); valid data 233,063 km2 = 84.8 % of the land the tiles route [repo] | 1 m; float32 LERC, `MAX_Z_ERROR` 0.001 m at 1 m but **0.1 m on overviews** [repo]. No point density or vertical accuracy in the STAC (only in LINZ survey reports) | EPSG:2193 NZTM2000; NZVD2016 | COG, 512 x 512 blocks, public S3 `ap-southeast-2`, anonymous HTTPS range reads; STAC 1.0.0; `capture-dates.geojson` and `capture-area.geojson` assets [probe] | `CC-BY-4.0` [probe]; site credit "Elevation © Toitū Te Whenua LINZ, CC BY 4.0" (`web/core/credits.js`, `docs/data-sources.md`) | Temporal 2008-04-30 to 2026-05-02; collection updated 2026-09-17; `linz:lifecycle` ongoing [probe] | 377 GB in total (median 1.0 GB, max 1.7 GB per sheet) = 1.6 bytes per valid cell [repo] |
| Per-survey LiDAR DEM collections | LINZ (producers vary: regional councils, vendors) | `s3://nz-elevation/<region>/<survey>/dem_1m/2193/` | 109 `dem_1m` collections in the catalog [probe]; 82 feed the mosaic, 26 do not (211 km2 of ground nothing else covers) [repo] | 1 m | EPSG:2193; NZVD2016 | as above | CC BY 4.0 | 2008-2026 | Three 2026 surveys are newer than the mosaic under them (Marlborough draft, Hicks Bay, Waioweka gorge); not read (decision: mosaic only) |
| LiDAR DSM collections | LINZ | `s3://nz-elevation/<region>/<survey>/dsm_1m/2193/` | 106 collections [probe] | 1 m | EPSG:2193; NZVD2016 | COG + STAC | CC BY 4.0 | | Trees and buildings: canopy only, never routing; not read (decision 5 of `docs/lidar-extraction-spec.md`) |
| New Zealand Contour-Interpolated 8m DEM | Geographx (producer); LINZ (host, licensor, processor) | `https://nz-elevation.s3-ap-southeast-2.amazonaws.com/new-zealand/new-zealand-contour/dem_8m/2193/collection.json` [probe] | Whole country, 449 items [probe]; land only (no sea: used as the land mask) | 8 m, from 20 m contours. Its own description: "Suitable for cartographic visualisation purposes only. Not suitable for terrain analysis." [probe] | EPSG:2193 | COG + STAC | `CC-BY-4.0` [probe]; credit "8 m DEM by Geographx from LINZ Topo50 contours; © Toitū Te Whenua LINZ" | 2011 (temporal 2011-12-31) [probe] | Lakes at whole metres (Rotorua 282.0 vs LiDAR 279.5 m) |
| Hillshades | LINZ | `.../dem-hillshade*_1m`, `.../dem-hillshade_8m` | national | 1 m, 8 m | EPSG:2193 | COG | CC BY 4.0 | | viewer basemap option |
| LINZ Data Service layers (e.g. BoP DEM layer 105690) | LINZ | `https://data.linz.govt.nz` | per survey | 1 m | EPSG:2193 | WMTS / export; **needs an LDS API key** | CC BY 4.0 | | Not needed: S3 has everything |
| OpenTopography mirrors | OpenTopography | e.g. Northland 2018-2020, DOI 10.5069/G9BR8QDQ | some surveys | point clouds + DEM | | portal | CC BY 4.0 | | Point clouds; survey reports [UNVERIFIED: not opened] |

## 3. What the pipeline consumes

| Item | Type / unit | Resolution | Where in code |
|---|---|---|---|
| Bare-earth elevation | float32 m, NZVD2016, full precision (mm) | read at 1 m, never from overviews | `lidarpipe.stream` (`src/river_finder/lidarpipe.py:314`), `lidarpipe.agg2_into` (`:158`) |
| Routing DEM | 2 m block mean of the 1 m cells | 2 m (`nz1m.CELL`, `src/river_finder/nz1m.py:55`) | `lidarpipe.route_lean` (`lidarpipe.py:797`; same receivers as `routing.route`, `src/river_finder/routing.py:470`) |
| Water code per 2 m cell | uint8: valid, hydro-flattened and planar counts of its four 1 m cells | 1 m -> 2 m | `lidarpipe.water_flags` (`lidarpipe.py:102`): flattened = all 8 neighbours within 2 mm; planar = both Laplacians < 1 cm |
| Fallback DEM | float32 m, same datum | 8 m, bilinear to 2 m, seam-corrected | `nz.DEM_8M` (`src/river_finder/nz.py:50`), `nz1m.fetch_dem8` (`nz1m.py:260`), `nz1m.seam_fill` (`nz1m.py:907`), `lidarpipe.seam_correct` (`lidarpipe.py:1141`) |
| Land mask | 8 m DEM has data on land only | 8 m | `nz1m._mask_sea` (`nz1m.py:331`), `lidarpipe.fill_lakes(land=...)` (`lidarpipe.py:1094`) |
| Lake levels | one LiDAR water level per lake, national table | 10 m polygons | `nz1m.fill_holes` (`nz1m.py:748`), `nz1mlakes.py`, `docs/nz1m-merge.md` |
| Survey footprints + capture dates | polygons, start/end dates, producer, licensor | | `lidar.fetch` (`src/river_finder/lidar.py:105`), `lidar.mosaic_sources` (`:94`), `lidar.survey_record` (`:73`) |
| Long profiles | lowest 1 m cell within 2 m of each 1 m station | 1 m | `nz1m.PROF_RAD` (`nz1m.py:68`), `lidarpipe.profile_steps` (`lidarpipe.py:1290`) |
| Cross-sections | 1 m within +-150 m, 2 m to +-500 m, every 25 m on reaches >= 1 km2 | 1 m / 2 m | `xsec1m.U` (`src/river_finder/xsec1m.py:92`), `nz1m.SEC_READ_M` (`nz1m.py:66`) |
| Gorge depth, HAND, valley width | 150 m max of the 10 m block max; HAND at 1, 2, 5, 10, 20 m | 2 m | `nz1m.GORGE_M`, `nz1m.HAND_TH` (`nz1m.py:70-71`) |
| Tile grid | 32 km core + 3 km halo on the NZTM grid origin | | `lidarspec.TILE_M/HALO_M` (`src/river_finder/lidarspec.py:558-559`), `nz.X0, nz.Y0` (`nz.py:48`) |
| Datum-dependent thresholds | sea below 10 m outside land; tidal water below 1 m | | `nz1m.SEA_MAX_Z`, `nz1m.TIDAL_MAX_M` (`nz1m.py:74-75`) |

The CRS is hard-coded: "2193" appears 103 times in about 25 modules of `src/river_finder/` (2026-11-29 grep).
Porting means a configurable CRS, grid origin and datum thresholds.

## 4. Per-reach terrain fields produced (from `docs/lidar-extraction-spec.md`)

`dem_source` (`lidar` / `mixed` / `8m` / `lake`), `lidar_share`, `dem_res_m`, `seam_dist_m`, `lake`, `lake_share`,
`water_flat_share`, `water_planar_share`, `lidar_survey`, `lidar_year`, `lidar_year_start`, `catch_lidar_share`;
profile fields (`z_top`, `z_bot`, `gradient_m_per_km`, `steepest_50/100/200m_m_per_km`, `steep50_water`,
`longest_flat_m`); steps (`steps_n`, `drops_n`, `falls1m_n`, `step_max_m`, `risers_n`); valley (`gorge_depth_m`,
`valley_width_m`, `hand_w*_m`); 119 `x1_*` section summaries (keep list: `x1_w10`, `x1_w20`, `x1_wall`, `x1_vf`,
`x1_b`, `x1_ffbf`, `x1_bank`, `x1_steep`, `x1_rough`, `x1_dropconc`). Raw stores: 1 m profiles (830 B/km), sections
(~620 B each), steps (15 B each).

## 5. Coverage and capture years [repo: `docs/lidar-coverage.md`, STAC of 2026-11-26]

- 84.8 % of routed land, 85.6 % of reach km, 88.0 % of guide-section km under the mosaic. 12 of 16 guide regions
  97-100 % covered. Gaps: Otago (31 %), Southland (63 %: Fiordland, Stewart Island), Wanganui (73 %), Manawatu (80 %),
  and the interiors of large lakes (no data beyond the flight lines).
- 337 guide sections placed: 288 fully under LiDAR, 16 partly, 33 not at all (mostly Queenstown Lakes and Fiordland).
- Flight years 2008-2026; 61 % of covered reach km flown 2023-2026, 31 % 2020-2022. Regional surveys took up to five
  years (Canterbury 2020-05 to 2025-03). Hawke's Bay and Gisborne were re-flown after Cyclone Gabrielle (2023).
- Per-reach `source_flag`: 944,408 `lidar`, 2,245 `mixed`, 158,141 `8m` (8 m network of 2026-11).

## 6. Processing chain on terrain (per 32 km tile, `docs/nz1m-tile-job.md`)

1. Stream the box's 1 m mosaic at full resolution (2048 x 2048 windows on the 512 block grid, 32 threads, 69-82 M
   cells/s, ~20 s per 38 km box) into the 2 m block mean and the water code. The 8 m DEM is read at the same time.
2. Sea: surveyed water outside the 8 m DEM's land and below 10 m becomes no data. Lakes: a no-data hole is a lake when
   half its rim is hydro-flattened, one rim level (2 cm) holds 40 % of it and it is at least half land; filled flat at
   that level (national lake table wins). Holes below 1 m are tidal: sea.
3. Fallback: other land holes take the 8 m DEM, corrected by the seam rule with the 25 m edge blend.
4. Route at 2 m (Priority-Flood with FIFO pits, D8, Barnes 2014b flats, Kahn accumulation; fill only, no breaching).
5. 2 m pass (local catchments, HAND, gorge depth, seam distance); 1 m re-read along the reaches (71-82 % of the box)
   for profiles, steps and sections. Nothing at 1 m or 2 m reaches the disk.
6. Cost: ~6 min, 7.5 GB peak, ~50 MB kept per tile; 378 tiles, ~26 h for the country on 4 cores / 15 GB; kept outputs
   ~11-12 GB; national merge 135 s, 4.1 GB (`docs/nz1m-merge.md`).

## 7. Gotchas and lessons (what broke, and the fix)

| # | Gotcha | Evidence | Fix in NZ | Ref |
|---|---|---|---|---|
| 1 | An item's bbox is not proof of data | Of 424 sheets, 143 > 98 % covered, 25 < 2 % | Use the mosaic's `capture-dates.geojson` footprints (disjoint, nodata excluded) as the coverage layer | `lidar.py` docstring, `docs/lidar-coverage.md` |
| 2 | COG overviews are lossy | LERC 0.1 m on overviews: the 4 m overview is terraced (67 % of cells equal to a neighbour on the Waimakariri bed vs 0.1 % for true means); flats in the old 5 m reference DEMs (rf-a33) | Read full resolution only and aggregate yourself | `stac.hybrid_mosaic` (`stac.py:102`) was the culprit |
| 3 | Reads are latency bound | 2-4 M cells/s with 1-8 threads; 60-80 M cells/s with 24-32 threads; one read hung 115 s | Block-aligned windows, 32 threads, aggregation in the reader threads (numba `nogil`), 60 s timeout + retry | `lidarpipe.py:279`, `docs/lidar-pipeline.md` |
| 4 | Water is a surface, never a bed | Lakes flattened to one value; BoP rivers flattened in stepped treads (Wairoa 41-62 % of stations); West Coast braids interpolated (41-57 % planar) | Water flags per station; gradients over 100-200 m; riser rule for steps between treads; `water_*_share` per reach | `docs/lidar-coverage.md`, `docs/nz1m-tile-job.md` |
| 5 | Lake interiors are no data | Lakes Taupo, Rotorua, Pukaki, Te Waihora: flattened shore band, no data beyond the flight lines | Fill flat at the LiDAR rim level, not from the 8 m DEM: Rotorua 6 shore cells with a > 0.5 m step vs 17,636 with the 8 m fill (2.5 m step) | `lidarpipe.fill_lakes`, `nz1m.fill_holes` |
| 6 | Lakes split by tiles get two levels | Taupo and Te Anau are wider than a tile box | National lake table (838 lakes: 633 flat, 193 tidal, 12 holes), survey windows before the tiles, re-run list | `nz1mlakes.py`, `docs/nz1m-merge.md` |
| 7 | Surveyed sea is not an outlet | BoP survey has Tauranga Harbour flattened at -0.8 m: 19 reaches ran across it | Water outside the 8 m DEM's land and below 10 m becomes no data | `nz1m._mask_sea` |
| 8 | Seams with the fallback make fake falls | 8 m minus LiDAR at the seam: median |offset| 2.8 m, p90 6.3 m; hard switch steps on channels 5.7 / 14.7 m (p50 / p90) | Gaussian seam correction + 25 m edge blend: 0.16 / 0.77 m | `lidarpipe.seam_correct`, `nz1m.seam_fill` |
| 9 | Fallback fitted per tile disagrees across tiles | Pomahaka (1,270 km2): one tile puts the valley 5-10 m higher than the next, a cycle in the merge | Open: fit the fallback the same way in both tiles (rf-lxa.14) | `docs/nz1m-merge.md` |
| 10 | The contour DEM is bad in mountains | Gorge floors up to ~20 m too high (Kaituna: line on the rim ~19 m above the channel); flat floors between 20 m contours (9.3 % zero-gradient reach length vs 3.4 % on LiDAR); lines 5-250 m off the river; "steepest 50 m" 2-7x off | LiDAR wherever it exists; flag `dem_source = 8m`; card v5 can stratify | `docs/lidar-pipeline.md` |
| 11 | Burning mapped river lines into LiDAR hurts | 1-3 m LINZ burn moves lines off the 1 m channel (1.6 -> 3.0 m median) and doubles the share above it | No burn: LiDAR geometry, LINZ names only | `lidarpipe.burn` kept for tests; rf-3ri.7 |
| 12 | D8 paths are long and staircase | 1 m D8 path 15-29 % longer than 8 m lines (~8 % staircase) | Lengths from a 20 m moving average; 3-6 cell links take their cell length (rf-lxa.12) | `lidarpipe.smooth_distance` |
| 13 | Falls are smoothed | Tutea Falls (7 m) is a 5.2 m drop over ~35 m (< 0.8 m in any 4 m): no step; 1 m is the smallest step resolved | Keep `steepest_50m` as well as steps | `docs/nz1m-tile-job.md` |
| 14 | Braided beds: the lowest braid takes the flow | LiDAR channel ~100 m from LINZ centre lines on big rivers | Accept; lines on the wetted braid | `docs/lidar-pipeline.md` |
| 15 | Per-tile areas are wrong near edges | REC2 inflows off by 1-2 % on 5 % of big rivers; 183 truncated reaches with 32 km tiles | Network accumulation of local areas after a same-cell stitch; lakes as nodes | `docs/nz1m-merge.md` |
| 16 | Survey metadata is thin | STAC has no point density or vertical accuracy | Not solved: only in LINZ survey reports | `lidar.py` docstring |
| 17 | Post-event re-flights change channels | Hawke's Bay, Gisborne after Gabrielle | Carry `lidar_year`; the month is not carried | `docs/lidar-extraction-spec.md` gaps |
| 18 | Guide put-ins cannot validate line position | Every variant is 52-81 m (median) from guide put-ins (road ends, bridges, rounded) | Validate lines against the 1 m channel and aerial photos | `docs/lidar-pipeline.md` |
| 19 | Embankments and culverts | Plan: least-cost breaching on LiDAR (`docs/flow-routing-algorithms.md`); not implemented (no breach code in `src/`, 2026-11-29 grep) | Fill only; acceptable in steep terrain, unmeasured on lowland drains | open |
| 20 | Memory | 2 m on a 38 km box peaks at 7.5 GB; arrays freed late | `nz1m.trim` (gc + `malloc_trim`) | `docs/nz1m-tile-job.md` |

## 8. Resolution findings that transfer (all [repo], `docs/lidar-pipeline.md`, `docs/cross-sections-1m.md`)

| Use | Finding |
|---|---|
| Routing (line position) | Data beat cell size: LiDAR at 8 m is 2.1 / 7.6 m (p50 / p90) from the 1 m channel against 11.1 / 70.5 m for the contour DEM at 8 m; 5 m 1.5 / 6.3 m; 2 m 0.7 / 4.4 m |
| Routing (catchment area vs REC2) | LiDAR adds ~5 points within 10 %; 5 m = 2 m = 1 m after that |
| Long profiles | 5 m line sampled at 1 m: drops, gradients and steepest 100-200 m within ~5 % of 1 m routing; 8 m contour profiles 3-12 % too steep, steepest 50 m 2-7x |
| Steps | Smallest step resolved ~1 m (2 m lowest-cell window spreads a face over ~4 m) |
| Cross-sections | 8 m sections 1.1-1.9x too wide; low stages rank poorly at 8 m (width at 1 m stage: rho 0.56 with 1 m); 10-20 m stages rank alike (rho 0.89-0.93). The 1 m channel-shape features add +0.0086 style-matched AUC over terrain (10/10 repeats) |

## 9. Open questions (NZ, for the owner)

1. Read the 2026 surveys newer than the mosaic (Marlborough, Hicks Bay, Waioweka gorge) on the next rebuild?
2. Fit the 8 m fallback consistently across tiles (rf-lxa.14), or replace it in Otago / Southland with a better
   bare-earth source (none known nationally) when LINZ flies the gaps?
3. Read the 1 m DSM for canopy fields (logjam and tree hazard) in a second pass?
4. Fetch survey reports (point density, vertical accuracy) to carry per survey?
5. Implement breaching for embankments before porting to lowland-heavy countries?

## 10. Sources (accessed 2026-11-29)

- LINZ STAC, 1 m mosaic collection: <https://nz-elevation.s3-ap-southeast-2.amazonaws.com/new-zealand/new-zealand/dem_1m/2193/collection.json> [probe]
- LINZ STAC, 8 m contour DEM: <https://nz-elevation.s3-ap-southeast-2.amazonaws.com/new-zealand/new-zealand-contour/dem_8m/2193/collection.json> [probe]
- LINZ STAC root catalog: <https://nz-elevation.s3-ap-southeast-2.amazonaws.com/catalog.json> [probe: 109 `dem_1m`, 106 `dsm_1m` children]
- LINZ elevation docs: <https://github.com/linz/elevation>, <https://registry.opendata.aws/nz-elevation/> [UNVERIFIED: not opened this session]
- Repository: `docs/lidar-coverage.md`, `docs/lidar-pipeline.md`, `docs/nz1m-tile-job.md`, `docs/nz1m-merge.md`,
  `docs/lidar-extraction-spec.md`, `docs/cross-sections-1m.md`, `docs/flow-routing-algorithms.md`,
  `docs/data-sources.md`, `.beads/memories.jsonl` (`dem-sources`, `lidar-rebuild-decisions`, `live-build-1m`).
