# 02 Hydrography and reference river networks

Axis 02 of the new-region playbook: official and global river networks, catchments, lakes, coastlines and names,
and what river-finder does with them. It starts from what New Zealand needed and gives a checklist that works for any
country, then findings for the three pilot countries. Researched 2026-11-29. Nothing here is implemented.

Country files (each one stands alone):
[New Zealand](countries/new-zealand/02-hydrography.md) (the reference) ·
[Australia](countries/australia/02-hydrography.md) · [Germany](countries/germany/02-hydrography.md) ·
[Czechia](countries/czechia/02-hydrography.md).

## How far this was verified (read first)

This session could reach very few hosts. The allowlist holds the NZ services (services3.arcgis.com, data.linz.govt.nz,
the Overture S3 bucket) but none of the pilot countries' portals. HydroSHEDS, BoM, GA, data.gov.au, BKG, ČÚZK, DIBAVOD,
Copernicus, EEA, GeoNames and Geofabrik all failed to resolve or were reset, and WebFetch could not open them either.
Web search worked for about 20 queries. Then the search budget, which all agents in this run share, ran out.

Each fact carries one of these tags:

| Tag | Meaning |
|---|---|
| **[V]** | Verified on 2026-11-29: service metadata probed directly (REC2 and LINZ LDS JSON) or data read (Overture GeoParquet samples). |
| **[S]** | Confirmed on 2026-11-29 by a search-engine summary of the provider's own page or paper. The page itself was not opened. |
| **[U]** | **UNVERIFIED**: prior knowledge (to mid-2026), not checked. The reason is always the same: the host is outside this session's network allowlist and the web-search budget was used up. |

Before anything is implemented, the [U] items need a check. That needs a session whose allowlist holds the hosts in §7 Q10.

---

## 1. What river-finder needs from this axis

In NZ the reference network was more than a validation target: the tiling **depends on it**. Inflows at tile edges,
the edge cells that may act as outlets, the choice of land tiles, the stitch fallback across tiles, the truncation
check, and the names all come from REC2. A new country needs a dataset, or a set of datasets, for each of these
roles. If a role has no source, it needs a replacement in the code.

| # | Role | Field(s) the code reads | Type, unit | Minimum / preferred | Why | NZ code |
|---|---|---|---|---|---|---|
| R1 | Catchment-area validation | segment id, downstream id, **cumulative upstream area**, line geometry, headwater flag | int, int, float m² or km², polyline, bool | min: topology and area for every segment of 1 km² or more, from a DEM of 90 m or finer. Preferred: a 30 m (or finer) DEM-derived network, independent of our DEM | The headline check is ±10 % on reaches over 5 km²; a reach is only compared when its whole upstream catchment lies in the box | `validate.py:61` (`validate`), `:46` (`snap_tolerant`), `rec2.py:78` (`upstream_complete`, Headwater flag at `:109-114`), `nz1mmerge.py:991` (`rec2_match`) |
| R2 | Inflows at tile edges | up and down coordinates, cumulative area, **local (own) catchment area** | float m, float km² | min: cumulative and local area per segment, and the downstream end | Rivers that enter a tile from outside get their upstream area as a point inflow (the Waikato at Hamilton: 8,633 km², not 1,755) | `nz.py:147` (`inflow_points`), `nz1m.py:1317` |
| R3 | Outlets on the tile edge | segments that leave the box (up end inside, down end outside) | geometry | same as R2 | The box edge is an outlet only within ~100 m of a reference river leaving it, so lakes and flats that touch the edge still drain to their real exit | `nz.py:188` (`border_outlets`), `nz1m.py:1303` |
| R4 | Land-tile selection | downstream coordinates of every segment | float m | a full national network | A tile is processed only if a reference reach ends in its core | `nz.py:113`, `nz1m.py:123-143` |
| R5 | Stitch fallback across tiles and lakes | downstream graph through lakes, cumulative area | graph | topology through lakes, not broken at lake shores | Relinks outlets where two tiles route a river differently (lakes, flat valleys, braided beds) | `relink.py:51-170` (`RelinkParams`, `Rec2Graph`), `nz1mmerge.py:387` (`stitch_rec2_path`) |
| R6 | Truncation check | reference area at the reach (`rec2_area_at_km2`) | float km² | as R1 | `truncated` is set only where the missing area is over 10 % **and** the reference says the area is not there | `nz1mmerge.py:874` (`truncation`), `docs/nz1m-merge.md` step 5 |
| R7 | Primary river names on the network | name per segment, joined by distance and area ratio | UTF-8 string | names on most rivers of 10 km² or more | `river` is the REC2 name, else LINZ; used for labels, guide placement, hydro joins | `nz1mmerge.py:63,1066` (150 m, area 0.6-1.6x), `nz1mjoin.py:231` |
| R8 | Cartographic lines and second name source | name, ASCII name, name with diacritics, section id, feature type (river / canal / drain) | string, int, enum | 1:50,000 or finer, median offset of 30 m or less from the channel | Names where the network has none, and the river-lines layer on the map | `linz.py:38-42,83-88`, `nz1mjoin.py:29-30,93` |
| R9 | Name normalisation for matching guide names | a list of generic words ("river", "stream", ...) and fork words; aliases | regex, dict | per-language lists | Guide names must meet network names (`Routeburn` = REC2 `Route Burn`) | `models.py:70-101` (`_KIND`, `RIVER_ALIASES`, `_plain`, `norm_river`) |
| R10 | Lakes as single network nodes | polygon, water level, outlet | polygon, float m | NZ derives lakes from LiDAR. A reference lake layer is a check, plus levels where the DEM has holes | One level and one outlet per lake; levels below 1 m count as tidal (sea) | `nz1mlakes.py` (module doc), `nz1m.py:75` (`TIDAL_MAX_M`) |
| R11 | Sea mask (coastline) | land polygon, or DEM no-data that already is the sea | polygon, raster | mean high water at 1:50,000 or finer | The sea is the outlet. NZ uses the 8 m DEM, which has no data over the sea, plus surveyed flat water below 10 m | `nz1m.py:74,331` (`SEA_MAX_Z`, `_mask_sea`) |
| R12 | Large basins for grouping | basin polygons with names | polygon | ~50-200 sea-draining basins | Model tests group rivers by catchment; CV folds use outlet catchments of our own network | `national.py:42,277`, `ml.py:579` (`make_folds`) |
| R13 | Region boxes | upstream traces on the reference network | graph | topology | Reference-region bounding boxes were traced upstream on REC2 | `docs/PLAN.md:14`, `regions/*.toml` |
| R14 | Canals, drains, ditches | feature-type class | enum | separate classes for natural / canal / drain | The map keeps canals and drops farm drains | `linz.py:41` (`KEEP_TYPES`) |
| R15 | Stream order | Strahler order (computed when missing) | int | either is fine | Drops unnamed order-1 lines under 2 km² from the map | `linz.py:103` (`stream_order`) |
| R16 | Join keys for other axes | segment ids that other datasets use | int or string | stable, versioned ids | NZ flood statistics sit on REC1 `nzreach` (flow axis); hydro schemes use REC2 ids (dams axis) | `nz1mmerge.py` REC1 join; `docs/hydro.md` |

