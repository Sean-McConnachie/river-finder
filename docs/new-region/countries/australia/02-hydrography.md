# Australia: hydrography and reference river networks (axis 02)

Researched 2026-11-29 for porting river-finder. The NZ reference is
[`../new-zealand/02-hydrography.md`](../new-zealand/02-hydrography.md); the generic checklist is in
[`../../02-hydrography.md`](../../02-hydrography.md).

**Read first.** None of the Australian portals was reachable from this session (bom.gov.au, data.gov.au,
digital.atlas.gov.au, ecat.ga.gov.au, the state portals and services6.arcgis.com are outside the network allowlist),
and the shared web-search budget ran out after a few Australian queries. Tags:

| Tag | Meaning |
|---|---|
| **[V]** | read directly today: Overture / OSM samples only |
| **[S]** | confirmed today by a search-engine summary of the provider's page (page not opened) |
| **[U]** | **UNVERIFIED**: prior knowledge to mid-2026; reason: host blocked and search budget exhausted |

## Recommended sources

| Role (see the main report §1) | Recommendation | Why |
|---|---|---|
| Reference network: validation, tile inflows and outlets, stitch fallback, truncation (R1-R6) | **BoM Australian Hydrological Geospatial Fabric (Geofabric) V3.x: Surface Hydrology Network + Surface Catchments** | The REC2 analogue: segments with `HydroID` → `NextDownID` [S], one catchment per segment (accumulate for area) [S/U], a `Perennial` field [S], national, CC BY 4.0 [S]. **Check its lineage** before relying on it: the V3.3 network names ANUDEM 5.3.0 as its terrain source [S], and V3 is said to use the 1 arc-second DEM [S]. If the terrain axis routes on DEM-H, the check is partly circular. |
| Named validation points | **Geofabric Hydrology Reporting Catchments** (contracted catchments at important gauges) [S] + BoM Hydrologic Reference Stations (flow axis) [U] | Catchment areas at gauges are the best independent area checks. |
| Cartographic lines and second names (R7, R8, R14) | **State hydro lines**: Vicmap Hydro (Vic), NSW Hydrography (NSW), Queensland watercourse lines, theLIST hydrographic lines (Tas) | Finer than the national products (1:25k in Vic and Tas [U]), with names, hierarchy, perenniality and canal / drain classes. |
| Names gazetteer | **Composite Gazetteer of Australia** [U] | One national file of the state gazetteers, with Aboriginal and dual names. |
| Lakes (R10) | Geofabric waterbodies (AusHydro V2) [S]; **DEA Waterbodies** for how often water is present [U] | Many lakes are intermittent or salt; lake levels in AHD where the DEM has holes. |
| Sea (R11) | GA coastline (GEODATA COAST 100K 2004) [U] or OSM land polygons; intertidal: DEA Intertidal / NIDEM [U] | Tides reach ~11 m in the Kimberley [U]; the NZ thresholds (1 m, 10 m) do not hold. |
| National fallback | GA **Surface Hydrology Lines (National)** (conflated 1:250k + best-available state data, full topology and flow paths) [S] | One seamless line network if the Geofabric does not suit; licence shown as "Not Specified" on data.gov.au [S]: check eCat. |

## Dataset table: national

