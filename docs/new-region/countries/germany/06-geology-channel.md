# Germany: geology and channel form (axis 06)

Pilot-country findings for rock type and channel form. Main axis report (requirements, class set, global fallbacks):
[`../../06-geology-channel.md`](../../06-geology-channel.md); NZ reference:
[`../new-zealand/06-geology-channel.md`](../new-zealand/06-geology-channel.md). Researched on 2026-11-29.

**Evidence marks.** **[V 2026-11-29]** = probed in the verification pass on 2026-11-29 (licence text, metadata
record, capabilities document or data opened; URL in the row or in the log at the end). **S** = confirmed by
web-search results that quote or summarise the provider's page or metadata record (first pass; page not opened).
**UNVERIFIED** = background knowledge; the reason is given where the verification pass could not check it. The
verification pass covered the federal maps (BGR), Bayern, Baden-Württemberg and Sachsen; Thüringen's portals answer
scripted requests with a bot-protection page, and the other Länder were not reached in the time box.

## 1. Recommendation

| Need | Use | Why |
|---|---|---|
| Lithology per reach, whole country | BGR **GÜK250** (Geologische Übersichtskarte 1:250 000), **base layer** (`guek250_Basislayer_poly_v03`), classes from its INSPIRE / CGI lithology URIs | seamless "Inselkarte", the digital successor of the GÜK200; shapefile download without login (157 MB) [V 2026-11-29]; every petrography entry carries INSPIRE `LithologyValue` URIs, ages as INSPIRE geochronologic names, and genesis (process, environment) [V 2026-11-29]; one lookup of about 60 CGI terms assigns 97 % of the base-layer area to an `rf_lith` class (section 2.3) [V 2026-11-29]; same scale as the NZ map |
| National background, cross-border | BGR GK1000 and the EGDI 1:1M map (main report) | for borders with Czechia, Austria, Switzerland, France. GK1000 is old (data sheet "Bearbeitungsstand 10.2003", Lambert conformal conic on the International 1924 ellipsoid) [V 2026-11-29] |
| Detail where the whitewater is | **Bayern: LfU dGK25** (digital geological map 1:25 000), open CC BY 4.0, seamless with one Generallegende, GeoPackage download (435 MB) [V 2026-11-29]. Baden-Württemberg: LGRB GeoFachdaten BW Geologie (GK50), seamless, dl-de/by-2-0 [V 2026-11-29]. Saxony, Thuringia, NRW IS GK100, Lower Saxony and Saxony-Anhalt (Harz): UNVERIFIED | the Bayern legend names a main rock (`Petrografie_1`) for 98 % of its 3,138 units, 189 distinct values [V 2026-11-29]; use for the pilot's wall-rock and boulder questions and to validate GÜK250 classes (corrected 2026-11-29: was "only if downloadable, open and seamless … all UNVERIFIED") |
| Consolidation, karst, permeability | BGR **HÜK250** (Hydrogeologische Übersichtskarte 1:250 000) | fields `VF` consolidation (Lockergestein / Festgestein), `HA` cavity type (Poren / Kluft / Kluft-Karst / Kluft-Poren), `GC` geochemical type (silikatisch, karbonatisch, sulfatisch, …), `kf` permeability classes, `Litho`, `I_CompMat1` (INSPIRE material) [V 2026-11-29] (corrected 2026-11-29: attribute names were UNVERIFIED) |
| River type (geology + substrate) | **LAWA Fließgewässertypen** per WFD river water body | the upland types encode "siliceous vs calcareous" and "coarse vs fine bed material" (UNVERIFIED details); the LfU uses type names such as "Fließgewässer der Kalkalpen" and "Fließgewässer der Granitregion" on its structure pages [V 2026-11-29]; a downloadable Bayern type layer was not found (UNVERIFIED) |
| Trained channels, weirs | **Gewässerstrukturkartierung** (structure classes 1-7, Länder data); **Bayern GSK Flgw 2023**, GeoPackage 32 MB, CC BY 4.0 [V 2026-11-29] | Germany's rivers are heavily engineered; an artificial box section is not a gorge. Use the bed score (`gbettwert`) and the special flags (`sp_eig00`: impoundment, piped, dry) rather than the total score, which includes the floodplain (section 2.4) |
| Channel form | 1 m sections on the Länder DGM1 (terrain axis) | the 1 m keep list needs LiDAR; Bayern's DGM1 is listed as open data under CC BY 4.0 [V 2026-11-29]; other Länder: terrain axis |

Whitewater geology to expect (illustrative, UNVERIFIED; the known-runs axis owns the list): Alpine limestone and
dolomite gorges (Kalkalpen: Partnach, Loisach and Ammer area, Saalach), Alpine foreland molasse and Nagelfluh
conglomerate, crystalline boulder rivers in the Bavarian Forest (Wolfsteiner Ohe, Große Ohe, Ilz), Black Forest
granite and gneiss (Murg, Alb, Wehra) and the Wutach gorge through Muschelkalk and Buntsandstein, Harz granite
and greywacke (Oker, Ecker, Bode, Ilse, Selke), Erzgebirge gneiss and phyllite (Zschopau, Weißeritz, Flöha,
Preßnitz), Frankenwald and Rhenish Massif slate and greywacke (Höllental of the Selbitz, Sauerland, Eifel Rur),
Elbe Sandstone (Polenz, Kirnitzsch). Spot checks [V 2026-11-29]: GÜK250 in the Garmisch box (10.9-11.3 E,
47.4-47.6 N) returns mostly "pure carbonate sedimentary rock", mass-wasting deposits and glacial sand and gravel;
dGK25 at three points returns Hauptdolomit (Nördliche Kalkalpen), a Pleistocene-Holocene rock-avalanche deposit
("Bergsturzmasse") and Moldanubian gneiss / diatexite (Bavarian Forest).

