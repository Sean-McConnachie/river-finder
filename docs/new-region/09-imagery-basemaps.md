# 09 Aerial imagery and basemaps: new-region playbook

Axis 09 of the new-country playbook. Status: research only, nothing implemented. Researched 2026-11-29.

Per-country files (each stands alone):
[New Zealand (reference)](countries/new-zealand/09-imagery-basemaps.md) ·
[Australia](countries/australia/09-imagery-basemaps.md) ·
[Germany](countries/germany/09-imagery-basemaps.md) ·
[Czechia](countries/czechia/09-imagery-basemaps.md)

## How to read the verification tags

| Tag | Meaning |
|---|---|
| **P** | Probed in this session: an HTTP request from the cloud container, with an `Origin: https://example.github.io` header so the CORS answer is visible. |
| **D** | Read in this session from the provider's own published document or configuration (capabilities XML, config repository, product manual, project README). |
| **E** | Secondary, read in this session: the OpenStreetMap editor-layer-index (ELI, build `2026-11-28 20:59` UTC, `imagery.geojson`) or a maintained open-source client that uses the service today (named in the row). ELI records URLs, attribution text, dates and projections, but its licence links are mostly OSM tracing permissions, not display licences. |
| **UNVERIFIED** | From prior knowledge or a web-search summary only. Check it before anything is built on it. |

**Limits of this research (read first).** The session's network allowlist let through only LINZ
(`basemaps.linz.govt.nz`, `nz-imagery` S3), EOX (`tiles.maps.eox.at`), AWS S3 buckets,
`raw.githubusercontent.com`, public `git clone`, `registry.npmjs.org` and `storage.googleapis.com`.
Every Australian, German and Czech government host, and every commercial tile host (Esri, Google,
Mapbox, MapTiler, Stadia, OSM, OpenFreeMap, Mapy.com), was refused by the proxy, for `curl` and for
WebFetch alike. The shared WebSearch budget ran out after six queries, used up by the parallel agents. So
CORS could be probed only for LINZ, EOX, the NZ STAC, the AWS terrain tiles, Sentinel-2 COGs, DEA S3 and
ESA WorldCover S3. Everything else is tagged E or **UNVERIFIED**. Section 3.4 gives the probe commands
to run again from an unrestricted machine.

---

## 1. What river-finder needs from this axis

Paddlers judge a lead mostly by eye: gorge walls, boulder gardens, logjams, horizon lines, braids, roads and
tracks to the water. The map gives them this through base maps, a per-river line about the photo under the
river, and links out to other viewers.

| # | Item | Minimum | Preferred | Why | NZ reference |
|---|---|---|---|---|---|
| R1 | High-resolution aerial orthophoto base map | ≤ 0.5 m GSD over the river corridors; XYZ or WMTS tiles in Web Mercator (EPSG:3857); usable from a static page (CORS, no secret key) | ≤ 0.3 m national coverage, max zoom ≥ 19, one mosaic | Rapids, gorges, logjams, access need sub-metre pixels; 10 m satellite shows only the corridor | `20-basemaps.js:12,23-24,66` (LINZ `aerial`, maxzoom 20) |
| R2 | Capture date and GSD of the photo under each river | Year of capture per region or per map sheet | Per-survey footprints with capture dates and GSD (STAC or a footprint/date service), and the mosaic's layer order | A 2005 photo of a braided or flood-scoured river can mislead; the card says "Aerial photo: 0.3 m, 2021-2024, Waikato Rural Aerial Photos" | `aerial.py` (whole module), `webdata.py:284-317` (`write_aerial`), `47-aerial.js:17-48,104-119` |
| R3 | Satellite fallback with national or global coverage | Cloud-free mosaic ≤ 3 years old, 10 m, licence that allows display and redistribution of a rendered image on a non-commercial site | Same, CORS-enabled XYZ, with a licence that allows pre-rendered regional images | Fills gaps in the aerial cover; the only imagery on the claude.ai artifact build | `20-basemaps.js:16,64,165-170`, `webdata.py:432-508` (`S2_LAYER`, `satellite_image`, `write_satellite`) |
| R4 | Topographic base map | National or OSM topographic raster/vector tiles to z16-17 | National agency topo (names, tracks, huts, contours) | Names, access tracks, land tenure context; NZ Topo50 is the paddlers' reference | `20-basemaps.js:21,63` (LINZ `topo-raster`, maxzoom 17) |
| R5 | Hillshade / relief | Own hillshade from the routing DEM | Same; optional global terrain-RGB tiles for outside the regions | Valley shape under trees and in shadowed gorges; theme-aware tint; artifact-safe (no tile server) | `20-basemaps.js:106-124` (canvas hillshade), `nz.py:273-337` (`hillshade_24m.tif`). Cross-axis: **terrain** |
| R6 | Exact attribution per source, shown while the layer is visible | Licence-required credit text, linked | Per-source strings in one credits module, also on the Info page | Licence compliance; several sources are NC or SA | `core/credits.js:28-39,87-101,112-115`; `docs/data-sources.md:7-35` |
| R7 | Key handling | No key, or a key that is public by design, injected at build time, never committed | No key at all | The site is static on GitHub Pages: anything the page uses is public | `20-basemaps.js:11,28-32`; `web/README.md:66-70`; memory `basemaps-key` |
| R8 | Deep links into other viewers at the river | National aerial viewer at zoom 16, OSM, Google Maps, a video search | Plus a historical-imagery viewer and the national topo viewer | Paddlers cross-check in tools they know; works on the artifact host (links are not fetches) | `47-aerial.js:97-102`, `60-detail.js:152-158`, `70-falls.js:104`, `80-access.js:101-102` |
| R9 | Graceful failure | Toast once when tiles fail; options hidden when a key is missing | Same | Keys expire, services move | `20-basemaps.js:71-78` |
| R10 | Licence compatible with the site's terms | Free, non-commercial use, display in a public web map, attribution | CC BY 4.0, dl-de/by-2-0, dl-de/zero-2-0 or CC0; no SA | The site is non-commercial because of NIWA REC2 and EOX (`credits.js:113-114`) | `credits.js:112-115` |
| R11 | Historical and event imagery (nice to have) | Link out | Dated layers: pre-vegetation, post-flood, in-flood | Rivers move; flood flights show the river at high flow | NZ STAC has historic scans and storm/flood flights; Basemaps draws some event flights (`aerial.py:39`, `CATEGORIES` incl. `ancillary-aerial-photos`) |
| R12 | Imagery good enough to check the model's river lines | ≤ 1 m where the reaches are | Same as R1 | In NZ the aerial photos showed the 8 m D8 lines drifting off the channel, which led to the 1 m LiDAR rebuild (bead `rf-3ri.7`) | Cross-axis: **terrain**, **hydrography** |

What the map does not need: vector base map labels (the NZ map draws its own region labels with
self-hosted Noto Sans glyphs, `10-core.js:52-64`), 3D terrain, oblique imagery (link-out only), or
imagery-derived features in the models (cross-axis **model transfer**: do not derive features from
imagery whose terms forbid it).

---

## 2. NZ baseline and lessons

### 2.1 What the NZ map consumes

