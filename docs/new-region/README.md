# New region playbook: research index

What it takes to run river-finder outside New Zealand, axis by axis and country by country. Written on
2026-11-29 (beads epic `rf-hyg`) before any implementation, at the owner's request: every axis was researched
first, from what the NZ pipeline actually consumes and the lessons NZ taught. The workflow for agents is the
project skill [`.claude/skills/new-region/SKILL.md`](../../.claude/skills/new-region/SKILL.md).

## Layout

| Path | Content |
|---|---|
| `NN-<axis>.md` | One report per axis: §1 what river-finder needs (fields, types, resolution, with code references), §2 NZ baseline and lessons, §3 evaluation criteria (must-have, nice-to-have, red flags), §4 global and continental fallbacks, §5 pilot countries, §6 gotchas, §7 open questions, §8 sources |
| `countries/<country>/NN-<axis>.md` | The same axis for one country, standalone: recommended sources, dataset table, gaps, gotchas, questions, sources |
| `countries/<country>/README.md` | One-page overview per country: verdict, axis table, regional differences, blockers, code changes, first pilot, licence posture, questions, hosts to allow |

Axes: [01 terrain](01-terrain.md) · [02 hydrography](02-hydrography.md) · [03 known runs](03-known-runs.md) ·
[04 flow and floods](04-flow-floods.md) · [05 rainfall](05-rainfall.md) · [06 geology and channel form](06-geology-channel.md) ·
[07 dams, weirs and hydro](07-barriers-hydro.md) · [08 access, land and paddling law](08-access-law.md) ·
[09 imagery and basemaps](09-imagery-basemaps.md) · [10 model transfer](10-model-transfer.md)

Countries: [New Zealand (reference)](countries/new-zealand/README.md) · [Australia](countries/australia/README.md) ·
[Germany](countries/germany/README.md) · [Czechia](countries/czechia/README.md)

## How far this is verified

The research session could reach only the NZ hosts on this environment's network allowlist (plus a few public
S3 buckets: Copernicus, Geoscience Australia, EOX, Overture, AMBER), and the web-search budget shared by the
agents ran out early. So:

- the NZ baseline, the requirements and the criteria (§1-3 of each report) are checked against the code and
  live NZ data;
- most pilot-country facts (licences, endpoints, resolutions, coverage, counts) come from search summaries,
  documentation, client-library source or prior knowledge. Each is tagged: `[V]` probed directly, `[S]`/SEARCH
  search summary, DOC documentation or package source, `[U]` UNVERIFIED with the reason;
- every country README lists the hosts a verification pass needs (§9).

Do not build on a `[U]` fact. The first step for any pilot is the verification pass.

## Readiness matrix

Readiness per each axis report's §3: **Ready** = must-haves met; **Gaps** = workable with a fallback, a lower tier
or open licence checks; **Blocker** = a must-have fails until someone acts outside the pipeline; **Unknown** = too
little verified. Verification: V = recommended sources read directly, P = partly, U = unverified.

| Axis | New Zealand | Australia | Germany | Czechia |
|---|---|---|---|---|
| 01 terrain | In use: LINZ 1 m LiDAR (88 % of river km), 8 m fallback | Gaps · P (ELVIS orders; DEM-H 30 m on S3) | **Ready for Bayern** · V (CC BY 4.0, 1 cm, flight dates; water rules to recalibrate) | Gaps · U (DMR 5G points, 2009-2013) |
| 02 hydrography | In use: REC2 (load-bearing), LINZ lines | Gaps · U (Geofabric V3, lineage check) | Workable for Bayern · V (Basis-DLM CC BY 4.0, catchment register) | Gaps · P (DIBAVOD; OSM is a DIBAVOD import) |
| 03 known runs | In use: RiverGuide + guides (195 rivers) | **Blocker** · U (PaddleNSW permission; WikiRiver licence) | Gaps · V (Rivermap CC BY-SA: 140 sections, 96 rivers) | **Blocker** · P (Rivermap ~66 sections; raft.cz permission) |
| 04 flow and floods | In use: H&C MAF per reach (CC BY-NC) | Gaps · P (own regression; RFFE check) | Gaps · V (MHQ per gauge in BY; live pages private use) | Unknown · P (ČHMÚ Q_N paid?) |
| 05 rainfall | In use: ECMWF IFS proxy, hourly job | Ready · P (IFS proxy; BoM radar paid) | **Ready** · V (RADOLAN RW +25-28 min; ICON native grid from 2026-12-01) | Gaps · P (merge1h, ALADIN 1 km, CC BY) |
| 06 geology and channel | In use: GNS 1:250k (hard-rock list needs fixing) | Gaps · U (GA 1:1M + state maps) | **Ready** · V (GÜK250 97 % to rf_lith; dGK25 CC BY) | Unknown · U (ČGS 1:50k licence) |
| 07 dams and hydro | In use: hand config, 24 schemes | Gaps · P (hand config + OSM) | Gaps · V (MaStR 4,228 BY units, 709 diversions; LfU weirs) | Gaps · P (VÚV TGM + ERÚ + OSM) |
| 08 access and law | In use: OSM access; rivers broadly open | Unknown · U (water-supply no-go zones) | **Blocker** for leads · V (Bayern rule table from the DKV list) | Gaps · U (NP rules in PDFs) |
| 09 imagery | In use: LINZ Basemaps (site key) | Gaps · P (NSW, Qld; EOX fallback) | **Ready for Bayern** · V (WMTS, CORS, dates) | Gaps · P (ČÚZK ortho tiles, 0.125 m) |
| 10 model transfer | Card v5 (AUC 0.971 on 49 test rivers) | Gaps · U (T2, pooled NZ + AU) | Gaps (pooled DE + CZ) · V; Blocker Germany-only | Gaps · U (pooled DE + CZ only) |

