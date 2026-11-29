# New-region playbook, axis 01: Terrain (DEMs and LiDAR)

A country-neutral checklist for the terrain input of river-finder, grounded in what the New Zealand build needed,
with findings for three pilot countries. The country files hold the detail:
[New Zealand (reference)](countries/new-zealand/01-terrain.md) ·
[Australia](countries/australia/01-terrain.md) · [Germany](countries/germany/01-terrain.md) ·
[Czechia](countries/czechia/01-terrain.md).

Researched 2026-11-29. Nothing here is implemented.

**Method and limits.** The NZ baseline comes from the repository docs and code (`file:line` references are to
2026-11-29 `main`). External facts were checked three ways:

- **[probe]**: read directly in this session: public S3 listings, COG headers, STAC JSON, licence PDFs.
- **[search]**: search-engine extracts of the named primary page. The session's network allowlist blocked almost
  every provider site, so pages could not be opened.
- **[UNVERIFIED]**: prior knowledge (training data to mid-2026) or secondary sources. The reason is given each time.

The shared web-search budget ran out after the global sources and most of Australia. **Germany and Czechia are
therefore mostly [UNVERIFIED]**; their files list the exact checks and the hosts to allow.

## Summary

1. **What matters most is bare-earth LiDAR, not cell size.** In NZ, LiDAR resampled to 8 m put channel lines 2.1 m
   (median) from the 1 m channel, against 11.1 m for the 8 m contour DEM at the same 8 m. Catchment areas gained 5
   points (within 10 % of REC2) from LiDAR and nothing from resolution beyond 8 m. The 1 m data matter for profiles,
   steps and channel-shape sections: +0.0086 style-matched AUC over terrain-only, 10 of 10 repeats.
2. **NZ is an easy case**: one national 1 m mosaic, CC BY 4.0, COG + STAC on anonymous S3, one datum, survey
   footprints with dates, newest survey chosen per place. It streams at 60-80 M cells/s, and nothing at 1 m ever
   touches the disk. None of the three pilots offers that: Australia orders zip files through ELVIS; Germany has 16
   Länder portals; Czechia delivers points (DMR 5G) that must be gridded. **Every new country
   needs a download, convert and cache stage** (about 1.6 MB per km2 as 1 m LERC COG, i.e. ~0.6 TB for Germany,
   ~0.13 TB for Czechia).
3. **The NZ water and lake logic is calibrated to LINZ's survey conventions**: hydro-flattened water with mm
   precision, lake interiors as no-data holes, a land-only 8 m DEM as the sea mask. In other sources it will
   misfire: cm-rounded XYZ heights look "flattened", TIN-gridded points look "planar", reservoirs are sloping
   surfaces. Recalibrate `lidarpipe.water_flags` and the lake-hole rules per source, or take water from mapped
   polygons (axis 02).
4. **Global DEMs are DSMs, or bare-earth ones under restrictive licences.** Copernicus GLO-30 is free with
   attribution (licence verified on S3) but is an X-band DSM (tree height in forested gorges). FABDEM, FathomDEM and
   MERIT carry non-commercial and/or share-alike terms that would bind the published reach data. Australia's 1"
   DEM-H (CC BY 4.0, hydro-enforced, one COG on S3) is the best continental fallback seen. The Copernicus EEA-10 is
   closed to a private project.
5. **Porting is also code work.** NZTM (EPSG:2193) appears 103 times in ~25 modules. The tile grid origin, the
   NZVD2016 thresholds (`SEA_MAX_Z` 10 m, `TIDAL_MAX_M` 1 m), the 8 m fallback as land mask and the STAC reader are
   all NZ-specific. Germany spans two UTM zones; Australia has 8 MGA zones and two AHDs (mainland and Tasmania).
6. **Licences are heterogeneous.** Australia mixes CC BY 4.0, CC BY 3.0 AU, "not specified", CC BY-NC (Victoria,
   secondary source), paid (Queensland LiDAR under 3 years old, WA) and on-request (Hydro Tasmania). The German
   Länder are expected to be open under Datenlizenz Deutschland or CC BY 4.0, driven by the EU high-value-dataset
   rules (applying since June 2024) [search for the rules; UNVERIFIED per Land]. Czechia is expected to be CC BY 4.0
   since 2023-07-01 [UNVERIFIED].

## 1. What river-finder needs from this axis

### 1.1 Requirements

