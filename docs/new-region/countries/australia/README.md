# Australia: readiness overview

The Australia summary for river-finder's new-region playbook. It is built only from the ten axis files in this folder
(`01`-`10`) and from sections 3 (evaluation criteria) and 7 (open questions) of the main reports in
[`../../`](../../). The New Zealand reference is in [`../new-zealand/`](../new-zealand/). Written 2026-11-29. No new
research was done for this page.

**How far this was verified.** The research session could not reach most Australian hosts, and its web-search budget
ran out. The axis files use different tags, and this page keeps them:

| Meaning | Tags in the axis files |
|---|---|
| Read directly in the session | [probe] (01), [V] (02), V-pkg (04, client-library code), VERIFIED and DOC (05), V-probe (07), V (08, schema only), P and D (09) |
| Secondary source read in the session | E (09: OSM editor-layer index) |
| Search-engine extract only (page not opened) | [search] (01), [S] / S (02, 06, 08), V-s (03), V-web (04), SEARCH (05) |
| Prior knowledge, not checked | UNVERIFIED, [U], U |

## 1. Verdict

Australia can be ported at a reduced tier, but it is not ready to publish. The national layers that the pipeline
needs first are CC BY 4.0, and the key ones were read directly: GA's 1" DEM-H (one COG on S3, [probe]) and ECMWF IFS
plus SILO for rain (VERIFIED). The BoM Geofabric gives a network like REC2 ([S]). The three biggest blockers are these.
(1) No known-run source has terms that allow training, map display and a published label file. (2) Access law is
entirely UNVERIFIED, and water-supply no-entry zones sit in the terrain that the model favours. (3) No per-reach flood
statistic exists, and floods are skewed and many streams are intermittent. Start with the owner's permission requests
and a verification pass on the hosts in §9. Then run a pilot in NSW or Tasmania (§6) at tier T2 (30 m DEM-H and
harmonised geology), with 1 m LiDAR only where the ELVIS coverage and licences allow it.

## 2. Axis table

Readiness uses each axis file's own criteria (main report §3): **Ready** = the must-haves are met by a recommended
source; **Workable with gaps** = met with a fallback, a reduced tier or open licence checks; **Blocker** = a must-have
fails until someone outside the pipeline acts; **Unknown** = too little verified to judge. Verification: **Verified** =
recommended sources read directly; **Partly** = some read directly, the rest search or prior knowledge;
**Unverified** = search or prior knowledge only.

