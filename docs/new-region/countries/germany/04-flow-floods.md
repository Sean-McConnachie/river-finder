# Germany: flow gauges and flood statistics (axis 04)

Researched 2026-11-29 for porting river-finder. Main axis report:
[`../../04-flow-floods.md`](../../04-flow-floods.md). NZ reference:
[`../new-zealand/04-flow-floods.md`](../new-zealand/04-flow-floods.md).

**How far this was verified.** In the first pass no German host could be reached from this session:
Bash and WebFetch were refused outside the `river-finder` environment's NZ allowlist, and the shared
web-search budget ran out early. A verification pass on 2026-11-29 (18:45-19:00 UTC) probed the hosts
directly, Bayern first (see the log at the end). Facts are marked:

- **[V 2026-11-29]**: probed directly in the verification pass (URL in the row or in section 9).
- **V-pkg**: confirmed in the source of a current client library from PyPI, downloaded 2026-11-29:
  `wetterdienst` 0.203.0 (PEGELONLINE provider, comments dated 2026-10-22 and 2026-11-02) and `lhpapi`
  1.0.14 (one module per Land for the 16 state flood centres).
- **V-web**: confirmed by a provider page or paper in a web search on 2026-11-29.
- **UNVERIFIED** (= [U]): from prior knowledge; check before use.

## 1. Recommendation

| Need | Recommended source | Why | Fallback |
|---|---|---|---|
| Per-reach flood index | **Our own national regression of MHQ** (mean of annual maximum peak flows) on gauge statistics from the Länder, with catchment area, design rainfall (DWD KOSTRA; rainfall axis), mean annual precipitation, slope and soils as predictors; validate it against the regionalisations that exist (**Abfluss-BW**: MHQ and HQ2-HQ10000 at 14,330 nodes, [V 2026-11-29]; Sachsen *Durchflusskennwerte*: MHQ and HQ(T), [V 2026-11-29]) and against EFAS v5 thresholds; cap it at the gauge envelope. **Bayern pilot**: train on the GKD *Hauptwerte* (MHQ per gauge, Abflussjahr, peaks) of about 614 discharge gauges ([V 2026-11-29]) | There is no national per-reach flood layer. MHQ has the **same definition as NZ MAF** (GKD: "Arithmetisches Mittel der höchsten Werte (HQ)", [V 2026-11-29]). Bayern publishes MHQ, HQ1-HQ100 and catchment area per gauge (sample 11/12 with MHQ, 12/12 with area, [V 2026-11-29]); BW publishes HQ2-HQ100 per gauge, not MHQ, in its HVZ data ([V 2026-11-29]). Länder regionalisations differ in method, coverage and licence. | Länder regionalisations where they exist (a BW pilot could take Abfluss-BW MHQ per node directly, like NZ H&C, if bulk access is agreed); EFAS v5 (1 arcmin) return-period thresholds on rivers of about 100 km² or more |
| Calibration series | CAMELS-DE (1,582 gauges, daily, 1951-2020, CC BY 4.0; latest **v1.1.0, 2025-08-07**, [V 2026-11-29]) for mean flow, flow duration and low flow; LamaH-CE (859 basins incl. the Bavarian Danube, **hourly**, CC BY 4.0, [V 2026-11-29]) for sub-daily peaks | Open, national, documented | EStreams, GRDC (restricted), Länder downloads (GKD: 15-min series, CC BY 4.0, [V 2026-11-29]) |
| Gauge layer | Länder station lists (per backend, section 4) plus PEGELONLINE for the federal waterways; LHP Public API for positions and flood class of 1,316 warning gauges ([V 2026-11-29]) | Each Land runs its own portal | LHP overview (`hochwasserzentralen.de`) |
| Live flow | **Länder portals** (16 different backends, section 4) for the small rivers; **PEGELONLINE** (official REST API, DL-DE Zero 2.0, [V 2026-11-29]) for federal waterways. Bayern: HND page, 803 gauges, 610 with Q, about 17 min old ([V 2026-11-29]), but its web terms allow private use only (section 4): **licence for republishing live Bayern values is open** | Whitewater is on Länder rivers; PEGELONLINE covers the big navigable ones | LHP Public API (CC BY 4.0, flood class only, no W or Q, [V 2026-11-29]); Open-Meteo flood API (GloFAS, daily, big rivers) |

Länder to start with, for whitewater: Bayern (Alps, Bavarian Forest), Baden-Württemberg (Black Forest),
Sachsen (Erzgebirge), Thüringen (Thuringian Forest), Sachsen-Anhalt and Niedersachsen (Harz), Nordrhein-
Westfalen, Rheinland-Pfalz, Hessen and Saarland (low mountain ranges). Berlin, Brandenburg, Hamburg,
Bremen, Mecklenburg-Vorpommern and Schleswig-Holstein matter little.

## 2. National datasets

