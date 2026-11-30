# 10 Model transfer to a new country

Research report for the new-region playbook (bead rf-hyg.10). It covers moving the runnability model (card v5,
LightGBM, recipe `gbm_xsec`) to a new country, with three pilots: Australia, Germany and Czechia. This is research
only. Nothing here is implemented.

- Date: 2026-11-29. Repository state: the 1 m rebuild is live (`config/national.toml` root `data/nz1m`, card `v5`).
- Per-country files (each can be read on its own):
  [New Zealand (reference)](countries/new-zealand/10-model-transfer.md) ·
  [Australia](countries/australia/10-model-transfer.md) ·
  [Germany](countries/germany/10-model-transfer.md) ·
  [Czechia](countries/czechia/10-model-transfer.md)
- **Limits of this research.** The web search budget that the parallel research agents share ran out after about
  25 searches by this agent. WebFetch and the Overpass API are blocked by the session's network allowlist (mdpi.com,
  wiki.openstreetmap.org and overpass-api.de failed). The methods literature below was confirmed by search. Most pilot
  label counts and country data details come from prior knowledge and are marked **UNVERIFIED**. The known-runs,
  flow/floods, terrain, geology and dams axes are researching those inputs in parallel and should replace these
  estimates.

## Key findings

1. **Flood size alone carries most of the NZ result, so it is the feature that most needs parity.** The untrained
   `baseline-flow-1m` (mean annual flood only) gets AUC 0.938 on the 49 held-out rivers. v5 gets 0.971. Flood size
   has the most gain in v5 (MAF 0.30, stream power 0.09). A new country's flood statistic must therefore be
   built and checked against NZ's Henderson & Collins (2018) MAF first. The headline numbers for any transfer are the
   size-matched and style × size AUCs (v5 0.879 / 0.880 against 0.617 / 0.781 for flood size alone). Plain AUC is not
   a useful headline.
2. **The NZ labels describe big, guided NZ rivers.** The median positive reach has a MAF of 362 m³/s against 10 m³/s for
   background. Its gradient is lower than background: 6.9 against 11.0 m/km. 67 % of positive reaches are in the
   "bedrock slides & gorges" style. Only 39 positive reaches are boulder-garden creek and 481 are pool-drop. German and
   Czech whitewater is mostly small steep upland creeks, which is exactly where NZ has the fewest labels. Transfer
   there is extrapolation in label space as well as feature space.
3. **The sample size that counts is rivers, not reaches.** From the spread of NZ per-river OOF percentiles
   (sd 0.094): 20 test rivers give a style-matched AUC to about ±0.04 (95 %), 50 rivers to ±0.026. Recall at top 10 %
   needs about 50 rivers for ±0.07. v1, trained on 6 rivers, was at chance nationally (AUC 0.52). v2 on 144 rivers
   reached 0.93. Rule of thumb: about 30 rivers to test, at least 100 to train a country model, and 20-50 to fine-tune.
   This is a heuristic.
4. **The NZ fold design does not carry over to continental basins.** Folds hold whole sea-outlet catchments
   (`ml.make_folds`). That works in NZ, where the largest catchments are about 20,000 km². It fails for the Elbe
   (shared by Czechia and Germany), the Danube, the Rhine and the Murray-Darling: one fold would hold half a country.
   Folds need sub-basins (for example HydroBASINS level 6-8) with buffers, plus leave-one-country-out (LOCO).
   kNNDM (Linnenbrink et al. 2024) can check that the folds match the prediction distances.
5. **Run zero-shot first, then fine-tune.** First rebuild NZ with harmonised inputs and measure what parity costs.
   Then score the new country with that model, map its area of applicability (AOA; Meyer & Pebesma 2021), and
   evaluate it on every local label against a local flood-only baseline. Only then train a pooled or fine-tuned model
   with country-balanced weights. The positive-unlabelled (PU) and sampling-bias corrections (Warton et al. 2013
   bias covariates, Phillips et al. 2009 target-group background) address guide-coverage bias. NZ has never measured
   that bias: it has zero labelled not-runnable reaches, so precision is unknown.

---

## 1. What river-finder needs from this axis

### 1.1 Requirements by component

| component | NZ implementation | what a new country must supply |
|---|---|---|
| Reach table | `models.national_table` (`models.py:135`), 1 m rebuild `reaches.parquet` + `joins.parquet`; reaches ~250 m, `down` links, `x`/`y` midpoints | the same table layout from the new network (hydrography/terrain axes); `gid`, `down`, `area_km2`, `length_m`, `river` name |
| Domain | reaches ≥ 2 km² (`ml.DOMAIN_KM2`, `ml.py:118`); positives' own rows ≥ 1 km² (`models._positive_rows`, `models.py:704`) | the same threshold, or a documented one. Australia probably needs a climate or flood restriction (§5) |
| Features | 13 base (`scoring.FEATURES`, `scoring.py:32`) + terrain/geology (`ml.EXTRA`, `ml.py:359`) + 1 m sections + 2 categoricals (`ml.CATEGORICAL`, `ml.py:424`). v5 uses 28 numeric + 2 categorical | a feature table with the same definitions; any change in inputs (DEM resolution, flood statistic, geology classes) must also be made on the NZ side before pooling |
| Labels | `labels/known_runs.toml` (7 sections) + `labels/guide_research.json` (339 sections); placed by `models.map_section` (`models.py:355`), grouped into rivers by `map_sections` (`models.py:433`); `ml.labels` (`ml.py:547`) | sections with status, grade, put-in/take-out (or outlet + length), source and licence, and a river key; a grade parser for the local scale |
| Splits | frozen river-level split `models/splits/guides-v1.json` (144 train / 49 test, strata region × grade band, seed 20261113; `models.make_split`, `models.py:562`); `apply_split` (`models.py:607`) keeps test rows out on another network | a frozen split per country (or pooled), stratified by region and grade; whole rivers |
| CV | 5 × 5 repeated folds of whole outlet catchments balanced on positive rivers (`ml.make_folds`, `ml.py:579`); LORO over guide regions (`ml.run_loro`, `ml.py:679`) | sub-basin groups (not sea outlets), regions for LORO, and LOCO for pooled models |
| Metrics | `ml.metrics` (`ml.py:727`), `models.evaluate` (`models.py:843`): AUC, style-matched (MB1997 Track B, `reachtype.py`), size-matched (10 MAF deciles), style × size, recall@10/5 %, median percentile; by region, style, grade, river | the same metrics with strata re-estimated on the country's background; plus a local flood-only baseline card (`models.baseline_card`, `models.py:745`) |
| Registry | frozen cards (`models/*.json`), booster sha256, `pool_quantiles` over NZ reaches ≥ 2 km² (`models._quantiles`, `models.py:698`) | per-country pool quantiles (today a card has one, from NZ), a `data`/country tag, and per-country evaluation files |
| Audit | `ml.candidate_runs` (`ml.py:989`): top 1 % of *unlisted* reaches chained into runs; OOF percentile as a stability check; hydro exclusion (`config/hydro.toml` `[audit] exclude`) | hydro flags for the country (dams axis), the same audit, and a person to check leads |

### 1.2 Features in v5 and what each needs

Gain = v5 gain share (`models/v5.json`). AUC / size = univariate AUC of the feature against all background, and the
same within flood-size deciles (`models/cv-1m/explore.json`, `separation`). An AUC below 0.5 means that low values go
with runs.

