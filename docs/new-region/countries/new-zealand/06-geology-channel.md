# New Zealand: geology and channel form (axis 06, reference)

What river-finder actually uses in New Zealand for rock type and channel form, the fields it reads, the numbers
that came out, and the traps. This is the reference for the other countries. Main axis report:
[`../../06-geology-channel.md`](../../06-geology-channel.md). Checked on 2026-11-29: the GNS service was probed
live and the national tables were read from `data/nz1m/` (marked **V**); anything else is marked.

## 1. Recommended sources (what NZ uses, and why)

| Need | Source in use | Why |
|---|---|---|
| Lithology per reach and per catchment | GNS Science *Geological Map of New Zealand 1:250 000*, 4th edition (2023), layer 55 `NZL_GNS_250K_geological_units` | one seamless national map with lithology, age and stratigraphy; CC BY 4.0; queryable as an ArcGIS FeatureServer in EPSG:2193 |
| Channel form | the routed DEMs themselves: 8 m contour DEM sections (`xsec.py`) and 1 m LiDAR sections every 25 m (`xsec1m.py`) | no national channel-form or hydromorphology dataset exists; LiDAR covers most whitewater areas |
| Reach type (for evaluation) | Montgomery & Buffington (1997) Track B from slope and confinement (`reachtype.py`) | the only types computable everywhere from the DEM and the mean annual flood |

## 2. Datasets

| Name | Provider | URL | Coverage | Scale | Attributes / legend | Access | Vector download allowed? | Licence + attribution | Dates |
|---|---|---|---|---|---|---|---|---|---|
| Geological Map of NZ 1:250 000 (4th ed.), geological units | GNS Science (Earth Sciences New Zealand since 1 July 2025) | https://gis.gns.cri.nz/server/rest/services/NZL_GNS_250K_Geology_2023/NZL_GNS_250K_geology_FeatureService_NZ/FeatureServer/55 ; data: https://doi.org/10.21420/8BEH-6P24 ; info: https://doi.org/10.21420/5XTJ-5718 | NZ mainland | 1:250 000 (`resscale` 250000), `posacc_m` 250 | 51 fields (V): `mapsymbol, mapname, plotsymbol, descr, typename, geolhist, stratage, absmin_ma, absmax_ma, stratrank, mbrequiv … megaequiv, stratlex, litho2014, lithology, replith_uri, mainrock, subrocks, protolith, tzone, rockgroup, rockclass, simplename, keygrpname, confidence, obsmethod, posacc_m, source, resscale, captscale, captdate, moddate, ...`; GeoSciML 4.1 GeologicUnitView, CGI vocabularies | ArcGIS FeatureServer (max 80,000 records per request; 55,211 polygons) (V) | yes (feature service and download) | CC BY 4.0 (V, service `licenseInfo`). Figure credit "(C) GNS Science 2023"; reference "Heron, D.W. (custodian) 2023: Geological Map of New Zealand 1:250 000 (4th ed.) [digital data]. Lower Hutt (NZ): GNS Science. (GNS Science geological map; 1). https://doi.org/10.21420/5XTJ-5718" | 4th ed. 2023; fetched 2026-11-18 (`data/nz/geology.gpkg`) |
| Same service, other layers | GNS | `.../FeatureServer/{18,50,...}` | NZ | 1:250 000 | faults (18), folds (23), calderas (15), dikes (17), landslide units (50) and boundaries (49), structural data (13), resources (11), sources (57) (V) | FeatureServer | yes | CC BY 4.0 | 2023 |
| QMAP 1:250 000 (2014, 2nd ed. seamless) | GNS | https://gis.gns.cri.nz/server/rest/services/NZL_GNS_250K_Geology_2014/NZL_GNS_250K_geology_FeatureService/FeatureServer | NZ | 1:250 000 | older QMAP fields | FeatureServer | yes | see GNS | superseded by 2023 |
| Digital QMAP sheets (JPEG) | GNS | https://www.gns.cri.nz/data-and-resources/digital-qmap-geological-maps-at-1250000/ | NZ | 1:250 000 | printed legend | georeferenced JPEG | picture only | see GNS | for checking by eye |
| National 1 m LiDAR DEM; 8 m contour DEM | LINZ | `s3://nz-elevation` | NZ (1 m with gaps) | 1 m / 8 m | heights | public S3, COG + STAC | yes | CC BY 4.0 | terrain axis |
| REC2 / REC1 geology category (not used) | NIWA | REC2 layers | NZ | per reach | REC "geology" class (alluvium, hard / soft sedimentary, volcanic acidic / basic, plutonic, miscellaneous; **UNVERIFIED** category list) | FeatureServer | yes | CC BY-NC 4.0 | a simple hydrologically motivated class set to compare with |

