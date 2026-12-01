# Rain gauge scaling (rf-t26.5, rf-t26.13, rf-t26.16, rf-t26.7, rf-t26.20, rf-t26.18, rf-t26.19, rf-t26.22)

The ECMWF rain the site shows (the observed proxy and the next-24-h forecast, `docs/live-rain.md`)
comes from a 9 km model. Over steep terrain it misses part of the orographic rain, and elsewhere it can
over-forecast. Per scaling zone, the gauges of the regional councils (`docs/rain-gauges.md`) say by how
much: over the last 30 days, the factor is the gauge rain divided by the ECMWF rain in the gauges' 0.1°
cells. Local totals are scaled by it. The published files are not scaled yet (see "Publishing").

A scaling zone is a network region, or part of one: Canterbury is split at 15 km from the main
divide into **Canterbury divide** and **Canterbury east** (rf-t26.16, "Zones" below). Tasman and the
West Coast stay one zone each: the splits that looked useful there did not hold on a second, independent
window (rf-t26.18, rf-t26.19, "Second window" below). Gauges that are probably down (dry while their
neighbours and ECMWF are wet) are left out ("Likely outages"), and so are the hours of a wet event that
a gauge badly under-read ("Under-read events").

**Validated on two West Coast storms** (rf-t26.7, `docs/rainfall-validation-westcoast-2026-11.md`):
raw ECMWF had 94-95 % of the gauge rain. The West Coast factor in use (0.906, version 1) made both storms
about 10 % worse, and its successor (the 30-day ratio, 1.007) gives the same result as raw. The West
Coast errors are spatial (central Westland low, north and south high, ±30-50 % by catchment), so no zone
factor removes them. The Canterbury divide factor (1.195) removed a -16 % bias in the November storm,
also out of sample.

Code: `src/river_finder/rainfall/scaling.py` (its docstring is the reference),
`src/river_finder/rainfall/zones.py` (the zones) and `src/river_finder/rainfall/omarchive.py` (the
Open-Meteo archive reader). Config: `[scaling]`, `[scaling.ecmwf]`, `[scaling.divide]` and
`[[scaling.zones]]` in `config/rainfall.toml`. Tests: `tests/test_rainfall_scaling.py`,
`tests/test_rainfall_omarchive.py`.

```bash
uv run river-finder rain gauges          # gauge hours (incremental, ~6 min)
uv run river-finder rain zones           # catchment -> scaling zone (after a national rebuild or a zone change)
uv run river-finder rain scale           # cell store, copies, outages, under-read events, factors; re-scales the buffers
uv run river-finder rain ecmwf           # new buffers, scaled with the current factors
uv run river-finder rain totals          # local upstream totals (scaled)
uv run river-finder rain status          # includes the factors and the cell store
uv run river-finder rain scale --days 30 --now 2026112203 --force --no-fetch   # options
uv run river-finder rain scale --data ROOT --config CONFIG --now 2026102203   # an older window, in a copy of the
                                         # data root (the archive fills what the run readers lack; see "The grid side")
uv run river-finder rain validate --event 2026111412 2026111712 --region "West Coast"   # one past storm (rf-t26.7)
uv run river-finder rain validate --event 2026102412 2026102712 --no-underread         # the same without rf-t26.20
```

## Method

1. **Window.** The 30 x 24 whole UTC hours (hour ending) up to "now", or up to the newest gauge hour
   when the gauge cache is older (`[scaling] days`).
2. **Gauge side.** `gauges_hourly.npz`. A gauge hour counts when its state is good or raw
   (`state <= 1`: suspect and missing hours are left out), and is not in a likely outage or an
   under-read event (step 4).
3. **Copies of one station (rf-t26.13).** Some stations are in the files of two councils. Gauges
   within 3 km of each other (`dedupe_km`) are compared over every hour the gauge cache holds. If at
   least 10 of their common usable hours have rain at either gauge (`dedupe_min_wet_hours`), and at
   least 95 % of those hours agree within 0.05 mm (`dedupe_equal_share`, `dedupe_equal_mm`), the two
   gauges are copies. Groups
   of copies count as one station. The copy kept is the one with more usable hours in the window.
   On a tie, the kept copy is the one whose council's home region (`[gauges.councils.*] region`)
   holds the gauge, then the one with more quality-coded (good) hours, then the lower id. Each group
   records the kept copy, the dropped copies, the reason and the pairwise checks. Distinct gauges
   within 100 m (`colocated_m`) are listed with the hourly lag that matches them best. Both of them
   count.
4. **Likely outages (rf-t26.16).** A gauge that is down reads dry. A spell of at least 24 dry (or
   unusable) hours is left out when at least 2 other gauges within 25 km have a median of at least
   20 mm over its dry hours and ECMWF has at least 20 mm in its cell ("Likely outages" below).
   **Under-read events (rf-t26.20).** A gauge that recorded less than 20 % of both its neighbours'
   median and ECMWF in a wet event (50 mm in 24 h, 75 mm in 48 h or 100 mm in 72 h at both) has the
   event's hours left out ("Under-read events" below).
5. **Zones (rf-t26.16).** Each gauge is placed in the zone of its network region, or, in a split
   region, in the near or far zone by its distance to the main divide ("Zones" below).
