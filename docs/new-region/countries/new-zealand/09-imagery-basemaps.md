# New Zealand: aerial imagery and base maps (axis 09, reference)

What River Finder uses today, how, and what it learned. This is the reference the other countries are
measured against. Researched 2026-11-29. Main axis report: [../../09-imagery-basemaps.md](../../09-imagery-basemaps.md).

Tags: **P** probed in this session (HTTP request with an `Origin` header), **D** read from the provider's own
document or configuration, **E** secondary source read in this session, **UNVERIFIED** not confirmed here.
The Basemaps key itself is not recorded anywhere in this file.

## 1. What is used and why

| Need | Service used | Why this one |
|---|---|---|
| Aerial photos (default base map on the site) | LINZ Basemaps `aerial` tile set | National mosaic of LINZ rural and urban surveys (mostly 0.075-0.3 m), LINZ's own 10 m satellite underneath and in gaps, so it covers the whole country; CC BY 4.0; one source |
| Photo metadata per river | LINZ imagery STAC (`s3://nz-imagery`) + Basemaps layer order (`linz/basemaps-config`) | Survey footprints, GSD and capture dates per survey; public, no key; lets the card name the photo people see |
| Topographic | LINZ Basemaps `topo-raster` (NZ Topo50) | The paddlers' reference map |
| Satellite | EOxCloudless 2025 (EOX) | Global, CORS, no key; the only imagery the claude.ai artifact can show (pre-rendered) |
| Relief | Own hillshade of the LiDAR (or 8 m) DEM per region | No tile server; theme-aware; works on the artifact |
| Cross-checks | Deep links: LINZ Basemaps viewer, OSM, Google Maps, YouTube and Google search | Familiar tools; links work on every host |

## 2. Service table

| Name | Provider | Endpoint | Coverage | Resolution / zoom | Acquisition dates | Protocol | CORS | Key | Limits | Caching rules | Licence | Attribution shown | Tag |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Basemaps `aerial` | Toitū Te Whenua LINZ | `https://basemaps.linz.govt.nz/v1/tiles/aerial/WebMercatorQuad/{z}/{x}/{y}.webp?api=KEY` | All NZ | Rural photos from z13, urban from z14, LINZ 10 m satellite below z13 and in gaps (`aerial.py:9-11,42-43`); site maxzoom 20 | Per survey (STAC); mosaic layer order in `basemaps-config` | XYZ (WebMercatorQuad), WebP | **P**: `Access-Control-Allow-Origin: *` | **Basemaps API key** (not the LDS key) | Long-term site key issued by LINZ for the GitHub Pages site; individual keys last about 90 days | No bulk caching; if ever cached for offline use, about 10 tiles/s and fewer than 250,000 tiles per day per user (memory `basemaps-key`) | CC BY 4.0 | `Aerial photos LINZ Basemaps CC BY 4.0` (`20-basemaps.js:14`); LINZ asked for "LINZ CC BY 4.0" | P (no-key path), in code |
| Basemaps `topo-raster` | LINZ | `https://basemaps.linz.govt.nz/v1/tiles/topo-raster/WebMercatorQuad/{z}/{x}/{y}.webp?api=KEY` | All NZ | Site maxzoom 17 (`20-basemaps.js:63`) | Topo50 editions | XYZ | P (same host) | Basemaps key | as above | as above | CC BY 4.0 | `LINZ Basemaps CC BY 4.0` (`20-basemaps.js:13`) | in code |
| Imagery STAC | LINZ | `https://nz-imagery.s3-ap-southeast-2.amazonaws.com/catalog.json` | All NZ | n/a (metadata) | Capture interval per collection (UTC; converted to NZ date, `aerial.py:77-81`) | STAC JSON on S3 | **P**: `*` | none | none | Cached in `data/nz/aerial/` (about 115 MB JSON + 14 MB footprints first run) | CC BY 4.0 | "Imagery metadata © Toitū Te Whenua LINZ, CC BY 4.0" (`credits.js:31-33`) | P |
| Basemaps layer order | LINZ (GitHub) | `https://raw.githubusercontent.com/linz/basemaps-config/master/config/tileset/aerial.json` | All NZ | 139 layers today (P) | layer order = draw order | JSON | P: `*` | none | GitHub raw | cached `basemaps_aerial.json` | MIT (repo) | n/a | P |
| EOxCloudless 2025 | EOX IT Services | `https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/g/{z}/{y}/{x}.jpg` | Global | 10 m, native z14 (site maxzoom 14) | Mosaic of 2025 | WMTS REST, JPEG | **P**: reflects Origin; `max-age=604800` | none | not stated | Region images pre-rendered for the artifact (≤ 4000 px, `webdata.py:467-508`), tiles cached in `data/nz/s2tiles` | CC BY-NC-SA 4.0 (D) | `credits.js:100` | P, D |
| Own hillshade | River Finder | region image from `hillshade_24m.tif` (`nz.py:273-337`) | Regions | 24 m | DEM survey years | image in data files | n/a | none | n/a | n/a | DEM licence (LINZ CC BY 4.0) | base line "Elevation LINZ CC BY 4.0" | in code |
| Deep links | LINZ, OSM, Google, YouTube | `https://basemaps.linz.govt.nz/@{lat},{lon},z16`; `https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=14/{lat}/{lon}`; `https://www.google.com/maps/search/?api=1&query={lat},{lon}`; YouTube search | — | — | — | links | n/a | none | n/a | n/a | n/a | n/a | in code (`47-aerial.js:97-102`, `60-detail.js:152-158`) |

