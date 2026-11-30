# Spread drops: a second step rule for falls the 1 m DEM smears (rf-lxa.9)

2026-11-30. The 1 m tile job finds bed steps with one rule (`lidarpipe.profile_steps`: at least 1 m in a 4 m window,
1 m more than the 100 m gradient predicts). It misses falls whose face the profile spreads over tens of metres:
**Tutea Falls** (7 m, Kaituna) is a 5.2 m drop over about 35 m in the stored profile, never more than 0.8 m in any
4 m. This page adds a second rule for such drops, tunes it on the **stored** 1 m profiles of the national rebuild
(`tiles/<t>/profiles.arrow`; no second read of the DEM, decision 10 of
[`lidar-extraction-spec.md`](lidar-extraction-spec.md)), scores both rules against mapped falls, writes the new
per-reach fields and tests them in a v7 candidate card.

Code: `lidarpipe.spread_drops`, `spread_new`, `reach_spread` (the rule), `src/river_finder/steprule.py` (the national
pass, the evaluation, the sweep and the v7 experiment), `nz1mfinish.step_spread` (finish step `spread`), `ml.py`
(the join and features). Tests: `tests/test_lidarpipe.py` (synthetic profiles), `tests/test_steprule.py` (a synthetic
tile end to end, the join, the finish step, the adoption rule).

