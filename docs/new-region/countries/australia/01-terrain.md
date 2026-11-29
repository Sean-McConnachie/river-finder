# Australia: 01 Terrain (DEMs and LiDAR)

Axis 01 of the new-region playbook for Australia. It stands alone. The main axis report is
[`../../01-terrain.md`](../../01-terrain.md) and the New Zealand reference is
[`../new-zealand/01-terrain.md`](../new-zealand/01-terrain.md). Researched on 2026-11-29.

**How far this was verified.** The session's network allowlist blocked the provider sites (elevation.fsdf.org.au,
ga.gov.au, data.gov.au and the state portals), and the shared web-search budget ran out partway through. The marks:

- **[probe]**: read directly in this session from public S3 (`dea-public-data`, `elvis.ga.gov.au`).
- **[search]**: taken from search-engine extracts of the named page on 2026-11-29. The page itself was not opened.
- **[UNVERIFIED]**: from prior knowledge (to mid-2026) or a secondary source. The reason is given each time.

Every [search] and [UNVERIFIED] row must be confirmed on the provider's page before any pipeline work.

## 1. Recommendation

| Tier | Source | Use | Why |
|---|---|---|---|
| A: primary, where it exists and the licence allows | State and territory LiDAR DEMs (1 m, some 2 m) and classified point clouds, ordered through **ELVIS** (Elevation and Depth, Foundation Spatial Data) | Routing at 2 m, profiles and 1 m sections, as in NZ | Bare-earth LiDAR. Most holdings are free under Creative Commons Attribution [search]. Coverage is project-based, not national. The licence differs by state and by dataset (§3). |
| B: national fallback and continental scan | GA **SRTM-derived 1 Second DEM-H** (hydrologically enforced), 1" (~30 m) | Catchment areas and a national pre-scan; fallback in LiDAR gaps with the NZ seam rule | CC BY 4.0. One 38.4 GB COG on public S3 that streams like the NZ data [probe]. Hydro-enforced, so it routes cleanly at 30 m. |
| B': mid-tier fallback | GA **DEM of Australia derived from LiDAR, 5 m** (about 236 surveys, 2001-2015) and the **HDEM 5 m** (hydrologically enforced) | Fills gaps where no newer state LiDAR is free | LiDAR-derived and CC BY 4.0 [search], but old (2001-2015) and mostly coastal or populated areas |
| C: cross-check only | Copernicus GLO-30 (DSM), FABDEM (bare-earth, non-commercial) | QA; FABDEM only if the owner accepts its licence | GLO-30 is a radar DSM, biased by tall eucalypt and rain forest. FABDEM is CC BY-NC-SA: the share-alike clause would bind derived data. |

Do not route the whole continent at 2 m (7.69 M km2: about 30 times NZ). Scan nationally on DEM-H, then run the
NZ 1 m tile job only on the whitewater regions: the Tasmanian west and south-west, the Victorian and NSW Alps, the
NSW Great Dividing Range escarpment rivers and the Queensland Wet Tropics.

## 2. National and continental datasets

