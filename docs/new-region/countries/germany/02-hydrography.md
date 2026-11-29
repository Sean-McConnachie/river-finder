# Germany: hydrography and reference river networks (axis 02)

Researched 2026-11-29 for porting river-finder. The NZ reference is
[`../new-zealand/02-hydrography.md`](../new-zealand/02-hydrography.md); the generic checklist is in
[`../../02-hydrography.md`](../../02-hydrography.md).

**Read first.** The first pass could not reach German portals and rested on prior knowledge. A **verification pass
on 2026-11-29** (log at the end) opened the primary pages, capabilities documents, licence texts and data samples
for Bayern first, then Baden-Württemberg and Sachsen, and the federal level. Facts it probed carry
**[V 2026-11-29]**; the rest keep their old tag. Still unreachable from this session: `land.copernicus.eu` and
`sdi.eea.europa.eu` (tunnel closed; EU-Hydro and WISE stay [S]), `gdk.gdi-de.org` (tunnel closed; the BGR and
Bayern catalogues were used instead), and the Thüringen portals (`geoportal.thueringen.de`, `tlubn.thueringen.de`
answer scripted requests with a bot-protection challenge). Tags:

| Tag | Meaning |
|---|---|
| **[V 2026-11-29]** | probed on 2026-11-29 in the verification pass: page, licence text, capabilities document or data sample opened (URL in the row or in the log) |
| **[V]** | read directly in the first pass: Overture / OSM samples only |
| **[S]** | confirmed by a search-engine summary of the provider's page (page not opened) |
| **[U]** | **UNVERIFIED**: prior knowledge to mid-2026; the reason is given where the verification pass could not check it |

## Recommended sources

Germany has **no single national network like REC2** (topology + catchment areas + names, open). Hydrography is
mapped by the 16 Länder survey offices (ATKIS) and, separately, by the Länder water agencies (water-management
networks with the Gewässerkennzahl and catchment-area registers). For the **Bayern pilot** the two halves are both
open and joinable by the Gewässerkennzahl [V 2026-11-29].

| Role (main report §1) | Recommendation | Why |
|---|---|---|
| Reference network for topology (R3-R5, R13) | **ATKIS Basis-DLM per Land, used directly** (Bayern: `AX_Gewaesserachse` **plus** `AX_Gewaesserstationierungsachse` inside river polygons, and `L_57901_WasserlaufUnsicher_BY` / `L_57004_Sickerstrecke` from the "Basis-DLM plus" GeoPackage); **EU-Hydro v1.3** only for the foreign upstream catchments (corrected 2026-11-29: was "INSPIRE HY-N per Land, or EU-Hydro") | In an 8 x 6 km Bayern sample the axes are noded and oriented: interior nodes are 266 pass-through, 123 sources, 91 confluences (2 in, 1 out), 1 split, 40 dead ends, and no node has 2 inflows and no outflow; `fliessrichtung = true` ("Vektoren sind in Fließrichtung digitalisiert") on all 512 axes [V 2026-11-29]. Of the 40 dead ends, 16 end at a river polygon and all 16 sit exactly on a node of the stationing axis, which runs through the polygon; 5 end at lakes, 5 are intermittent, 14 end on fans or sinks [V 2026-11-29]. INSPIRE HY-N is not offered in the Bayern or Baden-Württemberg open-data product lists [V 2026-11-29]; its noding stays [U]. EU-Hydro has `OBJECT_ID` → `NEXTDOWNID` topology, 1:30,000 [S] (host unreachable today) |
| Catchment areas for validation (R1, R6) | **Bayern: "Verzeichnis der Bach- und Flussgebiete in Bayern"** (LfU Gewässerverzeichnis, `tab_alle.xlsx`): 16,173 sub-catchments to the 6th Kennzahl level, each with area in Bayern, outside Bayern and total (km²) and the main stem's length [V 2026-11-29]. **Gauge catchment areas**: LfU gauge shapefile, 591 gauges with `einzugsgeb` (km²) and river km [V 2026-11-29]. Other Länder: their registers [U] | Official areas on official divides. The Bayern sub-catchments were derived from a DGM50 and adjusted by hand to the water lines and TK25 contours (Stand 2016); the notes warn of errors in karst, on the Munich gravel plain, at canals and in piped reaches, and diversions are not split [V 2026-11-29]. Independent of our DGM1, not of terrain in general. ATKIS lines carry no cumulative area (no area attribute in the BY sample or the BW export) [V 2026-11-29]; EU-Hydro [U] |
| Tile inflows at national borders (R2) | **The Bayern register's "outside Bayern" areas** for the size of the foreign headwaters, plus EU-Hydro (or HydroSHEDS / MERIT) for their geometry | The register gives, for example, Isar 8,964.6 km² total (982.4 km² outside Bayern), Loisach 1,088.2 (153.4 outside), Lech 3,919.4 (1,339.4 outside), Inn 26,071.9 (18,012.4 outside) [V 2026-11-29]. The LfU marks the outside shares as "keine amtlichen Daten" (taken from neighbours' registers where available) [V 2026-11-29]. Other border rivers (Rhine, Moselle, Saar, Sauer, Rur, Elbe, Neisse, Großer Regen) [U] |
| Lines and names (R7, R8, R14) | **ATKIS Basis-DLM** `AX_Gewaesserachse` (axis lines) with the name, Gewässerkennzahl and Widmung from the composite object `AX_Wasserlauf`; `AX_Fliessgewaesser` (polygons) | Positional accuracy: LGL states **±3 m for key linear objects (for example roads)**; no figure for water lines was found [V 2026-11-29]. Name on 50 % of axis length and Gewässerkennzahl on 99 % in the BY sample; name on 27 % and GKZ on 60 % of BW axis segments [V 2026-11-29]. Second name (`zweitname`), not-perennial flag (`hydrologischesMerkmal` 2000), width class and flow direction exist [V 2026-11-29]; the ditch class does not (see gotcha 3) |
| Join key | **Gewässerkennzahl (GKZ)** (LAWA Richtlinie für die Gebiets- und Gewässerverschlüsselung 2005), zero-padded to 19 characters in the BY and BW exports [V 2026-11-29]; WFD water-body codes (WISE) [S] | Links ATKIS axes, the Bayern register, the gauges (`flusskilom`), the structure survey (`gewkz_k`) and WFD status [V 2026-11-29 for the Bayern datasets]. OSM carries it as `ref:fgkz` in places [V]. |
| Lakes (R10) | Basis-DLM `AX_StehendesGewaesser` (with `seekennzahl`, `widmung`, `wasserspiegelhoeheInStehendemGewaesser`) [V 2026-11-29]; `AX_Wasserspiegelhoehe` points | The level attribute was set on 2 of 16 lake polygons in the BY sample, and the box had no `AX_Wasserspiegelhoehe` point [V 2026-11-29]. Levels for DEM holes need the DEM or another source. Reservoirs: dams axis. |
| Sea (R11) | Basis-DLM `AX_Meer` / coastline [U]; EU-Hydro coastline [S] | The Wadden Sea and tidal estuaries need a mean-high-water line, not a height threshold. Not needed for the Bayern pilot. |
| Gazetteer | BKG **GN250** (Geographische Namen 1:250 000), dl-de/by-2-0, CSV 17 MB / Shape 48 MB (18 Sep 2026) [V 2026-11-29]; names in Basis-DLM | National; for display and for matching guide names. |

