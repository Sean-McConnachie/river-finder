# Czechia: hydrography and reference river networks (axis 02)

Researched 2026-11-29 for porting river-finder. The NZ reference is
[`../new-zealand/02-hydrography.md`](../new-zealand/02-hydrography.md); the generic checklist is in
[`../../02-hydrography.md`](../../02-hydrography.md).

**Read first.** No Czech portal was reachable from this session (www.dibavod.cz, geoportal.cuzk.gov.cz,
ags.cuzk.gov.cz and the eAGRI / Povodí sites are outside the network allowlist), and the shared web-search budget ran
out before the Czech queries. Apart from the EU-wide datasets and the OSM samples, **this file rests on prior knowledge
and must be checked** before use. Tags:

| Tag | Meaning |
|---|---|
| **[V]** | read directly today: Overture / OSM samples only |
| **[S]** | confirmed today by a search-engine summary of the provider's page (page not opened) |
| **[U]** | **UNVERIFIED**: prior knowledge to mid-2026; reason: host blocked and search budget exhausted |

## Recommended sources

| Role (main report §1) | Recommendation | Why |
|---|---|---|
| Reference network (R1-R6, R13) | **DIBAVOD** (VÚV TGM): watercourse sections with watercourse ids, plus the **4th-order catchments** with hydrological order numbers (ČHP) and areas [U] | The closest analogue to REC2: a national water-management network (from ZABAGED, 1:10,000 [U]) and official small catchments (~10 km² each [U]) that can be accumulated for areas. OSM's Czech waterways were imported from it (`dibavod:id` on most lines) [V]. |
| Catchment areas for validation (R1) | **ČHP catchments** (hydrological division of the Czech Republic, ČHMÚ / VÚV TGM) [U] + **ČHMÚ gauge catchment areas** (flow axis) [U] | Official divides; independent of our DEM if the divides were drawn from maps rather than our DEM (check). |
| Lines and names (R7, R8) | **ZABAGED** polohopis (ČÚZK), hydrography at 1:10,000 [U] | The national base map: names, underground sections, artificial vs natural courses [U]; OSM carries `ref:zabaged` in places [V]. |
| Join key | **IDVT** (watercourse id of the CEVT, the central register of watercourses) [U]; ČHP; WFD water-body codes (WISE) [S] | Links DIBAVOD, CEVT, the Povodí enterprises' data, WFD status and gauges. |
| Tile inflows at borders (R2) | **EU-Hydro v1.3** [S] (or HydroSHEDS / MERIT for areas) for the foreign headwaters: Ohře / Eger (DE), Lužnice / Lainsitz and Malše / Maltsch (AT), Dyje / Thaya (crosses the AT border) [U] | Czechia is mostly a source country, but these rivers enter with foreign area. |
| Lakes (R10) | DIBAVOD reservoirs and ponds [U]; ZABAGED water areas [U] | ~24,000 fishponds (rybníky) [U]; reservoir cascades (dams axis). |
| Sea (R11) | not needed (landlocked) | — |
| Gazetteer | ČÚZK **Geonames** (database of standardised geographic names) [U] | Official names linked to ZABAGED [U]. |

## Dataset table

