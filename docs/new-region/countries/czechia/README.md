# Czechia: readiness overview

Summary of the ten Czech axis files for the river-finder new-region playbook. Written 2026-11-29 from
[`01-terrain.md`](01-terrain.md) to [`10-model-transfer.md`](10-model-transfer.md) and sections 3 and 7 of the
main reports ([`../../01-terrain.md`](../../01-terrain.md) … [`../../10-model-transfer.md`](../../10-model-transfer.md)).
The reference country is New Zealand ([`../new-zealand/`](../new-zealand/)). The nearest comparison is Germany
([`../germany/`](../germany/)).

> **Least-verified country of the study.** The research session could reach no Czech host (ČÚZK, ČHMÚ, VÚV TGM,
> ČGS, AOPK, Povodí, raft.cz), and its web-search budget ran out before the Czech queries. Most facts are prior
> knowledge. Each axis file's own mark is kept here: **[V]** read directly (V, V-probe, V-q, probe, P, VERIFIED);
> **[D]** from maintained docs or code that quote the provider (DOC, D, E, V-pkg); **[S]** from a search summary
> (S, SEARCH, V-s, V-web); **[U]** UNVERIFIED. Nothing in this README adds facts beyond those files.

## 1. Verdict

On paper, Czechia is one of the easiest ports. It has a national bare-earth LiDAR terrain model, a national river
network with official catchment codes, ČHMÚ weather, radar and station data under CC BY 4.0, and one national
orthophoto tile cache. It is small enough (~80 tile equivalents, ~8 h) to rebuild in one night. But almost none of
this is verified [U]. Three things block a real port. **Labels**: about 66 open Rivermap sections, and a guide
culture of touring rivers, give too few independent whitewater rivers for a Czech-trained model. **Flood index**:
there is no open per-reach flood product, and ČHMÚ values for ungauged profiles are paid and use-limited [U].
**Geology licence**: the terms for the ČGS 1:50k vectors are unknown. Start with a verification pass (hosts in §9)
and the owner's requests to Rivermap, raft.cz, ČHMÚ and ČGS. In parallel, do the code prerequisites (§5). Then run
a pilot in Šumava (§6), with Czechia as the test country of a pooled Germany + Czechia model.

## 2. Axis table