## 2. Datasets

### 2.1 Federal (BGR) and national

| Name | Provider | URL | Coverage | Scale | Attributes / legend | Access | Vector download? | Licence + attribution | Dates |
|---|---|---|---|---|---|---|---|---|---|
| GÜK250 | Bundesanstalt für Geowissenschaften und Rohstoffe (BGR) | download https://download.bgr.de/bgr/Geologie/GUEK250/shp/guek250.zip ; MapServer https://services.bgr.de/arcgis/rest/services/inspire_ge/guek250/MapServer ; WMS https://services.bgr.de/wms/geologie/guek250/ ; metadata (BGR CSW) https://geoportal.bgr.de/smartfindersdi-csw/api?request=GetRecordById&service=CSW&version=2.0.2&outputSchema=http://www.isotc211.org/2005/gmd&elementSetName=full&id=0f2e1b5b-fc02-4491-a12b-2178473f5c84 | Germany (seamless "island" map) | 1:250 000 | **Base layer** (`guek250_Basislayer_poly_v03`, 166,633 polygons) and **overlay layer** (`guek250_Ueberlagerungslayer_poly_v03`, 14,854 polygons, 32,789 km², "in der Regel geringmächtige quartäre Deckschichten"); polygons carry `einheit_id`, `pet_id`, `gen_id`, `strat_id`; lookup tables `guek250_petrographie_v03.xlsx` (3,323 entries: full and short text, Symbolschlüssel codes, up to 8 INSPIRE materials with `LithologyValue` URIs and roles), `…_genese_v03.xlsx` (process, environment, milieu with INSPIRE URIs), `…_stratigraphie_v03.xlsx` (ages with INSPIRE `GeochronologicEraValue` URIs, lithostratigraphy), `…_zusatzangaben_v03.xlsx` (thickness notes) [V 2026-11-29]. Map frame: see gotcha 1 | shapefile zip (EPSG:25832, 157 MB, 31 May 2022, `shape_v03`), WMS, ArcGIS REST query (max 2,000 records per request) [V 2026-11-29]; INSPIRE GE GML via Atom (S) | **yes** [V 2026-11-29] | The BGR metadata record states both the BGR AGB / GSTC and "Dieser Datensatz kann gemäß der Nutzungsbestimmungen für die Bereitstellung von Geodaten des Bundes (GeoNutzV) genutzt werden" (`geoNutz/20130319`) [V 2026-11-29]. GeoNutzV text read: free for all commercial and non-commercial purposes; may be copied, changed, combined with other data and built into products in public networks (§ 2); source notes must be kept and changes marked (§ 3) [V 2026-11-29]. The GSTC shipped in the zip forbid publishing modified works, **but Art. 3 applies them only "where no other regulations … (in particular GeoNutzV)" apply** [V 2026-11-29]. Citation: "Datenquelle: GÜK250 (WMS), (c) BGR, Hannover, 2019" (WMS) [V 2026-11-29]. Schleswig-Holstein's own GÜK250 copy is DL-DE-BY-2.0 (S) | metadata dates 2019-04-01 (creation), 2021-02-08 (revision); zip 2022-05-31 [V 2026-11-29] (corrected 2026-11-29: was "first release about 2019", unverified) |
| GK1000 (Geologische Karte der Bundesrepublik Deutschland 1:1 000 000) | BGR | https://download.bgr.de/bgr/Geologie/GK1000/shp/gk1000.zip (also PDF, JPG, TIFF, GeoTIFF); metadata …&id=1C60DDA9-EF73-47B9-9ED7-FCD22B3226C1 | Germany | 1:1M | chronostratigraphic and lithological units; GK1000-1GE is the OneGeology-Europe version (S) | shapefile 64 MB (files of 2013), WMS [V 2026-11-29]; INSPIRE GML (S) | yes [V 2026-11-29] | GeoNutzV per the BGR record [V 2026-11-29]; citation "Datenquelle: GK1000, (c) BGR Hannover, 2014" [V 2026-11-29] | data sheet "Bearbeitungsstand 10.2003", Lambert conformal conic, International 1924 ellipsoid [V 2026-11-29] |
| GÜK200 | BGR with the Länder surveys | https://www.bgr.bund.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Deutschland/GUEK200/guek200_node_en.html ; WMS `services.bgr.de/wms/geologie/guek200/` [V 2026-11-29: capabilities read] | Germany + neighbours, 55 sheets | 1:200 000 | stratigraphy, petrography and genesis (S) | shapefile, WMS, TIFF/JPEG scans, print (S) | yes (S) | WMS: BGR AGB, citation "Datenquelle: GÜK200, (C) BGR, Hannover, 2015" [V 2026-11-29]; GeoNutzV (S); TU Dresden mirror "No License Provided" (S) | superseded by GÜK250, sheets stay available (S) |
| GK2000 | BGR | https://www.bgr.bund.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Deutschland/GK2000/gk2000_node_en.html | Germany | 1:2M | overview | download (UNVERIFIED) | UNVERIFIED | GeoNutzV (UNVERIFIED) | |
| HÜK250 (Hydrogeologische Übersichtskarte 1:250 000) | BGR and Länder surveys (SGD) | https://download.bgr.de/bgr/Grundwasser/HUEK250/shp/huek250.zip ; WMS https://services.bgr.de/wms/grundwasser/huek250/ ; metadata …&id=61ac4628-6b62-48c6-89b8-46270819f0d6 | Germany | 1:250 000 | 66,117 polygons; `HE` / `HE_Bez` hydrogeological unit, `GA` rock kind (Sediment 91 %, Metamorphit 4.5 %, Magmatit 3.9 % of area), `VF` consolidation (Lockergestein 54 %, Festgestein 46 %), `HA` cavity type (Poren 54 %, Kluft 33 %, Kluft/Karst 9.4 %, Kluft/Poren 3.5 %), `GC` geochemistry (silikatisch 66 %, silikatisch/karbonatisch 17 %, karbonatisch 11 %, sulfatisch 3.8 %), `kf` permeability class, `LChar`, `Litho`, `Strat1/2`, `I_olderAge`, `I_CompMat1` [V 2026-11-29] | shapefile 110 MB (EPSG:25832), WMS [V 2026-11-29] | yes [V 2026-11-29] | GeoNutzV per the BGR record; citation "HÜK250 v1.0.3, (C) BGR & SGD 2019" [V 2026-11-29]; notes of use: a "Hinweiskarte" for 1:200,000 and smaller [V 2026-11-29] | version 1.0.3, 16 Oct 2019 [V 2026-11-29]; flow axis too |
| BÜK200 / BÜK1000 (soil maps) | BGR | via BGR Geoportal (UNVERIFIED) | Germany | 1:200k / 1:1M | soil units, texture | WMS, shapefile (UNVERIFIED) | UNVERIFIED | GeoNutzV (UNVERIFIED) | flow axis (flood response) |
| WHYMAP WOKAM (karst) | BGR, KIT, IAH, UNESCO | https://services.bgr.de/arcgis/rest/services/grundwasser/whymap_wokam/MapServer | global | 1:25M | carbonate and evaporite outcrops (S) | MapServer, PDF, data download (S) | yes (UNVERIFIED) | "© BGR" only (S) | 2017 |
| LAWA Fließgewässertypen (biocoenotic river types) | Länder water authorities via LAWA; national map at UBA (UNVERIFIED) | WasserBLIcK / Geoportal.WasserBLIcK; EEA WISE WFD spatial data (UNVERIFIED URLs; `www.wasserblick.net` is a JavaScript portal and `sdi.eea.europa.eu` was unreachable on 2026-11-29) | WFD river water bodies (in Germany streams of about 10 km² catchment or more: **UNVERIFIED**); Bayern has 915 river water bodies, 27,975 km (S, LfU tables) | water-body lines | 25 types (Pottgiesser & Sommerhäuser, revised 2018; UNVERIFIED revision year), for example 1.1 / 1.2 Alpine limestone brooks / small rivers, 2.1 / 2.2 Alpine foreland, 3.1 / 3.2 young-moraine foreland, 5 coarse-material siliceous upland brooks, 5.1 fine-material siliceous upland brooks, 6 fine-material calcareous, 7 coarse-material calcareous upland brooks, 9 / 9.1 siliceous / calcareous upland rivers, 9.2 large upland rivers, 10 gravel-dominated streams (all UNVERIFIED) | download per Land and via EEA WISE (UNVERIFIED) | yes (UNVERIFIED) | EEA reuse policy (CC BY 4.0) for WISE; Länder DL-DE-BY-2.0 (UNVERIFIED) | WFD cycles 2016, 2022 (UNVERIFIED) |
| Gewässerstrukturkartierung (hydromorphological structure) | Länder water authorities; LAWA method (Verfahrensempfehlung 2019 for small and medium rivers; UNVERIFIED); Bayern: own Kartieranleitung (LfU 2018) [V 2026-11-29] | Bayern: https://www.lfu.bayern.de/gdi/daten/wasser/gsk/gsk_flgw_2023_gpkg.zip ; WMS https://www.lfu.bayern.de/gdi/wms/wasser/gsk_fliessgewaesser [V 2026-11-29]; other Länder (for example ELWAS NRW) UNVERIFIED | Bayern: all WFD-reportable natural rivers incl. heavily modified ones; 270,018 sections, 26,976 km [V 2026-11-29] | **100 m sections** (Bayern on-site method) [V 2026-11-29] | Bayern public set: `gew_nam`, `gewkz_k` (GKZ), `wdm` (order), `absch_nr`, `datum`, `sp_eig00` (special property), `gesamtwert` (1 unchanged … 7 completely changed, 99 not rated), `gskgestx`, `gbettwert` (bed), `auewert` (floodplain), `w_hp1`-`w_hp7` (7 main parameters); the 28 single parameters and photos only on request [V 2026-11-29] | GeoPackage 32 MB, WMS [V 2026-11-29] | Bayern yes [V 2026-11-29] | Bayern **CC BY 4.0**, "Datenquelle: Bayerisches Landesamt für Umwelt, www.lfu.bayern.de"; the notes ask for "Gewässerstrukturkartierung Fließgewässer, Bayerisches Landesamt für Umwelt, Datenstand GSK2023" [V 2026-11-29]; others UNVERIFIED | Bayern mapped 2014-2018, updated 2022-2024 (86 % of sections dated 2015-2016) [V 2026-11-29]; dams/hydro axis also needs it |
| LBM-DE (Digitales Landbedeckungsmodell) | Bundesamt für Kartographie und Geodäsie (BKG) | https://daten.gdz.bkg.bund.de/produkte/dlm/ (folders `lbm-de_2021`, `lbm-de_2024`) [V 2026-11-29] | Germany | 1 ha MMU (UNVERIFIED) | land cover + land use | download, no login [V 2026-11-29] | yes | DL-DE-BY-2.0 (UNVERIFIED) | 2021 and 2024 editions present [V 2026-11-29]; alternative to CORINE |
| CORINE Land Cover 2018, Copernicus HRL, Riparian Zones | Copernicus / EEA | land.copernicus.eu (unreachable on 2026-11-29) | Europe | 100 m / 10 m | land cover | download (registration) | yes | Copernicus free and open (UNVERIFIED) | |
| EGDI 1:1M surface geology | EuroGeoSurveys | https://www.europe-geology.eu (UNVERIFIED URL); metadata https://egdi.geology.cz | Europe | 1:1M | harmonised INSPIRE/CGI lithology, age | WMS/WFS | per country | per country (S) | cross-border fallback |

