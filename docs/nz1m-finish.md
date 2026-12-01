# After the national 1 m merge: rebuild everything downstream, then switch (rf-lxa.8)

The tile job ([`nz1m-tile-job.md`](nz1m-tile-job.md)) and the merge ([`nz1m-merge.md`](nz1m-merge.md)) give
`network.parquet`, `reaches.parquet`, `x1.arrow`, `steps.arrow`, `lakes.gpkg` and `merge.json` in `data/nz1m/`.
Everything the site reads is still built from the 8 m scan in `data/nz/`. This page is the step from one to the
other: one resumable command that rebuilds every consumer into `data/nz1m/`, and one command that points the code
at it. Code: `src/river_finder/nz1mfinish.py` (steps, state, switch), `nz1mjoin.py` (joins), `nz1mcompare.py`
(section audit). Tests: `tests/test_nz1mfinish.py`.

```bash
uv run river-finder nz1m finish                     # every step not done yet, into data/nz1m (~3-4 h, < 8 GB)
uv run river-finder nz1m status                     # what is done, how long it took, peak memory
uv run river-finder nz1m finish --steps cv v5       # run these steps again (later steps that need them are reset)
uv run river-finder nz1m switch                     # config/national.toml -> data/nz1m (refused until the site
                                                    # steps are done); --back returns to data/nz
```

Options: `--root` (default `data/nz1m`), `--merge DIR` and `--tiles-dir DIR` (link a merge and its tiles from
elsewhere into the root), `--inputs` (national layers, default `data/nz`), `--models-dir` (model registry, default
`models/`), `--ref8m` (the 8 m scan for the section audit, default `data/nz`), `--repeats` and `--cv-models` (CV),
`--v5-id`, `--v5-recipe` (default `gbm_xsec`), `--v6-id`, `--v6-recipe` (default `gbm_xsec_geo2`),
`--web-only` (some web data steps), `--force` (re-run done steps).

## How the code chooses the data

- `national.nz_dir()` is the national root. It comes from `$RIVER_FINDER_NZ`, else `config/national.toml`
  (`[data] root`, `data/nz` today), else `data/nz`. Every national command reads and writes there: nz score,
  models, ml, external, hydro, lidar coverage, rain (`config/rainfall.toml` no longer sets `nz_data`), nz viewer,
  web data.
- `national.is_1m()` is true when the root holds `network.parquet`. The consumers branch on it (below).
- Viewer data: `data/viewer_nz` for `data/nz`, `<root>/viewer_nz` for any other root (`national.viewer_dir`), so a
  1 m build never writes over the live site's files.
- The finish runs every step with `nz_dir()` set to the root (`national.using_root`). Nothing it does touches
  `data/nz/`, `data/viewer_nz/`, `data/web/` or `data/analysis/lidar/`. It reads `data/nz/` (input layers, hard
  linked into the root by the `inputs` step) and `data/analysis/lidar/lidar_coverage.gpkg` (survey footprints).
- Model cards have a build (`data`: `"8m"` for v1-v4 and every older card, `"1m"`). Only the current build's cards
  are scored, evaluated and offered on the map; the others are listed as `archived` in the registry with their own
  results (`models/evaluations.json` for 8 m, `models/evaluations-1m.json` for 1 m; CV in `models/cv/` and
  `models/cv-1m/`).

## Steps

In the order of [`lidar-extraction-spec.md`](lidar-extraction-spec.md) ("Rebuild order after the pass"), except that
the viewer comes before `external attach` (which writes its viewer files) and the ML steps, and after `geology` (the
packed hard bed, rf-ek5). A step that is done is
skipped; a step that runs again resets the steps that need it.

| step | needs | what it writes (in the root) | sample s / peak GB | country (estimate) |
|---|---|---|---:|---|
| `inputs` | | hard links to `rec2`, `flood`, `geology`, `access` (copies of the small layers and caches: `councils`, `large_catchments`, `waterfalls`, `gauges.json`, `linz/`, `aerial/`, `s2tiles/`, `rain/gauges`, `rain/scaling`, `rain/cache`); with `--merge` / `--tiles-dir` the merge files and tile links; checks every tile of `merge.json` is done | 1.2 / 0.2 | < 1 min |
| `joins` | inputs | `joins.parquet`: `bed_hard`, `bed_rock`, `river_linz`, `linz_dist_m`, `linz_section_id`, `river` (REC2, else LINZ), `lidar_survey`, `lidar_year(_start)`, `sinuosity` | 5.7 / 0.4 | 6-15 min, < 1 GB (one tile at a time) |
| `score` | joins | `regions/<slug>/segments_scored.gpkg` (every tile, merge and join field), `runs.geojson`, `candidates.csv`, `model.json` | 2.1 / 0.5 | 10-20 min, 5-7 GB |
| `table` | score | `segments_table.pkl` with `models.FIELDS_1M` (58 more columns) | 0.5 / 0.5 | 2-4 min, 2-3 GB |
| `geology` | table | `geology_rf.parquet`: the rf_lith class, strength, consolidated and karst flags of the unit at each reach midpoint, the nearest valley-wall bedrock within 500 m, the catchment shares on strong, consolidated and karst rock from the tiles' 10 m local catchments ([`geology-rf-lith.md`](geology-rf-lith.md)); `analysis/geology-rf_lith/features.json` | | national: 3.7 min, 3.4 GB |
| `viewer` | table, geology | `viewer_nz/`: region files (the packed hard bed from `geology_rf.parquet`), `regions_index.json` | 40 / 1.5 | 35-50 min, 3 GB |
| `external` | viewer | `external.pkl`, `waterfall_check.json`, `<region>_x.txt`, `_falls.json` | 18 / 1.3 | 10-15 min, 3 GB |
| `hydro` | table | `hydro.pkl`, `hydro_summary.json` | 0.1 / 1.1 | 1 min, 3 GB |
| `lidar` | table | `analysis/lidar/`: coverage per reach and catchment, gap grid, summary | 5.3 / 1.5 | 8-12 min, 3 GB |
| `spread` | inputs | `spread.arrow`, `falls1m.parquet`: the spread drops of every tile's stored 1 m profiles (the second step rule, rf-lxa.9, [`step-rule.md`](step-rule.md)); `analysis/steprule/summary.json` (hit rates on the OSM waterfalls, false-positive proxies) | | national: 2 min, 3 processes < 1 GB each |
| `ml` | external, geology, spread | `ml_table.pkl` with every `x1_*` of `x1.arrow`, the 1 m hydraulics, the rf_lith columns of `geology_rf.parquet` and the spread-drop fields of `falls1m.parquet` | 0.9 / 1.1 | 5-10 min, 5-7 GB |
| `cv` | ml | `models/cv-1m/results.json`, `explore.json`, `ml_oof.npz`, `viewer_nz/ml.html` | 29 / 1.1 | 20-40 min, 6-8 GB |
| `v5` | ml | `models/v5.json` + `v5.lgb.txt` (`gbm_xsec` on `guides-v1`), `models/baseline-flow-1m.json`, `models/audits/v5_top_runs.csv` | 2.8 / 1.0 | 2-4 min, 6 GB |
| `v6` | cv | `models/v6.json` + `v6.lgb.txt` (`gbm_xsec_geo2` on `guides-v1`, its held-out and CV `metrics`), `models/audits/v6_top_runs.csv` | | national: 1.4 min, 5.6 GB |
| `evaluate` | v5, v6 | `models/evaluations-1m.json` (1 m cards only), the ML page again (its registry table) | 2.5 / 1.0 | 3-6 min, 6 GB |
| `scores` | v5, v6, viewer | `viewer_nz/<region>_m_<card>.txt` for the 1 m cards | 1.6 / 1.0 | 3-6 min, 6 GB |
| `web` | scores, external, hydro | web data (sections, access, gauges, LINZ, hydro, rock type (`<region>_geo.json`), aerial, satellite) into `viewer_nz/`, then a preview site in `web/` (no Basemaps key, no live rain) | 52 / 1.2 | 20-40 min, 4 GB |
| `rain` | viewer | `rain/weights_gsmap/ecmwf.npz`, `scaling_zones.npz`, `network.npz`; `rain-inputs/` (what the `rain-inputs` branch holds) | 2.8 / 1.0 | 5-8 min, 2-3 GB |
| `export` | score | `gis/`: GeoPackage, VRTs, the truncation mask per tile, the local catchments of the tiles that hold a dropped gid (below) | 6.4 / 1.4 | 15-25 min, 4 GB, ~2 GB disk (+1.2 MB per tile with a dropped gid) |
| `sections` | table | `analysis/sections_audit.json`, `.csv` | 1.5 / 1.1 | 3-6 min, 4 GB |