6. **Grid side.** `<rain>/scaling/ecmwf_cells.npz` holds ECMWF's hourly mm at every gauge cell (189
   cells) for `keep_days` (40). Each run of `rain scale` fills it incrementally with the rule of the
   observed proxy: each hour comes from the newest run that has published it within `[ecmwf]
   obs_leads` (1-18 h). So settled hours come from leads 1-6, and an hour first taken at a longer
   lead (the newest hours) is replaced when the next run has it. For each run, the readers are tried
   in `[scaling.ecmwf] readers` order: Open-Meteo first (the reader of the live buffers), then ECMWF's
   own 0.1° GRIB files on AWS (3-hourly steps split evenly into hours, which only matters at the
   window's edges and at gauge hours left out). Each
   value records its reader, run and lead. Last, Open-Meteo's time-series archive
   (`openmeteo-archive`, rf-t26.22) fills the cell-hours that no run-based reader has: windows older
   than the GRIB files ("The grid side" below). It has no run or lead (both stored as -1) and never
   replaces a value. A gauge is a point and a cell is 0.1°, so the factor is
   a regional ratio of sums, never a per-gauge correction.
7. **Factor.** Per zone, the usable gauges are the gauges that are not a dropped copy, have a cell
   and have at least 80 % (`min_usable`) of the window's hours both usable at the gauge and valued at
   the cell. Then

       ratio = sum(gauge mm) / sum(ECMWF mm at the gauges' cells)

   over exactly those hours (one sum over all gauges and hours, so the wet gauges weigh most).
8. **Guard rails**, in order:
   - the cell store covers less than `min_usable` of the window (ECMWF unreachable): nothing changes;
   - fewer than 3 usable gauges in the zone (`min_gauges`): factor 1, version 0;
   - mean total below 30 mm per gauge at the gauges or in the grid (`min_gauge_mm`, `min_grid_mm`): the
     current factor is held (a dry month says nothing about the bias);
   - the ratio is clamped to [0.5, 2.0] (`clamp`);
   - one update moves the factor by at most x1.25 or /1.25 (`max_step`), so a new ratio takes a few
     days to reach;
   - a change below 2 % (`min_change`) keeps the current factor and version;
   - a zone gets at most one new version per 20 h (`min_update_hours`; `--force` overrides), so an
     hourly run does not move the factor every hour.
9. **Checks** reported with every region, but not used: the median and quartiles of the per-gauge
   ratios (gauges with at least half of `min_grid_mm` in their cell), and the ratio of sums without the
   10 % highest and lowest per-gauge ratios (10 or more gauges). Also the sums per council.

Zones are the regions of the reach network (the river-guide regions of the segment table, which follow
the councils), except a region listed in `[[scaling.zones]]`, which is two zones. The gauges' regions
use the same names (`docs/rain-gauges.md`, "Regions"). Zones without gauge councils yet (the North
Island, Southland, ...) and zones with fewer than 3 gauges (Marlborough and Otago now) stay at factor
1, version 0. The factor applies to every catchment of its zone, upstream of the gauges or not.

## Zones (rf-t26.16)

**The rule.** `[[scaling.zones]]` splits a region in two by distance to the main divide. Catchments
(by their reach's point in the segment table) and gauges within `divide_km` of the divide are zone
`near`, the others zone `far`:

```toml
[scaling.divide]                 # the main divide: the border of the west regions with the east regions
west = ["West Coast", "Tasman"]
east = ["Canterbury", "Otago"]

[[scaling.zones]]
region = "Canterbury"
divide_km = 15.0
near = "Canterbury divide"
far = "Canterbury east"
```

The divide is the outline of the West Coast and Tasman where it runs within 50 m of Canterbury or
Otago, from the council polygons the network's regions come from (`national.region_filters`),
simplified to 50 m: one line of 609 km from the Spenser Mountains (172.72° E, 42.10° S, where Tasman,
Canterbury and Marlborough meet) past Lewis, Harper, Arthur's, Whitcombe and Haast passes to the
Otago-Southland boundary (168.34° E, 44.50° S). Distances are in NZTM.

**Why.** One Canterbury factor (0.72 on 2026-11-22) mixed two regimes. By distance to the divide
(30 days to 2026-11-22 03:00Z, likely outages left out; the halves are the first and last 15 days):

| distance to the divide | gauges | gauge / ECMWF (ratio of sums) | 1st / 2nd half | median per gauge | median elevation |
|---|---|---|---|---|---|
| <= 15 km | 11 | 1.20 | 1.19 / 1.21 | 1.04 | 810 m |
| 15-30 km | 8 | 0.58 | 0.63 / 0.52 | 0.55 | 738 m |
| 30-50 km | 14 | 0.44 | 0.49 / 0.38 | 0.40 | 552 m |
| 50-80 km | 32 | 0.49 | 0.40 / 0.55 | 0.41 | 418 m |
| 80-120 km | 33 | 0.53 | 0.38 / 0.63 | 0.47 | 181 m |
| > 120 km | 10 | 0.57 | 0.62 / 0.52 | 0.59 | 128 m |

ECMWF's 9 km orography spreads the divide's rain east, into the foothills and basins: there the gauges
see half of the model's rain. Close to the divide the model is about right or low. It is not the
gauges' elevation: at 700-1200 m, the 9 divide gauges see 1.10 x ECMWF and the 19 east gauges 0.61 x.
The 11 divide gauges are Mount Byrne (0.1 km from the divide, 2.33), Clough Memorial (1.47),
Carrington (1.41), Arthur's Pass EWS and Arthur's Pass (1.01, 1.04), Maling Pass (0.93), Aoraki/Mt
Cook (1.06), Mistake Flats (0.81), Ranger Stream (1.04), Clyde (0.57) and Cassinia Moraine (11.2 km,
1.00). The nearest east gauges are Bull Creek (17.3 km, 0.83) and Grasmere (17.5 km, 0.47), so any
threshold from 11.3 to 17.3 km gives the same gauges; 15 km is under two grid lengths of the model.

**Candidates compared.** Each split was scored by how well the zone factors predict each gauge's
total: the RMS of log(gauge / (factor x ECMWF)) over the gauges with >= 30 mm in their cell, in sample,
with the factors from one 15-day half applied to the other half (half CV), and leaving each gauge out
of its zone's factor (LOGO). Gauge elevations are from the LINZ 8 m DEM at each gauge, the flood
climate is the median specific mean annual flood (H&C 2018) of the 0.5-30 km² REC1 reaches in the
gauge's cell. Canterbury, 108 gauges (distances to a 200 m strip along the border; the stored line
differs by at most 0.22 km, which moves one gauge across 30 km):

| zones | gauges: ratio (1st / 2nd half) | in sample | half CV | LOGO |
|---|---|---|---|---|
| one zone | 108: 0.72 (0.75 / 0.70) | 0.614 | 0.715 | 0.620 |
| **<= 15 km of the divide / beyond** (also 12 km) | **11: 1.20 (1.19 / 1.21); 97: 0.51 (0.47 / 0.54)** | **0.472** | **0.575** | **0.479** |
| <= 10 km / beyond | 10: 1.21; 98: 0.52 | 0.478 | 0.580 | 0.485 |
| <= 20 km / beyond | 13: 1.15; 95: 0.50 | 0.477 | 0.582 | 0.484 |
| <= 30 km / beyond | 20: 1.03; 88: 0.49 | 0.498 | 0.607 | 0.506 |
| ECMWF cell >= 250 mm in the 30 days | 11: 1.17; 97: 0.51 | 0.484 | 0.584 | 0.492 |
| long-term flood climate: NIWA specific mean annual flood of the cell >= 2.5 m³/s/km² | 9: 1.21; 99: 0.52 | 0.482 | 0.582 | 0.489 |
| gauge elevation >= 800 m (8 m DEM) | 20: 1.03; 88: 0.59 | 0.558 | 0.657 | 0.568 |
| three zones: <= 15 / 15-60 / > 60 km | 11: 1.20; 33: 0.46 (0.51 / 0.42); 64: 0.55 (0.43 / 0.63) | 0.464 | 0.621 | 0.475 |

The split by distance to the divide is the best of the two-zone splits on all three scores, and it
is a fixed line (no 30-day window or rain band decides the zones, so they do not drift). A third zone
fits the window a little better but predicts the other half worse: the middle and outer bands swap
order between the halves. The MfE mean annual rainfall grid is not reachable from here
(`docs/data-sources.md`); the NIWA flood statistics are the long-term climate at hand, and they give
nearly the same split.

**West Coast and Tasman stay one zone each.** West Coast (41 gauges): the gauges within 12 km of the
divide see 1.25 x ECMWF (6 gauges) and the others 0.92 x, but that is the gauges' elevation: the
high ones (Mt Browning, Ripplerock, Cropp, Tuke Hut: 950-1370 m) see 1.23-1.59, the valley gauges
just as close to the divide 0.67-1.15 (Haast at Moa Creek, Waiho at SH6, Roaring Billy, Cron Creek).
A cell holds both, so a cell factor cannot follow it, and the scores improve by 4-9 % only (one zone:
0.356 half CV; <= 12 km: 0.332; elevation >= 600 m: 0.325). Tasman (67 gauges): the inland basins
25-55 km from the divide (Matakitaki, Maruia (2), Tiraumea, Howard, Gowan, Rotoiti, Murchison, Buller at
Longford, Motupiko, Motueka Gorge, Matiri: 12 gauges) see 0.73 x (0.75 / 0.71 in the halves), the
rest 1.12 x; the half-CV score improves by 10 % (0.331 to 0.297). That is a real pattern (the lee of
the West Coast ranges), but the line would be fitted to this window: to be checked with a second
window before it gets a zone (one more `[[scaling.zones]]` table, `divide_km = 60`). Checked on the 30
days to 2026-10-22 (rf-t26.18, "Second window" below): it does not hold, and neither do the West Coast
splits (rf-t26.19).

**Zone map.** `rain zones` writes `<rain>/scaling_zones.npz` (+ `.json`, 0.5 MB): the zone of every
catchment row (`zone_of`), each zone's region, the catchments' distance to the divide in split
regions, the divide line (to place gauges) and the rule. Live: 17 zones; **Canterbury divide**
19,481 catchments, 5,388 km² (12 % of Canterbury): a band along the divide from the Spenser Mountains
(upper Waiau, Boyle, Lewis, Hope, Clarence headwaters) past the Hurunui South Branch, the Poulter, the
upper Waimakariri (Arthur's Pass, Edwards), the Wilberforce, the upper Rangitata (Havelock, Clyde,
Lawrence) and the Godley to Aoraki/Mt Cook and the Hopkins and Dobson headwaters; **Canterbury east**
182,165 catchments, 38,929 km²: the foothills, the high country basins (Mackenzie, Lees Valley) and
the plains. A reach whose catchment crosses the line has both zones upstream: the lower Waitaki
(11,785 km² upstream) gets Canterbury divide, Canterbury east and Otago.

**History.** Zone names are the ids of the factor history. On the first `rain scale` with the
split, the Canterbury factor was closed: history record 4 (`status: closed`, factor 1 version 0,
previous 0.800 v1, `replaced_by` the two zones, the reason), and `factors_ecmwf.json` keeps it under
`closed` with its last factor, versions and record. The new zones start from factor 1, version 0, so
their first factor is version 1 (records 5 and 6). A zone that is listed again continues above the
versions it had (`max_version + 1`). The zone of every gauge in a split region and its distance to the
divide are in `last_update.gauge_zones`.

**When the zones change** (a new `[[scaling.zones]]`, another `divide_km`) or the network does: run
`rain zones`, then `rain scale`, and refresh the `rain-inputs` branch (`docs/live-rain.md`): the job's
buffers keep their factors per zone, so `rain inputs` copies the zone file. `rain scale` and `rain
ecmwf` (with a factor file) refuse a missing or stale zone file; without factors (the hourly job
today) a missing one means one zone per region and a note. A saved buffer of other zones is moved to
the current ones (`HourlyBuffer.rezone`: unscaled until the factors are applied again).

## Second window for Tasman and the West Coast (rf-t26.18, rf-t26.19)

Checked on 2026-11-30. On the window of rf-t26.16, two more splits looked useful: a Tasman inland zone
(the 12 inland-basin gauges 0.73 x ECMWF, the rest 1.12 x) and a West Coast split by latitude or by
orographic band (central 1.08, north 0.94, south 0.91, rf-t26.7). Both were to be checked on a second
window before a zone is added. **Result: neither split holds on an independent window. No zone is
added**, so `[[scaling.zones]]`, the zone file and the `rain-inputs` branch do not change.

**The rule, fixed before the second window was evaluated.** A split is added only if, on window 2,
(1) it improves the leave-one-gauge-out (LOGO) score by at least 5 % against one zone, (2) each of its
zones has at least 3 gauges, and (3) each zone's factor (ratio of sums) is on the same side of 1 in both
windows and in all four 15-day halves. Eligible: Tasman <= 60 km of the divide / beyond (`divide_km =
60`), West Coast by latitude north / central / south (42.6° S and 43.3° S, the bands of rf-t26.7), West
Coast central / north + south, and West Coast <= 12 km of the divide / beyond (the orographic band of
rf-t26.16). Other thresholds (Tasman 50 and 70 km, West Coast 20 and 30 km) are reported, but they are
not eligible: they would be chosen on window 2. `wcrc:Taipo Rv @ SHB` is left out of the West Coast
scores in both windows: WCRC lists it 46 m from Tuke Hut, so its cell, latitude and distance are
not known ("Duplicates" below). With it, the central band is 1.10 instead of 1.13 in window 1 and 1.13
instead of 1.14 in window 2, and the scores change by 0.01 at most. No decision changes.

**Windows.**

| | window (hours ending, UTC) | gauges | grid side |
|---|---|---|---|
| window 1 (rf-t26.16) | 2026-10-23 04:00 .. 11-22 03:00 | the live cache of 2026-11-22 | the live cell store (GRIB and Open-Meteo) |
| **window 2** (independent: it ends 24 h before window 1 starts) | 2026-09-22 04:00 .. 10-22 03:00 | WCRC and TDC, fetched 2026-11-30 | Open-Meteo's time-series archive |
| window 3 (information only: 22 of its 30 days are in window 1) | 2026-10-31 01:00 .. 11-30 00:00 | the same fetch | the same archive |

The halves are the first and last 15 days. Window 2 was drier: 88 mm per Tasman gauge (167 mm in
window 1) and 240 mm per West Coast gauge (593 mm). Its first half had 22 mm per Tasman gauge, below
the 30 mm guard of `rain scale` (`min_gauge_mm`), so the Tasman ratios of that half say little.

**Gauges for window 2.** `rain gauges --days 72` (2026-09-19 08:00Z .. 11-30 07:00Z) wrote to a separate
data root, so the live cache and factor files were not touched: `data/analysis/rain-zones-w2/root`
(a copy of the live gauge cache, links to the national files and the zone file) with a copy of the
config (`keep_days = 80`, `inactive_days = 75`, `[scaling] keep_days = 80`, `apply = false`). Hilltop
keeps the history: 60 WCRC and 81 TDC gauges, with 99.9 % and 100 % of window 2 usable (15.7 min, 27 MB,
27 TDC retries). ECan's portal has hourly data for the last month only, so window 2 has no Canterbury
gauges. Tasman and the West Coast do not need them. The under-read rule uses gauges on the same side of
the divide only, and the outage rule loses the Canterbury neighbours of a few gauges near Arthur's Pass.

**ECMWF for window 2.** The 0.1° GRIB files start with the 2026-10-20 06z run, and Open-Meteo keeps
its run files for about 8 days, so the readers of `rain scale` do not reach September. Open-Meteo's
time-series archive does: `s3://openmeteo/data/ecmwf_ifs/precipitation/chunk_<n>.om`, the same O1280
`precipitation` as hourly series of 504 h per file (~860 MB, stored in chunks of 6 points x 504 h). The
value at index `i` of chunk `n` is the rain of the hour ending `504 n + i` hours after the epoch. The 522
O1280 points that the bilinear stencils of the 189 gauge cells need cost 14 MB per file (64 range
requests, 30 s). Chunks 986-989 (2026-09-10 .. 12-03, 56 MB, 2 min) went into a cell store in the
separate root. Checks on window 1:

- On the 36,855 cell-hours that the live store has from Open-Meteo, the archive is identical (100 %
  within 0.05 mm, ratio 1.0000). So the archive holds each hour from the newest run, as the observed
  proxy does. On the 99,225 GRIB cell-hours, archive / GRIB = 0.996 (the reader mix, "The grid side"
  below), and the hourly mean of the cells has r 0.99 at lag 0 (0.96 at ±1 h).
- Window 1 scored on the archive instead of the live store gives the same zone ratios and scores within
  0.01 (Tasman inland 0.73, rest 1.12; LOGO -17.6 % instead of -17.7 %).
- Gauges against the archive in window 2: the best lag is 0 h (pooled hourly r 0.69 in Tasman, 0.74 on
  the West Coast; window 1: 0.67, 0.77).

`rain scale --no-fetch --now 2026102203` in that root: the same 8 stations with two copies as live (the
kept copy differs for Arthur's Pass EWS, which has no ECan hours in window 2, and for Maruia at
Shenandoah). Likely outages: Kokatahi and Smyth Hut are dry for the whole window (1315 h, from the start
of the cache to 13 November), and Colliers Ck has three dry spells in it. All three drop out.
Under-read: HY Matiri at Lake Outlet on 13-14 October (10 mm in 20 h against 70 mm at its neighbours and
58 mm in its cell). The current zones on window 2: **West Coast 1.082** (43 gauges, Taipo included),
**Tasman 1.000** (67 gauges), against 1.017 and 1.037 in window 1.

**Scores.** As in "Candidates compared" above: the RMS of log(gauge / (factor x ECMWF)) over the gauges
with >= 30 mm in their cell, in sample, half CV (the factors of one half applied to the other half) and
LOGO (each gauge left out of its zone's factor). A zone with fewer than 3 gauges has factor 1.

Tasman (67 gauges in both windows; inland = <= 60 km of the divide: Matakitaki, Maruia (2), Tiraumea,
Howard, Gowan, Rotoiti, Murchison, Buller at Longford, Motupiko, Motueka Gorge, Matiri):

| zones | window 1: ratio (1st / 2nd half) | window 2: ratio (1st / 2nd half) | LOGO, window 1 | LOGO, window 2 | half CV, window 1 / 2 |
|---|---|---|---|---|---|
| one zone | 1.04 (1.02 / 1.05) | 1.00 (0.64 / 1.23) | 0.253 | 0.358 | 0.331 / 0.728 |
| **<= 60 km / beyond** | inland 12: 0.73 (0.75 / 0.71); rest 55: 1.11 (1.10 / 1.14) | inland 12: 0.93 (0.76 / **1.06**); rest 55: 1.02 (**0.61** / 1.27) | 0.208 (-17.7 %) | 0.362 (**+1.3 %**) | 0.297 / 0.736 |
| <= 50 km / beyond (not eligible) | 9: 0.73; 58: 1.09 | 9: 0.99 (0.84 / 1.09); 58: 1.00 | 0.223 (-11.6 %) | 0.361 (+0.9 %) | 0.312 / 0.747 |
| <= 70 km / beyond (not eligible) | 15: 0.77; 52: 1.12 | 15: 0.97 (0.79 / 1.11); 52: 1.01 | 0.214 (-15.4 %) | 0.362 (+1.3 %) | 0.300 / 0.746 |

West Coast (Taipo left out: 40 gauges in window 1, 42 in window 2):

| zones | window 1: ratio (1st / 2nd half) | window 2: ratio (1st / 2nd half) | LOGO, window 1 | LOGO, window 2 | half CV, window 1 / 2 |
|---|---|---|---|---|---|
| one zone | 1.03 (1.03 / 1.03) | 1.08 (0.99 / 1.16) | 0.343 | 0.253 | 0.351 / 0.332 |
| **latitude N / C / S** | N 21: 0.94 (0.98 / 0.89); C 14: 1.13 (1.12 / 1.16); S 5: 0.91 (0.89 / 0.94) | N 22: **1.07** (1.04 / 1.10); C 14: 1.14 (1.00 / 1.24); S 6: 0.98 (0.81 / **1.17**) | 0.339 (-1.4 %) | 0.261 (**+3.2 %**) | 0.337 / 0.340 |
| **latitude C / N + S** | C 14: 1.13; N+S 26: 0.93 (0.94 / 0.91) | C 14: 1.14; N+S 28: **1.05** (0.98 / 1.11) | 0.330 (-3.9 %) | 0.255 (**+1.0 %**) | 0.332 / 0.329 |
| **<= 12 km of the divide / beyond** | near 6: 1.25 (1.24 / 1.27); far 34: 0.95 (0.95 / 0.95) | near 6: 1.23 (1.06 / 1.34); far 36: **1.055** (0.97 / 1.12) | 0.324 (-5.8 %) | 0.251 (**-0.6 %**) | 0.327 / 0.328 |
| <= 20 km / beyond (not eligible) | 14: 1.09; 26: 0.94 | 15: 1.13; 27: 1.05 | 0.336 (-2.2 %) | 0.255 (+0.9 %) | 0.337 / 0.334 |
| <= 30 km / beyond (not eligible) | 18: 1.06; 22: 0.96 | 19: 1.08; 23: 1.09 | 0.343 (-0.1 %) | 0.259 (+2.5 %) | 0.346 / 0.337 |

In bold: what fails the rule. The central band's first half in window 2 is 1.003 (103 mm against 103
mm per gauge), just above 1.

**Decisions.**

- **rf-t26.18, Tasman inland: not added.** On window 2 the split makes LOGO 1.3 % worse (rule: 5 %
  better), and both zones change side in a half (inland 1.065 in the second half, the rest 0.61 in the
  dry first half). The direction stays: in every half with enough rain, the inland gauges are lower than
  the rest. But the size does not stay: inland / rest is 0.65 in window 1 and 0.92 in window 2. In
  window 2 the upper Buller and Maruia gauges are at or above ECMWF (Matakitaki 1.20, Howard 1.37, Gowan
  1.15, Maruia at Shenandoah 1.04; in window 1 0.70-0.83). Matiri at Lake Outlet (0.28 in window 2, 19
  mm against 67 mm) looks partly failed. Without it, the inland zone is 0.97 in window 2, so it does not
  change the decision. Window 3 (information only) repeats window 1 (inland 0.72, rest 1.21, LOGO -21.9
  %), because it shares 22 days with it. So the inland contrast belongs to the wet westerlies of late
  October and November, and the drier weeks before them did not show it.
- **rf-t26.19, West Coast by latitude or orographic band: not added.** No candidate improves LOGO on
  window 2 (-0.6 % to +3.2 %; rule: -5 %). In window 2 the whole coast is higher (1.08 against 1.03),
  and the north and the far-from-divide gauges move above 1 with it. The central band (1.13, 1.14) and
  the 6 gauges within 12 km of the divide (1.25, 1.23) are the highest in both windows. rf-t26.16 traced
  the near-divide excess to the high gauges among them ("Zones" above), and a cell factor cannot follow
  that.
- **Per gauge, much of the error persists.** Between windows 1 and 2, r of log(gauge / ECMWF) is 0.64
  over 40 West Coast gauges and 0.49 over 66 Tasman gauges. This points to the site and its place in
  the cell, not to the zone means. A zone factor stays a regional ratio of sums. A correction
  per gauge or per cell is a different method (not planned here).

**Reproduce** (local, gitignored): `data/analysis/rain-zones-w2/` holds the root, the config copy, the
logs (`gauges_run.log`, `scale_w2.log`), the scripts (`scripts/om_archive.py`, the archive reader's
prototype, now `rain scale`'s third reader, rf-t26.22;
`scripts/zone_eval.py`, the scores; `scripts/cmp_store.py`, `scripts/lag.py`, the checks) and the
results (`results/`: one `.json` and `.txt` per window, `rule.txt`).

## Likely outages (rf-t26.16)

A tipping-bucket gauge that is down reads dry: a record that does not arrive is a dry hour. ECan's
event gauges have no row for a dry hour, so a dead gauge whose site still reports looks the same as a
dry one (`docs/rain-gauges.md`, "Dry hours have no row"); the portal's "last sample" only catches a
site that stopped reporting (the hours after it are already missing). Glynn Wye's last sample was an
hour old, but it had recorded nothing for 24 days. WCRC's Hilltop records have the same blind spot.

The rule (`scaling.find_outages`, over every hour the gauge cache holds): a **spell** is a run of
hours that are dry (usable, 0 mm) or unusable at a gauge, with at least `outage_min_hours` (24) dry
hours. Its neighbours are the other gauges within `outage_km` (25 km; dropped copies left out) with a
value in at least 80 % of the spell's dry hours. The spell is a likely outage when at least
`outage_min_neighbours` (2) neighbours qualify, their median rain over those hours is at least
`outage_neighbour_mm` (20 mm), and ECMWF has at least `outage_grid_mm` (20 mm) in the gauge's cell.
Both must be wet: a gauge that is dry next to one wet gauge, or that only the model calls wet, is not
marked. Its dry hours are then left out like missing hours (the gauge cache is not changed), so a
gauge that loses more than 20 % of the window drops out by `min_usable`. `last_update.outages` lists
every spell with its neighbours; the used gauges carry `outage_hours`.

Live, 2026-11-22 (1617 dry spells of >= 24 h checked): 7 spells at 5 gauges, 2433 gauge-hours of the
cache and **2181 gauge-hours of the window** (WCRC 1623, ECan 558, TDC 0):

| gauge | dry | neighbours: median (nearest) | ECMWF in the cell |
|---|---|---|---|
| wcrc:Kokatahi Rv @ Above Crawford Junction | 629 h to 2026-11-13 | 7: 968 mm (Styx at Mt Browning 9.6 km, 1109 mm) | 855 mm |
| wcrc:Wanganui Rv @ Above Smyth Hut | 629 h to 2026-11-13 | 6: 1168 mm (Ivory at Ripplerock 10.5 km, 1151 mm) | 843 mm |
| wcrc:Hokitika Rv @ Colliers Ck | 162 + 129 + 296 h from 2026-10-28 | 9: 204, 136, 492 mm (Hokitika Gorge 4.3 km) | 290, 213, 491 mm |
| wcrc:Taipo Rv @ SHB | 30 h, 2-4 November | 8: 33 mm (Tuke Hut, the same site, 82 mm) | 36 mm |
| ecan:Glynn Wye | 558 h from 2026-10-29 | 3: 38 mm (Marble Point 22 km, 38 mm) | 99 mm |

Kokatahi, Smyth Hut, Colliers Creek and Glynn Wye drop out (< 80 % of the window); Taipo stays with
30 hours fewer. Effect: **West Coast 0.906 -> 1.007** (44 -> 41 gauges: three gauges that read almost
nothing while their neighbours had a metre of rain), Canterbury as one zone 0.720 -> 0.724 (Glynn Wye
only). So ECan's event gauges do not explain the low Canterbury ratio. The thresholds are not
critical: neighbours and ECMWF >= 10 mm mark 12 spells at 9 gauges (Canterbury east 0.512, West Coast
1.009); >= 40 mm over >= 48 h mark 5 spells at 3 gauges (0.504, 1.006). Unmarked borderline spells:
Grays Hills (292 h, 2 neighbours with a median of 16 mm, ECMWF 25 mm), Poyntzs Rd (132 h, 13 mm, 19
mm), Staveley Camp (83 h, 10 mm, 35 mm). To be checked with the councils: Kokatahi and Smyth Hut
recorded nothing from the start of the cache (17 October) to 13 November, and Colliers Creek nothing
since 28 October, while WCRC's unplaced "Hokitika Rv @ Colliers Ck 2" recorded 1322 mm in 30 days.

## Under-read events (rf-t26.20)

The dry-spell rule needs 24 dry hours in a row. A gauge that still tips now and then (a partly blocked
funnel, a failing logger) is never dry that long. Colliers Creek recorded 2 mm in the 24-27 October
storm against 203 mm in its cell and 150-360 mm at its neighbours, and rf-t26.7 left it out by hand.

The rule (`scaling.find_underreads`, over every hour the gauge cache holds, after the likely outages):

- For each window length in `underread_hours` (24, 48, 72 h) and every window of that length, the
  gauge's hours are the usable ones (likely outages left out). Its **neighbours** are the other gauges
  within `outage_km` (25 km; dropped copies left out) with a value in at least 80 % of those hours
  (each total divided by that share), and with `underread_same_side`, only gauges on the gauge's side
  of the main divide (`[scaling.divide]`).
- The window is a **wet event** when at least `outage_min_neighbours` (2) neighbours qualify, and both
  their median and ECMWF at the gauge's cell reach `underread_mm` for that length: 50 mm in 24 h, 75
  mm in 48 h, 100 mm in 72 h.
- The gauge **under-read** the event when its own total is below `underread_fraction` (20 %) of the
  neighbours' median **and** of ECMWF. Both must disagree with it. A gauge that only ECMWF gets wrong,
  or that is dry next to one wet gauge, is not marked.
- The under-read windows of a gauge are merged into **events**. Each event runs from its first to its
  last hour with at least 1 mm at the cell or at the neighbours' median (a 72-h window holds a day of
  drizzle either side of a storm: those hours are no evidence, and they stay in). The event's usable
  hours are left out like missing hours, so a gauge that loses more than 20 % of the window drops out
  by `min_usable`. The gauge cache is not changed.

`last_update.underreads` lists every event with its hours, the gauge, neighbour and ECMWF totals, the
3 nearest neighbours and the window lengths that flagged it. The history record of a zone lists the
events of its gauges (`underreads`), and the used gauges carry `underread_hours`. `rain scale`
prints one line per event, as for the dry spells, and `rain status` gives the count. Off:
`underread_hours = []` and `underread_mm = []`.

On the cache of 2026-11-22 (106 wet events at 206 gauges checked): **4 events at 2 gauges**, 154
gauge-hours of the window.

| gauge | event (UTC) | hours | gauge | neighbours: median (n; nearest) | ECMWF in the cell | of median / of ECMWF |
|---|---|---|---|---|---|---|
| wcrc:Hokitika Rv @ Colliers Ck | 25 Oct 09Z .. 29 Oct 03Z | 74 | 2.5 mm | 211 mm (8; Hokitika Gorge 4.3 km, 154 mm) | 201 mm | 0.012 / 0.013 |
| wcrc:Taipo Rv @ SHB | 25 Oct 03Z .. 26 Oct 08Z | 29 | 22 mm | 128 mm (7; Tuke Hut 46 m, 148 mm) | 114 mm | 0.17 / 0.19 |
| wcrc:Taipo Rv @ SHB | 1 Nov 03Z .. 2 Nov 00Z | 21 | 19 mm | 112 mm (6; Tuke Hut, 130 mm) | 114 mm | 0.17 / 0.17 |
| wcrc:Taipo Rv @ SHB | 4 Nov 03Z .. 5 Nov 09Z | 30 | 15 mm | 104 mm (6; Tuke Hut, 101 mm) | 69 mm | 0.14 / 0.22 |

- **Colliers Creek** is caught with a wide margin: it had 1 % of both. Its 0.5 mm tips are the only
  record in 30 days (11 tips, uncorrelated with anything), so the dry-spell rule already left out its
  hours from 28 October, and it was out of the factor before this rule.
- **Taipo at SHB** is not clearly a good gauge. WCRC's site list puts it 46 m from Tuke Hut, but it
  reads a third as much over 30 days (604 against 1807 mm, "Duplicates" below). It records 1-mm tips
  (the other WCRC gauges 0.5 mm), and in these three events it had 15 % of Tuke Hut's rain against
  about 38 % otherwise. In the 30 hours from 4 November 03Z it recorded 15 mm while the three gauges
  within 6 km recorded 100-118 mm. In the 30 hours before, it recorded nothing while they recorded
  35-67 mm, and the dry-spell rule had already left those hours out. So either its catch or its
  location is wrong, and either way its comparison with its cell is unreliable in these events.
  Without them, it stays in the factor (85 % of the window usable), and its ratio goes from 0.51 to
  0.62. To be checked with WCRC.
- **No other gauge is close.** The next is Haast at Moa Ck at 0.28 / 0.26 (a 24-h window on 1
  November). Outside the West Coast, the lowest is Erewhon (Canterbury east) at 0.47 / 0.42. No
  Canterbury divide or Tasman gauge comes within 0.5.

**False positives.** Two patterns give a working gauge a small share of its neighbours' rain. The
thresholds and the fraction were chosen against them:

- *Coast against ranges* (the West Coast). Ross Township is on the coastal plain. Its neighbours within
  25 km are 17-22 km inland in the ranges. On 5-8 November, showers fell on the ranges (neighbours'
  median 62 mm), Ross recorded 10 mm, and ECMWF spread 60 mm onto its cell. With 50 mm for every window
  length, the 48- and 72-h windows mark it (0.16 / 0.17). Thresholds that grow with the window length
  (75 mm in 48 h, 100 mm in 72 h) leave it out: 50 mm in 72 h is a showery spell on the West Coast,
  not a storm.
- *Lee of the divide* (Canterbury east). Near the divide, east-side gauges see a fraction of the rain
  10-20 km west. ECMWF spreads it east (Canterbury east: 0.51 x over 30 days), so the ECMWF condition
  alone does not protect them. `underread_same_side` keeps West Coast and Tasman gauges out of a
  Canterbury or Otago gauge's neighbours. On this cache, it changes nothing (the same 4 events; 112 wet
  events checked without it): at these thresholds no east-side gauge comes near 0.2. With 20-40 mm
  thresholds and 25 %, 16 events at 9 gauges are marked, among them Grasmere (Canterbury east, 17.5 km
  from the divide: 4.5 mm against 21 mm), whose wet neighbours are Canterbury divide gauges on its
  own side. Neighbours from the gauge's own scaling zone would remove that case. This is the next
  guard if it appears at the current thresholds.