| Name | Provider | URL | Coverage | Resolution / accuracy | CRS / vertical | Format / access | Licence + attribution | Dates | Quirks |
|---|---|---|---|---|---|---|---|---|---|
| SRTM-derived 1 Second DEM v1.0: DEM, DEM-S (smoothed), **DEM-H** (hydrologically enforced) | Geoscience Australia (Gallant, Wilson, Dowling, Read, Inskeep 2011) | `s3://dea-public-data/projects/elevation/ga_srtm_dem1sv1_0/` (`dem1sv1_0.tif` 34.5 GB, `demh1sv1_0.tif` 38.4 GB, `dems1sv1_0.tif` 38.3 GB) [probe]; <http://pid.geoscience.gov.au/dataset/ga/72759> | Box 113-154 E, 10-44 S, all of Australia including Tasmania [probe] | 1" = 0.000277778 deg, 147,600 x 122,400 cells, float32 [probe]; vegetation offsets removed and voids filled [UNVERIFIED: prior knowledge of the GA product notes] | EPSG:4326; SRTM heights relative to EGM96 [UNVERIFIED] | One COG per variant, deflate, 512 x 512 blocks, overviews 2-256, nodata -3.4e38, `AREA_OR_POINT=Area` [probe]. Anonymous HTTPS range reads from `ap-southeast-2` [probe] | "Creative Commons Attribution 4.0 International Licence"; cite Gallant et al. 2011, Record 1, GA Canberra [probe: `README.txt`] | SRTM flown February 2000; released November 2011; COG made 2014-12-15 [probe] | The README says "This DEM is not a Digital Earth Australia product" [probe]. DEM-H enforcement method and stream source [UNVERIFIED] |
| DEM of Australia derived from LiDAR 5 Metre Grid | GA | <https://ecat.ga.gov.au/geonetwork/srv/api/records/22be4b55-2465-4320-e053-10a3070a5236>; data.gov.au `5afef0e3-...`; GEE `AU/GA/AUSTRALIA_5M_DEM` [search] | About 236 LiDAR surveys; "over 245,000 km2 (mainly populated areas)" [search: Earth Engine text] | 5 m bare earth | Downloads per **GDA94** UTM zone, e.g. "5m DEM GDA94 UTM zone 54 NSW QLD SA VIC", "zone 53 NT (341.1 MB)", "zone 52 NT (181.5 MB)" [search]; AHD [UNVERIFIED] | Zip per zone; WCS; MapServer. The old WMS was decommissioned on 2025-03-31 and replaced by a 2025 MapServer [search] | CC BY 4.0 on GA and researchdata.edu.au, DOI 10.26186/89644; data.gov.au says "Licence Not Specified" [search] | Surveys 2001-2015 [search] | Old. The GDA94 zone zips need reprojection to GDA2020 (about 1.8 m shift) |
| Hydrologically Enforced DEM (HDEM) 5 Metre Grid derived from LiDAR | GA | data.gov.au `6acf3d07-92c0-40eb-b859-d62415310175` [search: title only] | as the 5 m DEM [UNVERIFIED] | 5 m | as above | data.gov.au | [UNVERIFIED] | [UNVERIFIED] | Enforcement may move lines off the true channel (NZ lesson on burning lines) |
| DEM 25 Metre Grid of Australia derived from LiDAR | GA | data.gov.au `8f564629-c5b4-418c-85af-cc3c227567a5` [search] | LiDAR areas merged into a 1" national product [search] | 25 m | [UNVERIFIED] | data.gov.au | [UNVERIFIED] | Created October 2025 [search] | Possibly the newest national LiDAR compilation: check what surveys it holds |
| Australian National Elevation Data Collection | GA | data.gov.au `7ba6e446-422e-43fc-819c-7df6fafffc42` [search] | "selected areas of interest" [search] | various | various | data.gov.au | CC BY 4.0 [search] | | Collection record, not one grid |
| **ELVIS**: Elevation and Depth, Foundation Spatial Data | GA with the states and territories (ICSM) | <https://elevation.fsdf.org.au/> (blocked from this session) | Every jurisdiction's open holdings: LiDAR point clouds, DEMs, DSMs, bathymetry [search] | Mostly 1 m DEMs, some 2 m and 5 m; point density per project [UNVERIFIED] | Native survey CRS (GDA94 or GDA2020, MGA zone); AHD | Draw an area of interest, choose datasets, ELVIS prepares zip downloads; FME Cloud on AWS [search]. S3 bucket `elvis.ga.gov.au` exists (anonymous listing denied, 403) [probe]. Limit "15 GB per request" [UNVERIFIED: secondary blog] | "Most of the data available in ELVIS is licensed under Creative Commons Attribution" [search: GA page]; per-dataset licence | Continuous | No STAC or COG: a download, convert and delete stage is needed (§5). No documented public API [search found none] |
| Copernicus DEM GLO-30 / GLO-90 | ESA, Airbus, DLR | `s3://copernicus-dem-30m/` [probe] | Global | 1" (DSM), LE90 < 4 m [search] | EPSG:4326, EGM2008 (EPSG:3855) [probe: tile XML] | COG per 1 x 1 deg [probe] | Copernicus WorldDEM-30 licence, free, attribution "© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved" [probe: `eula_F.pdf`] | TanDEM-X 2011-2015 [search] | DSM: tree height in Tasmanian and Gippsland forests and the Wet Tropics; `AREA_OR_POINT=Point` [probe] |
| AUSGeoid2020; AGQG / AVWS | GA / ICSM | <https://www.ga.gov.au/scientific-topics/positioning-navigation/geodesy/ahdgm> [search] | national | grids | AUSGeoid2020: ellipsoid to AHD; AVWS (from 2020-01-01) differs from it by -1 to +1 m [search] | | | | AHD is still the legal datum [search] |

