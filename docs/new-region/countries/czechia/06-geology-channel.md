# Czechia: geology and channel form (axis 06)

Pilot-country findings for rock type and channel form. Main axis report (requirements, class set, global fallbacks):
[`../../06-geology-channel.md`](../../06-geology-channel.md); NZ reference:
[`../new-zealand/06-geology-channel.md`](../new-zealand/06-geology-channel.md). Researched on 2026-11-29.

**Evidence marks.** This session's network reached only NZ hosts, and its shared web-search budget ran out before
the Czech searches. **Almost everything in this file is UNVERIFIED background knowledge**: product names, service
paths, fields and above all licences must be checked on the providers' pages before use. The one search-confirmed
(**S**) fact: the EGDI (European Geological Data Infrastructure) metadata catalogue is served from
`egdi.geology.cz`, the Czech Geological Survey's domain (seen in several result URLs).

## 1. Recommendation (provisional)

| Need | Use (UNVERIFIED) | Why |
|---|---|---|
| Lithology per reach | Czech Geological Survey (ČGS) **Geological map of the Czech Republic 1:50 000** (GEOČR50, seamless digital version of the 1:50k sheet series) | the national standard map at a scale finer than the NZ map; whitewater areas (Krkonoše, Jizerské hory, Šumava, Jeseníky, Orlické hory, Beskydy, the Moravian canyons) are all covered |
| National background, cross-border | ČGS 1:500 000 map; EGDI 1:1M (main report) | consistent legend; borders with Germany, Poland, Austria, Slovakia |
| River type | WFD surface-water-body types and network from VÚV TGM (DIBAVOD) | types use altitude, geology and size classes (UNVERIFIED); a label set for checking the reach types |
| Hydromorphology | HEM (Hydroekologický monitoring) surveys | segment-level channel, bank and floodplain condition (UNVERIFIED availability) |
| Channel form | 1 m sections on the ČÚZK LiDAR DTM (DMR 5G; terrain axis) | the 1 m keep list needs LiDAR |

The first thing to settle is the **licence of the ČGS vector data** (open question CZ1). If only WMS viewing is
free, the fallback is the EGDI 1:1M map (if the Czech part is downloadable) or GLiM, both far too coarse for reach
features.

Whitewater geology to expect (illustrative, UNVERIFIED; the known-runs axis owns the list): granite and mica schist
boulder rivers in the Krkonoše and Jizerské hory (Jizera, Jizerka, Kamenice, Mumlava, Úpa, Labe), granite and gneiss
in the Šumava (Vydra, Křemelná, Otava, Teplá Vltava), gneiss and phyllite in the Jeseníky (Desná, Bělá, Moravice) and
Orlické hory (Divoká Orlice, Zdobnice), **weak Carpathian flysch** in the Beskydy (Ostravice, Morávka, Bečva), and
gneiss and granulite canyons in Moravia (Jihlava, Oslava, Svratka, Dyje). Many classic runs are dam-release
sections (dams axis).

## 2. Datasets (all **UNVERIFIED** unless marked)

