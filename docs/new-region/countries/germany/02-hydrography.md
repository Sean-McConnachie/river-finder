# Germany: hydrography and reference river networks (axis 02)

Researched 2026-11-29 for porting river-finder. The NZ reference is
[`../new-zealand/02-hydrography.md`](../new-zealand/02-hydrography.md); the generic checklist is in
[`../../02-hydrography.md`](../../02-hydrography.md).

**Read first.** No German portal was reachable from this session (gdz.bkg.bund.de, sgx.geodatenzentrum.de,
geoportal.bafg.de, geoportal.de and the Länder portals are outside the network allowlist), and the shared web-search
budget ran out before the German queries. Apart from the EU-wide datasets and the OSM samples, **this file rests on
prior knowledge and must be checked** before use. Tags:

| Tag | Meaning |
|---|---|
| **[V]** | read directly today: Overture / OSM samples only |
| **[S]** | confirmed today by a search-engine summary of the provider's page (page not opened) |
| **[U]** | **UNVERIFIED**: prior knowledge to mid-2026; reason: host blocked and search budget exhausted |

## Recommended sources

Germany has **no single national network like REC2** (topology + catchment areas + names, open). Hydrography is
mapped by the 16 Länder survey offices (ATKIS) and, separately, by the Länder water agencies (water-management
networks with the Gewässerkennzahl and catchment-area registers).

| Role (main report §1) | Recommendation | Why |
|---|---|---|
| Reference network for topology (R3-R5, R13) | **INSPIRE Hydrography – Network (HY-N)** from ATKIS Basis-DLM, per Land; or **EU-Hydro v1.3** (one schema for the whole country, and for the foreign upstream catchments) | INSPIRE HY-N is noded and has a flow direction [U]. EU-Hydro has `OBJECT_ID` → `NEXTDOWNID` topology, 1:30,000 [S]. |
| Catchment areas for validation (R1, R6) | **Länder catchment-area registers** (Gewässerkundliches Flächenverzeichnis, per Gewässerkennzahl) [U] + **gauge catchment areas** (Deutsches Gewässerkundliches Jahrbuch, Pegelonline; flow axis) [U] | Official areas on official divides, independent of our DEM. Neither ATKIS nor EU-Hydro lines carry cumulative areas [U]. |
| Tile inflows at national borders (R2) | **EU-Hydro** (or HydroSHEDS / MERIT for areas) for the foreign headwaters: Alpine Rhine, Inn, Isar, Loisach, Lech, Saalach, Salzach (AT / CH), Moselle, Saar, Sauer (FR / LU), Rur (BE), Elbe, Lusatian Neisse, Großer Regen (CZ) [U] | Several Bavarian alpine whitewater rivers rise in Austria: inflows decide their flood size. |
| Lines and names (R7, R8, R14) | **ATKIS Basis-DLM** `AX_Gewaesserachse` (axis lines) and `AX_Fliessgewaesser` (polygons) [U] | ±3 m positional accuracy for key features [U]; names and second names (Sorbian); perennial flag; canal and ditch functions; flow direction. |
| Join key | **Gewässerkennzahl (GKZ)** (LAWA hierarchical code) [U]; WFD water-body codes (WISE) [S] | Links registers, WFD status, flood maps and gauges. OSM carries it as `ref:fgkz` in places [V]. |
| Lakes (R10) | Basis-DLM `AX_StehendesGewaesser`, water-level points (`AX_Wasserspiegelhoehe`) [U] | Levels for DEM holes; reservoirs (dams axis). |
| Sea (R11) | Basis-DLM `AX_Meer` / coastline [U]; EU-Hydro coastline [S] | The Wadden Sea and tidal estuaries need a mean-high-water line, not a height threshold. |
| Gazetteer | BKG **GN250** (Geographische Namen 1:250 000) [U]; names in Basis-DLM | National, dl-de/by-2-0 [U]. |

## Dataset table: national, federal and EU-wide