## 3. States and territories

All [search] unless marked. Whitewater relevance comes from prior knowledge [UNVERIFIED], for orientation only.

| Jurisdiction | Custodian, portal | LiDAR / DEM holdings | Licence | Access | Whitewater relevance | Status |
|---|---|---|---|---|---|---|
| **NSW** | DCS Spatial Services; <https://www.spatial.nsw.gov.au/what_we_do/the_natural_environment/elevation_and_depth> | Multi-resolution statewide elevation. LiDAR captured "at various densities over specific project extents", so project-based, not statewide. DEMs from LiDAR at 1 m or 2 m, photogrammetric DEMs at 5 m. Point clouds as LAZ (LAS 1.4, PDRF 8). 2022-23 LiDAR and 1 m DEM over ~250,000 ha in 27 state forests | **Conflicting**: CC BY 3.0 AU on the DEM and point-cloud records, "Creative Commons Attribution" or "Not Specified" elsewhere; none states CC BY 4.0 | Free through ELVIS | High: Nymboida, Mann, Clarence, Gwydir, Shoalhaven, Barrington, Tumut, Snowy and Murray headwaters [UNVERIFIED] | Coverage % of mountain land unknown: check the ELVIS coverage layer |
| **Victoria** | DEECA / Land Use Victoria; <https://www.land.vic.gov.au/maps-and-spatial/imagery/elevation-data> | **Vicmap 10 m DEM** statewide (older products plus LiDAR). The LiDAR DEM collection covers ~60 % of the land area and ~99 % of the populated area. Digital Twin Victoria LiDAR 2021-24; Victorian Rivers LiDAR 2009-10 | 10 m DEM: "a Creative Commons license" (version not stated). 1 m DEM: footprints CC BY 3.0 AU; a free "Sample Service" gives snippets only. **Point clouds are licensed** (Data Access Licence Agreements, fees by extent). One secondary source says the Victorian data in ELVIS are CC BY-NC [UNVERIFIED] | DataVic, ELVIS; LiDAR for private users through resellers (Coordinated Imagery Program) | High: Mitta Mitta, Kiewa, Mitchell, Thomson, Howqua, Big River, Snowy [UNVERIFIED] | The most restrictive state for 1 m data. Check whether the 1 m DEM itself is open |
| **Queensland** | Department of Resources / QSpatial; <https://www.business.qld.gov.au/running-business/support-services/mapping-data-imagery/imagery/airborne-lidar-data> | LiDAR 1 m DEM, 5 m, 1 m / 5 m / 25 m contours; "Queensland Elevation DEM Public Time Series Service" and a "CLP Restricted" one (ImageServer) | LiDAR **older than 3 years is free** in ELVIS; newer LiDAR is sold (spatial imagery subscription). Licences mixed: CC BY 4.0 (contour package), CC BY 3.0 AU (extents, DEM services) | ELVIS; ImageServer | Medium-high: Tully, Barron, North Johnstone, Russell, Mulgrave [UNVERIFIED] | The 3-year rule means the newest flights (e.g. after floods) are not free |
| **Tasmania** | Land Tasmania / theLIST; <https://listdata.thelist.tas.gov.au/public/> | **Tasmania 2 m DEM**: ~65 % LiDAR-derived, 10 m elsewhere. LIST 25 m DEM. LiDAR Coverage Index (latest; "All Projects" referenced to December 2024). Some 1 m DEMs (Mt Wellington, Forestry Tasmania). Climate Futures LiDAR (Mt Wellington, Brighton, Meander Valley, coasts). **Hydro Tasmania LiDAR**: public index, data on request from Hydro Tasmania | Many LIST records "Not Specified". A community COG copy of the 2 m DEM (source.coop `alexgleith/tasmania-dem-2m`) states CC BY 3.0 AU, credit "The LIST © State of Tasmania" | theLIST web services and `listdata` downloads; ELVIS | **Very high**: Franklin, Gordon, Collingwood, Picton, Huon, Weld, Mersey, Forth, Leven, North Esk [UNVERIFIED] | LiDAR over the south-west wilderness was not found: likely the 10 m part of the 2 m DEM. Many rivers are hydro-regulated (axis 07) |
| **South Australia** | DIT / Location SA; SA records in ELVIS | LiDAR point clouds and DTMs uploaded to ELVIS "under a CC-BY license"; GA 5 m DEM | CC BY (version conflicts: CC BY 3.0 AU on the data.gov.au mirror) | ELVIS | Low | |
| **Western Australia** | Landgate; <https://catalogue.data.wa.gov.au/dataset/lidar> | "Capture WA" LiDAR | "Custom (Other)": some resources open to all, others "subject to payment" | Landgate | Low (Murray near Dwellingup, Collie) [UNVERIFIED] | Check per survey |
| **Northern Territory** | DLPE / NTG | GA 5 m DEM in UTM 52 and 53 zips; National Water Grid LiDAR of key NT rivers (download not found) | DLPE spatial data "free of charge ... under the Creative Commons License" (2017 page) | Data server with a guest login; data requests by email | Very low | |
| **ACT** | ACT Planning / ACTmapi; <https://www.planning.act.gov.au/professionals/survey-spatial/spatial-information/lidar-data> | LiDAR 2015 and 2020 over the whole ACT | **CC BY 4.0**, credit "(c) Australian Capital Territory and Aerometrex Limited" | ELVIS | Low-medium (Cotter, Murrumbidgee) [UNVERIFIED] | |

