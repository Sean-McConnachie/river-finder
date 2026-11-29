# Germany: geology and channel form (axis 06)

Pilot-country findings for rock type and channel form. Main axis report (requirements, class set, global fallbacks):
[`../../06-geology-channel.md`](../../06-geology-channel.md); NZ reference:
[`../new-zealand/06-geology-channel.md`](../new-zealand/06-geology-channel.md). Researched on 2026-11-29.

**Evidence marks.** **S** = confirmed by web-search results that quote or summarise the provider's page or
metadata record (not opened: this session's network reaches only NZ hosts; `services.bgr.de` and `www.bgr.bund.de`
were refused). **UNVERIFIED** = background knowledge. The search budget of the session ran out before the
state-survey (Länder) checks, so **every Länder row below is UNVERIFIED** and is a checklist, not a finding.

## 1. Recommendation

| Need | Use | Why |
|---|---|---|
| Lithology per reach, whole country | BGR **GÜK250** (Geologische Übersichtskarte 1:250 000) | seamless, harmonised national map, the digital successor of the 55 GÜK200 sheets; shapefile download and INSPIRE GML (S); same scale as the NZ map |
| National background, cross-border | BGR GK1000 and the EGDI 1:1M map (main report) | for borders with Czechia, Austria, Switzerland, France |
| Detail where the whitewater is | Länder 1:25k-1:100k maps (Bavaria dGK25, Baden-Württemberg GeoLa GK50, Saxony, Thuringia, NRW IS GK100, Lower Saxony and Saxony-Anhalt for the Harz) | only if downloadable, open and seamless inside the pilot area (all UNVERIFIED) |
| Consolidation, karst, permeability | BGR **HÜK250** (Hydrogeologische Übersichtskarte 1:250 000) | its units carry consolidated/unconsolidated, siliceous/carbonate and pore/fissure/karst classes (UNVERIFIED attribute names) |
| River type (geology + substrate) | **LAWA Fließgewässertypen** per WFD river water body | the upland types encode exactly "siliceous vs calcareous" and "coarse vs fine bed material" (UNVERIFIED details); a free label set to check the reach types |
| Trained channels, weirs | **Gewässerstrukturkartierung** (LAWA structure classes 1-7, Länder data) | Germany's rivers are heavily engineered; an artificial box section is not a gorge |
| Channel form | 1 m sections on the Länder DGM1 (terrain axis) | the 1 m keep list needs LiDAR; Germany's DGM1 is believed to be national (UNVERIFIED here) |

Whitewater geology to expect (illustrative, UNVERIFIED; the known-runs axis owns the list): Alpine limestone and
dolomite gorges (Kalkalpen: Partnach, Loisach and Ammer area, Saalach), Alpine foreland molasse and Nagelfluh
conglomerate, crystalline boulder rivers in the Bavarian Forest (Wolfsteiner Ohe, Große Ohe, Ilz), Black Forest
granite and gneiss (Murg, Alb, Wehra) and the Wutach gorge through Muschelkalk and Buntsandstein, Harz granite
and greywacke (Oker, Ecker, Bode, Ilse, Selke), Erzgebirge gneiss and phyllite (Zschopau, Weißeritz, Flöha,
Preßnitz), Frankenwald and Rhenish Massif slate and greywacke (Höllental of the Selbitz, Sauerland, Eifel Rur),
Elbe Sandstone (Polenz, Kirnitzsch).

## 2. Datasets

### 2.1 Federal (BGR) and national