Sample: the four tiles of x12y16 (21,161 reaches, the merge before the zero-length drop; 21,149 after it),
`data/nz1m_sample/finish_full/`, all 18 steps in one run in
2 min 54 s, at most 1.5 GB (process memory, so later steps also hold what earlier ones left). Country: ~1.2-1.4 M
reaches (57-66 times the sample), scaled from the sample and from today's 8 m runs of the same commands; **about
3-4 hours, peak 7-8 GB** (score, ml, cv). Run it only after the tile run has ended: the tile job peaks at 8 GB.
Disk: about 6.5 GB for the root's tables and viewer files (scored regions ~2.4 GB, ML table ~1.6 GB, segment table
~0.8 GB, viewer and web ~1.3 GB), plus ~2 GB for `export`.

## What each consumer does on the 1 m root

The ten items of the spec's "What consumers lose or must change":

1. **Sections.** `ml.ml_table` joins `x1.arrow` by `gid` (`ml.join_x1`) and derives the 1 m flood hydraulics.
   The rf-lxa.4 keep list is in `ml.EXTRA` (`x1_w10`, `x1_w20`, `x1_wall`, `x1_vf`, `x1_b`, `x1_ffbf`,
   `x1_bank`, `x1_steep`, `x1_rough`, `x1_dropconc`, `ml.XSEC`; `x1_vel` registry only). `gbm_xsec` and
   `logit_xsec` read the keep list; the 8 m versions (`gbm_xsec8`, `logit_xsec8`, the `xs_*`) and `nz xsec`,
   `nz tiles`, `nz relink` were retired in rf-ek5, the rf-lxa.4 study's commands (`xsec1m ...`) in rf-ek5.1
   ("Retired" below).
2. **Truncation mask.** `viewer_nz` paints `_trunc.png` from the local catchments of the reaches with
   `truncated`; `nz export` writes one 10 m mask per tile (`gis/truncated/`) from `network.parquet`. VRTs of the
   1 m tiles (their rasters span the box) draw no-data as transparent.
3. **Rain network.** `rainfall.upstream.network_from_files` reads `outlet_kind` (3: an unresolved box edge, flag
   `tile_edge_outlet`) and `truncated` (flag 16, `area_short`) from the table, and records the `stitch` counts. A
   table without `outlet_kind` and `stitch` is refused: the 8 m relink logs (`relink_log.csv`,
   `unresolved_gt200.csv`) are no longer read (rf-ek5.1). The weights read the land mask on the box grid of the 1 m
   local catchments.
4. **Reference areas.** Not rebuilt: the national run covers them. The `compare` step made the one comparison
   ("The national finish and the switch" below) before their outputs were deleted; the 1 m viewer left the three areas
   out (a 5 m frame has no `x1_*`, so v5 cannot score it). Both were retired in rf-ek5.
5. **Tile size.** `nz.Tile` has a size: `x05y07` is 64 km, `q10y14` 32 km (`core`, `box`, `index`,
   `Tile.parse`, `Tile.of_index`). `viewer_nz._tiles_for` and `lidar._tile_index` use it. `lidar coverage` takes
   the cell area from each raster (8 m: 64 m², 1 m tiles: 10 m cells, 100 m²) and sums the gap grid over the
   cells each tile owns; on a 1 m root it writes `<root>/analysis/lidar/`.
6. **National table.** `models.national_table` carries `models.FIELDS_1M` when the scored regions have them
   (steps, steepest 100 and 200 m, HAND widths, lake and water shares, DEM source, `stitch`, `outlet_kind`,
   `truncated`, REC2 and LINZ matches, survey year, ...). No relink on a 1 m root.
7. **Cards.** v1-v4 keep their 8 m scores and results and are archived on the 1 m site; `v5` and `v6` are trained by
   the finish (`train_card_step`: the same split, labels, LightGBM settings and seed; the card records its held-out
   and CV `metrics`); `v6` (the rf_lith geology, 2026-11-29) is the default there (the newest card,
   `models.viewer_models`), `v5` stays selectable; `baseline-flow-1m` is the untrained flood-size yardstick with 1 m
   quantiles.
8. **More reaches.** Measured in x12y16: 21,161 reaches (5,233 km) against 19,336 (4,774 km) on 8 m: +9 %; viewer
   reaches of 2 km² or more +7.5 %. The packed reaches take 141-146 bytes per reach against 114-115 (+25 %: the
   seven new columns and longer lines), score files 4 bytes per reach and card as before (two 1 m cards against
   six 8 m ones), rain weights 17 bytes per reach. Country: ~92 MB of packed reaches against 68 MB.
