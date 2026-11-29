# Czechia: readiness overview

Summary of the ten Czech axis files ([`01`](01-terrain.md) … [`10`](10-model-transfer.md)) and of sections 3 and 7
of the main reports ([`../../01-terrain.md`](../../01-terrain.md) … [`../../10-model-transfer.md`](../../10-model-transfer.md)).
Reference: [`../new-zealand/`](../new-zealand/); nearest comparison: [`../germany/`](../germany/). Written 2026-11-29.

> **Least-verified country of the study.** No Czech host was reachable and the search budget ran out first. The
> files' marks are kept: **[V]** read directly; **[D]** maintained docs or code quoting the provider; **[S]** search
> summary; **[U]** UNVERIFIED. This README adds no facts beyond the axis files.

## 1. Verdict

On paper Czechia is an easy port. It has a national bare-earth LiDAR model, a national river network with official
catchment codes, ČHMÚ weather, radar and station data under CC BY 4.0, and one orthophoto tile cache. The country is
small (~80 tile equivalents, ~8 h). But almost none of this is verified [U]. Three blockers: **labels** (~66 open
Rivermap sections and a touring-dominated guide culture are too few independent whitewater rivers for a Czech
model), the **flood index** (no open per-reach product; ČHMÚ values for ungauged profiles are paid and use-limited
[U]) and the **geology licence** (ČGS 1:50k vector terms unknown). Start with a verification pass (§9) and the
owner's requests to Rivermap, raft.cz, ČHMÚ and ČGS. In parallel, do the code prerequisites (§5). Then pilot in
Šumava (§6), with Czechia as the test country of a pooled Germany + Czechia model.

## 2. Axis table

| # | Axis | Recommended source(s) | Resolution / coverage | Licence | Readiness | Verification | File |
|---|---|---|---|---|---|---|---|
| 01 | Terrain | ČÚZK **DMR 5G** ground points gridded to 1 m; **DMR 4G** 5 m pre-scan; GLO-30 or neighbours at borders | National; ~1-2 pts/m² before ground filtering; ~0.18 m (open) / 0.3 m (forest) error; flown 2009-2013 [U] | CC BY 4.0 since 2023-07-01 [U] | Workable with gaps | Unverified (GLO-30 only [V]) | [01](01-terrain.md) |
| 02 | Hydrography | **DIBAVOD** + ČHP 4th-order catchments; **ZABAGED** lines, Geonames; **EU-Hydro** for foreign headwaters | 1:10,000; ~9,000 ČHP units of ~10 km² [U] | DIBAVOD free with citation [U]; ZABAGED CC BY 4.0 [U]; EU-Hydro EU Login [S] | Workable with gaps | Partly (OSM [V]) | [02](02-hydrography.md) |
| 03 | Known runs | **Rivermap RCSD** (API key); **raft.cz** (permission); OSM tags; Povodí releases | Rivermap ~66 sections [S]; OSM 64 graded ways [V] | CC BY-SA 4.0 / ODbL [S]; raft.cz, guides all rights reserved [U] | **Blocker** [^a] | Partly | [03](03-known-runs.md) |
| 04 | Flow / floods | **Own regression** on ČHMÚ gauge Q_N (MAF ≈ Q2 + 0.186 (Q5 − Q2)); HPPS, open data; Povodí outflows; EFAS v5 check | ~500 profiles [U]; CAMELS-CZ (453) unreleased [S] | Open data CC BY 4.0 [D]; data on order paid [U] | Unknown [^b] | Partly | [04](04-flow-floods.md) |
| 05 | Rainfall | ČHMÚ **`merge1h`** radar-gauge merge [S]; **ALADIN CZ 1 km** [V] + **ICON-D2** [V]; ČHMÚ gauges [D] | ALADIN hourly to +72 h, ready +3.6-4.5 h [V]; `merge1h` grid, latency [U] | CC BY 4.0 [D] | Workable with gaps | Partly | [05](05-rainfall.md) |
| 06 | Geology / channel | ČGS **GEOČR50** 1:50k; EGDI 1:1M at borders; WFD types, HEM | National 1:50k [U] | Unknown (CZ1) [U] | Unknown [^c] | Unverified | [06](06-geology-channel.md) |
| 07 | Barriers / hydro | **VÚV TGM** barriers + ZABAGED; **ERÚ** register; **OSM**; Povodí; WISE | OSM box: 11,122 weirs, 446 hydro plants [V]; ~1,500 MVE [U] | ODbL [V]; AMBER disputed [V]; national [U] | Workable with gaps | Partly | [07](07-barriers-hydro.md) |
| 08 | Access / law | AOPK protected areas and zones; NP visitor rules; ÚSOP | National boundaries; rules in PDFs [U] | AOPK CC BY 4.0 [U] | Workable with gaps | Unverified | [08](08-access-law.md) |
| 09 | Imagery | ČÚZK **`ORTOFOTO_WM`** tiles; **EOxCloudless 2025**; own hillshade; Mapy.com deep link | 0.125 m, half the country re-flown yearly [D]; EOX 10 m [V] | ČÚZK CC BY 4.0 [U]; EOX CC BY-NC-SA [D] | Workable with gaps | Partly (CORS [U]) | [09](09-imagery-basemaps.md) |
| 10 | Model transfer | Pooled DE + CZ (+ NZ, reduced weight), leave-one-country-out; zero-shot NZ + AOA as reference | ~0.2 M reaches; ~80-150 WW II+ sections on ~50-80 rivers [U]; parity T2-T3 | follows labels | Workable with gaps (pooled only) | Unverified | [10](10-model-transfer.md) |

