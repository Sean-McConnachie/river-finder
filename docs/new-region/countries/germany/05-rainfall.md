# Germany: rainfall (axis 05)

Live rain (past and next 1-24 h over each reach's upstream catchment) and rainfall climatology for a
port of river-finder to Germany. Written 2026-11-29. Main axis report:
[../../05-rainfall.md](../../05-rainfall.md). NZ reference:
[../new-zealand/05-rainfall.md](../new-zealand/05-rainfall.md).

Tags: **VERIFIED** = probed from this container on 2026-11-28/29 (first pass, Open-Meteo and ECMWF
buckets only); **[V 2026-11-29]** = probed directly on DWD (or the named host) in the verification
pass of 2026-11-29, 18:36-18:58 UTC (URL cited; all times UTC unless marked); **DOC** = read on
2026-11-29 in maintained docs or code that quote DWD (mainly the `wetterdienst` docs, whose maintainers
read DWD's listings and terms on 2026-10-22 to 2026-11-19, and Open-Meteo's docs and code); **SEARCH**
= from a search engine's summary of the named page on 2026-11-29 (page not opened); **UNVERIFIED**
(= [U]) = prior knowledge, not checked. In the first pass `opendata.dwd.de` and `www.dwd.de` were
blocked by the session proxy; in the verification pass both were open (see the log at the end).

## 1. Recommended sources and why

| use | recommendation | why |
|---|---|---|
| observed, past 1-24 h | **RADOLAN RW**: hourly precipitation, 1 km, adjusted to DWD's gauges (`camethod` = "RGA: STANDARD ADJUSTMENT WITH GAUGES" in the file, [V 2026-11-29]) | real measurements, gauge-adjusted, national, CC BY 4.0, anonymous HTTPS. A new RW file every 10 min, each the 60 min ending at its file time, out **25-28 min** after that end ([V 2026-11-29], 288 files). Better than any model or satellite for the past hours |
| observed, the newest hour | **RADOLAN RY** (5-min rate, unadjusted, out **0.3-2.6 min** after its interval, [V 2026-11-29]) or the **RV composite** (5-min accumulation, out 3.2-7.0 min, [V 2026-11-29]); YW (5-min, "QUASI-ADJUSTED WITH GAUGES", out 35-43 min, [V 2026-11-29]) only for hours it has reached. (corrected 2026-11-29: was YW or RV; YW lags about 40 min, RY and RV reach now within minutes) | fills the hour RW has not reached yet, so the window ends near now |
| nowcast, 0-2 h | **RV composite forecasts** (RADVOR, analysis + 24 lead times to +120 min, 25 ODIM HDF5 members per `.tar`, [V 2026-11-29]) | joins observed and forecast; optional |
| forecast, next 1-24 h | **ICON-D2** (2.2 km, a run every 3 h to +48 h; first file 43-45 min after the run, complete about 1 h 06-1 h 09 after it on DWD, [V 2026-11-29]). From 2026-12-01 only on the native triangular grid under `weather/nwp/v1/m/icon-d2/` ([V 2026-11-29], DWD notice). **ICON-D2-RUC** (hourly runs to +27 h, 5-min `TOT_PREC`, complete 41 min after the run, [V 2026-11-29]) is a fresher alternative for 0-24 h | convection-permitting, resolves the Alps, Black Forest and other ranges far better than a 9 km model; CC BY 4.0 |
| forecast fallback | ICON-EU (native grid #62 from 2026-12-01, [V 2026-11-29]; complete about 3 h 10 after the run), then ECMWF IFS 0.1° (the NZ code) | when D2 is late or its 48 h do not reach now + 24 h |
| gauges | **DWD CDC 10-min precipitation ("now": today to about 20 min ago, 1,372 station files) and hourly precipitation ("recent": 1,393 station files, to yesterday 23 UTC, about 550 days)** ([V 2026-11-29]) | CC BY 4.0 ([V 2026-11-29], CDC description PDF). RW is already adjusted with these gauges, so use them to **validate**, not to scale (circular otherwise) |
| climatology (features) | **HYRAS-DE-PR** v6.0 and v6.1 (daily 1 km, yearly NetCDF 1931-2026, [V 2026-11-29]), DWD multi-annual grids 1991-2020 (monthly and annual ASCII, [V 2026-11-29]), **KOSTRA-DWD-2020** (design rainfall, [V 2026-11-29] path), **RADKLIM** RW V2017.002 (reprocessed radar, 1 km, hourly 2001 to 2026-01, [V 2026-11-29]) | national, open, high resolution |

## 2. Datasets

| name | provider | URL | coverage | space / time | latency | access | licence and attribution | dates / status |
|---|---|---|---|---|---|---|---|---|
| RADOLAN RW (operational) | DWD | `https://opendata.dwd.de/weather/radar/radolan/rw/` ([V 2026-11-29]) | Germany composite of 17 German radars (`nodes` attribute); the DE1200 grid also holds values over North Tyrol, the Engadin and Salzburg, but none south of the Alpine main ridge (Lienz, Bolzano) ([V 2026-11-29], one file) | 1 km; hourly sum ending at the file time (e.g. file `...2611291810...` = 17:10-18:10, [V 2026-11-29]); `ACRR`, gain 0.1 mm, `uint16`, nodata 65535 | a file every 10 min; out 25.3-28.4 min (median 25.6) after the end of its hour, 288 files from 2026-11-27 18:20 to 2026-11-29 18:10 ([V 2026-11-29]). (corrected 2026-11-29: was "delay UNVERIFIED, 15-40 min expected") | anonymous HTTPS, nginx listing, `_latest` alias, `Accept-Ranges: bytes`, no rate-limit headers; exactly 2 days kept (288 files) ([V 2026-11-29]) | **CC BY 4.0**; "Source: Deutscher Wetterdienst" ([V 2026-11-29], DWD legal notice) | ODIM_H5/V2_3 named `raa01-rw_10000-<yymmddHHMM>-dwd---bin.hdf5`, 24-117 kB ([V 2026-11-29]) |
| RADOLAN YW | DWD | `https://opendata.dwd.de/weather/radar/radolan/yw/` ([V 2026-11-29]) | Germany | 1 km; 5-min `RATE` (mm/h), gain 0.01, "QUASI-ADJUSTED WITH GAUGES"; file time = end of the 5 min | two files every 10 min, out 35.3-42.6 min (median 38.9) after their end ([V 2026-11-29], 576 files) | as RW | as RW | ODIM HDF5 |
| RADOLAN SF, RY | DWD | `.../radolan/sf/`, `.../radolan/ry/` ([V 2026-11-29]) | Germany | SF: 24 h sum ending at hh:50, "STANDARD ADJUSTMENT WITH GAUGES, 24H-SUM", hourly; RY: 5-min `RATE`, unadjusted ("REFINED Z-R-RELATIONSHIP ... STEADINESS CORRECTION") | SF 29-31 min after hh:50; **RY 0.3-2.6 min (median 0.3) after its 5 min** ([V 2026-11-29], 576 files) | as RW | as RW | ODIM HDF5 |
| RV composite (RADVOR) | DWD | `https://opendata.dwd.de/weather/radar/composite/rv/composite_rv_<YYYYMMDD>_<HHMM>.tar` (+ `_LATEST`) ([V 2026-11-29]) | DE1200 grid: 1100 x 1200 cells of 1 km, `+proj=stere +lat_0=90 +lat_ts=60 +lon_0=10`, WGS84 ellipsoid; corners LL 45.70 N 3.57 E, LR 45.68 N 16.58 E, UL 55.86 N 1.46 E, UR 55.85 N 18.73 E ([V 2026-11-29]). (corrected 2026-11-29: was "45.7 N 3.6 E to 56.2 N 18.7 E") | 5-min precipitation (`ACRR`, `uint32`, gain 0.001), analysis + 24 lead times to +120 min | every 5 min; out 3.2-7.0 min (median 3.3) after its time ([V 2026-11-29], 576 runs) | one `.tar` per run, 0.7-6.1 MB in the last 2 days (corrected 2026-11-29: was 7.7 MB); members `composite_rv_<run>_<lead>-hd5`, about 250 kB each ([V 2026-11-29]) | as RW | ODIM HDF5 (`ODIM_H5/V2_3`, POLARA 4.2) |
| RS composite | DWD | `https://opendata.dwd.de/weather/radar/composite/rs/` ([V 2026-11-29]) | DE1200 | 1 h accumulated precipitation (mm, step 0.001) with forecasts | every 5 min; out 3.4-7.0 min (median 3.5, p99 5.3) ([V 2026-11-29]); "> 5 min late in > 1 % of runs" (DOC) agrees | as RV, up to 10 MB per `.tar` | as RW | ODIM HDF5 |
| HYMEC precipitation type | DWD | `.../composite/hymecng/composite_HymecNG_<YYYYMMDD>_<HHMM>_000-hd5` ([V 2026-11-29]) | Germany, 1 km | 11 classes (rain, snow, sleet, hail, ...) (DOC) | 5 min; out about 2-3 min ([V 2026-11-29]) | single HDF5, 28-66 kB | as RW | phase, for alpine snow (G10) |
| RADOLAN CDC archive (RW) | DWD CDC | `https://opendata.dwd.de/climate_environment/CDC/grids_germany/hourly/radolan/{recent,historical}/` ([V 2026-11-29]) | Germany | `recent/bin/`: **every 10-min RW as gzipped RADOLAN binary on the old 900 x 900 grid** (header `GP 900x 900`), 2025-01-01 to now, out 26 min after the hour like the operational file ([V 2026-11-29]); `recent/hdf5/`: **daily `RW-hdf5-<yymmdd>.tar.gz`, 144 DE1200 HDF5 files per day, from 2025-12-02**, out 03:15 the next day ([V 2026-11-29]); `recent/asc/`; `historical/bin/<year>/`: monthly tars 2005-06 to 2024-12 (`RW-200506.tar.gz` in 2005, `RW202412.tar.gz` in 2024, about 200 MB) ([V 2026-11-29]). RW in the historical tars stamped **hh:50** (DOC, not opened) | recent: minutes (bin), next day (hdf5) | anonymous | CC BY 4.0 | from 2005-06 |
| RADKLIM (reprocessed radar climatology) | DWD | `.../grids_germany/hourly/radolan/reproc/2017_002/{bin,asc,netCDF}/` ([V 2026-11-29]); DOI landing pages `.../CDC/help/landing_pages/doi_landingpage_RADKLIM_RW_V2017.002-en.html` (SEARCH) | Germany | 1 km; RW hourly, reprocessed | version 2017.002; bin 2001 to 2026-01, netCDF to 2025; **netCDF 2021 is faulty, use `netCDF/supplement/`** (readme, [V 2026-11-29]) | anonymous | CC BY 4.0 (DWD open data, [V 2026-11-29]) | 2001- |
| OPERA composites (EUMETNET ORD API) | EUMETNET | ORD API, onboarding via MeteoGate (SEARCH) | Europe | ~2 km; rain rate, 1 h accumulation | real time | API | CC BY 4.0 (SEARCH) | for the Austrian and Swiss headwaters; not probed (UNVERIFIED: host not named in any opened source) |
| ICON-D2 | DWD | until 2026-11-30: `https://opendata.dwd.de/weather/nwp/icon-d2/grib/<HH>/tot_prec/` (49 icosahedral + 49 regular-lat-lon `.grib2.bz2` per run, [V 2026-11-29]); **from 2026-12-01 only `https://opendata.dwd.de/weather/nwp/v1/m/icon-d2/p/TOT_PREC/r/<YYYY-MM-DDTHH:MM>/s/PT<HHH>H<MM>M.grib2`** ([V 2026-11-29]); Open-Meteo `s3://openmeteo/data_spatial/dwd_icon_d2/` and `.../dwd_icon_d2_native/` (VERIFIED) | regular: 43.18-58.08 N, 3.94 W-20.34 E, 0.02°, 1215 x 746 ([V 2026-11-29] GRIB); native: ICON grid #47, 542,040 cells ([V 2026-11-29] GRIB) | 2.2 km; hourly in the old tree, 15-min steps in `v1` (193 files per run) ([V 2026-11-29]); `TOT_PREC` accumulated from the run start (`stepRange` 0-24 at PT024H) | old tree: first file +44 min, last +1 h 07-1 h 09 (icosahedral) or +1 h 20-1 h 21 (regular), runs 2026-11-28 18z to 2026-11-29 15z; `v1` 15z: 15:43:55 to 16:06:00; 18z: first 18:43:54 ([V 2026-11-29]). Open-Meteo native 15z: first `.om` 15:46:44, `meta.json` complete 16:30 (VERIFIED) | anonymous; old tree bz2 per field and step; `v1` GRIB2 with **CCSDS packing, no bz2**, 68-470 kB per step; `v1` keeps 8 runs (24 h), the old tree one run per run hour ([V 2026-11-29]) | CC BY 4.0, "Source: Deutscher Wetterdienst" | runs 00, 03, ..., 21 UTC, +48 h ([V 2026-11-29]) |
| ICON-D2-RUC | DWD | `https://opendata.dwd.de/weather/nwp/v1/m/icon-d2-ruc/p/TOT_PREC/r/<run>/s/` ([V 2026-11-29]); Open-Meteo `dwd_icon_d2_ruc_native` | as D2 | hourly runs to +27 h; `TOT_PREC` every 5 min (325 files per run), also `RAIN_GSP`, `SNOW_GSP`, `PREC_GSP`, `TOT_PREC_D` ([V 2026-11-29]) | 17z: first file 17:30:08, last 17:41:27 ([V 2026-11-29]); Open-Meteo +42-46 min (VERIFIED) | `v1` scheme, 24 runs kept | as D2 | Open-Meteo's native spatial files have **no precipitation** (VERIFIED variable list, first pass); DWD's own `v1` files do ([V 2026-11-29]) |
| ICON-EU | DWD | until 2026-11-30: `.../weather/nwp/icon-eu/grib/<HH>/tot_prec/` (regular lat-lon only, [V 2026-11-29]); from 2026-12-01 only `.../weather/nwp/v1/m/icon-eu/p/TOT_PREC/r/<run>/s/` ([V 2026-11-29]); Open-Meteo `dwd_icon_eu`, `dwd_icon_eu_native` (precipitation present, [V 2026-11-29]) | regular: 29.5-70.5 N, 23.5 W-62.5 E, 0.0625°, 1377 x 657 ([V 2026-11-29]); native: grid #62 (enlarged EU nest since 2026-10-06), 768,608 cells ([V 2026-11-29]) | 6.5 km; hourly to +78 h, then 3-hourly | old tree 12z: 14:43:50 to 15:25:50; `v1` 12z: 14:40:29 to 15:11:25 ([V 2026-11-29]); Open-Meteo 03z at 05:45Z (VERIFIED) | as D2 | as D2 | 00/06/12/18 UTC to +120 h (93 files); 03/09/15/21 UTC shorter ([V 2026-11-29]) |
| ECMWF IFS 0.1° | ECMWF | `s3://ecmwf-forecasts` (see the NZ file) | global | 0.1°; 3-hourly (Open-Meteo hourly) | +8.5-9.5 h (GRIB), +6 h (Open-Meteo) (VERIFIED) | anonymous S3 | CC BY 4.0, "© ECMWF" | fallback |
| CDC 10-minute precipitation | DWD CDC | `https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/precipitation/{now,recent,historical,meta_data}/` ([V 2026-11-29]) | 1,372 station files in `now/` ([V 2026-11-29]) | 10 min: `RWS_DAU_10` (min), `RWS_10` (mm), `RWS_IND_10`, `QN` ([V 2026-11-29]) | "now": today from 00:00 to about 20 min ago (folder refreshed every 10 min; at 18:40 the last value was 18:20) ([V 2026-11-29]) | anonymous; one zipped `;`-CSV per station | CC BY 4.0, "Source: Deutscher Wetterdienst" | — |
| CDC hourly precipitation | DWD CDC | `.../climate/hourly/precipitation/{recent,historical}/` ([V 2026-11-29]) | 1,393 station files in `recent/` plus `RR_Stundenwerte_Beschreibung_Stationen.txt` ([V 2026-11-29]) | hourly `R1` (mm), `RS_IND`, `WRTR`, `QN_8`; `MESS_DATUM` YYYYMMDDHH "in UTC" (station metadata, [V 2026-11-29]); window (T-70, T-10] min since 2001-04-01 (DOC; not stated in the description PDF) | recent: to yesterday 23 UTC, from 2025-05-28 (about 550 days), updated about 09:05-09:30 UTC ([V 2026-11-29]) | as above | CC BY 4.0 (description PDF, [V 2026-11-29]) | the stamp T is not the window end (DOC) |
| HYRAS-DE-PR | DWD | `.../CDC/grids_germany/daily/hyras_de/precipitation/pr_hyras_1_<year>_v6-{0,1}_de.nc` ([V 2026-11-29]) | Germany and its transboundary river basins (UNVERIFIED extent: description PDF not read) | 1 km; daily | versions 6.0 and 6.1 side by side, 1931-2026 ([V 2026-11-29]) | anonymous NetCDF | CC BY 4.0 (DWD open data) | 1931- |
| REGNIE | DWD | `.../CDC/grids_germany/daily/regnie/` ([V 2026-11-29] folder) | Germany | 1 km; daily | UNVERIFIED (folder not opened) | anonymous | CC BY 4.0 | — |
| Multi-annual precipitation grids 1991-2020 | DWD | `.../CDC/grids_germany/multi_annual/precipitation/grids_germany_multi_annual_precipitation_1991-2020_<MM>.asc.gz` ([V 2026-11-29]) | Germany | 1 km; monthly and annual means | static | anonymous | CC BY 4.0 | — |
| KOSTRA-DWD-2020 | DWD | `.../CDC/grids_germany/return_periods/precipitation/KOSTRA/KOSTRA_DWD_2020/` ([V 2026-11-29]; also `KOSTRA_DWD_2010R/`); wetterdienst `kostra` (DOC) | Germany, 5 km grid | design depth, intensity and uncertainty for 22 durations (5 min-7 days) and 9 return periods (1-100 a) (DOC) | static (tables written December 2022, DOC) | anonymous | CC BY 4.0 | a flood proxy for features (cross-axis flow/floods) |

## 3. Gaps and fallbacks

| gap | fallback |
|---|---|
| RW not yet out for the newest hour (it lags 25-28 min) | RY (≈ 1 min, unadjusted) or RV (≈ 3-7 min) summed to the hour; YW (≈ 40 min) where it has arrived; product tag per hour, as the NZ buffer does ([V 2026-11-29] latencies) |
| radar gaps (beam blockage in the Alps; foreign headwaters) | RW holds values, not nodata, over North Tyrol, the Engadin, Vorarlberg and Salzburg, and nodata south of the Alpine main ridge ([V 2026-11-29], one RW file); the quality of those values is not known. ICON-D2 short leads for those cells, or a weight per cell by radar quality (RADOLAN has no public quality field: UNVERIFIED, no quality dataset seen in the ODIM files). GeoSphere Austria's INCA (1 km, open data hub, UNVERIFIED: host not probed) and MeteoSwiss for the Inn, Salzach and Alpine Rhine headwaters |
| ICON-D2 late or short | ICON-D2-RUC (hourly runs), ICON-EU, then IFS |
| DWD outage (no SLA, [V 2026-11-29]) | IFS on S3 for forecast; keep the last radar hours; exit 75 as in NZ. Planned: `opendata.dwd.de` unreachable on **2026-12-02 09:00-09:30 UTC** (DWD newsletter 2026-11-16, [V 2026-11-29]) |

## 4. Gotchas

1. **hh:50 hours.** RADOLAN RW in the CDC historical tars covers hh-1:50 to hh:50 (DOC). The operational
   folder and the CDC `recent/bin` folder both hold a file every 10 min ([V 2026-11-29]), so hour-ending
   :00 sums are available too. Decide which, and record it. CDC hourly gauge sums cover (T-70, T-10]
   min, not (T-60, T] (DOC).
2. **HDF5 behind `.bin` names, and two grids.** RW/RY/SF/YW are ODIM HDF5 files named `...---bin.hdf5`
   ([V 2026-11-29]); h5py reads them. The CDC `recent/bin` files are RADOLAN binary on the **old 900 x 900
   grid**, not DE1200 ([V 2026-11-29], header `GP 900x 900`). The CDC daily HDF5 tars (from 2025-12-02)
   are DE1200 like the live files ([V 2026-11-29]), so one HDF5 reader covers live data and about a year of
   backfill; the binary reader (wradlib) is needed only for 2005-2025 history. (corrected 2026-11-29: was
   "the CDC archive is still RADOLAN binary; two readers are needed for live and backfill")
3. **Native ICON grid only from 2026-12-01.** DWD newsletter of 2026-09-02, repeated on 2026-11-03 and
   2026-11-25 ([V 2026-11-29]): the old URL scheme (`weather/nwp/icon-d2/`, `icon-eu/`, ...) is switched
   off after 2026-11-30; the new scheme `weather/nwp/v1/m/<model>/p/<PARAM>/r/<run>/s/<step>.grib2`
   holds the data "ausschließlich im Original-Dreiecksgitter. Für ICON-EU bedeutet dies einen Wechsel des
   Gitters, für ICON-D2 entfällt die zusätzliche Lieferung auf dem regulären Lat/Lon-Gitter"; GRIB
   CCSDS packing replaces bzip2; times are ISO 8601. Grid files: `http://icon-downloads.mpimet.mpg.de/dwd_grids.xml`
   (DWD's `weather/lib/cdo/` is deleted after 2026-11-30), or the `CLAT`/`CLON` fields in `v1`. Regridding
   help: `https://gitlab.opencode.de/dwd/open-data/regrid-native-icon-grid`. **Decoder**: gribberish 1.11.0
   (the NZ decoder) refuses the unstructured grid ("Only latitude longitude templates supported at this
   time"); ecCodes 2.50 (PyPI `eccodes` wheel) reads it ([V 2026-11-29], both tried on a `v1` file). Weights
   must be built on the triangular cells, or read from Open-Meteo's `dwd_icon_d2_native` (precipitation
   present, [V 2026-11-29]).
4. **Projected radar grid.** DE1200 is polar stereographic, 1 km; rows are not parallels ([V 2026-11-29],
   `projdef` in the files). The NZ `GridSpec` is lat/lon only: extend `weights.py`.
5. **Short retention.** `weather/radar` keeps exactly 2 days ([V 2026-11-29]); NWP keeps about 24 h
   (old tree: the last run of each run hour; `v1`: 8 D2 runs, 24 RUC runs) ([V 2026-11-29]). A stateless
   hourly job must not depend on older files. Backfill from the CDC archive.
6. **Gauge-adjusted radar and gauges.** RW uses DWD's gauges, so a gauge factor on RW is circular.
7. **Snow and gauge undercatch.** Radar and gauges measure snow as precipitation; heated gauges
   undercatch in wind. Use HYMEC classes or ICON's rain/snow split in the Alps and uplands.
8. **Attribution rules** ([V 2026-11-29], `https://www.dwd.de/EN/service/legal_notice/templates_dwd_as_source.html`):
   "The obligation to indicate the source details shall apply to any spatial data and other services of
   the DWD's that are used without alteration. Source details must also be included even if extracts of
   the data/services are used or if the data format is changed." "In the event of more advanced
   alterations or any processing, layout redesigns or other adaptation of the data/services, the DWD at
   least expects to be mentioned in a central list of references or in the imprint/publishing details."
   Example: "Based on data from Deutscher Wetterdienst, averaged over individual values". Text form:
   "Source: Deutscher Wetterdienst", placed "immediately next to the information used". Licence
   ([V 2026-11-29], DWD legal notice): "All open spatial data and spatial data services of the DWD ...
   may be re-used under the Creative Commons licence conditions CC BY 4.0 providing the source is
   acknowledged." The server README adds that DWD stores client IP addresses for up to 7 days.
9. **Format changes are frequent.** Precipitation scan range 150 → 180 km on 2026-11-24 (newsletter
   2026-11-03, [V 2026-11-29]); radar legacy formats switched off on 2026-10-20 10:00 MESZ (newsletter
   2026-09-29, [V 2026-11-29]); `composite/hg/` and `composite/pg/` last changed 2026-10-22 ([V 2026-11-29]);
   HG, PG, PF, RE and RQ hold no files any more (DOC). Watch the RSS feed
   `https://www.dwd.de/SiteGlobals/Functions/RSSFeed/DE/opendata/opendata.xml` ([V 2026-11-29]).
10. **No SLA**: "When using the data server “opendata.dwd.de”, please note that service and availability
    levels cannot be guaranteed for this service." ([V 2026-11-29], `https://www.dwd.de/EN/ourservices/opendata/opendata.html`)
11. **Cross-border headwaters**: the Inn, Salzach, Iller and Lech start in Austria; the Alpine Rhine
    in Switzerland; the Eger/Ohře flows out to Czechia. The grid window must cover every upstream
    pixel.
12. **Access from cloud IPs** (added 2026-11-29): about 200 requests to `opendata.dwd.de` in 20 min from
    this container met no refusal, no 429 and no rate-limit headers ([V 2026-11-29]). Not tested from
    GitHub-hosted runners (Azure IPs) (UNVERIFIED: no runner in this pass).

## 5. Open questions for the owner

1. Use RW (gauge-adjusted, hourly) as the observed product, with RY/RV (or YW where it has arrived)
   for the newest hour, and show the product per window?
2. Approve the projected-grid and native-ICON-grid work in `weights.py` (ecCodes as a new dependency,
   Apache-2.0), or read ICON from Open-Meteo's native copies (`.om`, `omfiles` GPL-2.0)?
3. Skip gauge scaling in Germany (RW already uses the gauges) and keep the gauges for validation?
4. Show snowfall separately in the Alps?
5. ~~Allow `opendata.dwd.de` in the development environment.~~ Done: open in the verification pass.
6. (new) ICON-D2-RUC (hourly runs, +27 h) as the 0-24 h forecast, with ICON-D2 as its fallback?
7. (new) Test the hourly job from a GitHub-hosted runner against `opendata.dwd.de` before relying on it.

## 6. Sources

Accessed 2026-11-29 unless noted.

- DOC: wetterdienst docs (MIT): `docs/data/provider/dwd/index.md` (licence and DWD's source rules,
  read by its maintainers 2026-11-06), `docs/data/provider/dwd/radar/index.md` (products, formats,
  timings, DE1200 grid; listings read 2026-10-20/22), `docs/data/provider/dwd/observation/{index,hourly,10_minutes}.md`,
  `src/wetterdienst/provider/dwd/radar/api.py` (URL paths, hh:50 alignment):
  https://github.com/earthobservations/wetterdienst
- DOC: Open-Meteo `src/routes/en/docs/dwd-api/+page.svelte` (the 2026-11-30 grid change; cites
  https://www.dwd.de/DE/leistungen/opendata/neuigkeiten/opendata_september2026_1.html):
  https://github.com/open-meteo/open-meteo-website ; bucket README https://github.com/open-meteo/open-data
- VERIFIED: Open-Meteo bucket `https://openmeteo.s3.amazonaws.com/data_spatial/{dwd_icon_d2,dwd_icon_d2_ruc_native,dwd_icon_eu,dwd_icon}/2026/11/28/`
  and `data/dwd_icon_d2/static/meta.json`; ECMWF bucket `https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com/`.
- [V 2026-11-29] DWD listings and files: https://opendata.dwd.de/weather/radar/radolan/{rw,yw,ry,sf}/ ,
  https://opendata.dwd.de/weather/radar/composite/{rv,rs,hymecng}/ (RW, YW, RY, SF, RV latest files read
  with h5py), https://opendata.dwd.de/climate_environment/CDC/grids_germany/hourly/radolan/{recent/bin,recent/hdf5,recent/asc,historical/bin,reproc/2017_002}/ ,
  https://opendata.dwd.de/weather/nwp/icon-d2/grib/ , https://opendata.dwd.de/weather/nwp/icon-eu/grib/ ,
  https://opendata.dwd.de/weather/nwp/v1/m/{icon-d2,icon-d2-ruc,icon-eu}/p/TOT_PREC/r/ (GRIB headers
  read with ecCodes), https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/{10_minutes,hourly}/precipitation/ ,
  `DESCRIPTION_obsgermany_climate_hourly_precipitation_en.pdf`, https://opendata.dwd.de/README.txt ,
  `.../grids_germany/{daily/hyras_de/precipitation,multi_annual/precipitation,return_periods/precipitation/KOSTRA}/`.
- [V 2026-11-29] DWD pages: newsletters https://www.dwd.de/DE/leistungen/opendata/neuigkeiten/opendata_september2026_1.html ,
  `..._juli2026_2.html` (EU nest and grids from 2026-10-06), `..._september2026_3.html`, `..._november2026_1.html`,
  `..._november2026_3.html` (outage 2026-12-02), `..._november2026_4.html`; RSS
  https://www.dwd.de/SiteGlobals/Functions/RSSFeed/DE/opendata/opendata.xml ; legal notice
  https://www.dwd.de/EN/service/legal_notice/legal_notice_node.html ; source rules
  https://www.dwd.de/EN/service/legal_notice/templates_dwd_as_source.html ; open data page
  https://www.dwd.de/EN/ourservices/opendata/opendata.html ; FAQ https://www.dwd.de/DE/leistungen/opendata/faqs_opendata.html
- [V 2026-11-29] Open-Meteo: `https://openmeteo.s3.amazonaws.com/data_spatial/{dwd_icon_d2,dwd_icon_d2_native,dwd_icon_eu,dwd_icon_eu_native}/2026/11/29/1500Z/meta.json`.
- SEARCH: wetterdienst discussion #1143 (RY every 5 min and RW every 10 min have different release
  schedules) https://www.github.com/earthobservations/wetterdienst/discussions/1143 ; DWD CDC
  newsletter 2024, "RADOLAN: angeeichte stündliche Radarniederschlagsdaten (RW-Produkt) nun alle
  zehn Minuten verfügbar" (cited by the DWD library); RADKLIM landing pages
  https://opendata.dwd.de/climate_environment/CDC/help/landing_pages/doi_landingpage_RADKLIM_RW_V2017.002-en.html ;
  RADOLAN format description 2.6
  https://opendata.dwd.de/climate_environment/CDC/help/RADOLAN/Unterstuetzungsdokumente/RADOLAN-RADVOR-Kompositformat_2.6.pdf ;
  EUMETNET ORD docs https://eumetnet.github.io/openradardata-documentation/1-ORD-API-overview/
- Hosts the work needs: `opendata.dwd.de`, `www.dwd.de` (both reachable on 2026-11-29); the ORD API host
  (not probed); `icon-downloads.mpimet.mpg.de` (grid files, not probed).

## Verification log (2026-11-29)

Probed from this container between 18:36 and 18:58 UTC, with curl, h5py 3.16 and ecCodes 2.50 in a
scratch environment. No login, no registration, no file over 15 MB.

**Checked: 41 facts.** RW, YW, RY, SF, RV, RS and HYMEC paths, names, formats, grids, `camethod`,
latencies and retention (15); CDC RW archive layout, grids and dates, RADKLIM (5); ICON-D2, ICON-D2-RUC
and ICON-EU paths in both URL schemes, grids, step lengths, run times, retention and the DWD notices
(9); Open-Meteo native copies and their precipitation (2); CDC 10-min and hourly station data,
timestamps and licence (4); HYRAS, multi-annual grids, KOSTRA paths (3); licence, attribution text,
SLA text and cloud access (3).

**Measured latencies (time after the end of the data interval, or after the run time):**

| product | measured | sample |
|---|---|---|
| RW | 25.3-28.4 min, median 25.6 | 288 files, 2026-11-27 18:20 to 2026-11-29 18:10 |
| YW | 35.3-42.6 min, median 38.9 | 576 files |
| RY | 0.3-2.6 min, median 0.3 | 576 files |
| SF | 29.3-30.7 min | 48 files |
| RV `.tar` | 3.2-7.0 min, median 3.3 | 576 runs |
| RS `.tar` | 3.4-7.0 min, median 3.5 | 576 runs |
| CDC RW `recent/bin` | 26.6 min (file 18:10, listed 18:36:38) | 1 file |
| CDC 10-min "now" | about 20 min (listed 18:40, last value 18:20) | 1 station |
| ICON-D2 old tree | first +44 min; all 49 steps +1 h 07-1 h 09 (icosahedral), +1 h 20-1 h 21 (regular) | 8 runs, 2026-11-28 18z to 2026-11-29 15z |
| ICON-D2 `v1` | 15z 15:43:55-16:06:00; 18z first 18:43:54 (112 of 193 files at 18:56:46) | 2 runs |
| ICON-D2-RUC `v1` | 17z 17:30:08-17:41:27 | 1 run |
| ICON-EU | `v1` 12z 14:40:29-15:11:25; old tree 12z 14:43:50-15:25:50 | 1 run each |
| Open-Meteo D2 native | 15z first `.om` 15:46:44, complete 16:30 | 1 run |

**Changed:** newest-hour product (RY or RV before YW); RW latency now measured; DE1200 corner
coordinates; RV `.tar` size; CDC archive layout (900 x 900 binary in `recent/bin`, DE1200 daily HDF5 tars
from 2025-12-02, so one reader suffices for a year of backfill); ICON paths after 2026-11-30 (`v1`
scheme, native grids #47 and #62, CCSDS, no bz2); gribberish cannot decode the native grid; ICON-D2-RUC
added with precipitation on DWD; HYRAS v6.0/v6.1 1931-2026; RADKLIM 2001-2026-01 with the 2021 netCDF
fault; planned outage 2026-12-02; attribution and SLA texts quoted.

**Still unverified, and why:** RW hh:50 in the historical tars (tars of about 200 MB not opened);
CDC hourly (T-70, T-10] window (not in the description PDF or station metadata read); radar quality in
the Alps (needs a multi-day comparison); OPERA/ORD and INCA hosts (not named in an opened source);
HYRAS extent and REGNIE details (description PDFs not read); access from GitHub-hosted runners (no
runner available); whether Open-Meteo keeps its regular `dwd_icon_d2` after 2026-11-30 (no notice found).

**Readiness and recommendation:** readiness stays **Ready (data)**; code work stays **medium**, with two
items made concrete: a native-ICON reader (ecCodes, or Open-Meteo's native `.om`) that must exist before
the old tree goes dark after 2026-11-30, and the DE1200 polar-stereographic weights. Recommended sources
change in two places: RY or RV for the newest hour instead of YW, and ICON-D2-RUC as a candidate for
the next 24 h.
