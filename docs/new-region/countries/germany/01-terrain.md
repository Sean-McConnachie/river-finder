# Germany: 01 Terrain (DEMs and LiDAR)

Axis 01 of the new-region playbook for Germany. It stands alone. The main axis report is
[`../../01-terrain.md`](../../01-terrain.md) and the New Zealand reference is
[`../new-zealand/01-terrain.md`](../new-zealand/01-terrain.md). Researched on 2026-11-29.

> **Verification status: low.** The session's network allowlist blocked every German provider site (Länder
> portals, BKG, GovData), and the shared web-search budget ran out before this country was reached. This file
> therefore rests on **prior knowledge (training data to mid-2026), marked [UNVERIFIED]**, plus the few EU-level
> and Copernicus facts checked in this session: **[probe]** read directly from public S3; **[search]** from search
> extracts of the named page. Treat the per-Land table as a checklist to verify, not as findings. §9 lists what to
> check and where.

## 1. Recommendation

| Tier | Source | Use | Why |
|---|---|---|---|
| A: primary | **DGM1** (bare-earth, 1 m grid from airborne laser scanning) of each of the 16 Länder, from their open-data portals | Everything the NZ 1 m pipeline does: 2 m routing, 1 m profiles, steps and sections | Germany is expected to be covered completely by ALS-based DGM1 [UNVERIFIED]. Since the EU high-value-dataset rules apply (from June 2024 [search]), the Länder are expected to publish elevation free under CC BY 4.0-compatible licences (Datenlizenz Deutschland, CC BY 4.0) [UNVERIFIED per Land] |
| B: national pre-scan / QA | BKG **DGM200** (200 m) and coarser federal grids; Copernicus GLO-30 | Country-wide overview, catchment sanity checks | Federal, open [UNVERIFIED]; GLO-30 is a DSM [probe] |
| C: cross-border catchments | The neighbours' open LiDAR DTMs (Austria, Switzerland, France, Czechia, Poland, Belgium, Luxembourg, Netherlands, Denmark), or Copernicus GLO-30 with the NZ seam rule | Alpine rivers rising in Austria and Switzerland; Erzgebirge and Bavarian Forest rivers partly in Czechia; the Rur from Belgium | German catchments do not stop at the border (§6) |
| Not usable | Copernicus DEM **EEA-10** | | Restricted to eligible users: EU institutions and Copernicus services, plus EU-based public authorities from 2025-07-01 [search]. A private project does not qualify |

## 2. Federal and EU datasets

| Name | Provider | URL | Coverage | Resolution / accuracy | CRS / vertical | Access | Licence | Dates | Notes |
|---|---|---|---|---|---|---|---|---|---|
| DGM200, DGM1000 | BKG (Bundesamt für Kartographie und Geodäsie) | <https://gdz.bkg.bund.de> [UNVERIFIED] | Germany | 200 m, 1000 m | ETRS89 / UTM 32 (EPSG:25832) or geographic [UNVERIFIED]; DHHN2016 | Download | dl-de/by-2-0, credit "© GeoBasis-DE / BKG (year)" [UNVERIFIED] | | Too coarse for anything but overviews |
| DGM5 / DGM10 / DGM25 (federal compilations of the Länder data) | BKG | <https://gdz.bkg.bund.de> [UNVERIFIED] | Germany | 5-25 m | EPSG:25832; DHHN2016 | Download or order | **Open or fee-based: not known** [UNVERIFIED]. If open, DGM5 or DGM10 is a convenient one-file national fallback and pre-scan grid | | Check first: it would remove 16 downloads for the pre-scan |
| DGM1 Germany-wide (AdV compilation) | BKG for the AdV | | Germany | 1 m | EPSG:25832 | Historically federal users only [UNVERIFIED] | [UNVERIFIED] | | If open now, it replaces the 16-portal harvest |
| Copernicus DEM GLO-30 | ESA / Airbus / DLR | `s3://copernicus-dem-30m/` [probe] | Global | 1" lat x 1.5" lon at 50-60 N (tile N50 E013: 2400 x 3600 cells) [probe]; DSM, LE90 < 4 m [search] | EPSG:4326; EGM2008 [probe] | COG on public S3 [probe] | Copernicus WorldDEM-30 licence, free; credit "© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved" [probe] | TanDEM-X 2011-2015 [search] | Only for cross-border gaps and QA |
| Copernicus DEM EEA-10 | ESA | Copernicus Data Space | 39 European countries | 10 m (DSM) | EGM2008 | CDSE, eligible users only | CCM licence | | Not usable here [search] |
| EEA high-resolution LiDAR DTM / DSM (CIS2 records 881, 882, 884) | EEA / Copernicus in-situ | <https://cis2.eea.europa.eu/data/882> | EU27, "could be not complete" | LiDAR ground returns | | | "Data Policy Restricted" [search] | record updated late 2025 [search] | Not open |
| EU-DEM v1.1 | EEA | | EEA39 | 25 m DSM | | | | | Retired, replaced by Copernicus DEM [UNVERIFIED] |
| EuroDEM | EuroGeographics | | Europe | ~1:100k | | | "restricted" [search] | record 2020 | Not useful |