| Base map (`M.BASEMAPS` id) | Source | URL template | Key | Hosts | Max zoom | Attribution shown |
|---|---|---|---|---|---|---|
| `terrain` (default without a key) | Own hillshade of the LINZ DEM, per region (`hillshade_24m.tif` -> region image) | none (region PNG decoded onto a canvas) | none | site and artifact | n/a | base line "Elevation LINZ CC BY 4.0" (`credits.js:90`) |
| `topo` | LINZ Basemaps `topo-raster` | `https://basemaps.linz.govt.nz/v1/tiles/topo-raster/WebMercatorQuad/{z}/{x}/{y}.webp?api=KEY` | LINZ Basemaps key | site only | 17 | `LINZ Basemaps CC BY 4.0` (`20-basemaps.js:13`) |
| `satellite` | EOxCloudless 2025, layer `s2cloudless-2025_3857` | `https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/g/{z}/{y}/{x}.jpg` (note `{y}` before `{x}`) | none | site live; artifact gets `<region>_sat.jpg` | 14 | `credits.js:100` (EOxCloudless 2025 ... CC BY-NC-SA 4.0) |
| `linz-aerial` (default with a key) | LINZ Basemaps `aerial` | `https://basemaps.linz.govt.nz/v1/tiles/aerial/WebMercatorQuad/{z}/{x}/{y}.webp?api=KEY` | LINZ Basemaps key | site only | 20 | `Aerial photos LINZ Basemaps CC BY 4.0` (`20-basemaps.js:14`) |
| `catch`, `catch-log` | Own catchment-area grid | none | none | both | n/a | base lines |

Per-river photo metadata: `webdata.write_aerial` writes `<region>_aerial.json` (format in `web/README.md:79-97`)
from the LINZ imagery STAC (`https://nz-imagery.s3-ap-southeast-2.amazonaws.com/catalog.json`, one collection
per survey with `linz:geospatial_category`, `gsd`, capture interval, `capture-area.geojson`) and the
Basemaps layer order (`linz/basemaps-config`, `config/tileset/aerial.json`). Each reach is sampled every 25 m
(`aerial.py:44,227-244`); each point takes the top survey at zoom 16 whose footprint contains it
(`aerial.py:247-270`). Probed today: the catalog answers 200 with `Access-Control-Allow-Origin: *` and lists
904 child collections (by title roughly 438 historic survey scans, 174 urban, 110 rural, 15 satellite, the rest
near-infrared and event flights); `aerial.json` in basemaps-config has 139 layers (P).

Deep links (all hosts): LINZ Basemaps viewer `https://basemaps.linz.govt.nz/@{lat},{lon},z16`, OpenStreetMap
`https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=14/{lat}/{lon}`, Google Maps
`https://www.google.com/maps/search/?api=1&query={lat},{lon}`, YouTube search `"{river} {section} kayak"`,
Google web search (`60-detail.js:152-158`).

### 2.2 Lessons and gotchas from NZ