| Name | Provider | URL | Coverage | Scale | Attributes / legend | Access | Vector download? | Licence + attribution | Dates |
|---|---|---|---|---|---|---|---|---|---|
| GÜK250 | Bundesanstalt für Geowissenschaften und Rohstoffe (BGR) | https://www.bgr.bund.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Deutschland/GUEK250/guek250_node_en.html ; MapServer https://services.bgr.de/arcgis/rest/services/inspire_ge/guek250/MapServer ; metadata https://gdk.gdi-de.org/geonetwork/srv/api/records/0f2e1b5b-fc02-4491-a12b-2178473f5c84 | Germany (seamless "island" map) | 1:250 000 | near-surface geology to **2 m depth** (S); units by stratigraphy, petrography and genesis (S for the GÜK200 legend; field names **UNVERIFIED**) | WMS, shapefile download via the BGR product centre / Geoportal, INSPIRE GE GML via Atom feed (S) | **yes** (S) | "Nutzungsbestimmungen für die Bereitstellung von Geodaten des Bundes" (GeoNutzV) per the GDI-DE record (S). GeoNutzV: free commercial and non-commercial use with a source note (UNVERIFIED reading); source note "© BGR, Hannover, <year>" (UNVERIFIED wording). Schleswig-Holstein's own GÜK250 copy is DL-DE-BY-2.0 (S) | first release about 2019 (UNVERIFIED) |
| GK1000 (Geologische Karte der Bundesrepublik Deutschland 1:1 000 000) | BGR | https://www.bgr.bund.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Deutschland/GK1000/gk1000_node_en.html ; https://gdk.gdi-de.org/geonetwork/srv/api/records/1C60DDA9-EF73-47B9-9ED7-FCD22B3226C1 | Germany | 1:1M | chronostratigraphic and lithological units; GK1000-1GE is the OneGeology-Europe version (S) | WMS; download as shapefile, PDF, JPEG, TIFF, GeoTIFF; INSPIRE GML (S) | yes (S) | GeoNutzV (S) | |
| GÜK200 | BGR with the Länder surveys | https://www.bgr.bund.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Deutschland/GUEK200/guek200_node_en.html ; WMS `services.bgr.de/wms/geologie/guek200/` (WMS 1.3.0) (S) | Germany + neighbours, 55 sheets | 1:200 000 | stratigraphy, petrography and genesis (S) | shapefile, WMS, TIFF/JPEG scans, print (S) | yes (S) | GeoNutzV (S); TU Dresden mirror "No License Provided" (S) | superseded by GÜK250, sheets stay available (S) |
| GK2000 | BGR | https://www.bgr.bund.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Deutschland/GK2000/gk2000_node_en.html | Germany | 1:2M | overview | download (UNVERIFIED) | UNVERIFIED | GeoNutzV (UNVERIFIED) | |
| HÜK250 (Hydrogeologische Übersichtskarte 1:250 000) | BGR and Länder surveys | via the BGR Geoportal (UNVERIFIED URL) | Germany | 1:250 000 | aquifer units with consolidation (Locker-/Festgestein), geochemical rock type (silikatisch, karbonatisch, sulfatisch), cavity type (Poren, Kluft, Karst), permeability classes (all **UNVERIFIED**) | WMS, shapefile (UNVERIFIED) | UNVERIFIED | GeoNutzV (UNVERIFIED) | flow axis too |
| BÜK200 / BÜK1000 (soil maps) | BGR | via BGR Geoportal (UNVERIFIED) | Germany | 1:200k / 1:1M | soil units, texture | WMS, shapefile (UNVERIFIED) | UNVERIFIED | GeoNutzV (UNVERIFIED) | flow axis (flood response) |
| WHYMAP WOKAM (karst) | BGR, KIT, IAH, UNESCO | https://services.bgr.de/arcgis/rest/services/grundwasser/whymap_wokam/MapServer | global | 1:25M | carbonate and evaporite outcrops (S) | MapServer, PDF, data download (S) | yes (UNVERIFIED) | "© BGR" only (S) | 2017 |
| LAWA Fließgewässertypen (biocoenotic river types) | Länder water authorities via LAWA; national map at UBA (UNVERIFIED) | WasserBLIcK / Geoportal.WasserBLIcK; EEA WISE WFD spatial data (UNVERIFIED URLs) | WFD river water bodies (in Germany streams of about 10 km² catchment or more: **UNVERIFIED**) | water-body lines | 25 types (Pottgiesser & Sommerhäuser, revised 2018; UNVERIFIED revision year), for example 1.1 / 1.2 Alpine limestone brooks / small rivers, 2.1 / 2.2 Alpine foreland, 3.1 / 3.2 young-moraine foreland, 5 coarse-material siliceous upland brooks, 5.1 fine-material siliceous upland brooks, 6 fine-material calcareous, 7 coarse-material calcareous upland brooks, 9 / 9.1 siliceous / calcareous upland rivers, 9.2 large upland rivers, 10 gravel-dominated streams (all UNVERIFIED) | download per Land and via EEA WISE (UNVERIFIED) | yes (UNVERIFIED) | EEA reuse policy (CC BY 4.0) for WISE; Länder DL-DE-BY-2.0 (UNVERIFIED) | WFD cycles 2016, 2022 (UNVERIFIED) |
| Gewässerstrukturkartierung (hydromorphological structure) | Länder water authorities; LAWA method (Verfahrensempfehlung 2019 for small and medium rivers; UNVERIFIED) | per Land (for example UmweltAtlas Bayern, ELWAS NRW; UNVERIFIED) | most WFD streams | 100 m segments (on-site method) or 1 km (overview method) (UNVERIFIED) | structure class 1 (unchanged) to 7 (completely changed), with bed, banks, cross-section profile, weirs and land use parameters (UNVERIFIED) | WMS / download per Land (UNVERIFIED) | varies (UNVERIFIED) | varies (UNVERIFIED) | dams/hydro axis also needs it |
| LBM-DE (Digitales Landbedeckungsmodell) | Bundesamt für Kartographie und Geodäsie (BKG) | https://gdz.bkg.bund.de (UNVERIFIED) | Germany | 1 ha MMU, 2012/2015/2018/2021 (UNVERIFIED) | land cover + land use | download | yes | DL-DE-BY-2.0 (UNVERIFIED) | alternative to CORINE |
| CORINE Land Cover 2018, Copernicus HRL, Riparian Zones | Copernicus / EEA | land.copernicus.eu | Europe | 100 m / 10 m | land cover | download (registration) | yes | Copernicus free and open (UNVERIFIED) | |
| EGDI 1:1M surface geology | EuroGeoSurveys | https://www.europe-geology.eu (UNVERIFIED URL); metadata https://egdi.geology.cz | Europe | 1:1M | harmonised INSPIRE/CGI lithology, age | WMS/WFS | per country | per country (S) | cross-border fallback |