| Name | Provider | URL | Coverage | Variables | Time res. / latency | Access / API | Licence + attribution | Dates | Verified |
|---|---|---|---|---|---|---|---|---|---|
| PEGELONLINE | Wasserstraßen- und Schifffahrtsverwaltung des Bundes (WSV); ITZBund | `https://pegelonline.wsv.de/webservices/rest-api/v2/` | Federal waterways (Rhine, Elbe, Danube, Main, Neckar, Mosel, Weser, Ems, Oder and canals; one gauge in NL); **788 stations, 96 with Q**; in Bayern the Danube (Ingolstadt-Passau) and the Main ([V 2026-11-29]) | `W` stage (cm; 67 series in m+NN, 2 in m+PNP), `Q` discharge (m³/s) at 96 stations, water temperature, conductivity, waves, etc.; characteristic levels **of W only** (MW, MNW, MHW, HHW, NNW, HSW, ...: 2,792 values at 562 stations on 2026-11-29, with their periods, e.g. MHW 2006-11-01 to 2015-10-31; no MHQ) ([V 2026-11-29]; was 1,734 values at 429 gauges on 2026-11-02, V-pkg) | Q every 15 min ([V 2026-11-29]); other intervals 1, 5, 10 or 60 min (V-pkg); last Q value 21 min old at 18:51 UTC; **history 31 days** (`start=P60D` returns from 2026-10-29) ([V 2026-11-29]) | REST JSON, no key, `Access-Control-Allow-Origin: *`, `Cache-Control: max-age=8`: `stations.json?includeTimeseries=true&includeCharacteristicValues=true` (1.3 MB); `stations/{uuid}/{W|Q}/measurements.json?start=P1D`; timestamps with offset (`+01:00`) ([V 2026-11-29]) | **DL-DE Zero 2.0** ("Dies geschieht auf der Grundlage der Lizenz DL-DE->Zero-2.0", terms of 21.05.2024, [V 2026-11-29]); copyright "© Wasserstraßen- und Schifffahrtsverwaltung des Bundes (WSV), Pegelonline" (V-pkg) | live | [V 2026-11-29] |
| Länderübergreifendes Hochwasserportal (LHP) | the 16 Länder flood centres | `https://www.hochwasserzentralen.de/`; **Public API** `https://api.hochwasserzentralen.de/public/v1/data/stations` and `/data/alerts` (OpenAPI `.../developers/docs/lhp-public-api_v1.20240123.yaml`) ([V 2026-11-29]) | All Länder: **1,316 warning gauges** (BY 243, BW 170, RP 144, HE 134, NW 118, SH 105, SN 104, NI 99, TH 54, ST 47, BB 36, SL 23, MV 17, HH 14, HB 6, BE 2) ([V 2026-11-29]) | Position, flood class (`lhpClass` -1..4), timestamp, link to the Land's gauge page; **"Messwerte wie Wasserstand oder Abfluss werden nicht bereitgestellt"** ([V 2026-11-29]) | updated every minute; `updated` 19:49:46+01:00 when read at 18:50 UTC ([V 2026-11-29]) | GeoJSON, JSON or XML; filter by Land; no key ([V 2026-11-29]) | **CC BY 4.0**; show "Datenquelle: www.hochwasserzentralen.de" as a link and "Stand: TT.MM.JJJJ hh:mm"; refresh at least every 10 min when republished; raw, unchecked data ([V 2026-11-29]). (corrected 2026-11-29: was "each Land's terms") | live | [V 2026-11-29] |
| CAMELS-DE | Loritz et al. (2024), ESSD 16, 5625 | v1.0.0 DOI `10.5281/zenodo.13837553`; **latest v1.1.0, record `zenodo.org/records/16755906`** (2025-08-07, 2.2 GB) ([V 2026-11-29]) | 1,582 gauges from 13 Länder (not Berlin, Bremen, Hamburg); LfU Bayern is a provider ([V 2026-11-29], data description) | Daily discharge and water level, forcing, catchment attributes incl. `area_metadata` from the Länder; signatures from daily values (Q95, `high_q_freq`, ...; no annual peaks) ([V 2026-11-29]) | Daily, 1951-2020 | Zenodo | **CC BY 4.0** ([V 2026-11-29]); state agencies' disclaimer: for water-law purposes use the latest series from the Land | 2024-2025 | [V 2026-11-29] |
| Caravan (CAMELS-DE extension) | Kratzert et al. | `10.5281/zenodo.13320514` | Caravan-DE: the CAMELS-DE basins plus **305 more gauges, 1,887 in all** ([V 2026-11-29], CAMELS-DE record) | Daily streamflow (mm/d), ERA5-Land, HydroATLAS attributes | Daily | Zenodo | CC BY 4.0 (UNVERIFIED: Caravan-DE record not opened) | 2025 | partly [V 2026-11-29] |
| LamaH-CE | Klingler et al. (2021), ESSD 13, 4529 | `10.5281/zenodo.5153305` ([V 2026-11-29]) | 859 gauged basins, Upper Danube to Bratislava: Bavaria, BW (Danube part), Austria, parts of CZ and others (coverage UNVERIFIED: description not read in full) | Daily and **hourly** runoff with quality flags, meteorology, attributes, gauge connectivity ([V 2026-11-29]) | most series over 35 years ([V 2026-11-29]); 1981-2017 (UNVERIFIED) | Zenodo; hourly + daily file 14.9 GB ([V 2026-11-29]) | **CC BY 4.0** ([V 2026-11-29]); note: *Extended LamaH-CE* (2025, `10.5281/zenodo.17119635`) is **CC BY-NC 4.0** ([V 2026-11-29]) | 2021 | [V 2026-11-29] |
| EStreams | Nascimento et al. (2024), Sci. Data | Zenodo (v1.4 Nov 2025 seen) | 17,130 European catchments, 41 countries; NRW's 270 catchments updated in a later release | Streamflow signatures and indices, attributes; series via scripts to each provider | Static | Zenodo + Python scripts | per provider (series not redistributed) | 2024-2025 | V-web |
| Deutsches Gewässerkundliches Jahrbuch (DGJ) | Länder (by river basin) and WSV | `https://www.dgj.de/` (LAWA portal: PDF yearbooks by basin, per-gauge DGJ pages, links to the Länder download portals, [V 2026-11-29]); Bayern per-gauge pages `https://files.gkd.bayern.de/pegel_jahrbuchseiten/Jahrbuchseiten_Q_<id>_<year>_<name>.pdf`, 1990-2021 ([V 2026-11-29]) | Gauges | *Hauptwerte*: NQ, MNQ, MQ, MHQ, HQ for winter, summer and Abflussjahr (1 Nov - 31 Oct), the year's HQ with its date ([V 2026-11-29], Bayern page) | Annual | PDF / portals | per Land | — | [V 2026-11-29] (Bayern) |
| EFAS v5 reanalysis and thresholds | Copernicus EMS (JRC, ECMWF) | `https://ewds.climate.copernicus.eu/` | Europe, 1 arcmin (about 1.5 km) | 6-hourly discharge from 1992; return-period thresholds 1.5-500 yr (Gumbel, L-moments) | Archive older than 30 days is open; real time is partner-only | EWDS API, ECMWF account | CEMS-FLOODS licence (attribution notice) | 2023-2024 | V-web (not probed: needs an account) |
| BfG (GRDC host, Hydrologischer Atlas) | Bundesanstalt für Gewässerkunde | `https://www.bafg.de/` | — | GRDC (restricted); Hydrologischer Atlas von Deutschland maps of mean runoff (UNVERIFIED) | — | — | GRDC: non-commercial, no redistribution (V-web) | — | partly V-web |

