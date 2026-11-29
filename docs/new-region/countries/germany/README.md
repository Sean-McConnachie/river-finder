# Germany: readiness overview

Summary of the ten Germany axis files of the new-region playbook, written 2026-11-29 from those files only (no new
research). The cross-country reports are in [`../../`](../../) (for example
[`../../01-terrain.md`](../../01-terrain.md)); New Zealand, the reference, is in [`../new-zealand/`](../new-zealand/).

**Read this first.** The research session could not reach German hosts and ran out of web searches, so most German
facts are unverified. This page keeps the marks of the axis files, in one notation:

| Mark | Meaning | Axis-file tags it stands for |
|---|---|---|
| [V] | read or probed directly from the data or the primary text | V-probe, VERIFIED, P, [probe], [V], V (law texts) |
| [D] | read in maintained docs, client libraries or the OSM editor-layer-index that quote the provider | DOC, D, V-doc, V-pkg, E |
| [S] | search-engine extract only; page not opened | S, [S], [search], SEARCH, V-s, V-web |
| [U] | UNVERIFIED: prior knowledge | UNVERIFIED, U |

Abbreviations: dl-by = Datenlizenz Deutschland Namensnennung 2.0 (dl-de/by-2-0); dl-zero = dl-de/zero-2-0.

## 1. Verdict