| # | Axis | Recommended source(s) | Resolution / coverage | Licence | Readiness | Verification | File |
|---|---|---|---|---|---|---|---|
| 01 | Terrain | ČÚZK **DMR 5G** ground points, gridded to 1 m by us; **DMR 4G** 5 m for the pre-scan and fallback; neighbours' DTMs or GLO-30 at the borders | National, 78,871 km²; ~1-2 pts/m² before ground filtering; mean error ~0.18 m open, ~0.3 m forest; flown 2009-2013 [U] | CC BY 4.0 since 2023-07-01 [U]; GLO-30 Copernicus licence [V] | Workable with gaps | Unverified (only GLO-30 probed) | [01](01-terrain.md) |
| 02 | Hydrography | **DIBAVOD** (VÚV TGM) sections + 4th-order ČHP catchments; **ZABAGED** lines and names; ČÚZK Geonames; **EU-Hydro v1.3** for foreign headwaters | 1:10,000 base; ~9,000 ČHP units of ~10 km² [U]; EU-Hydro 1:30,000 [S] | DIBAVOD "free with citation", possibly CC BY [U]; ZABAGED CC BY 4.0 [U]; EU-Hydro open, needs EU Login [S] | Workable with gaps | Partly (OSM samples [V], EU-Hydro [S]) | [02](02-hydrography.md) |
| 03 | Known runs | **Rivermap RCSD** extract (API key); **raft.cz** kilometráže (permission); OSM whitewater tags; Povodí release notices | Rivermap ~66 CZ sections [S]; OSM 64 graded ways, 87 nodes [V]; raft.cz "most rivers" [U] | Rivermap CC BY-SA 4.0 / ODbL [S]; raft.cz, guides: all rights reserved [U]; OSM ODbL | **Blocker** [^a] | Partly | [03](03-known-runs.md) |
| 04 | Flow / floods | **Own regression** of MAF on ČHMÚ gauge Q_N (MAF ≈ Q2 + 0.186 (Q5 − Q2)); ČHMÚ HPPS and open data; Povodí pages for reservoir outflows; EFAS v5 as check | ~500 reporting profiles [U]; CAMELS-CZ 453 catchments, not released [S]; EFAS 1 arcmin [S] | ČHMÚ open data CC BY 4.0 [D]; data on order paid, use-limited [U]; HPPS terms [U] | Unknown [^b] | Partly | [04](04-flow-floods.md) |
| 05 | Rainfall | Observed: ČHMÚ **`merge1h`** (radar merged with gauges, ODIM HDF5) [S]; forecast: **ALADIN CZ 1 km** [V] + **ICON-D2** [V]; ČHMÚ 10-min/hourly gauges [D] | ALADIN ≈1 km, hourly to +72 h, ready +3.6-4.5 h [V]; ICON-D2 2.2 km, +1.4 h [V]; `merge1h` grid and latency [U] | CC BY 4.0 (ČHMÚ [D], DWD [D]); OPERA CC BY 4.0 [S] | Workable with gaps | Partly | [05](05-rainfall.md) |
| 06 | Geology / channel | ČGS **GEOČR50** 1:50k; ČGS 1:500k / EGDI 1:1M for the borders; WFD river types and HEM for channel form; 1 m sections on DMR 5G | National 1:50k [U] | **Unknown**: possibly WMS-only or licence agreement (CZ1) [U] | Unknown [^c] | Unverified (EGDI domain [S]) | [06](06-geology-channel.md) |
| 07 | Barriers / hydro | **VÚV TGM** barrier inventory + ZABAGED objects; **ERÚ** generation-licence register; **OSM**; Povodí reservoir data; WISE pressures | OSM box: 11,122 weirs, 2,169 dams, 446 hydro plants [V]; AMBER 5,482 [V]; ~1,500 MVE [U] | OSM ODbL [V]; AMBER CC BY 4.0 vs "copyright" [V]; national CC BY [U] | Workable with gaps | Partly (OSM, AMBER, JRC, GPPD [V]) | [07](07-barriers-hydro.md) |
| 08 | Access / law | AOPK ČR protected-area and zone data; NP visitor rules (Šumava, KRNAP, České Švýcarsko, Podyjí); ÚSOP texts | National boundaries; rules as PDF or web pages [U] | AOPK probably CC BY 4.0 [U]; rule texts official [U] | Workable with gaps | Unverified | [08](08-access-law.md) |
| 09 | Imagery / basemaps | ČÚZK **`ORTOFOTO_WM`** tile cache; **EOxCloudless 2025** fallback; own hillshade; OpenFreeMap; Mapy.com as a deep link | 0.125 m, national, one half re-flown each year [D]; EOX 10 m [V] | ČÚZK CC BY 4.0 [U]; EOX CC BY-NC-SA 4.0 [D]; Mapy.com key + logo [D] | Workable with gaps | Partly (EOX [V]; ČÚZK secondary only; CORS [U]) | [09](09-imagery-basemaps.md) |
| 10 | Model transfer | Pooled Germany + Czechia (+ NZ at reduced weight), leave-one-country-out; zero-shot NZ model with an AOA map as reference; fine-tune at ≥ 20-50 CZ rivers | ~0.2 M domain reaches; ~80-150 WW II+ sections on ~50-80 rivers; 1-3 % positive [U]; parity T2, T3 after checks | follows the label sources | Workable with gaps (pooled only) | Unverified | [10](10-model-transfer.md) |