## 3. Flood statistics in Germany

- **Definitions** ([V 2026-11-29], GKD Bayern statistics pages): "HQ: Höchster Wert im angegebenen
  Zeitraum"; "MHQ: Arithmetisches Mittel der höchsten Werte (HQ) im angegebenen Zeitraum"; "MQ:
  Arithmetisches Mittel aller Tageswerte"; "MNQ: Arithmetisches Mittel der niedrigsten Tageswerte (NQ)".
  HQ and MHQ use all values (peaks), MNQ daily values. "Das hydrologische Winterhalbjahr geht vom 01.11.
  bis zum 30.04., das hydrologische Sommerhalbjahr vom 01.05. bis zum 31.10. und das Abflussjahr vom
  01.11. bis zum 31.10." HQ(T) are "Scheitelwerte, die im angegebenen Beobachtungszeitraum von T Jahren
  durchschnittlich einmal erreicht oder überschritten werden". Abfluss-BW fits its regionalisation to the
  annual peak series HQ(J) ("jährlich höchste Hochwasserabfluss-Scheitelwerte") per Abflussjahr
  ([V 2026-11-29]). DWA-M 552 not read (UNVERIFIED). MHQ is directly comparable with NZ MAF; HQ2 is the
  median flood.
- **At gauges**:
  - Bayern ([V 2026-11-29]): each GKD discharge gauge has a *Statistik* page with Hauptwerte (period
    per gauge, e.g. 1926-2021 at Garmisch/Loisach: MHQ 97.5 m³/s, winter 41.9, summer 95.4), HQ1, HQ2,
    HQ5, HQ10, HQ20, HQ50, HQ100, the five largest floods with dates, and links to the DGJ pages
    1990-2021; the master data page gives catchment area (*Einzugsgebiet*), ETRS89/UTM 32N
    coordinates, gauge zero in m NHN (DHHN2016), river km and operator (WWA). Sample of 12 gauges
    (every 51st of 614): 12/12 with area, 11/12 with MHQ, 9/12 with HQ100; periods from 2009-2021 to
    1924-2012; 4/12 under 50 km² (3.0 to 12.8 km²).
  - Baden-Württemberg ([V 2026-11-29]): the HVZ station data (`js/hvz_peg_stmn.js`) hold, per gauge,
    catchment area (309 of 333 gauges), HQ2, HQ5, HQ10, HQ20, HQ50, HQ100 (290 gauges, 39 of them under
    50 km²), MQ, MNQ, NQ; source "Regionalisierung (Stand: 12/2024)" for HQ (271 gauges). No MHQ.
  - Thüringen ([V 2026-11-29]): HNZ master data pages (68 gauges) give catchment area, HHQ and HQ2,
    HQ5, HQ10, HQ20, HQ25, HQ50, HQ100. No MHQ seen.
  - Sachsen: Jahrbuch pages ("Jahreslisten Durchflüsse ausgewählter Pegel") exist ([V 2026-11-29]);
    content per gauge not checked (UNVERIFIED).
  - Other Länder: UNVERIFIED (not probed in this pass).
