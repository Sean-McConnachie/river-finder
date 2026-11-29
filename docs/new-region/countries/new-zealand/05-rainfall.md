# New Zealand: rainfall (axis 05). The reference implementation

What river-finder runs in New Zealand for live rain (epic rf-t26), with its fields, numbers and
gotchas, as the template for other countries. Written 2026-11-29 from the repository (docs, config,
code, beads). Main axis report: [../../05-rainfall.md](../../05-rainfall.md).

Tags: **NZ** = measured by the project and recorded in this repository; **VERIFIED** = probed again
on 2026-11-28/29; **UNVERIFIED** = not checked.

## 1. Recommended sources (what is in use) and why

| use | source | why |
|---|---|---|
| observed, past 1-24 h | **ECMWF IFS HRES short leads** (`ECMWF_OBS`): each hour from the newest run that has published it, leads 1-18 h | NZ has no open radar QPE. Satellite (GSMaP, then IMERG) needed an account or login and FTP, and was deferred on 2026-11-19 (rf-t26.2). IFS is CC BY 4.0, anonymous on S3, and ends at "now". In two West Coast storms it had 93-95 % of the gauge rain |
| forecast, next 1-24 h | **ECMWF IFS HRES** (`ECMWF_FC`), newest run covering now+1 .. now+24 | the same model, one licence |
| reader (default) | Open-Meteo's hourly copy of IFS on the native O1280 grid (`s3://openmeteo/data_spatial/ecmwf_ifs/`) | real hourly values, about 2-3 h sooner than the open GRIB |
| reader (fallback, backfill) | ECMWF open data `ifs/0p1/oper` GRIB2 `tp` on AWS, then the Google mirror | ECMWF's own product on exactly the 0.1° grid; kept since 2026-10-20 06z; keeps drizzle |
| gauges for scale factors | WCRC and TDC Hilltop servers; ECan Open Data Portal | the three councils over the Southern Alps; 251 active gauges |

## 2. Datasets

| name | provider | URL | coverage | space / time | latency | access | licence and attribution | dates |
|---|---|---|---|---|---|---|---|---|
| IFS HRES open data 0.1° (`tp`) | ECMWF | `https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com/<YYYYMMDD>/<HH>z/ifs/0p1/oper/` (+ `https://storage.googleapis.com/ecmwf-open-data/`) | global; NZ window 165.8-179.0 E, 33.8-47.8 S (133 x 141 cells) | 0.1°; 3-hourly accumulations from the start (0-144 h; 00/12z to 360 h) | complete +8.5 h (06/18z) to +9.5 h (00/12z) (NZ; VERIFIED 2026-11-28) | anonymous S3/GCS, `.index` JSON gives byte ranges; `tp` ≈ 1.1 MB per step | CC BY 4.0. "© ECMWF, CC BY 4.0 (www.ecmwf.int); modified: regridded and summed" | 0.1° since 2026-10-20 06z; 0.25° since 2023-01-18 on AWS |
| IFS HRES hourly (Open-Meteo `ecmwf_ifs`) | ECMWF via Open-Meteo | `https://openmeteo.s3.amazonaws.com/data_spatial/ecmwf_ifs/<Y>/<m>/<d>/<HH>00Z/<valid>.om` | global, O1280 (~9 km) | hourly to 90 h | first files ≈ +5.6 h, complete ≈ +6 h (NZ; VERIFIED 2026-11-28 00z: 05:39Z) | anonymous S3, 2 range requests (≈ 0.74 MB) per hour for the NZ rows | CC BY 4.0 (Open-Meteo); "weather data by Open-Meteo.com" | kept ≈ 7-8 days |
| WCRC rain gauges | West Coast Regional Council | `https://hilltop.wcrc.govt.nz/data.hts` (Hilltop Server) | West Coast, 69 sites (60 active) | point; 5-min or hourly records | telemetry minutes old | anonymous HTTPS, key-value Hilltop requests | **none stated**; WCRC calls the data raw and unverified. "Rainfall data: West Coast Regional Council" | checked 2026-11-21 |
| TDC rain gauges | Tasman District Council | `https://envdata.tasman.govt.nz/data.hts` | Tasman, 179 sites (81 active) | point; 15-min records | minutes | as WCRC; 4-6 % connection resets | **none stated** | checked 2026-11-21 |
| ECan rain gauges | Environment Canterbury (with CCC and ESNZ gauges) | `https://data.ecan.govt.nz/data/51/...` (site list), `.../data/78/...?SiteNo=&Period=` (hourly) | Canterbury, 110 sites | hourly totals (event gauges: dry hours have no row) | ≈ 10-20 min | anonymous HTTPS (CSV); the dataset pages redirect to a click-through agreement (not accepted; the data URLs answer) | **CC BY 4.0**, plus terms: name ECan as the source; no ECan logos; no advertising without permission; "keep current or remove"; indemnity; provisional values | portal reaches back a month |
| ECan Hilltop (off) | ECan | `https://wateruse.ecan.govt.nz/` | n/a | n/a | n/a | resets every HTTPS connection from the development container | CC BY 4.0 (ECan open data) | 2026-11-21 |
| GPM IMERG V07 (deferred) | NASA | `gpm1.gesdisc.eosdis.nasa.gov` | 60 N-60 S | 0.1°, 30 min | Early ~4 h, Late ~14 h, Final ~3.5 months | Earthdata Login; hosts blocked in the development container | NASA open data | deferred 2026-11-19 (rf-t26.2) |
| JAXA GSMaP (dropped) | JAXA | `hokusai.eorc.jaxa.jp` (FTP/SFTP) | 60 N-60 S | 0.1°, hourly | NOW ~0 h, NRT ~4 h | account; FTP | JAXA terms | replaced by IMERG 2026-11-19 |
| NIWA flood statistics (features, not rain) | NIWA / ESNZ | NIWA FeatureServer `NZ_Flood_Statistics_Henderson_Collins_V2_REC1_Layer_WFL1` | REC1 reaches | MAF, Q10, Q100 | static | ArcGIS REST | CC BY-NC 4.0 | in use for the models |
| MfE / NIWA average annual rainfall 1972-2016 | MfE | data.govt.nz | NZ, ~500 m | annual mean | static | blocked for scripts (bot protection; API key) | to check | not used (`docs/data-sources.md:80`) |
| CliFlo rain stations (layer only) | NIWA / ESNZ | `Cliflo_Rain_Stations_WFL1` | stations | locations | static | ArcGIS REST | **none stated**: kept with a notice (owner, 2026-11-28) | map layer |
| VCSN, HIRDS v3, HOTRUNZ | ESNZ / NIWA | see `docs/data-sources.md` | NZ | 5 km daily; design rainfall; 1 km monthly | static | licences to check | various | candidates, not used |