Not used, possible later (all **UNVERIFIED** here): GNS Active Faults Database, the NZ Landslide Database,
Manaaki Whenua S-map and the Fundamental Soil Layers (soils), LCDB v5 (land cover).

## 3. How the code uses it

| Step | What | Code |
|---|---|---|
| Fetch | 10 fields: `mapsymbol, mapname, simplename, keygrpname, rockclass, rockgroup, mainrock, lithology, absmin_ma, absmax_ma` (+ geometry), paged by object id | `context.py:16-18`, `national.py:262-268` |
| Hardness flag | `hard_rock` = `rockgroup` in {basalt, andesite, dacite, rhyolite, ignimbrite, greywacke, granite, diorite, gabbro, schist, gneiss, volcanic breccia, lava} or `rockclass` in {volcanic, volcanic rock, plutonic, metamorphic} or "ignimbrite" in `lithology` | `context.py:24-32` |
| Bed rock | polygon under the reach midpoint: `rockclass`, `rockgroup`, `mainrock`, `absmin_ma`; `bed_hard`, `bed_rock` | `ml.py:293-317`, `nz1mjoin.py:66-76`, `lidarspec.py:260-270` |
| Karst | `karst_bed` = `mainrock` in {limestone, marble, dolomite, calcarenite, coquina, calcareous sandstone}; `karst_up_frac` = local area x karst bed accumulated down the network / area | `ml.py:122,311-316` |
| Catchment hard share | `hard_rock` polygons rasterised to 10 m per tile, local area accumulated (`local_hard_km2` -> `upstream_hard_frac`) | `nz1m.py:1268-1276`, `lidarspec.py:183,199`, `reaches.py:195-210` |
| Features | `hard_up`, `bed_hard` (`scoring.py:41-42`); `karst_bed`, `karst_up`, `rock_age` (`ml.py:364-368`); categoricals `rockclass`, `rockgroup` (`ml.py:424`); one-hots of 10 rock classes for the logistic models (`ml.py:124,477`) | |
| 8 m sections | stations every 50 m, stages 1/2/5/10/20 m, ±500 m, walls within 150 m, Manning n = 0.045 | `xsec.py:61-71`, `docs/cross-sections.md` |
| 1 m sections | stations every 25 m, re-centred on the 1 m channel (2 passes, ±100 m then ±12 m), 15 stages 0.1-20 m, 651-sample stored profile (1 m within ±150 m, 2 m to ±500 m), QA flags EDGE/TWIN/FAR/LOW/NODATA/FLATW/PLANW | `xsec1m.py:60,77`, `docs/cross-sections-1m.md` |
| Section features in card v5 | `x1_w10, x1_w20, x1_wall, x1_vf, x1_b, x1_ffbf, x1_bank, x1_steep, x1_rough, x1_dropconc`; `x1_vel` display only | `ml.py:399-418,432-433` |
| Valley and confinement | HAND valley-floor width (ground within 5 m of its channel per metre), gorge depth within 150 m, height-to-width; confinement = valley width / (4.0 x MAF^0.5); MB1997 classes < 2 / 2-4 / > 4 | `reaches.py:214,279,319-320`, `reachtype.py:48,133-149` |
| Credit on the site | "© GNS Science 2023 (now Earth Sciences New Zealand), CC BY 4.0. Heron, D.W. (custodian) 2023 ..." | `web/core/credits.js:58-60,92` |

