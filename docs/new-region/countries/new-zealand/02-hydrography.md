# New Zealand: hydrography and reference river networks (axis 02)

The reference case: what river-finder actually uses in NZ, which fields it reads, how it fetches them, and what
went wrong. Use it as the template for a new country. Main axis report: [`../../02-hydrography.md`](../../02-hydrography.md).

Checked 2026-11-29. **[V]** = service metadata probed today; **[R]** = taken from this repository (code or docs);
**[U]** = UNVERIFIED (not checked today).

## Recommended sources (what NZ uses, and why)

| Role | Source | Why this one |
|---|---|---|
| Reference network: validation, tile-edge inflows and outlets, stitch fallback, truncation check, primary names | **NIWA REC2 v5 (June 2019)** + **NZ River Names REC2 (2021)** | The only national network with topology (`HydroID` → `NextDownID`), cumulative and local catchment areas, a headwater flag, up and down coordinates, and names joinable by `nzsegment`. Public FeatureServer, no key. Built on a 30 m DEM, so it is independent of the LiDAR we route on. |
| Cartographic river lines, second name source, map layer | **LINZ NZ River Name Lines (Pilot), LDS 103632** | Topo50 (1:50,000) centrelines with names (`name`, `macronated`), river sections, and feature types (river / canal / drain). The median offset from the 1 m LiDAR channel is 9-10 m. |
| Large basins (model tests) | **NIWA NZ Large Catchments** (90 sea-draining basins) | Named, CC BY 4.0. |
| Lakes | **derived from the LiDAR** (holes and flattened water), not a reference layer | Gives one water level per lake in the DEM's own datum and one outlet; the LINZ lake polygons are not needed. |
| Sea mask | **8 m contour DEM no-data** + surveyed flat water below 10 m outside the 8 m land | The 8 m DEM has no data over the sea; the LiDAR surveys also flatten coastal water. |

## Dataset table