| Dataset | Provider | URL | Coverage | Scale | Attributes | Access | Licence + attribution | Dates | Tag |
|---|---|---|---|---|---|---|---|---|---|
| **ATKIS Basis-DLM** (AAA model), Gewässer group | AdV standard; produced by each Land survey office | https://www.adv-online.de (standard); Länder portals below | Germany, per Land | 1:10,000-1:25,000 content; **±3 m** for key features [U] | `AX_Gewaesserachse`: name (`NAM`), second name (`ZNM`), function (`FKT`: river, canal, ditch, brook ...), hydrological feature (`HYD`: perennial / not perennial / dry), flow direction (`FLR`), width class, dedication (`WDM`: 1st / 2nd / 3rd order, federal waterway); `AX_Fliessgewaesser`, `AX_StehendesGewaesser`, `AX_Meer`, `AX_Gewaessermerkmal` (springs, waterfalls ...), `AX_Wasserspiegelhoehe`, `AX_Gewaesserstationierungsachse` (GKZ and stationing) [all U] | NAS (XML); many Länder offer Shapefile / GeoPackage; INSPIRE HY via WFS / Atom feeds | Länder open-data licences: **dl-de/by-2-0** or **dl-de/zero-2-0** or CC BY 4.0 [U]. Example attribution "© GeoBasis-DE / <office> (2026)" [U] | updated every 1-3 years [U] | [U] |
| INSPIRE Hydrography (HY-N network, HY-P physical waters) | Länder (from Basis-DLM) | via https://www.geoportal.de [U] | per Land | as Basis-DLM | `WatercourseLink`, `HydroNode`, `flowDirection`, `geographicalName` [U] | WFS / Atom download services | as above [U] | — | [U] |
| **DLM250** (Gewässer layers) | BKG | https://gdz.bkg.bund.de [U] | Germany | 1:250,000 | names, Gewässerkennzahl [U] | download (sgx.geodatenzentrum.de) [U] | **dl-de/by-2-0**, "© GeoBasis-DE / BKG (2026)" [U] | yearly [U] | [U] |
| Basis-DLM, nationwide | BKG | https://gdz.bkg.bund.de [U] | Germany | as Basis-DLM | as Basis-DLM | historically for federal agencies or charged; may be open since the EU High-Value Datasets rule (applies from 9 June 2024) [U] | [U] | — | [U] |
| **GN250** | BKG | https://gdz.bkg.bund.de [U] | Germany | 1:250,000 points | names, feature class, second names | download | dl-de/by-2-0 [U] | yearly [U] | [U] |
| **EU-Hydro River Network v1.3** | Copernicus Land Monitoring Service (EEA) | https://land.copernicus.eu/en/products/eu-hydro/eu-hydro-river-network-database | Europe in 35 basins (incl. DE and its foreign catchments) | **1:30,000** lines from 2006-2012 imagery; EU-DEM (25 m) drainage merged into `River_Net_l` [S] | `OBJECT_ID`, `NEXTDOWNID`, `NEXTUPID`; layers `River_Net_l`, `Canals_l`, `Ditches_l`, inland water, coastline; v1.3 fixed topology in several basins [S]; names, Strahler [U] | GDB per basin; **EU Login** needed to download [S] | Copernicus free and open; attribution "© European Union, Copernicus Land Monitoring Service <year>, European Environment Agency (EEA)" [U] | **Nov 2020**; an update project exists [S] | [S] |
| **WISE WFD reference spatial data sets** (river water bodies) | EEA, from German reporting | https://sdi.eea.europa.eu (v1.9 report linked below) | DE river water bodies | lines from the Länder networks [U] | `euSurfaceWaterBodyCode` (e.g. `DEBY_...` [U]), name, river basin district; WISE URIs [S] | GeoPackage, ESRI REST [S] | EEA reuse (CC BY 4.0) [U] | 2022 cycle, public v1.9 Sept 2025 [S] | [S] |
| WasserBLIcK | BfG (federal-Länder WFD platform) | https://www.wasserblick.net [U] | Germany | — | WFD reporting data, water bodies, river basin districts [U] | portal | [U] | 2021/22 reports [U] | [U] |
| Geoportal der BfG | Federal Institute of Hydrology | https://geoportal.bafg.de [U] | Germany | 1:250k-1:1M [U] | catchments, gauges, federal waterways, Hydrological Atlas of Germany [U] | WMS / WFS / download [U] | [U] | — | [U] |
| Federal waterways (Bundeswasserstraßen) | WSV / GDWS | https://www.gdws.wsv.bund.de [U] | ~7,300 km of federal waterways [U] | 1:2,000 (DBWK2) [U] | waterway km (stationing), class, weirs and locks [U] | WSV geodata portal [U] | dl-de/zero-2-0 or dl-de/by-2-0 [U] | — | [U] |
| Pegelonline (gauges, water levels) | WSV | https://www.pegelonline.wsv.de [U] | federal waterway gauges | points | gauge catchment area, levels | REST API | dl-de/zero-2-0 [U] | live | [U] (flow axis) |
| Gewässerkennzahl (GKZ) | LAWA scheme; codes kept by the Länder | https://www.lawa.de [U] | Germany | — | hierarchical decimal code: first digit = main basin (1 Danube, 2 Rhine, 3 Ems, 4 Weser, 5 Elbe, 6 Oder, 7 Meuse, 9 coastal rivers) [U] | in Länder networks and registers | — | — | [U] |

