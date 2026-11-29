# Czechia: aerial imagery and base maps (axis 09)

Researched 2026-11-29 for porting River Finder to Czechia. Main axis report:
[../../09-imagery-basemaps.md](../../09-imagery-basemaps.md). NZ reference:
[../new-zealand/09-imagery-basemaps.md](../new-zealand/09-imagery-basemaps.md).

Tags: **P** probed in this session (HTTP request with an `Origin` header), **D** read from the provider's own
document or configuration, **E** secondary, read in this session: the OSM editor-layer-index build 2026-11-28
("ELI"), the osmcz web map (`js/layers.js`, last commit 2026-05-07, the map behind openstreetmap.cz) or the
`react-mapy` client (npm 0.2.1, 2026-05-05). **UNVERIFIED**: prior knowledge only. No Czech host (ČÚZK,
CENIA, Mapy.com) was reachable from this session (all refused by the network proxy), so nothing Czech was
probed and CORS is **UNVERIFIED** for every Czech service. ČÚZK runs ArcGIS Server, which allows all origins
by default (prior knowledge, UNVERIFIED for this host).

## 1. Recommendation

| Need | Recommended | Why | Confidence |
|---|---|---|---|
| Aerial photos | **ČÚZK Ortofoto ČR, Web Mercator tile cache** `ORTOFOTO_WM` | One national mosaic, tiles (not WMS), no key, 0.125 m, at most about two years old; closest to the NZ LINZ setup | E; licence UNVERIFIED |
| Satellite fallback | **EOxCloudless 2025** | Global, no key, CORS (P: tiles over Krkonoše return 200 at z14-17); CC BY-NC-SA 4.0 (D) | P, D |
| Per-river capture date | The two-year cycle: one half of the country flown each year, alternating (E: ELI description); per-sheet flight dates UNVERIFIED | Gives the year to ±1 until a date service is found | E / UNVERIFIED |
| Historical | ČÚZK orthophoto **archive WMS** by year (E); 1950s historical orthophoto (CENIA / VÚMOP, UNVERIFIED) | Rivers before regulation and before 1997/2002 floods | E / UNVERIFIED |
| Topographic | **OpenFreeMap** (no key) or ČÚZK topographic maps from ZABAGED (ZTM, UNVERIFIED endpoints); Mapy.com outdoor only with an API key | Czech OSM is detailed; Mapy.com is the map Czech paddlers know but needs a key and its logo | D / E / UNVERIFIED |
| Relief | **Own hillshade** from the routing DEM (terrain axis: ČÚZK DMR 5G); ČÚZK DMR 5G hillshade WMS as a fallback (E) | Same as NZ | E |
| Deep links | **Mapy.com** (aerial and outdoor), ČÚZK Geoprohlížeč, Google Maps satellite, Bing, Apple, OSM | Mapy.com is the default map in Czechia | UNVERIFIED URL formats |

Whitewater areas: Krkonoše (Jizera, Úpa, Labe), Šumava (Vltava, Otava, Křemelná, Vydra), Jeseníky (Bělá,
Divoká Desná), Orlické hory (Divoká Orlice), Beskydy, plus release runs below dams (cross-axis **dams/hydro**).

## 2. Service table