| # | Lesson | Evidence |
|---|---|---|
| L1 | **Two LINZ keys, easily confused.** The LINZ Data Service (LDS) key (32 hex) is not a Basemaps key; Basemaps rejects it as malformed. Basemaps keys are ULID-style. | memories `lds-key`, `web-app`; bead `rf-aq6.9` |
| L2 | **Basemaps keys are public by design** (they end up in the page), but are still never committed: passed at build time (`web build --basemaps-key` or `$LINZ_BASEMAPS_KEY`), read back from the deployed `gh-pages` page when needed. Every deploy must pass it, or Topographic and Aerial disappear. | `web/README.md:66-70`; memory `basemaps-key` |
| L3 | **Individual keys expire** (about 90 days). LINZ issued a long-term key for the GitHub Pages site on request (bead `rf-aq6.32`). For a new country, ask the agency early for a site key and its terms. | bead `rf-aq6.32`; memory `basemaps-key` |
| L4 | **Without a key LINZ answers HTTP 400 for every tile** (P today: `{"status":400,"message":"API Key Invalid: missing"}`, also for `WMTSCapabilities.xml`, with `Access-Control-Allow-Origin: *`). The README says "for tiles outside its CDN cache"; that is out of date. The map therefore hides the keyed options (`20-basemaps.js:28-32`). | P; `web/README.md:69` |
| L5 | **Terms that come with a key.** LINZ asked for "LINZ CC BY 4.0" attribution and no bulk caching (offline caching at most about 10 tiles/s and fewer than 250,000 tiles per day per user). Expect similar per-key terms elsewhere. | memory `basemaps-key` |
| L6 | **The claude.ai artifact host blocks every external request** except cdnjs, jsdelivr, unpkg and Google Fonts: no tiles, no `fetch` to other hosts. Satellite there is a pre-rendered region JPEG (≤ 4000 px, from EOX z ≤ 14 tiles cached in `data/nz/s2tiles`). Pre-rendered aerial strips were rejected: about 0.5 MB per km at 0.5 m, hundreds of MB for the top runs. | `web/README.md:7-10,72-77`; `webdata.py:467-508` |
| L7 | **EOX licence changes by year.** EOxCloudless 2016 is CC BY 4.0; 2017 has no NZ imagery; 2018 onwards are CC BY-NC-SA 4.0. River Finder moved from 2016 (too old for rivers that move) to 2025 and accepted NC-SA, which (with NIWA's NC data) keeps the whole site non-commercial. P today: capabilities abstracts confirm CC BY 4.0 for `s2cloudless` (2016) and CC BY-NC-SA 4.0 for 2018-2025. | commits `cfa3fa9`, `d76704d`; `credits.js:113-114`; P |
| L8 | **"Survey on top" is not "newest survey".** Basemaps draws a configured layer order; the card names the survey people actually see by replaying that order, with a fallback (finest GSD, then newest) if the order cannot be read. | `aerial.py:167-192` |
| L9 | **STAC times are UTC.** NZ midnight is 11:00 or 12:00 UTC the day before; capture dates are converted to the local calendar date. | `aerial.py:77-81` |
| L10 | **Exclude what is not a current RGB photo**: near-infrared copies, satellite collections, historic scans (titled by survey number `SN1234`). | `aerial.py:84-87` |
| L11 | **Aerial imagery is also a QA tool.** The aerial base map showed the 8 m D8 river lines drifting off the channel; this triggered the 1 m LiDAR rebuild. | beads `rf-3ri.7`, `rf-lxa` |
| L12 | **Default base map.** Visitors start on Aerial where the site has a key, else on terrain; a base map picked by the user is kept. | `20-basemaps.js:33-36`; commit `811a196` |
| L13 | **Imagery needs different overlay styling** (stronger tint; river lines fade from zoom 13 so the channel shows). | `20-basemaps.js:37-39` |
| L14 | **One toast for tile errors**, worded per source (connection vs key). | `20-basemaps.js:71-78` |
| L15 | **Coverage reporting builds trust.** `docs/data-sources.md:145-170` lists per region the covered share, main GSD and capture years (e.g. West Coast 88 %, Fiordland 0.75 m from 2005-2011). | `docs/data-sources.md` |
| L16 | **The dev environment's allowlist** decides what the pipeline can fetch (EOX and nz-imagery are allowed here; most foreign government hosts are not). Plan network access before a country's `web data` run. | memory `network-hosts`; this research |

---

## 3. Evaluation criteria for a new region

### 3.1 Must-have (all needed before a country goes live)

- [ ] **Aerial or satellite imagery over the whole country** that a static, public, free web page may display,
  with a written licence (CC BY 4.0, dl-de/by-2-0, dl-de/zero-2-0, CC0, or explicit terms that allow
  third-party web maps).
- [ ] **Tiles in EPSG:3857**: XYZ/WMTS `GoogleMapsCompatible`, an ArcGIS `MapServer/tile` cache, or a WMS that
  serves `CRS=EPSG:3857` (MapLibre fills `{bbox-epsg-3857}`).
- [ ] **CORS**: `Access-Control-Allow-Origin: *` (or the site's origin) on tile responses. MapLibre uploads
  raster tiles to WebGL, which needs CORS-clean images; a service without CORS needs a proxy, and a proxy
  often breaks the terms.
- [ ] **No secret key in the page.** Either no key, or a key the provider says is public, restricted by
  referrer/domain, with written terms for a public site; injected at build time, never committed.
- [ ] **Usage limits that fit a public site**: no per-user registration; a monthly cap well above the
  expected tile count; no billing account that can run up charges, or a hard cap.
- [ ] **Exact attribution text** (and any required logo) recorded in `credits.js` and shown while visible.
- [ ] **A satellite fallback** with a licence that allows a pre-rendered regional image (artifact build), or
  a decision to drop the artifact build for that country.
- [ ] **Hillshade from the country's own DEM** (comes from the terrain axis; no tile service needed).
- [ ] **At least one deep link** to a viewer with high-resolution imagery at the river (national viewer or
  Google/Bing/Apple), plus OSM.

### 3.2 Nice-to-have

- [ ] Per-survey footprints with capture dates and GSD (STAC, WFS, or an ArcGIS footprint/date layer), and
  the mosaic's layer order, so the card can say which photo is under the river (R2).
- [ ] National topographic base map from the mapping agency (R4).
- [ ] ≤ 0.2 m GSD; leaf-off flights where forests are deciduous; recent (≤ 3 years).
- [ ] Historical orthophotos (1940s-1990s: rivers before vegetation, before dams) and event flights
  (floods), as dated layers or deep links.
- [ ] A per-scene satellite source (Sentinel-2 COGs) to show the river on a chosen date, for example in flood.
- [ ] A long-term site key with written terms (the LINZ model).
- [ ] Oblique or 3D imagery via deep link only (Google Earth, Apple Flyover, national 3D viewers).

### 3.3 Red flags

| Red flag | Why it matters | Seen in |
|---|---|---|
| Key that must stay secret, or OAuth token per user | Cannot be used from a static page | Copernicus Data Space WMTS (UNVERIFIED), Landgate SLIP (UNVERIFIED) |
| Billing account required, metered per tile | Surprise bills from bots; card on file | Google Map Tiles API, Azure Maps, Mapbox (UNVERIFIED caps) |
| Terms forbid caching or pre-rendering | No artifact image; no offline | Google, Esri, LINZ key terms (bulk) |
| Terms forbid non-commercial-only or SA content mixing | Licence chain problems | EOX 2018+ (NC-SA) |
| Licence statements that disagree | Unclear rights | NSW Spatial Services: CC BY 4.0 on the copyright page vs CC BY-ND 4.0 on a service sheet (web-search summary, UNVERIFIED) |
| No CORS on tiles or COGs | MapLibre cannot draw them | ESA WorldCover S3 COGs (P: no `Access-Control-Allow-Origin`) |
| Government-only or "restricted" layer variants next to public ones | Easy to pick the wrong one | Queensland `_AllUsers` vs government-only variants (UNVERIFIED) |
| Mirror hosted for OSM editing only | Not for third-party sites | `agri.openstreetmap.org`, `act-imagery.openstreetmap.org` (E) |
| WMS only, no tile cache, slow GetMap | Slow map, server load, blocked IPs | Most German Länder (E) |
| OSM tracing waiver presented as a licence | A waiver to OSM is not permission to display on another site | ELI `license_url` fields (E) |
| Dates missing or one date for a mosaic of many flights | Card can mislead | Most XYZ mosaics, Esri, EOX (mosaic of a year) |

### 3.4 Probe recipe (run from an unrestricted machine, a few requests only)

```bash
# 1. One tile with an Origin header: status, type, size, CORS, caching
curl -s -o /dev/null -D - -H "Origin: https://sean-mcconnachie.github.io" \
  -w '%{http_code} %{content_type} %{size_download}\n' "<tile URL at z14 over a river>" \
  | grep -i 'access-control-allow-origin\|cache-control\|^HTTP'
# 2. Capabilities: layers, EPSG:3857 / GoogleMapsCompatible, max zoom, AccessConstraints, Fees
curl -s "<WMTS or WMS>?SERVICE=WMTS&REQUEST=GetCapabilities" | grep -i -o \
  '<ows:Identifier>[^<]*\|AccessConstraints>[^<]*\|Fees>[^<]*\|EPSG:3857\|GoogleMapsCompatible'
# 3. ArcGIS: copyrightText, tile LODs, capabilities
curl -s "<.../MapServer>?f=pjson" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('copyrightText'),len(d.get('tileInfo',{}).get('lods',[])))"
# 4. WMS through MapLibre: request a 256 px GetMap with CRS=EPSG:3857&BBOX=<tile bbox> and check CORS
```

Record per service: name, provider, endpoint, coverage, GSD and max zoom, acquisition dates and how they are
published, protocol, CORS, key, limits, caching rule, licence (exact), attribution (exact), quirks.

### 3.5 Decision order (generic)

1. National agency aerial tiles that meet 3.1 (LINZ-like). Ask for a site key if one is needed.
2. Per-state/Land aerial services that meet 3.1, stitched with per-source `bounds`, plus a national fallback.
3. EOxCloudless (current year) as the satellite fallback everywhere (verified global, CORS, no key; NC-SA).
4. Commercial imagery (Esri, MapTiler, Mapbox, Google) only with a written free non-commercial quota and no
   billing exposure, and only after the owner agrees.
5. Deep links for everything else (national viewers, Google Earth historical imagery, Esri Wayback).

---

## 4. Global and continental options

### 4.1 Satellite and aerial imagery

| Service | Provider | Endpoint | Coverage | Resolution / zoom | Dates / metadata | Protocol | CORS | Key | Limits | Caching | Licence | Attribution (exact where known) | Tag / verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EOxCloudless 2025 (and 2018-2024 editions) | EOX IT Services | `https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/g/{z}/{y}/{x}.jpg`; WMS `https://tiles.maps.eox.at/wms` | Global | 10 m; native z14, served oversampled to z17 (P: z15-17 return 200 over DE, CZ, AU) | One mosaic per year, no per-pixel date | WMTS REST, WMS | **P**: reflects the request Origin; `Cache-Control: max-age=604800` | none | not stated (UNVERIFIED) | Pre-rendered images used in NZ (licence allows with SA) | **CC BY-NC-SA 4.0** (D: capabilities abstract); commercial licence on request | "EOxCloudless https://cloudless.eox.at by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2025)" + licence link (D). Service AccessConstraints: "Proper attribution is required for any usage..." (D) | **Recommended fallback in every country** |
| EOxCloudless 2016 (`s2cloudless_3857`) | EOX | same pattern, layer `s2cloudless_3857` | Global | 10 m | 2016 | WMTS | P (same host) | none | as above | allowed | **CC BY 4.0** (D) | "... (Contains modified Copernicus Sentinel data 2016)" (D) | Only if the site ever becomes commercial; 10 years old |
| ESA WorldCover Sentinel-2 RGBNIR composites 2020, 2021 | ESA / VITO | COGs `s3://esa-worldcover-s2/rgbnir/{2020,2021}/N50/ESA_WorldCover_10m_2021_v200_N50E000_S2RGBNIR.tif` (HTTPS `esa-worldcover-s2.s3.eu-central-1.amazonaws.com`); viewer WMTS `https://services.terrascope.be/wmts/v2` (composite layer names UNVERIFIED) | Global land, 3×3° tiles | 10 m | Annual median composites 2020, 2021 | COG (S3), WMTS | **P: no CORS header on the COGs** (range requests work) | none | n/a | Allowed (CC BY) | **CC BY 4.0** (D: Product User Manual v2.0 §5.1) | "© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium" (D) | CC BY alternative to EOX; would need own pre-rendered tiles (own hosting) |
| Sentinel-2 L2A scenes as COGs | ESA Copernicus via AWS Open Data (Element 84) | `https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/{utm}/{lat band}/{square}/{yyyy}/{m}/{scene}/TCI.tif` | Global land, every ~5 days | 10 m | Exact acquisition date per scene; STAC at Earth Search (host blocked here) | COG over HTTP range | **P**: `Access-Control-Allow-Origin: *`, 206 partial content | none | requester-pays: no (public) | n/a | Copernicus free and open data terms (UNVERIFIED wording) | "Contains modified Copernicus Sentinel data [year]" (UNVERIFIED wording) | Nice-to-have: show the river on a date (flood, low water) in the browser with a COG protocol (npm `@geomatico/maplibre-cog-protocol` 0.10.0, MIT, D) |
| Esri World Imagery | Esri | `https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}` (E) | Global | Up to ~0.3 m or finer in many areas, z22 in ELI (E) | Per-area source and date via a metadata layer (UNVERIFIED) | ArcGIS tile cache | UNVERIFIED | Registration and Esri terms required (E: leaflet-providers README "you must register ... and abide by the terms of service") | Free tier of ArcGIS Location Platform (UNVERIFIED numbers) | Not allowed (UNVERIFIED) | Esri terms, not open | "Tiles © Esri — Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community" (E: leaflet-providers); "Powered by Esri" for non-Esri SDKs (web-search summary, UNVERIFIED) | Only with an Esri account and written terms; deep link to Wayback instead |
| Esri World Imagery Wayback | Esri | viewer `https://livingatlas.arcgis.com/wayback/` (UNVERIFIED URL params) | Global | as above | Archive of past World Imagery versions since 2014 (UNVERIFIED) | WMTS per release | UNVERIFIED | as Esri | as Esri | no | Esri terms | as Esri | Deep link for history |
| Google Map Tiles API (2D satellite) | Google | `https://tile.googleapis.com/v1/2dtiles/{z}/{x}/{y}?session=...&key=...` (UNVERIFIED path) | Global | very high | none per tile | REST tiles with session token | UNVERIFIED | API key + billing account | Free usage cap 100,000 2D tiles/month, then about USD 0.60 per 1,000; quotas per minute and day (web-search summary, UNVERIFIED) | Only as expressly permitted (web-search summary) | Google Maps Platform terms | Attribution string returned with the tiles must be shown (web-search summary) | Red flag: billing; use deep links only |
| Azure Maps imagery (Bing successor) | Microsoft | Azure Maps Render API (UNVERIFIED) | Global | very high | none | REST tiles | UNVERIFIED | Azure subscription + key | Transactions metered (UNVERIFIED) | Restricted (UNVERIFIED) | Microsoft terms | Microsoft attribution | Bing Maps for Enterprise free and basic accounts ended 30 June 2025; enterprise ends 30 June 2028 (web-search summary, UNVERIFIED). Red flag |
| Mapbox Satellite | Mapbox | `https://{a-d}.tiles.mapbox.com/v4/mapbox.satellite/{z}/{x}/{y}.jpg?access_token=...` (E) | Global | z22 (E) | none | XYZ | UNVERIFIED | Public token (pk.*), URL-restricted | Monthly free tier (UNVERIFIED numbers) | Restricted (UNVERIFIED) | Mapbox terms | Mapbox logo + "© Mapbox © OpenStreetMap © Maxar" (UNVERIFIED) | Possible with owner's account |
| MapTiler Satellite | MapTiler | `https://api.maptiler.com/maps/satellite/{z}/{x}/{y}.jpg?key=...` (E pattern) | Global | high | none | XYZ | UNVERIFIED | Key (public, domain-restricted) | Free plan, non-commercial (UNVERIFIED numbers) | Restricted (UNVERIFIED) | MapTiler terms | "© MapTiler © OpenStreetMap contributors" (E) + logo on free plan (UNVERIFIED) | Possible with owner's account |
| Stadia Alidade Satellite | Stadia Maps | `https://tiles.stadiamaps.com/tiles/alidade_satellite/{z}/{x}/{y}{r}.jpg` (E) | Global | high | none | XYZ | UNVERIFIED | Domain allow-listing, no key in page (E: leaflet-providers README) | Satellite on paid plans only (UNVERIFIED) | Restricted | Stadia terms | Stadia + OpenMapTiles + OSM (E) | Possible, likely paid |
| OpenAerialMap mosaic | HOT / Kontur | `https://apps.kontur.io/raster-tiler/oam/mosaic/{z}/{x}/{y}.png` (E) | Sparse (community uploads) | varies, up to very high | per image | XYZ | UNVERIFIED | none | UNVERIFIED | UNVERIFIED | CC BY 4.0 per image (UNVERIFIED) | per image | Not useful for national coverage |
| Event imagery (Maxar Open Data, ARA) | Maxar, Airborne Research Australia | e.g. AU bushfires 2019-20 pre-event, ARA bushfires 2020 (E) | Event areas | ≤ 0.5 m | event dates (E) | XYZ mirrors | UNVERIFIED | none | n/a | n/a | Maxar open data (CC BY-NC 4.0, UNVERIFIED) | "©2020 DigitalGlobe" (E) | Rarely relevant |

### 4.2 Topographic and vector base maps

| Service | Provider | Endpoint | Coverage | Zoom | Protocol | CORS | Key | Limits | Licence | Attribution | Tag / verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| OpenFreeMap | OpenFreeMap (Zsolt Ero) | TileJSON `https://tiles.openfreemap.org/planet/latest`, tiles `/planet/latest/{z}/{x}/{y}.pbf`, styles `https://tiles.openfreemap.org/styles/liberty` (also `bright`, `positron`) | Global (OSM) | z0-14 vector, overzoom | Vector tiles + MapLibre styles | UNVERIFIED (host blocked; designed for MapLibre) | **none** | "no limits on the number of map views or requests. There's no registration, no user database, no API keys, and no cookies" (D: README) | MIT code; OSM data ODbL | `OpenFreeMap © OpenMapTiles Data from OpenStreetMap` (D; MapLibre adds it from the style) | **Best global topo/vector option.** Vector only: no raster, no satellite, no terrain (D). `/backup_planet` path if ad-blockers block `/planet` (D). Weekly updates (D) |
| Protomaps basemap (PMTiles) | Protomaps | Daily builds `https://maps.protomaps.com/builds` (D); self-host a `pmtiles extract` | Global (OSM) | z0-15; planet ~120 GB (D) | One PMTiles file, HTTP range | Needs CORS on the host (D) | none if self-hosted; hosted API key (UNVERIFIED terms) | Host's limits | ODbL produced work (D) | OSM attribution required (D) | Self-hosting a country extract on GitHub Pages hits size limits (1 GB site, 100 MB per file; UNVERIFIED numbers); Cloudflare R2 is what Protomaps recommends (D) |
| OSM standard tiles | OSMF | `https://tile.openstreetmap.org/{z}/{x}/{y}.png` (E) | Global | z19 (E) | XYZ raster | UNVERIFIED | none | Tile usage policy: attribution, valid User-Agent/Referer, no bulk download, no heavy use (UNVERIFIED wording) | ODbL data, tiles CC BY-SA (UNVERIFIED) | "© OpenStreetMap contributors, ODbL 1.0" (E) | Avoid as a site base map; fine as a deep link |
| OpenTopoMap | OpenTopoMap | `https://{a,b,c}.tile.opentopomap.org/{z}/{x}/{y}.png` (E) | Global | z17 (E) | XYZ raster | UNVERIFIED | none | Fair use; small donated servers (UNVERIFIED) | CC BY-SA 3.0 style | "Map data: © OpenStreetMap contributors, SRTM; Map style: © OpenTopoMap (CC-BY-SA)" (E) | Good-looking topo; capacity risk |
| Thunderforest Landscape / Outdoors | Gravitystorm | `https://{s}.tile.thunderforest.com/outdoors/{z}/{x}/{y}.png?apikey=...` (E) | Global | z22 (E) | XYZ | UNVERIFIED | Key | Free hobby tier (UNVERIFIED) | Commercial terms | "Maps © Thunderforest, Data © OpenStreetMap contributors" (E) | Possible |
| MapTiler / Stadia vector | MapTiler, Stadia | as provider docs | Global | z22 | Vector | UNVERIFIED | Key / domain | Free tiers (UNVERIFIED) | Provider terms | Provider + OpenMapTiles + OSM (E) | Possible |
| EOX `terrain-light`, `osm`, `overlay_bright` | EOX | `https://tiles.maps.eox.at/wmts/1.0.0/terrain-light_3857/default/g/{z}/{y}/{x}.jpg` (D: capabilities list) | Global | to z17 | WMTS | P (host) | none | not stated | Per abstract: OSM data + EOX rendering (D) | "Terrain Light { Data © OpenStreetMap contributors and others, Rendering © EOX }" with links (D: AccessConstraints) | Simple global terrain/topo fallback; same host as the satellite |
| VersaTiles | VersaTiles (DE) | `https://tiles.versatiles.org` (UNVERIFIED) | Global OSM | vector | Vector | UNVERIFIED | none (UNVERIFIED) | UNVERIFIED | ODbL | OSM (UNVERIFIED) | Alternative to OpenFreeMap |
| National agency topo | per country | see country files | National | z16-19 | WMTS/ArcGIS/WMS | mostly UNVERIFIED | mostly none | mostly unstated | mostly CC BY 4.0 / dl-de | per country | Preferred for names and tracks |

### 4.3 Hillshade and relief

| Service | Endpoint | Coverage / resolution | CORS | Licence / attribution | Verdict |
|---|---|---|---|---|---|
| Own hillshade from the country's routing DEM (NZ practice) | none (region image) | The region, at the viewer resolution (NZ 24 m) | n/a | The DEM's licence (terrain axis) | **Recommended** (works on the artifact host; theme tint) |
| AWS Terrain Tiles (Tilezen Joerd, terrarium) | `https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png` (also `/v2/terrarium/`) | Global, z0-15, mixed sources (SRTM, GMTED, ETOPO1, EU-DEM, GA, LINZ, 3DEP ...) | **P**: `Access-Control-Allow-Origin: *` | Required attribution list (D: `tilezen/joerd/docs/attribution.md`), e.g. "Australia terrain data © Commonwealth of Australia (Geoscience Australia) 2017", "Europe terrain data produced using Copernicus data and information funded by the European Union - EU-DEM layers", "New Zealand terrain data Copyright 2011 Crown copyright (c) Land Information New Zealand..." | Fallback outside regions (MapLibre `raster-dem` + `hillshade` layer) |
| Mapterhorn | `https://tiles.mapterhorn.com/{z}/{x}/{y}.webp`, terrarium, 512 px (D: README) | Global, aggregated open DEMs incl. national LiDAR (D) | UNVERIFIED (host blocked) | Code BSD-3; data per `https://mapterhorn.com/attribution` (D) | Newer replacement for AWS terrain tiles; check attribution list per country |
| Esri World Hillshade / Shaded Relief | `.../World_Shaded_Relief/MapServer/tile/{z}/{y}/{x}`, z13 (E) | Global | UNVERIFIED | Esri terms | Not needed |
| National hillshade WMS (e.g. ČÚZK DMR 5G, basemap.de relief) | see country files | National | UNVERIFIED | National | Only if the own hillshade is not built |

### 4.4 Deep links (no fetch: work on every host)

| Target | URL pattern | Notes | Tag |
|---|---|---|---|
| Google Maps (pin) | `https://www.google.com/maps/search/?api=1&query={lat},{lon}` | In use in NZ (`60-detail.js:155`) | in code |
| Google Maps (satellite, no pin) | `https://www.google.com/maps/@?api=1&map_action=map&center={lat},{lon}&zoom=16&basemap=satellite` | `api=1` required, `map_action=map` documented (web-search summary); `center`, `zoom`, `basemap` parameter names UNVERIFIED | UNVERIFIED |
| Google Earth web | `https://earth.google.com/web/@{lat},{lon},{alt}a,{dist}d,35y,0h,0t,0r` | Undocumented URL form; has 3D and historical imagery (UNVERIFIED) | UNVERIFIED |
| Bing Maps (aerial) | `https://www.bing.com/maps?cp={lat}~{lon}&lvl=16&style=a` | Consumer site, not the retired enterprise API | UNVERIFIED |
| Apple Maps (satellite) | `https://maps.apple.com/?ll={lat},{lon}&z=16&t=k` | `t=k` satellite, `t=h` hybrid | UNVERIFIED |
| OpenStreetMap | `https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=14/{lat}/{lon}` | In use (`60-detail.js:154`) | in code |
| Mapillary street-level | `https://www.mapillary.com/app/?lat={lat}&lng={lon}&z=16` | Roads to put-ins, bridges | UNVERIFIED |
| Copernicus Browser | `https://browser.dataspace.copernicus.eu/?zoom=14&lat={lat}&lng={lon}` | Sentinel-2 scenes by date (floods) | UNVERIFIED |
| Esri Wayback | `https://livingatlas.arcgis.com/wayback/` | Past imagery versions | UNVERIFIED |
| YouTube search | `https://www.youtube.com/results?search_query={river} {section} kayak` | In use (`60-detail.js:157`); localise the word (Wildwasser, sjezd/vodáctví) | in code |
| National viewers | see country files | LINZ Basemaps-style viewer at z16 | per country |

### 4.5 Continental notes

- **EU (Germany, Czechia)**: the High-Value Datasets Implementing Regulation (EU) 2023/138, applicable from
  9 June 2024, lists orthoimagery in the geospatial category: free of charge, machine-readable, via APIs and
  bulk download, under CC BY 4.0 or a more permissive licence (prior knowledge, UNVERIFIED wording). This is
  why most German Länder and ČÚZK now publish orthophotos openly. Germany's dl-de/by-2-0 and dl-de/zero-2-0
  are treated as equivalent (UNVERIFIED).
- **Oceania**: no open national aerial mosaic in Australia; states differ (Australia file). DEA provides
  national open satellite products (D).

---

## 5. Pilot countries (summaries; details in the country files)

### 5.1 Australia ([full file](countries/australia/09-imagery-basemaps.md))

No national open aerial mosaic. Each state runs its own imagery program with its own licence. Verified
here: the DEA OGC services' configuration (CC BY 4.0, CORS `*`, D) and DEA S3 (CORS `*`, P); EOX tiles over
NSW and Tasmania (P). The state services below come from ELI (E) or prior knowledge (UNVERIFIED); no state
host could be probed.

| Jurisdiction | Best candidate imagery | Endpoint (pattern) | Date metadata | Licence / attribution | Tag |
|---|---|---|---|---|---|
| NSW | NSW Imagery (Spatial Services, SIX Maps) | `https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_Imagery/MapServer/tile/{z}/{y}/{x}`, z21 | **NSW_Imagery_Dates** MapServer (date footprints) | "© State of New South Wales (Spatial Services, a business unit of the Department of Customer Service NSW). For current information go to spatial.nsw.gov.au." Licence CC BY 4.0 vs CC BY-ND 4.0 conflict (UNVERIFIED) | E |
| Qld | QImagery Latest State Program (public) | `https://spatial-img.information.qld.gov.au/arcgis/rest/services/Basemaps/LatestStateProgram_AllUsers/ImageServer/WMTS/tile/1.0.0/Basemaps_LatestStateProgram_AllUsers/default/GoogleMapsCompatible/{z}/{y}/{x}`, z20 | UNVERIFIED | "© State of Queensland (Department of Resources) 2024"; CC BY 4.0 UNVERIFIED | E |
| Vic | Vicmap Basemap aerial | `base.maps.vic.gov.au` WMTS (UNVERIFIED) | UNVERIFIED | CC BY 4.0 (UNVERIFIED) | UNVERIFIED |
| Tas | theLIST Orthophoto basemap | `services.thelist.tas.gov.au/arcgis/rest/services/Basemaps/Orthophoto/MapServer` (UNVERIFIED); Topographic z18 (E) | UNVERIFIED | "the LIST © State of Tasmania" (E) | E / UNVERIFIED |
| SA, WA, NT | none verified | — | — | — | gap: EOX + deep links |
| ACT | ACTmapi imagery (MetroMap) | ArcGIS Online tiles (E) | dated releases (E) | "Aerial Imagery from ACTMapi ©ACT Government and MetroMap" (E) | E |
| National | DEA Sentinel-2 ARD (10 m), Landsat GeoMAD (30 m); GA AGRI 2.5 m b/w 2006-2011 | `ows.dea.ga.gov.au` WMS/WMTS (D) | per scene / per year | CC BY 4.0, "© Commonwealth of Australia (Geoscience Australia)" (D) | D |

Recommendation: EOX 2025 as the national satellite base; state aerial where open (NSW and Qld first);
NSW Imagery Dates for per-river dates in NSW; own hillshade; OpenFreeMap or state topo; deep links to Google,
Bing, Apple and the state viewers. Pilot in NSW (Snowy, Nymboida) or Queensland (Tully, Barron) before
Tasmania or Victoria, whose imagery terms are not verified.

### 5.2 Germany ([full file](countries/germany/09-imagery-basemaps.md))

All 16 Länder publish 20 cm (NRW 10 cm) digital orthophotos (DOP) through WMS; 13 Länder are in ELI with
their WMS URL, attribution and EPSG:3857 support (E); Bayern, Bremen and Schleswig-Holstein are not, and are
UNVERIFIED. Licences per attribution text: dl-de/by-2-0 (BW, Brandenburg, RLP, Saarland, Thüringen),
CC BY 4.0 (Mecklenburg-Vorpommern), the others UNVERIFIED. National: BKG basemap.de Web Raster template
(E), TopPlusOpen template (E); no national open DOP mosaic verified.

| Land | DOP service (E unless marked) | GSD | Historic series | Licence per attribution |
|---|---|---|---|---|
| Baden-Württemberg | `owsproxy.lgl-bw.de/.../WMS_LGL-BW_ATKIS_DOP_20_C` | 20 cm | — | dl-de/by-2-0 |
| Bayern | not in ELI; `geoservices.bayern.de/od/wms/dop/v1/dop40` (UNVERIFIED) | 40 cm open (UNVERIFIED) | BayernAtlas (UNVERIFIED) | UNVERIFIED (CC BY 4.0?) |
| Berlin | yearly DOP20RGB 2017-2026, TrueDOP 2025 (mirror) | 20 cm | yes | UNVERIFIED (dl-de/zero-2-0?) |
| Brandenburg | `isk.geobasis-bb.de/mapproxy/dop20c/service/wms` | 20 cm | — | dl-de/by-2-0; actuality map per area |
| Bremen | not in ELI | — | — | UNVERIFIED |
| Hamburg | `geodienste.hamburg.de/wms_dop_zeitreihe_belaubt` / `_unbelaubt` | 20 cm | leaf-on 2024, leaf-off 2026 | UNVERIFIED |
| Hessen | `www.gds-srv.hessen.de/.../ogc-free-images.ows` | 20 cm | — | free use under Hessian law (UNVERIFIED licence name) |
| Mecklenburg-Vorpommern | `www.geodaten-mv.de/dienste/adv_dop` | 20 cm | 2019-2024 | CC BY 4.0 |
| Niedersachsen | `opendata.lgln.niedersachsen.de/doorman/noauth/dop_wms` | 20 cm | — | UNVERIFIED (CC BY 4.0?) |
| Nordrhein-Westfalen | `www.wms.nrw.de/geobasis/wms_nw_dop` (True DOP 10 cm), `wms_nw_idop`, `wms_nw_vdop` | 10 cm | UNVERIFIED | NRW licence PDF (dl-de/zero-2-0, UNVERIFIED) |
| Rheinland-Pfalz | `geo4.service24.rlp.de/wms/rp_dop20.fcgi` | 20 cm | 2016-2024 yearly | dl-de/by-2-0 |
| Saarland | `geoportal.saarland.de/freewms/truedop` | 20 cm True DOP | — | dl-de/by-2-0 |
| Sachsen | `geodienste.sachsen.de/wms_geosn_dop-rgb/guest`, raw DOP, 2005-2024 series | 20 cm | 2005-2024 | UNVERIFIED |
| Sachsen-Anhalt | `www.geodatenportal.sachsen-anhalt.de/wss/service/ST_LVermGeo_DOP_WMS_OpenData/guest` | 20 cm | — | UNVERIFIED (dl-de/by-2-0?) |
| Schleswig-Holstein | not in ELI; `dienste.gdi-sh.de/WMS_SH_DOP20col_OpenGBD` (UNVERIFIED) | 20 cm | — | UNVERIFIED |
| Thüringen | `www.geoproxy.geoportal-th.de/geoproxy/services/DOP` | 20 cm | — | dl-de/by-2-0 |

Recommendation: one MapLibre raster source per Land (WMS with `{bbox-epsg-3857}`, `bounds` set to the Land),
EOX 2025 below them; basemap.de for topo (after a licence check) or OpenFreeMap; own hillshade; Land
attribution strings; deep links to the Land viewers. First pilot Länder by whitewater: Bayern (verify first),
Baden-Württemberg, Sachsen, Niedersachsen/Sachsen-Anhalt (Harz), NRW (Sauerland).

### 5.3 Czechia ([full file](countries/czechia/09-imagery-basemaps.md))

ČÚZK runs one national orthophoto as a Web Mercator tile cache and a WMS (E: osmcz map, ELI): 0.125 m per
pixel, alignment error ≤ 0.2 m (as of 2022), refreshed every two years in alternating halves of the country
(E: ELI description). An archive WMS has earlier years (E). Licence CC BY 4.0 since 1 July 2023
(UNVERIFIED); attribution "© ČÚZK" (E). Mapy.com tiles (aerial, outdoor) need an API key and the Mapy.com
logo (E: `react-mapy` 0.2.1).

| Service | Endpoint | Tag |
|---|---|---|
| ČÚZK orthophoto tile cache | `https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO_WM/MapServer/tile/{z}/{y}/{x}` | E |
| ČÚZK orthophoto WMS | `https://ags.cuzk.gov.cz/arcgis1/services/ORTOFOTO/MapServer/WMSServer` (layer `0`, EPSG:3857) | E |
| ČÚZK orthophoto archive WMS | `https://geoportal.cuzk.gov.cz/WMS_ORTOFOTO_ARCHIV/service.svc/get` (layers by year, e.g. `2021`) | E |
| ČÚZK DMR 5G hillshade WMS | `https://ags.cuzk.cz/arcgis2/services/dmr5g/ImageServer/WMSServer` layer `dmr5g:GrayscaleHillshade` | E |
| Mapy.com map tiles | `https://api.mapy.com/v1/maptiles/{basic|outdoor|winter|aerial|names-overlay}/256/{z}/{x}/{y}?apikey=KEY` | E |
| Historical orthophoto 1950s | CENIA/VÚMOP service | UNVERIFIED |

Recommendation: ČÚZK tile cache as the aerial base (closest to the NZ setup: one national mosaic, no key);
EOX as fallback; own hillshade; OpenFreeMap or ČÚZK topo; Mapy.com only as a deep link unless the owner takes
a key; dates from the two-year half-country cycle until a per-sheet date source is found.

### 5.4 New Zealand (reference): [full file](countries/new-zealand/09-imagery-basemaps.md)

---

## 6. Gotchas and traps

1. **CORS decides what MapLibre can draw.** A tile that loads as an `<img>` in Leaflet or iD can still fail
   in MapLibre (WebGL needs CORS-clean images). Probe with an `Origin` header (3.4). ArcGIS Server enables
   CORS for all origins by default (prior knowledge, UNVERIFIED for each host), many German WMS do not say.
   ESA WorldCover COGs have no CORS (P).
2. **Proxying to add CORS or hide a key usually breaks the terms**, adds a server, and moves the traffic
   (and the blame) to us. `react-mapy` recommends a backend proxy to hide the Mapy.com key (E); a static
   site cannot do that.
3. **Tile index order.** ArcGIS tile caches and EOX WMTS REST use `{z}/{y}/{x}` (row, then column); LINZ,
   OSM and most XYZ use `{z}/{x}/{y}`. A swapped order gives tiles from the wrong place, not an error.
4. **Web Mercator only.** German services default to UTM (EPSG:25832/25833), Czech to S-JTSK (EPSG:5514,
   negative Krovak coordinates), Australian to GDA2020 grids. Use the `GoogleMapsCompatible` / `_WM` /
   `EPSG:3857` variants (ELI lists EPSG:3857 for all 13 German DOP WMS and ČÚZK, E).
5. **WMS through MapLibre is slower and heavier**: one GetMap per 256 px tile, rendered on the fly; labels
   or cut lines repeat per tile; servers may throttle or block. Use a tile cache where one exists (ČÚZK `_WM`,
   NSW `MapServer/tile`, Qld WMTS). Set `bounds` per source so tiles outside a Land or state are never asked
   for; use PNG with `TRANSPARENT=TRUE` near borders.
6. **Keys**: tell public-by-design keys from secret ones; check the key type (LDS vs Basemaps in NZ);
   expiry (90-day individual keys); inject at build, never commit; hide the options when absent; a long-term
   site key is worth asking for (NZ lesson L1-L5).
7. **No key now means 400 everywhere at LINZ** (P). Other providers may answer 200 with a watermark, a
   grey "no key" tile, or 403. Test the no-key path and the expired-key path.
8. **Licence by edition and by layer.** EOX: 2016 CC BY, 2018-2025 CC BY-NC-SA (D). NSW: CC BY 4.0 vs
   CC BY-ND 4.0 (UNVERIFIED). Queensland: public `_AllUsers` layers next to government-only ones
   (UNVERIFIED). Read the licence of the exact layer.
9. **NC and SA propagate.** EOX NC-SA keeps the site non-commercial and makes rendered satellite images
   CC BY-NC-SA. If River Finder ever turns commercial, EOX 2025 must go (EOX 2016 or ESA WorldCover 2021,
   both CC BY, are the open fallbacks).
10. **OSM waivers are not licences.** ELI's `license_url` usually points to a permission given to OSM for
    tracing (E). It does not let a third-party site display the imagery.
11. **OSM-editing mirrors are off limits**: `agri.openstreetmap.org`, `act-imagery.openstreetmap.org`,
    `tiles.codefor.de` serve imagery for mappers (E). Use the agency's own service.
12. **Caching and pre-rendering.** The artifact needs pre-rendered images; LINZ forbids bulk caching (memory),
    Google and Esri restrict caching (web-search summary, UNVERIFIED). Government CC BY data may be cached,
    but bulk GetMap requests can get the IP blocked: fetch slowly, cache once (as `data/nz/s2tiles`).
13. **Dates are not in the tiles.** Mosaics mix flights; "latest" layers change without notice. Per-river
    capture dates need a footprint/date source (NZ STAC, NSW Imagery Dates, Brandenburg actuality map, ČÚZK
    cycle) and the mosaic's layer order (NZ L8). Rebuild the per-river metadata when the provider updates.
14. **Time zones for capture dates**: STAC is UTC (NZ L9). Australia spans three zones plus daylight saving;
    Europe CET/CEST.
15. **Leaf-on vs leaf-off.** Deciduous forest hides small channels in summer flights; spring flights (common
    in Germany, UNVERIFIED per Land) show them. Hamburg publishes both (E). NZ and most Australian forests are
    evergreen, so season matters less there. Deep gorges are in shadow at low sun angles whatever the season:
    the hillshade fills that gap.
16. **Event and flood imagery can mislead**: a flood flight shows the river at high flow; label it (NZ draws
    storm/flood flights in the aerial mosaic; NSW publishes flood flights 2012-2022, E).
17. **Endpoints move.** `cuzk.cz` -> `cuzk.gov.cz` (ELI still has both, E); NSW `maps.six` and
    `portal.spatial` coexist (E); Bing's free tier ended 2025 (UNVERIFIED); Stamen moved to Stadia. Keep
    every URL in one config, and add a one-tile smoke test per source before each deploy.
18. **Overzoom.** EOX serves z15-17 oversampled from z14 (P); set the source `maxzoom` to the native level
    (14) and let MapLibre scale, as NZ does (`20-basemaps.js:64`), so tile counts stay low.
19. **Attribution length.** Sixteen Länder strings, state strings, EOX, OSM: MapLibre shows only the visible
    sources' strings, which is what NZ does (`credits.js:85-101`). Some sources also need a logo (Mapy.com,
    E; Esri "Powered by Esri", UNVERIFIED; Mapbox, UNVERIFIED).
20. **Ad-blockers** block some tile paths (OpenFreeMap provides `/backup_planet`, D).
21. **Billing exposure.** Google, Azure, Mapbox and MapTiler keys sit in the page; bots can run up usage.
    Only use them with hard caps and referrer restrictions, and with the owner's agreement.
22. **The development environment's allowlist** blocks most foreign hosts (this research). The `web data`
    step for a new country needs its imagery and STAC/footprint hosts allowed (cross-axis: environment set-up).
23. **Derived data from imagery** (e.g. measuring channel width on photos) is forbidden by some terms
    (Google, Esri, UNVERIFIED) and allowed by CC BY/dl-de. Cross-axis **model transfer**: only open-licence
    imagery for any feature extraction.

---

## 7. Open questions for the project owner

1. **Commercial status.** Will River Finder stay non-commercial in every country? EOX 2025 (CC BY-NC-SA) and
   Mapy.com terms depend on it. If not, the satellite fallback becomes EOX 2016 or ESA WorldCover 2021 (CC BY).
2. **Accounts and keys.** Are you willing to register for provider keys (Mapy.com, MapTiler, Esri Location
   Platform, Google with billing)? Or should new countries use no-key services only?
3. **Agency contact.** Do you want to ask agencies (as with LINZ) for a site key or written terms where the
   licence is unclear: NSW Spatial Services (CC BY vs CC BY-ND), Queensland (public layers), Victoria, Tasmania,
   Bayern, Bremen, Schleswig-Holstein, ČÚZK (usage limits on the tile cache)? Agents will not contact anyone.
4. **Artifact build.** Keep the claude.ai artifact for new countries? If yes, it gets EOX region images only
   (as NZ); if not, the pre-render step can be skipped for them.
5. **Per-river capture date.** Is "Aerial photo: GSD, years, survey" on cards required for launch in a new
   country, or a later step where a footprint/date source exists (NSW yes; Germany per Land; Czechia by cycle)?
6. **WMS performance in Germany.** Accept live WMS from 16 Länder (slower, 16 sources), or pre-render an own
   tile cache of the river corridors (allowed by dl-de/CC BY, but load on the Länder servers and hosting size)?
7. **Topographic base map.** National agency topo per country (basemap.de, ČÚZK, state topo), or one global
   OSM vector style (OpenFreeMap) for the same look everywhere?
8. **Historical and flood imagery.** In scope as layers (NSW historic and flood flights, Länder series, ČÚZK
   archive, Sentinel-2 by date), or link-out only?
9. **Australian pilot state.** NSW or Queensland (open imagery listed in ELI) first, or Tasmania/Victoria
   (classic whitewater, imagery terms unverified)?
10. **Network access for verification.** May a follow-up session have the government and tile hosts of the
    pilot countries allowed, so that every UNVERIFIED row can be probed (list in each country file)?
11. **Default base map** in a country without keyed aerial: national aerial (DE, CZ) or terrain (as NZ without
    a key)?
12. **Language of links and searches** (YouTube "kayak" vs "Wildwasser" / "sjezd").

---

## 8. Sources (accessed 2026-11-29 unless stated)

River Finder repository (read in this session): `src/river_finder/web/pages/map/20-basemaps.js`,
`47-aerial.js`, `60-detail.js`, `70-falls.js`, `80-access.js`, `10-core.js`; `src/river_finder/aerial.py`;
`src/river_finder/webdata.py`; `src/river_finder/web/core/credits.js`; `src/river_finder/web/README.md`;
`docs/data-sources.md`; `.beads/memories.jsonl` (`basemaps-key`, `lds-key`, `web-app`, `network-hosts`,
`runnability-params`); `.beads/issues.jsonl` (`rf-aq6.7`, `rf-aq6.9`, `rf-aq6.15`, `rf-aq6.20`, `rf-aq6.29`,
`rf-aq6.32`, `rf-3ri.7`); commits `cfa3fa9`, `d76704d`, `0b13b72`, `16990d8`, `811a196`.

Probed or read (P/D):

- LINZ Basemaps tile without key: https://basemaps.linz.govt.nz/v1/tiles/aerial/WebMercatorQuad/16/64570/40600.webp (P)
- LINZ imagery STAC: https://nz-imagery.s3-ap-southeast-2.amazonaws.com/catalog.json (P)
- LINZ Basemaps config: https://raw.githubusercontent.com/linz/basemaps-config/master/config/tileset/aerial.json (P); docs https://raw.githubusercontent.com/linz/basemaps/master/docs/README.md (D)
- EOX WMTS capabilities: https://tiles.maps.eox.at/wmts/1.0.0/WMTSCapabilities.xml (D); tiles over DE/CZ/AU z14-17 (P)
- ESA WorldCover: https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/ (P); Product User Manual v2.0 https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/docs/WorldCover_PUM_V2.0.pdf (D)
- Sentinel-2 COGs: https://sentinel-cogs.s3.us-west-2.amazonaws.com/ (P)
- AWS Terrain Tiles: https://elevation-tiles-prod.s3.amazonaws.com/terrarium/10/1010/640.png (P); attribution https://raw.githubusercontent.com/tilezen/joerd/master/docs/attribution.md (D)
- Mapterhorn README: https://raw.githubusercontent.com/mapterhorn/mapterhorn/main/README.md (D)
- OpenFreeMap README: https://raw.githubusercontent.com/hyperknot/openfreemap/main/README.md (D)
- Protomaps docs: https://raw.githubusercontent.com/protomaps/docs/main/pmtiles/cloud-storage.md, https://raw.githubusercontent.com/protomaps/docs/main/basemaps/downloads.md (D)
- DEA OWS config: https://raw.githubusercontent.com/GeoscienceAustralia/dea-config/master/prod/services/wms/ows_refactored/ows_root_cfg.py (and `ows_reslim_cfg.py`, `baseline_satellite_data/...`) (D); DEA public data S3 https://dea-public-data.s3.ap-southeast-2.amazonaws.com/ (P)
- npm registry: `@geomatico/maplibre-cog-protocol` 0.10.0, `pmtiles` 4.5.0, `maplibre-gl` 6.20.0 (D)

Secondary (E):

- OSM editor-layer-index build 2026-11-28: https://raw.githubusercontent.com/osmlab/editor-layer-index/gh-pages/imagery.geojson
- leaflet-providers (master, npm 4.0.0, 2026-09-03): https://raw.githubusercontent.com/leaflet-extras/leaflet-providers/master/leaflet-providers.js and README.md
- osmcz web map (`js/layers.js`, last commit 2026-05-07): https://github.com/osmcz/osmcz
- react-mapy 0.2.1 (npm, 2026-05-05): https://www.npmjs.com/package/react-mapy
- @xtramaps/web-map-cesium 1.2.3 (npm, 2026-11-18): https://www.npmjs.com/package/@xtramaps/web-map-cesium

Web-search summaries (UNVERIFIED; the search budget ran out after six queries):

- Esri World Imagery item and attribution: https://www.arcgis.com/home/item.html?id=50c23e4987a44de4ab163e1baeab4a46, https://developers.arcgis.com/documentation/esri-and-data-attribution/
- Bing Maps retirement: https://blogs.bing.com/maps/2025-01/What-are-my-options-regarding-Bing-Maps-for-Enterprise-Retirement, https://www.microsoft.com/maps/faq.aspx
- Google Map Tiles API: https://developers.google.com/maps/documentation/tile/policies, https://developers.google.com/maps/documentation/tile/usage-and-billing
- Google Maps URLs: https://developers.google.com/maps/documentation/urls/get-started
- NSW imagery licence: https://www.spatial.nsw.gov.au/copyright, https://www.spatial.nsw.gov.au/__data/assets/pdf_file/0005/202559/NSW_Imagery_rebranded.pdf, https://data.nsw.gov.au/data/dataset/nsw-imagery

Not reachable from this session (host refused by the proxy): every Australian state host, `ows.dea.ga.gov.au`,
`sgx.geodatenzentrum.de`, all Länder geoportals, `ags.cuzk.gov.cz`, `geoportal.cuzk.gov.cz`, `api.mapy.com`,
`tiles.openfreemap.org`, `tile.openstreetmap.org`, `server.arcgisonline.com`, `api.maptiler.com`,
`tiles.stadiamaps.com`, `cloudless.eox.at`, `maps.eox.at`, `services.terrascope.be`, `tiles.mapterhorn.com`.