**Result.** The rule finds Tutea Falls and McLaren Falls, which the step rule misses, adds 54 of the 1,646 OSM
waterfalls on the network to the ones found within 20 m (73.4 % -> 76.7 %) at a chance level less than half the step
rule's, and its fields are in the national tables. **The v7 candidate (v6's recipe without the two zero-gain geology
inputs, plus the spread-drop features) does not beat v6** on the held-out test (it loses AUC, style-matched and
size-matched AUC, wins recall in the top 10 % by 0.001), nor in most CV repeats (2 of 5) or regions (5 of 14): **v6
stays the site default and no v7 card is registered** ([section 5](#5-v7-candidate)). The fields stay for the map
and later models.

## 1. The rule

`lidarpipe.spread_drops(z, w)` on the running minimum of a link's profile (stations every 1 m), with
`lidarpipe.SPREAD`:

1. Every window of 20 to 50 m (every 5 m) that drops at least **3 m** is a candidate if its drop is at least **3
   times** what the background gradient predicts. The background is the gradient over **200 m** centred on the
   window, with the window's own drop left out, so a fall does not raise its own baseline.
2. Each start station keeps its window of largest excess (drop minus the background drop). Windows are then taken
   greedily by excess, without overlap: one drop per fall, and a long cascade becomes several drops.
3. The drop's extent is the stretch holding the central 90 % of its window's drop; its position is the middle of
   that extent; its height is the window's drop.
4. Kind as for steps: `coarse` where a station is not on 1 m data, `riser` where both 10 m above and below are mostly
   hydro-flattened water, `planar` where the window is mostly flattened or planar water, else `bed`.

`spread_new` marks a spread drop as **new** when the step rule's bed steps inside its extent hold less than half of
its height: the drops the step rule does not already see. An evenly steep channel has no spread drop (the background
equals the window), and a gentle creek with a 2.5 m ramp has none (under 3 m).

Per reach (`lidarpipe.reach_spread`; the drop goes to the reach holding its middle):

| field | meaning |
|---|---|
| `spread_n` | bed spread drops that are new (the step rule misses them) |
| `spread_max_m` | the tallest of them, m (0 none) |
| `falls3_n` | drops of 3 m or more of either rule: bed steps of 3 m or more plus the new spread drops (waterfall candidates) |
| `falls3_max_m` | the tallest of them, m (0 none) |

The step rule and its fields (`steps_n`, `step_max_m`, `drops_n`, `falls1m_n`, ...) are unchanged.

## 2. The national pass on the stored profiles

`river-finder steprule build` (= `nz1m finish --steps spread`; 2 min, 3 processes under 1 GB each) decodes each tile's
`profiles.arrow`, chains its core reaches per link (consecutive reaches of one link where each drains into the next;
a link that leaves the core is cut there), runs both rules per chain and places each drop on the stored reach line
(`steprule.station_xy`: the stations are every metre of 20 m-smoothed distance, so the line is densified, smoothed the
same way and scaled to the reach length). Checks: the step rule run on the stored profiles gives back the tile job's
`steps.arrow` (steps found again against stored: q25y32 2,451 / 2,455, q24y33 2,162 / 2,169, q11y15 13,706 / 13,691;
99.7 % of them within 3 m of a stored step; the profiles are stored to 1 cm), and the positions are a median 2.2 m
(p99 5.5 m) from the tile job's own step positions.

Outputs in the national root (`data/nz1m/`): `spread.arrow` (137,237 spread drops, every kind; `steprule.SPREAD_STORE`,
3.2 MB), `falls1m.parquet` (1,239,676 reaches: every core reach with a stored profile, 1,456 of them the zero-length
reaches the merge dropped, which no national table holds; 6.7 MB) and `analysis/steprule/summary.json`. 125,992 drops are bed
drops and **42,729 of them are new**; 40,974 reaches have a new spread drop and 155,804 a drop of 3 m or more of
either rule. The heights of the new ones: median 4.3 m, 90 % under 8.4 m; their background gradient median 27.5 m/km.
About half of them (20,348) take the longest window (50 m): steep stretches that go on for longer than a fall.

## 3. Scores

Points: the OSM waterfalls of `waterfalls.gpkg` (2,094; 1,646 within 30 m of a reach line), the OSM rapids (252; 229
on the network) and the guide markers with a place (the rapid, waterfall and portage markers of
`labels/guide_research.json` and the spots of `labels/not_runnable.toml`; 11). A point is **found** when a drop's
extent is within **20 m** (the rf-lxa.6 measure; it uses the drop's extent, not only its middle, so a step rule count
can be one higher than in [`nz1m-tile-job.md`](nz1m-tile-job.md)). **Chance**: the share of random points along the
channels (one per km, 336,353) with a drop within 20 m: what a rule "finds" by its density alone.

### 3.1 National

| | step rule | spread rule | either |
|---|---:|---:|---:|
| OSM waterfalls found (of 1,646 on the network) | 1,208 (73.4 %) | 970 (58.9 %) | **1,262 (76.7 %)** |
| ... within 40 m | 1,422 (86.4 %) | 1,145 (69.6 %) | 1,452 (88.2 %) |
| OSM rapids found (of 229) | 18 (7.9 %) | 16 (7.0 %) | 24 (10.5 %) |
| guide markers and no-go spots found (of 11) | 5 | 4 | 5 |
| chance (random channel points) | 8.9 % | 3.4 % | 10.2 % |
| bed drops per km | 2.41 | 0.41 (0.14 new) | |

Of the 438 falls the step rule misses, the spread rule finds 54 (12 %); a random channel point the step rule does not
cover gets a spread drop within 20 m 1.4 % of the time, so the gain is about 9 times chance. The new drops alone
(not held by a step) find 22 falls at a chance level of 1.1 %: most of the 54 are falls where a step lies a little
too far from the mapped point and the longer extent of the spread drop reaches it. The missed falls are mostly far
from the line (OSM places falls from Topo50 to tens of metres), off the LiDAR, or on side streams below 0.5 km2.

**False-positive proxies.** Bed drops per km by the 200 m background gradient around the drop (channel km per class:
76,621 / 87,536 / 55,634 / 35,979 / 48,845):

| background gradient | < 5 m/km | 5-20 | 20-50 | 50-100 | >= 100 m/km |
|---|---:|---:|---:|---:|---:|
| step rule | 0.082 | 0.257 | 1.058 | 3.001 | 11.02 |
| spread rule | 0.065 | 0.252 | 0.812 | 0.840 | 0.483 |

A 3 m drop in channel otherwise flatter than 5 m/km is mostly a weir, a dam, a culvert or a survey seam, not a fall:
the spread rule makes fewer of those than the step rule (0.065 per km, 5,000 nationally). On water: 19 risers and
126 planar drops (0.11 % of the drops; the step rule 0.10 %); 11,100 drops (8 %) touch the 8 m fallback (`coarse`, not
counted as bed). The step rule's steps are dense in steep channels (11 per km above 100 m/km), where the spread rule
adds little (0.48 per km).

### 3.2 The three test tiles (OSM waterfalls in the core)

| tile | falls | on the network | step rule | spread rule | either | chance step / spread |
|---|---:|---:|---:|---:|---:|---:|
| `q11y15` (West Coast) | 15 | 11 | 10 | 7 | 10 | 38.8 % / 6.2 % |
| `q24y33` (Kaimai) | 15 | 15 | 10 | 9 | **11** | 4.9 % / 5.0 % |
| `q25y32` (Rotorua, Kaituna) | 10 | 9 | 4 | 3 | 4 | 8.1 % / 6.8 % |

- **McLaren Falls** (q24y33): the step rule's nearest step is 29.5 m away; a new spread drop is 7.2 m from it.
- **Tutea Falls** (q25y32): **found**, as a new 5.15 m spread drop over 35 m (background 7 m/km, 4.9 m above it), on
  the reach above the mapped point (gid 13225001569); the step rule's nearest step is 257 m away. Its extent ends
  **31 m** from the OSM node, so it does not count at 20 m (it does at 40 m). The node sits at the foot of the falls;
  the raw profile shows the lip there, but the 2 m line passes beside the plunge pool for ~40 m before it, and the
  running minimum takes the pool's level early, so the profile's drop lies 25-40 m upstream.
- Ōkere Falls (233 m) and the unnamed Kaituna falls are on hydro-flattened treads the survey levelled: no rule sees
  them. In q11y15 a random channel point has a step within 20 m 39 % of the time (12.8-18.7 steps per km): there a
  hit says little.

### 3.3 Tuning (`steprule sweep`, `data/nz1m/analysis/steprule/sweep.json`)

Every setting nationally (1,646 OSM waterfalls on the network, 20 m):

| setting | new bed drops per km | found alone | either | gain over the step rule | chance alone / either | bed per km, background < 5 m/km |
|---|---:|---:|---:|---:|---:|---:|
| **3 m, 3 x, 20-50 m (chosen)** | 0.140 | 970 | 1,262 | +54 | 3.4 % / 10.2 % | 0.065 |
| 3 m, 2 x | 0.439 | 1,126 | 1,278 | +70 | 7.5 % / 12.4 % | 0.065 |
| 2 m, 3 x | 0.267 | 982 | 1,266 | +58 | 4.8 % / 11.3 % | 0.144 |
| 3 m, 3 x, 20-80 m | 0.215 | 1,033 | 1,288 | +80 | 4.8 % / 11.4 % | 0.134 |
| 4 m, 3 x | 0.082 | 961 | 1,259 | +51 | 2.6 % / 9.7 % | 0.037 |
| 3 m, 5 x | 0.045 | 733 | 1,246 | +38 | 1.5 % / 9.4 % | 0.065 |

The gain per point of added chance (gain in found share / added chance of "either") is 2.6 for the chosen setting,
1.2-2.0 for the looser ones and 3.7-4.7 for the stricter ones, which find fewer falls. 3 m and 3 times keeps the
rule's own chance level at less than half the step rule's and finds both test falls; the background window of 400 m
instead of 200 m changes little (a scratch run: 1,001 found alone, 1,260 either). 2 m finds more mapped rapids (39 of
229 with either rule against 24) but doubles the drops in flat channel.

## 4. Fields in the national tables

As the step fields flow, but from a side table, because the tile outputs and `reaches.parquet` predate the rule:
the four fields are declared in `lidarspec.FIELDS` under a new stage **`store`** (after the pass, from the stored raw
data, no DEM), `falls1m.parquet` and `spread.arrow` in `lidarspec.NATIONAL_FILES`; the finish step `spread` builds them
(`ml` now needs it), and `ml.ml_table` joins them by `gid` (`ml.join_spread`, `sync_spread` for a cached table,
`ml.enrich(steps=True)` for other frames). A reach without a stored profile reads 0. ML features (group `steps1m`,
`ml.STEPS1M`): `spread_n` (log count), `spread_max` (m), `falls3` (log count), `falls3_max` (m); `ml.STEPS1M_OLD` adds
the step rule's own `steps1m` (log `steps_n`) and `step_max` for diagnostics. A future tile job can keep the rule as
it is: it needs only the stored profiles.

## 5. v7 candidate

`river-finder steprule experiment` (`steprule.experiment`, 17 min) runs card v6's evaluation unchanged on four
recipes: grouped 5-fold OOF CV x 5 repeats (seeds `ml.SEED + r`, the same folds, labels and LightGBM settings: 14,698
positive reaches on 199 rivers, 653,097 background), leave-one-region-out, and the held-out test of split `guides-v1`
(49 test rivers, 4,373 reaches) with 5 LightGBM seeds, the first the cards' own. Recipe (a) gives back card v6 bit for
bit (the same booster SHA-256) and v6's published numbers. Nothing goes to the registry. Output:
`models/cv-1m/steprule.json` (compact, with the verdict) and `data/analysis/steprule/` (`cv_results.json`,
`heldout.json`, `oof.npz`).

| recipe | inputs |
|---|---|
| (a) `gbm_xsec_geo2` = v6 | 31 numeric + `rf_lith` |
| `gbm_xsec_geo2t` | (a) without `bed_consolidated`, `bed_karst` (zero gain in v6; rf-hyg.14) |
| (b) **`gbm_xsec_geo3`, the v7 candidate** | `gbm_xsec_geo2t` + `spread_n`, `spread_max`, `falls3`, `falls3_max` |
| `gbm_xsec_geo3s` (diagnostic) | (b) + the step rule's own `steps1m` (log `steps_n`), `step_max` |

**Adoption rule** (`steprule.decide`): the candidate must beat v6 on every headline metric (AUC, style-matched AUC,
size-matched AUC, recall in the top 10 %) on the held-out test (the card's seed) and in the CV mean, and be better in
most CV repeats (style-matched AUC) and most LORO regions.

### 5.1 Held-out test (49 rivers; first seed = the card's, in brackets mean +- sd of 5 seeds)

| recipe | AUC | style-matched | size-matched | style x size | recall top 10 % | recall top 5 % |
|---|---|---|---|---|---|---|
| (a) v6 | **0.9758** (0.9750 +- 0.0007) | **0.9661** (0.9650 +- 0.0010) | 0.9015 (0.8997 +- 0.0021) | 0.9023 (0.8993) | 0.928 (0.925 +- 0.003) | 0.850 (0.844) |
| `geo2t` | 0.9754 (0.9757 +- 0.0004) | 0.9657 (0.9661 +- 0.0004) | **0.9028** (0.9032 +- 0.0012) | **0.9029** (0.9030) | 0.928 (0.927 +- 0.004) | **0.853** (0.850) |
| (b) v7 candidate | 0.9755 (0.9757 +- 0.0003) | 0.9657 (0.9658 +- 0.0004) | 0.9007 (0.9013 +- 0.0012) | 0.9003 (0.9011) | 0.929 (0.928 +- 0.002) | 0.847 (0.847) |
| `geo3s` | 0.9757 (0.9755 +- 0.0007) | 0.9657 (0.9659 +- 0.0010) | 0.9016 (0.9017 +- 0.0024) | 0.9013 (0.9015) | **0.930** (0.926 +- 0.003) | 0.844 (0.843) |

### 5.2 OOF CV (5 folds x 5 repeats; mean, paired gain against v6, repeats better) and LORO

| recipe | AUC | style-matched | size-matched | style x size | recall top 10 % | LORO style-matched (mean of 14) |
|---|---|---|---|---|---|---|
| (a) v6 | 0.9637 | 0.9471 | 0.8470 | 0.8486 | 0.9119 | **0.9366** |
| `geo2t` | 0.9639 (+0.0002, 4/5) | 0.9473 (+0.0002, 4/5) | 0.8473 (+0.0003, 3/5) | 0.8492 (+0.0006, 4/5) | 0.9123 (+0.0004, 2/5) | 0.9355 |
| (b) v7 candidate | 0.9638 (+0.0000, 2/5) | 0.9472 (+0.0001, 2/5) | 0.8467 (-0.0003, 2/5) | 0.8485 (-0.0000, 2/5) | 0.9112 (-0.0007, 2/5) | 0.9351 (better in 5 of 14) |
| `geo3s` | 0.9637 (-0.0000, 2/5) | 0.9472 (+0.0000, 2/5) | 0.8460 (-0.0010, 2/5) | 0.8484 (-0.0002, 2/5) | 0.9122 (+0.0003, 3/5) | 0.9374 |

The candidate is better than v6 in Hawke's Bay, Otago, Taranaki, Wanganui and the West Coast and worse in the other
nine regions (Marlborough -0.008, Northland -0.007, Waikato -0.006, Bay of Plenty -0.005). Gain share of the step
features (CV, 25 fits): `spread_n` 0.0000, `spread_max` 0.0001, `falls3` 0.0001, `falls3_max` 0.0001 (held-out the
same); the step rule's own in the diagnostic: `steps1m` 0.0001, `step_max` 0.0003. Against these, `maf` holds 0.36.

### 5.3 Decision: v6 stays, no v7

`decide`: held-out AUC 0.9755 < 0.9758, style-matched 0.9657 < 0.9661, size-matched 0.9007 < 0.9015, recall top 10 %
0.929 > 0.928; CV better in 2 of 5 repeats, LORO in 5 of 14 regions: **not adopted**. Every difference is inside the
seed-to-seed spread of one recipe (sd 0.0003-0.0024), and the drop features carry about 0.01 % of the gain: the
guides label whole sections, and the reach-scale steepness that marks falls and steps is already in v6 (steepest 50
m, k_sn, the drop concentration and the bed roughness of the 1 m profile, the section walls). A fall of 3 m or more is
on 13 % of reaches (spread drops alone on 3 %), in run and non-run alike. The geology tidy-up alone (`geo2t`) is
neutral: a little better in CV (4 of 5 repeats, +0.0002), mixed on the held-out seed, worse in LORO (-0.0011); v6
keeps the two inputs so it stays reproducible.

v6 is untouched (card, booster, score files). The spread-drop features stay in `ml.EXTRA` (group `steps1m`) and on the
ML page (explore), not in a zoo recipe. A later card could try them with a label that sees the drop itself (portage and
rapid points rather than whole sections).

## 6. Reproduce

```bash
uv run river-finder steprule build        # = nz1m finish --steps spread: spread.arrow, falls1m.parquet, summary (~2 min)
uv run river-finder steprule sweep        # the tuning table (~4 min)
uv run river-finder steprule experiment   # v6, v6 tidy, v7 candidate, diagnostic: CV, LORO, held-out (~17 min)
uv run pytest -q tests/test_lidarpipe.py tests/test_steprule.py
```