**EU high-value datasets** (Commission Implementing Regulation (EU) 2023/138): elevation is in the geospatial
category, and the rules apply from June 2024 [search]. The requirement of CC BY 4.0 or an equivalent or less
restrictive licence, with bulk download and APIs, comes from prior knowledge of the regulation text [UNVERIFIED].
Check its annex on EUR-Lex (<https://eur-lex.europa.eu/eli/reg_impl/2023/138/oj>).

## 3. The 16 Länder (expected status; every cell [UNVERIFIED])

"Confidence" rates the author's prior knowledge, not a check. CRS: EPSG:25832 = ETRS89 / UTM zone 32N,
EPSG:25833 = zone 33N. Vertical: DHHN2016 (NHN) everywhere for current data.

| Land | Agency | Portal (expected) | DGM1 open | Licence (expected) | CRS | Formats (expected) | Whitewater relevance | Confidence |
|---|---|---|---|---|---|---|---|---|
| Baden-Württemberg | LGL | <https://opengeodata.lgl-bw.de> | yes, since ~2024 | dl-de/by-2-0 | 25832 | GeoTIFF, XYZ; LAZ | High: Black Forest (Wutach, Murg, Alb, Wiese), Allgäu edge | medium |
| Bayern | LDBV | <https://geodaten.bayern.de/opengeodata/> | yes | CC BY 4.0, credit "Bayerische Vermessungsverwaltung – www.geodaten.bayern.de" | 25832 | GeoTIFF 1 km tiles, LAZ point clouds, Meta4 download lists per municipality / district | **Very high**: Alps (Loisach, Isar, Ammer, Saalach, Lech and Iller tributaries), Bavarian Forest (Ilz, Regen, Wolfsteiner Ohe), Fichtelgebirge | medium-high |
| Berlin | SenStadt | <https://gdi.berlin.de> (Geoportal Berlin) | yes | dl-de/zero-2-0 | 25833 | XYZ ASCII | none | medium |
| Brandenburg | LGB | <https://data.geobasis-bb.de/geobasis/daten/dgm/> | yes, since ~2019 | dl-de/by-2-0, credit "© GeoBasis-DE/LGB" | 25833 | GeoTIFF, XYZ | none | medium-high |
| Bremen | GeoInformation Bremen | <https://www.geo.bremen.de> | likely | not known | 25832 | XYZ | none | low |
| Hamburg | LGV | <https://geoportal-hamburg.de>, Transparenzportal | yes | dl-de/by-2-0 | 25832 | XYZ | none | medium |
| Hessen | HVBG | <https://gds.hessen.de> | likely, since ~2024-2025 | not known (dl-de/zero-2-0 or by-2-0) | 25832 | not known | Medium: Rhön, Vogelsberg, Taunus creeks | low |
| Mecklenburg-Vorpommern | LAiV | <https://www.geoportal-mv.de> | likely | dl-de/by-2-0 | 25833 | XYZ | none | low |
| Niedersachsen | LGLN | <https://opengeodata.lgln.niedersachsen.de> | yes, since ~2023 | CC BY 4.0 or dl-de/by-2-0 | 25832 | GeoTIFF, LAZ | High: Harz (Oker, Ecker, Radau, Söse, Oder) | medium |
| Nordrhein-Westfalen | Geobasis NRW (Bezirksregierung Köln) | <https://www.opengeodata.nrw.de/produkte/geobasis/hm/> (`dgm1_tiff`, `dgm1_xyz`, `3dm_l_las`) | yes, since 2017-01-01 | **dl-de/zero-2-0** | 25832 | GeoTIFF and XYZ in 1 km tiles; LAZ "3D-Messdaten"; eastings in file names carry the zone prefix "32" | Medium: Sauerland, Eifel (Rur, Erft headwaters), Siegerland | high |
| Rheinland-Pfalz | LVermGeo RLP | <https://lvermgeo.rlp.de> (open data) | likely, since ~2022 | dl-de/by-2-0 | 25832 | not known | Medium: Eifel, Hunsrück, Pfälzerwald | low-medium |
| Saarland | LVGL | <https://geoportal.saarland.de> | not known | not known | 25832 | not known | low | low |
| Sachsen | GeoSN | <https://www.geodaten.sachsen.de> | yes, since ~2021-2022 | dl-de/by-2-0 | 25833 | XYZ / GeoTIFF; LAZ | **High**: Erzgebirge (Zschopau, Flöha, Schwarzwasser, Rote Weißeritz, Müglitz), Saxon Switzerland | medium |
| Sachsen-Anhalt | LVermGeo LSA | <https://www.lvermgeo.sachsen-anhalt.de> | likely | dl-de/by-2-0 | 25832 | not known | Medium-high: Harz (Bode, Selke, Ilse, Holtemme) | low-medium |
| Schleswig-Holstein | LVermGeo SH | <https://geodaten.schleswig-holstein.de> | likely, since ~2023 | CC BY 4.0 or dl-de | 25832 | not known | none | low |
| Thüringen | TLBG | <https://www.geoportal-th.de> (Offene Geodaten) | yes, since ~2017 | dl-de/by-2-0 | 25832 | XYZ, GeoTIFF; LAZ | Medium-high: Thuringian Forest (Schwarza, Schleuse), Thuringian Slate Mountains | medium-high |

Expected product properties, all [UNVERIFIED]: ground point density 4 to over 20 points per m2 in recent campaigns
(lower in the first 2000s campaigns); DGM1 vertical accuracy about 0.15-0.3 m in open terrain; re-flights every
5-10 years per Land, at different times in different Länder. Mostly leaf-off flights.

## 4. Datums and CRS

| Item | Germany | Consequence |
|---|---|---|
| Horizontal | ETRS89. UTM zone 32N (EPSG:25832) in the west and south; zone 33N (EPSG:25833) in Berlin, Brandenburg, Mecklenburg-Vorpommern and Sachsen [UNVERIFIED per Land] | Two projected systems. Either reproject the 33N Länder into 25832 (at 15 E and 51 N the scale error is ~+0.18 %, acceptable for gradients) or use ETRS89-LAEA (EPSG:3035), whose scale distortion stays below ~0.1 % within ~500 km of its 52 N / 10 E centre: Germany and Czechia fit. Both mean resampling the 1 m grids of some Länder. NZTM (EPSG:2193) is hard-coded in ~25 modules of the repository |
| Vertical | DHHN2016 (normal heights, NHN; EPSG:7837), quasigeoid GCG2016. Older data in DHHN92 (EPSG:5783) [UNVERIFIED] | DHHN92 to DHHN2016 differences are centimetres [UNVERIFIED]. Mixed-epoch Länder borders give small seams |
| Coast | NHN about mean sea level | NZ's `SEA_MAX_Z` and `TIDAL_MAX_M` work; the Wadden Sea and estuaries (Elbe, Weser) are tidal |

## 5. Access mechanics and volumes

- **No national COG or STAC** [UNVERIFIED]. Each Land has its own portal: direct file trees (NRW), Meta4 lists
  (Bayern), INSPIRE ATOM feeds, or map-based shops. Expect 16 download scripts, tile naming schemes and tile sizes
  (1 km or 2 km).
- **Formats**: GeoTIFF where offered; otherwise XYZ ASCII (~28 bytes per point: about 10 TB raw for the country,
  ~2.5-3.5 TB zipped [UNVERIFIED: estimate]). Convert everything once to LERC (1 mm) COGs with 512 blocks in one
  CRS. At NZ's 1.6 MB per km2 that is **~0.57 TB for Germany's 357,600 km2**, and the NZ streaming code then works
  unchanged.
- **LAZ point clouds**, if needed (canopy, re-gridding): tens of MB per km2, so 10-20 TB nationally
  [UNVERIFIED: estimate].
- **Compute**: on the NZ machine (4 cores, 15 GB), ~6 min per 32 km tile of land, so ~350 tiles take ~35 h. Restricting
  to the uplands (Alps, Mittelgebirge) cuts this by more than half.
- Download time dominates: at 50 MB/s, 1 TB takes ~5.6 h. Be polite to Land servers (rate limits are not known).

## 6. Coverage gaps, cross-border catchments and fallbacks

- No gaps are expected inside Germany [UNVERIFIED], so the NZ fallback machinery (seam rule, `dem_source = 8m`) is
  needed only at the border, where German rivers drain foreign land:
  - **Alps**: the Isar (Karwendel), Loisach, Lech, Inn, Saalach and Iller headwaters are in Austria and Switzerland.
  - **Erzgebirge and Bavarian Forest**: some headwaters are in Czechia (ČÚZK DMR 5G, CC BY 4.0: see
    [`../czechia/01-terrain.md`](../czechia/01-terrain.md)).
  - **Eifel**: the Rur rises in Belgium (Hautes Fagnes).
- Neighbours' open LiDAR DTMs [all UNVERIFIED]: Austria (Länder ALS DTMs and the national geoland.at products, CC BY
  4.0), Switzerland (swissALTI3D, free under the swisstopo open terms), France (IGN RGE ALTI and LiDAR HD, Licence
  Ouverte / Etalab 2.0), Luxembourg (0.5 m DTM 2024, a declared HVD [search]), Belgium (Wallonia, Flanders), the
  Netherlands (AHN, CC0), Denmark (DHM), Poland (GUGiK NMT). Where none is fetched: Copernicus GLO-30 with the seam
  rule, flagged.