## 4. Datums and CRS

| Item | Australia | Consequence for the pipeline |
|---|---|---|
| Horizontal | GDA2020 (current) and GDA94 (older surveys, GA 5 m zips). The two differ by about 1.5-1.8 m [UNVERIFIED: commonly quoted value] | Reproject the GDA94 sources. A 1.8 m shift moves a 2 m channel by one cell and spoils seams between surveys |
| Projection | MGA zones 49-56 (UTM). Tasmania 55; Victoria 54-55; NSW 54-56; Queensland 54-56 [UNVERIFIED: zone extents] | Process each region in its own MGA zone (conformal, like NZTM). A national equal-area grid (GDA2020 Australian Albers) is not conformal: the distances used for gradients distort |
| Vertical | AHD71 on the mainland and **AHD (Tasmania) 1983**, a separate datum [UNVERIFIED]. AUSGeoid2020 converts GDA2020 ellipsoidal heights to AHD; AVWS is a newer surface, -1 to +1 m from it [search] | Keep one datum per region. The NZ thresholds `SEA_MAX_Z` (10 m) and `TIDAL_MAX_M` (1 m) assume heights near mean sea level: fine for AHD |
| Global fallbacks | SRTM / DEM-H: EGM96 [UNVERIFIED]; Copernicus: EGM2008 [probe] | Datum offsets of decimetres add to the DSM and SRTM biases at seams; the NZ seam rule absorbs both |

## 5. Access mechanics and volumes

- **DEM-H streams like NZ.** One COG on `dea-public-data` (Sydney region), 512 blocks, anonymous range reads [probe].
  The NZ reader (`lidarpipe.stream`) can read it unchanged once the CRS is configurable.
- **ELVIS does not stream.** You order an area, then download zipped tiles (GeoTIFF / ASCII grid / LAZ by product)
  [search]. The NZ design ("nothing at 1 m reaches the disk") becomes: order, download, convert to a local COG mosaic
  (LERC 1 mm, 512 blocks), stream, delete. Disk is the constraint. At NZ's ratio (1.6 MB per km2 at 1 m, LERC 1 mm),
  Tasmania (68,400 km2) is ~110 GB; the Victorian LiDAR area (~60 % of 227,400 km2) ~220 GB; NSW, if fully covered,
  ~1.3 TB. Delivered zips are larger: float32 GeoTIFF or ASCII is 2-10x [UNVERIFIED: depends on format].
- **Point clouds**: LAZ at typical densities is tens of MB per km2 (~3-6 bytes per point [UNVERIFIED]). Only needed
  if a state offers no DEM, or for canopy work.
- **Compute**: NZ ran ~26 h for 258,000 km2 on 4 cores. A whitewater-region set of ~250,000 km2 is similar, plus the
  download time.

## 6. Coverage gaps and fallbacks

