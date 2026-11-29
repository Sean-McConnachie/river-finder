# Germany: aerial imagery and base maps (axis 09)

Researched 2026-11-29 for porting River Finder to Germany. Main axis report:
[../../09-imagery-basemaps.md](../../09-imagery-basemaps.md). NZ reference:
[../new-zealand/09-imagery-basemaps.md](../new-zealand/09-imagery-basemaps.md).

Tags: **P** probed in this session (HTTP request with an `Origin` header), **D** read from the provider's own
document or configuration, **E** secondary, read in this session (OSM editor-layer-index build 2026-11-28,
"ELI", or a maintained open-source client), **UNVERIFIED** prior knowledge or a web-search summary.
No German host (BKG or any Land) was reachable from this session: every one was refused by the network proxy.
So nothing German was probed, and CORS is **UNVERIFIED** for every German service. ELI's licence links are
mostly permissions given to OpenStreetMap; the licence named in each Land's attribution text is the better
guide, and is reported as such.

## 1. Recommendation

| Need | Recommended | Why | Confidence |
|---|---|---|---|
| Aerial photos | **One source per Land: the Land's DOP WMS** (20 cm; NRW 10 cm), requested as 256 px GetMap tiles in EPSG:3857, each source limited to its Land with `bounds` | No national open DOP mosaic was found; every Land publishes DOP; 13 are in ELI with URL, attribution and EPSG:3857 (E) | E; Bayern, Bremen, Schleswig-Holstein UNVERIFIED |
| Satellite base and fallback | **EOxCloudless 2025** | Global, 10 m, no key, CORS (P: tiles over the Harz return 200 at z14-17); CC BY-NC-SA 4.0 (D) | P, D |
| Per-river capture date | Per Land: the WMS layer's year or the Land's actuality map (Brandenburg publishes one, E); otherwise the Land name and "date per Land" | Few Länder publish per-sheet flight dates in a machine-readable form (UNVERIFIED) | E / UNVERIFIED |
| Topographic | **basemap.de Web Raster** (BKG, national, Web Mercator tile template known, E) or basemap.de Web Vektor; **TopPlusOpen** as an alternative; OpenFreeMap as a no-key OSM option | National, consistent; open licence (UNVERIFIED wording) | E / UNVERIFIED |
| Relief | **Own hillshade** from the routing DEM (terrain axis: the Länder DGM1, mostly open) | Same as NZ | — |
| Historical / leaf-off | Land time series where published: Rheinland-Pfalz 2016-2024, Mecklenburg-Vorpommern 2019-2024, Sachsen 2005-2024, Berlin 2017-2026, Hamburg leaf-on and leaf-off (E) | Rivers before and after floods (e.g. Ahr 2021 in RLP); leaf-off shows channels in deciduous forest | E |
| Deep links | Land viewers (BayernAtlas, TIM-online NRW, Geoportal BW, Geoportal Sachsen ...), Google Maps satellite, Bing, Apple, OSM | Familiar to German paddlers | UNVERIFIED URL formats |

First pilot Länder by whitewater: Bayern (Alps and Bavarian Forest: Isar, Loisach, Ammer, Saalach; verify its
open DOP first), Baden-Württemberg (Black Forest), Sachsen (Erzgebirge), Niedersachsen and Sachsen-Anhalt
(Harz: Oker, Bode), NRW (Sauerland), Rheinland-Pfalz (Eifel), Thüringen.

## 2. National services