### 2.2 Länder state surveys (whitewater relevance first; **all UNVERIFIED**)

Licence families to expect: DL-DE-BY-2.0 (Datenlizenz Deutschland – Namensnennung 2.0, compatible with CC BY 4.0),
DL-DE-Zero-2.0 (no attribution needed; NRW's open-geodata policy), CC BY 4.0, or "WMS viewing only, data on request
or for a fee". Each row must be checked for: is the vector map downloadable, is it seamless across sheets, what
licence, what lithology fields.

| Land | Survey | Products to check | Viewer / service to check | Expected status (UNVERIFIED) | Whitewater relevance |
|---|---|---|---|---|---|
| Bavaria (BY) | Bayerisches Landesamt für Umwelt (LfU), Geologischer Dienst | dGK25 (digital geological map 1:25 000), GK500 Bayern, Geotopkataster (gorges "Klamm", waterfalls), Gewässerstruktur | UmweltAtlas Bayern, LfU download service | believed open (CC BY 4.0) for many LfU geodata since about 2020-21 | **high**: Alps, Bavarian Forest, Frankenwald, Fichtelgebirge |
| Baden-Württemberg (BW) | Landesamt für Geologie, Rohstoffe und Bergbau (LGRB, Regierungspräsidium Freiburg) | GeoLa GK50 (seamless 1:50 000 geological map of the integrated state survey), GÜK300/GÜK350 (UNVERIFIED names) | LGRB-Kartenviewer, LGRB WMS | WMS free; vector download possibly licensed or fee-based | **high**: Black Forest, Wutach, Swabian Jura (karst) |
| Saxony (SN) | Landesamt für Umwelt, Landwirtschaft und Geologie (LfULG) | GK25, GK50, geological overview map of Saxony 1:400 000 | Geoportal Sachsen | DL-DE-BY-2.0 likely | **high**: Erzgebirge, Elbe Sandstone |
| Thuringia (TH) | Thüringer Landesamt für Umwelt, Bergbau und Naturschutz (TLUBN) | GK25 (digital), GÜK200 Thüringen | Geoportal Thüringen | open geodata (DL-DE-BY-2.0) likely | medium: Thüringer Wald, Schwarza, Saale tributaries |
| North Rhine-Westphalia (NW) | Geologischer Dienst NRW (GD NRW) | IS GK100 (information system geological map 1:100 000), GK25 sheets | OpenGeodata.NRW, GEOportal.NRW, ELWAS (water) | open data DL-DE-Zero-2.0 likely | medium: Sauerland, Eifel (Rur), Bergisches Land |
| Rhineland-Palatinate (RP) | Landesamt für Geologie und Bergbau (LGB) | GÜK300, GK25 (partial) | LGB Kartenviewer | open data likely (DL-DE-BY-2.0) | medium: Eifel, Hunsrück, Pfälzerwald |
| Hesse (HE) | Hessisches Landesamt für Naturschutz, Umwelt und Geologie (HLNUG) | GK25 sheets, GÜK300 Hessen | GeologieViewer Hessen | unknown | low-medium: Taunus, Rhön, Vogelsberg, Odenwald |
| Lower Saxony (NI) | Landesamt für Bergbau, Energie und Geologie (LBEG) | GK25, GK50, GÜK500 | NIBIS Kartenserver | open data likely (CC BY 4.0 or DL-DE-BY-2.0) | medium (Harz only): Oker, Ecker, Söse, Innerste |
| Saxony-Anhalt (ST) | Landesamt für Geologie und Bergwesen (LAGB) | GK25, GÜK400 | Sachsen-Anhalt-Viewer | unknown | medium (Harz only): Bode, Selke, Ilse, Holtemme |
| Saarland (SL) | geological service of the Saarland (UNVERIFIED body) | GK25 | Geoportal Saarland | unknown | low |
| Brandenburg (BB), Mecklenburg-Vorpommern (MV), Schleswig-Holstein (SH), Berlin, Hamburg, Bremen | LBGR, LUNG, LLUR (SH has a GÜK250 copy under DL-DE-BY-2.0: S), city surveys | GÜK300, GK25 | state geoportals | mixed | negligible (lowland) |

Common legend: the state surveys and BGR share the "Symbolschlüssel Geologie" key (UNVERIFIED), which helps a
dictionary but does not make the GK25 sheets seamless.

## 3. Gaps and fallbacks

| Gap | Fallback |
|---|---|
| Länder maps not open or not seamless | GÜK250 everywhere (same scale as NZ); Länder maps only for validation or one pilot Land |
| GÜK250 field names and legend not checked | download the shapefile in a session that allows `services.bgr.de` / `geoportal.bgr.de`; build the `rf_lith` dictionary from its legend |
| Lithology described as text lists per unit (for example "Tonschiefer, Grauwacke, Quarzit") | dominant (first) rock for `rf_lith`, plus a share of strong rocks in the list |
| Bedrock under Quaternary valley-fill (Auelehm, Talkies) | nearest consolidated unit within 500 m (NZ rule) |
| Karst losses | HÜK250 karst cavity class or carbonate `rf_lith`; WOKAM as last resort |
| River-type labels only on water bodies of about 10 km² or more | use them for the larger reaches; smaller creeks get no label |

## 4. Gotchas

1. **The 2 m map frame.** GÜK250 maps what lies within 2 m of the surface (S). In the North German Plain that is
   all Quaternary; in the uplands valley floors show Auelehm (floodplain loam) and gravel. The NZ lesson (runs read
   as valley-fill) will be stronger here.
2. **Age-named units.** Overview legends often name units by period and series ("Unterdevon", "Oberkarbon",
   "Keuper") with the rocks in a text list. Mapping to `rf_lith` is manual work per legend unit.
3. **Strength depends on facies, not on the name.** "Buntsandstein" ranges from strong quartzitic sandstone
   (cliffs, gorges) to weak siltstone; "Keuper" and "Flysch" mix marl and sandstone; "Nagelfluh" (molasse
   conglomerate) is strong. Default strengths per class need a German review.
4. **Karst is widespread.** Swabian and Franconian Jura, Muschelkalk and the Kalkalpen host losing and sinking
   streams (the Danube sinks near Immendingen and Fridingen on many days of the year; UNVERIFIED detail). These
   reaches look like rivers on the DEM.
5. **Engineered rivers.** Weirs, straightened beds and stone-lined banks produce box-shaped sections and steps that
   the 1 m channel-shape features read as bedrock gorges and drops. Mask with the Gewässerstruktur classes (6-7) and
   the dams axis.
6. **Licence vocabulary.** GeoNutzV (federal), DL-DE-BY-2.0, DL-DE-Zero-2.0 and CC BY 4.0 are all usable for the
   site; "Nutzung nur zur Ansicht" (view only) or "kostenpflichtig" (fee) are red flags. A portal licence line can
   differ from the provider's own (for example the GÜK200 mirror at TU Dresden says "No License Provided"; S).
7. **Seams.** Länder borders cross whitewater areas (the Harz is split between Lower Saxony and Saxony-Anhalt; the
   Fichtelgebirge and Frankenwald touch Bavaria, Thuringia and Saxony; the Rhön touches Bavaria, Hesse and
   Thuringia). Länder maps there will not match at the border.
8. **Cross-border rivers.** Rivers from Austria (Saalach, Inn), Czechia (Elbe tributaries in Saxony) and Switzerland
   need the neighbour's map or the EGDI 1:1M map upstream for `hard_up`.
9. **Alpine glacial forms.** Troughs, moraines and outwash in the Alps and foreland change section shapes; the
   few remaining Bavarian glaciers are tiny (RGI).
10. **Language.** All legends are German; keep a dictionary (German term, English, CGI term, `rf_lith`).

## 5. Open questions

| # | Question |
|---|---|
| DE1 | GÜK250 for all features (consistent) or one Land at 1:25k-1:50k first (Bavaria or Baden-Württemberg)? |
| DE2 | Accept GeoNutzV terms for derived data on the site (they are believed to allow it with a source note)? |
| DE3 | Allow `services.bgr.de`, `geoportal.bgr.de`, `www.bgr.bund.de` and the pilot Land's survey hosts in a later session to download the legend and verify fields and licences? |
| DE4 | Use the LAWA types (types 1.1, 1.2, 5, 7, 9, 9.1) as a validation label for the MB1997 styles, and as `bed_material_class` (coarse vs fine) for Track B? |
| DE5 | Use the Gewässerstruktur classes to exclude or flag engineered reaches (also a dams-axis question)? |

## 6. Sources (accessed 2026-11-29)

Search-confirmed (**S**):

- GÜK250: https://www.deutsche-rohstoffagentur.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Deutschland/GUEK250/guek250_node_en.html ;
  https://services.bgr.de/arcgis/rest/services/inspire_ge/guek250/MapServer ;
  https://gdk.gdi-de.org/geonetwork/srv/api/records/0f2e1b5b-fc02-4491-a12b-2178473f5c84 ;
  https://gdk.gdi-de.org/geonetwork/srv/api/records/f9ca7f17-90b4-43e3-9f9c-15472ea7ab8d ;
  https://bgr.bund.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Deutschland/deutschland_node_en.html
- GÜK250 Schleswig-Holstein copy (DL-DE-BY-2.0, legend PDFs):
  https://umweltportal.schleswig-holstein.de/documents/igc_llur/1c82089a-313e-4c25-9389-0b704c885401/GUEK250_abgabe/Metadaten_GUEK250.pdf ;
  .../Geologische_Einheiten.pdf
- GK1000: https://www.bgr.bund.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Deutschland/GK1000/gk1000_node_en.html ;
  https://gdk.gdi-de.org/geonetwork/srv/api/records/1C60DDA9-EF73-47B9-9ED7-FCD22B3226C1 ;
  https://metadata.europe-geology.eu/record/basic/5f77d681-b7e4-4dd0-8f15-7b93744450b0?dlang=eng
- GÜK200: https://www.bgr.bund.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Deutschland/GUEK200/guek200_node_en.html ;
  https://egdi.geology.cz/record/basic/C1DE9507-F568-4667-8E2D-F19C4152F64A ;
  https://klimakonform-dmp.geo.tu-dresden.de/dataset/guek200
- GK2000: https://www.bgr.bund.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Deutschland/GK2000/gk2000_node_en.html
- Bavaria GK200 page (seen in results): https://www.lfu.bayern.de/geologie/geo_karten_schriften/gk200/index.htm
- WOKAM: https://services.bgr.de/arcgis/rest/services/grundwasser/whymap_wokam/MapServer

Background knowledge (**UNVERIFIED**; URLs to check, not opened):

- GeoNutzV: https://www.gesetze-im-internet.de/geonutzv/ ; DL-DE-BY-2.0 and DL-DE-Zero-2.0: https://www.govdata.de/lizenzen
- LAWA river types: Pottgiesser, T., Sommerhäuser, M. (2004, revised) Beschreibung und Bewertung der deutschen
  Fließgewässertypen; UBA "Gewässertypen" pages; WasserBLIcK https://www.wasserblick.net
- LAWA Gewässerstrukturkartierung, Verfahrensempfehlung (2019)
- Länder: LfU Bayern https://www.lfu.bayern.de/geologie/ ; LGRB https://lgrb-bw.de ; LfULG https://www.geologie.sachsen.de ;
  TLUBN https://tlubn.thueringen.de ; GD NRW https://www.gd.nrw.de ; LGB RLP https://www.lgb-rlp.de ; HLNUG https://www.hlnug.de ;
  LBEG https://nibis.lbeg.de ; LAGB https://lagb.sachsen-anhalt.de