- **Regionalised (ungauged reaches)**:
  - Baden-Württemberg ([V 2026-11-29]): **Abfluss-BW** in LUBW UDO
    (`https://udo.lubw.baden-wuerttemberg.de/projekte/p/bwabfl_start`, public, no login). HQ
    documentation of March 2025 (`bwabfl_250324_Doku_HQ.pdf`): update 2024 with series to October
    2022; MHQ, HQT for T = 2 to 10,000 a, HQExtrem and a climate factor; **14,330 regionalisation nodes**
    (8,276 basis, 4,684 collection, 921 special, 449 gauge catchments) of the *Gewässerkundliches
    Flächenverzeichnis*; fitted on 443 BW gauges (255 active, 188 closed) plus 45 third-party gauges;
    mean record about 46 years; gauge catchments from about 2 km² to several thousand km², about half
    under 125 km²; stationing on the AWGN network. MQ/MNQ documentation of March 2016. The closest German
    analogue to NZ's H&C layer. Bulk export (table download, WFS) not found (UNVERIFIED: UDO is a
    JavaScript application; no service URL in an opened source).
  - Sachsen ([V 2026-11-29]): web application *Durchflusskennwerte* (since 2018,
    `https://www.umwelt.sachsen.de/umwelt/infosysteme/mnqhq-regio/website/`): MNQ, MQ, HQ(T) and MHQ for
    ungauged cross-sections of the Saxon river register (2015); reaches below LTV dams and diversions are
    given only on request by e-mail. Licence and bulk access UNVERIFIED (application not opened).
  - Thüringen (TLUBN), Hessen (HLNUG), Rheinland-Pfalz (LfU) and Nordrhein-Westfalen (LANUV):
    regionalised values or tools for parts of their networks (UNVERIFIED: not probed).
  - Bayern: HQ(T) at gauges ([V 2026-11-29]); values for ungauged sites from the local water authority
    (WWA) on request (UNVERIFIED: no page found that says so).
  - No federal regionalisation is known.
- **Implication**: a single national regression on Länder gauge MHQ gives consistent values across Land
  borders (Länder methods differ), and the Länder regionalisations become the validation set. For the
  Bayern pilot, Abfluss-BW (west) and the Sachsen tool (north-east) are the nearest checks; BW gives HQ(T)
  rather than MHQ at its gauges, so convert with `Q2 + 0.112 · (Q10 − Q2)` (main report §3.2) or take
  MHQ from Abfluss-BW.

## 4. The 16 Länder: portals, backends and relevance

Backends from `lhpapi` 1.0.14 (V-pkg; the code that the Home Assistant flood-portal integration uses).
Bayern, Baden-Württemberg, Sachsen and Thüringen probed on 2026-11-29; the other licences and historical
portals are UNVERIFIED (not probed in this pass).

