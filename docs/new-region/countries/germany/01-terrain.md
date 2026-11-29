# Germany: 01 Terrain (DEMs and LiDAR)

Axis 01 of the new-region playbook for Germany. It stands alone. The main axis report is
[`../../01-terrain.md`](../../01-terrain.md) and the New Zealand reference is
[`../new-zealand/01-terrain.md`](../new-zealand/01-terrain.md). Researched on 2026-11-29; verification pass on
2026-11-29 (log at the end).

> **Verification status: Bayern verified; Baden-Württemberg, Sachsen, Nordrhein-Westfalen, Niedersachsen,
> Rheinland-Pfalz, Sachsen-Anhalt and Brandenburg mostly verified; Thüringen partly; the rest light.** The first
> pass could not reach German hosts and tagged facts **[UNVERIFIED]**, **[probe]** (read from public S3) or
> **[search]** (search extract). The verification pass opened the provider pages, catalogues, licence texts and
> tile lists, and downloaded eight sample tiles (largest 15 MB). Facts it checked carry **[V 2026-11-29]** with the
> URL; corrections say `(corrected 2026-11-29: was …)`. Facts still tagged [UNVERIFIED] or [search] were not
> checked, with the reason in the verification log.

## 1. Recommendation

| Tier | Source | Use | Why |
|---|---|---|---|
| A: primary | **DGM1** (bare-earth, 1 m grid from airborne laser scanning) of each of the 16 Länder, from their open-data portals; **Bayern first** | Everything the NZ 1 m pipeline does: 2 m routing, 1 m profiles, steps and sections | All 16 Länder have ALS DGM1 over their whole area (BKG's DGM1 currency table lists every Land's full area, delivery 2026-11-26) [V 2026-11-29: <https://sg.geodatenzentrum.de/web_public/gdz/aktualitaet/dgm1.html>]. Open licences verified for Bayern (CC BY 4.0), Baden-Württemberg, Sachsen, Brandenburg, Rheinland-Pfalz, Sachsen-Anhalt (dl-de/by-2-0), Nordrhein-Westfalen (dl-de/zero-2-0), Thüringen (CC BY 4.0), Niedersachsen (CC BY 4.0 in its STAC, dl-de/by-2-0 on its portal: they disagree, §3) [V 2026-11-29, §3]. **Bayern meets every must-have of the main report's §3.1**: 1 m ALS DTM, whole Land flown between 2016-11 and 2026-04 at ≥ 4 points per m², flight lots with dates as KML/Shape, bulk Meta4 lists, CC BY 4.0. Its heights are rounded to 1 cm (the must-have limit, not the 1 mm nice-to-have), so `water_flags` must be recalibrated (§7.5) |
| B: national pre-scan / QA | BKG **DGM200** (200 m) and **DGM1000**; Copernicus GLO-30 | Country-wide overview, catchment sanity checks | DGM200 and DGM1000 are free under dl-de/by-2-0, GeoTIFF, derived from DGM1 [V 2026-11-29: BKG shop, §2]. **No open federal 5-25 m grid** (corrected 2026-11-29: was "DGM5 or DGM10 may be a one-file national fallback": DGM5 is for authorities only, DGM25 for federal users only, §2). For a 5 m pre-scan, resample the Länder DGM1 (Bayern also ships DGM5 XYZ). GLO-30 is a DSM [V 2026-11-29] |
| C: cross-border catchments | The neighbours' open LiDAR DTMs (Austria, Switzerland, France, Czechia, Poland, Belgium, Luxembourg, Netherlands, Denmark), or Copernicus GLO-30 with the NZ seam rule | Alpine rivers rising in Austria and Switzerland; Erzgebirge and Bavarian Forest rivers partly in Czechia; the Rur from Belgium | German catchments do not stop at the border (§6) |
| Not usable | Copernicus DEM **EEA-10**; BKG national DGM1 (8,000 €) | | EEA-10: restricted to eligible users (EU institutions, Copernicus services, EU public authorities from 2025-07-01) [search]. BKG's national DGM1 compilation costs 8,000 € [V 2026-11-29: <https://gdz.bkg.bund.de/index.php/default/digitale-geodaten/digitale-gelandemodelle.html>] |

## 2. Federal and EU datasets

| Name | Provider | URL | Coverage | Resolution / accuracy | CRS / vertical | Access | Licence | Dates | Notes |
|---|---|---|---|---|---|---|---|---|---|
| DGM200, DGM1000 | BKG (Bundesamt für Kartographie und Geodäsie) | <https://gdz.bkg.bund.de/index.php/default/digitale-geodaten/digitale-gelandemodelle/digitales-gelandemodell-gitterweite-200-m-dgm200.html>; direct <https://daten.gdz.bkg.bund.de/produkte/dgm/dgm200/aktuell/dgm200.utm32s.tiff.zip> (35 MB) [V 2026-11-29] | Germany | 200 m, 1000 m, re-interpolated from DGM1 [V 2026-11-29] | UTM32 (EPSG:25832) GeoTIFF (Grid-ASCII and XYZ replaced by GeoTIFF on 2026-11-06) [V 2026-11-29]; DHHN2016 [UNVERIFIED] | Direct download, free [V 2026-11-29] | dl-de/by-2-0 with BKG's OSM supplement; credit "© GeoBasis-DE / BKG (year of last download) dl-de/by-2-0", with "BKG" linked to <https://www.bkg.bund.de> and "dl-de/by-2-0" to the licence on web pages [V 2026-11-29] | Currency 2020-2022 (DGM200) [V 2026-11-29] | Too coarse for anything but overviews |
| DGM5, DGM25 (federal compilations of the Länder data) | BKG | same shop | Germany | 5 m, 25 m | EPSG:25832 | **Not open** (corrected 2026-11-29: was "open or fee-based: not known"): DGM5 "nur für Behörden"; DGM25 shows 0 € but only for federal authorities and users entitled under the V GeoBund contract [V 2026-11-29]. No DGM10 in the catalogue [V 2026-11-29] | V GeoBund | DGM25 rebuilt from DGM1 on 2026-09-15 [V 2026-11-29] | Not a fallback for this project |
| DGM1 Germany-wide (AdV compilation) | BKG for the AdV | same shop | Germany | 1 m | EPSG:25832 | **8,000 €** (corrected 2026-11-29: was "historically federal users only") [V 2026-11-29] | | | Use the 16 Länder portals instead |
| **DGM1 currency WFS** (new) | BKG | `https://sg.geodatenzentrum.de/wfs_info?SERVICE=WFS&REQUEST=GetFeature&VERSION=2.0.0&TYPENAMES=info:dgm1` (GeoJSON, Shape-ZIP; ~10 MB as Shape) and the table <https://sg.geodatenzentrum.de/web_public/gdz/aktualitaet/dgm1.html> [V 2026-11-29] | Germany, every 1 km tile | One polygon per Länder tile: `id` (e.g. `dgm1_32_659_5259_1_by`), `land`, `aktualitaet` (date) [V 2026-11-29] | EPSG:25832 or 4326 on request | Anonymous WFS 2.0 [V 2026-11-29] | | Delivery 2026-11-26 | A national `lidar_year` index, and the UTM zone per Land in the tile ids. **It lags the Länder**: Sachsen tile 362_5622 is 2015-12-31 here but 2021-12-22/23 in GeoSN's own tile CSV; Bayern 691_5272 is 2016-08-31 here but in a 2025 flight lot in Bayern's KML (§3). Use it for the pre-scan and the Länder's own metadata for the card |
| Copernicus DEM GLO-30 | ESA / Airbus / DLR | `s3://copernicus-dem-30m/` [V 2026-11-29: tile `Copernicus_DSM_COG_10_N47_00_E011_00_DEM` (Karwendel/Wetterstein) returns 200, 41.5 MB] | Global | 1" lat x 1.5" lon at 50-60 N (tile N50 E013: 2400 x 3600 cells) [probe]; DSM, LE90 < 4 m [search] | EPSG:4326; EGM2008 [probe] | COG on public S3 [V 2026-11-29] | Copernicus WorldDEM-30 licence, free; credit "© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved" [probe] | TanDEM-X 2011-2015 [search] | Only for cross-border gaps and QA |
| Copernicus DEM EEA-10 | ESA | Copernicus Data Space | 39 European countries | 10 m (DSM) | EGM2008 | CDSE, eligible users only | CCM licence | | Not usable here [search] |
| EEA high-resolution LiDAR DTM / DSM (CIS2 records 881, 882, 884) | EEA / Copernicus in-situ | <https://cis2.eea.europa.eu/data/882> | EU27, "could be not complete" | LiDAR ground returns | | | "Data Policy Restricted" [search] | record updated late 2025 [search] | Not open |
| EU-DEM v1.1 | EEA | | EEA39 | 25 m DSM | | | | | Retired, replaced by Copernicus DEM [UNVERIFIED] |
| EuroDEM | EuroGeographics | | Europe | ~1:100k | | | "restricted" [search] | record 2020 | Not useful |

**EU high-value datasets** (Commission Implementing Regulation (EU) 2023/138): elevation is in the geospatial
category, and the rules apply from June 2024 [search]. The requirement of CC BY 4.0 or an equivalent or less
restrictive licence, with bulk download and APIs, comes from prior knowledge of the regulation text [UNVERIFIED:
EUR-Lex <https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32023R0138> answered 202 with an empty body
to scripted requests on 2026-11-29]. In practice Bayern, Thüringen, Niedersachsen (STAC) and Schleswig-Holstein
(DOP) now state CC BY 4.0 in their own metadata [V 2026-11-29].

## 3. The 16 Länder (status after the verification pass)

"Status" says what was checked on 2026-11-29; cells without a tag are prior knowledge [UNVERIFIED]. CRS: EPSG:25832
= ETRS89 / UTM zone 32N, EPSG:25833 = zone 33N; the zone per Land is verified for all 16 from the BKG tile ids
(`dgm1_32_…` or `dgm1_33_…`) [V 2026-11-29: BKG WFS]. Vertical: DHHN2016 (NHN) where checked. "> 10 y" = share of
the Land's area whose DGM1 is older than 10 years in BKG's table (delivery 2026-11-26; it lags some Länder, §2)
[V 2026-11-29].

| Land | Agency | Portal | DGM1 open | Licence | CRS | Formats | Whitewater relevance | Status (2026-11-29) |
|---|---|---|---|---|---|---|---|---|
| Baden-Württemberg | LGL | <https://opengeodata.lgl-bw.de> (product config `assets/config/local/odp-products.json`) [V] | yes [V] | **dl-de/by-2-0**, credit "Datenquelle: LGL, www.lgl-bw.de, dl-de/by-2-0" (portal disclaimer) [V] | 25832, DHHN2016, quasigeoid GCG2016 (tile CSV) [V] | **DGM1 as XYZ ASCII only** (corrected 2026-11-29: was "GeoTIFF, XYZ; LAZ"): 2 km ZIP (~14 MB) with four 1 km XYZ files (29 MB each unzipped), heights in cm at cell centres (`457000.50 5298999.50 724.28`), plus a per-km CSV with the survey date (`2021-04-24`), accuracy 0.15 m [V: tile `dgm1_32_457_5298_2_bw.zip`, Wutach gorge]. **New: DGM025** (0.25 m GeoTIFF, 2 km tiles, ~40 MB) [V]. LAZ only for the 2000-2005 ALS (0.8 points per m², product inactive) [V]. Density 8 points per m², ±0.15 m; ~1/8 of the Land re-flown per year [V]. > 10 y: 1.6 % [V] | High: Black Forest (Wutach, Murg, Alb, Wiese), Allgäu edge | **verified**; bulk: no listing (403), URL pattern `https://opengeodata.lgl-bw.de/data/dgm/dgm1_32_<E>_<N>_2_bw.zip`, GUI selections capped at 10 tiles [V] |
| **Bayern** | LDBV (Bayerische Vermessungsverwaltung) | <https://geodaten.bayern.de/opengeodata/> (catalogue `json/opengeodata_datensaetze.json`) [V] | yes [V] | **CC BY 4.0**, credit "Bayerische Vermessungsverwaltung – www.geodaten.bayern.de"; suggested with changes: "Geobasisdaten: Bayerische Vermessungsverwaltung – www.geodaten.bayern.de (Daten verändert), Lizenz: CC BY 4.0" [V: <https://www.geodaten.bayern.de/odd/m/3/html/nutzungsbedingungen.html>, FAQ] | 25832, DHHN2016 [V: <https://www.ldbv.bayern.de/produkte/landschaftsinformationen/gelaende.html>] | **GeoTIFF 1 km tiles** (also XYZ); DGM5 as XYZ (0.2 MB per tile, 14 GB); LAZ point clouds (up to 1 GB per tile); Meta4 lists for the whole Land, per Landkreis (~5 GB), per municipality or polygon [V] | **Very high**: Alps (Loisach, Isar, Ammer, Saalach, Lech and Iller tributaries), Bavarian Forest (Ilz, Regen, Wolfsteiner Ohe), Fichtelgebirge | **verified, tiles read** (details below the table) |
| Berlin | SenStadt | <https://gdi.berlin.de> (Geoportal Berlin) | yes (BKG lists Berlin tiles, e.g. `dgm1_33_391_5820_1_be`, 2022-11-30) [V] | dl-de/zero-2-0 (verified for Berlin's DOP WMS, not for DGM1) | 25833 [V] | XYZ ASCII | none | partly |
| Brandenburg | LGB | <https://data.geobasis-bb.de/geobasis/daten/dgm/> [V] | yes [V] | **dl-de/by-2-0**, "Bereitsteller: GeoBasis-DE / LGB" [V] | 25833 [V] | one ZIP per 1 km tile in the plain file tree `tif/` (31,291 files named `dgm_33250-5888.zip`: zone and easting merged); actuality PDFs for the laser flights and the post-processing [V] | none | **verified** (listing) |
| Bremen | GeoInformation Bremen | <https://www.geo.bremen.de> | BKG lists Bremen tiles (`dgm1_32_486_5881_1_hb`, 2018) [V] | not known (Bremen's DOP is CC BY) | 25832 [V] | XYZ | none | partly |
| Hamburg | LGV | <https://geoportal-hamburg.de>, Transparenzportal | BKG lists Hamburg tiles (2020) [V] | dl-de/by-2-0 (verified for Hamburg's DOP WMS) | 25832 [V] | XYZ | none | partly |
| Hessen | HVBG | <https://gds.hessen.de> (Downloadcenter, section "3D-Daten") [V: page opens; tree not probed] | BKG lists Hessen tiles (`dgm1_32_514_5594_1_he`, 2020); > 10 y: 0 % [V] | **§ 18 HVGG: any use without restriction or condition; a source note is optional, but if given it must mention changes** (verified in the HVBG DOP WMS capabilities; assumed to cover DGM1) (corrected 2026-11-29: was "dl-de/zero-2-0 or by-2-0") | 25832 [V] | not known | Medium: Rhön, Vogelsberg, Taunus creeks | partly |
| Mecklenburg-Vorpommern | LAiV | <https://www.geoportal-mv.de> | BKG lists MV tiles (2016); > 10 y: 1.6 % [V] | dl-de/by-2-0 | 25833 [V] | XYZ | none | partly |
| Niedersachsen | LGLN | <https://opengeodata.lgln.niedersachsen.de>; **STAC API <https://dgm.stac.lgln.niedersachsen.de>** (collection `dgm1`) [V] | yes [V] | **Disagreeing statements**: STAC `license: CC-BY-4.0`; the LGLN DOP WMS says CC BY 4.0 with credit "LGLN (year)"; the portal page says dl-de/by-2-0 with credit "Auszug aus den Geodaten des Landesamtes für Geoinformation und Landesvermessung Niedersachsen, ©year", the LGLN logo (below DIN A5 the logo alone) and a visible link to the LGLN home page; the ArcGIS hub points to the AGNB § 7 [V 2026-11-29] (corrected 2026-11-29: was "CC BY 4.0 or dl-de/by-2-0") | 25832; heights DHHN2016 (EPSG:7837) [V: <https://ni-lgln-opengeodata.hub.arcgis.com>] | **Cloud-optimised GeoTIFF** (512 px blocks, LZW, overviews), float32 at full precision, 1 km tiles < 5 MB, on IBM object storage with `Access-Control-Allow-Origin: *`; STAC items carry flight lot, date and accuracy (`L1801`, 2018-04-18, 0.3 m in the Harz); also WMS and WCS (corrected 2026-11-29: was "GeoTIFF, LAZ") [V: tile `dgm1_32_607_5735_1_ni_2018.tif`]. Survey dates 2010-05-14 to 2025-03-09; ≥ 4 points per m² since 2019; > 10 y: **30 %** [V] | High: Harz (Oker, Ecker, Radau, Söse, Oder) | **verified, tile read**; closest to NZ's STAC + COG access |
| Nordrhein-Westfalen | Geobasis NRW (Bezirksregierung Köln) | <https://www.opengeodata.nrw.de/produkte/geobasis/hm/> (`dgm1_tiff`, `3dm_l_las`; the `dgm1_xyz` folder is no longer listed) [V] | yes [V] | **dl-de/zero-2-0** ("ohne Einschränkungen oder Bedingungen") [V: <https://www.bezreg-koeln.nrw.de/geobasis-nrw/produkte-und-dienste/hoehenmodelle/digitale-gelaendemodelle/digitales-gelaendemodell>] | 25832, DHHN2016, GCG2016 (tile CSV) [V] | GeoTIFF 1 km, float32 LZW, heights in cm; 35,860 tiles, 78.8 GB; survey year in the name (`dgm1_32_437_5672_1_nw_2021.tif`: zone as a separate token), per-tile CSV with date and accuracy (0.2 m) in `dgm1_meta.zip`; years 2020-2025 [V]. Laser flights paused for winter 2025/26, resuming 2026/27 with higher density [V] | Medium: Sauerland, Eifel (Rur, Erft headwaters), Siegerland | **verified, tile read** |
| Rheinland-Pfalz | LVermGeo RLP | <https://geobasis-rlp.de/data/dgm1/current/> (`tif/`, `meta4/`, `metadata/`) [V] | yes [V] | **dl-de/by-2-0** (<https://geoshop.rlp.de/dl-de_by-2-0.html>) [V] | 25832 [V] | GeoTIFF + TFW per 1 km tile (21,108 tiles, ~1.5 MB; survey year in the name, e.g. `dgm1_32_292_5548_1_rp_2025.tif`); Meta4 lists [V]. > 10 y: 0 % [V] | Medium: Eifel, Hunsrück, Pfälzerwald | **verified** (listing) |
| Saarland | LVGL | <https://geoportal.saarland.de> | BKG lists Saarland tiles (2016) [V] | not known | 25832 [V] | not known | low | partly |
| Sachsen | GeoSN (now "Landesamt für Geobasisinformation Sachsen") [V] | <https://www.geodaten.sachsen.de/downloadbereich-digitale-hoehenmodelle-4851.html>, batch page `batch-download-4719.html` [V] | yes [V] | **dl-de/by-2-0** pattern (SächsGDNutzVO § 1 Nr. 3), credit "Quelle: GeoSN, dl-de/by-2-0" [V: <https://www.landesvermessung.sachsen.de/allgemeine-nutzungsbedingungen-8954.html>] | **25833**, DHHN2016 (EPSG:7837) [V] | **GeoTIFF only** (corrected 2026-11-29: was "XYZ / GeoTIFF; LAZ"): 2 km ZIP (~15 MB) with a 2000 x 2000 float32 LZW TIFF at full precision (not rounded), TFW, and `_akt.csv` with the flight dates (`2021-12-22, 2021-12-23`); batch URLs `https://geocloud.landesvermessung.sachsen.de/public.php/dav/files/JCcXyifaNdLDnxZ/dgm1_33<E>_<N>_2_sn_tiff.zip` (HEAD answers 401, GET works) [V: tile `dgm1_33362_5622_2_sn`, Zschopau]. Point cloud ("LSC") and DOM1 also offered [V] | **High**: Erzgebirge (Zschopau, Flöha, Schwarzwasser, Rote Weißeritz, Müglitz), Saxon Switzerland | **verified, tile read** |
| Sachsen-Anhalt | LVermGeo LSA | <https://www.lvermgeo.sachsen-anhalt.de/de/gdp-open-data.html> [V] | yes [V] | **dl-de/by-2-0** (LVermGeo Nutzungsbedingungen) [V] | 25832 [V] | GeoTIFF; whole Land in four ZIPs (10.7, 10.8, 9.6 and 8.0 GB) or by tile selection [V: `gdp-dgm1-landesweit.html`] | Medium-high: Harz (Bode, Selke, Ilse, Holtemme) | **verified** (pages) |
| Schleswig-Holstein | LVermGeo SH | <https://www.schleswig-holstein.de/DE/Landesregierung/LVERMGEOSH/Service/serviceGeobasisdaten/geodatenService_Geobasisdaten_DGM.html> [S] | BKG lists SH tiles; **> 10 y: 52.4 %**, 8,235 km² at ≥ 15 years (e.g. 2005) [V] | CC BY 4.0 (verified for the SH DOP WMS) | 25832 [V] | not known | none | partly (host timed out) |
| Thüringen | TLBG / GDI-Th | <https://geoportal.thueringen.de/gdi-th/download-offene-geodaten/download-hoehendaten> | yes (BKG lists TH tiles; > 10 y: 0 %) [V] | **CC BY 4.0, credit "© GDI-Th"** (corrected 2026-11-29: was dl-de/by-2-0) [V: ISO record 14418d25-fcd7-4a3f-99a9-e3059a2772af on <https://geomis.geoportal-th.de>] | 25832 [V] | ASCII (XYZ) per the metadata [V]; DGM2 and DGM5 named as variants [V]; LAS Atom feed `https://geoportal.geoportal-th.de/dienste/atom_th_hoehendaten_las` listed [V] | Medium-high: Thuringian Forest (Schwarza, Schleuse), Thuringian Slate Mountains | **partly**: the portal sits behind a Link11 CAPTCHA and the download host and Atom feeds returned a "Dienst nicht verfügbar" page on 2026-11-29 |

**Bayern in detail** [all V 2026-11-29]:

- **Catalogue**: `https://geodaten.bayern.de/opengeodata/json/opengeodata_datensaetze.json` lists 124 offers with
  licence, CRS, size and link. DGM1 tile ~4 MB (stated), district ~5 GB, whole Land ~240 GB (stated).
- **Whole-Land Meta4**: <https://geodaten.bayern.de/odd/a/dgm/dgm1/meta/metalink/09.meta4> (22 MB, published
  2026-11-25): **71,979 tiles, 215.6 GB, median 3.1 MB**, each with size, SHA-256 and two mirrors
  (`https://download1.bayernwolke.de/a/dgm/dgm1/<E>_<N>.tif`, `download2…`). Name = lower-left corner in km
  (`659_5259.tif` covers E 659-660 km, N 5259-5260 km). Downloads need no key; a 3 MB tile took 1.3-1.4 s.
