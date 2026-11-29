# Germany: readiness overview

Summary of the ten Germany axis files of the new-region playbook, written 2026-11-29 from those files only (no new
research). The cross-country reports are in [`../../`](../../) (for example
[`../../01-terrain.md`](../../01-terrain.md)); New Zealand, the reference, is in [`../new-zealand/`](../new-zealand/).

**Read this first.** The research session could not reach German hosts and ran out of web searches, so most German
facts are unverified. This page keeps the axis files' marks in one notation:

| Mark | Meaning | Axis-file tags |
|---|---|---|
| [V] | read or probed directly (data, primary text) | V-probe, VERIFIED, P, [probe], [V], V |
| [D] | read in maintained docs, client libraries or the OSM editor-layer-index (ELI) | DOC, D, V-doc, V-pkg, E |
| [S] | search-engine extract only; page not opened | S, [S], [search], SEARCH, V-s, V-web |
| [U] | UNVERIFIED: prior knowledge | UNVERIFIED, U |

dl-by = Datenlizenz Deutschland Namensnennung 2.0 (dl-de/by-2-0); dl-zero = dl-de/zero-2-0.

**Owner decisions (2026-11-29):** pilot **Bayern only**; known runs to be checked across RiverApp and every other
German source before labels are built; ICON read with ecCodes; **live gauge values are not republished, the site
links to the official gauge pages** (LfU Bayern's live pages are private use only); share-alike files allowed.

## 1. Verdict

On paper Germany is the most complete European candidate: open 1 m DGM1 is expected in all 16 Länder, DWD's
gauge-adjusted 1 km hourly radar and 2.2 km forecast are CC BY 4.0, the national geology is 1:250k, and the hydro
register (MaStR) says which plants divert a river; but almost none of the Land-level data is verified. The blockers
are labels (Rivermap's index lists ~117 openly licensed German sections, share-alike, API key on request; the DKV
database needs permission), paddling rules (thousands of local, mostly PDF restrictions; closed rivers would rank as
"unexplored" leads) and the 16-way Länder patchwork (portals, licences, two UTM zones, undocumented gauge backends)
on top of a pipeline with NZTM hard-coded. Start with a verification pass on one Land (Bayern in most files;
Baden-Württemberg's Black Forest is the lower-risk alternative) while the owner requests the Rivermap key and
decides the closed-river, class and Impressum policies; make the CRS configurable before any tile is routed.

## 2. Axis table

| # | Axis | Recommended source(s) | Resolution / coverage | Licence | Readiness | Verification | File |
|---|---|---|---|---|---|---|---|
| 01 | Terrain | Länder DGM1; Bayern: 71,979 GeoTIFF tiles via Meta4 list, flight-date KML; GLO-30 or neighbours at borders; no open federal 5-25 m DEM | 1 m, 1 cm heights, EPSG:25832 / DHHN2016, ≥ 4 pts/m², flown 2016-2026 (Bayern); lakes near-flat, bridges removed | Bayern CC BY 4.0; Thüringen CC BY 4.0; others per Land | **Ready for Bayern** (water rules to recalibrate); Gaps nationally | V (Bayern), P (others) | [01](01-terrain.md) |
| 02 | Hydrography | ATKIS Basis-DLM per Land + the Land river-code / catchment register; EU-Hydro only for foreign headwaters | Bayern: noded, flow-direction lines; 16,173 sub-catchments incl. Austrian shares; bank gaps bridged by a second line layer; no ditch class | Basis-DLM Bayern CC BY 4.0; LfU water layers CC BY-SA 4.0 | **Workable for Bayern**; Gaps nationally | V (Bayern), U (EU-Hydro) | [02](02-hydrography.md) |
| 03 | Known runs | Rivermap CC BY-SA 4.0 extract (no key needed; API needs a key); DKV database (permission) | 140 sections on 96 rivers (Bayern 70/52, BW 57/32, Sachsen 13/12; 132 WW II+); OSM Bayern 27 ways at grade 2+ | CC BY-SA 4.0 (owner accepts share-alike); DKV © | **Gaps** (was Blocker): 4 rivers short of a Germany-only 100 + 30 | V | [03](03-known-runs.md) |
| 04 | Flow / floods | Own MHQ regression on Land gauges; Bayern MHQ per gauge (614 discharge gauges); Abfluss-BW MHQ at 14,330 nodes; Sachsen regionalised MHQ tool | statistics at gauges; live gauges 6-21 min old | Bayern downloads CC BY 4.0 but web pages (live HND, statistics) private use only; BW, Thüringen need consent; Sachsen account | Gaps | V (BY, BW, PEGELONLINE), U (12 Länder) | [04](04-flow-floods.md) |
| 05 | Rainfall | RADOLAN RW (RY / RV for the newest hour); ICON-D2 or ICON-D2-RUC; IFS as fallback | RW 1 km hourly, +25-28 min; RY ~1 min; ICON-D2 complete +1 h 06-09 | CC BY 4.0 | **Ready** (data); ICON native grid only from 2026-12-01 (needs ecCodes) | V | [05](05-rainfall.md) |
| 06 | Geology / channel | BGR GÜK250 (features) + Bayern dGK25 (validation); BW GK50; LAWA types (no download found) | GÜK250 1:250k, 97 % of area maps to `rf_lith`, separate thin-cover layer; dGK25 seamless | GeoNutzV (derived public data allowed); dGK25 CC BY 4.0; BW dl-de/by-2-0 | **Ready** for lithology | V (BGR, Bayern) | [06](06-geology-channel.md) |
| 07 | Barriers / hydro | MaStR (8,593 hydro units, 4,228 in Bayern; 709 Bavarian diversion plants > 30 kW) + LfU barriers (3,474 diversion weirs) + OSM headraces | coordinates withheld ≤ 30 kW; hydro rows readable by byte range (~2 MB of 3.3 GB) | MaStR dl-de/by-2-0; LfU barriers CC BY-SA 4.0; AMBER unclear | Gaps | V (MaStR, LfU) | [07](07-barriers-hydro.md) |
| 08 | Access / law | § 25 WHG + BayWG; hand-built Bayern rule table seeded from the DKV national rules list (Nov 2018, ~110 Bavarian rows); LfU protected areas; both national parks ban all boating | local instruments, mostly PDF; DKV database public, no API, no licence | DKV list: non-commercial reprint with credit; LfU protected areas CC BY 4.0 | **Blocker** for leads, with a concrete Bayern path | V (federal, Bayern cases), U (BfN) | [08](08-access-law.md) |
| 09 | Imagery / base maps | Bayern WMTS `by_dop` (20 cm, Web Mercator, CORS `*`, per-photo dates, yearly layers 2003-2025); other Länder DOP WMS; EOxCloudless fallback; basemap.de or OpenFreeMap | 20 cm (NRW 10 cm) | Bayern CC BY 4.0; others per Land; Sachsen-Anhalt WMS sends two CORS headers | **Ready for Bayern**; Gaps nationally | V (21 services probed) | [09](09-imagery-basemaps.md) |
| 10 | Model transfer | Pooled DE + CZ (149 rivers, 53 Czech) with leave-one-country-out; zero-shot NZ + AOA as a check | Germany alone ≥ 30 test rivers, not 100 + 30 | inherits 03 | Gaps (test set, pooled); Blocker for Germany-only | V (counts) | [10](10-model-transfer.md) |

Verification pass on 2026-11-29 (Bayern first, network temporarily unrestricted): about 450 facts probed and
tagged `[V 2026-11-29]`, about 80 corrected; each axis file ends with its verification log.

[a] Axis 03 needs a source licensed for training, display and a published label file, and ≥ 100 rivers in ≥ 4
regions for a country model (≥ 40 for test-only). Rivermap passes on licence but needs a key only the owner may
request, and ~117 sections is probably fewer than 100 rivers; the DKV needs written permission.
[b] Axis 08's must-haves come "before any lead is published". The rules sit in local instruments, and closed rivers
are left out of guides, so the model reads them as unexplored. [c] Axis 10's M1 (class policy) and M2 (≥ 30 placed,
audited test rivers) wait on axis 03 and the owner.

## 3. Per-Land differences

Every cell is [U] unless marked. **Gap** = not found or not known.

### 3.1 Terrain (01) and imagery (09)

| Land | UTM | Whitewater | DGM1: open, licence, confidence | DOP WMS |
|---|---|---|---|---|
| Baden-Württemberg | 32 | High: Black Forest | yes, dl-by; medium | ELI [D]; dl-by "Verwendung unter besonderer Erlaubnis" (given for OSM) |
| Bayern | 32 | **Very high**: Alps, Bavarian Forest | yes, CC BY 4.0, Meta4 lists; medium-high | **Gap**: not in ELI; `dop40` WMS, 40 cm open, 20 cm unknown |
| Berlin | 33 | none | yes, dl-zero; medium | only a mirror in ELI (do not use) |
| Brandenburg | 33 | none | yes, dl-by; medium-high | ELI; 2020-2023, actuality map; dl-by [D] |
| Bremen | 32 | none | likely; licence gap; low | **Gap** |
| Hamburg | 32 | none | yes, dl-by; medium | ELI; leaf-on and leaf-off; licence gap |
| Hessen | 32 | Medium: Rhön, Taunus | likely; licence gap; low | ELI; 2019-2020; Hessian fee law § 18 [D] |
| Mecklenburg-Vorpommern | 33 | none | likely, dl-by; low | ELI; 2019-2024; CC BY 4.0 [D] |
| Niedersachsen | 32 | High: Harz | yes, CC BY 4.0 or dl-by; medium | ELI; CC BY 4.0 [U] |
| Nordrhein-Westfalen | 32 | Medium: Sauerland, Eifel | yes (2017), **dl-zero**, "32" in eastings; high | ELI; 10 cm True DOP; dl-zero [U] |
| Rheinland-Pfalz | 32 | Medium: Eifel, Hunsrück | likely, dl-by; low-medium | ELI; yearly 2016-2024 (Ahr flood); dl-by [D] |
| Saarland | 32 | low | **Gap** | ELI; True DOP; dl-by [D] |
| Sachsen | 33 | High: Erzgebirge | yes, dl-by; medium | ELI; series 2005-2024; dl-by [U] |
| Sachsen-Anhalt | 32 | Medium-high: Harz | likely, dl-by; low-medium | ELI; from 2019; dl-by [U] |
| Schleswig-Holstein | 32 | none | likely, CC BY 4.0 or dl-de; low | **Gap**: not in ELI |
| Thüringen | 32 | Medium-high: Thuringian Forest | yes, dl-by; medium-high | ELI; dl-by [D] |

All Länder: DHHN2016 heights; DOP 20 cm unless noted; survey years, water and bridge treatment, rate limits and
WMS CORS unknown.

### 3.2 Gauges (04), geology (06), barriers (07), paddling rules (08)

| Land | Gauge backend [D] | Geology survey | AMBER [V]: records / weirs / with height | Paddling rules |
|---|---|---|---|---|
| Baden-Württemberg | JS file, W + Q; Abfluss-BW [U] (only per-reach flood layer) | LGRB GeoLa GK50; vector may cost | 13,706 / 3,206 / 0 | Wutach NSG, Obere Donau (gauge, season) |
| Bayern | HTML attributes, W + Q; GKD CSV history [U] | LfU dGK25; CC BY 4.0 believed | 21,593 / 4,871 / 0; no dams | **Most rules** [S]: Ammer, Wiesent (in court), Fränkische Saale (2024 order stayed by BayVGH, revoked 08.05.2025 [V]), Pegnitz gauge rule, Marienklause |
| Berlin | HTML + CSV | negligible | 47 / 9 / 0 | flatwater |
| Brandenburg | HTML | negligible | 943 / 717 / 0 | flatwater |
| Bremen | PEGELONLINE + JS | negligible | 45 / 1 / 0 | flatwater |
| Hamburg | HTML, no Q | negligible | 1,900 / 71 / 0 | flatwater |
| Hessen | WISKI JSON | HLNUG GK25; unknown | 20,755 / 1,583 / 0 | Lahn, Eder, Fulda |
| Mecklenburg-Vorpommern | HTML | negligible | 15,936 / 2,352 / 4,715 | flatwater |
| Niedersachsen | REST **with a key taken from the public site** (ask NLWKN) | LBEG GK25; open likely | 18,596 / 851 / 0 | Oker (releases), Söse, Oder (NP Harz) |
| Nordrhein-Westfalen | WISKI JSON | GD NRW IS GK100; dl-zero likely | 39,573 / 1,530 / 0 | KV NRW page [S]; Rur (NP Eifel), Wupper |
| Rheinland-Pfalz | designed JSON REST API | LGB GK25 partial | 1,888 / 227 / 0 (incomplete?) | Ahr, Kyll, Our |
| Saarland | Delft-FEWS PI REST | unknown | **Gap: not in AMBER** | minor |
| Sachsen | HTML pop-ups | LfULG GK25; dl-by likely | 2,952 / 1,952 / 2,848 (incomplete?) | Weißeritz, Zschopau; Rote Weißeritz closed all year [S] |
| Sachsen-Anhalt | WISKI JSON | LAGB GK25; unknown | 10,624 / 53 / 0; 2,027 "dams" (type swap) | Bode (NSG), Selke |
| Schleswig-Holstein | HTML | GÜK250 copy, dl-by [S] | 23,187 / 138 / 0 | flatwater |
| Thüringen | HTML table | TLUBN GK25; dl-by likely | 6,895 / 1,705 / 648 | Schwarza, Loquitz |

Gauge licences [U]: dl-zero in NRW and Berlin, CC BY 4.0 in Bayern, dl-by in most others, gaps in MV, SH, HH, HB.
Every Land restricts paddling through the Untere Wasserbehörde and NSG ordinances (Bayern [S], others [U]).

## 4. Blockers and biggest risks (ranked)

| # | Blocker or risk | Axes | What would unblock it |
|---|---|---|---|
| 1 | **No licensed label set of usable size**: ~117 Rivermap sections, share-alike, key on request; DKV permission-only; guides mostly ZW / WW I | 03, 10 | Owner requests the Rivermap key and accepts a CC BY-SA label file; asks the DKV for WW II+ sections; finds 1-3 unlisted test runs |
| 2 | **Paddling rules local, PDF-only and litigated**; closed rivers look like leads | 08, 03 | Dated rule table for the pilot Land (BKV PDF, Amtsblätter, NSG-VO); `not_checked` default; `closed` out of leads; Impressum decision |
| 3 | **Nearly everything unverified**: licences, formats, survey years, CORS, backends of all 16 Länder | all | Allow the hosts in §9 and a new search budget; verify the pilot Land first |
| 4 | NZ-specific pipeline: NZTM hard-coded, two UTM zones, 16 readers, ~0.6 TB, height-based sea rule | 01, 02, 05 | Configurable CRS, tile origin, datum thresholds, land mask, reader (main 01 Q5) |
| 5 | Flood patchwork: no per-reach layer outside BW [U]; CAMELS-DE daily means only; undocumented backends | 04, 10 | Pilot-Land gauge peaks (GKD, LUBW UDO); national MHQ regression checked against Abfluss-BW and EFAS v5 |
| 6 | Heavy regulation: ~7,000-8,000 hydro units [U]; bypass reaches that are runs; residual flows not open; AMBER inconsistent | 07, 04, 10 | Automatic method validated on NZ first (main 07 Q8); Länder barrier layers; AMBER licence enquiry |
| 7 | Imagery: Bayern DOP unverified ("most important gap"), CORS unknown, EOX fallback NC-SA | 09 | Probe CORS (main 09 §3.4); confirm the Bayern WMS; else corridor cache or deep links |
| 8 | Rain format churn: regular ICON grids end 2026-11-30; RW is HDF5 under `.bin` names; hh:50 hours; ~2-day retention | 05 | Native-grid weights or Open-Meteo copies; two RADOLAN readers; CDC backfill |
| 9 | Cross-border headwaters: Alps (AT, CH), Erzgebirge and Bavarian Forest (CZ), Rur (BE) | 01, 02, 04-07 | Neighbours' LiDAR or GLO-30 with the seam rule; EU-Hydro inflows; `truncated` flag |
| 10 | DEM artefacts: embankments (no breaching), weirs as 1 m steps, engineered channels read as gorges, karst sinks, mill races | 01, 02, 06, 07 | Measure flats on two tiles; Gewässerstruktur 6-7 and barrier masks; T2 until x1 is checked |
| 11 | Label-space shift: German runs are small creeks; NZ positives big gorged rivers (median MAF 362 m³/s) | 10 | German training labels; report by style, size, region |

## 5. Code changes this country needs

| # | Change | Axes | Code named in the files |
|---|---|---|---|
| 1 | Configurable CRS: EPSG:25832 with 33N Länder reprojected, or EPSG:3035 for DE + CZ; Gauss-Krüger (31466-31469) in old data | 01, 02, 07 | EPSG:2193 in ~25 modules (01), 103 times (main 01) |
| 2 | 16 DGM1 harvesters (file tree, Meta4, ATOM); XYZ to LERC COGs; zone-prefixed eastings; 0.5 m cell-centre shift | 01 | streaming code unchanged after conversion |
| 3 | Land, survey and year per reach; seam statistics at Land borders | 01 | `lidar_survey`, `lidar_year`, `seam` |
| 4 | Water flags for cm-rounded heights, or water from polygons | 01 | `lidarpipe.water_flags` |
| 5 | Embankment breaching, or flagged lowland flats | 01 | none in `src/` |
| 6 | Sea from coastline and connectivity (polders, Wadden Sea) | 02 (01 disagrees) | `nz1m.py:74-75` |
| 7 | Node and orient ATKIS axes; drop ditches by class; mask canals and mill races before snapping | 02, 03 | `linz.stream_order`; `models.py:259-269` |
| 8 | Unicode folding (ä, ß); strip kind words (Bach, Fluss, Ache, Graben), keep fork words (Große / Kleine, Weiße / Schwarze / Rote, Wilde); Sorbian names | 02, 03 | `models.norm_river` drops non-ASCII (`Wörnitz` → `w rnitz`); `models._plain` |
| 9 | WW I-VI parser with +/-, ranges, `grade_hardest`; ZW | 03 | "WW III" → NaN, "WW III-IV" → 4.0 today |
| 10 | Country bounding box; regions from config; river-km logs to points | 03 | `research._lonlat` |
| 11 | Gauge adapters per backend; MEZ/MESZ to UTC; W above PNP; hydrological year Nov-Oct | 04 | `lhpapi`-style |
| 12 | Projected (DE1200 polar stereographic) and native ICON grids; HDF5 and RADOLAN-binary readers; hh:50; 5-min sums; no `rain scale` on RW | 05 | `GridSpec`, `weights.py` |
| 13 | GÜK250 legend to `rf_lith` dictionary; dominant rock from text lists | 06, 10 | silent "other" at `ml.py:971` |
| 14 | Hydro points from MaStR + OSM + AMBER; units grouped by plant; `hydro_risk`; weirs per run | 07 | `hydro.classify`, `hydro.snap` |
| 15 | Rule table (`valid_from`, `valid_to`, `status`, `checked_on`, gauge unit and datum, bank side, hours); legal disclaimer block | 08 | `credits.js` `SAFETY` |
| 16 | German track wording; `motor_vehicle=destination` is not private | 08 | `_private()` |
| 17 | 16 WMS sources with `bounds`, `minzoom`, yearly credits; https for TopPlusOpen | 09 | `credits.js` |
| 18 | German flood definition, GLiM-like classes, sub-basin folds, shared keys (Elbe / Labe) | 10 | model registry |

## 6. First pilot area

| Option | For | Against |
|---|---|---|
| **Bayern** (Alps, Bavarian Forest) | First in 04, 07, 08, 09 and main 08 Q4 (02 and 06: Bavaria or BW); very high whitewater; DGM1 CC BY 4.0; gauges with Q and history; ~50 Rivermap sections (Allgäu, Bayerischer Wald, Nordbayern, Karwendel) | DOP unverified; headwaters in Tyrol and Switzerland; most rules, two in court; Alpine diversions; AMBER without heights or dams |
| **Baden-Württemberg** (Black Forest) | Largest Rivermap region (55); only per-reach flood layer (Abfluss-BW [U]); DOP in ELI; zone 32; no file lists a Black Forest river as cross-border | DOP "special permission" clause; GK50 vector may cost; Wutach NSG; Jura karst |
| **Sachsen** (Erzgebirge), with Czechia | Fits 10's pooled DE + CZ design; best historic DOP; AMBER heights | Zone 33; Czech headwaters; 12 Rivermap sections; Rote Weißeritz closed |

Suggested: verify Bayern first, as most files say; fall back to the Black Forest if the Bayern DOP or the Austrian
headwaters stall; plan the Erzgebirge with the Czech pilot. Axis 01 also asks whether to build only the uplands
(less than half the compute).

## 7. Licence posture

| Licence | German sources | Meaning for the published site |
|---|---|---|
| dl-by | most Land DGM1, ATKIS, DOP, gauges [U]; BKG products [U]; MaStR [D]; TopPlusOpen [D]; BfN [U] | Name the source, link the licence, note changes; one line per Land with the year |
| dl-zero | NRW geodata; Berlin [U]; PEGELONLINE [D] | No conditions; credit anyway |
| CC BY 4.0 | DWD [D]; CAMELS-DE [S]; Bayern [U]; MV DOP [D]; JRC, GPPD, GDW; basemap.de [U] | Attribution; DWD wants "Source: Deutscher Wetterdienst" |
| GeoNutzV | BGR GÜK250, GK1000, HÜK250 [S] | Believed to allow any use with a source note [U] |
| Copernicus terms | GLO-30, EU-Hydro, EFAS | Free with credit; EU Login breaks unattended rebuilds |
| Non-commercial | EOxCloudless 2025 (NC-SA) [D]; GRDC | Site stays non-commercial while EOX is the fallback |
| Share-alike | Rivermap CC BY-SA 4.0 [S] | Published label file takes the same licence |
| ODbL | OSM (Overture), OpenFreeMap, Rivermap's ODbL extract | ODbL on OSM-derived published columns |
| Permission / © | DKV database and guides, canua, BKV and KV NRW PDFs, club sites, NLWKN key | Not shipped without written permission; summarise and link |
| Unclear | AMBER; LGL-BW DOP clause; Hessen fee law; ELI OSM letters (not licences) | Ask first; AMBER internal only |

Code: `open-mastr` is AGPL-3.0 (tool only); `omfiles` is GPL-2.0-only (main 05 Q11). Official German data carry no
NC term (02), so Germany could drop NC if EOX is replaced (main 09 Q1).

**Legal notice and liability (08; [U] except § 60 BNatSchG [V]).** An Impressum (name, address) may be required:
§ 5 DDG for business-like services, § 18 Abs. 1 MStV for anything not purely personal. "We accept no liability" is
void in standard terms for negligent injury (§ 309 Nr. 7a BGB); frame the site as information, not advice (§ 675
Abs. 2 BGB), without warranty "to the extent the law allows", and cite own risk in nature (§ 60 BNatSchG). No German
case holds a route publisher liable [S]. The EU Product Liability Directive 2024/2853 treats software as a product
from 9 Dec 2026 (free open-source software outside commercial activity excluded). German original wins over
translations; closed rivers get no put-in, take-out or access lines.

## 8. Open questions for the owner

| # | Question | Axes | Suggested default |
|---|---|---|---|
| 1 | Whole country or uplands only? | 01 | none |
| 2 | Which Land first? | 02, 04, 06-09 | Bayern, BW, Sachsen |
| 3 | One CRS (25832, or 3035 with Czechia) or native zones? | 01 | none |
| 4 | Foreign headwaters: neighbours' LiDAR, GLO-30 or EU-Hydro inflows? | 01, 02 | none |
| 5 | ~0.6 TB of COGs; re-host them? Breaching first? | 01 | none |
| 6 | Länder ATKIS or EU-Hydro (EU Login)? Validation target? Sorbian names? | 02 | none |
| 7 | Request the Rivermap key; accept a CC BY-SA label file? | 03, 10 | yes (03's plan) |
| 8 | Ask the DKV for sections and rules, or build rule tables by hand? | 03, 08, 10 | owner asks; agents contact no one |
| 9 | Positive class: WW II+ only? | 03, 10 | WW II+ natural flow; touring left out |
| 10 | Closed rivers in training and on the map? | 03, 08, 10 | legal flag; total bans out of leads, listed "Closed" |
| 11 | Status of unchecked rivers | 08 | `not_checked` |
| 12 | Dam-release runs (Oker, Wupper, Rur) | 10 | flagged, held out or "regulated" |
| 13 | Diverted reaches in leads; weirs as a signal | 07 | label only; weir count in the audit CSV |
| 14 | Paddlers for 1-3 held-out runs | 03 | none |
| 15 | Own MHQ regression or Länder values; flood definition | 04, 10 | own regression, Länder to validate |
| 16 | Undocumented backends; contact LUBW, LfU, NLWKN? | 04 | none |
| 17 | RW observed, no gauge scaling, snow separately? | 05 | RW; no scaling |
| 18 | Native ICON grid in `weights.py` or Open-Meteo copies? | 05 | none |
| 19 | GÜK250 or one Land at 1:25k; GeoNutzV; LAWA types; Gewässerstruktur mask | 06 | GÜK250 |
| 20 | MaStR via `open-mastr` | 07 | tool, not shipped |
| 21 | Live WMS or corridor cache; basemap.de or OpenFreeMap; historic layers | 09 | none |
| 22 | Impressum; commercial status; live gauge rules | 08, 09 | none |
| 23 | DE + CZ model or per country; T3 or T2 | 10 | pooled; T2 until checked |
| 24 | Allow the hosts below and a search budget | 01-09 | one country at a time |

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
- **Operators, paddling, tiles**: `www.talsperrenkomitee.de`, `www.harzwasserwerke.de`, `www.wupperverband.de`,
  `www.ruhrverband.de`, `wver.de`, `www.talsperren-sachsen.de`, `www.kanu.de`, `rivermap.org`,
  `tiles.openfreemap.org`, `tiles.versatiles.org`.
- **Named only in source tables** (03, 08): `api.rivermap.org`, `efb.kanu-efb.de`, `www.kanu-bayern.de`,
  `www.gesetze-im-internet.de`, `www.gesetze-bayern.de`, `geodienste.bfn.de`.

## 10. Where the axis files disagree

| Topic | Disagreement |
|---|---|
| Sea mask | 01: NZ's `SEA_MAX_Z` and `TIDAL_MAX_M` work (NHN ≈ sea level). 02: do not use them; land below sea level must not become sea |
| Label counts | 03: ~117 sections in Rivermap's index; main 03: 150-300 whitewater rivers; 10: 300-800 WW II+ sections |
| Rivermap licence | 03: extract CC BY-SA 4.0 or ODbL, but contributor notes listed as CC BY 4.0; 04 calls "rivermap.eu" proprietary |
| Same Land, other licence | MV: DGM1 dl-by (01), network and DOP CC BY 4.0 (02, 09). Hessen: gap (01), dl-zero (02), dl-by gauges (04), fee law (09). Berlin: dl-zero (01, 02), dl-by in Brandenburg's DOP credit (09). Bremen: gap (01), CC BY 4.0 (02). Saarland: gap (01), dl-by (02, 09) |
| AMBER | CC BY 4.0 in the Nature paper, "copyright" in the EEA catalogue (07) |
| Rote Weißeritz | closed all year (03 [S]) vs release-event candidate (07 [U]) |
| NRW agency | LANUV (04, 07) vs LANUK (02, 08) |
| GeoNutzV | 06: allows commercial use [U]; main 06 Q2 groups it with non-commercial sources |
| Whitewater rating | Thüringen medium-high (01) vs medium (04, 06, 08); Sachsen high (01) vs medium-high (08) |
