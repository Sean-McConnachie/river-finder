# Germany: rainfall (axis 05)

Live rain (past and next 1-24 h over each reach's upstream catchment) and rainfall climatology for a
port of river-finder to Germany. Written 2026-11-29. Main axis report:
[../../05-rainfall.md](../../05-rainfall.md). NZ reference:
[../new-zealand/05-rainfall.md](../new-zealand/05-rainfall.md).

Tags: **VERIFIED** = probed from this container on 2026-11-28/29; **DOC** = read on 2026-11-29 in
maintained docs or code that quote DWD (mainly the `wetterdienst` docs, whose maintainers read DWD's
listings and terms on 2026-10-22 to 2026-11-19, and Open-Meteo's docs and code); **SEARCH** = from
a search engine's summary of the named page on 2026-11-29 (page not opened); **UNVERIFIED** =
prior knowledge, not checked. `opendata.dwd.de` and `www.dwd.de` were blocked by the session proxy,
so no DWD file was read directly.

## 1. Recommended sources and why

| use | recommendation | why |
|---|---|---|
| observed, past 1-24 h | **RADOLAN RW**: hourly precipitation, 1 km, adjusted to DWD's gauges ("RGA: standard adjustment with gauges", DOC) | real measurements, gauge-adjusted, national, CC BY 4.0, anonymous HTTPS. Better than any model or satellite for the past hours |
| observed, the newest hour | **RADOLAN YW** (5-min, "quasi-adjusted", out 35-40 min after its time, DOC) or the **RV composite** (5-min precipitation, every 5 min, DOC) | fills the hour(s) RW has not reached yet, so the window ends near now |
| nowcast, 0-2 h | **RV composite forecasts** (RADVOR extrapolation, +5 to +120 min every 5 min, in the same `.tar`, DOC) | joins observed and forecast; optional |
| forecast, next 1-24 h | **ICON-D2** (2.2 km, a run every 3 h to +48 h; complete about 1.4 h after the run, VERIFIED via Open-Meteo) | convection-permitting, resolves the Alps, Black Forest and other ranges far better than a 9 km model; CC BY 4.0 |
| forecast fallback | ICON-EU (6.5 km), then ECMWF IFS 0.1° (the NZ code) | when D2 is late or its 48 h do not reach now + 24 h |
| gauges | **DWD CDC 10-min precipitation ("now": yesterday to the last hour) and hourly precipitation ("recent")**, over 1000 stations (DOC) | CC BY 4.0. RW is already adjusted with these gauges, so use them to **validate**, not to scale (circular otherwise) |
| climatology (features) | **HYRAS-DE-PR** (daily 1 km), DWD multi-annual 1 km grids (1991-2020), **KOSTRA-DWD-2020** (design rainfall), **RADKLIM** (reprocessed radar, 1 km) | national, open, high resolution (versions and paths UNVERIFIED, except KOSTRA, DOC) |

## 2. Datasets

| name | provider | URL | coverage | space / time | latency | access | licence and attribution | dates / status |
|---|---|---|---|---|---|---|---|---|
| RADOLAN RW (operational) | DWD | `https://opendata.dwd.de/weather/radar/radolan/rw/` (DOC) | Germany composite | 1 km; hourly sum, the hour before the file time; gain 0.1 mm | a file every 10 min (DOC; since 2024 per a DWD CDC newsletter, SEARCH); delay after the end of its hour UNVERIFIED (≈ 15-40 min expected; not found in any searched source) | anonymous HTTPS, file listing; about 2 days kept in `weather/radar` (DOC) | **CC BY 4.0**; "Source: Deutscher Wetterdienst" (DOC) | files are HDF5 although named `raa01-rw_10000-<yymmddHHMM>-dwd---bin.hdf5` (DOC) |
| RADOLAN YW | DWD | `https://opendata.dwd.de/weather/radar/radolan/yw/` (path UNVERIFIED) | Germany | 1 km; 5-min rate, gain 0.01 (mm/h), "quasi-adjusted with gauges" | 35-40 min after its time, two files every 10 min (DOC) | as RW | as RW | HDF5 |
| RADOLAN SF, RY | DWD | `.../radolan/sf/`, `.../ry/` (UNVERIFIED paths) | Germany | SF: 24 h gliding sum; RY: 5-min unadjusted | UNVERIFIED | as RW | as RW | HDF5 |
| RV composite (RADVOR) | DWD | `https://opendata.dwd.de/weather/radar/composite/rv/composite_rv_<YYYYMMDD>_<HHMM>.tar` (+ `_LATEST`) (DOC) | DE1200 grid: 1100 x 1200 cells of 1 km, polar stereographic (`+proj=stere +lat_ts=60`), corners about 45.7 N 3.6 E to 56.2 N 18.7 E | 5-min precipitation (ODIM `ACRR`), analysis + 24 lead times to +120 min | every 5 min (DOC) | one `.tar` per run, 7.7 MB; the analysis ≈ 320 kB, the first member (range-readable) (DOC) | as RW | ODIM HDF5 (`ODIM_H5/V2_3`) |
| RS composite | DWD | `https://opendata.dwd.de/weather/radar/composite/` (DOC) | DE1200 | 1 h accumulated precipitation (mm, step 0.001) with forecasts | every 5 min; > 5 min late in > 1 % of runs (DOC) | as RV | as RW | ODIM HDF5 |
| HYMEC precipitation type | DWD | `.../composite/` (`composite_HymecNG_...`) (DOC) | Germany, 1 km | 11 classes (rain, snow, sleet, hail, ...) | 5 min | as RV | as RW | phase, for alpine snow (G10) |
| RADOLAN CDC archive (RW, SF, YW) | DWD CDC | `https://opendata.dwd.de/climate_environment/CDC/grids_germany/{hourly,daily,5_minutes}/radolan/{recent,historical}/` (DOC) | Germany | as the products; RW stamped **hh:50** (DOC: client aligns to "the most recent 50 minute mark") | recent: days | anonymous; monthly `.tar.gz` (e.g. `RW-200509.tar.gz`) and `.gz` of RADOLAN binary | CC BY 4.0 | from 2005 |
| RADKLIM (reprocessed radar climatology) | DWD | CDC; DOI landing pages `.../CDC/help/landing_pages/doi_landingpage_RADKLIM_RW_V2017.002-en.html` and `..._YW_V2017.002-en.html` (SEARCH) | Germany | 1 km; RW hourly and YW 5-min ("quasi gauge-adjusted"), reprocessed | version 2017.002 (SEARCH); later versions UNVERIFIED | anonymous | CC BY 4.0 (UNVERIFIED) | 2001- (UNVERIFIED end year) |
| OPERA composites (EUMETNET ORD API) | EUMETNET | ORD API, onboarding via MeteoGate (SEARCH) | Europe | ~2 km; rain rate, 1 h accumulation | real time | API | CC BY 4.0 (SEARCH) | for the Austrian and Swiss headwaters |
| ICON-D2 | DWD | `https://opendata.dwd.de/weather/nwp/icon-d2/grib/<HH>/tot_prec/` (UNVERIFIED path); Open-Meteo `s3://openmeteo/data_spatial/dwd_icon_d2/` | 43.18-58.08 N, 3.94 W-20.34 E (VERIFIED in Open-Meteo `meta.json`): all of Germany, Czechia, Austria, Switzerland | 2.2 km (0.02° regular until 2026-11-30, then the native triangles only); hourly and 15-min | 03z first file 03:46Z, complete 04:23Z (VERIFIED via Open-Meteo) | anonymous; GRIB2 bz2 per field and step at DWD (UNVERIFIED); `.om` at Open-Meteo | CC BY 4.0, "Source: Deutscher Wetterdienst" | runs 00, 03, ..., 21 UTC, +48 h (DOC Open-Meteo) |
| ICON-D2-RUC | DWD | Open-Meteo `dwd_icon_d2_ruc_native` | as D2 | hourly runs, 28 valid hours (VERIFIED: 12z run 12:00Z to +27 h) | +42-46 min (VERIFIED) | as D2 | as D2 | Open-Meteo's native spatial files have **no precipitation** (VERIFIED variable list); check DWD's own files |
| ICON-EU | DWD | `.../weather/nwp/icon-eu/` (UNVERIFIED path); Open-Meteo `dwd_icon_eu` | 29.5-70.5 N, 23.5 W-62.5 E | 6.5 km (0.0625°); hourly | 03z at 05:45Z (VERIFIED via Open-Meteo) | as D2 | as D2 | every 3 h, to 120 h (5 days, DOC Open-Meteo) |
| ECMWF IFS 0.1° | ECMWF | `s3://ecmwf-forecasts` (see the NZ file) | global | 0.1°; 3-hourly (Open-Meteo hourly) | +8.5-9.5 h (GRIB), +6 h (Open-Meteo) (VERIFIED) | anonymous S3 | CC BY 4.0, "© ECMWF" | fallback |
| CDC 10-minute precipitation | DWD CDC | `https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/precipitation/{now,recent,historical}/` (DOC) | over 1000 stations | 10 min: `rws_10` (mm), `rws_dau_10` (min), `rws_ind_10` | "now": yesterday to the last hour (DOC) | anonymous; zipped CSV per station | CC BY 4.0, "Source: Deutscher Wetterdienst" | — |
| CDC hourly precipitation | DWD CDC | `.../climate/hourly/precipitation/{recent,historical}/` (DOC) | stations | hourly `r1`: the sum of the six 10-min values of (T-70, T-10] min since 2001-04-01 (DOC) | recent: up to yesterday, ~500 days | as above | as above | the stamp T is not the window end |
| HYRAS-DE-PR | DWD | `.../CDC/grids_germany/daily/hyras_de/precipitation/` (UNVERIFIED path, version) | Germany and its transboundary river basins (UNVERIFIED extent) | 1 km; daily | yearly updates (UNVERIFIED) | anonymous NetCDF | CC BY 4.0 (UNVERIFIED) | 1931- (UNVERIFIED) |
| REGNIE | DWD | `.../CDC/grids_germany/daily/regnie/` (UNVERIFIED) | Germany | 1 km; daily | daily (UNVERIFIED) | anonymous | CC BY 4.0 (UNVERIFIED) | — |
| Multi-annual precipitation grids 1991-2020 | DWD | `.../CDC/grids_germany/multi_annual/precipitation/` (UNVERIFIED) | Germany | 1 km; annual and monthly means | static | anonymous | CC BY 4.0 (UNVERIFIED) | — |
| KOSTRA-DWD-2020 | DWD | via CDC; wetterdienst `kostra` (DOC) | Germany, 5 km grid | design depth, intensity and uncertainty for 22 durations (5 min-7 days) and 9 return periods (1-100 a) | static (tables written December 2022, DOC) | anonymous | CC BY 4.0 (DOC, DWD terms apply to all open data) | a flood proxy for features (cross-axis flow/floods) |

## 3. Gaps and fallbacks

| gap | fallback |
|---|---|
| RW not yet out for the newest hour | YW (≈ 40 min) or RV (≈ 5 min) summed to the hour; product tag per hour, as the NZ buffer does |
| radar gaps (beam blockage in the Alps; foreign headwaters) | ICON-D2 short leads for those cells, or a weight per cell by radar quality (RADOLAN has no public quality field: UNVERIFIED). GeoSphere Austria's INCA (1 km, open data hub, UNVERIFIED) and MeteoSwiss for the Inn, Salzach and Alpine Rhine headwaters |
| ICON-D2 late or short | ICON-EU, then IFS |
| DWD outage (no SLA, DOC) | IFS on S3 for forecast; keep the last radar hours; exit 75 as in NZ |

## 4. Gotchas

1. **hh:50 hours.** RADOLAN RW in the CDC archive covers hh-1:50 to hh:50 (DOC). The operational
   folder lists a file every 10 min (DOC), so hour-ending :00 sums are available too. Decide which,
   and record it. CDC hourly gauge sums cover (T-70, T-10] min, not (T-60, T].
2. **HDF5 behind `.bin` names.** RW/RY/SF/YW are HDF5 files named `...---bin.hdf5`. wradlib's old
   binary reader fails on them; `xr.open_dataset(..., engine="radolan")` (wradlib ≥ 2.6) and h5py read
   them. The CDC archive is still RADOLAN binary (DOC). Two readers are needed for live and backfill.
3. **Native ICON grid only from 2026-11-30.** Open-Meteo: "On 30 November 2026, the regular
   latitude-longitude grids for dwd_icon_global, dwd_icon_eu and dwd_icon_d2 will be replaced with
   the native ICON grids" (DWD announcement of September 2026, DOC via Open-Meteo). Weights must be
   built on the triangular cells (cell centres from DWD's grid files) or read from Open-Meteo.
4. **Projected radar grid.** DE1200 is polar stereographic, 1 km; rows are not parallels (DOC). The
   NZ `GridSpec` is lat/lon only: extend `weights.py`.
5. **Short retention.** `weather/radar` keeps about 2 days (DOC); NWP runs about 1 day (UNVERIFIED).
   A stateless hourly job must not depend on older files. Backfill from the CDC archive.
6. **Gauge-adjusted radar and gauges.** RW uses DWD's gauges, so a gauge factor on RW is circular.
7. **Snow and gauge undercatch.** Radar and gauges measure snow as precipitation; heated gauges
   undercatch in wind. Use HYMEC classes or ICON's rain/snow split in the Alps and uplands.
8. **Attribution rules.** DWD wants "Source: Deutscher Wetterdienst" next to the data; for processed
   data at least a mention in a central list of references, with wording such as "Based on data from
   Deutscher Wetterdienst, averaged over individual values" (DOC wetterdienst quoting DWD).
9. **Format changes are frequent.** The precipitation scan range went from 150 to 180 km on
   2026-11-24 (sweeps only, DOC); BUFR radar products were withdrawn; HG, PG, PF, RE and RQ hold no
   files any more (DOC). Watch DWD's "Neuigkeiten" page.
10. **No SLA**: "service and availability levels cannot be guaranteed" for opendata.dwd.de (DOC).
11. **Cross-border headwaters**: the Inn, Salzach, Iller and Lech start in Austria; the Alpine Rhine
    in Switzerland; the Eger/Ohře flows out to Czechia. The grid window must cover every upstream
    pixel.

## 5. Open questions for the owner

1. Use RW (gauge-adjusted, hourly) as the observed product, with YW/RV for the newest hour, and
   show the product per window?
2. Approve the projected-grid and native-ICON-grid work in `weights.py`, or read ICON from
   Open-Meteo's copies?
3. Skip gauge scaling in Germany (RW already uses the gauges) and keep the gauges for validation?
4. Show snowfall separately in the Alps?
5. Allow `opendata.dwd.de` in the development environment.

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
- SEARCH: wetterdienst discussion #1143 (RY every 5 min and RW every 10 min have different release
  schedules) https://www.github.com/earthobservations/wetterdienst/discussions/1143 ; DWD CDC
  newsletter 2024, "RADOLAN: angeeichte stündliche Radarniederschlagsdaten (RW-Produkt) nun alle
  zehn Minuten verfügbar" (cited by the DWD library); RADKLIM landing pages
  https://opendata.dwd.de/climate_environment/CDC/help/landing_pages/doi_landingpage_RADKLIM_RW_V2017.002-en.html ;
  RADOLAN format description 2.6
  https://opendata.dwd.de/climate_environment/CDC/help/RADOLAN/Unterstuetzungsdokumente/RADOLAN-RADVOR-Kompositformat_2.6.pdf ;
  EUMETNET ORD docs https://eumetnet.github.io/openradardata-documentation/1-ORD-API-overview/
- Hosts a verification pass needs: `opendata.dwd.de`, `www.dwd.de` (to measure RW/YW/RV
  `Last-Modified` against their times and to read the post-2026-11-30 ICON paths); the ORD API host.
- Cited, blocked: https://opendata.dwd.de/ ; https://www.dwd.de/EN/ourservices/opendata/opendata.html ;
  https://www.dwd.de/EN/service/legal_notice/templates_dwd_as_source.html ;
  https://www.dwd.de/DE/leistungen/radolan/radolan.html ;
  https://www.dwd.de/DE/leistungen/opendata/neuigkeiten/opendata_november2026_1.html