- **Flight lots**: KML <https://www.geodaten.bayern.de/download/uebersicht_DGM/Laserscanningbefliegungen.kml>
  (Shape: `Laserscanningbefliegungen_Shape.zip`): 82 lots, 71,895 km², flown **2016-11-30 to 2026-04-12**, every
  lot ≥ 4 points per m², 61 lots "97 % ≤ 0.12 m" height and ±0.3 m position, 21 lots "97 % ≤ 0.16 m" and ±0.4 m.
  Flights start mostly in November-April (leaf-off). The product sheet states ±0.2 m for DGM1, ±0.3 m for DGM5.
- **Survey date in each file**: `TIFFTAG_DATETIME` equals the start date of the tile's flight lot (three of three
  tiles: 2025-03-08, 2025-03-19, 2020-12-15). Cheap `lidar_year` per tile.
- **Tiles read** (Partnachklamm 659_5259, Sylvensteinsee 691_5272, Echelsbacher Brücke 648_5285 and 648_5286):
  EPSG:25832, 1000 x 1000 float32, nodata -9999 (no nodata cells), LZW, strips of 2 rows (not tiled, no
  overviews: not a COG), `AREA_OR_POINT=Area`, origin on whole metres. **Heights are rounded to 1 cm** (every
  value has 0 in the mm digit). The vertical datum is not in the GeoTIFF CRS (stated as DHHN2016 on the product
  page).