| # | Axis | Recommended source(s) | Resolution / coverage | Licence | Readiness | Verification | File |
|---|---|---|---|---|---|---|---|
| 01 | Terrain | State LiDAR DEMs through **ELVIS** (tier A); GA **SRTM 1" DEM-H** for the national scan and gaps (B); GA 5 m LiDAR DEM / HDEM 5 m (B') | ELVIS: mostly 1 m, some 2 m, project-based; national coverage % not found [search]. DEM-H: ~30 m, whole continent [probe]. GA 5 m: ~245,000 km², 2001-2015 [search] | DEM-H CC BY 4.0 [probe]. State LiDAR: CC BY 4.0, CC BY 3.0 AU, "Not Specified", NC (Vic, secondary source), paid or on request, by state [search] | Workable with gaps (tier 2-3 now; tier-1 coverage unknown; no streaming) | Partly | [01-terrain.md](01-terrain.md) |
| 02 | Hydrography | **BoM Geofabric V3.x** SH Network + Surface Catchments; Hydrology Reporting Catchments; state hydro lines (Vicmap Hydro, NSW Hydrography, Qld, theLIST); Composite Gazetteer [U] | National; V3 on the 1" DEM, cartography ~1:100k [S]; state lines 1:4k-1:250k [U] | Geofabric CC BY 4.0 [S]; Vicmap Hydro CC BY 4.0 [S]; GA Surface Hydrology Lines "Not Specified" [S] | Workable with gaps (independence: V3 may share DEM-H lineage) | Unverified ([S]/[U]; only OSM samples [V]) | [02-hydrography.md](02-hydrography.md) |
| 03 | Known runs | **PaddleNSW Waterways Guide** (with permission), then **WikiRiver** (ask the operator); Hydro Tasmania releases as `dam_release` | Waterways Guide starts in NSW, "less information in other States"; WikiRiver NSW, Vic, Qld, Tasmania not seen (V-s). Counts not found | Waterways Guide "copyright © Paddle NSW Inc."; WikiRiver licence not found; Rivermap CC BY-SA 4.0, AU coverage UNVERIFIED | **Blocker** [^b03] | Unverified (V-s only) | [03-known-runs.md](03-known-runs.md) |
| 04 | Flow / floods | **Own regression** on BoM Water Data Online (WDO) annual maxima at unregulated gauges (HRS 467, CAMELS-AUS v2 561), checked against ARR **RFFE**; KiWIS/SOS2 for gauges; state portals for live flow | ~3,500 WDO stations (V-web); RFFE ~0.5-1,000 km², one catchment at a time (UNVERIFIED); no per-reach layer | WDO CC BY (3.0 AU on data.gov.au), per-owner terms (V-web); RFFE output UNVERIFIED | Workable with gaps (no per-reach product; skewed floods) | Partly (V-pkg, V-web; RFFE and states UNVERIFIED) | [04-flow-floods.md](04-flow-floods.md) |
| 05 | Rainfall | **ECMWF IFS HRES** (0.1° open data or Open-Meteo hourly) for the forecast and the short-lead "observed" proxy, as in NZ; **SILO** daily grids for checks; IMERG optional | 0.1° / ~9 km hourly (VERIFIED); SILO 0.05° daily, all of Australia (VERIFIED) | IFS CC BY 4.0; SILO CC BY 4.0 plus an indemnity clause (VERIFIED); BoM radar paid or under a data licence agreement (SEARCH) | Ready (NZ method); gauge scaling has open licence checks | Partly (IFS, SILO VERIFIED; BoM SEARCH/UNVERIFIED) | [05-rainfall.md](05-rainfall.md) |
| 06 | Geology / channel | GA **Surface Geology 1:1M**; state seamless maps (NSW Seamless, Vic 1:50k, Qld surface + solid, Tas 1:25k/1:250k); **NSW River Styles**; MrVBF; Weathering Intensity Index | 1:1M national; states 1:25k-1:250k (scales partly UNVERIFIED); River Styles > 220,000 km (S) | GA CC BY 4.0 on the main record (S); state statements conflict (CC BY 4.0, 3.0 AU, "Not Specified", Vic "licence agreement") (S) | Workable with gaps (Victorian licence line to clarify) | Unverified (S only) | [06-geology-channel.md](06-geology-channel.md) |
| 07 | Barriers / hydro | **Hand-built config** per scheme (Hydro Tasmania, Snowy Hydro; ~10-15 schemes) + OSM; ANCOLD register + GDW for large dams; GPPD + OSM for plants; DEA Waterbodies | OSM: 4,426 dams, 1,587 weirs, 101 hydro plants; GPPD: 73 hydro plants, frozen 2021 (V-probe) | OSM ODbL; GPPD, GDW CC BY 4.0; ANCOLD UNVERIFIED; operator pages copyright (facts usable) | Workable with gaps (Tasmania hardest) | Partly (V-probe; schemes UNVERIFIED) | [07-barriers-hydro.md](07-barriers-hydro.md) |
| 08 | Access / law | State tenure and parks (**CAPAD** instead of WDPA; Qld DCDB, Tas LIST, Vicmap, NSW); no-go masks (WaterNSW Special Areas, Melbourne closed catchments, WA PDWSA); OSM/Overture tracks and gates | National + per state (U) | CAPAD CC BY 4.0 (U); state data CC BY (U); OSM ODbL; Aboriginal heritage registers restricted | Unknown (gates every published lead) | Unverified (every legal row U) | [08-access-law.md](08-access-law.md) |
| 09 | Imagery / base maps | **EOxCloudless 2025** national satellite; NSW Imagery + Imagery Dates and Qld `_AllUsers` where open; DEA Sentinel-2 by date; own hillshade; OpenFreeMap or state topo; deep links | EOX 10 m: tiles over the Snowy Mountains and the Franklin return 200 (P); NSW z21, Qld z20 (E); nothing verified for SA, WA, NT | EOX CC BY-NC-SA 4.0 (D); DEA CC BY 4.0 (D); NSW CC BY 4.0 vs CC BY-ND 4.0 (UNVERIFIED) | Workable with gaps | Partly (EOX P, DEA D; states E/UNVERIFIED) | [09-imagery-basemaps.md](09-imagery-basemaps.md) |
| 10 | Model transfer | Declared restricted domain (humid east + Tasmania); NZ rebuilt at ~30 m; zero-shot T2 + AOA; pooled NZ + AU with LOCO; fine-tune at ≥ 20-50 AU rivers | T2 nationally, T3 only in LiDAR blocks; ~150-300 grade 2+ sections (UNVERIFIED) | inherits 01-06 | Workable with gaps (needs 03 labels and 04 flood index) | Unverified | [10-model-transfer.md](10-model-transfer.md) |

