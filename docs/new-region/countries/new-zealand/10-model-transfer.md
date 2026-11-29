# New Zealand: model transfer (axis 10), reference baseline

New Zealand is the source country. This file records the runnability model as it stands on 2026-11-29: features,
labels, splits, metrics and lessons. It is the reference that every new country is measured against. The generic
playbook for this axis is [../../10-model-transfer.md](../../10-model-transfer.md).

## 1. Summary

- **Model:** card `v5` (`models/v5.json` + `models/v5.lgb.txt`), LightGBM, recipe `gbm_xsec`. It has 28 numeric and 2
  categorical features. It was trained on the national 1 m LiDAR rebuild (2 m routing; live since 2026-11-28) with the
  `guides-v1` split.
- **Labels:** 346 guide sections (grade 2+) on 199 rivers. 14,699 positive reaches out of 667,796 domain reaches
  (≥ 2 km²), which is **2.2 %**. There are **no** labelled not-runnable reaches.
- **Held-out result (49 rivers):** AUC 0.971, size-matched 0.879, style × size 0.880, recall@10 % 91.7 %. Mean annual
  flood (MAF) alone gets AUC 0.938, size-matched 0.617 and style × size 0.781.
- **Grouped CV (5 × 5, outlet catchments):** `gbm_xsec` style × size 0.826 (fold sd 0.027). Leave-one-region-out
  (LORO) is within about 0.03 of CV in every region.
- **What carries the score:** flood size (MAF 30 % of gain, stream power 9 %), then catchment shape (Melton, head,
  plateau share) and resistant rock upstream. The 1 m section features add +0.0065 style × size in CV.

## 2. The model as it stands

| field | value |
|---|---|
| Card | `v5`, kind `gbm`, `data: "1m"`, created 2026-11-28; v1-v4 archived (8 m) |
| Recipe | `gbm_xsec` = 13 base + terrain/geology + 1 m section keep list (`ml.ZOO`, `src/river_finder/ml.py:490`) |
| Params | `objective=binary`, lr 0.05, 400 trees, 31 leaves, `min_data_in_leaf` 200, bagging 0.8, feature fraction 0.8, L2 1.0, deterministic (`ml.GBM_PARAMS`, `ml.py:529`) |
| Background sampling | 30 % of background per fit, weighted back up by 1/0.3 (`ml.NEG_SAMPLE`, `ml.py:531`; `_gbm_fit` `ml.py:619`) |
| Training set | 9,882 positive reaches; 662,979 training reaches; 141 train rivers, 49 test rivers (250 train / 85 test sections) |
| Scores | raw log-odds; national percentile from 1001 `pool_quantiles` over NZ reaches ≥ 2 km² (`models.percentiles`, `models.py:692`) |
| Yardstick | `baseline-flow-1m`: untrained, MAF only (`models.baseline_card`, `models.py:745`) |

### 2.1 Features (v5)

Gain is the v5 gain share. AUC / size is the univariate AUC against all background and within MAF deciles
(`models/cv-1m/explore.json`). Below 0.5 means low values go with runs.