On paper Germany is the most complete European candidate: open 1 m DGM1 is expected in all 16 Länder, DWD's
gauge-adjusted 1 km hourly radar and its 2.2 km forecast are CC BY 4.0, the national geology is 1:250k, and
the hydro register (MaStR) says which plants divert a river. Almost none of the Land-level data is verified. The
blockers are labels (Rivermap's index lists ~117 openly licensed German sections, share-alike, API key on request;
the DKV database needs permission), paddling rules (thousands of local, mostly PDF restrictions; closed rivers would
rank as "unexplored" leads) and the 16-way Länder patchwork (portals, licences, two UTM zones, undocumented gauge
backends) on top of a pipeline with NZTM hard-coded. Start with a verification pass on one Land (Bayern in most
files; Baden-Württemberg's Black Forest is the lower-risk alternative), while the owner requests the Rivermap key
and decides the closed-river, class and Impressum policies; make the CRS configurable before any tile is routed.

## 2. Axis table

| # | Axis | Recommended source(s) | Resolution / coverage | Licence | Readiness | Verification | File |
|---|---|---|---|---|---|---|---|
| 01 | Terrain | Länder DGM1 from 16 portals, converted once to LERC COGs; neighbours' DTMs or Copernicus GLO-30 at borders | 1 m bare earth, complete coverage expected [U]; ~0.57 TB as COGs; ~35 h for ~350 tiles | dl-by, dl-zero (NRW), CC BY 4.0 (Bayern), per Land [U] | Workable with gaps (tier 1 expected) | Unverified (only GLO-30 [V], HVD date [S]) | [01](01-terrain.md) |
| 02 | Hydrography | INSPIRE HY-N / ATKIS Basis-DLM per Land, or EU-Hydro v1.3; Länder catchment registers and gauge areas for validation; Gewässerkennzahl as join key | no REC2-like network with areas; ATKIS ±3 m [U]; EU-Hydro 1:30k from 2006-2012 imagery [S] | dl-by / dl-zero / CC BY per Land [U]; EU-Hydro open, EU Login [S] | Workable with gaps | Partly (OSM [V], EU-Hydro [S], rest [U]) | [02](02-hydrography.md) |
| 03 | Known runs | Rivermap RCSD extract (API key on request); DKV central database (permission); DKV Befahrungsregelungen as access layer | ~117 DE sections in a ~2-year-old index: Schwarzwald 55, Allgäu 25, Bayerischer Wald 17, Erzgebirge 12, Nordbayern 7, Karwendel 1 [S]; DKV > 5,000 waters, mostly flatwater [S] | Rivermap CC BY-SA 4.0 or ODbL [S]; DKV all rights reserved [U] | **Blocker** [a] | Partly ([S] only) | [03](03-known-runs.md) |
| 04 | Flow / floods | Own national MHQ regression on Länder gauge statistics; Abfluss-BW and EFAS v5 as checks; CAMELS-DE; PEGELONLINE + 16 Länder portals live | MHQ/HQ(T) at Länder gauges [U]; CAMELS-DE 1,582 gauges, daily, 1951-2020 [S]; EFAS 1 arcmin | PEGELONLINE dl-zero [D]; CAMELS-DE CC BY 4.0 [S]; Länder [U] | Workable with gaps (bulk peak maxima unknown; backends undocumented) | Partly ([D] wetterdienst, lhpapi; [S]) | [04](04-flow-floods.md) |
| 05 | Rainfall | RADOLAN RW observed; YW / RV for the newest hour; ICON-D2 forecast, ICON-EU then IFS fallback; DWD gauges to validate; HYRAS, KOSTRA-DWD-2020, RADKLIM | 1 km, hourly, gauge-adjusted; ICON-D2 2.2 km, every 3 h to +48 h [D, V] | CC BY 4.0, "Source: Deutscher Wetterdienst" [D] | **Ready** (data); code work medium | Partly (no DWD file read; ICON timing [V]) | [05](05-rainfall.md) |
| 06 | Geology / channel | BGR GÜK250; HÜK250 for karst and consolidation; LAWA river types; Gewässerstrukturkartierung; Länder 1:25k-1:100k in the pilot | 1:250k seamless, near-surface to 2 m depth [S]; field names [U] | GeoNutzV [S] (reading [U]); Länder [U] | Workable with gaps (age-named units, 2 m frame) | Partly ([S]; Länder [U]) | [06](06-geology-channel.md) |
| 07 | Barriers / hydro | MaStR plants (type incl. Ausleitungskraftwerk); AMBER + Länder Querbauwerke layers; OSM headraces; WFD pressures; operator release notices | MaStR all units, no coordinates < 30 kW [D]; AMBER 178,996 records, heights on 4.6 %, Saarland missing [V]; OSM 33,702 weirs [V] | MaStR dl-by [D]; AMBER CC BY 4.0 vs "copyright"; OSM ODbL | Workable with gaps | Partly ([V], [D]; Länder [U]) | [07](07-barriers-hydro.md) |
| 08 | Access / law | § 25 WHG + Land water laws; own dated rule table from Amtsblätter, BKV / KV NRW PDFs, NSG-VO; BfN protected areas; DKV data only under licence | restrictions local (~400 Kreise plus every NSG-VO), mostly PDF; no open national rule dataset | law texts free; DKV / BKV ©; BfN dl-by [U] | **Blocker** for publishing leads [b] | Partly (federal [V] to 2021; Bayern [S]; rest [U]) | [08](08-access-law.md) |
| 09 | Imagery / base maps | One DOP WMS per Land (EPSG:3857, `bounds`); EOxCloudless 2025 fallback; basemap.de or OpenFreeMap; own hillshade | 20 cm (NRW 10 cm); 13 Länder in ELI [D]; Bayern, Bremen, SH not; CORS unknown everywhere | per Land (dl-by, dl-zero, CC BY, Hessian fee law); EOX CC BY-NC-SA 4.0 [D] | Workable with gaps (EOX meets the must-have) | Partly (no German host probed) | [09](09-imagery-basemaps.md) |
| 10 | Model transfer | Labels first; harmonised NZ zero-shot with AOA as a check only; pooled DE + CZ (+ NZ down-weighted), leave one mountain region out, sub-basin folds | ~300-800 WW II+ sections, ~1-3 % of ~0.9 M reaches [U]; tier T2 nationally, T3 where DGM1 water processing is checked | inherits 03 | **Blocker** [c] | Unverified | [10](10-model-transfer.md) |

[a] Axis 03 needs a primary source licensed for training, display and a published label file, and ≥ 100 rivers in
≥ 4 regions for a country model (≥ 40 for test-only). Rivermap passes on licence (share-alike) but needs an API
key that only the owner may request, and ~117 sections is probably fewer than 100 rivers; the DKV needs written
permission. [b] Axis 08's must-haves are "before any lead is published". The federal answers exist, but the rules
sit in local instruments, and legally closed rivers are left out of guides, so the model reads them as unexplored.
[c] Axis 10's M1 (written class policy) and M2 (≥ 30 placed, audited test rivers) wait on axis 03 and the owner.

## 3. Per-Land differences

Every cell is [U] unless marked. "Gap" = not found or not known.

### 3.1 Terrain (01) and imagery (09)

| Land | UTM | Whitewater (01) | DGM1: open, licence, confidence | DOP WMS: GSD, licence |
|---|---|---|---|---|
| Baden-Württemberg | 32 | High: Black Forest | yes (~2024), dl-by; medium | in ELI [D]; 20 cm; dl-by "Verwendung unter besonderer Erlaubnis" (given for OSM; open status [U]) |
| Bayern | 32 | **Very high**: Alps, Bavarian Forest | yes, CC BY 4.0; Meta4 lists; medium-high | **Gap**: not in ELI; `dop40` open-data WMS [U]; 40 cm open, 20 cm unknown |
| Berlin | 33 | none | yes, dl-zero; medium | only a codefor.de mirror in ELI (do not use); dl-zero [U] |
| Brandenburg | 33 | none | yes (~2019), dl-by; medium-high | in ELI; 20 cm, 2020-2023; dl-by [D]; actuality map |
| Bremen | 32 | none | likely; licence gap; low | **Gap** |
| Hamburg | 32 | none | yes, dl-by; medium | in ELI; leaf-on 2024, leaf-off 2026; licence gap |
| Hessen | 32 | Medium: Rhön, Vogelsberg, Taunus | likely (~2024-25); licence gap; low | in ELI; 20 cm, 2019-2020; free use under VermGeoInfGHEV § 18 [D] |
| Mecklenburg-Vorpommern | 33 | none | likely, dl-by; low | in ELI; yearly 2019-2024; CC BY 4.0 [D] |
| Niedersachsen | 32 | High: Harz | yes (~2023), CC BY 4.0 or dl-by; medium | in ELI; 20 cm; CC BY 4.0 [U] |
| Nordrhein-Westfalen | 32 | Medium: Sauerland, Eifel | yes (2017), **dl-zero**; "32" prefix in eastings; high | in ELI; 10 cm True DOP; licence PDF, dl-zero [U] |
| Rheinland-Pfalz | 32 | Medium: Eifel, Hunsrück | likely (~2022), dl-by; low-medium | in ELI; yearly 2016-2024 (Ahr 2021); dl-by [D] |
| Saarland | 32 | low | **Gap**: open status unknown | in ELI; 20 cm True DOP; dl-by [D] |
| Sachsen | 33 | High: Erzgebirge | yes (~2021-22), dl-by; medium | in ELI; series 2005-2024 (best historic); dl-by [U] |
| Sachsen-Anhalt | 32 | Medium-high: Harz | likely, dl-by; low-medium | in ELI; 20 cm from 2019; dl-by [U] |
| Schleswig-Holstein | 32 | none | likely (~2023), CC BY 4.0 or dl-de; low | **Gap**: not in ELI; WMS [U] |
| Thüringen | 32 | Medium-high: Thuringian Forest | yes (~2017), dl-by; medium-high | in ELI; 20 cm; dl-by [D] |

All Länder: vertical datum DHHN2016; survey years, water and bridge treatment, and rate limits are unknown; CORS of
every Land WMS is unknown.

### 3.2 Gauges (04), geology (06), barriers (07), paddling rules (08)

| Land | Gauges: backend [D] | Geology survey: expected status | Barriers in AMBER [V]: records / weirs / with height | Paddling rules (08) |
|---|---|---|---|---|
| Baden-Württemberg | HVZ JS file, W + Q; Abfluss-BW regionalised floods (only per-reach layer) | LGRB GeoLa GK50 seamless; vector possibly fee | 13,706 / 3,206 / 0; Energieatlas bypass reaches [U] | WG BW § 20; Wutach NSG, Obere Donau (gauge, season) reported |
| Bayern | HND HTML attributes, W + Q; GKD CSV history; CC BY 4.0 [U] | LfU dGK25, GK500, Geotopkataster; CC BY 4.0 believed | 21,593 / 4,871 / 0; no dams recorded | **Most rules** [S]: Ammer, Wiesent (in court), Fränkische Saale (suspended from 1 Mar 2025), Pegnitz gauge rule, Isar Marienklause; BKV PDFs |
| Berlin | HTML + CSV | negligible | 47 / 9 / 0 | flatwater |
| Brandenburg | HTML | negligible | 943 / 717 / 0 | flatwater; Spreewald, Unteres Odertal zoning |
| Bremen | PEGELONLINE + JS file | negligible | 45 / 1 / 0 | flatwater |
| Hamburg | HTML, no Q | negligible | 1,900 / 71 / 0 | flatwater |
| Hessen | WISKI web public JSON | HLNUG GK25, GÜK300; unknown | 20,755 / 1,583 / 0 | upper Lahn, Eder, Diemel, Fulda reported |
| Mecklenburg-Vorpommern | HTML list | negligible | 15,936 / 2,352 / 4,715 | flatwater; Müritz NP |
| Niedersachsen | REST behind Azure APIM **with a key taken from the public site** (ask NLWKN) | LBEG GK25, GK50; open likely | 18,596 / 851 / 0 | Oker below the dam, Innerste, Söse, Sieber, Oder (NP Harz) |
| Nordrhein-Westfalen | WISKI JSON; ELWAS, HYGON | GD NRW IS GK100; dl-zero likely | 39,573 / 1,530 / 0 | KV NRW rules page [S]; Rur (NP Eifel), Lenne, Wupper, Agger |
| Rheinland-Pfalz | documented JSON REST API | LGB GÜK300, GK25 partial | 1,888 / 227 / 0 (looks incomplete) | Ahr, Kyll, Our/Sauer, Nahe reported |
| Saarland | Delft-FEWS PI REST; Q not read | GK25; unknown | **Gap: not in AMBER** | minor |
| Sachsen | HWIMS HTML pop-ups; LfULG iDA | LfULG GK25, GK50; dl-by likely | 2,952 / 1,952 / 2,848 (looks incomplete) | Weißeritz, Zschopau, Flöha; Rote Weißeritz closed all year (03, [S]); Kirnitzsch in NP |
| Sachsen-Anhalt | WISKI JSON | LAGB GK25, GÜK400; unknown | 10,624 / 53 / 0; 2,027 "dams" (type swap) | Bode (Bodetal NSG), Selke, Ilse |
| Schleswig-Holstein | HTML | own GÜK250 copy, dl-by [S] | 23,187 / 138 / 0 | flatwater |
| Thüringen | HTML table | TLUBN GK25, GÜK200 TH; dl-by likely | 6,895 / 1,705 / 648 | Schwarza, Loquitz, Saale, Ilm |

Gauge licences (04) are [U]: dl-zero in NRW and Berlin, CC BY 4.0 in Bayern, dl-by in most others, gap in MV, SH,
HH, HB. All Länder restrict paddling through the Untere Wasserbehörde and NSG ordinances; the Bayern row is [S], the
others [U].

## 4. Blockers and biggest risks (ranked)

| # | Blocker or risk | Axes | What would unblock it |
|---|---|---|---|
| 1 | **No licensed label set of usable size in hand.** Rivermap ~117 sections, share-alike, key on request; DKV permission-only; guides mostly ZW / WW I | 03, 10 | Owner requests a Rivermap API key and accepts a CC BY-SA label file; asks the DKV for WW II+ sections; finds 1-3 unlisted held-out runs; count rivers from the extract |
| 2 | **Paddling rules are local, PDF-only and litigated**; closed rivers look like unlisted leads; no open DKV data | 08, 03 | Dated rule table for the pilot Land (BKV 2019 PDF, Amtsblätter, NSG-VO from Land geoportals); `not_checked` default; `closed` excluded from leads; Impressum and legal-review decisions |
| 3 | **Nearly everything is unverified**: licences, formats, survey years, CORS and backends of all 16 Länder | all | Allow the hosts in section 9 and a fresh search budget; verify the pilot Land first |
| 4 | Pipeline is NZ-specific: NZTM hard-coded, two UTM zones, 16 terrain readers, ~0.6 TB of COGs, height-based sea rule | 01, 02, 05 | Configurable CRS, tile origin, datum thresholds, land mask and reader before any pilot (main 01 Q5) |
| 5 | Flood index patchwork: no per-reach layer outside BW [U]; CAMELS-DE has daily means only; peaks per Land; undocumented backends | 04, 10 | Pilot-Land gauge peaks (GKD Bayern, LUBW UDO); national MHQ regression checked against Abfluss-BW and EFAS v5; ask LUBW, LfU Bayern, NLWKN about terms |
| 6 | Heavy regulation: ~7,000-8,000 hydro units [U], bypass reaches that are also runs, residual flows not open, AMBER types inconsistent and licence unclear | 07, 04, 10 | Validate the automatic method on NZ first (main 07 Q8); Länder Querbauwerke layers; AMBER licence enquiry; label `diverted`, do not exclude |
| 7 | Imagery: Bayern DOP unverified ("most important gap" for the Alps); CORS unknown; fallback EOX is NC-SA | 09 | Probe CORS (main 09 §3.4); confirm the Bayern open-data WMS; else a pre-rendered corridor cache or deep links |
| 8 | Rain format churn: regular ICON grids end 2026-11-30; RW is HDF5 under `.bin` names; hh:50 hours; ~2-day retention; no SLA | 05 | Weights on the native ICON grid or Open-Meteo copies; two RADOLAN readers; backfill from the CDC archive |
| 9 | Cross-border headwaters: Isar, Loisach, Lech, Inn, Saalach, Iller (AT, CH); Erzgebirge and Bavarian Forest (CZ); Rur (BE) | 01, 02, 04, 05, 06, 07 | Neighbours' LiDAR or GLO-30 with the seam rule; EU-Hydro inflows; OPERA or INCA rain; `truncated` flag |
| 10 | DEM and channel artefacts: embankments with culverts (no breaching code), weirs as 1 m steps, engineered box channels read as gorges, karst sinks, mill races | 01, 02, 06, 07 | Measure flats on a lowland and an upland tile; Gewässerstruktur 6-7 and barrier masks; T2 until x1 distributions are compared |
| 11 | Label-space shift: German runs are small creeks; NZ positives are big gorged rivers (median MAF 362 m³/s) | 10 | German labels for training; report by style, size and region |

## 5. Code changes this country needs

| # | Change | Axes | Code named in the files |
|---|---|---|---|
| 1 | Configurable CRS: EPSG:25832 with the 33N Länder reprojected (~+0.18 % scale at 15 E), or EPSG:3035 for a joint DE + CZ build; Gauss-Krüger (EPSG:31466-31469) in old water data | 01, 02, 07 | EPSG:2193 hard-coded in ~25 modules (01), 103 times (main 01) |
| 2 | 16 DGM1 harvesters (NRW file tree, Bayern Meta4, ATOM, shops); XYZ ASCII to LERC 1 mm COGs; zone-prefixed eastings; cell-centre vs corner (0.5 m shift) | 01 | NZ streaming code unchanged after conversion |
| 3 | Land, survey and year per reach; seam statistics at every Land border | 01 | as `lidar_survey`, `lidar_year`; `seam` |
| 4 | Water flags for cm-rounded heights, or water from ATKIS / OSM polygons | 01 | `lidarpipe.water_flags` |
| 5 | Embankment and culvert breaching, or flagged lowland flats | 01 | none in `src/` |
| 6 | Sea from coastline and connectivity (polders at ~−3.5 m, Wadden Sea) | 02 (01 disagrees, §10) | `nz1m.py:74-75` `SEA_MAX_Z`, `TIDAL_MAX_M` |
| 7 | Node and orient ATKIS axes; drop ditches by class; mask canals and mill races before snapping; karst and canal transfer flags | 02, 03 | like `linz.stream_order`; `models.py:259-269` |
| 8 | Unicode name folding (ä → a or ae, ß → ss); strip kind words (Bach, Fluss, Ache, Aach, Graben, Kanal, Beke, Siepen), keep fork words (Große / Kleine, Weiße / Schwarze / Rote, Obere / Untere, Wilde); Sorbian second names | 02, 03 | `models.norm_river` drops non-ASCII (`Wörnitz` → `w rnitz`); `models._plain` maps macrons only |
| 9 | WW I-VI parser with +/-, ranges and `grade_hardest`; ZW handling | 03 | "WW III" → NaN, "WW III-IV" → 4.0 today |
| 10 | Country bounding box; regions from config; river-km logs to points via Länder stationing | 03 | `research._lonlat` |
| 11 | Gauge adapters per backend (WISKI JSON, HTML, JS, FEWS PI, RLP REST, NLWKN APIM); MEZ/MESZ to UTC; W in cm above PNP; hydrological year Nov-Oct | 04 | `lhpapi`-style |
| 12 | Projected (DE1200 polar stereographic) and native ICON triangular grids; HDF5 reader for `...---bin.hdf5` plus RADOLAN binary for the archive; hh:50 alignment; 5-min summing; product tag per hour; no `rain scale` on RW | 05 | `GridSpec`, `weights.py` |
| 13 | GÜK250 legend to `rf_lith` dictionary (German, English, CGI, class); dominant rock from text lists | 06, 10 | silent "other" fallback at `ml.py:971` |
| 14 | Automatic hydro points (`intake`, `dam`, `return`, `take`, `reservoir`) from MaStR + OSM + AMBER; MaStR units grouped by plant; `hydro_risk`; weirs per run | 07 | `hydro.classify`, `hydro.snap` |
| 15 | Rule table (`valid_from`, `valid_to`, `status`, `checked_on`, gauge with unit and datum, bank side, time window); `not_checked` default; legal block in the disclaimer | 08 | `credits.js` `SAFETY` |
| 16 | German track wording; `motor_vehicle=destination` is not private; parking and gates | 08 | `_private()` |
| 17 | 16 WMS sources with `bounds`, `minzoom` and a yearly attribution; https for TopPlusOpen | 09 | `credits.js` |
| 18 | German flood definition, GLiM-like classes, sub-basin folds, shared keys for cross-border rivers (Elbe / Labe) | 10 | model registry |

## 6. First pilot area

| Option | For | Against |
|---|---|---|
| **Bayern** (Alps, Bavarian Forest) | Named first by 04, 07, 08, 09 and main 08 Q4; 02 and 06 say Bavaria or BW. Very high whitewater; DGM1 CC BY 4.0 (medium-high confidence); HND gauges with Q and GKD history; ~50 Rivermap sections (Allgäu, Bayerischer Wald, Nordbayern, Karwendel) | Open DOP unverified; Alpine headwaters in Tyrol and Switzerland; most rules, two in court; Alpine diversions (Isar at Krün); AMBER has no heights and no dams for Bayern |
| **Baden-Württemberg** (Black Forest) | Largest Rivermap region (55 sections); the only per-reach flood regionalisation (Abfluss-BW [U]); DOP in ELI; zone 32; no axis file lists a Black Forest river among the cross-border catchments | DOP "special permission" clause; GeoLa GK50 vector may cost; Wutach NSG and other rules; Swabian Jura karst |
| **Sachsen** (Erzgebirge), with Czechia | Fits 10's pooled DE + CZ design; shared Bohemian Massif; best historic DOP; AMBER heights on 2,848 records | Zone 33 (or EPSG:3035); Czech headwaters; only 12 Rivermap sections; Rote Weißeritz closed |

Suggested: verify Bayern first, as most files say, but keep the Black Forest as the fallback if the Bayern DOP or
the Austrian headwaters stall; plan the Erzgebirge with the Czech pilot. Axis 01 also asks whether to build only the
uplands, which cuts compute by more than half.

## 7. Licence posture

| Licence | German sources (axis) | Meaning for the published site |
|---|---|---|
| dl-by | most Land DGM1, ATKIS, DOP and gauges [U]; BKG DGM200, DLM250, GN250 [U]; MaStR [D]; TopPlusOpen [D]; BfN [U] | Name the source, link the licence, note changes; one line per Land with the year |
| dl-zero | NRW geodata; Berlin [U]; PEGELONLINE [D] | No conditions; credit anyway |
| CC BY 4.0 | DWD (radar, ICON, gauges, KOSTRA) [D]; CAMELS-DE [S]; Bayern [U]; MV DOP [D]; JRC, GPPD, GDW, ECMWF; basemap.de [U] | Attribution; DWD wants "Source: Deutscher Wetterdienst" and, for processed data, a mention in a central reference list |
| GeoNutzV | BGR GÜK250, GK1000, HÜK250 [S] | Believed to allow commercial and non-commercial use with a source note [U] |
| Copernicus / EU terms | GLO-30, EU-Hydro (EU Login), EFAS (CEMS-FLOODS), CORINE | Free with the stated credit; EU Login breaks unattended rebuilds |
| Non-commercial | EOxCloudless 2025 (NC-SA) [D]; GRDC (no redistribution) | Keeps the site non-commercial while EOX is the fallback; GRDC not recommended |
| Share-alike | Rivermap RCSD CC BY-SA 4.0 [S] | A published label file must carry the same licence; one file per licence |
| ODbL | OSM via Overture; OpenFreeMap / VersaTiles data; Rivermap's ODbL extract | ODbL on any published OSM-derived column (hydro classes, access) |
| Permission-only / © | DKV database, canua, DKV guides, Kajakparadies Nordalpen; BKV and KV NRW PDFs; club sites; NLWKN API key; Talsperren lists | Not shipped without written permission; rules summarised in our own words with links |
| Unclear | AMBER (CC BY 4.0 in the paper, "copyright" in the EEA catalogue); LGL-BW DOP "special permission"; Hessen DOP under fee law; ELI OSM permission letters (not licences) | Ask before publishing; AMBER internal only until confirmed |

Code licences: `open-mastr` is AGPL-3.0 (use as a tool, not shipped); `omfiles` (Open-Meteo `.om`) is GPL-2.0-only
(main 05 Q11). Official German data carry no NC term (02), so Germany could drop the NC constraint if EOX is
replaced (main 09 Q1).

**Legal notice and liability (08; all [U] except § 60 BNatSchG [V]).** An Impressum with name and address may be
required: § 5 DDG for business-like services, § 18 Abs. 1 MStV for any service that is not purely personal. "We
accept no liability" is void in standard terms for negligent injury (§ 309 Nr. 7a BGB); frame the site as
information, not advice (§ 675 Abs. 2 BGB), without warranty "to the extent the law allows", and cite own risk in
nature (§ 60 BNatSchG). No German case holds a guide or route-portal publisher liable [S]. The EU Product Liability
Directive 2024/2853 treats software as a product from 9 Dec 2026, excluding free open-source software outside
commercial activity. Rule summaries in German and English, German original wins; closed rivers get no put-in,
take-out or access lines; weirs are lethal hazards.

## 8. Open questions for the owner

| # | Question | Axes | Default suggested in the files |
|---|---|---|---|
| 1 | Whole country or uplands only? | 01 | none; uplands halve compute; lowlands inflate AUC (10) |
| 2 | Which Land first? | 02, 04, 06, 07, 08, 09 | Bayern, then BW and Sachsen (§6) |
| 3 | One national CRS (EPSG:25832, or 3035 with Czechia) or native zones? | 01 | one CRS, resample 33N |
| 4 | Foreign headwaters: neighbours' LiDAR, GLO-30 with seam rule, or EU-Hydro inflows? | 01, 02 | none given |
| 5 | ~0.6 TB of converted COGs; re-host them? | 01 | none given |
| 6 | Breaching before Germany, or fill-only with flagged flats? | 01 | none given |
| 7 | Länder ATKIS / INSPIRE or EU-Hydro (EU Login) for the network? Validation target on register areas? | 02 | none given |
| 8 | Show Sorbian names? | 02 | none given |
| 9 | Request a Rivermap key; accept a CC BY-SA label file? | 03, 10 | recommended |
| 10 | Ask the DKV for WW II+ sections and rule data, or build rule tables from official texts? | 03, 08, 10 | ask the DKV; agents may not contact anyone |
| 11 | Positive class: WW II+ only? Touring and ZW? | 03, 10 | WW II+ natural flow; touring left out |
| 12 | Closed rivers: training positives? On the map? | 03, 08, 10 | keep a legal flag; exclude total bans from leads, list them under "Closed" |
| 13 | Default status for unchecked rivers | 08 | `not_checked` |
| 14 | Dam-release runs (Oker, Wupper, Rur) | 10 | flagged, held out or "regulated" |
| 15 | Diverted reaches in leads? Weirs per run as a signal? | 07 | label only; count weirs per run |
| 16 | Local paddlers for 1-3 held-out runs | 03 | none given |
| 17 | Own MHQ regression or Länder regionalisations? Which flood definition? | 04, 10 | own regression, Länder as validation |
| 18 | Undocumented Länder backends on a public site? Contact LUBW, LfU Bayern, NLWKN? | 04 | none given |
| 19 | RW observed with YW / RV, product per window; skip gauge scaling; snow separately? | 05 | RW, no scaling |
| 20 | Native-grid work in `weights.py` or Open-Meteo copies? | 05 | none given |
| 21 | GÜK250 everywhere or one Land at 1:25k first? Accept GeoNutzV? | 06 | GÜK250 is the fallback |
| 22 | LAWA types as labels; Gewässerstruktur to flag engineered reaches | 06 | none given |
| 23 | MaStR bulk XML parsed with `open-mastr`? | 07 | as a tool, not shipped |
| 24 | Live WMS from 16 Länder or own corridor cache; basemap.de or OpenFreeMap; historic layers | 09 | none given |
| 25 | Impressum; commercial status (donations, ads) | 08, 09 | none given |
| 26 | Read live gauges for "within gauge rule now"? | 08 | none given |
| 27 | One DE + CZ model or a card per country; T3 or T2? | 10 | pooled; T2 until water processing is checked |
| 28 | Allow the hosts below and a fresh search budget | 01-09 | verify one country at a time (main 07 Q1) |

## 9. Hosts to allow for a verification pass

Union of the host lists in axis files 01, 02, 04, 05, 06, 07 and 09 (03, 08 and 10 give none). Hostnames of [U]
items are themselves unverified (02).

- **Federal and EU**: `gdz.bkg.bund.de`, `sgx.geodatenzentrum.de`, `www.basemap.de`, `www.govdata.de`,
  `www.geoportal.de`, `geoportal.bafg.de`, `www.wasserblick.net`, `pegelonline.wsv.de`, `www.hochwasserzentralen.de`,
  `www.marktstammdatenregister.de`, `www.bundesnetzagentur.de`, `services.bgr.de`, `geoportal.bgr.de`,
  `www.bgr.bund.de`, `opendata.dwd.de`, `www.dwd.de`, `eur-lex.europa.eu`, `land.copernicus.eu`,
  `sdi.eea.europa.eu`, `www.eea.europa.eu`, `ewds.climate.copernicus.eu`, `zenodo.org`, `amber.international`, and
  the EUMETNET ORD API host (not named).
- **Länder geodata**: `opengeodata.lgl-bw.de`, `owsproxy.lgl-bw.de`, `geodaten.bayern.de`, `geoservices.bayern.de`,
  `gdi.berlin.de`, `data.geobasis-bb.de`, `isk.geobasis-bb.de`, `www.geo.bremen.de`, `geodienste.bremen.de`,
  `geoportal-hamburg.de`, `geodienste.hamburg.de`, `gds.hessen.de`, `www.gds-srv.hessen.de`, `www.geoportal-mv.de`,
  `www.geodaten-mv.de`, `opengeodata.lgln.niedersachsen.de`, `opendata.lgln.niedersachsen.de`,
  `www.opengeodata.nrw.de`, `www.wms.nrw.de`, `www.bezreg-koeln.nrw.de`, `lvermgeo.rlp.de`, `geo4.service24.rlp.de`,
  `geoportal.saarland.de`, `www.geodaten.sachsen.de`, `geodienste.sachsen.de`, `www.lvermgeo.sachsen-anhalt.de`,
  `www.geodatenportal.sachsen-anhalt.de`, `geodaten.schleswig-holstein.de`, `dienste.gdi-sh.de`,
  `www.geoportal-th.de`, `www.geoproxy.geoportal-th.de`.
- **Länder water and environment**: `www.hnd.bayern.de`, `www.gkd.bayern.de`, `www.lfu.bayern.de`,
  `www.umweltatlas.bayern.de`, `www.energieatlas.bayern.de`, `www.hvz.baden-wuerttemberg.de`,
  `udo.lubw.baden-wuerttemberg.de`, `www.energieatlas-bw.de`, `www.umwelt.sachsen.de`, `hnz.thueringen.de`,
  `tlubn.thueringen.de`, `hvz.lsaurl.de`, `lhw.sachsen-anhalt.de`, `hochwasserportal.nrw`, `www.elwasweb.nrw.de`,
  `www.hlnug.de`, `hochwasser.rlp.de`, `hmz.saarland.de`, `www.nlwkn.niedersachsen.de`.
- **Operators, paddling and tiles**: `www.talsperrenkomitee.de`, `www.harzwasserwerke.de`, `www.wupperverband.de`,
  `www.ruhrverband.de`, `wver.de`, `www.talsperren-sachsen.de`, `www.kanu.de`, `rivermap.org`,
  `tiles.openfreemap.org`, `tiles.versatiles.org`.
- **Named only in source tables** (03, 08): `api.rivermap.org`, `efb.kanu-efb.de`, `www.kanu-bayern.de`,
  `www.gesetze-im-internet.de`, `www.gesetze-bayern.de`, `geodienste.bfn.de`.

## 10. Where the axis files disagree

| Topic | Disagreement |
|---|---|
| Sea mask | 01: NZ's `SEA_MAX_Z` and `TIDAL_MAX_M` work (NHN ≈ mean sea level). 02: do not use them; land below sea level must not become sea |
| Label counts | 03: ~117 sections in Rivermap's index; main 03: 150-300 whitewater rivers; 10: 300-800 WW II+ sections (all estimates) |
| Rivermap licence | 03: RCSD extract CC BY-SA 4.0 or ODbL, but contributor notes listed as CC BY 4.0; 04 calls "rivermap.eu" proprietary |
| Same Land, other licence | MV: DGM1 dl-by (01), network CC BY 4.0 (02), DOP CC BY 4.0 (09). Hessen: gap (01), dl-zero (02), dl-by gauges (04), fee law (09). Berlin: dl-zero (01, 02), but dl-by in Brandenburg's DOP credit (09). Bremen: gap (01), CC BY 4.0 (02). Saarland: gap (01), dl-by (02, 09) |
| AMBER | CC BY 4.0 in the Nature paper, "copyright" in the EEA catalogue (07) |
| Rote Weißeritz | closed all year (03, [S]) vs release-event candidate (07, [U]) |
| NRW agency | LANUV (04, 07) vs LANUK (02, 08) |
| GeoNutzV | 06: allows commercial use [U]; main 06 Q2 groups it with non-commercial sources |
| Whitewater rating | Thüringen medium-high (01) vs medium (04, 06, 08); Sachsen high (01) vs medium-high (08) |