## 3. Fields as implemented

| field | type / unit | where |
|---|---|---|
| hourly field | `HourlyField(grid, mm (ny, nx) float32, valid = hour end UTC, product, source, run, lead_hours)`; NaN = no value; negatives refused | `src/river_finder/rainfall/sources.py:58` |
| products | `GSMAP_NOW` 1, `GSMAP_NRT` 2, `ECMWF_OBS` 10, `ECMWF_FC` 11 (code, family, kind, priority) | `sources.py:34` |
| grid | `[grids.ecmwf]` lon0 165.8, lat0 -33.8, 0.1°, 133 x 141; points on x.x0° treated as cell centres | `config/rainfall.toml:35-42`; `grid.py` |
| hour index | hours since the epoch, labelled by the hour end: `(h-1, h]` | `grid.py` |
| buffer | 24 slots per catchment: raw and scaled mm, product, source, run, lead, factor and version per zone | `buffer.py:43, 122` |
| weights | CSR counts of 8 m pixels per (local catchment, cell); rows sum to 1; ≈ 18 MB per grid | `weights.py:68, 370` |
| upstream totals | per reach and window: mm = m³ / area; miss hours (max), miss fraction, product bits (OR), scale bits (1 raw, 2 scaled, 3 mixed); network flags (outlet, tile edge, area short) | `upstream.py:261, 774` |
| published | `index.json` (schema 1) + `<region>.bin.gz` (`RFR1`, u16 columns of 0.1 mm, `area_km2` as u16log); ≈ 2.1 MB gz per hour nationally | `live.py:1-120` |
| gauges | `gauges_hourly.npz`: `mm` (G, T) float32 NaN = missing, `qc`, `state` (0 good, 1 raw, 2 suspect, 3 missing), `flags` (gap, partial, outside, no_value, range, low_qc, qc_missing, not_fetched), cell, region | `gauges.py:563`; `docs/rain-gauges.md` |
| factors | `factors_ecmwf.json` + `.history.jsonl` per zone: ratio of sums over 30 days; at least 3 gauges, 80 % of hours, 30 mm; clamp [0.5, 2]; step x1.25; 2 % dead band; 20 h minimum interval | `scaling.py:706, 774`; `config/rainfall.toml:151-217` |

Current factors (2026-11-22, local only): Canterbury divide 1.195, Canterbury east 0.800 (target 0.508,
step-limited), West Coast 0.906 (next 1.007), Tasman 1.037; the other zones 1 (version 0).

## 4. The hourly job

`.github/workflows/rain.yml` (GitHub Actions, public repository): checkout code and the `rain-inputs`
branch (≈ 35 MB: weights, network, zones, viewer map) → `uv sync --frozen --no-dev` → `rain ecmwf
--no-cache --retries 7` (≈ 36 MB, ≈ 101 requests, ≈ 1 min) → `rain totals` (≈ 8 s) → `rain publish`
(≈ 4 s) → force-push one orphan commit to the `rain` branch. The site reads
`https://raw.githubusercontent.com/Sean-McConnachie/river-finder/rain/index.json` (CORS `*`, cached
5 min). Exit 75 or 124 = no new data: the files stay until 12 h old (`STALE_HOURS`). Trigger: a
Cloudflare Worker cron at :07 (`.github/rain-trigger/worker.js`), plus GitHub's own `:23` schedule
as a backup.

