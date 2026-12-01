# Project Instructions for AI Agents

This file provides instructions and context for AI coding agents working on this project.

<!-- BEGIN BEADS INTEGRATION v:1 profile:minimal hash:46cd31e7 -->
## Beads Issue Tracker

This project uses **bd (beads)** for issue tracking. Run `bd prime` to see full workflow context and commands.

### Quick Reference

```bash
bd ready              # Find available work
bd show <id>          # View issue details
bd update <id> --claim  # Claim work
bd close <id>         # Complete work
```

### Rules

- Use `bd` for ALL task tracking — do NOT use TodoWrite, TaskCreate, or markdown TODO lists
- Run `bd prime` for detailed command reference and session close protocol
- Use `bd remember` for persistent knowledge — do NOT use MEMORY.md files

**Architecture in one line:** issues live in a local Dolt DB; sync uses `refs/dolt/data` on your git remote; `.beads/issues.jsonl` is a passive export. See https://github.com/gastownhall/beads/blob/main/docs/core-concepts/sync-concepts.md for details and anti-patterns.

## Agent Context Profiles

The managed Beads block is task-tracking guidance, not permission to override repository, user, or orchestrator instructions.

- **Conservative (default)**: Use `bd` for task tracking. Do not run git commits, git pushes, or Dolt remote sync unless explicitly asked. At handoff, report changed files, validation, and suggested next commands.
- **Minimal**: Keep tool instruction files as pointers to `bd prime`; use the same conservative git policy unless active instructions say otherwise.
- **Team-maintainer**: Only when the repository explicitly opts in, agents may close beads, run quality gates, commit, and push as part of session close. A current "do not commit" or "do not push" instruction still wins.

## Session Completion

This protocol applies when ending a Beads implementation workflow. It is subordinate to explicit user, repository, and orchestrator instructions.

1. **File issues for remaining work** - Create beads for anything that needs follow-up
2. **Run quality gates** (if code changed) - Tests, linters, builds
3. **Update issue status** - Close finished work, update in-progress items
4. **Handle git/sync by active profile**:
   ```bash
   # Conservative/minimal/default: report status and proposed commands; wait for approval.
   git status

   # Team-maintainer opt-in only, unless current instructions forbid it:
   git pull --rebase
   bd dolt push
   git push
   git status
   ```
5. **Hand off** - Summarize changes, validation, issue status, and any blocked sync/commit/push step

**Critical rules:**
- Explicit user or orchestrator instructions override this Beads block.
- Do not commit or push without clear authority from the active profile or the current user request.
- If a required sync or push is blocked, stop and report the exact command and error.
<!-- END BEADS INTEGRATION -->


## Beads in an ephemeral cloud container

The Dolt database (`.beads/embeddeddolt/`) is NOT committed. `.beads/issues.jsonl` is the
committed snapshot of issues (auto-exported by the hook). `.beads/memories.jsonl` holds
the `bd remember` memories. In a fresh clone:

```bash
npm install -g @beads/bd
bd init --prefix rf --non-interactive   # skip if .beads/embeddeddolt exists
bd import .beads/issues.jsonl && bd import .beads/memories.jsonl
```

After `bd remember`: `bd export --include-memories | grep '"_type":"memory"' > .beads/memories.jsonl`.

## Project overview

river-finder finds unexplored whitewater in NZ. It uses terrain (LINZ 1 m LiDAR DEMs, the 8 m DEM where there is
no LiDAR), rainfall and geology over the whole country. It started from three reference regions (Kaimai Range,
Karangahake Gorge, Tutamoe/Waima plateau); their 5 m per-region pipeline and the 8 m national scan were retired in
rf-ek5 / rf-ek5.1 / rf-ek5.2 (what went and what moved: `docs/nz1m-finish.md` "Retired"; code before: commit 1e071bf^).