| feature | definition (code) | inputs | NZ-specific part | gain | AUC / size |
|---|---|---|---|---|---|
| `maf` | log10 mean annual flood (`scoring.py:37`) | NIWA Henderson & Collins 2018 MAF per REC1 reach × our area (`reaches._attach_flood`), corrected by `maf.py` (refill, cap at NZ gauge envelope c = 27.2, b = 0.25, `maf.py:53`) | the whole flood model is NZ-only | 0.302 | 0.929 / 0.608 |
| `power` | log stream power ρ g MAF S, kW/m | MAF + gradient | via MAF | 0.093 | 0.884 / 0.711 |
| `melton` | relief / √area, log | DEM | none | 0.085 | 0.390 / 0.547 |
| `hard_up` | share of catchment on resistant rock | GNS 1:250k + `context.HARD_ROCKGROUPS` (`context.py:24`: basalt, andesite, ignimbrite, greywacke, granite, schist ...) | rock-group list and GNS lexicon | 0.079 | 0.610 / 0.550 |
| `plateau` | share of catchment < 4° slope | DEM | none (resolution-sensitive) | 0.076 | 0.451 / 0.434 |
| `head` | mean catchment elevation − channel elevation | DEM | none | 0.061 | 0.873 / 0.669 |
| `x1_b` | width-stage shape exponent, 1 m sections | 1 m LiDAR, `x1.arrow` | LiDAR water-surface processing (see §6) | 0.051 | 0.226 / 0.447 |
| `gradient` | smoothed gradient m/km, capped 150 | DEM | none | 0.043 | 0.408 / 0.663 |
| `rockgroup` (cat.) | GNS rock group at the midpoint, top 30 else "other" (`ml._cats`, `ml.py:641`) | GNS | **not transferable as is** | 0.036 | — |
| `rock_age` | log10 min age of the unit, Ma; missing filled with 1 Ma (`ml.py:367`) | GNS `absmin_ma` | age lookup; NZ rocks are young | 0.025 | 0.463 / 0.550 |
| `gorge` | height of highest ground within a radius above the channel | DEM | none | 0.025 | 0.652 / 0.679 |
| `karst_up` | karst share of catchment | GNS `mainrock` ∈ `KARST_ROCKS` (`ml.py:122`) | lexicon | 0.024 | 0.613 / 0.511 |
| `ksn` | S·A^0.45, log | DEM | θ fixed at 0.45 | 0.023 | 0.722 / 0.724 |
| `x1_vf`, `x1_wall`, `x1_w10`, `x1_w20` | valley widths and walls from 1 m sections | 1 m LiDAR (2 m DEM beyond 150 m) | LiDAR | 0.008-0.014 each | 0.40-0.58 |
| `confine` | valley width / (4.0 · MAF^0.5) | DEM + MAF; `reachtype.BANKFULL_A` = 4.0 (`reachtype.py:48`) | bankfull coefficient chosen for NZ | 0.008 | 0.145 / 0.384 |
| `valley_w` | HAND ≤ 5 m floor width | DEM | none | 0.003 | 0.515 / 0.422 |
| `bed_hard` | bed on resistant rock | GNS + list | lexicon | 0.003 | 0.517 / 0.565 |
| `x1_ffbf`, `x1_bank`, `x1_rough`, `x1_dropconc`, `x1_steep` | bankfull form factor, bank angle, bed roughness, drop concentration, bedrock-step share | 1 m LiDAR | LiDAR | 0.0004-0.004 | x1_ffbf 0.814 / 0.573 |
| `rockclass` (cat.) | GNS rock class | GNS | **not transferable as is** | 0.002 | — |
| `h_to_w`, `steep50`, `knick` | gorge depth / valley width; steepest 50 m; k_sn jump | DEM | `steep50` needs ≤ 10 m cells | ≤ 0.002 | — |
| `karst_bed` | bed on karst | GNS | lexicon | 0.000 | 0.497 / 0.500 |

Also in the registry but not in v5: OSM waterfalls/rapids (`falls`, `falls_h`, `rapids`; gain ≈ 0, univariate AUC
0.50), coordinates (`x_km`, `y_km`; inflate CV and hurt LORO), 8 m sections `xs_*`, and `x1_vel` (91 % explained by
MAF and gradient). Access (road/track distances) is deliberately never a feature (`ml.py` docstring, PLAN.md
"ML evaluation"). Hydro flags are not features either (`docs/hydro.md`).

### 1.3 Label construction (what transfers as a rule)

- **Positive**: every domain reach covered by a runnable section that is not held out (`ml.labels`, `ml.py:547`).
  Coordinate extents keep every reach ≥ 1 km² between put-in and take-out, pools included. Name-only extents keep
  the river's steep reaches (≥ 10 m/km, ≥ 2 km²) on one downstream path (`labels.one_path`).
- **Left out**: other reaches of known sections, held-out sections (scored, never trained on), and the reaches
  shared with test rivers (`apply_split`).
- **Background**: every other domain reach. It is unlabelled and treated as negative in training (PU). Background
  holds unknown runs, so every AUC is a lower bound.
- **Not runnable** (`status = "not_runnable"`): real negatives, also used for `auc_vs_not_runnable` and
  `precision_top10_labelled`. **NZ has none** (`neg_known` empty in `models/cv-1m/results.json`).
- **Grade** is used for reporting and split strata only (`grade_band`: ≤3, 3-4, 4+, ?). Guide attributes (tags,
  portages, deaths, popularity, rafting, access, gauge, flow notes, length, gradient) are never features.

### 1.4 Cross-axis dependencies

| axis | what this axis needs from it |
|---|---|
| Terrain | DEM resolution per reach (`dem_res_m`, `lidar_share`); whether 1 m LiDAR exists (x1 features); flats and hydro-flattened water |
| Hydrography | network with cross-border upstream areas (catchment features need the whole upstream basin), names and aliases for label snapping (`models.RIVER_ALIASES`), sub-basin ids for folds |
| Known runs | label counts, extents, grade scale, licence, provenance (published vs inferred points), touring versus whitewater split |
| Flow / floods | a MAF-equivalent with a stated definition (instantaneous or daily annual maximum, years) and a gauge check; the top-gain feature |
| Geology | harmonised lithology classes (GLiM-like) replacing GNS `rockclass`/`rockgroup`; a resistant-rock list; karst; unit ages |
| Dams / hydro | diverted, regulated and reservoir flags (labels and audit); dam-release runs |
| Access / law | access distances as bias covariates (§4, method 10); legal closures (label policy) |
| Imagery | audit of top candidates; checking label extents |
| Rainfall | not a model input today; seasonality and snowmelt regime would be (§6) |

---

## 2. NZ baseline and lessons

Full detail: [countries/new-zealand/10-model-transfer.md](countries/new-zealand/10-model-transfer.md).

### 2.1 Numbers

| item | value | source |
|---|---|---|
| Domain reaches (≥ 2 km², 1 m rebuild) | 667,796 (165,026 km) | `models/cv-1m/explore.json` |
| Positive reaches / rivers | 14,699 (3,590 km) on 199 rivers: **2.2 %** of domain reaches | same |
| Labelled not runnable | 0 in training; 3 stretches (4 reaches) to measure with, from 2026-11-30 ([../not-runnable-labels.md](../not-runnable-labels.md)) | `models/cv-1m/results.json`, `labels/not_runnable.toml` |
| Sections | 346 (7 `known_runs.toml` + 339 research: 269 NZ RiverGuide, 62 packraftingtrips.nz, 8 other) | `labels/` |
| Grades (research, grade_max) | 2: 71, 3: 95, 4: 108, 5: 57, 6: 7 | `labels/guide_research.json` |
| Provenance | 274 published put-ins; 301 take-outs inferred | PLAN.md "Model versions" |
| v5 training | 9,882 positives of 662,979 training reaches; 141 train rivers, 49 test rivers | `models/v5.json` |
| Median MAF positive / background | 362 / 10.4 m³/s | explore.json |
| Median gradient positive / background | 6.9 / 11.0 m/km | explore.json |
| Positive style mix | bedrock 67 %, pool-riffle 24 %, read-and-run 5 %, pool-drop 3.3 %, boulder garden 0.3 %, too small 0.07 % | explore.json |

