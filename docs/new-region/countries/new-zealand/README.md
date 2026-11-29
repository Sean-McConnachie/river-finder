# New Zealand: the reference overview

## 1. Purpose

New Zealand is river-finder's reference implementation. Each axis below has a working NZ pipeline on the national
1 m LiDAR rebuild (live since 2026-11-28); live flow and published rain scaling are the gaps. The other country folders ([`../australia/`](../australia/),
[`../germany/`](../germany/), [`../czechia/`](../czechia/)) are measured against it. This file summarises the ten NZ
axis files in this folder and sections 2 and 6 of the ten main reports (`../../NN-<axis>.md`). It adds no new
research. An axis is **ready** for a country when: (1) a source is chosen and its licence was read from the provider
and recorded for `web/core/credits.js`, and it fits the site's licence posture; (2) the build environment can reach
it (hosts allowed, keys only in environment variables); (3) it gives every field in the "fields consumed" column
below, in the build CRS and datum or through a documented conversion; (4) its coverage and accuracy are measured
against an independent check, with the NZ numbers as the yardstick; (5) gaps are flagged per reach, not filled
silently.

## 2. Axes at a glance

| Axis | What NZ uses (source, resolution / scale) | Licence | Fields the pipeline consumes | Known weaknesses | File |
|---|---|---|---|---|---|
| 01 Terrain | LINZ 1 m LiDAR DEM mosaic (`s3://nz-elevation`, 424 sheets, 2008-2026), read at full resolution, routed at 2 m; LINZ 8 m contour DEM (Geographx 2011) as fallback and land mask | CC BY 4.0 | Bare-earth float32 (NZVD2016); 2 m block mean + water code; survey footprints and dates (`capture-dates.geojson`); per reach `dem_source`, `lidar_share`, `lidar_year`, profiles, steps, `x1_*` sections | 15 % of land on the 8 m fallback (Otago 31 %, Southland 63 % LiDAR); 8 m gorge floors up to ~20 m too high; seams; per-tile fallback mismatch (rf-lxa.14); no breaching; no density or accuracy metadata | [`01-terrain.md`](01-terrain.md) |
| 02 Hydrography | NIWA REC2 v5 (2019, 30 m DEM, 593,517 reaches) + NZ River Names REC2 (2021); LINZ NZ River Name Lines, LDS 103632 (Topo50 1:50k, 774,739 lines); NIWA Large Catchments (90) | REC2: CC BY-NC 4.0; LINZ: CC BY 4.0 (LDS key) | `nzsegment`, `HydroID`, `NextDownID`, `CUM_AREA`, `CATAREA`, `Headwater`, up/down coordinates, `rivname`; LINZ `name`, `macronated`, `feat_type`, `river_section_id` | A 30 m network caps validation (83.1 % of reaches ≥ 5 km² within 10 % on tile x12y16); plateau divides; braided beds ~100 m apart; name extents from 2018 map text; no perennial or canal class in REC2 | [`02-hydrography.md`](02-hydrography.md) |
| 03 Known runs | NZ RiverGuide API (269), packraftingtrips.nz (62), 8 others, + 7 local runs (`labels/known_runs.toml`): 346 sections | RiverGuide-derived file: CC BY-SA 3.0 NZ; others summarised and linked | `river`, `section`, `region`, grades, put-in / take-out coordinates with source and accuracy, `length_km`, `put_in_river` / `take_out_river`, `held_out` | 302 of 339 take-outs inferred; 0.1°-rounded points 10-30 km off; no not-runnable labels; name-only placements; guides favour big rivers | [`03-known-runs.md`](03-known-runs.md) |
| 04 Flow / floods | NIWA Henderson & Collins 2018 MAF per REC1 reach (580,293); HIRDS v3 floods; 634 flow gauges | CC BY-NC 4.0 | `H_C18_MAF`, `Areakm2`, `NZREACH` → `specific_maf`, `maf_m3s`, `maf_raw_m3s`, `maf_flag`; gauge `Data_2_33y`, `Area_km2` for the envelope | 11 % of reaches ≥ 2 km² unmatched to REC1 (30 % over 1,000 km²); 2-8x over-estimates on small steep wet catchments; flat ±50 % uncertainty; natural flow only; no live flow | [`04-flow-floods.md`](04-flow-floods.md) |
| 05 Rainfall | ECMWF IFS HRES: Open-Meteo hourly copy (O1280, ~9 km) or open GRIB 0.1°; "observed" = leads 1-18 of the newest run; next 24 h forecast; 251 council gauges (WCRC, TDC Hilltop; ECan portal) for zone factors | ECMWF and Open-Meteo CC BY 4.0; ECan CC BY 4.0 + terms; WCRC / TDC none stated | Hourly mm on a 133 x 141 0.1° grid; CSR weights per local catchment; upstream totals per reach and window with flags; zone factors | "Observed" is a model; orographic smearing (Canterbury east 0.51x, divide 1.20x); peaks 18-27 % low; scaled values not published; GitHub schedules unreliable | [`05-rainfall.md`](05-rainfall.md) |
| 06 Geology / channel | GNS Geological Map of NZ 1:250 000, 4th ed. 2023 (layer 55, 55,211 polygons, `posacc_m` 250); channel form from the DEMs (8 m and 1 m sections every 25 m); MB1997 reach types | CC BY 4.0 | 10 fields (`rockclass`, `rockgroup`, `mainrock`, `lithology`, `absmin_ma`, ...) → `hard_up`, `bed_hard`, `karst_*`, `rock_age`, categoricals; `x1_*` keep list; `confine` | Midpoint on valley fill for 56 % of guide reaches; `HARD_ROCKGROUPS` misses ~2,560 resistant units; `rockclass` mixes gravel and greywacke; `BANKFULL_A` = 4.0 is an NZ choice | [`06-geology-channel.md`](06-geology-channel.md) |
| 07 Barriers / hydro | Hand-built `config/hydro.toml`: 24 schemes, 82 points from EA HMD Report 4 (2025), ECan consents, OSM positions via Overture; Whitewater NZ events calendar for releases | EA CC BY 4.0; OSM ODbL; ECan terms not in `credits.js` | `role`, `take`, `reservoir`, `until` / `km`, `returns`, `regulates`, `area_km2` → `hydro`, `hydro_share`, `div_share`, `reg_share`; `[audit] exclude` | ~20 small schemes and 25+ intakes not modelled; takes by area, not flow; one snap flips a class; OSM has no roles and almost no heights; ML ignores hydro | [`07-barriers-hydro.md`](07-barriers-hydro.md) |
| 08 Access / law | Overture `transportation/segment` (OSM) as road / track / foot, `access_restrictions`; distance to any point of the reach; disclaimer | ODbL | `subtype`, `class`, `names`, `access_restrictions` → road, track and foot distances (3 x uint16) + falls bytes | Classes are not legal access; private rule reads only `denied`; service roads and driveways count as roads; no tenure layer; access limits only in guide text (26 of 339); most legal rows unverified | [`08-access-law.md`](08-access-law.md) |
| 09 Imagery / basemaps | LINZ Basemaps `aerial` (mostly 0.2-0.3 m, LINZ 10 m satellite in gaps) and `topo-raster`, both keyed; LINZ imagery STAC + `basemaps-config` layer order; EOxCloudless 2025; own hillshade | LINZ CC BY 4.0; EOX 2025 CC BY-NC-SA 4.0 | Survey, GSD and capture date per reach (sampled every 25 m) → `<region>_aerial.json` | HTTP 400 for every tile without a key; no bulk caching; EOX keeps the site NC; West Coast 12 % of reaches without a survey; Fiordland 2005-2011 at 0.75 m | [`09-imagery-basemaps.md`](09-imagery-basemaps.md) |
| 10 Model transfer | Card v5, LightGBM `gbm_xsec`, 28 numeric + 2 categorical features; `guides-v1` split; 5 x 5 catchment-grouped CV and LORO | labels CC BY-SA 3.0 NZ | `maf`, `power`, `melton`, `hard_up`, `plateau`, `head`, `x1_b`, `gradient`, `rockgroup`, ... | No negatives; NZ-relative `pool_quantiles`; silent fills; `x1_*` partly measure the survey; MAF dominates; top tail noisy (62-66 % overlap between repeats) | [`10-model-transfer.md`](10-model-transfer.md) |