- **Water**: the Sylvenstein reservoir (56 % of tile 691_5272) is a near-flat surface at 748.82-749.19 m (std 3
  cm) with patches of identical values, not one level and not void. NZ's "flattened" rule (8 neighbours within
  2 mm) flags 41.5 % of the lake cells; the "planar" rule (|Laplacian| < 1 cm) 58 % of the lake and 1.7 % of the
  land.
- **Bridges**: along the deck of the Echelsbacher Brücke (B 23, ~75 m over the Ammer gorge) the DGM1 drops to the
  gorge floor at 712.7 m: the deck is removed.
- **Size as LERC**: re-encoded with `max_z_error` 1 mm, 512 blocks: 1.27 MB per km² (Alpine tile), 0.66 (lake
  tile), against 3.17 and 1.79 MB as delivered. Bayern as LERC: ~90 GB.

Expected product properties elsewhere: ground point density ≥ 4 points per m² (Bayern, Niedersachsen since 2019),
8 (Baden-Württemberg); stated accuracy ±0.15 m (BW), 0.2 m (NRW, Bayern), 0.3 m (Niedersachsen, Harz 2018)
[V 2026-11-29]; re-flights on 5-10-year cycles (Bayern covered 2016-2026; BW 1/8 per year) [V]; older Länder data:
Schleswig-Holstein and Niedersachsen (§3 column "> 10 y") [V].