## Dataset table: Länder

Each Land has two kinds of source: the **survey office** (ATKIS Basis-DLM, open-data portal) and the **water agency**
(water-management network with GKZ, river stationing and catchment registers). Every row below is **[U]**: the
portals, the open status and the licences were not checked today. With the EU High-Value Datasets rule (Regulation
(EU) 2023/138, applying from 9 June 2024), geospatial base data including hydrography should be open and free in
every Land by now [U].

| Land | CRS (UTM zone) | Survey office / ATKIS portal | Water-agency network and registers | Licence (to check) |
|---|---|---|---|---|
| Baden-Württemberg (BW) | 32 | LGL, opengeodata.lgl-bw.de | LUBW **AWGN** (Amtliches Wasserwirtschaftliches Gewässernetz, 1:10,000, with GKZ and catchments) | dl-de/by-2-0 |
| Bayern (BY) | 32 | LDBV, geodaten.bayern.de/opengeodata | LfU **FGN25** (river network 1:25,000), Gewässerkundliches Flächenverzeichnis | CC BY 4.0 |
| Berlin (BE) | 33 | Geoportal Berlin (FIS-Broker) | SenUMVK water network | dl-de/zero-2-0 |
| Brandenburg (BB) | 33 | LGB, geobasis-bb.de | LfU "Gewässernetz Brandenburg" (1:10,000) | dl-de/by-2-0 |
| Bremen (HB) | 32 | GeoInformation Bremen | SKUMS | CC BY 4.0 |
| Hamburg (HH) | 32 | LGV, Transparenzportal | BUKEA | dl-de/by-2-0 |
| Hessen (HE) | 32 | HVBG, gds.hessen.de | HLNUG Gewässerkundliches Flächenverzeichnis, GewISS | dl-de/zero-2-0 |
| Mecklenburg-Vorpommern (MV) | 33 | LAiV, GAIA-MV | LUNG water network | CC BY 4.0 |
| Niedersachsen (NI) | 32 | LGLN, opengeodata.lgln.niedersachsen.de | NLWKN water network | CC BY 4.0 |
| Nordrhein-Westfalen (NW) | 32 | Geobasis NRW, opengeodata.nrw.de | LANUK **GSK3** (Gewässerstationierungskarte: GKZ and river km) | dl-de/zero-2-0 |
| Rheinland-Pfalz (RP) | 32 | LVermGeo RLP | LfU RLP water network, Flächenverzeichnis | dl-de/by-2-0 |
| Saarland (SL) | 32 | LVGL | LUA | dl-de/by-2-0 |
| Sachsen (SN) | 33 | GeoSN, geodaten.sachsen.de | LfULG Fließgewässernetz, catchments | dl-de/by-2-0 |
| Sachsen-Anhalt (ST) | 32 | LVermGeo ST | LHW | dl-de/by-2-0 |
| Schleswig-Holstein (SH) | 32 | LVermGeo SH | LfU SH | CC BY 4.0 |
| Thüringen (TH) | 32 | TLBG, geoportal-th.de | TLUBN | dl-de/by-2-0 |

Whitewater is concentrated in Bavaria (Alps and the Bavarian Forest), Baden-Württemberg (Black Forest), Saxony
(Erzgebirge), NRW and Hesse (Sauerland, Eifel), Lower Saxony (Harz) and Thuringia. Start there.

## What the OSM samples show [V]

Overture `base/water`, release 2026-11-18.0, read today:

| Box (about 0.25° x 0.15°) | River / stream / canal lines | Named | Intermittent | Notes |
|---|---:|---:|---:|---|
| Sauerland, NRW (7.90-8.15 E, 51.10-51.25 N) | 3,539 | 1,517 | 88 | 23 lines with `ref:fgkz` (the Gewässerkennzahl); 9 `source=nrw atlas DTK10` |
| Erzgebirge, Saxony / Czech border (12.90-13.15 E, 50.45-50.60 N) | 1,699 | 328 | 335 | 461 `source=dibavod` on the Czech side; 21 `alt_name:cs` |
| Harz, Lower Saxony (10.45-10.70 E, 51.70-51.85 N) | 1,981 | 815 | 269 | traced from imagery and historic maps |
| Upper Lusatia, Saxony (14.30-14.50 E, 51.15-51.30 N) | 683 | 287 | 12 | **306 ditches**; 245 lines with an **Upper Sorbian** name (`names.common.hsb`) |
| Bavarian Alps, Isar (11.35-11.60 E, 47.45-47.62 N) | 1,234 | 195 | **296** | 26 waterfall features |
| Swabian Alb, Danube sink (8.70-8.90 E, 47.90-48.00 N) | 512 | 177 | 98 | **292 ditches**; one line with `canoe=yes` and the note "Pegel oft zu niedrig zum befahren" ("gauge often too low to paddle") |

OSM density in Germany is high and fairly even. The Gewässerkennzahl appears only sporadically.

## Coverage gaps and fallbacks

- **Catchment areas**: no national open product carries cumulative areas on a fine network [U]. Use the Länder
  registers and gauge areas; EU-Hydro and CCM2 as uniform but older alternatives; MERIT Hydro / Hydrography90m
  for a global check.
- **Foreign headwaters**: Alpine Rhine and Lake Constance (CH, AT, LI), Inn (CH, AT), **Isar and Loisach (rise in
  Tyrol)**, Lech (AT), Saalach and Salzach (AT), Moselle, Saar, Sauer (FR, LU), Rur (BE), Elbe and Lusatian Neisse
  (CZ), Großer Regen (CZ) [U]. Use EU-Hydro or a cross-border DEM (terrain axis).
- **Land borders**: each Land maps its own network; lines may not be edge-matched at Land borders [U].

## Gotchas (Germany)

1. **Sixteen schemas and portals.** ATKIS is one standard (AAA / NAS), but Land exports differ in format, date and
   licence [U]. The water agencies' networks differ more.
2. **Two UTM zones**: ETRS89 / UTM 32N (EPSG:25832) in most Länder, 33N (EPSG:25833) in Berlin, Brandenburg,
   Mecklenburg-Vorpommern and Saxony [U]. Older water data may still be in DHDN / Gauss-Krüger (EPSG:31466-31469)
   [U]. Heights: DHHN2016 [U].
3. **Ditches and drains** are dense in the lowlands and in Lusatia (45 % of the sampled Lusatian lines) [V]; drop
   them by class (`FKT` ditch, OSM `ditch` / `drain`), not by order.
4. **Karst transfer**: the Danube sinks between Immendingen and Fridingen and reappears at the Aachtopf, in the Rhine
   basin [U]. DEM routing keeps it in the Danube. The Franconian Jura and the Paderborn plateau also have losing
   streams [U]. Flag from geology.
5. **Canals across divides**: the Main-Danube Canal crosses the European watershed, with water moved from the Danube
   basin to the Main [U]; also the Mittelland, Dortmund-Ems, Elbe-Lübeck and Kiel canals. Mill races (Mühlgräben) split
   flow along many rivers.
6. **Tides**: tidal water reaches the Geesthacht weir on the Elbe (~140 km inland), Bremen on the Weser and the
   Herbrum weir on the Ems [U]; the Wadden Sea has 2-4 m tides [U]. Land below sea level (polders, the
   Neuendorf-Sachsenbande depression at ~−3.5 m) [U] must not become sea: use the coastline and connectivity, not
   `SEA_MAX_Z` / `TIDAL_MAX_M` (`nz1m.py:74-75`).
7. **Names change along a river**: Ammer → Ammersee → **Amper**; Brigach + Breg → Donau; Fränkische Saale vs Saale.
   `models.norm_river` drops parentheses (`Ammer (Amper)` → `ammer`) and, worse, every non-ASCII letter (`Große Mühl`
   → `gro e m hl`, `Wörnitz` → `w rnitz`; tested today). It needs Unicode folding (ä → a or ae, ß → ss), German
   generic words (Bach, Fluss, Ache, Aach, Graben, Kanal, Wasser, Beke, Siepen) and fork words (Große / Kleine,
   Weiße / Schwarze / Rote, Obere / Untere, Wilde, Fränkische).