## 7. Gotchas

1. **Sixteen sets of rules**: licence names (dl-de/by-2-0 needs attribution, dl-de/zero-2-0 does not, CC BY 4.0),
   attribution strings, formats, tiling, update years. Record the Land and the survey year per reach, as NZ records
   `lidar_survey` and `lidar_year`.
2. **Mixed survey years at Land borders**: seams of decimetres, and possibly a different water treatment on each
   side. Compute `seam` statistics on both sides of every Land border before routing across it.
3. **Two UTM zones**, plus zone-prefixed eastings in some file names and XYZ files (e.g. 32xxxxxx). Points of XYZ
   grids may sit on cell centres or corners: a half-cell (0.5 m) shift if read wrong.
4. **XYZ ASCII**: about 10x the volume and slow to parse. Convert once, in parallel, to COG.
5. **Precision**: XYZ files with centimetre (or coarser) heights break `lidarpipe.water_flags`. Its "flattened" rule
   (8 neighbours within 2 mm) fires on any locally flat cm-rounded ground, and its "planar" rule (Laplacians below
   1 cm) at that precision. Recalibrate per source, or derive water from water polygons (axis 02) instead.
6. **Water surfaces**: how each Land treats rivers and lakes (interpolated across, filled at a breakline level, or
   void) is not known [UNVERIFIED]. NZ's lake-hole rule (a no-data hole with a flattened rim) may never fire; use
   mapped water bodies (ATKIS Basis-DLM, OSM) for lakes and reservoirs.