## 4. Datums and CRS

| Item | Germany | Consequence |
|---|---|---|
| Horizontal | ETRS89. UTM zone 32N (EPSG:25832) in 12 Länder; zone 33N (EPSG:25833) in Berlin, Brandenburg, Mecklenburg-Vorpommern and Sachsen [V 2026-11-29: BKG tile ids; Sachsen and Brandenburg also from their files] | Two projected systems. Either reproject the 33N Länder into 25832 (at 15 E and 51 N the scale error is ~+0.18 %, acceptable for gradients) or use ETRS89-LAEA (EPSG:3035), whose scale distortion stays below ~0.1 % within ~500 km of its 52 N / 10 E centre: Germany and Czechia fit. Both mean resampling the 1 m grids of some Länder. NZTM (EPSG:2193) is hard-coded in ~25 modules of the repository. **The Bayern pilot is all 25832** |
| Vertical | DHHN2016 (normal heights, NHN; EPSG:7837), quasigeoid GCG2016 [V 2026-11-29: Bayern and Sachsen product pages, NI STAC hub, BW and NRW tile CSVs `DE_DHHN2016_NH;DE_AdV_GCG2016_QGH`]. The GeoTIFFs carry only the horizontal CRS [V]. Older data in DHHN92 (EPSG:5783): Baden-Württemberg's 2000-2005 ALS points are in "NN" [V] | DHHN92 to DHHN2016 differences are centimetres [UNVERIFIED]. Mixed-epoch Länder borders give small seams |
| Coast | NHN about mean sea level | NZ's `SEA_MAX_Z` and `TIDAL_MAX_M` work; the Wadden Sea and estuaries (Elbe, Weser) are tidal |