| # | Need | Type / unit | Minimum | Preferred | Why | NZ code |
|---|---|---|---|---|---|---|
| R1 | **Bare-earth DTM** (ground-classified LiDAR), never a DSM, for routing | float32, m | LiDAR-derived at <= 8 m | 1 m native | Lines in the channel, correct gorge floors, true flats | `lidarpipe.route_lean` (`src/river_finder/lidarpipe.py:797`); `routing.route` (`src/river_finder/routing.py:470`) |
| R2 | **Full precision** of the 1 m heights | <= 1 cm quantisation | 1 cm | 1 mm (LINZ LERC `MAX_Z_ERROR` 0.001) | Water flags (2 mm, 1 cm thresholds), 1 m steps, flats; NZ's 0.1 m overviews terraced the beds | `lidarpipe.water_flags` (`lidarpipe.py:102`) |
| R3 | Routing grid | m | 5 m block mean | 2 m block mean of the 1 m cells | 2 m: lines 0.7 / 4.4 m (p50 / p90) from the 1 m channel; 5 m: 1.5 / 6.3 m | `nz1m.CELL` (`src/river_finder/nz1m.py:55`), `lidarpipe.agg2_into` (`:158`) |
| R4 | Long profiles | m, per 1 m station | 5 m DEM sampled at 1 m | 1 m: lowest cell within 2 m of each station | Gradients and steepest 100-200 m within ~5 % of 1 m routing; steps of 1 m or more | `nz1m.PROF_RAD` (`nz1m.py:68`), `lidarpipe.profile_steps` (`lidarpipe.py:1290`) |
| R5 | Cross-sections | m | 1 m within +-150 m, 2 m to +-500 m | same | Channel shape (`x1_b`, `x1_ffbf`, `x1_bank`, `x1_steep`) needs 1 m; valley (`x1_w10`, `x1_w20`, `x1_wall`) is fine at 2-8 m | `xsec1m.U` (`src/river_finder/xsec1m.py:92`), `nz1m.SEC_READ_M` (`nz1m.py:66`) |
| R6 | Gorge depth, HAND, valley width | m | 8 m | 2 m | `gorge_depth_m`, `valley_width_m`, `hand_w*_m` | `nz1m.GORGE_M`, `HAND_TH` (`nz1m.py:70-71`) |
| R7 | **Coverage footprints per survey**, with flight start and end dates | polygons, dates | survey polygons | disjoint "which survey supplies each place" polygons (LINZ `capture-dates.geojson`) | `lidar_share`, `lidar_survey`, `lidar_year`, `dem_source`, `catch_lidar_share` | `lidar.fetch` (`src/river_finder/lidar.py:105`), `lidar.mosaic_sources` (`:94`), `lidar.source_flag` (`:459`) |
| R8 | **Full-coverage fallback DEM** in the same CRS and datum | float32, m | <= 30 m, bare earth | <= 10 m, bare earth | 15 % of NZ land; seam-corrected | `nz.DEM_8M` (`src/river_finder/nz.py:50`), `nz1m.fetch_dem8` (`nz1m.py:260`), `nz1m.seam_fill` (`:907`), `lidarpipe.seam_correct` (`lidarpipe.py:1141`) |
| R9 | **Land / sea mask** | raster or polygon | coastline | land-only DEM | Surveyed harbours are flattened data, not an outlet; lakes vs sea | `nz1m._mask_sea` (`nz1m.py:331`), `lidarpipe.fill_lakes(land=)` (`lidarpipe.py:1094`) |
| R10 | **Water-surface signature** (hydro-flattened, interpolated, void) or water polygons | flags | water polygons | documented survey convention | Lake fill at one level, riser rule, `water_*_share`, gradient reliability | `nz1m.fill_holes` (`nz1m.py:748`), `nz1mlakes.py` |
| R11 | One **projected, conformal, metric CRS** per build, and a tile grid | EPSG | one per country | one national grid | Distances, gradients, stitching on the same cell | `nz.X0, nz.Y0` (`nz.py:48`), `lidarspec.TILE_M/HALO_M` (`src/river_finder/lidarspec.py:558-559`) |
| R12 | **Physical heights** (orthometric or normal) in one datum | m | documented geoid grid | one national datum | `z_top`, `z_bot`; sea / tidal thresholds; seams | `nz1m.SEA_MAX_Z`, `TIDAL_MAX_M` (`nz1m.py:74-75`) |
| R13 | **Range-readable tiled source** | COG + index | bulk files + a tile index | COG + STAC on anonymous object storage | 32 threads, 60-80 M cells/s, nothing at 1 m on disk | `stac.BASE`, `GDAL_ENV` (`src/river_finder/stac.py:15-26`), `lidarpipe.stream` (`lidarpipe.py:314`), `lidarpipe.mosaic_sheets` (`:378`) |
| R14 | Licence allowing **public display and redistribution of derived data** | text | attribution licence | CC BY 4.0 or less restrictive | The site publishes reach lines, profiles, steps and scores | `web/core/credits.js` |
| R15 | Survey quality: point density, vertical accuracy, leaf-on / leaf-off | metadata | not needed to run | per survey | QA; trust in steps and sections under canopy | not in the LINZ STAC (`lidar.py` docstring) |
| R16 | DSM (optional) | float32, m | | 1 m | Canopy and logjam fields (not read in NZ: decision 5, `docs/lidar-extraction-spec.md`) | none |

### 1.2 Resolution needed per use (NZ measurements; `docs/lidar-pipeline.md`, `docs/cross-sections-1m.md`)

| Use | 1 m | 2 m | 5 m | 8 m LiDAR | 8 m contour | 30 m global DSM |
|---|---|---|---|---|---|---|
| (a) Routing: line to the 1 m channel, p50 / p90 | reference | 0.7 / 4.4 m | 1.5 / 6.3 m | 2.1 / 7.6 m | 11.1 / 70.5 m | not measured; expected tens of metres in gorges [UNVERIFIED] |
| (a) Catchment area within 10 % of REC2 (reaches >= 5 km2) | 84 % (sub-area) | 82 % | 67 % (tile) | 67 % | 62 % | not measured |
| (a) Zero-gradient reach length (a33 test) | 0.9 % | 1.1 % | 3.4 % | 3.6 % | 9.3 % | not measured |
| (b) Sections: low-stage widths (1-2 m stages) | reference | n/a (sections read 1 m) | | rho 0.56-0.69 with 1 m, 1.1-1.9x too wide | | unusable [UNVERIFIED] |
| (b) Sections: valley stages (10-20 m) | | used for 152-500 m | | rho 0.89-0.93 | | coarse only |
| (c) Profiles: gradient and steepest 100-200 m | reference | within ~5 % | within ~5 % (sampled on 1 m) | | 3-12 % too steep; steepest 50 m 2-7x off | expected worse [UNVERIFIED] |
| (c) Steps (falls, drops) | >= 1 m resolved (2 m window spreads a face over ~4 m); Tutea Falls (7 m) seen as 5.2 m over 35 m, not a step | | | | | none |

The 1 m and 2 m area and zero-gradient values come from the 20 x 21 km benchmark sub-area; the 5 m and 8 m values
come from the whole 64 km benchmark tile (x05y07). Compare within a column, not across the two samples.

**Rule of thumb for a new region**: LiDAR-derived at 5-8 m gives the network, areas and gradients. Only 1 m (with mm
precision) gives steps, channel shape and the `x1_*` keep list. Global 30 m DSMs give big-river catchment areas and
km-scale gradients outside forest, at best (not measured in NZ).

### 1.3 Volume and cost per km2