| Name | Provider | Endpoint | Coverage | Resolution / zoom | Dates | Protocol | CORS | Key | Limits | Caching | Licence | Attribution | Tag |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| basemap.de Web Raster (colour) | BKG with the Länder (AdV) | `https://sgx.geodatenzentrum.de/wmts_basemapde/tile/1.0.0/de_basemapde_web_raster_farbe/default/GLOBAL_WEBMERCATOR/{z}/{y}/{x}.png` (E: `@xtramaps/web-map-cesium` 1.2.3, npm 2026-11-18); grey variant `de_basemapde_web_raster_grau` (UNVERIFIED) | Germany | to z18 or so (UNVERIFIED) | Continuous updates (UNVERIFIED) | WMTS REST | UNVERIFIED | none (UNVERIFIED) | UNVERIFIED | UNVERIFIED | CC BY 4.0 (UNVERIFIED) | "© GeoBasis-DE / BKG (year) CC BY 4.0" (UNVERIFIED); one client shows "Geobasis NRW / © basemap.de / BKG" (E) | E (URL) |
| basemap.de Web Vektor | BKG | style `https://sgx.geodatenzentrum.de/gdz_basemapde_vektor/styles/bm_web_col.json` (also `bm_web_gry`, `bm_web_top`) (UNVERIFIED) | Germany | vector | — | Vector tiles + MapLibre styles (UNVERIFIED) | UNVERIFIED | none (UNVERIFIED) | UNVERIFIED | — | CC BY 4.0 (UNVERIFIED) | as above (UNVERIFIED) | UNVERIFIED |
| basemap.de relief / hillshade | BKG | UNVERIFIED | Germany | — | — | — | — | — | — | — | — | — | UNVERIFIED (own hillshade preferred) |
| TopPlusOpen | BKG | `https://sgx.geodatenzentrum.de/wmts_topplus_open/tile/1.0.0/{web|web_grau}/default/WEBMERCATOR/{z}/{y}/{x}.png` (E: leaflet-providers, which uses `http://`; use https) | Germany in detail, Europe/world smaller scales (UNVERIFIED) | z18 (E) | — | WMTS REST | UNVERIFIED | none | UNVERIFIED | UNVERIFIED | leaflet-providers says dl-de/by-2-0 (E); BKG's current wording UNVERIFIED | "© Bundesamt für Kartographie und Geodäsie (year), Datenquellen: ..." (UNVERIFIED); leaflet-providers: "Map data: © dl-de/by-2-0" (E) | E |
| National DOP from BKG | BKG | `sgx.geodatenzentrum.de` DOP services (UNVERIFIED: historically restricted to federal users) | Germany | 20-40 cm | — | WMS | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED; do not rely on it |
| EOxCloudless 2025 | EOX | `https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/g/{z}/{y}/{x}.jpg` | Global | 10 m, native z14 | 2025 mosaic | WMTS REST | **P** (reflects Origin) | none | not stated | pre-render allowed (NC-SA) | CC BY-NC-SA 4.0 (D) | "EOxCloudless https://cloudless.eox.at by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2025)" (D) | P, D |
| OpenFreeMap | OpenFreeMap | `https://tiles.openfreemap.org/styles/liberty` | Global (OSM; OSM is very detailed in Germany) | vector | weekly | vector tiles | UNVERIFIED | none | none (D) | — | MIT / ODbL | "OpenFreeMap © OpenMapTiles Data from OpenStreetMap" (D) | D |
| VersaTiles | VersaTiles project (Germany) | `https://tiles.versatiles.org` (UNVERIFIED) | Global OSM | vector | — | vector tiles | UNVERIFIED | none (UNVERIFIED) | UNVERIFIED | — | ODbL | OSM | UNVERIFIED |

Legal frame: since 9 June 2024 the EU High-Value Datasets regulation (EU) 2023/138 requires orthoimagery to be
free, via APIs, under CC BY 4.0 or an equivalent or more permissive licence (UNVERIFIED wording). The German
open licences are Datenlizenz Deutschland Namensnennung 2.0 (dl-de/by-2-0, attribution required) and
Datenlizenz Deutschland Zero 2.0 (dl-de/zero-2-0, no conditions); both allow use in a public web map and
pre-rendered images (prior knowledge, UNVERIFIED per Land).

## 3. Per Land (DOP services)

All WMS below advertise EPSG:3857 in ELI (E), so MapLibre can request them with
`...&SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&CRS=EPSG:3857&BBOX={bbox-epsg-3857}&WIDTH=256&HEIGHT=256&FORMAT=image/png&TRANSPARENT=TRUE&STYLES=&LAYERS=<layer>`.

