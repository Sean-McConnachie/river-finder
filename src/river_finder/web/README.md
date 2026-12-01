# River Finder web app

Four pages in one app: **Map** (`#map`), **Top rivers** (`#top`), **Models** (`#models`), **Info** (`#info`).
Plain CSS and JavaScript, no bundler: `river-finder web build` (`src/river_finder/webapp.py`) inlines
everything into one page and writes it twice:

- `data/web/index.html`: standalone site (GitHub Pages, local serving). LINZ Basemaps tiles and live rain work here.
  The map loads the rivers of **whatever is in view** from the viewport tiles (`tiles/`, below): no region to choose.
- `data/web/artifact.html`: fragment for a claude.ai artifact. That host adds the `<html>/<head>`
  skeleton and **blocks every external request** except scripts from cdnjs/jsdelivr/unpkg and Google
  Fonts, so no tile servers, no `fetch` to other hosts (so no live rain: the map says so), no iframes. Region
  data files are published next to the page and fetched with relative URLs. The artifact keeps the per-region map
  (the region picker opens one region at a time): 1 500 tile files would not fit its 511-file limit.

## Ownership

Several agents work here at once. Edit only the folder you own; ask the core owner (open a beads
issue under epic `rf-aq6`) for any change to `core/`, `shell.html` or `webapp.py`.

| Path | Owner | Beads |
|---|---|---|
| `core/`, `shell.html`, `vendor/`, `icons/`, `../webapp.py` | core (map agent) | rf-aq6.1 |
| `pages/map/` | map agent | rf-aq6.7 to rf-aq6.14 |
| `pages/info/` | map agent | rf-aq6.6 |
| `pages/models/` | Models agent | rf-aq6.4, brief `docs/ui/models.md` |
| `pages/top/` | Top-rivers agent | rf-aq6.5, brief `docs/ui/top-rivers.md` |

Build order: `core/tokens.css`, `core/base.css`, `vendor/*.css`, `pages/<id>/*.css`; then
`core/rf.js`, `core/credits.js` (data credits and the safety disclaimer), `core/data.js`, `core/rain.js`, `core/runs.js`, `core/area.js`, `core/detail.js`, `core/chart.js`, `pages/<id>/*.js` (name order),
`core/start.js`. A page may have several files; they load in name order.

## Build and preview

```bash
uv run river-finder nz1m finish --steps viewer      # region data files -> <root>/viewer_nz/ (or nz viewer; docs/nz1m-finish.md)
uv run river-finder external all                     # waterfalls, roads, tracks (~13 min nationally)
LINZ_LDS_KEY=... uv run river-finder web data        # known sections, roads/tracks, gauges, LINZ rivers (key: LDS, never committed)
uv run river-finder web data --only linz             # only <region>_linz.json, from the cached LINZ lines (no key, no network)
uv run river-finder web data --only aerial           # only <region>_aerial.json, LINZ aerial survey per reach (no key; ~1 min)
uv run river-finder web data --only geology          # only <region>_geo.json, rock type per reach (needs geology features; ~10 s)
uv run river-finder web tiles                        # viewport tiles -> <data>/tiles/ (~2 min; build does it when stale)
uv run river-finder web build                        # -> data/web/index.html + artifact.html (+ data files, tiles/)
uv run river-finder web serve                        # http://localhost:8000/
```

Live rain is fetched by the page itself, every 15 min, from the `rain` branch the hourly job publishes
(`docs/live-rain.md`; nothing to build). `web build --rain-base URL` (or `$RIVER_FINDER_RAIN_BASE`) points the
site at another copy, e.g. the output of `river-finder rain publish --out DIR` served with CORS from another
port; `--rain-base ""` leaves live rain out.

`web build` takes a second, so rebuild after each edit (plus about 2 min when the region files changed: it cuts the
viewport tiles again).

## Viewport tiles (site map; bead rf-7e7)

The site's map draws the rivers of whatever is in view, at every zoom (`pages/map/15-view.js`, `core/data.js`,
`river_finder/webtiles.py`). The region picker is a shortcut that zooms to a region; `#map/<region id>` links do the
same. Files in `tiles/` (all gzip, unpacked by the page with `DecompressionStream`; sizes of the 1 m build):

