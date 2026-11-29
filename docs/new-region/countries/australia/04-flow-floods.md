# Australia: flow gauges and flood statistics (axis 04)

Researched 2026-11-29 for porting river-finder. Main axis report:
[`../../04-flow-floods.md`](../../04-flow-floods.md). NZ reference:
[`../new-zealand/04-flow-floods.md`](../new-zealand/04-flow-floods.md).

**How far this was verified.** No Australian host could be reached from this session: Bash and
WebFetch were refused for every host outside the `river-finder` environment's NZ allowlist, and the
shared web-search budget ran out early in the research. Facts are marked:

- **V-web**: confirmed by a provider page or paper in a web search on 2026-11-29.
- **V-pkg**: confirmed in the source code of a current client library from PyPI (downloaded
  2026-11-29: `kiwis-pie` 0.10.5, `bomwater` 0.0.8, `camels-aus` 0.5).
- **UNVERIFIED**: from prior knowledge. Check it against the live site before use.

## 1. Recommendation

| Need | Recommended source | Why | Fallback |
|---|---|---|---|
| Per-reach flood index | **Our own regional regression** (H&C style) fitted to gauged annual maxima from BoM Water Data Online (WDO), restricted to unregulated catchments (Hydrologic Reference Stations, CAMELS-AUS v2), with national predictors (area, BoM IFD design rainfall, mean annual rainfall, slope). Cross-check it against the ARR **RFFE** model at its gauged catchments, and cap it at the national gauge envelope as in NZ. | No per-reach national flood layer exists (there is no equivalent of NIWA's H&C REC1 layer). RFFE is the official method, but it is a web tool for single catchments (UNVERIFIED: no bulk download or batch API is known) and is limited to about 0.5-1,000 km² (UNVERIFIED). A regression on our own network covers every reach. | RFFE quantiles for chosen catchments, by hand; GloFAS/GEOGloWS return periods on rivers over about 1,000 km² only |
| Flood statistic | Use the **50 % AEP flood (median annual maximum)** as the index, and also compute the mean annual flood for comparison with NZ | Australian annual maxima are far more skewed than NZ's. The mean is pulled up by rare floods, and many arid-zone years have no flood at all. ARR works in AEP, not in mean annual flood. | Mean annual flood from LP3 parameters where RFFE gives them (UNVERIFIED) |
| Gauge layer and metadata | BoM WDO station list through the **KiWIS** API (`getStationList`, `getTimeseriesList`) | One national API for about 3,500 river stations (V-web), with coordinates, owner and time-series names (V-pkg) | State portals |
| Live flow | BoM WDO KiWIS for recent values; **state real-time portals** where latency matters (WaterNSW, Vic WMIS, Qld WMIP, Tasmania); BoM flood-warning river heights for stage where no discharge is published | WDO aggregates the state data with a delay (UNVERIFIED: typically daily). The states publish sub-hourly. | Open-Meteo flood API (GloFAS, daily, big rivers only) |

## 2. National datasets

| Name | Provider | URL | Coverage | Variables | Time res. / latency | Access / API | Licence + attribution | Dates | Verified |
|---|---|---|---|---|---|---|---|---|---|
| Water Data Online (WDO) | Bureau of Meteorology (BoM), data from state agencies and other owners under the Water Regulations 2008 | `https://www.bom.gov.au/waterdata/` | About 3,500 stations measuring watercourse level and discharge (V-web) | Water Course Level (m), Water Course Discharge (m³/s), storage, rainfall, quality | As stored (continuous) and daily means; refreshed as owners deliver (UNVERIFIED: daily) | Web download; **KiWIS** REST `http://www.bom.gov.au/waterdata/services?service=kisters&type=queryServices&datasource=0&request=getStationList&format=json` (V-pkg; `datasource=0` UNVERIFIED); **SOS2** KVP and SOAP at `.../waterdata/services?service=SOS&version=2.0&request=...` (V-pkg) | Portal page: "Creative Commons Attribution Australia Licence"; data.gov.au lists CC BY 3.0 AU. Each owner's own licence applies to its data ("Copyright" tab); BoM recommends CC BY 4.0 to owners (V-web). Attribute the owner and BoM. | Records from the 1800s to now | V-web, V-pkg |
| WDO time-series names | BoM | as above | — | e.g. `DMQaQc.Merged.DailyMean.24HR` (daily mean, quality-coded, merged) (V-pkg); continuous series such as `DMQaQc.Merged.AsStored.1` (UNVERIFIED) | — | `getTimeseriesList` then `getTimeseriesValues` (V-pkg) | as above | — | V-pkg |
| Hydrologic Reference Stations (HRS) | BoM | `https://www.bom.gov.au/water/hrs/` | 467 unregulated, long-record stations (V-web) | Daily, monthly, seasonal and annual streamflow, trends, flow duration curves (UNVERIFIED) | Static; HRS-2022 is the latest update (V-web) | Web download per station (V-web) | Per data owner; most CC BY (V-web) | to about 2022 | V-web |
| CAMELS-AUS v2 | Fowler, Zhang and Hou (2025), ESSD 17, 4079 | DOI `10.5281/zenodo.12575680` | 561 catchments (V-web) | Daily streamflow (from HRS-2022), forcing, catchment attributes | Static, to 2022 (V-web) | Zenodo download | Paper CC BY 4.0 (V-web); the data licence was not seen (UNVERIFIED: CC BY 4.0 expected) | 2025 | V-web |
| CAMELS-AUS v1 | Fowler et al. (2021) | PANGAEA dataset 921850 (V-pkg) | 222 catchments | as v2 | Static | Download | UNVERIFIED (CC BY 4.0 expected) | 2021 | V-pkg |
| Caravan (CAMELS-AUS part) | Kratzert et al. | Zenodo (v1.6, May 2025) | v1.6 takes CAMELS-AUS from v2: 561 basins, streamflow to 2022 (V-web) | Daily streamflow (mm/d), ERA5-Land forcing, HydroATLAS attributes | Static | Zenodo | CC BY 4.0 (UNVERIFIED for core Caravan) | 2025 | V-web |
| ARR Regional Flood Frequency Estimation (RFFE) model | Australian Rainfall and Runoff (ARR), Geoscience Australia / Engineers Australia | `https://rffe.arr-software.org/` | Ungauged catchments of about 0.5-1,000 km² (UNVERIFIED); humid coastal regions use a region-of-influence Bayesian GLS regression, arid and semi-arid regions a regional index method (UNVERIFIED) | Flood quantiles for 50, 20, 10, 5, 2 and 1 % AEP with 5 % and 95 % confidence limits (UNVERIFIED); inputs are outlet and centroid coordinates and area (UNVERIFIED) | Static model (RFFE 2016, ARR 2019 Book 3 Chapter 3; UNVERIFIED) | Web form, one catchment at a time; no published batch API (UNVERIFIED) | UNVERIFIED (ARR text is CC BY 4.0, © Commonwealth of Australia (Geoscience Australia), to be confirmed for the tool output) | 2016 model | UNVERIFIED |
| ARR Data Hub | ARR | `https://data.arr-software.org/` | National | IFD, losses, temporal patterns, pre-burst (for design floods); not RFFE | Static | Web and URL queries (UNVERIFIED) | UNVERIFIED | — | UNVERIFIED |
| BoM design rainfall IFD (2016) | BoM | `https://www.bom.gov.au/water/designRainfalls/` | National grid | Rainfall intensity by duration and AEP (a predictor for a flood regression; rainfall axis) | Static | Web and grids (UNVERIFIED) | UNVERIFIED | 2016 | UNVERIFIED |
| BoM 7-day streamflow forecasts | BoM | `https://www.bom.gov.au/water/7daystreamflow/` | Forecast locations (UNVERIFIED: a few hundred) | Daily flow forecasts, ensemble | Daily | Web | CC BY 4.0 (V-web) | — | V-web |
| BoM flood warning river heights | BoM | state flood-warning pages on `bom.gov.au` (UNVERIFIED paths, the site was rebuilt in 2025) | Flood warning network | River height (stage), not discharge | About hourly (UNVERIFIED) | Web pages; automated retrieval of bom.gov.au pages may be restricted (UNVERIFIED) | BoM copyright (UNVERIFIED) | — | UNVERIFIED |
| Australian Water Outlook (AWRA-L) | BoM | `https://awo.bom.gov.au/` | National 5 km grid (UNVERIFIED) | Modelled runoff, soil moisture (mean-flow proxy) | Daily | Web and downloads (UNVERIFIED) | UNVERIFIED (CC BY 4.0 expected) | — | UNVERIFIED |

## 3. States and territories (gauge owners and real-time portals)

All rows UNVERIFIED unless marked: these hosts were not reachable from the session. Most of these
agencies also deliver their data to BoM WDO.

| State | Agency (owner) | Real-time portal | API | Licence (expected) | Whitewater relevance (examples) |
|---|---|---|---|---|---|
| NSW | WaterNSW (rivers), NSW DCCEEW | `https://realtimedata.waternsw.com.au/` | KISTERS-based; a WaterNSW developer API with registration and key is reported | CC BY 4.0 | High: Nymboida, Mann and Clarence tributaries, Shoalhaven, Macleay gorges, Snowy Mountains (Snowy Hydro regulates many rivers); flows often published in **ML/d** |
| Vic | DEECA (Water Measurement Information System, WMIS) | `https://data.water.vic.gov.au/` | Portal export; older Hydstra web services | CC BY 4.0 | Medium-high: Mitta Mitta (Dartmouth releases), Thomson (releases), Kiewa, Big River, upper Murray |
| Qld | Queensland Government water department (Water Monitoring Information Portal, WMIP) | `https://water-monitoring.information.qld.gov.au/` | Hydstra web services (JSON) | CC BY 4.0 | Medium: Tully (Koombooloomba Dam releases, commercial rafting), Barron (hydro), North Johnstone, Russell, Mulgrave |
| Tas | NRE Tas (Water Information System of Tasmania); Hydro Tasmania | NRE Tas water portal; Hydro Tasmania lake levels and river flows pages | Portal export | NRE Tas CC BY; Hydro Tasmania terms unknown | High: Franklin, Collingwood, Picton, Huon, Forth, Mersey and Leven; much of the west is regulated by Hydro Tasmania (Gordon, Pieman, King, Derwent, Mersey-Forth) |
| SA | DEW (Water Data SA) | `https://water.data.sa.gov.au/` | Aquarius WebPortal export | CC BY 4.0 | Low |
| WA | DWER (Water Information Reporting) | `https://wir.water.wa.gov.au/` | Portal export | CC BY 4.0 | Low (south-west creeks) |
| ACT | ACT Government (EPSDD), Icon Water | via BoM WDO (station 410730 Cotter R. at Gingera is an example in the KiWIS listing; V-pkg) | via WDO | CC BY | Low-medium: Cotter, Murrumbidgee |
| NT | NT Government (water data portal) | Aquarius portal | export | CC BY | Low |

## 4. Flood statistics: what exists and how it maps to river-finder

- **No per-reach national product.** NZ has H&C on every REC1 reach. Australia has a method (RFFE)
  that answers one catchment at a time from its outlet, centroid and area (UNVERIFIED).
- **RFFE scope** (UNVERIFIED, check ARR 2019 Book 3 Chapter 3): catchments of about 0.5-1,000 km²;
  not for catchments with large dams, urbanisation or other big changes; results come with wide
  confidence limits, and the tool warns when a catchment's shape or location is unlike its donor
  catchments. Most whitewater creeks fall inside the size range; big rivers do not.
- **Bulk use.** Running the web form for about 500,000 reaches is not acceptable without the ARR team's
  agreement. Options: (a) reimplement the published RFFE regression equations and parameters
  (UNVERIFIED that the parameters are published in enough detail); (b) ask ARR for a batch service;
  (c) query RFFE only at a sample of reaches (for example the gauges and a few thousand ungauged
  outlets) to check our own regression.
- **AEP vs mean.** RFFE gives quantiles at AEPs. The 50 % AEP flood is the median annual maximum (about
  the 2-year flood). NZ MAF is the mean of annual maxima (about the 2.33-year flood under EV1). In skewed
  Australian series the mean can be much larger than the median (UNVERIFIED for the size of the gap; it
  varies by region). From two quantiles under EV1: `MAF ≈ Q2 + 0.112 · (Q10 − Q2)`; this is only a
  first guess for skewed series.
- **Own regression inputs** (all national): gauge annual maxima from WDO continuous series
  (instantaneous peaks; check that the series is not a daily mean), catchment area from our network,
  design rainfall (IFD, rainfall axis), mean annual rainfall, slope, forest share. Restrict calibration to
  unregulated gauges (HRS 467, CAMELS-AUS 561) and flag regulated reaches (dams/hydro axis).
- **Flow duration and low flow.** HRS and CAMELS-AUS give daily series, from which flow duration curves
  and zero-flow shares follow. These matter more in Australia than in NZ: many rivers are intermittent,
  so "how often is it running" is part of runnability.

## 5. Gotchas

1. **Units**: WaterNSW and some states publish discharge in **ML/d** (1 m³/s = 86.4 ML/d); BoM WDO in
   m³/s (V-web via the `bomWater` docs). Gauge heights are in metres above a local gauge zero, sometimes
   in m AHD.
2. **Regulation**: the Snowy Mountains Scheme, the Murray-Darling storages and Hydro Tasmania regulate
   many of the best-known whitewater rivers. Natural flood statistics overstate diverted reaches, and
   some runs exist only because of dam releases (Tully, Mitta Mitta, Thomson). Coordinate with the
   dams/hydro axis.
3. **Skew and zero years**: annual maxima with zero-flow years break log transforms; RFFE treats arid
   regions differently (UNVERIFIED).
4. **Non-stationarity**: streamflow fell in south-west WA and south-east Australia since the 1970s and
   during the Millennium Drought; HRS reports trends (UNVERIFIED for the exact stations). Bushfires change
   runoff for years. Pick record periods on purpose.
5. **Water year**: Australian analyses often use a water year (for example July-June) instead of the
   calendar year (UNVERIFIED per agency). Record which one each statistic uses.
6. **Time zones**: AEST/AEDT, ACST/ACDT, AWST; Queensland has no daylight saving, NSW, Victoria and
   Tasmania do. KiWIS returns UTC unless asked to keep the local zone (V-pkg: `keep_tz`).
7. **Per-owner licences**: WDO's portal licence is CC BY, but each series is under its owner's terms
   (V-web). Read the copyright tab for each owner before showing derived values.
8. **The BoM website was rebuilt in 2025** (UNVERIFIED): old page URLs may have moved, and automated
   scraping of bom.gov.au pages may be blocked. Use the documented KiWIS/SOS2 services, not the pages.
9. **Ratings**: discharge at high flows comes from extrapolated rating curves and is revised later;
   real-time values are provisional.
10. **Global models**: GloFAS (0.05°) and GEOGloWS do not resolve creeks under a few hundred km², and
    their skill in the arid interior is poor (UNVERIFIED in detail).

## 6. Gaps and fallbacks

| Gap | Fallback |
|---|---|
| No per-reach flood layer | Own regression; RFFE at sample points; GloFAS/GEOGloWS return periods on big rivers |
| RFFE limited to about 1,000 km² | Gauge-based statistics on big rivers (they are mostly gauged); GloFAS v4/v5 thresholds |
| Real-time discharge missing at some gauges | Stage only (BoM flood warning, state portals), shown without conversion |
| Paddler level ranges | Club and guide sources (known-runs axis); no national list known |

## 7. Open questions for the owner

1. May we contact the ARR team (RFFE batch access or parameter tables) and BoM (KiWIS use for a public
   site, owner licences)?
2. Index statistic for Australia: median (50 % AEP) or mean annual flood? This changes model transfer.
3. Should dam-release runs (Tully, Mitta Mitta, Thomson) count as known runs, given their flows are not
   natural?
4. Which state first? NSW and Tasmania have the most whitewater; Tasmania's west is heavily regulated.
5. Allow the hosts for a verification pass: `www.bom.gov.au`, `rffe.arr-software.org`,
   `data.arr-software.org`, `realtimedata.waternsw.com.au`, `data.water.vic.gov.au`,
   `water-monitoring.information.qld.gov.au`, `water.data.sa.gov.au`, `wir.water.wa.gov.au`,
   `zenodo.org`.

## 8. Sources (accessed 2026-11-29)

- BoM Water Data Online: <https://www.bom.gov.au/waterdata/> (search snippet: CC BY Australia licence)
- BoM WDO metadata record: <http://www.bom.gov.au/metadata/catalogue/19115/ANZCW0503900339> (about 3,500
  stations; owner licences under the Copyright tab)