Licence posture today: REC2 and H&C (CC BY-NC) and EOX 2025 (CC BY-NC-SA) keep the whole site non-commercial
(`credits.js:112-115`); the label file stays separate and CC BY-SA.

## 3. NZ-specific code to generalise before any port

Deduplicated from all ten axes. Web files have owners (`src/river_finder/web/README.md`): changes there go
through the page or core owner.

| Module | NZ-specific item | Reference | Axis |
|---|---|---|---|
| CRS and grid (many modules) | EPSG:2193 hard-coded: 103 times in ~25 modules per the terrain report; NZTM grid origin; 32 km tiles + 3 km halo; `x_km` / `y_km` labelled "NZTM" | `nz.py:48`; `lidarspec.py:558-559`; `ml.py:421-422` | 01, 02, 09 |
| `nz.py`, `nz1m.py` sea and fallback | 8 m DEM path and its use as the land mask; `SEA_MAX_Z` 10 m and `TIDAL_MAX_M` 1 m assume NZVD2016 and ~2 m tides (Kati Thanda-Lake Eyre or German polders would become sea) | `nz.py:50`; `nz1m.py:74-75, 260, 331, 907` | 01, 02 |
| `lidarpipe.py` | `water_flags` (2 mm flat, 1 cm planar) tuned to LINZ mm LERC and hydro-flattening; lake rules; fill only, no breaching | `lidarpipe.py:102, 1094` | 01 |
| REC2 as a load-bearing input | Land tiles chosen by REC2 reach ends; tile-edge inflows (`CUM_AREA` − `CATAREA` × share) and outlets (within ~96 m of a REC2 crossing); validation; primary names; stitch fallback (10 km REC2 walk); truncation test; hydro snapping by REC2 river name | `nz.py:113, 147-220`; `nz1m.py:123-143, 1303, 1317`; `nz1mmerge.py:63, 387, 874, 991-1066`; `relink.py:51-170`; `validate.py:46-149`; `rec2.py`; `national.py:44-45, 207-245` | 02, 05, 07 |
| `linz.py` | LDS WFS with a key; `drain_cl` / `canal_cl` classes; Strahler order by graph walk | `linz.py:41, 49-80, 103-151` | 02 |
| `models.py` names | `norm_river` / `_plain` fold only macrons and drop non-`a-z` letters (`Úpa` → `pa`); `_KIND` (river, stream, creek, burn, awa), `_SIDE` (compass words) and `RIVER_ALIASES` are NZ-only | `models.py:70-101` | 02, 03, 10 |
| `labels.py` | `parse_grade` gives NaN for "3 (4 in high water)", "WW III", "Class IV", "ZWC"; name rule ≥ 10 m/km and ≥ 2 km² | `labels.py:39, 255` | 03, 10 |
| `research.py`, `national.py` regions | `_lonlat` accepts only NZ latitudes (−53 to −29) and longitudes (165-180, −180 to −175): other points drop silently; `_REGION_ALIASES`, `FILTER_ORDER`, `assign_regions`, `guide_region` list NZ regions | `research.py:54-64, 72, 101-113`; `national.py:303` | 03, 10 |
| Flow (`reaches.py`, `nz1mmerge.py`, `maf.py`, `scoring.py`) | H&C MAF through a REC1 join (400 m, area 0.4-2.5x); envelope c = 27.2, b = 0.25 from 634 NZ gauges; MAF = Q2.33 (mean of annual peaks); one national flow band (2-8-300-2000 m³/s) | `reaches.py:382`; `nz1mmerge.py:1072`; `maf.py:53`, `config/maf.toml`; `scoring.py:211` | 04, 10 |
| Geology (`context.py`, `ml.py`, `reachtype.py`) | `HARD_ROCKGROUPS` string list (NZ terms such as "greywacke"); GNS field names in `GEOLOGY_FIELDS`; `KARST_ROCKS`; `ROCKCLASS_KEEP`; 61 NZ `rockgroup` values as a categorical; `BANKFULL_A` = 4.0 | `context.py:18, 24-32`; `ml.py:122, 293-317, 424`; `reachtype.py:48` | 06, 10 |
| `hydro.py`, `config/hydro.toml` | Hand-built scheme list; 0.5 share thresholds; snap distances | `hydro.py:96-109, 218-346`; `config/hydro.toml:36-49` | 07 |
| `external.py`, `webdata.py` access | `_private` reads only `denied` entries: `allowed` overrides (`at_destination`, `to_farm`, `for_forestry`) are ignored and `when.during` closures skipped; OSM highway classes as access; distance from any point of the reach; foot lines unfiltered | `external.py:45-53, 114-121, 155-156, 176-187`; `webdata.py:318-361` | 08 |
| `rainfall/` | Grid window in `[grids.ecmwf]`; a lon/lat `GridSpec` (projected radar grids need it generalised); Hilltop in NZST all year; NZ scaling zones; one `rain` branch with a flat file list | `config/rainfall.toml:35-42, 151-217`; `rainfall/hilltop.py`; `rainfall/weights.py`; `.github/workflows/rain.yml` | 05 |
| `aerial.py` | LINZ imagery STAC and `basemaps-config` order; UTC → NZ dates; exclusion by title (`SN1234`, near-infrared, satellite) | `aerial.py:77-87, 113-192` | 09 |
| Model (`ml.py`, `models.py`) | Silent fills (`x1_w10` 1000 m, `rock_age` 1 Ma, unknown → "other"); sea-outlet folds; NZ-wide `pool_quantiles`; NZ guide regions for LORO | `ml.py:367, 400-420, 579, 971`; `models.py:692` | 10 |
| Web (`web/pages/map/`, `web/core/`) | "4WD or private road" and "Check DOC" labels; a disclaimer that relies on NZ's ACC bar; LINZ keyed base maps; NZ council `OPERATORS` | `80-access.js:8, 103-104`; `credits.js:123-135`; `20-basemaps.js:10-36`; `85-gauges.js:10` | 04, 08, 09 |