| Dataset | Provider | URL | Coverage | Scale / resolution | Attributes | Access | Licence + attribution | Dates | Tag |
|---|---|---|---|---|---|---|---|---|---|
| **Geofabric V3.x** (product) | Bureau of Meteorology | https://data.gov.au/data/dataset/australian-hydrological-geospatial-fabric-geofabric ; https://www.bom.gov.au/water/geofabric/ | Australia | V3: "improved scales of mapped features and the 1 second DEM"; cartography ~1:100,000 [S] | components: Surface Hydrology (SH) Cartography, SH Network, SH Catchments, Hydrology Reporting Regions and Catchments, Groundwater Cartography, Groundwater Hydrogeology [S/U] | anonymous BoM download / FTP of zipped file geodatabases [S] | **CC BY 4.0** [S]; attribution likely "© Commonwealth of Australia (Bureau of Meteorology)" [U] | data.gov.au "last updated" 2022-11-25; Digital Atlas copies taken April 2025 [S] | [S] |
| **Geofabric SH Network V3.3** | BoM | https://digital.atlas.gov.au/datasets/04bc7e39de81444c81663f0bfe2adb90 (FGDB, 1.5 GB) | Australia | streams and connectors "based on terrain data from ANUDEM (version 5.3.0) and ATAD version 173, and waterbody data from AusHydro V2" [S] | `AHGFNetworkStream`: `HydroID`, `NextDownID`, `Perennial`, stream type domain, a flow-split table for splits [S]; also `Name`, `Hierarchy`, `From_Node`, `To_Node`, `FlowDir`, `UpstrGeoLn`, `UpstrDArea` [U] | FGDB download | CC BY 4.0 [S] | v3.3 [S] | [S] / fields [U] |
| Geofabric Surface Catchments | BoM | https://digital.atlas.gov.au/datasets/australian-hydrological-geospatial-fabric-surface-catchments | Australia | one catchment per network stream, on the DEM grid [S] (V2: 9 arc-second) | `HydroID`, `NextDownID`, area; Pfafstetter levels [S/U] | download | CC BY 4.0 [S] | V3.x | [S] |
| Geofabric Hydrology Reporting Catchments | BoM | https://www.bom.gov.au/water/geofabric/ | Australia | contracted nodes and catchments; nodes at important gauging stations [S] | node-link network | download | CC BY 4.0 [S] | V3.x | [S] |
| Geofabric V2.1.1 SH Network (older) | BoM | https://data.gov.au/data/dataset/ed3acf9b-888c-4d53-b376-ecab89781651 | Australia | **9 arc-second (~250 m)** ANUDEM streams; 1:250,000 | as above | download | CC BY 4.0 [U] | 2014 | [S] |
| National stream and nested catchment framework (Stein et al. 2014, HESS 18, 1917) | ANU / BoM | https://hess.copernicus.org/articles/18/1917/2014/ | Australia | 9 arc-second | the framework behind Geofabric V2 | paper | CC BY (paper) | 2014 | [S] |
| National Environmental Stream Attributes (NESA) v1.1.5 | BoM / ANU | data.gov.au [U] | Australia | on the 9 arc-second network | hundreds of attributes per stream segment (catchment area, climate, geology, land use) [U] | download | CC BY 4.0 [U] | ~2012 [U] | [U] |
| **Surface Hydrology Lines (National)** | Geoscience Australia | https://data.gov.au/data/dataset/surface-hydrology-lines-national ; eCat https://ecat.ga.gov.au/geonetwork/srv/api/records/12272f43-427a-5796-e053-10a3070a1c6d | Australia | conflated from a 1:250,000 national dataset and best-available state data [S] | "full topological connectivity and flow paths" [S]; naming, hierarchy, perenniality in the AusHydro lineage [S/U] | download, GA services | data.gov.au: **"Not Specified"** [S]; GA products are usually CC BY 4.0 [U] | reference period 2018; listing created 2025 [S] | [S] |
| GEODATA TOPO 250K Series 3 hydrography | GA | https://ecat.ga.gov.au [U] | Australia | 1:250,000 | names, hierarchy, perenniality | download | CC BY 4.0 [U] | 2006 [U] | [U] |
| SRTM-derived 1 Second DEM-H (hydrologically enforced) | GA | https://ecat.ga.gov.au [U] | Australia | 1 arc-second (~30 m) | elevation (terrain axis) | download | CC BY 4.0 [U] | 2011 [U] | [U]: listed only because Geofabric V3 may derive from it (circularity) |
| **Composite Gazetteer of Australia** | ICSM Permanent Committee on Place Names / GA [U] | https://placenames.fsdf.org.au [U] | Australia | points | name, feature code, state authority, status; Aboriginal and dual names | WFS / download [U] | CC BY 4.0 [U] | updated a few times a year [U] | [U] |
| DEA Waterbodies | GA (Digital Earth Australia) | https://www.dea.ga.gov.au [U] | Australia | water bodies from Landsat (25-30 m), ~300,000 polygons with wet-surface time series [U] | id, area, % wet over time | WFS, S3 | CC BY 4.0 [U] | ongoing [U] | [U] |
| DEA Water Observations from Space (WOfS) | GA | as above | Australia | 25-30 m, 1986- | water frequency | S3 / COG | CC BY 4.0 [U] | ongoing | [U] |
| GEODATA COAST 100K 2004 | GA | https://ecat.ga.gov.au [U] | Australia + islands | 1:100,000 | coastline, state borders | download | CC BY 4.0 [U] | 2004 | [U] |
| DEA Intertidal / NIDEM | GA | https://www.dea.ga.gov.au [U] | coast | 10-25 m | intertidal extent and elevation | S3 | CC BY 4.0 [U] | 2019- | [U] |