## 5. Access mechanics and volumes

- **No national download**, but two national helpers: BKG's DGM1 currency WFS (one dated polygon per Länder
  tile, §2) and Niedersachsen's **STAC API with COGs** on object storage, the only NZ-like access found
  (corrected 2026-11-29: was "no national COG or STAC") [V 2026-11-29]. Each other Land has its own mechanism:
  Meta4 lists (Bayern, Rheinland-Pfalz), plain file trees (NRW, Brandenburg, RLP), URL patterns behind a map GUI
  (Baden-Württemberg, Sachsen GeoCloud), four whole-Land ZIPs (Sachsen-Anhalt), a CAPTCHA portal (Thüringen)
  [V 2026-11-29]. Tile sizes: 1 km (BY, NI, NW, RP, BB), 2 km ZIPs (BW, SN) [V].
- **Formats** [V 2026-11-29]: GeoTIFF in Bayern, NRW, Niedersachsen (COG), Rheinland-Pfalz, Sachsen,
  Sachsen-Anhalt and Brandenburg; XYZ only in Baden-Württemberg (and Thüringen per its metadata). XYZ is
  ~29 MB per km² unzipped (BW), ~3.4 MB zipped. Delivered GeoTIFFs are 1.5-4.6 MB per km² (LZW). Convert everything
  once to LERC (1 mm) COGs with 512 blocks in one CRS: measured **1.27-1.28 MB per km²** on Alpine, Erzgebirge and
  Harz tiles and 0.66 on a lake tile (NZ: 1.6), so **~0.45 TB for Germany's 357,600 km²** (corrected 2026-11-29:
  was ~0.57 TB at NZ's rate) and ~90 GB for Bayern. Bayern as delivered: 215.6 GB; NRW 78.8 GB; Sachsen-Anhalt
  39 GB zipped [V].