Verdicts (details in each country README):

- **Australia**: portable at tier T2 (30 m DEM-H plus harmonised geology), not publishable yet. Blockers: labels,
  access law (no-entry water-supply areas in the model's favourite terrain), no per-reach flood index in a skewed,
  intermittent climate. Pilot: NSW northern escarpment or Tasmania.
- **Germany** (verified for Bayern on 2026-11-29): terrain, imagery, rainfall and geology are ready for a Bayern
  pilot; labels are workable (Rivermap's CC BY-SA extract: 70 Bavarian sections on 52 rivers, 96 rivers nationally,
  enough for a pooled Germany + Czechia model); flow needs our own regression (Bayern publishes MHQ per gauge);
  access law stays the blocker for publishing leads, with a hand-built Bayern rule table as the path. Pilot: Bayern.
- **Czechia**: the easiest port on paper (national LiDAR, DIBAVOD, ČHMÚ CC BY, one ortho cache; ~8 h build), least
  verified. Blockers: labels, the flood index, the ČGS geology licence. Pilot: Šumava, as the test country of a
  pooled Germany + Czechia model.

## Cross-cutting findings

1. **Flood size carries the NZ model.** Mean annual flood alone gets AUC 0.905-0.938 on the held-out rivers
   (depending on the evaluation; see the NZ README §7) against 0.971 for card v5. None of the pilots has an open
   per-reach flood product, so each needs its own regression at gauges with NZ's lessons (join, refill, gauged
   envelope cap), and the statistic must match (mean vs median annual flood, instantaneous peaks vs daily means).
2. **Labels are the blocker everywhere.** No pilot has a source whose licence covers training, map display and a
   published label file. Rivermap's section database is the only openly licensed source for Germany and Czechia
   (CC BY-SA 4.0 / ODbL extracts, API key on request); American Whitewater's terms forbid harvesting. Permission
   requests are the owner's (agents contact no one). Count rivers, not reaches: ~30 test rivers in ≥ 10 sub-basins,
   ≥ 100 rivers for a country model.
3. **A legal mask is mandatory outside NZ.** Closed rivers are left out of guides and look unexplored to the model.
   Default every reach to `not_checked`, exclude `closed` and `no_go` from new leads, and rewrite the disclaimer per
   country: a blanket "no liability for injury" is void in German standard terms and under the Czech Civil Code.
4. **Licence posture is the owner's call.** The NZ site is already non-commercial (NIWA data). Share-alike reaches
   the published files through Rivermap labels and every OSM-derived per-reach class (ODbL). WDPA, GRDC, EFAS real
   time and guide databases cannot go into the site's files without permission.
5. **No pilot streams data like NZ.** Australia orders zips through ELVIS, Germany has 16 Länder portals, Czechia
   ships point clouds: each needs a download-and-convert stage (~1.6 MB per km² at 1 m; 0.13-0.57 TB per country).
6. **The NZ code must be generalised first**: the CRS (EPSG:2193 ~103 times in ~25 modules), sea and tidal
   thresholds, REC2's roles in tiling and merging, name normalisation (drops non-ASCII), grade parsing ("WW III"),
   NZ-only coordinate checks, the access rule, silent fills, NZ-wide percentiles and sea-outlet folds. The skill's
   Phase 4 table lists them.
7. **Hydro must be automated in Europe.** Germany's MaStR tags diversion plants; AMBER (178,996 German barriers)
   and OSM headraces give the weirs. Pair plants with weirs using `hydro.classify`, and validate the method on NZ's
   hand config first. Bypass reaches below weirs are often the known runs.
