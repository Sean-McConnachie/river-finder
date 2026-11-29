# Australia: rainfall (axis 05)

Live rain (past and next 1-24 h over each reach's upstream catchment) and rainfall climatology for a
port of river-finder to Australia. Written 2026-11-29. Main axis report:
[../../05-rainfall.md](../../05-rainfall.md). NZ reference:
[../new-zealand/05-rainfall.md](../new-zealand/05-rainfall.md).

Tags: **VERIFIED** = probed from this container on 2026-11-28/29; **DOC** = read in a provider or
maintained client document on 2026-11-29; **SEARCH** = from a search engine's summary of the named
page on 2026-11-29 (the page itself could not be opened); **UNVERIFIED** = prior knowledge (to
mid-2026), not checked. Every Australian government host was blocked by the session proxy
(`www.bom.gov.au`, `ftp.bom.gov.au`, `reg.bom.gov.au`, `api.weather.bom.gov.au`,
`thredds.nci.org.au`, `dapds00.nci.org.au`, `www.longpaddock.qld.gov.au`, `data.gov.au`). So many
BoM facts are SEARCH or UNVERIFIED. The global sources and SILO's S3 copy were verified.

## 1. Recommended sources and why

| use | recommendation | why |
|---|---|---|
| forecast, next 1-24 h | **ECMWF IFS HRES**: Open-Meteo's hourly copy (`s3://openmeteo/data_spatial/ecmwf_ifs/`) or ECMWF open data 0.1° GRIB (`s3://ecmwf-forecasts`) | the same code as NZ; CC BY 4.0; anonymous S3 from GitHub runners (VERIFIED). BoM's own ACCESS-G open delivery has been **suspended since 2025-06-26** (DOC Open-Meteo; VERIFIED: its copy ends 2025-06-30 07Z) |
| observed, past 1-24 h | **IFS short-lead proxy** (`ECMWF_OBS`, as NZ), then gauge factors per zone | no open, anonymous, quantitative radar feed was found. BoM's real-time radar is a paid registered service, radar data needs a data licence agreement to reproduce or publish, and Rainfields estimates and forecasts are sold as a NetCDF4 bundle (SEARCH). Satellite needs a login (IMERG) or FTP and an account (GSMaP) |
| observed, optional second family | **GPM IMERG Early/Late** (0.1°, 30 min, ~4 h / ~12-14 h) | good in the tropical north (wet-tropics runs) and over data-poor areas; weak for orographic rain in western Tasmania and the Alps. Needs an Earthdata Login (owner's decision) |
| daily check and validation | **SILO daily rainfall grids** (0.05°, 9 am to 9 am local) | CC BY 4.0, anonymous S3, updated daily (VERIFIED). Interpolated from BoM gauges, so it is the best open "truth" at a daily step |
| gauges for scale factors | **BoM Water Data Online** (rainfall at hydrometric sites, from the state agencies) and state portals; BoM AWS stations | the only sub-daily gauge networks; licences and APIs need checking before use (UNVERIFIED) |
| climatology (features) | **SILO / AGCD** mean and extreme daily rainfall; BoM design rainfall (IFD 2016) as a flood proxy | national, long, gauge-based (UNVERIFIED for AGCD and IFD) |

Where the runs are matters for the grid window and the gauges (cross-axis: known runs): Tasmania,
the Victorian and NSW Alps (Snowy Mountains), the NSW coastal ranges (for example the Nymboida and
the Mann) and the Queensland wet tropics (for example the Tully and the North Johnstone). Most
whitewater is in the south-east and in Tasmania.

## 2. Datasets

| name | provider | URL | coverage | space / time | latency | access | licence and attribution | dates / status |
|---|---|---|---|---|---|---|---|---|
| IFS HRES open data 0.1° (`tp`) | ECMWF | `https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com/<YYYYMMDD>/<HH>z/ifs/0p1/oper/` | global | 0.1°; 3-hourly accumulations from the start to 144 h (00/12z 6-hourly to 360 h) | 00z complete at +9.5 h, 06z at +8.45 h (VERIFIED 2026-11-28) | anonymous S3, GCS mirror; `.index` byte ranges, `tp` ≈ 1.1 MB per step for the whole globe | CC BY 4.0, "© ECMWF"; indicate changes | 0.1° since 2026-10-20 06z |
| IFS HRES hourly (O1280) | ECMWF via Open-Meteo | `https://openmeteo.s3.amazonaws.com/data_spatial/ecmwf_ifs/...` | global | ~9 km; hourly to 90 h | first files +5.65 h, complete +6 h (VERIFIED) | anonymous S3, range reads of the `.om` rows | CC BY 4.0 (Open-Meteo); credit ECMWF and Open-Meteo | kept 7 days (DOC) |
| GFS | NOAA NCEP | `https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.<YYYYMMDD>/<HH>/atmos/` | global | 0.25°; hourly to 120 h (`APCP` buckets reset every 6 h) | f001 at +3.5 h (VERIFIED 06z 2026-11-28) | anonymous S3, `.idx` ranges | US public domain (UNVERIFIED wording) | fallback |
| UKMO Global 10 km | Met Office | `https://met-office-atmospheric-model-data.s3.amazonaws.com/global-deterministic-10km/<run>/` | global | ~10 km; hourly `precipitation_accumulation-PT01H` NetCDF (≈ 3 MB global) | first hours at +5.75 h (VERIFIED 00z) | anonymous S3 | **CC BY-SA 4.0** (DOC Open-Meteo): share-alike | runs kept since 2024-11-27 |
| ICON global | DWD | Open-Meteo `dwd_icon`; `opendata.dwd.de/weather/nwp/icon/` (UNVERIFIED path) | global | 13 km; hourly to 78 h | +2.7 h (VERIFIED via Open-Meteo, 06z) | anonymous | CC BY 4.0, "Source: Deutscher Wetterdienst" (DOC) | native grid only from 2026-11-30 (DOC Open-Meteo) |
| ACCESS-G (APS3/APS4) | BoM | was a server Open-Meteo passes as `--server`; BoM NWP page `http://www.bom.gov.au/nwp/doc/access/NWPData.shtml` | global, 2048 x 1536 (~12 km) | hourly | **suspended**: "BOM suspended its open-data delivery while upgrading its key platforms and services. The last ACCESS-G run available is from 2025-06-26" (DOC). BoM: ACCESS is now APS4, products unchanged from APS3 (SEARCH, BoM NWP page). Open-Meteo issue #1416 (Feb-Jun 2026): BoM says ACCESS-G runs operationally, perhaps on FTP; the maintainer knows of no open licence (SEARCH) | n/a | open licence unclear in 2026 | VERIFIED: Open-Meteo `data/bom_access_global` ends 2025-06-30 07Z |
| ACCESS-C, ACCESS-GE, city and regional models | BoM | BoM registered-user services; research copies on NCI | Australia | 1.5-4 km (C) | n/a | registered users / NCI accounts (UNVERIFIED) | BoM terms (UNVERIFIED) | not open as far as known |
| BoM radar network and Rainfields 3 QPE | BoM | radar loops on `www.bom.gov.au`; Rainfields by data feed | ≈ 60+ radars, mostly coastal and populated areas | QPE ~1-2 km (UNVERIFIED); Rainfields products include 5-min and 1-hour accumulations (SEARCH, radar images user guide) | minutes | images: website and anonymous FTP; real-time radar data: paid registered service; the charges page lists "All Rainfields rainfall estimates and forecasts" in NetCDF4 (fee not seen); Registered User establishment fee $1,271, annual FTP registration $1,220 (SEARCH); research archive (AURA) on NCI (UNVERIFIED) | radar images and "other specialised data" need a data licence agreement to access, reproduce or publish (SEARCH, BoM copyright page); enquiries to webreg@bom.gov.au | pysteps reads "BoM Rainfields3" NetCDF (DOC `import_bom_rf3`) |
| BoM gridded official forecasts (ADFD / MetEye) | BoM | anonymous FTP (UNVERIFIED) | Australia | 3-6 km; 3-hourly | issued several times a day | FTP | BoM terms (UNVERIFIED) | a forecaster-edited product; check terms |
| GPM IMERG V07 Early / Late / Final | NASA | `https://gpm1.gesdisc.eosdis.nasa.gov/` (GES DISC); PPS NRT servers | 60 N-60 S (all of Australia) | 0.1°; 30 min | ~4 h / ~12-14 h / ~3.5 months | Earthdata Login (token) | NASA open data; cite the DOI (UNVERIFIED wording) | not probed (host blocked) |
| JAXA GSMaP NOW / NRT / Gauge | JAXA | `hokusai.eorc.jaxa.jp` (FTP/SFTP) | 60 N-60 S | 0.1°; hourly | NOW ~0 h, NRT ~4 h | account; FTP | JAXA terms (UNVERIFIED) | not probed |
| SILO daily rainfall grid | Queensland Government (DES), from BoM and other gauges | `https://silo-open-data.s3.amazonaws.com/Official/daily/daily_rain/<YYYY>/<YYYYMMDD>.daily_rain.tif`; annual NetCDF `Official/annual/daily_rain/<YYYY>.daily_rain.nc` | 111.975-154.025 E, 9.975-44.025 S (all of Australia incl. Tasmania) | 0.05° (841 x 681, EPSG:4326, float32, nodata -32767); daily | the day of 2026-11-28 was online at 11:39Z the same day (VERIFIED) | anonymous S3 (≈ 0.2 MB per day as GeoTIFF; 418 MB per year as NetCDF) | **CC BY 4.0** (README); the files' tags add a disclaimer and "you agree to continually indemnify the State of Queensland" (VERIFIED). Cite Jeffrey et al. 2001 | 1889-present; past years are re-interpolated (2023-2024 rewritten 2026-04-14, VERIFIED) |
| SILO point data (Patched Point, Data Drill) | Queensland Government | `https://www.longpaddock.qld.gov.au/silo/` API | stations, grid points | daily | daily | API with an e-mail address as the user name (UNVERIFIED) | CC BY 4.0 (UNVERIFIED for the API) | not probed |
| AGCD v1 / v2 (successor of AWAP) | BoM | NCI THREDDS, project `zv2` (UNVERIFIED path) | Australia | 0.05°; daily, monthly | days to a month (UNVERIFIED) | THREDDS/OPeNDAP, anonymous (UNVERIFIED) | CC BY 4.0 (UNVERIFIED) | 1900-present |
| BoM Climate Data Online (CDO) | BoM | `http://www.bom.gov.au/climate/data/` | ≈ 6000 rainfall stations (UNVERIFIED) | daily (to 9 am local) | about a day | web downloads; no documented API; automated scraping discouraged (UNVERIFIED) | CDO's own terms were not found (SEARCH). BoM: CC BY content is credited "Bureau of Meteorology, © Commonwealth of Australia"; other content at least "© Bureau of Meteorology", and some needs a data licence agreement (SEARCH, copyright page). An older CDO notice barred commercial redistribution (UNVERIFIED wording) | historical and recent |
| BoM Water Data Online / Water Data Services | BoM (data from the state and other agencies under the Water Regulations 2008) | `https://www.bom.gov.au/waterdata/`; KiWIS or SOS2 services (UNVERIFIED endpoints) | thousands of hydrometric sites, many with rain gauges | as supplied (often 15 min to hourly) | **WDO holds no real-time data**; near-real-time and flood data are on a separate BoM page (SEARCH) | web and services, anonymous (UNVERIFIED) | CC BY: 3.0 AU on data.gov.au, 4.0 in BoM's 2026 water licensing policy; "you may have to contact some data providers" (SEARCH, WDO FAQ) | good for scaling history and validation, not for live use |
| state real-time networks | WaterNSW; Victoria DEECA (WMIS); Queensland DRDMW (WMIP); Tasmania DNRET and Hydro Tasmania; SA WaterConnect; WA WIR | e.g. `realtimedata.waternsw.com.au`, `data.water.vic.gov.au`, `water-monitoring.information.qld.gov.au` (UNVERIFIED) | per state | 15 min to hourly | near real time | Hydstra/Kisters or Aquarius web services (UNVERIFIED) | per agency (UNVERIFIED) | check each before use |
| BARRA2 (BARRA-R2 12 km, BARRA-C2 4 km) | BoM | NCI project `ob53` (UNVERIFIED) | Australia (R2: a wider region) | hourly | reanalysis, months behind | NCI THREDDS (UNVERIFIED) | CC BY 4.0 (UNVERIFIED) | 1979-; a 4 km climatology that resolves orographic rain better than ERA5 |
| Design rainfall IFD 2016 (ARR 2019) | BoM | `http://www.bom.gov.au/water/designRainfalls/revised-ifd/` (UNVERIFIED) | Australia, about 2.5 km grid | durations 1 min-7 days; AEPs 63 %-1 % | static | per point; bulk grids to check | to check (UNVERIFIED) | a mean-annual-flood proxy (cross-axis flow/floods) |
| ERA5 / ERA5-Land | ECMWF / Copernicus | CDS; mirrors Open-Meteo `data/copernicus_era5{,_land}`, AWS `nsf-ncar-era5`, GCS ARCO-ERA5 | global | 0.25° / 0.1°; hourly | ~5 days (VERIFIED via Open-Meteo: data end 2026-11-24 on 11-29) | CDS key; mirrors anonymous | Copernicus licence (CC BY 4.0 reported, UNVERIFIED) | ERA5-Land precipitation is ERA5's, interpolated |

## 3. Gaps and fallbacks

| gap | fallback |
|---|---|
| no open radar QPE | IFS short-lead proxy (NZ method); IMERG Early/Late as a second family; ask BoM about Rainfields terms (owner) |
| no open BoM NWP since 2025-06-26 | IFS (CC BY 4.0), GFS (public domain), ICON global (CC BY 4.0); UKMO only if CC BY-SA is accepted |
| sub-daily gauges with a clear licence | SILO daily grids for daily factors: compare 9 am to 9 am local IFS sums with SILO cell values instead of gauges. That gives regional factors on a daily basis, at a 1-day lag |
| orographic rain in western Tasmania and the Alps | gauge zones by distance to the ranges (as Canterbury); check IFS against SILO over a season first |
| tropical convection (wet tropics, cyclones) | IMERG (good in the tropics); IFS timing is poor for convection: show windows ≥ 3 h with care |

## 4. Gotchas

1. **ACCESS is not openly available.** Open-Meteo's warning (DOC) and its bucket (VERIFIED) agree:
   no ACCESS-G after 2025-06-26. ACCESS now runs as APS4 and may be on FTP again, but no open
   licence is known (SEARCH). Do not design around BoM NWP until BoM states the terms.
2. **BoM terms.** BoM content is © Commonwealth of Australia; only some is CC BY. Radar and "other
   specialised data" need a data licence agreement (new versions April, June and October 2026), and
   real-time radar is a paid registered service (SEARCH). Clarify before publishing anything derived
   from BoM data. Contact is for the owner.
3. **Access from runners.** BoM is reported to refuse non-browser clients and some cloud IP ranges,
   and several products are on FTP only (UNVERIFIED). Test with one `workflow_dispatch` run. FTP does
   not pass the development container's HTTPS proxy.
4. **Time.** Daily rain in Australia is the 24 h to 9 am local *standard* time, stamped with the date
   of the 9 am end (SILO, CDO; UNVERIFIED for each). Zones: AWST UTC+8, ACST +9:30, AEST +10. Daylight
   saving applies in NSW, Victoria, Tasmania, SA and the ACT, not in Queensland, the NT or WA.
   Sub-daily gauge APIs may send wall-clock time. Check the offsets as NZ did (lag test against IFS).
5. **SILO indemnity.** The README says CC BY 4.0, the GeoTIFF tags ask the user to indemnify the
   State of Queensland (VERIFIED). The owner should decide whether this is acceptable.
6. **SILO is interpolated.** It is not independent of the gauges and smooths mountain rain where
   gauges are sparse (western Tasmania, the high Alps).
7. **Grid size.** A national 0.1° window is about 421 x 356 cells (≈ 8x NZ). With the GRIB reader
   the cost does not change (the global `tp` message is ≈ 1.1 MB per 3 h step). With the Open-Meteo
   reader the cost grows with the rows read: about 2.5x NZ's 14° of latitude (estimate, UNVERIFIED:
   ≈ 2-5 MB per hour). Or limit the windows to the regions with runs.
8. **Snow.** The Snowy Mountains, the Victorian Alps and the Tasmanian highlands get winter snow:
   total precipitation overstates the rain that runs off. IFS has `sf` (snowfall) beside `tp`.
9. **Radar beam blockage** in the ranges and the sparse radar inland (UNVERIFIED specifics) make even
   a future Rainfields feed weakest exactly over the steep headwaters.
10. **IMERG** underestimates heavy orographic rain (NZ reason for deferring it) and needs a token
    that must be renewed (UNVERIFIED period).

## 5. Open questions for the owner

1. Is a model-only "past 24 h" (NZ method) acceptable for Australia at launch?
2. Register for NASA Earthdata (IMERG) as a second observed family? Contact BoM about Rainfields
   and ACCESS terms?
3. Which gauge sources may be used and published: BoM Water Data Online, the state portals, CDO?
   (The licence must allow derived, public, non-commercial display.)
4. Accept SILO's indemnity clause for daily validation or factors?
5. National grid, or windows over the regions with runs (Tasmania, the south-east ranges, the wet
   tropics)?
6. Allow these hosts in the development environment: `www.bom.gov.au`, `thredds.nci.org.au`,
   `www.longpaddock.qld.gov.au`, the state water portals; FTP needs another route.

## 6. Sources

Accessed 2026-11-29 unless noted.

- VERIFIED: SILO bucket README and listings, `https://silo-open-data.s3.amazonaws.com/README`,
  `.../Official/daily/daily_rain/2026/` and the tags and grid of `20261128.daily_rain.tif` (read
  with rasterio).
- VERIFIED: ECMWF open data on AWS, `https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com/`
  (2026-11-28 runs); Open-Meteo bucket `https://openmeteo.s3.amazonaws.com/` (`data_spatial/ecmwf_ifs/`,
  `data/bom_access_global/static/meta.json`: data end 2025-06-30 07:00Z, last run 2025-06-26 18Z);
  NOAA GFS `https://noaa-gfs-bdp-pds.s3.amazonaws.com/`; Met Office
  `https://met-office-atmospheric-model-data.s3.amazonaws.com/`.
- DOC: Open-Meteo website source, `src/routes/en/docs/bom-api/+page.svelte` (the suspension notice),
  `docs/ukmo-api` (CC BY-SA 4.0), `licence`, `terms`: https://github.com/open-meteo/open-meteo-website
- DOC: Open-Meteo `Sources/App/Bom/BomDomain.swift` (grid 2048 x 1536; BoM NWP page cited),
  `BomDownloader.swift`: https://github.com/open-meteo/open-meteo
- DOC: Open-Meteo bucket README (layout, retention, CC BY 4.0): https://github.com/open-meteo/open-data
- DOC: pysteps `pysteps/io/importers.py` (`import_bom_rf3`): https://github.com/pySTEPS/pysteps
- SEARCH (pages blocked here): BoM charges https://www.bom.gov.au/other/charges.shtml ; copyright
  https://www.bom.gov.au/copyright ; data licence agreement October 2026
  https://www.bom.gov.au/sites/default/files/2026-10/bureau-of-meteorology-data-licence-agreement-october-2026.pdf ;
  policy for licensing water information
  https://www.bom.gov.au/sites/default/files/2026-06/policy-for-licensing-information-water.pdf ;
  ACCESS NWP data https://www.bom.gov.au/nwp/doc/access/NWPData.shtml ; radar images user guide
  https://www.bom.gov.au/catalogue/Bureau_of_Meteorology_radar_images_user_guide.pdf ; WDO FAQ
  https://www.bom.gov.au/waterdata/wiski-web-public/faq.htm ; Water Data Online on data.gov.au
  https://www.data.gov.au/data/dataset/water-data-online ; Open-Meteo issue #1416
  https://github.com/open-meteo/open-meteo/issues/1416
- Hosts a verification pass needs: `www.bom.gov.au`, `reg.bom.gov.au`, `ftp.bom.gov.au` (FTP, not
  through the HTTPS proxy), `thredds.nci.org.au`, `www.longpaddock.qld.gov.au`, `data.gov.au`, the
  state water portals, `gpm1.gesdisc.eosdis.nasa.gov` and `urs.earthdata.nasa.gov` (IMERG).
- Blocked, not read: http://www.bom.gov.au/climate/data/ ;
  http://www.bom.gov.au/waterdata/ ; https://www.longpaddock.qld.gov.au/silo/ ; https://thredds.nci.org.au/ ;
  https://gpm1.gesdisc.eosdis.nasa.gov/
- Reference: Jeffrey, S.J., Carter, J.O., Moodie, K.B.A. and Beswick, A.R. (2001), "Using spatial
  interpolation to construct a comprehensive archive of Australian climate data", Environmental
  Modelling and Software 16(4), 309-330 (cited in the SILO file tags).