## Dataset table: national, federal and EU-wide

| Dataset | Provider | URL | Coverage | Scale | Attributes | Access | Licence + attribution | Dates | Tag |
|---|---|---|---|---|---|---|---|---|---|
| **ATKIS Basis-DLM** (AAA model), Gewässer group | AdV standard; produced by each Land survey office | https://www.adv-online.de (standard); Länder portals below | Germany, per Land | 1:10,000-1:25,000 content; **±3 m** for key linear objects such as roads (LGL BW) [V 2026-11-29] | `AX_Gewaesserachse` (REO, line): `breiteDesGewaessers` (BRG: 3, 6, 12 m classes), `fliessrichtung` (FLR), `hydrologischesMerkmal` (HYD; 2000 = not perennial), `hatDirektUnten` (HDU, layering), link `istTeilVon` to the ZUSO `AX_Wasserlauf` / `AX_Kanal`, which hold `name`, `zweitname`, `gewaesserkennzahl`, `widmung` (WDM: 1310 federal waterway, 1320 1st order by Land law, 1330 2nd order, 1340 3rd order) [V 2026-11-29]. Flattened exports (BKG Shape, Bayern GeoPackage "plus") copy the ZUSO fields onto the axis [V 2026-11-29]. `funktion` (FKT) exists in the BKG Shape schema but was empty on all 415,879 BW axes (corrected 2026-11-29: was "FKT: river, canal, ditch, brook"). Also `AX_Fliessgewaesser`, `AX_StehendesGewaesser`, `AX_Gewaessermerkmal` (springs, waterfalls), `AX_Wasserspiegelhoehe`, `AX_Gewaesserstationierungsachse` (GKZ, name, type 2000 / 3001 / 3002) [V 2026-11-29] | NAS (XML); Shape in the BKG layout (`gew01_l` water lines, `gew01_f` polygons); Bayern also GeoPackage and WFS 2.0 [V 2026-11-29] | Per Land: Bayern CC BY 4.0, Baden-Württemberg and Sachsen dl-de/by-2-0 [V 2026-11-29]; others [U]. Attribution per Land (Bayern "Bayerische Vermessungsverwaltung – www.geodaten.bayern.de"; BW "Datenquelle: LGL, www.lgl-bw.de, dl-de/by-2-0") [V 2026-11-29] | Bayern NAS and GeoPackage weekly, Shape monthly; BW 4 times a year [V 2026-11-29] | [V 2026-11-29] for BY, BW, SN; [U] other Länder |
| INSPIRE Hydrography (HY-N network, HY-P physical waters) | Länder (from Basis-DLM) | via https://www.geoportal.de [U] | per Land | as Basis-DLM | `WatercourseLink`, `HydroNode`, `flowDirection`, `geographicalName` [U] | WFS / Atom download services [U] | as above [U] | — | [U]: not listed among the open-data products of Bayern (`geodaten.bayern.de/opengeodata/json/opengeodata_produkte.json`) or BW (`opengeodata.lgl-bw.de/assets/config/local/odp-products.json`) [V 2026-11-29]; `gdk.gdi-de.org` unreachable. Not needed: the Basis-DLM itself is noded and oriented in the BY sample |
| **DLM250** (Gewässer layers) | BKG | https://gdz.bkg.bund.de ; files at https://daten.gdz.bkg.bund.de/produkte/dlm/dlm250/aktuell/ | Germany | 1:250,000 | ATKIS-OK250 7.1.2; Gewässerkennzahl [U] | Shape "Ebenen" 293 MB, NAS "kompakt" 234 MB, WFS; no login [V 2026-11-29] | **dl-de/by-2-0**; "© GeoBasis-DE / BKG (year of last download) dl-de/by-2-0", with links to bkg.bund.de and the licence on a website [V 2026-11-29] | yearly; Stand 31.12.2025, files of 17 Jun 2026 [V 2026-11-29] | [V 2026-11-29] |
| Basis-DLM, nationwide | BKG | https://daten.gdz.bkg.bund.de/produkte/dlm/ | Germany | as Basis-DLM | as Basis-DLM | **not in the BKG open-data directory** (it lists CLC5, DLM1000, DLM250, LB-DE and LBM-DE only) [V 2026-11-29] (corrected 2026-11-29: was "may be open since the HVD rule") | — | — | [V 2026-11-29]; download per Land |
| **GN250** | BKG | https://daten.gdz.bkg.bund.de/produkte/sonstige/gn250/aktuell/ | Germany | 1:250,000 points | names, feature class, second names [U] | CSV 17 MB, Shape 48 MB; yearly editions back to 1997 [V 2026-11-29] | **dl-de/by-2-0**, "© BKG (year) dl-de/by-2-0, Datenquellen: …" [V 2026-11-29] | 18 Sep 2026 [V 2026-11-29] | [V 2026-11-29] |
| **EU-Hydro River Network v1.3** | Copernicus Land Monitoring Service (EEA) | https://land.copernicus.eu/en/products/eu-hydro/eu-hydro-river-network-database | Europe in 35 basins (incl. DE and its foreign catchments) | **1:30,000** lines from 2006-2012 imagery; EU-DEM (25 m) drainage merged into `River_Net_l` [S] | `OBJECT_ID`, `NEXTDOWNID`, `NEXTUPID`; layers `River_Net_l`, `Canals_l`, `Ditches_l`, inland water, coastline; v1.3 fixed topology in several basins [S]; names, Strahler [U] | GDB per basin; **EU Login** needed to download [S] | Copernicus free and open; attribution "© European Union, Copernicus Land Monitoring Service <year>, European Environment Agency (EEA)" [U] | **Nov 2020**; an update project exists [S] | [S]; not verifiable today: `land.copernicus.eu` and `sdi.eea.europa.eu` closed the tunnel / did not resolve |
| **WISE WFD reference spatial data sets** (river water bodies) | EEA, from German reporting | https://sdi.eea.europa.eu (v1.9 report linked below) | DE river water bodies | lines from the Länder networks [U] | `euSurfaceWaterBodyCode` (e.g. `DEBY_...` [U]), name, river basin district; WISE URIs [S] | GeoPackage, ESRI REST [S] | EEA reuse (CC BY 4.0) [U] | 2022 cycle, public v1.9 Sept 2025 [S] | [S]; host unreachable today |
| WasserBLIcK | BfG (federal-Länder WFD platform) | https://www.wasserblick.net | Germany | — | WFD reporting data, water bodies, river basin districts [U] | JavaScript portal; reachable, content not read by script [V 2026-11-29] | [U] | 2021/22 reports [U] | [U] |
| Geoportal der BfG | Federal Institute of Hydrology | https://geoportal.bafg.de | Germany | 1:250k-1:1M [U] | catchments, gauges, federal waterways, Hydrological Atlas of Germany [U] | the portal ("GGInA") logs visitors in with guest rights; no directory listing under `/inspire/` [V 2026-11-29] | [U] | — | [U] |
| Federal waterways (Bundeswasserstraßen) | WSV / GDWS | WMS https://via.bund.de/wsv/bwastr/wms | federal waterways | [U] | "topologisch verknüpftes Netz der Bundeswasserstraßen (VerkNet BWaStr)": waterway names and ident numbers, kilometres, waterway classes, WSV districts [V 2026-11-29] | WMS [V 2026-11-29]; a WFS at the same path returns 404; vector download [U] | **dl-de/zero-2-0** ("frei verfügbar") [V 2026-11-29] | — | [V 2026-11-29] for the WMS; length (~7,300 km) and DBWK2 scale [U] |
| Pegelonline (gauges, water levels) | WSV | https://www.pegelonline.wsv.de | federal waterway gauges | points | gauge catchment area, levels | REST API (`/webservices/rest-api/v2/stations.json` answers) [V 2026-11-29] | dl-de/zero-2-0 [U] (flow axis checks it) | live | [U] (flow axis) |
| Gewässerkennzahl (GKZ) | LAWA scheme (Richtlinie 2005); codes kept by the Länder | https://www.lawa.de [U] | Germany | — | hierarchical decimal code: first digit = main basin (1 Danube, 2 Rhine, 4 Weser, 5 Elbe [V 2026-11-29]; 3 Ems, 6 Oder, 7 Meuse, 9 coastal rivers [U]); **even digits = the whole catchment of a tributary, odd digits = intermediate areas; numbering runs 1 (source) to 9 (mouth)**, so areas can be summed downstream [V 2026-11-29, LfU notes]. Bayern example: Donau 1, Isar 16, Loisach 162 [V 2026-11-29] | in Länder networks, registers, ATKIS (`gewaesserkennzahl`) | — | — | [V 2026-11-29] (Bayern notes); full basin list [U] |