### 2.2 Länder state surveys (whitewater relevance first)

Licence families: DL-DE-BY-2.0 (Datenlizenz Deutschland – Namensnennung 2.0: name the provider, link the licence,
reference the dataset, mark changes; commercial use allowed; text read 2026-11-29), DL-DE-Zero-2.0 (no attribution
needed), CC BY 4.0, or "WMS viewing only, data on request or for a fee". Rows are UNVERIFIED unless marked.

| Land | Survey | Products to check | Viewer / service to check | Status | Whitewater relevance |
|---|---|---|---|---|---|
| Bavaria (BY) | Bayerisches Landesamt für Umwelt (LfU), Geologischer Dienst | **dGK25**: seamless, "generallegendenkonform", polygon layer `GeolEinheit` (`LEGEINHEIT`, `K_TEXT` unit, `L_TEXT_BAY` rock description, `HEAD1-3` supergroup / group / formation, `STRATKL1-2` system / series, `URI` to the BGR thesaurus), line layer `StrukturLn`, sheet layer; legend table `generallegende_by.xlsx` (3,138 units; `Petrografie_1`-`_5`, Bildungsraum / -prozess / -milieu); Stand 09.12.2025 [V 2026-11-29]. **GK500**: shapefile 10 MB (EPSG:25832 or 4258), 134 legend codes, fields `legeinheit`, `kurztext` (unit), `langtext` (rock list), 4th edition 1996 with changes to Feb 2015, cover beds "weitgehend unterdrückt" [V 2026-11-29]. Also WMS dIGK25 (engineering geology), dHK100 (hydrogeology), Geotope, Georisiken [V 2026-11-29]; GK200 page (S) | dGK25 GeoPackage https://www.lfu.bayern.de/gdi/daten/geologie/dgk25/dgk25_gpkg.zip (435 MB zip, 901 MB GeoPackage; the server answers HEAD with 404 but serves GET) and WMS https://www.lfu.bayern.de/gdi/wms/geologie/dgk25 ; GK500 Atom https://www.lfu.bayern.de/gdi/dls/gk500.xml ; UmweltAtlas Bayern (viewer, per-sheet PDF) [V 2026-11-29] | **open, CC BY 4.0**, "Datenquelle: Bayerisches Landesamt für Umwelt, www.lfu.bayern.de"; services free of charge; data not offered by services cost a fee via the LfU Datenstelle [V 2026-11-29] (corrected 2026-11-29: was "believed open (CC BY 4.0)") | **high**: Alps, Bavarian Forest, Frankenwald, Fichtelgebirge |
| Baden-Württemberg (BW) | Landesamt für Geologie, Rohstoffe und Bergbau (LGRB, Regierungspräsidium Freiburg) | **GeoFachdaten BW – Geologie (GK50 / GK-BW)**: seamless, part of GeoLa; built from GK25 sheets (58 % of 332 TK25 sheets), preliminary GK25 (16 %), GK50 (21 %), GK100 South Black Forest (2 %), BK50 (3 %); about 470 Generallegende units, mostly lithostratigraphic; layers `geo_gfl` (units: `NAME`, `KUERZEL`, `GLE`, `LEGTXT`, `LEGBSCH`, **`LITHOL`**, `CHROSTR`, `BILDP`, `BILDR`), `geo_lin`, **`geo_ufl` overlay units > 2 m thick with known substrate** (mostly slope debris and terrace gravel), `geo_tek`; EPSG:25832; readme Oct 2025 [V 2026-11-29]. Overview maps dGKBW M200 / M500 / M1000, derived automatically from GK-BW, as Shapefile and GeoPackage [V 2026-11-29] (corrected 2026-11-29: was "GÜK300/GÜK350") | readmes https://media.lgrb-bw.de/geoportal/docs/readme_dGK50.pdf , …/readme_dGKBW.pdf [V 2026-11-29]; LGRB-Kartenviewer, WMS, an INSPIRE WFS (S); the download page itself was not found (UNVERIFIED) | **DL-DE-BY-2.0**, "Datenquelle: Regierungspräsidium Freiburg - LGRB, https://www.lgrb-bw.de" [V 2026-11-29] (corrected 2026-11-29: was "vector download possibly licensed or fee-based"); fee and download route UNVERIFIED | **high**: Black Forest, Wutach, Swabian Jura (karst) |
| Saxony (SN) | Landesamt für Umwelt, Landwirtschaft und Geologie (LfULG) | GK25, GK50, geological overview map of Saxony 1:400 000 | LUIS Sachsen "Geologische Karten" lists printed maps (ordered through GeoSN) and digital geological map services [V 2026-11-29]; vector download and licence not found | UNVERIFIED (GeoSN base data are dl-de/by-2-0 [V 2026-11-29]; that does not cover LfULG geology) | **high**: Erzgebirge, Elbe Sandstone |
| Thuringia (TH) | Thüringer Landesamt für Umwelt, Bergbau und Naturschutz (TLUBN) | GK25 (digital), GÜK200 Thüringen | Geoportal Thüringen | UNVERIFIED: `tlubn.thueringen.de` and `geoportal.thueringen.de` return a bot-protection page to scripted requests [V 2026-11-29] | medium: Thüringer Wald, Schwarza, Saale tributaries |
| North Rhine-Westphalia (NW) | Geologischer Dienst NRW (GD NRW) | IS GK100 (information system geological map 1:100 000), GK25 sheets; IS GK50 on open.nrw (S) | OpenGeodata.NRW, GEOportal.NRW, ELWAS (water) | open data DL-DE-Zero-2.0 likely (UNVERIFIED) | medium: Sauerland, Eifel (Rur), Bergisches Land |
| Rhineland-Palatinate (RP) | Landesamt für Geologie und Bergbau (LGB) | GÜK300, GK25 (partial) | LGB Kartenviewer | open data likely (DL-DE-BY-2.0) (UNVERIFIED) | medium: Eifel, Hunsrück, Pfälzerwald |
| Hesse (HE) | Hessisches Landesamt für Naturschutz, Umwelt und Geologie (HLNUG) | GK25 sheets, GÜK300 Hessen | GeologieViewer Hessen | unknown | low-medium: Taunus, Rhön, Vogelsberg, Odenwald |
| Lower Saxony (NI) | Landesamt für Bergbau, Energie und Geologie (LBEG) | GK25, GK50 (a seamless GK50 since 2007: S), GÜK500 | NIBIS Kartenserver | open data likely (CC BY 4.0 or DL-DE-BY-2.0) (UNVERIFIED) | medium (Harz only): Oker, Ecker, Söse, Innerste |
| Saxony-Anhalt (ST) | Landesamt für Geologie und Bergwesen (LAGB) | GK25, GÜK400 | Sachsen-Anhalt-Viewer | unknown | medium (Harz only): Bode, Selke, Ilse, Holtemme |
| Saarland (SL) | geological service of the Saarland (UNVERIFIED body) | GK25 | Geoportal Saarland | unknown | low |
| Brandenburg (BB), Mecklenburg-Vorpommern (MV), Schleswig-Holstein (SH), Berlin, Hamburg, Bremen | LBGR, LUNG, LLUR (SH has a GÜK250 copy under DL-DE-BY-2.0: S), city surveys | GÜK300, GK25 | state geoportals | mixed | negligible (lowland) |