Held-out guides-v1 test rivers (49 rivers, 4,373 reaches on 1 m; `models/evaluations-1m.json`, `evaluations.json`):

| card | AUC | size-matched | style-matched | style × size | recall@10 % | recall@5 % |
|---|---|---|---|---|---|---|
| baseline-flow-1m (MAF only) | 0.938 | 0.617 | 0.930 | 0.781 | 84.2 % | 62.8 % |
| v1 (6 reference rivers, 8 m) | 0.523 | 0.477 | 0.546 | 0.456 | 15.6 % | 9.5 % |
| v2 (logistic, 144 rivers, 8 m) | 0.940 | 0.718 | 0.931 | 0.788 | 82.5 % | 64.4 % |
| v4 (LightGBM terrain + geology, 8 m) | 0.953 | 0.830 | 0.950 | 0.854 | 84.6 % | 73.8 % |
| **v5** (LightGBM + 1 m sections) | **0.971** | **0.879** | **0.958** | **0.880** | **91.7 %** | **80.4 %** |
| v5, published-coordinate test sections only (35 rivers) | 0.979 | 0.914 | 0.966 | 0.909 | 94.5 % | 87.5 % |

Catchment-grouped CV on the 1 m table (5 × 5, OOF mean; `models/cv-1m/results.json`):

| recipe | AUC | style | size | style × size (fold sd) | recall@10 % |
|---|---|---|---|---|---|
| flow | 0.929 | 0.917 | 0.606 | 0.744 (0.042) | 77.3 % |
| logit_plus | 0.954 | 0.934 | 0.796 | 0.807 (0.030) | 88.3 % |
| gbm13 | 0.955 | 0.933 | 0.810 | 0.807 (0.032) | 88.1 % |
| gbm_terrain | 0.959 | 0.938 | 0.818 | 0.819 (0.028) | 89.3 % |
| **gbm_xsec** (v5) | 0.959 | 0.940 | 0.824 | 0.826 (0.027) | 89.6 % |
| gbm_xy (+ coordinates) | 0.956 | 0.936 | 0.821 | 0.824 (0.040) | 87.6 % |

LORO, `gbm_xsec`, style-matched (CV on the same rows): West Coast 0.884 (0.911; 45 rivers, recall 68 %), Tasman 0.913
(0.902), Northland 0.906 (0.925; 4 rivers), Bay of Plenty 0.916 (0.946), Otago 0.957 (0.950). LORO is within
−0.030 to +0.023 of CV on the same rows in every region. Within NZ, holding out a region costs little. NZ's regions
share one geology, one flood model and one guidebook culture, so this says nothing about crossing countries.

### 2.2 What moved the numbers

| change | effect | evidence |
|---|---|---|
| 6 reference rivers → 144 guide rivers (v1 → v2) | AUC 0.52 → 0.94; style × size 0.46 → 0.79 | `models/evaluations.json` |
| logistic → LightGBM (same features) | style × size +0.03-0.05 (8 m CV 0.754 → 0.804; 1 m 0.807 → 0.819) | PLAN.md, cv-1m |
| geology (gbm13 → gbm_terrain) | +0.01, within fold noise | cv-1m |
| 8 m → 1 m rebuild (v4 → v5) | held-out style × size 0.854 → 0.880, recall@10 84.6 → 91.7 % (network, areas, section placement and x1 features together) | nz1m-finish.md |
| 1 m section features alone (gbm_terrain → gbm_xsec, same table) | +0.0065 style × size, +0.002 style | cv-1m |
| MAF correction (v3 → v4) | ≈ 0 | evaluations.json |
| OSM waterfalls/rapids | 0 | cv |
| coordinates | CV +0.005 but fold sd up, LORO down | PLAN.md |
| inferred coordinates kept (v2 vs v2-published) | more, noisier labels beat fewer clean ones | PLAN.md |

### 2.3 Lessons and gotchas from NZ

1. **Plain AUC flatters.** MAF alone gets 0.93-0.94. Headline metrics must control size (size-matched, style × size).
   Style matching alone does not remove size: flow-only still gets 0.917 style-matched (PLAN.md "ML evaluation").
2. **Small label sets learn local signatures.** v1 learnt "hard caprock plateau" from 6 rivers in 3 areas and was at
   chance nationally. A new country with a handful of labels cannot validate or train anything; it can only be used for
   spot checks.
3. **River-level splits flatter flexible models.** v3 scored 0.859 style × size on the river split but 0.804 in
   catchment CV (`docs/audits/v3-top-runs-2026-11-18.md`, memory `v3-model`). Use grouped CV as the yardstick.
4. **Splits leak through a new network.** On the 1 m network two test rivers joined training rivers through a shared
   reach (Manganui-a-te-ao / Makatote; Stony / "Hangatuha (Stony River)"), and the first v5 trained on them.
   `models.apply_split` fixes this (nz1m-finish.md, rf-lxa.11). Any new network, and any pooled table, needs the same
   check, including cross-border rivers with two names (Elbe/Labe).
5. **Coordinates learn the guide authors.** `gbm_xy` gives the best random CV and worse LORO. A country indicator in a
   pooled model would do the same.
6. **Documentation features leak.** OSM rapids are often mapped by paddlers on known runs. They added nothing in NZ,
   but a country with denser OSM tagging (Germany) could see a spurious gain. Keep them out.
7. **Hydro-diverted runs are in the labels.** 13 research sections are tagged `dam_release`, and the Wairoa (Kaimai) is
   a dam-release run, while MAF is natural flow. The audit's top unlisted runs included diverted reaches (Waikaremoana
   outlet, Waipori, lower Wairoa) until `hydro.py` excluded them (rf-8x2). Features and labels still ignore hydro.
8. **Label extents matter.** Name-only placements keep a fraction of the river: the Waima keeps 3.9 of 16.3 km
   (rf-zmy.6). 47 sections first fell back to the name rule (rf-bl3). The 1 m section audit moved 16 sections and
   changed 82 (nz1m-finish.md). Artificial channels can enter as positives: the Wairehu Canal is the worst-ranked v5
   test river.
9. **The audit top is dominated by other stretches of guide rivers.** In v5 48 of the top 60 unlisted runs are on
   rivers the guides already name. In v3 11 of 60 were flat big rivers. Two CV repeats share only 62-66 % of their top-1 %
   reaches, so the top tail is noisy.
10. **x1 shape features partly measure the survey.** LiDAR sees the water surface. Wide hydro-flattened rivers look
    like boxes, which gives low `x1_b` and high `x1_ffbf`, and those values go with runs (univariate AUC 0.23 and 0.81).
    The water width correlates 0.50 with the flood (`docs/cross-sections-1m.md`, "Limits"). Another country's LiDAR
    vendor or water-body processing changes these features with no change in the river.
11. **Fills are silent.** A reach with no 1 m sections reads `x1_w10` = 1000 m ("wide open"), missing `rock_age` reads
    1 Ma, and unknown categories become "other" (`ml.py:400-420`, `ml.py:367`, `ml.py:971`). Scoring a country
    without LiDAR or with another geology lexicon would run with no error and give wrong scores.
12. **No precision.** With zero labelled not-runnable reaches, NZ cannot estimate precision or calibrate scores. This
    is a must-fix before comparing countries.
13. **Thresholds are NZ-relative.** `pool_quantiles` are NZ's (`models.percentiles`). "Top 10 %" and the audit's top 1 %
    are shares of background, so in a low-relief or arid country they select very different physical reaches.

---

## 3. Evaluation criteria for a new region

### 3.1 Sample size: how many labelled rivers