Not used but available from LINZ: historic aerial survey scans (about 438 of the 904 STAC child collections by
title, P), near-infrared copies, satellite collections, storm and flood flights (some drawn in the Basemaps
aerial mosaic as "ancillary"/"Event" layers, `aerial.py:39,176-177`), LINZ Basemaps vector topographic tiles
and elevation shading layers (D: basemaps docs; the aerial config's bottom layer is
`geographx-nz-texture-shade-2012-8m`, P).

## 3. How the map uses it (code)

- `src/river_finder/web/pages/map/20-basemaps.js`: base map list (`:18-27`), key and site checks (`:10-12,28-32`),
  default base map (`:33-36`), sources and layers (`:60-70`), error toast (`:71-78`), hillshade canvas
  (`:106-124`), artifact satellite image (`:165-170`).
- `src/river_finder/web/pages/map/47-aerial.js`: per-region `<id>_aerial.json` decode (`:17-31`), survey under
  a run (`:33-48`), card line and "See it in LINZ Basemaps" link on hosts without the aerial layer (`:97-119`).
- `src/river_finder/aerial.py`: survey table from STAC (`:113-139`), Basemaps layer list (`:142-155`), ranking
  (`:167-192`), sampling every 25 m (`:227-244`), coverage (`:247-270`), file record (`:278-301`).
- `src/river_finder/webdata.py`: `write_aerial` (`:284-317`), satellite constants and `write_satellite`
  (`:432-508`).
- `src/river_finder/web/core/credits.js`: sources (`:28-39`), map attribution per source (`:87-101`),
  non-commercial note (`:112-115`).
- Build: `uv run river-finder web data --only aerial` (no key, about 1 minute; `--refresh` re-reads the tables);
  `LINZ_BASEMAPS_KEY=... uv run river-finder web build`, then `web pages --push` with the same variable
  (`web/README.md:57-70`).

## 4. Coverage (from `docs/data-sources.md:145-170`, November 2026)

99 % of 612,000 reaches (143,500 km) lie under an aerial survey; 85 % of the length at 0.2-0.3 m, 9 % finer
(urban), 5 % at 0.4-1 m; 69 % flown 2024-2026, 4 % (Southland, Fiordland) 2005-2011 at 0.75 m. Gaps: West Coast
(12 % of reaches, survey still being flown) and a little of Otago. Basemaps fills gaps with LINZ satellite, so
the Aerial base map has no holes.