| group | feature | definition | input data (NZ) | gain | AUC / size |
|---|---|---|---|---|---|
| flood | `maf` | log10 MAF, m³/s | NIWA Henderson & Collins 2018 MAF per REC1 reach × our area; `maf.py` refill + cap (envelope c = 27.2 m³/s/km² at 1 km², b = 0.25, from 634 NZ gauges) | 0.302 | 0.929 / 0.608 |
| flood | `power` | log ρ g MAF S, kW/m | MAF, gradient | 0.093 | 0.884 / 0.711 |
| catchment | `melton` | relief / √area | DEM | 0.085 | 0.390 / 0.547 |
| geology | `hard_up` | resistant-rock share of catchment | GNS 1:250k (2023, layer 55) + `HARD_ROCKGROUPS` (`context.py:24`) | 0.079 | 0.610 / 0.550 |
| catchment | `plateau` | share of catchment < 4° | DEM | 0.076 | 0.451 / 0.434 |
| catchment | `head` | mean catchment elevation − channel | DEM | 0.061 | 0.873 / 0.669 |
| 1 m section | `x1_b` | shape exponent of w ~ h^b, 0.2-2 m | 1 m LiDAR | 0.051 | 0.226 / 0.447 |
| channel | `gradient` | smoothed (~750 m) m/km, cap 150 | DEM | 0.043 | 0.408 / 0.663 |
| geology | `rockgroup` | GNS rock group, top 30 else "other" | GNS | 0.036 | — |
| geology | `rock_age` | log10 min unit age (Ma); missing → 1 Ma | GNS `absmin_ma` | 0.025 | 0.463 / 0.550 |
| valley | `gorge` | highest ground within radius above channel, m | DEM | 0.025 | 0.652 / 0.679 |
| geology | `karst_up` | karst share of catchment | GNS `mainrock` ∈ limestone, marble, dolomite ... (`ml.py:122`) | 0.024 | 0.613 / 0.511 |
| channel | `ksn` | S·A^0.45, log | DEM | 0.023 | 0.722 / 0.724 |
| 1 m section | `x1_vf`, `x1_wall`, `x1_w10`, `x1_w20` | valley floor width-to-height; lower wall within 150 m; widths at 10 and 20 m stages | 1 m LiDAR (2 m DEM beyond 150 m) | 0.014 / 0.011 / 0.009 / 0.008 | 0.443 / 0.584 / 0.427 / 0.396 |
| valley | `confine` | valley width / (4.0 · MAF^0.5) | DEM, MAF; `BANKFULL_A` = 4.0 (`reachtype.py:48`) | 0.008 | 0.145 / 0.384 |
| 1 m section | `x1_dropconc`, `x1_ffbf`, `x1_bank`, `x1_rough`, `x1_steep` | drop concentration; bankfull form factor; bank angle; bed roughness; bedrock-step share | 1 m LiDAR | 0.004 / 0.003 / 0.003 / 0.002 / 0.0004 | x1_ffbf 0.814 / 0.573 |
| valley | `valley_w` | HAND ≤ 5 m floor width | DEM | 0.003 | 0.515 / 0.422 |
| geology | `bed_hard`, `rockclass`, `karst_bed` | bed on resistant rock; GNS rock class; bed on karst | GNS | 0.003 / 0.002 / 0.000 | — |
| channel | `h_to_w`, `steep50`, `knick` | gorge depth / valley width; steepest 50 m; k_sn jump | DEM | 0.002 / 0.002 / 0.001 | — |

Never features: access (road, track, foot distance), coordinates, guide attributes (tags, portages, deaths,
popularity, rafting, gauge, flow notes, length, stated gradient), hydro flags, and OSM waterfalls or rapids (in the
registry, gain ≈ 0).

## 3. Labels

| item | value |
|---|---|
| Files | `labels/known_runs.toml` (7 reference sections), `labels/guide_research.json` (339 sections) |
| Sources | NZ RiverGuide API (Whitewater NZ) 269; packraftingtrips.nz 62; other 8 (FurtherFaster, Ruahine WW Club, news) |
| Licence | CC BY-SA 3.0 NZ (adapts NZ RiverGuide; credits WWNZ and Graham Charles, *NZ Whitewater* 4th ed. 2006) |
| Grades (research, `grade_max`) | 1: 1, 2: 71, 3: 95, 4: 108, 5: 57, 6: 7 |
| Islands | South 221, North 118 |
| Tags (not features) | walk_in 125, waterfalls 68, multi_day 56, flood_run 52, steep_creek 44, heli_access 38, park_and_play 21, commercially_rafted 18, **dam_release 13**, big_volume 11, glacier_fed 5 |
| Popularity | standard 203, niche 71, classic 65 |
| Provenance | 274 put-ins published; 301 take-outs inferred (from directions or geography) |
| Placement (`models.map_section`) | put-in to take-out on the flow path; put-in walked towards take-out; put-in + length; outlet + length; name rule (steep reaches ≥ 10 m/km, ≥ 2 km², one downstream path) |
| Grouping | sections become rivers by normalised name in the same guide region, or by any shared reach (`map_sections`, `models.py:433`) |
| Positives | domain reaches (≥ 2 km²) of runnable, not-held-out sections; coordinate extents keep all reaches ≥ 1 km² between the points (`_positive_rows`, `models.py:704`) |
| Held out | the Mangakarengorengo (local flood run, not in guides) |
| Not runnable | none |
| Grade parser | `labels.parse_grade` (`labels.py:39`): Arabic or Roman I-VI with ±; bands ≤3, 3-4, 4+, ? |

### 3.1 Class balance and composition