Since the 1 m rebuild, reach areas come from **network accumulation of local catchment areas** over the stitched
national network (`docs/lidar-pipeline.md` "Decisions"; `docs/nz1m-merge.md` step 4). REC2 inflows are kept "as a
check" and to make channels at the box edge. So R2 matters less than it did on the 8 m scan. R3, R4 and R5 still need
the reference network unless the code changes.

**Thresholds that are NZ conventions (in code):** channels start at 0.5 km² (`docs/PLAN.md`, `reaches.py`); the map
shows 2 km² and up; validation counts reaches of 1 km² or more, and the headline is reaches over 5 km² within ±10 %
(target: 90 % of them; `docs/PLAN.md:137`). Named rivers are measured at least 500 m inland (`validate.py:105`).

---

## 2. NZ baseline and lessons

What NZ used. Full fields and dates are in the [NZ country file](countries/new-zealand/02-hydrography.md).

| Dataset | Provider | Roles | Licence | Access |
|---|---|---|---|---|
| REC2 v5 (June 2019), 593,517 reaches, built on a 30 m DEM | NIWA (now Earth Sciences NZ) | R1-R7, R13 | **CC BY-NC 4.0** [V] | ArcGIS FeatureServer, no key, 2,000 records per page [V] |
| NZ River Names REC2 (2021) | NIWA | R7 | CC BY-NC 4.0 [V] | FeatureServer table (`nzsegment`, `rivname`) [V] |
| NZ River Name Lines (Pilot), LDS 103632, 774,739 lines | LINZ | R8, R14, R15 (map) | CC BY 4.0 [V] | LDS WFS, needs a free LDS API key |
| NZ Large Catchments (90 basins) | NIWA | R12 | CC BY 4.0 [V] | FeatureServer |
| 8 m DEM no-data, and LiDAR flat water | LINZ | R10, R11 | CC BY 4.0 | S3 COG / STAC |

The LINZ lake polygons (50293), coastline (50258 / 51153) and gazetteer (51681) exist [V]. None of them is used:
lakes and sea come from the DEMs.

### Lessons (what broke, and what was learned)

