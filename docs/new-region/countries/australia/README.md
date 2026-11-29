# Australia: readiness overview

The Australia summary for the new-region playbook. Built only from the ten axis files in this folder and from
sections 3 and 7 of the main reports in [`../../`](../../); the NZ reference is [`../new-zealand/`](../new-zealand/).
Written 2026-11-29; no new research.

**Verification tags are kept as the axis files use them.** Read directly in the session: [probe] (01), [V] (02),
V-pkg (04), VERIFIED and DOC (05), V-probe (07), P and D (09); E (09) is a secondary index read in the session.
Search extract only, page not opened: [search] (01), [S] / S (02, 06, 08), V-s (03), V-web (04), SEARCH (05).
Prior knowledge: UNVERIFIED, [U], U. Most Australian hosts were blocked and the search budget ran out.

## 1. Verdict

Australia can be ported at a reduced tier, but it is not ready to publish. The national core is CC BY 4.0 and partly
read directly: GA's 1" DEM-H as one COG on S3 ([probe]), ECMWF IFS and SILO for rain (VERIFIED), and the BoM Geofabric
as a REC2-like network ([S]). The biggest blockers: no known-run source whose terms allow training, display and a
published label file; access law that is entirely UNVERIFIED, with water-supply no-entry zones in the terrain the
model favours; and no per-reach flood statistic in a climate of skewed floods and intermittent streams. Start with
the owner's permission requests and a verification pass on the hosts in §9, then a NSW or Tasmania pilot (§6) at
tier T2 (30 m DEM-H, harmonised geology), with 1 m LiDAR only where ELVIS coverage and licences allow.

## 2. Axis table

Readiness follows each main report's §3: **Ready** = must-haves met; **Workable with gaps** = met with a fallback,
a lower tier or open licence checks; **Blocker** = a must-have fails until someone acts outside the pipeline;
**Unknown** = too little verified. Verification: **Verified** = recommended sources read directly; **Partly** = some;
**Unverified** = search or prior knowledge only.

| # | Axis | Recommended source(s) | Resolution / coverage | Licence | Readiness | Verification | File |
|---|---|---|---|---|---|---|---|
| 01 | Terrain | State LiDAR via **ELVIS**; GA **DEM-H 1"** for the national scan and gaps; GA 5 m LiDAR DEM between | ELVIS mostly 1 m, project-based, coverage % unknown [search]; DEM-H ~30 m, continent [probe] | DEM-H CC BY 4.0 [probe]; states mixed: CC BY 4.0 / 3.0 AU / "Not Specified" / NC / paid / on request [search] | Workable with gaps (no streaming; tier-1 coverage unknown) | Partly | [01](01-terrain.md) |
| 02 | Hydrography | **BoM Geofabric V3.x** network + catchments; state hydro lines for lines and names | National, ~1:100k, on the 1" DEM [S]; state lines 1:4k-1:250k [U] | Geofabric CC BY 4.0 [S]; GA Surface Hydrology Lines "Not Specified" [S] | Workable with gaps (lineage may be circular with DEM-H) | Unverified (only OSM samples [V]) | [02](02-hydrography.md) |
| 03 | Known runs | **PaddleNSW Waterways Guide** (permission), **WikiRiver** (ask); Hydro Tasmania releases | Guide strongest in NSW; WikiRiver NSW, Vic, Qld; Tasmania not seen; counts unknown (V-s) | "copyright © Paddle NSW Inc."; WikiRiver licence not found (V-s) | **Blocker** [^b03] | Unverified (V-s) | [03](03-known-runs.md) |
| 04 | Flow / floods | **Own regression** on WDO peak maxima at unregulated gauges (HRS 467, CAMELS-AUS v2 561); ARR **RFFE** as a check; KiWIS/SOS2 | ~3,500 WDO stations (V-web); no per-reach layer; RFFE ~0.5-1,000 km², single catchments (UNVERIFIED) | WDO CC BY, per-owner terms (V-web) | Workable with gaps | Partly (V-pkg, V-web) | [04](04-flow-floods.md) |
| 05 | Rainfall | **ECMWF IFS** forecast + short-lead "observed" proxy (NZ method); **SILO** daily checks | 0.1° / ~9 km hourly; SILO 0.05° daily (VERIFIED) | IFS CC BY 4.0; SILO CC BY 4.0 + indemnity (VERIFIED); BoM radar paid (SEARCH) | Ready (gauge scaling open) | Partly | [05](05-rainfall.md) |
| 06 | Geology / channel | GA **1:1M**; state seamless maps; **NSW River Styles**; MrVBF; Weathering Index | 1:1M national; states 1:25k-1:250k (S/UNVERIFIED) | GA CC BY 4.0 (S); states conflict, Vic "licence agreement" line (S) | Workable with gaps | Unverified (S) | [06](06-geology-channel.md) |
| 07 | Barriers / hydro | **Hand config** per scheme (Hydro Tasmania, Snowy; ~10-15) + OSM; ANCOLD + GDW; GPPD | OSM 4,426 dams, 1,587 weirs, 101 hydro plants; GPPD 73 (V-probe) | OSM ODbL; GPPD, GDW CC BY 4.0; ANCOLD UNVERIFIED | Workable with gaps (Tasmania hardest) | Partly (V-probe) | [07](07-barriers-hydro.md) |
| 08 | Access / law | **CAPAD** + state tenure; no-go masks (WaterNSW Special Areas, Melbourne catchments, WA PDWSA); OSM tracks, gates | National + per state (U) | CAPAD CC BY 4.0 (U); heritage registers restricted | Unknown (gates every lead) | Unverified (all U) | [08](08-access-law.md) |
| 09 | Imagery | **EOxCloudless 2025**; NSW and Qld aerial where open; DEA Sentinel-2; own hillshade | EOX 10 m, tiles return 200 over the Snowy and Franklin (P); NSW z21, Qld z20 (E) | EOX CC BY-NC-SA (D); DEA CC BY 4.0 (D); NSW BY vs BY-ND (UNVERIFIED) | Workable with gaps | Partly | [09](09-imagery-basemaps.md) |
| 10 | Model transfer | Restricted domain; NZ rebuilt at ~30 m; zero-shot T2 + AOA; pooled NZ + AU, LOCO | T2 nationally, T3 in LiDAR blocks; ~150-300 sections (UNVERIFIED) | inherits 01-06 | Workable with gaps (needs 03, 04) | Unverified | [10](10-model-transfer.md) |

