# Germany: aerial imagery and base maps (axis 09)

Researched 2026-11-29 for porting River Finder to Germany; verification pass on 2026-11-29 (log at the end). Main
axis report: [../../09-imagery-basemaps.md](../../09-imagery-basemaps.md). NZ reference:
[../new-zealand/09-imagery-basemaps.md](../new-zealand/09-imagery-basemaps.md).

Tags: **[V 2026-11-29]** probed in the verification pass (capabilities document read and one 256 px tile or GetMap
requested with `-H "Origin: https://sean-mcconnachie.github.io"`; "CORS *" means `Access-Control-Allow-Origin: *`,
"CORS echo" means the header returns the requesting origin, which also works for the site); **P** probed in the
first pass; **D** read from the provider's own document or configuration; **E** secondary, read in the first pass
(OSM editor-layer-index build 2026-11-28, "ELI", or a maintained open-source client); **UNVERIFIED** prior
knowledge or a web-search summary. The first pass could not reach any German host; the verification pass reached
all of the services below except where stated. ELI's licence links are mostly permissions given to OpenStreetMap;
the licence in each service's own capabilities (`Fees`, `AccessConstraints`) is the better guide and is now
reported as such.

## 1. Recommendation

| Need | Recommended | Why | Confidence |
|---|---|---|---|
| Aerial photos | **Bayern: the LDBV WMTS layer `by_dop` as XYZ tiles** (`https://wmtsod1.bayernwolke.de/wmts/by_dop/smerc/{z}/{x}/{y}`, z0-19, JPEG). **Other Länder: one source per Land, the Land's DOP WMS** (20 cm; NRW 10 cm per ELI), requested as 256 px GetMap tiles in EPSG:3857, each source limited to its Land with `bounds` | Bayern serves DOP20 as pre-rendered Web Mercator tiles, CORS *, CC BY 4.0, no key (LINZ-like, decision order 1-2 of the main report) [V 2026-11-29]. All 16 Länder WMS serve EPSG:3857; 15 of 16 pass the CORS probe; **Sachsen-Anhalt sends two `Access-Control-Allow-Origin` headers, which browsers reject** [V 2026-11-29] | V (Bayern and all Länder probed) |
| Satellite base and fallback | **EOxCloudless 2025** | Global, 10 m, no key, CORS (P: Harz; [V 2026-11-29]: Bayern Alps at z14 and z16 return 200, CORS echo); CC BY-NC-SA 4.0 (D) | P, D, V |
| Per-river capture date | **GetFeatureInfo on each Land's DOP metadata layer** (`by_dop20_info`, `sn_dop_020_info`, `th_dop_info`, `bb_dop_info`, `he_dop_rgb_info`, `mv_dop_info`, `ni_dop20_info`, `nw_dop_utm_info`, `rp_dop20_info`, `sl_dop_info`) | Bayern returns the flight day per image (`ua = '22.05.2026'` at the Partnachklamm), Sachsen a date and area (`Datum: 04.04. + 20.04.2025`), Thüringen creation and publication (`Erstellung=21.06.2025`, `Publikation=2026-02`); Bayern's answer carries CORS, so the card can ask it live [V 2026-11-29] (corrected 2026-11-29: was "few Länder publish per-sheet flight dates in a machine-readable form") | V for BY, SN, TH; layer present for 7 more |
| Topographic | **basemap.de Web Raster or Web Vektor** (BKG, national, CC BY 4.0, CORS); for the Bayern pilot also **Webkarte Bayern** (WMTS or vector, CC BY 4.0, CORS *); TopPlusOpen (dl-de/by-2-0) as an alternative; OpenFreeMap as a no-key OSM option | All verified: licence in the capabilities, tile template, CORS [V 2026-11-29] | V |
| Relief | **Own hillshade** from the routing DEM (terrain axis: the Länder DGM1, all open); for a quick Bayern map, Bayern's relief WMS (`https://geoservices.bayern.de/od/wms/dgm/v1/relief`, CC BY 4.0, EPSG:3857, CORS echo) [V 2026-11-29] | Same as NZ | — |
| Historical / leaf-off | **Bayern yearly DOP 2003-2025** (WMS `histdop`, CC BY 4.0, CORS) [V 2026-11-29]; Land time series where published: Rheinland-Pfalz 2016-2024, Mecklenburg-Vorpommern 2019-2024, Sachsen 2005-2024, Berlin 2017-2026, Hamburg leaf-on and leaf-off (E) | Rivers before and after floods (e.g. Ahr 2021 in RLP); 23 years of Alpine river channels in Bayern | V (Bayern), E (others) |
| Deep links | BayernAtlas `https://atlas.bayern.de/?c=<E>,<N>&z=<zoom>&r=0&l=<layers>` with a UTM32 centre (format as used in the LDBV's own embed, `l=atkis`) [V 2026-11-29; aerial layer id UNVERIFIED]; other Land viewers (TIM-online NRW, Geoportal BW, Geoportal Sachsen ...), Google Maps satellite, Bing, Apple, OSM | Familiar to German paddlers | V (BayernAtlas pattern) / UNVERIFIED |

First pilot Länder by whitewater: Bayern (Alps and Bavarian Forest: Isar, Loisach, Ammer, Saalach; **verified**),
Baden-Württemberg (Black Forest), Sachsen (Erzgebirge), Niedersachsen and Sachsen-Anhalt (Harz: Oker, Bode), NRW
(Sauerland), Rheinland-Pfalz (Eifel), Thüringen.

## 2. National services

| Name | Provider | Endpoint | Coverage | Resolution / zoom | Dates | Protocol | CORS | Key | Limits | Caching | Licence | Attribution | Tag |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| basemap.de Web Raster (colour, grey) | BKG with the Länder (AdV) | `https://sgx.geodatenzentrum.de/wmts_basemapde/tile/1.0.0/de_basemapde_web_raster_farbe/default/GLOBAL_WEBMERCATOR/{z}/{y}/{x}.png`; grey `de_basemapde_web_raster_grau` [V 2026-11-29]; capabilities `https://sgx.geodatenzentrum.de/wmts_basemapde/1.0.0/WMTSCapabilities.xml` | Germany | z0-19 (`GLOBAL_WEBMERCATOR`; ids `00`-`19`, unpadded `5` also works) [V 2026-11-29] | Continuous updates (UNVERIFIED) | WMTS REST | **CORS echo** [V 2026-11-29] | none [V] | not stated ("Es gelten keine Zugriffsbeschränkungen") [V] | `Cache-control: public, max-age=259200` [V] | **CC BY 4.0** [V 2026-11-29] | "© GeoBasis-DE / BKG (Jahr des letzten Datenbezugs) CC BY 4.0" [V 2026-11-29: capabilities `Fees`] | V |
| basemap.de Web Vektor | BKG | style `https://sgx.geodatenzentrum.de/gdz_basemapde_vektor/styles/bm_web_col.json` (also `bm_web_gry`, `bm_web_top` UNVERIFIED); TileJSON `…/tiles/v2/bm_web_de_3857/bm_web_de_3857.json` [V 2026-11-29] | Germany (bounds 5.8-15.1 E, 47.2-55.1 N) | vector, z0-15 [V] | archive built 2026-10-19 [V] | Vector tiles + MapLibre style [V] | **CORS echo** (style and TileJSON) [V 2026-11-29] | none [V] | not stated | `max-age=84600, public` [V] | CC BY 4.0 (as the raster; not restated in the style) | style source: "© 2026 basemap.de / BKG \| Datenquellen: © GeoBasis-DE" [V 2026-11-29] | V |
| basemap.de relief / hillshade | BKG | not in the basemap.de WMTS (only `farbe` and `grau` layers) [V 2026-11-29] | — | — | — | — | — | — | — | — | — | — | own hillshade preferred |
| TopPlusOpen | BKG | `https://sgx.geodatenzentrum.de/wmts_topplus_open/tile/1.0.0/{web\|web_grau\|web_light\|web_light_grau\|web_scale\|web_scale_grau}/default/WEBMERCATOR/{z}/{y}/{x}.png` [V 2026-11-29]; use https (leaflet-providers has http, E) | Germany in detail, Europe/world smaller scales (UNVERIFIED) | z0-18 [V] | — | WMTS REST | **CORS echo** [V 2026-11-29] | none [V] | not stated [V] | `public, max-age=259200` [V] | **dl-de/by-2-0** [V 2026-11-29] | "Kartendarstellung: © BKG (Jahr des letzten Datenbezugs) dl-de/by-2-0, Datenquellen: https://sgx.geodatenzentrum.de/web_public/gdz/datenquellen/datenquellen_topplusopen.html" [V 2026-11-29] (corrected 2026-11-29: was "Map data: © dl-de/by-2-0" from leaflet-providers) | V |
| National DOP from BKG | BKG | shop `https://gdz.bkg.bund.de/index.php/default/digitale-geodaten/digitale-orthophotos.html` | Germany | 20 cm | — | download | — | — | — | — | **DOP20 from 2,500 €** [V 2026-11-29] | — | V: not open; do not rely on it |
| EOxCloudless 2025 | EOX | `https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/g/{z}/{y}/{x}.jpg` | Global | 10 m, native z14 | 2025 mosaic | WMTS REST | **P**; [V 2026-11-29] CORS echo over Bayern at z14 and z16 | none | not stated | `max-age=604800` [V]; pre-render allowed (NC-SA) | CC BY-NC-SA 4.0 (D) | "EOxCloudless https://cloudless.eox.at by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2025)" (D) | P, D, V |
| OpenFreeMap | OpenFreeMap | `https://tiles.openfreemap.org/styles/liberty` | Global (OSM; OSM is very detailed in Germany) | vector | weekly | vector tiles | **CORS *** [V 2026-11-29] | none | none (D) | `max-age=86400` [V] | MIT / ODbL | "OpenFreeMap © OpenMapTiles Data from OpenStreetMap" (D) | D, V |
| VersaTiles | VersaTiles project (Germany) | style `https://tiles.versatiles.org/assets/styles/colorful/style.json`; tiles `https://tiles.versatiles.org/tiles/osm/{z}/{x}/{y}` [V 2026-11-29] | Global OSM | vector | — | vector tiles | **CORS *** [V 2026-11-29] | none [V] | UNVERIFIED | `public, max-age=21600` [V] | ODbL | OSM | V (endpoint, CORS) |

Legal frame: since 9 June 2024 the EU High-Value Datasets regulation (EU) 2023/138 requires orthoimagery to be
free, via APIs, under CC BY 4.0 or an equivalent or more permissive licence (UNVERIFIED wording: EUR-Lex returned
an empty 202 to scripted requests). The German open licences are Datenlizenz Deutschland Namensnennung 2.0
(dl-de/by-2-0: the provider's name, the licence name with a link to <https://www.govdata.de/dl-de/by-2-0>, a link to
the dataset, and a note of changes [V 2026-11-29: licence text]) and Datenlizenz Deutschland Zero 2.0
(dl-de/zero-2-0, no conditions). Both, and CC BY 4.0, allow use in a public web map and pre-rendered images. Each
Land's own wording is in §3 [V 2026-11-29].

## 3. Per Land (DOP services)

All WMS below advertise EPSG:3857 in their capabilities and returned a 256 px PNG for a GetMap tile at z16 over a
point in that Land (a river valley for the whitewater Länder; Bremen's `DOP20_2023_BHV` layer returned an empty
tile over Bremen city, as expected) [V 2026-11-29], so MapLibre can request them with
`...&SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&CRS=EPSG:3857&BBOX={bbox-epsg-3857}&WIDTH=256&HEIGHT=256&FORMAT=image/png&TRANSPARENT=TRUE&STYLES=&LAYERS=<layer>`.
"Info" is the layer that answers GetFeatureInfo with the capture date.

| Land | Agency | WMS endpoint (layer) | GSD | Dates | Historic / other layers | Licence (from the service or the agency) | Attribution text | Tag |
|---|---|---|---|---|---|---|---|---|
| Baden-Württemberg | LGL-BW | `https://owsproxy.lgl-bw.de/owsproxy/ows/WMS_LGL-BW_ATKIS_DOP_20_C` (`IMAGES_DOP_20_RGB`, clipped at the Land border); CORS *, `max-age=32400`; MaxWidth 15000 [V 2026-11-29] | 20 cm, TrueDOP (portal text) [V] | about half the Land flown per year (portal) [V]; no info layer in this WMS [V] | DOP20 RGB/RGBI downloads, 2 km tiles, 280-320 MB [V] | **dl-de/by-2-0** for general use (corrected 2026-11-29: was "special permission, given for OSM; general open status UNVERIFIED") [V: capabilities] | "LGL-BW (year) Datenlizenz Deutschland - Namensnennung - Version 2.0, www.lgl-bw.de" [V 2026-11-29] | V |
| **Bayern** | LDBV | **WMTS** `https://wmtsod1.bayernwolke.de/wmts/by_dop/smerc/{z}/{x}/{y}` (also `wmtsod2`; CIR `by_dop_cir`), z0-19 in `smerc` (EPSG:3857, top-left -20037508, 256 px), JPEG, CORS *, `max-age=86400`; capabilities `https://geoservices.bayern.de/od/wmts/geobasis/v1/1.0.0/WMTSCapabilities.xml`. **WMS** `https://geoservices.bayern.de/od/wms/dop/v1/dop20` (`by_dop20c`, `by_dop20g`, `by_dop20cir`; info `by_dop20_info`), CORS echo, MaxWidth 6500; DOP40 WMS `…/dop/v1/dop40` (`by_dop40c`) [V 2026-11-29] | **20 cm open** (corrected 2026-11-29: was "40 cm open; 20 cm open status UNVERIFIED"); WMTS z19 = 0.30 m/px [V] | per image via `by_dop20_info` (`22.05.2026` at the Partnachklamm); updated "losweise" (by flight lot) [V] | **Historical WMS** `https://geoservices.bayern.de/od/wms/histdop/v1/histdop`: `by_dop_2003_h` ... `by_dop_2025_h`, each with an `_info` layer, CORS echo [V 2026-11-29]; DOP20 and DOP40 GeoTIFF downloads (1 km, ~50 and ~20 MB) and DOP20 CIR [V] | **CC BY 4.0** (`AccessConstraints`; `Fees: kostenfrei`) [V 2026-11-29]. WMTS terms (Stand 27.10.2023): commercial and non-commercial use, apps and web sites allowed; source note on every screen; no availability guarantee; layers may be removed or replaced at any time [V: <https://www.geodaten.bayern.de/odd/m/3/pdf/WMTS_Nutzungshinweise.pdf>] | WMTS "Luftbild Bayern" (DOP at large zooms, Sentinel-2 2018 at small zooms): "© Datenquellen: Bayerische Vermessungsverwaltung, Europäische Union, enthält Copernicus Sentinel-2 Daten 2018, verarbeitet durch das Bundesamt für Kartographie und Geodäsie (BKG)"; WMS and downloads: "Bayerische Vermessungsverwaltung – www.geodaten.bayern.de" (+ "Lizenz: CC BY 4.0", "(Daten verändert)" where changed) [V 2026-11-29] | **V** (closes the "most important gap") |
| Berlin | SenStadt (Geoportal Berlin) | **agency WMS** `https://gdi.berlin.de/services/wms/dop_2025_fruehjahr` (`dop_2025`, "DOP20RGBI"), CORS *; `…/truedop_2025_sommer` also answers [V 2026-11-29] (corrected 2026-11-29: was "agency WMS UNVERIFIED, only a mirror") | 20 cm | 2017-2026 yearly; TrueDOP summer 2025 (E; 2025 services V) | yearly series (E) | **dl-de/zero-2-0** [V 2026-11-29: capabilities `Fees`] | ELI: "Geoportal Berlin/Digitale farbige Orthophotos 2026 (DOP20RGB)" (E); none required under dl-zero | V |
| Brandenburg | LGB | `https://isk.geobasis-bb.de/mapproxy/dop20c/service/wms` (`bebb_dop20c`, Berlin included; info `bb_dop_info` "DOP - Aktualitätsübersicht"), CORS *, MaxWidth 8000 [V 2026-11-29] | 20 cm | 2020-2023 (mix by area) (E) | Actuality map (E) | **dl-de/by-2-0** [V 2026-11-29] | "© GeoBasis-DE/LGB, dl-de/by-2-0", plus "© Geoportal Berlin, dl-de/by-2-0" where Berlin data is shown; "(Daten geändert)" optional [V 2026-11-29] | V |
| Bremen | GeoInformation Bremen | `https://geodienste.bremen.de/wms_dop20_2023` (`DOP20_2023_HB`, `DOP20_2023_BHV`), CORS * [V 2026-11-29] (corrected 2026-11-29: was "not in ELI") | 20 cm | 2023 | `wms_dop20_2024` and `_2025` not found (404) [V] | **CC BY** (version not stated) [V 2026-11-29] | "Landesamt GeoInformation Bremen" [V 2026-11-29] | V (little whitewater) |
| Hamburg | LGV | `https://geodienste.hamburg.de/wms_dop_zeitreihe_belaubt` (`dop_zeitreihe_belaubt`), CORS * [V 2026-11-29]; `wms_dop_zeitreihe_unbelaubt` (E) | 20 cm | leaf-on 2024, leaf-off 2026 (names, E) | time series in the same services | **dl-de/by-2-0**, but the leaf-on series also contains **Pléiades satellite images under a closed licence** ("Andere geschlossene Lizenz", "Pléiades 1A/B © CNES (2022), Distribution Airbus DS") [V 2026-11-29] | "Freie und Hansestadt Hamburg, Landesbetrieb Geoinformation und Vermessung (LGV)" [V 2026-11-29] | V (no whitewater) |
| Hessen | HVBG | `https://www.gds-srv.hessen.de/cgi-bin/lika-services/ogc-free-images.ows` (`he_dop20_rgb`; info `he_dop_rgb_info`), CORS *, MaxWidth 3000 [V 2026-11-29] | 20 cm | 2019-2020 (ELI; may be stale) | CIR layers [V] | **§ 18 HVGG: "Jede Nutzung … ist ohne Einschränkung oder Bedingung erlaubt"**; free under § 24 HVGG (corrected 2026-11-29: was "Hessian survey fee ordinance VermGeoInfGHEV § 18") [V 2026-11-29] | none required; if a source note is given it must say the data were changed [V]. ELI: "Geobasisdaten © Hessische Verwaltung für Bodenmanagement und Geoinformation: Digitale Orthophotos" (E) | V; ELI zoom range 16-19 |
| Mecklenburg-Vorpommern | LAiV | `https://www.geodaten-mv.de/dienste/adv_dop` (`mv_dop`; info `mv_dop_info`), CORS * [V 2026-11-29] | 20 cm | — | yearly 2019-2024 layers (E) | `Fees`: "Es gelten keine Bedingungen"; `AccessConstraints` require a source note; licence name not in the capabilities [V]; ELI: CC BY 4.0 (E) | "© GeoBasis-DE/M-V <Jahr der letzten Datenlieferung>" [V 2026-11-29]; ELI: "© GeoBasis-DE/MV <YEAR>, CC-by 4.0, www.laiv-mv.de" (E) | V (no whitewater) |
| Niedersachsen | LGLN | `https://opendata.lgln.niedersachsen.de/doorman/noauth/dop_wms` (`ni_dop20`; info `ni_dop20_info`), CORS *, MaxWidth 15000 [V 2026-11-29] | 20 cm | — | — | **CC BY 4.0** in the capabilities [V 2026-11-29]; the LGLN portal page says dl-de/by-2-0 with a logo (see terrain file §3) | "LGLN (year) Creative Commons Namensnennung – 4.0 International (CC BY 4.0)" [V 2026-11-29] (corrected 2026-11-29: was ELI's "© GeoBasis-DE/LGLN YEAR") | V (Harz) |
| Nordrhein-Westfalen | Geobasis NRW (Bezirksregierung Köln) | `https://www.wms.nrw.de/geobasis/wms_nw_dop` (`nw_dop_rgb`, `nw_dop_cir`, `nw_dop_nir`; info `nw_dop_utm_info`), CORS echo, MaxWidth 5000 [V 2026-11-29]; `wms_nw_idop`, `wms_nw_vdop` (E) | 10 cm True DOP (E) | — | historic DOP service UNVERIFIED | **dl-de/zero-2-0** ("Jede Nutzung ist ohne Einschränkungen oder Bedingungen zulässig") [V 2026-11-29: capabilities `Fees`] | none required; "Geobasis NRW" (UNVERIFIED wording) | V (Sauerland) |
| Rheinland-Pfalz | LVermGeo RLP | `https://geo4.service24.rlp.de/wms/rp_dop20.fcgi` (`rp_dop20`; info `rp_dop20_info`), CORS *, `public, max-age=561600` [V 2026-11-29] | 20 cm | — | yearly 2016-2024 layers (E): before/after the July 2021 Ahr flood | **dl-de/by-2-0** [V 2026-11-29] | "©GeoBasis-DE / LVermGeoRP (Jahr des Datenbezugs), dl-de/by-2-0" [V 2026-11-29]; ELI adds "www.lvermgeo.rlp.de" (E) | V (Eifel) |
| Saarland | LVGL | `https://geoportal.saarland.de/freewms/truedop` ("WMS SL DOP20 (2026)"; `sl_dop20_rgb`, CIR, IR; info `sl_dop_info`), CORS * [V 2026-11-29] | 20 cm, True DOP | 2026 (service title) [V] | — | not stated in the capabilities (`Fees: None`, `AccessConstraints: noLimitations`) [V]; ELI: dl-de/by-2-0 (E) | ELI: "© Saarländer Landesamt für Vermessung, Geoinformation und Landentwicklung - dl-de/by-2-0 (https://www.govdata.de/dl-de/by-2-0)" (E) | V (service), E (licence); ELI min zoom 10 |
| Sachsen | GeoSN | `https://geodienste.sachsen.de/wms_geosn_dop-rgb/guest` (`sn_dop_020`; info `sn_dop_020_info`), CORS *, `Cache-Control: private`, MaxWidth 4096 [V 2026-11-29]; raw DOP `.../wms_geosn_rohdop-rgb/guest` (`sn_rohdop_020`) (E) | 20 cm | per area via info (`04.04. + 20.04.2025` at the Zschopau, Chemnitz block) [V 2026-11-29] (ELI said 2022-2023) | series 2005, 2006-2008, 2009-2011, 2012-2014, 2015-2017, 2018-2020, 2021-2022, 2023-2024 (`.../wms_geosn_dop_2023_2024/guest`, `dop_2023_2024_rgb`) (E) | **dl-de/by-2-0** pattern per SächsGDNutzVO [V 2026-11-29: <https://www.landesvermessung.sachsen.de/allgemeine-nutzungsbedingungen-8954.html>]; capabilities point to `https://geoportal.sachsen.de/nutzungsbedingungen.html` [V] | "Quelle: GeoSN, dl-de/by-2-0" (electronic media) [V 2026-11-29] | V (Erzgebirge); best historic series |
| Sachsen-Anhalt | LVermGeo LSA | `https://www.geodatenportal.sachsen-anhalt.de/wss/service/ST_LVermGeo_DOP_WMS_OpenData/guest` (`lsa_lvermgeo_dop20_2`; also `lsa_lvermgeo_dop100_unbesch`) [V 2026-11-29] | 20 cm | from 2019 (E) | — | **dl-de/by-2-0** (LVermGeo Nutzungsbedingungen, open-data page) [V 2026-11-29]; nothing in the capabilities | "© GeoBasis-DE/LVermGeo LSA" (E) | V; **CORS broken**: every response carries `Access-Control-Allow-Origin: *` and a second `Access-Control-Allow-Origin: <origin>`; browsers reject two values |
| Schleswig-Holstein | LVermGeo SH | `https://dienste.gdi-sh.de/WMS_SH_DOP20col_OpenGBD` (`sh_dop20_rgb`), CORS echo [V 2026-11-29] (corrected 2026-11-29: was UNVERIFIED) | 20 cm | — | — | **CC BY 4.0** [V 2026-11-29] | "© GeoBasis-DE/LVermGeo SH/CC BY 4.0" [V 2026-11-29] | V (no whitewater) |
| Thüringen | TLBG / GDI-Th | `https://www.geoproxy.geoportal-th.de/geoproxy/services/DOP` (`th_dop`; grey, CIR, 2 m variants; info `th_dop_info`), CORS * [V 2026-11-29] | 20 cm | per tile via info (`Erstellung=21.06.2025`, `Publikation=2026-02` on the Schwarza) [V 2026-11-29] | — | **CC BY 4.0** (corrected 2026-11-29: was dl-de/by-2-0 per ELI) [V 2026-11-29: capabilities `Fees`] | "© GDI-Th" [V 2026-11-29] (ELI's "© Thüringer Landesamt für Bodenmanagement und Geoinformation - dl-de/by-2-0 …" is outdated) | V; ELI min zoom 10 |

City services also exist (München 20 cm 2025, Köln TrueDOP 2024, Frankfurt, Stuttgart, Regionalverband Ruhr
DOP10) (E); not needed for rivers.

**Bayern base maps** [V 2026-11-29]: the same WMTS has `by_webkarte`, `by_webkarte_grau`, `by_label` and
`by_amtl_karte` (PNG, z0-19 in `smerc`, CORS *, `max-age=2500000`), credit "© Datenquellen: Bayerische
Vermessungsverwaltung, GeoBasis-DE / BKG 2023 – Daten verändert" (Webkarte; topographic maps: "… BKG 2021/2023 –
Daten verändert"); vector style `https://vtod1.bayernwolke.de/styles/by_style_standard.json` (CORS *, CC BY 4.0).

## 4. Gaps and fallbacks

| Gap | Fallback |
|---|---|
| Sachsen-Anhalt WMS: duplicate CORS headers (Harz: Bode, Selke) | EOX 2025 underneath; deep link to the Sachsen-Anhalt viewer; or a pre-rendered corridor cache (dl-de/by-2-0 allows it; owner decision). Re-probe later: a server fix would close it |
| Bayern: none for the pilot (`by_dop` WMTS, DOP20 WMS, historic WMS, dates per image all verified) | EOX 2025 below the WMTS for the area outside Bayern (Austrian headwaters) |
| No national DOP mosaic (BKG's DOP20 costs from 2,500 €) | 16 Land sources with `bounds` (Land polygons' bounding boxes overlap: use PNG with transparency near borders, or clip by drawing order; BW's layer is already clipped at its border) |
| Per-river capture dates | GetFeatureInfo on the Land's info layer (most Länder); Bayern answers with CORS, the others are untested for CORS on GetFeatureInfo; else the Land-level year from the layer |
| WMS speed and server load | Request only at z ≥ 12 (`minzoom`), cache headers permitting; consider an own pre-rendered tile cache of river corridors (allowed under dl-de/CC BY; owner decision). Not needed for Bayern (WMTS) |
| Artifact build | EOX region images, as in NZ; or Bayern WMTS tiles (CC BY 4.0 allows pre-rendered images) |

## 5. Gotchas

1. **WMS, not tiles** (except Bayern): each 256 px tile is a server-side render; 15 Länder services behave
   differently (max image size 3000-15000 px [V 2026-11-29]; speed and rate limits UNVERIFIED). Set `minzoom` (ELI
   uses 10 for Saarland and Thüringen, 16 for Hessen) and `bounds` per source.
2. **CORS** [V 2026-11-29]: 15 of 16 Land services and all national ones pass the probe (CORS * or echo). Sachsen-
   Anhalt returns two `Access-Control-Allow-Origin` headers, which a browser treats as a failure; MapLibre cannot
   draw it. Bayern's WMS also sends `Access-Control-Allow-Credentials: true` with the echoed origin; that is fine for
   anonymous requests. (corrected 2026-11-29: was "CORS unknown for every Land WMS")
3. **UTM by default**: Länder WMS default to EPSG:25832/25833; always request `CRS=EPSG:3857` (WMS 1.3.0
   axis order is not an issue for 3857).
4. **Attribution with a year** ("(year)", "<Jahr der letzten Datenlieferung>"): fill the current year per Land;
   sixteen strings. Bayern's WMTS string is long because the layer mixes DOP and Sentinel-2 2018 (BKG).
5. **Licence per Land differs** (dl-de/by-2-0, dl-de/zero-2-0, CC BY 4.0, Hessen's § 18 HVGG) and can disagree
   within one agency (Niedersachsen, terrain file §3); OSM permission letters in ELI are not licences for River
   Finder. Hamburg's leaf-on series mixes in closed-licence Pléiades images [V 2026-11-29].
6. **Mirrors** (`tiles.codefor.de` for Berlin) are community services for OSM; use the agency services (Berlin's
   exist, §3).
7. **Leaf state**: capture dates read in this pass are spring-summer, not leaf-off: Bayern 22 May 2026, Sachsen
   April 2025, Thüringen 21 June 2025 [V 2026-11-29] (corrected 2026-11-29: was "mostly spring (leaf-off or early
   leaf)"). Hamburg labels leaf-on/leaf-off explicitly (E). Channels under deciduous canopy are better seen in the
   DGM hillshade.
8. **TrueDOP vs DOP**: True orthophotos (Baden-Württemberg [V], Saarland, NRW 10 cm, Berlin 2025 summer) remove
   building lean; in gorges the difference is small, but edges between True and standard DOP at Land borders can
   look shifted.
9. **Ahr 2021 flood**: RLP yearly layers show the valley before and after; river channels in the 2021-2022
   imagery differ from today's DGM if the DGM predates the flood (cross-axis **terrain**, **hydrography**).
10. **BKG URLs**: TopPlusOpen in leaflet-providers uses `http://` (E); use `https://` (verified working) (mixed
    content blocks `http` tiles on GitHub Pages).
11. **Dams and regulated reaches** are common (Talsperren in Harz, Sauerland, Erzgebirge); imagery shows
    reservoirs but not release schedules (cross-axis **dams/hydro**).
12. **Network**: all hosts probed here were reachable on 2026-11-29; the `web data` step and the site need them.
13. **No availability promise** (new): Bayern's WMTS terms say layers may be removed or replaced at any time and
    availability is not guaranteed [V 2026-11-29]; keep EOX underneath.

## 6. Open questions for the owner

1. ~~Bayern first? If so, someone needs to confirm the Bayern open-data DOP (40 cm vs 20 cm, licence, WMS URL).~~
   Answered 2026-11-29: DOP20 is open under CC BY 4.0, as a WMTS in Web Mercator with CORS, plus WMS, a historical
   WMS 2003-2025 and per-image dates (§3).
2. Live WMS from up to 15 Länder (Bayern is tiled), or an own pre-rendered tile cache of river corridors (hosting
   size, load on Land servers; allowed by the open licences)? Sachsen-Anhalt needs one of these or a deep link
   until its CORS header is fixed.
3. basemap.de (national, German labels, CC BY 4.0) or OpenFreeMap (global, same look as other countries) for the
   topographic base map? For the Bayern pilot, Webkarte Bayern is a third option.
4. Historic layers (Bayern 2003-2025, Sachsen 2005-2024, RLP 2016-2024): add as a "year" selector, or deep link only?
5. Should the card say "Aerial photo: 20 cm, Bayern, flown 22 May 2026" from GetFeatureInfo (Bayern answers with
   CORS), or "Land Sachsen (2025)" from the layer metadata where GetFeatureInfo lacks CORS?
6. ~~Allow these hosts in a follow-up session …~~ Done 2026-11-29. New: Sachsen-Anhalt's duplicate CORS header
   is a server bug; only the owner could report it to LVermGeo LSA.

## 7. Sources (accessed 2026-11-29)

- Verification pass: capabilities and one GetMap/tile per service, each with the `Origin` header, for every
  endpoint in §2 and §3 (URLs in the tables) [V].
- Bayern: open-data catalogue `https://geodaten.bayern.de/opengeodata/json/opengeodata_datensaetze.json`; WMTS
  capabilities `https://geoservices.bayern.de/od/wmts/geobasis/v1/1.0.0/WMTSCapabilities.xml`; WMTS terms
  <https://www.geodaten.bayern.de/odd/m/3/pdf/WMTS_Nutzungshinweise.pdf>; open-data terms
  <https://www.geodaten.bayern.de/odd/m/3/html/nutzungsbedingungen.html>; product page
  <https://www.ldbv.bayern.de/produkte/luftbilder/orthophotos.html> [V].
- Sachsen terms <https://www.landesvermessung.sachsen.de/allgemeine-nutzungsbedingungen-8954.html>;
  Sachsen-Anhalt open data <https://www.lvermgeo.sachsen-anhalt.de/de/gdp-open-data.html>; BKG DOP shop
  <https://gdz.bkg.bund.de/index.php/default/digitale-geodaten/digitale-orthophotos.html>; dl-de/by-2-0 text
  <https://www.govdata.de/dl-de/by-2-0> [V].
- OSM editor-layer-index build 2026-11-28 (entries `Baden_Wuerttemberg-DOP20`, `Berlin-2017`...`Berlin-2026`,
  `Berlin-2025-Summer`, `Brandenburg-DOP20c`, `Hamburg-DOP20-belaubt`, `Hamburg-DOP20-unbelaubt`, `Hessen-DOP20`,
  `mv-DOP20`, `mv-DOP20-2019`...`-2024`, `Niedersachsen-DOP20`, `nrw_ortho_wms`, `nrw_idop_wms`, `nrw_vdop_wms`,
  `Rheinland-Pfalz-DOP20`, `Rheinland-Pfalz-DOP20-2016`...`-2024`, `Saarland-DOP20`, `GEOSN-DOP-RGB`,
  `GEOSN-ROHDOP-RGB`, `GEOSN-DOP-2005`...`GEOSN-DOP-2023_2024`, `LSA-DOP20`, `Thuringia-DOP20`; projections from
  `available_projections`): https://raw.githubusercontent.com/osmlab/editor-layer-index/gh-pages/imagery.geojson (E)
- leaflet-providers (TopPlusOpen definition): https://raw.githubusercontent.com/leaflet-extras/leaflet-providers/master/leaflet-providers.js (E)
- @xtramaps/web-map-cesium 1.2.3 README (basemap.de raster template): https://www.npmjs.com/package/@xtramaps/web-map-cesium (E)
- EOX capabilities and tiles: https://tiles.maps.eox.at/wmts/1.0.0/WMTSCapabilities.xml (D, P, V)
- OpenFreeMap README: https://raw.githubusercontent.com/hyperknot/openfreemap/main/README.md (D)

## Verification log (2026-11-29)

**Checked**: 21 services (16 Land DOP services, Bayern's WMTS, historical and DOP40 WMS, basemap.de raster and
vector, TopPlusOpen, EOX over Bayern, OpenFreeMap, VersaTiles) by capabilities and one tile or GetMap each with the
`Origin` header, plus GetFeatureInfo dates in Bayern, Sachsen and Thüringen, and the licence pages of Bayern,
Sachsen, Sachsen-Anhalt and BKG. About 110 facts are now [V 2026-11-29] (endpoint, EPSG:3857, CORS, licence,
attribution, zoom range, caching, date mechanism per service).

**Corrected (16)**: Bayern DOP20 is open (was "40 cm open, 20 cm unknown") and tiled as a Web Mercator WMTS (was WMS
only); Bayern historical DOP 2003-2025 exists; capture dates are machine-readable in most Länder (was "few"); CORS is
known for all services (was unknown), and Sachsen-Anhalt's is broken; Thüringen CC BY 4.0 "© GDI-Th" (was
dl-de/by-2-0); Niedersachsen CC BY 4.0 "LGLN (year)" (was "© GeoBasis-DE/LGLN YEAR", licence unverified);
Baden-Württemberg open under dl-de/by-2-0 for everyone (was "special permission"); Hessen § 18 / § 24 HVGG (was
VermGeoInfGHEV); Berlin and Bremen agency WMS exist (were mirror only / not in ELI); Schleswig-Holstein CC BY 4.0
verified; Hamburg mixes closed-licence Pléiades images; TopPlusOpen attribution string replaced; basemap.de CC BY 4.0
and attribution verified; BKG national DOP costs from 2,500 €; DOP flights read are spring-summer, not leaf-off;
Sachsen's current DOP at the Zschopau is 2025 (ELI 2022-2023).

**Still unverified, and why**: GSD of NRW's 10 cm layers and the `idop`/`vdop` services, historic series outside
Bayern (Sachsen, RLP, MV, Berlin) and Hamburg's leaf-off service (not probed; low priority for the Bayern pilot);
CORS of GetFeatureInfo outside Bayern; rate limits and tile speed under load (single requests only); Saarland's and
MV's licence names (not in their capabilities); BayernAtlas aerial layer id; HVD regulation wording (EUR-Lex bot
wall); basemap.de `bm_web_gry` / `bm_web_top` styles.

**Readiness**: for the **Bayern pilot the imagery axis is ready** (was "workable with gaps", with Bayern the "most
important gap"): open 20 cm DOP as CORS-enabled Web Mercator tiles under CC BY 4.0, no key, dates per image,
23 years of history, an official topographic base map and relief. Nationally it is ready except Sachsen-Anhalt (CORS
bug) and the NC-SA EOX fallback, which is unchanged. **Recommended source changes** for Bayern from "Land DOP WMS" to
the `by_dop` WMTS; the per-river date changes from "layer year" to GetFeatureInfo on each Land's info layer.