| Name | Provider | URL (to check) | Coverage | Scale | Attributes / legend | Access | Vector download? | Licence + attribution | Dates |
|---|---|---|---|---|---|---|---|---|---|
| Geologická mapa ČR 1:50 000 (GEOČR50) | Česká geologická služba (ČGS, Czech Geological Survey) | https://mapy.geology.cz (map server), https://www.geology.cz (data and services pages) | Czech Republic | 1:50 000 (from the 1:50k sheet series of varied vintage) | lithology, stratigraphy / age, regional unit, genesis for Quaternary units (field names to check) | WMS / ArcGIS MapServer for viewing; download terms to check | **unknown** (historically on licence agreement; possibly open now) | **unknown**: ČGS terms of use; check whether CC BY 4.0 applies to the open-data catalogue | compiled 1990s-2000s, updated |
| Geologická mapa ČR 1:500 000 | ČGS | as above | CZ | 1:500 000 | generalised units | WMS; download to check | unknown | unknown | |
| Geologická mapa 1:25 000 | ČGS | as above | partial (selected sheets) | 1:25 000 | detailed | WMS | unknown | unknown | coverage incomplete |
| Hydrogeologická mapa 1:50 000; hydrogeological districts (hydrogeologické rajony) | ČGS; VÚV TGM | geology.cz; DIBAVOD | CZ (map partial; districts national) | 1:50 000 | aquifer type, permeability; district geology | WMS; DIBAVOD download | districts: yes (DIBAVOD) | unknown | flow axis |
| Půdní mapa 1:50 000 (soil map) | ČGS | geology.cz | CZ | 1:50 000 | soil types | WMS | unknown | unknown | flow axis |
| Svahové nestability (slope instabilities / landslides) | ČGS | geology.cz | CZ | points / polygons | landslide type and activity | WMS | unknown | unknown | landslide-dam rapids, candidate feature |
| Geologické lokality (geosites) | ČGS | geology.cz | CZ | points | gorges, waterfalls, outcrops | WMS | unknown | unknown | validation of gorges and falls |
| DIBAVOD (Digitální báze vodohospodářských dat): streams, catchments, WFD water bodies with types | Výzkumný ústav vodohospodářský T. G. Masaryka (VÚV TGM) | https://www.dibavod.cz | CZ | 1:10 000 base (ZABAGED) | stream lines, river water bodies with WFD type codes | free download (SHP) | yes (believed) | free; exact licence to check | WFD cycles |
| WFD river typology (typologie útvarů povrchových vod) | VÚV TGM for MŽP | as DIBAVOD; WFD reporting (EEA WISE) | WFD water bodies | water-body lines | type from ecoregion (Hercynian / Carpathian), altitude band, geology (crystalline / sedimentary / volcanic) and stream-order class (structure to check) | DIBAVOD / EEA WISE | yes (believed) | EEA reuse policy for WISE (CC BY 4.0) | 2016, 2022 cycles |
| HEM (Hydroekologický monitoring) hydromorphology surveys | method by Charles University (Langhammer) for the Ministry of the Environment (MŽP); surveys by the river-basin companies (Povodí s.p.) | MŽP / VÚV / Povodí pages | surveyed WFD streams | homogeneous segments | channel, banks, floodplain parameters, quality classes 1-5 | to check | unknown | unknown | 2007 method, revised 2014 |
| DMR 5G (LiDAR DTM), ZABAGED | Český úřad zeměměřický a katastrální (ČÚZK) | https://geoportal.cuzk.cz | CZ | 2 m-class LiDAR TIN / grid; 1:10 000 vector | heights; topography | download | yes | believed free and open since 2023 (CC BY 4.0) | terrain and hydrography axes |
| Karst and caves (JESO), protected areas | Agentura ochrany přírody a krajiny (AOPK ČR) | https://www.nature.cz | CZ | points / polygons | caves, karst areas | WMS / download | unknown | unknown | karst (Moravský kras, Český kras) is away from most whitewater |
| CORINE Land Cover 2018, Copernicus HRL | Copernicus / EEA | land.copernicus.eu | Europe | 100 m / 10 m | land cover | download (registration) | yes | Copernicus free and open | |
| EGDI 1:1M surface geology (Czech part) | EuroGeoSurveys; Czech part from ČGS | metadata at https://egdi.geology.cz (**S**) | Europe | 1:1M | harmonised CGI/INSPIRE lithology and age | WMS/WFS | Czech part: unknown | per country | fallback |

## 3. Gaps and fallbacks