| Item | Per km2 | Source |
|---|---:|---|
| 1 m DEM as LERC (1 mm) float32 COG | **~1.6 MB** (377 GB / 233,063 km2) | LINZ mosaic [repo] |
| 1 m DEM as XYZ ASCII | ~28 MB raw (~6-9 MB zipped) | estimate [UNVERIFIED] |
| LAZ point cloud at ~10 points per m2 | ~30-60 MB | estimate (3-6 bytes per point) [UNVERIFIED] |
| 1" (~30 m) DSM COG, deflate | ~3.7 KB (29 MB per 1 x 1 deg tile at 50 N) | Copernicus GLO-30 [probe] |
| river-finder kept outputs (sections, profiles, rasters, lines) | ~45 KB (11-12 GB / 258,000 km2) | NZ [repo] |
| Compute on 4 cores / 15 GB | ~6 min per 1,000 km2 of LiDAR land (26 h for NZ) | NZ [repo] |
| Read rate | 60-80 M cells/s with 32 threads from same-region S3 | NZ [repo] |

Implied 1 m storage after conversion to COG: Germany (357,600 km2) ~0.57 TB; Czechia (78,871 km2) ~0.13 TB;
Tasmania (68,400 km2) ~0.11 TB; Victoria's LiDAR area (~60 % of 227,400 km2) ~0.22 TB.

## 2. NZ baseline and lessons

**What NZ uses** (detail in the [NZ file](countries/new-zealand/01-terrain.md)): the LINZ national LiDAR 1 m DEM
mosaic `s3://nz-elevation/new-zealand/new-zealand/dem_1m/2193/`. It has 424 Topo50 COG sheets and 377 GB; it is
CC-BY-4.0, temporal 2008-04-30 to 2026-05-02, updated 2026-09-17 [probe]. It covers 84.8 % of the land and 88 % of
guide-section km. The fallback is the LINZ 8 m contour DEM (Geographx, 2011). Its own STAC description says
"Suitable for cartographic visualisation purposes only. Not suitable for terrain analysis." [probe]. Everything is
EPSG:2193 and NZVD2016. The pipeline reads the 1 m mosaic at full resolution into a 2 m block mean and a per-cell
water code. It masks the surveyed sea, fills lake holes at the LiDAR rim level from a national lake table, and fills
land gaps from the 8 m DEM with a seam correction. It routes at 2 m (Priority-Flood with FIFO pits, D8, Barnes
2014b flats, Kahn accumulation, fill only), then re-reads the 1 m data along the reaches for profiles, steps and
sections. Per 32 km tile: ~6 min, 7.5 GB, ~50 MB kept. 378 tiles, ~26 h.

| # | What broke or surprised | Number | Fix or status | Reference |
|---|---|---|---|---|
| L1 | An item's bbox is not proof of data | 25 of 424 sheets under 2 % covered | Survey footprints (`capture-dates.geojson`) as the coverage layer | `lidar.py` docstring |
| L2 | Lossy overviews | 0.1 m LERC on overviews: terraced beds, flats (rf-a33) | Full resolution only | `stac.hybrid_mosaic` (`stac.py:102`) read overviews |
| L3 | Latency-bound reads; a hung read | 2-4 M cells/s at 1-8 threads; one 115 s hang | 32 threads, block-aligned, 60 s timeout + retry | `lidarpipe.py:279` |
| L4 | Water is a surface, never a bed | Wairoa 41-62 % of stations flattened; West Coast braids 41-57 % planar | Water flags per station; gradients over 100-200 m; riser rule | `docs/lidar-coverage.md` |
| L5 | Lake interiors are no data | Rotorua 62 km2 hole | Fill at the rim level: 6 bad shore cells vs 17,636 with the 8 m fill | `lidarpipe.fill_lakes` (`lidarpipe.py:1094`) |
| L6 | Lakes cross tiles | Taupo, Te Anau wider than a box | National lake table (838 lakes), pre-pass windows | `nz1mlakes.py` |
| L7 | Surveyed harbour blocks the outlet | Tauranga Harbour flattened at -0.8 m | Water outside the land mask and below 10 m becomes sea | `nz1m._mask_sea` (`nz1m.py:331`) |
| L8 | Seams with the fallback | 8 m minus LiDAR median abs 2.8 m, p90 6.3 m; hard switch 5.7 / 14.7 m steps on channels | Gaussian correction + 25 m edge blend: 0.16 / 0.77 m | `lidarpipe.seam_correct` (`lidarpipe.py:1141`) |
| L9 | Fallback fitted per tile | Pomahaka: 5-10 m difference between tiles, a cycle | Open (rf-lxa.14) | `docs/nz1m-merge.md` |
| L10 | Contour DEM in mountains | Gorge floors ~20 m too high; 2.1 km flat stretches; lines 5-250 m off | LiDAR; `dem_source` flag | `docs/lidar-pipeline.md` |
| L11 | Burning mapped streams into LiDAR hurts | Lines off the channel 1.6 -> 3.0 m | No burn; mapped lines for names only | rf-3ri.7 |
| L12 | D8 paths too long | +15-29 % vs 8 m lines (~8 % staircase) | 20 m moving average; short links take their cell length | `lidarpipe.smooth_distance` |
| L13 | Falls are smoothed | Tutea Falls not a step | Keep `steepest_50m` beside steps | `docs/nz1m-tile-job.md` |
| L14 | Tile-edge areas | REC2 inflows 1-2 % off on 5 % of big rivers | Network accumulation, same-cell stitch | `nz1mmerge.py` |
| L15 | Thin metadata | No density or accuracy in the STAC | Not solved | `lidar.py` |
| L16 | Re-flights after floods | Hawke's Bay, Gisborne after Gabrielle | `lidar_year` (no month) | `docs/lidar-extraction-spec.md` |
| L17 | Embankments and culverts | Breaching planned (`docs/flow-routing-algorithms.md`), never built (no breach code in `src/`) | Open | |
| L18 | NZ constants | EPSG:2193 103 times; NZVD thresholds; 8 m DEM as land mask; tile origin | Make them configurable before any port | grep 2026-11-29 |

## 3. Evaluation criteria for a new region