Card v5 (`models/v5.json`, LightGBM, 28 numeric inputs + 2 categoricals), gain share: `hard_up` 0.079 (4th of 30),
`rockgroup` 0.036, `rock_age` 0.025, `karst_up` 0.024, `bed_hard` 0.003, `rockclass` 0.002, `karst_bed` 0.000;
`x1_b` 0.051 (7th), `x1_vf` 0.014, `x1_wall` 0.011, `x1_w10` 0.009, `confine` 0.008, `x1_w20` 0.008,
`x1_dropconc` 0.004, `x1_ffbf` 0.003, `valley_w` 0.003, `x1_bank` 0.003, `x1_rough` 0.002, `h_to_w` 0.002,
`x1_steep` 0.0004. Geology together 0.17; 1 m sections 0.105 (V).

## 4. Numbers worth knowing (V, computed 2026-11-29)

**The map.** 55,211 units. Rock classes by unit count: clastic sediment 43,091, schist 3,686, felsic extrusive 2,446,
mafic extrusive 1,602, felsic intrusive 1,121, intermediate extrusive 592, mafic intrusive 573, chemical sediment
537, tectonic 449, gneiss 285, intermediate intrusive 259, anthropic 225, ultramafic intrusive 124, others < 110.
61 rock groups; largest: gravel 15,440, sandstone 7,738, mudstone 5,672, till 3,218, conglomerate 2,932, breccia
2,866, schist 1,909, ignimbrite 1,888, basalt 1,378, greywacke 1,330, limestone 1,307, semischist 1,074.

**Guide reaches against background** (`data/nz1m/ml_table.pkl`; domain = 667,796 reaches of 2 km² or more;
positives = 14,699 reaches on 199 guide rivers):

| Measure | Guide reaches | Background |
|---|---:|---:|
| on GNS "gravel" at the midpoint | 54.3 % | 34.1 % |
| on any Quaternary cover (gravel, sand, silt, mud, till, peat, loess, fill) | 56.0 % | 37.2 % |
| ... among reaches typed "bedrock slides and gorges" | 51.9 % on gravel | 25.9 % |
| `bed_hard` | 0.211 | 0.178 |
| `hard_up` (mean) | 0.35 | 0.30 |
| `karst_bed` | 0.6 % | 1.2 % |
| median `rock_age_ma` | 0.0 | 0.019 |
| reaches on cover with a pre-Quaternary unit within 500 m | 82.5 % (median 124 m, p90 359 m) | 55.9 % (sample of 60,000) |
| of those, nearest bedrock flagged hard | 33 % | 24 % |
| rock group "unknown" | 1.3 % | 3.9 % |

Other rock groups of guide reaches: sandstone 8.7 % (background 13.9 %), schist 6.6 % (4.4 %), greywacke 6.5 %
(4.5 %), ignimbrite 4.2 % (4.9 %), mudstone 4.0 % (11.3 %), granite 2.0 % (1.2 %); conglomerate 0.2 % (5.9 %).

**Reference areas vs national.** Known runs on resistant rock: Kaimai 97 % vs 60 %, Tutamoe 73 % vs 37 %
(`docs/PLAN.md` phase 6); nationally 21 % vs 18 %.

**Hardness flag by rock class** (share of units flagged `hard_rock`): felsic extrusive 99 %, intermediate
extrusive 100 %, mafic extrusive 86 %, intermediate intrusive 76 %, mafic intrusive 79 %, felsic intrusive 73 %,
schist 53 %, gneiss 36 %, clastic sediment 3 % (greywacke only), ultramafic intrusive 0 %, chemical sediment 0 %.

