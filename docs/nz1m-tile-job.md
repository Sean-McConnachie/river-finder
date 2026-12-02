# The 1 m tile job (rf-lxa.6)

The per-tile job of the national rebuild on the 1 m LiDAR DEM, as designed in [`lidar-pipeline.md`](lidar-pipeline.md)
(rf-lxa.2) and specified in [`lidar-extraction-spec.md`](lidar-extraction-spec.md) (rf-lxa.3), proved on two real
tiles. Code: `src/river_finder/nz1m.py` (the job), `src/river_finder/nz1mcheck.py` (the checks below), new pieces in
`lidarpipe.py` (`agg2_into`, `window_reader`, `stream(..., in_reader=True)`) and `xsec1m.py` (`corridor_mask`,
`mask_jobs`). Tests: `tests/test_nz1m.py` (a synthetic tile end to end, plus each new piece).

```bash
uv run river-finder nz1m plan                 # the 32 km land tiles -> data/nz1m/plan.json
uv run river-finder nz1m tile q11y15 q24y33   # the job, resumable per tile -> data/nz1m/tiles/<qid>/
uv run river-finder nz1m check q11y15 q24y33  # benchmark, OSM waterfalls, riser rule -> data/nz1m/analysis/<qid>.json
```

## What the job does

One tile is a 32 km core on the national grid (`nz.X0`, `nz.Y0`) with a 3 km halo: a 38 x 38 km box, 361 M cells at
2 m. Its id is `q<ix>y<iy>` (`q11y15` is a quarter of the 64 km tile `x05y07`). In order:

1. **Stream** the box's 1 m mosaic at full resolution (2048 x 2048 windows on the sheets' block grid, 32 threads;
   no overviews) into the 2 m block mean and a one-byte code per 2 m cell: how many of its four 1 m cells are valid,
   hydro-flattened and planar. The aggregation runs inside the reader threads (`lidarpipe.agg2_into`, numba `nogil`),
   so reading and aggregating overlap (rf-lxa.7). The 8 m contour DEM of the box is read at the same time, in memory.
2. **Sea and lakes**: surveyed water outside the 8 m DEM's land and below 10 m (a harbour the survey flattened) is
   set to no data, so the coast drains to it. A no-data hole is a lake when half its rim is hydro-flattened water, one
   rim level (to 2 cm) holds 40 % of it and the hole is at least half land in the 8 m DEM (the sea is not). It is
   filled flat at that level. A hole whose level is below 1 m is tidal water and stays no data, like the sea. When
   the national lake table exists (`data/nz1m/lakes.gpkg`, rf-lxa.5, [`nz1m-merge.md`](nz1m-merge.md)), a hole with
   at least half of its cells in a table lake takes that lake's level and decision: filled at `level_m` (also when
   the tile's own rim test fails on its part of the rim), or left as sea when the table says `tidal`. A hole that no
   table lake holds is tidal too when at least a quarter of its rim is flattened, at least half of those rim cells lie
   within 20 m of a tidal table lake and their median level is below 1 m (rf-lxa.14: Te Waihora, whose rim each of
   its four tile boxes sees only in part, so three of them failed their own rim test). Tidal holes are coded sea
   (`W2_SEA`).
3. **Fallback**: the other land holes take the 8 m DEM (bilinear), corrected by the seam rule with the edge blend
   (`seam_fill`: the rule of `lidarpipe.seam_correct(..., edge_m=25)`, its edge part worked in 2 m chunks so that no
   box-sized distance transform is made). Tidal holes and surveyed sea are not filled. Before rf-lxa.14 the fallback
   filled every no-data cell on the 8 m DEM's land: it put the 8 m DEM's 0.5 m flat over Te Waihora (its holes in four
   overlapping tile boxes: 320 km2) and over two tidal holes in Okarito Lagoon, and the shore rivers wandered across
   them. The correction at a cell depends only on the LiDAR and the 8 m DEM within about 1.2 km (taper, band,
   smoothing), so two overlapping tile boxes put the same fallback ground everywhere but near their own box edges
   (rf-lxa.14, [`nz1m-merge.md`](nz1m-merge.md)).
