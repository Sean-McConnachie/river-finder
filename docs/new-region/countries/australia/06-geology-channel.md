# Australia: geology and channel form (axis 06)

Pilot-country findings for rock type and channel form. Main axis report (requirements, class set, global fallbacks):
[`../../06-geology-channel.md`](../../06-geology-channel.md); NZ reference:
[`../new-zealand/06-geology-channel.md`](../new-zealand/06-geology-channel.md). Researched on 2026-11-29.

**Evidence marks.** **S** = confirmed by web-search results that quote or summarise the provider's page or
metadata record (the page itself could not be opened: this session's network only reaches NZ hosts). **UNVERIFIED** =
background knowledge, to check. Nothing here was probed live (no **V** facts in this file).

## 1. Recommendation

| Need | Use | Why |
|---|---|---|
| National, consistent background (every reach) | GA *Surface Geology of Australia 1:1M, 2012 edition* | one seamless legend for the whole continent, free download, CC BY 4.0 on the main record (S) |
| Reach-level lithology in whitewater country | the **state seamless maps**: NSW Seamless Geology, Victoria Seamless Geology 1:50k, Queensland Detailed surface (and solid) geology, Tasmania 1:25k with 1:250k infill | 1:25k-1:250k detail where the steep rivers are (the east coast ranges and Tasmania); all downloadable (S) |
| Bedrock under valley-fill | Queensland *Detailed solid geology*; elsewhere the nearest consolidated unit within 500 m (as proposed for NZ) | the NZ lesson: most runs sit on mapped cover at the midpoint |
| Channel form | 1 m LiDAR sections where state LiDAR exists (terrain axis); **NSW River Styles** (confinement, River Style) to validate the reach types | River Styles is a state-wide expert geomorphic classification (S) |
| Covariates | MrVBF (valley-bottom flatness, CSIRO), Weathering Intensity Index (GA) | national grids; deep weathering changes how "hard" a granite behaves |

Pilot priority by whitewater (UNVERIFIED, for the known-runs axis to confirm): NSW (Snowy, Nymboida and the
New England escarpment rivers, Shoalhaven), Victoria (Mitta Mitta, Kiewa, Thomson, Mitchell), Queensland (Tully,
North Johnstone, Barron, Russell), Tasmania (Franklin, Gordon, Picton, Huon, Mersey, Leven). SA, WA and NT have
little whitewater; their data are listed for completeness. Several of these areas are basalt caps over older rock
(Barrington Tops, Ebor/New England, Atherton Tablelands; UNVERIFIED), the same setting as the NZ reference plateaus.

## 2. Datasets

### 2.1 National (Geoscience Australia)

| Name | Provider | URL | Coverage | Scale | Attributes / legend | Access | Vector download? | Licence + attribution | Dates |
|---|---|---|---|---|---|---|---|---|---|
| Surface Geology of Australia 1:1 million scale dataset, 2012 edition | Geoscience Australia (GA) | https://pid.geoscience.gov.au/dataset/ga/74619 ; data.gov.au https://data.gov.au/data/dataset/48fe9c9d-2f10-49d2-bd24-ac546662c4ec ; MapServer https://services.ga.gov.au/gis/rest/services/GA_Surface_Geology/MapServer (layer 11 `AUS_GA_1M_GUPoly_Lithology`) | Australia | 1:1M (displayed at scales larger than 1:1.5M) | "surface geological units (outcrop or near-outcrop bedrock and surficial regolith units)" (S); layer 11 fields include `objectid, mapsymbol, plotsymbol, typename, type_uri, geolhist, ...` (S, list truncated); GeoSciML-portrayal style URIs (`type_uri`), similar to the GNS fields (UNVERIFIED in detail) | FGDB, MapInfo TAB, SHP download; ArcGIS MapServer; WMS (S) | yes (S) | CC BY 4.0 on the main data.gov.au record; harvested copies (Oct 2025) say "Licence Not Specified" (S). Credit: "© Commonwealth of Australia (Geoscience Australia)" (UNVERIFIED wording) | 2012 edition; content of the 2010 edition with more complete attributes (S) |
| Surface Geology of Australia 1:2.5 million, 2012 edition (GeoCat 73140) | GA | https://data.gov.au/data/en/dataset/75716549-f6fe-4204-b4bf-64b1f8063e75 ; layer `AUS_GA_2500k_GUPoly_Lithology` / `..._Lithostratigraphy` (MapServer layer 3) | Australia | 1:2.5M-1:5M | units are stratigraphic supergroups, regional intrusive associations and regional metamorphic complexes; igneous units emphasise the dominant lithology, metamorphic units the facies and last metamorphic event (S) | FGDB, TAB, WMS (S) | yes (S) | data.gov.au "Not Specified", researchdata.edu.au CC BY 4.0 (S) | 2012 |
| Surface geology 1:1M plotted at 1:5M | GA | https://data.gov.au/data/dataset/5f0c8d3c-8234-4a1a-8a4a-64479b5ea407 | Australia | 1:5M plot | map product | PDF | no | as GA | |
| Weathering Intensity Index (Wilford 2012; revised model 2020) | GA | https://ecat.ga.gov.au/geonetwork/srv/api/records/d0b9c198-59fa-4db2-9486-a1dabb91549b ; https://data.gov.au/data/dataset/1dc994bd-3a54-4ce5-8fe8-2f2e85112f85 | Australia | ~100 m grid (from gamma-ray spectrometry and SRTM relief) (S) | index from fresh rock to highly weathered | download | grid | CC BY 4.0 per GA; data.gov.au "Not Specified" (S) | 2012, revised 2020 (S) |
| MrVBF (Multi-resolution Valley Bottom Flatness), 1" and 3" | CSIRO, via TERN | https://portal.tern.org.au/metadata/18e3186b-b513-547a-b92f-cb4f091a7c7d | Australia | 1 arc-second (~30 m), 3" | valley-bottom flatness index (Gallant & Dowling 2003): deposited valley floors vs confined channels | TERN download | grid | "© CSIRO 2012"; licence not stated in the results (S) -> **UNVERIFIED** (TERN products are usually CC BY 4.0) | 2012 |
| Soil and Landscape Grid of Australia | CSIRO / TERN | https://www.clw.csiro.au/aclep/soilandlandscapegrid/ (UNVERIFIED URL) | Australia | 90 m (3") | clay, sand, depth of soil, depth of regolith (UNVERIFIED) | WCS / download | grid | CC BY 4.0 (UNVERIFIED) | flow axis rather than this one |
| DEA Land Cover | GA (Digital Earth Australia) | https://www.dea.ga.gov.au/ (UNVERIFIED) | Australia | 25 m, annual | land cover (cultivated, natural, urban, water) | S3 / OWS | grid | CC BY 4.0 (UNVERIFIED) | urban / cleared share |

### 2.2 States and territories

| State | Dataset | Provider | URL | Scale | Attributes | Access | Vector download? | Licence (as found) | Notes |
|---|---|---|---|---|---|---|---|---|---|
| **NSW** | NSW Seamless Geology, Data Package v2.5 (May 2025, 7th update); v2.6 metadata exists; WFS labelled v2.4 | Geological Survey of NSW (GSNSW) | https://www.resources.nsw.gov.au/geological-survey/projects/nsw-seamless-geology-project ; product https://search.geoscience.nsw.gov.au/product/9232 ; https://data.nsw.gov.au/data/en/dataset/nsw-seamless-geology | compiled from detailed mapping (nominal 1:25k-1:250k: **UNVERIFIED**) | rock units, boundaries, faults (UNVERIFIED layer list) | free download "in a variety of formats including GIS"; WFS (S) | yes (S) | v2.6 metadata: **CC BY 4.0**; data.nsw.gov.au "cc-by"; data.gov.au mirror: CC BY 3.0 AU (S) | the reach-level map for NSW; check whether ACT is included (UNVERIFIED) |
| **NSW** | NSW River Styles spatial dataset | NSW Department of Climate Change, Energy, the Environment and Water (water.dpie / SEED) | https://data.nsw.gov.au/data/dataset/22b6f147-fb5e-4c59-bc7c-0f18bb55a86c ; MapServer https://spatial.industry.nsw.gov.au/arcgis/rest/services/PUBLIC/NSW_RiverStyles/MapServer ; companion doc https://water.dpie.nsw.gov.au/__data/assets/pdf_file/0010/574489/nsw-river-styles-spatial-dataset-companion-document.pdf | > 220,000 km of river (S) | per reach: River Style, valley setting by confinement ("a primary control on river adjustments"), geomorphic condition, recovery potential, management priority (S) | download, ArcGIS MapServer (S) | yes (S) | "Creative Commons Attribution" on data.nsw.gov.au; exact version not confirmed (S) | confinement classes after Fryirs et al. 2016 (confined, partly confined, laterally unconfined; thresholds UNVERIFIED) |
| **ACT** | Canberra NSW and ACT 1:100 000 geological map | GA / GSNSW | https://data.gov.au/data/dataset/2d32976a-7dbd-40d7-a9aa-3be3aad58261 | 1:100k | map sheet | download (S) | UNVERIFIED | UNVERIFIED | little whitewater (Cotter, Murrumbidgee) |
| **VIC** | Seamless Geology, `SG_GEOLOGICAL_UNIT_250K` and `SG_GEOLOGICAL_UNIT_50K` | Geological Survey of Victoria (GSV, Department of Energy, Environment and Climate Action) | 250K: https://metashare.maps.vic.gov.au/geonetwork/srv/api/records/d6f410a9-57a4-5414-9c22-0360328a02ef ; WFS https://discover.data.vic.gov.au/dataset/geological-units-represented-as-two-dimensional-polygons-1-250000/resource/5320a2ef-be3d-4011-ac53-db32c5a99b66 ; 50K WFS https://www.data.gov.au/data/en/dataset/geological-units-represented-as-two-dimensional-polygons-1-50000/resource/cafe203f-03ee-4231-a022-eaa109d0d8a6 | 1:250k (stated horizontal accuracy 2,500 m) and 1:50k (S) | stratigraphic units to formation level (250K; S); lithology fields UNVERIFIED | WFS on the Victorian open-data GeoServer; listings updated July 2026 (S) | yes (WFS) (S) | DataVic: **CC BY 4.0**; the metadata record: "Crown copyright (State of Victoria) ... required to enter into a licence agreement"; data.gov.au lists the 50K WFS as CC BY 3.0 AU (S) | use the 50K layer; the older "Geological polygons (1:250,000)" and "rock types (1:100,000)" datasets are superseded (S) |
| **QLD** | Detailed surface geology - Queensland; **Detailed solid geology - Queensland** | Geological Survey of Queensland (GSQ) | https://data.gov.au/data/dataset/queensland-geology-series/resource/ec1fc59f-b917-4c59-8824-e33d8dd8020a (surface) ; .../resource/268ecfd6-9a9d-4c52-a4a0-b48b742c6992 (solid) ; https://www.business.qld.gov.au/industries/mining-energy-water/resources/geoscience-information/digital-data/geological-mapping | detailed (1:100k-1:250k series: **UNVERIFIED**) | polygons of geological units (S); solid = bedrock with Cenozoic cover removed (UNVERIFIED definition) | GSQ Open Data Portal (free, no registration) and QSpatial (S) | yes (S) | **CC BY 4.0** per the GA catalogue record (S, secondary) | the solid layer directly gives bedrock under valley-fill |
| **TAS** | 1:25 000 geology (~50 % of Tasmania); 1:250 000; 1:500 000; 1:100 000 simplified maps | Mineral Resources Tasmania (MRT) | https://www.mrt.tas.gov.au/products/digital_data/data_downloads/geology_of_tasmania ; MapServer https://data.stategrowth.tas.gov.au/ags/rest/services/MRT/GeologyLIST/MapServer and .../MRT/Geology_Tasmania/MapServer | 1:25k (half the state), 1:250k (all) (S) | 1:25k layers: outcrops, faults, contacts, other linear features, geology units (S) | download in GDA94 MGA zone 55 as SHP, MapInfo, FGDB, GeoPackage; ArcGIS MapServer (S) | yes (S) | MRT: **CC BY 3.0 AU** for its data; data.gov.au "Not Specified" (S) | mixed scale: 1:25k where it exists, 1:250k elsewhere; record `resscale` per polygon |
| **SA** | 100K Geology - surface geology (mesac1026); statewide 1:100k and 1:2M | Geological Survey of South Australia (SARIG) | https://catalog.sarig.sa.gov.au/dataset/mesac1026 ; https://www.energymining.sa.gov.au/industry/geological-survey/geoscientific-data/maps | 1:100k, 1:2M (S) | surface geology mapsheets | SARIG (S) | UNVERIFIED | **UNVERIFIED** (no licence field seen) | little whitewater |
| **WA** | 1:500 000 State interpreted bedrock geology (DMIRS-016); 1:500 000 State Cenozoic geology (DMIRS-078); interpreted bedrock 1:100 000 (DMIRS-038); 1:2.5M (DMIRS-014) | Geological Survey of Western Australia (GSWA) | https://catalogue.data.wa.gov.au/dataset/1-500-000-state-interpreted-bedrock-geology-dmirs-016 ; https://catalogue.data.wa.gov.au/dataset/1-500-000-state-cenozoic-geology-dmirs-078 ; https://data.gov.au/data/dataset/4085f88a-4c51-426b-bbf8-1944aa980a22 | 1:500k, 1:100k (S) | separate **bedrock** and **Cenozoic** layers; lookup tables (S) | Data and Software Centre download (S) | yes (S) | DMIRS-078: CC BY 3.0 AU; DMIRS-016 licence not shown (S) | bedrock / cover split is the model to copy; little whitewater |
| **NT** | 1:250 000 geology, regional maps | Northern Territory Geological Survey (NTGS) | GEMIS / STRIKE (UNVERIFIED) | 1:250k (UNVERIFIED) | | UNVERIFIED | UNVERIFIED | CC BY 4.0 (UNVERIFIED) | little whitewater (Katherine, Douglas: seasonal) |

Other channel-form or condition data (all **UNVERIFIED**, to check if a pilot goes there): Victoria's Index of
Stream Condition (physical-form sub-index), Tasmania's CFEV (Conservation of Freshwater Ecosystem Values) database,
Queensland wetland and riverine mapping, and the national BoM Geofabric (hydrography axis). A national karst layer
was not found; karst comes from limestone and dolomite units in the maps, or from WOKAM (main report).

## 3. Gaps and fallbacks

| Gap | Fallback |
|---|---|
| No single detailed national map | GA 1:1M for national features; state maps for the pilot states; harmonise both into `rf_lith` (main report 3.2) |
| Bedrock under valley-fill | QLD solid geology; WA interpreted bedrock; elsewhere nearest consolidated unit within 500 m |
| Licence statements that disagree | the provider's own licence page; ask GSV about its "licence agreement" line before publishing derived Victorian data |
| Channel form outside NSW | 1 m LiDAR sections (state LiDAR, terrain axis); MrVBF for confinement everywhere |
| Rock strength | `strength` defaults per class, corrected by the Weathering Intensity Index (deeply weathered granite is not a slab) |
| Hydraulic geometry for confinement | recalibrate `BANKFULL_A` from 1 m water widths or from River Styles confinement in NSW |

## 4. Gotchas

1. **State seams on whitewater rivers.** The upper Murray is the NSW-Victoria border, the Snowy runs from NSW into
   Victoria and the Border Ranges rivers cross NSW-Queensland: each side has its own map and legend. Expect class
   jumps at the border; test along those rivers.
2. **Mixed scale inside a state.** Tasmania is 1:25k on about half the state and 1:250k elsewhere; Victoria offers
   250K (2,500 m stated accuracy) and 50K. Record the source scale per polygon and do not mix the two in one feature.
3. **Regolith is mapped.** The GA 1:1M units include "surficial regolith units" (S): laterite, colluvium and
   alluvium cover valley floors and plateaus.
4. **Heterogeneous national units.** At 1:2.5M the units are supergroups and intrusive associations (S); one polygon
   can hold sandstone, shale and volcanics.
5. **Deep weathering.** Old, weathered landscapes make granite and basalt weak near the surface; a lithology-only
   strength class overstates hardness. Use the Weathering Intensity Index.
6. **Licences differ by portal.** GA, NSW, Victoria and Tasmania records disagree (CC BY 4.0, CC BY 3.0 AU, "Not
   Specified", Crown copyright with licence agreement). CC BY 3.0 AU and 4.0 both fit the site; the Victorian
   licence-agreement line does not, until clarified.
7. **Datums and zones.** State data come in GDA94 or GDA2020 and MGA zones 54-56 (Tasmania MGA 55); ~1.8 m between
   the datums, irrelevant for geology polygons but not for 1 m section alignment (terrain axis).
8. **Flashy and ephemeral rivers.** In much of Australia the mean annual flood is set by rare large events; a
   bankfull width of 4.0 x MAF^0.5 (NZ) will not hold. The confinement classes and the style-matched metric need a
   local calibration (flow axis).
9. **Karst.** Tasmania's limestone (for example Mole Creek, Florentine; UNVERIFIED) hosts sinking streams; flag them
   for the flow axis.

## 5. Open questions

| # | Question |
|---|---|
| AU1 | Which states first? (Proposal: NSW and Tasmania; both have detailed downloadable maps, and NSW has River Styles.) |
| AU2 | Accept CC BY 3.0 AU (Tasmania, WA Cenozoic) alongside CC BY 4.0? Ask GSV to confirm that the DataVic CC BY 4.0 licence applies (the metadata record says a licence agreement is needed)? |
| AU3 | Use Queensland's solid geology (and WA's interpreted bedrock) as the "bed rock" in those states, and the nearest-bedrock rule elsewhere, or one rule everywhere for consistency? |
| AU4 | Use NSW River Styles as an external check of the MB1997 styles and of the confinement constant? |
| AU5 | Allow the hosts `services.ga.gov.au`, `data.gov.au`, `search.geoscience.nsw.gov.au`, `discover.data.vic.gov.au`, `opendata.maps.vic.gov.au` (UNVERIFIED host name), `geoscience.data.qld.gov.au` (UNVERIFIED), `www.mrt.tas.gov.au` and `data.stategrowth.tas.gov.au` in a later session, to verify fields and licences? |

## 6. Sources (accessed 2026-11-29; all **S** unless marked)

- GA 1:1M: https://data.gov.au/data/dataset/48fe9c9d-2f10-49d2-bd24-ac546662c4ec ;
  https://ecat.ga.gov.au/geonetwork/srv/api/records/c8856c41-0d5b-2b1d-e044-00144fdd4fa6 ;
  https://www.ga.gov.au/about/projects/resources/continental-geology ;
  https://services.ga.gov.au/gis/rest/services/GA_Surface_Geology/MapServer/11 ;
  https://portal.auscope.org.au/geonetwork/srv/api/records/851129671ee057008231d269b71fc62413a847eb
- GA 1:2.5M: https://data.gov.au/data/en/dataset/75716549-f6fe-4204-b4bf-64b1f8063e75 ;
  https://data.gov.au/data/dataset/4a91fff8-ed51-4994-b358-066497e25c8c ;
  https://services.ga.gov.au/gis/rest/services/GA_Surface_Geology/MapServer/3 ; https://researchdata.edu.au/aus-ga-2500k-gupoly-lithology/false
- GA 1:5M plot: https://data.gov.au/data/dataset/5f0c8d3c-8234-4a1a-8a4a-64479b5ea407
- NSW Seamless Geology: https://www.resources.nsw.gov.au/geological-survey/projects/nsw-seamless-geology-project ;
  https://data.nsw.gov.au/data/en/dataset/nsw-seamless-geology ; https://data.gov.au/data/dataset/nsw-nsw-seamless-geology ;
  https://geonetwork.geoscience.nsw.gov.au/geonetwork/srv/api/records/8e537fe7-7d48-4ead-8fd0-0d83d765a8ab
- NSW River Styles: https://data.nsw.gov.au/data/dataset/22b6f147-fb5e-4c59-bc7c-0f18bb55a86c ;
  https://data.gov.au/data/dataset/06fb694b-d2f1-4338-ab65-a707c02f11d7 ;
  https://spatial.industry.nsw.gov.au/arcgis/rest/services/PUBLIC/NSW_RiverStyles/MapServer/layers ;
  https://water.dpie.nsw.gov.au/__data/assets/pdf_file/0010/574489/nsw-river-styles-spatial-dataset-companion-document.pdf ;
  https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7822514/
- Victoria: https://metashare.maps.vic.gov.au/geonetwork/srv/api/records/d6f410a9-57a4-5414-9c22-0360328a02ef ;
  https://discover.data.vic.gov.au/dataset/geological-units-represented-as-two-dimensional-polygons-1-250000/resource/5320a2ef-be3d-4011-ac53-db32c5a99b66 ;
  https://www.data.gov.au/data/en/dataset/geological-units-represented-as-two-dimensional-polygons-1-50000/resource/cafe203f-03ee-4231-a022-eaa109d0d8a6 ;
  https://discover.data.vic.gov.au/dataset/geological-polygons-1-250000
- Queensland: https://data.gov.au/data/dataset/queensland-geology-series/resource/ec1fc59f-b917-4c59-8824-e33d8dd8020a ;
  https://data.gov.au/data/dataset/queensland-geology-series/resource/268ecfd6-9a9d-4c52-a4a0-b48b742c6992 ;
  https://www.business.qld.gov.au/industries/mining-energy-water/resources/geoscience-information/digital-data/geological-mapping ;
  https://ecat.ga.gov.au/geonetwork/srv/api/records/5c780143-36dc-4317-ba90-f74fbc4d4d63
- Tasmania: https://www.mrt.tas.gov.au/products/digital_data/data_downloads/geology_of_tasmania ;
  https://mrt.tas.gov.au/products/geoscience_maps ; https://data.gov.au/data/dataset/001418e1-285a-4a55-a3dc-20f918079a25 ;
  https://data.stategrowth.tas.gov.au/ags/rest/services/MRT/GeologyLIST/MapServer
- South Australia: https://catalog.sarig.sa.gov.au/dataset/mesac1026 ; https://www.energymining.sa.gov.au/industry/geological-survey/geoscientific-data/maps
- Western Australia: https://catalogue.data.wa.gov.au/dataset/1-500-000-state-interpreted-bedrock-geology-dmirs-016 ;
  https://catalogue.data.wa.gov.au/dataset/1-500-000-state-cenozoic-geology-dmirs-078 ;
  https://www.wa.gov.au/organisation/geological-survey-of-western-australia/state-maps-and-statewide-datasets
- ACT: https://data.gov.au/data/dataset/2d32976a-7dbd-40d7-a9aa-3be3aad58261
- MrVBF: https://portal.tern.org.au/metadata/18e3186b-b513-547a-b92f-cb4f091a7c7d
- Weathering intensity: https://ecat.ga.gov.au/geonetwork/srv/api/records/d0b9c198-59fa-4db2-9486-a1dabb91549b ;
  https://researchdata.edu.au/weathering-intensity-model-australia/1361069
- Literature (UNVERIFIED citations): Gallant & Dowling (2003) WRR 39(12) 1347; Wilford (2012) Geoderma 183-184,
  124-142; Brierley & Fryirs (2005) River Styles; Fryirs, Wheaton & Brierley (2016) ESPL 41, 701-710.