[^a]: **Known runs, Blocker.** Main 03 §3.1 needs ≥ 100 rivers for a country model and ≥ 40 (≥ 25 with published
    points) for a test set. No licensed source shows that today: Rivermap's ~66 sections may span fewer than 40 rivers,
    and raft.cz and the guides need permission. Unblock: Rivermap key, raft.cz permission (owner asks), a river count,
    the pooled design.

[^b]: **Flow, Unknown (blocker risk).** M1 and M6 depend on whether HPPS or the open-data `hydrology` section
    publishes reusable Q_N per gauge, and M2 on whether ≥ 300 gauges have peak series. Main 04 names "ČHMÚ data on
    order" a red flag.

[^c]: **Geology, Unknown (gate).** "Do not start until CZ1 is answered" (06). The fallbacks (EGDI 1:1M, GLiM) are too
    coarse, so the port would drop to parity T1.

**Where the files disagree**

| Topic | Disagreement | Use |
|---|---|---|
| ČÚZK hosts | 01, 06: `*.cuzk.cz`; 02, 07, 09: `*.cuzk.gov.cz`; 09 says services moved to `cuzk.gov.cz` [D] | Allow both |
| DMR 5G | 01: points to grid; 06: "2 m-class TIN / grid"; 10: density and spacing [U] | 01 |
| Rivermap | 03 §1-2: CC BY-SA / ODbL; 03 §3: contributor notes "CC BY 4.0" | Assume share-alike |
| OSM tags | 03 queried Overpass (64 ways, 87 nodes) [V]; 10: "Overpass blocked" | 03 |
| ČHMÚ licence page | 04 quotes it via `wetterdienst` [D]; 05: that page is offline, licence only via data.gov.cz [D] | CC BY 4.0 either way |
| Release runs | 08: Ostravice (Šance), Dyje (Vranov); 07: Ostravice "natural or partly regulated", no Vranov; 10 adds Svratka (Vír) | One release table at verification |
| Label counts | 03: ~66 sections [S]; 10: ~80-150 estimated [U] | Count rivers |

