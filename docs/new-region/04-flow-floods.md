# New-region playbook, axis 04: flow gauges and flood statistics

Research for porting river-finder to a new country, done 2026-11-29. Nothing here is implemented.
Country files (each stands alone):

- [New Zealand (reference: what river-finder uses today)](countries/new-zealand/04-flow-floods.md)
- [Australia](countries/australia/04-flow-floods.md)
- [Germany](countries/germany/04-flow-floods.md)
- [Czechia](countries/czechia/04-flow-floods.md)

**How far this was verified.** The session's network allows only the NZ hosts of the `river-finder`
environment, so no API outside NZ could be probed (Bash and WebFetch were refused for every pilot-country
and global host). The web-search budget, shared with the other axis agents, ran out after about 20
searches. Facts are therefore marked:

| Mark | Meaning |
|---|---|
| **V-repo** | from this repository (code, config, docs, beads) |
| **V-pkg** | from the source of a current client library on PyPI, downloaded 2026-11-29 (`wetterdienst` 0.203.0, `lhpapi` 1.0.14, `geoglows` 2.2.0, `kiwis-pie` 0.10.5, `bomwater` 0.0.8, `camels-aus` 0.5) |
| **V-web** | confirmed by a provider page, paper or abstract in a web search on 2026-11-29 |
| **UNVERIFIED** | prior knowledge, not checked this session; check before use |

A verification pass needs the hosts listed in each country file allowed (section 7, question 10).