### 3.1 Checklist

| Criterion | Must-have | Nice-to-have | Red flag |
|---|---|---|---|
| Surface type | Bare-earth DTM from ground-classified LiDAR on the whitewater terrain | DSM too (canopy) | DSM or photogrammetric surface only; "visualisation only" products (as NZ's 8 m DEM says of itself) |
| Coverage | >= 80 % of guide-section km and >= 70 % of upland reach km (>= 2 km2) under <= 2 m LiDAR (NZ: 88 % and 85 %) | 100 %; LiDAR footprints in a machine-readable index | < 50 % of guide km: 1 m features exist for too few labels to train on (scan-only region) |
| Resolution | <= 1 m native for steps and sections; <= 5 m LiDAR-derived for routing and profiles | 0.5 m | > 8 m only: no steps, no channel shape |
| Precision | Heights stored to <= 1 cm | 1 mm (LERC 0.001) | dm or integer heights; only lossy overviews, WMS or WCS rendering |
| Accuracy and density | RMSEz <= ~0.15-0.2 m in open terrain; >= ~1 ground point per m2 under canopy [UNVERIFIED thresholds: typical ALS specifications] | >= 4 points per m2, leaf-off | Undocumented; < 0.5 ground points per m2 in forest (gorge floors interpolated) |
| Survey metadata | Survey polygons with flight dates | Per-survey density and accuracy reports; "newest survey per place" mosaic | No dates; mixed surveys with no footprint |
| Age | Flown after the last channel-changing flood, or flagged | Re-flown after events | > 10-15 years old in flood-active mountains |
| Datum | One physical height system, or published geoid / transformation grids | One national datum for all surveys | Mixed epochs with dm-to-m differences and no documented transform |
| CRS | Published EPSG codes | One conformal projected CRS for the region | Several zones within a catchment; unknown axis order |
| Water | Water polygons, or a documented water convention (flattened, interpolated, void) | Hydro-flattened lakes and rivers with breaklines | Undocumented mix; heights over water from noise returns |
| Structures | Bridges removed | Culverts as breaklines | Bridge decks in the DTM (fake dams on every road crossing) |
| Access | Scripted bulk download with a tile index | COG + STAC on anonymous object storage near the compute | Manual per-order downloads; per-order caps < ~10 GB; low API rate limits (OpenTopography: 50 calls per day for non-academics [search]); captchas |
| Licence | Public display and redistribution of derived data with attribution (CC BY 4.0, dl-de/by-2-0, dl-de/zero-2-0, CC0) | Licence stated per survey in metadata | NC (acceptable only by owner decision: the NZ site is already NC through NIWA data), **SA / ODbL** (binds the published derived data), ND, government-only, paid per tile |
| Fallback | A full-coverage bare-earth DEM <= 30 m that can be brought to the same datum | <= 10 m, same producer | DSM only (seam steps of tens of metres in forest) |

### 3.2 Tiers and what each enables

| Tier | Terrain | Enables | Missing |
|---|---|---|---|
| 1 (NZ-like) | 1 m LiDAR, mm precision, >= 80 % of guide km | All of card v5: routing at 2 m, profiles, steps, `x1_*` sections | |
| 2 | LiDAR-derived 2-10 m, or 1 m with cm precision or sparse ground | Network, areas, gradients, valley and gorge features | Steps of 1-2 m, channel shape; water flags need recalibration |
| 3 | Global 30 m (DSM, or a bare-earth ML product) | Catchment areas of mid-sized and large rivers; km-scale gradients; a candidate pre-scan | Everything local; forested gorges are wrong; a model trained on tier 1 does not transfer (axis 10) |

### 3.3 First-week probe plan for any country

1. Find the national or regional LiDAR index (footprints, years, licence per survey). Compute the coverage of
   upland reaches and guide sections, as `lidar coverage` did (`docs/lidar-coverage.md`).
2. Probe access: list a bucket or feed; time a 1 GB read or download. Note format, tile size, CRS and datum.
3. Read 3-5 sample tiles at full resolution: a gorge, a lake, a braided or wide bed, a road crossing, a survey seam.
   Measure height quantisation, the share of cells `water_flags` calls flattened or planar, what water and lakes
   look like (flat, sloping, void), bridge decks, and the step across the seam.
4. Run the NZ tile job on one tile (`nz1m tile`, after the CRS is made configurable). Compare lines with aerial
   photos, gradients with guidebook gradients, and areas with the national river network (axis 02).
5. Classify the region into tiers and decide the fallback and the licence posture (§7).

## 4. Global and continental fallbacks

| Dataset | Provider | Type | Resolution | Coverage | Epoch | Vertical datum | Licence | Access | Status | Fit for river-finder |
|---|---|---|---|---|---|---|---|---|---|---|
| **Copernicus DEM GLO-30** | ESA / Airbus / DLR (TanDEM-X WorldDEM) | DSM (X-band) | 1" lat; longitude spacing grows with latitude (1.5" at 50-60 N: tile N50 E013 is 2400 x 3600) | Global | TanDEM-X 2011-2015, gaps filled from older DEMs [search]; releases include 2024_1 (Earth Engine) [search] | EGM2008 (EPSG:3855); horizontal WGS84-G1150 [probe: tile XML] | "Licence for the use of the Copernicus WorldDEM-30": free, worldwide, reproduction, distribution and adaptation allowed; credit "© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved"; modified data: "produced using Copernicus WorldDEM-30 ..."; plus a liability disclaimer sentence [probe: `eula_F.pdf`] | `s3://copernicus-dem-30m/` COG, deflate, overviews 2/4/8, `AREA_OR_POINT=Point`; aux layers EDM, FLM, HEM, WBM (water body mask) [probe]; CDSE (registration); the 30 m view service was restricted to authorised CCM user categories from 2026-08 [search] | [probe] | **Default global fallback** (licence-clean); DSM bias in forest; the WBM layer helps the sea and lake masks |
| Copernicus DEM GLO-90 | same | DSM | 3" | Global | same | EGM2008 | same terms (separate instance) [search] | `s3://copernicus-dem-90m/` [probe: tile header] | [probe] | Overviews only |
| Copernicus DEM EEA-10 | same | DSM | 10 m | 39 European countries | | EGM2008 | Restricted to eligible users (EU institutions, Copernicus services; EU-based public authorities since 2025-07-01) [search] | CDSE | [search] | **Not available** to this project |
| **FABDEM V1-2** | Univ. Bristol / Fathom | Bare earth (ML removal of forest and buildings from GLO-30) | 1" | 80 N - 60 S [UNVERIFIED] | GLO-30 base; V1-2 2023 [search] | EGM2008 [UNVERIFIED] | Description: CC BY-NC-SA 4.0; repository metadata: "Non-Commercial Government Licence"; commercial use via fabdem@fathom.global [search] | data.bris.ac.uk 10 x 10 deg zips [search] | [search] | Better than GLO-30 under forest, but **NC + SA**: derived data would have to be CC BY-NC-SA |
| FathomDEM v1-0 | Fathom | Bare earth (hybrid vision transformer) | 1" | Eurasia + Africa (2024-12-18), Americas (2025-02-11) [search] | | | CC BY-NC-SA 4.0 on Zenodo, records marked restricted; FathomDEM+ (with LiDAR) commercial [search] | Zenodo on request | [search] | As FABDEM; Oceania coverage not seen [UNVERIFIED] |
| GEDTM30 v1.2.0 | OpenLandMap / OpenGeoHub | Bare earth (ML ensemble) | 1" | Global | v1.2.0 2026-03-06 [search] | [UNVERIFIED] | **Conflicting**: CC BY 4.0 (data.gov) vs OpenLandMap terms with share-alike [search] | Zenodo; COG list in the Codeberg repo [search] | [search] | Candidate if the licence is CC BY; check |
| NASADEM | NASA JPL / LP DAAC | DSM (C-band, SRTM reprocessed) | 1" | 60 N - 56 S | February 2000 | EGM96 [UNVERIFIED] | US government work (public domain) per NASA catalog; OpenTopography lists CC BY 4.0 [search] | LP DAAC (Earthdata login), OpenTopography | [search] | 26 years old; open |
| SRTM GL1 | NASA / USGS | DSM | 1" | 60 N - 56 S | 2000 | EGM96 | public domain | as above | [UNVERIFIED] | Superseded by NASADEM |
| ALOS AW3D30 v4.1 | JAXA | DSM (optical stereo) | 1" | Global except Japan, Antarctica in the 4.1 tile set (19,051 tiles, April 2024) [search] | 2006-2011 | EGM96 (orthometric) [search] | Free for commercial and non-commercial use under JAXA's terms; registration implied [search] | JAXA EORC; Earth Engine | [search] | Licence-friendly DSM; second opinion to GLO-30 |
| TanDEM-X 90 m DEM | DLR | DSM | 3" | Global | 2010-2015 | ellipsoidal (WGS84) [UNVERIFIED] | Free for scientific use with registration; non-scientific via Airbus [search] | tandemx-science.dlr.de | [search] | Not needed (GLO-90 is the same source, openly licensed) |
| TanDEM-X 30 m EDEM | DLR | edited DSM + change maps | 1" | Global | | | Free for scientific and non-commercial use; commercial excluded [search] | DLR geoservice | [search] | NC |
| MERIT DEM | Yamazaki et al. (U. Tokyo) | DSM with errors removed (stripes, speckle, tree bias) | 3" | 90 N - 60 S | SRTM + AW3D | EGM96 [UNVERIFIED] | [UNVERIFIED: believed CC BY-NC 4.0 or dual like MERIT Hydro] | registration form | [UNVERIFIED] | Too coarse |
| MERIT Hydro | Yamazaki et al. | hydro-conditioned DEM, flow directions, upstream area | 3" | Global | | | **Dual: CC BY-NC 4.0 or ODbL 1.0** (ODbL: derived data must be published under ODbL); registration via a Google form [search] | U. Tokyo | [search] | Cross-check for big-river areas (axis 02) |
| SRTM-derived 1" DEM-H (Australia) | Geoscience Australia | DSM with vegetation offsets removed [UNVERIFIED], hydro-enforced | 1" | Australia | 2000 | EGM96 [UNVERIFIED] | **CC BY 4.0** [probe: README] | One 38.4 GB COG on `s3://dea-public-data/projects/elevation/ga_srtm_dem1sv1_0/` [probe] | [probe] | Best continental fallback seen |
| EU-DEM v1.1 | EEA | DSM | 25 m | EEA39 | | EVRS? [UNVERIFIED] | | | retired [UNVERIFIED] | No |
| EuroDEM | EuroGeographics | DTM | ~1:100k | Europe | | | restricted [search] | | [search] | No |
| EEA high-resolution LiDAR DTM / DSM (CIS2 881, 882, 884) | EEA / Copernicus in-situ | DTM from ground returns | high | EU27, incomplete | updated late 2025 [search] | | "Data Policy Restricted" [search] | | [search] | No |
| Continental Europe DTM from GEDI | Zenodo record 4057883 | ML DTM | 30 m | Europe | | | [UNVERIFIED] | Zenodo | [search] | Canopy still visible per its own disclaimer [search] |
| OpenTopography global API | OpenTopography (SDSC) | broker (GLO-30, NASADEM, AW3D30, GEDTM30, ...) | | | | | per dataset; API key required; 200 calls per 24 h academic, 50 non-academic; Enterprise keys for commercial integration [search] | REST API | [search] | Convenient for probes only; the source buckets are better |