7. **Bridges** are expected to be removed from DGM1 (good for routing), but road and rail **embankments with
   culverts stay** [UNVERIFIED]. Priority-Flood then fills ponds behind every embankment and paths detour. NZ never
   implemented breaching (no breach code in `src/`). Germany's dense infrastructure makes this matter more than in
   NZ: measure the flats behind embankments on a lowland and an upland tile.
8. **Weirs and mills**: German rivers have very many transverse structures. In a DTM they look like falls: 1 m
   steps (`steps_n`, `falls1m_n`) that are weirs. Cross-axis 07 (dams/hydro) must supply a barrier layer to flag
   them.
9. **Canopy**: leaf-off ALS sees the ground well, but Alpine gorges (Klammen) have overhangs and very narrow
   floors. Check the 1 m channel in a few Klammen (Partnachklamm, Höllentalklamm, Breitachklamm) against photos.
10. **Licence fine print**: dl-de/by-2-0 requires naming the source, a licence link and changes. Some Länder add
    their own clauses [UNVERIFIED]. The site credits must list each Land.

## 8. Open questions for the owner

1. Whole country or uplands only (Alps, Black Forest, Harz, Erzgebirge, Bavarian Forest, Sauerland and Eifel,
   Thuringian Forest)?
2. One national CRS (EPSG:25832, or EPSG:3035 for a joint Germany-Czechia build) with resampling of the 33N Länder,
   or native zones with a cross-CRS merge?