| | positives | background |
|---|---|---|
| Reaches | 14,699 (2.2 %) | 653,097 |
| km | 3,590 | 161,436 |
| Rivers | 199 (median 45 reaches per river, q10 10, q90 158, max 938) | — |
| Median MAF | 362 m³/s | 10.4 m³/s |
| Median gradient | 6.9 m/km | 11.0 m/km |
| Style: too small / bedrock / boulder garden / pool-drop / read-and-run / pool-riffle | 10 / 9,917 / 39 / 481 / 732 / 3,520 | 10,557 / 153,612 / 22,149 / 27,123 / 144,090 / 295,566 |
| Grade bands (reaches) | ≤3: 7,504 (112 rivers); 3-4: 4,612 (87); 4+: 2,558 (50) | — |
| Rock class (largest) | clastic sediment 11,885; schist 1,246; felsic extrusive 512 | clastic sediment 509,822 |

The NZ positive class is big, gorged, mostly natural-flow rivers. Steep creek styles are rare: there are 39
boulder-garden reaches and 481 pool-drop reaches.

## 4. Splits and cross-validation

| design | detail | code |
|---|---|---|
| Frozen split `guides-v1` | 144 train / 49 test rivers; strata guide region × grade band; seed 20261113; test fraction 0.25; Mangakarengorengo forced into test | `models.make_split` `models.py:562`; `models/splits/guides-v1.json` |
| Split on a new network | sections keep the split's key; every test reach is left out of training, also where a training section covers it | `models.apply_split` `models.py:607` |
| Grouped CV | 5 folds × 5 repeats; whole sea-outlet catchments; catchments with positives dealt greedily so folds get similar numbers of positive rivers | `ml.make_folds` `ml.py:579`, `run_cv` `ml.py:651` |
| LORO | each guide region in turn (catchments whose domain reaches lie mostly in it) | `ml.run_loro` `ml.py:679`, `catchment_region` `ml.py:573` |
| Domain | reaches ≥ 2 km² | `ml.DOMAIN_KM2` `ml.py:118` |

## 5. Metrics and results

Metric definitions (`ml.metrics` `ml.py:727`, `models.evaluate` `models.py:843`, `assets/ml_template.html`):

| metric | definition |
|---|---|
| `auc` | mean percentile of positive reaches among all background (ties half) |
| `auc_style` | same, ranked only within the same MB1997 paddling style (Track B: slope + confinement; `reachtype.py`) |
| `auc_size` | within 10 deciles of log MAF |
| `auc_style_size` | within style × MAF quintile; the metric that separates models |
| `recall_top10` / `top5` | share of positive reaches above the 90th / 95th percentile of background |
| `median_pct`, by region / style / grade / river | reporting |
| `auc_vs_not_runnable`, `precision_top10_labelled` | only with labelled negatives (none in NZ) |

Held-out guides-v1 (49 rivers; `models/evaluations-1m.json`, `evaluations.json`):

| card | AUC | size | style | style × size | recall@10 | recall@5 |
|---|---|---|---|---|---|---|
| baseline-flow-1m | 0.938 | 0.617 | 0.930 | 0.781 | 84.2 % | 62.8 % |
| v1 (6 rivers, 8 m) | 0.523 | 0.477 | 0.546 | 0.456 | 15.6 % | 9.5 % |
| v2 (logistic, 8 m) | 0.940 | 0.718 | 0.931 | 0.788 | 82.5 % | 64.4 % |
| v3 (LightGBM terrain, 8 m) | 0.954 | 0.831 | 0.950 | 0.856 | 85.2 % | 74.1 % |
| v4 (v3 + MAF correction, 8 m) | 0.953 | 0.830 | 0.950 | 0.854 | 84.6 % | 73.8 % |
| **v5** (1 m) | **0.971** | **0.879** | **0.958** | **0.880** | **91.7 %** | **80.4 %** |
| v5, published-coordinate test sections (35 rivers) | 0.979 | 0.914 | 0.966 | 0.909 | 94.5 % | 87.5 % |

Grouped CV on the 1 m table (`models/cv-1m/results.json`, OOF mean of 5 repeats; repeat sd ≤ 0.013):