| Dataset | Provider | URL | Coverage | Scale | Attributes | Access | Licence + attribution | Dates | Tag |
|---|---|---|---|---|---|---|---|---|---|
| **DIBAVOD** (Digitální báze vodohospodářských dat) | VÚV TGM (T. G. Masaryk Water Research Institute) | https://www.dibavod.cz | Czechia | from ZABAGED 1:10,000 (2nd generation; the 1st was from DMÚ 25, 1:25,000) [U] | layers (codes to check): **A01** watercourse sections, **A02** fine watercourse sections (split at confluences, oriented), **A05** reservoirs, **A06** marshes and wetlands, **A07** 4th-order catchments (ČHP, area), **A08** hydrological divides of orders I-IV [U]. Fields: watercourse id (`TOK_ID` = IDVT [U]), name (`NAZ_TOK` [U]), ČHP, area | free download of zipped Shapefiles, S-JTSK [U]; also WMS via HEIS VÚV (heis.vuv.cz) [U] | free with citation "© VÚV TGM, v.v.i." and the ZABAGED credit [U]; possibly CC BY 4.0 [U] | updated every few years [U] | [U] |
| **ZABAGED** polohopis (base geographic data) | ČÚZK (Czech Office for Surveying, Mapping and Cadastre) | https://geoportal.cuzk.gov.cz | Czechia | 1:10,000; ±5 m class [U] | watercourse lines (name, IDVT, natural / artificial, **underground section** flag, width class), water areas, ponds, reservoirs, marshes, weirs, waterfalls and rapids (to check) [U] | download per ZM10 map sheet or whole country (GML, Shapefile), WMS / WFS, INSPIRE HY [U] | open and free since 2023-2024 (HVD), **CC BY 4.0**, "© ČÚZK" [U] | updated continuously, yearly releases [U] | [U] |
| **CEVT** (Centrální evidence vodních toků) | Ministry of Agriculture (MZe); kept with VÚV TGM [U] | https://eagri.cz [U] | all watercourses | — | **IDVT**, name, watercourse manager (Povodí s.p., Lesy ČR ...), significant / minor watercourse [U] | eAGRI registers; in DIBAVOD [U] | [U] | — | [U] |
| **Hydrological order numbers (ČHP)** and the hydrological division | ČHMÚ (hydrology), VÚV TGM | https://www.chmi.cz [U] | Czechia | 1st-4th order; ~9,000 4th-order units of ~10 km² [U] | ČHP code `n-nn-nn-nnn(n)` (e.g. 1-09-01-0010: 1 = Labe, 2 = Odra, 4 = Dunaj / Morava [U]), area | in DIBAVOD A07 / A08 [U] | as DIBAVOD [U] | — | [U] |
| Povodí state enterprises | Povodí Labe, Vltavy, Ohře, Moravy, Odry | https://www.pla.cz · https://www.pvl.cz · https://www.poh.cz · https://www.pmo.cz · https://www.pod.cz [U] | their basins | — | significant watercourses, reservoirs, river km, real-time levels and flows | web maps, some open data [U] | [U] | live | [U] (flow and dams axes) |
| WFD river water bodies (útvary povrchových vod) | VÚV TGM / MŽP; in WISE | https://heis.vuv.cz [U]; WISE (below) | Czechia | — | `euSurfaceWaterBodyCode` (`CZ...` [U]), name, basin district | GeoPackage, ESRI REST (WISE) [S] | EEA reuse (CC BY 4.0) [U] | 2022 cycle, public v1.9 Sept 2025 [S] | [S] |
| **Geonames** (geographic names database) | ČÚZK | https://geoportal.cuzk.gov.cz [U] | Czechia | points / linked to ZABAGED | standardised names of watercourses and lakes [U] | download, WFS [U] | CC BY 4.0 [U] | — | [U] |
| **EU-Hydro River Network v1.3** | Copernicus Land (EEA) | https://land.copernicus.eu/en/products/eu-hydro/eu-hydro-river-network-database | Europe incl. CZ and the foreign headwaters | 1:30,000 [S] | `OBJECT_ID`, `NEXTDOWNID`, `NEXTUPID`; canals, ditches, inland water [S] | GDB per basin; EU Login [S] | Copernicus free and open [U attribution] | Nov 2020 [S] | [S] |

## What the OSM samples show [V]

Overture `base/water`, release 2026-11-18.0, read today:

| Box (about 0.25° x 0.15°) | River / stream / canal lines | Named | Intermittent | Notes |
|---|---:|---:|---:|---|
| Moravian Karst (16.60-16.80 E, 49.30-49.45 N) | 676 | 259 | 43 | 584 with `dibavod:id` (12-digit values such as `414230000100`), 38 `ref:zabaged`, 9 `alt_name:de`, 182 `tunnel` (culverts or underground) |
| Šumava, Vltava (13.70-13.95 E, 48.85-49.00 N) | 1,177 | 163 | 38 | 988 `dibavod:id`; 6 `whitewater:section_grade` tags; names in `de` on 29 lines |
| Krkonoše (15.55-15.80 E, 50.65-50.78 N) | 1,303 | 362 | 55 | 966 `dibavod:id`; `source` = dibavod, CUZK, CUZK + ORTO |
| Erzgebirge, DE / CZ border (12.90-13.15 E, 50.45-50.60 N) | 1,699 | 328 | 335 | 461 `source=dibavod` on the Czech side |

So OSM in Czechia is largely the DIBAVOD network, with its ids. That makes OSM a usable carrier for DIBAVOD ids and
names, but not an independent check. The 12-digit `dibavod:id` looks like an 8-digit IDVT plus a 4-digit section
number (an inference, [U]).

## Coverage gaps and fallbacks

- **Foreign headwaters**: Ohře / Eger rises in the Fichtelgebirge (DE); Lužnice / Lainsitz and Malše / Maltsch rise in
  Austria; the Dyje / Thaya runs in and out of Austria; border rivers include the Morava and Dyje (AT, SK) and the Odra
  / Opava / Olše (PL) [U]. Use EU-Hydro or a cross-border DEM (terrain axis).
- **Independence**: DIBAVOD is built on ZABAGED [U], and OSM on DIBAVOD [V], so the three line sources are one
  lineage. For areas, use the ČHP catchments and gauge areas; for positions, the LiDAR (DMR 5G, terrain axis) itself.