From the per-river OOF percentiles of `gbm_xsec` (199 rivers; sd of per-river median style-matched percentile 0.094;
sd of per-river top-10 % share 0.25), 95 % half-widths when n rivers are drawn independently:

| test rivers | style-matched AUC ± | recall@10 % ± | NZ precedent |
|---|---|---|---|
| 5 | 0.083 | 0.22 | LORO regions with 4-5 rivers (Northland, Taranaki, Wanganui, Manawatu): recall 0.74-0.94, unstable |
| 10 | 0.058 | 0.16 | |
| 20 | 0.041 | 0.11 | |
| 30 | 0.034 | 0.09 | |
| 50 | 0.026 | 0.07 | guides-v1 test (49 rivers) |
| 100 | 0.018 | 0.05 | |

These assume rivers are independent. Rivers in the same catchment or guidebook region are not, so the effective n is
smaller (UNVERIFIED size of that effect for any pilot). Guidance:

| use | minimum rivers | basis |
|---|---|---|
| spot check / anecdote | < 10 | no metric can be quoted |
| test set for a zero-shot or pooled model | ≥ 30 in ≥ 10 independent sub-basins and ≥ 3 regions | ±0.035 style AUC |
| fine-tuning (warm start or refit) | 20-50 training rivers + a separate test set | heuristic; NZ has no direct experiment (open question) |
| own country model | ≥ 100 training rivers + ≥ 30 test | NZ v2/v3 trained on 141-144 rivers; v1 on 6 failed |
| per-style or per-grade claims | ≥ 30 rivers in that stratum | NZ boulder-garden (39 reaches) and too-small (10) are not reportable |

The species-distribution literature gives similar orders of magnitude for presence-only models (tens of records for
widespread species; van Proosdij et al. 2016, Wisz et al. 2008; both UNVERIFIED in this session). The ecological
analogy is loose: one river is one cluster of correlated reaches.

### 3.2 Must-have (before any number is published for a country)

| # | criterion | test |
|---|---|---|
| M1 | Positive-class definition fixed: grade floor (NZ: grade 2+), whitewater vs touring, policy on dam-release, artificial and legally closed runs | written down per country; same rule on the NZ side if pooled |
| M2 | ≥ 30 test rivers with extents (see §3.1), placed on the country's network with a placement audit like `rf-bl3` (published vs inferred points, name-rule fallbacks, length mismatches) | audit table; < 15 % name-rule fallbacks |
| M3 | MAF-equivalent with a stated definition (instantaneous or daily maxima, period), checked against gauges | median ratio to gauged MAF within 0.8-1.25; 90 % within 2× (thresholds proposed here) |
| M4 | Feature parity tier declared (§3.4), and the NZ model retrained on exactly the same tier before zero-shot scoring | NZ CV loss recorded |
| M5 | No fills used as data: reaches without LiDAR scored by a recipe without x1; < 5 % of reaches in categorical "other"; no missing `rock_age` | counts in the card |
| M6 | Folds by sub-basin (not sea outlet), whole rivers; LOCO for pooled models; split frozen | fold sizes within 2× of each other in reaches and positives |
| M7 | Local flood-only baseline card and the style × size metric with strata re-estimated on the country's background | card + evaluation file |
| M8 | Hydro flags (diverted, regulated, reservoir) for audit exclusion and for labelling dam-release positives | dams axis |
| M9 | AOA / dissimilarity map with the share of domain reaches and of labelled reaches inside the AOA | map + numbers in the card |
| M10 | Cross-border catchments complete upstream (areas, MAF, catchment shares) or flagged `truncated` | hydrography axis |

### 3.3 Nice-to-have

- Labelled **not-runnable** reaches (portages, siphons, closed gorges, unrunnable falls, dewatered reaches) → precision
  and `auc_vs_not_runnable`.
- A paddler panel for audits and active learning (§4).
- 1 m LiDAR with known water-body processing (x1 features).
- Gauges with flow series, for a runnable-days or seasonality feature (rainfall/flow axes).
- A national river typology (LAWA types, Czech WFD types, River Styles in NSW, or global GloRiC) as a stratum and
  covariate check.
- OSM waterfalls for the step-rule validation (rf-lxa.9), not as features.

### 3.4 Feature parity tiers

| tier | features | needs | NZ CV cost (style × size vs gbm_xsec 0.826) |
|---|---|---|---|
| T0 flood only | `maf` | MAF-equivalent | 0.744 (−0.08) |
| T1 terrain | 13 base + `valley_w`, `confine` (gbm13-like) | DEM + MAF | ~0.807 (−0.02) |
| T2 terrain + harmonised geology | T1 + `hard_up`, `bed_hard`, `karst_*`, `rock_age`, harmonised lithology categories | + lithology map mapped to GLiM-like classes | ~0.819 for GNS classes (−0.007); harmonised classes not measured |
| T3 full | T2 + 1 m section keep list | + 1 m LiDAR on most reaches | 0.826 |

Recommendation: transfer at **T2** with harmonised geology. Use T3 only where LiDAR covers the country and its
water-body processing has been checked. The NZ cost of each tier must be re-measured with the harmonised inputs
(open question 6).

### 3.5 Red flags (stop and fix before trusting a number)

| red flag | why |
|---|---|
| The model does not beat the local flood-only baseline on size-matched or style × size AUC | it learnt size only |
| > 50 % of local labelled reaches outside the AOA | the evaluation measures extrapolation |
| Positives from < 5 sub-basins or one guidebook region | region signature, as with v1 |
| Labels mostly touring (grade I / ZW) or dam-release / artificial courses | another target class |
| MAF from daily means while NZ uses instantaneous peaks (or the reverse) and no correction | top feature biased by a factor that depends on catchment size |
| Adversarial validation AUC (NZ vs target, harmonised features) > 0.95 | near-total covariate shift; zero-shot meaningless outside a small overlap |
| Top candidates dominated by regulated, diverted, canalised, braided or DEM-flat reaches | data artefacts outrank terrain |
| Test rivers shared with training rivers through reaches or aliases | leakage (NZ lesson 4) |
| Large CV gain from coordinates, region or country ids, OSM rapids | documentation, not terrain |

### 3.6 Proposed acceptance gates

| gate | condition (proposal) |
|---|---|
| Publish a zero-shot country map | M1-M10 met; map masked to the AOA; size-matched AUC on local labels ≥ local baseline + 0.10; labelled "experimental" |
| Publish a country model card | ≥ 100 training rivers or pooled; LOCO and within-country grouped CV style × size ≥ baseline + 0.05 with ≥ 30 test rivers; audit of the top 50 candidates by local paddlers |
| Claim discovery ("new runs") | audit precision measured on ≥ 50 candidates with explicit runnable / not-runnable outcomes |

---

## 4. Methods

Cost here: **S** = days, reuses existing code; **M** = 1-3 weeks; **L** = more, or a new stack.