| variant (cache of 2026-11-22) | events marked |
|---|---|
| default: 50 / 75 / 100 mm in 24 / 48 / 72 h, 20 % | Colliers Ck (1), Taipo (3) |
| `underread_fraction = 0.1` | Colliers Ck only: the same as the hand exclusion |
| `underread_fraction = 0.3` | + Haast at Moa Ck (1) |
| 50 mm for every window | + Ross Township (5-8 November) |
| 30 / 45 / 60 mm | + Ross, Ahaura Gorge WCRC, Hokitika Gorge WCRC (6 November: 5 mm against 33 / 54) |
| 20 / 30 / 40 mm, 25 % | 16 events at 9 gauges: + Grasmere, Ivory at Ripplerock, Matiri at Lake Outlet, ... |
| `underread_same_side = false` | the default's 4 events |

**Factors, with and without** (dry runs of `rain scale --no-fetch` on copies of the inputs, the cache
and factor file of 2026-11-22, in `data/analysis/rain-outage/`):

| zone | without the rule | with it (default) | with `underread_fraction = 0.1` |
|---|---|---|---|
| West Coast | 1.007 (41 gauges) | **1.017** (41; Taipo 80 h fewer) | 1.007 |
| Canterbury divide | 1.195 | 1.195 | 1.195 |
| Canterbury east | 0.508 (0.640 after the max step) | the same | the same |
| Tasman | 1.037 | 1.037 | 1.037 |
| Marlborough, Otago | < 3 gauges: 1 | 1 | 1 |