[^a]: **Known runs, Blocker.** Main report §3.1 asks for ≥ 100 rivers to train a country model and ≥ 40 rivers
(≥ 25 with published put-in and take-out) for a test set. No source that is licensed today shows this. Rivermap's
~66 sections may cover fewer than 40 rivers. raft.cz and the printed guides need permission. Axis 10 expects < 100
rivers in total. What unblocks it: a Rivermap API key, raft.cz permission (the owner asks; agents contact no one),
a count of distinct rivers, and the pooled design (axis 10).
[^b]: **Flow, Unknown (blocker risk).** M1 (a per-reach index) and M6 (a licence to publish derived values) depend
on two unknowns: whether HPPS or the `hydrology` open-data section publishes Q_N per gauge under reusable terms, and
whether ≥ 300 gauges have peak series (M2). Main report §3.1 names "ČHMÚ data on order" as a red flag.
[^c]: **Geology, Unknown (gate).** The axis file says "do not start until CZ1 is answered". Its fallbacks (EGDI 1:1M,
GLiM) are too coarse for reach features. Without them the port drops to parity tier T1 (no `hard_up`, `bed_hard`).

**Where the files disagree**

| Topic | Disagreement | Use |
|---|---|---|
| ČÚZK hosts | 01 and 06 use `geoportal.cuzk.cz`, `ags.cuzk.cz`, `www.cuzk.cz`; 02, 07 and 09 use `*.cuzk.gov.cz`. 09 says the services moved to `cuzk.gov.cz` and that ELI still lists the old names [D] | Allow both; test `cuzk.gov.cz` first |
| DMR 5G form | 01: irregular ground points (TIN), to be gridded; 06: "2 m-class LiDAR TIN / grid"; 10: point density and grid spacing [U] | 01 (the terrain owner) |
| Rivermap licence | 03 §1-2: CC BY-SA 4.0 or ODbL extract; 03 §3: contributor notes "CC BY 4.0" | Assume share-alike until checked |
| OSM whitewater tags | 03 counted them by Overpass (64 ways, 87 nodes) [V]; 10 says "count unknown (Overpass blocked)" | 03 |
| ČHMÚ licence page | 04 cites the licence sentence via `wetterdienst` [D]; 05 says that FAQ page is no longer online and the licence is stated only through data.gov.cz [D] | CC BY 4.0 either way; confirm the credit line |
| Release runs | 08 lists Ostravice (Šance) and Dyje (Vranov) as release runs; 07 has Ostravice as "natural or partly regulated" and no Vranov row; 10 lists Dyje below Vranov and Svratka below Vír | Build one release table in the verification pass |
| Label counts | 03: Rivermap index ~66 sections [S]; 10: ~80-150 WW II+ sections estimated [U] | Count distinct rivers once labels are in hand |
| AMBER licence | CC BY 4.0 in the paper, "copyright" in the EEA catalogue (07) | Internal validation only (main 07 Q3 default) |

Tier scales differ. Terrain tiers (01) run from 1 (NZ-like) to 3 (global). With sparse ground under forest,
Czechia would be terrain tier 2 [U]. Model parity tiers (10) run from T0 to T3 (full). Czechia is T2-T3: T3 only after
a DMR 5G vs NZ 1 m comparison of the x1 features.

## 3. Regional differences that matter

### 3.1 National parks and protected areas (08; all [U])

| Area | Rivers | Reported rule | Pipeline effect |
|---|---|---|---|
| NP Šumava | Vydra, Otava, Křemelná, Teplá Vltava, Studená Vltava | Named stretches, season, minimum level at a named vodočet; Studená Vltava and upper reaches reported closed | `gauge`/`seasonal` statuses; rule table by hand |
| NP Krkonoše (KRNAP) | Labe above Špindlerův Mlýn, Úpa, Jizerka, Malá Úpa | Visitor-rule restrictions | as above |
| NP České Švýcarsko | Kamenice gorges, Křinice | Operator boat rides; private paddling reported banned; cross-border with Sächsische Schweiz | `closed`: grey, excluded from new leads |
| NP Podyjí | Dyje, Vranov to Znojmo | Designated stretch and times; hydropeaking from Vranov; borders Thayatal (AT) | `restricted` + hydro flag |
| ~26 CHKO, small reserves (NPR, PR, NPP, PP), quiet zones | Vltava (Blanský les), Lužnice (Třeboňsko), Berounka, Jizera, Desná, Ostravice, Svratka … | Landing, camping and reserve rules; no access across quiet zones | `not_checked` default inside any ZCHÚ |