| # | method | what it addresses | evidence / literature | cost here |
|---|---|---|---|---|
| 1 | **Harmonise NZ first**: rebuild the NZ table with the target's inputs (DEM resolution, flood statistic, GLiM-like classes) and re-run `ml cv` | feature parity; measures the parity cost before any transfer | Ludwig et al. 2023: trimming predictors to those relevant spatially improves transferability | M (new feature builders; `ml.EXTRA`, `ml._cats`) |
| 2 | **Global harmonised feature tier**: join RiverATLAS / GloRiC attributes (discharge, lithology from GLiM, karst, climate, degree of regulation) to reaches by area-matched nearest reach, like the REC1 MAF join | identical features in every country; a fallback where national data are missing | Linke et al. 2019 (HydroATLAS, 281 attributes, RiverATLAS 8.5 M reaches averaging 4.2 km); Ouellet Dallaire et al. 2019 (GloRiC, 127 reach types) | M; coarse (≥ 10 km² reaches), so a covariate and check rather than a replacement |
| 3 | **Area of applicability (AOA) and dissimilarity index (DI)** with LightGBM gain weights | where predictions are unsupported | Meyer & Pebesma 2021 (DI = importance-weighted distance to nearest training point / mean training distance; threshold from CV DI); CAST R package | S (cKDTree on standardised, gain-weighted features; per-reach `di`, `aoa` columns) |
| 4 | **MESS / per-feature range check**, and clipping features to the NZ training range | which feature extrapolates | Elith, Kearney & Phillips 2010 (MESS); trees predict a constant beyond the training range | S |
| 5 | **Adversarial validation**: classifier NZ vs target on harmonised features; its AUC and gain show the shift | size of covariate shift; which features drive it | standard practice; theory in Ben-David et al. 2010 (UNVERIFIED in this session) | S |
| 6 | **Importance weighting** (density ratio from the method 5 classifier) in training and IWCV | covariate shift | Shimodaira 2000; Sugiyama, Krauledat & Müller 2007 (IWCV, unbiased under covariate shift) | S-M; weights can have high variance; clip |
| 7 | **Per-country standardisation** (rank or quantile transform per country) for scale-relative features only | shifts in feature scale | Tuia et al. 2016 (invariant features, representation matching) | S; **do not** apply to physical features (gradient, stream power, MAF), whose absolute values carry physics |
| 8 | **Adversarial / representation domain adaptation** (DANN and similar) | deep shift | Ganin et al. 2016 (UNVERIFIED here); Tuia et al. 2016 | L; needs a neural model; not recommended with LightGBM and this data size |
| 9 | **PU corrections**: Elkan-Noto label-frequency c; PU bagging; non-negative PU risk | unlabelled ≠ negative | Bekker & Davis 2020 (SCAR vs SAR); Elkan & Noto 2008 (UNVERIFIED here) | M; c differs by country, so it is needed for cross-country calibration |
| 10 | **Bias covariates fitted, then fixed at prediction**: train with road/track distance and a "guide-region density" term, predict with them set to a common value | guide coverage bias (accessible, popular rivers labelled; SAR) | Warton, Renner & Ramp 2013 (observer-bias covariates, condition on common bias level) | S-M; `external.pkl` already has `d_road_m`, `d_track_m`, `d_foot_m`. It does not break the "access never ranks" rule because access is held constant at prediction (owner's call, §7) |
| 11 | **Target-group background**: draw background from reaches in catchments that paddlers document (guidebook coverage areas) | spatial sampling bias of background | Phillips et al. 2009 (226 species; background choice matters as much as method) | M; needs a "surveyed area" layer per country |
| 12 | **River-level weights** (each river sums to the same weight, or √reaches) | long big-river sections dominate (up to 938 reaches per river) | spatial thinning practice (Kramer-Schadt et al. 2013, UNVERIFIED here) | S (`ml._gbm_fit` weights) |
| 13 | **Sub-basin grouped CV + LOCO; kNNDM** to match test-train distances to the deployment | optimistic CV; continental basins | Roberts et al. 2017; Ploton et al. 2020 (random CV showed > 50 % explained, spatial CV ≈ 0); Milà et al. 2022 / Linnenbrink et al. 2024 (kNNDM) | S-M (`ml.make_folds` groups; HydroBASINS ids) |
| 14 | **Design-based test sample**: probability sample of reaches inside the AOA checked by paddlers or imagery | unbiased map accuracy, precision | Wadoux et al. 2021 (probability sampling with design-based inference) | M (people's time) |
| 15 | **Pooled training with country-balanced weights, no country id** | uses NZ labels for a country with few | standard practice; method 5 checks overlap | S |
| 16 | **Fine-tuning**: LightGBM `init_model` (continue boosting on target labels) or `Booster.refit` (refit leaf values) | country-specific signal with few labels | library features (UNVERIFIED in this session) | S |
| 17 | **Active learning with local paddlers**: rank candidates by score × uncertainty (CV spread, DI), diversified by sub-basin; record runnable / not runnable / unknown + grade | label scarcity; negatives for precision | Settles 2009 survey; Tuia et al. 2016 "selective sampling" (UNVERIFIED details) | M (review UI and records; `known_runs.toml` already has `not_runnable`) |
| 18 | **Calibration**: per-country pool quantiles; precision@k from audited samples; isotonic or Platt on audited outcomes; prior-shift adjustment | scores not comparable across countries; PU scores are not probabilities | Niculescu-Mizil & Caruana 2005; Lipton et al. 2018 (label shift; both UNVERIFIED here) | S-M (card fields `pool_quantiles_<cc>`) |
| 19 | **Style × size metrics with re-estimated strata**, and re-estimating `BANKFULL_A` from 1 m bankfull or local hydraulic geometry | metric comparability | Montgomery & Buffington 1997; `reachtype.py` | S |
| 20 | **Typology strata and covariates** (LAWA types, Czech WFD types, River Styles, GloRiC) | checks that runs are found in every river type, not just the NZ-like ones | Ouellet Dallaire et al. 2019; national typologies (UNVERIFIED details) | S-M |
| 21 | **Monotone constraints** on a few physical features (for example `head`, `gorge`) | implausible non-monotone extrapolation | LightGBM feature (UNVERIFIED in this session) | S; most features are not monotone (too much flow is unrunnable) |

### 4.1 Domain knowledge to check features against (whitewater geomorphology)

| topic | what it says | use |
|---|---|---|
| Specific stream power | Norway: optimal kayak flows estimated from regional regression on natural mean flow and geomorphic run type; specific stream power from DEM slope and MAF; the artificial-course power surface index (PSI) derives from specific stream power (Zinke et al. 2018) | a physical anchor across countries: `xs_omega`-type features on 1 m widths; compare NZ positives' stream power with Norwegian and Alpine runs |
| Hydropower-regulated Alpine rivers | rafting suitability from water depth preference curves and a hydrological model; small run-of-river abstractions reduce suitability (Carolli et al., Noce, Italy) | supports hydro flags as label and audit filters in Europe |
| Debris-fan rapids | Grand Canyon rapids mostly sit at tributary debris fans; constriction ratio approaches about 0.5 (Kieffer 1985) | `x1_pinch`-type constriction and tributary-junction features (not in v5) |
| Step-pool and cascade channels | the MB1997 slope bands (`reachtype.py`, spec `mb1997-ops-1.0.0`); step-pool form and process (Church & Zimmermann 2007; Chin & Wohl 2005; UNVERIFIED here) | style strata; NZ has few creek labels |
| Knickpoints, k_sn | normalised steepness and knickzones (Wobus et al. 2006, UNVERIFIED here); NZ check: steepest 50 m separates OSM waterfalls (AUC 0.86) better than the k_sn jump (0.72) | `steep50` needs ≤ 10 m cells; at 30 m (Australia's national DEM) it is not meaningful |
| Stream power thresholds | ~300 W/m² for major geomorphic change, about 35 W/m² for recovery of channelised lowland rivers (Magilligan 1992; Brookes 1987; Nanson & Croke 1992 floodplain classes; all UNVERIFIED here) | a check that heavily channelised European reaches score low |
| Grade scales | International Scale of River Difficulty, I-VI (American Whitewater safety code 2024); European WW I-VI; Czech ZW A-C (touring) below WW I (UNVERIFIED) | `labels.parse_grade` (`labels.py:39`) does not read "WW III" or "ZWC"; extend it |

No published model that predicts whitewater runs from DEMs nationally was found in the searches made. The closest is
the Norwegian hydro-morphological analysis (Zinke et al. 2018), which ranks known runs and does not search for new
ones. River-finder appears to be new in this respect (UNVERIFIED: searches were limited).

---

## 5. Pilot countries

Each country has its own file with feature parity, labels, class balance, design, risks and questions:
[Australia](countries/australia/10-model-transfer.md), [Germany](countries/germany/10-model-transfer.md),
[Czechia](countries/czechia/10-model-transfer.md), and the reference [New Zealand](countries/new-zealand/10-model-transfer.md).

### 5.1 Summary

| | New Zealand (reference) | Australia | Germany | Czechia |
|---|---|---|---|---|
| Area (km²) | 268,000 | 7,690,000 | 357,600 | 78,900 |
| Domain reaches ≥ 2 km² (estimate at NZ density 2.5 /km²) | 667,796 (measured) | ~19 M (all), ~1-2 M in the humid east and Tasmania (UNVERIFIED) | ~0.9 M (UNVERIFIED) | ~0.2 M (UNVERIFIED) |
| Whitewater sections (grade II+) | 346 on 199 rivers | ~150-300 (UNVERIFIED) | ~300-800 (UNVERIFIED) | ~80-150 WW II+ (UNVERIFIED); far more touring ZW sections |
| Positive share of domain reaches | 2.2 % | ~0.02-0.05 % nationally; ~0.5-1 % in a restricted domain (UNVERIFIED) | ~1-3 % whitewater; ~10 % with touring (UNVERIFIED) | ~1-3 % WW II+; ~6-10 % with touring (UNVERIFIED) |
| Grade scale | International (I-VI, Arabic or Roman) | International | WW I-VI (ICF/DKV) | ZW A-C, WW I-VI (UNVERIFIED) |
| Typical labelled run | big gorged river, flood runs, NZ RiverGuide | Tasmanian wilderness rivers, Alpine Victoria/NSW, North Queensland dam-release (Tully) (UNVERIFIED) | Alpine and Mittelgebirge creeks, dam releases (Oker, Wupper, Rur) (UNVERIFIED) | snowmelt mountain creeks, dam releases (Čertova stěna), touring rivers (UNVERIFIED) |
| National DEM | 1 m LiDAR 85 % (8 m fallback) | 1-arcsec (~30 m) national; LiDAR patchy (ELVIS) (UNVERIFIED) | DGM1 1 m, open in most or all Länder (UNVERIFIED) | DMR 5G (LiDAR-derived), open since 2023 (UNVERIFIED) |
| Flood statistic | H&C 2018 MAF per REC1 | ARR 2019 RFFE (AEP floods) or global reanalysis (UNVERIFIED) | MHQ at gauges; Länder regionalisations (UNVERIFIED) | ČHMÚ N-year floods (Q1-Q100) for profiles (UNVERIFIED) |
| Feasible parity tier | T3 | T2 nationally; T3 only in LiDAR blocks | T2-T3 | T2-T3 |
| Biggest shift vs NZ | — | aridity, flow variability, old rocks, flat relief | heavy regulation, small creeks, old rocks, snowmelt | small creeks, snowmelt, weirs, touring culture |
| Recommended design | — | restricted domain; zero-shot T2 + AOA; pooled NZ+AU with LOCO; states as regions | collect labels; zero-shot T2 + AOA as a check; pooled NZ+DE(+CZ) country-balanced; LORO by mountain region | pooled Central Europe (DE + CZ) with LOCO; CZ mostly as test until > 100 rivers |

### 5.2 Common protocol for any new country

1. **Define the class** (M1) and the domain. For Australia, consider excluding arid basins by climate or by flood
   size, as a declared domain rule and not as a hidden filter.
2. **Harmonise NZ** (method 1) at the parity tier the country can reach. Record the NZ CV loss.
3. **Zero-shot**: score the country with the harmonised NZ model. Compute the AOA/DI (3), MESS (4) and adversarial
   validation (5). Evaluate on every local label against a local flood-only baseline, with size-matched and
   style × size AUC, by region and by style.
4. **Active learning round** (17): local paddlers review a diversified sample of high-score and high-uncertainty
   candidates inside the AOA, plus a probability sample (14). Record not-runnable outcomes.
5. **Pooled model** (15) with country-balanced weights and river-level weights (12). Evaluate LOCO and within-country
   sub-basin CV (13). Compare with fine-tuning (16) from the NZ booster.
6. **Calibrate** (18): per-country pool quantiles, precision@k from audits, and a frozen split per country.
7. **Freeze** a card per country (or a pooled card with per-country quantiles and evaluations), with AOA and parity
   tier in the card.

---

## 6. Gotchas and traps

| # | trap | detail | mitigation |
|---|---|---|---|
| 1 | Flood size dominates | MAF has 30 % of v5 gain and AUC 0.93 alone; a different flood definition shifts everything | M3; size-matched metrics; T0 baseline per country |
| 2 | Daily vs instantaneous peaks | European gauge statistics often come from daily means (UNVERIFIED per country); daily annual maxima understate instantaneous peaks most on small, flashy catchments, which is where creek runs are | use instantaneous series or a size-dependent peak factor; flow axis |
| 3 | Outlet-catchment folds on continents | Elbe 148,000 km², Danube ~800,000, Murray-Darling ~1 M km² (UNVERIFIED round figures) vs NZ's largest ~20,000 | sub-basin groups + buffer; kNNDM check |
| 4 | Cross-border upstream areas | German Elbe from Czechia, Rhine and Inn from the Alps; Czech Ohře from Germany, Dyje and Lužnice from Austria (UNVERIFIED) | full upstream DEM/geology/flood; `truncated` flag |
| 5 | Names across languages and borders | Elbe/Labe, Oder/Odra, Neisse/Nisa, Eger/Ohře; `map_sections` groups by normalised name, so the same river can be two keys | alias table (`models.RIVER_ALIASES`) and shared-reach grouping across countries |
| 6 | Silent fills and "other" categories | x1 fills = wide open; `rock_age` 1 Ma; unseen categories → "other" | refuse to score with fills (M5); report shares |
| 7 | Geology lexicon | `HARD_ROCKGROUPS` contains NZ terms ("greywacke"); European flysch, Variscan granite and gneiss, Australian cratons need a mapping; ages far beyond NZ's range | GLiM-like classes on both sides; clip age; geology axis |
| 8 | LiDAR water processing | hydro-flattening and water-body interpolation differ by vendor and country; `x1_b`, `x1_ffbf`, widths partly measure them | T2 unless processing is checked; compare x1 distributions on matched reach types |
| 9 | DEM resolution | `steep50`, `plateau`, `valley_w`, `gorge`, k_sn all change with cell size; NZ v1-v4 were 8 m, v5 2 m routing; Australia is ~30 m nationally | retrain NZ at the target resolution (method 1); never mix resolutions inside one model without `dem_res_m` |
| 10 | Arid background inflates AUC | in Australia millions of dry reaches are trivially "not runs"; AUC vs all background will look excellent | restricted domain, size-matched metrics, per-climate strata |
| 11 | Label class drift | Czech/German touring culture (ZW, WW I) and dam releases; NZ is grade 2+ natural rivers mostly | M1; separate classes or held-out sets |
| 12 | Dam-release and artificial runs | Čertova stěna (Vltava), Oker, Wupper, Rur, Tully, Mitta Mitta, Snowy releases (UNVERIFIED list); artificial slalom courses; NZ precedent Wairoa, Wairehu Canal | hydro flags; label `held_out` or a "regulated" class; exclude artificial channels |
| 13 | Legal closures | many German and Czech runs closed by nature-protection rules or minimum-level rules (UNVERIFIED specifics) | label physical runnability; keep a legal flag (access/law axis) |
| 14 | Snowmelt and seasonality | MAF does not say *when* a run runs; snowmelt runs (Alps, Krkonoše, Snowy Mountains) and flood runs differ | flow/rainfall axes; a regime feature (seasonality index) is a future candidate |
| 15 | Karst | Swabian/Franconian Jura (DE), Moravian Karst (CZ), Nullarbor (AU): flood and surface flow differ from area-based estimates | `karst_up` with a harmonised karst map (WOKAM, UNVERIFIED here) |
| 16 | Heavy regulation | Europe has > 1 million river barriers (Belletti et al. 2020, UNVERIFIED here); weirs break runs and change gradients locally | barrier layer for the audit; dams axis |
| 17 | Guide coverage bias (SAR) | guides favour accessible, popular rivers; the model learns "documented-looking" rivers (v5 audit: 48 of 60 top unlisted runs on guide rivers) | methods 10-12; active learning in remote areas |
| 18 | Country id or coordinates as features | learns guide density | never; check gain of any location proxy |
| 19 | NZ-relative percentiles | `pool_quantiles` from NZ; a country's reaches may all sit below NZ's top 10 % or above it | per-country quantiles; absolute calibrated scores |
| 20 | Grade parser | `parse_grade` fails on "WW III", "ZWC", "WW II-III (IV)"; grades become NaN → "?" band | extend the parser and test it on each country's strings |
| 21 | Licences | NZ research is CC BY-SA 3.0 NZ; German and Czech guidebooks are copyrighted; RiverMap/RiverApp data are CC-BY-SA 4.0 per a RiverApp station page (verify the section data too) | known-runs axis decides; store only extents and grades |
| 22 | Reach-weighted metrics | AUC is reach-weighted; long big-river sections dominate (median 45 reaches per river, max 938) | also report river-weighted metrics (median per-river percentile) |
| 23 | Top tail noise | two CV repeats share only 62-66 % of top-1 % reaches (v3 audit) | report OOF percentiles and repeat agreement in audits |

---

## 7. Open questions for the project owner

1. **Positive class per country.** Grade 2+ whitewater only (as NZ)? Are touring grades (ZW A-C, WW I) excluded,
   kept as a separate class, or dropped?
2. **Dam-release, artificial and closed runs.** Positive, held out, or a "regulated" class? Legally closed but
   physically runnable runs: positive or not?
3. **Zero-shot publication.** May an AOA-masked zero-shot map of a country be published as "experimental" before local
   labels exist?
4. **Bias covariates.** Is it acceptable to *train* with road/track distance as an observer-bias covariate and predict
   with it held at a common value (Warton et al. 2013)? It never ranks reaches by access, but it does use access in
   fitting.
5. **One model or many.** One pooled card with per-country quantiles and evaluations, or a card per country (and
   registry layout: `models/<cc>/`?)?
6. **Harmonisation level.** Should NZ v5 itself be rebuilt on harmonised inputs (GLiM-like classes, a global flood
   product) so every country is comparable, at a small NZ cost, or should NZ keep its best national inputs and only
   the transfer model be harmonised?
7. **Flood statistic.** National products (best per country, inconsistent definitions) or one global product
   (consistent, coarse)? This is the single most important input decision.
8. **Paddler panel.** Who reviews candidates in each pilot, how many per round, and how are their answers stored
   (consent, licence)?
9. **Australian domain.** Exclude arid basins (for example by aridity index or flood size), or keep the whole continent
   and accept the imbalance?
10. **x1 in transfer.** Drop the 1 m section features from the transfer recipe (they add +0.0065 style × size in NZ
    CV), or keep them where LiDAR exists?
11. **River-level weighting.** Re-weight positives per river (shifts the model toward creeks), first in NZ?
12. **Discovery thresholds.** Top 1 % of unlisted reaches per country, or an absolute calibrated score threshold
    shared across countries?
13. **Negatives.** Will the owner add labelled not-runnable reaches in NZ (rf-zmy.6), so precision exists before the
    pilots?
14. **Order of pilots.** Czechia and Germany together (shared Bohemian Massif and basins) and Australia separately?

---

## 8. Sources

Accessed 2026-11-29. "Verified" = the citation was confirmed by web search in this session. "From knowledge" =
cited from prior knowledge and not re-checked (UNVERIFIED citation details).

### Repository (NZ baseline)

- `src/river_finder/ml.py` (features `EXTRA` l.359, `ZOO` l.490, `GBM_PARAMS` l.529, `labels` l.547, `make_folds`
  l.579, `run_loro` l.679, `metrics` l.727, `train_card` l.885, `gbm_logits` l.963, `candidate_runs` l.989)
- `src/river_finder/models.py` (`national_table` l.135, `map_section` l.355, `map_sections` l.433, `make_split` l.562,
  `apply_split` l.607, `percentiles` l.692, `_positive_rows` l.704, `baseline_card` l.745, `evaluate` l.843)
- `src/river_finder/scoring.py` (`FEATURES` l.32), `reachtype.py` (`BANKFULL_A` l.48), `context.py`
  (`HARD_ROCKGROUPS` l.24), `maf.py` (envelope l.53), `labels.py` (`parse_grade` l.39), `mlpage.py`,
  `assets/ml_template.html`
- `models/v5.json`, `models/v4.json`, `models/evaluations-1m.json`, `models/evaluations.json`,
  `models/cv-1m/results.json`, `models/cv-1m/explore.json`, `models/splits/guides-v1.json`,
  `models/audits/v5_top_runs.csv`
- `docs/PLAN.md` (Phase 9; Model versions; ML evaluation; v3), `docs/nz1m-finish.md`, `docs/cross-sections-1m.md`,
  `docs/audits/v3-top-runs-2026-11-18.md`, `docs/hydro.md`, `docs/lidar-coverage.md`
- `labels/known_runs.toml`, `labels/guide_research.json`; `.beads/memories.jsonl`; `.beads/issues.jsonl` (rf-zmy.6,
  rf-eeu, rf-lxa.9, rf-8x2, rf-76c, rf-bl3, rf-lxa.4, rf-zmy.10)

### Literature and web (verified)

- Meyer, H. & Pebesma, E. (2021). Predicting into unknown space? Estimating the area of applicability of spatial
  prediction models. *Methods Ecol. Evol.* 12(9): 1620-1633. https://arxiv.org/abs/2005.07939 ; CAST AOA tutorial
  https://search.r-project.org/CRAN/packages/CAST/vignettes/cast04-AOA-tutorial.html
- Meyer, H. & Pebesma, E. (2022). Machine learning-based global maps of ecological variables and the challenge of
  assessing them. *Nat. Commun.* 13. https://www.nature.com/articles/s41467-022-29838-9 (seen in search results;
  details from knowledge)
- Ploton, P. et al. (2020). Spatial validation reveals poor predictive performance of large-scale ecological mapping
  models. *Nat. Commun.* 11: 4540. https://pmc.ncbi.nlm.nih.gov/articles/PMC7486894
- Wadoux, A.M.J.-C., Heuvelink, G.B.M., de Bruin, S. & Brus, D.J. (2021). Spatial cross-validation is not the right
  way to evaluate map accuracy. *Ecol. Model.* 457: 109692. https://alexandrewadoux.github.io/assets/pdf/Wadoux_et_al_2021.pdf
- Roberts, D.R. et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or
  phylogenetic structure. *Ecography* 40(8): 913-929.
  https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf
- Linnenbrink, J., Milà, C., Ludwig, M. & Meyer, H. (2024). kNNDM CV: k-fold nearest-neighbour distance matching
  cross-validation for map accuracy estimation. *Geosci. Model Dev.* 17: 5897-5912.
  https://gmd.copernicus.org/articles/17/5897/2024/ ; CAST NNDM vignette
  https://cran.r-project.org/web/packages/CAST/vignettes/cast03-CV.html
- Ludwig, M., Moreno-Martinez, A., Hölzel, N., Pebesma, E. & Meyer, H. (2023). Assessing and improving the
  transferability of current global spatial prediction models. *Glob. Ecol. Biogeogr.* 32(3): 356-368.
  https://cris.uni-muenster.de/portal/publication/83610634
- Yates, K.L. et al. (2018). Outstanding challenges in the transferability of ecological models. *Trends Ecol. Evol.*
  33(10): 790-802. https://escholarship.org/content/qt4r97d4np/qt4r97d4np.pdf
- Elith, J., Kearney, M. & Phillips, S. (2010). The art of modelling range-shifting species. *Methods Ecol. Evol.* 1:
  330-342 (MESS). https://methodsblog.com/2020/05/20/10th-anniversary-the-art-of-modelling-range-shifting-species/
- Valavi, R., Guillera-Arroita, G., Lahoz-Monfort, J.J. & Elith, J. (2022). Predictive performance of presence-only
  species distribution models: a benchmark study with reproducible code. *Ecol. Monogr.* 92(1): e01486.
  https://doi.org/10.1002/ecm.1486
- Phillips, S.J. et al. (2009). Sample selection bias and presence-only distribution models: implications for
  background and pseudo-absence data. *Ecol. Appl.* 19(1): 181-197.
  https://www.whoi.edu/cms/files/Phillips_EcolApp_2009_53454.pdf
- Warton, D.I., Renner, I.W. & Ramp, D. (2013). Model-based control of observer bias for the analysis of presence-only
  data in ecology. *PLoS ONE* 8(11): e79168. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3832482/
- Bekker, J. & Davis, J. (2020). Learning from positive and unlabeled data: a survey. *Mach. Learn.* 109: 719-760.
  https://arxiv.org/abs/1811.04820
- Sugiyama, M., Krauledat, M. & Müller, K.-R. (2007). Covariate shift adaptation by importance weighted cross
  validation. *JMLR* 8: 985-1005. https://www.jmlr.org/papers/v8/sugiyama07a.html
- Tuia, D., Persello, C. & Bruzzone, L. (2016). Domain adaptation for the classification of remote sensing data: an
  overview of recent advances. *IEEE Geosci. Remote Sens. Mag.* 4(2): 41-57. https://arxiv.org/abs/2104.07778
- Linke, S. et al. (2019). Global hydro-environmental sub-basin and river reach characteristics at high spatial
  resolution (HydroATLAS). *Sci. Data* 6: 283. https://pmc.ncbi.nlm.nih.gov/articles/PMC6901482/
- Ouellet Dallaire, C., Lehner, B., Sayre, R. & Thieme, M. (2019). A multidisciplinary framework to derive global river
  reach classifications at high spatial resolution (GloRiC). *Environ. Res. Lett.* 14: 024003.
  https://iopscience.iop.org/article/10.1088/1748-9326/aad8e9
- Zinke, P., Sandvik, D., Nesheim, I. & Seifert-Dähnn, I. (2018). Comparing three approaches to estimating optimum
  white water kayak flows in Western Norway. *Water* 10(12): 1761. https://doi.org/10.3390/w10121761 ;
  https://niva.brage.unit.no/niva-xmlui/handle/11250/2579444
- Carolli, M. et al. Modelling white-water rafting suitability in a hydropower regulated Alpine River (Noce, Italy).
  https://pubmed.ncbi.nlm.nih.gov/27887836/ (journal details UNVERIFIED)
- Kieffer, S.W. (1985). The 1983 hydraulic jump in Crystal Rapid: implications for river-running and geomorphic
  evolution in the Grand Canyon. *J. Geol.* 93: 385-406. https://pubs.usgs.gov/publication/70013088
- American Whitewater: International Scale of River Difficulty / Safety Code (2024).
  https://americanwhitewater.org/resources/repository/Scale%20of%20River%20Difficulty%20Safety%20Code%202024.pdf ;
  National Whitewater Inventory https://www.americanwhitewater.org/content/Wiki/help:rivers:database
- RiverApp: > 40,000 sites and > 4,000 whitewater sections across Europe, North America, Australia and NZ; a station
  page credits RiverMap data under CC-BY-SA 4.0. https://www.riverapp.net/en ;
  https://www.riverapp.net/station/649acf3d42df6e427f1dc75a

### Literature (from knowledge, not re-verified; UNVERIFIED citation details)

- Elkan, C. & Noto, K. (2008). Learning classifiers from only positive and unlabeled data. *KDD 2008*: 213-220.
- Mordelet, F. & Vert, J.-P. (2014). A bagging SVM to learn from positive and unlabeled examples. *Pattern Recogn.
  Lett.* 37: 201-209.
- Kiryo, R. et al. (2017). Positive-unlabeled learning with non-negative risk estimator. *NeurIPS*.
- Shimodaira, H. (2000). Improving predictive inference under covariate shift by weighting the log-likelihood
  function. *J. Stat. Plan. Inference* 90: 227-244.
- Ben-David, S. et al. (2010). A theory of learning from different domains. *Mach. Learn.* 79: 151-175.
- Ganin, Y. et al. (2016). Domain-adversarial training of neural networks. *JMLR* 17.
- Lipton, Z., Wang, Y.-X. & Smola, A. (2018). Detecting and correcting for label shift with black box predictors.
  *ICML*.
- Niculescu-Mizil, A. & Caruana, R. (2005). Predicting good probabilities with supervised learning. *ICML*.
- Settles, B. (2009). Active learning literature survey. Univ. Wisconsin-Madison CS TR 1648.
- Milà, C., Mateu, J., Pebesma, E. & Meyer, H. (2022). Nearest neighbour distance matching leave-one-out
  cross-validation for map validation. *Methods Ecol. Evol.* 13: 1304-1316.
- Kramer-Schadt, S. et al. (2013). The importance of correcting for sampling bias in MaxEnt species distribution
  models. *Divers. Distrib.* 19: 1366-1379.
- van Proosdij, A.S.J. et al. (2016). Minimum required number of specimen records to develop accurate species
  distribution models. *Ecography* 39: 542-552. Wisz, M.S. et al. (2008). Effects of sample size on the performance of
  species distribution models. *Divers. Distrib.* 14: 763-773.
- Montgomery, D.R. & Buffington, J.M. (1997). Channel-reach morphology in mountain drainage basins. *GSA Bull.* 109:
  596-611.
- Church, M. & Zimmermann, A. (2007). Form and stability of step-pool channels: research progress. *Water Resour. Res.*
  43. Chin, A. & Wohl, E. (2005). Toward a theory for step pools in stream channels. *Prog. Phys. Geogr.* 29.
- Wobus, C. et al. (2006). Tectonics from topography: procedures, promise, and pitfalls. *GSA Spec. Pap.* 398.
- Nanson, G.C. & Croke, J.C. (1992). A genetic classification of floodplains. *Geomorphology* 4: 459-486.
  Magilligan, F.J. (1992). Thresholds and the spatial variability of flood power during extreme floods.
  *Geomorphology* 5. Brookes, A. (1987). The distribution and management of channelized streams in Denmark. *Regul.
  Rivers* 1.
- Belletti, B. et al. (2020). More than one million barriers fragment Europe's rivers. *Nature* 588: 436-441.
- Hartmann, J. & Moosdorf, N. (2012). The new global lithological map database GLiM. *Geochem. Geophys. Geosyst.* 13.
  Chen, Z. et al. (2017). The World Karst Aquifer Mapping project (WOKAM). *Hydrogeol. J.* 25.
- Henderson, R. & Collins, D. (2018). NIWA flood statistics for NZ (REC1) (the MAF in use; `docs/data-sources.md`).