[^b03]: The first must-have of the main report ([`../../03-known-runs.md`](../../03-known-runs.md) §3.1) is a
primary source whose licence or written permission covers training labels, map display and a published label file.
Without one, "do not train a country model; at most transfer the NZ model and show leads". The Waterways Guide
needs written permission ("no copying ... without consent"; programmatic access only through its API; its
user-contribution licence is stated as CC BY-NC-SA on one page and CC BY-SA on another). WikiRiver has no visible
operator or licence. **Unblock**: the owner asks PaddleNSW and WikiRiver (agents may not contact anyone) and asks
Rivermap whether it holds Australian sections. A test-only role needs ≥ 40 rivers and a narrower permission.

## 3. Per-state differences

Whitewater weight is from 01 (prior knowledge, UNVERIFIED). Data axes:

| State | Whitewater | Terrain (01) | Hydro lines (02) | Geology (06) | Imagery (09) |
|---|---|---|---|---|---|
| **NSW** | High: Nymboida, Mann, Clarence, Gwydir, Shoalhaven, Barrington, Tumut, Snowy | Project-based LiDAR, 1-2 m DEMs, LAZ; free in ELVIS; licence conflicts (CC BY 3.0 AU, "Creative Commons Attribution", "Not Specified") [search] | NSW Hydrography 1:4k-1:100k; Water Regulation Hydro Line with Strahler order [U] | Seamless Geology v2.5 (CC BY 4.0 per v2.6 metadata; mirror CC BY 3.0 AU); **River Styles** (S) | NSW Imagery z21 + **Imagery Dates**; historical 1943-2013; flood flights (E). CC BY vs CC BY-ND (UNVERIFIED) |
| **Vic** | High: Mitta Mitta, Kiewa, Mitchell, Thomson, Howqua, Big River, Snowy | Vicmap 10 m statewide; LiDAR on ~60 % of land; 1 m footprints CC BY 3.0 AU, free snippets only; point clouds paid; CC BY-NC per a secondary source [UNVERIFIED]. "The most restrictive state for 1 m data" | Vicmap Hydro CC BY 4.0 [S], 1:25k [U]; OSM here is a Vicmap import [V] | 50K/250K WFS; DataVic CC BY 4.0 vs "Crown copyright ... licence agreement" (S) | Vicmap Basemap aerial (UNVERIFIED, not in ELI); open vector WMS (E) |
| **Qld** | Medium-high: Tully, Barron, North Johnstone, Russell, Mulgrave | LiDAR free in ELVIS only when > 3 years old; newer sold; CC BY 4.0 / 3.0 AU mixed [search] | Watercourses 1:25k-1:250k [U] | Detailed surface **and solid** geology, CC BY 4.0 per GA catalogue (S) | `_AllUsers` WMTS z20 (E); no date layer; licence UNVERIFIED |
| **Tas** | Very high: Franklin, Gordon, Collingwood, Picton, Huon, Weld, Mersey, Forth, Leven, North Esk | 2 m DEM (~65 % LiDAR, 10 m elsewhere); many records "Not Specified"; community COG CC BY 3.0 AU; no LiDAR found for the south-west wilderness; Hydro Tasmania LiDAR on request; own AHD | theLIST 1:25k [U]; CFEV [U]; OSM nearly empty (87 lines in a west-Tas box) [V] | MRT 1:25k on ~50 %, 1:250k elsewhere; CC BY 3.0 AU (S) | Orthophoto UNVERIFIED (not in ELI); LIST Topographic z18 (E) |
| SA | Low | ELVIS CC BY (3.0 AU on the mirror) | 1:50k [U] | SARIG 1:100k; licence UNVERIFIED | none verified |
| WA | Low (Murray near Dwellingup, Collie; seasonal) | Landgate: some resources open, some paid | DWER-031 [U] | separate bedrock and Cenozoic layers (S) | Landgate, likely subscription (UNVERIFIED) |
| NT | Very low | GA 5 m zips; DLPE "Creative Commons" (2017 page); guest login | 1:250k [U] | NTGS (UNVERIFIED) | none verified |
| ACT | Low-medium (Cotter, Murrumbidgee) | LiDAR 2015 + 2020, whole territory, **CC BY 4.0** [search] | 1:10k-1:25k [U] | Canberra 1:100k sheet | ACTmapi dated releases (E) |

Operations axes (all UNVERIFIED unless marked):