Tier scales differ: terrain tiers (01) run 1 (NZ-like) to 3 (global), and sparse forest ground makes Czechia tier 2
[U]. Model parity tiers (10) run T0 to T3. Czechia is T2, and T3 only after a DMR 5G vs NZ 1 m comparison.

## 3. Regional differences that matter

**National parks** (08, all [U]). NP rules change yearly, so rules need `valid_from` / `valid_to`. A closure is an
access flag, not a negative label (03).

| Area | Rivers | Reported rule |
|---|---|---|
| Šumava | Vydra, Otava, Křemelná, Teplá Vltava | Named stretches, season, minimum at a named vodočet; Studená Vltava, upper reaches closed |
| Krkonoše | Labe above Špindlerův Mlýn, Úpa, Jizerka, Malá Úpa | Visitor-rule restrictions |
| České Švýcarsko | Kamenice gorges, Křinice | Operator boat rides; private paddling reported banned |
| Podyjí | Dyje, Vranov to Znojmo | Designated stretch and times; hydropeaking |
| ~26 CHKO, reserves, quiet zones | Vltava, Lužnice, Berounka, Jizera, Ostravice … | Landing, camping, reserve rules; no access across quiet zones |

**Povodí enterprises** (02, 04, 07, all [U]). Each has its own HTML gauge tables, station ids that differ from
ČHMÚ's, and its own terms. None has a machine-readable release calendar. Live flow needs six adapters.

| Enterprise | Relevance (04) | Reservoirs and releases |
|---|---|---|
| Vltavy | High | Lipno, Orlík, Slapy; Čertova stěna releases (with ČEZ) |
| Labe | High | Pastviny, Josefův Důl, Labská (candidates) |
| Ohře | Medium | Krušné hory creeks |
| Odry | High | Slezská Harta, Kružberk, Šance; Moravice releases |
| Moravy | Medium-high | Vír, Vranov; Mohelno (ČEZ) |

**Cross-border headwaters**: Ohře / Eger from Bavaria (~11.9 E, outside the ALADIN CZ domain: use ALADIN CE or
ICON-D2, 05); Svatava (DE); Lužnice, Malše, Dyje (AT); Odra, Opava, Olše (PL); Krkonoše, Jeseníky and Beskydy border
streams (PL). The fallbacks are the neighbours' DTMs or GLO-30 (01), EU-Hydro (02), OPERA (05), MaStR and OSM (07). On
the Dyje and Křinice two legal systems apply (08). Every network ends at a border (Labe at Hřensko, Odra at Bohumín),
so the tile job must accept border outlets (02).

**Other**: 2024 floods in the Jeseníky and Beskydy postdate the LiDAR (01). Two radars only, with likely beam
blockage over every border range (05). Weak flysch in the Beskydy against crystalline rock elsewhere (06). About
24,000 fishponds, mostly away from the whitewater (02, 07). All [U].

## 4. Blockers and biggest risks, ranked

| Rank | Risk | Axis | Unblock |
|---|---|---|---|
| 1 | Too few independent, licensed whitewater rivers; touring (ZW / WW I) dominates | 03, 10 | Rivermap key; raft.cz permission; WW II+ policy; pooled DE + CZ; ≥ 30 test rivers in ≥ 4 mountain groups |
| 2 | No open per-reach flood index; bought ČHMÚ values not republishable | 04, 10 | Ask ČHMÚ (bulk licence, `hydrology` section); own regression on public Q_N; EFAS v5 fallback |
| 3 | Nearly every fact [U] | all | §9 hosts and a new search budget |
| 4 | ČGS vector licence unknown | 06 | CZ1 answered; else EGDI and parity T1 |
| 5 | Old, sparse LiDAR (2009-2013, before the 2024 floods); TIN interpolation under forest and water | 01, 10 | Check for a newer campaign; survey-year flag; TIN-edge band; x1 comparison before T3 |
| 6 | Release runs and weirs everywhere; ERÚ probably without coordinates | 07, 03 | Automatic classification (main 07 §3.2); `dam_release`; validate on NZ first |
| 7 | NP rules in PDFs, changed yearly; injury disclaimers void | 08 | Hand-built table for the pilot NP; legal review |
| 8 | NZ-specific code (CRS, names, grades) | 01-03 | §5 |
| 9 | `merge1h` latency and retention unknown (~7 days kept [S]) | 05 | Measure; model short-lead proxy meanwhile |
| 10 | ČÚZK tile CORS, limits, licence unconfirmed | 09 | Probe (main 09 §3.4); EOX fallback verified |

