# river-finder

Finds unexplored whitewater in New Zealand from terrain, rainfall and geology.

The approach: learn the "signature" of regions that already hold great creeks (Kaimai Range,
Karangahake Gorge, Tutamoe/Waima plateau), then score every reach on flow, gradient and
height-to-area, and find runs that are not in the guides.

- Plan: [`docs/PLAN.md`](docs/PLAN.md)
- Data sources: [`docs/data-sources.md`](docs/data-sources.md)
- Flow-routing algorithms: [`docs/flow-routing-algorithms.md`](docs/flow-routing-algorithms.md)
- Reach types for style-matched evaluation: [`docs/MB1997_reach_classification_spec.pdf`](docs/MB1997_reach_classification_spec.pdf)
- Reference regions: [`regions/`](regions/)

## Safety and disclaimer

**Leads only, not safety advice.** River Finder suggests rivers to look into. It does not say that any river is safe,
runnable or open to the public. Judging whether a river can be paddled safely needs expert whitewater knowledge and
judgement: scout, check flows and the forecast on the day, expect hazards the data cannot show (strainers, sieves,
undercuts, waterfalls, rockfall, flood changes), get permission for access and paddle with experienced people. The
data and models contain errors.

River Finder is provided free, as is, with no warranty of any kind. You use it entirely at your own risk. River
Finder, its authors and its data providers take no responsibility and accept no liability for any injury, death,
loss or damage arising from the use of the site, the code or the data.

## Data and licences

River Finder is built from open data; each source keeps its own licence, and the site's Info page gives the credit
each one asks for ([`docs/data-sources.md`](docs/data-sources.md#licences), checked 2026-11-28). In short: LINZ
elevation, Basemaps, imagery and river names (CC BY 4.0; the 8 m DEM by Geographx), NIWA REC2 and flood
statistics (CC BY-NC 4.0, **non-commercial**), NIWA large catchments and Stats NZ regional councils (CC BY 4.0), GNS
Science geology (CC BY 4.0), ECMWF open data via Open-Meteo (CC BY 4.0), EOX Sentinel-2 cloudless (CC BY-NC-SA 4.0),
OpenStreetMap via Overture Maps (ODbL), the Electricity Authority hydro reports (CC BY 4.0) and the NZ RiverGuide
(CC BY-SA 3.0 NZ: `labels/guide_research.json` is shared under the same licence). The NIWA CliFlo rain-station list
has no stated reuse licence (© NIWA). Because of the non-commercial licences, River Finder and its derived data are
for non-commercial use only.

## Quick start

The national data root is the 1 m LiDAR rebuild, `data/nz1m` (`config/national.toml`). With its viewer data in place:

```bash
uv sync
uv run river-finder web build            # the web app (Map, Top rivers, Models, Info) -> data/web/
uv run river-finder web serve            # http://localhost:8000/
```

The web app ([`src/river_finder/web/`](src/river_finder/web/README.md)) is the main interface, published at
https://river-finder.jmcc.nz/ (the old GitHub Pages address redirects there). It replaced the single-file Leaflet viewers, which were removed
on 2026-11-27 (rf-aq6.18, see `docs/PLAN.md`).

Whole country (the 1 m LiDAR rebuild in 32 km tiles; [`docs/nz1m-tile-job.md`](docs/nz1m-tile-job.md),
[`docs/nz1m-merge.md`](docs/nz1m-merge.md), [`docs/nz1m-finish.md`](docs/nz1m-finish.md)):

```bash
uv run river-finder nz fetch     # national rivers, floods, geology, boundaries -> the national root
uv run river-finder nz1m plan    # the 378 land tiles of 32 km
uv run river-finder nz1m tile <qid...>   # the tile job: 1 m -> 2 m, lakes, route, reaches, sections (~6 min a tile)
uv run river-finder nz1m lakes survey|build; uv run river-finder nz1m merge   # national lakes, the merged network
uv run river-finder nz1m finish  # joins, nz score, rf_lith geology, viewer, external, hydro, ML, cards, scores,
                                 # web data, rain inputs, GIS export, section audit (~3-4 h, < 8 GB, resumable)
uv run river-finder models import|split|train|evaluate|viewer   # versioned models (models/*.json; viewer: per-model score files), see PLAN
uv run river-finder external fetch|attach   # OSM waterfalls, rapids, roads, tracks per reach (Overture Maps)
uv run river-finder ml table|explore|cv|page|audit   # ML evaluation (grouped CV + LORO), the ML page, top-runs audit
```

The GIS export is in `data/nz1m/gis/` (`nz export`, the finish's `export` step): open the `.vrt` files and
`river_finder_nz.gpkg` in QGIS; `area_code.qml` styles the area code. The per-region 5 m pipeline (`river-finder run`)
and the 8 m national scan (`nz tiles`) were retired in rf-ek5 (`docs/nz1m-finish.md`, "Retired").

## Task tracking

Work is tracked with [beads](https://github.com/gastownhall/beads) (`bd`):

```bash
npm install -g @beads/bd   # once per machine
bd ready                   # what can be worked on now
bd list --all              # everything
bd memories                # persistent project knowledge
```

`.beads/issues.jsonl` is committed as a readable snapshot of the issue database.