8. **Transfer the model at tier T2** (terrain plus harmonised geology: the proposed 15 `rf_lith` classes tied to
   GLiM and CGI), with an area-of-applicability mask, sub-basin folds and a local flood-only baseline. The 1 m
   section features added only +0.0065 in NZ and depend on each survey's water processing.
9. **Fix NZ while preparing**: the hard-rock word list misses ~2,560 resistant units and counts every sandstone
   soft (it feeds `hard_up`, card v5's 4th most important input); 54 % of guide reaches sit on mapped gravel, so a
   nearest-bedrock feature is needed; NZ has no labelled not-runnable reaches, so precision is unknown; 26 of 339
   NZ guide sections mention permission, fees or closures.

## Owner decisions

| Date | Decision |
|---|---|
| 2026-11-29 | Research every axis before implementation; findings saved per axis and per country |
| 2026-11-29 | Verification pass with this environment's network temporarily unrestricted, then back to the limited NZ allowlist |
| 2026-11-29 | First pilot: **Germany, Bayern** |
| 2026-11-29 | Licence posture: **non-commercial, share-alike allowed** (share-alike data in separate published files with the required credit) |
| 2026-11-29 | **Generalise the NZ-only code and make the NZ fixes now** (rf-hyg.13, rf-hyg.14), with NZ outputs unchanged by the generalisation and a NZ retrain for the fixes |
| 2026-11-29 | **Australia and Czechia deferred** (no verification pass for now); the Germany pilot is **Bayern only** |
| 2026-11-29 | Known runs for Germany: check RiverApp and every other German source against Rivermap before labels are built |
| 2026-11-29 | DWD's ICON on the native grid from 2026-12-01: read it with **ecCodes** (Apache-2.0) |
| 2026-11-29 | **Live gauge values are not republished** (LfU Bayern's live pages are private use only): the site links to the official gauge pages instead |

## Open questions for the owner (cross-country)

The decisions that gate the next step. Country-specific lists are in each country README §8.

| # | Question | Default suggested by the reports |
|---|---|---|
| 1 | Verification pass: allow the hosts in a country README §9 (and a fresh search budget), one country at a time? | Yes, one country at a time |
| 2 | Licence posture: stay non-commercial everywhere? Accept share-alike published files (Rivermap labels CC BY-SA; OSM-derived classes ODbL)? | Non-commercial; separate share-alike files with credit |
| 3 | Will you request permissions (Rivermap API key; PaddleNSW, WikiRiver; DKV; raft.cz; ČHMÚ; ČGS; AMBER; imagery terms in NSW, Tasmania, Bayern, ČÚZK)? | Owner asks; links only until an answer |
| 4 | Positive class: WW II+ only? Dam-release runs, touring (ZW / WW I) and legally closed runs? | WW II+ natural flow; releases tagged and held out; touring out; closures a flag, never negatives |
| 5 | Closed and no-go rivers on the map: grey and excluded from new leads, or hidden? | Grey, excluded from leads, own "Closed" list; unknown = `not_checked` |
| 6 | Model strategy: zero-shot NZ + AOA first, then pooled (NZ + AU; DE + CZ) or one card per country? | Zero-shot as a check; pooled with leave-one-country-out |
| 7 | Flood index: own regression at gauges, or official values where they exist? Mean or median annual flood? | Own regression, official values to validate; report both statistics |
| 8 | Terrain gaps: score reaches on a flagged global DEM, or LiDAR reaches only? Uplands only? | Tier T2 everywhere, T3 inside checked LiDAR blocks |
| 9 | Which country first, and which pilot area? | No report ranks the countries. Pilots suggested per country: Bayern (or the Black Forest), Šumava, NSW northern escarpment or Tasmania |
| 10 | Fix and generalise NZ first (CRS, parsers, names, hard-rock list and shared classes with a NZ retrain, access rule, not-runnable labels)? | Yes, before any country data goes in |
| 11 | Legal: Impressum for Germany, a lawyer's review, translated disclaimers and rule texts? | Decide before any launch in the EU |
| 12 | Can you find local paddlers to name 1-3 unlisted runs per country (held-out discovery tests) and to audit the top 50 candidates? | Needed before claiming new runs |
| 13 | Storage and hosting: 0.1-0.6 TB raw data per country; a site over GitHub Pages' 1 GB needs other hosting | Decide per country |

## Proposed next steps

1. Owner answers the questions above (at least 1-3, 9, 10).
2. Verification pass for the first country (its README §9 hosts), re-tagging the facts its decisions depend on.
3. NZ prerequisites: configurable CRS and datum, Unicode names, European grade parsing, coordinate checks per
   country, REC2 roles behind an interface, then the NZ fixes (geology classes, access rule) with a NZ regression
   check and retrain.
4. One pilot basin end to end (skill Phase 5) before any country-wide run.