No global airborne-LiDAR DTM exists (2026). The newest "global LiDAR-derived" products (FathomDEM+, GEDTM30) use
spaceborne lidar (GEDI, ICESat-2) or national LiDAR to train ML corrections of radar DSMs. They are 30 m and not
substitutes for 1 m data.

## 5. Pilot countries

| | New Zealand (reference) | Australia | Germany | Czechia |
|---|---|---|---|---|
| Primary terrain | LINZ 1 m mosaic | State LiDAR DEMs (1-2 m) via ELVIS | Länder DGM1 (16 portals) | ČÚZK DMR 5G (points, grid them) |
| Coverage of whitewater terrain | 85 % of reach km, 88 % of guide km | Patchwork; unknown in the Tasmanian wilderness and parts of the Alps | Expected complete [UNVERIFIED] | Complete [UNVERIFIED] |
| Survey years | 2008-2026 (61 % 2023-26) | 2001-2015 (GA 5 m) plus newer state projects | Varies per Land, ~2010s-2020s [UNVERIFIED] | 2009-2013 [UNVERIFIED] |
| Licence | CC BY 4.0 [probe] | CC BY 4.0 / CC BY 3.0 AU / NC / paid / on request, per state [search] | dl-de/by-2-0, dl-de/zero-2-0, CC BY 4.0 per Land [UNVERIFIED] | CC BY 4.0 since 2023-07-01 [UNVERIFIED] |
| Access | COG + STAC, anonymous S3 | Order by area, zip downloads; no API found | Per-Land portals, ATOM, Meta4, file trees | ATOM per map sheet, WCS |
| CRS / vertical | EPSG:2193 / NZVD2016 | MGA zones 49-56 (GDA94 and GDA2020) / AHD, separate Tasmanian AHD | EPSG:25832 + 25833 / DHHN2016 | EPSG:5514 (Krovak) / Bpv |
| National fallback | 8 m contour DEM | 1" DEM-H (CC BY 4.0, COG on S3 [probe]); GA 5 m LiDAR DEM | not needed inside; neighbours or GLO-30 at borders | DMR 4G 5 m; GLO-30 at borders |
| New pipeline work | | Download / convert / cache; per-dataset licence tracking; multi-zone CRS | 16 harvesters; XYZ conversion; two UTM zones; weir flags | TIN gridding; water from polygons; Krovak |
| 1 m storage after conversion | 377 GB (streamed, not stored) | ~0.1-1.3 TB depending on regions | ~0.57 TB | ~0.13 TB |
| Verification in this study | probe | probe + search | mostly UNVERIFIED | mostly UNVERIFIED |