[^b03]: Main report 03 §3.1: the primary source's licence or written permission must cover training labels, map
display and a published label file; without it, "do not train a country model; at most transfer the NZ model and
show leads". The Waterways Guide forbids copying without consent, allows programmatic access only through its API,
and states its contribution licence as CC BY-NC-SA on one page and CC BY-SA on another. WikiRiver shows no operator
or licence. **Unblock:** the owner asks PaddleNSW, WikiRiver and Rivermap (agents may not contact anyone). A
test-only role needs ≥ 40 rivers and a narrower permission.

## 3. Per-state differences

Whitewater weight from 01 (UNVERIFIED). Data axes:

| State | Whitewater | Terrain (01, [search]) | Lines (02) | Geology (06, S) | Imagery (09) |
|---|---|---|---|---|---|
| **NSW** | High (Nymboida, Mann, Shoalhaven, Snowy) | Project LiDAR, free in ELVIS; licence conflicts (CC BY 3.0 AU / "Not Specified") | NSW Hydrography 1:4k-1:100k [U] | Seamless v2.5 (CC BY 4.0 vs 3.0 AU); **River Styles** | Imagery z21 + **date footprints** (E); BY vs BY-ND |
| **Vic** | High (Mitta Mitta, Kiewa, Thomson, Big River) | 10 m statewide; LiDAR ~60 % of land; point clouds paid; CC BY-NC per a secondary source [UNVERIFIED]; "most restrictive" | Vicmap Hydro CC BY 4.0 [S]; OSM is its import [V] | 50K WFS; CC BY 4.0 vs "licence agreement" | Basemap aerial UNVERIFIED |
| **Qld** | Medium-high (Tully, Barron, N Johnstone) | Free only if > 3 years old; newer sold | 1:25k-1:250k [U] | Surface **and solid** layers, CC BY 4.0 | `_AllUsers` z20 (E); no dates |
| **Tas** | Very high (Franklin, Gordon, Picton, Mersey) | 2 m DEM (~65 % LiDAR, 10 m elsewhere); no LiDAR found in the south-west; Hydro Tas LiDAR on request; own AHD | theLIST 1:25k [U]; OSM nearly empty [V] | 1:25k on ~50 %, else 1:250k; CC BY 3.0 AU | Orthophoto UNVERIFIED; topo z18 (E) |
| SA / WA / NT | Low / low / very low | SA CC BY; WA partly paid; NT on request | [U] | WA bedrock + Cenozoic layers | none verified: EOX + links |
| ACT | Low-medium | Whole territory 2015 + 2020, **CC BY 4.0** | [U] | 1:100k sheet | dated releases (E) |