| Dataset | Provider | URL | Coverage | Scale / resolution | Attributes (what river-finder reads) | Access | Licence + attribution | Dates | Tag |
|---|---|---|---|---|---|---|---|---|---|
| **REC2 v5** (`REC2_Layers/FeatureServer/0`, "River Lines") | NIWA, now Earth Sciences NZ | https://services3.arcgis.com/fp1tibNcN9mbExhG/ArcGIS/rest/services/REC2_Layers/FeatureServer/0 | NZ mainland; **593,517 reaches** | network from a 30 m DEM; median 13 m from the 1 m reach midpoints | read: `nzsegment`, `HydroID`, `NextDownID`, `CUM_AREA` (m²), `CATAREA` (m²), `StreamOrde`, `upElev`, `downElev`, `segslpmean`, `Headwater`, `upcoordX/Y`, `downcoordX/Y`, `LENGTHDOWN` (`national.py:44-45`). Also present: `Hydseq`, `FROM_NODE`, `TO_NODE`, `FLOWDIR`, `sinuosity`, `reachtype`, `headw_dist`, `nzreach_re` [V] | ArcGIS REST query, `maxRecordCount` 2000; fetched by object id in parallel, ~15 min for all national layers (`national.py:207-245`) | **CC BY-NC 4.0**; credit "REC2 © NIWA 2019 (now Earth Sciences New Zealand)"; item `accessInformation` "NIWA 2019" [V] | REC2 v5 June 2019; service last edit 2022-11-02 [V] | [V] |
| **NZ River Names REC2** (table) | NIWA | https://services3.arcgis.com/fp1tibNcN9mbExhG/ArcGIS/rest/services/NZ_River_Names_REC2_V1/FeatureServer/0 | all REC2 reaches with a name | — | `nzsegment`, `rivname` (`RivName` in the query) | REST, 500 ids per query (`rec2.py:43-48`) | **CC BY-NC 4.0**, "NIWA 2021" [V] | 2021 | [V] |
| **NZ River Name Lines (Pilot)**, LDS 103632 | LINZ (Toitū Te Whenua) | https://data.linz.govt.nz/layer/103632-nz-river-name-lines-pilot/ | mainland NZ; **774,739 lines** | Topo50 1:50,000 | `id`, `river_section_id`, `feat_type` (`river_cl`, `canal_cl`, `drain_cl`), `name_ascii`, `macronated`, `name` [V]; read: `river_section_id`, `feat_type`, `name`, `macronated` (`linz.py:83-88`) | LDS WFS 2.0, GeoJSON, EPSG:2193, pages of 5,000; **LDS API key** in `$LINZ_LDS_KEY`, sent as `Authorization: key ...` (`linz.py:49-80`) | **CC BY 4.0**; "Sourced from the LINZ Data Service and licensed for reuse under CC BY 4.0" | names from Topo50 map text as of **Dec 2018**, "an approximation, not official"; last published 2025-09-30 [V] | [V] |
| NZ River Name Polygons (Pilot), LDS 103631 | LINZ | https://data.linz.govt.nz/layer/103631 | 5,644 polygons | 1:50k | same fields as 103632 | LDS | CC BY 4.0 | 2025-09-30 | [V], not used |
| NZ River Centrelines (Topo, 1:50k), LDS 50327 | LINZ | https://data.linz.govt.nz/layer/50327 | 711,574 lines; mainland, Chathams, offshore islands | 1:50k | `t50_fid` only (data dictionary `river_cl`) | LDS | CC BY 4.0 | updated 2026-09-30 | [V], not used (103632 is built from it) |
| NZ River Polygons (Topo, 1:50k), LDS 50328 | LINZ | https://data.linz.govt.nz/layer/50328 | 4,845 polygons (wide rivers) | 1:50k | `t50_fid` | LDS | CC BY 4.0 | 2026-09-30 | [V], not used |
| NZ Canal Centrelines (Topo, 1:50k), LDS 50250 | LINZ | https://data.linz.govt.nz/layer/50250 | 359 lines | 1:50k | names | LDS | CC BY 4.0 | 2026-09-30 | [V]; canals come via 103632 `canal_cl` |
| NZ Lake Polygons (Topo, 1:50k), LDS 50293 | LINZ | https://data.linz.govt.nz/layer/50293 | 61,440 lakes | 1:50k | `elevation`, `perennial`, `lake_use`, `name`, `macronated`, `grp_name` | LDS, also ArcGIS Online | CC BY 4.0 | 2026-09-30 | [V], not used |
| NZ Coastlines (Topo, 1:50k), LDS 50258; Coastlines and Islands Polygons, LDS 51153 | LINZ | https://data.linz.govt.nz/layer/50258 · /layer/51153 | 103 lines; 9,057 polygons | 1:50k, **mean high water** | `elevation`; names | LDS | CC BY 4.0 | 2026-09-30 | [V], not used |
| NZ Place Names (NZGB), LDS 51681 | LINZ / NZ Geographic Board | https://data.linz.govt.nz/layer/51681 ; https://gazetteer.linz.govt.nz | 54,752 names, official and unofficial | points | `name`, `status`, `feat_type`, **`maori_name`**, `nzgb_ref`, `region` | LDS | CC BY 4.0 | 2026-11-18 | [V], not used |
| **NZ Large Catchments** | NIWA | https://services3.arcgis.com/fp1tibNcN9mbExhG/ArcGIS/rest/services/NZ_Large_Catchments/FeatureServer/0 | 90 sea-draining basins | — | name of the main river | REST | **CC BY 4.0** "© NIWA" [V] | — | [V] |
| REC1 flood statistics (Henderson & Collins) | NIWA | `NZ_Flood_Statistics_Henderson_Collins_V2_REC1_Layer_WFL1` | 580,293 REC1 reaches | — | MAF, Q10, Q100 per `nzreach` | REST | CC BY-NC 4.0 | 2016 / 2018 | [R] flow axis; listed because the join key is a network id |
| OSM via Overture (`base/water`) | OSM contributors / Overture | s3://overturemaps-us-west-2/release/2026-10-21.0/ | NZ | — | waterfalls (2,095, mostly a LINZ Topo50 import), rapids | anonymous S3 | ODbL 1.0 | release 2026-10-21.0 | [R] known-features axis |

## How each role is used in the code