## 4. Fixes the research suggests for NZ itself

| # | Fix | Axis | Expected effect |
|---|---|---|---|
| 1 | Replace `HARD_ROCKGROUPS` with a reviewed per-group table (`rf_lith`, `strength`, `consolidated`; sandstone split by age; read `replith_uri`, `repage_uri`), then retrain v5 | 06 | ~2,560 resistant units (4.6 %) stop reading soft; NZ tests the classes other countries will be mapped to |
| 2 | Valley-wall bedrock (`wall_rf_lith`, `wall_dist_m`: nearest consolidated unit within 500 m) and a length-weighted share instead of the midpoint | 06 | 56 % of guide reaches sit on cover; 82.5 % of those have bedrock within 500 m |
| 3 | Label known not-runnable reaches (always-portaged gorges, siphoned chokes) | 03, 10 | First precision and calibration estimate; fills `auc_vs_not_runnable` |
| 4 | Put-in and take-out for the reference runs placed by name (rf-zmy.6) | 03, 10 | Waima keeps 3.9 of 16.3 km today |
| 5 | Extend `parse_grade` (parentheses, prefixes) | 03, 10 | 3 NZ records stop parsing to NaN; one parser for WW, Class and ZW |
| 6 | Tag or drop artificial channels; set a policy for the 13 `dam_release` sections | 03, 07, 10 | The Wairehu Canal (worst v5 test river) and release-only terrain stop shaping the model |
| 7 | `_private`: honour `allowed` overrides and `when.during`; inspect the 188 motorway / trunk / primary rows | 08 | Fewer false private roads; one rule for every country |
| 8 | Drop driveways (`subclass`) and urban footways from the distances | 08 | `d_road_m` and foot distance less optimistic on farmland and in towns |
| 9 | A legal status class handled like the hydro `exclude`; public access land (DOC, Herenga ā Nuku); a wilderness-area note; rāhui and DOC alerts in the disclaimer | 08 | Inaccessible leads leave "New leads"; access still never ranks |
| 10 | Structured access fields in the label records | 03, 08 | The 26 free-text permission notes become data |
| 11 | Fit the 8 m fallback the same way in neighbouring tiles (rf-lxa.14) | 01 | Removes the Pomahaka 5-10 m tile step and its merge cycle |
| 12 | Least-cost breaching for embankments and culverts | 01, 02 | Lowland areas become measurable before a lowland-heavy port |
| 13 | Generate hydro points from OSM plants and weirs; keep the config as override and test set; add `hydro_risk` near the 0.5 threshold | 07 | Covers ~20 unmodelled schemes; a reach at 0.49 is no longer silently natural |
| 14 | Refuse to score reaches with fills; report fill shares | 10 | Missing LiDAR or geology shows instead of "wide open" scores |
| 15 | Per-region flow band (rf-70u.4) | 04 | The run finder stops finding 3x more runs in Northland |
| 16 | River-weighted metrics beside reach-weighted ones | 10 | Rivers with many reaches (up to 938) stop dominating AUC |
| 17 | Record the ECan consent licence in `credits.js`; fix `web/README.md:69` (400 for every tile without a key) | 07, 09 | Credits and docs match the sources |