## Dataset table: Länder

Each Land has two kinds of source: the **survey office** (ATKIS Basis-DLM, open-data portal) and the **water agency**
(water-management network with GKZ, river stationing and catchment registers). Rows marked [U] were not checked:
the verification pass covered Bayern, Baden-Württemberg and Sachsen; Thüringen's portal blocks scripted requests.
The EU High-Value Datasets rule (Regulation (EU) 2023/138) was not re-read [U]; in practice Bayern, BW and Sachsen
publish their Basis-DLM openly, while the national copy at BKG is not open (table above).

| Land | CRS (UTM zone) | Survey office / ATKIS portal | Water-agency network and registers | Licence (to check) |
|---|---|---|---|---|
| Baden-Württemberg (BW) | 32 (`.prj` ETRS89 / UTM 32N) [V 2026-11-29] | LGL, https://opengeodata.lgl-bw.de: Basis-DLM statewide only, NAS (1.4 GB) or Shape (`bdlm_bw_shp.zip`, 775 MB, Aktualität 2026-10-02), 4 updates a year; OGC API Features (beta, ldproxy and pygeoapi) with ALKIS and Basis-DLM [V 2026-11-29] | LUBW **AWGN** (Amtliches Wasserwirtschaftliches Gewässernetz, 1:10,000, with GKZ and catchments) [U] | Basis-DLM **dl-de/by-2-0**, "Datenquelle: LGL, www.lgl-bw.de, dl-de/by-2-0" (licence PDF in the zip) [V 2026-11-29]; AWGN [U] |
| Bayern (BY) | 32 (all BY downloads EPSG:25832; WFS also serves 25833, 4258, 4326, 3857) [V 2026-11-29] | LDBV, https://geodaten.bayern.de/opengeodata: Basis-DLM statewide as NAS 7.1.2 (2.2 GB, weekly), **GeoPackage "Basis-DLM plus"** (1.9 GB, weekly; flat model with ZUSO attributes on each object, Bayern extensions `_BY`) and BKG-layout Shape (1.34 GB, monthly); WFS 2.0 `https://geoservices.bayern.de/wfs/v1/ogc_atkis_basisdlm.cgi` (no paging; `NAMESPACES=xmlns(adv,http://www.adv-online.de/namespaces/adv/gid/7.1)` needed in filters) [V 2026-11-29] | LfU **FGN25** axes (GKZ levels 1-6, from ATKIS 2023) and **EZG25** catchments (levels 1-6, 2016, name, Gebietskennzahl, "Fläche in BY [km²]") in the WMS `https://www.lfu.bayern.de/gdi/wms/wasser/grundlagen_fliessgewaesser` only; no download service listed [V 2026-11-29]. **Gewässerverzeichnis** tables (`/wasser/gewaesserverzeichnisse/doc/tab_alle.xlsx`, 2.6 MB) with areas inside / outside Bayern [V 2026-11-29] (corrected 2026-11-29: the Bayern register is the "Verzeichnis der Bach- und Flussgebiete", not a "Gewässerkundliches Flächenverzeichnis") | ATKIS **CC BY 4.0** [V 2026-11-29]. LfU FGN25 / EZG25, gauges and barriers (`querbauwerke`) **CC BY-SA 4.0**, "Datenquelle: Bayerisches Landesamt für Umwelt, www.lfu.bayern.de" [V 2026-11-29] (corrected 2026-11-29: was CC BY 4.0 for all of Bayern). Licence of `tab_alle.xlsx` not stated in the file or notes [U] |
| Berlin (BE) | 33 [U] | Geoportal Berlin (FIS-Broker) | SenUMVK water network | dl-de/zero-2-0 [U] |
| Brandenburg (BB) | 33 [U] | LGB, geobasis-bb.de | LfU "Gewässernetz Brandenburg" (1:10,000) | dl-de/by-2-0 [U] |
| Bremen (HB) | 32 [U] | GeoInformation Bremen | SKUMS | CC BY 4.0 [U] |
| Hamburg (HH) | 32 [U] | LGV, Transparenzportal | BUKEA | dl-de/by-2-0 [U] |
| Hessen (HE) | 32 [U] | HVBG, gds.hessen.de | HLNUG Gewässerkundliches Flächenverzeichnis, GewISS | dl-de/zero-2-0 [U] |
| Mecklenburg-Vorpommern (MV) | 33 [U] | LAiV, GAIA-MV | LUNG water network | CC BY 4.0 [U] |
| Niedersachsen (NI) | 32 [U] | LGLN, opengeodata.lgln.niedersachsen.de | NLWKN water network | CC BY 4.0 [U] |
| Nordrhein-Westfalen (NW) | 32 [U] | Geobasis NRW, opengeodata.nrw.de | LANUK **GSK3** (Gewässerstationierungskarte: GKZ and river km) | dl-de/zero-2-0 [U] |
| Rheinland-Pfalz (RP) | 32 [U] | LVermGeo RLP | LfU RLP water network, Flächenverzeichnis | dl-de/by-2-0 [U] |
| Saarland (SL) | 32 [U] | LVGL | LUA | dl-de/by-2-0 [U] |
| Sachsen (SN) | 33 (file names `…_33<Rechtswert>_…`) [V 2026-11-29] | GeoSN, https://www.geodaten.sachsen.de ("Offene Geodaten", batch download): Basis-DLM NAS and Shape for all of Sachsen, also DLM50 [V 2026-11-29] | LfULG Fließgewässernetz, catchments [U] | **dl-de/by-2-0**, commercial use allowed (GeoSN FAQ) [V 2026-11-29] |
| Sachsen-Anhalt (ST) | 32 [U] | LVermGeo ST | LHW | dl-de/by-2-0 [U] |
| Schleswig-Holstein (SH) | 32 [U] | LVermGeo SH | LfU SH | CC BY 4.0 [U] |
| Thüringen (TH) | 32 [U] | TLBG, geoportal.thueringen.de (`www.geoportal-th.de` redirects there) [V 2026-11-29] | TLUBN | dl-de/by-2-0 [U]: the portal answers scripted requests with a bot-protection page (Link11 / Friendly Captcha), so nothing could be read [V 2026-11-29] |

