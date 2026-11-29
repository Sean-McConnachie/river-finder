# Germany: dams, weirs and hydro schemes (axis 07)

Standalone notes for Germany on this axis: which sources to use for hydro plants, weirs (Querbauwerke), dams
(Talsperren), reservoirs, residual flows (Mindestwasser) and releases (Abgaben), what each holds, its terms, the gaps
and the traps. Researched 2026-11-29. NZ reference:
[`../new-zealand/07-barriers-hydro.md`](../new-zealand/07-barriers-hydro.md); the cross-country playbook, with the
automatic classification method (section 3.2), is [`../../07-barriers-hydro.md`](../../07-barriers-hydro.md).

**How far this was verified.** No German host could be reached from this session (network policy), and the shared
web-search budget ran out before any German search. Marks:

- **V-probe**: read from the data itself today: the AMBER atlas export (2025-07-08), Overture Maps `2026-10-21.0`
  (OSM), the JRC hydro-power database and WRI GPPD (GitHub).
- **V-doc**: from the MaStR schema generated from the official XSD (`OpenEnergyPlatform/mastr-docs`,
  `linkml/mastr.yml`) and the open-MaStR documentation (GitHub), both read today; or from a search excerpt of the
  provider's paper.
- **UNVERIFIED**: prior knowledge; check before use.

## 1. Shape of the problem

Germany is the case that decides whether this axis is feasible in Europe.

| feature | Germany | consequence |
|---|---|---|
| hydro plants | about 7,000-8,000 hydro units, most below 1 MW, many on historic mill races (UNVERIFIED count); JRC lists 898 plants (867 run-of-river, 28 pumped storage, 3 reservoir; from 0.032 MW; V-probe); GPPD 112 (≥ 9.7 MW; V-probe); OSM 14,072 power plants of all sources in the DE box (9,629 in the inner box; hydro share not read; V-probe) | hand-building is impossible; only MaStR + OSM + barrier data work |
| barriers | AMBER: **178,996** records (76,895 ramps/bed sills, 72,795 culverts, 19,236 weirs, 4,250 dams, 4,944 other, 530 sluices, 337 fords); heights on 8,308 (4.6 %) (V-probe). OSM: 33,702 weirs in the DE box (17,151 inner), 5,950 dams (2,645), 1,847 fish passes (V-probe) | weir density per run is a real feature; most ramps and culverts are not hydro |
| conduits in OSM | 594 canals `usage=headrace`, 503 `tailrace`, 274 `spillway`; 9,310 canal segments tagged `tunnel` (V-probe) | the plant-to-intake pairing (playbook 3.2, step 3a) has evidence for hundreds of plants |
| bypass reaches | *Ausleitungsstrecken* / *Restwasserstrecken* below diversion weirs, with a residual flow (*Mindestwasser*) set in the water permit | many whitewater runs are bypass reaches that run when the intake spills (Alps, Black Forest, Bavarian Forest, Harz; UNVERIFIED examples below) |
| storage dams | about 300-400 large dams (*Talsperren*) in the low mountain ranges, mostly drinking-water and flood-control storages run by water associations and Länder (UNVERIFIED count) | `regulated` reaches; release runs (Oker, Wupper, Rur reported; axes 08 and 10) |

## 2. Recommended sources and why