## 5. Code changes this country needs

| Change | Where | Axis |
|---|---|---|
| Configurable CRS, tile origin, datum and land mask; native **EPSG:5514** (negative E-N); guard against EPSG:2065 (south-west axes), ESRI:102067; S-JTSK/05 grid for overlays; check one known point | EPSG:2193 hard-coded 103 times (main 01) | 01, 02, 07 |
| Bpv heights (EPSG:5705), border seam rule; sea and tidal rules off; border outlets (R3) | tile job | 01, 02 |
| **Point-cloud gridding**: ATOM harvester (~8,000 SM5 sheets), TIN-linear 1 m grid, LERC COGs, TIN-edge band | new stage | 01 |
| Water and lakes from polygons, not the planar test; survey year; flag 2024 flood areas | `lidarpipe.water_flags`, lake table | 01 |
| **Diacritics**: NFKD folding (today `Úpa` → `pa`); Czech kind words stripped, fork words (Divoká/Tichá, Teplá/Studená, Bílá/Černá) kept; aliases, case forms, German and Polish names | `models.norm_river`, `models._plain` | 02, 03 |
| **Czech grades**: ZWA-ZWC, WW ranges, `grade_hardest`; "nesjízdný" as a stretch negative | `labels.parse_grade` ("WW III" → NaN) | 03, 10 |
| Country box; regions from config; mill-race masking before snapping; river-km conversion | `research._lonlat`, placement | 02, 03, 07 |
| **GRIB1 bzip2** with de-accumulation (eccodes or `.om`) | `gribberish` is GRIB2-only | 05 |
| **ODIM HDF5** radar and projected grids (ALADIN CE Lambert); ICON native grid; 06 UTC days; `meta4.csv` quality codes; rain/snow split | `GridSpec`, `weights.py`, gauges | 05 |
| Q_N → MAF; ČHMÚ accuracy classes; HPPS / Povodí adapters (maybe Windows-1250) | flow layer | 04 |
| Czech lithology dictionary to `rf_lith` / CGI | geology join | 06 |
| Automatic hydro points; clip by border; `diverted` + `dam_release`; `hydro_risk` | `hydro.classify`, `hydro.snap` | 07 |
| Rule table, gauge rules in cm, Czech text, EU disclaimer | web data, `credits.js` | 08 |
| `_WM` tiles (`{z}/{y}/{x}`); EPSG:3857 for the archive WMS | Map page | 09 |
| Folds by ČHP sub-basin (sea outlets give three); LORO by mountain group | `ml.py` | 10 |

## 6. Suggested first pilot

| Option | Proposed by | For | Against |
|---|---|---|---|
| **NP Šumava** | 08 Q1, main 08 Q4 | "Clearest rules and the most whitewater"; granite and gneiss (06); the Lipno bypass is the release-run archetype (07); Lipno tests sloping-reservoir TINs (01) | Hand-built NP rules; Rivermap lists 2 "Böhmerwald" sections (03); radar blockage (05) |
| Krkonoše + Jizerské hory | 10, 06 | Snowmelt WW II-IV; many rivers close together; EOX probed here (09) | KRNAP rules; Polish streams |
| Jeseníky + Beskydy | 06 CZ5 | Flysch tests the "hard rock" signal; Moravice releases | 2024 floods postdate the LiDAR |
| Whole country | main 04 Q9 | ~8 h compute; axis 10 needs ≥ 4 mountain groups | Legal work is the bottleneck (main 08) |