Colliers Creek was already out of the window by the dry-spell rule, so the rule changes only the West
Coast, and only through Taipo's 80 hours.

**Storm validation.** `rain validate` applies the rule (step 2 of its docstring), so the October storm
no longer needs `--exclude-gauge "wcrc:Hokitika Rv @ Colliers Ck"`. It leaves out Colliers Creek (51
of the 72 storm hours under-read) and Taipo (29 of 72): 41 gauges instead of the 42 of the hand
exclusion. Raw
ECMWF has 0.93 of the gauge rain (RMSE 41 mm, RMS log 0.435), against 0.95 (44 mm, 0.445) with 42
gauges. `--no-underread` switches the rule off: with `--exclude-gauge` of Colliers Creek it gives the
42-gauge numbers again, and without it 43 gauges (RMS log 0.83). The November storm has no under-read
event: the same 43 gauges.

## Versions, storage and traceability

- `<rain>/scaling/factors_ecmwf.json`: under `regions`, per **zone** the current `factor`, `version`,
  `set` (when), `status` (`scaled`, `updated`, `held`, `unity`, `reset`), `reason`, `record` (the
  history line behind it) and `parent` (its network region). `closed` holds the zones no longer
  listed (Canterbury since rf-t26.16) with their last factor, versions and closing record; `zones` the
  rule and each zone's region. `last_update` holds the newest evaluation of every zone: the gauges
  used with their cell, hours, gauge and ECMWF sums and ratio, the gauges left out and why, the sums
  per council, the checks, the guard rails that acted, the window, the config, the input files (gauge
  file time, cell store span and readers, zone file), the copy groups, the likely outages, the
  under-read events (`underreads`) and the zone of each gauge in a split region (`gauge_zones`).