Whitewater is concentrated in Bavaria (Alps and the Bavarian Forest), Baden-Württemberg (Black Forest), Saxony
(Erzgebirge), NRW and Hesse (Sauerland, Eifel), Lower Saxony (Harz) and Thuringia. Start there.

## What the OSM samples show [V]

Overture `base/water`, release 2026-11-18.0, read today:

| Box (about 0.25° x 0.15°) | River / stream / canal lines | Named | Intermittent | Notes |
|---|---:|---:|---:|---|
| Sauerland, NRW (7.90-8.15 E, 51.10-51.25 N) | 3,539 | 1,517 | 88 | 23 lines with `ref:fgkz` (the Gewässerkennzahl); 9 `source=nrw atlas DTK10` |
| Erzgebirge, Saxony / Czech border (12.90-13.15 E, 50.45-50.60 N) | 1,699 | 328 | 335 | 461 `source=dibavod` on the Czech side; 21 `alt_name:cs` |
| Harz, Lower Saxony (10.45-10.70 E, 51.70-51.85 N) | 1,981 | 815 | 269 | traced from imagery and historic maps |
| Upper Lusatia, Saxony (14.30-14.50 E, 51.15-51.30 N) | 683 | 287 | 12 | **306 ditches**; 245 lines with an **Upper Sorbian** name (`names.common.hsb`) |
| Bavarian Alps, Isar (11.35-11.60 E, 47.45-47.62 N) | 1,234 | 195 | **296** | 26 waterfall features |
| Swabian Alb, Danube sink (8.70-8.90 E, 47.90-48.00 N) | 512 | 177 | 98 | **292 ditches**; one line with `canoe=yes` and the note "Pegel oft zu niedrig zum befahren" ("gauge often too low to paddle") |