| recipe | AUC | style | size | style × size | fold sd (style × size) | recall@10 |
|---|---|---|---|---|---|---|
| flow | 0.929 | 0.917 | 0.606 | 0.744 | 0.042 | 77.3 % |
| grad_flow | 0.929 | 0.917 | 0.606 | 0.742 | 0.042 | 77.4 % |
| logit13 | 0.953 | 0.933 | 0.791 | 0.804 | 0.033 | 87.9 % |
| logit_plus | 0.954 | 0.934 | 0.796 | 0.807 | 0.030 | 88.3 % |
| gbm13 | 0.955 | 0.933 | 0.810 | 0.807 | 0.032 | 88.1 % |
| gbm_terrain | 0.959 | 0.938 | 0.818 | 0.819 | 0.028 | 89.3 % |
| gbm_osm | 0.958 | 0.937 | 0.818 | 0.820 | 0.027 | 89.4 % |
| **gbm_xsec** | **0.959** | **0.940** | **0.824** | **0.826** | 0.027 | **89.6 %** |
| logit_xsec | 0.957 | 0.938 | 0.812 | 0.819 | 0.026 | 88.6 % |
| gbm_xy | 0.956 | 0.936 | 0.821 | 0.824 | 0.040 | 87.6 % |

`gbm_xsec` by style (pooled OOF, style-matched): pool-riffle 0.962, read-and-run 0.952, bedrock 0.937, pool-drop 0.936,
boulder garden 0.882 (39 reaches), too small 0.739 (10 reaches). By grade: ≤3 0.943, 3-4 0.937, 4+ 0.957.

LORO, `gbm_xsec`, style-matched (CV on the same rows): Bay of Plenty 0.916 (0.946), Canterbury 0.933 (0.949), Hawke's
Bay 0.953 (0.956), Manawatu 0.920 (0.920), Marlborough 0.932 (0.924), Northland 0.906 (0.925), Otago 0.957 (0.950),
Southland 0.933 (0.936), Taranaki 0.967 (0.944), Tasman 0.913 (0.902), Waikato 0.917 (0.926), Wanganui 0.937 (0.935),
Wellington 0.940 (0.929), West Coast 0.884 (0.911). West Coast has the most rivers (45) and is the hardest.

Per-river spread (`gbm_xsec` OOF): the per-river median style-matched percentile has a mean of 0.926 and an sd of
0.094. The worst rivers are the Rakaia (braided, 8th percentile), Pearse, Wairua, Mangareia, the Wairehu Canal (an
artificial canal) and Kennedy Creek. The worst v5 held-out river is the Wairehu Canal (64.5th percentile).

Number of test rivers needed (95 % half-width, from that spread): 10 rivers ±0.058, 20 ±0.041, 30 ±0.034, 50 ±0.026
(style-matched AUC). For recall@10 %: 20 rivers ±0.11, 50 ±0.07.

Audit (`models/audits/v5_top_runs.csv`, top 1 % of unlisted reaches chained into runs; best run of the 60 top rivers):
48 of 60 are on rivers the guides already name, 4 are regulated (hydro), and 4 average under 3 m/km. The v3 audit
(`docs/audits/v3-top-runs-2026-11-18.md`) found 43 of 60 on guide rivers, 11 flat big rivers and 2 DEM flats. Two CV
repeats share only 62-66 % of their top-1 % reaches. Plausible new leads are mostly remote South Westland and
Fiordland rivers.

## 6. What moved the numbers

| change | effect |
|---|---|
| 6 → 144 labelled rivers (v1 → v2) | AUC 0.52 → 0.94; style × size 0.46 → 0.79 (largest gain of any change) |
| logistic → LightGBM | style × size +0.03-0.05 |
| geology | +0.01 (within fold noise) |
| 8 m → 1 m rebuild (v4 → v5) | style × size 0.854 → 0.880; recall@10 84.6 → 91.7 % |
| 1 m sections on the same table | +0.0065 style × size |
| MAF correction | ≈ 0 |
| OSM waterfalls and rapids | 0 |
| coordinates | CV up, LORO down: rejected |
| inferred coordinates kept | helped (more, noisier labels beat fewer, clean ones) |

## 7. Lessons and gotchas (for any country)

1. Plain AUC is near 0.94 for flood size alone. Report size-matched and style × size.
2. A handful of rivers in a few areas learns a local signature (v1 at chance nationally).
3. River-level splits flatter LightGBM (v3: 0.859 on the split, 0.804 in catchment CV).
4. A new network can join test and training rivers through shared reaches (rf-lxa.11). `apply_split` handles it.
5. Coordinates learn where guide authors paddled. Never use them, or a country id, as features.
6. Dam-release runs are positives while MAF is natural flow (13 tagged sections; the Wairoa). Diverted reaches rank
   high unless excluded (`config/hydro.toml` `[audit] exclude = ["diverted", "reservoir"]`).