Common legend: GÜK250 carries the short petrography in the "Symbolschlüssel Geologie" (SSG) codes, kept online by
the LBEG [V 2026-11-29]; BW keeps its own Symbolschlüssel (2022) [V 2026-11-29]. A shared key helps a dictionary
but does not make the Länder maps seamless across borders.

### 2.3 `rf_lith` mapping tests [V 2026-11-29]

Three legends were tested against the proposed `rf_lith` classes of the main report (§3.2). All three pass M5
(lithology attributed, not only age) and M6 (cover can be told from bedrock).

| Map | Method | Result | Problems found |
|---|---|---|---|
| GÜK250 base layer (national, 377,799 km² of polygons) | first INSPIRE material URI per polygon (`inspire_material1_url`) through a lookup of about 60 CGI terms | 97.0 % of area classed: U_alluvial 61.4 %, S_weak 12.2 %, S_strong 5.9 %, M_foliated 5.2 %, C_carbonate 3.6 %, U_other 3.5 %, M_massive 3.0 %, I_plutonic 1.4 %, V_mafic 0.4 %, V_felsic 0.3 %, P_pyroclastic 0.1 %. Not classed: "compound material" 1.1 %, no petrography 1.0 %, terms not yet in the lookup 0.9 % (glassy igneous rock, ash-tuff-lapillistone, latite, rhyolitoid, syenitoid, foidolite, mylonitic rock, an impact material) | (1) Glacial deposits are coded by grain size (for example "sand, pebble gravel size sediment") with the genesis "deposition by or from moving ice": **`U_glacial` must come from the genesis table, not the material**. (2) Generic terms ("clastic sedimentary rock", "sedimentary rock") need a rule for `S_weak` vs `S_strong`. (3) The first material is the first listed part ("part of"), not always the dominant one. (4) One URL in the table is garbled (`…/impaceu-technicaleneratedMaterial`). The overlay layer (32,789 km²) is 93 % U_alluvial and 5 % U_other |
| GK500 Bayern (70,553 km², 134 codes) | keyword rules on the rock list (`langtext`, else `kurztext`) | 99 % of area assigned, 2 units unmatched (Flugsand, Keratophyr) | a keyword pass misreads mixed units (for example Lower Keuper "Ton- u. Mergelstein mit Sand-…" and Lias read as alluvium, the molasse "Ton, Schluff, Mergel, Sand … alpenrandnah als Festgestein" as unconsolidated); 13 % of the area has the rocks in `kurztext` only. A hand table of 134 rows is needed |
| dGK25 Bayern legend (3,138 units) | value counts of `Petrografie_1` | 3,073 units (98 %) name a main rock, 189 distinct values (top: Kalkstein 385, Sandstein 225, Mergelstein 193, Kies 128, Sand 126, Granit 125, Ton/Schluffstein 113, Gneis 105, Tonschiefer 76, Dolomitstein 72) | a 189-row dictionary maps it; area shares not computed (the 435 MB GeoPackage exceeds this session's download limit) |

## 3. Gaps and fallbacks

| Gap | Fallback |
|---|---|
| Länder maps not open or not seamless | GÜK250 everywhere (same scale as NZ); Länder maps for validation or one pilot Land. Bayern (dGK25, CC BY 4.0) and BW (GK50, dl-de/by-2-0) are open and seamless by legend [V 2026-11-29]; dGK25 still has geometric and attribute mismatches at some sheet edges, which the LfU is fixing [V 2026-11-29] |
| ~~GÜK250 field names and legend not checked~~ | checked 2026-11-29 (sections 2.1 and 2.3); build the `rf_lith` dictionary from the CGI URIs plus the genesis table |
| Lithology described as text lists per unit (for example "Tonschiefer, Grauwacke, Quarzit") | dominant (first) rock for `rf_lith`, plus a share of strong rocks in the list; in GÜK250 use the ordered INSPIRE materials and roles instead of text [V 2026-11-29] |
| Bedrock under Quaternary valley-fill (Auelehm, Talkies) | GÜK250 and the BW GK50 have an **overlay layer** with the substrate in the base layer [V 2026-11-29]: read the base layer for wall rock where an overlay covers it; otherwise the nearest consolidated unit within 500 m (NZ rule) |
| Karst losses | HÜK250 `HA` = Kluft/Karst (9.4 % of Germany) [V 2026-11-29] or carbonate `rf_lith`; Bayern ATKIS `L_57004_Sickerstrecke` (hydrography axis) [V 2026-11-29]; WOKAM as last resort |
| River-type labels only on water bodies of about 10 km² or more | use them for the larger reaches; smaller creeks get no label |
| Structure classes only on WFD rivers | Bayern GSK covers 26,976 km [V 2026-11-29]; smaller creeks get no class |

## 4. Gotchas

1. **The map frame differs by map.** GÜK250: "oberflächennahe Geologie" means formations to 2 m depth, but "vor allem
   im Süden von Deutschland" the map departs from this, showing units "bis zu mehreren 100 m" thick; thin Quaternary
   cover sits in a separate overlay layer [V 2026-11-29] (corrected 2026-11-29: was "maps what lies within 2 m"
   without the southern exception or the overlay layer). dGK25 shows units "die in der Regel in > 0,7 m Tiefe
   anstehen" [V 2026-11-29]. GK500 largely suppresses cover beds [V 2026-11-29]. In the North German Plain the map
   is all Quaternary; in the uplands valley floors show Auelehm and gravel. The NZ lesson (runs read as valley-fill)
   will be stronger here; the overlay layers help.
2. **Age-named units.** Overview legends often name units by period and series ("Unterdevon", "Oberkarbon",
   "Keuper") with the rocks in a text list (GK500 `langtext` [V 2026-11-29]). GÜK250 avoids most of this with its
   INSPIRE materials [V 2026-11-29]; GK500 and the Länder maps still need a manual table per legend unit.
3. **Strength depends on facies, not on the name.** "Buntsandstein" ranges from strong quartzitic sandstone
   (cliffs, gorges) to weak siltstone; "Keuper" and "Flysch" mix marl and sandstone; "Nagelfluh" (molasse
   conglomerate) is strong. Default strengths per class need a German review.
4. **Karst is widespread.** Swabian and Franconian Jura, Muschelkalk and the Kalkalpen host losing and sinking
   streams (the Danube sinks near Immendingen and Fridingen on many days of the year; UNVERIFIED detail). These
   reaches look like rivers on the DEM.
5. **Engineered rivers.** Weirs, straightened beds and stone-lined banks produce box-shaped sections and steps that
   the 1 m channel-shape features read as bedrock gorges and drops. Mask with the structure classes (6-7) and the
   dams axis. In Bayern use the bed score, not the total: the total adds the floodplain, so a natural gorge can score
   badly (Partnach: mean total 5.1 over 174 sections) [V 2026-11-29]. `sp_eig00` flags 3,693 impounded and 2,913
   piped sections and 6,472 that had dried up [V 2026-11-29].
6. **Licence vocabulary.** GeoNutzV (federal), DL-DE-BY-2.0, DL-DE-Zero-2.0 and CC BY 4.0 are all usable for the
   site [V 2026-11-29 for the GeoNutzV and DL-DE-BY texts]; "Nutzung nur zur Ansicht" (view only) or
   "kostenpflichtig" (fee) are red flags. BGR ships its general terms (AGB / GSTC: no publication of modified works)
   in every zip next to the GeoNutzV statement in the metadata; the GSTC themselves give way to GeoNutzV
   [V 2026-11-29]. Credit both the GeoNutzV source note and the change note. A portal licence line can differ from the
   provider's own (for example the GÜK200 mirror at TU Dresden says "No License Provided"; S). The Bayern LfU
   geology layers are CC BY 4.0, but its water-network layers are CC BY-SA 4.0 (hydrography axis) [V 2026-11-29].
7. **Seams.** Länder borders cross whitewater areas (the Harz is split between Lower Saxony and Saxony-Anhalt; the
   Fichtelgebirge and Frankenwald touch Bavaria, Thuringia and Saxony; the Rhön touches Bavaria, Hesse and
   Thuringia). Länder maps there will not match at the border; dGK25 also has seams between its own sheets
   [V 2026-11-29].
8. **Cross-border rivers.** Rivers from Austria (Saalach, Inn), Czechia (Elbe tributaries in Saxony) and Switzerland
   need the neighbour's map or the EGDI 1:1M map upstream for `hard_up`. GK500 Bayern also covers "angrenzende
   Gebiete" [V 2026-11-29].
9. **Alpine glacial forms.** Troughs, moraines and outwash in the Alps and foreland change section shapes; the
   few remaining Bavarian glaciers are tiny (RGI).
10. **Language and encodings.** All legends are German; keep a dictionary (German term, English, CGI term,
    `rf_lith`). HÜK250 text fields read as mojibake without its `.cpg` file (UTF-8) [V 2026-11-29].

## 5. Open questions

| # | Question |
|---|---|
| DE1 | GÜK250 for all features (consistent with the NZ 1:250k scale) or Bayern's dGK25 at 1:25k first? Both are now verified open; suggested: GÜK250 base layer as the model feature, dGK25 to validate and for wall rock in the pilot |
| DE2 | ~~Accept GeoNutzV terms?~~ Text verified: commercial and non-commercial use, changes and publication in public networks allowed with the source note and a change note. Remaining: accept the BGR AGB shipped in the zips as overridden by GeoNutzV (their own Art. 3 says so)? |
| DE3 | ~~Allow BGR and Land hosts?~~ Reachable now; still blocked: Thüringen (bot protection), `sdi.eea.europa.eu`, `land.copernicus.eu`, `gdk.gdi-de.org` |
| DE4 | Use the LAWA types (types 1.1, 1.2, 5, 7, 9, 9.1) as a validation label for the MB1997 styles, and as `bed_material_class` (coarse vs fine) for Track B? A downloadable type layer was not found for Bayern |
| DE5 | Use the structure classes to exclude or flag engineered reaches (also a dams-axis question)? Suggested for Bayern: `gbettwert` ≥ 6 or `sp_eig00` impounded / piped |
| DE6 | **New**: take `U_glacial` from the GÜK250 genesis ("deposition by or from moving ice") rather than from the material terms? |
| DE7 | **New**: the dGK25 GeoPackage is 435 MB (over the 50 MB limit of this pass): download it in a pipeline session to compute area shares for the pilot? |

## 6. Sources

Opened on 2026-11-29 in the verification pass ([V 2026-11-29]):

- GÜK250: https://services.bgr.de/arcgis/rest/services/inspire_ge/guek250/MapServer?f=json (service description, layers 5 and 6, a query in the Garmisch box);
  WMS capabilities https://services.bgr.de/wms/geologie/guek250/?SERVICE=WMS&REQUEST=GetCapabilities ;
  BGR CSW record (id 0f2e1b5b-fc02-4491-a12b-2178473f5c84) at https://geoportal.bgr.de/smartfindersdi-csw/api ;
  zip https://download.bgr.de/bgr/Geologie/GUEK250/shp/guek250.zip (central directory and the small members:
  AGB / GSTC PDFs, `guek250_erlaeuterungen.pdf`, the four lookup tables, both layer `.dbf` files, `.shp.xml`;
  read by byte ranges, about 20 MB)