| file | what | size |
|---|---|---|
| `index.json.gz` | tile list `[x, y, reaches, bytes, west, south, east, north]` (the box of everything in the tile), `z`, the regions (grids, river names, features, `outline`: the approximate outline of the land its reaches cover, outer rings as integer steps of 1e-5°, `webtiles.region_outlines`: cells of about 500 m within 2.5 km of a reach go to the region of the nearest reach, so neighbouring regions part along the line between their rivers, smoothed; 5 200 points for the country, about 9 KB of the index gzipped), every known section and no-go stretch with its lines (`l`, `gl`: unsmoothed reach chains as integer steps of 1e-5°) and tiles (`t`), the waterfalls (one record per OSM fall), the model ids, the national hillshade | 0.48 MB |
| `overview.bin.gz` | reaches of 20 km² or more, simplified by 40 m: region (`rk`, index in `regions`), reach (`ri`), detail tile (`t`), width class (`w`), each model's score `s:<model>` (0-100, 255 none) | 1.7 MB, 216 435 reaches |
| `r11_<x>_<y>.bin.gz` | one slippy-map tile at zoom 11 (about 15 km): every reach whose middle vertex is in it, in the `<region>_seg.txt` layout (`viewer_nz.pack_segments`) plus `rk` (index in the tile's `regions`), `ri` (reach index in its region), `dRoad`/`dTrack`/`dFoot`/`fallsN`/`fallsH` (`<region>_x.txt`) and `m:<model>`/`mr:<model>` (`<region>_m_<model>.txt`); the header holds the tile's LINZ lines (`<region>_linz.json` layout plus `lid` = [region, line] and `dir` 1 = turned downstream) and roads (`<region>_access.json` layout with `q`: integer steps), both clipped at the tile edge | 1 534 tiles, 70 MB, median 48 KB, largest 0.22 MB |
| `<region>.net.bin.gz` | the region's network: `d`, `u`, `r`, `a`, the tile `t` and `cut` (1: the catchment above the reach is cut off by the region edge, `webtiles.catchment_cut`; absent before tiles v1.1) of every reach (catchment tool, river details, areas, "load the tiles of these reaches") | 3.5 MB in all |
| `nz_hs.jpg` | national hillshade, drawn zoomed out | 0.19 MB |

Binary files: 4-byte magic (`RFT1` tile, `RFO1` overview, `RFN1` network), uint32 LE header length, JSON header, then
from the next multiple of 4 the little-endian arrays at `header.offsets` (`webtiles.pack_file` / `read_gz`).

Each reach is in exactly one tile and keeps its region and region index, so tiles never duplicate a reach and every
per-region file (sections, scores, hydro, aerial survey, rock type, live rain) still joins by (region, reach). Region
boxes overlap and their LINZ and road files repeat lines there, so each tile takes its lines from one region (the one
whose box holds the tile, deepest inside). LINZ lines are turned downstream at build time by `webtiles.line_directions`,
the port of `lineDirections` (`55-flow.js`; a test checks they agree).

Loading (`15-view.js`): the index and the overview at start (2.2 MB); from zoom 9, the tiles whose box meets the view
when they total at most 3.5 MB (else the overview stays and a note says to zoom in); tiles out of view are kept, most
recently used first, up to 140 000 reaches (60 000 on phones), then unloaded (the tiles of an area, below, stay while
its runs are found; those loaded only for them go as soon as they are found, unless in view). A tile's reaches go into a
**partial region** (`RF.data.part(id)`: the region's full-length arrays, `S.has` marking the loaded reaches; dropped when
empty; to save memory the feature rows are one Int8Array, `S.zq` times `S.zs`, `S.nf` per reach, instead of `S.z`, and
the whole-number columns `len`, `stp`, `f1m`, `dRoad`, `dTrack`, `dFoot` are Int32Arrays). `RF.data.tiles.load(ti,
{only: Set(region ids)})` (an area's run finder) writes only those regions' reaches and keeps no LINZ lines or roads
(`rec.light`); a load without `only` (the map, `RF.data.ensure`) fetches the tile again for the rest.
The overview draws wherever the detail is not loaded (a filter on `t` hides the reaches of loaded tiles), so no reach is
drawn twice. It draws pieces, not reaches (MapLibre's tiler drops lines under a pixel, and 216 000 features would cost
the page about 100 MB more): one river's overview reaches within one tile and one score quarter joined into a line,
coloured by their mean score (`53-overview.js`; rebuilt when the model changes). Known
sections, no-go stretches and waterfalls are national (the index) and draw at every zoom; waterfalls from zoom 8 and
gauges from zoom 7, so the national view stays readable. Rivers, predicted runs (`RF.runs.findMany` over the partial
regions in view), scores, rain on the rivers, LINZ lines, names, arrows and roads come with the detail tiles. Per-region images (hillshade, area code) load for the regions in view from zoom 8 when the base map needs
them; the area grid under a tap when the tap needs it. Live rain still comes per region, for the regions in view
(`RF.rain.use`). The Pages site leaves out `<region>_linz.json` and `<region>_access.json` (the tiles replace them);
Models still loads whole regions (`RF.data.region`); Top rivers does for a region or All regions, and ranks an area
from the tiles (below). The catchment tool's "Cut off by the region edge" comes from the network's `cut` flags, so it
needs no area grid (the artifact, and tiles from before v1.1, still decode the grid).

## Areas (bead rf-7e7 part B)

The predicted runs, the reach scores ("Every reach by its score"), "Include runs already in the guides" and Top rivers
can work on an **area** instead of what is in view (site only: the artifact keeps one region at a time). The map's
Area button (right, under the fit button; `pages/map/46-area.js`) offers: draw a box (drag, with a mouse or a finger),
draw a shape (tap its corners; tap the first one, double-click or Done to close; Undo, Cancel, Esc), this map view, a
region; a shaded catchment's card offers "Use as area". The map dims everything outside the area and outlines it (a
region by its `outline`, a catchment by its shaded outline); a chip at the top names it, counts its runs ("52 runs, 31
not in the guides", or the loading progress) and has Top rivers, Change and Clear.

With an area, `core/area.js` finds its **whole runs**: it loads every tile that meets the area (a region's or a
catchment's tiles come from its network file), runs `RF.runs.find` on the regions there and keeps the runs with a reach
in the area (a reach is in a box or shape when its middle vertex is, the vertex the tiles file it by; a catchment is
every reach draining to its outlets). While one of those runs, or a run flowing into one, reaches past the loaded tiles
(above its top reach, a tributary at any of its reaches, or the next reaches down within the gap allowance), it loads
the tiles holding those reaches (`net.t`) and finds again, so a run is the same as in the whole region, never cut at a
tile edge (a test compares it with the run finder over whole regions). Each reach is in one tile and one region (river
-guide regions do not share reaches), so a run never appears twice. The runs are ranked within the area: Pareto layers
over the area's runs, colours from its lowest to its highest score; they draw at every zoom from their own lines
(`run.path`, smoothed from `run.line`, the reaches' points packed as integer steps of 1e-5°, each time it is read), so
the overview's zoom note goes away. Once the runs are found the map unloads the tiles it loaded only for them (unless
in view), so a large area is never drawn in detail all at once; "Every reach by its score" still colours every reach
in the area: the result lists them all (`res.all`: region, reach, tile, width, score and the first, middle and last
points), the loaded ones are coloured on the network and the others from a source of their own where their tile is
not loaded (`52-score.js`). The tiles of an area may total at most 24 MB compressed (16 MB on
phones; Canterbury, the largest region, is 13 MB): a larger area is refused with a message. Results are cached per
area, model, ranking and run-finder settings (switching back is instant). Measured on the 1 m build (local server,
nothing loaded before; the time includes the downloads, so it is longer on a real connection):

| area | tiles | MB (gzip) | rounds | runs | time |
|---|---|---|---|---|---|
| box of about one zoom-11 tile (15 × 13 km, Arthur's Pass) | 7 | 0.33 | 2 | 20 | 1.1-2.5 s |
| box 45 × 35 km (Arthur's Pass, two regions) | 20 | 0.92 | 4 | 132 | 1.3-2.6 s |
| Tasman (region) | 72 | 3.3 | 1 | 889 | 0.3 s |
| West Coast (region) | 168 | 6.7 | 1 | 1 878 | 1.4-2.0 s |
| Canterbury (region) | 274 | 13.0 | 1 | 2 326 | 1.8-2.3 s |

Memory (bead rf-7e7.1; Playwright, the map zoomed out, JS heap peak while the runs are found and drawn, after GC
before; renderer processes' resident memory, MapLibre's workers included):

| area | JS heap, desktop | JS heap, iPhone 13 | renderer RSS, desktop | heap after GC, desktop |
|---|---|---|---|---|
| box of one zoom-11 tile | 50 → 64 MB (was 70) | 49 → 64 (was 69) | +58 MB (was +129) | 51 (was 57) |
| box 45 × 35 km | 51 → 67 (was 92) | 49 → 69 (was 88) | +87 (was +216) | 53 (was 66) |
| Canterbury | 50 → 219 (was 466) | 49 → 201 (was 355) | +482 (was +1 386) | 102 (was 253) |

Canterbury loads about 136 000 reaches (its 125 500 and its neighbours' edges, written only for the run finder) and
holds 2 300 runs with about a million smoothed points once drawn; the score layer on adds about 50 MB (the area's
125 500 reaches as three-point lines; the phone coloured only 55 000 of them before). The runs, their order and scores
are the same as before (compared on these three areas, desktop and phone).

| | |
|---|---|
| `RF.state.area` | the area (below), or null |
| `RF.setArea(area \| null, {fromLink})` | make it current (invalid: ignored); emits `area`; writes it into the URL as a new history entry (Back returns to the area and view before), not when it came from a link or Back / Forward (`fromLink`) |
| `RF.area.enabled` | areas can be chosen (site with tiles) |
| `RF.area.runs(area?, {params, model, rankBy, onProgress, budget})` → `Promise<Result>` | the whole runs in the area, ranked within it; rejects with `{code: "large" \| "none", message, bytes}`. `Result`: `{runs (as `find`, plus `path`: the smoothed line (computed when read from `line`, Int32Array of integer steps of 1e-5°), `lens`: reach lengths), regions (ids with reaches in the area), reaches (reaches in it), all (every reach in it: `{n, regions: [{id, start, end}], ri, tile, w, s (0-100, the area's ranking), xy (first, middle, last point, 6 integer steps per reach)}`), fallback, bounds, cut (a run reached past the budget: rare), size (points and reaches held), stats: {tiles, loaded, requests, bytes, rounds, ms}}`; up to 4 results cached while they hold under 2 million points and reaches |
| `RF.area.result(area?, opts)`, `progress(area?, opts)` | the finished result for the current model and settings, or null; the progress `{done, total, bytes}` while loading (sync, start nothing) |
| `RF.area.test(area, R)` → `(i) => bool` | whether reach i of a (partial) region is in the area (`prepare(area)` first for a catchment) |
| `RF.area.encode(area)`, `decode(text)`, `key(area)`, `label(area)`, `bbox(area)`, `contains(area, lon, lat)`, `regionIds(area)` | the URL text, back (null when invalid), a name for people ("Box 24 × 18 km", "Canterbury", "Catchment of ..."), [w, s, e, n] |
| `RF.area.held()` | `{tiles, busy, reaches}`: the tiles the area uses (the map keeps them while its runs are found) |
| `RF.area.indexOf(result, region, reach)` | the reach's position in `result.all`, or -1 |
| events | `area` (`{area}`), `area-runs` (`{key, status: "loading" \| "ok" \| "error", done, total, bytes, result, error}`) |

An area: `{kind: "box" | "view", box: [w, s, e, n]}`, `{kind: "poly", ring: [[lon, lat], ...]}` (3 to 200 corners),
`{kind: "region", region}`, `{kind: "catch", region, outlets: [reach, ...]}` (plus `name`, `geometry`, `bounds` that
the URL leaves out).

## Links

`#<page>[/<path>][?key=value&...]` (`RF.link`; values keep `:` and `,`, `&`, `=`, `#`, `+`, `%` and spaces are
escaped). The site writes the current page's params into the URL as they change (replacing the history entry: moving
the map adds no Back step), so a copied link reproduces the view; a new area (or none) adds a history entry
(`RF.link.push()`, after bringing the entry before up to date), so Back and Forward step through the areas with the
view each had. Older links (`#map`, `#top`, `#map/<region id>`) still work.

| link | |
|---|---|
| `#map?area=<area>&at=<lon>,<lat>,<zoom>` | the area and the map view (`at`: 4 decimals, zoom to 0.01); `at` alone: the view; `area` alone: fitted to the area |
| `#map/<region id>` | (older links) zoomed to the region |
| `#top?area=<area>` | Top rivers ranking the area; `#top?r=<region id>` one region, `#top?r=all` all of them |

Area texts (5 decimals, about 1 m): `box:<w>,<s>,<e>,<n>` (a drawn box), `view:<w>,<s>,<e>,<n>` (a map view),
`poly:<lon>,<lat>,<lon>,<lat>,...` (a shape, not closed), `region:<id>`, `catch:<region id>:<reach>_<reach>` (the
catchment above those reaches, in the region's reach order). Pages give their params with `RF.link.params[page] =
() => ({key: value})`; `RF.link.hash(page)` writes a page's link, `RF.link.update()` the current page's into the URL,
`RF.link.start` is the link the page opened with, and `RF.on("link", {link, page, source})` follows a pasted or edited
URL (`hashchange`) and Back / Forward (`popstate`): on the Map and Top rivers its area (or none) replaces the current
one, on the map its `at` moves the view (no `at`: fitted to the area), on Top rivers its `r` picks the region; the map
opening on a Back / Forward entry takes its view from it.

LINZ rivers (`<region>_linz.json`, `linz.py`): the map draws NZ Topo50 river lines with their LINZ names,
but not unnamed headwater lines (Strahler order 1) that drain less than 2 km², where the modelled
channels also stop. That keeps the largest region near 7 MB (2.5 MB gzipped) instead of 47 MB.
Coordinates are integer steps of `q` degrees from the previous point (`50-rivers.js` decodes them).

Publishing:

- claude.ai artifact (private to the owner until shared): https://claude.ai/artifact/EhgWyCEjHYFHAY5235CHcu.
  Publish `data/web/artifact.html` with every other file in `data/web/` (not `index.html`) as
  supporting files at the same relative paths.
- Standalone site: https://river-finder.jmcc.nz/ (hostedslop; its deploy copies the `site` branch,
  `apps/river-finder/app.conf` `REF=site`, so a push goes live at the owner's next `bin/deploy river-finder`). Deploy
  from a machine with the data: `uv run river-finder models viewer` (per-model scores), `web build`, then
  `web pages --push`. That stages `data/web_pages/` (`index.html`, data files, glyphs, the logo icons from `icons/`,
  `.nojekyll`; not the artifact files or `<region>_sat.jpg`) as a single orphan commit and force-pushes it to `site`
  (`webapp.SITE_BRANCH`), which only ever holds the latest build. The site loads the GoatCounter analytics from
  stats.jmcc.nz (`webapp.GOATCOUNTER_HEAD`): the first view and each page change, as `<host>/#<page>`; the rest of the
  hash (map view, areas) is never counted. The artifact loads none.
- Old address: https://sean-mcconnachie.github.io/river-finder/ (Settings → Pages → `gh-pages` / root) now serves
  only the redirect stub `web/redirect/index.html` (as `index.html` and `404.html`, with `.nojekyll`), which keeps the
  path, query and hash. Never push a site build to `gh-pages`. The satellite base map is Sentinel-2 cloudless 2025 (EOX, CC BY-NC-SA 4.0):
  live tiles on the site, `<region>_sat.jpg` (from `web data`) on the artifact. The topographic and
  the Aerial base maps need a LINZ Basemaps API key at build time (`--basemaps-key` or
  `$LINZ_BASEMAPS_KEY`; Basemaps keys are public by design and end up in the page). Without one both
  options are left out, because LINZ answers HTTP 400 for tiles outside its CDN cache. With no data the
  app still builds and every page shows its empty state. Run `uv run pytest -q tests/test_webapp.py` before pushing.

LINZ aerial photos (`<region>_aerial.json`, `aerial.py`, bead rf-aq6.29): the **Aerial** base map, next to
Satellite, draws the LINZ Basemaps `aerial` layer at every zoom (full coverage: LINZ fills gaps in its photos with its
own satellite imagery). River cards and the Details name the survey under the river ("Aerial photo: 0.2 m, 2024-2025,
Bay of Plenty West Rural Aerial Photos") on every host, from the data file. The artifact gets no photos: its host blocks tile servers, and pre-rendered
strips for the top rivers would be about 0.5 MB per km at 0.5 m pixels (hundreds of MB for the top runs of 19 regions),
so it shows the survey line and a "See it in LINZ Basemaps" link instead.

File format (`webdata.write_aerial`; ``aerial.region_record``):

```json
{"v": 1, "rank": "basemaps", "zoom": 16, "minZoom": 13, "step": 25.0, "attribution": "...", "licence": "CC BY 4.0",
 "surveys": [..., {"id": "bay-of-plenty_2024_0.2m", "title": "Bay of Plenty West 0.2m Rural Aerial Photos (2024-2025)",
                   "name": "Bay of Plenty West Rural Aerial Photos", "gsd": 0.2, "years": "2024-2025",
                   "start": "2024-01-26", "end": "2025-01-14", "cat": "rural", "km": 730.2}, ...],
 "s": [5, 2, 4, 4, -1, ...],
 "part": [[831, 80], [911, 60], ...],
 "stats": {"reaches": 6730, "covered": 6730, "km": 1532.6, "kmCovered": 1532.6}}
```

`s[i]`: index into `surveys` of the survey drawn on top (at `zoom`) over most of viewer reach `i` (same order as
`Region.segments`), -1 = no aerial photo over the reach. `part`: `[reach, percent]` for reaches only partly under any
photo (the rest are 100 % when `s >= 0`, 0 % when -1). `rank`: `"basemaps"` (the survey Basemaps draws on top) or `"gsd"`
(finest, then newest: the Basemaps layer list could not be read). `gsd` in metres, dates are NZ capture dates,
`cat` rural | urban | ancillary (storm and flood flights Basemaps draws), `km` the length of reaches it is the main
survey of (times their covered share). A file whose `s` length differs from the
region's reach count is from another build and is ignored. Coverage numbers per region: `docs/data-sources.md`.

Rock type (`<region>_geo.json`, `webdata.write_geology`, `uv run river-finder web data --only geology`; owner request
2026-11-29): the "Rock" block of the river details (`pages/map/48-geology.js` decodes and words it, `60-detail.js`
draws it) says what the river bed is, the nearest bedrock where the bed is loose (the valley walls) and the catchment's
share of hard rock with its three largest rock classes. It comes from the rf_lith side table `<root>/geology_rf.parquet`
(`geology features`; [`docs/geology-rf-lith.md`](../../../docs/geology-rf-lith.md)): the GNS 1:250 000 map, one unit
per reach midpoint, so the details say that small outcrops and the actual channel bed may differ. About 24 bytes per
reach (0.2-3.0 MB per region, 16 MB
nationally, 3.0 MB gzipped).

```json
{"v": 1, "n": 125863, "source": {"id": "geology", "title": "Geological Map of New Zealand 1:250 000, 4th ed. (2023)",
 "scale": 250000, "accuracy_m": 250}, "strong": 4, "cap": 500.0,
 "classes": [["U_alluvial", 1, 0, 0], ..., ["X_none", 0, 0, 0]],
 "rocks": ["gravel", "greywacke", "schist", ...], "units": ["Holocene river deposits", ...],
 "fields": [{"k": "wallD", "kind": "u16", "off": 0}, {"k": "bed", "kind": "u8", "off": 251726}, ...],
 "stats": {"reaches": 125863, "mapped": 121138, "bedrock_km": 8314.2, "cover_km": 21592.6},
 "data": "<base64>"}
```

`data` holds one plane per field, `n` values each in viewer reach order (as `Region.segments`), at `off` bytes;
255 (65535 for `wallD`) = no value (a reach not in the side table). `classes`: `[rf_lith, default strength,
consolidated, karst]` in the order of `config/geology/rf_lith.csv`; `rocks`: GNS main rocks (bed and wall), `units`:
GNS simple names (bed), each list holding only what the region uses, most frequent first. A file whose `n` differs from
the region's reach count is from another build and is ignored.

| field | meaning |
|---|---|
| `wallD` | uint16: distance from the reach midpoint to the nearest consolidated unit, m; 0 on rock, `cap` when none is within it |
| `bed`, `bedS`, `bedF` | rf_lith class at the midpoint (index into `classes`), its strength band (ISRM 1981: 1 < 5 MPa, 2 5-25, 3 25-50, 4 50-100, 5 > 100; 0 no data), bits 1 consolidated, 2 karst |
| `bedRock`, `bedUnit` | GNS main rock (index into `rocks`) and simple name (index into `units`) of that unit |
| `wall`, `wallS`, `wallRock` | class, strength band and main rock of the nearest consolidated unit within `cap` (on rock: the bed's own; `X_none` none) |
| `hardUp`, `karstUp` | catchment share on strength >= `strong` (`hard_up_s4`) and on karst units (`karst_up_rf`), % |
| `up1`, `up1f` ... `up3`, `up3f` | the three rf_lith classes with the largest catchment shares, largest first, and their shares, % |

Known no-go stretches (`<region>_nogo.json`, `webdata.write_nogo`, `uv run river-finder web data --only nogo`; rf-zmy.6):
portages and spots nobody runs, from `labels/not_runnable.toml` (`nogo.py`, [`docs/not-runnable-labels.md`](../../../docs/not-runnable-labels.md)),
placed on the viewer reaches with the known runs' placement code. The map draws them red ("Known no-go stretches",
legend "Known portage or unrunnable stretch", `pages/map/51-nogo.js`), with a ring at the spot below zoom 12.5, a card
and a detail view (feature kind `nogo`), and the river details list the ones on the river with their source
(`M.nogo.on`, `M.nogo.section`). They are not guide sections: `Region.sections`, the runs' "in the guides" status and
the other pages do not see them. Every region gets a file (an empty `r` when it has none).

```json
{"v": 1, "version": "2026-11-30",
 "r": [{"id": "riverguide:610f5d5e0c6b920d29d9389e:c6a53fb6", "river": "Teviot River", "name": "Wolfs Portage",
        "kind": "portage", "src": "riverguide", "srcName": "NZ RiverGuide (Whitewater NZ)", "summary": "...",
        "snippet": "compulsory portage", "links": [{"t": "NZ RiverGuide: Teviot River - Teviot", "u": "https://..."}],
        "spot": [-45.549486, 169.581561], "ends": null, "coords": "sourced", "method": "NZ RiverGuide marker",
        "section": "Teviot", "retrieved": "2026-11-30", "reviewed": "...", "m": [1234]}]}
```

`src`: riverguide | osm | other; `summary` is in our own words and `snippet` a few words of the source, never more;
`spot` [lat, lon] (a path's upstream end), `ends` both ends of a path or null; `coords`: sourced (the source gives the
place) | inferred (from a named feature or a distance in the guide text: the map says "Approximate place"); `m`: viewer
reach indices. A record with a reach outside the region's reach count (another build) is skipped.

## Writing a page

```js
(() => {
  "use strict";
  const RF = window.RF, { el } = RF.util;
  RF.page("top", {
    title: "Top rivers",
    mount(root) { /* once, on first visit: build DOM inside root */ },
    show(params) { /* every visit; params from RF.go("top", params) */ },
    hide() { /* leaving the page */ },
  });
})();
```

- Wrap everything in an IIFE; expose nothing globally except through `RF`.
- Prefix classes with the page id (`top-…`, `models-…`); shared components are `rf-…` (see `core/base.css`).
- Colours only from tokens (`core/tokens.css`: `--fg`, `--muted`, `--accent`, `--grade-2`…`--grade-6`,
  `--score-lo/mid/hi`, …). Light and dark both work through the tokens.
- Must work at phone width (~390 px): no horizontal page scroll, wide tables inside `.rf-tablewrap`,
  touch targets ≥ 44 px on touch screens. On phones the nav is a bottom tab bar.
- Reading pages use `<div class="rf-doc">` (centred column with safe side gutters).
- Links to sources open in a new tab: `el("a", {href, target: "_blank", rel: "noopener"}, …)`.
- `localStorage` only through `RF.store` (it may be unavailable), and only for per-browser preferences.

## The `RF` contract

Stable unless noted. Anything not listed here is internal.

### State and events

| | |
|---|---|
| `RF.state.region` | the region in focus: on the site the one under the middle of the map (zoomed in), or the last picked; on the artifact the open one (or null) |
| `RF.state.area` | the area the runs, scores and Top rivers work on (site; "Areas" above), or null |
| `RF.state.model` | current model id (from `RF.models.list()`) |
| `RF.state.runParams` | run-finder parameters in use (see `RF.runs.defaults()`) |
| `RF.state.selection` | last selected feature reference (or null) |
| `RF.setRegion(id)` → `Promise<Region>` | load and make current; emits `region` |
| `RF.setModel(id)` | emits `model` |
| `RF.setRunParams(params \| null)` | merge over defaults (null resets); emits `runs` |
| `RF.select(feature)` | emits `select` |
| `RF.on(evt, fn)` → `unsubscribe` | events: `ready`, `page`, `region` (site: a region picked in the map's picker, not on panning), `model`, `runs`, `select`, `detail-close`, `rain`, `tiles` (`{loaded \| dropped: tile}`), `area`, `area-runs`, `link` |
| `RF.go(pageId, params)` | open a page (its URL carries its params: "Links"); e.g. `RF.go("map", {select: feature})` zooms the map to it and highlights it; `{select, aerial: true}` also switches to the Aerial base map (site with a Basemaps key); `RF.go("map", {area: "fit"})` fits the map to the area, `{area: "menu"}` opens the area menu; `RF.go("models", {section: "models-rf"})` scrolls to a section of the Models page (the run finder and its ranking) |

### Data: `RF.data`

| | |
|---|---|
| `RF.data.regions()` | `[{id, title, group, bounds: [[lat0, lon0], [lat1, lon1]], segments}]` |
| `RF.data.defaultRegion()` | last-used region id, else the first |
| `RF.data.region(id)` → `Promise<Region>` | fetch once, then cached |
| `RF.data.loaded(id)` | the region if already loaded, else null |
| `RF.data.release(id)` | forget a loaded region so its memory can be freed (not the one open on the map); `region(id)` loads it again |
| `RF.data.gauges()` → `Promise<{flow, rain, sources}>` | national river-flow gauges `[site, name, lat, lon, council, operator, funder, area, years, maf, q10, q100]` and rain gauges `[agent, name, lat, lon, owner]` |
| `RF.data.scores(regionId, modelId)` → `Promise<{pct, role}>` | per-reach percentile (0-100) for a model; `role` bits 0-1: 1 trained on, 2 test river; bit 2: on a guide section |
| `RF.data.hydro(id)` → `Promise<Hydro \| null>` | hydro-affected reaches of a region (`<id>_hydro.json`, below), fetched once; null when the region has no file; never rejects |
| `RF.data.tiled` | the page loads rivers by viewport tile (site build with `tiles/`, browser with `DecompressionStream`) |
| `RF.data.tiles.{index(), info(), overview(), load(t), drop(t), get(t), loaded(), inView(box), stats(), lines(rec, key)}` | the viewport tiles (above): index (cached; `info()` sync), the decoded overview, load / unload one tile (index into the tile list), the tiles whose box meets `[[w, s], [e, n]]`, bytes / requests / ms so far, a section's or no-go stretch's lines from the index |
| `RF.data.part(id)`, `RF.data.parts()` | the partial region(s) the map's tiles filled: like a `Region` (`segments`, `sections`, `falls`, grids), with `partial: true`, `count`, `idx` (loaded reach indices) and `S.has` (1 = loaded); unloaded reaches have `d`/`u`/`r` -1 and no `c`; the feature rows are packed (`S.zq`, `S.zs`, `S.nf`: reach i's row is `zq[i * nf + k] * zs`), not `S.z` |
| `RF.data.regionOf(id)` | the whole region when loaded, else the partial one, else null (sync) |
| `RF.data.ensure(id, members)` → `Promise<Region>` | a region with these reaches loaded: their tiles (site, through the network file) or the whole region (artifact) |
| `RF.data.net(id)` → `Promise<{n, d, u, r, a, t}>` | the region's network (`tiles/<id>.net.bin.gz`) |
| `RF.data.scoresOf(R, modelId)` | sync per-model scores of a partial or loaded region (as `scores`); `scores(id, m)` returns these for a partial region instead of loading the whole one |
| `RF.data.hydroOf(H, S, members)` | `{cls, scheme, frac, note, out}`: the hydro class over most of the flagged length of a set of reaches, `frac` the flagged share of their length (0-1), `out` the class is in `H.exclude`; null when none is flagged. Top rivers and the details pill use it from `frac >= 0.5` |

Catchment area: `Region.area` is an 8-bit log code (see `areacode.py`, decoded with `Region.code`):
every land cell has an area, from 2e-5 km² (one cell) to 30 000 km².

`Region` has `id, title, description, bounds, segments` (below), `sections` (known whitewater
sections placed on reaches: `{id, river, section, grade, gnum, gmin, gmax, src, srcName, desc, putIn, takeOut,
putInDesc, takeOutDesc, coords, gauge, flow, len, time, hazards, deaths, popularity, status, links: [{t, u}], how,
dropped, gap, m: [reach]}`, see `webdata.py`), `falls`
(`[lon, lat, name, height_m | null, reach | -1, kind ("r" = rapids)]`), `runs` (reference markers),
`rec2` (NIWA REC2 main rivers), `stats`, and image fields used by the map.

Sections placed by river name keep one path down the river (`labels.one_path`):

- `dropped`: null when nothing was left out, else `{pieces, branches, km}`: how many other pieces (same-name
  stretches that do not join this one, e.g. a stream with the same name in another valley) and other branches
  (the other fork, where the branches share the name) were left out, and their length. The map shows such a
  section as "Approximate: placed by river name, 1 of N pieces kept, X km left out".
- `gap`: reach indices (often empty) of the flatter or smaller reaches between the section's pieces along that
  path. They are not part of the section (`m`), so they are not in its numbers, but they join its pieces into
  one line: the map draws them dashed, counts pieces across them and runs the profile along the whole line.

Hydro-affected reaches: `<region>_hydro.json` (`webdata.hydro_record`, from `hydro.py` and `config/hydro.toml`;
`docs/hydro.md`), optional, flagged reaches only:

```json
{"classes": ["", "diverted", "regulated", "reservoir"], "exclude": ["diverted", "reservoir"],
 "notes": {"diverted": "Hydro-diverted: most of the natural flow is taken out upstream, ...", ...},
 "schemes": [{"id": "kaimai", "name": "Kaimai hydro scheme", "operator": "Manawa Energy (formerly Trustpower)", "note": "...",
              "src": ["https://www.manawaenergy.co.nz/kaimai-power-scheme", ...]}, ...],
 "r": [[742, 1, 2, 95], [743, 1, 2, 95], ...]}
```

`r`: `[reach, class index, scheme index, share %]` sorted by reach (viewer order, as `Region.segments`); share is
the share of the natural flow behind the class (100 for reservoir reaches). `exclude`: the classes the lists leave
out of new leads (Top rivers files those runs under "Hydro-affected"). `RF.data.hydro` adds
`at: Map(reach → [class name, scheme record, share %])`.

`Region.segments` (`S`) is columnar: one entry per reach (about 250 m of channel), index = reach id.

| column | meaning |
|---|---|
| `c[i]` | line `[[lon, lat], …]`, upstream to downstream |
| `d[i]`, `u[i]` | downstream / main upstream reach index (-1 none) |
| `len` | length, m |
| `g` | gradient, m/km (smoothed) |
| `s50` | steepest 50 m, m/km |
| `a` | catchment area, km² |
| `maf` | mean annual flood, m³/s (NIWA) |
| `zt`, `zb` | elevation at top / bottom, m (NZVD2016) |
| `mel` | height-to-area (Melton ratio: relief / √area) |
| `hw` | gorge depth / valley-floor width |
| `gorge`, `head`, `ksn`, `pow`, `hard` | gorge depth m, head m, steepness index, stream power kW/m, hard bed (0/1: the rf_lith strength band of the bed unit is 4 or more, 50 MPa and more, as the Rock block; `viewer_nz.bed_strong`, rf-ek5; before, the old GNS hard-rock word list) |
| `r` | index into `S.rivers` (REC2 name), -1 unnamed |
| `reg`, `sig` | packed scores (pooled regression percentile, similarity to known runs) |
| `sta`, `gr`, `lho` | label status (0 unknown, 1 runnable, 2 not runnable), highest stated grade (null: none) and held-out flag (known_runs.toml `held_out`) from every known section, guide research included: the reaches of `Region.sections` (`viewer_nz.national_labels`) |
| `lab`, `ho` | training label and hold-out of the legacy v1 labels |
| `z[i]` | standardised features, names in `S.features` |
| `dRoad`, `dTrack`, `dFoot` | distance to road / 4WD or private road / foot track, m (when external data exist) |
| `fallsN`, `fallsH` | mapped waterfalls on the reach, tallest height m |

On the 1 m LiDAR rebuild (`docs/nz1m-finish.md`) the packed reaches carry seven more columns
(`viewer_nz.PACK_1M`). They are decoded like the others (the header lists them), so pages that do not read them
are not affected; in the retired 8 m scan's viewer data (`data/viewer_nz`) they are absent (`undefined`). Proposed for the
core owner (rf-aq6) to expose; nothing in `core/` reads them yet.

| column | meaning |
|---|---|
| `s100` | steepest 100 m, m/km (1 m long profile) |
| `stp` | bed steps of 1 m or more on the reach (1 m profile) |
| `smax` | tallest bed step, m |
| `f1m` | steps of 5 m or more (waterfall candidates) |
| `lake` | 1 = on a lake |
| `dsrc` | DEM under the reach: 0 LiDAR, 1 mixed, 2 8 m fallback, 3 lake fill |
| `ly` | end year of the LiDAR survey over the reach, null none |

`S.rivers` (names), `S.listed` (rivers named in the guides), `S.sections` (known sections).

### Live rain: `RF.rain`

Upstream rain per reach from the hourly job (`core/rain.js`; file format and reference decoder in
`src/river_finder/rainfall/live.py`, the job in `docs/live-rain.md`). The files live under `RF.config.rainBase`
(standalone site only): `index.json` and one `<region>.bin.gz` per national region, loaded on demand and
refreshed about every 15 min while the page is visible. Nothing throws into the page: a failed fetch, an index
over 12 h old, a reach count that differs from the site's (rain inputs from another national build) or a 5 m
reference area (not published) all end in an error state with a message for people.

| | |
|---|---|
| `RF.rain.enabled` | live rain is configured for this page (site build with a rain URL, a browser with `DecompressionStream`) |
| `RF.rain.region(id)` → `Promise<RainData>` | load once, then cached; rejects with `{code, message}`: `host` (artifact), `off`, `browser`, `reference`, `missing`, `mismatch`, `stale`, `network`, `format` |
| `RF.rain.state(id)` | synchronous snapshot for rendering, starts no fetch: `{status: "idle" \| "loading" \| "ok" \| "error", data, code, message}` |
| `RF.rain.at(data, reach)` | one reach: `{reach, area (km²), flags, past: {x: w}, next: {x: w}}`, `w = {mm, m3, miss, products, scale}`; `mm`/`m3` null = no value |
| `RF.rain.span(data, "past" \| "next", x)` | `{start, end}` Dates of window `x` (past windows end at `head.observed.window_end`, normally `now`, `hours_behind_now` earlier when the newest hours are not published yet; next ones start at `head.forecast.start`) |
| `RF.rain.windows` | `[1, 3, 6, 12, 24]` (hours) |
| `RF.rain.time(t, {day})`, `RF.rain.age(t)` | `"07:00 NZDT"` (weekday added when not today in NZ), `"12 min ago"` |
| `RF.rain.fmt.{mm, m3}` | `"12.3"`; `"850"`, `"3.4k"`, `"4.1M"` |
| `RF.rain.decode(bytes)` → `Promise<{head, cols}>` | the decoder (gzip or plain); `cols[k]`: typed array per reach, or the constant |
| `RF.rain.index()` → `Promise<index.json>` | the index, cached and refetched once 15 min old; rejects with `{code, message}` like `region` (the rain map reads its `overlay`) |
| `RF.rain.staleHours`, `RF.rain.base` | 12 (files older are not drawn); the base URL of the files |
| `RF.rain.use(ids)` | the regions the page shows now (the map's view): kept and refreshed while visible |

`RainData`: `{id, n, head (the file's header: generated, now, observed, forecast, products, attribution, fields),
cols, index (index.json: runs, windows, products, flags, attribution, licences), sha, generated (Date)}`. Element
`i` is the region's reach `i` (viewer order, as `Region.segments`). `m3 = mm × area_km2 × 1000`. Flags: 16 = part
of the catchment is cut off at a tile edge (the total reads low). The past windows are ECMWF short-lead hours
standing in for observed rain: model data, not gauged; say so wherever rain is shown, with the window times.
`RF.on("rain", ({region, tick}) => …)`: a region's state changed (loaded, failed, refreshed); `tick: true` comes
once a minute only so that shown ages can move on.

Rain map (rf-3kq, `pages/map/58-rainmap.js`; job side in `docs/live-rain.md`): the rain field itself, a child layer
`rain-map` of the map's Rain group, on by default within it, sharing the group's Past / Next and hours
(`M.prefs.rain`) with the river layer and with its own opacity (`M.prefs.rainMap.opacity`). National, so it also
shows on the 5 m reference areas, which have no river rain. Files next to `index.json`:

- `index.json` `overlay` (format `river-finder rain overlay v1`; `index.json` itself is `river-finder live rain
  v1.1`, still `schema` 1): `bounds` [west, south, east, north] and `corners` (TL, TR, BR, BL, lon/lat) of the
  0.1° grid's cell edges, `width` × `height` cells, `breaks_mm` (0.2, 0.5, 2, 5, 10, 25, 50, 100), `palette`, and
  `images.obs|fc["1"…"24"]`: `{file, start, end, runs, leads, missing_hours, max_mm, wet_cells, bytes, sha256}`
  (UTC hours named by their end; past windows end at `observed.window_end`, next ones start at `forecast.start`);
  null when the job has no grids.
- `rainmap_<obs|fc>_<x>h.png`: 8-bit palette PNG, one pixel per cell, rows north to south and uniform in latitude
  (not Web Mercator: place each row by its latitude); pixel value = class (0 = under 0.2 mm or no value,
  transparent; k = `breaks_mm[k-1]` ≤ mm < `breaks_mm[k]`). Raw ECMWF IFS model values: say "model rain, not radar"
  and that the past window is the model's short-range forecast wherever it is shown.

`M.rainMap`: `sync()` (redraw after a window change), `note(full)`, and the pure helpers the tests use
(`decodePng`, `mercRows`, `paintRgba`, `fromIndex` (the 12 h rule; codes `missing`, `format`, `stale`, `network`),
`entry`, `label`, `between`).

### Runs: `RF.runs`

| | |
|---|---|
| `RF.runs.defaults()` | `{q: [lo, hi] m³/s, g: [lo, hi] m/km, haMeasure, haHi, w: [flow, gradient, H/A], threshold, gate, flowScaled, minLen, maxGap, featureWeights, rankBy}` |
| `RF.runs.findMany(regions, {params?, models: Map(id → scores), rankBy?})` | `find` over several (partial) regions, with Pareto layers over all their runs (the map's view) |
| `RF.runs.find(region, {params?, model?, rankBy?})` | runs, best first (a partial region: its loaded reaches only; a reach not loaded ends a run, never bridged as a gap). `model` = result of `RF.data.scores`; `rankBy`: `"model"`, `"pareto"`, `"wsum"`, `"sig"`, `"comp"`; default `params.rankBy`, else `"model"` with a model, else `"pareto"` |
| `RF.runs.rankings` | the rankings in the order to offer them: `[{id, label, note}]` (`model`, `pareto`, `wsum`, `sig`, `comp`) |
| `RF.runs.rankOf(params, hasModel)` | the ranking in use: `params.rankBy` when set, else `"model"` when a model is chosen, else `"pareto"` |
| `RF.runs.scores(region, {params?, model?, rankBy?})` | every reach's score under a ranking (0-100, reach order; what a run's `score` is the best of): the model's percentiles, 100 × the weighted score (`wsum`; `pareto` too, which ranks whole runs), the similarity percentile, or the percentile of the feature-weighted sum; null without reaches |
| `RF.runs.reachScores(region, opts)`, `RF.runs.joined(S, members)` | `scores` without keeping the region (not memoized: for one about to be unloaded); a run's points joined, unsmoothed (`path` smooths them) |
| `RF.runs.features()` | the features `featureWeights` applies to: `[{id, label, weight}]` (default weights from `model.json`) |
| `RF.runs.measure(region, members, {params?, model?, rankBy?})` | the numbers `find` gives a run (`len`, `grad`, `s50`, `aTop`, `aBot`, `maf`, `ha`, `score`, `acc`, `falls`, …) for any set of reaches, e.g. a known section; `pieces` counts its separate pieces (totals for length and drop, so the gradient is length-weighted; area and flow at the largest piece), null if none |
| `RF.runs.pieces(S, members)` | connected pieces of a set of reaches, largest catchment first: `[{members, top, bottom, stem, len}]` |
| `RF.runs.path(S, members)` | smoothed `[[lon, lat], …]` for drawing |
| `RF.runs.upstream(S, reach)` | `Uint8Array` mask of every reach upstream of `reach` |

Ranking (`RF.state.runParams.rankBy`, set on the Models page; rf-aq6.33): pages that call `find` or `measure` without
`rankBy` follow it, so the Map and Top rivers rank and colour runs the same way. `null` (the default) keeps the old
behaviour. A run's `score` is its best reach's score under the ranking (`pareto` and `wsum`: the length-weighted
weighted score, 0-100) and `layer` its Pareto layer among the region's runs (1 = the frontier: no other run has a larger
flood flow, a steeper effective gradient and a higher height-to-area at once), whatever the ranking. `comp` uses
`featureWeights` (one weight per feature of `RF.runs.features()`, on the standardised `S.z`).

### Models: `RF.models`

`list()`, `get(id)`, `default`, `evaluations` (`models/evaluations.json`), `descriptions` (features),
`cv` (the cross-validated model zoo from `models/cv/results.json`: per recipe the mean, repeat sd and
fold sd of each AUC and recall, plus the leave-one-region-out style-matched AUC; or null),
`legacy` (pooled regression and run-finder defaults from `model.json`, or null).

Cards belong to a national build (`data`: `"8m"` or `"1m"`). The registry's `models` holds only the cards of the
build the site was made from: they have score files. From the 1 m switch on, v1-v4 are history: the registry also
has `archived` (their summaries, same fields) and `archived_evaluations` (their 8 m results), and `data` (`"1m"`).
Archived cards have no `<region>_m_<id>.txt`; a page must not offer them as map scores.

### Detail view: `RF.detail`

`RF.detail.open(feature, {opener})` shows the full-screen detail over the current page; closing it
(×, Esc, Back) leaves the page and map exactly as they were. `RF.detail.register(kind, render)` is
used by the map for each feature kind; `render(feature, {actions, close})` returns
`{title, subtitle, eyebrow, body}`.

### Feature references

Anything selectable is a plain object with `kind`, `region`, `id` and `name`:

| kind | extra fields |
|---|---|
| `run` | `members` (reach indices, upstream first), `river`, `len` km, `drop` m, `grad` m/km, `s50`, `aTop`, `aBot` km², `maf` m³/s, `ha`, `score` 0-100, `status` (`listed` / `heldout` / `candidate`), `layer` (Pareto), `acc`, `falls`, `fallsH` |
| `reach` | `seg` (reach index) |
| `section` | known guide section: `members` (reaches), `section`, `grade`, `src`, `sec` (the full record from `Region.sections`) |
| `waterfall` | `lon`, `lat`, `height`, `seg` |
| `gauge-flow`, `gauge-rain` | `lat`, `lon`, `g` (the row from `RF.data.gauges()`) |
| `rapids` | as `waterfall`, plus `grade` |
| `road`, `track`, `foot` | `lat`, `lon` (where tapped), `osm` (way id), `geometry` |

### Charts: `RF.chart`

`RF.chart.tracks({x, xLabel, xFmt, label, tracks: [{label, unit, y, color, area, height, fmt, tipFmt, markers: [{x, label}]}]})`
draws one graph of stacked tracks sharing the x axis and one crosshair (each track its own y scale;
no dual axes). `RF.chart.placeholder(title, message)`, `RF.chart.ticks(lo, hi, n)`. River detail views
(kinds `section`, `run`, `reach`) are registered by the map page and work from any page.
Shared libraries go in `LIBS` (`webapp.py`). A large library that one view needs may instead be loaded by that
page from cdnjs (exact version) when the view opens: the Models page loads Plotly gl3d 2.35.0 (1.6 MB) only for its
3D separation view and says so if it cannot load.

### Utilities: `RF.util`

`el(tag, props, ...children)`, `esc`, `icon(name)`, `fmt.{km2, flow, grad, km, dist, coord, int}`,
`copy(text)`, `copyable(text)` (value with a Copy button), `toast(msg)`, `css(token)`, `debounce`,
`toNZTM(lat, lon)`, `decodeGray(src, w, h)`, `b64bytes(text)`. `RF.dialog({title, body, actions})`,
`RF.store.get/set/remove`, `RF.config` (`target`: `"site"` or `"artifact"`, `built`, `commit`, `basemapsKey` and
`rainBase`: site only, empty on the artifact).