NP rules change yearly, so the rule table needs `valid_from` / `valid_to` (08). Closures must be flagged as access,
not used as negatives (03).

### 3.2 Povodí basin enterprises (02, 04, 07; all [U])

| Enterprise | Basins | Whitewater relevance (04) | Dams and releases (04, 07) |
|---|---|---|---|
| Povodí Vltavy (`pvl.cz`) | Vltava, Otava, Berounka, Sázava, Lužnice | High | Lipno, Orlík, Slapy; Čertova stěna releases (with ČEZ) |
| Povodí Labe (`pla.cz`) | upper Labe, Jizera, Úpa, Orlice, Chrudimka, Doubrava | High | Pastviny (Divoká Orlice), Josefův Důl (Kamenice), Labská: candidate releases |
| Povodí Ohře (`poh.cz`) | Ohře, Bílina, Ploučnice | Medium (Rolava, Svatava, Teplá) | — |
| Povodí Odry (`pod.cz`) | Odra, Opava, Moravice, Ostravice, Olše | High | Slezská Harta, Kružberk, Šance; Moravice paddler releases |
| Povodí Moravy (`pmo.cz`) | Morava, Bečva, Desná, Svratka, Jihlava, Dyje | Medium-high | Vír, Vranov; Mohelno (ČEZ) releases |

Each publishes "Stavy a průtoky" HTML tables. Their station ids differ from ČHMÚ's (match on name, river and
coordinates), their terms are per enterprise, and there is no machine-readable release calendar (07). Live flow
needs six adapters: ČHMÚ plus the five Povodí (main 04).

### 3.3 Cross-border headwaters and border outlets

| River | Neighbour | Axis notes |
|---|---|---|
| Ohře / Eger | DE (Fichtelgebirge, ~11.9 E) | Outside the ALADIN CZ domain (west of 12.0 E): use ALADIN CE or ICON-D2 (05); Bavarian DGM1 (01) |
| Svatava | DE | Foreign plants upstream: MaStR (07) |
| Lužnice / Lainsitz, Malše / Maltsch | AT | Austrian ALS DTMs, EU-Hydro inflows (01, 02) |
| Dyje / Thaya | AT (in and out) | Two legal systems (08); hydropeaking (Vranov) |
| Odra, Opava, Olše / Olza | PL | Polish NMT (01); Polish names in Těšín Silesia (02) |
| Krkonoše, Beskydy, Jeseníky border streams | PL | Cross-border mountain groups for folds (10) |
| Křinice / Kirnitzsch, Kamenice | DE | NP rules on both sides (08) |

Every network ends at a border (Labe at Hřensko, Odra at Bohumín, Morava at the Dyje confluence), so the tile job's
outlet rule (R3) must accept national borders (02).

### 3.4 Other regional contrasts

- **2024 floods**: Jeseníky and Beskydy channels (Bělá, Opava, Bílá Opava, Desná) may not match the 2009-2013 DTM (01) [U].
- **Radar**: only two radars (Brdy, Skalky). Beam blockage is likely over Šumava, Krušné hory, Krkonoše, Jeseníky
  and Beskydy, which is exactly where the whitewater is (05) [U].
- **Geology**: crystalline Bohemian Massif in most ranges; weak Carpathian flysch in the Beskydy; karst in the
  Moravian and Bohemian Karst (06) [U].
- **Fishponds**: ~24,000, mostly South Bohemia and the lowlands, away from the whitewater (02, 07) [U].

## 4. Blockers and biggest risks, ranked