| need | recommended source | why | fallback |
|---|---|---|---|
| hydro plants: position, capacity, **type** | **Marktstammdatenregister (MaStR)**, Bundesnetzagentur: `EinheitenWasser` + `AnlagenEegWasser` from the daily *Gesamtdatenexport* (V-doc) | every unit by law; `artDesZuflusses` says **Flusskraftwerk** (at the river), **Restwasserkraftwerk** (on the residual flow at the weir) or **Ausleitungskraftwerk** (diversion plant: a bypass reach exists) (V-doc) | JRC (898 plants, CC BY 4.0), OSM plants with `ref:mastr`/`ref:EEG` |
| weirs and dams | **AMBER** export (pools the Länder WFD barrier inventories; V-probe) for one national file; **Länder Querbauwerke layers** for current data, heights and passability (UNVERIFIED) | AMBER is one download; the Länder are the authoritative and current source | OSM `waterway=weir/dam` (33,702 weirs in the box) |
| intake position of a diversion plant | OSM headrace canals and tunnels ending at the plant; else the first weir upstream (playbook 3.2) | no register gives intakes | Länder hydro layers with *Ausleitungsstrecken* where they exist (UNVERIFIED, e.g. Baden-Württemberg's Energieatlas) |
| residual flow | water permits (*wasserrechtliche Erlaubnis / Bewilligung*) and Länder guidelines; not open in bulk (UNVERIFIED) | decides whether the bypass reach is runnable | binary flag; `minderungStromerzeugung` in MaStR ("conditions that reduce generation?") as a hint (V-doc) |
| large dams, storages | Länder and operator lists (Talsperrenverwaltungen, water associations), the German dam committee (DTK) list (UNVERIFIED); GDW v1.0 (V-doc) | volumes and purposes | OSM dams + reservoir polygons |
| a prior per water body | **WFD pressure reporting** (WISE, EEA): water bodies with significant pressures "4.2.1 dams/barriers for hydropower", "4.3.3 hydrological alteration: hydropower", "3.5 abstraction for hydropower"; HMWB designation (UNVERIFIED codes) | complete for all ~9,000 river water bodies (UNVERIFIED count), consistent across Länder | none |
| releases | operators' release notices (*Abgabetermine*) and paddling clubs (UNVERIFIED) | release runs | gauges below the dam (axis 04: Länder portals, PEGELONLINE) |

## 3. Dataset table

| dataset | provider | URL | coverage | attributes | access | licence and attribution | dates | status |
|---|---|---|---|---|---|---|---|---|
| **MaStR Gesamtdatenexport** (`EinheitenWasser`, `AnlagenEegWasser`, plus `Katalogwerte.xml`) | Bundesnetzagentur | https://www.marktstammdatenregister.de/MaStR/Datendownload ; SOAP API (registration for the API, UNVERIFIED) | every registered generating unit in Germany | `nameKraftwerk`, `nameStromerzeugungseinheit`, `bruttoleistung` and `nettonennleistung` (kW), `artDerWasserkraftanlage` (Laufwasseranlage, Speicherwasseranlage, Wasserkraftanlage in Trinkwassersystem / Brauchwassersystem, Abwasserkraftanlage, Meeresenergie), `artDesZuflusses` (Flusskraftwerk, Restwasserkraftwerk, Ausleitungskraftwerk), `minderungStromerzeugung`, `bestandteilGrenzkraftwerk`, `laengengrad`, `breitengrad`, `gemeinde`, `postleitzahl`, `ort`, commissioning and decommissioning dates, status; EEG table: `installierteLeistung`, EEG commissioning, `ertuechtigungIds` | zipped XML, updated daily (bulk); Python parser `open-mastr` (AGPL-3.0) | **DL-DE-BY-2.0**: "© Bundesnetzagentur für Elektrizität, Gas, Telekommunikation, Post und Eisenbahnen", with a link to the licence (https://www.govdata.de/dl-de/by-2-0) and a note of changes. **Units < 30 kW: no street, house number, parcel or exact coordinates; postcode or municipality only** | daily; PyPSA's extract `dataversion-2026-08-16` | V-doc (fields, licence, privacy rule, bulk format) |
| open-MaStR CSV extracts | Reiner Lemoine Institut et al. | https://doi.org/10.5281/zenodo.6807425 | as MaStR | as MaStR, cleansed | CSV on Zenodo | data DL-DE-BY-2.0 | occasional | V-doc (named in the docs) |
| AMBER atlas (German records) | AMBER consortium, from the Länder inventories | https://storage.googleapis.com/amber-exports/1751967734649-amber-project-data.zip | Germany: 178,996 records (table below) | `LabelAtlas`, `Height`, `HClass`, `RiverName`, `DBName`, WGS84 position, CCM2 catchment | CSV in a zip (27 MB) | CC BY 4.0 per the Nature paper; "copyright" per the EEA catalogue (conflict; playbook G17) | export 2025-07-08 | V-probe |
| Länder Querbauwerke / Durchgängigkeit layers | Bayern LfU; Baden-Württemberg LUBW; NRW LANUV (ELWAS-WEB, QUIS); Sachsen LfULG; Thüringen TLUBN; Hessen HLNUG; Niedersachsen NLWKN; Rheinland-Pfalz; Saarland; Sachsen-Anhalt LHW; Brandenburg LfU; Mecklenburg-Vorpommern; Schleswig-Holstein; city states | Länder geoportals (e.g. https://www.lfu.bayern.de, https://udo.lubw.baden-wuerttemberg.de, https://www.elwasweb.nrw.de; UNVERIFIED paths) | per Land | structure type, height or drop, passability for fish, fish pass, river km, sometimes use (hydro) | WMS/WFS/download per Land | Land open-data licences: DL-DE-BY-2.0, DL-DE-ZERO-2.0 (NRW) or CC BY 4.0 (UNVERIFIED per Land) | WFD cycles (2021-2027) | UNVERIFIED |
| Länder hydro layers | e.g. Energieatlas Baden-Württemberg (hydro plants, potential, bypass reaches), Energie-Atlas Bayern | https://www.energieatlas-bw.de ; https://www.energieatlas.bayern.de (UNVERIFIED) | per Land | plant, capacity, sometimes *Ausleitungsstrecke* | web maps, WMS | per Land | — | UNVERIFIED |
| WFD water-body pressures (WISE) | EEA, from the German 2022 RBMP reporting | https://www.eea.europa.eu/en/datahub (UNVERIFIED path); https://www.wasserblick.net (national WFD portal, BfG; UNVERIFIED) | all WFD river water bodies | significant pressure codes, HMWB/AWB, ecological status | Access/CSV + GIS | EEA reuse, CC BY 4.0 (UNVERIFIED) | 3rd cycle, reported 2022 | UNVERIFIED |
| Federal waterways: weirs, locks, fish passes | WSV / BfG | https://www.gdws.wsv.bund.de ; https://geoportal.bafg.de (UNVERIFIED) | federal waterways (Rhine, Main, Neckar, Mosel, Weser, Elbe, Danube, ...) | weir and lock positions; fish-pass programme | WMS/WFS | DL-DE-ZERO-2.0 or BY (UNVERIFIED) | — | UNVERIFIED |
| Talsperren list | Deutsches TalsperrenKomitee (DTK); Länder Talsperrenverwaltungen (Sachsen LTV, Talsperrenbetrieb Sachsen-Anhalt, Thüringer Fernwasserversorgung); associations (Ruhrverband, Wupperverband, Aggerverband, Wasserverband Eifel-Rur, Harzwasserwerke) | https://www.talsperrenkomitee.de (UNVERIFIED); operator sites | large dams | height, volume, purpose, operator; live levels and outflows (*Abgabe*) on many operator sites | lists, HTML dashboards | copyright (facts) | — | UNVERIFIED |
| JRC hydro-power database | JRC | https://github.com/energy-modelling-toolkit/hydro-power-database | 898 German plants | capacity, type (HROR/HDAM/HPHS), position; dam height on 25 | CSV | CC BY 4.0 | 2019-2021 releases | V-probe |
| WRI GPPD v1.3.0 | WRI | https://github.com/wri/global-power-plant-database | 112 German hydro plants ≥ 9.7 MW (source OPSD) | capacity, position | CSV | CC BY 4.0 | 2021 | V-probe |
| GDW v1.0 | GDW consortium | https://www.globaldamwatch.org | large dams | height, use, volume, reservoir polygons | figshare | CC BY 4.0 (V-doc) | 2024 | V-doc (DE counts not read) |
| OpenStreetMap via Overture | OSM contributors | `s3://overturemaps-us-west-2/release/2026-10-21.0/` | DE box incl. border areas | see section 1; plants carry `ref:mastr` and `ref:EEG` in places (seen on 93 and 37 plants in the CZ box, which includes Saxony and Bavaria) | GeoParquet | ODbL 1.0 | 2026-10-21 | V-probe |

### AMBER Germany by source database (V-probe, export 2025-07-08)

| source database | records | weirs | dams | with height |
|---|---|---|---|---|
| Nordrhein-Westfalen | 39,573 | 1,530 | 302 | 0 |
| Schleswig-Holstein | 23,187 | 138 | 856 | 0 |
| Bayern | 21,593 | 4,871 | 0 | 0 |
| Hessen | 20,755 | 1,583 | 74 | 0 |
| Niedersachsen | 18,596 | 851 | 84 | 0 |
| Mecklenburg-Vorpommern | 15,936 | 2,352 | 4 | 4,715 |
| Baden-Württemberg | 13,706 | 3,206 | 0 | 0 |
| Sachsen-Anhalt | 10,624 | 53 | 2,027 | 0 |
| Thüringen | 6,895 | 1,705 | 191 | 648 |
| Sachsen | 2,952 | 1,952 | 191 | 2,848 |
| Hamburg | 1,900 | 71 | 5 | 0 |
| Rheinland-Pfalz | 1,888 | 227 | 1 | 0 |
| Brandenburg | 943 | 717 | 2 | 0 |
| Berlin / Bremen | 47 / 45 | 9 / 1 | 0 / 16 | 0 |
| Saarland | — | — | — | — |
| Danube ICPDR, GOOD2, ECRINS, OSM dams, GRanD (pan-European) | 491 | 0 | 491 | 106 |

Read: the Länder used different type vocabularies (Sachsen-Anhalt files most structures as dams, Bayern and
Baden-Württemberg have no dams at all), heights exist only for three Länder, Saarland is missing, and Sachsen
(2,952) and Rheinland-Pfalz (1,888) look incomplete for their size. For whitewater Länder (Bayern, BW, Sachsen,
Thüringen, Harz) get the current Land layer directly.

## 4. Scheduled release sources

All UNVERIFIED. Axes 08 and 10 report the first three; the rest are candidates to check.

| river | dam / operator | what is reported |
|---|---|---|
| Oker (Harz) | Okertalsperre, Harzwasserwerke | releases for paddlers on set weekends; the Oker below the dam is also subject to Harz national-park rules (axis 08) |
| Wupper | Wupper-Talsperre, Wupperverband | release weekends for paddlers |
| Rur (Eifel) | Rur reservoirs (Schwammenauel, Obermaubach), Wasserverband Eifel-Rur | release events |
| Bode (Harz) | Rappbode / Wendefurth, Talsperrenbetrieb Sachsen-Anhalt | release events (candidate) |
| Innerste, Söse (Harz) | Harzwasserwerke | candidates (axis 08 lists them among Harz rivers) |
| Rote Weißeritz, Wilde Weißeritz (Erzgebirge) | Talsperren Malter / Lehnmühle-Klingenberg, Landestalsperrenverwaltung Sachsen | release events (candidate) |
| Isar below the Krün weir and the Sylvenstein | Uniper (Walchensee diversion), WWA Weilheim | a classic bypass: since 1924 the Isar at Krün feeds the Walchensee power plant; a residual flow returned to the riverbed later (candidate example of a runnable *Restwasserstrecke*) |
| Eder below the Edersee | WSV (Edertalsperre) | summer releases to support Weser shipping (candidate; flatwater) |

No machine-readable German release calendar is known. Sources to try: operator news pages, the DKV and Land canoe
associations (*Kanu-Verbände*), Rivermap (gauges; https://rivermap.org), and the Länder gauges below the dams
(axis 04).

## 5. Residual flow (Mindestwasser) and the law

| item | content | status |
|---|---|---|
| Federal law | Wasserhaushaltsgesetz: § 33 *Mindestwasserführung* (a water use must leave the flow needed for the water body), § 34 *Durchgängigkeit* (continuity at barriers), § 35 *Wasserkraftnutzung* (fish protection at hydro plants) | UNVERIFIED (not read today) |
| Länder guidelines | e.g. Baden-Württemberg *Mindestabfluss* guideline, Bayern *Restwasser* guideline; values per plant in the permit | UNVERIFIED |
| EEG | higher feed-in tariffs for hydro tied to ecological improvements (residual flow, fish passage) | UNVERIFIED |
| water registers | *Wasserbuch* per Land: permits with residual flow and design flow; generally not open data | UNVERIFIED |
| MaStR hint | `minderungStromerzeugung`: "conditions that reduce generation?" (yes/no) | V-doc |

Consequence: in Germany a `diverted` reach usually has a known *kind* of flow (residual flow, rising to natural flow
minus the design flow when the plant runs at capacity, natural when the plant is off) but no numbers. Label it, and
let the flow axis say when the river is high enough for the intake to spill.

## 6. Gaps and fallbacks

| gap | effect | fallback |
|---|---|---|
| no intake positions anywhere | bypass start uncertain | OSM headrace or tunnel geometry; first weir upstream; `approx` confidence |
| MaStR units < 30 kW without coordinates | tiny plants unpaired | OSM plants and mill races (`usage=headrace`); they rarely dewater a whitewater reach |
| design flow and residual flow not open | `take` unknown | `take = 1` flag; Länder bypass layers where they exist |
| AMBER types and heights inconsistent | weir hazard and portage counts uneven | Länder layers; DEM step at the structure (axis 01 notes LiDAR steps that are weirs) |
| Saarland not in AMBER | barrier gap | OSM; Saarland's own layer |
| release calendars | manual | operator pages, clubs, gauges |
| cross-border rivers (Inn, Salzach, Saalach, Lech from Austria; Elbe, Eger/Ohře and Neisse with Czechia) | foreign plants upstream | Austrian and Czech registers (playbook; Czechia file) |

## 7. Gotchas

1. **MaStR has units, not plants.** A plant (`nameKraftwerk`) has several units (`Einheit`); group by plant name and
   position before pairing with a weir.
2. **The MaStR position is the unit, i.e. the powerhouse**, never the intake. An `Ausleitungskraftwerk` sits at the
   bottom of its bypass.
3. **Privacy cut-off:** < 30 kW, postcode or municipality only (V-doc).
4. **Type vocabularies differ by Land** (AMBER: dams vs weirs swapped in Sachsen-Anhalt; no dams in Bayern or BW).
5. **Bypass reaches are runs.** Many German whitewater classics run on spill or residual flow below diversion weirs.
   Do not exclude `diverted` from new leads in Germany without a known-run check (playbook Q4).
6. **Weirs are lethal.** Low-head weirs with towbacks are a main cause of paddling deaths; the weir count per run is
   a safety and quality signal, not only a hydro one (axis 08 item 15).
7. **Navigable rivers are weir chains** (Main, Neckar, Mosel, Saale, Lahn, Ruhr): impounded, not runs.
8. **Mill races and canals** capture routed flow in the DEM (playbook G13); OSM has 9,310 canal segments in tunnels
   in the box.
9. **Artificial courses** (Augsburg Eiskanal, Markkleeberg, Hohenlimburg and others; UNVERIFIED list) are fed by
   canals or pumps: exclude them from labels and from hydro classes.
10. **Licences per Land** differ (DL-DE-BY-2.0, DL-DE-ZERO-2.0, CC BY 4.0); MaStR needs the Bundesnetzagentur credit.
11. **CRS**: Länder data in ETRS89 / UTM 32N or 33N (EPSG:25832, 25833), older Gauss-Krüger (EPSG:31466-31469).
12. **Drinking-water reservoirs** (Talsperren) are closed to boats and their catchments protected (axis 08).

## 8. Open questions for the owner

| # | question |
|---|---|
| 1 | Allow the hosts for a verification pass: `www.marktstammdatenregister.de`, `www.bundesnetzagentur.de`, `www.govdata.de`, `zenodo.org`, `amber.international`, `www.eea.europa.eu`, `www.wasserblick.net`, `geoportal.bafg.de`, `www.lfu.bayern.de`, `www.umweltatlas.bayern.de`, `www.energieatlas.bayern.de`, `udo.lubw.baden-wuerttemberg.de`, `www.energieatlas-bw.de`, `www.elwasweb.nrw.de`, `www.opengeodata.nrw.de`, `www.umwelt.sachsen.de`, `www.nlwkn.niedersachsen.de`, `www.hlnug.de`, `tlubn.thueringen.de`, `lhw.sachsen-anhalt.de`, `www.talsperrenkomitee.de`, `www.harzwasserwerke.de`, `www.wupperverband.de`, `www.ruhrverband.de`, `wver.de`, `www.talsperren-sachsen.de`, `www.kanu.de`, `rivermap.org`? |
| 2 | Accept the MaStR bulk download (zipped XML, likely > 1 GB; UNVERIFIED size) as a pipeline input, parsed with `open-mastr` (AGPL-3.0: used as a tool, not shipped)? |
| 3 | In Germany, label `diverted` reaches but keep them in new leads unless the plant is large or the evidence is strong (playbook Q4)? |
| 4 | Count weirs per run as a hazard and quality signal (playbook Q9)? |
| 5 | Which Länder first? Bayern, Baden-Württemberg, Sachsen, Thüringen, Niedersachsen/Sachsen-Anhalt (Harz) hold most whitewater (axis 04). |

## 9. Sources

Accessed 2026-11-29.

- AMBER export: https://storage.googleapis.com/amber-exports/1751967734649-amber-project-data.zip (V-probe; 27 MB,
  2025-07-08); `ramber`: https://github.com/AnthonyBasooma/ramber.
- Belletti et al. 2020, Nature 588:436-441: https://www.nature.com/articles/s41586-020-3005-2 (V-doc, search
  excerpt); EEA catalogue entry: https://www.eea.europa.eu/data-and-maps/data/external/the-amber-barrier-atlas (V-doc).
- MaStR schema from the official XSD: https://raw.githubusercontent.com/OpenEnergyPlatform/mastr-docs/main/linkml/mastr.yml ;
  open-MaStR docs: https://raw.githubusercontent.com/OpenEnergyPlatform/open-MaStR/production/docs/dataset.md ,
  `.../docs/advanced.md`, `.../README.rst` (V-doc).
- MaStR download page (named in the docs; not reachable): https://www.marktstammdatenregister.de/MaStR/Datendownload ;
  licence: https://www.govdata.de/dl-de/by-2-0.
- PyPSA powerplantmatching config (MaStR extract `dataversion-2026-08-16`, capacity threshold 0.05 MW):
  https://raw.githubusercontent.com/PyPSA/powerplantmatching/master/powerplantmatching/package_data/config.yaml (V-probe).
- JRC hydro-power database: https://github.com/energy-modelling-toolkit/hydro-power-database (V-probe).
- WRI GPPD v1.3.0: https://github.com/wri/global-power-plant-database (V-probe).
- Overture Maps `2026-10-21.0`, DE box 5.8-15.1 E, 47.2-55.1 N (V-probe; ODbL).
- Cross-axis: [`04-flow-floods.md`](04-flow-floods.md) (Restwasser, Länder gauges), [`08-access-law.md`](08-access-law.md)
  (Oker releases, weirs, closures), [`10-model-transfer.md`](10-model-transfer.md) (release runs Oker, Wupper, Rur;
  diverted reaches), [`01-terrain.md`](01-terrain.md) (weir steps in the DEM), [`02-hydrography.md`](02-hydrography.md).
- UNVERIFIED (not reachable, not searched): the Länder portals and operators listed in sections 3 and 8; WHG
  §§ 33-35 (https://www.gesetze-im-internet.de/whg_2009/).