OSM density in Germany is high and fairly even. The Gewässerkennzahl appears only sporadically.

### ATKIS sample, Bayern (Grainau / Eibsee / Hammersbach, EPSG:25832 box 648000-656000 E, 5257000-5263000 N) [V 2026-11-29]

Read from the Bayern WFS on 2026-11-29 (about 1.5 MB of GML in all).

| Feature type | Objects | Findings |
|---|---:|---|
| `AX_Gewaesserachse` | 512 (84.6 km) | BRG 3 m on 495, 6 m on 17; `fliessrichtung = true` on 512; `hydrologischesMerkmal = 2000` (not perennial) on 44; noding and orientation as in "Recommended sources"; no axis inside the Loisach polygon |
| `AX_Wasserlauf` (ZUSO, no geometry) | 256 linked | all `widmung = 1340` (3rd order); GKZ on 254, name on 78; 50 % of axis length named, 99 % with GKZ |
| `AX_Gewaesserstationierungsachse` | 68 (17.7 km) | GKZ and name (Loisach 21, Eibsee 10, …); 10.8 km of it inside river polygons, against 0.3 km of `AX_Gewaesserachse`; its nodes close all 16 polygon gaps |
| `AX_Fliessgewaesser` / `AX_StehendesGewaesser` | 3 / 16 | lake polygons with `seekennzahl`; water level on 2 |
| `AX_Gewaessermerkmal` | 57 | points: springs (Quelle) and waterfalls (Wasserfall) |

The Bayern "Basis-DLM plus" data model (`geodaten.bayern.de/odd/m/3/pdf/basisdlm_plus_datenmodell.pdf`, 18 Dec 2023)
adds Bayern-only Widmung values **"Wildbach"** (torrent) and "wasserwirtschaftlich untergeordnet", a technical name
(`TEB`, for example fish passes), a layering field (`LZE`: −2 to +2, under or above ground), **`L_57004_Sickerstrecke`**
(losing reaches) and **`L_57901_WasserlaufUnsicher_BY`** (uncertain, GKZ-only, fictitious and piped connections)
[V 2026-11-29].

## Coverage gaps and fallbacks

- **Catchment areas**: no national open product carries cumulative areas on a fine network [U nationally]. In
  Bayern the Gewässerverzeichnis gives total areas (including foreign shares) for 16,173 sub-catchments to the 6th
  Kennzahl level, joinable to ATKIS by GKZ [V 2026-11-29]; its polygons (EZG25) are WMS-only [V 2026-11-29]. Other
  Länder: their registers [U]; EU-Hydro and CCM2 as uniform but older alternatives; MERIT Hydro / Hydrography90m for a
  global check.
- **Foreign headwaters**: Alpine Rhine and Lake Constance (CH, AT, LI), Inn (CH, AT), **Isar and Loisach (rise in
  Tyrol)**, Lech (AT), Saalach and Salzach (AT), Moselle, Saar, Sauer (FR, LU), Rur (BE), Elbe and Lusatian Neisse
  (CZ), Großer Regen (CZ) [U]. For the Bavarian rivers the register quantifies the outside shares (Isar 11 %, Loisach
  14 %, Lech 34 %, Inn 69 % of the total area) [V 2026-11-29]. Use EU-Hydro or a cross-border DEM (terrain axis) for
  the geometry.
- **Land borders**: each Land maps its own network; lines may not be edge-matched at Land borders [U].
- **Wide rivers in Bayern**: no `AX_Gewaesserachse` inside river polygons; take the stationing axis there
  [V 2026-11-29]. Whether other Länder export axes inside polygons is open (BW has a 12 m width class on axes, so
  probably yes) [U].