## 5. Lessons every new country must check

1. Pick the validation target from the reference network's own resolution; report strict and tolerant scores (02).
2. Never burn mapped lines into LiDAR; use them for names and checks only (01, 02).
3. Read full-resolution bare earth only; overviews and "visualisation" DEMs are not data; flag `dem_source` per reach (01).
4. Water is a surface: re-derive lake, sea and tidal rules for the source and the datum (01, 02).
5. The flood join is the main flow error: refill along the network, never use a regional median, cap at a gauge envelope, and keep the MAF definition (04).
6. Diverted and reservoir reaches top the lead list; build the hydro mask before ranking, but keep regulated reaches (07).
7. Unlisted is not unexplored: apply a legal-closure mask like the hydro exclude, and keep access out of the ranking (08).
8. Licences propagate (NC, SA, ODbL): decide the licence posture before choosing sources (02, 03, 09).
9. Plain AUC flatters: report size-matched and style x size, use grouped CV and LORO, never coordinates (10).
10. Allow hosts and get keys before work starts: bot walls and blocked hosts cost NZ several sources (02, 04, 05, 09).

## 6. Open questions for the owner (NZ)

| # | Question | Axes |
|---|---|---|
| 1 | Read the 2026 surveys newer than the mosaic (Marlborough, Hicks Bay, Waioweka gorge) on the next rebuild? | 01 |
| 2 | Fit the 8 m fallback consistently (rf-lxa.14), or wait for LINZ to fly Otago and Southland? | 01 |
| 3 | Read the 1 m DSM for canopy fields (logjams, trees) in a second pass? | 01 |
| 4 | Fetch survey reports for point density and vertical accuracy? | 01 |
| 5 | Implement breaching before porting to lowland-heavy countries? | 01, 02 |
| 6 | Retire `validate.py` for REC2 agreement only, and set the REC2 agreement target? | 02 |
| 7 | Check LiDAR lake levels against the LINZ lake polygons (`elevation`)? | 02 |
| 8 | Supply put-in and take-out for the name-placed reference runs, and known not-runnable reaches (rf-zmy.6)? | 03, 10 |
| 9 | Run the human check of the audit leads (rf-eeu)? | 03, 10 |
| 10 | Offer the placement audit back to Whitewater NZ? | 03 |
| 11 | Ask Earth Sciences NZ about the CliFlo licence (rf-325) and WCRC / TDC about gauge terms (rf-t26.14)? | 04, 05 |
| 12 | Which councils first for live flow, and may the site show their values? | 04 |
| 13 | Rain: daily factor job (rf-t26.17), Tasman inland and West Coast zones (rf-t26.18 / .19), Taipo at SHB (rf-t26.21), IMERG in 2027 (rf-t26.2), close rf-t26.15? | 05 |
| 14 | Accept `omfiles` under GPL-2.0-only (rf-t26.3)? | 05 |
| 15 | Adopt the per-group rock mapping, the valley-wall feature, the extra GNS fields and the fault / landslide layers (NZ1-NZ4)? | 06, 10 |
| 16 | Generate hydro points from OSM; add a release-run status from the Whitewater NZ events API? | 07 |
| 17 | Read the Kaimai fast-track PDFs by hand; model the Waihohonu, Taurewa and Tawhitikuri intakes when positions exist? | 07 |
| 18 | Train on release-only runs, or hold them out? | 03, 07, 10 |
| 19 | Add DOC conservation land and Herenga ā Nuku layers; how (or whether) to show Māori land; a wilderness note; rāhui in the disclaimer? | 08 |
| 20 | Fix the `_private` gaps in NZ first, so all countries share one rule? | 08 |
| 21 | When does the long-term Basemaps key expire, and what are its written terms? | 09 |
| 22 | Give historic scans or flood flights their own dated layer? | 09 |
| 23 | Retire the 5 m and 8 m paths (rf-ek5), although Australia may need a non-LiDAR recipe? | 01, 10 |
| 24 | Keep the site non-commercial for good (REC2, H&C, EOX 2025)? | 02, 04, 09 |