- `<rain>/scaling/factors_ecmwf.history.jsonl`: append-only, one line per new version: `seq`, `region`
  (the zone), `parent`, factor, version, the previous factor and version, status, reason, window
  (first and last hour), the full evaluation (every gauge id with its cell, hours and sums), the
  copies dropped, the likely outages and the under-read events in the zone, the config and the inputs. So any factor traces
  back to its gauges and hours. A closed zone gets one line with `status: closed`, factor 1, version
  0, the previous factor and version, `replaced_by` and the reason.
- Versions change only with the factor. Version 0 always means unscaled (factor 1). A zone reset to
  unity gets version 0, and its next factor gets `max_version + 1`, so versions above 0 are unique per
  zone (also for a zone closed and listed again).
- Each buffer slot stores raw mm, scaled mm, and the factor and version per zone
  (`HourlyBuffer.regions` are the zone names, `.region_of` the zone of each catchment; `.factor`,
  `.factor_version`; `slot_table()` lists the versions per hour). The upstream totals carry the scale
  bits per reach (1 raw, 2 scaled, 3 mixed), the factor versions per window and, per kind, the zones
  and a bit per zone upstream (`up_zones`), so `provenance()` names the zones whose factors reached a
  reach.

## Applying

- `rain ecmwf` scales every product listed in `[scaling.ecmwf] products` with the current factors,
  when `[scaling] apply = true` (the default). It also re-scales the hours that the buffer kept from
  earlier runs, so all slots of a buffer carry the same versions. The `.json` report gives `scale`
  (the factor file, the factors used, hours re-scaled).