Operations axes (UNVERIFIED unless marked):

| State | Gauges (04) | Hydro and releases (07) | No-go zones and parks (08, U) |
|---|---|---|---|
| **NSW** | WaterNSW (developer API key reported); flows in **ML/d** | Snowy scheme, Shoalhaven; Snowy environmental flows | **WaterNSW Schedule 1 = no entry** (Warragamba, Blue Mountains, Shoalhaven); wild rivers |
| **Vic** | DEECA WMIS | Kiewa, Dartmouth; Mitta Mitta, Thomson, King (V-s) releases | **Melbourne closed catchments**; Crown frontages open; alpine road closures |
| **Qld** | WMIP | Tully (Koombooloomba), Barron Gorge | Wet Tropics plan; rafting permits |
| **Tas** | NRE Tas; Hydro Tasmania (terms unknown) | ~30 stations, ~50 dams; release calendar (V-s; 2026 without Mersey, Forth) | TWWHA plan: registration, group size; park pass |
| WA | WIR | Harvey, Collie dam-fed (V-s) | **PDWSA** protection and prohibited zones |
| NT, ACT | Aquarius; WDO | — | Nitmiluk permits; Cotter catchment |

Daylight saving applies in NSW, Victoria, Tasmania, SA and the ACT, not in Queensland, the NT or WA (05).

## 4. Blockers and biggest risks, ranked

| # | Blocker or risk | Axis | What would unblock it |
|---|---|---|---|
| 1 | No licensed label source; the transfer test needs ≥ 30 rivers in ≥ 3 states | 03, 10 | Owner's permission requests; 1-3 unlisted runs from local paddlers |
| 2 | Access law unverified; banned, fined no-go zones in the model's favourite terrain | 08 | Legislation hosts in a verification pass; no-go masks before any lead; default `not_checked` |
| 3 | No per-reach flood index; MAF is NZ's top feature (30 % of gain) | 04, 10 | Own regression on instantaneous peaks at unregulated gauges; choose median or mean; rebuild NZ with it |
| 4 | 1 m LiDAR: unknown coverage, mixed licences, no streaming; ~110 GB (Tas) to ~1.3 TB (NSW) converted; 15 GB order cap [UNVERIFIED] | 01 | Coverage count from the ELVIS and state indexes (01 §6); per-survey licences; disk; DEM-H in gaps |
| 5 | Regulation in the classic regions; release-only runs | 07, 04 | Hydro Tasmania and Snowy configs; `dam_release` policy |
| 6 | NZ-specific code: EPSG:2193 103 times, 8 MGA zones, 2 AHDs | 01, 02 | §5 before any pilot run |
| 7 | Portals disagree on licences (NSW imagery ND, Vic geology, "Not Specified") | 01, 02, 06, 09 | Written answers from providers |
| 8 | Arid background: ~19 M reaches, 0.03-0.09 % positive (UNVERIFIED) | 10 | Declared humid domain; size-matched metrics |
| 9 | BoM terms for gauges and radar; cloud IPs reportedly refused (UNVERIFIED) | 05 | IFS proxy at launch; SILO daily factors |
| 10 | Geofabric V3 may share DEM-H's lineage [S] | 02 | State 1:25k lines and gauge areas as checks |

## 5. Code changes this country needs