| Land | Real-time portal | Backend as used by lhpapi (V-pkg) | W | Q | Historical data | Licence | Whitewater |
|---|---|---|---|---|---|---|---|
| Bayern (BY) | `https://www.hnd.bayern.de/pegel` ([V 2026-11-29]) | HTML: `img` data attributes `data-wert` (W), `data-wert2` (Q), `data-ms` (warning stage), `data-datum` (local time, e.g. "29.11.2026, 19:30"), `data-stoerung` ([V 2026-11-29]); **803 gauges, 734 with W, 610 with Q**; values about 17 min old ([V 2026-11-29]) | yes | yes | Gewässerkundlicher Dienst `https://www.gkd.bayern.de/` ([V 2026-11-29]): **614 discharge gauges, 529 with download**; 15-min *Einzelwerte* or daily means, CSV in ISO 8859-1, "Datenbestand vom 01.11.1925" at Garmisch/Loisach; downloads through a download centre (terms checkbox, POST `.../downloadcenter/enqueue_download`, custom periods need an e-mail address, at most 5 years); **robots.txt disallows `/de/downloadcenter/enqueue_download`, `/de/downloadcenter/download` and `/webservices/`**; LfU: "Derzeit gibt es noch keine Public-API für eine maschinenlesbare Bereitstellung der Daten". The WAF rejects curl's default User-Agent; any named client works | **Download data CC BY 4.0**, credit "Datenquelle: Bayerisches Landesamt für Umwelt, www.lfu.bayern.de" ([V 2026-11-29], GKD Impressum). **Web pages** (incl. HND live values and the *Statistik* pages): "Texte, Bilder, Grafiken ... nur zum privaten und sonstigen eigenen Gebrauch", publication only with consent ([V 2026-11-29], GKD and HND Impressum) | **High**: Isar, Loisach, Ammer, Lech, Iller, Saalach, Inn tributaries; Bavarian Forest (Ilz, Regen, Wolfsteiner Ohe) |
| Baden-Württemberg (BW) | `https://www.hvz.baden-wuerttemberg.de/` ([V 2026-11-29]) | JS file `js/hvz_peg_stmn.js` (200 kB, **333 gauges**, one array per gauge; column map in `js/hvz_peg_var.js`: W, Q, units, MEZ/MESZ timestamps, coordinates, catchment area, warning thresholds, HQ2-HQ100, MQ, MNQ, operator) ([V 2026-11-29]); 253 with live Q; values about 6 min old ([V 2026-11-29]) | yes | yes | LUBW UDO with Abfluss-BW ([V 2026-11-29]; UIS terms: free download, credit "Grundlage: Daten aus dem Umweltinformationssystem (UIS) der LUBW Landesanstalt für Umwelt Baden-Württemberg") | **HVZ: "Alle auf dieser Internetseite veröffentlichten Beiträge, Abbildungen und Daten sind urheberrechtlich geschützt. Sie dürfen nur mit Zustimmung der LUBW ... zu öffentlichen Wiedergaben verwendet werden"** ([V 2026-11-29], HVZ Impressum). (corrected 2026-11-29: was dl-de/by-2-0) | **High**: Black Forest (Murg, Alb, Wutach, Bühlot and others) |
| Sachsen (SN) | `https://www.umwelt.sachsen.de/umwelt/infosysteme/hwims/portal/web/wasserstand-uebersicht` ([V 2026-11-29]) | HTML map pop-ups (Wasserstand, Durchfluss, Datum, alarm colour); **194 gauges** with pages `wasserstand-pegel-<id>` ([V 2026-11-29]) | yes | yes | HWIMS download (unchecked data up to 10 years, checked data from the following May/June): **"nur mit einem Nutzerkonto möglich"** (time-limited self-registration) ([V 2026-11-29]). (corrected 2026-11-29: was "LfULG iDA portal") | terms PDF not read (UNVERIFIED; was listed as dl-de/by-2-0) | **High**: Erzgebirge (Zschopau, Flöha, Schwarzwasser, Weißeritz, Müglitz), Kirnitzsch |
| Thüringen (TH) | `https://hnz.thueringen.de/hw-portal/thueringen.html` ([V 2026-11-29]) | HTML table; per gauge `pegel/<id>_stamm.html` (area, HHQ, HQ2-HQ100), `_wq.html`, `_wq_prognose.html` (forecast); **68 gauges** ([V 2026-11-29]) | yes | yes | TLUBN (UNVERIFIED) | **© HNZ: "Downloads und Kopien dieser Seite sind nur für den privaten, nicht kommerziellen Gebrauch gestattet"** ([V 2026-11-29], HNZ Impressum). (corrected 2026-11-29: was dl-de/by-2-0) | Medium: Schwarza, Ilm, upper Werra tributaries |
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
- Only PEGELONLINE, the LHP Public API ([V 2026-11-29]) and the RLP and Saarland services look like
  designed public APIs. The others are the JSON behind web viewers (KISTERS WISKI web public: HE, NW,
  ST) or HTML/JS pages that change without notice (BY, BW, SN, TH confirmed, [V 2026-11-29]). Expect
  breakage; cache, back off and identify the client.
- The licences of the four probed Länder are stricter than the first pass assumed: only Bayern's
  *download* data carry an open licence (CC BY 4.0); BW's HVZ and Thüringen's HNZ pages need consent for
  public reuse; Sachsen's download needs an account ([V 2026-11-29]).
- `https://www.pegelportal.de/` links the Länder download portals and PEGELONLINE ([V 2026-11-29]); it
  holds no data itself.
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
  *Restwasser*): flood flows pass, normal flows do not. Coordinate with the dams/hydro axis. GKD marks
  affected gauges: "Messwerte beeinflusst durch Kraftwerkssteuerung" (Garmisch/Loisach, [V 2026-11-29]),
  a ready flag for the regulated-reach mask (M8).

## 6. Gotchas