## Dataset table: states and territories

Whitewater is concentrated on the Great Dividing Range (Qld, NSW, ACT, Vic) and in Tasmania, so these come first.

| State | Dataset | Provider | Scale | Attributes | Access | Licence | Tag |
|---|---|---|---|---|---|---|---|
| **Victoria** | **Vicmap Hydro** (watercourse lines, water areas, points; network) | Land Use Victoria / DEECA | 1:25,000 [U] | data model v3.0 (Dec 2019): `FEATURE_TYPE_CODE`, `HIERARCHY`, `ORIGIN`, `CONSTRUCTION`, `USAGE` [S]; watercourse lines include watercourse, connector, channel and drain features, with code lists [S]; names, perennial / non-perennial [U] | WFS on discover.data.vic.gov.au [S]; ArcGIS REST `services6.arcgis.com/GB33F62SbDxJjwEL/.../Vicmap_Hydro/FeatureServer` [S, blocked here] | **CC BY 4.0** [S]; the "Hydrography Hierarchy Table" reference dataset is **CC BY 3.0 AU** [S] | [S] |
| **NSW** | NSW Hydrography (Foundation Spatial Data Framework, Water theme: HydroLine, HydroArea, HydroPoint) | DCS Spatial Services | 1:4,000-1:100,000, varies by area [U] | name, perenniality, hierarchy, relevance [U] | NSW Spatial Collaboration Portal, ArcGIS REST (maps.six.nsw.gov.au) [U] | CC BY 4.0 [U] | [U] |
| NSW | "Hydro Line" spatial data of the Water Management (General) Regulation 2018 | NSW DCCEEW (Water) | 1:25,000 [U] | **Strahler stream order** (used for riparian corridor rules) [U] | download [U] | CC BY 4.0 [U] | [U] |
| **ACT** | ACTmapi hydrology lines | ACT Government | 1:10,000-1:25,000 [U] | names [U] | ACTmapi / data.act.gov.au [U] | CC BY 4.0 [U] | [U] |
| **Queensland** | Watercourse lines (and drainage 1:25k / 1:100k / 1:250k); watercourse identification map (Water Act 2000); vegetation-management watercourse and drainage feature map with stream order | Department of Natural Resources (QSpatial) | 1:25,000-1:250,000 [U] | name, perennial, stream order (on the vegetation map) [U] | QSpatial download (qldspatial.information.qld.gov.au) [U] | CC BY 4.0 [U] | [U] |
| **Tasmania** | theLIST Hydrographic Lines and Areas | NRE Tas (Land Tasmania) | 1:25,000 [U] | name, type, perenniality [U] | theLIST open data, WFS [U] | CC BY 4.0 (or 3.0 AU) [U] | [U] |
| Tasmania | CFEV (Conservation of Freshwater Ecosystem Values) river sections | NRE Tas | 1:25,000-based network [U] | river sections with catchment area, flow and condition classes [U] | on request / download [U] | [U] | [U] |
| **South Australia** | Watercourses | DEW / Location SA | 1:50,000 [U] | names, perennial [U] | data.sa.gov.au [U] | CC BY 4.0 [U] | [U] |
| **Western Australia** | Hydrography, Linear (Hierarchy) (DWER-031) | DWER | 1:25,000-1:250,000 [U] | hierarchy, perennial, names [U] | data.wa.gov.au [U] | CC BY 4.0 [U] | [U] |
| **Northern Territory** | NT drainage lines | NT Government | 1:250,000 [U] | names [U] | NT open data [U] | CC BY 4.0 [U] | [U] |

## What the OSM samples show [V]

Overture `base/water`, release 2026-11-18.0, read today:

| Box (about 0.25° x 0.2°) | River / stream / canal lines | Named | Intermittent | Source tags |
|---|---:|---:|---:|---|
| Victorian Alps (146.7-146.95 E, 37.1-36.9 S) | 8,146 | 745 | 6 | 8,129 `source=VicMap Hydro`: an import. Its perenniality was not carried over (6 intermittent tags). |
| Snowy Mountains, NSW (148.2-148.45 E, 36.5-36.3 S) | 726 | 127 | 130 | 8 `source=LPI Hydrography Oct 2016` (NSW); most untagged |
| Western Tasmania (145.9-146.15 E, 42.2-42.0 S) | **87** | 31 | 0 | almost unmapped |

