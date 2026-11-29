# Czechia: model transfer (axis 10)

How the river-finder runnability model (NZ card v5, LightGBM) would move to Czechia. Research only, 2026-11-29.
The NZ reference is [../new-zealand/10-model-transfer.md](../new-zealand/10-model-transfer.md). The generic playbook
for this axis is [../../10-model-transfer.md](../../10-model-transfer.md). Germany shares basins, mountains and the
Bohemian Massif with Czechia: see [../germany/10-model-transfer.md](../germany/10-model-transfer.md).

**Research limits.** The shared web search budget ran out early, and WebFetch is blocked for most hosts. Czech label
counts and data details below come from prior knowledge and are marked **UNVERIFIED**. The known-runs, terrain, flow,
geology, dams and access/law axes should confirm them.

## 1. Summary

- **Labels:** river touring (*vodáctví*) is a mass activity in Czechia, and many touring rivers have river-km guides
  (*kilometráže*). Whitewater (WW II+) is limited to border mountains and a few gorges: probably ~80-150 sections
  (UNVERIFIED). Many run only in snowmelt or after rain, and some on dam releases (Čertova stěna on the Vltava below
  Lipno; UNVERIFIED schedule). The grade scale is ZW A-C (touring, flat water) plus WW I-VI (UNVERIFIED notation).
- **Class balance:** about 1-3 % of domain reaches for WW II+, and about 6-10 % with touring rivers (UNVERIFIED).
- **Feature parity:** a LiDAR-derived national terrain model (DMR 5G; open since 2023, UNVERIFIED) allows T3 after
  checks, but its capture years are older (about 2009-2013, UNVERIFIED). Flood statistics are the national weather and
  hydrology institute's (ČHMÚ) N-year floods at hydrological profiles (access terms UNVERIFIED). National geology is
  ČGS 1:50k / 1:500k.