4. A **float32 copy** of this DEM is kept: the router fills in place, and gorge depth and the 152-500 m part of the
   sections read the unfilled DEM.
5. **Route** at 2 m (`lidarpipe.route_lean`, REC2 border outlets, less the exits the outlet check finds unfit: below
   and "The outlet check"), **accumulate** as uint32 cell counts, add the
   REC2 inflows at the box edge along their paths (held sparsely), take channels of 0.5 km2 and cut reaches every
   ~250 m of 20 m-smoothed length. A link of 3-6 path cells (its cells and the confluence cell below) takes the
   length of the cell path: the moving average would put all its vertices on one point, a reach of length 0 with no
   profile (rf-lxa.12; tiles that ran before have them, and the merge drops them, `nz1m-merge.md`).
6. **2 m pass**: each cell's first reach; per core reach the local sums (`local_km2`, mean and highest elevation,
   flat, hard rock, LiDAR and lake area) and the HAND counts at 1, 2, 5, 10 and 20 m; gorge depth (150 m maximum of
   the 10 m block maximum); seam distance; the 10 m local-catchment, HAND and area-code rasters, the 24 m hillshade.
7. **1 m pass**: the 1 m blocks along the reaches re-read in 8 km chunks (within 4 m of the profile stations, within
   200 m of the section stations), the next chunk read while the current one is measured. Long profiles: a station
   every 1 m of smoothed length on every link with a core reach, the lowest 1 m cell within 2 m and its water code;
   running minimum and steps per link (`lidarpipe.profile_steps`, given to the reach holding their middle).
   Sections every 25 m on core reaches of 1 km2 or more (`xsec1m.extract(..., search=10)`).
8. **Write** the files below and `tile.json` last (the done flag).

Areas in the tile are in-tile areas: local accumulation plus REC2 inflows at the box edge, as in the benchmark. They
pick the channels (0.5 km2) and the section reaches (1 km2), and are written as `area_tile_km2` (a check). No
area-dependent field is computed here.

## Outputs per tile (`data/nz1m/tiles/<qid>/`)

The files of `lidarspec.TILE_FILES` (the optional 10 m DEM is not written, as decided). Sizes on the three real tiles
(all about 1,010 km2 of land in the core):

| file | content | q11y15 MB | q24y33 MB | q25y32 MB |
|---|---|---:|---:|---:|
| `segments_core.gpkg` | core reaches: every `1m` / `2m` field but the `x1_*` (`lidarspec.tile_columns`), line simplified at 1 m | 4.6 | 6.1 | 5.2 |
| `x1_reach.arrow` | `gid` + every `x1_*` field, one row per core reach | 1.1 | 1.5 | 1.3 |
| `xsec.arrow` | raw sections, `lidarspec.SECTION_STORE` (~700 B per section) | 23.2 | 28.0 | 22.4 |
| `profiles.arrow` | 1 m long profiles, `PROFILE_STORE` (0.8 B per station) | 0.8 | 1.0 | 0.8 |
| `steps.arrow` | every step of 1 m or more, `STEP_STORE` | 0.23 | 0.04 | 0.05 |
| `local_catchment_core.tif` | 10 m, int64 gid of the first reach, over the box cells the tile owns | 1.1 | 1.2 | 1.2 |
| `area_code.tif` | 10 m, maximum of the in-tile area code, core | 8.1 | 8.1 | 7.3 |
| `hand_10m.tif` | 10 m, HAND in 0.25 m steps, core | 2.2 | 6.2 | 5.7 |
| `hillshade_24m.tif` | 24 m, core | 1.7 | 1.4 | 1.3 |
| `tile.json` | done flag, build id, counts, costs per step, inflows, lakes, holes, edges | 0.01 | 0.01 | 0.03 |
| **total** | | **43.1** | **53.6** | **45.1** |

Nothing else reaches the disk: the 8 m DEM is read into memory, the 1 m and 2 m data never leave it. The area code is
larger than the spec's 5.5 MB (deflate is already the best codec for it: every 10 m cell has its own area).

