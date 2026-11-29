# Czechia: rainfall (axis 05)

Live rain (past and next 1-24 h over each reach's upstream catchment) and rainfall climatology for a
port of river-finder to Czechia. Written 2026-11-29. Main axis report:
[../../05-rainfall.md](../../05-rainfall.md). NZ reference:
[../new-zealand/05-rainfall.md](../new-zealand/05-rainfall.md). Germany (ICON-D2 and RADOLAN also
cover Czechia): [../germany/05-rainfall.md](../germany/05-rainfall.md).

Tags: **VERIFIED** = probed from this container on 2026-11-28/29; **DOC** = read on 2026-11-29 in
maintained docs or code that quote ČHMÚ (the `wetterdienst` CHMI pages, read by their maintainers
2026-10-29 to 2026-11-06, and Open-Meteo's ČHMÚ downloader); **SEARCH** = from a search engine's
summary of the named page on 2026-11-29 (the page itself could not be opened); **UNVERIFIED** =
prior knowledge, not checked. `opendata.chmi.cz`, `www.chmi.cz`, `hydro.chmi.cz` and `data.gov.cz`
were blocked by the session proxy, so no ČHMÚ file or listing was read directly.

## 1. Recommended sources and why

| use | recommendation | why |
|---|---|---|
| forecast, next 1-24 h | **ALADIN CZ 1 km** (ČHMÚ; hourly to +72 h, 4 runs a day, ready about 3.6-4.5 h after the run, VERIFIED via Open-Meteo) | the national model at 1 km, CC BY 4.0, anonymous HTTPS (DOC) |
| forecast, second model | **ICON-D2** (DWD; 2.2 km, a run every 3 h to +48 h, ready ≈ 1.4 h after the run, VERIFIED via Open-Meteo) | covers all of Czechia and its foreign headwaters; refreshes twice as often |
| observed, past 1-24 h | **ČHMÚ `merge1h`**: hourly radar precipitation merged with the readings of ČHMÚ and partner gauges by kriging with external drift, ODIM HDF5 on the portal (SEARCH). For the newest hour, or when `merge1h` is late: a **short-lead proxy from ICON-D2** (newest run ≤ ~1.5 h old, so leads 1-4 reach now) **or ALADIN CZ** (leads 1-10) | a gauge-adjusted radar product, as RADOLAN RW in Germany. Its grid, latency and retention must be measured first (host blocked here). Because it already uses the gauges, do not scale it to them |
| observed, cross-check | RADOLAN (DWD) over western Bohemia | DWD's grid reaches Czechia; its gauge adjustment uses German gauges (quality over Czechia UNVERIFIED) |
| gauges | **ČHMÚ open data**: 10-min and hourly station CSV (from 2018), daily (CC BY 4.0, DOC) | the national network; licence clear. Real-time freshness to confirm |
| climatology (features) | ČHMÚ gridded climatology (UNVERIFIED availability); E-OBS, ERA5-Land, CHELSA as fallbacks | no confirmed national open grid |

## 2. Datasets

| name | provider | URL | coverage | space / time | latency | access | licence and attribution | dates / status |
|---|---|---|---|---|---|---|---|---|
| ALADIN CZ 1 km | ČHMÚ | `https://opendata.chmi.cz/meteorology/weather/nwp_aladin/{domain}/{HH}/{prefix}_{YYYYMMDDHH}_{TOKEN}.grb.bz2` (DOC Open-Meteo source); precipitation token `SURFPREC_TOTAL` (also `SURFRAINFALL`, `SURFSNOWFALL`) | regular lat/lon 501 x 290, 48.5-51.098 N, 12.0-18.995 E (≈ 0.014° x 0.009°) (DOC; VERIFIED in Open-Meteo `meta.json`) | ≈ 1 km; hourly, **accumulated from the run start**, to +72 h | 00z ready 03:38Z (+3.6 h); 06z first spatial file 10:27Z (+4.45 h) (VERIFIED via Open-Meteo) | anonymous HTTPS; **one bzip2 GRIB1 file per parameter holding every step** (DOC) | **CC BY 4.0**; author "Český hydrometeorologický ústav" (DOC wetterdienst; data.gov.cz) | runs 00/06/12/18 UTC |
| ALADIN Central Europe 2.3 km | ČHMÚ | same path, the CE domain (DOC) | Lambert conformal 1053 x 837 at 2325 m, first point 38.599 N 1.334 E (DOC) | 2.3 km; hourly to +72 h | 06z first file 11:32Z (+5.5 h) (VERIFIED via Open-Meteo) | as above | as above | covers the headwaters outside the CZ domain |
| ICON-D2 | DWD | `opendata.dwd.de/weather/nwp/icon-d2/` (UNVERIFIED path); Open-Meteo `s3://openmeteo/data_spatial/dwd_icon_d2/` | 43.18-58.08 N, 3.94 W-20.34 E (VERIFIED) | 2.2 km; hourly and 15-min; native grid only from 2026-11-30 (DOC Open-Meteo) | complete ≈ +1.4 h (VERIFIED) | anonymous | CC BY 4.0, "Source: Deutscher Wetterdienst" (DOC) | every 3 h, +48 h |
| ECMWF IFS 0.1° | ECMWF | `s3://ecmwf-forecasts` | global | 0.1°; 3-hourly (Open-Meteo hourly) | +8.5-9.5 h / +6 h (VERIFIED) | anonymous S3 | CC BY 4.0 | fallback |
| `merge1h` (radar merged with gauges) | ČHMÚ | `https://opendata.chmi.cz/meteorology/weather/radar/composite/merge1h/hdf5/` (SEARCH: the directory index is indexed) | Czechia (grid UNVERIFIED) | hourly (resolution UNVERIFIED) | UNVERIFIED | anonymous HTTPS directory listing (SEARCH); composites kept about 7 days (SEARCH, a third-party pull request) | CC BY 4.0, the portal's licence (DOC) | the **recommended observed product** |
| radar composites MAX_Z, PseudoCAPPI 2 km, forecast PseudoCAPPI 2 km | ČHMÚ | `.../radar/composite/maxz/hdf5/` (+ masked PNG), `.../composite/pseudocappi2km/hdf5/`, `.../composite/fct_pseudocappi2km/hdf5/` (SEARCH) | Czechia | reflectivity composites; every 5 min (SEARCH) | UNVERIFIED | as above | CC BY 4.0 | reflectivity, not precipitation: needs a Z-R relation; the forecast composite can serve a nowcast |
| single-radar volumes (Brdy `brd`, Skalky `ska`) | ČHMÚ | `.../radar/sites/brd/vol_z/hdf5/` (also `vol_u`, `vol_v`, `vol_w`, `vol_zdr`); files `T_PAJZ60_C_OKPR_<YYYYMMDDhhmmss>...` stamped with the end of the lowest elevation (UTC) (SEARCH) | 2 C-band radars | 5-min volumes | UNVERIFIED | as above | CC BY 4.0 | the portal's radar data since June 2024 (radar description v1.0 2024-06-05, SEARCH) |
| OPERA composites (EUMETNET ORD API) | EUMETNET | ORD API (onboarding via MeteoGate) (SEARCH) | Europe | ~2 km; rain rate and 1 h accumulation (SEARCH) | real time | API | CC BY 4.0 (SEARCH) | for the foreign headwaters (Germany, Austria, Poland) |
| INCA-CZ analysis and nowcast | ČHMÚ | to confirm (UNVERIFIED) | Czechia | 1 km; 15 min to 1 h (UNVERIFIED) | real time | to confirm | to confirm | a radar-gauge-model blend, if open |
| RADOLAN RW / RV | DWD | see the Germany file | the DE1200 grid reaches 18.7 E | 1 km | ≈ 5-40 min | anonymous | CC BY 4.0 | radar coverage and adjustment over Czechia to check |
| Station data: 10-min and hourly | ČHMÚ | `https://opendata.chmi.cz/meteorology/climate/historical_csv/` (`10min/`, hourly), metadata `metadata/meta1.csv`, quality codes `metadata/meta4.csv` (DOC) | 257 stations with 10-min files, 435 with hourly files (2018-2025, DOC) | 10 min; hourly `SRA1H` (SYNOP; the 10-min values add up to it, DOC) | one CSV per station, element and month under a year directory (≤ 2.4 MB each); the freshness of the current month's file is **UNVERIFIED** | anonymous HTTPS, no key (DOC) | CC BY 4.0 (DOC) | files from 2018 |
| Station data: daily | ČHMÚ | same, `dly-<WSI>-SRA.csv` per station and element (DOC) | 767 of the 1,603 catalogued stations have files (DOC) | daily `SRA`: 06:00 UTC to 06:00 UTC of the next day (DOC) | UNVERIFIED | as above | CC BY 4.0 | long records |
| Real-time ("now") station data | ČHMÚ | expected under `meteorology/climate/now/` (**UNVERIFIED**) | stations | 10 min | minutes (UNVERIFIED) | to confirm | CC BY 4.0 if on the portal | needed for a daily scaling job |
| River boards' rain gauges (Povodí Vltavy, Labe, Ohře, Moravy, Odry) | state river-basin companies | their own web portals (UNVERIFIED) | basins | 10 min to hourly | real time | web pages; APIs unknown | not stated (UNVERIFIED) | possible extra density; licence first |
| E-OBS | ECA&D / Copernicus | CDS or ECA&D | Europe | 0.1°; daily | monthly updates | account (CDS) | to check: historically non-commercial research only (UNVERIFIED) | climatology fallback |
| ERA5-Land | ECMWF / Copernicus | CDS; Open-Meteo `data/copernicus_era5_land` | global | 0.1°; hourly | ~5 days (VERIFIED via Open-Meteo) | as ERA5 | Copernicus licence (UNVERIFIED) | its precipitation is ERA5's, interpolated |

## 3. Gaps and fallbacks

| gap | fallback |
|---|---|
| `merge1h` late, missing, or not hour-aligned | ICON-D2 short leads (ready ≈ 1.4 h after a run every 3 h) or ALADIN CZ, with the product tagged per hour; RADOLAN over western Bohemia as a check |
| radar outside the two Czech radars' reach | OPERA composites (CC BY 4.0) for the foreign headwaters |
| headwaters outside the ALADIN CZ domain (west of 12.0 E) | the Ohře/Eger rises in the Fichtelgebirge at about 11.9 E (UNVERIFIED exact position), outside the 1 km domain: use ALADIN CE 2.3 km or ICON-D2 there |
| real-time gauges | the current-month 10-min CSV if updated daily (to confirm); else a daily job with a day's lag |
| national rainfall climatology | E-OBS (licence to check), ERA5-Land, CHELSA, or a long gauge-based grid from ČHMÚ if published |

## 4. Gotchas

1. **GRIB1, bzip2, one file per parameter for all 73 steps** (ALADIN, DOC). NZ's decoder
   (`gribberish`) targets GRIB2; GRIB1 support is UNVERIFIED, so plan for eccodes (or read
   Open-Meteo's `.om` copy). The whole precipitation file must be downloaded per run (estimate a few
   MB; UNVERIFIED), and accumulations must be differenced into hours.
2. **Two ALADIN grids**: the CZ domain is regular lat/lon (fits the NZ `GridSpec`); the CE domain is
   Lambert conformal (needs the projected-grid extension of `weights.py`).
3. **ICON native grid from 2026-11-30** (see the Germany file).
4. **Daily totals end at 06:00 UTC** (DOC), not at midnight; hourly station values are SYNOP-based
   (`SRA1H`).
5. **Quality codes** (`meta4.csv`): 0 good, 1 suspect, 2 poor ("do not use yet"), 3 estimated, 4
   missing, 5 unknown (DOC). Map 0 and 3 to usable, 1 to raw, 2 to suspect, 4 to missing, as the NZ
   gauge states do.
6. **The portal states its licence only through data.gov.cz**; ČHMÚ's FAQ page with the licence
   sentence is no longer online (DOC). ČHMÚ gives no credit line: name "Český hydrometeorologický
   ústav", link CC BY 4.0, and say the data were changed.
7. **Station catalogue quirks**: relocated sensors appear as several periods; two foreign stations
   (Reykjavik, Marambio) are listed with no files (DOC).
8. **Only two national radars**: beam blockage and range limits over the border ranges (Šumava,
   Krušné hory, Krkonoše, Jeseníky, Beskydy) are likely (UNVERIFIED specifics), exactly where the
   whitewater is.
9. **Snow**: the border ranges hold snow from November to April; use ALADIN's `SURFSNOWFALL` and
   `SURFRAINFALL` to split the phase.
10. **Cross-border catchments**: the Ohře from Germany, the Lužnice and Malše from Austria, the Olše
    from Poland; the grid window must cover every upstream pixel.

## 5. Open questions for the owner

1. Use `merge1h` as the observed product once a verification pass has measured its grid, latency
   and retention (`opendata.chmi.cz` to be allowed in the development environment)?
2. ALADIN (1 km, every 6 h, +3.6-4.5 h) or ICON-D2 (2.2 km, every 3 h, +1.4 h) as the main forecast?
   Or both as separate families, with the product shown?
3. Use the river boards' gauges, which would need their licence first?
4. Allow `opendata.chmi.cz` (and `opendata.dwd.de` for ICON-D2 and RADOLAN) in the development
   environment.

## 6. Sources

Accessed 2026-11-29 unless noted.

- DOC: wetterdienst docs (MIT): `docs/data/provider/chmi/index.md` (licence: CC BY 4.0, author,
  "the pages read state no terms on requests or access", read 2026-11-06),
  `docs/data/provider/chmi/observation/{index,hourly,daily}.md` (layout, counts, quality codes,
  06 UTC days; read 2026-10-29 to 2026-11-02), `src/wetterdienst/provider/chmi/observation/api.py`
  (`_BASE_URL = https://opendata.chmi.cz/meteorology/climate/historical_csv`):
  https://github.com/earthobservations/wetterdienst
- DOC: Open-Meteo `Sources/App/Chmi/ChmiDomain.swift` (domains, grids, run times, "files arrive
  roughly 3.5h after the run") and `ChmiDownloader.swift` (URL pattern, GRIB1 bz2, parameter
  tokens, de-accumulation): https://github.com/open-meteo/open-meteo ; Open-Meteo
  `src/routes/en/docs/chmi-api/+page.svelte`: https://github.com/open-meteo/open-meteo-website
- VERIFIED: Open-Meteo bucket `https://openmeteo.s3.amazonaws.com/data_spatial/{chmi_aladin_cz_1km,chmi_aladin_central_europe_2km,dwd_icon_d2}/2026/11/28/`,
  their `meta.json`, and `data/chmi_aladin_cz_1km/static/meta.json` (00z run of 2026-11-29 ready at 03:38:11Z).
- SEARCH: ČHMÚ, "Description of radar data on CHMI server opendata.chmi.cz" (v1.0 2024-06-05,
  v1.1 2024-06-10): https://opendata.chmi.cz/meteorology/weather/radar/radar_description_en.pdf
  (Czech: `radar_popis_cz.pdf`); directory indexes
  https://opendata.chmi.cz/meteorology/weather/radar/composite/merge1h/hdf5/ ,
  https://opendata.chmi.cz/meteorology/weather/radar/composite/maxz/hdf5/ ,
  https://opendata.chmi.cz/meteorology/weather/radar/composite/fct_pseudocappi2km/hdf5/ ; ha-chmi
  (what `merge1h` is): https://github.com/xripper/ha-chmi ; MeteoVerdict PR #92 (about 7 days kept):
  https://github.com/JerryWoof/MeteoVerdict/pull/92 ; getRad `get_pvol_cz.R`:
  https://rdrr.io/cran/getRad/src/R/get_pvol_cz.R ; EUMETNET ORD docs:
  https://eumetnet.github.io/openradardata-documentation/1-ORD-API-overview/
- Cited, blocked: https://opendata.chmi.cz/ ; https://www.chmi.cz/ ; https://data.gov.cz/
- Hosts a verification pass needs: `opendata.chmi.cz`, `www.chmi.cz`, `data.gov.cz`;
  `opendata.dwd.de` (ICON-D2, RADOLAN); the ORD API host.