8. **Minority languages**: Upper Sorbian (`hsb`) and Lower Sorbian (`dsb`) names in Saxony and Brandenburg (in OSM
   [V]; in Basis-DLM as the second name `ZNM` [U]); North Frisian and Danish in Schleswig-Holstein [U].
9. **Impounded rivers**: Main, Neckar, Mosel, Saar and others are chains of weirs (WSV); Bavarian alpine rivers have
   diversions (e.g. the Isar at Krün [U]). Dams axis.
10. **Licences**: dl-de/by-2-0 requires naming the source and linking the licence; dl-de/zero-2-0 needs nothing;
    several Länder use CC BY 4.0 [U]. All three allow commercial use [U], so no NC constraint in Germany.
11. **Gewässerkennzahl**: one hierarchical code, but its depth and digits below the basin level are Land-specific,
    and canals and ditches may share codes [U]. Use it as a join key, not as topology.
12. **ATKIS axes are cartographic**: lines may run through lakes as "virtual" axes, and the flow direction is a
    flag that can be missing [U]. Node and orient them yourself, as `linz.stream_order` does for LINZ.

## Open questions (Germany)

1. Länder ATKIS / INSPIRE (16 downloads, better geometry and names) or EU-Hydro (one download, 2006-2012, EU Login)
   for the first region?
2. Which Länder first (Bavaria and Baden-Württemberg for the Alps and the Black Forest; Saxony; NRW)?
3. Foreign headwaters: a cross-border DEM, or EU-Hydro inflows at the border?
4. Validation target when the areas come from Länder registers rather than a REC2-like network?
5. Show Sorbian names next to German ones?
6. Allow the hosts needed to check the [U] items: `gdz.bkg.bund.de`, `sgx.geodatenzentrum.de`, `www.geoportal.de`,
   `geoportal.bafg.de`, `www.wasserblick.net`, `land.copernicus.eu`, `sdi.eea.europa.eu`, and each Land's open-data
   host (hostnames themselves [U]).

## Sources

Accessed 2026-11-29 by search-engine summary (pages not opened), unless marked.

- EU-Hydro River Network Database: https://land.copernicus.eu/en/products/eu-hydro/eu-hydro-river-network-database ; user guide https://land.copernicus.eu/en/technical-library/eu-hydro_user_guide/@@download/file ; metadata v1.3 https://sdi.eea.europa.eu/catalogue/copernicus/api/records/393359a7-7ebd-4a52-80ac-1a18d5f3db9c
- EU-Hydro topology fields (object_id, nextdownid): https://www.nature.com/articles/s41597-022-01787-4
- EU-Hydro review and update, use cases: https://land.copernicus.eu/en/products/eu-hydro/eu-hydro_d1_usecases_requirements_v1-0_forpub.pdf/@@download/file
- WISE WFD reference spatial data sets v1.9 (Sept 2025): https://sdi.eea.europa.eu/catalogue/api/records/708ff467-f737-4bc0-89bb-0ec8160e8727/attachments/WISE_WFD_ReferenceSpatialDataSets_2025-09%20v1.9.pdf ; reporting help https://cdr.eionet.europa.eu/help/WFD/WFD_780_2022
- CCM2: https://data.jrc.ec.europa.eu/collection/ccm · ECRINS: https://www.eea.europa.eu/data-and-maps/data/european-catchments-and-rivers-network
- Overture Maps 2026-11-18.0 `theme=base/type=water` (read directly): s3://overturemaps-us-west-2/release/2026-11-18.0/
- Not accessed ([U]): AdV https://www.adv-online.de ; BKG https://gdz.bkg.bund.de ; GovData licences https://www.govdata.de/dl-de/by-2-0 and https://www.govdata.de/dl-de/zero-2-0 ; Geoportal.de https://www.geoportal.de ; BfG https://geoportal.bafg.de ; WasserBLIcK https://www.wasserblick.net ; WSV https://www.gdws.wsv.bund.de ; Pegelonline https://www.pegelonline.wsv.de ; LAWA https://www.lawa.de ; EU HVD Regulation 2023/138 https://eur-lex.europa.eu/eli/reg_impl/2023/138/oj ; the Länder portals in the table above