`tile.json` also holds what the merge needs: `inflows` (REC2 inflows used: position, area, REC2 id, snapped cell),
`lakes` (id, kind `hole` or `flat`, LiDAR level, km2, bbox, outlet point, outlet reach gid, `drains` = out / sink /
edge, the core reaches mostly on the lake), `holes_list` (every hole examined, filled or not, with its rim shares),
`edges` (core reaches that leave the core, reaches with an inflow), `lost_km2` (cells that reach no reach) and
`halo_owned_km2` (cells that drain to halo reaches: counted by the neighbour tile).

## The test tiles

- **`q11y15`** (a quarter of `x05y07`, West Coast: Hokitika gorge, Toaroha, Kokatahi, Whitcombe): the rf-lxa.2
  benchmark area. All land, all LiDAR, no hole. 4,018 core reaches (983 km).
- **`q24y33`** (a quarter of `x12y16`, Bay of Plenty: Kaimai Range, the Wairoa below McLaren Falls, Wairere Falls, the
  inner Tauranga Harbour). 5,664 core reaches (1,400 km).
- **`q25y32`** (the third tile allowed, `x12y16` again): Tutea Falls on the Kaituna is not in `q24y33`, so this quarter
  was run for it. It also holds Lake Rotorua, a 62 km2 no-data hole, the worst case for the lake fill and the flats.
  5,380 core reaches (1,330 km).

`q11y15` ran before two fixes (one reader pool per tile, memory freed early). Its outputs are the same, but its times
and memory are the older ones. `q24y33` was run again after the sea fix (below); its numbers are from that run.

## Measured cost per tile

| step | q11y15 s | GB | q24y33 s | GB | q25y32 s | GB |
|---|---:|---:|---:|---:|---:|---:|
| stream 1 m -> 2 m (1.44 G cells, 69-82 M cells/s) | 18.7 | 4.0 | 22.3 | 4.1 | 20.1 | 4.2 |
| 8 m DEM (fetched during the stream; the wait) | 3.6 | 3.7 | 8.2 | 3.2 | 6.5 | 3.2 |
| sea and lakes | 2.4 | 5.4 | 6.9 | 7.5 | 6.9 | 7.5 |
| fallback | 1.9 | 4.0 | 1.7 | 3.5 | 1.5 | 3.5 |
| raw copy, 10 m grids, hillshade | 6.6 | 6.3 | 9.6 | 5.9 | 7.5 | 5.8 |
| route (flood 157-170 s) | 181.6 | 5.8 | 177.7 | 5.3 | 194.9 | 5.4 |
| accumulate, inflows, area code, lake outlets | 11.4 | 7.6 | 11.9 | 7.1 | 11.3 | 7.1 |
| reaches | 2.8 | 7.5 | 2.9 | 7.0 | 2.2 | 7.1 |
| 2 m pass, rasters | 34.8 | 7.5 | 34.6 | 7.0 | 31.8 | 6.8 |
| 1 m pass (1.0-1.2 G cells re-read, 71-82 % of the box) | 87.4 | 8.0 | 65.0 | 4.9 | 60.3 | 4.9 |
| profiles, steps, x1 tables | 3.3 | 6.1 | 3.8 | 2.2 | 3.5 | 2.1 |
| write | 2.9 | 6.1 | 3.7 | 2.3 | 2.9 | 2.2 |
| **total** | **357** | **8.0** | **349** | **7.5** | **349** | **7.5** |

- **About 6 minutes and 7.5 GB per full tile.** The peak is below the ~10 GB limit, so the 32 km tile fits; no smaller
  tile is needed. The peak comes when the filled and raw 2 m DEMs, the codes, the directions and the uint32 counts
  are in memory together (accumulate), or when the hole labels and the sea or Lake Rotorua masks are (lakes).
  Disk written: the outputs, and the raw 2 m DEM while it waits (below; deleted when the tile ends).