- **LAZ point clouds**, if needed (canopy, re-gridding): Bayern states "up to 1 GB per tile" [V 2026-11-29]; so tens
  of TB nationally [UNVERIFIED: estimate].
- **Compute**: on the NZ machine (4 cores, 15 GB), ~6 min per 32 km tile of land, so ~350 tiles take ~35 h. Restricting
  to the uplands (Alps, Mittelgebirge) cuts this by more than half. Bayern alone: ~70 tiles, ~7 h.
- Download time dominates: at 50 MB/s, 1 TB takes ~5.6 h. A single Bayern stream gave ~2.3 MB/s (3 MB in 1.35 s), so
  use several parallel connections; Bayern names two mirrors. No rate limits are stated by Bayern, BW, Sachsen or
  NRW [V 2026-11-29: their pages]; be polite.

## 6. Coverage gaps, cross-border catchments and fallbacks

- No gaps inside Germany: BKG's table counts DGM1 over the full area of every Land [V 2026-11-29]. The NZ fallback
  machinery (seam rule, `dem_source = 8m`) is needed only at the border, where German rivers drain foreign land:
  - **Alps**: the Isar (Karwendel), Loisach, Lech, Inn, Saalach and Iller headwaters are in Austria and Switzerland.
    Bayern's tiles stop at the border.
  - **Erzgebirge and Bavarian Forest**: some headwaters are in Czechia (ČÚZK DMR 5G, CC BY 4.0: see
    [`../czechia/01-terrain.md`](../czechia/01-terrain.md)).
  - **Eifel**: the Rur rises in Belgium (Hautes Fagnes).
- Age gaps rather than coverage gaps: Schleswig-Holstein (52 % older than 10 years) and Niedersachsen (30 %; the Harz
  tiles read are 2016-2018) [V 2026-11-29]. Flag `lidar_year` on the card.
- Neighbours' open LiDAR DTMs [all UNVERIFIED]: Austria (Länder ALS DTMs and the national geoland.at products, CC BY
  4.0), Switzerland (swissALTI3D, free under the swisstopo open terms), France (IGN RGE ALTI and LiDAR HD, Licence
  Ouverte / Etalab 2.0), Luxembourg (0.5 m DTM 2024, a declared HVD [search]), Belgium (Wallonia, Flanders), the
  Netherlands (AHN, CC0), Denmark (DHM), Poland (GUGiK NMT). Where none is fetched: Copernicus GLO-30 with the seam
  rule, flagged.

## 7. Gotchas

1. **Sixteen sets of rules**: licence names (dl-de/by-2-0 needs attribution, dl-de/zero-2-0 does not, CC BY 4.0,
   Hessen's § 18 HVGG), attribution strings, formats, tiling, update years. Record the Land and the survey year per
   reach, as NZ records `lidar_survey` and `lidar_year`. Survey dates are machine-readable in Bayern (KML, TIFF tag),
   BW, Sachsen and NRW (tile CSVs), Niedersachsen (STAC), RLP and NRW (year in the file name) [V 2026-11-29].
2. **Mixed survey years at Land borders**: seams of decimetres, and possibly a different water treatment on each
   side. Compute `seam` statistics on both sides of every Land border before routing across it.
3. **Two UTM zones and several naming schemes** [V 2026-11-29]: NRW, BW, NI and RP put the zone as a separate token
   (`dgm1_32_437_5672_1_nw_2021`); Sachsen and Brandenburg merge zone and easting (`dgm1_33362_5622_2_sn`,
   `dgm_33250-5888`); Bayern drops the zone (`659_5259.tif`). XYZ points sit on cell centres (BW `…000.50`), and
   Sachsen's TFW gives the centre of the first cell (`362000.5`); the GeoTIFFs read are `AREA_OR_POINT=Area` on whole
   metres. A half-cell (0.5 m) shift if read wrong.
4. **XYZ ASCII** (Baden-Württemberg, Thüringen): about 10x the volume and slow to parse. Convert once, in parallel,
   to COG.
5. **Precision** [V 2026-11-29]: Bayern and NRW GeoTIFFs and BW XYZ are rounded to 1 cm; Sachsen and Niedersachsen
   are full float32. On cm data `lidarpipe.water_flags` behaves differently: on Bayern's Sylvenstein tile the
   "flattened" rule caught 41.5 % of the lake and the "planar" rule 58 % of the lake and 1.7 % of the land. Recalibrate
   per source, or derive water from water polygons (axis 02) instead.
6. **Water surfaces**: Bayern's reservoir is a near-flat interpolated surface (±3-5 cm, flat patches), not void and
   not one level [V 2026-11-29]; other Länder not checked [UNVERIFIED]. NZ's lake-hole rule (a no-data hole with a
   flattened rim) will not fire on such data; use mapped water bodies (ATKIS Basis-DLM, OSM) for lakes and
   reservoirs.