| Area | Change | Axis |
|---|---|---|
| CRS | Configurable CRS, tile origin and grid; one GDA2020 MGA zone per region (EPSG:7849-7856, conformal; Albers is not) | 01, 07 |
| Datums | Reproject GDA94 sources (1.5-1.8 m shift [UNVERIFIED]); one height datum per region (mainland vs Tasmanian AHD); geoid offsets at seams | 01, 06 |
| Sea, tides | `SEA_MAX_Z` and `TIDAL_MAX_M` (`nz1m.py:74-75`) fail at Kimberley tides (~11 m) and Lake Eyre (~−15 m AHD) [U]: use sea connectivity; `_mask_sea` needs a coastline | 01, 02 |
| Terrain | ELVIS order → download → LERC COG → stream → delete; licence, `lidar_year`, `dem_source` per survey; DEM-H `Area` vs Copernicus `Point` half-cell shift [probe]; recalibrate `lidarpipe.water_flags` per survey | 01 |
| Network | Geofabric reader (`HydroID` → `NextDownID`, flow splits) instead of REC2; `Perennial`; drop irrigation channels; flag inter-basin transfers | 02 |
| Names | `models.norm_river`: Rivulet, Brook, Gully, Billabong, Anabranch; split dual names at the slash [U] | 02 |
| Labels | `research._lonlat` NZ-only (`research.py:101-113`); NZ regions (`research.py:54-64`, `national.py:303`); "5 (p)" parses as NaN; `dam_release` tag | 03 |
| Flow | KiWIS/SOS2 adapter; ML/d ÷ 86.4; AEP index, `MAF ≈ Q2 + 0.112 · (Q10 − Q2)` first guess; water year; zero-flow years; UTC unless `keep_tz` | 04 |
| Rain | National or regional IFS window (0.1° ≈ 421 x 356 cells, ~8x NZ); gauge adapters; daily totals to 9 am local standard time (UNVERIFIED); three zones plus per-state daylight saving; snowfall `sf` | 05 |
| Geology | Map to `rf_lith`; `context.HARD_ROCKGROUPS` is NZ; unseen categories become "other" (`ml.py:971`); clip `rock_age`; scale per polygon; recalibrate `BANKFULL_A` | 06, 10 |
| Hydro, access | Hand hydro configs; snap dam lines at the river crossing; `jurisdiction` field; conditional access (`when.during`); gates and `access_restrictions` for `d_track_m` | 07, 08 |
| Imagery, model | Per-state MapLibre sources with `bounds`; `{z}/{y}/{x}`; DEA WMS hidden below zoom 5.9/6.9; domain rule; recipe without `x1_*`; sub-basin folds; LORO by state | 09, 10 |

## 6. Suggested first pilot area

The axis files differ:

| Option | Favoured by | For | Against |
|---|---|---|---|
| **Tasmania** west and north-west | 02, 03, 10; 04 and 06 with NSW; one of three options in 01 | Densest whitewater; most like the NZ West Coast, likeliest AOA overlap (10); 2 m DEM; 1:25k geology on half the state | No south-west LiDAR found; heaviest regulation, "the hardest region" (07); OSM nearly empty; not on WikiRiver; imagery unverified |
| **NSW** northern escarpment (Nymboida, Mann) | 06, 09, 04; NSW or Vic in main 08; with Qld in 01 | Waterways Guide's home state; WikiRiver; imagery date footprints; Seamless Geology and River Styles; free ELVIS LiDAR | Licence conflicts (LiDAR, imagery); WaterNSW Special Areas to mask first |
| Victorian and NSW **Alps** | 01 option; main 08 | High whitewater; Vicmap Hydro CC BY 4.0 | Most restrictive 1 m state; release runs; closed catchments; snow |
| Qld **Wet Tropics** | 09 with NSW; 01 ("likely best open LiDAR") | Public imagery; solid geology | New LiDAR sold; Tully and Barron are release runs; IFS weak for convection |

**Reading of the files (not a decision):** NSW's northern escarpment leads on data and labels, Tasmania on model
transfer. Either way, step 1 is the LiDAR coverage count (01 §6).

## 7. Licence posture

| Class | Australian sources | Effect on the published site |
|---|---|---|
| CC BY 4.0 / public domain | DEM-H [probe], Geofabric [S], IFS, Open-Meteo, GFS (public domain, UNVERIFIED wording), DEA, GPPD, GDW, ACT LiDAR, Vicmap Hydro, Qld geology, CAPAD (U) | Attribution per custodian |
| CC BY 3.0 AU, "Not Specified", conflicting | NSW LiDAR, Vic 1 m, Tas 2 m DEM, MRT geology, WDO (data.gov.au); GA Surface Hydrology Lines, many theLIST records | 3.0 AU fits (06); resolve the rest with the provider |
| Non-commercial | **EOX 2025** (NC-SA), FABDEM (NC-SA), Vic ELVIS data (CC BY-NC, secondary [UNVERIFIED]), some Waterways Guide contributions | Owner decision; NZ is already NC through NIWA |
| Share-alike / ODbL | OSM via Overture; OpenFreeMap data; Rivermap, RiverApp (CC BY-SA 4.0); UKMO (not recommended) | Binds derived data: OSM columns in separate ODbL files (main 07 Q2) |
| No-derivatives | NSW Imagery (BY-ND on a 2022 sheet, UNVERIFIED) | Live tiles only until clarified |
| Permission-only | Waterways Guide, WikiRiver, clubs, Hydro Tasmania LiDAR, BoM "specialised data", Vic geology, ANCOLD, per-owner WDO series | Owner asks; no fair use or TDM exception in Australia (UNVERIFIED) |
| Paid / login | Qld LiDAR < 3 years, Vic point clouds, WA Landgate, BoM real-time radar (registered-user fee $1,271, FTP $1,220 a year; Rainfields fee not seen; SEARCH); IMERG, GSMaP, WaterNSW API | Not for a free site without an owner decision |
| Indemnity; restricted | SILO tags "continually indemnify the State of Queensland" (VERIFIED); AHIMS, ACHRIS heritage registers | Owner decision; never use the registers |

