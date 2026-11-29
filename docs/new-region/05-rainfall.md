# 05 Rainfall: radar, forecast models, satellite and gauges

Research for porting river-finder's live rain layer (and the rainfall inputs of the models) to a new
country. Grounded in what New Zealand needed (epic rf-t26), with findings for the three pilots:
Australia, Germany and Czechia. Written 2026-11-29. Nothing here is implemented.

Per-country files (each stands alone):

- [countries/new-zealand/05-rainfall.md](countries/new-zealand/05-rainfall.md): the reference (what NZ
  uses, fields, gotchas)
- [countries/australia/05-rainfall.md](countries/australia/05-rainfall.md)
- [countries/germany/05-rainfall.md](countries/germany/05-rainfall.md)
- [countries/czechia/05-rainfall.md](countries/czechia/05-rainfall.md)

**How the claims were checked.** Each claim carries one of these tags:

| tag | meaning |
|---|---|
| **VERIFIED** | probed from this container on 2026-11-28/29: S3 or GCS listings with `LastModified`, metadata files, index files, one 0.2 MB GeoTIFF |
| **DOC** | read on 2026-11-29 in a primary document, or in maintained client code or docs that quote the provider (file and date given in Sources) |
| **NZ** | measured by the NZ project and recorded in this repository |
| **SEARCH** | from a search engine's summary of the named page on 2026-11-29; the page itself could not be opened (host blocked) |
| **UNVERIFIED** | prior knowledge (to mid-2026), not checked. The reason is given: the host was blocked, or the search budget was used up |

**Limits of this research.** The session's network proxy refused most provider hosts (HTTP 403 on
CONNECT): `opendata.dwd.de`, `opendata.chmi.cz`, `www.bom.gov.au`, `ftp.bom.gov.au`,
`thredds.nci.org.au`, `www.longpaddock.qld.gov.au`, `data.ecmwf.int`, `www.ecmwf.int`,
`confluence.ecmwf.int`, `open-meteo.com`, the NASA and JAXA hosts, `cds.climate.copernicus.eu` and
`data.chc.ucsb.edu`. WebFetch was restricted the same way. The web-search budget, which is shared by
all agents, ran out after two queries; after it reset, nine more queries were made (tag SEARCH). So
the DWD and ČHMÚ facts come mainly from the maintained `wetterdienst` docs (which quote DWD and
ČHMÚ, read 2026-10/11), from Open-Meteo's source code and docs, and from search summaries. Many BoM
facts are UNVERIFIED. The public buckets on S3 and GCS could be reached, and their facts are
VERIFIED. §8 lists the hosts a verification pass needs.

---

## 1. What river-finder needs from this axis

The live layer shows, for every reach, the upstream rain of the past and next 1/3/6/12/24 h, in mm
and m³ (`docs/live-rain.md`). The models may also want rainfall climatology as features (cross-axis:
flow/floods, model transfer).

| # | field | type / unit | space | time | latency need | why | NZ code |
|---|---|---|---|---|---|---|---|
| R1 | observed precipitation, past 24 h | float32 grid, mm per hour; hour-ending UTC (`(h-1, h]`); NaN = no value | ≤ 0.1° (≈ 10 km) required; 1-2 km wanted for small steep catchments | hourly (sub-hourly summed) | ≤ 1-2 h behind now is good; ≤ 6 h is usable for the 24 h window. NZ: the model proxy ends at "now" | the `obs_mm_<x>h` windows | `sources.py:58` `HourlyField`; `buffer.py:43` (24 slots); `config/rainfall.toml:5` (windows) |
| R2 | forecast precipitation, next 24 h | the same, plus the run (issue) time and lead per hour | ≤ 0.1° | hourly; a run every ≤ 6 h | the run must be usable ≤ ~9 h after its base and reach `now + 24 h` | the `fc_mm_<x>h` windows | `ecmwf.py:588` `fc_plan`; `ecmwf.py:614` `EcmwfSource` |
| R3 | grid definition | regular lat/lon window (`GridSpec`: lon0/lat0 of the NW cell centre, step, nx, ny) | as the product | none | none | the cell to catchment weights are built per grid | `grid.py` `GridSpec`; `config/rainfall.toml:27-42` |
| R4 | product tag and priority per hour | uint8 code per slot | none | per hour | none | radar, satellite and model hours share one buffer; a better product replaces a worse one (NRT over NOW) | `sources.py:34` `PRODUCTS`; `buffer.py:122` |
| R5 | run time and lead per hour (model sources) | datetime and int hours | none | per hour | none | the observed proxy takes each hour from the newest run that has it (`obs_leads = [1, 18]`) | `config/rainfall.toml:51`; `ecmwf.py:545` `obs_plan` |
| R6 | cell to local-catchment weights | sparse CSR matrix (rows: local catchments; columns: grid cells), rows sum to 1 | per grid | built once per national rebuild | none | `mm[c] = W @ grid_mm`; `m3 = mm x area` | `weights.py:68` `CatchmentWeights`; `weights.py:370` `build_weights` |
| R7 | upstream totals | per reach and window: mm (mean depth), m³, missing hours, product bits, scale bits, network flags | per reach | each run | the job runs hourly | what the map and the cards show | `upstream.py:774` `compute_totals`; `upstream.py:236` `accumulate`; `live.py` format |
| R8 | gauge hourly series | per gauge: mm per hour-ending UTC hour, QC state (good, raw, suspect, missing), flags, lon/lat, cell, region | point | hourly (sub-hourly records summed) | ≤ 1 day for scaling (a daily update) | regional scale factors over 30 days; outage and under-read rules; validation | `gauges.py:563` `GaugeHours`; `hilltop.py`; `ecanportal.py` |
| R9 | grid values at the gauge cells, 30-40 days | hourly mm at about 200 cells, with the reader, run and lead of each value | gauge cells | hourly | backfill once | the grid side of each factor | `scaling.py:123` `CellStore`; `scaling.py:282` `fill_ecmwf` |
| R10 | scale factor per zone | float, version, history | per zone | daily | none | corrects the model's orographic bias (Canterbury divide 1.195, east 0.508) | `scaling.py:706`, `:774`; `config/rainfall.toml:151-217` |
| R11 | licence and attribution per source | strings shown in `index.json` and on the Info page | none | none | none | the published files are a derived product | `live.py:152` `ECMWF_LICENCE`; `live.py:484` `attribution`; `web/core/credits.js:61-63, 99` |
| R12 | climatology (cross-axis: features) | mean annual precipitation (mm/a), high daily or hourly quantiles or design rainfall (mm), monthly normals, snow share | ≤ 1 km preferred | long-term | none | NZ uses NIWA's mean annual flood (H&C 2018) per reach instead (`ml.py`, `maf.py`); a new country without flood statistics needs a rainfall proxy | none in NZ (the MfE rain grid was blocked: `docs/data-sources.md:80`) |
| R13 | precipitation phase (nice to have) | snowfall vs rain mm, or freezing level | as R1/R2 | hourly | as R1/R2 | in alpine catchments, snow does not run off within 24 h | not used in NZ (sums total precipitation `tp`) |

Output contract (independent of the source): `index.json` plus `<region>.bin.gz` per region, u16
columns of upstream mm in 0.1 mm steps (`live.py:1-120` docstring). A new source only has to yield
`HourlyField`s on a `GridSpec` and have a weight matrix.