| Role | What happens | Code |
|---|---|---|
| Fetch | REC2 + names → `data/nz/rec2.gpkg` (593,517 reaches, EPSG:2193). Area fields m² → km² | `national.py:236-245`, `rec2.py:54-66` |
| Land tiles | A tile is processed if a REC2 reach ends in its core | `nz.py:113`, `nz1m.py:123-143` |
| Inflows at tile edges | Where a REC2 reach enters the box: area = `CUM_AREA` − `CATAREA` × inside share, placed 160 m inside | `nz.py:147-185`, `nz1m.py:1317` |
| Outlets at tile edges | The box edge drains only within ~96 m of where a REC2 reach leaves the box (12 cells of 8 m; 48 cells on the 2 m grid) | `nz.py:188-220`, `nz1m.py:1303` |
| Validation (5 m reference areas; now retired) | At 100 m (or 30 % of the length) above each REC2 outlet: strict max area within 32 m; tolerant radius 32-256 m until half the REC2 area is found; reaches whose REC2 upstream is complete in the box; named rivers at least 500 m inland | `validate.py:46-149`, `rec2.py:78-115` |
| Validation (national 1 m) | REC2 matched along the network: lines within clip(20√A, 100, 400) m of the reach midpoint, REC2's area at the projection within 1/3-3x, scored by distance and log ratio; a match off the path of the reach below is replaced | `nz1mmerge.py:991-1066` |
| Names | `river_rec2`: REC2 reach within 150 m, area 0.6-1.6x. `river_linz`: the LINZ name within 30 m of more than half of the 25 m points. `river` = REC2, else LINZ | `nz1mmerge.py:63`, `nz1mjoin.py:29-30,93-131,231` |
| Stitch fallback | REC2 path walked 10 km downstream through lakes to find the receiving tile's reach; 8 m relink | `nz1mmerge.py:387`, `relink.py:51-170` |
| Truncation | `truncated` only where the missing area is over 10 % and REC2's area at the reach is under 90 % of ours | `nz1mmerge.py:874`; `docs/nz1m-merge.md` step 5 |
| Map lines | LINZ river and canal lines; drains dropped; unnamed order-1 lines under 2 km² dropped; named lines merged per name; simplified by 4 / 8 m; quantised to 1e-5° | `linz.py:233-292` |
| Lakes | LiDAR holes filled at the rim's water level; records joined across tiles (polygons within 20 m, levels within 0.10 m); one outlet per lake; levels below 1 m are tidal (sea) | `nz1mlakes.py`, `nz1m.py:75,750-904` |
| Sea | Surveyed flat water outside the 8 m DEM's land and below 10 m becomes no data | `nz1m.py:74,331` |
| Name matching for guides | `norm_river`: lower case, macrons folded, non-letters dropped, kind and fork words dropped, aliases | `models.py:70-101` |

## Results that set expectations

| Measure | Value | Source |
|---|---|---|
| 1 m network vs REC2, reaches of 5 km² or more (x12y16, not truncated) | 83.1 % within 10 %, 86.6 % tolerant; the 8 m scan 75.7 % / 79.9 % | `docs/nz1m-merge.md:169-177` |
| Median distance, reach midpoint to the matched REC2 line | 13 m | `docs/nz1m-merge.md:179` |
| LiDAR channel to the LINZ lines | median 9 m; ~100 m on large braided rivers | `docs/lidar-pipeline.md:158-161` |
| Reaches named (x12y16, 21,149 reaches of 0.5 km² or more) | 8,321 by REC2; 1,261 more by LINZ only; REC2 and LINZ agree on 86 % where both name a reach | `docs/nz1m-finish.md:142-144` |
| Big rivers vs REC2 (national 1 m) | Waikato at the sea 14,524 km² vs 14,473; Whanganui 7,133 vs 7,131; median ratio along each 1.00 | `docs/nz1m-merge.md:268-274` |

## Gotchas (NZ)

1. **REC2 limits the score.** It is a 30 m network; the 90 % target "looks out of reach against REC2 itself"
   (`docs/nz1m-merge.md:287`).
2. **Plateau divides.** On the Mamaku ignimbrite plateau REC2 disagrees with both DEMs; check against drains and
   aerial photos instead (`docs/nz1m-merge.md:196-202`).
3. **Confluence snaps** picked the bigger river; replaced by matching along the network (`docs/PLAN.md:148`).
4. **Braided beds.** LINZ draws the bed centre, the LiDAR D8 path the lowest braid (~100 m apart). REC2 inflows
   crossed the Canterbury plains (the Rakaia into the Selwyn), so areas now come from network accumulation
   (`docs/nz1m-merge.md:253-261`).