9. **Section placements.** The `sections` step maps every guide section on both tables and lists what changed.
   x12y16: of 17 sections, 11 the same, 5 changed (shorter or longer by up to 2 km, the Mangakarengorengo now in one
   piece), 1 moved (Waihou: the name-near-coordinates rule found another stretch 7 km away); the Pokaiwhenua is
   now placed by LINZ-only names (2.5 km shift). Review the national list before the switch.
10. **Web contract.** `Region.segments` gets seven optional columns (`s100`, `stp`, `smax`, `f1m`, `lake`,
    `dsrc`, `ly`; `web/README.md`), and the registry `archived` / `archived_evaluations`. `core/` is unchanged:
    exposing the new columns on the map is the core owner's call (rf-aq6). The viewer texts say "1 m LiDAR".

Also changed: `nzscore` reads `reaches.parquet` + `joins.parquet` (the merge has the regions); `scoring.prepare`
and the viewer leave reaches without a profile out of the smoothed gradient; `ml.add_geology` takes the karst share
from `local_km2`.

**Zero-length reaches** (rf-lxa.12, rf-lxa.13). Tiles run before 4cc040a hold reaches of 20 m-smoothed length 0: a
channel link of 3-6 path cells, whose moving average put every vertex on one point (12 in x12y16: 9 heads just
above a confluence, 3 links between two confluences). The merge now drops them into the reach below
([`nz1m-merge.md`](nz1m-merge.md)), so no national file holds them. The tile job of 4cc040a makes none (a 3-6
cell link takes its cell length); `lidarpipe.smooth_distance` now does the same for every caller (a path of at
most k + 1 vertices, k being half the window in cells, keeps its cell-step length; longer paths are smoothed as
before). The tiles' `local_catchment_core.tif` still name the dropped gids. Every reader maps them with
`national.merged_gids(root)`: a `GidMap` from `merge.json` `zero_length.merged`, read once per file, the identity
for the 8 m scan and for older merges. The cells of a dropped gid count for the gid that took its area (none,
`-1`, if the merge lost the area with it):

- rain weights (`rainfall.weights._row_lookup`: the dropped gid's lut entry points at the receiving reach's row, in
  any tile; `build_weights(gid_map=...)`, passed by `pipeline.run_weights`) and the gauge locator
  (`rainfall.validate.locate_gauges`);
- viewer `_catch.png` and `_trunc.png` (`viewer_nz.gid_lookup`);
- lidar coverage (`lidar.tile_coverage`; `catchment_cells.npz` has one row per gid, summed over the tiles; the
  land and gap grid count every cell);
- GIS: the truncation mask (`nz.truncation_rasters`) and `local_catchment_core.vrt`, which reads a mapped copy
  (`gis/local_catchment/<tile>.tif`, `nz.local_catchment_rasters`) of each tile that holds a dropped gid.

## Sample results (x12y16)

- **Joins.** 8,321 reaches have a REC2 name; LINZ names 8,201, the same name on 5,998 of the 6,940 that have both.
  1,261 reaches get their name from LINZ alone. Median distance to a LINZ line 10.4 m; 73 % within 30 m. LiDAR
  survey on 98 % of reaches, resistant bed rock on 61 %.
- **Lidar coverage.** 98.2 % of reach km and 98.4 % of the land under the 1 m mosaic.
- **Rain network.** 113 outlets: 90 at an unresolved box edge (`outlet_kind` 3, all where rivers leave x12y16;
  3 over 200 km²), 945 reaches flagged `area_short` (the merge's `truncated`). 495 reaches have no local cells
  (they use the cell of their midpoint).
- **Reference area (Kaimai, 90 % of its box inside x12y16).** 89 % of the 5 m reaches of 1 km² or more match a
  1 m line within 30 m (area within 0.5-2x). Areas: median ratio 1.000, 90 % within 10 %. Smoothed gradient
  median 1.08 (q10-q90 0.87-1.47, Spearman 0.98); steepest 50 m 1.03 (0.47-1.72, 0.86); gorge depth 1.02; valley
  width 1.05; MAF 1.00. Channel length of reaches of 1 km² or more 0.94 of the 5 m, 10 km² or more 1.03, 100 km² or
  more 1.31 (the 5 m box gets its big rivers from REC2 inflows at its edge). REC2: the 1 m network is within 10 %
  of REC2 on 80 % of reaches of 5 km² or more (n 2,719), the 5 m outlet snap on 72 % (n 564). Named runs:
  Tuakopae 8.19 km² (REC2 8.49, 5 m 9.28), Mangakarengorengo 109.7 (REC2 108.4, 5 m 109.6); the Wairoa outlet is
  outside x12y16. Karangahake and Tutamoe are outside the sample.
- **Dropped gids** (rf-lxa.13; `joins` to `export` again on the re-merge `merge_x12y16_lxa12/`, 21,149 reaches,
  into `data/nz1m_sample/finish_lxa13/`; each reader against the same computation with an empty map). The 12
  dropped gids hold 53,839 of the 10 m cells, 5.384 km² (the merge moved 5.386 km² of 2 m cells). Rain weights:
  53,839 pixels of unknown gid before, 0 now; pixel area 3,985.24 -> 3,990.62 km² against 3,990.63 km² of local
  area in the table; the 12 receiving reaches hold 0.30 -> 0.9985 of their local area (each within 0.01 km²), every
  other row is unchanged. Lidar: the receivers' local area 2.29 -> 7.68 km² (7.69 in `reaches.parquet`). GIS: all
  4 tiles hold a dropped gid (4 mapped copies, none left in them); the truncation mask paints all 53,839 cells (no
  data before). Viewer: 3,438 (Waikato) and 11,609 (Bay of Plenty) more labelled `_catch.png` pixels of 22 m, no
  other label changed; Waikato's `_trunc.png` 1,657 pixels more. Export 10.4 s (6.4 s before: the 4 copies).
- **Guide research in the packs** (rf-7km; `inputs` to `viewer` on the same re-merge into
  `data/nz1m_sample/finish_rf7km/`, against the packs of `finish_lxa13/`). The packed `sta`, `gr` and `lho` now come
  from every known section (known_runs.toml and the guide research) placed on the national table as the web app's
  sections are (`viewer_nz.national_labels`), no longer from known_runs.toml alone. Bay of Plenty: labelled reaches
  34 -> 367 (8.1 -> 90.3 km), graded 11 -> 366 (II 17, III 147, IV 48, V 154), runnable without a grade 23 -> 1,
  held out 12 -> 12; 15 sections (12 research). Waikato: 0 -> 14 reaches (two RiverGuide sections, II and III-IV).
  Every other packed column is byte-identical, and the labelled reaches and their grades are exactly those of
  `<region>_sections.json` (`webdata.write_sections`). In the legacy viewer's 3D separation (Bay of Plenty, every
  reach) "Runnable, graded" goes from 11 to 366 points and "Runnable, grade unknown" from 23 to 1.