The core is CC BY 4.0, so an Australian reach table can carry per-custodian attribution if OSM-derived columns and EOX
images stay separate. A commercial site would need EOX 2016 or WorldCover instead of EOX 2025 (main 09 Q1). The label
licence depends on the PaddleNSW answer; Rivermap would make the label file share-alike.

## 8. Open questions for the owner

| # | Question | Axes | Default in the reports |
|---|---|---|---|
| 1 | Pilot area; leave out the arid interior and endorheic basins? | 01-04, 06, 08-10 | §6; humid east + Tasmania (02, 05, 10) |
| 2 | Domain rule: aridity, flood size or named regions? | 10 | Written rule, not a hidden filter |
| 3 | Accept NC (EOX, FABDEM, Vic if confirmed) and SA/ODbL outputs? | 01, 03, 07, 09 | EOX base (09); ODbL class files (main 07) |
| 4 | Pay for or request Qld < 3-year LiDAR, Hydro Tas LiDAR, Vic point clouds, Rainfields? | 01, 05 | None given |
| 5 | Accept 30 m DEM-H in gaps, or LiDAR reaches only? | 01, 10 | T2; T3 in LiDAR blocks (10) |
| 6 | Disk for the ELVIS route (hundreds of GB per region)? | 01 | None given |
| 7 | Ask PaddleNSW, WikiRiver and Rivermap for permission and AU coverage? | 03 | Links only until WikiRiver answers |
| 8 | Contact ARR (RFFE batch) and BoM (KiWIS, Rainfields, ACCESS)? | 04, 05 | Own regression; RFFE as a check |
| 9 | Release-only runs: positive, held out, or "regulated"? | 03, 04, 07, 10 | `dam_release` tag; note + link (main 07) |
| 10 | Flood index median (50 % AEP) or mean; one product for NZ + AU? | 04, 10 | Both side by side (04) |
| 11 | Non-perennial streams: filter, flag or feature? | 02 | Carry `Perennial` |
| 12 | Geofabric V3, or gauge catchments as the headline check? | 02 | State lines + gauge areas if circular |
| 13 | MGA zone per region or national Albers? | 01, 02 | MGA per region (01) |
| 14 | Display of Aboriginal and dual names? | 02 | None given |
| 15 | Model-only past 24 h; IMERG login; publishable gauges; SILO indemnity; national or regional rain grid? | 05 | IFS proxy as in NZ |
| 16 | CC BY 3.0 AU; GSV licence line; Qld solid geology; River Styles as a check? | 06 | 3.0 AU fits; NSW + Tas first |
| 17 | Hydro Tas config first; ANCOLD request; Snowy intakes or `hydro_risk`? | 07 | Hand config; `take = 1`, flagged |
| 18 | Hide or grey no-go zones; World Heritage notes; CAPAD; contact Paddle Australia? | 08 | Exclude no-go leads; `not_checked` (main 08) |
| 19 | Ask NSW, Tas, Vic about imagery terms; DEA layer; "date unknown" cards? | 09 | Live NSW tiles; EOX in the artifact |
| 20 | Who reviews candidates and names test runs; licence of answers? | 03, 10 | ≥ 50 reviewed candidates (10) |
| 21 | Allow §9 hosts and a new search budget? | all | One country at a time (main 07) |

## 9. Hosts to allow for a verification pass

Union of the axis files' host lists (axes in brackets; some hostnames are themselves [U] in 02 and 06). 03 and 10
give no list; 03's sources are on `www.waterwaysguide.org.au`, `wikiriver.com`, `rivermap.org`, `www.hydro.com.au`.