5. **Do not burn LINZ lines**: it moves channels off the real 1 m channel (`docs/lidar-pipeline.md:32-34`).
6. **Mouths on dune flats** are ambiguous (the Waipoua 700 m off): measure named rivers at least 500 m inland
   (`validate.py:105`).
7. **Tidal lakes**: Te Waihora at 0.5 m is sea; 193 of 838 lakes in the national table are tidal
   (`docs/nz1m-merge.md:237`).
8. **Names**: names recur (Wairoa); guide spellings differ (`RIVER_ALIASES`: Routeburn / Route Burn, Hangatuha /
   Stony); REC2's name for the Jacobs (Makawhio) stops 2.5 km above the SH6 take-out (`models.py:72-81`). LINZ name
   extents come from map text of 2018 and are not official [V].
9. **Macrons**: LINZ has `name` (with macrons) and `name_ascii`; `norm_river` folds ā ē ī ō ū (`models.py:83-88`).
   The NZGB gazetteer has `maori_name` [V].
10. **Drains** are in the LINZ lines (`drain_cl`) and are dropped (`linz.py:41`).
11. **No topology in the LINZ lines**: Strahler order is computed by a breadth-first walk from the outlet with the
    largest area (`linz.py:103-151`).
12. **Hydro lakes at tile edges** drained out of the nearest edge until outlets were limited to REC2 crossings
    (`docs/PLAN.md:301-302`).
13. **Licence**: REC2 (CC BY-NC) makes the site non-commercial (`credits.js:113-115`).
14. **Keys and hosts**: the LDS key is per user, never written to disk (memory `lds-key`); Geofabrik and Overpass were
    unreachable from the container, so OSM came via Overture (`docs/data-sources.md:106`).
15. **Provider churn**: NIWA and GNS merged into Earth Sciences NZ on 2025-07-01; URLs may move
    (`docs/data-sources.md:3-5`).
16. **No foreign inflows**: NZ is an island. Every new country with land borders lacks this simplification.

## Coverage gaps and fallbacks

- REC2 has no perennial flag and no canal class [V]; LINZ has both (lake `perennial`, `canal_cl`, `drain_cl`).
- REC2 covers the mainland and Stewart Island; Chathams and offshore islands are outside the scan.
- Where REC2 and LiDAR disagree on flats, there is no third national reference; OSM in NZ is partly a LINZ import.

## Open questions

- Retire `validate.py` (reference areas) in favour of `rec2_nzsegment` agreement only? (`docs/nz1m-merge.md:288-289`)
- A user decision on the REC2 agreement target (`docs/nz1m-merge.md:287-288`).
- Use the LINZ lake polygons (with `elevation`) as a check of the LiDAR lake levels? Not done so far.

## Sources (accessed 2026-11-29)

- REC2 layer and item info (probed): https://services3.arcgis.com/fp1tibNcN9mbExhG/ArcGIS/rest/services/REC2_Layers/FeatureServer/0?f=json ; `/FeatureServer/info/iteminfo?f=json`
- NZ River Names REC2 item info (probed): https://services3.arcgis.com/fp1tibNcN9mbExhG/ArcGIS/rest/services/NZ_River_Names_REC2_V1/FeatureServer/info/iteminfo?f=json
- NZ Large Catchments item info (probed): https://services3.arcgis.com/fp1tibNcN9mbExhG/ArcGIS/rest/services/NZ_Large_Catchments/FeatureServer/info/iteminfo?f=json
- LINZ LDS layer API (probed): https://data.linz.govt.nz/services/api/v1.x/layers/103632/ (and 103631, 50327, 50328, 50250, 50293, 50258, 51153, 51681)
- LINZ Topo50 data dictionary: https://docs.topo.linz.govt.nz/data-dictionary/ (not accessed)
- REC2 information page: https://niwa.co.nz/freshwater/river-environment-classification-2 (not accessed; may move to Earth Sciences NZ)
- Repository: `docs/data-sources.md`, `docs/PLAN.md`, `docs/nz1m-merge.md`, `docs/nz1m-finish.md`, `docs/lidar-pipeline.md`, `src/river_finder/` (modules cited above), `src/river_finder/web/core/credits.js`