- The national LiDAR picture is a patchwork: GA 5 m (2001-2015, ~245,000 km2) plus newer state projects. No national
  coverage percentage was found [search]. **Step 1 of any pilot**: download the ELVIS coverage index (and Tasmania's
  LiDAR Coverage Index, Vicmap 1 m footprints, the Queensland elevation data extents) and compute, as
  `lidar coverage` did for NZ, the share of mountain reach km under free 1-2 m LiDAR.
- Expected gaps, from prior knowledge [UNVERIFIED]: the Tasmanian south-west wilderness, high country in national
  parks, and Victorian areas outside the open licence. There, DEM-H plus the seam rule, with `dem_source` flags. The
  1 m section features (`x1_*`) are then missing, as on NZ's 8 m reaches.

## 7. Gotchas

1. **Licences vary by state and by dataset**: CC BY 4.0, CC BY 3.0 AU, "Not Specified", CC BY-NC (Victoria,
   secondary source), paid (Queensland < 3 years, WA, Victorian point clouds), on request (Hydro Tasmania). Record
   the licence per survey, as NZ records the survey, and build attribution per jurisdiction.
2. **No streaming access to the LiDAR**: see §5. Plan disk and download time. A 15 GB per-order cap is reported
   [UNVERIFIED].
3. **GDA94 and GDA2020 mixed**: GA's 5 m zips are GDA94 UTM; recent state data are GDA2020.
4. **Tasmania has its own AHD.** Do not mix it with mainland heights. There are no shared catchments with the
   mainland, so this is harmless if each region is processed on its own.
5. **Tall forest**: Tasmanian and Victorian mountain ash and Wet Tropics rain forest. Radar and optical DSMs
   (SRTM, Copernicus, AW3D30) are tens of metres high there. GA's DEM-H removed vegetation offsets only
   approximately [UNVERIFIED]. Never route a gorge on GLO-30.
6. **Hydro-enforcement vs the NZ "no burn" lesson**: at 30 m, DEM-H's enforcement is a help. At 2 m LiDAR, do not
   burn mapped streams (NZ rf-3ri.7).
7. **Pixel conventions differ**: DEM-H `AREA_OR_POINT=Area`, Copernicus `Point` [probe]. Mixing them shifts the
   grid by half a cell (15 m).
8. **Old data and big events**: GA 5 m is from 2001-2015; the 2019-20 bushfires, the 2022 NSW/Queensland floods and
   the 2016 Tasmanian floods changed channels [UNVERIFIED: events from prior knowledge]. Carry the survey year
   (`lidar_year`).
9. **Water conventions per project**: hydro-flattening, interpolation or voids differ by vendor and year
   [UNVERIFIED]. Recalibrate `lidarpipe.water_flags` and the lake-hole rules per survey before trusting
   `water_*_share`, the riser rule or the lake fill.