| Rank | Risk | Axis | What would unblock it |
|---|---|---|---|
| 1 | Too few independent, licensed whitewater rivers; guides are dominated by touring (ZW / WW I) | 03, 10 | Rivermap API key; raft.cz permission; class policy WW II+; Czechia as the test country of a pooled DE + CZ model; ≥ 30 test rivers in ≥ 4 mountain groups |
| 2 | No open per-reach flood index; ČHMÚ values are paid, use-limited and not republishable | 04, 10 | Ask ČHMÚ about bulk licensing and the `hydrology` open-data section; own regression on public gauge Q_N; EFAS v5 thresholds as the fallback (coarse for creeks) |
| 3 | Nearly every fact is [U] | all | Allow the §9 hosts and a new search budget; verify one axis at a time |
| 4 | ČGS vector licence unknown | 06 | CZ1 answered by ČGS or its terms page; else EGDI 1:1M and parity T1 |
| 5 | Old, sparse LiDAR: 2009-2013, before the 2024 floods; TIN interpolation under forest and on water | 01, 10 | Check for a newer ČÚZK campaign; carry the survey year; a TIN-edge band; compare DMR 5G x1 features with NZ 1 m before using T3 |
| 6 | Release runs and weirs everywhere (Čertova stěna = `diverted` + release; ~1,500 MVE; ERÚ probably without coordinates) | 07, 03, 10 | Automatic classification (main 07 §3.2) with VÚV + OSM + ERÚ; `dam_release` tag; validate on NZ first |
| 7 | NP rules only in PDFs and changed yearly; the Civil Code voids injury disclaimers | 08 | Hand-built rule table for the pilot NP; ask the NP administrations for data; Czech legal review |
| 8 | Code assumes NZ (EPSG:2193 103 times, ASCII names, NZ grades) | 01, 02, 03 | §5, before any pilot |
| 9 | Live rain: `merge1h` latency and retention unknown (~7 days kept [S]) | 05 | Measure it; ICON-D2 / ALADIN short-lead proxy meanwhile |
| 10 | ČÚZK tile CORS, limits and licence unconfirmed | 09 | Probe recipe (main 09 §3.4); EOX fallback is verified |

## 5. Code changes this country needs

| Change | Where (as named in the files) | Axis |
|---|---|---|
| Configurable CRS, tile origin, datum thresholds and land mask; native **EPSG:5514** with negative E-N coordinates; reject or convert EPSG:2065 (south-west axes) and ESRI:102067; confirm with one known point | EPSG:2193 hard-coded 103 times (main 01) | 01, 02, 07 |
| S-JTSK vs S-JTSK/05 and the ETRS89 correction grid for overlays (~1 m) | overlays, border seams | 01 |
| Bpv heights (EPSG:5705); seam rule at the borders; no sea or tidal rules (`SEA_MAX_Z`, `TIDAL_MAX_M` never fire) | tile job | 01, 02 |
| **Point-cloud gridding**: ATOM harvester for ~8,000 SM5 sheets; TIN-linear 1 m grid with overlap; LERC COG 512 blocks; TIN-edge / distance band | new stage before the NZ reader | 01 |
| Water from mapped polygons, not the planar test; lakes flattened at shore level | `lidarpipe.water_flags`, lake table | 01 |
| Survey year from sheet metadata; flag 2024 flood areas; less trust in `profile_steps` where points are sparse | lidar coverage | 01 |
| Border outlets accepted (Labe, Odra, Morava) | tile job rule R3 | 02 |
| **Unicode name folding** (NFKD): today `Úpa` → `pa`, `Bílý potok` → `b l potok`; Czech kind words (potok, řeka, strouha, náhon, kanál, svodnice) stripped, fork words (Divoká/Tichá, Teplá/Studená, Bílá/Černá, Malá/Velká, Horní/Dolní) kept; alias table; case forms; `alt_name:de`, Polish names | `models.norm_river`, `models._plain` | 02, 03 |
| **Czech grades**: ZWA/ZWB/ZWC and WW ranges ("ZWC-WW I", "WW III-IV (V)"); `grade_hardest`; "nesjízdný" as a stretch-only negative | `labels.parse_grade` ("WW III" → NaN, "WW III-IV" → 4.0 today) | 03, 10 |
| Country bounding box; regions from config (mountain groups or basins) | `research._lonlat` | 03, 10 |
| Mill-race and canal masking before snapping; river-km conversion for kilometráže | label placement | 02, 03, 07 |
| **GRIB1 bzip2** (ALADIN) with de-accumulation; eccodes or Open-Meteo `.om` | `gribberish` targets GRIB2 | 05 |
| **ODIM HDF5** radar (`merge1h`) on a projected grid; Lambert grid for ALADIN CE; ICON native grid from 2026-11-30 | `GridSpec`, `weights.py` | 05 |
| Daily totals 06-06 UTC; quality codes from `meta4.csv` mapped to NZ gauge states; rain/snow split (`SURFRAINFALL`, `SURFSNOWFALL`) | rain gauges, rain inputs | 05 |
| Q_N → MAF conversion; keep ČHMÚ accuracy classes; HPPS/Povodí HTML adapters (possible Windows-1250) | flow layer | 04 |
| Czech lithology dictionary → `rf_lith` / CGI (žula, rula, svor, fylit, flyš …) | geology join | 06 |
| Automatic hydro points from registers + OSM; clip by the national border, not a box; `diverted` + `dam_release`; `hydro_risk` | `hydro.classify`, `hydro.snap` | 07 |
| Rule table with `valid_from`/`valid_to`, gauge rules in cm at a vodočet; Czech + English text; Czech track labels; EU disclaimer wording | web data, `credits.js` | 08 |
| `_WM` tile services (`{z}/{y}/{x}`); check that the archive WMS serves EPSG:3857 | web Map page | 09 |
| Folds by ČHP sub-basin (sea outlets would give three folds); LORO by mountain group | `ml.py` | 10 |