## Gotchas (Germany)

1. **Sixteen schemas and portals.** ATKIS is one standard (AAA / NAS), but Land exports differ in format, date and
   licence: Bayern offers NAS, a flattened GeoPackage with Bayern extensions, BKG-layout Shape and a WFS; BW offers
   NAS and BKG-layout Shape statewide plus a beta OGC API; Sachsen NAS and Shape [V 2026-11-29]. The water agencies'
   networks differ more.
2. **Two UTM zones**: ETRS89 / UTM 32N (EPSG:25832) in most Länder, 33N (EPSG:25833) in Berlin, Brandenburg,
   Mecklenburg-Vorpommern and Saxony (Bayern and BW 32, Sachsen 33 [V 2026-11-29]; others [U]). Older water data may
   still be in DHDN / Gauss-Krüger (EPSG:31466-31469): the Bayern register's map links use EPSG:31468 extents
   [V 2026-11-29]. Heights: DHHN2016 [U] (the LfU gauge file still labels some datums "DHHN12" [V 2026-11-29]).
3. **Ditches and drains** are dense in the lowlands and in Lusatia (45 % of the sampled Lusatian lines) [V]. ATKIS
   axes **do not carry a ditch class**: `funktion` is empty on every BW axis, and the Bayern axis model has no such
   field (corrected 2026-11-29: was "drop them by class (`FKT` ditch)") [V 2026-11-29]. Use the canal object
   (`AX_Kanal`, `OBJART_Z` 44003), `widmung`, `hydrologischesMerkmal`, width, name and, in Bayern, the "Wildbach" and
   "wasserwirtschaftlich untergeordnet" values; OSM `ditch` / `drain` as a cross-check.
4. **Karst transfer**: the Danube sinks between Immendingen and Fridingen and reappears at the Aachtopf, in the Rhine
   basin [U]. DEM routing keeps it in the Danube. The Franconian Jura and the Paderborn plateau also have losing
   streams [U]. Flag from geology; in Bayern also from `L_57004_Sickerstrecke` [V 2026-11-29]. The Bayern register
   warns that its divides are least reliable in karst [V 2026-11-29].
5. **Canals across divides**: the Main-Danube Canal crosses the European watershed, with water moved from the Danube
   basin to the Main [U]; also the Mittelland, Dortmund-Ems, Elbe-Lübeck and Kiel canals. Mill races (Mühlgräben) split
   flow along many rivers. The Bayern register does not split diversions [V 2026-11-29].
6. **Tides**: tidal water reaches the Geesthacht weir on the Elbe (~140 km inland), Bremen on the Weser and the
   Herbrum weir on the Ems [U]; the Wadden Sea has 2-4 m tides [U]. Land below sea level (polders, the
   Neuendorf-Sachsenbande depression at ~−3.5 m) [U] must not become sea: use the coastline and connectivity, not
   `SEA_MAX_Z` / `TIDAL_MAX_M` (`nz1m.py:74-75`).
7. **Names change along a river**: Ammer → Ammersee → **Amper**; Brigach + Breg → Donau; Fränkische Saale vs Saale.
   `models.norm_river` drops parentheses (`Ammer (Amper)` → `ammer`) and, worse, every non-ASCII letter (`Große Mühl`
   → `gro e m hl`, `Wörnitz` → `w rnitz`; tested in the first pass). It needs Unicode folding (ä → a or ae, ß → ss),
   German generic words (Bach, Fluss, Ache, Aach, Graben, Kanal, Wasser, Beke, Siepen; in the Bayern Alps also
   **Laine**: Kammerlaine, Degernlaine, Dürerlaine in the sample [V 2026-11-29]) and fork words (Große / Kleine,
   Weiße / Schwarze / Rote, Obere / Untere, Wilde, Fränkische). The BW Shape is cp1252-encoded, not UTF-8
   [V 2026-11-29].
8. **Minority languages**: Upper Sorbian (`hsb`) and Lower Sorbian (`dsb`) names in Saxony and Brandenburg (in OSM
   [V]; in Basis-DLM as the second name `ZNM` [U]); North Frisian and Danish in Schleswig-Holstein [U]. `ZNM` is set
   on 0.2 % of BW axes [V 2026-11-29].
9. **Impounded rivers**: Main, Neckar, Mosel, Saar and others are chains of weirs (WSV); Bavarian alpine rivers have
   diversions (e.g. the Isar at Krün [U]). Dams axis.
10. **Licences**: dl-de/by-2-0 requires naming the provider, the licence with a link to its text, a reference to the
    dataset and a note that the data were changed (text read in the LGL copy) [V 2026-11-29]; dl-de/zero-2-0 needs
    nothing [U]; CC BY 4.0 (Bayern ATKIS) needs attribution, a licence link and a change note [V 2026-11-29]. All three
    allow commercial use [V 2026-11-29 for dl-de/by and CC BY], so no NC constraint in Germany. **But the Bayern LfU
    water datasets (FGN25 / EZG25, gauges, barriers) are CC BY-SA 4.0** [V 2026-11-29]: published columns derived from
    them take the share-alike terms (corrected 2026-11-29: was "several Länder use CC BY 4.0" without an SA case).
11. **Gewässerkennzahl**: one hierarchical code, but its depth and digits below the basin level are Land-specific,
    and canals and ditches may share codes [U]. Bayern recoded in 2016, so new codes sometimes differ from the 1978
    codes [V 2026-11-29]. Use it as a join key, not as topology.