| Land | Agency | WMS endpoint (layer) | GSD | Dates in ELI | Historic / other layers | Licence (per attribution) | Attribution text (ELI) | Tag |
|---|---|---|---|---|---|---|---|---|
| Baden-Württemberg | LGL-BW | `https://owsproxy.lgl-bw.de/owsproxy/ows/WMS_LGL-BW_ATKIS_DOP_20_C` (`IMAGES_DOP_20_RGB`) | 20 cm | — | — | dl-de/by-2-0; "Verwendung unter besonderer Erlaubnis" (special permission, given for OSM); general open status UNVERIFIED | "© LGL-BW (2025) - dl-de/by-2-0 (https://www.govdata.de/dl-de/by-2-0) - Verwendung unter besonderer Erlaubnis" | E |
| Bayern | LDBV | not in ELI; open-data WMS `https://geoservices.bayern.de/od/wms/dop/v1/dop40` (UNVERIFIED) | 40 cm open (UNVERIFIED); 20 cm open status UNVERIFIED | UNVERIFIED | BayernAtlas historical aerials (UNVERIFIED) | CC BY 4.0 (UNVERIFIED) | UNVERIFIED ("© Bayerische Vermessungsverwaltung"?) | UNVERIFIED. **Most important gap** for the Alps |
| Berlin | SenStadt (Geoportal Berlin) | agency WMS UNVERIFIED (ELI lists only a codefor.de mirror: `https://tiles.codefor.de/berlin/geoportal/luftbilder/{year}-dop20rgb/{z}/{x}/{y}.png`) | 20 cm | 2017-2026 yearly; TrueDOP summer 2025 | yearly series; older archive UNVERIFIED | dl-de/zero-2-0 (UNVERIFIED; ELI links a Datenlizenz permission PDF for OSM) | "Geoportal Berlin/Digitale farbige Orthophotos 2026 (DOP20RGB)" | E (mirror only; do not use the mirror) |
| Brandenburg | LGB | `https://isk.geobasis-bb.de/mapproxy/dop20c/service/wms` (`bebb_dop20c`, Berlin included) | 20 cm | 2020-2023 (mix by area) | Actuality map: `https://data.geobasis-bb.de/geobasis/information/aktualitaeten/bb_dop_aktu...` (E, truncated in ELI) | dl-de/by-2-0 | "GeoBasis-DE/LGB / BB-BE DOP20c, dl-de/by-2-0; Geoportal Berlin / DOP20, dl-de/by-2-0" | E |
| Bremen | GeoInformation Bremen | not in ELI | — | — | — | UNVERIFIED | UNVERIFIED | UNVERIFIED (little whitewater) |
| Hamburg | LGV | `https://geodienste.hamburg.de/wms_dop_zeitreihe_belaubt` (`dop_zeitreihe_belaubt`), `https://geodienste.hamburg.de/wms_dop_zeitreihe_unbelaubt` (`dop_zeitreihe_unbelaubt`) | 20 cm | leaf-on 2024, leaf-off 2026 (names) | time series in the same services | UNVERIFIED (metadata records on metaver.de) | "Freie und Hansestadt Hamburg, Landesbetrieb Geoinformation und Vermessung" | E (no whitewater) |
| Hessen | HVBG | `https://www.gds-srv.hessen.de/cgi-bin/lika-services/ogc-free-images.ows` (`he_dop20_rgb`) | 20 cm | 2019-2020 (ELI; may be stale) | — | Free use under the Hessian survey fee ordinance (ELI links `VermGeoInfGHEV` §18); licence name UNVERIFIED | "Geobasisdaten © Hessische Verwaltung für Bodenmanagement und Geoinformation: Digitale Orthophotos" | E; ELI zoom range 16-19 |
| Mecklenburg-Vorpommern | LAiV | `https://www.geodaten-mv.de/dienste/adv_dop` (`mv_dop`) | 20 cm | — | yearly 2019-2024 layers (E) | **CC BY 4.0** | "© GeoBasis-DE/MV <YEAR>, CC-by 4.0, www.laiv-mv.de" | E (no whitewater) |
| Niedersachsen | LGLN | `https://opendata.lgln.niedersachsen.de/doorman/noauth/dop_wms` (`ni_dop20`) | 20 cm | — | — | CC BY 4.0 (UNVERIFIED; open-data hub linked) | "© GeoBasis-DE/LGLN YEAR" | E (Harz) |
| Nordrhein-Westfalen | Geobasis NRW (Bezirksregierung Köln) | `https://www.wms.nrw.de/geobasis/wms_nw_dop` (`nw_dop_rgb`, True DOP from the point cloud, 10 cm); `wms_nw_idop` (`nw_idop_rgb`, 20 cm RGBI); `wms_nw_vdop` (`nw_vdop_rgb`, 10 cm interim) | 10 cm | — | historic DOP service UNVERIFIED | NRW licence conditions PDF (`lizenzbedingungen_geobasis_nrw.pdf`); dl-de/zero-2-0 (UNVERIFIED) | none in ELI; UNVERIFIED ("Geobasis NRW") | E (Sauerland) |
| Rheinland-Pfalz | LVermGeo RLP | `https://geo4.service24.rlp.de/wms/rp_dop20.fcgi` (`rp_dop20`) | 20 cm | — | yearly 2016-2024 layers (E): before/after the July 2021 Ahr flood | dl-de/by-2-0 | "©GeoBasis-DE / LVermGeoRP<YEAR>, dl-de/by-2-0, www.lvermgeo.rlp.de" | E (Eifel) |
| Saarland | LVGL | `https://geoportal.saarland.de/freewms/truedop` (`sl_dop20_rgb`, True DOP) | 20 cm | — | — | dl-de/by-2-0 | "© Saarländer Landesamt für Vermessung, Geoinformation und Landentwicklung - dl-de/by-2-0 (https://www.govdata.de/dl-de/by-2-0)" | E; ELI min zoom 10 |
| Sachsen | GeoSN | `https://geodienste.sachsen.de/wms_geosn_dop-rgb/guest` (`sn_dop_020`); raw DOP `.../wms_geosn_rohdop-rgb/guest` (`sn_rohdop_020`, 2023-2024) | 20 cm | 2022-2023 | series 2005, 2006-2008, 2009-2011, 2012-2014, 2015-2017, 2018-2020, 2021-2022, 2023-2024 (`.../wms_geosn_dop_2023_2024/guest`, `dop_2023_2024_rgb`) | dl-de/by-2-0 (UNVERIFIED) | "Staatsbetrieb Geobasisinformation und Vermessung Sachsen" | E (Erzgebirge); best historic series |
| Sachsen-Anhalt | LVermGeo LSA | `https://www.geodatenportal.sachsen-anhalt.de/wss/service/ST_LVermGeo_DOP_WMS_OpenData/guest` (`lsa_lvermgeo_dop20_2`) | 20 cm | from 2019 | — | free geobasis data ("kostenfreie Geobasisdaten" page); dl-de/by-2-0 (UNVERIFIED) | "© GeoBasis-DE/LVermGeo LSA" | E (Harz: Bode) |
| Schleswig-Holstein | LVermGeo SH | not in ELI; `https://dienste.gdi-sh.de/WMS_SH_DOP20col_OpenGBD` (UNVERIFIED) | 20 cm (UNVERIFIED) | — | — | CC BY 4.0 (UNVERIFIED) | UNVERIFIED | UNVERIFIED (no whitewater) |
| Thüringen | TLBG | `https://www.geoproxy.geoportal-th.de/geoproxy/services/DOP` (`th_dop`) | 20 cm | — | — | dl-de/by-2-0 | "© Thüringer Landesamt für Bodenmanagement und Geoinformation - dl-de/by-2-0 (https://www.govdata.de/dl-de/by-2-0)" | E; ELI min zoom 10 |

