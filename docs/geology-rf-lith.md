# Cross-country lithology classes (`rf_lith`) for New Zealand

rf-hyg.14, part 1 (2026-11-29). The NZ geology features rebuilt on the class set proposed in
[`new-region/06-geology-channel.md`](new-region/06-geology-channel.md) section 3.2, so that a model trained in NZ
reads the same columns another country can give, and measured with card v5's cross-validation and held-out test.
Nothing published changed: card v5, the site data, `config/national.toml` and the ML page are as they were.

%%RESULTS_SUMMARY%%

## 1. Why

The NZ geology inputs of card v5 come from the GNS 1:250k map through NZ-specific vocabularies
([`new-region/countries/new-zealand/06-geology-channel.md`](new-region/countries/new-zealand/06-geology-channel.md)):

- `hard_up` / `bed_hard` read a hand-made word list (`context.HARD_ROCKGROUPS`) that misses semischist, the
  gneisses, granodiorite, quartzite, chert, argillite and counts every sandstone soft, including the indurated
  basement (Torlesse, Waipapa) sandstone;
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

`river-finder geology features` (~5 min, < 3 GB) writes a side table keyed by `gid` that the experiment joins to
the ML table (`geology.join`); `ml_table.pkl` and every other input stay as they were.

| Feature | Column | Definition |
|---|---|---|
| `hard_up_s4` | `upstream_s4_frac` | catchment share on units with strength >= 4: each reach's local catchment from the 1 m rebuild's 10 m `local_catchment_core.tif` (378 tiles), the map rasterised on the same grid, the local area on strong rock (`local_km2` x local cell share) accumulated down the national network / accumulated `local_km2`; zero-length reaches the merge dropped count for the reach that took them (`merge.json`) |
| `bed_strength` | `bed_strength` | strength band of the unit under the reach midpoint (0 outside the map) |
| `bed_consolidated` | `bed_consolidated` | 1 when the midpoint is on a consolidated unit |
| `rf_lith` (categorical) | `rf_lith` | class at the midpoint |
| `wall_dist_m` | `wall_dist_m` | for a midpoint not on a consolidated unit (cover, water, no data): distance to the boundary of the nearest consolidated unit, capped at 500 m (500 = none); 0 on rock |
| `wall_strength` | `wall_strength` | strength of that unit (0 none); on rock the bed's own |
| `bed_karst`, `karst_up_rf` | `bed_karst`, `upstream_karst_rf_frac` | the lookup's karst flag at the midpoint and its catchment share (as `hard_up_s4`) |

Check of the method: the same accumulation with the old `hard_rock` flag (`upstream_hard10_frac`) reproduces the
tiles' own `upstream_hard_frac` (Pearson 1.000, mean absolute difference 0.0000, p99 0.0003 over the 667,796
domain reaches), and the midpoint join reproduces `bed_hard` on every reach.

%%STATS%%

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

%%RESULTS%%

## 5. Recommendation

%%RECOMMENDATION%%

## 6. Limits

- Strength is a class default refined by age, induration and welding words; it is intact strength, not
  erodibility (joints and weathering are not in the map). The welding split of ignimbrite rests on one GNS wording
  ("pyroclastic rock" against "pyroclastic material"); `descr` (not fetched) may say more.
- The wall is measured from the reach midpoint to a polygon boundary of a 1:250k map with 250 m positional accuracy;
  a 500 m cap keeps it local. A length-weighted share along the reach (open question NZ2) is not done.
- `cgi_lith` (CGI SimpleLithology URI) is not filled: it needs `replith_uri` in `context.GEOLOGY_FIELDS` and a new
  GNS fetch (open question NZ4).
- The catchment shares need the 1 m rebuild's 10 m local-catchment rasters; the 8 m scan and the reference areas
  would need the same rasters (or a midpoint fallback).

## 7. Files and commands

| Path | What |
|---|---|
| `config/geology/rf_lith.csv` | the class set (all countries) |
| `config/geology/nz_gns.csv` | the GNS per-unit lookup (decision table) |
| `src/river_finder/geology.py` | loader, classification, bed / wall / catchment features, side table, recipes, experiment |
| `tests/test_geology.py` | lookup loader and semantics, the NZ fixes, bed and wall, boundary pieces, catchment shares, join, recipes |
| `data/nz1m/geology_rf.parquet` | the side table (gitignored) |
| `data/analysis/geology-rf_lith/` | `features.json`, `lookup_summary.csv`, `units.csv`, `cv_results.json` (full `ml.summarise` output), `heldout.json` (per seed and river), `oof.npz`, `summary.md` |
| `models/cv-1m/geology-rf_lith.json` | compact results (CV, paired gains, LORO, held-out, importances) |

```bash
uv run river-finder geology lookup       # apply the lookup to every GNS unit (seconds)
uv run river-finder geology features     # side table for the live root (~5 min)
uv run river-finder geology experiment   # CV + LORO + held-out for the six recipes (~40 min, < 6 GB)
```