- Plan: `docs/PLAN.md` · data: `docs/data-sources.md` · algorithms: `docs/flow-routing-algorithms.md`
- Region definitions: `regions/*.toml` (bbox in WGS84, processing in EPSG:2193 NZTM)
- Known runnability labels (status, grade, extent): `labels/known_runs.toml` (`labels.py`)
- National data root: `config/national.toml` (`nz_dir()`; `data/nz1m` since the 1 m switch on 2026-11-28; `data/nz` holds the retired 8 m scan, kept only as input
  layers and the section audit's reference; `$RIVER_FINDER_NZ` overrides)
- `data/` is gitignored, so a fresh clone has no data (the national root is ~19 GB). The site (branch `site`, served at
  https://river-finder.jmcc.nz; `gh-pages` is only a redirect stub) and the hourly live rain (branches `rain-inputs` and `rain`, run by GitHub Actions) keep working without it. Rebuilding the
  root needs `nz fetch`, the 378 1 m tiles (~26 h: only with the user's go-ahead), the lake table, `nz1m merge` and
  `nz1m finish` (docs/nz1m-tile-job.md, docs/nz1m-merge.md, docs/nz1m-finish.md)
- Country profile: `config/country.toml` (`country.py`; New Zealand by default; `$RIVER_FINDER_COUNTRY` points at
  another profile file for one process, set before the process starts). It holds the working CRS (`country.crs()`,
  EPSG:2193), its name, the vertical datum (NZVD2016), the named national WGS84 boxes (`land`, `points`, `broad`) and
  the sea / tidal heights (`[sea]`: 10 m, 1 m). Generic code takes the CRS from it; adapters of NZ sources (LINZ,
  nz-elevation, NIWA REC2 and floods, GNS, Stats NZ councils) keep `NZTM = "EPSG:2193"` as their source CRS and call
  `country.require_crs` / `require_nz`, so a non-NZ profile fails there with `CountryError`

## Build & Test

```bash
uv sync                                   # install (Python 3.12+)
uv run pytest -q                          # unit tests (synthetic DEMs + pysheds cross-check)
uv run ruff check src tests               # lint
uv run river-finder nz fetch|score|viewer|export  # national layers (REC2, floods, GNS geology, councils), nz score, viewer
                                          # data, GIS export (VRTs + .qml + GeoPackage) in the national root (steps of nz1m finish)
uv run river-finder external fetch|attach   # OSM waterfalls/roads/tracks per reach via Overture S3 (~10 min)
uv run river-finder hydro check|attach      # hydro-diverted/regulated/reservoir reaches from config/hydro.toml -> <root>/hydro.pkl
                                          # (~30 s; ml audit and web data --only hydro use it; docs/hydro.md)
uv run river-finder lidar fetch|coverage   # 1 m LiDAR coverage from the nz-elevation STAC: survey footprints, per-reach and
                                          # catchment share, survey + year, gaps, summary -> data/analysis/lidar/ (~7 min; docs/lidar-coverage.md)
uv run river-finder lidar bench stream|speed|route|tiling|seam|lakes  # 1 m pipeline benchmark pieces (lidarpipe.py,
                                          # lidarbench.py; stream peaks ~11 GB) -> data/analysis/lidar-bench/ (docs/lidar-pipeline.md;
                                          # compare/profiles/report retired in rf-ek5.2)
uv run river-finder nz1m plan|tile <qid...>|check  # 1 m rebuild per 32 km tile (rf-lxa.6): 1 m -> 2 m, sea/lakes, fallback, route,
                                          # reaches, 2 m + 1 m extraction -> data/nz1m/tiles/<qid>/ (~6 min, < 8 GB, ~50 MB per tile;
                                          # docs/nz1m-tile-job.md). 378 land tiles, ~26 h national: never run all without the user's go-ahead
uv run river-finder nz1m lakes survey <qid|x0,y0,x1,y1...>|build; nz1m merge [qid...] [--out DIR]  # rf-lxa.5: national lake
                                          # table (one level/outlet per lake, re-run list) and merge (stitch, lakes as nodes, network areas)
                                          # -> data/nz1m/lakes.gpkg, network.parquet, reaches.parquet, merge.json (~5 min; docs/nz1m-merge.md)
uv run river-finder nz1m finish [--steps ...]; nz1m status; nz1m switch [--back]  # after the 1 m merge: joins (LINZ
                                          # names, geology, survey), nz score, models table, viewer, external, hydro, lidar,
                                          # rf_lith geology, ml table + CV + cards v5 and v6 (v6 = site default), scores, web data,
                                          # rain inputs, GIS, section audit -> data/nz1m (~3-4 h, < 8 GB,
                                          # resumable; docs/nz1m-finish.md)
uv run river-finder nz1m outlets          # dry run of the REC2 border-exit check (rf-lxa.15)
uv run river-finder web data|tiles|build|serve|pages  # web app (Map, Top rivers, Models, Info) -> data/web/; tiles: zoom-11
                                          # viewport tiles + overview + index (webtiles.py; build re-cuts them when stale)
# Deploy: LINZ_BASEMAPS_KEY=<key> uv run river-finder web build (the public Basemaps key: read basemapsKey from the
# deployed site-branch index.html; never commit it; without it the LINZ basemaps vanish), then web pages --push
uv run river-finder ml table|explore|cv|page|audit  # ML: features, grouped repeated 5-fold OOF + LORO, ML page (~10 min);
                                          # audit: top unlisted runs of a model -> models/audits/
uv run river-finder models train --kind gbm --recipe gbm_terrain --name v3  # LightGBM registry card (+ v3.lgb.txt);
                                          # live card: v6 (recipe gbm_xsec_geo2), v5 (gbm_xsec) still selectable
uv run river-finder nogo build              # known not-runnable stretches (guide portage/no-go records, grade signal) placed on
                                          # the network -> labels/not_runnable.toml + <root>/nogo; precision metrics in models evaluate;
                                          # red map layer (web data --only nogo; docs/not-runnable-labels.md)
uv run river-finder geology lookup|features|experiment  # cross-country lithology classes rf_lith (config/geology/): unit
                                          # lookup audit, per-reach side table <root>/geology_rf.parquet (~5 min; v6 reads it),
                                          # recipe experiment (~35 min) (docs/geology-rf-lith.md)
uv run river-finder rain weights --grid gsmap|ecmwf|all; rain status  # rainfall: 0.1° cell -> local-catchment weights -> <root>/rain/ (~4 min; config/rainfall.toml)
uv run river-finder rain ecmwf [--run latest|YYYYMMDDHH] [--obs] [--fc] [--reader openmeteo-s3|ecmwf-s3]  # ECMWF IFS hourly rain:
                                          # observed proxy to now (each hour from the newest run, leads 1-18) + next 24 h -> <root>/rain/obs|fc_ecmwf.npz + .json (~1 min, ~35 MB)
uv run river-finder rain gauges [--days N] [--council wcrc ecan tdc] [--sites-only] [--discover]  # rain gauges
                                          # (Hilltop: WCRC, TDC; ECan Open Data Portal): hourly totals, quality states, ECMWF cell and
                                          # region per active gauge -> <root>/rain/gauges/gauges_hourly.npz + .json (docs/rain-gauges.md)
uv run river-finder rain scale [--days 30] [--now YYYYMMDDHH] [--force] [--no-fetch]  # gauge scale factors per region: ECMWF
                                          # at the gauge cells (incremental store; readers openmeteo-s3, ecmwf-s3, then the
                                          # openmeteo-archive series for older hours), copies of one station counted once, ratio of sums
                                          # with guard rails -> <root>/rain/scaling/factors_ecmwf.json + .history.jsonl; re-scales the
                                          # buffers ([scaling] apply; publish = false until rf-t26.14; docs/rainfall-scaling.md)
uv run river-finder rain totals [--windows 1 2 ..] [--raw]  # upstream mm + m3 per reach and window (past/next x h) down the
                                          # network, missing-hour/product/scale flags -> <root>/rain/totals.npz + .json (~10 s; rainfall/upstream.py)
uv run river-finder rain inputs --out DIR; rain publish --out DIR  # live rain (docs/live-rain.md): the hourly job's inputs (~35 MB,
                                          # branch rain-inputs; refresh after a national rebuild) and per-region rain files + index.json
                                          # (branch rain, force-pushed hourly by .github/workflows/rain.yml; format in rainfall/live.py;
                                          # started hourly at :07 UTC by the Cloudflare Worker .github/rain-trigger/; rain.yml has no schedule)
```

Web app: `src/river_finder/web/` (contract and ownership in `web/README.md`; page briefs in
`docs/ui/`). Edit only the page folder you own; `core/` changes go through the core owner.

The 1 m tile job (`nz1m tile`) peaks at ~7.5 GB: never run another heavy job (`lidar bench stream`, the `nz1m
finish` steps; `cv` takes 6-8 GB) while it runs, or the OOM killer takes it. It resumes where it stopped.

Outputs go to the national root `data/nz1m/` (gitignored): `tiles/<qid>/`, `network.parquet`, `reaches.parquet`,
`viewer_nz/` (region data files, viewport tiles, ML page), `rain/`, `gis/` (`nz export`). The web app (`web build` ->
`data/web/`) reads the region data files `nz viewer` writes.
Code: `src/river_finder/`. `routing.py` holds the graph algorithms (Priority-Flood, D8, flat
resolution, Kahn accumulation), `lidarpipe.py` / `nz1m.py` the 1 m tile job (channel network and reach metrics),
`nz1mmerge.py` the national merge, `scoring.py` the run finder, signature, composite and regression, and
`national.py` the national layers (REC2, floods, GNS geology, councils). `ml.py` holds the CV evaluation (catchment folds, model zoo, metrics), `reachtype.py`
the Montgomery & Buffington reach types used for style-matched AUC (spec: `docs/MB1997_reach_classification_spec.pdf`),
`mlpage.py` the ML page (`<root>/viewer_nz/ml.html`) built from `models/cv-1m/*.json`. The 1 m LiDAR rebuild: `lidarpipe.py` (reader, lean router,
lakes, seams, profiles), `xsec1m.py` (1 m sections) and `lidarspec.py` (the one-pass field list, stores and reach ids;
`docs/lidar-extraction-spec.md`). A 32 km tile runs in about 6 min on a 4-core, 15 GB machine.

## Conventions & Patterns

- All rasters are processed in EPSG:2193. Elevations use NZVD2016.
- Route flow on DEMs only, never DSMs.
- Downloaded data goes in `data/` (gitignored). Never commit rasters.