1. **Units and datums**: W in cm above the gauge zero (*Pegelnullpunkt*, PNP, in m above NHN; Bayern
   gives DHHN2016, [V 2026-11-29]); PEGELONLINE gives `gaugeZero` with `validFrom` ([V 2026-11-29]) and
   has series in m+NN and m+PNP (V-pkg); characteristic levels in cm or m (V-pkg). Gauge zeros change; old
   level ranges in guides may refer to an old zero. Bayern coordinates are ETRS89/UTM 32N; BW's JS holds
   Gauss-Krüger, UTM (zone-prefixed) and lat/lon ([V 2026-11-29]).
2. **HSW is a navigation level**, not a flood statistic (PEGELONLINE characteristic values); PEGELONLINE
   has no Q statistics at all ([V 2026-11-29]).
3. **Real-time values are raw and unchecked** (*Rohdaten*; GKD: "Rohdaten können Ausreißer bzw.
   fehlerhafte Werte enthalten", [V 2026-11-29]); Q comes from rating curves (*W-Q-Beziehung*) and is
   extrapolated in floods. HND flags some sensors ("Anlage in Testphase! ... Störung der Messung
   möglich!", [V 2026-11-29]).
4. **Time stamps**: Bayern HND and GKD show local time without a zone ("19:30 Uhr" in MEZ, [V 2026-11-29]);
   BW strings carry MEZ/MESZ ([V 2026-11-29]); PEGELONLINE and the LHP API give ISO times with `+01:00`
   ([V 2026-11-29]); RLP and Saarland give UTC (V-pkg). Normalise to UTC.
5. **Hydrological year** 1 Nov - 31 Oct with winter (Nov-Apr) and summer (May-Oct) half-years in Bayern
   and BW ([V 2026-11-29]); other Länder UNVERIFIED (assumed the same, DGJ convention).
6. **Peaks vs daily means**: CAMELS-DE and EStreams indices are from daily means ([V 2026-11-29] for
   CAMELS-DE); Bayern MHQ and HQ use all values (peaks) and Abfluss-BW uses annual peak series
   ([V 2026-11-29]). Small catchments need peaks; LamaH-CE has hourly series ([V 2026-11-29]).
7. **Cross-border catchments**: Inn, Salzach and Danube (Austria: eHYD), Elbe and Eger/Ohře (Czechia:
   ČHMÚ), Neisse and Oder (Poland), Rhine (Switzerland, France). Flood statistics and live data stop at the
   border; upstream areas need the neighbour's data. (BW's HVZ already carries 8 Swiss and 8 Bavarian
   border gauges with HQ2-HQ100, credited to BAFU, LfU, HND or the BW regionalisation, [V 2026-11-29].)
8. **Licences differ by Land, and by channel**: dl-de/by-2-0 needs attribution with the source name, the
   licence and a link, and a note that the data were changed; dl-de/zero-2-0 needs nothing; Bayern's GKD
   *download* data are CC BY 4.0 with the credit line above, but its web pages are private-use only; BW
   HVZ and Thüringen HNZ need consent; the LHP API is CC BY 4.0 ([V 2026-11-29]). One attribution line per
   Land on the Info page.
9. **Regulated rivers**: the Isar (Walchensee diversion at Krün), Lech, Iller and Inn chains; many
   reservoirs in the Harz, Sauerland and Erzgebirge. Natural MHQ overstates diverted reaches. Sachsen's
   regionalisation leaves out reaches below LTV dams ([V 2026-11-29]).
10. **EFAS real time is partner-only**; only the archive (older than 30 days) is open (V-web).
11. **Bot protection** (added 2026-11-29): the GKD WAF answers curl's default User-Agent with "Request
    Rejected"; a named client is served ([V 2026-11-29]). Identify the client; keep request rates low.

## 7. Gaps and fallbacks

| Gap | Fallback |
|---|---|
| No national per-reach flood layer | Own regression; Länder regionalisations (Abfluss-BW and Sachsen confirmed, [V 2026-11-29]); EFAS v5 thresholds |
| Many Länder backends are undocumented | `lhpapi`-style adapters; ask each Land for an official interface (LfU Bayern says a public API is planned, no date, [V 2026-11-29]) |
| History beyond 31 days on PEGELONLINE | BfG/WSV on request (UNVERIFIED), GRDC (restricted) |
| Gauge catchment areas | Bayern GKD master data, BW HVZ JS (309/333), Thüringen HNZ pages ([V 2026-11-29]); CAMELS-DE `area_metadata`; our own network |
| Bayern annual peak series (for our own fits, not just MHQ) | GKD 15-min download (CC BY 4.0, but robots.txt disallows the download endpoints for bots) or DGJ pages 1990-2021 per gauge ([V 2026-11-29]); ask LfU for a bulk export |

## 8. Open questions for the owner

1. Accept a national regression (consistent, our own) over the Länder regionalisations (official,
   inconsistent, licences vary)?
2. Live data from undocumented Länder backends: acceptable for a public site, or only from official APIs
   (PEGELONLINE, LHP, RLP, Saarland FEWS) until the Länder agree? (Bayern HND, BW HVZ and Thüringen HNZ
   terms forbid public reuse without consent, [V 2026-11-29].)
3. May we contact LUBW (Abfluss-BW bulk data; HVZ consent), LfU Bayern (bulk export of GKD Hauptwerte and
   peak series; reuse of HND live values) and NLWKN (API key terms)?
4. ~~Which Länder first (Bayern, BW, Sachsen)?~~ Bayern chosen.
5. ~~Allow the hosts for a verification pass.~~ Done 2026-11-29.
6. (new) May the training table read the GKD *Statistik* HTML pages (allowed by robots.txt; web-page
   terms say private use) for MHQ at about 614 gauges, or only data from the CC BY 4.0 download?
7. (new) Sachsen's download needs a self-registered account: create one (the owner, not an agent)?

## 9. Sources (accessed 2026-11-29)

- [V 2026-11-29] PEGELONLINE: `https://pegelonline.wsv.de/webservices/rest-api/v2/stations.json?includeTimeseries=true&includeCharacteristicValues=true`,
  `.../stations/616dd98e-816d-4e17-b8cd-57b163dbc8a2/Q/measurements.json?start=P1D` (Hofkirchen/Donau),
  overview <https://pegelonline.wsv.de/webservice/ueberblick>, terms <https://pegelonline.wsv.de/gast/nutzungsbedingungen>
- [V 2026-11-29] LHP: <https://www.hochwasserzentralen.de/developers/>, OpenAPI
  <https://www.hochwasserzentralen.de/developers/docs/lhp-public-api_v1.20240123.yaml>, API
  <https://api.hochwasserzentralen.de/public/v1/data/stations?format=json>; <https://www.pegelportal.de/>; <https://www.dgj.de/>
- [V 2026-11-29] Bayern: <https://www.hnd.bayern.de/pegel>, <https://www.hnd.bayern.de/impressum>,
  <https://www.gkd.bayern.de/de/fluesse/abfluss/tabellen>, gauge pages under
  <https://www.gkd.bayern.de/de/fluesse/abfluss/isar/garmisch-u-d-partnachmuendung-16402009> (`/statistik`,
  `/jahreswerte`, `/download`) and 12 sampled gauges, <https://www.gkd.bayern.de/de/impressum>,
  <https://www.gkd.bayern.de/robots.txt>, DGJ page
  <https://files.gkd.bayern.de/pegel_jahrbuchseiten/Jahrbuchseiten_Q_16402009_2021_Garmisch_uh_Partnach.pdf>