**Sections** (`docs/cross-sections.md`, `docs/cross-sections-1m.md`): 8 m widths are 1.5-2x LiDAR at 10 m; Spearman
8 m vs LiDAR 0.78-0.94 at 10-20 m, 0.29-0.59 at 1-2 m. 1 m keep list +0.0086 style-matched AUC over `gbm_terrain`
(10/10 repeats), +0.0024 over the 8 m sections; LORO 0.874 -> 0.886. Manning velocity is 91 % explained by MAF and
gradient on 1 m. Storage ~620 B per section, 4.4 GB for every reach of 1 km² or more at 25 m spacing; extraction
~20-25 s per 32 km tile. Sections dropped: EDGE 5.8 %, TWIN 6.5 %, FAR 4.6 %, LOW 0.1 %; 4.5 % of kept sections on
hydro-flattened water.

## 5. Proposed mapping of the GNS rock groups to the cross-country classes

The class set is defined in the main report, section 3.2. This table is a proposal for review; rock groups whose
current `hard_rock` flag disagrees with the proposed strength are marked "flag differs".

| `rf_lith` | GNS rock groups (units) | Notes |
|---|---|---|
| `U_alluvial` | gravel (15,440), sand (1,048), silt (136), mud (86) | includes Pleistocene terraces and fans; `consolidated = 0` |
| `U_glacial` | till (3,218), loess (29) | |
| `U_other` | peat (511), fill (225) | |
| `S_weak` | mudstone (5,672), siltstone (364), alternating sandstone/mudstone (228), alternating sandstone/siltstone (161), shale (1) | papa (Neogene mudstone) belongs here |
| `S_strong` | greywacke (1,330), sandstone (7,738), conglomerate (2,932), breccia (2,866), argillite (132), chert (95), metasediment (451) | split sandstone by age: Mesozoic and older indurated -> strong, Neogene -> weak (use `absmin_ma`); flag differs for argillite, chert, metasediment, indurated sandstone and conglomerate |
| `C_carbonate` | limestone (1,307), marble (20) | `karst = 1` (today via `mainrock`) |
| `V_felsic` | rhyolite (526), dacite (41), ignimbrite (1,888) | ignimbrite: welded strong, non-welded weak; the legend text says which |
| `V_mafic` | basalt (1,378), andesite (676), trachyte (40), agglomerate (218), metavolcanic (98) | flag differs for trachyte, metavolcanic, agglomerate |
| `P_pyroclastic` | tuff (129), scoria (59) | |
| `I_plutonic` | granite (768), granodiorite (199), tonalite (68), diorite (410), monzonite (22), monzodiorite (14), syenite (6), gabbro (170), gabbronorite (2), dolerite (8), peridotite (64), pyroxenite (5), hornblendite (3), metaplutonic (3) | flag differs for granodiorite, tonalite, monzonite, monzodiorite, syenite, dolerite, gabbronorite, ultramafics |
| `M_foliated` | schist (1,909), semischist (1,074), greenschist (292), mylonite (76) | flag differs for semischist (1,074 units), greenschist, mylonite |
| `M_massive` | gneiss (110), orthogneiss (160), paragneiss (97), amphibolite (48), quartzite (95), hornfels (14), migmatite (6) | flag differs for all but gneiss |
| `T_tectonic` | melange (498), cataclasite (4), serpentinite (31) | |
| `X_none` | unknown (12) | |

## 6. Gaps and fallbacks

| Gap | Effect | Fallback / fix |
|---|---|---|
| No separate bedrock (pre-Quaternary) layer | 56 % of guide reaches read valley-fill | nearest consolidated unit within 500 m (82.5 % of guide reaches on cover have one) |
| No consolidation field in `rockclass` | gravel and greywacke share a class | `replith_uri` (`clastic_sediment` vs `clastic_sedimentary_rock`) or the mapping above |
| No numeric strength | binary hard flag | ordinal `strength` per class (main report 3.2) |
| No channel-form / hydromorphology dataset | MB1997 types from slope and confinement only (39 % transitional) | 1 m sections give width-to-depth and bank form; aerial photos (imagery axis) for spot checks |
| 1 m LiDAR gaps (Otago tiles 18-19 % covered in the sample) | the `x1_*` features fall back to the 2 m resampled 8 m DEM | `dem_source` and `lidar_share` flags (`lidarspec.py`) |