Suggestion: route the whole country (it is small), but run the legal, label and hydro pilot in **Šumava**, with
Krkonoše second. The model evaluation still needs labels from all mountain groups (10).

## 7. Licence posture

| Class | Sources | Site consequence |
|---|---|---|
| CC BY 4.0 | ČÚZK [U]; ČHMÚ open data, ALADIN, radar [D]; DWD [D]; ECMWF; OPERA [S]; JRC, GPPD [V]; AOPK, ERÚ, WISE, LamaH-CE [U]; DIBAVOD possibly [U] | Credits: "© ČÚZK"; "Český hydrometeorologický ústav" + licence link + "data were changed"; "© VÚV TGM, v.v.i."; "Source: Deutscher Wetterdienst" |
| Copernicus / EU | GLO-30 (own credit string [V]); EU-Hydro, CLC (EU Login); EFAS; E-OBS historically NC [U] | Exact strings; logins break unattended rebuilds |
| Share-alike / ODbL | Rivermap [S]; OSM [V] | Published label or class files take the same licence; one file per licence |
| Non-commercial | EOxCloudless 2025 [D] | Fine while the site stays non-commercial (NZ already is, via NIWA) |
| Permission only | raft.cz, kilometráže, guides, ČSK (EU database right) [U]; Mapy.com key + logo [D]; ČGS vectors, Povodí, HEM [U] | Nothing without written permission; Mapy.com as a deep link |
| Paid | **ČHMÚ data on order** (Q1-Q100, M-day flows, any profile) [U] | Validation only; derived values not publishable |
| Unknown | HPPS, CAMELS-CZ, AMBER, ČÚZK tile limits | Keep out of published files |

**Liability (08, all [U], not legal advice).** Civil Code § 2898 disregards advance exclusions of liability for
injury. § 2950 limits liability for free information to harm caused knowingly. § 2900 sets a general duty of care.
Act 480/2004 Sb. sets identification duties. The EU Product Liability Directive 2024/2853 applies from 9 Dec 2026; it
excludes non-commercial free and open-source software and information content (Czech transposition [U]). For the
site: present it as information, not advice ("provided without warranty, to the extent the law allows"). Put the
disclaimer and rule summaries in Czech and English (the Czech text wins). Default every river to `not_checked`, and
never show "open now" without a live reading. Grey out closed stretches, suggest no routes across quiet zones, and
note the forest driving ban. Get a legal review before launch.

## 8. Open questions for the owner