- **Routing is half the time** (157-170 s of priority flood, single-threaded, as rf-lxa.2 measured: ~0.47 us per
  cell). Lake Rotorua's 60 M flat cells add only ~8 s (flats 19 s).
- **The stream** (rf-lxa.7): with the 2 x 2 block mean computed inside the 32 reader threads, the whole 38 km box
  reads in 18-22 s, against the benchmark's 81 s for 4.9 G cells. The target of < 60 s per full tile is met.
- **The 1 m re-read** touches 71-82 % of the box's cells (the corridor blocks are 512 m), about 1.1 G cells in 50-55 s.
  The first tile was slower (73 s): each 8 km chunk started a new thread pool and reopened every sheet. One pool now
  serves the whole tile. One read on `q24y33`'s first run hung for 115 s; reads now time out after 60 s and retry.
- Two memory fixes after the first tile: the cyclic garbage collector freed 3 GB of arrays (filled DEM, directions,
  reach raster) only at the end, and the reader threads' heaps kept ~2 GB. `nz1m.trim` (gc + `malloc_trim`) after
  the big frees brought the peak from 8.0 to 7.5 GB and the 1 m pass from 8.0 to 4.9 GB.
- **Under the 6 GB cap** (AGENTS.md rule 9, from 2026-12-02; the rebuild runs with `MemoryMax=6G`,
  `MemoryHigh=5900M`, `MemorySwapMax=2560M`) a full tile took ~35 min instead of ~23 min. The 2 m pass, with
  6.7 GB of grids, ran in swap: 280-600 s instead of 30-50 s. Two changes (rf-488) brought `q22y32` from 2322 to
  1689 s under the same cap, with every output file identical:
  - `_pass2m` takes the reach cells as the `body_cells` pairs, not the int32 reach raster of `seg_of_cell`. Its own
    int32 target grid holds `-3 - row` on reach cells (`seg_at` reads it back for the lake outlets), so the pass
    holds 1.4 GB less. pass2m went from 602 to 87 s.
  - The raw 2 m DEM waits on disk from the end of grids10 to the 1 m pass (`<tile>/_spill_zraw.npy`, written in
    64 MB pieces that leave the page cache, deleted after it is read back; `run_tile` also deletes it when a tile
    fails). Route, accumulate, reaches and pass2m hold 1.4 GB less (route peak 5.3 -> 3.75 GB).

### National estimate

`nz1m plan` finds **378 land tiles** of 32 km (a REC2 reach ends in the core), holding 258,000 km2 of land: **252
full-tile equivalents**. The design notes counted ~200 tiles; coastal tiles with little land are cheap, because
routing and reading scale with the valid cells. From the three tiles (`data/nz1m/analysis/estimate.json`: time and
disk per km2 of land, plus 20 s per tile that does not scale):

| | country |
|---|---:|
| time on this machine, one tile at a time | **~26 h** (routing ~13 h, 1 m pass ~5 h, 2 m pass ~2.4 h, stream ~1.5 h) |
| peak memory | **~7.5 GB** (box sized: the same on every tile; Rotorua-sized lakes add little) |
| kept outputs | **~12 GB** (sections ~6.2 GB, area code ~2 GB, HAND ~1.2 GB, reach lines ~1.3 GB) |
| transient disk | 1.4 GB per running tile (the raw 2 m DEM, rf-488) |

That is about 1.7x the earlier ~15 h, mostly the single-threaded flood on more tiles. Two tiles at a time would need
~15 GB, which this 15 GB machine does not have; a 32 GB machine could run three or four at once (~7-9 h).

## Results

### Against the rf-lxa.2 benchmark (`q11y15`)