7. Name-only extents keep only part of a river (Waima 3.9 of 16.3 km). Fallbacks must be audited (rf-bl3).
8. The 1 m shape features (`x1_b`, `x1_ffbf`) partly measure water visible at capture and hydro-flattening.
9. Fills are silent: no sections → `x1_w10` 1000 m; missing age → 1 Ma; unknown category → "other"
   (`ml.py:400-420`, `:367`, `:971`).
10. There are no negatives, so precision and calibration are unknown.
11. `pool_quantiles` are NZ-wide, so percentiles are NZ-relative.
12. The MAF model has NZ-specific failure modes: 11 % of reaches ≥ 2 km² are unmatched to REC1 (30 % over 1,000 km²),
    extrapolation is capped at an NZ gauge envelope (`maf.py`), and MAF is natural flow.

## 8. What a new country must reproduce (NZ-specific parts)

| NZ part | where | replacement needed |
|---|---|---|
| Henderson & Collins 2018 MAF + REC1 join + NZ gauge envelope | `reaches._attach_flood`, `maf.py:53` | MAF-equivalent with the same definition; country envelope |
| GNS 1:250k rock classes, groups, ages, karst list | `ml.add_geology` `ml.py:293`, `ml.KARST_ROCKS`, `ROCKCLASS_KEEP`, `context.HARD_ROCKGROUPS` | harmonised lithology (GLiM-like), resistant-rock list, karst, ages |
| `BANKFULL_A` = 4.0 | `reachtype.py:48` | re-estimate (1 m bankfull or local hydraulic geometry) |
| 1 m LiDAR sections (`x1.arrow`) | `ml.join_x1` | 1 m LiDAR with known water processing, or a recipe without x1 |
| Guide regions (councils) for LORO and folds | `models.national_table` `guide_region` | regions (states, Länder, kraje) + sub-basins |
| Sea-outlet folds | `ml.make_folds` | sub-basin groups (continental basins are too large) |
| Grade parser | `labels.parse_grade` | local scales (WW, ZW) |
| River name aliases | `models.RIVER_ALIASES` | local and cross-border aliases |
| Hydro schemes | `config/hydro.toml` | country scheme list (dams axis) |

## 9. Open problems in NZ that matter for transfer

| issue | state | why it matters for transfer |
|---|---|---|
| rf-zmy.6 | open: label more runs (grades, small creeks, **known no-go reaches**) | negatives for precision; more creek labels (the styles European runs fall into) |
| rf-eeu | open: human check of the audit leads | the first precision estimate; the template for paddler audits abroad |
| rf-lxa.9 | open: step rule for falls spread over 20-50 m on 1 m LiDAR | the creek and falls signal a European model would need |
| rf-ek5 | open: retire the 5 m and 8 m paths | a transfer recipe may need the 8 m-like (non-LiDAR) path for Australia |
| — | no negatives, NZ-relative quantiles, reach-weighted training | see §7 |

## 10. Sources (accessed 2026-11-29)

- Repository: `src/river_finder/ml.py`, `models.py`, `scoring.py`, `reachtype.py`, `context.py`, `maf.py`,
  `labels.py`, `mlpage.py`, `assets/ml_template.html`; `models/v5.json`, `v4.json`, `v3.json`,
  `evaluations-1m.json`, `evaluations.json`, `cv-1m/results.json`, `cv-1m/explore.json`, `splits/guides-v1.json`,
  `audits/v5_top_runs.csv`; `docs/PLAN.md`, `docs/nz1m-finish.md`, `docs/cross-sections-1m.md`, `docs/hydro.md`,
  `docs/lidar-coverage.md`, `docs/audits/v3-top-runs-2026-11-18.md`; `labels/known_runs.toml`,
  `labels/guide_research.json`; `.beads/memories.jsonl` (ml-evaluation, model-registry, v3-model, phase9-findings,
  runnability-params); `.beads/issues.jsonl`.
- NZ RiverGuide (Whitewater NZ), https://www.riverguide.co.nz, via the research file (CC BY-SA 3.0 NZ).
- Henderson, R. & Collins, D. (2018), NIWA flood statistics on REC1 (`docs/data-sources.md`; CC BY-NC 4.0 NIWA).
- Montgomery & Buffington (1997); spec `docs/MB1997_reach_classification_spec.pdf` (`mb1997-ops-1.0.0`).
- Methods literature: see [../../10-model-transfer.md §8](../../10-model-transfer.md#8-sources).
