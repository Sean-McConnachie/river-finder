# Australia: aerial imagery and base maps (axis 09)

Researched 2026-11-29 for porting River Finder to Australia. Main axis report:
[../../09-imagery-basemaps.md](../../09-imagery-basemaps.md). NZ reference:
[../new-zealand/09-imagery-basemaps.md](../new-zealand/09-imagery-basemaps.md).

Tags: **P** probed in this session (HTTP request with an `Origin` header), **D** read from the provider's own
document or configuration, **E** secondary (OSM editor-layer-index build 2026-11-28, "ELI"), **UNVERIFIED**
prior knowledge or a web-search summary. No Australian government host was reachable from this session (all
refused by the network proxy), so no state service was probed; CORS is UNVERIFIED for every state service.
ArcGIS Server, which most states use, allows all origins by default (prior knowledge, UNVERIFIED per host).

## 1. Recommendation

| Need | Recommended | Why | Confidence |
|---|---|---|---|
| Satellite base, national | **EOxCloudless 2025** (EOX) | Global, 10 m, no key, CORS (P: tiles over the Snowy Mountains and Tasmania's Franklin return 200 at z14-17), already in the pipeline; CC BY-NC-SA 4.0 | P, D |
| Aerial photos | **Per state where open**: NSW Imagery (Spatial Services) and Queensland Latest State Program (public `_AllUsers` layer) first | The only state imagery tile caches listed in ELI with public URLs; tile caches, not WMS | E; licences UNVERIFIED |
| Per-river capture date | **NSW Imagery Dates** in NSW; elsewhere none found | A date-footprint service like the NZ STAC | E |
| Topographic | State topo where listed (NSW Topo Map z16, QldMap Topo z18, LIST Topographic z18) or **OpenFreeMap** nationally | OpenFreeMap needs no key and has no limits (D, README) | E, D |
| Relief | **Own hillshade** from the routing DEM (terrain axis: Geoscience Australia / state LiDAR via ELVIS) | Same as NZ | — |
| Per-date satellite (floods, low water) | DEA Sentinel-2 ARD WMS (`ga_s2m_ard_3`) or Sentinel-2 COGs on AWS | DEA: CC BY 4.0, CORS `*` in its config (D); COGs: CORS `*` (P) | D, P |
| Deep links | Google Maps (satellite), Bing, Apple, OSM, NationalMap, state viewers (SIX Maps, Queensland Globe, MapShareVic, LISTmap) | Paddlers already use them | UNVERIFIED URL formats |

Pilot order by imagery: NSW (Snowy, Nymboida, Gara) or far-north Queensland (Tully, Barron, Johnstone)
first; Tasmania (Franklin, Picton) and Victoria (Mitta Mitta, Thomson, Big River) once their imagery terms
are verified; SA, WA, NT rely on EOX and deep links.

## 2. Service table

| Name | Provider | Endpoint | Coverage | Resolution / zoom | Acquisition dates / metadata | Protocol | CORS | Key | Limits | Caching | Licence | Attribution | Tag |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EOxCloudless 2025 | EOX IT Services | `https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/g/{z}/{y}/{x}.jpg` | Global | 10 m, native z14 | 2025 mosaic | WMTS REST | **P** (reflects Origin) | none | not stated | pre-render allowed (NC-SA) | CC BY-NC-SA 4.0 (D) | "EOxCloudless https://cloudless.eox.at by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2025)" (D) | P, D |
| NSW Imagery | NSW Spatial Services (DCS) | `https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_Imagery/MapServer/tile/{z}/{y}/{x}` | NSW | z1-21 (E) | Mixed state program flights; see Imagery Dates | ArcGIS tile cache (Web Mercator) | UNVERIFIED | none (E) | UNVERIFIED | UNVERIFIED | **Conflict**: Spatial Services copyright page "CC BY 4.0 unless otherwise stated"; 2022 service information sheet "CC BY-ND 4.0"; data portal entries vary (web-search summary, UNVERIFIED) | "© State of New South Wales (Spatial Services, a business unit of the Department of Customer Service NSW). For current information go to spatial.nsw.gov.au." (E) | E |
| NSW Imagery Dates | NSW Spatial Services | `https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_Imagery_Dates/MapServer` (ELI uses `export` as an overlay, z6-21, EPSG:3857) | NSW | — | Capture-date footprints of the imagery (E: name, overlay) | ArcGIS MapServer (query/export) | UNVERIFIED | none | UNVERIFIED | UNVERIFIED | as NSW Imagery | as above (E) | E |
| NSW Topo Map, NSW Base Map | NSW Spatial Services | `.../public/NSW_Topo_Map/MapServer/tile/{z}/{y}/{x}` (z16), `.../public/NSW_Base_Map/MapServer/tile/{z}/{y}/{x}` (z19) | NSW | z16 / z19 (E) | — | ArcGIS tile cache | UNVERIFIED | none | UNVERIFIED | UNVERIFIED | as NSW | as above (E) | E |
| NSW historical imagery (HAPE) | NSW Spatial Services | `https://portal.spatial.nsw.gov.au/tileservices/Hosted/HistoricalImagery{YYYY}/MapServer/tile/{z}/{y}/{x}` for years 1943-2013 (1943, 1944, 1947, 1951, 1955, 1965, 1966, 1969-1972, 1975, 1976, 1978, 1980, 1982-1984, 1986, 1989-1991, 1993, 1994, 1996, 1998, 2001, 2004-2006, 2013) | NSW (partial per year) | up to z21 (1951: z18) (E) | Year per layer | ArcGIS tile cache | UNVERIFIED | none | UNVERIFIED | UNVERIFIED | as NSW | as above (E) | E |
| NSW flood imagery | NSW Spatial Services | `https://portal.spatial.nsw.gov.au/server/rest/services/{Floods_Historical|Floods_2021|Floods_Mar_2022}/MapServer/export?...` | Flood areas: Forbes 2012 and 2016, Hawkesbury-Nepean 2021 and 2022, Lower Clarence 2021, Grafton 2022, Bourke/Brewarrina/Walgett/Mungindi/Mogil Mogil 2021 (E) | 10-25 cm (E) | Flight date per layer (E) | ArcGIS export (dynamic) | UNVERIFIED | none | UNVERIFIED | UNVERIFIED | as NSW | as above (E) | E |
| Queensland imagery, Latest State Program (public) | Qld Department of Resources | `https://spatial-img.information.qld.gov.au/arcgis/rest/services/Basemaps/LatestStateProgram_AllUsers/ImageServer/WMTS/tile/1.0.0/Basemaps_LatestStateProgram_AllUsers/default/GoogleMapsCompatible/{z}/{y}/{x}` | Qld | z0-20 (E) | UNVERIFIED (no date layer found) | WMTS (GoogleMapsCompatible) from an ImageServer | UNVERIFIED | none (E) | UNVERIFIED | UNVERIFIED | Dataset page "Queensland imagery latest state program public basemap service" on data.qld.gov.au (E); CC BY 4.0 UNVERIFIED | "© State of Queensland (Department of Resources) 2024" (E) | E |
| Queensland topo / lite base maps | Qld Department of Resources | `https://spatial-gis.information.qld.gov.au/arcgis/rest/services/Basemaps/QldMap_Topo/MapServer/WMTS/tile/1.0.0/Basemaps_QldMap_Lite/default/GoogleMapsCompatible/{z}/{y}/{x}.png` (as listed in ELI; note the `QldMap_Lite` layer name inside the Topo path), `.../QldMap_Lite/...` | Qld | z4-18 (E) | — | WMTS | UNVERIFIED | none | UNVERIFIED | UNVERIFIED | "Queensland basemap web services" dataset (E); CC BY 4.0 UNVERIFIED | as above (E) | E |
| Vicmap Basemap (aerial, carto) | Vic Department of Transport and Planning | `https://base.maps.vic.gov.au/wmts/...` (AERIAL_WM etc.) | Vic | UNVERIFIED | UNVERIFIED | WMTS | UNVERIFIED | none (UNVERIFIED) | UNVERIFIED | UNVERIFIED | CC BY 4.0 (UNVERIFIED) | "© State of Victoria" (UNVERIFIED wording) | UNVERIFIED; not in ELI |
| Vicmap open data WMS (vector themes) | Vic DEECA | `https://opendata.maps.vic.gov.au/geoserver/wms` (layers e.g. `open-data-platform:hy_watercourse`, `el_contour`, `tr_road`) | Vic | z22 (E) | — | WMS | UNVERIFIED | none | UNVERIFIED | UNVERIFIED | CC BY (E: Vicmap CC BY permission letter to OSM 2018) | "The State of Victoria Department of Energy, Environment and Climate Action 2026" (E) | E (useful for hydrography/access axes) |
| theLIST Topographic | Land Tasmania (NRE Tas) | `https://services.thelist.tas.gov.au/arcgis/rest/services/Basemaps/Topographic/MapServer/tile/{z}/{y}/{x}` | Tas | z0-18 (E) | — | ArcGIS tile cache | UNVERIFIED | none | UNVERIFIED | UNVERIFIED | UNVERIFIED (ELI links to Land Tasmania waivers for OSM) | "the LIST © State of Tasmania" (E) | E |
| theLIST Orthophoto | Land Tasmania | `https://services.thelist.tas.gov.au/arcgis/rest/services/Basemaps/Orthophoto/MapServer` | Tas | UNVERIFIED | UNVERIFIED | ArcGIS tile cache | UNVERIFIED | none (UNVERIFIED) | UNVERIFIED | UNVERIFIED | UNVERIFIED | "the LIST © State of Tasmania" (UNVERIFIED for imagery) | UNVERIFIED; not in ELI |
| ACTmapi imagery | ACT Government with MetroMap | e.g. `https://tiles.arcgis.com/tiles/E5n4f1VY84i0xSjy/arcgis/rest/services/ACT_Aerial_Imagery_202402_AGOL_Compatible/MapServer/tile/{z}/{y}/{x}` | ACT | z10-21 (E) | Dated releases 2023-05 to 2024-09 (E) | ArcGIS Online tiles | UNVERIFIED | none | UNVERIFIED | UNVERIFIED | ACTmapi imagery licence PDF (E, given to OSM) | "Aerial Imagery from ACTMapi ©ACT Government and MetroMap" (E) | E; small area, few rivers |
| DEA OGC Web Services | Geoscience Australia (Digital Earth Australia) | `https://ows.dea.ga.gov.au` (WMS 1.3, WMTS, WCS) (D: `allowed_urls`) | Australia | Sentinel-2 ARD 10 m (`ga_s2am_ard_3`, `ga_s2bm_ard_3`, `ga_s2cm_ard_3`, combined `ga_s2m_ard_3`); Landsat+S2 `s2_ls_combined`; annual Landsat GeoMAD 30 m (`ga_ls8cls9c_gm_cyear_3`, `ga_ls7e_gm_cyear_3`, `ga_ls5t_gm_cyear_3`) (D) | Per scene (ARD) or per calendar year (GeoMAD); WMS `TIME` dimension (UNVERIFIED) | WMS/WMTS/WCS (datacube-ows); CRS incl. EPSG:3857 (D) | `Access-Control-Allow-Origin: *` set in the global config (D; not probed, host blocked) | none | WMS shows a fill colour below zoom 5.9 (S2) / 6.9 (GeoMAD) (D: `min_zoom_level`); max 24 datasets per request (D) | Cache hints 1 h to 14 days (D) | "© Commonwealth of Australia (Geoscience Australia). This product is released under the Creative Commons Attribution 4.0 International Licence." (D) | as licence text (D) | D |
| DEA public data (COGs) | Geoscience Australia | `https://dea-public-data.s3.ap-southeast-2.amazonaws.com/` (`baseline/ga_s2am_ard_3/` etc., `derivative/ga_ls8cls9c_gm_cyear_3/`, water observations `derivative/ga_ls_wo_*`, `ga_s2_wo_provisional_3`) | Australia | 10-30 m | per scene / year | COG on S3 | **P**: `Access-Control-Allow-Origin: *` | none | none | allowed | CC BY 4.0 (D, as above) | as above | P, D |
| AGRI (Australian Geographic Reference Image) | Geoscience Australia | only an OSM-editing mirror `agri.openstreetmap.org` listed (E) | Australia | 2.5 m panchromatic | 2006-2011 (E) | XYZ (mirror) | — | — | — | — | Attribution page for OSM (E) | "© Commonwealth of Australia (Geoscience Australia)" (E) | E; do not use the OSM mirror |
| Bushfire open imagery | Maxar; Airborne Research Australia | OSM-listed mirrors (E) | Fire areas 2018-2020 | ≤ 0.5 m | 2018-2020 (E) | XYZ | — | — | — | — | Maxar open data (UNVERIFIED) | "©2020 DigitalGlobe", "ARA - Airborne Research Australia" (E) | E; marginal |
| OpenFreeMap | OpenFreeMap | `https://tiles.openfreemap.org/styles/liberty` | Global (OSM) | vector z0-14 | weekly | vector tiles | UNVERIFIED | none | none (D) | — | MIT / ODbL data | "OpenFreeMap © OpenMapTiles Data from OpenStreetMap" (D) | D |

Not found or not verified: a national open aerial mosaic (none known); a Geoscience Australia national topo
base map service (UNVERIFIED: GA has published `services.ga.gov.au` topographic base map services under
CC BY 4.0); South Australia (Location SA imagery), Western Australia (Landgate imagery, mostly through SLIP
subscriptions or commercial products), Northern Territory (NR Maps imagery): all UNVERIFIED and not in ELI.
Commercial: Nearmap and MetroMap (paid, not for a free public site), Esri World Imagery (account needed).

## 3. Per state and territory

| Jurisdiction | Aerial imagery | Date metadata | Topo | Historical / event | Notes for River Finder |
|---|---|---|---|---|---|
| New South Wales | NSW Imagery tile cache, z21 (E) | NSW Imagery Dates (E) | NSW Topo Map z16, Base Map z19 (E) | Historical 1943-2013 by year; flood flights 2012-2022 (E) | Best-documented state. Resolve the CC BY vs CC BY-ND question first (ND may forbid the reprojected/derived regional images). GDA2020 and GDA94 variants of the services exist (web-search listing, UNVERIFIED): use the Web Mercator tile cache |
| Victoria | Vicmap Basemap aerial (UNVERIFIED); Coordinated Imagery Program flights (UNVERIFIED) | UNVERIFIED | Vicmap Basemap carto (UNVERIFIED) | Historical aerial photography via Landata (UNVERIFIED) | Vicmap vector themes are open WMS (E) (hydro, contours, roads: other axes) |
| Queensland | Latest State Program `_AllUsers` WMTS z20 (E) | UNVERIFIED | QldMap Topo, Lite z18 (E) | QImagery historical photos (UNVERIFIED) | Use only `_AllUsers` layers; other variants are for government users (UNVERIFIED) |
| Tasmania | theLIST Orthophoto (UNVERIFIED) | UNVERIFIED | LIST Topographic z18 (E) | LISTmap historical (UNVERIFIED) | Key whitewater state; verify the Orthophoto service and its licence before the pilot |
| South Australia | Location SA imagery (UNVERIFIED) | UNVERIFIED | UNVERIFIED | UNVERIFIED | Little whitewater; EOX + deep links |
| Western Australia | Landgate (UNVERIFIED; likely subscription) | UNVERIFIED | UNVERIFIED | UNVERIFIED | EOX + deep links; Main Roads WA open data exists (E, roads only) |
| Northern Territory | NR Maps (UNVERIFIED) | UNVERIFIED | UNVERIFIED | UNVERIFIED | EOX + deep links |
| ACT | ACTmapi imagery releases (E) | release dates (E) | — | 2023-2024 releases (E) | Small area |
| National | DEA Sentinel-2 / Landsat (D); EOX (P) | per scene / year | OpenFreeMap (D) | DEA archive back to Landsat 5 (D); water observations (cross-axis floods) | DEA WMS is a good "river on a date" layer above zoom 6 |

## 4. Gaps and fallbacks

| Gap | Fallback |
|---|---|
| No open aerial in SA, WA, NT (and unverified in Vic, Tas) | EOX 2025 satellite; deep links to Google/Bing/Apple satellite and to the state viewer |
| No per-river capture date outside NSW | Show the source and "date unknown"; or the EOX mosaic year for satellite |
| NSW licence ND clause | Live tiles only (no pre-rendered derivative images) until clarified; artifact uses EOX |
| State borders | One MapLibre source per state with `bounds`; EOX underneath |
| Artifact build | EOX region images, as in NZ |

## 5. Gotchas

1. Eight jurisdictions, eight licences and attribution strings; the dates in attribution strings ("2024") go
   stale.
2. NSW licence statements disagree (CC BY 4.0 vs CC BY-ND 4.0; data portal says CC BY 3.0 for one record)
   (web-search summary, UNVERIFIED).
3. Queensland publishes public and government-only variants of the same imagery (UNVERIFIED); the ELI entry
   for QldMap Topo puts the `Basemaps_QldMap_Lite` layer name inside the `QldMap_Topo` path (E): check which map
   it returns.
4. ArcGIS tile caches use `{z}/{y}/{x}`.
5. OSM-editing mirrors (`agri.openstreetmap.org`, `act-imagery.openstreetmap.org`) and OSM waiver letters are
   for OSM mappers only.
6. DEA WMS returns a flat fill colour below zoom 5.9/6.9 (D): hide the layer below that zoom.
7. DEA WMTS in the config defines only a VicGrid (EPSG:3111) matrix set explicitly (D); use WMS with
   `{bbox-epsg-3857}` (EPSG:3857 is a published CRS, D) unless the Web Mercator WMTS set is confirmed.
8. Dates: Australia spans AWST, ACST, AEST (plus daylight saving in some states); convert UTC capture times to
   local dates per state.
9. Smoke and cloud in tropical wet-season imagery; bushfire scars change catchments (event imagery exists).
10. Network: none of the state hosts are on the development allowlist; the `web data` step needs them.

## 6. Open questions for the owner

1. Which state for the pilot: NSW or Queensland (imagery listed in ELI) or Tasmania/Victoria (classic
   whitewater, imagery unverified)?
2. May someone ask NSW Spatial Services which licence applies to `NSW_Imagery` (CC BY 4.0 or CC BY-ND 4.0) and
   whether a public non-commercial web map may use the tile cache? Same for Land Tasmania (Orthophoto) and
   Victoria (Vicmap Basemap).
3. Add DEA Sentinel-2 by date (floods) as a layer, or link to it only?
4. Accept "date unknown" on cards outside NSW?
5. Allow these hosts in a follow-up session to probe: `maps.six.nsw.gov.au`, `portal.spatial.nsw.gov.au`,
   `www.spatial.nsw.gov.au`, `spatial-img.information.qld.gov.au`, `spatial-gis.information.qld.gov.au`,
   `www.data.qld.gov.au`, `base.maps.vic.gov.au`, `opendata.maps.vic.gov.au`, `services.thelist.tas.gov.au`,
   `ows.dea.ga.gov.au`, `services.ga.gov.au`, `location.sa.gov.au`, `www.landgate.wa.gov.au`.

## 7. Sources (accessed 2026-11-29)

- OSM editor-layer-index build 2026-11-28 (entries `NSW_LPI_Imagery`, `NSW_LPI_Imagery_Dates`,
  `NSW_LPI_TopographicMap`, `NSW_LPI_BaseMap`, `NSW_DCS_SS_HAPE_Imagery_*`, `DCS_NSW_Floods_*`,
  `QLD_LatestStateProgram`, `QLD_Topo`, `QLD_Lite`, `LIST_Topographic`, `Vicmap-*`, `ACT2023*`-`ACT202409`,
  `AGRI-black_and_white-2.5m`, `Maxar_19-20_Australian_Bushfires_PreEvent`, `ARA_Bushfires_2020`):
  https://raw.githubusercontent.com/osmlab/editor-layer-index/gh-pages/imagery.geojson (E)
- DEA OWS configuration: https://raw.githubusercontent.com/GeoscienceAustralia/dea-config/master/prod/services/wms/ows_refactored/ows_root_cfg.py,
  `ows_reslim_cfg.py`, `baseline_satellite_data/ows_category_root_cfg.py`,
  `baseline_satellite_data/landsat_annual/ows_landsat_annual_cfg.py`, `baseline_satellite_data/sentinel2/ows_ard_cfg.py` (D)
- DEA public data bucket listing: https://dea-public-data.s3.ap-southeast-2.amazonaws.com/ (P)
- EOX capabilities and tiles: https://tiles.maps.eox.at/wmts/1.0.0/WMTSCapabilities.xml (D, P)
- OpenFreeMap README: https://raw.githubusercontent.com/hyperknot/openfreemap/main/README.md (D)
- Web-search summary on NSW licences (UNVERIFIED): https://www.spatial.nsw.gov.au/copyright,
  https://www.spatial.nsw.gov.au/__data/assets/pdf_file/0005/202559/NSW_Imagery_rebranded.pdf,
  https://www.spatial.nsw.gov.au/__data/assets/pdf_file/0015/202560/NSW_Imagery_Date_rebranded.pdf,
  https://data.nsw.gov.au/data/dataset/nsw-imagery