10. **Hydro schemes** (Tasmania, the Snowy scheme, Victoria's Kiewa): reservoirs give flattened lakes and fake
    falls at dams. Cross-axis 07.
11. **Coastal and tidal**: the sea mask needs a land layer. No 8 m land-only DEM exists, so use a coastline (e.g.
    GA's coastline or OSM) for `_mask_sea`.

## 8. Open questions for the owner

1. Pilot region: Tasmania (best whitewater density, weakest LiDAR in the wilderness, many hydro rivers), the
   Victorian and NSW Alps (mixed licences), or the NSW escarpment and Queensland Wet Tropics (likely best open
   LiDAR)?
2. Accept non-commercial terrain licences (Victoria if CC BY-NC; FABDEM, CC BY-NC-SA) given that the site is already
   non-commercial in NZ? Share-alike terms would then bind the published reach data.
3. Pay for or request restricted data (Queensland LiDAR under 3 years old, Hydro Tasmania, Victorian point clouds)?
4. Accept ~30 m DEM-H in the gaps (no 1 m section features there), or limit the model to LiDAR reaches?
5. Disk and machine: the ELVIS route needs hundreds of GB of transient storage per region, unlike NZ's streaming.

## 9. Sources (accessed 2026-11-29)

| Source | Status |
|---|---|
| `s3://dea-public-data/projects/elevation/ga_srtm_dem1sv1_0/` (`README.txt`, `dataset.yaml`, COG headers) <https://dea-public-data.s3.ap-southeast-2.amazonaws.com/projects/elevation/ga_srtm_dem1sv1_0/README.txt> | [probe] |
| `s3://elvis.ga.gov.au` (bucket exists, listing denied) | [probe] |
| Copernicus GLO-30 on `s3://copernicus-dem-30m/` (tile XML, `eula_F.pdf`) | [probe] |
| GA, About ELVIS: <https://www.ga.gov.au/scientific-topics/national-location-information/digital-elevation-data> | [search] |
| GA 5 m DEM: <https://ecat.ga.gov.au/geonetwork/srv/api/records/22be4b55-2465-4320-e053-10a3070a5236>, <https://data.gov.au/data/dataset/5afef0e3-2d0a-4f74-b336-0254179e628c>, <https://developers.google.com/earth-engine/datasets/catalog/AU_GA_AUSTRALIA_5M_DEM> | [search] |
| GA HDEM 5 m: <https://data.gov.au/data/dataset/6acf3d07-92c0-40eb-b859-d62415310175>; 25 m grid: <https://data.gov.au/data/dataset/8f564629-c5b4-418c-85af-cc3c227567a5>; National Elevation Data Collection: <https://data.gov.au/data/dataset/7ba6e446-422e-43fc-819c-7df6fafffc42> | [search] |
| NSW: <https://www.spatial.nsw.gov.au/what_we_do/the_natural_environment/elevation_and_depth>, <https://data.nsw.gov.au/data/dataset/nsw-foundation-spatial-data-framework-elevation-and-depth-point-cloud>, <https://www.spatial.nsw.gov.au/__data/assets/pdf_file/0004/218992/Elevation_Data_Product_Specs.pdf> | [search] |
| Victoria: <https://www.land.vic.gov.au/maps-and-spatial/spatial-data/vicmap-catalogue/vicmap-elevation>, <https://www.land.vic.gov.au/maps-and-spatial/imagery/elevation-data/major-lidar-projects>, <https://metashare.maps.vic.gov.au/geonetwork/srv/api/records/6b117598-ba99-5b90-bda7-e0a0d800b26f> | [search] |
| Victoria CC BY-NC claim: <https://geopera.com/blog/elvis-elevation-data> (secondary); 15 GB limit: <https://lidarvisor.com/download-elvis-australia/> (secondary) | [UNVERIFIED] |
| Queensland: <https://www.business.qld.gov.au/running-business/support-services/mapping-data-imagery/imagery/airborne-lidar-data>, <https://spatial-qld-support.atlassian.net/wiki/spaces/QSUITE/pages/260538373/Elevation+and+LiDAR>, <https://qldglobe.information.qld.gov.au/help-info/data.html> | [search] |
| Tasmania: <https://data.gov.au/data/dataset/lidar-coverage-index-latest>, <https://data.gov.au/data/dataset/dc463cd1-9b03-48fd-875b-a554f983e69a>, <https://data.gov.au/data/dataset/hydro-tasmania-lidar-index>, <https://source.coop/alexgleith/tasmania-dem-2m> | [search] |
| SA: <https://data.sa.gov.au/data/dataset/elvis-digital-elevation-model-imagery-catalog>; WA: <https://catalogue.data.wa.gov.au/dataset/lidar>; NT: <https://environment.nt.gov.au/natural-resource-management/info-systems/natural-resource-maps/spatial-data-requests>; ACT: <https://www.planning.act.gov.au/professionals/survey-spatial/spatial-information/lidar-data> | [search] |
| Datums: <https://www.ga.gov.au/scientific-topics/positioning-navigation/geodesy/ahdgm>, ICSM AVWS Technical Implementation Plan v1.6 <https://icsm.gov.au/sites/default/files/2021-09/AVWS%20Technical%20Implementation%20Plan_V1.6.pdf> | [search] |
| ELVIS on FME Cloud / AWS: <https://www.safe.com/presentations/elvis-version-2-delivering-high-resolution-elevation-data-via-fme-cloud-and-amazon-web-services> | [search] |

To finish verification, allow these hosts in the session network (or check them by hand): `elevation.fsdf.org.au`,
`www.ga.gov.au`, `ecat.ga.gov.au`, `data.gov.au`, `www.spatial.nsw.gov.au`, `www.land.vic.gov.au`,
`www.business.qld.gov.au`, `listdata.thelist.tas.gov.au`, `catalogue.data.wa.gov.au`, `source.coop`.