## 5. Gaps and fallbacks

| Gap | Fallback |
|---|---|
| No Basemaps key in a build | Topographic and Aerial hidden (`20-basemaps.js:30-32`); terrain is the default; cards still name the survey (data file) |
| Artifact host (blocks tile servers) | Pre-rendered EOX region image; survey line + "See it in LINZ Basemaps" link |
| Reaches with no aerial survey | Card says "No LINZ aerial photos over this reach: satellite only." (`47-aerial.js:108-110`) |
| Basemaps layer list unreadable | Rank by finest GSD, then newest (`aerial.py:190-192`) |
| Old surveys (Fiordland 2005-2011) | Years shown on the card |

## 6. Gotchas (the NZ lessons)

1. LDS key vs Basemaps key: different services, different formats; Basemaps rejects the LDS key.
2. Basemaps keys are public by design but are never committed; every build and deploy must pass
   `LINZ_BASEMAPS_KEY`, or Topographic and Aerial disappear.
3. Individual keys expire after about 90 days; ask LINZ for a long-term site key (done, bead `rf-aq6.32`).
4. Without a key LINZ now answers HTTP 400 `API Key Invalid: missing` for every tile and for the capabilities
   (P, 2026-11-29); `web/README.md:69` still says "tiles outside its CDN cache".
5. No bulk caching of Basemaps tiles; attribution "LINZ CC BY 4.0".
6. The artifact host blocks all tile servers; pre-rendered aerial strips would be about 0.5 MB per km.
7. EOX licence by year: 2016 CC BY 4.0; 2017 no NZ imagery; 2018-2025 CC BY-NC-SA 4.0 (D). The site is
   non-commercial.
8. EOX tile path is `{z}/{y}/{x}`; LINZ is `{z}/{x}/{y}`.
9. The survey on top is not always the newest: replay the Basemaps layer order.
10. STAC dates are UTC; convert to NZ dates.
11. Exclude near-infrared copies, satellite collections and historic scans (titles `SN1234`).
12. The aerial photos exposed the 8 m river lines' drift and led to the 1 m LiDAR rebuild (bead `rf-3ri.7`).
13. Do not ask for keys through a form (memory `runnability-params`).

## 7. Open questions

1. When does the long-term Basemaps key expire, and what are its written terms (beyond attribution and no bulk
   caching)? The memory says "long-term unrestricted"; no date is recorded.
2. Should historic LINZ scans (STAC, about 438 collections) or flood flights get their own dated layer or link?
3. Update `web/README.md:69` to say LINZ answers 400 for every tile without a key (owner of `web/README.md`).

## 8. Sources (accessed 2026-11-29)

- Repository files listed in section 3; `docs/data-sources.md`; `.beads/memories.jsonl` (`basemaps-key`,
  `lds-key`, `web-app`, `runnability-params`); beads `rf-aq6.9`, `rf-aq6.20`, `rf-aq6.29`, `rf-aq6.32`, `rf-3ri.7`;
  commits `cfa3fa9`, `d76704d`, `0b13b72`, `16990d8`, `811a196`.
- https://basemaps.linz.govt.nz/v1/tiles/aerial/WebMercatorQuad/16/64570/40600.webp (P, no key: HTTP 400)
- https://nz-imagery.s3-ap-southeast-2.amazonaws.com/catalog.json (P)
- https://raw.githubusercontent.com/linz/basemaps-config/master/config/tileset/aerial.json (P)
- https://raw.githubusercontent.com/linz/basemaps/master/docs/README.md (D)
- https://tiles.maps.eox.at/wmts/1.0.0/WMTSCapabilities.xml (D)
- https://registry.opendata.aws/nz-imagery/ (cited in `credits.js`; not fetched here)
