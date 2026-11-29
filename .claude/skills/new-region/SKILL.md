---
name: new-region
description: Research criteria and workflow for porting river-finder to a new country or region (terrain/LiDAR, hydrography, known runs, flow and floods, rainfall, geology, dams and hydro, access and paddling law, imagery, model transfer). Use when asked to add, scope, evaluate, research or compare a new country or region, to plan a pilot area outside New Zealand, or to check what data a region needs; it points to the per-axis and per-country reports in docs/new-region/.
---

# New region playbook

River-finder was built for New Zealand. Every data source, CRS, threshold and label rule in the code assumes
NZ. This skill is the checklist for taking it anywhere else. The research behind it is in `docs/new-region/`:

- `docs/new-region/README.md`: index, the axis × country matrix, go/no-go gates, the owner's open questions.
- `docs/new-region/NN-<axis>.md`: one report per axis (what the pipeline needs, NZ lessons, evaluation
  criteria, global fallbacks, pilot findings, gotchas, open questions, sources).
- `docs/new-region/countries/<country>/NN-<axis>.md`: one standalone file per axis and country, and a
  `README.md` overview per country. `new-zealand/` is the reference; `australia/`, `germany/`, `czechia/`
  were the first pilots (2026-11-29).

The ten axes: `01-terrain`, `02-hydrography`, `03-known-runs`, `04-flow-floods`, `05-rainfall`,
`06-geology-channel`, `07-barriers-hydro`, `08-access-law`, `09-imagery-basemaps`, `10-model-transfer`.

## Ground rules

1. **Research before code.** No data job, reader or model change for a country until all ten axes have a
   country file and the owner has answered the questions that gate it (README "Open questions"). The owner
   asked for this on 2026-11-29.
2. **Mark how each fact was checked.** Use the tags the reports use: `[V]` verified by a direct probe,
   `[S]`/SEARCH confirmed by a search summary only, DOC read in documentation or a client library, `[U]`
   UNVERIFIED (prior knowledge, with the reason). Never upgrade a tag without a probe.