| Name | Provider | Endpoint | Coverage | Resolution / zoom | Acquisition dates / metadata | Protocol | CORS | Key | Limits | Caching | Licence | Attribution | Tag |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Ortofoto ČR, tile cache | ČÚZK (Czech Office for Surveying, Mapping and Cadastre) | `https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO_WM/MapServer/tile/{z}/{y}/{x}` | Czechia | 0.125 m per pixel, median alignment error ≤ 0.2 m as of 2022 (E: ELI); osmcz uses min zoom 7, max 22 (client overzoom) (E) | Biennial: one half of the territory updated each year, alternating halves (E) | ArcGIS tile cache, Web Mercator | UNVERIFIED | none (E: used without a key by osmcz) | UNVERIFIED | UNVERIFIED | CC BY 4.0 for ČÚZK data since 1 July 2023 (UNVERIFIED) | "© ČÚZK" linked to cuzk.cz (E: osmcz); ELI "CUZK" | E |
| Ortofoto ČR, WMS | ČÚZK | `https://ags.cuzk.gov.cz/arcgis1/services/ORTOFOTO/MapServer/WMSServer` (layer `0`, WMS 1.3.0) | Czechia | z1-20 in ELI (E) | as above | WMS; EPSG:3857, 4258, 4326, 5514, 32633 (E) | UNVERIFIED | none | UNVERIFIED | UNVERIFIED | as above | as above | E; ELI flags it "best" |
| Ortofoto archive WMS | ČÚZK | `https://geoportal.cuzk.gov.cz/WMS_ORTOFOTO_ARCHIV/service.svc/get` (layers by year, e.g. `2021`; osmcz requests it in EPSG:4326, WMS 1.3.0, PNG) | Czechia | as flown | Year per layer; years available UNVERIFIED | WMS | UNVERIFIED | none | UNVERIFIED | UNVERIFIED | as above (UNVERIFIED) | "© ČÚZK" (E) | E; EPSG:3857 support UNVERIFIED |
| DMR 5G hillshade | ČÚZK | `https://ags.cuzk.cz/arcgis2/services/dmr5g/ImageServer/WMSServer` (`dmr5g:GrayscaleHillshade`); note the old `cuzk.cz` domain in ELI | Czechia | z20 in ELI (E) | — | WMS (ImageServer); EPSG:3857 (E) | UNVERIFIED | none | UNVERIFIED | UNVERIFIED | as above (UNVERIFIED) | "CUZK" (E) | E |
| Historical orthophoto (1950s) | CENIA with VÚMOP and ČÚZK (UNVERIFIED) | UNVERIFIED (a CENIA ArcGIS WMS) | Czechia | ~0.5 m (UNVERIFIED) | 1950s flights (UNVERIFIED) | WMS (UNVERIFIED) | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED |
| ZABAGED topographic maps (ZTM / Základní mapy ČR) | ČÚZK | UNVERIFIED (`ags.cuzk.gov.cz` ArcGIS services) | Czechia | 1:5,000-1:500,000 (UNVERIFIED) | — | WMS/WMTS (UNVERIFIED) | UNVERIFIED | none (UNVERIFIED) | UNVERIFIED | UNVERIFIED | CC BY 4.0 (UNVERIFIED) | "© ČÚZK" (UNVERIFIED) | UNVERIFIED |
| Mapy.com map tiles | Seznam.cz a.s. | `https://api.mapy.com/v1/maptiles/{variant}/{256|256@2x}/{z}/{x}/{y}?apikey=KEY&lang={lang}`; variants `basic`, `outdoor`, `winter`, `aerial`, `names-overlay` (E: react-mapy) | Czechia in detail, world (OSM-based outside, UNVERIFIED) | client default max z19 (E) | aerial dates UNVERIFIED | REST tiles | UNVERIFIED | **API key** (in the page; react-mapy suggests a backend proxy to hide it, E) | Free tier in credits per month (UNVERIFIED numbers) | UNVERIFIED (likely not allowed) | Mapy.com API terms (UNVERIFIED) | "© Seznam.cz a.s. a další" linked to `https://api.mapy.com/copyright` (E) **plus the Mapy.com logo** (`https://api.mapy.com/img/api/logo.svg`), which react-mapy calls "required" (E) | E |
| IPR Praha orthophotos | Prague Institute of Planning and Development | `https://gs-pub.praha.eu/imgs/services/ort/letecke_snimkovani/ImageServer/WMSServer`; leaf-off variant `mimovegetacni_letecke_snimkovani` (E) | Prague only | very high | yearly (E) | WMS | UNVERIFIED | none | — | — | UNVERIFIED | "© IPR Praha" (E: osmcz) | E; city only |
| EOxCloudless 2025 | EOX | `https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/g/{z}/{y}/{x}.jpg` | Global | 10 m, native z14 | 2025 mosaic | WMTS REST | **P** (reflects Origin) | none | not stated | pre-render allowed (NC-SA) | CC BY-NC-SA 4.0 (D) | "EOxCloudless https://cloudless.eox.at by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2025)" (D) | P, D |
| OpenFreeMap | OpenFreeMap | `https://tiles.openfreemap.org/styles/liberty` | Global (OSM) | vector | weekly | vector tiles | UNVERIFIED | none | none (D) | — | MIT / ODbL | "OpenFreeMap © OpenMapTiles Data from OpenStreetMap" (D) | D |