City services also exist (München 20 cm 2025, Köln TrueDOP 2024, Frankfurt, Stuttgart, Regionalverband Ruhr
DOP10) (E); not needed for rivers.

## 4. Gaps and fallbacks

| Gap | Fallback |
|---|---|
| Bayern, Bremen, Schleswig-Holstein not verified | EOX 2025 underneath; deep link to BayernAtlas; verify the Bayern open-data WMS before any Alpine pilot |
| No national DOP mosaic | 16 Land sources with `bounds` (Land polygons' bounding boxes overlap: use PNG with transparency near borders, or clip by drawing order) |
| Per-river capture dates | Land-level year from the layer or actuality map; else "date per Land" |
| WMS speed and server load | Request only at z ≥ 12 (`minzoom`), cache headers permitting; consider an own pre-rendered tile cache of river corridors (allowed under dl-de/CC BY; owner decision) |
| Artifact build | EOX region images, as in NZ |

## 5. Gotchas

1. **WMS, not tiles**: each 256 px tile is a server-side render; 16 Länder services behave differently
   (speed, max image size, rate limits UNVERIFIED). Set `minzoom` (ELI uses 10 for Saarland and Thüringen,
   16 for Hessen) and `bounds` per source.
2. **CORS unknown** for every Land WMS (hosts blocked here). Leaflet and iD do not need CORS, MapLibre does.
   A Land without CORS needs either a pre-rendered cache or a deep link.
3. **UTM by default**: Länder WMS default to EPSG:25832/25833; always request `CRS=EPSG:3857` (WMS 1.3.0
   axis order is not an issue for 3857).
4. **Attribution with a year** ("<YEAR>", "(2025)"): fill the current year per Land; sixteen strings.
5. **Licence per Land differs** (dl-de/by-2-0, dl-de/zero-2-0, CC BY 4.0, Hessian fee law); OSM permission
   letters in ELI are not licences for River Finder.
6. **Mirrors** (`tiles.codefor.de` for Berlin) are community services for OSM; use the agency services.
7. **Leaf state**: German DOP flights are mostly spring (leaf-off or early leaf) in many Länder
   (UNVERIFIED per Land); Hamburg labels leaf-on/leaf-off explicitly (E). Leaf-off helps to see small streams.
8. **TrueDOP vs DOP**: True orthophotos (Saarland, NRW 10 cm, Berlin 2025 summer) remove building lean; in
   gorges the difference is small, but edges between True and standard DOP at Land borders can look shifted.
9. **Ahr 2021 flood**: RLP yearly layers show the valley before and after; river channels in the 2021-2022
   imagery differ from today's DGM if the DGM predates the flood (cross-axis **terrain**, **hydrography**).
10. **BKG URLs**: TopPlusOpen in leaflet-providers uses `http://` (E); use `https://` (mixed content blocks
    `http` tiles on GitHub Pages).
11. **Dams and regulated reaches** are common (Talsperren in Harz, Sauerland, Erzgebirge); imagery shows
    reservoirs but not release schedules (cross-axis **dams/hydro**).
12. **Network**: none of the German hosts are on the development allowlist; the `web data` step needs them.

## 6. Open questions for the owner

1. Bayern first? If so, someone needs to confirm the Bayern open-data DOP (40 cm vs 20 cm, licence, WMS URL).
2. Live WMS from up to 16 Länder, or an own pre-rendered tile cache of river corridors (hosting size,
   load on Land servers; allowed by the open licences)?
3. basemap.de (national, German labels) or OpenFreeMap (global, same look as other countries) for the
   topographic base map?
4. Historic layers (Sachsen 2005-2024, RLP 2016-2024): add as a "year" selector, or deep link only?
5. Should the card say "Aerial photo: 20 cm, Land Sachsen (2022-2023)" from the layer metadata, accepting
   coarse dates?
6. Allow these hosts in a follow-up session to probe CORS, capabilities and licences:
   `sgx.geodatenzentrum.de`, `gdz.bkg.bund.de`, `www.basemap.de`, `owsproxy.lgl-bw.de`, `geoservices.bayern.de`,
   `geodaten.bayern.de`, `gdi.berlin.de`, `isk.geobasis-bb.de`, `data.geobasis-bb.de`, `geodienste.bremen.de`,
   `geodienste.hamburg.de`, `www.gds-srv.hessen.de`, `www.geodaten-mv.de`, `opendata.lgln.niedersachsen.de`,
   `www.wms.nrw.de`, `www.bezreg-koeln.nrw.de`, `geo4.service24.rlp.de`, `geoportal.saarland.de`,
   `geodienste.sachsen.de`, `www.geodatenportal.sachsen-anhalt.de`, `dienste.gdi-sh.de`,
   `www.geoproxy.geoportal-th.de`, `tiles.versatiles.org`, `tiles.openfreemap.org`.

## 7. Sources (accessed 2026-11-29)

- OSM editor-layer-index build 2026-11-28 (entries `Baden_Wuerttemberg-DOP20`, `Berlin-2017`...`Berlin-2026`,
  `Berlin-2025-Summer`, `Brandenburg-DOP20c`, `Hamburg-DOP20-belaubt`, `Hamburg-DOP20-unbelaubt`, `Hessen-DOP20`,
  `mv-DOP20`, `mv-DOP20-2019`...`-2024`, `Niedersachsen-DOP20`, `nrw_ortho_wms`, `nrw_idop_wms`, `nrw_vdop_wms`,
  `Rheinland-Pfalz-DOP20`, `Rheinland-Pfalz-DOP20-2016`...`-2024`, `Saarland-DOP20`, `GEOSN-DOP-RGB`,
  `GEOSN-ROHDOP-RGB`, `GEOSN-DOP-2005`...`GEOSN-DOP-2023_2024`, `LSA-DOP20`, `Thuringia-DOP20`; projections from
  `available_projections`): https://raw.githubusercontent.com/osmlab/editor-layer-index/gh-pages/imagery.geojson (E)
- leaflet-providers (TopPlusOpen definition): https://raw.githubusercontent.com/leaflet-extras/leaflet-providers/master/leaflet-providers.js (E)
- @xtramaps/web-map-cesium 1.2.3 README (basemap.de raster template): https://www.npmjs.com/package/@xtramaps/web-map-cesium (E)
- EOX capabilities and tiles: https://tiles.maps.eox.at/wmts/1.0.0/WMTSCapabilities.xml (D, P)
- OpenFreeMap README: https://raw.githubusercontent.com/hyperknot/openfreemap/main/README.md (D)
- Datenlizenz Deutschland texts: https://www.govdata.de/dl-de/by-2-0, https://www.govdata.de/dl-de/zero-2-0 (cited by ELI; not fetched, host blocked)