## 7. Gotchas

1. Midpoint geology is valley-fill for most runs (section 4). Do not read "bed rock" as the rock of the bed.
2. `HARD_ROCKGROUPS` misses about 2,560 resistant-rock units (semischist, gneisses, granodiorite, quartzite, chert,
   argillite, dolerite, ...), and every sandstone and conglomerate is soft.
3. `rockclass` "clastic sediment" covers gravel, greywacke and (most often) limestone units.
4. `rock_age` (from `absmin_ma`) is mainly a cover flag: median 0.0 Ma for guide reaches.
5. Reference-area signatures (97 % hard in Kaimai) were local; card v1 was at chance nationally.
6. `posacc_m` is 250 m and reaches are ~250 m long: a midpoint near a contact is a coin toss.
7. 8 m sections only rank like LiDAR at the 10-20 m stages; flood hydraulics add nothing beyond MAF and gradient.
8. LiDAR stages are above the capture water surface; hydro-flattened rivers look like boxes (`x1_b` near 0).
9. Bankfull width = 4.0 x MAF^0.5 is an operational NZ choice that sets the confinement classes and so the headline
   metric.
10. GNS and NIWA merged into Earth Sciences New Zealand on 1 July 2025: URLs may move (`docs/data-sources.md`).

## 8. Open questions

| # | Question |
|---|---|
| NZ1 | Replace the `hard_rock` string list with the per-group mapping of section 5 (and re-train v5) before any port, so that the transferable classes are tested where the labels are? |
| NZ2 | Add `wall_rf_lith` / `wall_dist_m` (nearest consolidated unit within 500 m) and a length-weighted share along each reach instead of the midpoint? |
| NZ3 | Use the GNS faults and landslide layers as candidate features (distance to an active fault; landslide units along the reach)? |
| NZ4 | Read `replith_uri` and `repage_uri` too (two more fields in `GEOLOGY_FIELDS`), so NZ carries the CGI terms the other countries will be mapped to? |

## 9. Sources (accessed 2026-11-29)

- GNS FeatureServer, layer 55 fields and description (V):
  https://gis.gns.cri.nz/server/rest/services/NZL_GNS_250K_Geology_2023/NZL_GNS_250K_geology_FeatureService_NZ/FeatureServer/55?f=json
- GNS service item info, licence text (V):
  https://gis.gns.cri.nz/server/rest/services/NZL_GNS_250K_Geology_2023/NZL_GNS_250K_geology_FeatureService_NZ/FeatureServer/info/iteminfo?f=json
- Dataset DOIs: https://doi.org/10.21420/5XTJ-5718 (information) and https://doi.org/10.21420/8BEH-6P24 (data)
- Older service: https://gis.gns.cri.nz/server/rest/services/NZL_GNS_250K_Geology_2014/NZL_GNS_250K_geology_FeatureService/FeatureServer
- QMAP sheets: https://www.gns.cri.nz/data-and-resources/digital-qmap-geological-maps-at-1250000/
- Repository files: `src/river_finder/context.py`, `ml.py`, `reachtype.py`, `reaches.py`, `scoring.py`, `xsec.py`,
  `xsec1m.py`, `lidarspec.py`, `nz1m.py`, `nz1mjoin.py`, `national.py`, `web/core/credits.js`; `models/v5.json`;
  `docs/cross-sections.md`, `docs/cross-sections-1m.md`, `docs/PLAN.md`, `docs/data-sources.md`;
  `data/nz/geology.gpkg`, `data/nz1m/ml_table.pkl` (local, gitignored)