- BoM water data licensing: <https://www.bom.gov.au/node/1002419> (recommends CC BY 4.0 to owners)
- data.gov.au, Water Data Online: <https://data.gov.au/data/dataset/water-data-online> (CC BY 3.0 AU)
- Digital Atlas of Australia, monitoring sites (SOS2 web services):
  <https://digital.atlas.gov.au/datasets/monitoring-sites-rainfall/about>
- BoM Hydrologic Reference Stations: <https://www.bom.gov.au/water/hrs/about.shtml>,
  <https://www.bom.gov.au/water/hrs/update_2020.shtml> (467 stations),
  <https://www.bom.gov.au/water/hrs/copyright.shtml>, <https://www.bom.gov.au/water/hrs/faq.shtml>
- BoM 7-day streamflow forecasts: <https://www.bom.gov.au/water/7daystreamflow/index.shtml>
- BoM Water Data Hub (markets, not gauges): <https://www.bom.gov.au/news-and-media/delivering-new-systems-and-standards-for-water-markets>
- Fowler, Zhang and Hou (2025) CAMELS-AUS v2, ESSD 17, 4079-4095: <https://essd.copernicus.org/articles/17/4079/2025/>
- Caravan v1.6: <https://zenodo.org/records/15529786>
- PyPI client sources: `kiwis-pie` 0.10.5 (BoM KiWIS example, `DMQaQc.Merged.DailyMean.24HR`, station
  410730), `bomwater` 0.0.8 (SOS2 endpoints), `camels-aus` 0.5 (PANGAEA 921850): <https://pypi.org/>
- `bomWater` R package docs: <https://www.rdocumentation.org/packages/bomWater/versions/0.4.1/topics/get_station_list>
- Not opened (UNVERIFIED, from prior knowledge): <https://rffe.arr-software.org/>,
  <https://arr.ga.gov.au/>, <https://data.arr-software.org/>, the state portals in section 3.