| Gap | Fallback |
|---|---|
| ČGS vector data not downloadable under an open licence | ask ČGS (open question CZ1); EGDI 1:1M if its Czech part is downloadable; GLiM only as a last resort |
| Sheet-era differences in the 1:50k legend | use the seamless GEOČR50 version, not individual sheets; check class jumps along rivers across old sheet lines |
| Bedrock under Quaternary valley-fill (fluvial and deluvial deposits) | nearest consolidated unit within 500 m (NZ rule) |
| Hydromorphology data not public | WFD type and the 1 m sections only |

## 4. Gotchas

1. **Licence first.** Geological surveys in Central Europe often offer free WMS viewing but licence the vectors;
   deriving reach features from a WMS is not covered by "free to view". Do not start until CZ1 is answered.
2. **Weak flysch with steep creeks.** The Beskydy (Outer Western Carpathians) are sandstone-claystone flysch,
   strength class 2-3 in the class set, yet they carry steep runnable creeks. This is a useful test of whether
   `strength` or `hard_up` is a real runnability signal or an NZ artefact.
3. **Crystalline basement dominates the uplands.** Granite, gneiss, mica schist and phyllite of the Bohemian Massif:
   most whitewater reaches will be `I_plutonic`, `M_massive` or `M_foliated`, so the geology features may separate
   little inside Czechia; the sandstone areas (Bohemian Cretaceous Basin) and the volcanics (České středohoří,
   Doupovské hory) are the exceptions.
4. **Dams and regulated flows.** Many Czech runs depend on dam releases; channel form below dams is shaped by
   regulated flow and armouring (dams axis).
5. **Language.** Czech legends (žula = granite, rula = gneiss, svor = mica schist, fylit = phyllite, pískovec =
   sandstone, slepenec = conglomerate, jílovec = claystone, vápenec = limestone, čedič = basalt, flyš = flysch,
   kvartér = Quaternary, fluviální = fluvial, deluviální = slope deposits): keep a dictionary to CGI terms.
6. **Cross-border catchments.** Elbe tributaries rise in Poland and Germany; the Morava basin touches Slovakia and
   Austria; `hard_up` upstream needs the neighbour's map or EGDI.
7. **Coordinate systems.** Czech data are often in S-JTSK / Křovák (EPSG:5514) with its axis-order quirks (negative
   coordinates, swapped axes in some software); reproject with care (terrain axis has the same issue).

## 5. Open questions

| # | Question |
|---|---|
| CZ1 | Ask ČGS (or check its terms page in a session that can reach `www.geology.cz` / `mapy.geology.cz`): may the 1:50k vector map be downloaded and used for derived data on a public non-commercial site, under which licence, with which credit line? |
| CZ2 | Allow the hosts `www.geology.cz`, `mapy.geology.cz`, `www.dibavod.cz`, `geoportal.cuzk.cz`, `www.nature.cz` in a later session to verify products, fields and licences? |
| CZ3 | Use the Czech WFD river types (with their geology class) as a validation label for the reach types? |
| CZ4 | Is HEM survey data obtainable (from MŽP, VÚV TGM or the Povodí companies) and worth asking for? |
| CZ5 | Should the Czech pilot include the Beskydy flysch creeks on purpose, to test the "hard rock" signal? |

## 6. Sources (accessed 2026-11-29)

Search-confirmed (**S**): EGDI metadata catalogue on the ČGS domain, for example
https://egdi.geology.cz/record/basic/4c15d72f-d6e4-48df-ab83-06c40a01080d and
https://egdi.geology.cz/record/basic/C1DE9507-F568-4667-8E2D-F19C4152F64A (records of other countries' maps served
from `egdi.geology.cz`).

Background knowledge (**UNVERIFIED**; URLs to check, not opened): Czech Geological Survey https://www.geology.cz and
https://mapy.geology.cz ; VÚV TGM DIBAVOD https://www.dibavod.cz ; ČÚZK Geoportal https://geoportal.cuzk.cz ; AOPK ČR
https://www.nature.cz ; Czech national open-data catalogue https://data.gov.cz ; Langhammer, J. (2007, 2014) HEM
methodology for hydromorphological monitoring (Charles University, Prague).