- GeoNutzV: https://www.gesetze-im-internet.de/geonutzv/BJNR054700013.html
- HÜK250: https://download.bgr.de/bgr/Grundwasser/HUEK250/shp/huek250.zip (members `doku_huek250_v1.0.3.pdf`,
  `Nutzungshinweise - notes of use.pdf`, `huek250__25832_v103_poly.dbf`); WMS and CSW record (id 61ac4628-…)
- GK1000: https://download.bgr.de/bgr/Geologie/GK1000/shp/gk1000.zip (members `Datenblatt.txt`, `GK1000_Flaechen.dbf`);
  CSW record (id 1C60DDA9-…); GÜK200 WMS capabilities https://services.bgr.de/wms/geologie/guek200/
- Bayern LfU: service lists https://www.lfu.bayern.de/umweltdaten/geodatendienste/index_download.htm , …/index_wms.htm ;
  WMS capabilities …/gdi/wms/geologie/dgk25 , …/digk25 , …/gk500 , …/hk100 , …/gdi/wms/wasser/gsk_fliessgewaesser ;
  GetFeatureInfo on dGK25; CSW records (dGK25 id 8885cab8-d186-4bfd-b61e-d419457649e8, GSK id 2a86a252-…) at
  https://geoportal.bayern.de/csw/gdi ; https://www.lfu.bayern.de/geologie/geo_karten_schriften/dgk25_uab/index.htm ;
  dGK25 zip members (`dgk25_dokumentation.pdf`, `generallegende_by.xlsx`, `dgk25_metadaten.xlsx`) of
  https://www.lfu.bayern.de/gdi/daten/geologie/dgk25/dgk25_gpkg.zip ; GK500 https://www.lfu.bayern.de/gdi/dls/gk500.xml
  and https://www.lfu.bayern.de/gdi/dls/daten/gk500/gk500_vektor_epsg25832_shp.zip ; GSK
  https://www.lfu.bayern.de/gdi/daten/wasser/gsk/gsk_flgw_2023_gpkg.zip (with `GSK2023_Hinweise_zum_Datensatz_UAB_WMS.pdf`);
  https://www.lfu.bayern.de/wasser/gewaesserstrukturkartierung/index.htm ; https://www.lfu.bayern.de/umweltdaten/datenbezug/index.htm
