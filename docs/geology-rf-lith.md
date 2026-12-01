# Cross-country lithology classes (`rf_lith`) for New Zealand

rf-hyg.14, part 1 (2026-11-29). The NZ geology features rebuilt on the class set proposed in
[`new-region/06-geology-channel.md`](new-region/06-geology-channel.md) section 3.2, so that a model trained in NZ
reads the same columns another country can give, and measured with card v5's cross-validation and held-out test.

**Adopted as card v6, 2026-11-29 (owner decision; part 2, [section 8](#8-card-v6-part-2-2026-11-29)).** Recipe
`gbm_xsec_geo2` is in the model zoo, the features are permanent (`ml.EXTRA`, `ml.CATEGORICAL`, `lidarspec.FIELDS`),
`nz1m finish` builds the side table (step `geology`) and trains the card (step `v6`), and v6 is the site's default
model. v5 stays in the registry and on the site's model picker.

**Result: adopt.** The transferable recipe `gbm_xsec_geo2` (v5 with all its NZ-legend geology replaced by `rf_lith`
columns) beats v5 in every CV repeat: style-matched AUC 0.9397 -> 0.9471 (+0.0075), style x size 0.8259 -> 0.8486
(+0.0227), recall in the top 10 % 0.896 -> 0.912. On the 49 held-out test rivers (v5's own seed) style-matched AUC
goes 0.9579 -> 0.9661 and style x size 0.8797 -> 0.9023; leave-one-region-out improves in 11 of 14 regions. Most of
the gain comes from fixing the hardness of the units (`hard_up_s4`); valley-wall bedrock adds a smaller, separate
gain. The old geology adds almost nothing to v5 (removing it costs 0.001 style-matched AUC in CV); the corrected
one adds +0.008.

## 1. Why

The NZ geology inputs of card v5 come from the GNS 1:250k map through NZ-specific vocabularies
([`new-region/countries/new-zealand/06-geology-channel.md`](new-region/countries/new-zealand/06-geology-channel.md)):

- `hard_up` / `bed_hard` read a hand-made word list (`national.HARD_ROCKGROUPS`; `context.py` before rf-ek5) that
  misses semischist, the gneisses, granodiorite, quartzite, chert, argillite and counts every sandstone soft,
  including the indurated basement (Torlesse, Waipapa) sandstone;
- `rockclass` / `rockgroup` are LightGBM categoricals with GNS values that no other country has;
- `karst_bed` / `karst_up` read GNS main-rock words (`ml.KARST_ROCKS`);
- nothing separates unconsolidated cover from rock, and most guide reaches have a valley-fill polygon under their
  midpoint.

## 2. Method

### 2.1 The class table: `config/geology/rf_lith.csv`

The 15 classes of section 3.2 (`U_alluvial`, `U_glacial`, `U_other`, `S_weak`, `S_strong`, `C_carbonate`,
`E_evaporite`, `V_felsic`, `V_mafic`, `P_pyroclastic`, `I_plutonic`, `M_foliated`, `M_massive`, `T_tectonic`,
`X_none`), each with its GLiM first-level code, default intact-strength band (ISRM 1981: 1 < 5 MPa, 2 = 5-25,
3 = 25-50, 4 = 50-100, 5 > 100 MPa; 0 no data), `consolidated` and `karst` flags. This file is the same for every
country.

### 2.2 The NZ lookup: `config/geology/nz_gns.csv`

A decision table over the GNS fields `rockgroup`, `rockclass`, `simplename`, `lithology`, `mainrock` and the
minimum age `absmin_ma`: every unit (polygon) takes the first rule that matches it; empty cells match anything; the
first match column (`rockgroup`) must match the whole value (a regular expression), the others are searched; a
rule's empty output cell takes its class's default. 55 rules cover all 61 rock groups (no unit reaches the
catch-all rule). Age bands: Quaternary < 2.58 Ma, Neogene < 23.03 Ma (ICS 2023). `glim_l1` is set per rule where
the GLiM class is clear (igneous rocks by composition), else the class's. A new country writes its own table over
its own legend fields; `geology.load_lookup` and `geology.classify` are generic.

`river-finder geology lookup` applies it to every unit and writes `data/analysis/geology-rf_lith/lookup_summary.csv`
(per rock group: units, old and new hard share, classes, rules) and `units.csv` (one row per distinct unit
description with its class, for review).

### 2.3 Changes against the proposed 61-group mapping

The proposal (NZ country file, section 5) mapped rock groups only. Reading the units showed that GNS names
unconsolidated deposits with rock words, so the genesis in `simplename` ("... river deposits" against "... sedimentary
rocks") decides first. Changes, with the units affected (of 55,211):

| # | Units | Proposal | Now | Why |
|---|---:|---|---|---|
| 1 | 8,861 | sandstone, mudstone, breccia, conglomerate -> `S_*`; agglomerate -> `V_mafic`; tuff -> `P_pyroclastic` | any group under a GNS *deposit* name -> `U_alluvial` (river, fan, estuary, shoreline, lake), `U_glacial` (glacier), `U_other` (hill slope, lahar, windblown, swamp, human-made); `consolidated = 0`, strength 1 | "sandstone" holds Holocene dune and beach sand (1,893 units), "mudstone" river mud and swamp peat (2,104), "breccia" landslide and scree debris (2,634), "conglomerate" river and fan gravel (2,016), "agglomerate" lahar deposits (211) |
| 2 | 2,110 | sandstone, conglomerate, breccia -> `S_strong`; mudstone, siltstone, alternating beds -> `S_weak` | under "Basement ..." -> `S_strong` 4 | indurated basement terranes (greywacke facies), flagged soft before |
| 3 | 9,137 | sandstone by age, conglomerate and breccia `S_strong`, the fine groups `S_weak` 2 | non-basement sandstone, conglomerate, breccia (5,235): Cretaceous-Paleogene `S_strong` 3, Neogene `S_weak` 2, Pleistocene rocks `S_weak` 1; mudstone, siltstone, shale, alternating beds (3,902): `S_weak` 2, Pleistocene 1 | weakly lithified cover basins |
| 4 | 1,888 | ignimbrite -> `V_felsic` (old flag: all hard) | GNS lithology "pyroclastic rock" (378: Ongatiti, Waiteariki, Mamaku Plateau) -> `V_felsic` 4; "pyroclastic material" (1,510: Kaingaroa, Matahina, Whakamaru, ...; 185 of them interbedded with river deposits) -> `P_pyroclastic` 2 | welded against non- or partly welded, the only welding signal in the fetched fields |
| 5 | 187 | rhyolite, dacite -> `V_felsic` | lithology starting "tephra", "pyroclastic material" or "tuff" -> `P_pyroclastic` 2 | rhyolite pyroclastics, not lava |
| 6 | 98 | metavolcanic -> `V_mafic` (country file) / `M_massive` (main report) | `M_massive` 4 | the two proposals disagreed; metamorphic |
| 7 | 454 | gravel, sand, silt, mud -> `U_alluvial` | the same groups under "sedimentary rocks" (Neogene gravel and sand) -> `S_weak` 1, consolidated | GNS counts them as rock units |
| 8 | 53 | quartzite -> `M_massive` | Neogene "chemical sediment" quartzite (silcrete, Manuherikia Group) -> `S_strong` 5 | not metamorphic |
| 9 | 451 | metasediment -> `S_strong` | `M_foliated` 4 in a schist or gneiss class, else `S_strong` 4 | rock class |
| 10 | 39 | breccia -> `S_strong` | breccia in an extrusive or volcanic class -> `V_mafic` 3 | volcanic breccia |
| 11 | 29 | sandstone, mudstone | in the schist class -> `M_foliated` 4 (20); main rock limestone -> `C_carbonate` 3 (9) | rock class and main rock |
| 12 | 1,327 | limestone, marble -> `C_carbonate` | strength by age: basement limestone and marble 4, Paleogene-Neogene 3, Pleistocene and coquina 2 | |
| 13 | 126 | tuff -> `P_pyroclastic` | Cretaceous-Paleogene tuff 3, else 2 | lithified older tuff |

Against the old `hard_rock` flag, 7,182 units change: 5,302 soft -> strength >= 4 (basement sandstone 1,529,
semischist 1,074, metasediment 449, mudstone 296, greenschist 292, granodiorite 199, orthogneiss 160, argillite 132,
breccia 102, metavolcanic 98, paragneiss 97, quartzite 95, chert 95, ...) and 1,880 hard -> below 4 (non-welded
ignimbrite 1,510, rhyolite pyroclastics 187, Auckland tuff 80, mudstone units whose lithology list names ignimbrite
89, volcanic breccia 14). 29,111 units (53 %) are unconsolidated.

### 2.4 Features per reach: `<root>/geology_rf.parquet`

`river-finder geology features` (~5 min; `nz1m finish` step `geology`) writes a side table keyed by `gid` that
`ml.ml_table` joins to the ML table (`ml.join_geology_rf`, `geology.join`; `ml.enrich(geology=True)` for other frames
of national reaches).

| Feature | Column | Definition |
|---|---|---|
| `hard_up_s4` | `upstream_s4_frac` | catchment share on units with strength >= 4: each reach's local catchment from the 1 m rebuild's 10 m `local_catchment_core.tif` (378 tiles), the map rasterised on the same grid, the local area on strong rock (`local_km2` x local cell share) accumulated down the national network / accumulated `local_km2`; zero-length reaches the merge dropped count for the reach that took them (`merge.json`) |
| `bed_strength` | `bed_strength` | strength band of the unit under the reach midpoint (0 outside the map) |
| `bed_consolidated` | `bed_consolidated` | 1 when the midpoint is on a consolidated unit |
| `rf_lith` (categorical) | `rf_lith` | class at the midpoint |
| `wall_dist_m` | `wall_dist_m` | for a midpoint not on a consolidated unit (cover, water, no data): distance to the boundary of the nearest consolidated unit, capped at 500 m (500 = none); 0 on rock |
| `wall_strength` | `wall_strength` | strength of that unit (0 none); on rock the bed's own |
| `bed_karst`, `karst_up_rf` | `bed_karst`, `upstream_karst_rf_frac` | the lookup's karst flag at the midpoint and its catchment share (as `hard_up_s4`) |
| (not a feature) | `up_lith_1` ... `up_lith_3`, `up_lith_<k>_frac` | the three classes with the largest catchment shares and their shares, the same way (`geology.upstream_classes`; added 2026-11-29 for the river details on the web, `<region>_geo.json`) |

Check of the method: the same accumulation with the old `hard_rock` flag (`upstream_hard10_frac`) reproduces the
tiles' own `upstream_hard_frac` (Pearson 1.000, mean absolute difference 0.0000, p99 0.0003 over the 667,796
domain reaches), and the midpoint join reproduces `bed_hard` on every reach.

Guide reaches (14,698 positive reaches in the domain, held-out sections included) against background (653,097):

| Measure | Guide | Background |
|---|---:|---:|
| `bed_hard` (old flag) | 0.211 | 0.178 |
| bed strength >= 4 | 0.327 | 0.251 |
| `hard_up` (old) mean | 0.350 | 0.297 |
| `hard_up_s4` mean | **0.676** | **0.464** |
| midpoint not on a consolidated unit (cover, water, no data) | 0.602 | 0.564 |
| ... of those, a consolidated unit within 500 m | **0.787** | **0.543** |
| ... median distance to it (when found) | 130 m | 123 m |
| ... it has strength >= 4 (when found) | 0.740 | 0.499 |
| `rf_lith` at the midpoint: `U_alluvial` / `S_strong` / `M_foliated` / `S_weak` | 0.53 / 0.19 / 0.09 / 0.03 | 0.46 / 0.14 / 0.07 / 0.11 |
| wall class (cover, when found): `S_strong` / `M_foliated` / `S_weak` | 0.40 / 0.23 / 0.16 | 0.29 / 0.13 / 0.36 |

The old catchment share separates guide from background by 0.05; the corrected one by 0.21. The new map sends more
of NZ to cover (56 % of domain midpoints against 37 % by rock group alone), because the deposits under rock-word
groups are now counted.

## 3. Experiment

`river-finder geology experiment` (`geology.experiment`) runs, for each recipe, card v5's evaluation unchanged:

- **OOF CV**: `ml.run_cv`, grouped by outlet catchment, 5 folds x 5 repeats, seeds `ml.SEED + r`, the same labels
  (guides-v1 label set: 14,698 positive reaches on 199 rivers, 653,097 background), `GBM_PARAMS`, 30 % background
  sampling. Every recipe sees the same folds, so the gains are paired by repeat. Plus leave-one-region-out
  (`ml.run_loro`).
- **Held-out test**: `ml.train_card` on the training rivers of split `guides-v1` and `models.evaluate` on its 49
  test rivers (4,373 reaches), as card v5. The first of 5 LightGBM seeds is v5's own: recipe (a) reproduces the v5
  booster bit for bit (same SHA-256) and v5's published held-out numbers. No card is saved to the registry.

Recipes (`geology.SPEC_IDS`):

| Id | | Inputs |
|---|---|---|
| `gbm_xsec` | (a) | card v5's recipe: 28 numeric + `rockclass`, `rockgroup` |
| `gbm_xsec_geo2` | (b) | v5 with every NZ-legend geology input replaced: `hard_up` -> `hard_up_s4`, `bed_hard` -> `bed_strength` + `bed_consolidated`, `karst_bed` / `karst_up` -> `bed_karst` / `karst_up_rf`, `rockclass` + `rockgroup` -> `rf_lith`; plus `wall_dist_m`, `wall_strength`; `rock_age` (Ma) kept |
| `gbm_xsec_geo2plus` | (c) | v5 + `hard_up_s4`, `bed_strength`, `bed_consolidated`, `wall_dist_m`, `wall_strength`, `rf_lith` |
| `gbm_xsec_s4` | diagnostic | v5 with only `hard_up` -> `hard_up_s4` |
| `gbm_xsec_wall` | diagnostic | v5 + `wall_dist_m`, `wall_strength` |
| `gbm_xsec_nogeo` | diagnostic | v5 without any geology input |

## 4. Results

Full output: `models/cv-1m/geology-rf_lith.json` (compact) and `data/analysis/geology-rf_lith/` (summary.md,
cv_results.json, heldout.json, oof.npz). Recipe (a) reproduces `models/cv-1m/results.json` for `gbm_xsec` and the
v5 booster (SHA-256) exactly.

### 4.1 OOF CV (5 folds x 5 repeats; mean over repeats, paired gain against (a), repeats better)

| Recipe | AUC | Style-matched | Size-matched | Style x size | Recall@10 % | Recall@5 % |
|---|---|---|---|---|---|---|
| (a) `gbm_xsec` = v5 | 0.9594 | 0.9397 | 0.8239 | 0.8259 | 0.8962 | 0.739 |
| (b) `gbm_xsec_geo2` | 0.9637 (+0.0043, 5/5) | **0.9471 (+0.0075, 5/5)** | 0.8470 (+0.0231, 5/5) | **0.8486 (+0.0227, 5/5)** | 0.9119 (+0.0156, 5/5) | 0.787 |
| (c) `gbm_xsec_geo2plus` | 0.9631 (+0.0037, 5/5) | 0.9459 (+0.0062, 5/5) | 0.8436 (+0.0197, 5/5) | 0.8455 (+0.0196, 5/5) | 0.9107 (+0.0145, 5/5) | 0.777 |
| `gbm_xsec_s4` | 0.9633 (+0.0039, 5/5) | 0.9461 (+0.0064, 5/5) | 0.8425 (+0.0186, 5/5) | 0.8448 (+0.0188, 5/5) | 0.9093 (+0.0131, 5/5) | 0.782 |
| `gbm_xsec_wall` | 0.9614 (+0.0020, 5/5) | 0.9426 (+0.0029, 5/5) | 0.8333 (+0.0094, 5/5) | 0.8345 (+0.0086, 5/5) | 0.9023 (+0.0061, 4/5) | 0.757 |
| `gbm_xsec_nogeo` | 0.9587 (-0.0006, 1/5) | 0.9387 (-0.0009, 2/5) | 0.8261 (+0.0022, 2/5) | 0.8241 (-0.0018, 2/5) | 0.8878 (-0.0084, 1/5) | 0.740 |

The repeat-to-repeat sd of (a) is 0.003 (style) and 0.008 (style x size); the paired gains of (b) are 0.007-0.023
with all 5 repeats better.

### 4.2 Held-out test rivers (split `guides-v1`, 49 rivers, 4,373 reaches)

First value: LightGBM seed `ml.SEED` (v5's: (a) is card v5); in brackets the mean +- sd over 5 seeds.

| Recipe | AUC | Style-matched | Size-matched | Style x size | Recall@10 % |
|---|---|---|---|---|---|
| (a) `gbm_xsec` = v5 | 0.9711 (0.9712 +- 0.0008) | 0.9579 (0.9586 +- 0.0010) | 0.8785 (0.8799 +- 0.0027) | 0.8797 (0.8809 +- 0.0029) | 0.917 (0.918 +- 0.007) |
| (b) `gbm_xsec_geo2` | **0.9758** (0.9750 +- 0.0007) | **0.9661** (0.9650 +- 0.0010) | **0.9015** (0.8997 +- 0.0021) | **0.9023** (0.8993 +- 0.0027) | **0.928** (0.925 +- 0.003) |
| (c) `gbm_xsec_geo2plus` | 0.9744 (0.9742 +- 0.0004) | 0.9638 (0.9642 +- 0.0003) | 0.8971 (0.8976 +- 0.0013) | 0.8969 (0.8981 +- 0.0012) | 0.922 (0.926 +- 0.006) |
| `gbm_xsec_s4` | 0.9753 (0.9753 +- 0.0001) | 0.9649 (0.9651 +- 0.0002) | 0.8970 (0.8981 +- 0.0010) | 0.8977 (0.8989 +- 0.0010) | 0.928 (0.926 +- 0.001) |
| `gbm_xsec_wall` | 0.9715 (0.9726 +- 0.0009) | 0.9588 (0.9606 +- 0.0013) | 0.8824 (0.8872 +- 0.0033) | 0.8815 (0.8874 +- 0.0039) | 0.918 (0.922 +- 0.006) |
| `gbm_xsec_nogeo` | 0.9702 (0.9689 +- 0.0008) | 0.9570 (0.9550 +- 0.0013) | 0.8775 (0.8723 +- 0.0038) | 0.8777 (0.8718 +- 0.0041) | 0.907 (0.903 +- 0.003) |

With (b), 30 of the 49 test rivers rank higher (median style-matched percentile) and 19 lower than with v5; the
largest gains are on the Wairehu Canal (+12.9), Waiari (+12.3), Totara (+10.8) and Pearse (+8.8), the largest
losses on the Inangahua (-6.3), Mangakarengorengo (-3.1), Atiwhakatu and Tutaekuri (-2.9).

### 4.3 Leave one region out (style-matched AUC inside the held-out region)

| Region | Positives | (a) | (b) | (c) | `s4` | `wall` | `nogeo` |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bay of Plenty | 1,247 | 0.916 | 0.926 | 0.918 | 0.937 | 0.934 | 0.921 |
| Canterbury | 3,162 | 0.933 | 0.955 | 0.944 | 0.954 | 0.941 | 0.952 |
| Hawke's Bay | 1,092 | 0.953 | 0.972 | 0.969 | 0.968 | 0.959 | 0.953 |
| Manawatu | 140 | 0.920 | 0.932 | 0.923 | 0.919 | 0.921 | 0.909 |
| Marlborough | 316 | 0.932 | 0.940 | 0.939 | 0.917 | 0.927 | 0.921 |
| Northland | 214 | 0.906 | 0.902 | 0.896 | 0.899 | 0.895 | 0.895 |
| Otago | 1,195 | 0.957 | 0.948 | 0.952 | 0.958 | 0.953 | 0.947 |
| Southland | 585 | 0.933 | 0.938 | 0.940 | 0.939 | 0.932 | 0.929 |
| Taranaki | 234 | 0.967 | 0.950 | 0.959 | 0.957 | 0.969 | 0.957 |
| Tasman | 1,200 | 0.913 | 0.917 | 0.912 | 0.903 | 0.914 | 0.910 |
| Waikato | 478 | 0.917 | 0.929 | 0.934 | 0.937 | 0.926 | 0.935 |
| Wanganui | 1,089 | 0.937 | 0.955 | 0.954 | 0.955 | 0.934 | 0.938 |
| Wellington | 435 | 0.940 | 0.944 | 0.940 | 0.937 | 0.938 | 0.929 |
| West Coast | 3,312 | 0.884 | 0.903 | 0.907 | 0.908 | 0.888 | 0.886 |
| **Mean** | | **0.929** | **0.937** | 0.935 | 0.935 | 0.931 | 0.927 |

(b) is better than v5 in 11 of 14 regions; it loses in Taranaki (-0.017), Otago (-0.009) and Northland (-0.004).

### 4.4 Gain share of the geology inputs (CV mean over 25 fits; held-out mean over 5 seeds)

| Input | (a) v5 | (b) `geo2` | (c) `geo2plus` |
|---|---|---|---|
| `hard_up` | 0.074 / 0.078 (4th) | - | 0.057 / 0.060 |
| `hard_up_s4` | - | **0.094 / 0.100 (2nd, after `maf`)** | 0.084 / 0.089 |
| `bed_hard` | 0.003 / 0.005 | - | 0.002 / 0.003 |
| `bed_strength` | - | 0.003 / 0.011 | 0.001 / 0.004 |
| `bed_consolidated` | - | 0.000 / 0.000 | 0.000 / 0.000 |
| `wall_strength` | - | 0.020 / 0.008 (13th) | 0.018 / 0.007 |
| `wall_dist_m` | - | 0.004 / 0.004 | 0.003 / 0.003 |
| `rockgroup` | 0.037 / 0.036 | - | 0.031 / 0.030 |
| `rockclass` | 0.004 / 0.003 | - | 0.003 / 0.001 |
| `rf_lith` | - | 0.021 / 0.021 | 0.010 / 0.009 |
| `karst_up` / `karst_up_rf` | 0.021 / 0.029 | 0.024 / 0.024 | 0.018 / 0.021 (old) |
| `karst_bed` / `bed_karst` | 0.000 | 0.000 | 0.000 |
| `rock_age` | 0.027 / 0.033 | 0.020 / 0.026 | 0.015 / 0.020 |
| geology total | 0.166 | 0.187 | |

`bed_consolidated` and `bed_karst` carry no gain (the class and the strength already say it). In (c) the old and the
new columns share the gain and the result is below (b): the old ones add nothing once the new ones are there.

### 4.5 Run times (4 cores, 15 GB)

`geology features` 4.4 min (bed and wall of 1.24 M reaches 1 min, the 378 tiles' local catchments 3.4 min).
`geology experiment` 34 min for the six recipes: CV 2 min per recipe, LORO 1 min, held-out 5 seeds 2.5 min; the
process held about 2.4 GB when checked during the CV.

## 5. Recommendation

**Adopt the class set, with recipe (b) `gbm_xsec_geo2` as the basis of the next card.** It is both transferable
(no NZ legend value reaches the model) and better than v5 on every headline metric: CV (5/5 repeats), the held-out
test (every seed) and LORO (mean +0.007, 11 of 14 regions). Prefer (b) to (c): (c) keeps the NZ categoricals and
the old flags and scores lower. The diagnostics show where the gain comes from: the corrected catchment hardness
(`gbm_xsec_s4` alone gets 85 % of the CV style-matched gain) and the valley-wall bedrock (`gbm_xsec_wall`, about
40 % of it on its own); together in (b) they add up to more than either.

What adoption took (part 2, done 2026-11-29; section 8):

1. `geology.FEATURES_RF` moved into `ml.EXTRA` (group `geology_rf`) and `rf_lith` into `ml.CATEGORICAL`,
   `gbm_xsec_geo2` added to `ml.ZOO` (`ml.rf_geology` builds its feature order), the side-table fields declared in
   `lidarspec.FIELDS` (stage `ext`, group geology).
2. `geology features` is the `nz1m finish` step `geology` (after `table`, before `ml`), and `ml.ml_table` /
   `ml.enrich` join `geology_rf.parquet`.
3. Card v6 trained (`nz1m finish` step `v6`, the same as `models train --kind gbm --recipe gbm_xsec_geo2 --name v6`)
   and evaluated, scored for the web and made the default.
4. Open then, done 2026-11-30 ([section 10](#10-small-items-2026-11-30)): drop `bed_consolidated` and `bed_karst`
   (zero gain) in the next recipe, v6 unchanged; hard only from strength 4 on the map's Rock block; `cgi_lith` filled.
   Not done then: the packed `hard` column of the viewer reaches and the 8 m pipeline still read `context.hard_rock`
   (no page shows it). Done 2026-12-01 (rf-ek5): the 8 m pipeline is retired and the packed `hard` is the rf_lith rule
   (strength >= 4, `viewer_nz.bed_strong`; [`nz1m-finish.md`](nz1m-finish.md), "Retired").

Watch: Taranaki and Otago lose a little in LORO. The non-welded ignimbrite rule (strength 2) is the least certain
one and matters in the central North Island, where the ignimbrite is (GNS `descr`, not fetched, may settle it).

## 6. Limits

- Strength is a class default refined by age, induration and welding words; it is intact strength, not
  erodibility (joints and weathering are not in the map). The welding split of ignimbrite rests on one GNS wording
  ("pyroclastic rock" against "pyroclastic material"); `descr` (not fetched) may say more.
- The wall is measured from the reach midpoint to a polygon boundary of a 1:250k map with 250 m positional accuracy;
  a 500 m cap keeps it local. A length-weighted share along the reach (open question NZ2) is not done.
- `cgi_lith` (CGI SimpleLithology URI) is filled since 2026-11-30 from GNS `replith_uri` ([section
  10](#10-small-items-2026-11-30)); `repage_uri` (open question NZ4) is not read.
- The catchment shares need the 1 m rebuild's 10 m local-catchment rasters; the 8 m scan and the reference areas
  would need the same rasters (or a midpoint fallback).

## 7. Files and commands

| Path | What |
|---|---|
| `config/geology/rf_lith.csv` | the class set (all countries) |
| `config/geology/nz_gns.csv` | the GNS per-unit lookup (decision table) |
| `src/river_finder/geology.py` | loader, classification, bed / wall / catchment features, side table, experiment recipes, experiment |
| `src/river_finder/ml.py` | the features (`EXTRA`, group `geology_rf`; `CATEGORICAL` `rf_lith`), recipe `gbm_xsec_geo2` (`ZOO`, `rf_geology`), the join (`join_geology_rf`, `enrich(geology=True)`), `card_metrics` |
| `src/river_finder/nz1mfinish.py` | steps `geology` and `v6` (`train_card_step`) |
| `tests/test_geology.py` | lookup loader and semantics, the NZ fixes, bed and wall, boundary pieces, catchment shares, join, recipes, the ML-table join, card metrics, the finish steps, the registry default |
| `data/nz1m/geology_rf.parquet` | the side table (gitignored) |
| `data/nz1m/analysis/geology-rf_lith/features.json` | the side table's counts and check, from the finish step |
| `models/v6.json`, `models/v6.lgb.txt`, `models/audits/v6_top_runs.csv` | card v6, its booster and audit |
| `data/analysis/geology-rf_lith/` | `features.json`, `lookup_summary.csv`, `units.csv`, `cv_results.json` (full `ml.summarise` output), `heldout.json` (per seed and river), `oof.npz`, `summary.md` |
| `models/cv-1m/geology-rf_lith.json` | compact results (CV, paired gains, LORO, held-out, importances) |

```bash
uv run river-finder geology lookup       # apply the lookup to every GNS unit (seconds)
uv run river-finder geology features     # side table for the live root (~5 min; = nz1m finish --steps geology)
uv run river-finder geology experiment   # CV + LORO + held-out for the six recipes (~35 min)
# part 2: the side table, ML table, CV (zoo + gbm_xsec_geo2), card v6, evaluations, scores, web preview
uv run river-finder nz1m finish --steps geology ml cv v5 v6 evaluate scores web --web-only hydro
uv run river-finder ml audit --model v6  # models/audits/v6_top_runs.csv (the v6 step writes it too)
```

## 8. Card v6 (part 2, 2026-11-29)

Owner decision (2026-11-29): adopt recipe (b) `gbm_xsec_geo2` as **card v6** and make it the site's default
model; v5 stays in the registry and selectable.

### 8.1 What changed

- `ml.py`: the seven features (`hard_up_s4`, `bed_strength`, `bed_consolidated`, `wall_dist_m`, `wall_strength`,
  `bed_karst`, `karst_up_rf`) are in `ml.EXTRA` (group `geology_rf`; `geology.FEATURES_RF` names them) and `rf_lith`
  in `ml.CATEGORICAL`; `gbm_xsec_geo2` is in `ml.ZOO` (`ml.rf_geology(BASE + TERRAIN + XSEC)`, the experiment's exact
  feature order). `ml.ml_table` joins `<root>/geology_rf.parquet` by `gid` (`join_geology_rf`; a cached table without
  the columns is synced), `ml.enrich(geology=True)` does the same for other frames of national reaches (a frame
  without `gid` or a root without the side table raises `KeyError`, as for `x1_*`), and `ml.available` leaves the
  recipe out of a CV where the columns are missing (the 8 m scan). The old geology (`hard_up`, `bed_hard`,
  `rockclass`, `rockgroup`, `karst_*`) stays in the table and in every other recipe. `ml.card_metrics` writes a
  card's held-out test and its recipe's CV into the card (`metrics`); the audit lists the bed `rf_lith`.
- `lidarspec.FIELDS`: the ten side-table columns (`geology.SIDE_COLS`, stage `ext`, group geology), the file
  `geology_rf.parquet` and its consumers (`docs/lidar-extraction-spec.md`).
- `nz1m finish`: step `geology` (needs `table`; `ml` needs it) and step `v6` (needs `cv`; `evaluate` and `scores` need
  it), both in `REQUIRED_FOR_SWITCH`; `v5` and `v6` share `train_card_step` (same split, labels, LightGBM settings and
  seed `ml.SEED`; `--v6-id`, `--v6-recipe`). `evaluate` now rebuilds the ML page, which `cv` builds before the cards
  exist. `models train --kind gbm` also records `metrics`.
- The ML page labels the new features and describes the classes; `geology experiment` no longer registers the features
  itself (`geology.registered` is gone).
- Site default: `models.viewer_models` picks the newest card trained on every section, so v6 (order 7) is the default
  in the registry payload the web app embeds (`RF.models.default`; Map, Top rivers and Models follow it). No page code
  named v5. A visitor who picked a model before keeps it (`localStorage` `rf:model`).

### 8.2 Run (`nz1m finish --steps geology ml cv v5 v6 evaluate scores web --web-only hydro`, 29.2 min)

| step | s | peak GB | result |
|---|---:|---:|---|
| `geology` | 220 | 3.4 | `geology_rf.parquet`, byte-identical to part 1's; old-flag check Pearson 1.000 |
| `ml` | 31 | 4.6 | `ml_table.pkl` 253 columns; 1,197,857 of 1,238,220 reaches on a mapped unit |
| `cv` | 1,228 | 4.1 | zoo + `gbm_xsec_geo2` (5 x 5 folds, LORO): every other recipe's CV, LORO and importance identical to before; `gbm_xsec_geo2` identical to the experiment |
| `v5` | 0 | 1.2 | exists (frozen) |
| `v6` | 82 | 5.6 | `models/v6.json`, `v6.lgb.txt` (1.4 MB): SHA-256 `8dc41556...e9ba`, the experiment's first-seed (`ml.SEED`) booster bit for bit; `models/audits/v6_top_runs.csv` |
| `evaluate` | 120 | 4.8 | `models/evaluations-1m.json` with v6 |
| `scores` | 67 | 4.8 | `viewer_nz/<region>_m_v6.txt` (16 regions, 2.6 MB); the v5 and baseline files unchanged (SHA-256) |
| `web` | 2 | 3.8 | preview `data/nz1m/web/`: registry default `v6`, v5 listed |

### 8.3 v6 against v5

CV (`models/cv-1m/results.json`, 5 folds x 5 repeats, mean) and held-out test (split `guides-v1`, 49 rivers, 4,373
reaches; `models/evaluations-1m.json`, also in `models/v6.json` `metrics`):

| | CV v5 | CV v6 | held-out v5 | held-out v6 | sourced only v5 / v6 (35 rivers) |
|---|---:|---:|---:|---:|---:|
| AUC | 0.9594 | **0.9637** | 0.9711 | **0.9758** | 0.9791 / 0.9849 |
| style-matched | 0.9397 | **0.9471** | 0.9579 | **0.9661** | 0.9660 / 0.9751 |
| size-matched | 0.8239 | **0.8470** | 0.8785 | **0.9015** | 0.9141 / 0.9378 |
| style x size | 0.8259 | **0.8486** | 0.8797 | **0.9023** | 0.9086 / 0.9322 |
| recall top 10 % | 0.896 | **0.912** | 0.917 | **0.928** | 0.945 / 0.962 |
| recall top 5 % | 0.739 | **0.787** | 0.804 | **0.850** | 0.875 / 0.916 |
| LORO style-matched (mean of 14) | 0.929 | **0.937** | | | |

The one-river `reference` split (the Mangakarengorengo, 12 reaches) goes the other way: AUC 0.9938 -> 0.9808,
median percentile 99.7 -> 98.6 (it was among the largest held-out losses in 4.2). Gain importance: `maf` 0.342,
`hard_up_s4` 0.099, `melton` 0.089, `power` 0.078, `plateau` 0.077, `head` 0.052, `rock_age` 0.031, `rf_lith` 0.023,
`karst_up_rf` 0.022, `wall_strength` 0.008.

### 8.4 Audit (`models/audits/v6_top_runs.csv` against `v5_top_runs.csv`)

Top 1 % of unlisted reaches chained into runs (`ml.candidate_runs`): 453 runs (v5 426); the hydro mask (diverted,
reservoir) took 195 top-1 % reaches, 48.2 km (v5 257, 63.4 km), mostly Tongariro, Waitaki and Wheao. Of v5's best 50
rivers, **28 stay** in v6's best 50 (3 more, Grey, Arahura and Pyke, are 51st-60th). Entering: Dart (Otago), Burke,
Wairaurahiri, an unnamed West Coast reach (-42.737, 171.522), Karangarua, Waipara (Canterbury), Taipo, Whataroa, Joe
(West Coast), Joe's (Southland), Koranga, Mokihinui and its South Branch, Moeraki, Waipunga, Takaka, Orari, Mueller,
Poulter, Waiohine, Otoko, Siberia Stream. Leaving: Ngaruroro, Mangakino, Slate, Wairoa (Tasman), Grey, Ngakawau,
Arahura, Rangitata, Godley, Lambert, an unnamed Canterbury reach on till, Waitangi-taona, Rangitaiki, Murchison,
Waiongana, Wairoa (Bay of Plenty), Fox, Waiatoto, Moonlight Creek, Pyke, Boyle, Matakitaki.

| top 50 | v5 | v6 |
|---|---:|---:|
| hydro-regulated runs (diverted and reservoir are masked) | 4 (Waikaretaheke, Waikato, Rangitaiki, Wairoa BoP) | 2 (Waikaretaheke, Waikato) |
| flat (< 2 m/km) | 1 (Waikato, 1.4 m/km, regulated) | 1 (the same) |
| big low-gradient gravel reaches (< 4 m/km, MAF > 500 m³/s; braided candidates) | 8 | 9 (+Taramakau, Karangarua, Whataroa, Mokihinui; -Grey, Arahura, Waiongana) |
| on rivers no guide lists | 9 | 12 |
| out-of-fold percentile below 95 (unstable) | 4 | 1 |
| median run length | 1.8 km | 2.5 km |

No new hydro or flat artefacts appear; the big low-gradient reaches stay at 8-9 of 50, big gravel rivers on both
lists (whether they braid is not in the table: a hand check). v6's unlisted leads are mostly remote West Coast and Southland rivers (Mahitahi, Joe, Te Naihi,
Moeraki, Mueller, Otoko, Joe's), plus the Dart, the Poulter, the Ongarue and Siberia Stream. 35 of the 50 runs have
cover (`U_alluvial`) under the midpoint, as most guide reaches do (section 2.4).

## 9. River details on the web (2026-11-29)

Owner request: "Include the rock type of the river bed and surrounding areas in the river details page." The side
table now also holds the three `rf_lith` classes with the largest catchment shares of each reach (`up_lith_<k>`,
`up_lith_<k>_frac`; `geology.upstream_classes` on per-class counts from the same 10 m local catchments,
`local_counts(..., classes=)`); the other columns are unchanged (the rebuild reproduced them exactly, so v6 is not
affected). `uv run river-finder web data --only geology` (`webdata.write_geology`, ~10 s) packs the bed, the nearest
bedrock and the catchment per viewer reach into `<region>_geo.json` (format in `src/river_finder/web/README.md`), and
the details' **Rock** block (`pages/map/48-geology.js`, `60-detail.js`) words it over the reaches shown, for example
the Buller River, Gowan Bridge to Rait Road Bridge (Tasman):

- River bed: loose river gravel. *Loose cover, not bedrock, along the whole section. GNS unit: Holocene river deposits.*
- Valley walls: very hard granite, 100 m away. *Nearest bedrock to the channel (median distance).*
- Upstream: 56% hard rock. *Catchment above the bottom of the section: greywacke and hard sandstone 23%; granite and
  similar rock 22%; river gravel and sand 18%.*

A section on bedrock (Hokitika River, Nogo Creek to Kakariki Canyon) reads "River bed: hard schist (bedrock)", "Valley
walls: the river runs on bedrock", "Upstream: 90% hard rock"; a mixed one gives the shares ("94% bedrock, 6% loose")
and the nearest bedrock where the bed is loose. From a single reach, the block covers its river and adds a line for the
reach.

The class names and strength words are in one table (`CLASS`, `STRENGTH` in `48-geology.js`): hard means band 4-5
(intact strength 50 MPa or more), as `hard_up_s4`. The block ends with the map's limits (units placed to about 250 m:
small outcrops, a thin gravel cover over bedrock and the actual channel bed can differ) and the GNS credit
(`core/credits.js`).

## 10. Small items (2026-11-30)

The three small items left open in rf-hyg.14, done with rf-lxa.9 ([`step-rule.md`](step-rule.md)).

### 10.1 `cgi_lith` from GNS `replith_uri`

The local layer (`data/nz/geology.gpkg`, hard linked as `data/nz1m/geology.gpkg`) had no `replith_uri`. The GNS
feature service (the layer's own host) serves it: `river-finder geology cgi` (`geology.fetch_cgi`, ~1 min) fetches the
field of all 55,211 units without geometry, matches them to the layer's rows by object id (the order
`national.fetch_geology` wrote them in), checks `mapsymbol`, `simplename` and `lithology` (all 55,211 equal) and
writes the field into the GeoPackage in place (+9 MB). `context.GEOLOGY_FIELDS` now names it, so a new fetch carries
it. `geology.nz_units` reads it as `cgi_lith` (the full URI; `geology.cgi_term` gives the term), the lookup audit
lists it, and the side table `geology_rf.parquet` carries the bed unit's `cgi_lith` (not a model input; `SIDE_COLS`
unchanged; the side table's other 22 columns came out identical in the rebuild). 77 CGI terms; the most common:
`clastic_sediment` 17,331 units, `sediment` 6,848, `clastic_sedimentary_rock` 6,024, `sedimentary_rock` 5,047,
`breccia` 2,642, `schist` 2,175, `diamicton` 1,882, `rock` 1,621. Per reach midpoint (1,238,220 reaches):
`clastic_sediment` 366,042, `sediment` 174,224, `clastic_sedimentary_rock` 160,661, `sedimentary_rock` 119,953, `rock`
70,360, `schist` 62,766; 40,353 off the map (""). GNS gives broad terms for most units (`rock`, `sediment`, `sedimentary_rock`), so `rf_lith` stays the class
set; `cgi_lith` is the bridge to other countries' CGI-coded maps.

### 10.2 The Rock block says "hard" only from strength 4

`pages/map/48-geology.js`: the bed and wall words come from the strength band, and "hard" / "very hard" only where the
band is the file's `strong` (4: 50 MPa or more), as `hard_up_s4` and the model (`isHard`, `strengthWord`). Band 3,
called "medium-hard" before, is now "medium-strength", so no bed under 50 MPa reads as hard. Where a stretch's bed
mixes rock and cover, or hard and softer rock, the River bed note gives the hard share ("Hard bedrock (50 MPa or more)
along 25% of the stretch"; "None of the bedrock is hard (all under 50 MPa)"). `<region>_geo.json` already carries the
band and `strong`, so `webdata.write_geology` is unchanged. Tests: `test_rock_block_calls_a_bed_hard_only_from_strength_4`
and the updated `test_rock_block_reads_the_geology_file` (`tests/test_webapp.py`).

### 10.3 `bed_consolidated` and `bed_karst` dropped from the next recipe

v6 is unchanged. The v7 candidate (`gbm_xsec_geo3`) is v6's recipe without the two inputs plus the spread-drop
features; the drop alone is the diagnostic `gbm_xsec_geo2t` ([`step-rule.md`](step-rule.md) section 5, the same CV,
LORO and held-out test as v6). The drop is neutral: CV +0.0002 AUC and style-matched AUC (4 of 5 repeats better),
held-out (v6's seed) AUC 0.9754 / 0.9758 and style-matched 0.9657 / 0.9661 but size-matched 0.9028 / 0.9015, recall
top 10 % 0.928 / 0.928, LORO style-matched mean 0.9355 / 0.9366. The candidate with the spread drops did not beat v6
either, so **v6 stays the default**; a next card can drop the two inputs without loss.