(The benchmark's outputs, `data/analysis/lidar-bench/`, and the 8 m scan's tile `x05y07` are gone: `nz1m check` on
the four quarters of `x05y07` now reports only the tile's own zero-gradient share, with a note, until `lidar bench
stream` and `route` run again; the "today's national 8 m" rows were dropped from the check in rf-ek5.2. The tables
below are the record of the rf-lxa.6 run, 2026-11-27.)

Distance from the reach lines (reaches of 2 km2 or more, points every 10 m in the overlap with the benchmark's 1 m
sub-area) to the 1 m channel (the benchmark's 1 m routing), and the line's height above that channel (1 m mosaic
re-read at both points):

| lines | p50 / p90 m | >= 100 km2 | height above p50 / p90 m | share > 1 m above |
|---|---:|---:|---:|---:|
| **this tile job (2 m, simplified at 1 m)** | **0.77 / 4.95** | 2.1 / 15.5 | **0.00 / 0.14** | **1.7 %** |
| benchmark 2 m mean, sub-area box | 0.74 / 4.33 | 1.6 / 10.9 | 0.00 / 0.13 | 0.9 % |
| benchmark 5 m mean | 1.48 / 6.24 | 3.7 / 19.8 | 0.01 / 0.31 | 2.9 % |
| today's national 8 m reaches | 10.1 / 48.4 | 20.0 / 111 | 1.46 / 9.28 | 56.8 % |

The tile job reproduces the benchmark's 2 m lines. The 1 m simplification is not the cause of the small difference
(simplifying the benchmark lines the same way moves them 0.05 m). It is on the wide gravel beds, half on interpolated
water: there the D8 path in the flats depends on the box's outlets, and the reference 1 m channel was routed on the
same sub-area box as the benchmark's 2 m lines.

- **Zero-gradient reaches** (2 km2 or more, drop < 1 cm) in the `q11y15` core: 0.8 % of the length, against 0.6 % (5 m
  benchmark), 0.7 % (8 m LiDAR) and 4.8 % (today's 8 m DEM). In `q24y33` 4.0 % (lowland drains, tidal reaches) and in
  `q25y32` 29 % (the lakes: 1,219 core reaches lie on a lake).
- **Steps** against the rf-lxa.3 dry run (same lines, same rule) in the overlap: bed steps per km 18.5 / 14.8 / 6.6 /
  0.14 for 0.5-2 / 2-10 / 10-100 / >= 100 km2, against 18.5 / 14.5 / 6.1 / 0.19.

### Steps and OSM waterfalls

| tile | OSM falls in the core | within 30 m of a reach | with a step within 20 m | bed steps per km (0.5-2 / 2-10 / 10-100 km2) |
|---|---:|---:|---:|---|
| `q11y15` | 15 | 11 | 9 | 18.7 / 12.8 / 5.1 |
| `q24y33` | 15 | 15 | 10 | 2.2 / 1.6 / 0.6 |
| `q25y32` | 10 | 9 | 4 | 2.7 / 1.6 / 0.3 |

Big falls come out as tall steps: Wairere Falls (153 m) as a 73 m step 8 m away (the profile splits a fall at its
ledges), two West Coast falls of 81 m and 201 m as 82 m and 179 m steps, Price Falls (75 m) as 39 m, McLaren
Falls as a 9.8 m step. Falls the 1 m DEM smooths are missed: **Tutea Falls (7 m) is a 5.2 m drop spread over ~35 m**
(at most 0.8 m in any 4 m), so it is not a step; the reach's `steepest_50m_m_per_km` (115 m/km) shows it. The falls
far from any reach (Michele Falls 0.9 km; three others 49-329 m) are probably on side streams below 0.5 km2.

### The step riser rule on hydro-flattened water

The Bay of Plenty surveys flatten their rivers: on the **Wairoa below McLaren Falls** (grade 5 section, 2.4 km) 41 % of
the 1 m stations are hydro-flattened and 19 % planar; down to the core edge (10.5 km, the tidal reach) 62 % flattened.
The Kaituna from Okere to Trout Pool: 24 % flattened, 14 % planar.

- The flattened water comes as **treads separated by unflattened stretches**, not as treads joined by vertical risers.
  On the Wairoa there are 45 treads of 10 m or more; the median gap between two treads is 77 m of bed or planar
  stations, and the median level change between treads is 0.05 m. The Kaituna from Okere is a staircase of treads at
  269.02, 268.73, 267.68 and 266.99 m, each joined by a 20-40 m ramp.
- So the rule has little to do: **1 riser in `q24y33`, 0 in `q25y32` and `q11y15`** (the West Coast survey interpolates
  its water: 7-24 planar steps per tile). On the Wairoa the steps are 2 bed steps of 1.3 and 1.5 m on the section and
  4 down to the core edge; with a 0.5 m threshold the rule finds 1 riser there.
- **Near misses**: only 5 bed steps per tile have flattened water on one side (half of the 10 m above or below). One
  on the Wairoa (1.5 m: 70 % flattened below, 30 % above) is at a tread edge and may be a survey riser. If the rule is
  tuned after the pass (decision 10), "flattened on one side and the step's own stations bed" is the case to look at.
  The stored profiles allow it.

### The sea (`q24y33`)

The Bay of Plenty survey has data on Tauranga Harbour (flattened at -0.8 m) instead of leaving it empty, so on the
first run the box had no no-data cell: the harbour was no outlet and 19 core reaches ran across it. Setting surveyed
water outside the 8 m DEM's land to no data (1.8 km2 here) fixed it: the coast drains to the harbour (cells that reach
no reach 10.9 -> 17.9 km2), the network is otherwise unchanged (5,661 -> 5,664 core reaches). A tidal reach at -0.83 m
that the 8 m DEM counts as land stays as data; it is a `flat` lake record and its 22 reaches carry `lake`.

### Lakes (`q25y32`)

Lake Rotorua's 62.2 km2 hole is filled at 279.50 m (rim 99.7 % flattened, one level for 97 % of it), the same level
as the benchmark; with its flattened ring the lake record is 80.8 km2. Its outlet, (1,891,689, 5,783,831), carries
the whole catchment (504 km2 in the tile) and lies 33 m from the benchmark's Ohau Channel point. Lake Rotoiti (33.9
km2, flattened, no hole) drains at Okere into the Kaituna. 11 lakes in the tile, 1,219 core reaches on them.
Reaches on a filled hole have no 1 m station nearby, so `lidar_share` is low. Since rf-lxa.5 their `dem_source` is
`lake` (at least half of the stations on the fill; `dem_res_m` 2). The three tiles above ran before that and read
`8m` there; the merge sets `lake` for them in the national table (348 reaches in `q25y32`). Each lake record in
`tile.json` now also holds its polygon (`wkt`, the 10 m cells) and `touches_box`; flattened water below 1 m is listed
under `tidal`, not as a lake. `nz1m lakes survey` gives the polygons of tiles that ran before (rf-lxa.5).

## The outlet check (rf-lxa.15, 2026-11-30)

A box has no outlet but the sea and its REC2 border outlets: the box-edge cells within 96 m of where a REC2 reach
leaves the box. On the 8 m fallback a small one can take a big river. **The Pomahaka in `q07y04`** (no LiDAR;
[`nz1m-merge.md`](nz1m-merge.md), rf-lxa.14): the contour DEM spreads the 120 m contour across the valley floor as a
6.5 km sill (118.6-120.1 m) with a closed depression behind it (109.6 m), and the lowest way out of the depression
was the outlet of a 0.39 km2 stream (REC2 14293273) that leaves the box through its north halo edge at 118.58 m and
comes straight back in to join the river. `q07y04` sent the river's 1,105 km2 REC2 inflow, and its own valley floor
from the core edge to the sill's crest, back out of the box there; `q07y05`, whose box ends on the sill, sent the
river south. Each tile was right for its own box, so the edge stayed unresolved (1,270 km2).

**The rule** (`nz1m.outlet_check`, run after the fallback, before the route). The box's 8 m DEM is routed with the
REC2 border outlets (`nz.border_exits`) and every REC2 inflow is followed to where its path ends. An exit is no
outlet when its outlet cells take

- REC2 inflows of 10 km2 or more, and at least twice the exit's own REC2 area, that REC2 takes out of the box (or to
  the sea) more than 3 km (the halo) from there: a small stream takes a big river out of the box far from the
  river's own way out (two streams that leave side by side are no capture);
- at least 1 km2 of the core, and at least twice the exit's own area: the capture reaches into the tile's own cells
  beyond what the stream's own catchment can hold (an inflow taken straight back out where it enters changes
  nothing the tile keeps; a stream whose own catchment reaches into the core takes that part by right);
- and at least half of its 2 m outlet cells are on the 8 m fallback (no 1 m data after the stream, land in the 8 m
  DEM): the check works on the contour DEM, which is the tile's ground only there.

The unfit exits are dropped and the 8 m box is routed again (up to 4 rounds); the 2 m route then runs without them
(`nz.border_outlets(..., exclude=...)`). `tile.json` `outlet_check` holds the unfit exits and, per round, every exit
that takes a far inflow of 1 km2 or more (inflows, core km2, fallback share). Cost: one 8 m route of 22.6 M cells per
round, 13-16 s; no memory peak (3.1 GB at that point).

**Every tile's answer without running it.** The check reads only the 8 m DEM, REC2 and (for an exit that passes the
first two tests) the 1 m mosaic's cells on the box border, so `river-finder nz1m outlets [qid ...]` runs it for every
done tile (3 workers, < 1 GB each; 378 tiles in 34 min) and lists the tiles whose unfit exits differ from what they
ran with (`tile.json`; a tile run before the check ran with none) -> `data/nz1m/analysis/outlets.json`.

| stage of the national dry run | tiles | |
|---|---:|---|
| an exit passes the inflow test and takes 1 km2 of core | 44 | mostly on LiDAR: the Canterbury braided plains (`q12y12`: 3,482 km2 of core out through an 8 km2 stream on the 8 m DEM), coastal flats (`q08y03`: 707 km2 through a 0.37 km2 stream on the Clutha delta), river flats |
| ... and the core taken is more than twice its own area | 39 | `q04y08`'s Nurse Creek (19.7 km2) took 18.6 km2 of core: its own catchment; dropping it pushed the capture to the next stream for four rounds |
| ... and its outlet is on the fallback (the rule) | **4** | every other candidate's outlet is on LiDAR (share 0.0; the four: 1.0) |

| tile | unfit exit (REC2 km2) | REC2 inflows it took (km2) | from REC2's own exit | core taken |
|---|---|---|---:|---:|
| `q07y04` | 14293273 (0.39), north halo edge | 1,181: the Pomahaka (1,106) and its side streams | 26 km | 49.3 km2 |
| `q07y10` | 14176543 (11.9), west edge | 782: the Makarora (449), Wilkin (276), Craigie Burn (46) at the head of Lake Wanaka | 20 km | 86.9 km2 |
| `q09y07` | 14249789 (3.9), west edge | 576: the upper Taieri on the Maniototo (the Logan Burn's outlet, 147 km2, takes it next: its 61 km2 of core is within its own area, so it stays) | 21 km | 50.5 km2 |
| `q22y25` | 7226052 (0.52), north edge | 774: the Turakina | 16 km | 5.1 km2 |

Each takes one round (the 8 m box routed twice). **The four tiles were run again** (247-337 s, peak 7.19-7.37 GB,
13.5-34.8 MB). Each dropped exactly the exit the dry run named, and each had made the same capture at 2 m: the
captured inflow's path ran 155-4,975 cells before it left the box, and now 965-19,158 (the Pomahaka 485 -> 19,158:
over the sill, through the core, to the Clutha; the Makarora 4,975 -> 15,128; the Turakina 155 -> 11,044). In
`q09y07` the Taieri's path now runs about 2 km further before it leaves the box: on the 8 m DEM the Logan Burn's
outlet takes it next, which the rule keeps (the 61 km2 of core it takes is within its own 147 km2); the merge links
the Taieri across that edge as before. Core reaches: 4,256 -> 4,272, 3,652 -> 3,653, 4,835 -> 4,834, 4,789 -> 4,789.
The merge with them: [`nz1m-merge.md`](nz1m-merge.md) ("The Pomahaka and the q08 flats"). `nz1m outlets` over
all 378 tiles afterwards (46 min, alongside other work): 4 tiles with unfit exits, none to re-run (every tile's
`tile.json` agrees with the code).

**Chosen over** the other two rf-lxa.15 options, by their national dry runs (REC2 and the tiles' records only):
REC2-guided conditioning of the fallback (a running minimum burnt along larger REC2 reaches) changes the ground of
every tile with fallback under a REC2 river (105 tiles have more than 1 km2 of fallback, 82 more than 100 km2) and
cuts trenches along REC2 lines that do not follow the contour DEM's floors; a REC2-only seed rule ("a REC2 exit whose
path comes straight back into the box is no outlet": the 0.39 km2 stream re-enters 65 m on) changes the outlets of
349 tiles, and 157 even when narrowed to streams that rejoin a river ten times their size and 100 km2 or more within
500 m: transit exits are everywhere along box edges and nearly all are harmless.

## Deviations from the spec, and why

- **`segments_core.gpkg` does not repeat the `x1_*` fields.** The 119 section summaries are in `x1_reach.arrow`
  (one row per core reach, key `gid`), as `lidarspec.TILE_FILES` lists that file; repeating them in the GeoPackage
  would double the file for nothing. `lidarspec.tile_columns()` is the contract and the test checks it.
- **`x1_rough` and `x1_dropconc`** come from the reach's stored 1 m profile (`lidarpipe.reach_profile`, every core
  reach), as rf-lxa.4 says for the national pass; `x1_grad1m` and `x1_prof_len` from the section points
  (`xsec1m.long_profiles`), as in the study.
- **`down_gid` is not written**: it is a merge field. The merge sets it from `down_seg`, `exits_core`, `end_x`,
  `end_y` and the lake records.
- **Lakes before the national lake table**: each tile fills its holes at its own rim level and reports them. A lake
  split by tiles can then get two levels until rf-lxa.5's table exists; the job reads it when it does, and
  `nz1m lakes build` lists the tiles to re-run ([`nz1m-merge.md`](nz1m-merge.md)).
- **Hydro-flattened lakes** (no hole) are found per tile: 10 m cells with at least half of their 1 m cells
  flattened, in components of 0.1 km2 or more, or touching a filled hole. Wide flattened river treads can pass this
  test; they are `kind = flat` in the lake records, so the merge can drop them.
- **The fallback's smooth part** is worked on a 10 m grid (the edge part on the 2 m grid). Against
  `seam_correct` worked at 2 m it differs by less than 0.12 m within 150 m of the seam (test).
- **The sea mask is new** (not in the spec): surveyed water outside the 8 m DEM's land and below 10 m becomes no
  data (`nz1m._mask_sea`, code `W2_SEA`), see "The sea" above. Without it a flattened harbour is no outlet.
- **Section reaches are chosen by the in-tile area** (`area_tile_km2` >= 1 km2), the only area the tile has. Near the
  box edge, where an in-tile area can be short, a reach of just over 1 km2 can be missed; after the merge they can be
  added from a re-read if needed (rare: inflows cover the rivers entering the box).
- **`seam_dist_m`** sees only seams inside the box: a seam more than 3 km outside the core is reported as farther
  than it is (capped at 5 km anyway).

## The merge (rf-lxa.5)

The national lake table and the merge that use these outputs are in [`nz1m-merge.md`](nz1m-merge.md): reaches that
leave a core are stitched to the next tile's reach on the same 2 m cell, lakes are single nodes, and every reach's
area comes from network accumulation of `local_km2` (`area_tile_km2` is the check). Cells that drain to halo
reaches are counted by the neighbour (`halo_owned_km2`); cells that reach no reach before the sea or the box edge are
`lost_km2`.

## Reproduce

```bash
uv run pytest -q tests/test_nz1m.py
uv run river-finder nz1m plan
uv run river-finder nz1m tile q11y15 q24y33 q25y32     # ~6 min and < 8 GB each, ~50 MB each
uv run river-finder nz1m check q11y15 q24y33 q25y32    # + data/nz1m/analysis/estimate.json
uv run river-finder nz1m outlets                       # the outlet check of every done tile (rf-lxa.15, ~35 min)
```