- Bayern survey: https://geodaten.bayern.de/opengeodata/json/opengeodata_produkte.json (DGM1 licence)
- Baden-Württemberg: https://media.lgrb-bw.de/geoportal/docs/readme_dGK50.pdf ; https://media.lgrb-bw.de/geoportal/docs/readme_dGKBW.pdf ;
  https://produkte.lgrb-bw.de/ (shop front page)
- Sachsen: https://www.luis.sachsen.de/fachbereich-geologie.html , https://www.luis.sachsen.de/geologie/kartendienste-geologie.html ;
  https://www.geodaten.sachsen.de/haufig-gestellte-fragen-4464.html
- Thüringen: https://tlubn.thueringen.de/geologie , https://www.geoportal.thueringen.de/ (bot-protection page only)
- BKG: https://daten.gdz.bkg.bund.de/produkte/dlm/ (LBM-DE folders)

Search-confirmed in the first pass (**S**):

- GÜK250: https://www.deutsche-rohstoffagentur.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Deutschland/GUEK250/guek250_node_en.html ;
  https://gdk.gdi-de.org/geonetwork/srv/api/records/0f2e1b5b-fc02-4491-a12b-2178473f5c84 ;
  https://gdk.gdi-de.org/geonetwork/srv/api/records/f9ca7f17-90b4-43e3-9f9c-15472ea7ab8d ;
  https://bgr.bund.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Deutschland/deutschland_node_en.html
  (the `www.bgr.bund.de` pages answer scripted requests with a cookie check and 400; `gdk.gdi-de.org` closed the tunnel on 2026-11-29)