- **Legacy page removed** (rf-aq6.18; `inputs` to `web` but `lidar`, `evaluate`, `rain`, `export`, `compare`,
  `sections`, CV with one repeat, on the same re-merge into `data/nz1m_sample/finish_aq618/`, against the same
  steps run with the code before the removal). `viewer` and `scores` no longer write `index.html` and
  `index_fragment.html`; every region file, score file and web data file is byte-identical, and so are the ML page
  and the built site but for v5's `created` time. `nz viewer`, `models viewer`, `external attach` and `web data` from the command
  line (into `finish_aq618/viewer_cli/`, the 5 m reference areas included) give the same region files.
- **CV and v5 on the sample** only prove the steps run (12 rivers, 411 positive reaches); their numbers say
  nothing about the national recipes.

## Not tested, or only in part

- Every step at national size (memory and time above are estimates).
- `cv` and `v5` on the national table; the choice of `gbm_xsec` for v5 rests on the rf-lxa.4 sample study.
- `web`: LINZ lines only from the cache (no LDS key), satellite from the cache and EOX; `web pages` (publishing)
  not run.
- `rain`: the weights, zones, network and inputs are built; the hourly job (`rain ecmwf`, `totals`, `publish`) on
  the 1 m inputs and the refresh of the `rain-inputs` branch are not.
- `compare`: Kaimai only (Karangahake and Tutamoe are outside the sample).
- `switch`: unit test only (on a copy of the config).

## The switch

`river-finder nz1m switch` refuses until `score`, `table`, `viewer`, `external`, `hydro`, `geology`, `ml`, `v5`,
`v6`, `scores`, `web` and `rain` are done (`--force` overrides). It only writes `config/national.toml`. Then, by hand:

1. Commit `config/national.toml`, `models/v5.json`, `v5.lgb.txt`, `v6.json`, `v6.lgb.txt`, `baseline-flow-1m.json`,
   `evaluations-1m.json`, `models/cv-1m/`, `models/audits/v5_top_runs.csv`, `v6_top_runs.csv`.
2. `uv run river-finder web build` (it now reads `data/nz1m/viewer_nz`), check it, `web pages --push`.
3. Refresh the `rain-inputs` branch from `data/nz1m/rain-inputs/` ([`live-rain.md`](live-rain.md)): the hourly
   job checks the reach counts, so live rain fails ("mismatch") between the site switch and this refresh.
4. `nz1m switch --back` returns to the 8 m scan. The 8 m viewer data are still in `data/viewer_nz`; `web build`
   writes `data/web` again from the root's viewer data and removes the files the root no longer has. Since rf-ek5
   nothing rebuilds the 8 m root (`nz score`, `nz viewer` and `nz export` refuse a root without `network.parquet`):
   `--back` only points the site build at the 8 m viewer data still on disk.

## The national finish and the switch (rf-lxa.11, 2026-11-28)

All 18 steps on the merged network (1,238,220 reaches) in 93 min, peak 5.8 GB, after two fixes:

- `joins` crashed on the empty row groups of the two tiles with no reach in their core (q21y40, q24y38): skipped.
- **The split on another network.** `map_sections` makes one river of sections that share a reach. On the 1 m
  network two guides-v1 test rivers joined training rivers (the Manganui-a-te-ao the Makatote, whose take-out
  is its put-in; the Stony the "Hangatuha (Stony River)", the same river), so the first v5 trained on them and
  was evaluated on 47 of the 49 test rivers. `models.apply_split` gives every section the key the split gave
  it, training leaves out every test reach (also one a training section covers) and `roles` marks a shared
  reach as a test reach. v5 was trained again (`--steps v5 evaluate scores web`).

v5 against v4 on the 49 guides-v1 test rivers (`models/evaluations-1m.json`, `models/evaluations.json`):

| | v4 (8 m) | v5 (1 m) |
|---|---|---|
| AUC | 0.953 | 0.971 |
| AUC, flood size matched | 0.830 | 0.879 |
| AUC, style matched | 0.950 | 0.958 |
| AUC, style x size matched | 0.854 | 0.880 |
| median percentile | 98.9 | 99.4 |
| test reaches in the top 10 % / 5 % | 84.6 % / 73.8 % | 91.7 % / 80.4 % |

The reference areas (`analysis/reference_compare.json` of that run; the file now holds only the "no 5 m outputs" of a
later run, a leftover nothing reads, see "Retired"): areas agree (median 1 m / 5 m ratio 1.00, Spearman
0.997), 86-91 % of the 5 m reaches of 1 km2 or more matched, 9-11 % fewer km of channel of 1 km2 or more on
the 1 m network, no truncated reach, named runs within 2 % of REC2. The section audit
(`analysis/sections_audit.json`): of 346 sections 247 same, 82 changed, 16 moved, 1 new; the moved ones are
mostly sub-km sections shifted 150-550 m; Taramakau (Jacksons to Kumara) now covers its 40 km (2.4 km on 8 m).
Rakaia Gorge, Waihou near Putaruru and the Cascade still fall back to the name rule on both networks (their
points do not join up): a label fix, not a network one.

Switched 2026-11-28 (`config/national.toml` root `data/nz1m`), with the user's go-ahead. `data/kaimai/`,
`data/karangahake/`, `data/tutamoe/` were deleted after the comparison (user decision). `web build` used to
keep an earlier build's data files in `data/web` (the 8 m cards' scores, the reference areas), and the Pages
deploy copies the whole folder: it now removes them.

## Card v6 (rf-hyg.14 part 2, 2026-11-29)