### 5.1 Australia ([file](countries/australia/01-terrain.md))

- **Recommended**: state LiDAR DEMs through ELVIS where the licence allows, for 1 m work on the whitewater regions.
  The national scan and the gaps use GA's SRTM-derived 1" DEM-H: CC BY 4.0, hydro-enforced, one 38.4 GB COG on
  `dea-public-data`, EPSG:4326, 512 blocks, verified [probe]. GA's 5 m LiDAR DEM (~236 surveys, 2001-2015,
  ~245,000 km2, CC BY 4.0, GDA94 UTM zips [search]) and HDEM 5 m are the middle tier. Do not route the continent
  at 2 m.
- **Licences by state** [search]: NSW CC BY 3.0 AU or unstated (free in ELVIS); Victoria's 10 m DEM open, LiDAR
  covers ~60 % of the land, point clouds licensed with fees, CC BY-NC claimed by a secondary source; Queensland free
  only if older than 3 years; Tasmania's 2 m DEM (~65 % LiDAR, 10 m elsewhere; many records "not specified";
  Hydro Tasmania LiDAR on request); WA custom or paid; ACT CC BY 4.0 (whole territory 2015 and 2020); SA CC BY;
  NT Creative Commons on request.
- **Key gotchas**: no streaming access to the LiDAR (an S3 bucket `elvis.ga.gov.au` exists but cannot be listed
  [probe]); a reported 15 GB per-order cap [UNVERIFIED]; GDA94 vs GDA2020; mainland vs Tasmanian AHD; tall
  eucalypt forest makes DSMs useless in gorges; hydro schemes.

### 5.2 Germany ([file](countries/germany/01-terrain.md))

- **Recommended**: Länder DGM1 everywhere, converted once to LERC COGs in one CRS (EPSG:25832, or EPSG:3035 for a
  joint build with Czechia). Neighbours' open LiDAR or GLO-30 for foreign headwaters (Alps, Erzgebirge, Bavarian
  Forest, Rur). EEA-10 is not available [search].
- **Expected** [UNVERIFIED]: all 16 Länder open (NRW since 2017 under dl-de/zero-2-0, high confidence; Bayern CC BY
  4.0; Brandenburg, Sachsen and Thüringen dl-de/by-2-0; others medium or low confidence). Formats GeoTIFF, XYZ
  ASCII and LAZ; two UTM zones; DHHN2016.
- **Key gotchas**: 16 harvesters and attribution strings; XYZ volume (~10 TB raw) and cm precision against the
  water-flag thresholds; mixed survey years at Land borders; embankments with culverts (fill-only routing makes
  ponds); very many weirs that look like falls (axis 07).

### 5.3 Czechia ([file](countries/czechia/01-terrain.md))

- **Recommended**: ČÚZK DMR 5G (ground points from the 2009-2013 national scan; ~0.18 m / 0.3 m mean error in open
  / forest) gridded to 1 m by TIN, with DMR 4G (5 m) for the pre-scan and fallback; process natively in EPSG:5514
  [all UNVERIFIED].
- **Key gotchas**: the data are 12-17 years old and predate the 2024 floods in the Jeseníky; TIN gridding fools the
  water flags (planar everywhere on water and under forest); reservoirs are sloping planes; Krovak axis and sign
  traps; low point density under forest; weirs and dam-release runs (axis 07).

## 6. Gotchas and traps

### 6.1 Generic

1. **DSM by another name.** Copernicus, SRTM, NASADEM, AW3D30 and TanDEM-X are all surface models. In forested
   gorges their "valley floor" is the canopy. Routing then follows the canopy, gorge depth is too low and the seam to
   LiDAR steps by tens of metres. Never route a gorge on them. Mark every reach `dem_source`.
2. **Bare-earth ML products carry licences that propagate.** FABDEM and FathomDEM are CC BY-NC-SA; MERIT Hydro is
   CC BY-NC or ODbL. Share-alike and ODbL bind derived data, i.e. the published reach table and scores.