- GÜK250 Schleswig-Holstein copy (DL-DE-BY-2.0, legend PDFs):
  https://umweltportal.schleswig-holstein.de/documents/igc_llur/1c82089a-313e-4c25-9389-0b704c885401/GUEK250_abgabe/Metadaten_GUEK250.pdf ;
  .../Geologische_Einheiten.pdf
- GK1000: https://www.bgr.bund.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Deutschland/GK1000/gk1000_node_en.html ;
  https://metadata.europe-geology.eu/record/basic/5f77d681-b7e4-4dd0-8f15-7b93744450b0?dlang=eng
- GÜK200: https://www.bgr.bund.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Deutschland/GUEK200/guek200_node_en.html ;
  https://egdi.geology.cz/record/basic/C1DE9507-F568-4667-8E2D-F19C4152F64A ;
  https://klimakonform-dmp.geo.tu-dresden.de/dataset/guek200
- GK2000: https://www.bgr.bund.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Deutschland/GK2000/gk2000_node_en.html
- Bavaria GK200 page (seen in results): https://www.lfu.bayern.de/geologie/geo_karten_schriften/gk200/index.htm
- WOKAM: https://services.bgr.de/arcgis/rest/services/grundwasser/whymap_wokam/MapServer
- LGRB GK50 metadata and INSPIRE WFS (2026-11-29 search): https://metadaten.geoportal-bw.de/geonetwork/srv/api/records/9c35d1b0-6122-11e0-80e3-0800200c9a66 ;
  https://inspire-geoportal.ec.europa.eu/srv/api/records/aabf952a-cec4-4b10-a3d8-8f130e6ee25c