- **Biggest shifts from NZ:** small snowmelt creeks (NZ's rarest styles); old crystalline rocks; weirs everywhere; a
  touring culture that dominates any label source; few independent basins in a small country.
- **Recommended design:** Czechia alone will not have enough rivers to train a model (< 100). Use it as the test
  country of a pooled Central-European model (DE + CZ, NZ at reduced weight) evaluated leave-one-country-out, and
  fine-tune when there are ≥ 20-50 Czech training rivers. Report the zero-shot harmonised NZ model with an AOA map as
  the reference.

## 2. Labels: availability and character

| region | examples (UNVERIFIED) | character |
|---|---|---|
| Krkonoše | Labe (Špindlerův Mlýn to Vrchlabí), Bílé Labe, Malá Úpa, Úpa, Mumlava, Jizerka | snowmelt WW II-IV; national park rules (KRNAP) |
| Jizerské hory | Kamenice, Smědá, Černá Desná, upper Jizera | snowmelt and rain; small steep creeks |
| Orlické hory | Divoká Orlice (Zemská brána), Zdobnice | spring runs WW II-III |
| Jeseníky | Bělá, Desná, Branná, Moravice, Opava | snowmelt; crystalline |
| Šumava | Vydra, Křemelná, Otava (Čeňkova pila), Teplá Vltava, Vltava below Lipno (Čertova stěna) | national park restrictions; dam-release classic (Čertova stěna) |
| Krušné hory, Beskydy | border creeks; flysch Carpathian creeks (Morávka, Ostravice; UNVERIFIED) | rain runs |
| Vysočina and gorges | Doubrava (Doubravská soutěska), Sázava (Stvořidla), Chrudimka, Oslava, Jihlava, Svratka (below Vír), Dyje (below Vranov) | gorge sections; some dam-controlled |
| Touring rivers | Vltava, Sázava, Berounka, Lužnice, Otava, Ohře, Jizera, Orlice, Svratka, Dyje, Morava | ZW / WW I; thousands of km; weirs, many runnable chutes |
| Artificial courses | Praha-Troja, Roudnice, České Vrbné, others | exclude |

| source type | examples (UNVERIFIED) | notes |
|---|---|---|
| River-km guides | *kilometráže* (printed guides and websites such as raft.cz), with ZW/WW grades and weir notes | mostly touring; grades per section; copyright varies |
| Federation and clubs | Czech canoe federation and clubs (slalom and whitewater) | creek knowledge often unwritten (like NZ's Mangakarengorengo) |
| Water-level and release info | ČHMÚ gauges; river-basin authorities (*Povodí*) release notices | needed for dam-release labels |
| Multi-country apps | RiverMap / RiverApp (CC-BY-SA 4.0 credited on RiverApp station pages) | coverage unknown |
| OSM | whitewater sections, weirs, rapids | count unknown (Overpass blocked); never as features |

Label policy questions specific to Czechia:

- **ZW and WW I touring** must not become positives if the class is "grade 2+ as in NZ". Leave them out of training,
  as NZ leaves out other reaches of known sections, or give them a separate class. `labels.parse_grade` does not read
  "ZWC" or "WW III" today, so it needs an extension and tests.
- **Weirs**: touring guides grade weirs and chutes. A runnable weir is not whitewater terrain, but the 1 m profile sees
  it as a step.
- **Snowmelt-only creeks**: physically runnable a few weeks per year. They are positives, and seasonality is a later
  feature.
- **Dam releases** (Čertova stěna, Svratka below Vír, Dyje below Vranov; UNVERIFIED): flag them (dams axis) and hold
  them out or put them in a "regulated" class.
- **National parks** (Krkonoše, Šumava): seasonal or level-dependent closures (UNVERIFIED specifics; access/law axis).
  Keep a legal flag.

## 3. Expected class balance

| domain | area (km²) | domain reaches (2.5 /km², NZ density) | positives | share |
|---|---|---|---|---|
| Czechia, WW II+ | 78,900 | ~0.2 M | 80-150 sections × 3-8 km → ~400-1,200 km → ~1,600-4,800 reaches | **~1-3 %** |
| with touring rivers as positives | same | same | ~3,000-5,000 km (UNVERIFIED) | **~6-10 %** |
| NZ (reference) | 268,000 | 667,796 | 14,699 | 2.2 % |

All Czech figures are UNVERIFIED estimates. The bigger problem than the share is the number of **independent
rivers**: 80-150 sections may be only 50-80 rivers, in a few mountain groups. That is enough to test (NZ: 30 rivers
give ±0.034 style-matched AUC) but not to train a national model on its own.

## 4. Feature parity (NZ v5 features)

| NZ feature(s) | needs | Czech source (UNVERIFIED) | parity | note |
|---|---|---|---|---|
| `maf`, `power`, `confine`, style strata | MAF-equivalent | ČHMÚ N-year floods (Q1, Q2, Q5 ... Q100) at hydrological profiles; ČHMÚ gauge series; reanalysis (EFAS/GloFAS) | **partial** | the N-year values are quantiles, not a mean. MAF ≈ the 2.33-year flood under Gumbel (an assumption); interpolate between Q2 and Q5. Profiles are points: spread them along the network by area scaling, as NZ does with REC1 |
| DEM features | DEM | ČÚZK DMR 5G (LiDAR-derived terrain), DMR 4G (5 m grid) | **yes** | old capture years for channels that change; check water-surface interpolation |
| `steep50` | ≤ 10 m cells | DMR 5G / 4G | yes | — |
| `x1_*` (10 features) | 1 m LiDAR sections | DMR 5G (point density and grid spacing UNVERIFIED) | **maybe** | resolution and water processing must be compared with NZ's 1 m mosaic first |
| `hard_up`, `bed_hard` | resistant-rock list | ČGS geological maps 1:50k and 1:500k | **yes after mapping** | granite, gneiss, mica schist, phyllite, quartzite (Bohemian Massif) are resistant; Carpathian flysch and Cretaceous sandstones need a decision |
| `rockclass`, `rockgroup` | GNS categories | ČGS legend → GLiM-like classes | **no as is** | harmonise both sides |
| `rock_age` | Ma | ČGS stratigraphy | **out of range** | Precambrian and Palaeozoic basement; NZ is mostly young |
| `karst_bed`, `karst_up` | karst | ČGS carbonates; WOKAM | yes | Moravian Karst, Bohemian Karst |
| hydro flags | schemes | Vltava cascade, Lipno, Vír, Vranov, Dalešice, Orlík, many weirs and small hydro | needed | dams axis |
| network, basin codes | — | DIBAVOD (VÚV TGM) with hierarchical hydrological order numbers (*čísla hydrologického pořadí*) | **useful** | natural sub-basin groups for folds |
| typology (optional) | — | Czech WFD river types (altitude, geology, size; UNVERIFIED structure) | useful | strata check |

Expected tier: **T2 at least; T3 only after a DMR 5G vs NZ 1 m comparison of the x1 feature distributions on matched
reach types.**

## 5. Recommended training and evaluation design

| step | what | gate |
|---|---|---|
| 0 Class policy | WW II+ = positive; ZW and WW I touring = left out; dam-release flagged; artificial excluded; legal flag | owner's decision |
| 1 Labels | all WW II+ sections with put-in/take-out on the network; placement audit; aliases for cross-border rivers (Labe/Elbe, Ohře/Eger, Lužická Nisa/Neiße, Odra/Oder) | ≥ 30 rivers, ≥ 4 mountain groups |
| 2 Harmonised NZ and DE | features with the Czech flood definition, GLiM-like classes and matched DEM processing | NZ CV loss recorded |
| 3 Zero-shot reference | harmonised NZ model on Czechia; area of applicability, MESS, adversarial validation; evaluate on Czech labels against a Czech flood-only baseline | AOA share of labelled reaches |
| 4 Pooled Central-European model | DE + CZ (+ NZ at reduced weight), country-balanced and river-level weights; leave-one-country-out (train DE, test CZ, and the reverse); sub-basin folds from hydrological order numbers | style × size above the local baseline by ≥ 0.05 with ≥ 30 Czech test rivers |
| 5 Fine-tune | LightGBM warm start from the pooled booster on Czech training rivers, with a separate frozen Czech test split | ≥ 20-50 Czech training rivers |
| 6 Active learning | Czech clubs review candidates in the border mountains; record not-runnable reaches (weirs, siphons, unrunnable falls) | ≥ 50 audited candidates for precision |
| 7 Calibrate and freeze | Czech pool quantiles, audited precision@k | card records tier, AOA, policy |

Leave-one-region-out units: mountain groups (Krkonoše + Jizerské hory, Orlické hory + Jeseníky, Šumava, Krušné hory,
Beskydy, Vysočina gorges), not *kraje* (administrative regions cut across ranges). Folds by sub-basin, never by sea
outlet: almost all of Czechia drains to the Elbe, Oder or Danube, which would make three folds for the whole country.

## 6. Risks

| risk | why it matters | mitigation |
|---|---|---|
| Too few independent rivers | a small country with whitewater in a few ranges | pooled DE + CZ; Czechia as a test country first |
| Touring dominates sources | ZW / WW I labels would redefine the class | class policy; grade parser |
| Snowmelt-only runs | MAF describes the flood peak, not the melt season | regime feature later |
| Cross-border mountains | Krkonoše (Poland), Šumava (Germany, Austria), Krušné hory (Germany), Jeseníky (Poland) | full upstream areas, shared river keys |
| Weirs and steps | weirs look like bed steps; touring guides list them | barrier layer in the audit; label policy |
| Old LiDAR | channels moved after floods (e.g. 1997, 2002, 2024; UNVERIFIED years) | survey year vs guide date |
| Dam releases | Čertova stěna and others | hydro flags; held out |
| National-park closures | runs exist but are closed | legal flag |
| Flood quantiles vs mean | Q-N quantiles do not equal MAF | one conversion, on both sides |

## 7. Open questions for the owner

1. Positive class: WW II+ only? Are ZW and WW I touring left out, or a separate class?
2. Is Czechia evaluated together with Germany (one Central-European model) or on its own?
3. Can Czech river-km guides or clubs provide extents and grades under a licence that allows storage?
4. Dam-release runs (Čertova stěna): positive, held out, or "regulated"?
5. Is ČHMÚ flood data obtainable for all profiles (cost, licence), or should a reanalysis be used?
6. Do snowmelt-only creeks count the same as rain-fed runs?

## 8. Sources (accessed 2026-11-29)

Verified by web search in this session:

- Meyer & Pebesma (2021), area of applicability: https://arxiv.org/abs/2005.07939
- Linnenbrink et al. (2024), kNNDM: https://gmd.copernicus.org/articles/17/5897/2024/
- Wadoux et al. (2021), design-based map accuracy: https://alexandrewadoux.github.io/assets/pdf/Wadoux_et_al_2021.pdf
- Zinke et al. (2018), Norway kayak flows (European stream-power approach): https://doi.org/10.3390/w10121761
- RiverApp / RiverMap: https://www.riverapp.net/en
- Linke et al. (2019), HydroATLAS: https://pmc.ncbi.nlm.nih.gov/articles/PMC6901482/

From knowledge, not re-verified (UNVERIFIED):

- ČÚZK DMR 5G and DMR 4G; ČHMÚ N-year floods (N-leté průtoky); VÚV TGM DIBAVOD; ČGS geological maps; Czech WFD river
  typology; Czech river-km guides (*kilometráže*); ZW/WW grade notation.
- Belletti et al. (2020), AMBER barrier atlas; Hartmann & Moosdorf (2012), GLiM; Chen et al. (2017), WOKAM.
- NZ baseline and methods: [../new-zealand/10-model-transfer.md](../new-zealand/10-model-transfer.md),
  [../../10-model-transfer.md](../../10-model-transfer.md).