## 5. Gaps and fallbacks

| gap | fallback in use | possible later |
|---|---|---|
| no measured observed rain | IFS short leads, labelled "model, not gauged" | IMERG Early/Late (needs Earthdata and hosts), radar (MetService: not open), council gauges interpolated |
| orographic bias of a 9 km model | zone factors (Canterbury split at 15 km from the divide) | more zones (Tasman inland, rf-t26.18; West Coast latitude bands, rf-t26.19) |
| gauge licences | `[scaling] publish = false`: published files raw | WCRC/TDC statements (rf-t26.14) |
| gauges only in 3 councils | factor 1 elsewhere | more councils' Hilltop servers (North Island, Otago, Southland) |
| no hourly IFS step in open GRIB | Open-Meteo hourly | GRIB split evenly (tested worse, L3) |
| climatology for features | NIWA mean annual flood per reach | MfE rainfall grid (blocked), VCSN |

## 6. Gotchas (all observed in NZ)

1. Open runs are late (GRIB +8.5-9.5 h, Open-Meteo +6 h): the observed window lagged 3-9 h until
   the newest run filled leads up to now (`obs_leads = [1, 18]`, rf-t26.12).
2. Splitting 3-hourly sums evenly gives 54 % hourly RMSE in wet hours (`ecmwf.py` docstring).
3. Open-Meteo's 0.1 mm steps lose drizzle (16 % lower over NZ, ≈ 1 % at gauge cells).
4. IFS smears divide rain east: Canterbury east gauges see 0.51 x, divide gauges 1.20 x; West Coast
   errors of ±30-50 % by catchment change sign along the coast.
5. IFS timing is good (r 0.95-0.98), but its peaks are 18-27 % low and 1-2 h early.
6. Hilltop: use the server's `RequestAs` name; `%20`, never `+`; pick the series (raw vs verified)
   whose record reaches nearest now; QC 200 on raw series is not "good"; NZST all year.
7. ECan: Hilltop resets every connection, so use the portal; event gauges have no row for dry hours;
   a click-through agreement; provisional values.
8. Duplicated stations across councils (7 WCRC/TDC + Arthur's Pass), coordinates up to 2.4 km apart:
   compare series, not positions.
9. Dead and half-dead gauges: rules for dry spells (24 h) and under-read events (< 20 % of both the
   neighbours and IFS).
10. A gauge stamped 1 h off at its source (ECan Arthur's Pass): matters for hourly checks only.
11. S3 `503 SlowDown` for minutes: retries with doubling backoff, and a GCS mirror.
12. GitHub schedules: most hourly slots dropped; 60-day inactivity rule; a bot-pushed workflow may
    need the owner to disable and re-enable it; the default branch had to be set to `main`.
13. Hosts blocked from the development container: `data.ecmwf.int`, NASA, JAXA; at first also the
    council servers (later allowed).
14. Tile-edge outlets cut upstream totals (`EDGE`, `AREA_SHORT` flags; fixed by the 1 m merge).
15. `omfiles` is GPL-2.0-only (licence question raised, rf-t26.3).

## 7. Open questions (NZ, from the beads)

- rf-t26.14: WCRC and TDC licences before scaled values are published.
- rf-t26.17: the daily gauge-and-factor job on a `rain-scaling` branch (deferred behind rf-t26.14).
- rf-t26.18 / rf-t26.19: a Tasman inland zone; West Coast bands. Check on a second 30-day window.
- rf-t26.21: Taipo at SHB (catch or location) with WCRC.
- rf-t26.2: revisit IMERG after the Final run for October/November 2026 (≈ February/March 2027).
- rf-t26.15: close once the Worker's hourly `workflow_dispatch` runs show in the Actions tab.

## 8. Sources

All in this repository, read 2026-11-29: `docs/live-rain.md`, `docs/rainfall-scaling.md`,
`docs/rain-gauges.md` (with its 13 external sources), `docs/rainfall-validation-westcoast-2026-11.md`,
`docs/data-sources.md`, `config/rainfall.toml`, `src/river_finder/rainfall/*.py`,
`.github/workflows/rain.yml`, `.github/rain-trigger/worker.js`, `src/river_finder/web/core/credits.js`,
`.beads/issues.jsonl` (rf-t26 and children).

Re-checked 2026-11-28/29 (VERIFIED): ECMWF AWS listing
`https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com/?list-type=2&prefix=20261128/` (0p1 00z at
09:34Z, 06z at 14:27Z; 0p25 00z at 07:34Z); Open-Meteo `https://openmeteo.s3.amazonaws.com/data_spatial/ecmwf_ifs/2026/11/28/`
(00z from 05:39Z; `meta.json`); Open-Meteo bucket README https://github.com/open-meteo/open-data
(CC BY 4.0, `data_spatial` kept 7 days); python-omfiles `LICENSE` (GPL-2.0)
https://github.com/open-meteo/python-omfiles.