12. **ATKIS axes are noded and oriented, but not complete** (corrected 2026-11-29: was "cartographic … flow direction
    is a flag that can be missing"): in the Bayern sample every axis has `fliessrichtung = true` and confluences are
    noded, but the axes stop at the banks of rivers mapped as polygons; the connection runs through
    `AX_Gewaesserstationierungsachse` [V 2026-11-29]. Build the graph from both, add the Bayern "unsicher" and
    "Sickerstrecke" lines, then check orientation against the DEM as `linz.stream_order` does for LINZ.

## Open questions (Germany)

1. ~~Länder ATKIS / INSPIRE or EU-Hydro for the first region?~~ For Bayern: **ATKIS Basis-DLM** (open, noded,
   oriented) with the Bayern register for areas [V 2026-11-29]; EU-Hydro only for foreign headwaters. Confirm.
2. Which Länder first (Bavaria and Baden-Württemberg for the Alps and the Black Forest; Saxony; NRW)?
3. Foreign headwaters: a cross-border DEM, or EU-Hydro inflows at the border? (The Bayern register already gives the
   foreign areas.)
4. Validation target: the Bayern register's total area per Gebietskennzahl (16,173 units, 2016) and the 591 LfU
   gauge areas, instead of a REC2-like per-segment area?
5. Show Sorbian names next to German ones?
6. **New**: accept **CC BY-SA 4.0** for columns derived from the LfU water datasets (register areas, gauges,
   barriers), or keep them internal (validation only) and publish only CC BY / dl-de data?
7. **New**: the licence of the Bayern register table (`tab_alle.xlsx`) is not stated; treat it like EZG25 (CC BY-SA
   4.0)? Only the owner may ask the LfU.
8. Allow the hosts still blocked: `land.copernicus.eu`, `sdi.eea.europa.eu`, `gdk.gdi-de.org`, and decide whether
   Thüringen (bot-protected portal) is checked by hand.

## Sources

Opened on 2026-11-29 in the verification pass ([V 2026-11-29]):

- Bayern open data: product list https://geodaten.bayern.de/opengeodata/json/opengeodata_produkte.json ; terms
  https://www.geodaten.bayern.de/odd/m/3/html/nutzungsbedingungen.html ; Basis-DLM plus data model and format
  description https://geodaten.bayern.de/odd/m/3/pdf/basisdlm_plus_datenmodell.pdf ,
  https://geodaten.bayern.de/odd/m/3/pdf/basisdlm_plus_datenformatbeschreibung.pdf ; download sizes (headers only)
  https://geodaten.bayern.de/odd/m/2/basisdlm/nas/nas_712.zip , …/plus/by_basisdlm_plus.zip , …/bkg_shape/bkg_shape_712.zip ;
  WFS https://geoservices.bayern.de/wfs/v1/ogc_atkis_basisdlm.cgi (GetCapabilities; GetFeature samples of the types above)
- LfU Bayern: WMS https://www.lfu.bayern.de/gdi/wms/wasser/grundlagen_fliessgewaesser (capabilities, GetFeatureInfo);
  CSW records https://geoportal.bayern.de/csw/gdi?REQUEST=GetRecordById&ID=ac2df7c9-345b-4a27-923b-6ef90aa62516 (FGN25),
  …ID=1f24d395-8975-4cd0-af1a-89e97d3d78e9 and …ID=d7ac1330-f598-4505-8f9d-a14dd828aa52 (EZG25 levels 6 and 5);
  service lists https://www.lfu.bayern.de/umweltdaten/geodatendienste/index_download.htm and …/index_wms.htm ;
  Gewässerverzeichnis https://www.lfu.bayern.de/wasser/gewaesserverzeichnisse/bf_gebiete/index.htm ,
  https://www.lfu.bayern.de/wasser/gewaesserverzeichnisse/doc/tab_alle.xlsx ,
  https://www.lfu.bayern.de/wasser/gewaesserverzeichnisse/doc/erlaeuterung.pdf (Stand 20.06.2018); gauges
  https://www.lfu.bayern.de/gdi/dls/pegel.xml and its shapefile
- Baden-Württemberg: https://opengeodata.lgl-bw.de/assets/config/local/odp-products.json ; central directory and
  members (licence PDF, `Meta-BasisDLM.txt`, `Aktualitaet.txt`, `gew01_l.dbf`, `gew01_l.prj`) of
  https://opengeodata.lgl-bw.de/data/bdlm/bdlm_bw_shp.zip (read by byte ranges, about 8 MB)
- Sachsen: https://www.geodaten.sachsen.de/batch-download-4719.html (product configuration),
  https://www.geodaten.sachsen.de/haufig-gestellte-fragen-4464.html
- Thüringen: https://www.geoportal-th.de/ → https://geoportal.thueringen.de/ (bot-protection page only)
- BKG: https://gdz.bkg.bund.de/index.php/default/digitale-geodaten/digitale-landschaftsmodelle/digitales-landschaftsmodell-1-250-000-ebenen-dlm250-ebenen.html ;
  https://sgx.geodatenzentrum.de/web_public/gdz/lizenz/deu/nutzungsbedingungen_dlm250.pdf ;
  https://sgx.geodatenzentrum.de/web_public/gdz/lizenz/deu/nutzungsbedingungen_gn250.pdf ;
  directory listings https://daten.gdz.bkg.bund.de/produkte/dlm/ , …/dlm/dlm250/aktuell/ , …/sonstige/gn250/aktuell/
- WSV: https://via.bund.de/wsv/bwastr/wms?SERVICE=WMS&REQUEST=GetCapabilities ; https://www.pegelonline.wsv.de/webservices/rest-api/v2/stations.json
- Reachable but not readable by script: https://www.wasserblick.net , https://geoportal.bafg.de

Accessed 2026-11-29 by search-engine summary (pages not opened) in the first pass:

- EU-Hydro River Network Database: https://land.copernicus.eu/en/products/eu-hydro/eu-hydro-river-network-database ; user guide https://land.copernicus.eu/en/technical-library/eu-hydro_user_guide/@@download/file ; metadata v1.3 https://sdi.eea.europa.eu/catalogue/copernicus/api/records/393359a7-7ebd-4a52-80ac-1a18d5f3db9c
- EU-Hydro topology fields (object_id, nextdownid): https://www.nature.com/articles/s41597-022-01787-4
- EU-Hydro review and update, use cases: https://land.copernicus.eu/en/products/eu-hydro/eu-hydro_d1_usecases_requirements_v1-0_forpub.pdf/@@download/file
- WISE WFD reference spatial data sets v1.9 (Sept 2025): https://sdi.eea.europa.eu/catalogue/api/records/708ff467-f737-4bc0-89bb-0ec8160e8727/attachments/WISE_WFD_ReferenceSpatialDataSets_2025-09%20v1.9.pdf ; reporting help https://cdr.eionet.europa.eu/help/WFD/WFD_780_2022
- CCM2: https://data.jrc.ec.europa.eu/collection/ccm · ECRINS: https://www.eea.europa.eu/data-and-maps/data/european-catchments-and-rivers-network
- Overture Maps 2026-11-18.0 `theme=base/type=water` (read directly): s3://overturemaps-us-west-2/release/2026-11-18.0/
- Still not accessed ([U]): AdV https://www.adv-online.de ; Geoportal.de https://www.geoportal.de (reachable, not used) ; LAWA https://www.lawa.de ; EU HVD Regulation 2023/138 https://eur-lex.europa.eu/eli/reg_impl/2023/138/oj ; the Länder portals other than BY, BW, SN

## Verification log (2026-11-29)

**What was checked.** 47 facts probed directly (Bayern 24, Baden-Württemberg 6, Sachsen 3, Thüringen 1, federal 13):
the Bayern and BW open-data product lists and licence texts, the Bayern WFS capabilities and a GML sample of seven
feature types, the Bayern data model, the LfU WMS / CSW records, the Bayern register table and notes, the LfU gauge
shapefile, the BW Shape archive (licence file, metadata and the 415,879-row water-line table, read by byte ranges),
the Sachsen product configuration and FAQ, the BKG product pages, licence PDFs and download directories, and the
WSV waterway WMS. Downloads stayed under 50 MB each (largest: the BW `gew01_l.dbf` member, 7.3 MB compressed).

**What changed (12 corrections).**

1. Reference network: ATKIS Basis-DLM is itself noded and oriented (BY sample); recommend it directly instead of
   INSPIRE HY-N, which neither Bayern nor BW lists as an open product.
2. Wide rivers: in Bayern the axes stop at river polygons; the stationing axis closes the network (16 of 16 gaps).
3. `FKT` is empty on axes (BW) and absent from the Bayern axis model: ditches cannot be dropped by class.
4. Names, GKZ and Widmung sit on the composite object `AX_Wasserlauf` in NAS / WFS, not on the axis.
5. Flow direction is set on 100 % of axes (BY 512 / 512, BW 415,878 / 415,879), not "a flag that can be missing".
6. The national Basis-DLM is not in BKG's open-data directory; download per Land.
7. Bayern's register is the "Verzeichnis der Bach- und Flussgebiete" (Gewässerverzeichnis, 16,173 units, with areas
   inside and outside Bayern), not a "Gewässerkundliches Flächenverzeichnis".