| # | Question | Axes | Default given |
|---|---|---|---|
| 1 | Allow the §9 hosts and a search budget for verification? | 01-09 | Verify one country at a time (main 07) |
| 2 | Stay non-commercial? Accept CC BY-SA / ODbL published files? | 01-03, 07, 09 | ODbL class files with OSM credit (main 07) |
| 3 | Ask Rivermap (key), raft.cz, guide authors and clubs for permission? | 03, 07, 10 | Owner asks; agents contact no one |
| 4 | Positive class WW II+, or also WW I / ZWC? | 03, 10 | WW II+; touring left out (10) |
| 5 | Release-only runs (Čertova stěna, Moravice): positive, held out, "regulated"? | 01, 03, 04, 07, 10 | `diverted` + `dam_release` label (07); hold out (10) |
| 6 | Snowmelt-only creeks count the same? | 10 | Positives (10) |
| 7 | A Czech paddler to name 1-3 unlisted test runs? | 03 | — |
| 8 | Contact ČHMÚ (bulk data, `hydrology`, HPPS reuse); buy data? | 04, 10 | Own regression, official values as validation (main 04) |
| 9 | Accept 2009-2013 terrain with a survey-year flag? | 01 | Carry the survey year; flag 2024 flood areas (01 gotcha 1) |
| 10 | Native S-JTSK or EPSG:3035 for a joint build with Germany? | 01 | Native, simplest (01) |
| 11 | Weaker x1 features in forested gorges? | 01, 10 | T3 only after the comparison (10) |
| 12 | Foreign headwaters: cross-border DEM or EU-Hydro inflows? | 01, 02 | — |
| 13 | DIBAVOD as reference, ČHP and gauges as the check? | 02 | Yes (02) |
| 14 | Fishponds as lake nodes or burned through? Show German and Polish names? | 02 | — |
| 15 | `merge1h` observed; ALADIN, ICON-D2 or both; Povodí rain gauges? | 05 | `merge1h` + short leads (05) |
| 16 | Ask ČGS about GEOČR50 vectors (CZ1)? WFD types, HEM, Beskydy on purpose? | 06 | No geology until CZ1 (06) |
| 17 | Pool Czechia with Germany? | 07, 10 | Pooled, LOCO (10) |
| 18 | `diverted` reaches excluded or labelled? | 07 | Label only (main 07) |
| 19 | Pilot NP Šumava or whole country? | 04, 08 | Šumava (main 08) |
| 20 | Default status for unchecked rivers? NP rules by hand or ask the parks? Translate the site? Show touring rivers? AOPK polygons acceptable? | 08 | `not_checked` (main 08 Q2) |
| 21 | Confirm ČÚZK tile terms; Mapy.com key; archive layers; "2024-2025" card date? | 09 | Mapy.com deep link (09) |

## 9. Hosts to allow for a verification pass

Union of the files' lists (some hostnames are themselves [U]). Allow bare and `www.` forms.

| Purpose | Hosts |
|---|---|
| ČÚZK | `geoportal.cuzk.cz`, `geoportal.cuzk.gov.cz`, `atom.cuzk.gov.cz`, `ags.cuzk.cz`, `ags.cuzk.gov.cz`, `www.cuzk.cz`, `cuzk.gov.cz`, `www.cuzk.gov.cz`, `services.cuzk.gov.cz` |
| ČHMÚ | `www.chmi.cz`, `hydro.chmi.cz`, `opendata.chmi.cz` |
| Water, hydro | `www.dibavod.cz`, `heis.vuv.cz`, `www.vuv.cz`, `eagri.cz`, `www.mzp.cz`, `www.eru.gov.cz`, `www.ote-cr.cz`, `www.cez.cz` |
| Povodí | `www.pvl.cz`, `www.pla.cz`, `www.poh.cz`, `www.pod.cz`, `www.pmo.cz` |
| Geology, nature | `www.geology.cz`, `mapy.geology.cz`, `data.geology.cz`, `egdi.geology.cz`, `www.nature.cz`, `data.nature.cz`, `drusop.nature.cz` |
| National parks | `www.npsumava.cz`, `www.krnap.cz`, `www.npcs.cz`, `www.nppodyji.cz` |
| Law, open data | `www.e-sbirka.cz`, `www.zakonyprolidi.cz`, `eur-lex.europa.eu`, `data.gov.cz` |
| Paddling | `www.raft.cz`, `www.kanoe.cz`, `rivermap.org`, `api.rivermap.org`, `www.riverapp.net` |
| Maps | `geoportal.gov.cz`, `kontaminace.cenia.cz`, `api.mapy.com`, `mapy.com`, `developer.mapy.com`, `gs-pub.praha.eu`, `tiles.openfreemap.org` |
| EU, neighbours | `land.copernicus.eu`, `sdi.eea.europa.eu`, `www.eea.europa.eu`, `ewds.climate.copernicus.eu`, `dataspace.copernicus.eu`, `zenodo.org`, `amber.international`, `opendata.dwd.de`, the EUMETNET ORD API host (unnamed in 05) |