- [V 2026-11-29] Baden-Württemberg: <https://www.hvz.baden-wuerttemberg.de/js/hvz_peg_stmn.js>,
  `.../js/hvz_peg_var.js`, `.../js/mgr_peg.js`, `.../pegel.html`, <https://www.hvz.baden-wuerttemberg.de/impressum.html>;
  Abfluss-BW <https://udo.lubw.baden-wuerttemberg.de/projekte/p/bwabfl_start>, HQ documentation
  <https://www2.lubw.baden-wuerttemberg.de/public/abt2/dokablage/upload/udo/bwabfl/bwabfl_250324_Doku_HQ.pdf>,
  UIS terms <https://www.lubw.baden-wuerttemberg.de/umweltinformationssystem/nutzungsvereinbarung>
- [V 2026-11-29] Sachsen: HWIMS overview and download pages (URLs in section 4),
  <https://www.umwelt.sachsen.de/umwelt/infosysteme/lhwz/hydrologische-daten.html>,
  <https://www.wasser.sachsen.de/durchflusskennwerte-11180.html>
- [V 2026-11-29] Thüringen: <https://hnz.thueringen.de/hw-portal/thueringen.html>,
  `.../pegel/252450_stamm.html`, <https://hnz.thueringen.de/hw-portal/impressum.html>
- [V 2026-11-29] Zenodo API: <https://zenodo.org/api/records/13837553>, `.../16755906` (CAMELS-DE v1.1.0),
  `.../5153305` (LamaH-CE), `.../17119635` (Extended LamaH-CE); CAMELS-DE data description PDF
- `wetterdienst` 0.203.0, `wetterdienst/provider/wsv/pegel/api.py` (endpoints, units, intervals,
  characteristic values, DL-DE Zero 2.0): <https://pypi.org/project/wetterdienst/>
- wetterdienst PEGELONLINE provider docs: <https://wetterdienst.readthedocs.io/en/latest/data/provider/wsv/pegel/index.html>
- `lhpapi` 1.0.14 (one module per Land, endpoints listed in section 4): <https://pypi.org/project/lhpapi/>,
  <https://github.com/stephan192/lhpapi> (not opened)
