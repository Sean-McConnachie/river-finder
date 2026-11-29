# Czechia: 01 Terrain (DEMs and LiDAR)

Axis 01 of the new-region playbook for Czechia. It stands alone. The main axis report is
[`../../01-terrain.md`](../../01-terrain.md) and the New Zealand reference is
[`../new-zealand/01-terrain.md`](../new-zealand/01-terrain.md). Researched on 2026-11-29.

> **Verification status: low.** The session's network allowlist blocked the ČÚZK sites (geoportal.cuzk.cz,
> atom.cuzk.gov.cz, ags.cuzk.cz), and the shared web-search budget ran out before this country was reached. The
> product facts below therefore come from **prior knowledge (training data to mid-2026), marked [UNVERIFIED]**.
> Only the Copernicus and EU facts were checked: **[probe]** read directly from public S3; **[search]** from search
> extracts. §9 says exactly what to confirm.

## 1. Recommendation

| Tier | Source | Use | Why |
|---|---|---|---|
| A: primary | ČÚZK **DMR 5G** (bare-earth ground points from the 2009-2013 national airborne laser scan), gridded to 1 m | Routing at 2 m, 1 m profiles, steps and sections | The whole country, bare earth, one producer, one survey programme, open (CC BY 4.0 since 2023-07-01) [all UNVERIFIED]. The best match to the NZ setup in Europe, apart from its age and density |
| A': pre-scan / fallback | ČÚZK **DMR 4G** (5 m grid from the same scan) | National catchment pre-scan; fallback where 5G is missing or broken | A ready grid, the same datum and survey, a few GB for the country [UNVERIFIED] |
| Optional | ČÚZK **DMP 1G** (surface model) | Canopy only (never routing) | [UNVERIFIED] |
| Check first | Any **newer national LiDAR** (a new campaign from about 2024, or an updated DMR 5G) | Would replace 2009-2013 data in areas changed by floods | Not known [UNVERIFIED]: open question |
| Cross-border | Neighbours' open DTMs or Copernicus GLO-30 | Headwaters in Austria, Germany, Poland | §6 |
| Not usable | Copernicus EEA-10 | | Eligible users only [search] |

## 2. Datasets

| Name | Provider | URL (expected) | Coverage | Resolution / accuracy | CRS / vertical | Format / access | Licence + attribution | Dates | Notes |
|---|---|---|---|---|---|---|---|---|---|
| **DMR 5G**: Digitální model reliéfu ČR 5. generace | ČÚZK (Czech Office for Surveying, Mapping and Cadastre); scan by ČÚZK, Ministry of Defence (VGHMÚř) and Ministry of Agriculture | <https://geoportal.cuzk.cz>; ATOM <https://atom.cuzk.gov.cz> | Czechia, 78,871 km2 | Irregular ground points (TIN), not a grid. Mean height error ~0.18 m in open terrain, ~0.3 m in forest. Point density low by today's standards (order of 1-2 points per m2 before ground filtering) | S-JTSK / Krovak East North (EPSG:5514); Bpv heights (Baltic Vertical Datum after adjustment, EPSG:5705) | Bulk per map sheet (SM5 1:5,000 sheets, 2.5 x 2 km) as zipped point files (LAZ expected); WMS, WCS and ImageServer views (ags.cuzk.cz) | **CC BY 4.0, free since 2023-07-01** (ČÚZK open data); credit such as "© ČÚZK" | Flown 2009-2013 | Must be gridded (TIN to 1 m); no hydro-flattening; water areas without points |
| **DMR 4G** | ČÚZK | as above | Czechia | 5 m grid; mean height error ~0.3 m open, ~1 m forest | EPSG:5514; Bpv | per sheet; services | CC BY 4.0 since 2023-07-01 | 2009-2013 | Ready to route at 5 m |
| **DMP 1G**: digital surface model | ČÚZK | as above | Czechia | Irregular first-return points; ~0.4 m on well-defined objects, ~0.7 m on vegetation | EPSG:5514; Bpv | per sheet | CC BY 4.0 | 2009-2013 | Canopy only; vegetation has changed since (bark-beetle dieback) |
| ZABAGED altimetry (contours) | ČÚZK | | Czechia | contour lines | EPSG:5514; Bpv | | CC BY 4.0 | | Not needed |
| Copernicus DEM GLO-30 | ESA / Airbus / DLR | `s3://copernicus-dem-30m/`; tile `N50_00_E013_00` covers northern Bohemia [probe] | Global | DSM, LE90 < 4 m [search] | EPSG:4326; EGM2008 [probe] | COG on public S3 [probe] | Copernicus WorldDEM-30 licence, credit "© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved" [probe] | 2011-2015 [search] | Cross-border fallback only |

