# Germany: dams, weirs and hydro schemes (axis 07)

Standalone notes for Germany on this axis: which sources to use for hydro plants, weirs (Querbauwerke), dams
(Talsperren), reservoirs, residual flows (Mindestwasser) and releases (Abgaben), what each holds, its terms, the gaps
and the traps. Researched 2026-11-29; verification pass (Bayern first) the same day, see the log at the end. NZ
reference: [`../new-zealand/07-barriers-hydro.md`](../new-zealand/07-barriers-hydro.md); the cross-country playbook,
with the automatic classification method (section 3.2), is [`../../07-barriers-hydro.md`](../../07-barriers-hydro.md).

**How far this was verified.** The first pass could not reach German hosts (network policy), and the shared
web-search budget ran out before any German search. The verification pass reached them. Marks:

- **[V 2026-11-29]**: verification pass: the primary page, licence text or data file was read today; the URL is in the
  cell or in section 9.
- **V-probe**: read from the data itself in the first pass: the AMBER atlas export (2025-07-08), Overture Maps
  `2026-10-21.0` (OSM), the JRC hydro-power database and WRI GPPD (GitHub).
- **V-doc**: from the MaStR schema generated from the official XSD (`OpenEnergyPlatform/mastr-docs`,
  `linkml/mastr.yml`) and the open-MaStR documentation (GitHub), both read in the first pass; or from a search excerpt
  of the provider's paper.
- **UNVERIFIED**: prior knowledge; check before use.

## 1. Shape of the problem

Germany is the case that decides whether this axis is feasible in Europe.

| feature | Germany | consequence |
|---|---|---|
| hydro plants | MaStR, export of 2026-11-29: **8,593 hydro units in operation** (8,828 with planned and closed units; 5,395 MW gross, 5,289 MW net); **Bayern 4,228** (2,808 MW gross), Baden-Württemberg 1,906; 3,868 units (45 %) are rated ≤ 30 kW net [V 2026-11-29] (corrected 2026-11-29: was "about 7,000-8,000, UNVERIFIED"); JRC lists 898 plants (867 run-of-river, 28 pumped storage, 3 reservoir; from 0.032 MW; V-probe); GPPD 112 (≥ 9.7 MW; V-probe); OSM 14,072 power plants of all sources in the DE box (9,629 in the inner box; hydro share not read; V-probe) | hand-building is impossible; only MaStR + OSM + barrier data work |
| barriers | AMBER: **178,996** records (76,895 ramps/bed sills, 72,795 culverts, 19,236 weirs, 4,250 dams, 4,944 other, 530 sluices, 337 fords); heights on 8,308 (4.6 %) (V-probe). OSM: 33,702 weirs in the DE box (17,151 inner), 5,950 dams (2,645), 1,847 fish passes (V-probe). Bayern LfU layer: **59,231** structures (6,690 weirs, 36,056 bed structures, 14,795 culverts, 1,690 fish passes), no height field [V 2026-11-29] | weir density per run is a real feature; most ramps and culverts are not hydro |
| conduits in OSM | 594 canals `usage=headrace`, 503 `tailrace`, 274 `spillway`; 9,310 canal segments tagged `tunnel` (V-probe) | the plant-to-intake pairing (playbook 3.2, step 3a) has evidence for hundreds of plants |
| bypass reaches | *Ausleitungsstrecken* / *Restwasserstrecken* below diversion weirs, with a residual flow (*Mindestwasser*) set in the water permit. MaStR types **2,629 units in operation as `Ausleitungskraftwerk`** (Bayern 1,214); the LfU weir layer marks **3,474 Bavarian weirs as `Ausleitungsbauwerk`** (diversion structure) [V 2026-11-29] | many whitewater runs are bypass reaches that run when the intake spills (Alps, Black Forest, Bavarian Forest, Harz; UNVERIFIED examples below) |
| storage dams | about 300-400 large dams (*Talsperren*) in the low mountain ranges, mostly drinking-water and flood-control storages run by water associations and Länder (UNVERIFIED national count). Bayern: **27 state reservoirs** (Talsperren, flood-retention basins, Flutpolder), over 500 million m³, about 36 km² of lake at normal level, run by the Wasserwirtschaftsämter, watched by the LfU [V 2026-11-29] | `regulated` reaches; release runs (Oker [V 2026-11-29]; Wupper, Rur reported; axes 08 and 10) |

## 2. Recommended sources and why