Cross-axis dependencies, in short: **hydrography** (our reach network and catchment areas are what flood
values are joined to and gauges are matched to), **rainfall** (design rainfall and mean precipitation
are the main flood-regression predictors; specific MAF is also our rain-intensity proxy), **dams/hydro**
(natural statistics overstate diverted reaches; some runs exist only on releases), **known runs**
(guides name gauges and level ranges), **access/law** (some German rules tie paddling to a gauge level),
**model transfer** (MAF is the strongest model feature, so its definition and distribution must match
NZ's).

---

## 1. What river-finder needs from this axis

| # | Field | Type | Unit | Resolution | Why | NZ code |
|---|---|---|---|---|---|---|
| R1 | Flood index per reach (`maf_m3s`) | float | m³/s | every reach of the channel network, down to 0.5-2 km² (594,736 reaches of 2 km² or more in NZ) | strongest model feature (log10 MAF; LightGBM gain 0.36-0.39), stream power, run-finder flow band 2-8-300-2000 m³/s, flow-scaled gradient, bankfull width and so reach style, size strata of the CV metrics, 1 m flood hydraulics | `scoring.py:37` (feature), `scoring.py:123` (power), `scoring.py:211` (flow-scaled gradient), `reachtype.py:48` (`w_bf = 4·MAF^0.5`), `ml.py:491` (flow-only model), `ml.py:720` (`auc_size` bins), `xsec1m.py:714` (Manning stage at MAF) |
| R2 | Specific flood index and match flag (`specific_maf`, `specific_maf_matched`, `rec1_nzreach`) | float, bool, id | m³/s/km² | per reach | the source value is transferred as specific discharge times our own area; unmatched reaches are refilled | `reaches.py:382` `_attach_flood`; `nz1mmerge.py:64,1072` `rec1_match` |
| R3 | Correction bookkeeping (`maf_raw_m3s`, `maf_flag`) | float, text | m³/s | per reach | refill, envelope cap, drop flag; revertible | `maf.py:202` `correct`, `maf.py:264` `apply`, `config/maf.toml` |
| R4 | Gauge table: id, name, coordinates, catchment area, record years, at-site MAF (and Q10, Q100) | rows | km², m³/s | all flood-statistic gauges (634 in NZ) | envelope fit (`envelope_c` 27.2, b 0.25), validation of R1 (528 gauges matched; 75.9 % within 1.5x), map layer | `maf.py:94` `fit_envelope`; `webdata.py:394` `fetch_gauges`; `85-gauges.js:111` (detail) |
| R5 | Gauge operator and funder, council/region | text | — | per gauge | detail card, link to the operator's live data | `webdata.py:406`; `85-gauges.js:10` (`OPERATORS`) |
| R6 | Flood quantiles per reach (Q10, Q100) | float | m³/s | per reach | stored in `flood.gpkg`, not a feature yet; nice for "big flood" context | `national.py:250` `fetch_floods` (`H_C18_10y`, `H_C18_100y`) |
| R7 | A second, rainfall-intensity flood estimate | float | m³/s | per reach | cross-check of R1 (NZ: HIRDS v3 rational-method `QIA_10y`, `QIA_100y`) | `national.py:40,252` |
| R8 | Natural vs regulated status | class | — | per reach | natural floods overstate diverted reaches; audit excludes them | `hydro.py`, `config/hydro.toml` (dams/hydro axis) |
| R9 | Live flow per gauge (future) | time series | m³/s and stage (m or cm) | ≤ 1 h interval, last 24 h-30 days | the "Flow rate" section and gauge details are placeholders today | `60-detail.js:239`, `85-gauges.js:109` |
| R10 | Gauge metadata for live use: datum, units, rating status, quality codes, time zone | text | — | per gauge | to show stage or flow honestly and compare with guide ranges | not implemented |
| R11 | Flow duration / M-day flows, mean flow, low flow (nice-to-have) | float | m³/s | per gauge or reach | "how often is it runnable", season; intermittent rivers | not implemented (NZ REC2 has modelled mean/low flows, not fetched) |
| R12 | Flow at LiDAR capture time (nice-to-have) | float | m³/s | per survey and reach | the 1 m sections cannot see below water | `rf-lxa.4`, `xsec1m.py` (`CAPTURE_SHARE` estimate) |
| R13 | Licence that allows public display of derived per-reach values | text | — | per source | the site is public; NZ's CC BY-NC makes it non-commercial | `web/core/credits.js:43-50,114` |

Flood-index definition used today: the mean of the annual maxima of instantaneous peak flows (H&C MAF;
at gauges `Data_2_33y`, the 2.33-year flood, which is the mean of an EV1 series) (V-repo).

## 2. NZ baseline and lessons

Full detail: [countries/new-zealand/04-flow-floods.md](countries/new-zealand/04-flow-floods.md).

**What is used.** NIWA's Henderson & Collins (2018) flood statistics on 580,293 REC1 reaches
(`H_C18_MAF`, `H_C18_10y`, `H_C18_100y`, `Areakm2`), HIRDS v3 rational-method floods (`QIA_10y`,
`QIA_100y`), and the 634 flow gauges behind H&C (`Siteno, Name, NZTM_E, NZTM_N, Region, Operator,
Funder, Area_km2, No_years, Data_2_33y, Data_10y, Data_100y`). All from public ArcGIS FeatureServers
(`services3.arcgis.com/fp1tibNcN9mbExhG/...`), fetched as GeoJSON in EPSG:2193 by object id in parallel
(`national.fetch_layer`) or by bbox paging (`context._query_all`). Licence **CC BY-NC 4.0**; credit "©
NIWA 2016 (now Earth Sciences New Zealand) ... NIWA accepts no liability arising from their use" (V-repo).

**How it is joined.** Each reach takes the specific MAF of the nearest REC1 reach within 400 m whose
area is 0.4-2.5x ours (score `d² + (100 ln r)²`) and multiplies by our area. Since 2026-11-24 a
correction is on: unmatched reaches are refilled from matched neighbours up the main stem and downstream
(scaled by `(A/A_ref)^-0.25`), and specific MAF is capped at the gauge envelope `27.2 · A^-0.25`
(114,685 reaches refilled, 1,098 capped, 15,182 drop-flagged; `rf-xyk.6`) (V-repo).

**Lessons that transfer to any country** (evidence in `docs/audits/maf-outliers-2026-11.md`):

| # | Lesson | NZ evidence | What to do in a new country |
|---|---|---|---|
| L1 | The join onto our own network is the biggest error source | 11 % of reaches ≥ 2 km² unmatched (30 % over 1,000 km²): braided beds, lakes, river mouths; tile-median fill gave the lower Buller 45,240 m³/s vs 4,868 gauged | Join specific values, refill along the network, never fill with a regional median; report the matched share |
| L2 | Regional regressions extrapolate badly on small, steep, wet catchments | H&C 15-45 m³/s/km² on Taranaki, Tararua, Raukumara, Southern Alps (2-8x the gauges) | Fit a gauge envelope `c · A^-b` and cap; needs gauge areas and at-site MAF |
| L3 | Published uncertainty may be useless per reach | `HCse_MAF / MAF` = 0.4998 everywhere | Prefer sources with per-profile accuracy (Czech accuracy classes, RFFE confidence limits; UNVERIFIED) |
| L4 | Natural statistics overstate diverted reaches | Waikaremoana, Waipori, upper Whanganui | Need the dams/hydro mask before ranking |
| L5 | Specific flood differs a lot between regions | Kaimai pumice 0.7 vs Northland clay about 3 m³/s/km² | Do not port fixed flow thresholds; per-region bands are still open in NZ (`rf-70u.4`) |
| L6 | The flood index dominates the model | flood size alone: AUC 0.905-0.92 | Same definition as NZ (mean of annual peak maxima) or a documented conversion; size-matched metrics |
| L7 | Our area vs the source's area hardly matters | ours / REC1 median 0.986 | Use the source's specific value × our area |
| L8 | Validation needs a gauge-to-reach match rule | nearest reach within 800 m and area within ±50 % (528 of 634 gauges) | Same rule; publish the share matched |
| L9 | A non-commercial licence makes the whole site non-commercial | `credits.js:114` | Prefer CC BY / dl-de; decide up front if NC is acceptable |
| L10 | Bot walls and key-only portals lose data sources | data.govt.nz, MfE (`rf-xyk.2`) | Allowlist and test hosts before committing to a source |
| L11 | Live flow was deferred; council servers differ | placeholders; Hilltop quirks seen on rain (raw vs verified series, `%20`, closed sites, duplicates); WCRC/TDC licences unknown (`rf-t26.14`) | Expect one adapter per operator and a licence check per operator |
| L12 | LiDAR sees no water | `rf-lxa.4`: flood stage measured from the water surface | Keep historical gauge series to estimate the flow at LiDAR capture |

## 3. Evaluation criteria for a new region

### 3.1 Checklist

**Must-have** (without these, the flow axis blocks the port):

| # | Criterion | Threshold | NZ value |
|---|---|---|---|
| M1 | A flood index for every reach, from a national per-reach product **or** from a regression we can fit nationally | ≥ 95 % of reaches ≥ 2 km² get a value, ≥ 85 % before any refill | H&C: 89 % matched, 100 % after refill |
| M2 | Enough gauges with peak annual maxima to fit or check the index | ≥ 300 gauges with ≥ 10 annual maxima of instantaneous peaks; ≥ 50 of them under 50 km²; about 1 per 500 km² of hill country | 634 gauges, 593 ≥ 1 km² |
| M3 | Gauge catchment areas and coordinates | for ≥ 90 % of gauges | yes |
| M4 | Known definition | statistic (mean, median, Q_T), series (peaks or daily means), year (calendar, water year), period | mean of peak maxima |
| M5 | Accuracy at gauges | median ratio to gauged 0.8-1.25; ≥ 70 % of gauges within 1.5x | H&C 1.00 and 78 %; ours 75.9 % |
| M6 | Licence that lets the public site show derived per-reach values with attribution | CC BY, dl-de/by or zero; CC BY-NC acceptable only if the owner agrees | CC BY-NC 4.0 |
| M7 | Scripted access | bulk download or a documented API; no bot wall; no per-request fee | ArcGIS REST, no key |
| M8 | A regulated-reach mask (dams/hydro axis) | covers the major schemes | `config/hydro.toml`, 24 schemes |

**Nice-to-have**: flood quantiles (Q10, Q100); per-reach uncertainty; mean flow, flow duration (M-day
flows) and low flow; a second, rainfall-based flood estimate; a live API with ≤ 1 h interval, ≥ 7 days
of history, station metadata (area, datum, units) and an open licence; historical sub-daily series;
paddlers' gauge ranges per section; flow at LiDAR capture dates.

**Red flags**:

| Red flag | Why | Example |
|---|---|---|
| Flood statistics only at gauges, and < 100 gauges | no regression possible | — |
| Only daily-mean maxima for small catchments | peaks of small, flashy catchments are 1.5-3x the daily mean (UNVERIFIED rule of thumb; fit per country) | GSIM, Caravan, CAMELS, GloFAS daily |
| A global model as the only source below about 500 km² | 0.05° cells (about 25 km²) do not resolve creeks; errors of 2x or more | GloFAS, GEOGloWS |
| Licence forbids redistribution or derived products, or is share-alike | cannot publish per-reach values | GRDC general holdings; ČHMÚ data on order (UNVERIFIED); GSIM listed as CC BY-SA 3.0 (V-web, check) |
| Real time only for partners | no live layer | EFAS real time |
| Undocumented web backends or keys embedded in pages | breaks silently; terms unclear | most German Länder portals; NLWKN key |
| Stage only, no rating | no discharge | flood-warning height networks |
| Large regulated share | natural statistics wrong on many runs | Tasmania west, Snowy, Bavarian Alps, Vltava cascade |

### 3.2 Decision path for the flood index

1. **National per-reach regionalisation on a network** (like H&C)? Use it, join by specific value,
   refill, cap. Germany: only Baden-Württemberg has one (UNVERIFIED); Australia and Czechia: none open.
2. **Else, an official regional method for single catchments** (ARR RFFE)? Use it as the check, not the
   source, unless bulk access is agreed.
3. **Else, fit our own regression** of log specific MAF on log area plus national predictors (design
   rainfall, mean precipitation, slope, soils/geology, forest, snow share) at unregulated gauges, as H&C
   did. Evaluate it with catchment-grouped CV like the model; cap with the envelope.
4. **Global fallback** (GloFAS v4/v5 or EFAS v5 thresholds, GEOGloWS return periods) only for rivers over
   a few hundred km², and as a consistency check across borders.

Converting statistics to a mean annual flood under EV1 (Gumbel reduced variate y = −ln(−ln(1 − 1/T));
the mean is at y = 0.5772, which is why NZ's MAF is Q2.33):

| Available | MAF estimate |
|---|---|
| Q2 and Q10 | `Q2 + 0.112 · (Q10 − Q2)` |
| Q2 and Q5 | `Q2 + 0.186 · (Q5 − Q2)` |
| Gumbel μ, σ (GloFAS/EFAS threshold files give location and scale) | `μ + 0.5772 · σ` |
| LP3 parameters | expected value of the fitted LP3 (sensitive to skew) |

These are first guesses. In skewed series (much of Australia) the mean and the median annual flood part
company, so decide the index (section 7, question 2).

### 3.3 Research checklist per country (the questions this axis must answer)

1. Who publishes flood statistics for ungauged reaches, on what network, with which statistic, period and
   licence? Bulk download or per-site only?
2. Which agencies own the gauges (national service, states/Länder, river authorities, hydro companies)?
   How many gauges have peak annual maxima, catchment areas and ≥ 10 years?
3. What is the year definition and the peak vs daily-mean basis of each statistic?
4. Is there a large-sample dataset (CAMELS-x, Caravan extension, LamaH, EStreams) under an open licence?
5. Live data: which APIs (documented or not), interval, latency, history, units, datum, time zone,
   rating status, quality flags, rate limits, keys, licence for derived values?
6. How do paddlers name levels (stage in cm or m, discharge, a gauge upstream or downstream) and where
   are the ranges published?
7. Which rivers are regulated, and are there scheduled releases?
8. Which catchments cross borders, and does the neighbour publish compatible data?
9. Which hosts must be allowlisted to fetch it?

## 4. Global and continental fallbacks

| Dataset | Provider | Coverage / resolution | Variables | Period / latency | Access | Licence + attribution | Use for river-finder | Verified |
|---|---|---|---|---|---|---|---|---|
| GloFAS v4 reanalysis | Copernicus EMS (ECMWF, JRC) | quasi-global, 0.05° (about 5 km), LISFLOOD forced by ERA5; calibrated on 1,996 stations | daily discharge; return-period thresholds 1.5, 2, 5, 10, 20, 50, 100, 200, 500 yr (Gumbel, L-moments; files `flood_threshold_glofas_v4_rl_*.nc`, plus μ and σ), unadjusted annual maxima | 1980 (or 1979) to near real time | EWDS (`ewds.climate.copernicus.eu`, dataset `cems-glofas-historical`), ECMWF account and API key; thresholds from the ECMWF CEMS wiki | **CEMS-FLOODS datasets licence** (not CC BY): free reproduction, distribution, adaptation; notice "Generated using Copernicus Emergency Management Service information [Year]", or "Contains modified ..." when changed | big rivers (> few hundred km²), cross-border check, live-ish context | V-web |
| GloFAS v5 | Copernicus EMS | 3 arcmin (0.05°), LISFLOOD v5.0.0; 5,378 calibration stations in 119 countries; 1,486 reservoirs (static, as of early 2026) | daily discharge, soil wetness, SWE, runoff; thresholds with a non-stationarity adjustment from v5 | reanalysis 1980-2025; pre-operational from 12 Nov 2026; v4.3 runs in parallel for a transition | EWDS | CEMS-FLOODS (UNVERIFIED for v5) | as v4; prefer once operational | V-web |
| EFAS v5 | Copernicus EMS | Europe, 1 arcmin (about 1.5 km) | 6-hourly discharge; thresholds 1.5-500 yr (Gumbel, L-moments; `flood_threshold_efas_v5_rl_*.nc`); upstream area and LDD files | from 1992; **real-time forecasts restricted to EFAS partners**, data older than 30 days open | EWDS with ECMWF account | CEMS-FLOODS (the JRC EFAS flood-hazard maps are CC BY 4.0) | Germany and Czechia: best open model resolution; consistency check, rivers ≳ 50-100 km² (UNVERIFIED) | V-web |
| GEOGloWS v2 | GEO / ECMWF / BYU | global, TDX-Hydro network, about 7 million reaches, 9-digit `river_id` | retrospective discharge hourly, daily, monthly, yearly; flow duration curves; **return periods** (`gumbel`, `logpearson3`); forecasts | from 1940 (ERA5); daily forecasts | anonymous S3 zarr `s3://geoglows-v2/retrospective/{hourly,daily,...,fdc,return-periods}.zarr`, model table `geoglows-v2.s3-us-west-2.amazonaws.com/tables/v2-model-table.parquet`, REST `https://geoglows.ecmwf.int/api/v2` | **CC BY 4.0** (AWS registry) | per-reach global fallback on a vector network; not calibrated to gauges | V-pkg, V-web |
| Open-Meteo Flood API | Open-Meteo (GloFAS data) | global, about 5 km | daily river discharge, ensemble stats | 1984 to 7 months ahead (GloFAS v4 by default) | `/v1/flood?latitude=..&longitude=..` (largest river within 5 km) | Open-Meteo CC BY 4.0 (UNVERIFIED for this endpoint) plus CEMS terms | simplest live context for big rivers; river-finder already uses Open-Meteo for rain | V-web |
| GRDC | Global Runoff Data Centre (BfG, under WMO) | about 10,000 stations (UNVERIFIED count) | daily and monthly discharge, station metadata | archive | Data Portal with identified access | **non-commercial; no redistribution to third parties or the public; derived statistics allowed with attribution**; open-policy subset released as GRDC-Caravan | gauge statistics where national data are closed; cannot republish series | V-web |
| Caravan v1.6 + extensions | Kratzert et al. | core about 6,800 basins (UNVERIFIED); with extensions 22,372 (1,589 duplicates) | daily streamflow (mm/d), ERA5-Land forcing, HydroATLAS attributes | to about 2022-2023 | Zenodo (CSV and netCDF separate since v1.6) | CC BY 4.0 (V-web for GRDC-Caravan and MultiMet; core UNVERIFIED) | training a flood/mean-flow regression; daily means only | V-web |
| GRDC-Caravan | GRDC and Caravan authors (2025), ESSD 17, 4613 | open-policy GRDC stations (UNVERIFIED count) | as Caravan | — | Zenodo DOI 10.5281/zenodo.15349031 (v0.6, May 2025) | CC BY 4.0 | as above | V-web |
| CAMELS family | various | US, GB, CL, BR, AUS (v2: 561), DE (1,582), CH, DK, IND, others; CZ announced (453) | daily streamflow, attributes | varies | Zenodo/PANGAEA | mostly CC BY 4.0 | per-country calibration | partly V-web |
| LamaH-CE | Klingler et al. (2021) | upper Danube to Bratislava (AT, Bavaria, parts of CZ, CH, IT, SI; UNVERIFIED) | daily and hourly discharge, gauge topology, attributes | 1981-2017 (UNVERIFIED) | Zenodo | CC BY 4.0 (UNVERIFIED) | hourly peaks for central Europe | UNVERIFIED |
| EStreams | Nascimento et al. (2024) | 17,130 catchments, 41 European countries, > 50 providers | streamflow indices and signatures; series via scripts per provider | to about 2022-2024 | Zenodo (v1.4, Nov 2025) + Python scripts | catalogue open; series under each provider's terms | find gauges and providers per country | V-web |
| GSIM | Do, Gudmundsson, Leonard, Westra (2018) | 30,959 stations (the paper also says > 35,000 series) | monthly, seasonal and yearly indices from daily data (floods, low flows, seasonality) | to about 2016 | PANGAEA DOI 10.1594/PANGAEA.887470 | PANGAEA lists **CC BY-SA 3.0** (article CC BY 4.0); share-alike would bind derived data (check) | quick look at gauge density; daily-based | V-web |
| HydroATLAS / RiverATLAS | Linke et al. (2019), WWF/McGill | global, 15 arc-second network | `dis_m3_pyr` natural mean annual discharge, `dis_m3_pmn`, `dis_m3_pmx` (annual minimum and maximum, from WaterGAP 2.2 long-term monthly means; not floods) | 1971-2000 | download, Earth Engine | CC BY 4.0 | mean-flow predictor or sanity check; not a flood index | V-web |
| Global Flood Database | Tellman et al. (2021), Cloud to Street | global, MODIS 250 m | flood extents of large events (2000-2018) | static | Earth Engine | UNVERIFIED | none for discharge; event context only | UNVERIFIED |
| GRADES / GRADES-hydroDL | Lin et al. (2019) and later | global, MERIT-Basins (about 2.9 million reaches; UNVERIFIED) | daily discharge reanalysis | 1979-2019 (UNVERIFIED) | download | UNVERIFIED | per-reach global alternative to GEOGloWS | UNVERIFIED |

Practical reading:

- For **creeks of 2-200 km²** none of the global products is good enough as the flood index; they are a
  check for big rivers and across borders.
- **EFAS v5 at 1 arcmin** is the best open model for Germany and Czechia; GloFAS v5 should replace v4 when
  operational; GEOGloWS is the only one already on a vector network with per-reach return periods.
- **Licences**: CEMS-FLOODS is permissive with a notice; GRDC forbids redistribution; GSIM may be
  share-alike; Caravan/CAMELS are CC BY 4.0.

## 5. Pilot countries

Details, dataset tables, per-state/Land tables and sources are in the country files. Summary:

| | Australia | Germany | Czechia |
|---|---|---|---|
| Per-reach flood layer | none (ARR RFFE answers one catchment at a time; about 0.5-1,000 km²; UNVERIFIED) | none national; Baden-Württemberg *Abfluss-BW* (UNVERIFIED); other Länder partial or on request | none open; ČHMÚ computes values for any profile on order, for a fee (UNVERIFIED) |
| Gauge flood statistics | from BoM WDO series (about 3,500 stations; V-web), HRS (467; V-web), CAMELS-AUS v2 (561; V-web); statistic in AEP | MHQ, HQ(T) per gauge on Länder pages and in the DGJ (UNVERIFIED in detail); **MHQ = NZ MAF definition** | N-year floods Q1-Q100, M-day flows, Qa per gauge (UNVERIFIED in detail) |
| Large-sample open data | CAMELS-AUS v2, Caravan | CAMELS-DE (1,582, CC BY 4.0; V-web), LamaH-CE (south), EStreams | CAMELS-CZ announced (453; no release found; V-web), LamaH-CE (Morava; UNVERIFIED), EStreams |
| National live API | **BoM KiWIS and SOS2** (`www.bom.gov.au/waterdata/services`; V-pkg); per-owner licences, mostly CC BY (V-web) | **PEGELONLINE** REST (federal waterways only; DL-DE Zero 2.0; V-pkg); 16 Länder backends, mostly undocumented (V-pkg) | ČHMÚ open data (CC BY 4.0; V-pkg; hydrology content UNVERIFIED); HPPS pages; Povodí pages (UNVERIFIED) |
| Live interval | states sub-hourly; WDO daily-ish (UNVERIFIED) | 1-60 min (V-pkg) | 10-60 min (UNVERIFIED) |
| Units paddlers use | gauge height (m); flows often ML/d in NSW | W in cm; Q in m³/s | cm; m³/s |
| Regulation | high (Snowy, Murray-Darling, Hydro Tasmania); release runs (Tully, Mitta Mitta, Thomson) | Alpine diversions (Isar, Lech, Iller, Inn); reservoirs in the uplands | high (Vltava cascade, Lipno, Slezská Harta); release runs (Moravice, Vltava below Lipno) |
| Recommended flood index | own regression on WDO peak maxima of unregulated gauges; RFFE as check; index = median (50 % AEP) and mean side by side | own national MHQ regression; Länder regionalisations and EFAS v5 as checks | own regression on ČHMÚ Q_N (MAF ≈ Q2 + 0.186 (Q5 − Q2)); ask ČHMÚ about bulk licensing |
| Main risk | skewed, intermittent floods; RFFE not bulk-usable | 16 inconsistent backends and licences | data on order are not open |

Per-state and per-Land detail:

- Australia: NSW (WaterNSW), Vic (DEECA WMIS), Qld (WMIP), Tas (NRE Tas, Hydro Tasmania), SA, WA, ACT,
  NT, with whitewater relevance, in [countries/australia](countries/australia/04-flow-floods.md#3-states-and-territories-gauge-owners-and-real-time-portals).
- Germany: all 16 Länder with the backend each uses (WISKI web public JSON in HE, NW, ST; Delft-FEWS PI
  REST in SL; JSON REST in RP; Azure API with a site key in NI; HTML/JS in BY, BW, SN, TH and the north),
  in [countries/germany](countries/germany/04-flow-floods.md#4-the-16-länder-portals-backends-and-relevance).
- Czechia: ČHMÚ and the five Povodí (Vltavy, Labe, Ohře, Odry, Moravy), in
  [countries/czechia](countries/czechia/04-flow-floods.md#4-povodí-state-enterprises-reservoirs-own-gauges).

## 6. Gotchas and traps

**Definitions**

1. **Mean vs median vs Q_T.** NZ MAF is the mean of annual peak maxima (Q2.33 under EV1). Germany's MHQ is
   the same; HQ2, Australia's 50 % AEP flood and GloFAS's 2-year threshold are medians; Czech Q1 is
   neither. Convert (section 3.2) and record what was done in a flag like `maf_flag`.
2. **Peaks vs daily means.** CAMELS, Caravan, GSIM, GRDC daily and the GloFAS/EFAS daily or 6-hourly
   outputs give daily-mean maxima; small catchments peak far above them. Fit a peak factor by area class
   from gauges with both, or use peak series only.
3. **Year definition.** Germany 1 Nov - 31 Oct; Australian agencies often July-June; NZ H&C calendar or
   water year (UNVERIFIED); half-year statistics in Germany.
4. **Period and non-stationarity.** Records differ in length; Australia's south-west and south-east have
   falling flows; GloFAS v4 thresholds assume stationarity, v5 adjusts.

**Joining and scaling**

5. **Network offsets** at braided beds, lakes and mouths (NZ L1). Refill along the network.
6. **Scaling with area.** Transfer specific values; scale floods with about `A^0.75` (specific `A^-0.25`)
   and mean flows about linearly in area; never across a big change in climate.
7. **Gauge catchment areas** from the operator can differ from ours; match with area ratio and distance
   (NZ: 800 m, ±50 %).
8. **Global grids** snap gauges to the wrong cell for small catchments; use their upstream-area files to
   check.

**Live data**

9. **Stage is not flow**: ratings change after floods; real-time Q is provisional and extrapolated in
   floods; some gauges publish stage only.
10. **Datums and units**: cm vs m; local gauge zero vs a national datum (NHN, AHD, Bpv); m+NN series in
    PEGELONLINE; ML/d in NSW; mm/d in Caravan. Gauge zeros move, so old guide ranges can be wrong.
11. **Time zones and DST**: MEZ/MESZ strings in BW, UTC in RLP and Saarland, several Australian zones with
    different DST, NZST/NZDT. Store UTC.
12. **Undocumented backends**: most Länder portals and the Czech and Povodí pages are web viewers. Cache,
    rate-limit, identify the client, expect changes; prefer official APIs (PEGELONLINE, BoM KiWIS, RLP,
    Saarland FEWS).
13. **Keys in web pages** (NLWKN): not ours to reuse without permission.
14. **Raw vs verified series** under different names (seen in NZ Hilltop); closed sites in lists;
    duplicate stations published by two operators.

**Licences**

15. **Per-owner licences** inside an aggregator (BoM WDO, LHP, EStreams, GRDC): the aggregator's licence
    is not the data's licence.
16. **Derived values**: GRDC forbids redistributing series but allows derived statistics with
    attribution; ČHMÚ data on order may forbid both (UNVERIFIED); share-alike (GSIM, if CC BY-SA) binds
    derived data.
17. **Attribution notices**: dl-de/by-2-0 needs source, licence and link plus a change note; CEMS-FLOODS
    needs its notice; CC BY needs the owner.

**Hydrology**

18. **Regulation and releases**: natural statistics overstate diverted reaches; release-driven runs need
    the operator's release data, not a flood statistic.
19. **Snowmelt regimes** (Alps, Snowy Mountains, Krkonoše): floods and runnable seasons follow melt, not
    rain; the live-rain layer misleads there.
20. **Intermittent rivers** (much of Australia): zero years break log fits; "% of days flowing" matters
    more than MAF.
21. **Cross-border catchments** (DE-AT, DE-CZ, CZ-PL, CZ-AT): statistics and live data stop at the border.

## 7. Open questions for the project owner

1. **Licences**: is a non-commercial source acceptable (as NZ's CC BY-NC is), or must new countries use
   open licences only? This decides GRDC, ČHMÚ data on order and some Länder data.
2. **Index statistic**: keep "mean annual flood" everywhere (with conversions), or switch to the median
   annual flood (Q2 / 50 % AEP), which is what most agencies publish and which is robust in skewed
   climates? Either way the model card must state it (model transfer axis).
3. **Source policy**: our own national regression (consistent across states and borders) vs official
   regionalisations where they exist (RFFE, Abfluss-BW, ČHMÚ)? Recommendation: own regression, official
   ones as validation.
4. **Contacting agencies**: may we write to ARR (RFFE batch), BoM (KiWIS use), LUBW, LfU Bayern, NLWKN,
   ČHMÚ and the Povodí about bulk data and reuse terms?
5. **Paid data**: is buying ČHMÚ hydrological data in scope, given that derived values might not be
   publishable?
6. **Live flow**: in scope for the pilots? It needs one adapter per operator (16 in Germany, about 8 in
   Australia, 6 in Czechia) and a licence check for each.
7. **Undocumented backends**: acceptable for a public site, or official APIs only?
8. **Release-driven runs** (Tully, Mitta Mitta, Thomson, Moravice, Vltava below Lipno): known runs or not?
9. **First regions**: Australia NSW/Tasmania; Germany Bayern/BW/Sachsen; Czechia whole country?
10. **Network**: allow the hosts listed in the country files (sections 7 or 8 there) for a verification
    pass of every UNVERIFIED item.

## 8. Sources

Accessed 2026-11-29 unless stated. "Search" means seen as a search result or snippet; "package" means
read in the client library source; "not opened" means cited from prior knowledge.

Repository (V-repo): `config/maf.toml`; `src/river_finder/maf.py`, `context.py`, `national.py`,
`reaches.py`, `nz1mmerge.py`, `scoring.py`, `reachtype.py`, `ml.py`, `xsec1m.py`, `webdata.py`;
`src/river_finder/web/core/credits.js`, `web/pages/map/60-detail.js`, `web/pages/map/85-gauges.js`;
`docs/data-sources.md`, `docs/audits/maf-outliers-2026-11.md`, `docs/PLAN.md`, `docs/nz1m-finish.md`,
`docs/rain-gauges.md`; `.beads/issues.jsonl` (`rf-xyk.6`, `rf-8x2`, `rf-70u.4`, `rf-aq6.14`, `rf-aq6.11`,
`rf-t26.14`, `rf-325`, `rf-lxa.4`, `rf-xyk.2`), `.beads/memories.jsonl`.

Packages (V-pkg), from <https://pypi.org/>: `wetterdienst` 0.203.0 (PEGELONLINE and ČHMÚ providers),
`lhpapi` 1.0.14 (16 Länder), `geoglows` 2.2.0 (S3 zarr products, return periods), `kiwis-pie` 0.10.5
(BoM KiWIS example), `bomwater` 0.0.8 (BoM SOS2), `camels-aus` 0.5 (PANGAEA 921850).

Global (search):

- GloFAS v4 reanalysis announcement: <https://global-flood.emergency.copernicus.eu/news/113-glofas-v34-release-and-glofas-v40-hydrological-reanalysis-dataset-announcement/>
- ECMWF news, GloFAS v4.0 reanalysis: <https://www.ecmwf.int/en/about/media-centre/news/2022/copernicus-emergency-management-service-releases-glofas-v40>
- GloFAS v4 reanalysis, EU data portal: <https://data.europa.eu/data/datasets/f96b7a19-0133-4105-a879-0536991ca9c5?locale=en>
- EWDS GloFAS historical: <https://ewds.climate.copernicus.eu/datasets/cems-glofas-historical>; STAC <https://ewds.climate.copernicus.eu/stac-browser/collections/cems-glofas-historical>; forecast <https://ewds.climate.copernicus.eu/datasets/cems-glofas-forecast>
- CEMS-FLOODS licence: <https://cds.climate.copernicus.eu/licences/cems-floods>
- GloFAS/EFAS auxiliary data and thresholds (ECMWF CEMS wiki): <https://confluence.ecmwf.int/x/YgxHFg>, <https://confluence.ecmwf.int/x/dCvfFw>, <https://confluence.ecmwf.int/x/02KnKg>
- GloFAS v5 reanalysis release: <https://global-flood.emergency.copernicus.eu/news/252-the-new-copernicus-glofas-v50-hydrological-reanalysis-has-been-released/>; v5 wiki pages <https://confluence.ecmwf.int/x/lHj2Kw>, <https://confluence.ecmwf.int/x/MBUlKQ>
- EFAS data access: <https://european-flood.emergency.copernicus.eu/en/node/260>; EFAS v5 reanalysis <https://data.jrc.ec.europa.eu/dataset/76b4b9de-a5c6-4344-8d88-c4bed7752ce3>; EFAS v5 overview <https://european-flood.emergency.copernicus.eu/sites/default/files/AM/AM2023/EFASv5_AllYouNeedToKnow_18thEFASAM.pdf>; EWDS EFAS reforecast <https://ewds.climate.copernicus.eu/datasets/efas-reforecast>
- JRC EFAS flood hazard copyright (CC BY 4.0): <https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/CEMS-EFAS/flood_hazard/copyright.txt>
- Open-Meteo Flood API: <https://open-meteo.com/en/docs/flood-api>
- GEOGloWS v2 on AWS: <https://registry.opendata.aws/geoglows-v2>; documentation <https://geoglows.ecmwf.int/documentation>
- GRDC data portal: <https://grdc.bafg.de/data/data_portal/>; GRDC-Caravan <https://essd.copernicus.org/articles/17/4613/2025/>, <https://zenodo.org/records/15349031>
- Caravan v1.6: <https://zenodo.org/records/15529786>; Caravan MultiMet <https://arxiv.org/pdf/2411.09459>
- CAMELS-DE: <https://essd.copernicus.org/articles/16/5625/2024/>, <https://zenodo.org/records/13837553>
- CAMELS-AUS v2: <https://essd.copernicus.org/articles/17/4079/2025/>
- CAMELS-CZ abstracts: <https://meetingorganizer.copernicus.org/EGU26/EGU26-5442.html>, <https://meetingorganizer.copernicus.org/EGU24/EGU24-3872.html>
- EStreams: <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11322309/>, <https://zenodo.org/records/15756335/latest>
- GSIM: <https://essd.copernicus.org/articles/10/787/2018/>, <https://essd.copernicus.org/articles/10/765/2018/>, <https://doi.pangaea.de/10.1594/PANGAEA.887470>
- HydroATLAS in Earth Engine: <https://developers.google.com/earth-engine/datasets/catalog/WWF_HydroATLAS_v1_Basins_level12>

Country sources: section 8 or 9 of each country file.

Not opened (UNVERIFIED items): LamaH-CE, Global Flood Database, GRADES, ARR RFFE, the state, Länder,
ČHMÚ and Povodí portals named in the country files.