| # | Lesson | Evidence | Rule for a new country |
|---|---|---|---|
| L1 | The reference network limits the score you can reach. REC2 is a 30 m network: on 1 m LiDAR, 83 % of reaches over 5 km² are within 10 % of it (87 % tolerant). The 90 % target "looks out of reach against REC2 itself". | `docs/nz1m-merge.md:173,287-288`; `docs/lidar-pipeline.md:176-179` | Set the target per country from the reference's own resolution. Report strict and tolerant scores. |
| L2 | On flat plateaus the reference is wrong, not the model. On the Mamaku ignimbrite plateau REC2 disagreed with both DEMs (Waiomou −34 % on 8 m, +5 % on 1 m; Mangapapa head 0.45 of REC2). | `docs/nz1m-merge.md:196-202` | Flag flat-divide areas (low relief, plateaus, karst, lowland ditch networks). Check them against drains and photos, not only the network. |
| L3 | Snapping the outlet point picks the bigger river at confluences. | `docs/PLAN.md:148`; replaced by along-network matching, `nz1mmerge.py:991` | Match along the network (radius clip(20√A, 100, 400) m, area 1/3-3x, consistent downstream), not at points. |
| L4 | Channel positions differ by 100-300 m on floodplains (contour DEM), and by ~100 m on braided gravel beds even on LiDAR: LINZ draws the bed centre, the 1 m D8 path takes the lowest braid. | `validate.py:46-58` docstring; `docs/lidar-pipeline.md:158-161` | Use tolerant radii scaled by area. Never require the reference line to be in the channel. |
| L5 | Do not burn reference lines into the DEM. Burning LINZ lines moved our channels toward LINZ but **off** the real 1 m channel. | `docs/lidar-pipeline.md:32-34` | Reference lines are for names and checks, never for geometry, on a good DEM. |
| L6 | River mouths on dune and estuary flats are ambiguous (the Waipoua reaches the sea 700 m from REC2's mouth). | `docs/PLAN.md:155-156`; `validate.py:105` | Measure named rivers at least 500 m inland. Treat tidal water as sea. |
| L7 | Tidal water and lakes near sea level: a lake below 1 m is tidal, so Te Waihora (0.5 m) is sea. The 8 m DEM gives the sea mask; the LiDAR surveys flatten coastal water too. | `nz1m.py:74-75`; `docs/nz1m-merge.md:29-31,42`; `docs/lidar-pipeline.md:35-37` | These thresholds assume NZVD2016 heights and ~2 m tides. Re-derive them per country (see G9, G10). |
| L8 | Tile-edge inflows from the reference took the wrong path across braided plains. The Rakaia's inflow at SH1 went across the plain into the Selwyn, and 8,452 reaches were flagged truncated, mostly by double counting. | `docs/nz1m-merge.md:253-261` | Take areas from network accumulation, and use reference inflows only as a check. |
| L9 | Names recur (Wairoa, Waipapa). Guide sections must be placed by name only near their points (3 km), and the name rule keeps one downstream path. | `docs/PLAN.md:319`; `models.py:357-360`; `labels.py:66-74` | Never match names nationally; always within a distance and on one path. |
| L10 | Names disagree between sources. Where both REC2 and LINZ name a reach, they agree on 86 % (5,998 of 6,940 in x12y16); 1,261 reaches have a LINZ name only. Guide spellings differ from REC2 (`Routeburn` / `Route Burn`). REC2's name stops 2.5 km above a take-out (Jacobs / Makawhio). | `docs/nz1m-finish.md:142-144`; `models.py:73-81` | Keep two name sources and an alias table. Record which source gave each name. |
| L11 | LINZ name extents are approximate: they come from Topo50 map text of December 2018 and are "not official". | LDS 103632 metadata [V] | Name extents along a river are approximate in every cartographic product. |
| L12 | Name normalisation is ASCII and English / Māori only: it strips macrons, drops every non-`a-z` letter and knows only "river / stream / creek / burn / awa" and English fork words. | `models.py:70-101` | It breaks on German and Czech. A test run gives `Úpa` → `pa`, `Ploučnice` → `plou nice`, `Große Mühl` → `gro e m hl`, `Wörnitz` → `w rnitz`, `Bílý potok` → `b l potok`. It needs Unicode folding (NFKD), per-language generic words (Bach, Fluss, Ache, Graben, Kanal; potok, řeka, strouha, náhon) and fork words (Große/Kleine, Weiße/Schwarze/Rote; Teplá/Studená, Bílá/Černá, Malá/Velká, Horní/Dolní). |
| L13 | Drains exist in the cartographic lines and must be dropped. Unnamed order-1 lines under 2 km² were dropped to keep the map small (Otago: 47 MB → 6.2 MB). The lines have no topology, so order was computed by a graph walk. | `linz.py:16-23,41,103` | Expect a class for ditches and drains, and expect to build topology yourself. |
| L14 | Hydro lakes at the box edge drained out of the nearest edge until outlets were limited to where the reference network leaves the box. | `docs/PLAN.md:301-302`; `nz.py:188` | R3 needs a reference network that crosses tile and national edges. |
| L15 | Licences: REC2 is CC BY-NC, so the whole site is non-commercial. OSM is ODbL (share-alike for derived databases). | `credits.js:40-42,113-115`; `docs/data-sources.md:16-35` | Decide the licence posture before choosing sources (§7 Q1). |
| L16 | Provider churn: NIWA and GNS became Earth Sciences New Zealand on 1 July 2025; URLs may move. The LDS key is per user and must never be written to disk. | `docs/data-sources.md:3-5`; `linz.py:1-4`; memory `lds-key` | Record endpoints in one config. Keep keys in environment variables only. |
| L17 | NZ is an island: no river enters from another country. Every inflow is either from the sea or from another NZ tile. | (geography) | DE and CZ get large rivers from abroad (G1). |
| L18 | Network access from the container decides what can be scripted. Geofabrik and Overpass were unreachable; OSM came via Overture on S3; LDS needed an allowlist entry and a key. | `docs/data-sources.md:106`; memory `network-hosts` | List the hosts per country before starting (§7 Q10). |

---

## 3. Evaluation criteria for a new region

Use this checklist on each candidate dataset. One dataset rarely passes everything. In NZ it took REC2 for the
network and LINZ for the lines.

### 3.1 Reference network (validation and tiling: R1-R6, R13)

**Must-have**

| Criterion | Threshold | Test |
|---|---|---|
| Topology | A downstream id (or from-node / to-node) on every segment. At least 99 % of segments reach an outlet (sea, inland sink, national border). Cycles only at flagged splits | Build the graph and count roots and cycles |
| Flow direction | Downstream end identifiable (oriented geometry or down coordinates) on 100 % of segments | Compare the elevation of each segment's ends with the DEM |
| Cumulative upstream area | Per segment, or catchment polygons per segment that can be accumulated | Rebuild cumulative area and compare with any published basin areas (within 1 %) |
| Local catchment area | Per segment (R2 subtracts the inside share) | Field present, or polygons |
| Headwater flag | Or a way to tell true sources from clipped ones | REC2 `Headwater`; else count donors on a complete national graph |
| Resolution of the source DEM or map | 30 m DEM or 1:50,000 or finer for a headline at 5 km². With 90 m, report only reaches of 25-50 km² and up. With 250 m (9 arc-seconds), only reaches of about 100 km² and up | Check the metadata; spot-check on steep and flat ground |
| Coverage | The whole country **and every foreign catchment upstream** | Find the border crossings; check upstream completeness |
| Independence | Not derived from the DEM that we route on (otherwise the check is circular) | Read the lineage |
| Licence | Allows public redistribution of derived data, with a known attribution text | Read the licence |
| Access | Scriptable bulk download or a paged API without an interactive login, a few GB or less | Try it from the container |

**Nice-to-have:** Strahler order; a perennial / intermittent flag; modelled mean flow; segment slope; channel width;
official ids that other datasets use (flood statistics, gauges, WFD codes); river kilometres (stationing);
Pfafstetter or national hierarchical basin codes; a changelog and versioned releases.

**Red flags**

- Cartographic lines only: not noded at confluences, no direction, no area (NZ LINZ lines, OSM, ATKIS axes before INSPIRE noding).
- 1:250,000 or 250 m sources used as the headline check on small creeks.
- A network edited for water management (artificial splits, diversions coded as main stems) rather than natural flow.
- Topology broken at lake shores, state or Land borders, or map-sheet edges.
- The licence is NC or SA when the owner wants to go commercial (§7 Q1), or no licence is stated.
- The download is behind a login (Copernicus CLMS needs EU Login, CCM2 needs registration [S]), which breaks unattended rebuilds.
- Datums are mixed: GDA94 and GDA2020 differ by ~1.8 m; DHDN and ETRS89 by ~100 m; S-JTSK has several realisations [U].

### 3.2 Lines and names (R7-R9, R14)

| Criterion | Must-have | Nice-to-have |
|---|---|---|
| Positional accuracy | Median offset of 30 m or less from the channel in steep terrain (our join radius, `LINZ_NEAR_M`) | 10 m or less (ATKIS ±3 m [U], ZABAGED 1:10k [U]) |
| Names | UTF-8 with diacritics, on 80 % or more of channel length for reaches of 10 km² or more, and on nearly every guide river | official and minority-language names in separate fields; name ids that a gazetteer also uses |
| Feature classes | natural river vs canal vs drain or ditch | underground / culvert sections; perennial vs intermittent; braided or anabranch flags |
| Scale consistency | one scale across the country, or a known per-state / per-Land scale | national seamless product |

### 3.3 Lakes and sea (R10, R11)

| Criterion | Must-have | Nice-to-have |
|---|---|---|
| Coastline | Mean high water (MHW) polygon at 1:50,000 or finer, or a DEM whose no-data is the sea | tidal limits up the estuaries; intertidal flats as their own class |
| Lakes | Polygons of 1 ha or more, with natural / reservoir type | water level (m, in the DEM's vertical datum) and outlet point; intermittent and salt flags |
| Vertical datum | Lake levels in the DEM's vertical datum | — |

---

## 4. Global and continental fallbacks

Use these where national data are weak, for foreign upstream catchments, or as a uniform second opinion.

| Dataset | Provider | Coverage | Resolution / scale | Topology, area, order, names | Format, access | Licence | Date | Use for river-finder | Tag |
|---|---|---|---|---|---|---|---|---|---|
| **HydroRIVERS v1.0** | WWF / McGill (Lehner) | global, 60° S-60° N from SRTM; above 60° N coarser | 15 arc-second (~500 m) network; rivers of 10 km² or more, or 0.1 m³/s or more | `HYRIV_ID`, `NEXT_DOWN`, `MAIN_RIV`, `UPLAND_SKM`, `CATCH_SKM`, `DIS_AV_CMS`, `ORD_STRA`, `ORD_CLAS`, `ORD_FLOW`, `HYBAS_L12`, `ENDORHEIC`. **No names** | Shapefile or GDB per continent | HydroSHEDS License Agreement in the v1 tech docs (free for non-commercial and commercial use, with attribution). The HydroSHEDS FAQ is reported to tag the family CC BY 4.0; confirm before redistributing | 2019 | Inflows at national borders for big rivers (≥100 km²). Too coarse for creeks | [S] attributes and licence wording; field list [U] |
| **HydroBASINS v1c** | as above | global | levels 1-12 (Pfafstetter), 15 arc-second | `HYBAS_ID`, `NEXT_DOWN`, `NEXT_SINK`, `SUB_AREA`, `UP_AREA`, `PFAF_ID`, `ENDO`, `COAST` | Shapefile | as HydroRIVERS | 2014-2019 | R12 basin groups; endorheic flags (Australia) | [S] licence; fields [U] |
| **HydroLAKES v1.0** | as above | global, 1.43 M lakes of 10 ha or more | polygons from SWBD, CanVec and others | `Hylak_id`, `Lake_name`, `Lake_type` (lake / reservoir / controlled), `Elevation`, `Pour_long` / `Pour_lat`, `Wshd_area`, `Grand_id` | Shapefile or GDB | **CC BY 4.0** | v1.0 2016 (v1.1 2019 [U]) | Lake check (R10): outlet points and type | [S] licence; fields [U] |
| **HydroSHEDS v2** | WWF / McGill, DLR, Esri | **Americas only (released 9 July 2026)**; a phased global rollout | built on the TanDEM-X DEM (0.4 arc-second), products at 1 arc-second (~30 m) | v2 HydroRIVERS / BASINS: release beyond the Americas not found | Living Atlas, HydroSHEDS site | CC BY 4.0 (core v2 products) | 2026-07 | Watch for the Australia and Europe releases: a 30 m global network would be a REC2-grade fallback | [S] |
| **MERIT Hydro v1.0.1** | U Tokyo (Yamazaki) | global 90° N-60° S | 3 arc-second (~90 m) rasters: flow direction, `upa` (km², ocean = −9999), elevation, width, HAND | raster only, no names, no vector | GeoTIFF tiles, registration form [U]; Earth Engine | **dual: CC BY-NC 4.0 or ODbL 1.0** (ODbL: derived data must be shared under ODbL) | 2019 | Upstream-area raster for foreign catchments; check of our accumulation | [S] |
| **MERIT-Basins** (Lin et al. 2019) | Princeton / U Tokyo | global | vector reaches (25 km² threshold) and unit catchments from MERIT Hydro | `COMID`, `NextDownID`, `uparea`, `order` | Shapefile per Pfafstetter level-2 basin | inherits MERIT terms (CC BY-NC-SA 4.0 or ODbL 1.0 [U]) | 2019, v1.0 | Vector inflows at borders | [U] |
| **TDX-Hydro** | US NGA | global except Antarctica, by continent and basin id [S]; region count [U] | from the 12 m TanDEM-X DEM after hydrological conditioning; streams of 5 km² or more (TauDEM) | `LINKNO`, `DSLINKNO`, upstream area, `strmOrder` [U]; no names | GeoParquet or GPKG per region [U] | the "TDX-Hydro Data License" (text not read) | ~2023-2024 | Best global vector topology near 30 m quality; GEOGLOWS v2 uses its ids | [S] method and threshold; licence and fields [U] |
| **Hydrography90m** | IGB Berlin (Amatulli) | global | 90 m from MERIT Hydro, channels from **0.05 km²** | stream order variants, sub-catchments, distances, slopes | raster and vector in 20° tiles; DOI 10.18728/igb-fred-762.1 | the paper is CC BY 4.0; the data licence was not found (the MERIT inheritance needs a check) | 2022 | Headwater network, independent of our DEM | [S] / licence [U] |
| **GRWL v01.01** | Allen & Pavelsky 2018 | global | Landsat centrelines of rivers 30 m wide or more | width, `nchannels` (braiding), `lakeFlag` (river / lake / tidal / canal) [U] | Shapefile (Zenodo) | CC BY 4.0 [U] | 2018 | Braided and tidal flags on big rivers | [U] |
| **SWORD** | SWOT science team | global | reaches of ~10 km and nodes every 200 m on rivers 30 m wide or more | topology, width, `n_chan`, river names [U] | NetCDF / GPKG | CC BY 4.0 [U] | v16-v17 (2023-2025) [U] | Big-river check | [U] |
| **EU-Hydro River Network v1.3** | Copernicus Land (EEA) | EEA member and cooperating countries in 35 basins (incl. DE, CZ; not AU); exact country list [U] | **1:30,000** lines photo-interpreted from 2006-2012 imagery; DEM-derived drainage from EU-DEM (25 m) merged into `River_Net_l` | `OBJECT_ID`, `NEXTDOWNID`, `NEXTUPID`; separate `Canals_l`, `Ditches_l`, inland water and coastline layers; Strahler and name fields [U] | GDB per basin (35 basins); **login (EU Login) to download** | Copernicus free, full and open policy (INSPIRE "no limitations"); attribution "© European Union, Copernicus Land Monitoring Service, EEA" [U] | **Nov 2020**; an update project exists | **Uniform reference for DE and CZ, including foreign upstream catchments; coastline for DE** | [S] scale, layers, topology fields, login; licence text [U] |
| **CCM2 v2.1** | JRC | all of Europe incl. Turkey and Iceland | 100 m DEM | segments, catchments with areas; Pfafstetter-like codes [U] | registration; the catalogue marks it deprecated | JRC custom licence ("© European Commission - JRC, 2007") | July 2008 | Legacy; ECRINS is built on it | [S] |
| **ECRINS v1.1** | EEA | EEA countries | from CCM2: 181,071 functional catchments, ~62 km² on average | river segments, catchments, lakes, Strahler | Spatialite, MS Access, ESRI REST | EEA reuse policy (CC BY 4.0 [U]) | 2012 | Basin grouping only | [S] |
| **WISE WFD reference spatial data sets** | EEA (member-state reporting) | EU + NO | WFD **river water bodies** (catchments of 10 km² or more by WFD rule [U]); line quality varies by country | `euSurfaceWaterBodyCode`, names, river basin district, WISE URI | GeoPackage, ESRI REST | EEA (CC BY 4.0 [U]) | 2022 cycle, public v1.9 **Sept 2025** | Join key to WFD status and pressure data; national codes (DE, CZ) | [S] version and format; licence [U] |
| **OSM waterways** (via **Overture** `base/water` or **Geofabrik**) | OSM contributors | global, uneven density | crowd-mapped; often imports (see below) | Overture: `subtype` / `class` (river, stream, canal, ditch, drain, lake, reservoir, waterfall ...), `names.primary`, `names.common{lang}`, `is_intermittent`, `is_salt`, `source_tags` (the raw OSM tags), `wikidata`. No topology | Overture GeoParquet on S3 (anonymous, bbox pruning; release **2026-11-18.0**); Geofabrik PBF per country or state | **ODbL 1.0** (`sources.license` = `ODbL-1.0` on the rows checked) | monthly (Overture), daily (Geofabrik) | Names in minority languages; waterfalls and rapids; quick look at density; fallback where official data are weak | [V] schema and samples; Geofabrik [U] |
| **OSM land / coastline polygons** | OSM (osmdata.openstreetmap.de); Overture `base/land` (class `land`, `island`, `islet`) | global | OSM coastline | land polygons | Shapefile; GeoParquet | ODbL 1.0 | daily / monthly | Sea mask (R11) where the DEM has values over the sea | Overture classes [V]; osmdata [U] |
| **GeoNames** | GeoNames | global | points | feature codes `STM` (stream), `STMI` (intermittent), `LK`, `LKI`, `RSV`, `CNL`; alternate names by language | daily dumps | CC BY 4.0 | daily | Last-resort name source; alternate names | [U] |
| **Wikidata** | Wikimedia | global | items | watershed area (P2053), mouth (P403), length, names in many languages; OSM `wikidata` tags link to it | SPARQL / dumps | CC0 | live | Basin-area checks for named rivers; name variants | [U] |
| **GLWD v2** | Lehner et al. 2025 (ESSD 17, 2277-2329) | global | ~500 m grid of fractions for **33 classes** (lakes, reservoirs, rivers, intermittent wetlands ...) | — | figshare DOI 10.6084/m9.figshare.28519994 | the paper is CC BY 4.0; the data licence needs a check | June 2025 | Intermittent water and salt lakes (Australia) | [S] |
| **JRC Global Surface Water** | EC JRC (Pekel et al. 2016) | global | 30 m Landsat water occurrence and seasonality 1984-2021 | — | GEE, tiles | free, attribution [U] | 2022 update [U] | Lake extents and ephemeral water | [U] |
| **GSHHG v2.3.7** | Wessel & Smith | global | full resolution ~ 1:250,000 | coast and lake shores | Shapefile | LGPL [U] | 2017 | Coarse coastline fallback | [U] |

**What the Overture samples show** [V] (reads of the 2026-11-18.0 water theme, 0.2-0.25° boxes):

| Box | River / stream / canal lines | Named | Intermittent | What else |
|---|---:|---:|---:|---|
| CZ Moravian Karst | 676 | 259 | 43 | 584 lines carry `dibavod:id` (an import of DIBAVOD), 38 `ref:zabaged`, 9 `alt_name:de` |
| CZ Krkonoše | 1,303 | 362 | 55 | 966 `dibavod:id`; `source` = dibavod / CUZK |
| CZ Šumava (Vltava) | 1,177 | 163 | 38 | 988 `dibavod:id`; 6 `whitewater:section_grade` tags (known-runs axis) |
| DE Upper Lusatia | 683 | 287 | 12 | **306 ditches**; 245 lines with an Upper Sorbian name (`names.common.hsb`) |
| DE Sauerland (NRW) | 3,539 | 1,517 | 88 | 23 `ref:fgkz` (the Gewässerkennzahl) |
| DE Bavarian Alps (Isar) | 1,234 | 195 | 296 | 26 waterfall features |
| DE Swabian Alb (Danube sink) | 512 | 177 | 98 | 292 ditches |
| AU Victorian Alps | 8,146 | 745 | 6 | 8,129 lines `source=VicMap Hydro` (an import; its perenniality was not carried over) |
| AU Snowy Mountains (NSW) | 726 | 127 | 130 | some `source=LPI Hydrography Oct 2016` |
| AU western Tasmania | **87** | 31 | 0 | almost unmapped |

So OSM density follows imports. It can't serve as a uniform national reference, and where there is an import it adds
nothing that the official source lacks.

---

## 5. Pilot countries

Details, dataset tables, per-state and per-Land notes are in the country files. This is the summary.

| Role | Australia | Germany | Czechia |
|---|---|---|---|
| Reference network (R1-R6) | **BoM Geofabric V3.x Surface Hydrology Network** (`AHGFNetworkStream` with `HydroID` / `NextDownID`, catchments per segment; from the 1 arc-second DEM and AusHydro V2) [S]. CC BY 4.0 [S] | **No REC2 equivalent.** INSPIRE Hydro-Network from ATKIS Basis-DLM per Land (noded, flow direction, names, Gewässerkennzahl) [U] + the Länder's official catchment-area registers (Flächenverzeichnis) [U]; **EU-Hydro v1.3** as the uniform alternative [S] | **DIBAVOD** (VÚV TGM): watercourse sections with `IDVT` / `TOK_ID`, 4th-order catchments with ČHP and area [U]; OSM carries `dibavod:id` [V] |
| Cartographic lines and names (R7, R8) | state hydro lines: Vicmap Hydro (CC BY 4.0, data model v3.0) [S]; NSW Hydrography, Qld watercourses, Tas LIST hydro lines [U]; Composite Gazetteer of Australia [U] | ATKIS Basis-DLM `AX_Gewaesserachse` / `AX_Fliessgewaesser` (name, second name, flow direction, perennial flag) [U]; GN250 (BKG) [U] | **ZABAGED** (ČÚZK, 1:10,000) [U]; ČÚZK Geonames [U] |
| Lakes (R10) | Geofabric waterbodies; DEA Waterbodies; many intermittent and salt lakes; Kati Thanda–Lake Eyre at ~−15 m AHD [U] | Basis-DLM `AX_StehendesGewaesser` [U]; reservoirs (cross-axis) | DIBAVOD reservoirs; ~24,000 fishponds (rybníky) [U] |
| Sea mask (R11) | GA coastline (GEODATA COAST 100K) [U]; tidal ranges up to ~11 m in the Kimberley | Basis-DLM `AX_Meer` [U]; EU-Hydro coastline [S]; the Wadden Sea and tidal estuaries (Elbe tidal up to the Geesthacht weir) | none (landlocked) |
| Foreign inflows | none (island continent) | Rhine (CH / AT via Lake Constance), Inn (CH / AT), Moselle, Saar, Sauer (FR / LU), Elbe and Neisse (CZ), Rur (BE) | Ohře (DE), Lužnice and Malše (AT), Dyje (crosses the AT border); others [U] |
| Licence posture | CC BY 4.0 (Commonwealth and states) | dl-de/by-2-0 or dl-de/zero-2-0 (Länder, BKG) [U]; Copernicus open | CC BY 4.0 for ČÚZK open data [U]; DIBAVOD terms [U] |
| Hardest problem | non-perennial and anabranching inland rivers; 8 state schemas; GDA94 vs GDA2020 | 16 Länder schemas and portals, two UTM zones; dense ditch networks; karst transfers (Danube sink) | transboundary headwaters; mill races and fishpond cascades; karst (Moravian Karst) |

---

## 6. Gotchas and traps

### Generic

| # | Trap | Why it bites river-finder | Mitigation |
|---|---|---|---|
| G1 | **Foreign headwaters.** A national DEM stops at the border; rivers enter with their whole upstream area. | The tile job adds inflows only from REC2-style data (`nz.py:147`). A national network clipped at the border gives truncated areas, so the flood size (the strongest model feature) is wrong downstream. | Route a cross-border DEM (terrain axis) or inject inflows from a transboundary network (EU-Hydro, HydroSHEDS / MERIT, the neighbour's data), and flag them. |
| G2 | Circular validation | A reference built from our own DEM (e.g. a DEM-H stream network checked against a DEM-H route) only measures the code. | Read the lineage. Prefer cartographic or independently derived references. |
| G3 | Cartographic lines without topology | ATKIS axes, LINZ lines, OSM: lines may not be noded, may run upstream, or may break at map-sheet or state edges. | Node and orient them yourself (`linz.stream_order` does a breadth-first walk from the outlet with the largest area). |
| G4 | Names change along a river | Through a lake (Ammer → Ammersee → **Amper**), at a confluence of two forks (Teplá + Studená Vltava → Vltava; Brigach + Breg → Donau), or between languages. | Store names per reach. Treat names as approximate extents (L11). |
| G5 | Minority-language and dual names | Sorbian (Saxony, Brandenburg), Frisian and Danish (Schleswig-Holstein), Aboriginal dual names (Australia), Polish (Těšín Silesia), Māori (NZ). | Keep `name`, `name_alt[lang]` and the source; do not fold names for display, only for matching. |
| G6 | ASCII-only normalisation | `models.norm_river` drops non-`a-z` letters (L12). | NFKD fold, per-language generic and fork word lists, tests with real names. |
| G7 | Canals across divides | They create cycles and shared catchments: Main-Danube Canal, Schwarzenberg Canal (Vltava-Danube), irrigation channels in the Murray-Darling. | Keep canals out of the natural network (R14); flag the reaches they feed. |
| G8 | Karst and losing streams | Water goes underground and comes out in another basin (Danube sink → Aach → Rhine). DEM routing keeps it in the surface basin. | Flag karst catchments (geology axis); never "fix" the DEM to follow karst. |
| G9 | Sea-level assumptions | `TIDAL_MAX_M = 1 m` and `SEA_MAX_Z = 10 m` (`nz1m.py:74-75`) treat any lake below 1 m as sea. **Kati Thanda–Lake Eyre (~−15 m AHD)** and German polders below sea level (−3.5 m near Neuendorf-Sachsenbande [U]) would be classed as sea or tidal. | Use a coastline polygon (MHW) and connectivity to the open sea, not a height alone. |
| G10 | Tidal range | Wadden Sea 2-4 m, Kimberley up to ~11 m [U]. | Thresholds per coast; use mapped tidal limits. |
| G11 | DEM conventions over the sea | NZ's 8 m DEM is no-data over the sea. Copernicus GLO-30 / SRTM have values there, and some German state DGMs include the Wadden flats [U]. | The sea mask must come from a coastline (R11) when the DEM has sea values. |
| G12 | Braided and anabranching rivers | LINZ (and most maps) draw the bed centre; D8 takes one braid; areas jump across plains (L4, L8). Inland Australia has anabranching channels (Cooper Creek, the Channel Country). | Use tolerant matching. Flag braided reaches (GRWL `nchannels`, OSM `braided=yes` [U]). |
| G13 | Ephemeral streams | Most Australian streams are non-perennial. A flood-size model trained in NZ (wet, perennial) may rank dry-land creeks high. | Carry perennial flags (Geofabric `Perennial`, OSM `intermittent`) as features or filters (flow and model-transfer axes). |
| G14 | Ditch and drain density | The German lowlands and Upper Lusatia: 45 % of the sampled lines are ditches [V]. | Drop them by class (R14), not by order. |
| G15 | Datums and projections | NZ had one CRS (EPSG:2193). DE uses UTM 32N and 33N by Land; AU uses MGA zones 49-56 plus Albers, and GDA94 vs GDA2020 (~1.8 m); CZ uses S-JTSK / Krovak (EPSG:5514) and its variants [U]. | Choose one processing CRS per country (terrain axis) and convert all hydrography with exact transforms (grids). |
| G16 | Network ids are not stable | REC2 v5 replaced v4 ids; WFD codes change between cycles; OSM ids change on edits. | Pin versions, keep crosswalk tables, record the source version on every reach. |
| G17 | Licence mixing | ODbL (OSM, MERIT option) is share-alike for derived **databases**: a public reach table with OSM-derived columns becomes ODbL. NC (REC2, MERIT option) blocks commercial use. | Keep the provenance of every column; publish NC or ODbL data as separate layers. |
| G18 | Login walls and keys | LDS key (NZ), EU Login (CLMS), CCM2 registration. | Prefer anonymous downloads; mirror once with a manifest and checksum. |

### Country-specific (short; full lists in the country files)

- **Australia:** the Geofabric V2 network was 9 arc-seconds (~250 m) and V3 is 1 arc-second; check which version a
  derived product used. State data mix 1:25k-1:250k. The Snowy and Tasmanian hydro schemes move water between basins
  (dams axis). Western Tasmania, the best whitewater, is nearly empty in OSM [V].
- **Germany:** "open" Basis-DLM differs by Land (licence, date, portal) [U]. The Gewässerkennzahl is hierarchical
  but its digits are Land-specific below the basin level [U]. Federal waterways (WSV) are impounded by weirs. Length and
  area figures in Länder registers use their own network, not ATKIS geometry [U].
- **Czechia:** DIBAVOD is built on ZABAGED, so the two are not independent [U]. Watercourse ids (IDVT) are per
  watercourse, not per segment [U]. Mill races (náhony) carry the river's name. Many headwaters are in Germany and
  Austria. Fishpond cascades flatten the long profiles.

---

## 7. Open questions for the project owner

1. **Licence posture.** Stay non-commercial (allows CC BY-NC sources such as REC2 and MERIT Hydro's NC option), or aim
   for open or commercial-compatible outputs? The official data of AU, DE and CZ are CC BY 4.0 or dl-de [S/U], so a
   new country could drop the NC constraint. ODbL share-alike applies if OSM-derived columns ship in the public reach
   table.
2. **Validation target per country.** Keep "90 % of reaches over 5 km² within 10 %", or set it per reference
   (EU-Hydro 1:30k, Geofabric 30 m, DIBAVOD 1:10k), reporting strict and tolerant as in NZ?
3. **Foreign headwaters (DE, CZ).** Route foreign catchments on a cross-border DEM (terrain axis: Copernicus GLO-30 or
   the neighbours' DEMs), or inject inflows from EU-Hydro / HydroSHEDS at the border as the tiles do with REC2?
4. **Germany, Länder vs EU-wide.** Integrate 16 Länder Basis-DLM / INSPIRE downloads (better accuracy and names,
   16 portals) or start with EU-Hydro (one schema, 2006-2012 vintage, needs EU Login)?
5. **Australia scope.** Which states first? Tasmania, Victoria and NSW / ACT hold most whitewater; Queensland's
   tropics next. Leave out the arid interior and the endorheic basins?
6. **Ephemeral streams.** Filter non-perennial reaches out of the candidates, keep them as a feature, or show them
   with a flag?
7. **Name priority and display.** Per country: network names, cartographic names, gazetteer, OSM? Show minority and
   dual names (Sorbian, Aboriginal, Polish), and how?
8. **Map river-lines layer.** Which official lines per country (the LINZ analogue)? Size budget per region, as for
   Otago (6.2 MB)?
9. **Logins and keys.** Are EU Login (CLMS) or registration-only downloads acceptable for scripted rebuilds?
10. **Network allowlist.** Verification and fetching need these hosts allowed: `www.hydrosheds.org`,
    `data.hydrosheds.org`, `www.bom.gov.au`, `data.gov.au`, `digital.atlas.gov.au`, `ecat.ga.gov.au`,
    `discover.data.vic.gov.au`, `services6.arcgis.com` (Vicmap Hydro REST), `portal.spatial.nsw.gov.au`,
    `qldspatial.information.qld.gov.au`, `www.thelist.tas.gov.au`, `gdz.bkg.bund.de`, `sgx.geodatenzentrum.de`,
    `www.govdata.de`, `geoportal.bafg.de`, `www.wasserblick.net`, the Länder download hosts, `land.copernicus.eu`,
    `sdi.eea.europa.eu`, `www.eea.europa.eu`, `www.dibavod.cz`, `geoportal.cuzk.gov.cz`, `ags.cuzk.gov.cz`,
    `download.geonames.org`, `download.geofabrik.de` (on the list but reset), `osmdata.openstreetmap.de`. Exact
    hostnames for the [U] items are themselves unverified.
11. **OSM as a fallback.** Where official lines are weak (western Tasmania), accept OSM despite ODbL and uneven
    density, or route without a line reference there?
12. **Karst and diversions.** Do flagged inter-basin transfers (Danube sink, Snowy scheme) stay in the surface
    network with a flag, or are they modelled (dams and geology axes)?

**Cross-axis dependencies:** terrain (DEM extent beyond borders, sea no-data, CRS and datum); flow / floods (their
products sit on a national network: NZ REC1, AU Geofabric / HRS stations, DE Länder flood maps, CZ ČHMÚ N-year flows
on ČHP [U]); dams / hydro (reservoir and diversion flags, canals, WSV weirs); known runs (names and aliases to place
guide sections; OSM `whitewater:*` tags exist in CZ [V]); geology (karst); model transfer (outlet-catchment folds,
perennial flags).

---

## 8. Sources

Accessed 2026-11-29. "probed" = the service was read directly; "search" = a search-engine summary of the page (the
page was not opened); "not accessed" = [U], listed so the next session can check it.

**NZ (probed)**
- REC2 FeatureServer and item info: https://services3.arcgis.com/fp1tibNcN9mbExhG/ArcGIS/rest/services/REC2_Layers/FeatureServer/0 (fields, `maxRecordCount` 2000, last edit 2022-11-02), `/info/iteminfo?f=json` (title "REC2 Version 5, June 2019", CC BY-NC 4.0, "NIWA 2019") — probed
- NZ River Names REC2: https://services3.arcgis.com/fp1tibNcN9mbExhG/ArcGIS/rest/services/NZ_River_Names_REC2_V1/FeatureServer — probed
- NZ Large Catchments: https://services3.arcgis.com/fp1tibNcN9mbExhG/ArcGIS/rest/services/NZ_Large_Catchments/FeatureServer — probed (CC BY 4.0)
- LINZ LDS API (layers 103632, 103631, 50327, 50328, 50250, 50293, 50258, 51153, 51681): https://data.linz.govt.nz/services/api/v1.x/layers/<id>/ — probed
- Overture Maps release 2026-11-18.0, `theme=base/type=water` and `type=land`: s3://overturemaps-us-west-2/release/2026-11-18.0/ — read (schema, samples)

**Global and continental (search)**
- HydroLAKES: https://www.hydrosheds.org/products/hydrolakes ; tech docs https://data.hydrosheds.org/file/technical-documentation/HydroLAKES_TechDoc_v10.pdf
- HydroRIVERS tech doc: https://data.hydrosheds.org/file/technical-documentation/HydroRIVERS_TechDoc_v10.pdf
- HydroBASINS tech doc: https://data.hydrosheds.org/file/technical-documentation/HydroBASINS_TechDoc_v1c.pdf
- HydroSHEDS v2: https://www.hydrosheds.org/hydrosheds-v2 ; https://www.esri.com/about/newsroom/announcements/esri-and-global-partners-release-hydrosheds-v2-for-the-americas ; https://elib.dlr.de/215006/
- MERIT Hydro: https://hydro.iis.u-tokyo.ac.jp/~yamadai/MERIT_Hydro ; https://global-hydrodynamics.github.io/MERIT_Hydro
- TDX-Hydro: https://earth-info.nga.mil/index.php?dir=geosci&action=geosciences ; https://essopenarchive.org/doi/pdf/10.22541/essoar.171629686.65893579/v1 ; https://training.geoglows.org/rfs/datasets/hydrography/
- Hydrography90m: https://essd.copernicus.org/articles/14/4525/2022/
- GLWD v2: https://essd.copernicus.org/articles/17/2277/2025/
- EU-Hydro: https://land.copernicus.eu/en/products/eu-hydro/eu-hydro-river-network-database ; user guide https://land.copernicus.eu/en/technical-library/eu-hydro_user_guide/@@download/file ; metadata https://sdi.eea.europa.eu/catalogue/copernicus/api/records/393359a7-7ebd-4a52-80ac-1a18d5f3db9c ; topology fields https://www.nature.com/articles/s41597-022-01787-4
- CCM2: https://data.jrc.ec.europa.eu/collection/ccm ; https://joint-research-centre.ec.europa.eu/scientific-tools-databases/catchment-characterisation-and-modelling-ccm_en
- ECRINS: https://www.eea.europa.eu/data-and-maps/data/european-catchments-and-rivers-network
- WISE WFD reference spatial data sets v1.9: https://sdi.eea.europa.eu/catalogue/api/records/708ff467-f737-4bc0-89bb-0ec8160e8727/attachments/WISE_WFD_ReferenceSpatialDataSets_2025-09%20v1.9.pdf ; https://cdr.eionet.europa.eu/help/WFD/WFD_780_2022

**Global (not accessed, [U])**
- GRWL: https://doi.org/10.5281/zenodo.1297434 · SWORD: https://www.swordexplorer.com · GeoNames: https://www.geonames.org/export/ · Wikidata: https://www.wikidata.org · OSM land polygons: https://osmdata.openstreetmap.de · Geofabrik: https://download.geofabrik.de · GSHHG: https://www.soest.hawaii.edu/pwessel/gshhg/ · JRC GSW: https://global-surface-water.appspot.com · HydroSHEDS licence: https://www.hydrosheds.org (terms page)

**Australia, Germany, Czechia:** see the Sources section of each country file.

**Repository (read 2026-11-29):** `docs/data-sources.md`, `docs/PLAN.md`, `docs/nz1m-merge.md`, `docs/nz1m-finish.md`,
`docs/lidar-pipeline.md`, `src/river_finder/{rec2,linz,validate,relink,nz,nz1m,nz1mmerge,nz1mjoin,nz1mlakes,national,models,labels,ml}.py`,
`src/river_finder/web/core/credits.js`, `.beads/memories.jsonl`.