OSM is a copy of Vicmap Hydro in Victoria and close to empty in western Tasmania, so it adds little either way.

## Coverage gaps and fallbacks

- **No transboundary inflows** (island continent). Torres Strait islands are out of scope.
- **Endorheic and distributary basins**: Lake Eyre Basin (~1.2 M km² [U]), the Channel Country, inland Murray-Darling
  distributaries. HydroBASINS `ENDO` and the Geofabric topology mark them; the candidate search can leave them out
  (Q5).
- **Remote Tasmania**: theLIST (1:25k) is the only good line source; OSM is nearly empty [V].
- If the Geofabric V3 lineage turns out to be the same DEM we route on, use the state 1:25k lines (positions and
  names) and gauge catchment areas (areas) as the independent checks.
- Global fallbacks (HydroSHEDS v1, MERIT Hydro, TDX-Hydro) cover Australia; HydroSHEDS v2 has been released for the
  Americas only (July 2026) [S].

## Gotchas (Australia)

1. **Non-perennial streams are the norm.** The NZ model learned on wet, perennial rivers; a flood-size feature can
   rank dry-land creeks high. Carry `Perennial` (Geofabric [S]), state perenniality and OSM `intermittent` as
   features or filters (flow and model-transfer axes).
2. **Geofabric versions differ**: V2.x streams are 9 arc-second (~250 m) ANUDEM, V3.x moved to the 1 arc-second
   DEM [S]. Derived products (NESA, older studies) may use V2 ids. Check the version before joining.
3. **Datums**: GDA94 and GDA2020 differ by ~1.8 m [U]; state data come in either. Heights are AHD (AVWS is new) [U].
   There is no single national grid like NZTM: MGA zones 49-56 or Albers (EPSG:3577 / 9473) [U]. Choose one per
   region (terrain axis).
4. **Lakes below sea level**: Kati Thanda–Lake Eyre's bed is ~−15 m AHD [U]. `TIDAL_MAX_M = 1 m` (`nz1m.py:75`) would
   call it tidal water (sea). Use connectivity to the open sea.
5. **Tides**: up to ~11 m in the Kimberley (King Sound) [U]; macro-tidal estuaries in the NT and Qld. The NZ sea
   threshold (`SEA_MAX_Z = 10 m`, `nz1m.py:74`) is not safe there.
6. **Anabranching and braided inland rivers** (Cooper Creek, Diamantina): many parallel channels; the Geofabric
   network is "more generalised ... the main channels ... where streams are heavily anabranched" (V2.1.1) [S].
7. **Inter-basin transfers**: Snowy Mountains Scheme tunnels (Snowy → Murray and Murrumbidgee) and Hydro Tasmania
   schemes move water between catchments [U] (dams axis). Flag, do not route.
8. **Irrigation channels** (Riverina, Goulburn-Murray): thousands of km [U]. Vicmap Hydro classes them as channels
   [S]; drop them from the natural network (R14).
9. **Eight schemas**: state hydro data differ in scale (1:4k-1:250k), class codes and perenniality coding. River
   borders between states (the Murray is the NSW-Vic border) may be drawn twice [U].
10. **Licence texts**: almost everything is CC BY 4.0, but some reference tables are CC BY 3.0 AU [S], and the GA
    Surface Hydrology Lines listing says "Not Specified" [S]. Record the attribution per custodian.
11. **Salt lakes and claypans** are mapped as lakes but are dry most years; HydroLAKES / Overture `is_salt` and DEA
    Waterbodies wetness help.
12. **Karst**: Nullarbor (no surface rivers), Tasmanian karst (Mole Creek, Junee-Florentine), Buchan (Vic) [U].
    Flag from geology (geology axis).
13. **Name normalisation** (`models.norm_river`): English generic words work ("River", "Creek"), but Australian
    names also use "Rivulet" (Tasmania), "Brook", "Gully", "Billabong", "Anabranch" [U]; add them. Dual names use a
    slash ("kunanyi / Mount Wellington") [U]; split them before matching.

## Open questions (Australia)

1. Which states first: Tasmania, Victoria, NSW + ACT, then Queensland? Leave out the arid interior?
2. Is the Geofabric V3 network acceptable as the reference (lineage, resolution), or should gauge catchments be the
   headline check?