- `rain scale` re-scales the saved buffers when it is done, so `rain totals` sees new factors at once.
- No factor file, a product that is not listed, or `apply = false`: factor 1, version 0 (raw).
- **Forecasts get the same factor.** `ECMWF_FC` is the same model as the observed proxy. The bias that
  the gauges measure is mostly the model's grid and orography, and that does not depend on the lead
  at these short leads. `products = ["ECMWF_OBS"]` limits the factor to the observed proxy. The factor
  file lists the products it applies to, and each buffer's report says if it was scaled.

## Publishing (rf-t26.14)

WCRC and TDC have not stated a licence for their gauge data (ECan's is CC BY 4.0). So
`[scaling] publish = false` until they do. `rain publish` then publishes the raw sums. If the local
totals are scaled, it computes the raw sums again from the same buffers (it refuses buffers that
changed after `rain totals`). `index.json` says so:

```json
"observed": {"scaled": false, "scale": "raw", ...},
"totals": {"scaled": false, "values": "raw", ...},
"scaling": {"publish": false, "apply": true, "scaled": false, "withheld": true,
            "note": "gauge-scaled values are computed locally but not published: ..."}
```

With `publish = true`, the scaled sums are published. `scaled` is `true`, `scale` is `scaled` or
`mixed`, and `scaling.factors.ecmwf` lists the factor, version and time per region with the window.
The region files' scale bits are 2 in scaled regions, 1 in regions at version 0, and 3 (mixed) where
a reach's upstream catchment crosses from one into the other (live: 610 West Coast reaches, 1631
Canterbury, 1590 Otago). The councils whose gauges are behind a published
factor are added to `licences` and to the attribution.

## Duplicates and co-located gauges (rf-t26.13)

Live, 2026-11-22 (gauge cache to 03:00Z, series compared over all 846 cached hours): 22 pairs within
3 km were compared and 8 stations have two copies. The 7 gauges that WCRC and TDC both publish and
WCRC's Arthurs Pass EWS (ECan's ESNZ station) are each counted once:

| kept | dropped | region | apart (m) | wet hours | equal | totals (mm) | why |
|---|---|---|---|---|---|---|---|
| ecan:Arthur's Pass EWS (ESNZ) | wcrc:Arthurs Pass EWS | Canterbury | 0.5 | 226 | 100 % | 621.4 / 621.4 | more usable hours in the window (720 vs 719) |
| tdc:HY Aorere at Perry Saddle | wcrc:Aorere Rv @ Perry Saddle | Tasman | 2392 | 205 | 100 % | 533.0 / 533.0 | same usable hours; TDC is the home council of Tasman |
| tdc:HY Cobb at Trilobite | wcrc:Cobb @ Trilobite | Tasman | 419 | 117 | 100 % | 212.5 / 212.5 | same usable hours; TDC's home region |
| tdc:HY Matakitaki at Horse Terrace Br | wcrc:Matakitaki @ Horse Terrace Br | Tasman | 47 | 97 | 99 % | 176.5 / 173.5 | same usable hours; TDC's home region |
| wcrc:Karamea Rv @ Garibaldi | tdc:HY Karamea at Garibaldi | West Coast | 15 | 178 | 100 % | 440.0 / 440.0 | more usable hours (720 vs 719) |
| wcrc:Maruia Rv @ Shenandoah Cableway | tdc:HY Maruia at Shenandoah | Tasman | 97 | 84 | 100 % | 163.0 / 163.0 | more usable hours (720 vs 717) |
| wcrc:Mokihinui Rv @ Stoney Ck | tdc:HY Mokihinui at Stoney Ck | West Coast | 1047 | 160 | 100 % | 353.5 / 353.5 | same usable hours; WCRC is the home council of the West Coast |
| wcrc:Wangapeka @ Biggs Top | tdc:HY Wangapeka at Biggs Tops | West Coast | 260 | 159 | 100 % | 384.0 / 384.0 | same usable hours; WCRC's home region |

"apart" is the distance between the two councils' coordinates for the same gauge: up to 2.4 km, so
a distance test alone would need a large radius. The test on the series separates the cases cleanly.
Copies agree in 99-100 % of their wet hours. Distinct gauges at the same site agree in at most 53 %.
The next-closest distinct gauges in the cache (Richmond Weather at Race Course and at TDC Roof, 1.6
km apart, r 0.99) agree in 11 %.

Distinct gauges within 100 m (`last_update.copies.colocated`), all counted:

- **ECan's own `Arthur's Pass` runs 1 h ahead of the ESNZ station** 14 m away (r 0.99 with the
  ESNZ series shifted 1 h, 0.92 as stamped; 636.5 vs 621.4 mm). This is the open point of
  `docs/rain-gauges.md`. A 1 h offset does not change a 30-day total. The two are different
  instruments (2 % of wet hours agree), so both count. It matters to hourly comparisons only, for
  example rf-t26.7's storm checks. In the November storm both Arthur's Pass gauges have their best lag at
  +1 h against ECMWF (r 0.89 and 0.94 at lag 0), so the storm does not settle which one is off.
- `wcrc:Haast Rv @ Roaring Billy` and `wcrc:Haast Rv @ Roaring Billy WCRC`, 10 m apart: r 1.00 at
  0 h, but only 53 % of the wet hours agree and the totals differ by 2 % (390 vs 381 mm). So they are
  two gauges, or one gauge processed twice. The WCRC one ended on 2026-11-02 and is left out by
  `min_usable` anyway.
- `wcrc:Taipo Rv @ SHB` and `wcrc:Tuke Rv @ Tuke Hut`, 46 m apart in WCRC's site list, with totals
  that differ 3-fold (604 vs 1807 mm). Gauges 46 m apart do not differ 3-fold over a month, so one of
  the two locations is probably wrong. Both are in the same 0.1° cell, so the factor is not
  affected. To be checked with WCRC.

## Current factors

Live run of 2026-11-22 04:41Z, the first with zones (window 2026-10-23 03:00Z .. 2026-11-22 03:00Z, 720
h; cell store complete: 189 cells x 720 h, 99.6 % of the cell-hours from leads 1-6; likely outages
left out). History records 4-6: Canterbury closed, the two Canterbury zones at version 1. Not forced
(`--force` was not needed: the new zones had no version yet). Run again at 20:15Z with the same gauge
cache: the same ratios, every zone held (20 h rule or below 2 %), no new record; `rain ecmwf` and
`rain totals` at 20:00Z applied these factors.

| zone | gauges listed | used | left out: copy / no location / < 80 % hours | gauge mm | ECMWF mm | ratio | median per gauge (q25-q75) | trimmed | factor | version |
|---|---|---|---|---|---|---|---|---|---|---|
| Canterbury divide | 12 | 11 | 1 / 0 / 0 | 6 878 | 5 755 | 1.195 | 1.036 (0.97-1.24) | 1.148 | **1.195** | 1 |
| Canterbury east | 99 | 97 | 0 / 1 / 1 (outage) | 6 346 | 12 500 | 0.508 | 0.480 (0.36-0.62) | 0.493 | **0.800** (max step; target 0.508) | 1 |
| West Coast | 57 | 41 | 3 / 8 / 5 (3 outages) | 24 305 | 24 130 | 1.007 | 0.933 (0.75-1.06) | 0.965 | **0.906** (held: v1 set 0.5 h before; 1.007 at the next daily run) | 1 |
| Tasman | 80 | 67 | 4 / 9 / 0 | 11 199 | 10 796 | 1.037 | 0.993 (0.84-1.14) | 1.005 | **1.037** | 1 |
| Marlborough | 2 | 2 | - | 328 | 262 | 1.251 | | | 1 (2 gauges < 3) | 0 |
| Otago | 1 | 1 | - | 671 | 919 | 0.730 | | | 1 (1 gauge) | 0 |
| 11 other zones | 0 | | | | | | | | 1 | 0 |
| ~~Canterbury~~ (closed) | | | | | | 0.720 | | | was 0.800 v1 | closed |

"No location" means gauges that the site lists give without coordinates (placed in their council's region
in `docs/rain-gauges.md`, with no cell to compare).

Reading the table:

- **Canterbury divide: 1.195.** The alpine headwaters (5,388 km²) went from 0.80 (the one Canterbury
  factor) to 1.195, x1.49. Their gauges see about what ECMWF has, or more (median 1.04, Mount Byrne
  2.33).
- **Canterbury east: target 0.508**, factor 0.800 now (the old Canterbury factor), then 0.64 and 0.512
  in the next two daily runs (0.508 is within 2 % of 0.512). Half of the east gauges see less than 48 %
  of their cell's ECMWF rain.
- **West Coast: 1.007 without the outages** (median 0.93); the factor stays at 0.906 until the next
  daily run (20 h rule). These gauges are mostly in valleys and on the coastal plain, and the cells
  average over the ranges, so this is not a statement about the alpine rain ("Zones": the high West
  Coast gauges see 1.2-1.6 x).
- **Tasman agrees within 4 %** (median 0.99, trimmed 1.00).
- Marlborough (2 gauges) and Otago (1) stay at version 0. The North Island and Southland have no
  gauge councils yet.

The first run (04:11Z, records 1-3, one zone per region, no outage rule): West Coast 0.906 (ratio
0.906), Tasman 1.037, Canterbury 0.800 (target 0.720). They are local only: `[scaling] publish = false`.
The storm validation (rf-t26.7) checked the West Coast and Canterbury divide factors on the storms of
14-17 November and 24-27 October: "Validation" below.

Per zone, `factors_ecmwf.json` -> `last_update.regions.<zone>.used` lists each gauge with its hours,
sums and ratio (and `outage_hours`), and `by_council` gives the sums per council (Tasman: TDC 66
gauges, ratio 1.042; one WCRC gauge, 0.79).

### Change history

Every new version is one line of `factors_ecmwf.history.jsonl` (`seq`). All six so far are from
2026-11-22, with the window 2026-10-23 03:00Z .. 2026-11-22 03:00Z:

| seq | set (UTC) | zone | factor | version | previous | status | why |
|---|---|---|---|---|---|---|---|
| 1 | 04:11 | Canterbury | 0.800 | 1 | 1, v0 | scaled | ratio 0.720 (109 gauges), max step |
| 2 | 04:11 | Tasman | 1.037 | 1 | 1, v0 | scaled | ratio 1.037 (67 gauges) |
| 3 | 04:11 | West Coast | 0.906 | 1 | 1, v0 | scaled | ratio 0.906 (44 gauges, three of them dead: before the outage rule) |
| 4 | 04:41 | Canterbury | 1 | 0 | 0.800, v1 | closed | zone split (rf-t26.16): Canterbury divide and Canterbury east |
| 5 | 04:41 | Canterbury divide | 1.195 | 1 | 1, v0 | scaled | ratio 1.195 (11 gauges) |
| 6 | 04:41 | Canterbury east | 0.800 | 1 | 1, v0 | scaled | ratio 0.508 (97 gauges), max step |

Pending at the next daily run (held by the 20 h rule at 20:16Z): West Coast 1.007 (version 2) and
Canterbury east 0.640 (version 2, then 0.512).

## Validation (rf-t26.7)

`river-finder rain validate --event START END [--region ...] [--catchment ...]`
(`src/river_finder/rainfall/validate.py`) compares ECMWF raw and scaled with the gauges for one past
storm, both per gauge and over catchments. It also reports the factor in use, the window's ratio, the
ratio without the storm's hours (out of sample), and leave-gauge-out and leave-catchment-out factors.
The catchment totals are the upstream mean depths of `rain totals`. They are compared with three
gauge-based estimates (inside mean, IDW, ECMWF-guided), and the hourly timing is checked too. The report
is `docs/rainfall-validation-westcoast-2026-11.md`, and the tests are in
`tests/test_rainfall_validate.py`. Results for the West Coast:

| storm | gauges | raw: ECMWF / gauge | x factor in use (0.906) | x 30-day ratio without the storm | x storm's own ratio | catchments vs IDW: raw / in use |
|---|---|---|---|---|---|---|
| 14-17 Nov (mean 147 mm, max 453.5) | 43 | 0.94, RMSE 58 mm | 0.85, 63 mm | 0.94 (0.996), 58 mm | 1.00 (1.062), 56 mm | 0.97 / 0.88 |
| 24-27 Oct (mean 108 mm, max 362.5) | 42 (without Colliers Ck) | 0.95, RMSE 44 mm | 0.86, 47 mm | 0.95 (0.998), 44 mm | 1.00 (1.049), 43 mm | 1.03 / 0.93 |

With the under-read rule (rf-t26.20), the October storm leaves out Colliers Ck by itself, and Taipo too
(29 of its 72 storm hours under-read): 41 gauges, raw 0.93 (RMSE 41 mm). `--no-underread` with
`--exclude-gauge "wcrc:Hokitika Rv @ Colliers Ck"` gives the row above ("Under-read events").

Timing: the zone's hourly r at lag 0 was 0.98 and 0.95, and the best lag 0 h in both storms. ECMWF's
rain centroid was 1-2 h early, and its peak hour was 18-27 % lower.

## The grid side: how far back the sources go

Checked 2026-11-22 by listing the buckets:

- **Open-Meteo** (`s3://openmeteo/data_spatial/ecmwf_ifs/`) keeps about 8 days of runs. The
  oldest run listed at 03:40Z was 2026-11-13 18Z (8.4 days), and the days before it were gone.
- **ECMWF open data on AWS** (`ecmwf-forecasts`) lists days back to 2023-01-18. The 0.1°
  `ifs/0p1/oper` files start with the 2026-10-20 06z run (only 0.25° before), so since 2026-11-19 a
  whole 30-day window can be backfilled from GRIB.