- Global fallbacks (HydroSHEDS v1, MERIT Hydro, TDX-Hydro, Hydrography90m) cover Czechia; HydroSHEDS v2 is not yet
  released for Europe [S].

## Gotchas (Czechia)

1. **S-JTSK / Krovak**: data come in EPSG:5514 (negative easting and northing), older EPSG:2065 (south-west axes) or
   ESRI:102067, and the S-JTSK/05 realisation [U]. A wrong axis order mirrors the country. Heights are Bpv (Baltic
   after adjustment) [U].
2. **Fishponds and mill races**: ~24,000 ponds (South Bohemia above all) [U], drained in autumn for the harvest, so
   LiDAR may show them empty or full. Mill races (náhony) and diversion ditches often carry the river's name, which
   confuses the name join. Expect many tiny lake nodes (R10).
3. **Reservoir cascades**: the Vltava cascade (Lipno to Vrané) and many water-supply reservoirs (dams axis). Lipno
   releases feed the artificial whitewater course at Čertova stěna [U] (known-runs axis).
4. **Karst**: the Moravian Karst (the Punkva system; the Sloupský potok and Bílá voda sink) and the Bohemian Karst [U].
   ZABAGED marks underground sections [U]; OSM marks 182 tunnels in the Moravian Karst box [V]. Flag from geology.
5. **Canal across the watershed**: the Schwarzenberg Canal joins the Vltava and Danube basins [U]; the Baťa Canal
   runs along the Morava. Keep canals out of the natural network.
6. **Names**: fork words are Czech (Teplá / Studená Vltava, **Divoká / Tichá Orlice**, Bílá / Černá, Malá / Velká,
   Horní / Dolní). `models.norm_river` drops every non-ASCII letter: `Úpa` → `pa`, `Ploučnice` → `plou nice`,
   `Bílý potok` → `b l potok` (tested today). It needs Unicode folding and Czech generic words (potok, řeka,
   strouha, náhon, kanál, svodnice).
7. **Minority and historic names**: German names (`alt_name:de` in OSM [V]) for the former Sudetenland; Polish names
   in the bilingual Těšín Silesia area (Olše / Olza) [U].
8. **Ids**: the IDVT names a whole watercourse, not a segment [U]; DIBAVOD fine sections add the segment level. Pin
   the DIBAVOD version: ids and sections change between releases [U].
9. **Landlocked**: no sea mask, but the outlet of every network is a border crossing (Labe at Hřensko, Odra at
   Bohumín, Morava at the Dyje confluence) [U]. The tile job's border-outlet rule (R3) must accept national borders
   as outlets.

## Open questions (Czechia)

1. DIBAVOD as the reference network (one lineage with ZABAGED and OSM), with ČHP areas and gauges as the independent
   check?
2. Foreign headwaters: a cross-border DEM or EU-Hydro inflows?
3. Treat fishponds as lake nodes, or burn through them at the outlet (dams axis)?
4. Show German and Polish names?
5. Allow the hosts needed to check the [U] items: `www.dibavod.cz`, `heis.vuv.cz`, `geoportal.cuzk.gov.cz`,
   `ags.cuzk.gov.cz`, `eagri.cz`, `www.chmi.cz`, the Povodí sites, `land.copernicus.eu`, `sdi.eea.europa.eu`
   (hostnames themselves [U]).

## Sources

Accessed 2026-11-29 by search-engine summary (pages not opened), unless marked.

- EU-Hydro River Network Database: https://land.copernicus.eu/en/products/eu-hydro/eu-hydro-river-network-database ; user guide https://land.copernicus.eu/en/technical-library/eu-hydro_user_guide/@@download/file ; metadata https://sdi.eea.europa.eu/catalogue/copernicus/api/records/393359a7-7ebd-4a52-80ac-1a18d5f3db9c
- WISE WFD reference spatial data sets v1.9: https://sdi.eea.europa.eu/catalogue/api/records/708ff467-f737-4bc0-89bb-0ec8160e8727/attachments/WISE_WFD_ReferenceSpatialDataSets_2025-09%20v1.9.pdf
- HydroSHEDS v2 release (Americas first): https://www.esri.com/about/newsroom/announcements/esri-and-global-partners-release-hydrosheds-v2-for-the-americas
- Overture Maps 2026-11-18.0 `theme=base/type=water` (read directly): s3://overturemaps-us-west-2/release/2026-11-18.0/
- Not accessed ([U]): DIBAVOD https://www.dibavod.cz ; HEIS VÚV https://heis.vuv.cz ; ČÚZK geoportal https://geoportal.cuzk.gov.cz ; eAGRI https://eagri.cz ; ČHMÚ https://www.chmi.cz ; Povodí Labe https://www.pla.cz , Vltavy https://www.pvl.cz , Ohře https://www.poh.cz , Moravy https://www.pmo.cz , Odry https://www.pod.cz