| State | Gauges, live flow (04) | Hydro schemes, releases (07) | No-go zones, parks, liability (08, all U) |
|---|---|---|---|
| **NSW** | WaterNSW real-time (KISTERS; developer API with key reported); flows often in **ML/d** | Snowy Mountains Scheme, Shoalhaven; Snowy environmental flows; Tumut, Murray below Khancoban | **WaterNSW Special Areas, Schedule 1 = no entry** (Warragamba, Metropolitan, Woronora, Blue Mountains, Shoalhaven); wild rivers (Kowmung); Civil Liability Act 2002 ss 5L-5M |
| **Vic** | DEECA WMIS | Kiewa, Eildon, Dartmouth; Mitta Mitta below Dartmouth, Thomson, King below Lake William Hovell (V-s for the King) | **Melbourne closed catchments** (upper Yarra, O'Shannassy, Maroondah, Thomson); licensed Crown frontages open for recreation; alpine seasonal road closures; Wrongs Act Part X |
| **Qld** | WMIP (Hydstra JSON) | Tully (Koombooloomba/Kareeya), Barron Gorge | Wet Tropics plan; commercial rafting permits; cultural-heritage duty of care; Civil Liability Act 2003 s 19 |
| **Tas** | NRE Tas; Hydro Tasmania (terms unknown) | Hydro Tasmania (~30 stations, ~50 major dams); release calendar: Mersey, Forth, King, Cataract Gorge, Woodwards Canal (V-s; 2026 without Mersey and Forth) | TWWHA Management Plan 2016 (registration, group size, fuel stoves); park pass; Civil Liability Act 2002 s 20 |
| SA | Water Data SA | — | SA Water reserves partly opened |
| WA | WIR | Harvey and Collie dam-fed (V-s) | **PDWSA** protection (~2 km) and prohibited zones |
| NT | Aquarius portal | — | Nitmiluk canoe permits; Sacred Sites Act; crocodiles |
| ACT | via WDO (station 410730, V-pkg) | — | Cotter catchment restrictions |

Time zones and daylight saving differ by state: AWST, ACST, AEST; daylight saving in NSW, Victoria, Tasmania, SA and
the ACT, not in Queensland, the NT or WA (04, 05).

## 4. Blockers and biggest risks, ranked

| Rank | Blocker or risk | Axis | Why it matters | What would unblock it |
|---|---|---|---|---|
| 1 | No licensed primary label source | 03, 10 | No training, no published labels; the transfer test needs ≥ 30 test rivers in ≥ 3 states | Owner asks PaddleNSW (fields only), WikiRiver and Rivermap; local paddlers name 1-3 unlisted test runs |
| 2 | Access law entirely unverified; no-go zones in steep, wet, roadless catchments | 08 | The model favours these zones; entry is banned and fined | Verification pass on the legislation and agency hosts; build the no-go masks before any lead; `not_checked` as the default status |
| 3 | No per-reach flood index; skewed and intermittent floods | 04, 10 | MAF is NZ's top feature (30 % of gain); RFFE is not bulk-usable (UNVERIFIED) | Own regression on WDO peak maxima of unregulated gauges; check the series are instantaneous peaks; choose median or mean; rebuild NZ with the same product |
| 4 | 1 m LiDAR: unknown coverage, mixed licences, no streaming | 01 | Tier-1 features (`x1_*`, steps) only where free LiDAR exists; ~110 GB (Tas) to ~1.3 TB (NSW) of converted COGs; a 15 GB order cap is reported [UNVERIFIED] | Download the ELVIS and state coverage indexes and compute the share of mountain reach km (01 §6); per-survey licence register; disk decision; DEM-H for the gaps |
| 5 | Regulation in the classic regions | 07, 04 | Diverted reaches look like big rivers; release-only runs have wrong natural flood statistics; Tasmania is "the hardest region" | Hand-built Hydro Tasmania and Snowy configs; a `dam_release` policy |
| 6 | NZ-specific code (CRS, datums, thresholds) | 01, 02 | EPSG:2193 hard-coded 103 times; 8 MGA zones; 2 AHDs | §5 changes before any pilot run |
| 7 | Licence statements that disagree between portals | 01, 02, 06, 09 | NSW imagery ND clause; Victorian geology "licence agreement"; "Not Specified" listings | Written answers from the providers |
| 8 | Arid background inflates metrics | 10, 02 | ~19 M domain reaches nationally, 0.03-0.09 % positive (UNVERIFIED) | A declared humid domain; size-matched and style × size AUC |
| 9 | BoM terms for gauges and radar | 05, 04 | Gauge scale factors and any radar product need clear terms; FTP-only products; cloud IPs reportedly refused (UNVERIFIED) | IFS proxy at launch; SILO daily factors; owner contacts BoM |
| 10 | Geofabric lineage may be circular | 02 | V3 is said to use the 1" DEM [S]; validating DEM-H routing against it proves little | State 1:25k lines and gauge catchment areas as the independent checks |

## 5. Code changes this country needs

| Area | Change | Axis |
|---|---|---|
| CRS and tiling | Make the CRS, tile origin and grid configurable (EPSG:2193 appears 103 times in ~25 modules). Process each region in its own GDA2020 MGA zone (EPSG:7849-7856), which is conformal like NZTM; national Albers (EPSG:3577/9473) is not | 01, 02, 07 |
| Horizontal datum | Reproject GDA94 sources (GA 5 m zips, older surveys) to GDA2020: the 1.5-1.8 m shift [UNVERIFIED] moves a 2 m channel by one cell and spoils survey seams | 01, 06 |
| Vertical datum | One datum per region: mainland AHD71 vs AHD (Tasmania) 1983 [UNVERIFIED]; AUSGeoid2020 or AVWS for ellipsoidal heights; EGM96 (DEM-H, [UNVERIFIED]) and EGM2008 (Copernicus) offsets at seams | 01 |
| Sea and tide rules | `SEA_MAX_Z` 10 m (`nz1m.py:74`) and `TIDAL_MAX_M` 1 m (`nz1m.py:75`) fail at ~11 m Kimberley tides and the ~−15 m AHD bed of Kati Thanda–Lake Eyre [U]: use connectivity to the open sea. `_mask_sea` needs a coastline (GA COAST 100K or OSM), because no land-only 8 m DEM exists | 01, 02 |
| Terrain reader | ELVIS has no STAC or COG: add order → download → convert to a local LERC COG mosaic (512 blocks) → stream → delete. `lidarpipe.stream` reads DEM-H once the CRS is configurable. Record licence, `lidar_year` and `dem_source` per survey. DEM-H is `AREA_OR_POINT=Area`, Copernicus `Point`: a half-cell shift [probe] | 01 |
| Water flags | Recalibrate `lidarpipe.water_flags` and the lake-hole rules per survey; do not burn mapped streams at 2 m | 01 |
| Reference network | Geofabric reader (`HydroID` → `NextDownID`, flow-split table, catchment per segment) in place of REC2; carry `Perennial`; drop irrigation channels; flag inter-basin transfers, do not route them; check V2 vs V3 ids before joins | 02 |
| Names | `models.norm_river`: add Rivulet, Brook, Gully, Billabong, Anabranch; split dual names at the slash [U] | 02 |
| Known-run import | `research._lonlat` accepts NZ coordinates only (`research.py:101-113`); NZ region aliases and filters (`research.py:54-64`, `national.py:303`); the grade parser reads WikiRiver "5 (p)" as NaN; add a `dam_release` tag | 03 |
| Flow | KiWIS/SOS2 adapter; ML/d → m³/s (1 m³/s = 86.4 ML/d); AEP index and `MAF ≈ Q2 + 0.112 · (Q10 − Q2)` as a first guess; water year; zero-flow years break log transforms; KiWIS returns UTC unless `keep_tz` (V-pkg) | 04 |
| Rain | New IFS window in `config/rainfall.toml` (national 0.1° ≈ 421 x 356 cells, ~8x NZ) or regional windows; gauge adapters; daily totals to 9 am local standard time [UNVERIFIED per source]; three zones and per-state daylight saving; lag test against IFS; snowfall (`sf`) | 05 |
| Geology | Map lithologies to the harmonised classes (`rf_lith`, main report 06 §3.2); `context.HARD_ROCKGROUPS` uses NZ terms; unseen categories silently become "other" (`ml.py:971`); clip `rock_age` (> 1,000 Ma); keep source scale per polygon; Weathering Intensity correction; recalibrate `BANKFULL_A` | 06, 10 |
| Hydro | Hand configs like `config/hydro.toml` for Hydro Tasmania and Snowy Hydro; snap dam lines at the river crossing, not the centroid; `hydro_risk` for unmodelled intakes | 07 |
| Access | `jurisdiction` field in the rule table; conditional access (`when.during`), which the NZ code ignores; gates (`gate`, `lift_gate`) and Overture `access_restrictions` per mode, so locked management trails do not count in `d_track_m`; "4WD or management track" label | 08 |
| Imagery | One MapLibre source per state with `bounds`, EOX underneath; ArcGIS caches are `{z}/{y}/{x}`; DEA through WMS `{bbox-epsg-3857}`, hidden below zoom 5.9/6.9 (D); per-jurisdiction attribution in `credits.js`; UTC capture times to local dates | 09 |
| Model | Written domain rule; NZ rebuilt at ~30 m; a recipe without `x1_*` outside LiDAR (no mixed resolutions without a resolution feature); sub-basin folds (the Murray-Darling would be one fold); LORO by state with Tasmania split west/east; river-level weights | 10 |

## 6. Suggested first pilot area

The axis files do not agree. The options:

| Option | Favoured by | For (from the files) | Against (from the files) |
|---|---|---|---|
| **Tasmania** west and north-west | 02, 03, 10 (first); 04, 06 (with NSW); 01 (one of three options) | Highest whitewater density (01); terrain most like the NZ West Coast and Fiordland, the likeliest AOA overlap (10); statewide 2 m DEM; 1:25k geology on half the state; Hydro Tasmania release calendar | No LiDAR found in the south-west wilderness; heaviest hydro regulation (07: "the hardest region"); OSM nearly empty; not seen on WikiRiver; imagery terms unverified; many records "Not Specified" |
| **NSW** northern escarpment (Nymboida, Mann, Clarence) | 06 (with Tas), 09, 04 (with Tas), main report 08 (NSW or Vic), 01 (with Qld) | Home state of the Waterways Guide; WikiRiver coverage; the only state with imagery date footprints; Seamless Geology and River Styles; free ELVIS LiDAR; WaterNSW real-time | LiDAR and imagery licence statements conflict; WaterNSW Special Areas must be masked first; ML/d units |
| Victorian and NSW **Alps** | 01 (option); 08 (NSW or Vic) | High whitewater; Vicmap Hydro CC BY 4.0 | Vic is "the most restrictive state for 1 m data"; Snowy scheme and release-only runs; closed Melbourne catchments; snow |
| Queensland **Wet Tropics** | 09 (with NSW); 01 (option, "likely best open LiDAR") | Public `_AllUsers` imagery (E); solid geology layer | Newest LiDAR is sold; Tully and Barron are release runs; IFS timing is poor for tropical convection |

**Reading of the files (not a decision):** for data readiness and labels, NSW's northern escarpment leads; for model
transfer, Tasmania leads. Tasmania also needs the Hydro Tasmania config first (07). Whichever is chosen, step 1 is
the LiDAR coverage count in 01 §6.

## 7. Licence posture

| Class | Australian sources | Effect on the published site |
|---|---|---|
| CC BY 4.0 / public domain | DEM-H [probe], Geofabric [S], ECMWF IFS and the Open-Meteo copy, ICON, GFS (public domain, UNVERIFIED wording), DEA, GPPD, GDW, ACT LiDAR, Vicmap Hydro, NSW Seamless v2.6, Qld geology, CAPAD (U) | Attribution per custodian |
| CC BY 3.0 AU | NSW LiDAR records, Vic 1 m footprints, Tas 2 m DEM (community copy), MRT geology, WA DMIRS-078, WDO on data.gov.au | 06: fits the site alongside 4.0; record the version per source |
| "Not Specified" or conflicting | GA Surface Hydrology Lines, many theLIST records, GA records harvested to data.gov.au | Resolve with the provider before publishing |
| Non-commercial | **EOxCloudless 2025** (NC-SA), FABDEM (NC-SA, cross-check only), Victorian ELVIS data (CC BY-NC, secondary source [UNVERIFIED]), Waterways Guide user contributions on one page (NC-SA) | Acceptable only by owner decision; NZ is already non-commercial through NIWA |
| Share-alike / ODbL | OSM via Overture (dams, weirs, waterfalls, tracks, gates); OpenFreeMap data; Rivermap and RiverApp (CC BY-SA 4.0); UKMO (CC BY-SA 4.0, not recommended); EOX and FABDEM | SA binds derived published data: keep OSM-derived columns in separate files under ODbL (main report 07, Q2 default) |
| No-derivatives | NSW Imagery (CC BY-ND 4.0 on a 2022 sheet vs CC BY 4.0 on the copyright page, UNVERIFIED) | Live tiles only, no pre-rendered images, until clarified |
| Permission-only / copyright | Waterways Guide, WikiRiver, club pages and guidebooks; Hydro Tasmania LiDAR; BoM radar and "other specialised data" (data licence agreement); Victorian geology "licence agreement" line; ANCOLD (unknown); per-owner WDO series; Hydro Tasmania and Snowy Hydro pages (facts only) | The owner asks; agents cannot contact anyone. Australian copyright has no fair use and no TDM exception (UNVERIFIED) |
| Paid / registered | Qld LiDAR < 3 years; Vic point clouds; part of WA Landgate; BoM real-time radar and Rainfields (Registered User fee $1,271, FTP $1,220; SEARCH); Nearmap, MetroMap | Out of scope for a free site unless the owner decides otherwise |
| Login / key | IMERG (Earthdata), GSMaP (JAXA), WaterNSW developer API (reported), NT guest login | Unattended rebuilds need stored tokens |
| Indemnity | SILO GeoTIFF tags: "continually indemnify the State of Queensland" (VERIFIED) | Owner decision |
| Restricted: do not use | AHIMS (NSW), ACHRIS (Vic) Aboriginal heritage registers | Never use or infer sites |

What this means: the national core is CC BY 4.0, so an Australian reach table can be published with attribution
per custodian if OSM-derived columns and EOX images stay in separate files. EOX keeps the site non-commercial; a
commercial site would need EOX 2016 or ESA WorldCover as the satellite fallback (main report 09, Q1). The labels
decide the licence of the published label file: Rivermap would make it share-alike, and the PaddleNSW answer is
unknown.

## 8. Open questions for the owner

| # | Question | Axes | Suggested default in the reports |
|---|---|---|---|
| 1 | Which pilot area or states first? Leave out the arid interior and endorheic basins? | 01, 02, 03, 04, 06, 08, 09, 10 | §6 options; restrict to the humid east and Tasmania (02, 05, 10) |
| 2 | Model domain rule: aridity index, flood size, or named regions? | 10, 02 | A written, declared rule, not a hidden filter (10) |
| 3 | Accept non-commercial terrain or imagery (Vic CC BY-NC if confirmed, FABDEM, EOX) and share-alike or ODbL outputs? | 01, 03, 07, 09 | EOX as the national satellite base (09); OSM-derived classes under ODbL (main 07 Q2) |
| 4 | Pay for or request restricted data (Qld LiDAR < 3 years, Hydro Tasmania LiDAR, Vic point clouds, Rainfields)? | 01, 05 | None given |
| 5 | Accept ~30 m DEM-H in LiDAR gaps, or limit the model to LiDAR reaches or wait for LiDAR? | 01, 10 | Transfer at T2; T3 only in LiDAR blocks (10) |
| 6 | Disk and machine for the ELVIS order-and-convert route (hundreds of GB per region)? | 01 | None given |
| 7 | Ask PaddleNSW and WikiRiver for permission (fields only; labels, display, published file), and Rivermap about Australian sections? | 03 | Links only for WikiRiver until it answers |
| 8 | Contact ARR (RFFE batch or parameters) and BoM (KiWIS for a public site; Rainfields and ACCESS terms)? | 04, 05 | Own regression, RFFE as a check (04) |
| 9 | Release-only runs (Tully, Mitta Mitta, Thomson, Hydro Tasmania): positives, held out, or a "regulated" class? | 03, 04, 07, 10 | Tag `dam_release` (03); show as a note plus source link (main 07 Q6) |
| 10 | Flood index: median (50 % AEP) or mean annual flood, and which product for a pooled model? | 04, 10 | Compute both side by side (04) |
| 11 | Non-perennial streams: filter, flag or feature? | 02 | Carry `Perennial` as a feature or filter (02) |
| 12 | Geofabric V3 as the reference despite its possible DEM-H lineage, or gauge catchments as the headline check? | 02 | If circular: state 1:25k lines and gauge areas (02) |
| 13 | GDA2020 with one MGA zone per region, or one national Albers grid? | 01, 02 | MGA zone per region (01) |
| 14 | How to show Aboriginal and dual names? | 02 | None given |
| 15 | Rain: model-only past 24 h at launch; Earthdata for IMERG; which gauge sources may be published; SILO indemnity; national grid or regional windows? | 05 | IFS proxy as in NZ; SILO daily factors if no licensed gauges |
| 16 | Geology: accept CC BY 3.0 AU; ask GSV about its licence-agreement line; Qld solid geology or one nearest-bedrock rule; River Styles as a check? | 06 | NSW and Tasmania first; CC BY 3.0 AU fits (06) |
| 17 | Hydro: Hydro Tasmania config first; request the ANCOLD register; Snowy aqueduct intakes one by one or `hydro_risk`? | 07 | Hand config as in NZ; `take = 1`, flagged (07) |
| 18 | Access: hide or grey water-supply no-go zones; minimal-impact notes in World Heritage and wild-river areas; CAPAD instead of WDPA; contact Paddle Australia about closures and Traditional Owner requests? | 08 | No-go leads excluded (08 §4); `not_checked` default (main 08 Q2) |
| 19 | Imagery: ask NSW (BY vs BY-ND), Land Tasmania and Victoria about public web use; DEA Sentinel-2 as a layer; accept "date unknown" outside NSW? | 09 | Live NSW tiles only until clarified; EOX in the artifact (09) |
| 20 | Who reviews candidates (Tasmania, the Alps) and names 1-3 unlisted test runs; how are their answers licensed? | 03, 10 | ≥ 50 reviewed candidates for a precision estimate (10) |
| 21 | Allow the hosts in §9 and a fresh search budget for a verification pass? | all | Verify one country at a time when it is built (main 07 Q1) |

## 9. Hosts to allow for a verification pass

The union of the host lists in the axis files (axis numbers in brackets). The 02 and 06 files mark some hostnames
themselves as unverified. 03 and 10 give no list; 03's main sources are on `www.waterwaysguide.org.au`,
`wikiriver.com`, `rivermap.org` and `www.hydro.com.au`.

| Group | Hosts |
|---|---|
| Commonwealth | `www.ga.gov.au` (01), `ecat.ga.gov.au` (01, 02, 07), `services.ga.gov.au` (06, 07, 09), `elevation.fsdf.org.au` (01), `placenames.fsdf.org.au` (02), `ows.dea.ga.gov.au` (09), `data.gov.au` (01, 02, 05, 06, 07, 08), `digital.atlas.gov.au` (02, 07), `www.bom.gov.au` (02, 04, 05, 07), `reg.bom.gov.au` (05), `ftp.bom.gov.au` (05; FTP, not through the HTTPS proxy), `thredds.nci.org.au` (05), `rffe.arr-software.org` and `data.arr-software.org` (04), `dcceew.gov.au` (08), `www.mdba.gov.au` (07), `aemo.com.au` (07) |
| NSW | `www.spatial.nsw.gov.au` (01, 09), `portal.spatial.nsw.gov.au` (02, 09), `maps.six.nsw.gov.au` (09), `search.geoscience.nsw.gov.au` (06), `realtimedata.waternsw.com.au` (04, 07), `www.waternsw.com.au` (07) / `waternsw.com.au` (08), `water.dpie.nsw.gov.au` (07), `www.damsafety.nsw.gov.au` (07), `www.dpi.nsw.gov.au` (07), `nationalparks.nsw.gov.au` (08), `legislation.nsw.gov.au` (08), `www.snowyhydro.com.au` (07) |
| Victoria | `www.land.vic.gov.au` (01), `discover.data.vic.gov.au` (02, 06), `services6.arcgis.com` (02, Vicmap Hydro REST), `opendata.maps.vic.gov.au` (06, 09), `base.maps.vic.gov.au` (09), `data.water.vic.gov.au` (04), `www.g-mwater.com.au` (07), `www.melbournewater.com.au` (07) / `melbournewater.com.au` (08), `parks.vic.gov.au` (08), `legislation.vic.gov.au` (08) |
| Queensland | `www.business.qld.gov.au` (01), `qldspatial.information.qld.gov.au` (02), `spatial-img.information.qld.gov.au` and `spatial-gis.information.qld.gov.au` (09), `www.data.qld.gov.au` (09), `geoscience.data.qld.gov.au` (06), `water-monitoring.information.qld.gov.au` (04), `www.longpaddock.qld.gov.au` (05), `www.cleancoqueensland.com.au` (07), `parks.qld.gov.au` (08), `legislation.qld.gov.au` (08) |
| Tasmania | `listdata.thelist.tas.gov.au` (01, 07), `www.thelist.tas.gov.au` (02), `services.thelist.tas.gov.au` (09), `www.mrt.tas.gov.au` (06), `data.stategrowth.tas.gov.au` (06), `nre.tas.gov.au` (07), `www.hydro.com.au` (07), `parks.tas.gov.au` (08), `legislation.tas.gov.au` (08) |
| SA, WA | `water.data.sa.gov.au` (04), `location.sa.gov.au` (09), `legislation.sa.gov.au` (08); `catalogue.data.wa.gov.au` (01), `wir.water.wa.gov.au` (04), `www.landgate.wa.gov.au` (09), `legislation.wa.gov.au` (08) |
| Other | `source.coop` (01), `zenodo.org` (04), `gpm1.gesdisc.eosdis.nasa.gov` and `urs.earthdata.nasa.gov` (05), `www.ancold.org.au` (07), `openelectricity.org.au` (07), `www.globaldamwatch.org` and `figshare.com` (07) |

## 10. Where the files disagree

| Topic | One view | Other view |
|---|---|---|
| Pilot state | 02, 03, 10: Tasmania first | 06: NSW and Tasmania; 09: NSW or Queensland; main report 08: NSW or Victoria. 07 says axis 01 suggests Tasmania; 01 lists it as one of three options |
| Where most whitewater is | 04: NSW and Tasmania | 08: NSW and Victoria (Tasmania "the wildest"); 01 rates Tasmania "very high" |
| NZ sea and tide thresholds | 01: fine for AHD (whitewater regions) | 02: unsafe nationally (Kimberley tides, Lake Eyre below sea level) |
| Flood source | 04: own regression; RFFE as a check only | 10: MAF from RFFE or a global reanalysis, as the 2.33-year flood under Gumbel |
| Flood statistic | 04: median (50 % AEP) as the index, mean beside it | 10: an interpolated MAF |
| WDO for live flow | 04: KiWIS for recent values (delay UNVERIFIED) | 05: "WDO holds no real-time data" (SEARCH) |
| WDO licence | data.gov.au: CC BY 3.0 AU | BoM water licensing: CC BY 4.0 (04, 05) |
| Class balance | 10 §1: 0.02-0.05 % nationally, 0.5-1 % in a restricted domain | 10 §3 table: 0.03-0.09 % and 0.3-1 % |
| Terrain tier | 01: route at 2 m on state LiDAR in the whitewater regions | 10: T2 on ~30 m nationally |
| Projection | 01: one MGA zone per region | 02: open question, MGA or national Albers |