**Code changes that new sources would force** (for the coordinator, not done):

1. `GridSpec` is a regular lat/lon grid. RADOLAN (polar stereographic 1 km), ALADIN Central Europe
   (Lambert conformal 2.3 km), Rainfields (projected) and ICON's native triangular grid (DWD's only
   form after 2026-11-30, see §6) need a projected or unstructured grid in `weights.py`. That builder
   already projects pixel centres with pyproj, so the change is limited to the cell lookup.
2. Sub-hourly products (RADOLAN YW/RV every 5 min, IMERG every 30 min) need summing to hour-ending
   hours, and a rule for partial hours.
3. Hour ends that are not on :00 (RADOLAN RW in the CDC archive is stamped hh:50, §6) need a
   re-binning rule.

---

## 2. NZ baseline and lessons

Full detail: [countries/new-zealand/05-rainfall.md](countries/new-zealand/05-rainfall.md).

### 2.1 What runs

| piece | NZ choice | file |
|---|---|---|
| observed source | ECMWF IFS short leads (`ECMWF_OBS`): each hour from the newest run that has it, leads 1-18 | `config/rainfall.toml:15-19, 51`; `ecmwf.py` docstring |
| forecast source | ECMWF IFS next 24 h from the newest run that covers them (`ECMWF_FC`) | `ecmwf.py:588` |
| reader 1 (default) | Open-Meteo's hourly copy of IFS HRES on its native O1280 grid (`s3://openmeteo/data_spatial/ecmwf_ifs/`), 2 range requests (about 0.74 MB) per hour, bilinear to 0.1°, CC BY 4.0 | `ecmwf.py:459` `OpenMeteoReader` |
| reader 2 | ECMWF open data `ifs/0p1/oper` GRIB2 `tp` (3-hourly, split evenly into hours), byte ranges from `.index`; AWS, then the Google mirror | `ecmwf.py:377` `GribReader`; `config/rainfall.toml:59` |
| grid | 0.1° window, 133 x 141 cells, centres on x.x0° | `config/rainfall.toml:35-42` |
| gauges | WCRC and TDC (Hilltop Server), ECan (Open Data Portal): 251 active gauges, 94 % of hours usable | `docs/rain-gauges.md` |
| scaling | ratio of sums per zone over 30 days, with guard rails; computed locally, **not published** (`publish = false`, gauge licences) | `docs/rainfall-scaling.md`; `config/rainfall.toml:151-153` |
| job | GitHub Actions `rain.yml`, stateless, about 1 min: about 36 MB in about 101 requests, totals about 8 s, publish about 4 s; force-push of an orphan commit to branch `rain` | `.github/workflows/rain.yml`; `docs/live-rain.md` |
| trigger | Cloudflare Worker cron at :07 (GitHub's own schedule ran 22 of about 190 slots) | `.github/rain-trigger/worker.js` |
| credits | "Rain: © ECMWF, CC BY 4.0; weather data by Open-Meteo.com (CC BY 4.0). Modified: regridded and summed ..." | `web/core/credits.js:61-63` |

### 2.2 Lessons (each applies to any new country)

| # | lesson | evidence (NZ) |
|---|---|---|
| L1 | **Open model runs arrive late.** The 0.1° GRIB is complete 8.5-9.5 h after the run, Open-Meteo's hourly copy about 6 h after. With leads 1-6 only, the "past" window ended 3-9 h before now. Fix: let the newest run supply leads up to now (`obs_leads = [1, 18]`) | rf-t26.12; `ecmwf.py` docstring; VERIFIED again 2026-11-28 (§4.1) |
| L2 | **"Observed" was a model forecast.** No open radar QPE existed, satellite needed a login and was deferred. The site says "model, not gauged" | rf-t26.2, rf-t26.10 |
| L3 | **Splitting 3-hourly sums evenly is poor for hours**: 54 % relative RMSE in wet hours, the wettest hour 25 % too low; 1 h windows off by 32 %, 23 h windows by 3.5 % | `ecmwf.py` docstring (2026-11-19 06z run) |
| L4 | **Quantisation loses drizzle**: Open-Meteo stores precipitation in 0.1 mm steps, 16 % lower than GRIB over the NZ window, all of it in drizzle; at the gauge cells only 2.4 % of the rain (≈ 1 % on a factor) | `ecmwf.py` docstring; `docs/rainfall-scaling.md` "Reader mix" |
| L5 | **A 9 km model smears orographic rain.** Canterbury gauges within 15 km of the main divide see 1.20 x ECMWF; those east of it see 0.51 x. West Coast catchment errors of ±30-50 % change sign along the coast, so no zone factor removes them | `docs/rainfall-scaling.md` "Zones"; `docs/rainfall-validation-westcoast-2026-11.md` |
| L6 | **Timing is good, peaks are low**: the hourly r for a zone's gauge mean is 0.95-0.98 at lag 0; the centroid is 1-2 h early; the peak hour 18-27 % low | validation report |
| L7 | **Gauge licences block publishing.** Two of three councils state no licence; ECan is CC BY 4.0 but adds "keep public displays current or remove", no advertising, an indemnity, and provisional values | `docs/rain-gauges.md` "Licences"; rf-t26.14 |
| L8 | **Gauge servers are quirky**: names must be the server's own request name (`RequestAs`) with `%20` for spaces; raw vs verified series; quality codes on raw series; local standard time (NZST) all year; dry hours with no row; 4-6 % connection resets (TDC); a server that resets every connection (ECan Hilltop: use the portal); a click-through data agreement | `docs/rain-gauges.md` |
| L9 | **Gauge data is dirty**: the same station published by two councils (8 stations, coordinates up to 2.4 km apart); wrong locations; dead gauges read dry; half-dead gauges under-read (2 mm against 203 mm in the cell); one gauge stamped 1 h off | rf-t26.13, rf-t26.16, rf-t26.20, rf-t26.21 |
| L10 | **Hosts and logins**: `data.ecmwf.int`, NASA and JAXA hosts are blocked from the development container; GSMaP is FTP; IMERG needs Earthdata Login. The cloud buckets (S3, GCS) were reachable | rf-t26 notes; validation report "IMERG" |
| L11 | **Buckets throttle**: S3 answered `503 SlowDown` for minutes (ECMWF bucket, 2026-11-19); retries with backoff and a second mirror | `fetch.py` docstring |
| L12 | **GitHub's scheduler is unreliable** (22 of about 190 hourly slots). It disables schedules after 60 days without activity. A workflow pushed from a bot session may not register a schedule. The default branch must be `main` | rf-t26.15, rf-t26.9 notes; `docs/live-rain.md` |
| L13 | **Retention limits the backfill**: Open-Meteo keeps about 7-8 days of runs; ECMWF's AWS bucket keeps the 0.1° files since 2026-10-20 06z (0.25° since 2023-01) | `docs/rainfall-scaling.md` "The grid side" |
| L14 | **The network matters as much as the rain**: tile-edge outlets and lost inflows cut upstream totals (flags `EDGE`, `AREA_SHORT`); the 5 m reference areas are not published | rf-t26.8, rf-t26.11; `upstream.py` docstring |
| L15 | **Satellite "Final" is too late for validation**: IMERG Final comes about 3.5 months after the month | validation report |
| L16 | **Code licences too**: `omfiles` (the Open-Meteo reader) is GPL-2.0-only (VERIFIED in its `LICENSE`, 2026-11-29); `gribberish` decodes GRIB2 | rf-t26.3 close reason |

---

## 3. Evaluation criteria for a new region

### 3.1 Must have

| criterion | threshold | why (NZ) |
|---|---|---|
| hourly totals | native ≤ 1 h, or a documented, tested way to get hours. A 3 h step is acceptable only as a fallback | L3 |
| observed latency | the newest hour ≤ 2 h behind now (radar or satellite), or a model proxy that reaches now. ≤ 6 h for the 24 h window only | L1, rf-t26.12 |
| forecast | a run at least every 6 h; usable ≤ 9 h after base; horizon ≥ 40 h (24 h + latency + run spacing) | `fc_plan` |
| resolution | ≤ 0.1°; ≤ 2-5 km wanted where runs drain < 50 km² of steep terrain | L5 |
| coverage | every reach of the national network with a margin of at least one cell | `config/rainfall.toml` grids |
| access | anonymous HTTPS or S3/GCS, stable URLs, byte ranges or small files; no click-through; works from GitHub-hosted runners (Azure IPs); ≤ ~150 requests per hourly run | the job is stateless and runs on GitHub |
| licence | allows public redistribution of derived per-reach sums with attribution: CC BY 4.0, OGL or public domain. CC BY-SA only if the published rain files take the same licence | L7 |
| retention | ≥ 24 h of past data on the server for a stateless rebuild; ≥ 30-40 days somewhere for the scaling backfill | L13 |
| format | decodable with Linux wheels: GRIB2 (gribberish or eccodes), HDF5/ODIM (h5py), NetCDF4, GeoTIFF (rasterio), `.om` (omfiles, GPL) | `uv sync --no-dev` in the job |
| time stamps | UTC or a stated offset; interval end stated; accumulation period stated | L8, L9 |

### 3.2 Nice to have

- Gauge-adjusted observed product (radar-gauge merge), or gauges with a clear open licence for the
  regional factors (≥ 3 per zone with ≥ 80 % of hours over 30 days, the NZ guard rails).
- Quality or uncertainty fields; a precipitation-phase product; a nowcast for 0-2 h.
- An archive of ≥ 10 years of the same product (climatology, validation, model features).
- Change notices published in advance (format, grid, URL).
- An ensemble (spread, for a "may be" band). Not used in NZ.

### 3.3 Red flags

| red flag | example |
|---|---|
| no stated licence, or "no redistribution" or "non-commercial" | NZ councils WCRC/TDC; BoM Climate Data Online (its terms were not found; BoM content outside CC BY may need a data licence agreement, SEARCH); MSWEP (CC BY-NC, UNVERIFIED); WorldClim (UNVERIFIED) |
| share-alike that would propagate to the published files | UK Met Office data CC BY-SA 4.0 (DOC, Open-Meteo) |
| indemnity or "keep current or remove" clauses | ECan; SILO GeoTIFF tags ask users to "continually indemnify the State of Queensland" (VERIFIED in the file's tags) |
| login with expiring tokens or approvals | NASA Earthdata (IMERG); ECMWF CDS (ERA5 direct); JAXA (GSMaP) |
| FTP or SFTP only | GSMaP; BoM anonymous FTP products (UNVERIFIED); real-time CMORPH (UNVERIFIED) |
| paid feeds or "registered user" | BoM real-time radar and Rainfields (paid registered service, SEARCH); ECMWF direct real-time dissemination (service charges, DOC) |
| delivery "suspended" | BoM ACCESS-G open delivery since 2025-06-26 (DOC Open-Meteo; VERIFIED data end in its bucket) |
| format or grid change at short notice | DWD: regular lat/lon ICON grids end 2026-11-30 (DOC Open-Meteo); RADOLAN RW now HDF5 named `.bin.hdf5` (DOC wetterdienst) |
| hour ends not on :00, local time without DST rules | RADOLAN RW hh:50 (DOC); NZ councils NZST; Australian daily rain to 9 am local (UNVERIFIED for every source) |
| blocks cloud IP ranges or non-browser clients | reported for BoM (UNVERIFIED) |

### 3.4 Order of preference for "observed"

1. National radar QPE adjusted to gauges, hourly, ≤ 1 h latency (Germany: RADOLAN RW).
2. Radar QPE, unadjusted, plus open gauges for regional factors.
3. Satellite NRT (IMERG Early/Late, GSMaP NRT) with gauge factors. Weak in mountains and cold
   seasons.
4. Short-lead NWP proxy (NZ today), best with a convection-permitting model (ICON-D2, ALADIN
   1 km), with gauge factors.

---

## 4. Global and continental options

### 4.1 Forecast models (also usable as the observed proxy)

| product | provider | grid | time step (precip) | runs, horizon | availability (measured) | access | format | licence, attribution | mountain caveats |
|---|---|---|---|---|---|---|---|---|---|
| IFS HRES open data 0.1° | ECMWF | 0.1° regular (3600 x 1801) | 3-hourly `tp` (accumulated from the start) to 144 h, then 6-hourly to 360 h (00/12z); 06/18z to 144 h | 4/day | VERIFIED: the whole run appears at once on AWS and GCS: 00z at +9.5 h (09:34Z), 06z at +8.45 h; 2 h after the 0.25° files | anonymous S3 `ecmwf-forecasts` (eu-central-1), GCS `ecmwf-open-data`, Azure (SAS token), `data.ecmwf.int` (limit 500 simultaneous connections, DOC) | GRIB2 (CCSDS), JSON `.index` with byte ranges; `tp` message ≈ 1.1 MB global | CC BY 4.0; "© ECMWF"; indicate changes. 0.1° free since 2026-10-20 06z (DOC ECMWF forum; NZ) | 9 km orography: NZ L5 |
| IFS open data 0.25° | ECMWF | 0.25° | as above (3-hourly) | 4/day | VERIFIED: 00z at +7.5 h, 06z at +6.45 h | as above | GRIB2, one file per step | CC BY 4.0 (open since 2024-02, DOC Open-Meteo table) | coarser |
| IFS HRES hourly, native O1280 | ECMWF via Open-Meteo | O1280 reduced Gaussian (~9 km) | **hourly** to 90 h, 3-hourly to 144 h | 4/day | VERIFIED: 00z first files 05:39Z (+5.65 h), run complete +6 h; kept 7 days in `data_spatial` (DOC) | anonymous S3 `openmeteo` (us-west-2) | `.om` (omfiles, GPL-2.0-only library), range reads | CC BY 4.0 (Open-Meteo bucket README); credit ECMWF and Open-Meteo | 0.1 mm quantisation (L4) |
| AIFS Single | ECMWF | 0.25° | `tp` **6-hourly** only (VERIFIED in `.index`) | 4/day to 360 h | VERIFIED: 06z at +5.4-5.5 h on AWS | as IFS open data | GRIB2 | CC BY 4.0 | 6 h steps rule it out for 1-6 h windows |
| GFS | NOAA NCEP | 0.25° (also 0.13° via Open-Meteo `ncep_gfs013`) | hourly to 120 h; `APCP` in 0-1 h ... 0-6 h buckets that reset every 6 h (VERIFIED in `.idx`) | 4/day to 384 h | VERIFIED: 06z f001 at 09:29Z (+3.5 h) on AWS | anonymous S3 `noaa-gfs-bdp-pds`; `.idx` byte ranges (`APCP` ≈ 0.3 MB) | GRIB2 (pgrb2 ≈ 0.5 GB per step) | US public domain (UNVERIFIED wording) | 13-25 km; weaker in steep terrain |
| UKMO Global 10 km | Met Office | ~0.09° x 0.14° (2560 x 1920) | hourly `precipitation_accumulation-PT01H` | 4/day to ~7 days | VERIFIED: 00z hours at 05:45Z (+5.75 h) on AWS; runs kept since 2024-11-27 | anonymous S3 `met-office-atmospheric-model-data` | NetCDF, one file per field and hour (≈ 3 MB global) | **CC BY-SA 4.0** (DOC Open-Meteo): share-alike | 10 km |
| ICON global | DWD | 13 km native (0.125° regular until 2026-11-30) | hourly to 78 h, then 3-hourly | 4/day to 180 h | VERIFIED via Open-Meteo: 06z at 08:42Z (+2.7 h) | `opendata.dwd.de/weather/nwp/icon/` (UNVERIFIED path; blocked here); Open-Meteo S3 | GRIB2 bz2, one file per field and step | CC BY 4.0, "Source: Deutscher Wetterdienst" (DOC) | 13 km |
| ICON-EU | DWD | 6.5 km (0.0625°) | hourly | 8/day; 5 days (Open-Meteo table) | VERIFIED via Open-Meteo: 03z at 05:45Z (+2.75 h) | as ICON | as ICON | as ICON | Europe only |
| ICON-D2 | DWD | 2.2 km (0.02° regular until 2026-11-30) | hourly and 15-min | every 3 h, +48 h | VERIFIED via Open-Meteo: 03z first file 03:46Z, complete 04:23Z (+1.4 h); domain 43.18-58.08 N, 3.94 W-20.34 E | as ICON; Open-Meteo `dwd_icon_d2` | as ICON | as ICON | convection-permitting; covers Germany and Czechia |
| ALADIN CZ 1 km and CE 2.3 km | ČHMÚ | 1 km regular lat/lon (501 x 290, 48.5-51.098 N, 12.0-18.995 E); CE: Lambert 1053 x 837 at 2325 m | hourly, accumulated from the start | 4/day, +72 h | VERIFIED via Open-Meteo: 00z at 03:38Z (+3.6 h) | `opendata.chmi.cz/meteorology/weather/nwp_aladin/{domain}/{HH}/` (DOC Open-Meteo source; blocked here) | **GRIB1**, bzip2, one file per parameter holding all steps | CC BY 4.0 (DOC wetterdienst) | 1 km |
| ACCESS-G / -C / -GE | BoM | G: ~12 km (2048 x 1536) | hourly | 4/day | **open delivery suspended; last run 2025-06-26** (DOC Open-Meteo; VERIFIED: its bucket ends 2025-06-30 07Z). BoM: ACCESS upgraded to APS4, products unchanged (SEARCH, BoM NWP page); in Open-Meteo issue #1416 (Feb-Jun 2026) BoM says ACCESS-G runs operationally, perhaps on FTP, but the maintainer knows of no open licence (SEARCH) | was a server Open-Meteo does not name (`--server`); BoM registered-user services | NetCDF | open licence unclear in 2026 | n/a |

Notes:

- ECMWF opened its whole real-time catalogue under CC BY 4.0 on 2025-10-01. Direct dissemination
  still has service and volume charges; the free subset is the open-data files (DOC, ECMWF news
  2025; search summary). Open-Meteo's hourly O1280 copy comes from the real-time feed, which is
  2 h ahead of the open-data files (DOC Open-Meteo ECMWF page).
- The `ecmwf-opendata` README still says 06/18z HRES runs go "0 to 90 by 3". The 2026-11-28 06z
  `0p1` run had 49 steps, 0-144 by 3 (VERIFIED). Trust the listing.
- The 0.25° `-fc.grib2` is one file per step; at 0.1° there are `-fc-sfc` (≈ 80 MB) and `-fc-pl`
  (≈ 380 MB) files per step (VERIFIED).

### 4.2 Satellite precipitation

| product | grid | time step | latency | coverage | access | format | licence | caveats | status |
|---|---|---|---|---|---|---|---|---|---|
| GPM IMERG V07 Early / Late / Final | 0.1°, centres x.x5° | 30 min | ~4 h / ~12-14 h / ~3.5 months (Final is calibrated to GPCC monthly gauges) | full at 60 N-60 S; partial to the poles | GES DISC with an Earthdata Login (approval of "NASA GESDISC DATA ARCHIVE"); PPS NRT servers (registration) | HDF5/NetCDF4; GeoTIFF on PPS | NASA open data, no restriction on reuse; citation (UNVERIFIED wording) | underestimates heavy orographic rain (Southern Alps, western Tasmania); IR-heavy and weak in cold seasons; frozen surfaces masked | NZ (hosts blocked, deferred rf-t26.2); not probed |
| JAXA GSMaP NOW / NRT / MVK / Gauge | 0.1°, centres x.x5° | 1 h (NOW 30 min) | NOW ~0 h; NRT ~4 h; MVK and Gauge ~3 days | 60 N-60 S | FTP/SFTP after registration (hokusai.eorc.jaxa.jp); G-Portal | binary / NetCDF / GeoTIFF | JAXA terms; redistribution of derived products to confirm (UNVERIFIED) | as IMERG; GSMaP_Gauge is adjusted to CPC daily gauges | NZ (FTP, account; abandoned 2026-11-19) |
| CMORPH CDR v1 | 8 km / 30 min; 0.25° hourly and daily | as left | **~5 months** (VERIFIED: AWS to 2026-06) | 60 N-60 S | anonymous S3 `noaa-cdr-precip-cmorph-pds` | NetCDF | NOAA CDR, public domain (UNVERIFIED wording) | climate record only | VERIFIED |
| CMORPH real time (CPC) | 8 km | 30 min | ~2-3 h (UNVERIFIED) | 60 N-60 S | CPC FTP (UNVERIFIED) | binary | public domain | not probed | UNVERIFIED (host blocked) |
| PERSIANN-CCS / PDIR-Now | 0.04° | 1 h | ~1 h / 15-60 min (UNVERIFIED) | 60 N-60 S | CHRS data portal, UC Irvine | NetCDF/GeoTIFF | free with citation (UNVERIFIED) | IR only: poor for warm orographic rain | UNVERIFIED |
| PERSIANN-CDR | 0.25° | daily | ~2.5-4 months (VERIFIED: AWS to 2026-07-31, files made 2026-10-13) | 60 N-60 S | anonymous S3 `noaa-cdr-precip-persiann-pds` | NetCDF | NOAA CDR | daily only | VERIFIED |

Verdict: satellite is a fallback for countries with no radar and no gauges. It is not the answer for
mountain catchments in the pilots. All three pilots lie inside 60 N-60 S. Germany and Czechia
(47-55 N) have frozen surfaces in winter, which the microwave retrievals mask.

### 4.3 Reanalysis and climatology (features, validation, backfill)

| product | grid | period, latency | access | licence | use | caveats | status |
|---|---|---|---|---|---|---|---|
| ERA5 | 0.25°, hourly | 1940-; ERA5T ~5 days | CDS (account and key); mirrors: Open-Meteo `data/copernicus_era5`, AWS `nsf-ncar-era5`, GCS `gcp-public-data-arco-era5` | Copernicus licence; reported CC BY 4.0 since the 2024-25 CDS move (UNVERIFIED) | long-term statistics, event context | 31 km: smooths orographic rain | VERIFIED latency (Open-Meteo data ends 2026-11-24 on 11-29); AWS NCAR copy ends 2026-07 |
| ERA5-Land | 0.1°, hourly | 1950-; ~5 days | as ERA5 | as ERA5 | soil moisture, snow (cross-axis flow) | **precipitation is ERA5's, interpolated, not re-modelled** (UNVERIFIED but well known) | VERIFIED latency (Open-Meteo) |
| MSWEP v2.8 | 0.1°, 3-hourly | 1979- (an NRT variant exists) | request form, Google Drive (gloh2o.org) | CC BY-NC 4.0 (UNVERIFIED) | climatology merged from gauges, satellite and reanalysis | non-commercial | UNVERIFIED |
| CHIRPS v2.0 | 0.05°, daily | 1981-; preliminary ~2 days, final ~3 weeks | `data.chc.ucsb.edu` | public domain or CC0 (UNVERIFIED) | climatology | **50 S-50 N only**: misses northern Germany and northern Czechia | UNVERIFIED (host blocked) |
| WorldClim 2.1 | 30″ (~1 km), monthly normals 1970-2000 | static | geodata.ucdavis.edu | free for non-commercial use; no redistribution without permission (UNVERIFIED) | mean annual and seasonal precipitation | station interpolation; weak in data-poor mountains | UNVERIFIED |
| CHELSA v2.1 | 30″, normals 1981-2010 and monthly series | static | chelsa-climate.org (S3-like) | to check (UNVERIFIED) | orographically downscaled precipitation (wind and valley effects) | model-based | UNVERIFIED |
| GPCC | 0.25-1°, monthly and daily | 1891-; monitoring ~2 months | DWD | CC BY 4.0 (UNVERIFIED) | gauge reference | coarse | UNVERIFIED |
| E-OBS | 0.1°, daily, Europe | 1950-; monthly updates | ECA&D / CDS | to check: historically non-commercial research only (UNVERIFIED) | European climatology | gauge density varies | UNVERIFIED |
| OPERA composites via the EUMETNET Open Radar Data (ORD) API | EUMETNET, ~2 km, Europe: maximum reflectivity, instantaneous rain rate, 1 h accumulation | real time; single-site data in a 24 h rolling cache, archive from 2012 | ORD API; onboarding through MeteoGate, no whitelisting any more | composites **CC BY 4.0** (EUMETNET holds the rights); single-site data CC BY 4.0 by default with exceptions in the metadata (e.g. Météo-France: Etalab 2.0); some data under a research licence | cross-border radar (Czech and German margins) | not gauge-adjusted; no dual-pol exchange yet | SEARCH (ORD docs `eumetnet.github.io/openradardata-documentation`) |

### 4.4 APIs and aggregators

| service | what | terms | fit |
|---|---|---|---|
| Open-Meteo API (`api.open-meteo.com`) | point time series from all models above | free API for non-commercial use only: < 10,000 calls/day, 5,000/h, 600/min; data CC BY 4.0; "link next to any location data are displayed" (DOC, terms and licence pages) | points only: unsuitable for 10⁵-10⁶ catchments. Use the S3 bucket |
| Open-Meteo S3 (`s3://openmeteo`) | `data_spatial/<model>/<run>/<time>.om` (7 days), `data/` (rolling time series), `data_run/` (3 months) | CC BY 4.0, no stated call limits (DOC bucket README) | what NZ uses. Models useful here: `ecmwf_ifs`, `dwd_icon_d2`, `dwd_icon_eu`, `dwd_icon`, `chmi_aladin_cz_1km`, `chmi_aladin_central_europe_2km`, `ukmo_global_deterministic_10km`, `ncep_gfs013`; `bom_access_global` ends 2025-06-30 (VERIFIED) |
| wetterdienst (Python, MIT) | clients for DWD (observations, radar, RADOLAN, MOSMIX, KOSTRA), ČHMÚ observations and 20 other services, with a licence table | its docs quote each provider's terms (read 2026-10/11) | a reference for DWD and ČHMÚ paths and quirks |

---

## 5. Pilot countries

Summary. The details, tables and sources are in the country files.

| | Australia | Germany | Czechia |
|---|---|---|---|
| best observed | **no open radar QPE**: real-time radar is a paid registered service, and radar data needs a BoM data licence agreement; the charges page lists an "All Rainfields rainfall estimates and forecasts" NetCDF4 bundle (SEARCH). Use the IFS short-lead proxy (as NZ) plus gauge factors; IMERG Early/Late if an Earthdata login is accepted | **RADOLAN RW** (1 km, hourly, gauge-adjusted, a new file every 10 min since 2024; CC BY 4.0), YW/RV (5 min) for the newest hour | **ČHMÚ `merge1h`**: radar merged with ČHMÚ and partner gauges (kriging with external drift), HDF5 at `opendata.chmi.cz/meteorology/weather/radar/composite/merge1h/hdf5/` (SEARCH; latency and licence wording to verify). Fallbacks: ICON-D2 or ALADIN 1 km short-lead proxy |
| best forecast | ECMWF IFS 0.1° (open data or Open-Meteo hourly). ACCESS suspended since 2025-06-26 | ICON-D2 (2.2 km, 3-hourly runs, +1.4 h), then IFS | ALADIN CZ 1 km (+72 h, +3.6 h latency), ICON-D2 |
| nowcast | none open (Rainfields forecasts are in the paid bundle, SEARCH) | RADVOR in RV: +5 to +120 min every 5 min (DOC) | `composite/fct_pseudocappi2km/` reflectivity forecast (SEARCH); a precipitation nowcast is UNVERIFIED |
| gauges | BoM Water Data Online (CC BY, 3.0 AU or 4.0 by source; some suppliers must be asked; **no real-time data**, SEARCH) and state real-time portals (UNVERIFIED); BoM Climate Data Online daily (terms not found) | DWD CDC 10-min "now" and hourly (CC BY 4.0, over 1000 stations) | ČHMÚ open data 10-min and hourly CSV from 2018 (CC BY 4.0); real-time path UNVERIFIED |
| daily grids, climatology | **SILO** daily 0.05° from 1889, CC BY 4.0, S3 (VERIFIED, updated daily); AGCD (UNVERIFIED) | HYRAS-DE-PR, REGNIE, RADKLIM, KOSTRA-DWD-2020 (CC BY 4.0) | ČHMÚ grids (UNVERIFIED); E-OBS, ERA5-Land, CHELSA |
| licence risk | **high** (BoM copyright and fees; state agency terms) | low (CC BY 4.0 nationally; EU High-Value Datasets) | low to medium (CC BY 4.0; check radar products) |
| port effort | low (NZ code as is: new IFS window, new gauge adapters) | medium (projected 1 km grids, HDF5/ODIM, hh:50 hours, 5-min summing, native ICON grid) | medium (radar ODIM HDF5 on a projected grid, GRIB1 bz2, cross-border headwaters) |

EU context: Implementing Regulation (EU) 2023/138 on High-Value Datasets lists five meteorological
datasets: station observations, validated observations, warnings, **radar data** (per radar and
national composites: reflectivity, dual-pol variables, precipitation rate and accumulation, radial
velocity) and **NWP model data**. They must be free of charge, and implemented by June 2024 (SEARCH:
data.europa.eu and the EUMETNET ORD HVD summary). The licence condition (CC BY 4.0 or less
restrictive) and the exact date (9 June 2024) are UNVERIFIED wording. This explains DWD's and
ČHMÚ's CC BY 4.0 data and ČHMÚ's radar portal (opened June 2024). Australia has no equivalent rule:
BoM has fee-based registered services (Registered User establishment fee $1,271, annual FTP
registration $1,220, SEARCH: BoM charges page) and new data licence agreements (April, June and
October 2026 versions, SEARCH).

---

## 6. Gotchas and traps

### 6.1 Data

| # | trap | detail | mitigation |
|---|---|---|---|
| G1 | "observed" may be a model | NZ shows a forecast as the past | label per product (the `products` bits in the region files already do this); prefer radar where open |
| G2 | open-data latency | IFS 0.1° +8.5-9.5 h, 0.25° +6.5-7.5 h, the Open-Meteo hourly copy +6 h, AIFS +5.5 h, GFS +3.5 h, UKMO +5.75 h, ICON-D2 +1.4 h, ALADIN +3.6 h (VERIFIED §4.1) | the `obs_leads` rule: the newest run fills hours up to now |
| G3 | step and accumulation conventions | IFS `tp` accumulates from the run start (3-hourly); GFS `APCP` buckets reset every 6 h (0-1, ..., 0-6 h); ALADIN accumulates from the start over 72 h, all steps in one GRIB1 file; AIFS 6-hourly; Open-Meteo leaves out the first step of backward-summed variables (DOC) | difference per step; test against sums |
| G4 | hour alignment | RADOLAN RW of the CDC archive covers hh-1:50 to hh:50 (wetterdienst aligns RW to "the most recent 50 minute mark"); the operational folder lists an RW every 10 min (DOC); daily station totals end at 06 UTC (ČHMÚ, DOC), 9 am local (Australia, UNVERIFIED), 05:50 UTC (RADOLAN SF, UNVERIFIED) | re-bin to hour-ending :00 (e.g. from YW 5-min, or accept a 10 min shift and record it) |
| G5 | DWD grid change | Open-Meteo: "On 30 November 2026, the regular latitude-longitude grids for ICON global, EU and D2 will be replaced with the native ICON grids" (DWD announcement `opendata_september2026_1`, DOC via Open-Meteo, not read directly) | build weights on the native triangles (DWD publishes grid files with cell centres), or read Open-Meteo's copy |
| G6 | RADOLAN format change | RW/RY/SF/YW are now HDF5 although named `...---bin.hdf5`; the old wradlib binary reader fails on them; the CDC archive still has RADOLAN binary `.gz`/`.tar.gz` (DOC wetterdienst) | read with h5py (or wradlib ≥ 2.6) and keep both readers |
| G7 | projected grids | RADOLAN DE1200: 1100 x 1200 cells of 1 km, polar stereographic (`+proj=stere +lat_ts=60`, DOC); ALADIN CE Lambert; ICON native triangles | generalise `GridSpec` and `weights.py` (§1) |
| G8 | quantisation | Open-Meteo 0.1 mm (L4); RADOLAN RW gain 0.1 mm, YW 0.01 mm/h (DOC) | keep the drizzle threshold in mind for factors |
| G9 | orographic bias | IFS 9 km (NZ L5); radar beam blockage and overshooting in the Alps, Black Forest, Bavarian Forest/Šumava, Krkonoše, the Great Dividing Range and western Tasmania (UNVERIFIED specifics); satellite misses warm orographic rain | gauge zones by distance to ridges (NZ `[[scaling.zones]]`); prefer gauge-adjusted radar |
| G10 | snow | rain-window totals overstate runoff when precipitation falls as snow (Alps, Krkonoše/Šumava, Snowy Mountains, Tasmanian highlands); radar measures snow as precipitation | use the phase fields (IFS `sf`, ALADIN `SURFSNOWFALL`/`SURFRAINFALL`, DWD HYMEC classes, DOC); cross-axis flow |
| G11 | gauge licences | NZ WCRC/TDC unlicensed; BoM gauges and state agencies (UNVERIFIED) | `publish = false` gate per council (exists); confirm before launch |
| G12 | gauge copies | stations published by two agencies (NZ: 8 stations; DWD vs Länder and ČHMÚ vs river boards are likely, UNVERIFIED) | `find_copies` by series agreement (exists) |
| G13 | radar already uses the gauges | RADOLAN RW is adjusted with DWD gauges, so scaling it to the same gauges is circular | use the gauges for validation, or hold out a gauge set |
| G14 | share-alike and non-commercial | UKMO CC BY-SA 4.0; MSWEP CC BY-NC; Open-Meteo **API** non-commercial (the S3 data is CC BY 4.0) | stay on CC BY/public domain for published values |
| G15 | indemnities | SILO's files ask users to indemnify Queensland (VERIFIED in the GeoTIFF tags) while its README says CC BY 4.0 | owner to accept or avoid |
| G16 | retention | Open-Meteo `data_spatial` 7 days; DWD radar about 2 days in `weather/radar` (DOC); DWD NWP about 1 day (UNVERIFIED); ČHMÚ radar composites about 7 days (SEARCH, a third-party pull request); ORD single-site data 24 h (SEARCH); IFS on AWS since 2023 (0.25°) and 2026-10-20 (0.1°) | stateless job reads what is on the server; backfill early, and keep a cell store for the scaling window |
| G17 | volume | GFS pgrb2 ≈ 0.5 GB per step (use `.idx` ranges); IFS 0.1° sfc ≈ 80 MB per step (ranges: 1.1 MB); RADOLAN RV `.tar` 7.7 MB per run, analysis ≈ 320 kB (DOC); UKMO 3 MB per global hourly field | always range-read or pick small files |
| G18 | weights size | a 1 km grid over Germany has about 1.3 M cells; most local catchments fall in 1-3 cells, so the CSR matrix stays near rows x 2 (NZ 0.1°: 18 MB) | fine; rebuild per grid |
| G19 | dataset version drift | IMERG V07 (a V08 may come), RADKLIM versions, HYRAS versions, SILO reprocessing (the 2023-2024 annual files were rewritten 2026-04-14, VERIFIED) | record version and file time in the manifest (as `rain inputs` does) |
| G20 | cross-border catchments | Czech rivers rise in Poland, Germany, Austria; German ones in Austria, Switzerland, Czechia | the grid window must cover every upstream pixel, not just the country |

### 6.2 Hosting the hourly job

| # | trap | detail | mitigation |
|---|---|---|---|
| H1 | GitHub's scheduler drops runs | NZ: 22 of about 190 hourly slots ran (2026-11-21..29) | external cron (Cloudflare Worker, `.github/rain-trigger/`) calling `workflow_dispatch`; one Worker can start several country workflows (free plan: 5 cron triggers per account) |
| H2 | 60-day inactivity rule | scheduled workflows in public repos are disabled after 60 days without activity | the Worker re-enables `disabled_inactivity` |
| H3 | registration of schedules | NZ: a workflow pushed from a bot session did not register its schedule until the owner disabled and re-enabled it; the default branch must be `main` | owner re-enables after workflow edits |
| H4 | runner network | GitHub-hosted runners have open egress; some providers block cloud IPs or non-browser clients (reported for BoM, UNVERIFIED); FTP is possible from runners but fragile | prefer S3/HTTPS; test with one `workflow_dispatch` before relying on a host |
| H5 | development container proxy | blocked here: `opendata.dwd.de`, `opendata.chmi.cz`, `*.bom.gov.au`, `thredds.nci.org.au`, `www.longpaddock.qld.gov.au`, `data.ecmwf.int`, NASA, JAXA, CDS. Reachable: `*.s3.amazonaws.com`, `storage.googleapis.com`, `raw.githubusercontent.com`, `pypi.org` | the owner adds exact hosts to the environment before any implementation |
| H6 | job time and run minute | NZ: :07 trigger, about 1 min fetch. Germany: RW and YW land 10-40 min after their time; an :07 run gets the previous hour's RW only if RW is out by then (UNVERIFIED). Australia: a national IFS window is about 7x NZ's area | choose the trigger minute per country; budget about 5 min per country |
| H7 | concurrency and branch layout | one `rain` branch with a flat file list (NZ) | per-country prefix or branch (`rain/<country>/index.json`); one `concurrency` group per country |
| H8 | throttling | S3 `503 SlowDown` (NZ); `data.ecmwf.int` 500 simultaneous connections (DOC); Open-Meteo API rate limits per IP (DOC) | retries with backoff, mirrors, range reads |
| H9 | secrets | IMERG (Earthdata token), CDS key, JAXA account: tokens expire and need renewal | avoid sources that need keys in the hourly job, or store them as network secrets and alert on expiry |
| H10 | failure noise | failed runs email the owner | the NZ exit-code contract: 75 = no new data (keep files), anything else fails; `STALE_HOURS` 12 |

---

## 7. Open questions for the project owner

1. **What may "observed" be?** Real measurements (radar) where a country has them, and the model
   proxy elsewhere, with the product shown per window? Or one method everywhere for comparability?
2. **Australia without open radar.** Is a model-only "past 24 h" (as NZ today) acceptable? Or should
   the project (a) register for NASA Earthdata (IMERG Early/Late), (b) register with JAXA (GSMaP),
   or (c) ask BoM about Rainfields or ACCESS access and terms? Contact is for the owner.
3. **Licences.** Accept CC BY-SA sources (UK Met Office) if the published rain files then become
   CC BY-SA? Accept non-commercial sources (MSWEP, the Open-Meteo API, possibly BoM CDO) given that
   the site is free? Accept indemnity clauses (SILO, ECan)?
4. **Code generalisation.** Approve extending `GridSpec`/`weights.py` to projected and unstructured
   grids (RADOLAN, ALADIN CE, ICON native) instead of using Open-Meteo's regridded copies?
5. **Germany: gauge scaling.** RADOLAN RW is already gauge-adjusted. Skip `rain scale` for it and
   keep the gauges for validation only?
6. **Czechia: radar.** ČHMÚ's `merge1h` (radar merged with gauges) is on `opendata.chmi.cz`
   (SEARCH). Use it as the observed product once a verification pass (host to be allowed) has
   measured its latency and grid, with ICON-D2 or ALADIN short leads for the newest hour?
7. **Snow.** For the alpine pilots, show rain and snowfall separately, or show total precipitation as
   NZ does?
8. **Domain scope.** National grids, or only regions with known or candidate runs (for Australia:
   Tasmania, the Victorian and NSW Alps, the NSW and Queensland coastal ranges, the wet tropics)?
   This affects the job's download volume about 5x.
9. **Hosting layout.** One workflow per country (separate failure emails, branches, triggers) or one
   job for all? Which hosts may be added to the development environment (list in H5)?
10. **Climatology features.** Which rainfall climatology to use as the mean-annual-flood proxy where
    no flood statistics exist (cross-axis with flow/floods and model transfer): national grids
    (SILO/AGCD, HYRAS, ČHMÚ) or one global set (ERA5-Land, CHELSA) for comparable features?
11. **Code licence.** `omfiles` is GPL-2.0-only. Is that acceptable for the repository's licence,
    or should the GRIB path be the default where it is not slower (Germany and Czechia have native
    hourly GRIB)?

---

## 8. Sources

Accessed 2026-11-29 unless noted. "Probed" = listing or metadata read by script from this container.

**Probed buckets and files (VERIFIED)**

- ECMWF open data on AWS: `https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com/` (listings
  `20261128/{00,06}z/ifs/{0p1,0p25}/oper/`, `aifs-single/0p25/oper/`, `.index` files)
- ECMWF open data on Google Cloud: `https://storage.googleapis.com/ecmwf-open-data/`
- Open-Meteo on AWS: `https://openmeteo.s3.amazonaws.com/` (`data_spatial/<model>/2026/11/28/`,
  `meta.json`, `data/<model>/static/meta.json`)
- NOAA GFS: `https://noaa-gfs-bdp-pds.s3.amazonaws.com/` (`gfs.20261128/06/atmos/`, `.idx`)
- Met Office: `https://met-office-atmospheric-model-data.s3.amazonaws.com/` (`global-deterministic-10km/`)
- NOAA CDR CMORPH and PERSIANN: `https://noaa-cdr-precip-cmorph-pds.s3.amazonaws.com/`,
  `https://noaa-cdr-precip-persiann-pds.s3.amazonaws.com/`
- NSF NCAR ERA5: `https://nsf-ncar-era5.s3.amazonaws.com/`
- SILO: `https://silo-open-data.s3.amazonaws.com/` (README; `Official/daily/daily_rain/2026/`;
  GeoTIFF `20261128.daily_rain.tif` tags)

**Documents read (DOC)**

- ECMWF, `ecmwf-opendata` README: https://github.com/ecmwf/ecmwf-opendata (raw `README.md`)
- Open-Meteo, open-data README (bucket layout, retention, licence): https://github.com/open-meteo/open-data
- Open-Meteo website source, pages `docs/ecmwf-api`, `docs/dwd-api`, `docs/chmi-api`, `docs/bom-api`,
  `docs/ukmo-api`, `licence`, `terms`: https://github.com/open-meteo/open-meteo-website (`src/routes/en/...`)
- Open-Meteo server source: `Sources/App/Chmi/ChmiDomain.swift`, `ChmiDownloader.swift`,
  `Sources/App/Bom/BomDomain.swift`, `BomDownloader.swift`, `CHANGELOG.md`: https://github.com/open-meteo/open-meteo
- wetterdienst docs (they quote DWD and ČHMÚ, read by their maintainers 2026-10-22 to 2026-11-19):
  `README.md`, `docs/data/provider/licenses.md`, `docs/data/provider/dwd/index.md`,
  `docs/data/provider/dwd/radar/index.md`, `docs/data/provider/dwd/observation/{index,hourly,10_minutes}.md`,
  `docs/data/provider/chmi/index.md`, `docs/data/provider/chmi/observation/{index,hourly,daily}.md`;
  source `src/wetterdienst/provider/chmi/observation/api.py`, `src/wetterdienst/provider/dwd/radar/api.py`:
  https://github.com/earthobservations/wetterdienst
- pysteps `pysteps/io/importers.py` (`import_bom_rf3`, BoM Rainfields3 NetCDF): https://github.com/pySTEPS/pysteps
- python-omfiles `LICENSE` and `pyproject.toml` (GPL-2.0-only): https://github.com/open-meteo/python-omfiles

**Search summaries (the pages themselves were blocked)**

- ECMWF, "ECMWF makes its entire Real-time Catalogue open to all" (2025):
  https://www.ecmwf.int/en/about/media-centre/news/2025/ecmwf-makes-its-entire-real-time-catalogue-open-all
- ECMWF, "ECMWF to achieve fully open data status in 2025":
  https://www.ecmwf.int/en/about/media-centre/news/2025/ecmwf-achieve-fully-open-data-status-2025
- ECMWF forum, "ECMWF's 9km data is free and open from Tuesday 20th October":
  https://forum.ecmwf.int/t/ecmwfs-9km-data-is-free-and-open-from-tuesday-20th-october/15459
- ECMWF Confluence, "ECMWF open data: what's new at 0.1°":
  https://confluence.ecmwf.int/spaces/DAC/pages/738041087/ECMWF+open+data+what+s+new+at+0.1%C2%B0
- Open-Meteo ECMWF API docs: https://open-meteo.com/en/docs/ecmwf-api
- ČHMÚ, "Description of radar data on CHMI server opendata.chmi.cz" (v1.0 2024-06-05, v1.1
  2024-06-10): https://opendata.chmi.cz/meteorology/weather/radar/radar_description_en.pdf ;
  directory indexes `.../radar/composite/merge1h/hdf5/`, `.../composite/maxz/hdf5/`,
  `.../composite/fct_pseudocappi2km/hdf5/`; ha-chmi (merge1h description):
  https://github.com/xripper/ha-chmi ; MeteoVerdict PR #92 (composites kept about 7 days):
  https://github.com/JerryWoof/MeteoVerdict/pull/92 ; getRad `get_pvol_cz.R`:
  https://rdrr.io/cran/getRad/src/R/get_pvol_cz.R
- EUMETNET Open Radar Data docs: https://eumetnet.github.io/openradardata-documentation/1-ORD-API-overview/ ,
  https://eumetnet.github.io/openradardata-documentation/ORD_HVD_summary/
- BoM: charges https://www.bom.gov.au/other/charges.shtml ; copyright https://www.bom.gov.au/copyright ;
  data licence agreement (October 2026)
  https://www.bom.gov.au/sites/default/files/2026-10/bureau-of-meteorology-data-licence-agreement-october-2026.pdf ;
  policy for licensing water information (2026)
  https://www.bom.gov.au/sites/default/files/2026-06/policy-for-licensing-information-water.pdf ;
  ACCESS NWP data https://www.bom.gov.au/nwp/doc/access/NWPData.shtml ; radar images user guide
  https://www.bom.gov.au/catalogue/Bureau_of_Meteorology_radar_images_user_guide.pdf ; Water Data
  Online on data.gov.au https://www.data.gov.au/data/dataset/water-data-online ; WDO FAQ
  https://www.bom.gov.au/waterdata/wiski-web-public/faq.htm
- Open-Meteo issue #1416, "BOM ACCESS-G not being updated": https://github.com/open-meteo/open-meteo/issues/1416
- DWD RADOLAN: wetterdienst discussion #1143 https://www.github.com/earthobservations/wetterdienst/discussions/1143 ;
  DWD CDC newsletter 2024 (RW every ten minutes, cited by the DWD library); RADKLIM landing pages
  https://opendata.dwd.de/climate_environment/CDC/help/landing_pages/doi_landingpage_RADKLIM_RW_V2017.002-en.html
- EU High-Value Datasets: https://data.europa.eu/en/news-events/news/high-value-datasets-what-has-changed-and-what-will-come-next ;
  https://datos.gob.es/en/blog/high-value-meteorological-datasets

**Cited but not read (blocked)**

- DWD announcement (regular-grid retirement), cited by Open-Meteo:
  https://www.dwd.de/DE/leistungen/opendata/neuigkeiten/opendata_september2026_1.html
- DWD radar range announcement, cited by wetterdienst:
  https://www.dwd.de/DE/leistungen/opendata/neuigkeiten/opendata_november2026_1.html
- DWD open data: https://opendata.dwd.de/ ; ČHMÚ open data: https://opendata.chmi.cz/ ; BoM:
  http://www.bom.gov.au/nwp/doc/access/NWPData.shtml ; SILO: https://www.longpaddock.qld.gov.au/silo/
- NASA GES DISC IMERG: https://gpm1.gesdisc.eosdis.nasa.gov/ ; JAXA GSMaP: https://sharaku.eorc.jaxa.jp/GSMaP/

**Hosts a verification pass needs** (to be allowed in the development environment by the owner;
none needs a key unless stated)

| country | hosts | to verify |
|---|---|---|
| all | `data.ecmwf.int`, `www.ecmwf.int`, `confluence.ecmwf.int`, `open-meteo.com` | ECMWF open-data release times and terms; Open-Meteo docs |
| Germany (and ICON-D2 for Czechia) | `opendata.dwd.de`, `www.dwd.de` | RW/YW/RV latencies (`Last-Modified`), ICON-D2 paths after the native-grid switch, HYRAS/REGNIE/RADKLIM versions, attribution rules |
| Czechia | `opendata.chmi.cz`, `www.chmi.cz`, `data.gov.cz` | `merge1h` grid, latency and retention; the real-time station folder; ALADIN file sizes; licence statement |
| Australia | `www.bom.gov.au` (`reg.bom.gov.au`, FTP `ftp.bom.gov.au` needs a non-HTTPS route), `thredds.nci.org.au`, `www.longpaddock.qld.gov.au`, state portals (`realtimedata.waternsw.com.au`, `data.water.vic.gov.au`, `water-monitoring.information.qld.gov.au`) | ACCESS terms, CDO terms, WDO/KiWIS API, AGCD, BARRA2, IFD, SILO API |
| satellite | `gpm1.gesdisc.eosdis.nasa.gov`, `urs.earthdata.nasa.gov` (Earthdata Login), `jsimpsonhttps.pps.eosdis.nasa.gov`; `sharaku.eorc.jaxa.jp` (GSMaP FTP needs an account) | IMERG latency and licence; GSMaP terms |
| Europe | `eumetnet.github.io`, the ORD API host (MeteoGate) | OPERA composite access from runners |
| climatology | `cds.climate.copernicus.eu` (key), `data.chc.ucsb.edu`, `www.gloh2o.org`, `geodata.ucdavis.edu`, `chelsa-climate.org` | ERA5, CHIRPS, MSWEP, WorldClim and CHELSA licences |

**This repository (NZ baseline)**

`docs/live-rain.md`, `docs/rainfall-scaling.md`, `docs/rain-gauges.md`,
`docs/rainfall-validation-westcoast-2026-11.md`, `docs/data-sources.md`, `config/rainfall.toml`,
`src/river_finder/rainfall/{sources,grid,buffer,ecmwf,fetch,weights,upstream,gauges,hilltop,ecanportal,scaling,live}.py`,
`.github/workflows/rain.yml`, `.github/rain-trigger/worker.js`, `src/river_finder/web/core/credits.js`,
`.beads/issues.jsonl` (rf-t26, rf-t26.1-.21).