3. **Overviews, WMS, WCS renderings and "visualisation" products are not data.** LINZ overviews are quantised to
   0.1 m; NZ's 8 m DEM calls itself unsuitable for terrain analysis. Read full resolution, or the native files.
4. **Precision and convention break the water logic.** `water_flags` (2 mm flat, 1 cm planar) is tuned to LINZ's mm
   LERC and its hydro-flattening. Rounded heights, TIN gridding and smoothing filters all change what it finds.
   Recalibrate per source on sample tiles (§3.3), or take water from polygons.
5. **Lakes are source-specific.** LINZ: flattened rim + no-data interior. Others: interpolated slopes, voids, or a
   breakline level. The lake table (one level and one outlet per lake) is generic; the detection is not.
6. **Sea masks need a land layer.** NZ used the land-only 8 m DEM. Elsewhere use a coastline (axis 02), or the
   Copernicus WBM layer [probe: it exists in each tile folder].
7. **Seams.** LiDAR vs fallback: metres (NZ). LiDAR vs LiDAR from different years or datum epochs: decimetres,
   not measured in NZ, where the mosaic picks one survey per place. Measure both before routing across them; use
   the NZ seam rule with the edge blend, and fit the fallback the same way in neighbouring tiles (NZ rf-lxa.14).
8. **Datums.** Heights must be physical (geoid-based). TanDEM-X heights are ellipsoidal [UNVERIFIED]. Global DSMs
   use EGM96 or EGM2008 (decimetres to a metre from national datums). National datums change: AHD vs AVWS
   (+-1 m [search]), DHHN92 vs DHHN2016, Bpv vs EVRS. The sea and tidal thresholds assume heights near mean sea
   level.