All DMR / DMP cells are [UNVERIFIED].

## 3. Datums and CRS

| Item | Czechia | Consequence |
|---|---|---|
| Horizontal | S-JTSK with the Krovak projection. **EPSG:5514** (East-North axes, negative coordinates: roughly x -900,000 to -430,000, y -1,230,000 to -930,000) and the older EPSG:2065 (South-West axes, positive). Data may also be offered in ETRS89-TM33 / UTM 33N [UNVERIFIED] | One conformal projection for the whole country: process natively in EPSG:5514 (no resampling), as NZ uses NZTM. Watch for axis order and sign. Krovak's scale error is small within the country [UNVERIFIED] |
| S-JTSK to ETRS89 | A 7-parameter shift is only good to about a metre; ČÚZK publishes a correction grid for S-JTSK/05 [UNVERIFIED] | Matters for overlays (OSM, aerial photos, guide points) and cross-border seams, not inside the DTM |
| Vertical | Bpv (normal heights on the Kronstadt datum), EPSG:5705 | Differs from EVRS / German DHHN2016 (Amsterdam) by about a decimetre or two [UNVERIFIED]. The NZ seam rule absorbs it at the border. The country is landlocked, so NZ's sea and tidal rules (`SEA_MAX_Z`, `TIDAL_MAX_M`) never fire |

## 4. Access mechanics and volumes

- Bulk downloads per SM5 sheet through ATOM feeds or the Geoportal: some 8,000+ sheets for the country
  [UNVERIFIED: estimate]. No COG and no STAC [UNVERIFIED].
- **Gridding is a new pipeline stage.** DMR 5G is a point set. Build a 1 m grid per sheet with a small overlap by
  linear TIN interpolation, write LERC (1 mm) COGs with 512 blocks, then stream them with the NZ reader. Keep a
  "distance to the nearest ground point" or "TIN edge length" band: under forest and on water the 1 m grid is
  interpolation, not measurement.
- Volumes, at NZ's 1.6 MB per km2 for a 1 m LERC COG: ~0.13 TB for the country. The DMR 5G points themselves are
  roughly 50-150 GB as LAZ [UNVERIFIED: estimate]. DMR 4G at 5 m is ~3 G cells, a few GB.
- Compute: ~80 full 32 km tile equivalents, ~8 h on the NZ machine.

## 5. What changes against the NZ pipeline

| NZ assumption | Czechia (expected) | Change needed |
|---|---|---|
| 1 m grid with mm precision (LERC 0.001 m) | Points, gridded by us | Gridding stage plus an interpolation mask |
| Water is hydro-flattened (8 neighbours within 2 mm) or planar (Laplacians < 1 cm) | No flattening; water areas have no ground points, so they become long TIN facets: **planar everywhere on water, and also under dense forest** | `water_flags` will call much forest ground "planar water". Derive water from mapped water bodies (axis 02) and use the TIN-edge band for reliability |
| Lake interiors are no-data holes with a flattened rim, filled at the rim level | Reservoirs (Lipno, Orlík, Slapy, Vranov, ...) are sloping TIN surfaces between shore points | Flatten lakes from water polygons at the shore level; the lake table still applies |
| Survey footprints with capture dates (STAC) | One programme, 2009-2013; sheet-level dates may exist [UNVERIFIED] | `lidar_year` from sheet metadata, if available |
| Fallback 8 m DEM over 15 % of the land | Inside Czechia no fallback is needed; only foreign headwaters | Seam rule only at the border |
| Point density not recorded | Low density, especially under forest | Expect weaker 1 m section features (bank angle, steep share) in forested gorges; compare with photos |

## 6. Coverage gaps, cross-border catchments and fallbacks

- No gaps inside Czechia [UNVERIFIED]. Czechia is a source country: most of its rivers rise inside it.
- Headwaters abroad [UNVERIFIED: from geography knowledge]: the Ohře / Eger (Fichtelgebirge, Bavaria), Lužnice /
  Lainsitz, Malše / Maltsch and Dyje / Thaya (Austria), and some Beskydy and Krkonoše border streams (Poland).