- Bayern WFD water bodies (2026-11-29 search): https://www.lfu.bayern.de/wasser/wrrl/doc/methodenband.pdf ;
  https://www.lfu.bayern.de/wasser/wrrl/doc/bwp_2227/fwk_anzahl_laenge.pdf

Background knowledge (**UNVERIFIED**; URLs to check, not opened):

- DL-DE-Zero-2.0: https://www.govdata.de/lizenzen
- LAWA river types: Pottgiesser, T., Sommerhäuser, M. (2004, revised) Beschreibung und Bewertung der deutschen
  Fließgewässertypen; UBA "Gewässertypen" pages; WasserBLIcK https://www.wasserblick.net
- LAWA Gewässerstrukturkartierung, Verfahrensempfehlung (2019)
- Länder: LfULG https://www.geologie.sachsen.de ; GD NRW https://www.gd.nrw.de ; LGB RLP https://www.lgb-rlp.de ;
  HLNUG https://www.hlnug.de ; LBEG https://nibis.lbeg.de ; LAGB https://lagb.sachsen-anhalt.de

## Verification log (2026-11-29)

**What was checked.** 41 facts probed directly (federal BGR 17, Bayern 16, Baden-Württemberg 4, Sachsen 2,
Thüringen 1, BKG 1): the GeoNutzV text; the BGR metadata records, WMS capabilities and MapServer description for
GÜK250, HÜK250, GK1000 and GÜK200; the GÜK250, HÜK250 and GK1000 zip archives (directory and small members by
byte range: terms, explanations, lookup tables, attribute tables); the LfU geology and structure services and
metadata; the dGK25 legend and documentation; the GK500 and GSK downloads (10 MB and 32 MB); the LGRB readmes;
the Sachsen and Thüringen geology pages. Three `rf_lith` mapping tests were run (section 2.3).

**What changed (10 corrections).**

1. GeoNutzV reading confirmed from the legal text; the BGR AGB / GSTC in the zips give way to it by their own Art. 3.
2. GÜK250 map frame: 2 m in principle, up to several hundred metres in the south, plus a separate overlay layer of
   thin Quaternary cover (was: "within 2 m").
3. GÜK250 attributes: INSPIRE / CGI lithology URIs, INSPIRE ages and genesis per unit (were "field names
   UNVERIFIED"); national `rf_lith` lookup covers 97 % of the area.
4. GÜK250 dates: metadata 2019-04-01 / 2021-02-08, file 2022-05-31 (was "about 2019").
5. HÜK250 attributes `VF`, `HA`, `GC`, `kf` confirmed, with area shares (were UNVERIFIED).
6. Bayern dGK25: open CC BY 4.0, seamless legend, GeoPackage download, map frame > 0.7 m (was "believed open").
7. Bayern GK500: shapefile, CC BY 4.0, 134 codes; cover beds suppressed.
8. BW: GK50 is dl-de/by-2-0 with a `LITHOL` field and an overlay layer (was "possibly licensed or fee-based");
   overview maps are dGKBW M200 / M500 / M1000 (were "GÜK300 / GÜK350").
9. Bayern structure survey: 100 m sections, CC BY 4.0 GeoPackage, total score includes the floodplain.
10. GK1000 is a 2003 data state on an old datum.

**Still unverified and why.** LAWA river types (download, licence, the type list and the ~10 km² threshold):
WasserBLIcK is a JavaScript portal, `sdi.eea.europa.eu` was unreachable, and no Bayern type layer was found.
Sachsen geology download and licence: not found on the LfULG / LUIS pages. Thüringen: bot-protection page.
NRW, RLP, Hesse, Lower Saxony, Saxony-Anhalt, Saarland: not reached in the time box. LGRB download route and fee.
dGK25 area shares (435 MB, over the download limit). GK2000, BÜK, WOKAM, CORINE, EGDI rows. The default strengths
per class (needs a German review, not a probe).

**Readiness and recommendation.** Rating changes from **"Workable with gaps"** to **"Ready" for lithology**: a
national 1:250k map with CGI lithology URIs and an open licence (GeoNutzV), and for the Bayern pilot an open,
seamless 1:25k map (CC BY 4.0). Remaining gaps are the channel-form labels (LAWA types unverified) and the code work
(dictionary, genesis rule for `U_glacial`, overlay handling). Recommended source unchanged (GÜK250 base layer), with
Bayern dGK25 added as the pilot's detailed map and the GÜK250 overlay layer added for valley-fill handling.