Legal frame: the EU High-Value Datasets regulation (EU) 2023/138 (applicable since 9 June 2024) covers
orthoimagery (UNVERIFIED wording); ČÚZK made its spatial data free and open in 2023 (UNVERIFIED date and
licence; confirm on cuzk.gov.cz).

## 3. Gaps and fallbacks

| Gap | Fallback |
|---|---|
| Licence not confirmed in this session | Treat as CC BY 4.0 only after checking ČÚZK's open-data page |
| No per-sheet flight dates found | Year from the half-country cycle (state it as "2024 or 2025"), or "Ortofoto ČR, current" |
| Mapy.com needs a key and its logo | Deep link only, unless the owner registers a key |
| 1950s imagery endpoint unknown | Deep link to the national geoportal viewer (UNVERIFIED) |
| Artifact build | EOX region images, as in NZ |

## 4. Gotchas

1. **Domain move**: ČÚZK services moved from `cuzk.cz` to `cuzk.gov.cz`; ELI still lists `ags.cuzk.cz` for the
   DMR 5G hillshade and `services.cuzk.cz` for the cadastre (E). Expect redirects or breakage; use
   `cuzk.gov.cz` and test.
2. **Use the `_WM` services**: the national grid is S-JTSK / Krovak (EPSG:5514, negative coordinates); the
   `ORTOFOTO_WM` cache is Web Mercator. ArcGIS tile paths are `{z}/{y}/{x}`.
3. **The archive WMS** is requested in EPSG:4326 by osmcz (E); MapLibre needs EPSG:3857: check its capabilities.
4. **Two-year cycle**: a river on the boundary between the two halves can show two flight years side by side.
5. **Mapy.com**: the key sits in the page; the logo is required (E); limits and caching terms UNVERIFIED.
   A key leaked by a static page can be used by others against your quota.
6. **Leaf-on**: ČÚZK flights are mainly in the growing season (UNVERIFIED); small streams under beech and
   spruce are hidden; Prague's IPR publishes a leaf-off series (E) but only for the city. The hillshade helps.
7. **Dam-release runs** (e.g. below Lipno on the Vltava) are visible on imagery but depend on release
   schedules (cross-axis **dams/hydro**, **flow**).
8. **Language**: attributions in Czech ("a další" = "and others"); YouTube and web searches work better with
   "sjezd", "vodáctví", "kajak".
9. **Network**: none of the Czech hosts are on the development allowlist; the `web data` step needs them.

## 5. Open questions for the owner

1. Confirm the ČÚZK licence and any usage limits for the `ORTOFOTO_WM` tile cache from a public site (someone
   may ask ČÚZK; agents will not contact anyone).
2. Register a Mapy.com API key for the outdoor/aerial maps (logo on the map, key in the page), or keep
   Mapy.com as a deep link?
3. Show the archive years (and the 1950s orthophoto if found) as layers, or link only?
4. Accept the half-country cycle as the card's date ("2024-2025") until a per-sheet date source is found?
5. Allow these hosts in a follow-up session to probe CORS, capabilities and licences: `ags.cuzk.gov.cz`,
   `ags.cuzk.cz`, `geoportal.cuzk.gov.cz`, `cuzk.gov.cz`, `www.cuzk.gov.cz`, `services.cuzk.gov.cz`,
   `geoportal.gov.cz`, `kontaminace.cenia.cz`, `api.mapy.com`, `mapy.com`, `developer.mapy.com`,
   `gs-pub.praha.eu`, `tiles.openfreemap.org`.

## 6. Sources (accessed 2026-11-29)

- OSM editor-layer-index build 2026-11-28 (entries `CzechCUZKorthophoto` incl. its description,
  `CzechCUZKdmr5g`, `PrahaIPRlatestorthophoto`, `PrahaIPRlow-vegetationorthophoto`; projections from
  `available_projections`): https://raw.githubusercontent.com/osmlab/editor-layer-index/gh-pages/imagery.geojson (E)
- osmcz `js/layers.js` (ORTOFOTO_WM tile URL, archive WMS, attribution): https://github.com/osmcz/osmcz (E)
- react-mapy 0.2.1 (Mapy.com tile template, variants, attribution, logo): https://www.npmjs.com/package/react-mapy (E)
- EOX capabilities and tiles: https://tiles.maps.eox.at/wmts/1.0.0/WMTSCapabilities.xml (D, P)
- OpenFreeMap README: https://raw.githubusercontent.com/hyperknot/openfreemap/main/README.md (D)
