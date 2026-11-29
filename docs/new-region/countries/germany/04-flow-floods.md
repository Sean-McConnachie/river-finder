# Germany: flow gauges and flood statistics (axis 04)

Researched 2026-11-29 for porting river-finder. Main axis report:
[`../../04-flow-floods.md`](../../04-flow-floods.md). NZ reference:
[`../new-zealand/04-flow-floods.md`](../new-zealand/04-flow-floods.md).

**How far this was verified.** No German host could be reached from this session: Bash and WebFetch
were refused outside the `river-finder` environment's NZ allowlist, and the shared web-search budget ran
out early. Facts are marked:

- **V-pkg**: confirmed in the source of a current client library from PyPI, downloaded 2026-11-29:
  `wetterdienst` 0.203.0 (PEGELONLINE provider, comments dated 2026-10-22 and 2026-11-02) and `lhpapi`
  1.0.14 (one module per Land for the 16 state flood centres).
- **V-web**: confirmed by a provider page or paper in a web search on 2026-11-29.
- **UNVERIFIED**: from prior knowledge; check before use.

## 1. Recommendation

| Need | Recommended source | Why | Fallback |
|---|---|---|---|
| Per-reach flood index | **Our own national regression of MHQ** (mean of annual maximum peak flows) on gauge statistics from the Länder, with catchment area, design rainfall (DWD KOSTRA; rainfall axis), mean annual precipitation, slope and soils as predictors; validate it against the regionalisations that exist (for example Baden-Württemberg's *Abfluss-BW*; UNVERIFIED) and against EFAS v5 thresholds; cap it at the gauge envelope | There is no national per-reach flood layer. MHQ has the **same definition as NZ MAF** (mean of annual maxima), and every Land publishes MHQ and HQ(T) at its gauges (UNVERIFIED in detail). Länder regionalisations differ in method, coverage and licence. | Länder regionalisations where they exist; EFAS v5 (1 arcmin) return-period thresholds on rivers of about 100 km² or more |
| Calibration series | CAMELS-DE (1,582 gauges, daily, 1951-2020, CC BY 4.0; V-web) for mean flow, flow duration and low flow | Open, national, documented | EStreams, GRDC (restricted), Länder downloads |
| Gauge layer | Länder station lists (per backend, section 4) plus PEGELONLINE for the federal waterways | Each Land runs its own portal | LHP overview (`hochwasserzentralen.de`) |
| Live flow | **Länder portals** (16 different backends, section 4) for the small rivers; **PEGELONLINE** (official REST API, DL-DE Zero 2.0) for federal waterways | Whitewater is on Länder rivers; PEGELONLINE covers the big navigable ones | Open-Meteo flood API (GloFAS, daily, big rivers) |

Länder to start with, for whitewater: Bayern (Alps, Bavarian Forest), Baden-Württemberg (Black Forest),
Sachsen (Erzgebirge), Thüringen (Thuringian Forest), Sachsen-Anhalt and Niedersachsen (Harz), Nordrhein-
Westfalen, Rheinland-Pfalz, Hessen and Saarland (low mountain ranges). Berlin, Brandenburg, Hamburg,
Bremen, Mecklenburg-Vorpommern and Schleswig-Holstein matter little.

## 2. National datasets

| Name | Provider | URL | Coverage | Variables | Time res. / latency | Access / API | Licence + attribution | Dates | Verified |
|---|---|---|---|---|---|---|---|---|---|
| PEGELONLINE | Wasserstraßen- und Schifffahrtsverwaltung des Bundes (WSV); ITZBund | `https://pegelonline.wsv.de/webservices/rest-api/v2/` | Federal waterways (Rhine, Elbe, Danube, Main, Neckar, Mosel, Weser, Ems, Oder and canals; one gauge in NL) | `W` stage (cm; 67 series in m+NN, 2 in m+PNP), `Q` discharge (m³/s) at some stations, water temperature, conductivity, waves, etc.; characteristic levels (MNW, MW, MHW, HSW, ...: 1,734 values at 429 gauges on 2026-11-02) | Intervals of 1, 5, 10, 15 or 60 min; near real time; history up to about 30 days | REST JSON, no key: `stations.json?includeTimeseries=true&includeCharacteristicValues=true`; `stations/{id}/{W|Q}/measurements.json` | **DL-DE Zero 2.0** (`https://www.govdata.de/dl-de/zero-2-0`); copyright "© Wasserstraßen- und Schifffahrtsverwaltung des Bundes (WSV), Pegelonline" | live | V-pkg (wetterdienst); 30-day history V-web |
| Länderübergreifendes Hochwasserportal (LHP) | the 16 Länder flood centres | `https://www.hochwasserzentralen.de/` | All Länder: overview of gauges, warning stages, links to each Land's portal | W, Q (where published), Meldestufe | near real time | Web portal; each Land's own backend serves the data (section 4) | each Land's terms | live | V-pkg (lhpapi) |
| CAMELS-DE v1.0.0 | Loritz et al. (2024), ESSD 16, 5625 | DOI `10.5281/zenodo.13837553` | 1,582 gauges from 13 Länder (not Berlin, Bremen, Hamburg) | Daily discharge and water level, forcing, catchment attributes | Daily, 1951-2020 | Zenodo | **CC BY 4.0**; state agencies' disclaimer: for water-law purposes use the latest series from the Land | 2024 | V-web |
| Caravan (CAMELS-DE extension) | Kratzert et al. | Zenodo | CAMELS-DE basins in Caravan format (UNVERIFIED that the extension is bundled) | Daily streamflow (mm/d), ERA5-Land, HydroATLAS attributes | Daily | Zenodo | CC BY 4.0 | 2025 | V-web (CAMELS-DE "part of the Caravan project") |
| LamaH-CE | Klingler et al. (2021) | Zenodo (UNVERIFIED DOI) | Upper Danube to Bratislava: Bavaria, BW (Danube part), Austria, parts of CZ and others (UNVERIFIED) | Daily and **hourly** discharge, attributes, gauge connectivity | 1981-2017 (UNVERIFIED) | Zenodo | CC BY 4.0 (UNVERIFIED) | 2021 | partly V-web |
| EStreams | Nascimento et al. (2024), Sci. Data | Zenodo (v1.4 Nov 2025 seen) | 17,130 European catchments, 41 countries; NRW's 270 catchments updated in a later release | Streamflow signatures and indices, attributes; series via scripts to each provider | Static | Zenodo + Python scripts | per provider (series not redistributed) | 2024-2025 | V-web |
| Deutsches Gewässerkundliches Jahrbuch (DGJ) | Länder (by river basin) | Länder sites | Gauges | *Hauptwerte*: NQ, MNQ, MQ, MHQ, HQ, by hydrological year (1 Nov - 31 Oct) and half-years | Annual | PDF / portals | per Land | — | UNVERIFIED |
| EFAS v5 reanalysis and thresholds | Copernicus EMS (JRC, ECMWF) | `https://ewds.climate.copernicus.eu/` | Europe, 1 arcmin (about 1.5 km) | 6-hourly discharge from 1992; return-period thresholds 1.5-500 yr (Gumbel, L-moments) | Archive older than 30 days is open; real time is partner-only | EWDS API, ECMWF account | CEMS-FLOODS licence (attribution notice) | 2023-2024 | V-web |
| BfG (GRDC host, Hydrologischer Atlas) | Bundesanstalt für Gewässerkunde | `https://www.bafg.de/` | — | GRDC (restricted); Hydrologischer Atlas von Deutschland maps of mean runoff (UNVERIFIED) | — | — | GRDC: non-commercial, no redistribution (V-web) | — | partly V-web |

## 3. Flood statistics in Germany

- **Definitions** (UNVERIFIED in detail; DWA-M 552 and the DGJ conventions): MHQ is the mean of the
  annual maximum discharges (peaks where recorded) over a period; HQ(T) is the T-year flood from an
  extreme-value fit to the annual maxima; MQ the mean flow; MNQ the mean of annual minima. The
  hydrological year (*Abflussjahr*) runs from 1 November to 31 October, and many tables split winter
  (Nov-Apr) and summer (May-Oct). MHQ is directly comparable with NZ MAF; HQ2 is the median flood.
- **At gauges**: the Länder portals show MHQ and HQ(T) or flood-warning levels on gauge pages
  (UNVERIFIED per Land), and the DGJ tabulates *Hauptwerte*.
- **Regionalised (ungauged reaches)** — leads to confirm, all UNVERIFIED:
  - Baden-Württemberg: LUBW *Abfluss-BW*, regionalised MNQ, MQ and HQ2-HQ100 (and an extreme flood) along
    the river network, on the LUBW map and data service. The closest German analogue to NZ's H&C layer.
  - Sachsen (LfULG), Thüringen (TLUBN), Hessen (HLNUG), Rheinland-Pfalz (LfU) and Nordrhein-Westfalen
    (LANUV) have published regionalised flood values or tools for parts of their networks.
  - Bayern: HQ(T) at gauges; values for ungauged sites are given by the local water authority (WWA) on
    request.
  - No federal regionalisation is known.
- **Implication**: a single national regression on Länder gauge MHQ gives consistent values across Land
  borders (Länder methods differ), and the Länder regionalisations become the validation set.

## 4. The 16 Länder: portals, backends and relevance

Backends from `lhpapi` 1.0.14 (V-pkg; the code that the Home Assistant flood-portal integration uses).
Licences and historical portals are UNVERIFIED.

| Land | Real-time portal | Backend as used by lhpapi (V-pkg) | W | Q | Historical data (UNVERIFIED) | Licence (UNVERIFIED) | Whitewater |
|---|---|---|---|---|---|---|---|
| Bayern (BY) | `https://www.hnd.bayern.de/pegel` | HTML: `img` data attributes `data-wert` (W), `data-wert2` (Q), `data-ms` (warning stage), `data-datum`, `data-stoerung` | yes | yes | Gewässerkundlicher Dienst `https://www.gkd.bayern.de/` (CSV downloads, daily and 15 min) | CC BY 4.0 (LfU Bayern) | **High**: Isar, Loisach, Ammer, Lech, Iller, Saalach, Inn tributaries; Bavarian Forest (Ilz, Regen, Wolfsteiner Ohe) |
| Baden-Württemberg (BW) | `https://www.hvz.baden-wuerttemberg.de/` | JS file `js/hvz_peg_stmn.js` (one array per gauge: W, Q, units, MEZ/MESZ timestamps, warning thresholds) | yes | yes | LUBW data and map service (UDO) | dl-de/by-2-0 | **High**: Black Forest (Murg, Alb, Wutach, Bühlot and others) |
| Sachsen (SN) | `https://www.umwelt.sachsen.de/umwelt/infosysteme/hwims/portal/web/wasserstand-uebersicht` | HTML map pop-ups (Wasserstand, Durchfluss, Datum, alarm colour) | yes | yes | LfULG iDA portal | dl-de/by-2-0 | **High**: Erzgebirge (Zschopau, Flöha, Schwarzwasser, Weißeritz, Müglitz), Kirnitzsch |
| Thüringen (TH) | `https://hnz.thueringen.de/hw-portal/thueringen.html` | HTML table | yes | yes | TLUBN | dl-de/by-2-0 | Medium: Schwarza, Ilm, upper Werra tributaries |
| Sachsen-Anhalt (ST) | `https://hvz.lsaurl.de/` | KISTERS WISKI web public JSON (`.../KISTERS/data/internet/stations/stations.json`, `{station}/W/week.json`, `/Q/week.json`, `/W/alarmlevel.json`) | yes | yes | LHW data portal | dl-de/by-2-0 | Medium: Harz (Bode, Selke, Holtemme) |
| Niedersachsen (NI) | `https://www.pegelonline.nlwkn.niedersachsen.de/` | REST behind Azure API Management (`bis.azure-api.net/PegelonlinePublic/REST/stammdaten/...`) **with a subscription key** taken from the public site | yes | yes (unit per series) | NLWKN | dl-de/by-2-0 | Medium: Harz (Oker, Söse, Innerste, Sieber, Oder) |
| Nordrhein-Westfalen (NW) | `https://hochwasserportal.nrw/` | KISTERS WISKI web public JSON (`lanuv/data/internet/stations/stations.json`, `S/alarmlevel.json`, `S/week.json`) | yes | yes | ELWAS-WEB, HYGON, OpenGeodata.NRW | dl-de/zero-2-0 (NRW open data default) | Medium: Sauerland, Eifel (Rur), Bergisches Land |
| Hessen (HE) | `https://www.hlnug.de/static/pegel/wiskiweb3/` | KISTERS WISKI web public JSON (`data/internet/stations/stations.json`, `W/week.json`, `Q/week.json`, `W/alarmlevel.json`) | yes | yes | HLNUG | dl-de/by-2-0 | Low-medium: Rhön, Odenwald, Taunus creeks |
| Rheinland-Pfalz (RP) | `https://www.hochwasser.rlp.de/` | JSON REST `https://hochwasser.rlp.de/api/v1/config` (sites, rivers, thresholds) and `/api/v1/measurement-site/{number}` (`W`, `Q`: `xLast`, `yLast` in UTC) | yes | yes | Wasserportal RLP | dl-de/by-2-0 | Medium: Eifel, Hunsrück, Pfälzerwald |
| Saarland (SL) | `https://hmz.saarland.de/` | **Delft-FEWS PI REST** (`FewsWebServices/rest/fewspiservice/v1/locations?documentFormat=GEO_JSON&filterId=P.INTERN&showAttributes=true`, `.../timeseries?locationIds=...&documentFormat=PI_JSON`), warning levels as attributes `HW_MH_1..4` | yes | not read by lhpapi | HMZ | dl-de/by-2-0 | Low-medium |
| Berlin (BE) | `https://wasserportal.berlin.de/` | HTML + CSV export | yes | yes | Wasserportal | dl-de/zero | Low |
| Brandenburg (BB) | `https://pegelportal.brandenburg.de/` | HTML | yes | yes | LfU | dl-de/by-2-0 | Low |
| Mecklenburg-Vorpommern (MV) | `https://pegelportal-mv.de/` | HTML list | yes | yes | LUNG | — | Low |
| Schleswig-Holstein (SH) | `https://hsi-sh.de/` | HTML | yes | yes | LKN/LfU | — | Low |
| Hamburg (HH) | `https://www.wabiha.de/` | HTML | yes | — | — | — | Low |
| Bremen (HB) | PEGELONLINE + `geoportale.dp.dsecurecloud.de/pegelbremen` | PEGELONLINE REST and a JS file | yes | — | — | — | Low |

Notes:
- Only PEGELONLINE and the RLP and Saarland services look like designed public APIs. The others are the
  JSON behind web viewers (KISTERS WISKI web public: HE, NW, ST) or HTML/JS pages that change without
  notice. Expect breakage; cache, back off and identify the client.
- The Niedersachsen key in the public site is a credential of the site, not ours. Ask NLWKN for access
  terms before using it.
- Most Länder warning stages (*Meldestufen* 1-4) are defined on W (cm), not Q.

## 5. How paddlers use gauges in Germany

- Guides and the river database most used in central Europe (`rivermap.eu`, proprietary) give a gauge and
  a level range per section (minimum, good, high, maximum), usually in **cm of W**, sometimes in m³/s
  (UNVERIFIED in detail). The Deutscher Kanu-Verband guides (DKV-Gewässerführer) do the same.
- Some rivers are under regulations that tie paddling to a gauge (minimum or maximum level, closed
  seasons) (UNVERIFIED examples). This is the access/law axis, but the flow layer must show the gauge
  that the rule names.
- Many Alpine runs in Bavaria are on residual-flow reaches below diversions (*Ausleitungsstrecken*,
  *Restwasser*): flood flows pass, normal flows do not. Coordinate with the dams/hydro axis.

## 6. Gotchas

1. **Units and datums**: W in cm above the gauge zero (*Pegelnullpunkt*, PNP, in m above NHN);
   PEGELONLINE also has series in m+NN and m+PNP (V-pkg); characteristic levels in cm or m (V-pkg).
   Gauge zeros change; old level ranges in guides may refer to an old zero.
2. **HSW is a navigation level**, not a flood statistic (PEGELONLINE characteristic values).
3. **Real-time values are raw and unchecked** (*Rohdaten*); Q comes from rating curves (*W-Q-Beziehung*)
   and is extrapolated in floods.
4. **Time stamps**: BW strings carry MEZ/MESZ (V-pkg); RLP and Saarland give UTC (V-pkg). Normalise to
   UTC.
5. **Hydrological year** 1 Nov - 31 Oct (UNVERIFIED per Land); winter/summer half-year statistics.
6. **Peaks vs daily means**: CAMELS-DE and EStreams indices are from daily means; MHQ in the DGJ uses peaks
   where recorded (UNVERIFIED). Small catchments need peaks.
7. **Cross-border catchments**: Inn, Salzach and Danube (Austria: eHYD), Elbe and Eger/Ohře (Czechia:
   ČHMÚ), Neisse and Oder (Poland), Rhine (Switzerland, France). Flood statistics and live data stop at the
   border; upstream areas need the neighbour's data.
8. **Licences differ by Land**: dl-de/by-2-0 needs attribution with the source name, the licence and a
   link, and a note that the data were changed; dl-de/zero-2-0 needs nothing; CC BY 4.0 in Bayern
   (UNVERIFIED). One attribution line per Land on the Info page.
9. **Regulated rivers**: the Isar (Walchensee diversion at Krün), Lech, Iller and Inn chains; many
   reservoirs in the Harz, Sauerland and Erzgebirge. Natural MHQ overstates diverted reaches.
10. **EFAS real time is partner-only**; only the archive (older than 30 days) is open (V-web).

## 7. Gaps and fallbacks

| Gap | Fallback |
|---|---|
| No national per-reach flood layer | Own regression; Länder regionalisations; EFAS v5 thresholds |
| Many Länder backends are undocumented | `lhpapi`-style adapters; ask each Land for an official interface |
| History beyond 30 days on PEGELONLINE | BfG/WSV on request (UNVERIFIED), GRDC (restricted) |
| Gauge catchment areas | Länder station metadata (UNVERIFIED per Land); CAMELS-DE attributes; our own network |

## 8. Open questions for the owner

1. Accept a national regression (consistent, our own) over the Länder regionalisations (official,
   inconsistent, licences vary)?
2. Live data from undocumented Länder backends: acceptable for a public site, or only from official APIs
   (PEGELONLINE, RLP, Saarland FEWS) until the Länder agree?
3. May we contact LUBW (Abfluss-BW bulk data and licence), LfU Bayern and NLWKN (API key terms)?
4. Which Länder first (Bayern, BW, Sachsen)?
5. Allow the hosts for a verification pass: `pegelonline.wsv.de`, `www.hochwasserzentralen.de`,
   `www.hnd.bayern.de`, `www.gkd.bayern.de`, `www.hvz.baden-wuerttemberg.de`,
   `udo.lubw.baden-wuerttemberg.de`, `www.umwelt.sachsen.de`, `hnz.thueringen.de`, `hvz.lsaurl.de`,
   `hochwasserportal.nrw`, `www.hlnug.de`, `hochwasser.rlp.de`, `hmz.saarland.de`, `zenodo.org`,
   `ewds.climate.copernicus.eu`.

## 9. Sources (accessed 2026-11-29)

- `wetterdienst` 0.203.0, `wetterdienst/provider/wsv/pegel/api.py` (endpoints, units, intervals,
  characteristic values, DL-DE Zero 2.0): <https://pypi.org/project/wetterdienst/>
- wetterdienst PEGELONLINE provider docs: <https://wetterdienst.readthedocs.io/en/latest/data/provider/wsv/pegel/index.html>
- PEGELONLINE web service overview: <https://pegelonline.wsv.de/webservice/ueberblick> (not opened)
- `lhpapi` 1.0.14 (one module per Land, endpoints listed in section 4): <https://pypi.org/project/lhpapi/>,
  <https://github.com/stephan192/lhpapi> (not opened)
- NLWKN web service manual: <https://www.pegelonline.nlwkn.niedersachsen.de/pdf/BenutzerhandbuchWebservicePegelonline.pdf> (not opened)
- Loritz et al. (2024) CAMELS-DE, ESSD 16, 5625: <https://essd.copernicus.org/articles/16/5625/2024/>;
  data <https://zenodo.org/records/13837553>, data description <https://zenodo.org/records/13837553/files/CAMELS_DE_Data_Description.pdf>
- Nascimento et al. (2024) EStreams, Sci. Data: <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11322309/>;
  Eawag note <https://www.eawag.ch/en/info/portal/news/news-detail/european-streamflow-data-and-where-to-find-it/>
- EFAS data access: <https://european-flood.emergency.copernicus.eu/en/node/260>; EFAS v5 reanalysis
  <https://data.jrc.ec.europa.eu/dataset/76b4b9de-a5c6-4344-8d88-c4bed7752ce3>; EFAS v5 overview
  <https://european-flood.emergency.copernicus.eu/sites/default/files/AM/AM2023/EFASv5_AllYouNeedToKnow_18thEFASAM.pdf>
- GRDC data portal: <https://grdc.bafg.de/data/data_portal/>
- Data licence Germany: <https://www.govdata.de/dl-de/zero-2-0>, <https://www.govdata.de/dl-de/by-2-0>
- Not opened (UNVERIFIED): LUBW Abfluss-BW, GKD Bayern, LfULG iDA, ELWAS-WEB, DWA-M 552.