## 7. Where the files disagree

| Topic | Values | Note |
|---|---|---|
| Flood size alone, AUC | 0.905-0.92 ([04](04-flow-floods.md), [`../../04-flow-floods.md`](../../04-flow-floods.md) L6, from `docs/PLAN.md`); 0.92 ([`../../03-known-runs.md`](../../03-known-runs.md) L11); 0.92-0.94 ([03](03-known-runs.md) gotcha 12); 0.938 held-out and 0.929 CV on 1 m ([10](10-model-transfer.md)) | Probably 8 m vs 1 m runs; quote 0.938 / 0.929 for v5 |
| MAF share of LightGBM gain | 0.36-0.39 ([04](04-flow-floods.md)); 0.302 in v5 ([10](10-model-transfer.md)) | Different model versions |
| Gain from 1 m sections | +0.0086 style-matched AUC over `gbm_terrain`, 10/10 repeats ([01](01-terrain.md), [06](06-geology-channel.md)); +0.0065 style x size, +0.002 style in `cv-1m` ([10](10-model-transfer.md)) | Different metric or run; check `models/cv-1m` |
| Steep-creek positives | "69 and 33 known-run reaches" ([`../../03-known-runs.md`](../../03-known-runs.md) B4); 39 boulder-garden and 481 pool-drop reaches ([10](10-model-transfer.md)) | Probably 8 m vs 1 m network |
| Guide rivers | 195 at 8 m ([`../../03-known-runs.md`](../../03-known-runs.md)); 199 on 1 m ([06](06-geology-channel.md), [10](10-model-transfer.md)) | Network-dependent |
| Grade 1 sections | "grade 2 and up only" ([`../../03-known-runs.md`](../../03-known-runs.md)); one record with `grade_max` 1 ([10](10-model-transfer.md)) | Check the record |
| Reach counts | 612,000 under aerial coverage ([09](09-imagery-basemaps.md)); 1,104,794 by `source_flag`, labelled "8 m network" ([01](01-terrain.md)); 667,796 domain reaches ≥ 2 km² on 1 m ([06](06-geology-channel.md), [10](10-model-transfer.md)) | The network behind each count is unclear |
| v3 audit, top 60 | 43 guide rivers, 11 flat big rivers, 3 hydro ([03](03-known-runs.md)); 43, 11 and 2 DEM flats ([10](10-model-transfer.md)) | Different breakdowns |
| EPSG:2193 count | 103 in ~25 modules ([01](01-terrain.md)); a grep of `src/river_finder/` on 2026-11-29 for this file finds 108 lines in 31 `.py` files | The code moves; re-count at port time |
| CliFlo licence | Open, ask ESNZ (rf-325) ([04](04-flow-floods.md)); kept with a notice by owner decision ([05](05-rainfall.md)) | Both: shown with a notice, licence still unknown |
| LINZ without a key | `web/README.md:69` says "tiles outside its CDN cache"; a probe got 400 for every tile ([09](09-imagery-basemaps.md)) | README out of date |

Main reports: [`../../01-terrain.md`](../../01-terrain.md), [`../../02-hydrography.md`](../../02-hydrography.md),
[`../../03-known-runs.md`](../../03-known-runs.md), [`../../04-flow-floods.md`](../../04-flow-floods.md),
[`../../05-rainfall.md`](../../05-rainfall.md), [`../../06-geology-channel.md`](../../06-geology-channel.md),
[`../../07-barriers-hydro.md`](../../07-barriers-hydro.md), [`../../08-access-law.md`](../../08-access-law.md),
[`../../09-imagery-basemaps.md`](../../09-imagery-basemaps.md), [`../../10-model-transfer.md`](../../10-model-transfer.md).