| Group | Hosts |
|---|---|
| Commonwealth | `www.ga.gov.au` (01), `ecat.ga.gov.au` (01, 02, 07), `services.ga.gov.au` (06, 07, 09), `elevation.fsdf.org.au` (01), `placenames.fsdf.org.au` (02), `ows.dea.ga.gov.au` (09), `data.gov.au` (01, 02, 05-08), `digital.atlas.gov.au` (02, 07), `www.bom.gov.au` (02, 04, 05, 07), `reg.bom.gov.au` (05), `ftp.bom.gov.au` (05, FTP: not through the HTTPS proxy), `thredds.nci.org.au` (05), `rffe.arr-software.org`, `data.arr-software.org` (04), `dcceew.gov.au` (08), `www.mdba.gov.au`, `aemo.com.au` (07) |
| NSW | `www.spatial.nsw.gov.au` (01, 09), `portal.spatial.nsw.gov.au` (02, 09), `maps.six.nsw.gov.au` (09), `search.geoscience.nsw.gov.au` (06), `realtimedata.waternsw.com.au` (04, 07), `www.waternsw.com.au` (07) / `waternsw.com.au` (08), `water.dpie.nsw.gov.au`, `www.damsafety.nsw.gov.au`, `www.dpi.nsw.gov.au`, `www.snowyhydro.com.au` (07), `nationalparks.nsw.gov.au`, `legislation.nsw.gov.au` (08) |
| Victoria | `www.land.vic.gov.au` (01), `discover.data.vic.gov.au` (02, 06), `services6.arcgis.com` (02), `opendata.maps.vic.gov.au` (06, 09), `base.maps.vic.gov.au` (09), `data.water.vic.gov.au` (04), `www.g-mwater.com.au` (07), `www.melbournewater.com.au` (07) / `melbournewater.com.au` (08), `parks.vic.gov.au`, `legislation.vic.gov.au` (08) |
| Queensland | `www.business.qld.gov.au` (01), `qldspatial.information.qld.gov.au` (02), `spatial-img.information.qld.gov.au`, `spatial-gis.information.qld.gov.au`, `www.data.qld.gov.au` (09), `geoscience.data.qld.gov.au` (06), `water-monitoring.information.qld.gov.au` (04), `www.longpaddock.qld.gov.au` (05), `www.cleancoqueensland.com.au` (07), `parks.qld.gov.au`, `legislation.qld.gov.au` (08) |
| Tasmania | `listdata.thelist.tas.gov.au` (01, 07), `www.thelist.tas.gov.au` (02), `services.thelist.tas.gov.au` (09), `www.mrt.tas.gov.au`, `data.stategrowth.tas.gov.au` (06), `nre.tas.gov.au`, `www.hydro.com.au` (07), `parks.tas.gov.au`, `legislation.tas.gov.au` (08) |
| SA, WA | `water.data.sa.gov.au` (04), `location.sa.gov.au` (09), `legislation.sa.gov.au` (08); `catalogue.data.wa.gov.au` (01), `wir.water.wa.gov.au` (04), `www.landgate.wa.gov.au` (09), `legislation.wa.gov.au` (08) |
| Other | `source.coop` (01), `zenodo.org` (04), `gpm1.gesdisc.eosdis.nasa.gov`, `urs.earthdata.nasa.gov` (05), `www.ancold.org.au`, `openelectricity.org.au`, `www.globaldamwatch.org`, `figshare.com` (07) |

## 10. Where the files disagree

| Topic | One view | Other view |
|---|---|---|
| Pilot state | 02, 03, 10: Tasmania | 06: NSW + Tas; 09: NSW or Qld; main 08: NSW or Vic. 07 says 01 suggests Tasmania; 01 lists three options |
| Most whitewater | 04: NSW and Tasmania | 08: NSW and Victoria; 01: Tasmania "very high" |
| NZ sea and tide thresholds | 01: fine for AHD | 02: unsafe nationally (tides, Lake Eyre) |
| Flood source and statistic | 04: own regression, RFFE as a check; median index with the mean beside it | 10: MAF from RFFE or a reanalysis, as the 2.33-year flood |
| WDO for live flow | 04: KiWIS for recent values | 05: "WDO holds no real-time data" (SEARCH) |
| WDO licence | data.gov.au: CC BY 3.0 AU | BoM water licensing: CC BY 4.0 |
| Class balance | 10 §1: 0.02-0.05 % / 0.5-1 % | 10 §3: 0.03-0.09 % / 0.3-1 % |
| Terrain tier | 01: 2 m on state LiDAR in whitewater regions | 10: T2 on ~30 m nationally |
| Projection | 01: MGA zone per region | 02: open question, MGA or Albers |