## 6. Suggested first pilot

| Option | Proposed by | For | Against |
|---|---|---|---|
| **NP Šumava** (Vydra, Křemelná, Otava, Teplá Vltava, Vltava below Lipno) | 08 Q1; main 08 Q4 | "Clearest rules and the most whitewater" (08); granite and gneiss (06); the Lipno bypass is the release-run archetype (07); Lipno tests the sloping-reservoir TIN problem (01); Bavarian DGM1 at the seam (01) | NP rules by hand; only 2 "Böhmerwald" sections in Rivermap's index (03); radar blockage (05) |
| Krkonoše + Jizerské hory | 10 (first label group), 06 | Snowmelt WW II-IV; many rivers in a small area; EOX tiles probed here (09) | KRNAP rules; Polish border streams |
| Jeseníky + Beskydy | 06 CZ5 | Tests whether the "hard rock" signal is real (flysch); Moravice releases (04) | 2024 floods postdate the LiDAR (01) |
| Whole country | main 04 Q9; 08 Q1 alternative | ~8 h of compute (01); axis 10 needs ≥ 4 mountain groups for evaluation | Legal work is the bottleneck (main 08) |

Suggestion: route the whole country (it is small), but do the legal, label and hydro pilot in **Šumava**, with
Krkonoše as the second region. Model evaluation still needs Czech labels from all mountain groups, pooled with
Germany (10).

## 7. Licence posture

| Class | Sources | What it means for the site |
|---|---|---|
| CC BY 4.0 | ČÚZK (DMR 5G/4G, ZABAGED, Geonames, orthophoto) [U]; ČHMÚ open data, ALADIN, radar [D]; DWD ICON-D2, RADOLAN [D]; ECMWF IFS; OPERA [S]; JRC, GPPD [V]; WISE [U]; AOPK [U]; ERÚ [U]; LamaH-CE [U]; DIBAVOD possibly [U] | Credits in `credits.js`: "© ČÚZK"; "Český hydrometeorologický ústav" + CC BY link + "data were changed" (ČHMÚ gives no credit line); "© VÚV TGM, v.v.i." + ZABAGED credit; "Source: Deutscher Wetterdienst" |
| Copernicus / EU terms | GLO-30 (its own "all rights reserved" credit string [V]); EU-Hydro, CLC (EU Login); EFAS (CEMS-FLOODS); ERA5-Land [U]; E-OBS (historically research-only, NC [U]) | Exact credit strings; logins break unattended rebuilds |
| Share-alike / ODbL | Rivermap RCSD (CC BY-SA 4.0 or ODbL) [S]; OSM via Overture (ODbL) [V] | A published label file or OSM-derived hydro/class file takes the same licence: one file per licence (main 03 Q9, 07 Q2) |
| Non-commercial | EOxCloudless 2025 (CC BY-NC-SA 4.0) [D] | Fine while the site stays non-commercial (NZ is already NC through NIWA) |
| Permission only | raft.cz, printed kilometráže and guides, ČSK (all rights reserved; EU database right) [U]; Mapy.com (API key in the page, required logo) [D]; ČGS vectors [U]; Povodí data [U]; HEM [U] | No use without written permission; Mapy.com stays a deep link |
| Paid / use-limited | **ČHMÚ hydrological data on order** (N-year floods Q1-Q100, M-day flows, any profile; ČSN 75 1400) [U] | Derived per-reach values could not be published without permission; validation only |
| Unknown | HPPS terms, CAMELS-CZ (no release), AMBER (conflict), ČÚZK tile limits | Hold out of the published files until checked |
| Code | `omfiles` (GPL-2.0-only) if the Open-Meteo `.om` path is used (main 05 Q11) | Prefer the GRIB path |