- **Open-Meteo's time-series archive** (`s3://openmeteo/data/ecmwf_ifs/precipitation/chunk_<n>.om`,
  checked 2026-11-30) holds the same hourly O1280 `precipitation` as series, 504 h per file, without a
  gap from chunk 921 (2022-12-15) to the newest run, and in yearly files for 2017-2022 (not read). It
  equals the store's Open-Meteo hours exactly, and the gauge cells cost 14 MB per 21 days. rf-t26.18/19
  used it for a window in September ("Second window" above). Since rf-t26.22 it is the third reader
  of the cell store (`openmeteo-archive`), for the hours that the other two do not reach ("The
  archive reader" below).

The first backfill of an empty store (720 h x 189 cells) costs about 380 MB and 10 min. Measured: 672
hours in 8.8 min and 346 MB in 850 requests, of which 525 hours came from GRIB (two `tp` messages
per run, steps 3 and 6, ~1.1 MB each) and 147 from Open-Meteo (~0.74 MB per hour). The other 48
hours came from a 2-day trial run before it (36 MB, 54 s). Later runs read only the new hours and
the hours whose run was not the newest possible one: about 24 hours and ~18 MB a day, or nothing when
`rain ecmwf` has the fields in its cache (the backfill reads that cache but does not write old runs
to it). A download that fails keeps what was read: the store is saved every 48 hours read and on
any error.

**Reader mix.** Over the 195 hours that came from Open-Meteo, the same hours from the GRIB reader at
the 189 cells give Open-Meteo / GRIB = 0.996 in all (Canterbury 0.989, Tasman 0.989, West Coast 1.002,
Otago 0.994, Marlborough 0.987; 80 MB). Open-Meteo is 16 % lower than GRIB over the whole NZ window,
all of it in drizzle (`ecmwf.py`), but at the gauge cells drizzle is only 2.4 % of the rain. So mixing
the two readers in the store biases a factor by about 1 % at most, which is below `min_change`. Each
cell-hour records its reader (`src`), and `last_update.inputs.cells.by_reader` gives the mix. After
about 30 days of daily updates, the window is all Open-Meteo.

### The archive reader (rf-t26.22)

`openmeteo-archive` (`src/river_finder/rainfall/omarchive.py`, `ArchiveReader`) is the last entry of
`[scaling.ecmwf] readers`. Config validation keeps it after the run-based readers; `[ecmwf] reader`
(the live buffers) does not accept it.

- **What it reads.** `s3://openmeteo/data/ecmwf_ifs/precipitation/chunk_<n>.om`, Open-Meteo's
  `ecmwf_ifs` `precipitation` on the O1280 grid as one hourly series per point, 504 h per file. The
  value at index `i` of chunk `n` is the rain of the hour ending `504 n + i` hours after the epoch.
  `data/ecmwf_ifs/static/meta.json` gives the chunk length, the time step, the grid and the newest run
  written (`last_run_initialisation_time`). The reader checks all of them. Files run without a gap from
  chunk 921 (2022-12-15). The yearly files for 2017-2022 are not read, so hours before 2022-12-15 stay
  missing.
- **How it reads.** Only the O1280 points of the bilinear stencils of the cells asked for (the
  matrix of `openmeteo-s3`; 518-522 points for the 188-189 gauge cells), one file at a time. Points
  at most 24 apart are read as one run, all 504 hours, through `RangeFile`. For the gauge cells:
  13.9 MB in 64 range requests and ~28 s per file (21 days), ~16 MB of memory. A file that does not
  exist leaves its hours missing.
- **Which hours it fills.** `fill_ecmwf` runs the run-based readers first (the observed proxy's
  rule). Then the archive fills only the cell-hours that are still empty, up to its settled limit:
  lead 6 of the newest run in `meta.json`. Later hours are forecasts that the next run overwrites, so
  they stay empty. The archive never replaces a value. It is the last resort: when its bucket still
  fails after the retries, `rain scale` keeps what it read, leaves the other hours empty, reports it
  (`last_update.fill.series.openmeteo-archive.error`) and goes on; the coverage guard (`min_usable`)
  then decides whether the factors change. A malformed file stops the run.
- **How the store records it.** `src` = the archive's reader code, `run_hour` = -1 and `lead` = -1
  (the store's "not known"). The store summary counts these as `no_lead`. A run-based reader that has
  the hour later replaces the value (-1 is older than every run). Only hours within
  `SERIES_RECHECK_H` (48 h) of the fill's last hour are checked again for a run. Older archive hours
  count as settled, so a re-run does not list every run of an archive-filled window again.
- **Which windows it reaches.** From 2022-12-15 to lead 6 of Open-Meteo's newest run, which is about
  6-12 h before now. The GRIB files start at 2026-10-20 06z and Open-Meteo's run files keep about 8
  days, so in a daily run of the live window the archive reads nothing. It fills a window older than
  the GRIB files (`--now` in the past, in a copy of the data root), and any hour that both run-based
  readers lack. `rain validate` takes its readers from `[scaling.ecmwf] readers`, so it also gets the
  archive for storms before 2026-10-20 (on every cell of the NZ window: more points per file than for
  the gauges, not measured).
- **Values.** Each hour comes from the newest run, at leads 1-6. This is the observed proxy's rule
  with `[ecmwf] obs_leads` from 1. The archive and `openmeteo-s3` are the same numbers (checked below).
- **Licence and attribution.** Open-Meteo, CC BY 4.0, the same as `openmeteo-s3`: "weather data by
  Open-Meteo.com", on top of ECMWF's own (© ECMWF, CC BY 4.0; `docs/data-sources.md`). The archive
  feeds only the cell store and the factors. It never feeds the buffers, so the attribution of the
  published rain files (`rainfall/live.py`, by buffer source) does not change. If scaled values are
  published (rf-t26.14), the credit of the factors also covers Open-Meteo, which `openmeteo-s3` gives
  in any case.

**Checks (2026-12-01).**

- *Against the live cell store* (2026-10-23 04:00 .. 11-22 03:00Z, 189 cells; chunks 988 and 989, 27.9
  MB in 129 requests, 55 s): on its 36,855 `openmeteo-s3` cell-hours the reader gives the same values,
  100 % exact (max difference 0.000 mm). On its 99,225 `ecmwf-s3` cell-hours: archive / GRIB = 0.9964,
  hourly r 0.944, 68 % within 0.05 mm, max difference 9.5 mm. GRIB splits 3-hour steps evenly, so the
  hourly differences are timing within a step: over the 3-hour steps r is 0.9996 (max 3.0 mm), and
  over UTC days 0.9998.
- *A real `rain scale` run on an older window.* The data root was a scratch copy with links to the
  national files and the gauge cache of rf-t26.18/19 (WCRC, TDC, ECan; 2026-09-19 08:00 .. 11-30
  07:00Z), an empty cell store and no factors, with `apply = false` in a config copy: `rain scale --now
  2026102203` (window 2 of "Second window": 2026-09-22 04:00 .. 10-22 03:00Z, 188 cells). 45 hours
  came from GRIB (2026-10-20 07:00Z onward) and 675 from the archive (chunks 986-987). No hour was
  missing. 47.3 MB in 405 requests, 3.6 min: about 240 of the requests are run listings, the archive
  took 55 s, and the ECMWF bucket answered `503 SlowDown` 29 times (41 s of waits). A second run read
  nothing: 717 hours settled, 3 checked again, 6 requests, 6 s.
- *Its archive hours* equal the prototype's archive-only store of rf-t26.18/19 exactly (126,900
  cell-hours). The 45 GRIB hours were nearly dry (0.14 mm per cell). There, GRIB is 1.19 x the
  archive: drizzle in Open-Meteo's 0.1 mm steps, 4 mm of the window's 23,500 mm.
- *Factors on that window* (ratio of sums, as in "Second window"): West Coast 1.082 (43 gauges; grid
  9569.3 mm against 9565.9 mm on the archive alone), Tasman 1.000 (67 gauges), Otago 0.690 and
  Canterbury divide 1.021 (1 gauge each, unity), Marlborough 1.434 (2 gauges, unity). These are the
  rf-t26.18/19 numbers. The live factors (window 2026-10-23 .. 11-22) are West Coast 0.906 (v1; its
  30-day ratio is 1.007), Tasman 1.037, Canterbury divide 1.195 and Canterbury east 0.800. Window 2
  has no ECan gauges (its portal keeps one month), so Canterbury stays at unity there.

## Update schedule and the hourly job

- **Locally**: `rain gauges` and then `rain scale` once a day (the 20 h `min_update_hours` makes a daily
  run the cadence; more frequent runs update the cell store and the evaluation but hold the
  versions). `rain ecmwf` applies the current factors on every run. `rain zones` after a national
  rebuild or a change of `[[scaling.zones]]`, then `rain inputs` for the hourly job.
- **The hourly GitHub job** does not scale yet. It has no gauge cache, no cell store and no factor
  file, so everything is version 0. Publishing scaled values also waits for rf-t26.14.
  `docs/live-rain.md`, "Gauge scaling in the job", has the design: a daily workflow that keeps the
  gauge cache and `rain/scaling/` on a `rain-scaling` branch (~1.5 MB), and a step in the hourly job
  that downloads `factors_ecmwf.json` (~0.1 MB, under a second).
- **Sizes**: `ecmwf_cells.npz` 92 kB (189 cells x 720 h), `factors_ecmwf.json` ~90 kB, history ~13 kB
  per new version, `scaling_zones.npz` 0.5 MB (an input of the hourly job: `docs/live-rain.md`).

## Not done here

- A Tasman zone for the inland basins: on the 30 days to 2026-10-22 it did not hold (inland 0.93 x, the
  rest 1.02 x; LOGO 1.3 % worse; rf-t26.18, "Second window"). The contrast came with the wet westerlies
  of late October and November. It can be checked again on another wet window (Hilltop and the
  Open-Meteo archive reach back far enough), with the same rule.
- The outage and under-read rules mark hours left out of the comparison only (`scaling.find_outages`
  and `scaling.find_underreads` give the masks; `rain validate` applies them too). The gauge cache keeps
  every value. A gauge whose catch is only partly low (30-50 % of its neighbours, e.g. a funnel half
  blocked) is not marked: that is within the spread of working gauges.
- Under-read events: a dead gauge is still a neighbour of the others. Its total lowers their median,
  which makes their own events less likely to be marked, so the effect is conservative. Taipo at SHB
  (location or catch) is to be checked with WCRC. If the lee-of-the-divide case appears at the current
  thresholds, the next guard is neighbours from the gauge's own scaling zone.
- The West Coast: a zone factor does not fix its catchment totals (rf-t26.7). A split by latitude or
  by orographic band did not hold on a second window (rf-t26.19, "Second window"): only the central
  band and the high gauges near the divide are high in both windows, and the rest of the coast moves
  with the whole region. The persistent part of the error is per site and cell (r 0.64 between the
  windows), which a zone factor cannot follow.
- Satellite rain (IMERG) is deferred. The storm comparison with IMERG Final could not be made: NASA's
  hosts are blocked here, it needs an Earthdata Login, and IMERG Final for November 2026 is out about
  March 2027 (`docs/rainfall-validation-westcoast-2026-11.md`, "IMERG"). The design is per source
  family: a `[scaling.<family>]` table, `<family>_cells.npz` and `factors_<family>.json`, and buffers
  scaled by family. A satellite source
  needs a filler for its grid in place of `fill_ecmwf`.
- Gauges without coordinates (18 in the three councils) are not compared. Their site pages may give
  a location.