- NLWKN web service manual: <https://www.pegelonline.nlwkn.niedersachsen.de/pdf/BenutzerhandbuchWebservicePegelonline.pdf> (not opened)
- Loritz et al. (2024) CAMELS-DE, ESSD 16, 5625: <https://essd.copernicus.org/articles/16/5625/2024/>
- Nascimento et al. (2024) EStreams, Sci. Data: <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11322309/>;
  Eawag note <https://www.eawag.ch/en/info/portal/news/news-detail/european-streamflow-data-and-where-to-find-it/>
- EFAS data access: <https://european-flood.emergency.copernicus.eu/en/node/260>; EFAS v5 reanalysis
  <https://data.jrc.ec.europa.eu/dataset/76b4b9de-a5c6-4344-8d88-c4bed7752ce3>; EFAS v5 overview
  <https://european-flood.emergency.copernicus.eu/sites/default/files/AM/AM2023/EFASv5_AllYouNeedToKnow_18thEFASAM.pdf>
- GRDC data portal: <https://grdc.bafg.de/data/data_portal/>
- Data licence Germany: <https://www.govdata.de/dl-de/zero-2-0>, <https://www.govdata.de/dl-de/by-2-0>
- Web search 2026-11-29 (SEARCH): KIT page on Abfluss-BW <https://www.iwu.kit.edu/hyd/english/Research_1118.php>
- Not opened (UNVERIFIED): ELWAS-WEB, DWA-M 552, the Sachsen *Durchflusskennwerte* application and terms
  PDF, the LamaH-CE paper, the Caravan-DE record, NLWKN, the WISKI, RLP and FEWS backends.

## Verification log (2026-11-29)

Probed from this container between 18:45 and 19:00 UTC with curl (descriptive User-Agent), a scratch
Python and the Zenodo API. No login, registration, terms acceptance or download-centre request; no file
over 15 MB.

**Checked: 46 facts.** PEGELONLINE (station and Q counts, characteristic values, 15-min Q, 31-day
history, CORS, licence text) (7); LHP (Public API, licence and attribution rules, station counts, no
W/Q, `pegelportal.de`, `dgj.de`) (6); Bayern HND (backend attributes, counts, latency, terms) (4);
Bayern GKD (gauge counts, download function, formats, oldest data, no public API, robots.txt, WAF,
definitions, Hauptwerte, HQT, master data, 12-gauge sample, DGJ pages, power-plant flag, licence and
credit) (15); BW (HVZ JS structure and counts, HQ source, terms; Abfluss-BW contents, update, node and
gauge counts, UIS terms) (8); Sachsen (gauge count, account-only download, regionalised MHQ tool) (3);
Thüringen (gauge count, HQ(T) on master pages, terms) (3); CAMELS-DE, Caravan-DE, LamaH-CE (versions,
licences, daily vs hourly) (included above in section 2).

**Measured latencies (age of the newest value when read):** HND Bayern 17 min (19:30 MEZ at 18:47 UTC;
621 of 803 gauges at 19:30, 81 at 19:45); GKD 16 min; BW HVZ 6 min (417 of 562 timestamps at 19:45 MEZ
at 18:51 UTC); PEGELONLINE Q 21 min (Hofkirchen, 19:30+01:00 at 18:51 UTC); LHP API about 1 min.

**Changed:** LHP licence (CC BY 4.0 API, class only); PEGELONLINE characteristic values are W only, history
31 days; Bayern licence split (download CC BY 4.0, web pages private use); Bayern has no API and
robots.txt disallows the download endpoints; BW HVZ licence (consent needed, was dl-de/by-2-0); Thüringen
licence (private non-commercial, was dl-de/by-2-0); Sachsen download needs an account (was "iDA
portal"); Abfluss-BW confirmed with MHQ per node (14,330 nodes); Sachsen regionalised MHQ added; CAMELS-DE
latest is v1.1.0; LamaH-CE DOI, licence and hourly data confirmed; Extended LamaH-CE is NC.

**Still unverified, and why:** the other 12 Länder (not probed; Bayern first); Abfluss-BW and Sachsen
bulk access and licence (JavaScript applications, no service URL found); share of Bayern gauges with ≥ 10
annual peaks and under 50 km² beyond the 12-gauge sample (a full scrape of 614 pages was not done);
EFAS (needs an ECMWF account); DWA-M 552; paddlers' gauge use (section 5).

**Readiness and recommendation:** readiness stays **Workable with gaps**. For the Bayern pilot the
flood-index criteria look met on the data side (M1 by regression, M2 likely: about 614 Q gauges with MHQ
in 11 of 12 sampled, a third of them under 50 km²; M3, M4 met), but **M7 (scripted access) is weak**:
no API, download endpoints closed to bots, statistics only on HTML pages whose terms say private use.
The live layer is the larger gap: the HND, HVZ and HNZ terms do not allow republishing without consent,
so a public live Bayern layer needs LfU's agreement (PEGELONLINE and the LHP flood class are the only
open live sources). The recommended source does not change (own MHQ regression), with Abfluss-BW and the
Sachsen tool confirmed as validation sets and GKD *Hauptwerte* named as the Bayern training data.