**Liability (08, all [U]; not legal advice).** Civil Code § 2898 disregards any advance exclusion of liability for
harm to life or health. § 2950 limits liability for free information to harm caused knowingly. § 2900 sets a
general duty of care. Act 480/2004 Sb. sets provider identification duties. From 9 Dec 2026 the EU Product
Liability Directive 2024/2853 treats software as a product, but excludes free and open-source software outside a
commercial activity, and information content is not a product. Czech transposition status [U]. For the site:
- Present it as information, not advice. Use "provided without warranty, to the extent the law allows" instead of
  "no liability".
- Write the disclaimer and rule summaries in Czech and English. The Czech original wins.
- Default every river to `not_checked`. Never show "open now" without a live reading.
- Grey out closed stretches. Suggest no access across quiet zones. Note that motor vehicles are banned in forests
  (Forest Act § 20, so parking at forest-track entrances is illegal).
- Do a legal review before launch (main 08 Q5).

## 8. Open questions for the owner

| # | Question | Axes | Suggested default (from the files) |
|---|---|---|---|
| 1 | Allow the §9 hosts and a new search budget for a verification pass? | 01-09 | Keep the marks; verify one country at a time (main 07 Q1) |
| 2 | Non-commercial status for good? Accept CC BY-SA / ODbL published files? | 01, 02, 03, 07, 09 | ODbL class files with OSM credit (main 07 Q2) |
| 3 | Request a Rivermap API key; ask raft.cz, Czech guide authors and clubs for permission (labels, weir runnability, releases)? | 03, 07, 10 | Owner asks (main 03 §3.6); agents contact no one |
| 4 | Positive class: WW II+ only, or also WW I / ZWC; touring as a separate class? | 03, 10 | WW II+ positive; ZW and WW I left out (10 step 0) |
| 5 | Release-only runs (Čertova stěna, Moravice, Vír, Vranov): positive, held out, or "regulated"? | 01, 03, 04, 07, 10 | Label `diverted` + `dam_release` (07); flag and hold out (10); a note plus source link on the site (main 07 Q6) |
| 6 | Snowmelt-only creeks count the same as rain-fed runs? | 10 | Positives; seasonality later (10) |
| 7 | Can a Czech paddler name 1-3 unlisted runs as held-out tests? | 03 | — |
| 8 | Ask ČHMÚ about bulk regionalised data, the `hydrology` open-data section and HPPS reuse; is buying data acceptable? | 04, 10 | Own regression, official values as validation (main 04 Q3) |
| 9 | Accept the 2009-2013 terrain with a survey-year flag, or wait or pay for newer LiDAR? | 01 | Flag (01) |
| 10 | Native S-JTSK or ETRS89-LAEA (EPSG:3035) for a joint build with Germany? | 01 | Native is simplest (01) |
| 11 | Accept weaker 1 m section features in forested gorges, or restrict x1 to open canopy? | 01, 10 | T3 only after the DMR 5G vs NZ comparison (10) |
| 12 | Foreign headwaters: cross-border DEM or EU-Hydro inflows, and how far? | 01, 02 | — |
| 13 | DIBAVOD as the reference network, with ČHP areas and gauges as the independent check? | 02 | Yes (02 recommendation) |
| 14 | Fishponds as lake nodes, or burned through at the outlet? | 02 | — |
| 15 | Show German and Polish names? | 02 | — |
| 16 | `merge1h` as observed rain after it is measured; ALADIN, ICON-D2 or both as the forecast; use Povodí rain gauges (licence first)? | 05 | `merge1h` + ICON-D2/ALADIN short leads (05) |
| 17 | Ask ČGS whether GEOČR50 vectors may feed derived data on a public site (CZ1)? | 06 | Do not start geology until answered (06) |
| 18 | Use WFD river types for reach-type validation; ask for HEM data; include Beskydy flysch on purpose? | 06 | — |
| 19 | Pool Czechia with Germany (one Central-European model)? | 07, 10 | Pooled DE + CZ, LOCO (10) |
| 20 | `diverted` reaches: excluded from new leads or only labelled? | 07 | Label only; exclude `reservoir` (main 07 Q4) |
| 21 | Pilot: NP Šumava or the whole country? | 04, 08 | Šumava (main 08 Q4) |
| 22 | Ask the NP administrations for machine-readable rules, or build the table by hand? | 08 | — |
| 23 | Translate the site, or only the disclaimer and rule summaries? | 08 | — |
| 24 | Show the touring rivers (Vltava, Lužnice) at all? | 08 | — |
| 25 | Is the AOPK licence acceptable for redistributing zone polygons? | 08 | — |
| 26 | Default status for unchecked rivers? | 08 | `not_checked` (main 08 Q2) |
| 27 | Confirm the ČÚZK tile licence and limits; take a Mapy.com key or keep a deep link; show the archive years; date cards "2024-2025"? | 09 | Deep link (09) |