3. Filter, flag, or feature for non-perennial streams?
4. How to show Aboriginal and dual names?
5. Standardise on GDA2020 and one projection per region, or one national Albers grid?
6. Allow the hosts needed to verify the [U] items: `www.bom.gov.au`, `data.gov.au`, `digital.atlas.gov.au`,
   `ecat.ga.gov.au`, `discover.data.vic.gov.au`, `services6.arcgis.com`, `portal.spatial.nsw.gov.au`,
   `qldspatial.information.qld.gov.au`, `www.thelist.tas.gov.au`, `placenames.fsdf.org.au` (hostnames themselves [U]).

## Sources

Accessed 2026-11-29 by search-engine summary (pages not opened), unless marked.

- Geofabric V3x on data.gov.au: https://data.gov.au/data/dataset/australian-hydrological-geospatial-fabric-geofabric ; FTP resource https://data.gov.au/data/dataset/australian-hydrological-geospatial-fabric-geofabric/resource/53fc8e1f-0edb-4d9f-af62-da979a151740
- Geofabric SH Network V3.3 (Digital Atlas): https://digital.atlas.gov.au/datasets/04bc7e39de81444c81663f0bfe2adb90 ; map https://digital.atlas.gov.au/maps/cffa074a84f042dfa910fa9049a786e0
- Geofabric Surface Catchments (Digital Atlas): https://digital.atlas.gov.au/datasets/australian-hydrological-geospatial-fabric-surface-catchments
- Geofabric Product Guide V3.0: https://www.bom.gov.au/water/geofabric/documents/v3_0/ahgf_productguide_V3_0_release.pdf
- Geofabric Data Dictionary SH Network V2.1: https://www.bom.gov.au/water/geofabric/documents/v2_1/ahgf_data_dictionary_surface_network_V2_1_release.pdf
- Geofabric tutorial (NextDownID, flow-split table): https://www.bom.gov.au/water/geofabric/documents/v2_1/ahgf_Tutorial_Create_subset_of_Geofabric_data_v2_1_release.pdf
- Australian Water Information Dictionary, Geofabric: https://www.bom.gov.au/water/awid/product-water-data-geofabric.shtml
- Geofabric SH Network V2.1.1: https://data.gov.au/data/dataset/7bd1ca77-86d3-4e22-bc56-baccadf7bf42
- Stein, Hutchinson & Stein 2014, HESS 18, 1917: https://hess.copernicus.org/articles/18/1917/2014/
- GA Surface Hydrology Lines (National): https://data.gov.au/data/dataset/surface-hydrology-lines-national ; https://ecat.ga.gov.au/geonetwork/srv/api/records/12272f43-427a-5796-e053-10a3070a1c6d ; https://www.ga.gov.au/scientific-topics/water/national-surface-water-information
- Vicmap Hydro data model v3.0: https://www.land.vic.gov.au/__data/assets/pdf_file/0024/494511/Vicmap-Hydro-Data-Model.pdf ; product specification 6.3 https://www.land.vic.gov.au/__data/assets/word_doc/0025/494512/Vicmap-Hydro-Product-Specification-6.3.docx
- Vicmap Hydro watercourse line WFS: https://discover.data.vic.gov.au/dataset/vicmap-hydro-watercourse-line ; REST API https://researchdata.edu.au/vicmap-hydro-rest-api/1791255 ; FeatureServer https://services6.arcgis.com/GB33F62SbDxJjwEL/ArcGIS/rest/services/Vicmap_Hydro/FeatureServer (blocked here)
- Vicmap Reference Hydrography Hierarchy Table (CC BY 3.0 AU): https://data.gov.au/data/dataset/cdeff3bf-0a5e-48d7-8bdd-5b2753fd9207
- Overture Maps 2026-11-18.0 `theme=base/type=water` (read directly): s3://overturemaps-us-west-2/release/2026-11-18.0/
- Not accessed ([U]): NSW Spatial Services https://www.spatial.nsw.gov.au ; QSpatial https://qldspatial.information.qld.gov.au ; theLIST https://www.thelist.tas.gov.au ; Composite Gazetteer https://placenames.fsdf.org.au ; Digital Earth Australia https://www.dea.ga.gov.au ; data.sa.gov.au ; data.wa.gov.au ; data.act.gov.au