- Fallbacks: the neighbours' open DTMs (Bavaria and Saxony DGM1, see [`../germany/01-terrain.md`](../germany/01-terrain.md);
  Austrian ALS DTMs; Polish GUGiK NMT; Slovak ÚGKK DMR 5.0, all [UNVERIFIED]) or Copernicus GLO-30 with the NZ seam
  rule.

## 7. Gotchas

1. **Old data, big floods since**: the national scan is from 2009-2013. The September 2024 floods (storm Boris)
   reshaped channels in the Jeseníky and Beskydy: the Bělá, Opava, Bílá Opava and Desná [UNVERIFIED: events from
   prior knowledge]. Classic runs there may not match the DTM. Carry the survey year and flag reaches in the 2024
   flood areas (axis 04 can supply the footprint).
2. **Krovak sign and axis traps**: EPSG:5514 vs EPSG:2065 vs the ESRI codes; GIS tools differ in axis order.
   Confirm with one known point (e.g. a bridge) before anything else.
3. **Gridding artefacts**: TIN facets look like "planar water" to `lidarpipe.water_flags`; long edges across rivers
   flatten real rapids into planes. Step detection (`profile_steps`, steps of 1 m or more) is less reliable where
   ground points are sparse.
4. **Weirs (jezy) and mill races** are common. They look like 1-3 m falls in the profile. Cross-axis 07.
5. **Release-dependent runs**: much Czech whitewater runs on dam releases (e.g. below Lipno). The DTM shows the
   reservoir as a sloping plane and the dam as a huge step. Cross-axis 07.
6. **Licence**: CC BY 4.0 needs attribution on the site [UNVERIFIED: check ČÚZK's exact wording]. If the data
   came in before 2023-07-01 under older ČÚZK terms, re-download under the open terms.
7. **Two coordinate realisations** (S-JTSK and S-JTSK/05): mixing them gives offsets of about a metre in overlays,
   not in the DTM itself [UNVERIFIED].

## 8. Open questions for the owner

1. Accept 2009-2013 terrain (with a survey-year flag), or wait for, or pay for, newer LiDAR if ČÚZK has a new
   campaign?
2. Process natively in S-JTSK (simplest), or in ETRS89-LAEA (EPSG:3035) for a joint build with Germany?
3. How to treat reservoirs and release runs (a terrain question only in part: axes 04 and 07)?
4. Accept weaker 1 m section features in forested gorges, or restrict the section features to open-canopy reaches?

## 9. Verification to do, and sources

Not opened from this session (accessed 2026-11-29). On <https://geoportal.cuzk.cz> and the ATOM feeds
(<https://atom.cuzk.gov.cz>), confirm:

- the product descriptions of DMR 5G, DMR 4G and DMP 1G: accuracy, point density, delivery format (LAZ or text),
  CRS options (S-JTSK, ETRS89), tiles;
- the open-data terms (CC BY 4.0 from 2023-07-01) and the attribution text;
- whether a newer survey or an updated DMR 5G exists (new LiDAR from 2024 on; updates after the 2024 floods);
- bulk download (ATOM per sheet), rate limits, WCS endpoints (ags.cuzk.cz).

| Source | Status |
|---|---|
| Copernicus GLO-30 tile N50 E013 (header, licence PDF, XML: EGM2008 EPSG:3855) <https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N50_00_E013_00_DEM/> | [probe] |
| Copernicus EEA-10 access: <https://dataspace.copernicus.eu/node/2534>, <https://dataspace.copernicus.eu/node/2538> | [search] |
| EU HVD regulation (EU) 2023/138: <https://data.europa.eu/en/news-events/news/high-value-datasets-what-has-changed-and-what-will-come-next> | [search] |
| ČÚZK Geoportal <https://geoportal.cuzk.cz>, ATOM <https://atom.cuzk.gov.cz>, ArcGIS services <https://ags.cuzk.cz> | [UNVERIFIED]: hosts not allowed; search budget exhausted |

Hosts to allow for verification: `geoportal.cuzk.cz`, `atom.cuzk.gov.cz`, `ags.cuzk.cz`, `www.cuzk.cz`.