| need | recommended source | why | fallback |
|---|---|---|---|
| hydro plants: position, capacity, **type** | **Marktstammdatenregister (MaStR)**, Bundesnetzagentur: `EinheitenWasser.xml` + `AnlagenEegWasser.xml` from the daily *Gesamtdatenexport* [V 2026-11-29] | every unit by law; `ArtDesZuflusses` (catalogue *Zuflussart*: 724 **Flusskraftwerk**, 725 **Restwasserkraftwerk**, 726 **Ausleitungskraftwerk**) says whether a bypass reach exists; filled on 87 % of units in operation (Bayern 91 %) [V 2026-11-29] | JRC (898 plants, CC BY 4.0), OSM plants with `ref:mastr`/`ref:EEG` |
| weirs and dams | **Bayern: LfU *Querbauwerke und Fischaufstiegsanlagen*** (59,231 points, weir function and passability; CC BY-SA 4.0) [V 2026-11-29]; other Länder: their own layers (UNVERIFIED); AMBER as one national file (V-probe; licence below) | the Land layer is the authoritative source and has twice AMBER's Bavarian count | OSM `waterway=weir/dam` (33,702 weirs in the box) |
| intake position of a diversion plant | **Bayern: LfU weirs with `FUNKTION = Ausleitungsbauwerk`** (3,474) as intake candidates for playbook 3.2 step 3b [V 2026-11-29]; OSM headrace canals and tunnels ending at the plant (step 3a); else the first weir upstream | the LfU layer is the only source found that marks diversion weirs; it does not link a weir to its plant | Länder hydro layers with *Ausleitungsstrecken* where they exist (UNVERIFIED, e.g. Baden-Württemberg's Energieatlas) |
| residual flow | water permits (*wasserrechtliche Erlaubnis / Bewilligung*) under § 33 WHG [V 2026-11-29] and Länder guidelines; not open in bulk (UNVERIFIED) | decides whether the bypass reach is runnable | binary flag; `MinderungStromerzeugung` is true on 55 % of units, too common to be a useful hint [V 2026-11-29] |
| large dams, storages | Bayern: LfU *Staatliche Wasserspeicher* (27) [V 2026-11-29]; other Länder and operators (Talsperrenverwaltungen, water associations, Harzwasserwerke: 6 dams), the German dam committee (DTK) list (UNVERIFIED); GDW v1.0 (V-doc) | volumes and purposes | OSM dams + reservoir polygons |
| a prior per water body | **WFD pressure reporting** (WISE, EEA): water bodies with significant pressures "4.2.1 dams/barriers for hydropower", "4.3.3 hydrological alteration: hydropower", "3.5 abstraction for hydropower"; HMWB designation (UNVERIFIED codes) | complete for all ~9,000 river water bodies (UNVERIFIED count), consistent across Länder | none; the LfU barrier records carry the WFD water-body code `OWKCODE` [V 2026-11-29] |
| releases | operators' release notices (Harzwasserwerke for the Oker [V 2026-11-29]) and paddling clubs; the DKV rule list for release-dependent rules (Agger) [V 2026-11-29] | release runs | gauges below the dam (axis 04: Länder portals, PEGELONLINE) |

## 3. Dataset table

| dataset | provider | URL | coverage | attributes | access | licence and attribution | dates | status |
|---|---|---|---|---|---|---|---|---|
| **MaStR Gesamtdatenexport** (`EinheitenWasser.xml`, `AnlagenEegWasser.xml`, plus `Katalogwerte.xml`, `Katalogkategorien.xml`) | Bundesnetzagentur | page https://www.marktstammdatenregister.de/MaStR/Datendownload ; file of the day `https://download.marktstammdatenregister.de/Gesamtdatenexport_20261129_26.2.zip`; documentation `.../MaStRHilfe/files/gesamtdatenexport/Dokumentation%20MaStR%20Gesamtdatenexport.zip` (1.5 MB, XSD + PDF rev. 26.2.1 of 16.11.2026); SOAP API (registration for the API, UNVERIFIED) | every registered generating unit in Germany; 8,828 hydro units | `EinheitenWasser` (PascalCase in the export): `NameKraftwerk`, `NameStromerzeugungseinheit`, `Bruttoleistung` and `Nettonennleistung` (kW), `ArtDerWasserkraftanlage` (Laufwasseranlage, Speicherwasseranlage, Wasserkraftanlage in Trinkwassersystem / Brauchwassersystem, Abwasserkraftanlage, Meeresenergie), `ArtDesZuflusses` (Flusskraftwerk, Restwasserkraftwerk, Ausleitungskraftwerk), `MinderungStromerzeugung`, `BestandteilGrenzkraftwerk`, `Laengengrad`, `Breitengrad`, `Bundesland`, `Landkreis`, `Gemeinde`, `Gemeindeschluessel`, `Postleitzahl`, `Ort`, `Inbetriebnahmedatum`, `DatumEndgueltigeStilllegung`, `EinheitBetriebsstatus`, `EegMaStRNummer`, `LokationMaStRNummer` [V 2026-11-29]; EEG table: `installierteLeistung`, EEG commissioning, `ertuechtigungIds` (V-doc) | one zip of XML files (UTF-16 LE), **3,318,533,238 bytes** (page: "ZIP / 3.240.756 KB"), updated "in der Regel um 5:00 Uhr", plus quarterly *Stichtag* exports; new format since 01.10.2025; HTTP range requests work, so the 1.5 MB `EinheitenWasser.xml` member can be read without the full file [V 2026-11-29]; Python parser `open-mastr` (AGPL-3.0) | **Datenlizenz Deutschland – Namensnennung – Version 2.0** on every export (download page) [V 2026-11-29]. The licence asks for "Bezeichnung des Bereitstellers nach dessen Maßgabe", the note "dl-de/by-2-0" with a link to www.govdata.de/dl-de/by-2-0, "einen Verweis auf den Datensatz (URI)" and a note of changes [V 2026-11-29]. Credit line to use: "Marktstammdatenregister, Bundesnetzagentur für Elektrizität, Gas, Telekommunikation, Post und Eisenbahnen, dl-de/by-2-0, <export URL>, data processed" (the Impressum gives "©2026 Bundesnetzagentur für Elektrizität, Gas, Telekommunikation, Post und Eisenbahnen" as its copyright line; no special credit string found). **Units ≤ 30 kW: no street, house number, parcel or geocoordinates** (MaStRV § 15 Abs. 1: "Geokoordinaten von Erzeugungseinheiten … mit einer Leistung von höchstens 30 Kilowatt" are not published) [V 2026-11-29] (corrected 2026-11-29: was "< 30 kW") | daily; export of 2026-11-29 read; PyPSA's extract `dataversion-2026-08-16` | [V 2026-11-29] (URL, size, licence, fields, privacy rule, counts) |
| open-MaStR CSV extracts | Reiner Lemoine Institut et al. | https://doi.org/10.5281/zenodo.6807425 | as MaStR | as MaStR, cleansed | CSV on Zenodo | data DL-DE-BY-2.0 | occasional | V-doc (named in the docs) |
| AMBER atlas (German records) | AMBER consortium, from the Länder inventories | export 2025-07-08: https://storage.googleapis.com/amber-exports/1751967734649-amber-project-data.zip ; atlas v1: https://doi.org/10.6084/m9.figshare.12629051 | Germany: 178,996 records in the 2025 export (table below) | `LabelAtlas`, `Height`, `HClass`, `RiverName`, `DBName`, WGS84 position, CCM2 catchment | CSV in a zip (27 MB); figshare `Fig1_AMBER_BARRIER_ATLAS_V1.zip` (24,038,188 bytes) | **Conflict, both quoted [V 2026-11-29]:** Nature paper, Data availability: data "are freely available at https://amber.international/european-barrier-atlas/ as well as at https://doi.org/10.6084/m9.figshare.12629051 under a CC-BY-4.0 license"; the figshare record's licence field is "CC BY 4.0". EEA map page *Man-made river barriers in Europe included in the AMBER Atlas* lists its source as "The AMBER Barrier Atlas (copyright-protected)". The EEA catalogue URL (`/data-and-maps/data/external/the-amber-barrier-atlas`) now 302-redirects to the AMBER page, which states no licence. The 2025 Google-storage export states no licence (UNVERIFIED) | export 2025-07-08; figshare v1 published 2021-07-21 | V-probe (counts); licence [V 2026-11-29] |
| **Bayern: Querbauwerke und Fischaufstiegsanlagen** | Bayerisches Landesamt für Umwelt (LfU) | service page https://www.lfu.bayern.de/umweltdaten/geodatendienste/pretty_downloaddienst.htm?dld=querbauwerke.xml ; ATOM https://www.lfu.bayern.de/gdi/dls/querbauwerke.xml ; zips `.../gdi/dls/daten/querbauwerke/querbauwerke_epsg25832_shp.zip` and `..._epsg4258_shp.zip` (2.4 MB) | all structures on the network that the WFD considers (not small headwater creeks) | four point layers: `wehr` 6,690, `sohlenbauwerk` 36,056, `durchlass_verrohrung` 14,795, `fischaufstiegsanlage` 1,690; fields `RECHTSWERT`, `HOCHWERT`, `GEW_KNZ` (water-body id), `OWKCODE` (WFD water body), `GEW_NAME`, `FUNKTION`, `OBJ_ART`, `OBJ_KLASSE`, `SUBJ_WERT` (passability); **no height** (section below) | Shapefile download, anonymous | **CC BY-SA 4.0**: "Die Namensnennung … hat in folgender Weise zu erfolgen: "Datenquelle: Bayerisches Landesamt für Umwelt, www.lfu.bayern.de"" | service description of 24.05.2018; files in the zip dated 2026-11-01 (export date; survey date not stated) | [V 2026-11-29] |
| Länder Querbauwerke / Durchgängigkeit layers, other Länder | Baden-Württemberg LUBW; NRW LANUV (ELWAS-WEB, QUIS); Sachsen LfULG (a *Querbauwerke* record on opendata.sachsen.de says the database is not complete for Sachsen; search excerpt); Thüringen TLUBN; Hessen HLNUG; Niedersachsen NLWKN; Rheinland-Pfalz; Saarland; Sachsen-Anhalt LHW; Brandenburg LfU; Mecklenburg-Vorpommern; Schleswig-Holstein; city states | Länder geoportals (e.g. https://udo.lubw.baden-wuerttemberg.de, https://www.elwasweb.nrw.de; UNVERIFIED paths) | per Land | structure type, height or drop, passability for fish, fish pass, river km, sometimes use (hydro) | WMS/WFS/download per Land | Land open-data licences: DL-DE-BY-2.0, DL-DE-ZERO-2.0 (NRW) or CC BY 4.0 (UNVERIFIED per Land); note that Bayern chose CC BY-SA 4.0 | WFD cycles (2021-2027) | UNVERIFIED (Bayern first; not probed) |
| Länder hydro layers | e.g. Energieatlas Baden-Württemberg (hydro plants, potential, bypass reaches), Energie-Atlas Bayern (hydro: expansion, potential, permits, environment pages; data search is a JavaScript map app at https://www.karten.energieatlas.bayern.de/?comp=recherche) | https://www.energieatlas-bw.de ; https://www.energieatlas.bayern.de [V 2026-11-29: site reached] | per Land | plant, capacity, sometimes *Ausleitungsstrecke* | web maps, WMS | per Land | — | UNVERIFIED (Bayern layer content and licence not read) |
| WFD water-body pressures (WISE) | EEA, from the German 2022 RBMP reporting | https://www.eea.europa.eu/en/datahub (UNVERIFIED path); https://www.wasserblick.net (national WFD portal, BfG; UNVERIFIED) | all WFD river water bodies | significant pressure codes, HMWB/AWB, ecological status | Access/CSV + GIS | EEA reuse, CC BY 4.0 (UNVERIFIED) | 3rd cycle, reported 2022 | UNVERIFIED |
| Federal waterways: weirs, locks, fish passes | WSV / BfG | https://www.gdws.wsv.bund.de ; https://geoportal.bafg.de (UNVERIFIED) | federal waterways (Rhine, Main, Neckar, Mosel, Weser, Elbe, Danube, ...) | weir and lock positions; fish-pass programme | WMS/WFS | DL-DE-ZERO-2.0 or BY (UNVERIFIED) | — | UNVERIFIED |
| Talsperren list | Bayern: LfU *Staatliche Wasserspeicher in Bayern* (27 state reservoirs; per-reservoir pages from a map and a link list) [V 2026-11-29]; Deutsches TalsperrenKomitee (DTK); Länder Talsperrenverwaltungen (Sachsen LTV, Talsperrenbetrieb Sachsen-Anhalt, Thüringer Fernwasserversorgung); associations (Ruhrverband, Wupperverband, Aggerverband, Wasserverband Eifel-Rur, Harzwasserwerke: Ecker, Grane, Innerste, Oder, Oker, Söse [V 2026-11-29]) | https://www.lfu.bayern.de/wasser/staatliche_wasserspeicher/index.htm ; https://www.talsperrenkomitee.de (UNVERIFIED); operator sites | large dams; Bayern's list covers state storages only (not Uniper, LEW or municipal ones) | height, volume, purpose, operator; live levels and outflows (*Abgabe*) on many operator sites (Harzwasserwerke: "TALIS-Daten") | lists, HTML pages | copyright (facts) | — | Bayern and Harzwasserwerke [V 2026-11-29]; rest UNVERIFIED |
| JRC hydro-power database | JRC | https://github.com/energy-modelling-toolkit/hydro-power-database | 898 German plants | capacity, type (HROR/HDAM/HPHS), position; dam height on 25 | CSV | CC BY 4.0 | 2019-2021 releases | V-probe |
| WRI GPPD v1.3.0 | WRI | https://github.com/wri/global-power-plant-database | 112 German hydro plants ≥ 9.7 MW (source OPSD) | capacity, position | CSV | CC BY 4.0 | 2021 | V-probe |
| GDW v1.0 | GDW consortium | https://www.globaldamwatch.org | large dams | height, use, volume, reservoir polygons | figshare | CC BY 4.0 (V-doc) | 2024 | V-doc (DE counts not read) |
| OpenStreetMap via Overture | OSM contributors | `s3://overturemaps-us-west-2/release/2026-10-21.0/` | DE box incl. border areas | see section 1; plants carry `ref:mastr` and `ref:EEG` in places (seen on 93 and 37 plants in the CZ box, which includes Saxony and Bavaria) | GeoParquet | ODbL 1.0 | 2026-10-21 | V-probe |

### MaStR hydro units, Germany and Bayern ([V 2026-11-29], export of 2026-11-29)

Units in operation (`EinheitBetriebsstatus` = In Betrieb). Size bands use gross power; the coordinate rule follows net
power (see gotcha 3).

| | Germany | Bayern |
|---|---|---|
| units in operation (all statuses) | 8,593 (8,828) | 4,228 (4,305) |
| gross / net power in operation | 5,395 / 5,289 MW | 2,808 / 2,753 MW |
| `ArtDesZuflusses`: Flusskraftwerk / Ausleitungskraftwerk / Restwasserkraftwerk / empty | 4,727 / 2,629 / 134 / 1,103 | 2,566 / 1,214 / 73 / 375 |
| `ArtDerWasserkraftanlage`: Laufwasser / Speicherwasser / Trinkwasser / Brauchwasser / Abwasser | 7,738 / 287 / 367 / 157 / 43 | 3,974 / 110 / 58 / 66 / 20 |
| < 30 kW gross: units, with coordinates, of them Ausleitung | 3,358, 0, 807 | 1,827, 0, 439 |
| 30 kW-1 MW gross | 4,450, 3,939, 1,712 | 1,919, 1,673, 714 |
| 1-10 MW gross | 686, 686, 101 | 429, 429, 52 |
| ≥ 10 MW gross | 99, 99, 9 | 53, 53, 9 |
| net > 30 kW: units, with coordinates | 4,725, 4,724 | 2,155, 2,155 |
| `Ausleitungskraftwerk` with net > 30 kW: units, MW, ≥ 1 MW | 1,668, 718 MW, 104 | 709, 429 MW, 60 |
| `NameKraftwerk` filled (distinct names) | 2,884 (2,062) | 1,374 (958) |
| `MinderungStromerzeugung` true / false / empty | 4,732 / 3,652 / 209 | 2,256 / 1,864 / 108 |

Read: in Bayern every unit above 30 kW net has a position and 91 % have a flow type, so playbook 3.2 step 3b
("register says diversion") applies to 709 located units. The 2,073 Bavarian units at 30 kW or less (49 % of units,
30 MW or 1.1 % of net power) have only municipality and postcode. Pumped-storage plants may sit in the storage tables
(`EinheitenStromSpeicher`), which were not read.

### Bayern LfU Querbauwerke ([V 2026-11-29])

| layer | records | `FUNKTION` (count) | `OBJ_ART` | `SUBJ_WERT` (passability) |
|---|---|---|---|---|
| `wehr` (weirs) | 6,690 | Ausleitungsbauwerk 3,474; Sonstiges 1,656; Laufkraftwerk 1,226; Hochwasserschutz 288; Ausleitungskraftwerk 35; Schiffsschleuse 4; empty 7 | Wehr | nicht durchgängig 5,614; mangelhaft 530; eingeschränkt 288; frei durchgängig 258 |
| `sohlenbauwerk` (bed structures) | 36,056 | Sohlsicherung 30,724; Sonstiges 3,843; Ausleitungsbauwerk 774; Abflusspegel 506; Hochwasserschutz 177; empty 32 | Sohlrampe 13,746; Absturz 12,007; Sohlengleite 7,426; Absturztreppe 2,877 | not tallied |
| `durchlass_verrohrung` (culverts) | 14,795 | not tallied | — | not tallied |
| `fischaufstiegsanlage` (fish passes) | 1,690 | — | Fischaufstiegsanlage | not tallied |

Read: weirs with `FUNKTION` "Ausleitungsbauwerk" (3,474) and "Ausleitungskraftwerk" (35) are the intake candidates
that MaStR lacks; "Laufkraftwerk" (1,226) are plants at the weir (playbook step 3d). There is no height or drop field,
so the weir hazard needs the DEM step or OSM `height`. The attribute coordinates `RECHTSWERT`/`HOCHWERT` look like
Gauss-Krüger zone 4 (e.g. 4,465,184 / 5,559,356, EPSG:31468) even in the EPSG:4258 file; use the geometry.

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
Thüringen, Harz) get the current Land layer directly. Bayern confirms this: the LfU layer holds 59,231 structures
and 6,690 weirs against AMBER's 21,593 and 4,871 [V 2026-11-29].

## 4. Scheduled release sources

Axes 08 and 10 report the first three. Statuses per row.

| river | dam / operator | what is reported | status |
|---|---|---|---|
| Oker (Harz) | Okertalsperre, Harzwasserwerke | The power station is a peak-load plant ("morgens und abends"); while it runs, "rund 6,5 m³/sek" flow into the Oker, and the ~2 km canoe section (III-IV) from the power station to the Ausgleichsbecken is runnable. "Die Kanuzeiten werden stets am Wochenanfang in der Tabelle unten veröffentlicht"; the table has a date and two from-to windows per weekday; times can change at short notice. HTML only (WordPress page), no API; the table was empty on 2026-11-29 (corrected 2026-11-29: was "releases for paddlers on set weekends"). Harz national-park rules not checked | [V 2026-11-29] https://www.harzwasserwerke.de/infoservice/sport-und-freizeit/kanufahren/ |
| Wupper | Wupper-Talsperre, Wupperverband | "release weekends for paddlers": **no primary source found**; the Wupperverband pages found were a water-use order for the reservoir and a canoe study. The DKV list (Stand November 2018) gives a **gauge rule** instead: km 32.6-21.3 "ganzj. BV, wenn der Vortages-Mittelwert Pegel Opladen unter 73cm", km 21.3-5.8 the same below 60 cm, landing ban except fixed points, Leverkusen stretch with paid registration | release claim UNVERIFIED, possibly wrong; gauge rule [V 2026-11-29] (DKV list) |
| Agger (NRW) | Aggertalsperre, Kraftwerk Vilkerath (operator not checked) | DKV list: "ganzj. Befahrung erlaubt ab einem Mindestwasserablass von 5 m³/sec. am Kraftwerk Vilkerath, dann gilt: UV und max. 50 Boote pro Tag" (added 2026-11-29) | [V 2026-11-29] (DKV list); operator data UNVERIFIED |
| Rur (Eifel) | Rur reservoirs (Schwammenauel, Obermaubach), Wasserverband Eifel-Rur | release events | UNVERIFIED (not checked) |
| Bode (Harz) | Rappbode / Wendefurth, Talsperrenbetrieb Sachsen-Anhalt | release events (candidate) | UNVERIFIED |
| Innerste, Söse (Harz) | Harzwasserwerke (both dams are theirs [V 2026-11-29]) | candidates (axis 08 lists them among Harz rivers); the canoe page covers the Oker only | releases UNVERIFIED |
| Rote Weißeritz, Wilde Weißeritz (Erzgebirge) | Talsperren Malter / Lehnmühle-Klingenberg, Landestalsperrenverwaltung Sachsen | release events (candidate) | UNVERIFIED |
| Isar below the Krün weir and the Sylvenstein | Uniper (Walchensee diversion), WWA Weilheim | a classic bypass: the Isar at Krün feeds the Walchensee power plant (since 1924, UNVERIFIED). DKV database: Isar km 251.5-250.7 "oberhalb Stauwehr Krün - Stauwehr: ganzj. BV aus Sicherheitsgründen"; km 249.6-230.6 "Str.Br. Krün bis Vorsperre Sylvenstein": ecological recommendation, small groups, "ab einem Mindestpegel von 32cm am Pegel Rißbachdücker" | DKV entries [V 2026-11-29]; flows UNVERIFIED |
| Eder below the Edersee | WSV (Edertalsperre) | summer releases to support Weser shipping (candidate; flatwater) | UNVERIFIED |

No machine-readable German release calendar was found. The one confirmed schedule (Oker) is a weekly HTML table that a
scraper could read. Sources to try: operator news pages, the DKV and Land canoe associations (*Kanu-Verbände*),
Rivermap (gauges; https://rivermap.org), and the Länder gauges below the dams (axis 04).

## 5. Residual flow (Mindestwasser) and the law

| item | content | status |
|---|---|---|
| Federal law | Wasserhaushaltsgesetz: **§ 33 Mindestwasserführung**: "Das Aufstauen eines oberirdischen Gewässers oder das Entnehmen oder Ableiten von Wasser aus einem oberirdischen Gewässer ist nur zulässig, wenn die Abflussmenge erhalten bleibt, die für das Gewässer und andere hiermit verbundene Gewässer erforderlich ist, um den Zielen des § 6 Absatz 1 und der §§ 27 bis 31 zu entsprechen (Mindestwasserführung)." **§ 34 Abs. 1** (continuity): dams may be permitted only "wenn durch geeignete Einrichtungen und Betriebsweisen die Durchgängigkeit des Gewässers erhalten oder wiederhergestellt wird". **§ 35 Abs. 1**: "Die Nutzung von Wasserkraft darf nur zugelassen werden, wenn auch geeignete Maßnahmen zum Schutz der Fischpopulation ergriffen werden." § 35 Abs. 3: the authority checks whether hydro is possible at existing weirs and publishes the result | [V 2026-11-29] https://www.gesetze-im-internet.de/whg_2009/__33.html (also `__34`, `__35`) |
| Länder guidelines | e.g. Baden-Württemberg *Mindestabfluss* guideline, Bayern *Restwasser* guideline; values per plant in the permit | UNVERIFIED |
| EEG | higher feed-in tariffs for hydro tied to ecological improvements (residual flow, fish passage) | UNVERIFIED |
| water registers | *Wasserbuch* per Land: permits with residual flow and design flow; generally not open data | UNVERIFIED |
| MaStR hint | `MinderungStromerzeugung`: "Auflagen, die zur Minderung der Stromerzeugung führen?" (boolean); true on 4,732 of 8,593 units in operation | [V 2026-11-29] |

Consequence: in Germany a `diverted` reach usually has a known *kind* of flow (residual flow, rising to natural flow
minus the design flow when the plant runs at capacity, natural when the plant is off) but no numbers. Label it, and
let the flow axis say when the river is high enough for the intake to spill.

## 6. Gaps and fallbacks

| gap | effect | fallback |
|---|---|---|
| no intake positions in any register; in Bayern the LfU weir layer marks 3,474 diversion weirs but does not link them to plants [V 2026-11-29] (corrected 2026-11-29: was "no intake positions anywhere") | bypass start uncertain | Bayern: nearest upstream `Ausleitungsbauwerk` on the same `GEW_KNZ`; elsewhere OSM headrace or tunnel geometry; first weir upstream; `approx` confidence |
| MaStR units ≤ 30 kW net without coordinates (Bayern 2,073 units) [V 2026-11-29] | tiny plants unpaired | OSM plants and mill races (`usage=headrace`); they rarely dewater a whitewater reach |
| design flow and residual flow not open | `take` unknown | `take = 1` flag; Länder bypass layers where they exist |
| AMBER types and heights inconsistent; LfU Bayern layer without heights [V 2026-11-29] | weir hazard and portage counts uneven | Länder layers; DEM step at the structure (axis 01 notes LiDAR steps that are weirs) |
| LfU Bayern barriers are CC BY-SA 4.0 [V 2026-11-29] | derived per-reach columns published on the site would take the share-alike term | keep LfU-derived columns in a separate, CC BY-SA file; or derive only internal flags (owner decision, Q6) |
| Saarland not in AMBER | barrier gap | OSM; Saarland's own layer |
| release calendars | manual; the Oker table is weekly HTML [V 2026-11-29] | operator pages, clubs, gauges |
| cross-border rivers (Inn, Salzach, Saalach, Lech from Austria; Elbe, Eger/Ohře and Neisse with Czechia) | foreign plants upstream | Austrian and Czech registers (playbook; Czechia file) |

## 7. Gotchas

1. **MaStR has units, not plants.** A plant (`NameKraftwerk`) has several units (`Einheit`); group by plant name and
   position before pairing with a weir. `NameKraftwerk` is filled on only a third of units (2,884 of 8,593)
   [V 2026-11-29], so group by position too.
2. **The MaStR position is the unit, i.e. the powerhouse**, never the intake. An `Ausleitungskraftwerk` sits at the
   bottom of its bypass.
3. **Privacy cut-off: ≤ 30 kW**, by the unit's power (MaStRV § 15 Abs. 1: "höchstens 30 Kilowatt"); in the data no
   unit with `Nettonennleistung` ≤ 30 kW has coordinates and 4,836 of 4,837 above it do [V 2026-11-29] (corrected
   2026-11-29: was "< 30 kW"). Units at exactly 30 kW (289 by net power) are unlocated.
4. **Type vocabularies differ by Land** (AMBER: dams vs weirs swapped in Sachsen-Anhalt; no dams in Bayern or BW). The
   LfU Bayern layer has no dam class at all; large dams come from the reservoir list and OSM.
5. **Bypass reaches are runs.** Many German whitewater classics run on spill or residual flow below diversion weirs.
   Do not exclude `diverted` from new leads in Germany without a known-run check (playbook Q4).
6. **Weirs are lethal.** Low-head weirs with towbacks are a main cause of paddling deaths; the weir count per run is
   a safety and quality signal, not only a hydro one (axis 08 item 15).
7. **Navigable rivers are weir chains** (Main, Neckar, Mosel, Saale, Lahn, Ruhr): impounded, not runs.
8. **Mill races and canals** capture routed flow in the DEM (playbook G13); OSM has 9,310 canal segments in tunnels
   in the box.
9. **Artificial courses** (Augsburg Eiskanal, Markkleeberg, Hohenlimburg and others; UNVERIFIED list) are fed by
   canals or pumps: exclude them from labels and from hydro classes.
10. **Licences per Land** differ (DL-DE-BY-2.0, DL-DE-ZERO-2.0, CC BY 4.0, and **CC BY-SA 4.0 for the LfU Bayern
    barrier and gauge-site layers** [V 2026-11-29]); MaStR needs the Bundesnetzagentur credit with the dl-de/by-2-0
    note and the dataset URI.
11. **CRS**: Länder data in ETRS89 / UTM 32N or 33N (EPSG:25832, 25833), older Gauss-Krüger (EPSG:31466-31469). The
    LfU Bayern barrier attributes still carry Gauss-Krüger zone 4 coordinates [V 2026-11-29].
12. **Drinking-water reservoirs** (Talsperren) are closed to boats and their catchments protected (axis 08).
13. **The MaStR export is UTF-16 XML** in one 3.3 GB zip, in a new format since 01.10.2025 [V 2026-11-29]. Read the
    hydro members by HTTP range request; do not assume the older open-MaStR column names (camelCase) match.
14. **`ArtDesZuflusses` is empty on 13 % of units in operation** (Bayern 9 %) [V 2026-11-29]: treat empty as unknown,
    not as `Flusskraftwerk`.

## 8. Open questions for the owner

| # | question |
|---|---|
| 1 | The hosts listed in the first pass are reachable now (www.marktstammdatenregister.de, download.marktstammdatenregister.de, www.govdata.de, www.lfu.bayern.de, www.harzwasserwerke.de, www.eea.europa.eu, api.figshare.com, www.nature.com checked [V 2026-11-29]). Keep them allowed for the pipeline? |
| 2 | Accept the MaStR export as a pipeline input (3.3 GB zip; the hydro members are 2 MB by range request), parsed by our own reader or by `open-mastr` (AGPL-3.0: used as a tool, not shipped)? |
| 3 | In Germany, label `diverted` reaches but keep them in new leads unless the plant is large or the evidence is strong (playbook Q4)? |
| 4 | Count weirs per run as a hazard and quality signal (playbook Q9)? |
| 5 | Which Länder first? Bayern, Baden-Württemberg, Sachsen, Thüringen, Niedersachsen/Sachsen-Anhalt (Harz) hold most whitewater (axis 04). Bayern now has verified hydro (MaStR) and barrier (LfU) sources. |
| 6 | (new) The LfU Bayern barrier layer is CC BY-SA 4.0. Publish columns derived from it (weir count, intake flags) under CC BY-SA in a separate file, use it internally only, or ask the LfU? |
| 7 | (new) AMBER: use only the figshare atlas v1 (CC BY 4.0, 2021) for anything published, and the 2025 export internally, until AMBER answers the EEA "copyright-protected" label? |

## 9. Sources

Accessed 2026-11-29.

Verification pass [V 2026-11-29]:
- MaStR download page: https://www.marktstammdatenregister.de/MaStR/Datendownload (export list, sizes, "Lizenz:
  Datenlizenz Deutschland – Namensnennung – Version 2.0"); export of the day (HEAD and range reads of 4 members):
  https://download.marktstammdatenregister.de/Gesamtdatenexport_20261129_26.2.zip ; documentation:
  https://www.marktstammdatenregister.de/MaStRHilfe/files/gesamtdatenexport/Dokumentation%20MaStR%20Gesamtdatenexport.zip ;
  Impressum and usage terms: https://www.marktstammdatenregister.de/MaStR/Startseite/Impressum .
- MaStRV § 15: https://www.gesetze-im-internet.de/mastrv/__15.html ; licence text: https://www.govdata.de/dl-de/by-2-0 .
- WHG §§ 33-35: https://www.gesetze-im-internet.de/whg_2009/__33.html , `__34.html`, `__35.html`.
- LfU download services: https://www.lfu.bayern.de/umweltdaten/geodatendienste/index_download.htm ; Querbauwerke:
  https://www.lfu.bayern.de/umweltdaten/geodatendienste/pretty_downloaddienst.htm?dld=querbauwerke.xml and
  https://www.lfu.bayern.de/gdi/dls/daten/querbauwerke/querbauwerke_epsg4258_shp.zip (read).
- LfU state reservoirs: https://www.lfu.bayern.de/wasser/staatliche_wasserspeicher/index.htm ; hydro at state
  reservoirs: https://www.lfu.bayern.de/wasser/wasserkraft/weitere_aspekte/index.htm .
- AMBER licence: https://www.nature.com/articles/s41586-020-3005-2 (Data availability);
  https://api.figshare.com/v2/articles/12629051 ; EEA map page:
  https://www.eea.europa.eu/en/analysis/maps-and-charts/man-made-river-barriers-in ; EEA catalogue URL (302 to
  https://amber.international/european-barrier-atlas/).
- Oker canoe times: https://www.harzwasserwerke.de/infoservice/sport-und-freizeit/kanufahren/ ; TU Clausthal canoe
  group: https://www.rainriders.tu-clausthal.de/en/river-description/directions ; operator brochure:
  https://www.harzwasserwerke.de/wp-content/uploads/2023/10/die-okertalsperre.pdf .
- DKV rule list (Stand November 2018, Wupper, Agger): https://www.kanu-bayern.de/storage/download/2019/Befahrungsregeln_2019.pdf ;
  DKV database (Isar entries): https://efb.kanu-efb.de/befahrungsregeln/index (one query).
- Energie-Atlas Bayern (site reached, layer not read): https://www.energieatlas.bayern.de .

First pass:
- AMBER export: https://storage.googleapis.com/amber-exports/1751967734649-amber-project-data.zip (V-probe; 27 MB,
  2025-07-08); `ramber`: https://github.com/AnthonyBasooma/ramber.
- MaStR schema from the official XSD: https://raw.githubusercontent.com/OpenEnergyPlatform/mastr-docs/main/linkml/mastr.yml ;
  open-MaStR docs: https://raw.githubusercontent.com/OpenEnergyPlatform/open-MaStR/production/docs/dataset.md ,
  `.../docs/advanced.md`, `.../README.rst` (V-doc).
- PyPSA powerplantmatching config (MaStR extract `dataversion-2026-08-16`, capacity threshold 0.05 MW):
  https://raw.githubusercontent.com/PyPSA/powerplantmatching/master/powerplantmatching/package_data/config.yaml (V-probe).
- JRC hydro-power database: https://github.com/energy-modelling-toolkit/hydro-power-database (V-probe).
- WRI GPPD v1.3.0: https://github.com/wri/global-power-plant-database (V-probe).
- Overture Maps `2026-10-21.0`, DE box 5.8-15.1 E, 47.2-55.1 N (V-probe; ODbL).
- Cross-axis: [`04-flow-floods.md`](04-flow-floods.md) (Restwasser, Länder gauges), [`08-access-law.md`](08-access-law.md)
  (Oker releases, weirs, closures), [`10-model-transfer.md`](10-model-transfer.md) (release runs Oker, Wupper, Rur;
  diverted reaches), [`01-terrain.md`](01-terrain.md) (weir steps in the DEM), [`02-hydrography.md`](02-hydrography.md).
- UNVERIFIED (not checked in either pass): the Länder portals other than Bayern, the DTK list, Wasserverband
  Eifel-Rur, Talsperrenbetrieb Sachsen-Anhalt, LTV Sachsen, WSV/BfG, WISE.

## Verification log (2026-11-29)

**Checked: 27 facts or datasets** (Bayern first), by direct requests to the primary hosts; 4 web searches for the
Oker, Wupper, Bavarian reservoirs and Länder barrier layers.

- MaStR (11): download URL and daily schedule; export size (3,318,533,238 bytes) and format (UTF-16 XML, version 26.2,
  new since 01.10.2025); quarterly exports; licence dl-de/by-2-0 on every export; licence text and attribution
  elements (govdata.de); Impressum copyright line; field names of `EinheitenWasser`; `Zuflussart` catalogue (724, 725,
  726); privacy rule in MaStRV § 15 and in the data; counts for Germany and Bayern (status, type, flow type, size,
  coordinates, plant names, `MinderungStromerzeugung`). Read by HTTP range request: 4 zip members, about 2 MB; the full
  export was not downloaded.
- AMBER licence (4): Nature data statement, figshare licence field and files, EEA map page "copyright-protected", EEA
  catalogue redirect.
- Bayern LfU (5): Querbauwerke service, licence (CC BY-SA 4.0) and credit, the four layers (records, fields,
  function and type counts), CRS quirk; state reservoirs (27).
- WHG §§ 33-35 (3).
- Releases and release-dependent rules (4): Oker (operator page, 6.5 m³/s, weekly table), Wupper (no release found;
  gauge rule), Agger (5 m³/s minimum release rule), Isar at Krün (DKV entries).

**Changed:** hydro unit count (was 7,000-8,000 UNVERIFIED; now 8,593 in operation); privacy rule (was < 30 kW; now
≤ 30 kW by MaStRV § 15); field names (PascalCase in the export); "no intake positions anywhere" (Bayern has 3,474
diversion weirs); Oker (daily peak-load operation published weekly, not set weekends); Wupper release claim flagged as
unsupported; AMBER licence quotes added (both sides); Bayern barrier source (LfU, CC BY-SA 4.0, no heights) and
reservoir list added; `MinderungStromerzeugung` judged too common to be a hint; new gotchas 13 and 14; new owner
questions 6 and 7.

**Still unverified, and why:** other Länder barrier and hydro layers (Bayern first; not probed); Energie-Atlas Bayern
layer (JavaScript app; not read); national Talsperren count and DTK list (not reached); Rur, Bode, Weißeritz, Eder
releases (not checked); the Walchensee history; WFD/WISE pressure codes and the federal-waterway layers (not checked);
the licence of the 2025 AMBER export (not stated anywhere found); Bayern *Restwasser* guideline and EEG rules (not
read); the MaStR SOAP API terms (needs registration, not attempted).

**Readiness:** unchanged at **Workable with gaps**, better founded for Bayern. Against the playbook must-haves for
Bayern: M2 (register with positions and capacity) and M3 (diversion type) are met by MaStR for units above 30 kW;
M1 (inventory to ±100 m) is met by the LfU layer, but without heights; M5 (licence) holds for MaStR (dl-by) and
AMBER v1 (CC BY 4.0), while the LfU layer is share-alike (owner question 6); M4, M6 and M7 are not yet done.