9. **CRS.** Choose one conformal projected CRS per build (zone-crossing countries: one extended zone or
   EPSG:3035 within ~500 km of its centre). Watch axis order (Krovak), zone-prefixed eastings (Germany), pixel-is-
   point vs pixel-is-area (Copernicus `Point`, DEM-H `Area`: half a cell, 15 m at 1") [probe].
10. **Bridges, culverts, embankments.** Bridge decks in a DTM dam every crossing. Embankments without culverts make
    Priority-Flood ponds. NZ is fill-only (no breaching code). Test on a lowland tile before trusting areas there.
11. **Weirs, dams and intakes are steps.** In 1 m profiles they look like falls (`falls1m_n`). A barrier layer is
    needed (axis 07).
12. **Canopy and density.** Steep, forested gorges have the fewest ground returns. Sections and steps there are
    interpolations when ground density is low. Carry density if the metadata give it; check a sample against
    photos.
13. **Age and events.** Big floods move channels (NZ Gabrielle; Czech 2024; Australian 2022). Carry the survey year;
    flag reaches inside recent flood footprints (axis 04).
14. **Access shape decides the design.** NZ streams from S3 with no storage. Download-only sources need a cache
    stage and disk (§1.3). Plan polite, resumable harvesters; expect rate limits and order caps.
15. **Cross-border catchments.** Areas, MAF and headwater features need the whole catchment. Plan the neighbours'
    data or a flagged GLO-30 fill.
16. **Network allowlists in cloud sessions.** Every provider host must be allowed. Of the hosts tried here, only
    the S3 buckets (`*.amazonaws.com`: LINZ, Copernicus, DEA, ELVIS) were reachable. elevation.fsdf.org.au,
    opengeodata.nrw.de, atom.cuzk.gov.cz, dataspace.copernicus.eu, zenodo.org and data.bris.ac.uk were refused.

### 6.2 Country-specific (detail in the country files)

| Country | Traps |
|---|---|
| Australia | Per-state and per-dataset licences; Queensland's 3-year rule; Victorian point clouds licensed; Hydro Tasmania on request; ELVIS order and size limits; GDA94 / GDA2020 1.5-1.8 m [UNVERIFIED value]; two AHDs; 8 MGA zones; tall eucalypt forest |
| Germany | 16 portals, formats, licences and survey years; EPSG:25832 / 25833; zone-prefixed eastings; XYZ ASCII volume and cm precision; embankments; weirs; foreign Alpine headwaters |
| Czechia | Points, not a grid (TIN artefacts); 2009-2013 age vs the 2024 floods; Krovak EPSG:5514 / 2065; S-JTSK / S-JTSK/05; Bpv; reservoirs as sloping planes; dam-release runs |

### 6.3 Cross-axis dependencies

| Axis | What terrain needs from it, or gives it |
|---|---|
| 02 Hydrography | Water polygons (lake flattening, sea mask), coastline, river lines for names (not for burning), a reference network for area validation (REC2's role) |
| 03 Known runs | Put-in and take-out points cannot validate line positions (NZ: 52-81 m off) |
| 04 Flow / floods | Areas feed MAF; flood footprints flag outdated DTMs |
| 05 Rainfall | The 10 m local-catchment raster from the tile job carries the rain weights |
| 06 Geology | The hard-rock raster per tile (`local_hard_km2`) |
| 07 Dams / hydro | Weirs and dams appear as steps; reservoirs as lakes; release runs |
| 08 Access / law | Terrain licences and attribution on the site |
| 09 Imagery | Aerial photos to check line positions; capture dates vs survey dates |
| 10 Model transfer | `dem_source` / `dem_res_m` strata; a 1 m-feature card cannot score tier-3 reaches |

## 7. Open questions for the project owner

1. **Licence posture**: accept non-commercial terrain (FABDEM, a Victorian CC BY-NC if confirmed)? Accept
   share-alike or ODbL, which would bind the published reach data? NZ is already non-commercial through NIWA.
2. **Minimum tier per region**: require tier 1 (>= 80 % of guide km under 1 m LiDAR) for model training, and show
   tier-2 and tier-3 regions as scan-only?
3. **Gaps**: fill with a global DSM (flagged) or with a bare-earth ML product, or leave the gap reaches unscored?
4. **Storage and machine**: a country needs 0.1-0.6 TB of converted 1 m COGs plus download space, against NZ's
   none. A bigger disk, or regional runs with delete-after-use? May converted COGs be re-hosted (redistribution
   allowed by CC BY and dl-de; check per source)?
5. **Code prerequisites**: make CRS, tile origin, datum thresholds, land mask and source reader configurable before
   any pilot (EPSG:2193 hard-coded 103 times)?
6. **Breaching** of embankments and culverts before lowland-heavy countries (Germany)?
7. **DSM / canopy**: read DSMs for canopy and logjam fields in the new countries, where they are open?
8. **Cross-border headwaters**: how far to follow them (Austria and Switzerland for Bavaria; Austria for southern
   Bohemia)?
9. **Old surveys**: flag only, or exclude reaches whose survey predates a channel-changing flood?
10. **Verification pass**: allow the listed hosts and a fresh search budget so that the Germany and Czechia
    findings (and the Australian state licences) can be confirmed before any work starts.

## 8. Sources (accessed 2026-11-29)

**Probed directly in this session**

| URL | What |
|---|---|
| <https://nz-elevation.s3-ap-southeast-2.amazonaws.com/new-zealand/new-zealand/dem_1m/2193/collection.json> | LINZ 1 m mosaic: CC-BY-4.0, 424 items, temporal 2008-2026, updated 2026-09-17 |
| <https://nz-elevation.s3-ap-southeast-2.amazonaws.com/new-zealand/new-zealand-contour/dem_8m/2193/collection.json> | 8 m contour DEM: "Not suitable for terrain analysis", 449 items |
| <https://nz-elevation.s3-ap-southeast-2.amazonaws.com/catalog.json> | 109 `dem_1m`, 106 `dsm_1m` collections |
| <https://copernicus-dem-30m.s3.amazonaws.com/> (tile `Copernicus_DSM_COG_10_N50_00_E013_00_DEM`: COG header, `INFO/eula_F.pdf`, XML metadata, AUXFILES) | GLO-30 grid, licence text, EGM2008 / WGS84-G1150, EDM / FLM / HEM / WBM layers |
| <https://copernicus-dem-90m.s3.amazonaws.com/> (tile `S43 E146`, Tasmania) | GLO-90 header |
| <https://dea-public-data.s3.ap-southeast-2.amazonaws.com/projects/elevation/ga_srtm_dem1sv1_0/README.txt> and COG headers | GA 1" DEM / DEM-H / DEM-S: CC BY 4.0, sizes, grid |
| `https://s3.amazonaws.com/elvis.ga.gov.au/` | ELVIS bucket exists; anonymous listing denied |

**From search extracts (pages not opened: host not allowed)**

- Copernicus DEM: <https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM>,
  <https://dataspace.copernicus.eu/node/2534>, <https://dataspace.copernicus.eu/node/2538>, <https://dataspace.copernicus.eu/node/4100>,
  <https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_DEM_GLO30_2024_1>
- FABDEM: <https://data.bris.ac.uk/data/dataset/s5hqmjcdj8yo2ibzi9b4ew3sn>, <https://iopscience.iop.org/article/10.1088/1748-9326/ac4d4f>
- FathomDEM: <https://zenodo.org/records/14511570>, <https://zenodo.org/records/14523356>, <https://www.fathom.global/academic-papers/fathomdem-research-paper/>
- GEDTM30: <https://zenodo.org/records/14900180>, <https://peerj.com/articles/19673>, <https://catalog.data.gov/dataset/global-ensemble-digital-terrain-model>, <https://codeberg.org/openlandmap/GEDTM30>
- NASADEM: <https://lpdaac.usgs.gov/documents/2237/NASADEM_User_Guide_V13.pdf>, <https://catalog.data.gov/dataset/nasadem-merged-dem-global-1-arc-second-v001>
- AW3D30: <https://www.eorc.jaxa.jp/ALOS/en/dataset/aw3d30/aw3d30_e.htm>, <https://developers.google.com/earth-engine/datasets/catalog/JAXA_ALOS_AW3D30_V4_1>
- TanDEM-X: <https://tandemx-90m.dlr.de>, <https://geoservice.dlr.de/resources/licenses/tdm30-edited/License_for_the_Utilization_of_TanDEM-X_30m-EDEM_DCM_for_Scientific_Use.pdf>
- MERIT Hydro: <https://global-hydrodynamics.github.io/MERIT_Hydro>, <https://hydro.iis.u-tokyo.ac.jp/~yamadai/MERIT_Hydro>
- OpenTopography: <https://opentopography.org/node/3158>, <https://opentopography.org/usageterms>
- EU: <https://data.europa.eu/en/news-events/news/high-value-datasets-what-has-changed-and-what-will-come-next>,
  <https://cis2.eea.europa.eu/data/882>, <https://inspire-geoportal.ec.europa.eu/srv/api/records/ef31410a-41ec-440c-97a1-eebb6f6f0e58>,
  <https://zenodo.org/records/4057883>
- Australia: see [the Australia file §9](countries/australia/01-terrain.md#9-sources-accessed-2026-11-29).

**Not verified (prior knowledge)**: the German Länder and BKG products, the ČÚZK products, the EU HVD licence clause,
the TanDEM-X and MERIT DEM datums and licences, and the neighbours' DTMs. See the
[Germany](countries/germany/01-terrain.md#9-verification-to-do-exact-checks-and-sources) and
[Czechia](countries/czechia/01-terrain.md#9-verification-to-do-and-sources) files for the checks and the hosts to allow.

**Repository**: `docs/lidar-coverage.md`, `docs/lidar-pipeline.md`, `docs/nz1m-tile-job.md`, `docs/nz1m-merge.md`,
`docs/lidar-extraction-spec.md`, `docs/cross-sections-1m.md`, `docs/flow-routing-algorithms.md`,
`docs/data-sources.md`, `config/national.toml`, `src/river_finder/{stac,lidar,lidarpipe,nz1m,nz,routing,xsec1m,lidarspec}.py`,
`.beads/memories.jsonl`.