7. **Bridges** are removed: verified at the Echelsbacher Brücke in Bayern; NRW's and BW's product texts exclude
   bridges and traffic structures [V 2026-11-29]. Road and rail **embankments with culverts stay**
   [UNVERIFIED]. Priority-Flood then fills ponds behind every embankment and paths detour. NZ never implemented
   breaching (no breach code in `src/`). Germany's dense infrastructure makes this matter more than in NZ: measure the
   flats behind embankments on a lowland and an upland tile.
8. **Weirs and mills**: German rivers have very many transverse structures. In a DTM they look like falls: 1 m
   steps (`steps_n`, `falls1m_n`) that are weirs. Cross-axis 07 (dams/hydro) must supply a barrier layer to flag
   them.
9. **Canopy**: leaf-off ALS sees the ground well, but Alpine gorges (Klammen) have overhangs and very narrow
   floors. Check the 1 m channel in a few Klammen (Partnachklamm, Höllentalklamm, Breitachklamm) against photos.
   The Partnachklamm tile (659_5259) is downloaded and flown 2025-2026; the channel check itself was not done.
10. **Licence fine print** [V 2026-11-29]: dl-de/by-2-0 requires the provider's name, the licence name with a link,
    a link to the dataset and a note of changes (<https://www.govdata.de/dl-de/by-2-0>). Niedersachsen's portal
    adds a logo and a link to its home page, and its own statements disagree (§3). The site credits must list each
    Land.
11. **BKG's currency layer lags the Länder** (new) [V 2026-11-29]: tiles Bayern re-flew in 2025 are 2016 in BKG's
    WFS, and a Sachsen tile flown 2021 is 2015 there. Use BKG only for the pre-scan.
12. **Not every portal is script-friendly** (new) [V 2026-11-29]: Thüringen's portal is behind a CAPTCHA; BW
    refuses directory listings (403); Sachsen's GeoCloud answers 401 to HEAD but serves GET; EUR-Lex returns an
    empty 202. Plan one manual browser download per such Land, or the owner asks the agency for a list.

## 8. Open questions for the owner

1. Whole country or uplands only (Alps, Black Forest, Harz, Erzgebirge, Bavarian Forest, Sauerland and Eifel,
   Thuringian Forest)?
2. One national CRS (EPSG:25832, or EPSG:3035 for a joint Germany-Czechia build) with resampling of the 33N Länder,
   or native zones with a cross-CRS merge? (The Bayern pilot can stay in 25832.)
3. How far to follow foreign headwaters (Austria and Switzerland in particular): their LiDAR, or Copernicus GLO-30
   with the seam rule?
4. Storage: ~0.45 TB of converted COGs (~90 GB for Bayern, plus ~216 GB temporary for Bayern's download) versus
   NZ's streaming with no storage.
5. Implement embankment breaching before Germany, or accept fill-only and flag lowland flats?
6. (new) Cm-rounded heights (Bayern, NRW, BW): recalibrate `water_flags` on Bayern tiles, or switch to mapped water
   polygons for German lakes and rivers?
7. (new) Niedersachsen's conflicting licence statements: follow CC BY 4.0 (STAC, WMS) or the portal's dl-de/by-2-0
   with logo? Only the owner can ask LGLN.
8. (new) Thüringen's CAPTCHA portal: accept a one-off manual download by the owner, or ask TLBG for a file list?

## 9. Verification to do (exact checks), and sources

Done on 2026-11-29 for Bayern, BW, Sachsen, NRW, Niedersachsen, RLP, Sachsen-Anhalt, Brandenburg and partly for
Thüringen (see the log). Still to do for Thüringen, Hessen, Schleswig-Holstein, Mecklenburg-Vorpommern, Saarland,
Berlin, Hamburg and Bremen: (a) DGM1 licence and attribution on the DGM product itself, (b) format and tile size, (e)
water and bridges, (f) bulk access and limits; plus water treatment outside Bayern and embankments everywhere.

| Source | Status |
|---|---|
| Bayern: catalogue `https://geodaten.bayern.de/opengeodata/json/opengeodata_datensaetze.json`, Meta4 `…/odd/a/dgm/dgm1/meta/metalink/09.meta4`, flight-lot KML, product page <https://www.ldbv.bayern.de/produkte/landschaftsinformationen/gelaende.html>, terms <https://www.geodaten.bayern.de/odd/m/3/html/nutzungsbedingungen.html>, four tiles from `download1.bayernwolke.de` | [V 2026-11-29] |
| Baden-Württemberg: `https://opengeodata.lgl-bw.de/assets/config/local/odp-products.json`, disclaimer `…/odp-disclaimer-desktop.html`, tile `https://opengeodata.lgl-bw.de/data/dgm/dgm1_32_457_5298_2_bw.zip` | [V 2026-11-29] |
| Sachsen: <https://www.geodaten.sachsen.de/downloadbereich-digitale-hoehenmodelle-4851.html>, batch page, terms, GeoCloud tile `dgm1_33362_5622_2_sn_tiff.zip` | [V 2026-11-29] |
| NRW: <https://www.opengeodata.nrw.de/produkte/geobasis/hm/dgm1_tiff/dgm1_tiff/> (listing, `dgm1_meta.zip`, tile 437_5672), product page | [V 2026-11-29] |
| Niedersachsen: STAC <https://dgm.stac.lgln.niedersachsen.de/collections>, `/search`, COG tile on `dgm1.s3.eu-de.cloud-object-storage.appdomain.cloud`, hub API, portal `main.js` licence text | [V 2026-11-29] |
| RLP <https://geobasis-rlp.de/data/dgm1/current/tif/>; Sachsen-Anhalt `gdp-open-data.html`, `gdp-dgm1-landesweit.html`; Brandenburg <https://data.geobasis-bb.de/geobasis/daten/dgm/> | [V 2026-11-29] |
| Thüringen: CSW <https://geomis.geoportal-th.de/geonetwork/srv/ger/csw> (records DGM, ALS); portal and download host | metadata [V 2026-11-29]; downloads blocked (CAPTCHA / maintenance page) |
| BKG: shop pages (DGM1, DGM5, DGM25, DGM200, DGM1000), `daten.gdz.bkg.bund.de`, currency table and WFS `sg.geodatenzentrum.de/wfs_info` | [V 2026-11-29] |
| Licence text <https://www.govdata.de/dl-de/by-2-0> | [V 2026-11-29] |
| Copernicus GLO-30 tiles N50 E013 (first pass) and N47 E011 (this pass) on `copernicus-dem-30m.s3.amazonaws.com` | [probe] / [V 2026-11-29] |
| Copernicus DEM access rules: <https://dataspace.copernicus.eu/node/2534>, <https://dataspace.copernicus.eu/node/2538>, <https://dataspace.copernicus.eu/node/4100> | [search] |
| HVD regulation: <https://data.europa.eu/en/news-events/news/high-value-datasets-what-has-changed-and-what-will-come-next>; regulation text on EUR-Lex | [search] / EUR-Lex returned an empty 202 |
| EEA LiDAR DTM records 881, 882, 884; Luxembourg DTM 2024 record | [search] |
| Hessen Downloadcenter tree, Schleswig-Holstein (host timed out), MV, Saarland, Berlin, Hamburg, Bremen DGM pages | not checked (time; low whitewater relevance except Hessen) |

## Verification log (2026-11-29)

**Checked**: ~95 facts, by direct requests to the provider pages, catalogues (JSON, CSW, STAC, WFS), licence
texts and tile lists, and by reading eight DGM1 tiles (Bayern x4, BW, Sachsen, NRW, Niedersachsen; largest 15 MB;
none over 50 MB). About 80 are now [V 2026-11-29]; the rest were confirmed only in part.

**Corrected (15)**: BKG DGM5 / DGM25 not open (DGM5 authorities, DGM25 federal users) and no DGM10; BKG national
DGM1 8,000 € (was "federal users only"); "no national STAC" (Niedersachsen has STAC + COG); BW DGM1 is XYZ only
(not GeoTIFF; LAZ only for 2000-2005) and BW also has a 0.25 m DGM025; Sachsen DGM1 is GeoTIFF only, unrounded,
agency renamed; Thüringen licence CC BY 4.0 "© GDI-Th" (was dl-de/by-2-0); Niedersachsen format COG and licence
statements disagree (was "GeoTIFF, LAZ; CC BY 4.0 or dl-by"); Hessen licence § 18 HVGG without conditions (was not
known); Bayern also has a whole-Land Meta4 and flight-lot KML with dates; Bayern GeoTIFFs are cm-rounded (the cm
risk is not limited to XYZ); zone-prefix gotcha (NRW keeps the zone separate; Sachsen and Brandenburg merge it);
accuracy and re-flight statements replaced with stated values; LERC volume ~0.45 TB (was ~0.57); BKG currency data
lag the Länder (new caveat); NRW's XYZ folder is no longer listed.

**Still unverified, and why**: Thüringen bulk download (CAPTCHA on `geoportal.thueringen.de`; the download host and
Atom feeds returned a maintenance page); Schleswig-Holstein portal (connection timed out); DGM1 licence, format and
bulk access in Hessen, MV, Saarland, Berlin, Hamburg, Bremen (not reached in the time; little whitewater except
Hessen); water treatment outside Bayern; embankments and culverts everywhere (needs a lowland tile study); HVD
regulation wording (EUR-Lex bot wall); EEA-10 and neighbours' DTMs (out of scope of this pass); rate limits (none
stated, none measured beyond single requests).

**Readiness**: for the **Bayern pilot the terrain axis is ready on the data side** (was "workable with gaps, tier 1
expected"): every must-have of the main report's §3.1 is met and checked; the remaining work is code (configurable
CRS 25832, Meta4 reader, cm-aware `water_flags`, LERC conversion). Strictly by §3.2 Bayern's cm heights make it tier 2
for water flags only; steps, profiles and sections work at 1 m. Nationally the rating stays "workable with gaps"
(Thüringen access, SH and NI ages, six Länder unchecked). **Recommended source unchanged** (Länder DGM1, Bayern
first); the tier B fallback changes from "BKG DGM5/DGM10, if open" to DGM200 plus resampled Länder DGM1, because
no open federal 5-25 m grid exists.