3. How far to follow foreign headwaters (Austria and Switzerland in particular): their LiDAR, or Copernicus GLO-30
   with the seam rule?
4. Storage: ~0.6 TB of converted COGs (plus temporary space for the downloads) versus NZ's streaming with no storage.
5. Implement embankment breaching before Germany, or accept fill-only and flag lowland flats?

## 9. Verification to do (exact checks), and sources

None of the provider pages could be opened from this session (accessed 2026-11-29). For each Land: open the portal,
confirm (a) the DGM1 licence name and version and the attribution text, (b) the format and tile size, (c) the CRS
and height system, (d) the survey years (a coverage-by-year layer if one exists), (e) the treatment of water and
bridges in the product description, (f) bulk access (file tree, ATOM, Meta4) and any rate limits.

| Source | Status |
|---|---|
| Copernicus GLO-30 tile `Copernicus_DSM_COG_10_N50_00_E013_00_DEM` (covers the Erzgebirge and northern Bohemia): header, `eula_F.pdf`, tile XML (EGM2008 EPSG:3855, WGS84-G1150) <https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N50_00_E013_00_DEM/> | [probe] |
| Copernicus DEM access rules: <https://dataspace.copernicus.eu/node/2534> (EEA-10 for public authorities, 2025-07-01), <https://dataspace.copernicus.eu/node/2538>, <https://dataspace.copernicus.eu/node/4100> | [search] |
| HVD regulation: <https://data.europa.eu/en/news-events/news/high-value-datasets-what-has-changed-and-what-will-come-next>; regulation text <https://eur-lex.europa.eu/eli/reg_impl/2023/138/oj> | [search] / text not opened |
| EEA LiDAR DTM records: <https://cis2.eea.europa.eu/data/881>, <https://cis2.eea.europa.eu/data/882>, <https://cis2.eea.europa.eu/data/884> | [search] |
| Luxembourg DTM 2024 (HVD): <https://inspire-geoportal.ec.europa.eu/srv/api/records/ef31410a-41ec-440c-97a1-eebb6f6f0e58> | [search] |
| Every Land portal in §3, BKG <https://gdz.bkg.bund.de>, GovData <https://www.govdata.de>, the licence texts <https://www.govdata.de/dl-de/by-2-0> and <https://www.govdata.de/dl-de/zero-2-0> | [UNVERIFIED]: hosts not allowed; search budget exhausted |

Hosts to allow for verification: `opengeodata.lgl-bw.de`, `geodaten.bayern.de`, `gdi.berlin.de`,
`data.geobasis-bb.de`, `www.geo.bremen.de`, `geoportal-hamburg.de`, `gds.hessen.de`, `www.geoportal-mv.de`,
`opengeodata.lgln.niedersachsen.de`, `www.opengeodata.nrw.de`, `lvermgeo.rlp.de`, `geoportal.saarland.de`,
`www.geodaten.sachsen.de`, `www.lvermgeo.sachsen-anhalt.de`, `geodaten.schleswig-holstein.de`, `www.geoportal-th.de`,
`gdz.bkg.bund.de`, `www.govdata.de`, `eur-lex.europa.eu`.