## 9. Hosts to allow for a verification pass

Union of the hosts the ten files list. Several hostnames are themselves [U] (02). Allow both the bare and the
`www.` forms where the files differ.

| Purpose | Hosts |
|---|---|
| ČÚZK (terrain, ZABAGED, imagery) | `geoportal.cuzk.cz`, `geoportal.cuzk.gov.cz`, `atom.cuzk.gov.cz`, `ags.cuzk.cz`, `ags.cuzk.gov.cz`, `www.cuzk.cz`, `cuzk.gov.cz`, `www.cuzk.gov.cz`, `services.cuzk.gov.cz` |
| ČHMÚ (flow, rain) | `www.chmi.cz`, `hydro.chmi.cz`, `opendata.chmi.cz` |
| Water and hydro | `www.dibavod.cz`, `heis.vuv.cz`, `www.vuv.cz`, `eagri.cz`, `www.mzp.cz`, `www.eru.gov.cz`, `www.ote-cr.cz`, `www.cez.cz` |
| Povodí | `www.pvl.cz`, `www.pla.cz`, `www.poh.cz`, `www.pod.cz`, `www.pmo.cz` |
| Geology and nature | `www.geology.cz`, `mapy.geology.cz`, `data.geology.cz`, `www.nature.cz`, `data.nature.cz`, `drusop.nature.cz` |
| National parks | `www.npsumava.cz`, `www.krnap.cz`, `www.npcs.cz`, `www.nppodyji.cz` |
| Law | `www.e-sbirka.cz`, `www.zakonyprolidi.cz`, `eur-lex.europa.eu` |
| Open data | `data.gov.cz` |
| Paddling | `www.raft.cz`, `www.kanoe.cz`, `rivermap.org`, `api.rivermap.org`, `www.riverapp.net` |
| Imagery and maps | `geoportal.gov.cz`, `kontaminace.cenia.cz`, `api.mapy.com`, `mapy.com`, `developer.mapy.com`, `gs-pub.praha.eu`, `tiles.openfreemap.org` |
| EU and neighbours | `land.copernicus.eu`, `sdi.eea.europa.eu`, `www.eea.europa.eu`, `ewds.climate.copernicus.eu`, `dataspace.copernicus.eu`, `zenodo.org`, `amber.international`, `opendata.dwd.de`, the EUMETNET ORD API host (not named in 05) |
