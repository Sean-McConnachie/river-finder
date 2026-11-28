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

```bash
uv sync
uv run river-finder run kaimai karangahake tutamoe   # ~20 min: fetch, route, validate, reaches, export, score
uv run river-finder nz viewer            # region data files -> data/viewer_nz/ (the reference areas only, without a national scan)
uv run river-finder web build            # the web app (Map, Top rivers, Models, Info) -> data/web/
uv run river-finder web serve            # http://localhost:8000/
```

The web app ([`src/river_finder/web/`](src/river_finder/web/README.md)) is the main interface, published at
https://sean-mcconnachie.github.io/river-finder/. It replaced the single-file Leaflet viewers, which were removed
on 2026-11-27 (rf-aq6.18, see `docs/PLAN.md`).

Whole country (8 m national scan, about 4 hours, 12 GB of memory):

```bash
uv run river-finder nz fetch     # national rivers, floods, geology, boundaries -> data/nz/
uv run river-finder nz tiles     # 115 tiles of 64 km: route, reach segments
uv run river-finder nz score     # pooled model; runs and candidates per river-guide region
uv run river-finder nz export    # data/nz/gis/: GeoPackage (runs, reaches, regions) + VRT rasters for QGIS
uv run river-finder nz viewer    # data/viewer_nz/: region files for the web app (~30 min)
uv run river-finder models import|split|train|evaluate|viewer   # versioned models (models/*.json; viewer: per-model score files), see PLAN
uv run river-finder external fetch|attach   # OSM waterfalls, rapids, roads, tracks per reach (Overture Maps)
uv run river-finder ml table|explore|cv|page|audit   # ML evaluation (grouped CV + LORO), the ML page, top-runs audit
```

Each region's GIS export is in `data/<region>/gis/`. Drag the `.tif` files and the `.gpkg` into
QGIS; `area_km2.qml` styles the heat map automatically.

## Task tracking

Work is tracked with [beads](https://github.com/gastownhall/beads) (`bd`):

```bash
npm install -g @beads/bd   # once per machine
bd ready                   # what can be worked on now
bd list --all              # everything
bd memories                # persistent project knowledge
```

`.beads/issues.jsonl` is committed as a readable snapshot of the issue database.