3. **Licences gate everything.** Record the exact licence name, version, link and attribution text for every
   source, read from the provider's own licence text (portals and catalogues disagree). The published site
   ships its data files to every browser, so:
   - non-commercial (NC) inputs make the site NC (NZ already is, through NIWA's REC2 and flood statistics);
   - share-alike (CC BY-SA, ODbL) inputs bind the published derived files (OSM-derived per-reach classes are
     ODbL; FABDEM, FathomDEM, EOX 2018+ are NC-SA);
   - WDPA, GRDC, EFAS real time and most guidebook databases cannot go into the site's files without
     permission. The owner decides the licence posture (README question list).
4. **Leads only, and a legal mask.** Outside NZ paddling can be banned, seasonal, gauge-bound or permit-only.
   A river missing from the guides because it is closed looks "unexplored" to the model. Every country needs
   per-reach legal statuses (`open` only with a dated check, `not_checked` by default, `closed` excluded from
   new leads like the hydro exclude) and a country-specific disclaimer (`08-access-law.md` §3.4-3.5).
   NZ's blanket "no responsibility for injury or death" does not hold in Germany or Czechia.
5. **Agents never contact anyone.** Permission requests to guide owners, agencies and data providers are the
   owner's (`03-known-runs.md` §3.6 has the template).
6. **Network and secrets.** This environment only reaches the hosts on its allowlist (NZ hosts in 2026-11).
   Never widen it yourself: propose the exact hosts through the environment approval flow, with the evidence.
   Keys go through the environment's credential flow, never into files, commits or pages.
7. **Sequential heavy work.** Builds, data jobs and anything that commits run one at a time. Web-only research
   agents may run in parallel (owner decision 2026-11-29). Never run a national job without the owner's
   go-ahead (`nz1m tile` on all tiles took ~26 h for NZ).
8. **NZ must not change by accident.** Every generalisation (CRS, parsers, readers) must leave NZ outputs
   identical; check with the NZ tests and a before/after diff of one tile.

## Workflow

### Phase 0: scope (with the owner)

Ask, before any research:

- Which country, and which first pilot area inside it (one basin or Land/state with known runs and good data)?
- Licence posture: may the site stay non-commercial everywhere? Is share-alike acceptable on published files?
- Positive class: grade floor (NZ: 2+), and whether dam-release, artificial, touring (ZW) and legally closed
  runs count as positives.
- Train a country model, pool with NZ, or only score the NZ model there (needs ~30-40 test rivers)?
- Will the owner ask guide owners and agencies for permission?
- Hosts to allow for research and later for the jobs.

### Phase 1: research each axis

For a country with no files yet, run one research agent per axis (brief template below), each writing
`docs/new-region/countries/<country>/NN-<axis>.md`, then one agent per country for its `README.md`. Update the
matrix in `docs/new-region/README.md`. For a country with files, read its `README.md` first.

### Phase 2: verification pass

Allow the hosts each country file lists, then probe every `[U]` and `[S]` fact that a decision depends on:
licence texts, endpoints (capabilities, one tile with an Origin header, one STAC item), resolutions, coverage,
attribution. Re-tag what was checked. The pilot files of 2026-11-29 are mostly `[U]`/`[S]`: the session could
only reach NZ hosts and ran out of web searches.

### Phase 3: go/no-go per axis

Use each axis report's §3 checklist. The gates that decide a country (details and thresholds in the reports):

| Axis | Must have before a country goes live | Red flags that stop the port |
|---|---|---|
| 01 terrain | Bare-earth DTM; ≥ 80 % of guide-section km and ≥ 70 % of upland reach km under ≤ 2 m LiDAR for tier 1; heights to ≤ 1 cm; survey polygons with dates; a ≤ 30 m bare-earth fallback | DSM only; dm/integer heights; no survey dates; NC/SA terrain licence unless the owner accepts it |
| 02 hydrography | A reference network with topology, flow direction and catchment areas, independent of our DEM, covering every foreign catchment upstream; names in UTF-8; lakes and coastline | Cartographic lines only; network built from the DEM we route on; login-only downloads; mixed datums |
| 03 known runs | A label source whose licence or written permission covers training, map display and publishing; ≥ 40 rivers to test (≥ 100 to train); put-ins for ≥ 70 % of sections; convertible grades; legal-status flag per section | ToS forbid harvesting (American Whitewater); aggregator licence chains; closed or release-only runs unflagged |
| 04 flow and floods | A flood index for ≥ 95 % of reaches ≥ 2 km² (national product or our own regression on ≥ 300 gauges with ≥ 10 peak maxima); known definition (mean vs median, peaks vs daily means); median ratio to gauged 0.8-1.25 | Global models as the only source below ~500 km²; daily means for small catchments; no-redistribution licences |
| 05 rainfall | Hourly totals, observed ≤ 2 h behind now (or a model proxy), forecast every ≤ 6 h usable ≤ 9 h after base; ≤ 0.1° grid; anonymous access from GitHub runners; a licence for derived per-reach sums | Paid or registered-user feeds; NC/SA/indemnity terms; login tokens; short-notice format changes |
| 06 geology and channel | Downloadable vector lithology at ≤ 1:250k in the uplands, ≥ 95 % coverage, rock types (not only ages), cover vs bedrock; mapped to the shared `rf_lith` classes | WMS or view-only terms; age-only legends; > 10 % undifferentiated in the uplands |
| 07 dams and hydro | Dam/weir inventory to ±100 m (structures > 2 m), a hydro plant register with positions and type (diversion vs at-weir), reservoir outlines, a licence for derived per-reach classes, the 10-20 largest schemes hand-checked | Plant positions at postcode level; inter-basin tunnels unmapped; unclear licences (AMBER) |
| 08 access and law | Paddling law, who restricts it and where the rules are published; total bans; seasonal/gauge/permit rules; protected areas with a redistributable licence; liability regime and legal-notice duties | Rules only as PDFs; non-redistributable data (WDPA); rules in court; bans in remote steep terrain |
| 09 imagery | Aerial or satellite tiles a free public static page may show (written licence), EPSG:3857, CORS, no secret key, limits that fit a public site, exact attribution | Secret keys or billing accounts; no CORS; conflicting licence statements; OSM editing mirrors |
| 10 model transfer | Positive class fixed; ≥ 30 test rivers in ≥ 10 sub-basins and ≥ 3 regions; a checked flood statistic; feature tier declared and NZ retrained on the same tier; sub-basin folds; a local flood-only baseline; hydro flags; an area-of-applicability (AOA) map | Model does not beat the local flood-only baseline; > 50 % of labelled reaches outside the AOA; positives from < 5 sub-basins; adversarial AUC > 0.95 |

Model acceptance gates (`10-model-transfer.md` §3.6): a zero-shot country map is published only masked to the
AOA, labelled experimental, and with size-matched AUC ≥ local baseline + 0.10; a country card needs ≥ 100
training rivers (or pooling), ≥ 30 test rivers and a paddler audit of the top 50; claiming "new runs" needs
audit precision on ≥ 50 candidates.

### Phase 4: generalise the NZ code (before any country data goes in)

Known NZ assumptions (from the reports; check the line numbers before editing):

Now in the country profile (`config/country.toml`, `country.py`, rf-hyg.13): working CRS, vertical-datum label, national WGS84 boxes (`research._lonlat`, Overture read, gauge box) and sea / tidal heights; NZ source adapters raise `CountryError` under another CRS.

| Area | NZ assumption | Axis |
|---|---|---|
| CRS and datum | EPSG:2193 hard-coded ~103 times in ~25 modules; NZVD2016 thresholds; the 8 m DEM used as the land mask | 01 |
| Water and lakes | `water_flags` and lake rules tuned to LINZ's mm-precision, hydro-flattened LiDAR | 01 |
| Routing | fill-only (no breaching): road embankments and weirs dam flow | 01 |
| Reference network | REC2 is load-bearing beyond validation: edge inflows, drainable edge cells, tile selection, stitch fallback, truncation flag (`nz.py`, `nz1m.py`, `nz1mmerge.py`) | 02 |
| Sea | sea and tidal height thresholds (Lake Eyre at −15 m, German land below sea level) | 02 |
| Names | `norm_river` drops non-ASCII (`Úpa` → `pa`); English/Māori kind and fork words only | 02, 03 |
| Labels | `research._lonlat` accepts NZ coordinates only; `parse_grade` reads "WW III" as no grade and "WW III-IV" as 4.0; NZ region lists | 03 |
| Flood | NIWA/H&C mean annual flood and its join; bankfull width 4.0 × MAF^0.5 | 04, 06 |
| Rain grids | regular lat/lon grids only; projected radar and ALADIN grids, GRIB1 and HDF5 not readable | 05 |
| Geology | GNS classes and the hard-rock word list (misses ~2,560 resistant units, counts every sandstone soft; feeds `hard_up`) → shared `rf_lith` classes with `strength`, `consolidated`, `karst` | 06 |
| Hydro | hand-built `config/hydro.toml` (24 schemes) → automatic plant-weir pairing reusing `hydro.classify`, validated on NZ first | 07 |
| Access | any "denied" access becomes a private road; conditional and "allowed" rules ignored; Overture segments carry no OSM tags | 08 |
| Imagery | one national tile source with a site key; per-source bounds and CORS checks needed elsewhere | 09 |
| Model | silent fills (no LiDAR sections = wide open; missing rock age = 1 Ma; unknown class = other); percentiles relative to NZ; sea-outlet folds (one fold per Elbe/Danube/Murray-Darling) | 10 |

### Phase 5: pilot area end to end

One tile or one basin: fetch, convert, route, reaches, joins, compare with the reference network (02) and
aerial imagery (09), place the known runs with a placement audit (03), flood index check at gauges (04),
hydro classes against a hand list (07), legal statuses (08). Only then a country-wide plan with storage and
run-time estimates.

### Phase 6: model and site

Zero-shot at feature tier T2 (terrain + harmonised geology) with an AOA map, then pooled or fine-tuned with
local labels (`10-model-transfer.md`). Site: per-country credits and licences in `core/credits.js`, legal
statuses and disclaimer, hosting size. Storage for the served site was ~1.45 kB per km² plus ~0.56 kB per km of
road/track/trail in NZ (the roads layer dominates in central Europe; GitHub Pages caps a site at 1 GB).
Raw 1 m LiDAR inputs are ~1.6 MB per km² (~0.57 TB for Germany, ~0.13 TB for Czechia).

## Research brief template (one agent per axis and country)

Give each research agent: the context (what river-finder is and what the axis feeds), the NZ files to read
first (listed in each axis report's §2), the country, the dataset record fields (name, provider, URL, coverage,
resolution/scale, CRS and datum, format and access, exact licence and attribution, cost/registration/limits,
dates, quirks), the tagging rule (`[V]`/`[S]`/DOC/`[U]`), the output path
`docs/new-region/countries/<country>/NN-<axis>.md` with the sections of the existing country files, and the
rules: write only that file; no git, no `bd`, no pipeline runs, no downloads over 50 MB; no credentials; contact
no one; final reply of at most 350 words (path, key findings, gotchas, open questions). Copy the structure of
an existing country file rather than inventing one.

## Status

- 2026-11-29: ten axis reports and country files for New Zealand (reference), Australia, Germany and Czechia
  (beads epic `rf-hyg`). Pilot facts mostly `[U]`/`[S]`; verification pass pending allowed hosts.