8. Bayern LfU water datasets are CC BY-SA 4.0, not CC BY 4.0; ATKIS (LDBV) is CC BY 4.0.
9. FGN25 / EZG25 are WMS-only (no download service), and EZG25 areas count only the Bayern share.
10. ±3 m is LGL's figure for key linear objects such as roads; no figure for water lines was found.
11. Positional, format and update facts for BY / BW / SN replaced the [U] Länder rows.
12. DLM250 size and date (293 MB, Stand 31.12.2025) and GN250 files (CSV 17 MB, Shape 48 MB) replaced the
    estimates.

**Still unverified and why.** EU-Hydro v1.3 (download, EU Login, fields, licence) and WISE: `land.copernicus.eu`
and `sdi.eea.europa.eu` closed the tunnel or did not resolve. INSPIRE HY-N per Land: not in the BY / BW lists, and
`gdk.gdi-de.org` was unreachable. Thüringen: bot-protection page. LUBW AWGN, LfULG network and the other 12 Länder:
not reached in the time box (Bayern first). Licence of the Bayern register table: not stated. GKZ basin digits 3, 6,
7, 9; the HVD regulation text; tidal limits; federal waterway length and vector download (WFS 404).

**Readiness and recommendation.** The axis rating stays **"Workable with gaps"** nationally (16 schemas; no
national per-segment areas; EU-Hydro unverified). For the **Bayern pilot** it rises to **"Workable"**: an open
(CC BY 4.0), noded and oriented network with GKZ on 99 % of length, and an official area register by GKZ with the
Austrian shares. Two new conditions: build the network from axes plus stationing axes, and decide on CC BY-SA for
LfU-derived columns (open question 6). Recommended source changes from "INSPIRE HY-N or EU-Hydro" to **"ATKIS
Basis-DLM per Land + Länder GKZ register; EU-Hydro for foreign headwaters only"**.