The cross-country geology ([`geology-rf-lith.md`](geology-rf-lith.md)) adopted as card v6 and the site default (owner
decision). `--steps geology ml cv v5 v6 evaluate scores web --web-only hydro` on the national root: 29.2 min, peak
5.6 GB (`cv` 20.5 min). The side table came out byte-identical to the experiment's, every earlier recipe's CV is
unchanged, and v6's booster is the experiment's first-seed booster. On the 49 guides-v1 test rivers v6 against v5:
AUC 0.976 / 0.971, style-matched 0.966 / 0.958, size-matched 0.902 / 0.879, style x size 0.902 / 0.880, test reaches
in the top 10 % / 5 % 92.8 % / 85.0 % against 91.7 % / 80.4 %; CV style-matched 0.947 / 0.940. v5's score files and
audit are unchanged; v5 stays in the model picker.

## Spread drops and `cgi_lith` (rf-lxa.9, 2026-11-30)

The second step rule ([`step-rule.md`](step-rule.md)) and the GNS `replith_uri` (`geology cgi`,
[`geology-rf-lith.md`](geology-rf-lith.md) section 10). `--steps geology spread ml cv v5 v6 evaluate scores web
--web-only geology` on the national root: 29.7 min, peak 5.5 GB (`ml`; `cv` 16.8 min, 4.3 GB). `geology` (4.5 min):
the side table gains `cgi_lith`, its other 22 columns came out identical. `spread` (3.2 min, the main process 1.6 GB
plus 3 workers): `spread.arrow`, `falls1m.parquet`. `ml` (24 s): `ml_table.pkl` with the four spread-drop columns
(+15 MB). `cv`: every recipe's CV and LORO identical to before (`results.json` differs only in `created`); the ML
explore page gains the step features. v5 and v6 are frozen. `evaluate`: identical (but `created`). `scores` and `web`:
the 32 score files of v5 and v6 and the 16 `<region>_geo.json` byte-identical; the viewport tiles were cut again
(their inputs' times changed). The v7 candidate was not adopted, so no card step was added.

## Te Waihora as sea (rf-lxa.14, 2026-11-30)

The tidal-hole fix ([`nz1m-merge.md`](nz1m-merge.md), rf-lxa.14) re-ran six tiles (`q14y12`, `q14y13`, `q15y12`,
`q15y13`, `q09y14`, `q09y15`) and the merge (into a scratch folder, linked in with `--merge`), then
`--steps inputs joins score table viewer external hydro lidar geology spread ml cv v5 v6 evaluate scores web rain export
compare sections`: 87 min, peak 5.9 GB (`ml`), disk in place (at least 2.3 GB free throughout).

- **Network**: 1,238,220 -> 1,237,541 reaches; viewer reaches 667,796 -> 667,409 (Canterbury 125,863 -> 125,542,
  West Coast 54,911 -> 54,845; every other region the same reaches in the same order, so the same `vi`). The rain
  network: `tile_edge_outlet` 10 -> 5, `area_short` 62 -> 7.
- **Scores**: v5 and v6 are frozen (no retraining). Their score files are byte-identical in the 14 regions other
  than Canterbury and West Coast. `baseline-flow-1m` changes in 6 regions: its pool is national. In the other
  regions the packed reaches differ only in nationally pooled values: the legacy `reg` and `sig` (pooled `nz score`
  regression, at most 0.1), feature z-scores at a rounding step, and stream power on 2 reaches (the national median
  that fills unmatched MAF).
- **Evaluations** (`models/evaluations-1m.json`): v6 on the 49 guides-v1 test rivers AUC 0.9758 -> 0.9757,
  style-matched 0.9661 -> 0.9660, size-matched 0.9015 -> 0.9011 (a smaller background pool). The cards' stored
  `metrics` are unchanged. CV (`models/cv-1m/`): every recipe within 0.003 AUC (the folds shift when reach rows
  change).
- **Sections audit**: the same 247 / 82 / 16 / 1 (same / changed / moved / new).
- The site (`web build`, no key) and the rain inputs (`rain-inputs/`, 41.7 MB, the same files but for
  `manifest.json`'s time) were rebuilt. Publish the two together, as in "The switch" above (rain-inputs step 3).

## The Pomahaka and the q08 flats (rf-lxa.15, rf-lxa.16, 2026-11-30)

The outlet check of the tile job ([`nz1m-tile-job.md`](nz1m-tile-job.md)) and the merge's tidal-flat stitch
([`nz1m-merge.md`](nz1m-merge.md)): the four tiles the check's national dry run names (`q07y04`, `q07y10`,
`q09y07`, `q22y25`) were run again in place, the merge into a scratch folder, linked in with `--merge`, then
`--steps inputs joins score table viewer external hydro lidar geology spread ml cv v5 v6 evaluate scores web rain export
compare sections`: 84 min, peak 5.7 GB (`ml`; `viewer` 21.6 min, `cv` 15.9 min, `external` 13.5 min, `export`
10.3 min), disk in place (1.7 GB free at the lowest, with the scratch merge; 2.3 GB at the end).

- **Network**: 1,237,541 -> 1,237,584 reaches, no unresolved exit (5 before). Viewer reaches 667,409 -> 667,435
  (Otago 71,391 -> 71,412, Southland 70,344 -> 70,345, Wanganui 38,133 -> 38,136, Manawatu 22,333 -> 22,334; the
  other 12 regions the same reaches in the same order). The rain network: `tile_edge_outlet` 5 -> 0, `area_short` 7.
- **Scores**: v5 and v6 are frozen (`models/v5.json`, `v6.json` and their boosters byte-identical). v5's score files
  are byte-identical in the 11 regions without a re-run tile (and in Canterbury, which holds 69 reaches of `q07y10`);
  v6's in 10 of those 11 (and Canterbury). The exception is Northland: one reach of 29,389 moved 3.5 percentile
  points. The cause is
  national: the median specific MAF that fills the reaches with no REC1 match went from 1.1246 to 1.1242 (2,903 of
  them in Northland). Northland's v6 file, scored again with the previous merge's MAF on the current table, comes
  out byte-identical to the old one. `baseline-flow-1m` changes in 9 regions (its pool is national). Every region's
  packed reaches (`<region>_seg.txt`) change in nationally pooled values only, as in rf-lxa.14; region files,
  catchment and area rasters, sections and the other layers change in the regions with a re-run tile (and West
  Coast's area raster, whose box takes in part of `q07y10`). 1,460 viewport tiles were cut again.
- **Evaluations** (`models/evaluations-1m.json`): v6 on the 49 guides-v1 test rivers: AUC 0.9757 (the same),
  style-matched 0.9660 -> 0.9659, size-matched 0.9011 -> 0.9008, style x size 0.9021 -> 0.9019 (the background pool
  moves). CV (`models/cv-1m/`): every recipe within 0.004 AUC (v6's recipe 0.9649 -> 0.9647, style-matched 0.9487 ->
  0.9482).
- **Sections audit**: the same 247 / 82 / 16 / 1.
- The site (`web build`, no key) and the rain inputs (`rain-inputs/`, 41.7 MB, 1,237,584 rows) were rebuilt. Publish
  the two together, as in "The switch" above (rain-inputs step 3).

## Labels from the leads check (rf-zmy.6, rf-eeu, 2026-12-01)

The label changes of [`audits/leads-check-2026-11.md`](audits/leads-check-2026-11.md) ("Applied"): Tuakopae,
Mangakahia and Mangakarengorengo placed from the public guides, the Mikonui added, three `guide_research.json` records
re-placed. `nogo build` first (its stretches came out the same; only the version date moved), then the steps that
read the labels: `--steps viewer external lidar ml cv v5 v6 evaluate scores web sections --web-only sections nogo`.
`external` and `ml` do not read labels but must run after `viewer` (`cv` needs `ml`, `ml` needs `external`); `rain`
does not read them and was left out (it is "not done" in `finish.json` until `--steps rain`; its inputs did not
change). A container restart stopped the first run in `cv`; it was resumed from `cv`. Times: viewer 28.0 min, external
12.6, cv 20.9, evaluate 2.4, scores 1.1, web 3.0 (and 2.3 again for the source-group fix below), lidar, ml and
sections under 0.5 each; peak 5.3 GB (`ml`); disk in place (2.3 GB free throughout).

- **Changed files**: the packed reaches and region files of Bay of Plenty, Northland and West Coast (`sta`, `gr`,
  `lho`); their `_sections.json` and score files (only the bit-2 "guide section" flags: 8, 43 and 71 reaches; the
  percentiles are byte-identical); every `_nogo.json` (the version date); 8 viewport tiles; the ML page. Every other
  viewer file, `external.pkl` and the images are byte-identical. v5, v6, their boosters and `baseline-flow-1m` are
  frozen (byte-identical).
- **CV labels**: 14,664 -> 14,684 positive reaches, 199 rivers (the Mikonui joins; the Ngamuwahine and the
  Mangakarengorengo become one river: the McLaren record now covers the Ngamuwahine section). `gbm_xsec_geo2` (v6's
  recipe): auc 0.9647 -> 0.9644, style-matched 0.9482 -> 0.9488, style x size 0.8510 -> 0.8535, top-10 % 0.914 ->
  0.911; every recipe within 0.003 auc.
- **Evaluations** (guides-v1, any coordinates): 49 -> 48 test rivers (the same merge), 4,373 -> 4,326 test reaches
  (the Mangakahia 72 -> 33). v6: auc 0.9757 and style-matched 0.9659 unchanged, size-matched 0.9008 -> 0.9003, style x
  size 0.9019 -> 0.9015; v5 within 0.001. With sourced coordinates the Tuakopae test river goes from 11 to 23 reaches.
- **Sections audit**: 347 sections (the Mikonui is new): 250 same, 80 changed, 16 moved, 1 new.
- **Source group fix** (`webdata.source_group`): a known_runs.toml entry with `coords` or a `*_river` key was drawn as
  "Other guides and reports" with no description, because those keys land in `Section.extra`; it is "Local knowledge"
  again (only a research record, with `id`, `primary_source` or `region_raw`, is grouped by its source).

## Retired (rf-ek5, 2026-12-01)

The 1 m switch (2026-11-28) has held, so the per-region 5 m pipeline and the 8 m national path were taken out of the
code. Nothing under `data/` was deleted: `data/nz/` (the 8 m scan: its `segments_table.pkl`, which the section audit
reads, the input layers the `inputs` step links, its regions), `data/viewer_nz/` (its viewer data) and the empty
`data/kaimai/`, `data/karangahake/`, `data/tutamoe/` stay. **The last version of everything below is in the commit
before rf-ek5.**

- **The per-region 5 m pipeline.** The commands `river-finder fetch | route | validate | reaches | export | score |
  run <region>` and `xsec <region>`; the modules `validate.py`, `export.py`, `products.py`, `reaches.py`, `rec2.py`,
  `context.py` (the per-region fetchers) and `viewer.py` (the reference areas' `<id>.json` payloads);
  `models.reference_frame`, `scoring.score_and_write`, `stac.hybrid_mosaic` and `read_dem`,
  `labels.section_placement` / `section_segments` / `segment_labels` (the per-region placement); the reference-area
  branches of `models.write_viewer_scores`, `webdata` (sections, not-runnable stretches, hydro, rock type),
  `external.attach` and `viewer_nz.build` (both lost `refs`) and the rain inputs' reference note. The finish lost
  `--refs` and its `compare` step: the comparison's results are in "The national finish and the switch" above (its
  last run, with no 5 m outputs left, only wrote "no 5 m outputs" into `analysis/reference_compare.json`).
- **The 8 m national path.** `nz tiles`, `nz relink` and `nz xsec`; `nz.py`'s tile run, merge and relink
  (`run_tiles`, `process_tile`, `route_tile`, `finish_tile`, `merge_segments`, `land_tiles`, `Layers`);
  `relink.py`'s table relink and checks (`relink_table`, `tile_local_km2`, `tile_segments`, `describe_log`,
  `check_network`); `xsec.py` (the 8 m sections, the `xs_*` features of `ml.EXTRA`, the recipes `gbm_xsec8` and
  `logit_xsec8`); the `truncated_core.tif` readers (viewer and GIS export); the 8 m branches of `nz score` (merge),
  `models table` (relink), `ml table`, `nz viewer` and `nz export`, which now refuse a root without
  `network.parquet`. The rain network's fallback to `relink_log.csv` / `unresolved_gt200.csv` followed in rf-ek5.1
  (below).
- **Kept, because the live path uses it.** `nz.py`: the tile grid (`Tile`, `X0`, `Y0`, `SEG_BASE`, `DEM_8M`),
  `inflow_points`, `border_exits` and `border_outlets` (the 1 m tile job and its outlet check) and the GIS export.
  `relink.py`: the REC2 relink (`relink_outlets`, `Rec2Graph`, `RelinkParams`), the 1 m merge's last fallback
  (stitch 3), with `upstream_order` (from `reaches.py`). Moved: `xsec.stations`, `sample_profiles`, `stage_tag` and
  the Manning flood stage to `xsec1m.py` (`stations`, `sample_profiles`, `manning`); `products.hillshade` to
  `lidarpipe.py`; `validate.py`'s REC2 snap helpers to `lidarbench.py`; the GNS layer and the old hard-rock word list
  (`GEOLOGY`, `hard_rock`) from `context.py` to `national.py` (`nz fetch` writes `geology.gpkg`'s `hard_rock`, which
  `bed_hard` and `upstream_hard_frac` read: the 13 features of v1-v5 and the `nz score` regression); the reach-table
  builder (`_segments`, `ReachLabels`, `feature_columns`) from `viewer.py` to `viewer_nz.py`; the rf-lxa.4 study's 8 m
  reference features to `xsec1mstudy.py` (`FEATURES8`, `join8` on `data/analysis/xsec/nz.pkl`; the study's inputs,
  the 8 m tiles and `data/analysis/lidar-xsec/`, were gone, so its commands were retired in rf-ek5.1, below).
  `nz1m finish --ref8m` (the section audit) and `nz1m switch --back` stay.
- **Cards.** v1-v4 (8 m) stay listed and selectable as archived on the site with their 8 m results
  (`models/evaluations.json`, `models/cv/`); none of them reads `xs_*`. Training or scoring them again needs an 8 m
  root and is no longer supported; their card files are kept.
- **The packed `hard` column** (`Region.segments.hard`, rf-hyg.14 note). The live `viewer` step still writes it, so
  it now follows the rf_lith rule (`viewer_nz.bed_strong`: the bed unit's strength band >= 4, 50 MPa and more, as the
  site's Rock block and `hard_up_s4`) instead of `bed_hard` (the old word list). The `viewer` step therefore needs
  `geology`, which now runs before it. `bed_hard` itself is unchanged (v5 reads it).

### Leftovers (rf-ek5.1, 2026-12-01)

**The last version of everything removed here is in commit `1e071bf` (rf-ek5; the code was unchanged until
rf-ek5.1).** Nothing under `data/` was deleted.

- **The rf-lxa.4 study's commands.** `river-finder xsec1m tiles | merge | check | study | select | spacing | storage |
  figure` are gone, with `xsec1mstudy.py` (the study, its 8 m reference features `FEATURES8` / `join8`),
  `xsec1mfig.py` (the figure of `cross-sections-1m.md`) and the study's tile run in `xsec1m.py` (`run_tile`,
  `run_tiles`, `merge`, `tile_reaches`, `tile_sheets`, `out_dir`, `write_profiles`, `block_mean2`): every one read
  the 8 m scan's 64 km tiles (`data/nz/tiles/`, gone, and `nz tiles` no longer exists to remake them) or the study's
  outputs in `data/analysis/lidar-xsec/` (gone), so none could run, and remaking the inputs would mean bringing the
  8 m tile run back. `xsec1m.py` keeps what the 1 m tile job (`nz1m.extract_1m`), `nz1m check` (`read_corridor`) and
  the ML table (`derive`) use; `cross-sections-1m.md` stays as the record of the study.
- **The rain network** (`rainfall.upstream.network_from_files`, called by `rain inputs` and `rain totals` when
  `network.npz` is missing or stale) reads only the table's merge fields `outlet_kind`, `stitch` and `truncated`; a
  table without `outlet_kind` and `stitch` is refused instead of falling back to the 8 m relink logs. Checked on the
  live root: `rain inputs` with the network built from the table, `rain totals` and `rain publish` (one ECMWF fetch
  shared by both runs), old code against new: `network.npz` and `totals.npz` hold the same arrays and the same
  metadata apart from times and paths; the 16 region files and 10 rain-map images are byte-identical with the
  publish time pinned, and `index.json` differs only in the times.
- **`lidarspec.py`**: `CONSUMERS` and `FILE_CONSUMERS` list the live consumers (the 8 m and 5 m ones went:
  `nz.merge_segments`, the `xs_*` builders, `xsec.py`, the study, `viewer.py`, `validate.py`, `export.py`, the relink
  logs, `xsec.pkl`, `truncated_core.tif`); `REPLACED`, `DROPPED` and `FILES_REPLACED` keep the record of what replaced
  the 8 m files and columns, and the field table's "today (8 m)" column names the retired equivalents.
- **`analysis/reference_compare.json`** and the `compare` record in `finish.json` are leftovers of the retired
  `compare` step (its last run, with no 5 m outputs left, wrote only "no 5 m outputs"; the results are in "The
  national finish and the switch" above). Nothing reads them: `nz1m status` and the finish list only the current
  steps, and the site does not show them. They were left on disk (no data deleted).

### Leftovers, round 2 (rf-ek5.2, 2026-12-01)

**The last version of everything removed here is in commit `362dda9` (rf-ek5.1).** Nothing under `data/` was deleted.

- **`lidar bench`** (rf-lxa.2, [`lidar-pipeline.md`](lidar-pipeline.md)): `compare`, `profiles` and `report` are
  gone with their code in `lidarbench.py` (offsets, REC2 and flats summaries, guide profiles, corridor cost, LINZ
  quality, `tables.md`): `compare` read the 8 m tile `x05y07`'s reaches (`tiles/x05y07/segments_core.gpkg`, gone with
  the 8 m scan) and the other two its `eval.json`. `stream`, `speed`, `route`, `tiling`, `seam` and `lakes` stay: they
  read only the nz-elevation STAC, the root's `rec2.gpkg` and `linz/` (checked on a 2 km window: 1 m and 8 m reads,
  REC2, guide sections, LINZ lines) and `stream`'s outputs; `stream` peaks at ~11 GB and writes ~2.5 GB, so it was
  not run. Nothing live imports `lidarbench.py`.
- **`nz1m check`** on the four quarters of `x05y07` (`q10y14`, `q11y14`, `q10y15`, `q11y15`) failed (it read the
  bench's `s2mean` reaches, gone, whenever the rf-lxa.3 dry run's files exist); the rows of the 8 m scan's tile are
  dropped, every bench comparison is skipped with a note in `bench` when its variant is missing, and the tile's own
  zero-gradient share is still reported (`q11y15`: 0.81 %, as in [`nz1m-tile-job.md`](nz1m-tile-job.md)).
- **The ML page** ("How this page is made", the limits and the credit line of `assets/ml_template.html`) describes the
  1 m pipeline: the 1 m LiDAR at 2 m, 32 km tiles (378), the merge, the 8 m fallback (11 % of the reach length; the
  Geographx credit stays for it). `ml page` rebuilt `viewer_nz/ml.html` (1 s, 0.2 GB); its data also lost the retired
  `xs_*` features and the `gbm_xsec8` / `logit_xsec8` recipes, which rf-ek5 took out of the code. `web/ml.html` and
  `data/web/ml.html` are hard links of it, so they hold the new page too; the deployed site keeps the old one until
  the next `web pages --push` (after the `web build` that rf-ek5 already asks for).
- **Live rain**: `upstream.FLAG_DOC` (the `flags` of every hourly `index.json` and `totals.json`) describes the 1 m
  merge (unlinked tile edges, `outlet_kind` 3, the merge's `truncated`) instead of the 8 m relink and rf-t26.11's 26
  rivers; the site reads the flag bits, not this text. Old code against new on the live root (`rain inputs`, one
  shared `rain ecmwf --now 2026120103`, `rain totals`, `rain publish` with the time pinned): the inputs, the 37
  arrays of `totals.npz`, the 16 region files and the 10 rain-map images are byte-identical; `index.json` and the
  totals' metadata differ only in the flag texts and times. `Network.build` lost `edge_big_gids` (only a test passed
  it). `Network.area_check`'s note (in `network.npz`, not published) still names 8 m pixels and rf-t26.11: left, so
  that `network.npz` stays identical to the `rain-inputs` branch until its next refresh.
- **`hydro.py`** docstrings and `config/hydro.toml` name `<root>/hydro.pkl`; **`lidarspec`**'s `spread_n` row says
  "ML page; no card" (the v7 candidate was not adopted), so the field tables of `python -m river_finder.lidarspec`
  match [`lidar-extraction-spec.md`](lidar-extraction-spec.md) again.
- **The `rain` step** is still "not done" in `finish.json` (reset by the rf-ek5 viewer run): it was not run, because
  it peaked at 3.3-3.6 GB in the national finishes. Its inputs have not changed: `rain inputs` from the root today
  (`network.npz` current: the table's size and time and the rows digest match) gives files byte-identical to
  `rain-inputs/`, apart from `manifest.json`'s time and code commit and the viewer index time in `viewer.json`, which
  the hourly job does not publish. `--steps rain` (~2 min) can run when nothing else does.

### The packed hard bed on rf_lith (rf-ek5, 2026-12-01)

`--steps viewer web --web-only geology` on the national root: `viewer` 32.2 min, peak 1.95 GB; `web` 2.6 min, peak
1.93 GB (`geology` only among the web data steps, then the build, which cut the viewport tiles again). A step that runs
again resets the steps built on it, so the viewer run reset `external`, `ml`, `cv`, `v5`, `v6`, `evaluate`, `scores`
and `web` (which then refused to start): their records in `finish.json` were put back as they were, since none of them
reads the packed `hard` and every other viewer file came out byte-identical.

- **Changed**: the packed `hard` of 15 regions' `<region>_seg.txt` (no other field: every column, the features, the
  lines and the header are byte-identical; Taranaki not at all) and 902 of 1,534 viewport tiles plus their index
  (tiles cut from the old packed reaches are byte-identical to the old tiles, so the `hard` field is the only cause).
  Every other viewer file (region files, images, scores, sections, rock type, ...) is byte-identical.
- **Hard reaches**: 119,196 -> 169,014 of 667,435 viewer reaches (17.9 % -> 25.3 %); 105,050 flip. 27,616 go from hard
  to not hard, all in the North Island (Waikato 14,692, Bay of Plenty 7,222, Wanganui 3,111, Hawke's Bay 1,827,
  Auckland 764: volcanic rock the word list called hard and rf_lith puts below strength 4); 77,434 go the other way,
  mostly where the basement greywacke, semischist and schist are (Canterbury 16,781, Southland 13,906, Otago 11,591,
  Marlborough 8,297, West Coast 6,973, Tasman 5,385, Wellington 3,444), which the word list partly called soft.
- No page reads `hard` yet (the Rock block reads `<region>_geo.json`), so the site looks the same. `data/web`'s data
  files are hard links of these files; run `web build` (with the Basemaps key) before the next `web pages --push`.

## Decisions for the user

- v5's recipe: `gbm_xsec` (gbm_terrain + the 1 m keep list), as rf-lxa.4 proposed. The national CV in the `cv`
  step runs before `v5`; if it disagrees, re-run `--steps v5 --v5-recipe <id>` with another id.
- v6's recipe: `gbm_xsec_geo2` (decided 2026-11-29 on the rf-hyg.14 experiment); v6 is the default from then on.
- `baseline-flow-1m`: the finish adds the untrained flood-size yardstick for the 1 m build (the 8 m one stays with
  v1-v4). Drop it if the Models page should only show v5.
- The 5 m reference areas are left out of the 1 m viewer (v5 cannot score them); retired in rf-ek5.
- Disk: ~6.5 GB for the finish (+2 GB for `export`); `segments_scored.gpkg` keeps every field (also in
  `reaches.parquet`); dropping the tile-only columns there would save ~20 %.

## Reproduce (sample)

```bash
cp -r models data/nz1m_sample/finish_full/models     # a registry of its own: the sample must not write models/
uv run river-finder nz1m finish --root data/nz1m_sample/finish_full --merge data/nz1m_sample/merge_x12y16 \
    --tiles-dir data/nz1m_sample/tiles --models-dir data/nz1m_sample/finish_full/models
uv run river-finder nz1m status --root data/nz1m_sample/finish_full
# rf-lxa.13: the readers of the local catchments on the re-merge with the zero-length drop (inputs from finish_full)
uv run river-finder nz1m finish --root data/nz1m_sample/finish_lxa13 --merge data/nz1m_sample/merge_x12y16_lxa12 \
    --tiles-dir data/nz1m_sample/tiles --inputs data/nz1m_sample/finish_full --models-dir <a copy of models/> \
    --steps inputs joins score table viewer lidar rain export
# rf-7km: the guide research in the packed labels (input layers symlinked from finish_full first, as in finish_lxa13)
uv run river-finder nz1m finish --root data/nz1m_sample/finish_rf7km --merge data/nz1m_sample/merge_x12y16_lxa12 \
    --tiles-dir data/nz1m_sample/tiles --inputs data/nz1m_sample/finish_full --models-dir <a copy of models/> \
    --steps inputs joins score table viewer
# rf-aq6.18: the steps that write viewer data and the site, without the legacy page (input layers as for rf-7km)
uv run river-finder nz1m finish --root data/nz1m_sample/finish_aq618 --merge data/nz1m_sample/merge_x12y16_lxa12 \
    --tiles-dir data/nz1m_sample/tiles --inputs data/nz1m_sample/finish_full --models-dir <a copy of models/> \
    --repeats 1 --steps inputs joins score table viewer external hydro ml cv v5 scores web
uv run pytest -q tests/test_nz1mfinish.py
```
