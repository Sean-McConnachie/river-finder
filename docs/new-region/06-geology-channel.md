# New-region playbook, axis 06: geology and channel form

Research for porting river-finder to a new country: what the geology and channel-form layers must give, how
New Zealand did it and what it taught us, how to judge a country's data, and concrete findings for the three
pilots (Australia, Germany, Czechia). Nothing here is implemented. Researched on 2026-11-29.

Per-country files (each stands alone for this axis):

- [`countries/new-zealand/06-geology-channel.md`](countries/new-zealand/06-geology-channel.md): the reference
  (what NZ uses, fields, numbers, gotchas)
- [`countries/australia/06-geology-channel.md`](countries/australia/06-geology-channel.md)
- [`countries/germany/06-geology-channel.md`](countries/germany/06-geology-channel.md)
- [`countries/czechia/06-geology-channel.md`](countries/czechia/06-geology-channel.md)

## 0. How far each fact was checked

This session could reach only the hosts in the river-finder cloud environment (NZ services). Every non-NZ host
(for example `services.bgr.de`, `doi.pangaea.de`, `www.bgr.bund.de`) was refused by the network proxy, and the
shared web-search budget of the session ran out part-way through the German and Czech research. Three levels of
evidence are therefore used throughout:

| Mark | Meaning |
|---|---|
| **V** | Verified: probed the live service or read the local data in this session (only GNS and the NZ data). |
| **S** | Confirmed by web-search results that quote or summarise the provider's own page or metadata record (2026-11-29). The page itself was not opened. Licence lines marked S can still be wrong where portals disagree; the disagreement is stated. |
| **UNVERIFIED** | From background knowledge only. Treat as a lead to check, not a fact. |

Nearly all Czech facts and most German state-survey (Länder) facts are **UNVERIFIED**. Before anything is built,
someone has to open each provider page and probe each service from a session that allows those hosts (open
question Q1).

## 1. What river-finder needs from this axis

Requirements, as the NZ code uses them today (v5 card, `models/v5.json`) plus what NZ showed is missing. "Gain"
is the LightGBM gain share in card v5 (sum of all inputs = 1).

| Field | Type | Unit | Minimum scale / resolution | Preferred | Why (what reads it) | NZ code |
|---|---|---|---|---|---|---|
| Lithology class at the reach | categorical, harmonised | - | 1:250k polygons | 1:25k-1:100k in the uplands | `rockgroup` (gain 0.036), `rockclass` (0.002) LightGBM categoricals; `bed_rock` export | `ml.py:293-317` (`add_geology`, midpoint spatial join), `ml.py:424`, `nz1mjoin.py:66-76` |
| Resistant-rock flag of a unit | 0/1 (or ordinal strength) | - | 1:250k | per-unit reviewed table | `bed_hard` (0.003), basis of `hard_up` | `context.py:24-32` (`HARD_ROCKGROUPS`, `hard_rock`) |
| Resistant-rock share of the catchment | fraction | - | 1:250k rasterised to 10 m | same | `hard_up`, **4th most important input (0.079)** | `reaches.py:195-210`, `nz1m.py:1268-1276`, `lidarspec.py:183,199` |
| Karst flag (bed) and karst share upstream | 0/1, fraction | - | 1:250k | + karst map | `karst_bed` (0.000), `karst_up` (0.024) | `ml.py:122` (`KARST_ROCKS`), `ml.py:311-316` |
| Minimum age of the unit | float | Ma (log10) | numeric age per unit | ICS-chart URIs | `rock_age` (0.025); in practice it flags Quaternary cover | `ml.py:310,367` |
| Consolidated / unconsolidated flag | 0/1 | - | any | CGI lithology URI | **missing in NZ** (GNS `rockclass` "clastic sediment" mixes river gravel and greywacke) | not implemented |
| Valley-wall bedrock | categorical + distance | m | 1:250k | 1:50k | **missing in NZ**: 56 % of guide reaches have Quaternary cover at the midpoint (section 2) | not implemented |
| Positional accuracy of contacts | number | m | stated | <= 250 m | QA of point-in-polygon at 250 m reaches | GNS `posacc_m` = 250 (V) |
| CGI lithology URI | URI | - | optional | yes | harmonisation across countries | GNS `replith_uri` (V; not read yet) |
| Faults, landslides | lines, polygons | - | 1:250k | optional | candidate features (gorges and knickpoints at faults, landslide-dam rapids) | GNS layers 18, 50 (V; not used) |
| Valley widths at 10 and 20 m stages, lower wall within 150 m, valley-floor width-to-height | float | m, log10 m | 8 m DEM gives the rank order | 2 m DEM | `x1_w10` (0.009), `x1_w20` (0.008), `x1_wall` (0.011), `x1_vf` (0.014) | `ml.py:399-406`, `xsec1m.py`, `docs/cross-sections-1m.md` |
| Channel shape: shape exponent `b` (w ~ h^b), form factor at bankfull | float | - | **1 m LiDAR DTM** | 1 m | `x1_b` (**0.051, 7th**), `x1_ffbf` (0.003): box-like sections are the runs | `ml.py:407-409` |
| Banks: angle to bankfull, share of the bank in >60° steps | float | deg, share | 1 m LiDAR | 1 m | `x1_bank` (0.003), `x1_steep` (0.0004): bedrock banks | `ml.py:410-413` |
| Bed roughness and drop concentration of the 1 m long profile | float | log10 m, share | 1 m LiDAR | 1 m | `x1_rough` (0.002), `x1_dropconc` (0.004): boulder gardens, steps | `ml.py:414-417` |
| Raw section profiles | int16 cm, 651 samples per section, every 25 m | cm | 1 m LiDAR | same | lets later features be added without re-reading LiDAR (~620 B per section, 4.4 GB for NZ) | `docs/cross-sections-1m.md` "Storage spec" |
| Valley-floor width (HAND <= 5 m) and confinement ratio | float | m, ratio | 8 m DEM | 2 m | `valley_w` (0.003), `confine` (0.008); MB1997 style for the headline metric | `reaches.py:319`, `reachtype.py:133-149` |
| Bankfull width estimate | float | m | from the mean annual flood | measured | confinement = valley width / (4.0 x MAF^0.5) | `reachtype.py:48,142-149` |
| Gorge depth, height-to-width | float | m | 8 m DEM | 2 m | `gorge` (0.025), `h_to_w` (0.002) | `reaches.py:214,279,320`, `scoring.py:38,45` |
| Unit stream power | float | W/m² | MAF (flow axis) x gradient / width | | `power` (0.093, 2nd), `xs_omega10` | `scoring.py:36`, `xsec.py` |
| Land cover (forest, urban, channelised) | categorical | - | 100 m | 10 m | **not used in NZ**; candidate mask for urban / trained channels | - |
| Soil texture, permeability | continuous | % or log m² | 250 m | 90 m | **not used in NZ**; flood response belongs to the flow axis | - |
| River typology / hydromorphology per reach | categorical | - | water-body level | 100 m segments | **not in NZ**; validation of the reach types, bed material for MB Track B | `reachtype.py` (Track B allows `bed_material_class`) |

Summary of the v5 gain by group: geology 0.17 (`hard_up` 0.079, `rockgroup` 0.036, `rock_age` 0.025, `karst_up`
0.024, `bed_hard` 0.003, `rockclass` 0.002, `karst_bed` 0), 1 m sections 0.105, valley/confinement 0.011. In the
8 m CV, geology beyond `hard_up`/`bed_hard` added about +0.01 style x size AUC (within fold noise,
`docs/PLAN.md` "ML evaluation"); the 1 m channel-shape features added +0.0086 style-matched AUC in every repeat
(`docs/cross-sections-1m.md`).

## 2. NZ baseline and lessons

Details, field lists and numbers: [`countries/new-zealand/06-geology-channel.md`](countries/new-zealand/06-geology-channel.md).

**What NZ uses.** One national, seamless, lithology-attributed map: GNS Geological Map of NZ 1:250 000, 4th
edition (2023), ArcGIS FeatureServer layer 55 (55,211 polygons; V), CC BY 4.0 (V, `licenseInfo` of the service).
Ten fields are fetched (`context.py:18`): `mapsymbol, mapname, simplename, keygrpname, rockclass, rockgroup,
mainrock, lithology, absmin_ma, absmax_ma`. The map frame is *surface geology*: bedrock and superficial deposits as
exposed (V, layer description). It follows GeoSciML 4.1 with CGI vocabularies (`replith_uri`, `repage_uri`; V).
Every reach takes the polygon under its midpoint; the catchment share of resistant rock is a 10 m raster of the
`hard_rock` flag accumulated down the network. Channel form comes from the DEM, not from any map: 8 m sections,
then 1 m LiDAR sections every 25 m re-centred on the channel.

**Lessons that matter for a new country** (numbers from the national 1 m table, `data/nz1m/ml_table.pkl`,
667,796 domain reaches of 2 km² or more, 14,699 guide-section reaches on 199 rivers; computed in this session, V):

1. **The midpoint usually sits on valley-fill, not bedrock.** 54 % of guide reaches (34 % of background) lie on a
   GNS "gravel" polygon; with sand, silt, mud, till, peat, loess and fill, 56 % against 37 %. Even among reaches
   typed "bedrock slides and gorges", 52 % of the guide reaches are on gravel. A 1:250k map draws the Quaternary
   river and terrace deposits over the valley floor, so "the rock under the reach" is mostly "the deposit in the
   valley". Of the guide reaches on cover, 82.5 % have a pre-Quaternary unit within 500 m (median 124 m, p90
   359 m), against 56 % of background reaches. A new country should get a **valley-wall bedrock** feature (nearest
   pre-Quaternary unit within 500 m, plus the distance) or a solid-geology map, from the start.
2. **Local signatures do not transfer.** In the reference areas known runs were on resistant rock 97 % (Kaimai) and
   73 % (Tutamoe) of the time against 60 % and 37 % (`docs/PLAN.md` phase 6). Nationally `bed_hard` is 0.21
   against 0.18. Card v1, trained on three small areas, was at chance nationally (`docs/PLAN.md`). A pilot region
   chosen for its geology will overstate geology.
3. **A hand-made hardness list leaks.** `HARD_ROCKGROUPS` (`context.py:24`) misses semischist (1,074 units),
   greenschist, orthogneiss, paragneiss, amphibolite, quartzite, chert, argillite, metavolcanic, granodiorite,
   tonalite, monzonite, dolerite, hornfels, trachyte and others: about 2,560 resistant-rock units (4.6 % of all
   units) are flagged soft, while every sandstone and conglomerate (including indurated Mesozoic ones) is soft.
   Hard share by GNS rock class: schist 53 %, gneiss 36 %, felsic intrusive 73 %, ultramafic 0 %. Use a complete,
   reviewed mapping table per unit, not substring matches.
4. **Class fields mix consolidation states.** GNS `rockclass` = "clastic sediment" holds river gravel (Quaternary)
   and greywacke (Jurassic) alike; limestone units also carry "clastic sediment" as their most common class. The CGI
   URI (`replith_uri`: `clastic_sediment` vs `clastic_sedimentary_rock` vs `rock`) separates them. Map from the
   most specific lithology field, keep a consolidation flag.
5. **Age encodes cover.** `rock_age` uses `absmin_ma`; the median guide reach has 0.0 Ma (Holocene cover) against
   0.019 Ma for background. The feature is mostly "on young cover or not". Another country with chronostratigraphic
   names needs a conversion to Ma via the ICS chart.
6. **Categorical vocabularies are country-specific.** `rockgroup` (61 values in NZ) is a LightGBM categorical; its
   values will not exist elsewhere. Transfer needs a harmonised class set (section 3.2).
7. **Channel form is resolution-bound.** On the 8 m contour DEM the section widths are 1.5-2x the LiDAR widths and
   only the 10-20 m stages rank like LiDAR; shape, banks and bed roughness need 1 m LiDAR. Flood hydraulics
   (Manning velocity, stream power at the MAF) add nothing beyond MAF and gradient even on 1 m (R² 0.91), so they
   are display-only (`docs/cross-sections.md`, `docs/cross-sections-1m.md`).
8. **LiDAR sees the water surface.** Stages are above the capture water level; hydro-flattened wide rivers look
   like boxes (shape exponent towards 0), and the capture flow is unknown. In a country where LiDAR was flown at
   high flow, or where water is not flattened, the shape features will shift (cross-axis: terrain).
9. **Confinement depends on an assumed hydraulic geometry.** Bankfull width = 4.0 x MAF^0.5 (`reachtype.py:48`) is
   an NZ operational choice; the MB1997 confinement classes (< 2, 2-4, > 4) and therefore the style-matched metric
   move with it. 39 % of reaches are transitional between two types.
10. **Karst barely mattered in NZ** (karst bed gain 0, karst share 0.024; 1.2 % of reaches). Germany has far more
    karst (Swabian/Franconian Jura, Muschelkalk), where streams lose water underground; the flag must exist, and
    karst also belongs to the flow axis.

## 3. Evaluation criteria for a new region

### 3.1 Checklist

**Must-have (block the port if missing; then use a fallback from section 4 and expect weaker features)**

| # | Criterion | Threshold | How to test |
|---|---|---|---|
| M1 | Vector polygons can be downloaded (file or WFS/feature service paging), not only a WMS picture | full coverage of the target area | download one 50 km tile; count features and fields |
| M2 | Licence allows derived data on a public, non-commercial website and attribution | CC BY, CC BY-NC (the site is already non-commercial), DL-DE-BY/Zero, GeoNutzV, OGL or similar; **no** "no derivatives", "personal use only", "view only", signed licence agreement, or per-area fee | read the licence text itself, not a portal summary (portals disagree; section 5) |
| M3 | Coverage | >= 95 % of the land area of the target, one legend or a harmonisable set of legends | union of the polygons vs the country outline |
| M4 | Scale | 1:250k or more detailed in the uplands where whitewater is; 1:1M only as a national background | metadata `resscale`/`captscale`, survey notes |
| M5 | Lithology is attributed (not only an age or a formation name) | >= 90 % of units (by area) have a rock-type term that maps to a class in 3.2 | value counts of the lithology field |
| M6 | Unconsolidated cover can be told from bedrock | an attribute (genesis, consolidation, CGI URI, "Quaternary") or a separate pre-Quaternary / solid layer | share of units that map to `U*` classes |
| M7 | Machine-readable, stable | SHP / GPKG / FGDB / GML / WFS / ArcGIS REST; a CRS; a unit id or legend code | open in GDAL; check the CRS |

**Nice-to-have**

| # | Criterion | Threshold / note |
|---|---|---|
| N1 | Positional accuracy stated | <= 250 m (NZ: 250 m); a 250 m reach tests against polygons, so 2,500 m (Victoria 1:250k) is a fallback only |
| N2 | CGI SimpleLithology URIs or INSPIRE GE harmonisation | makes 3.2 a lookup instead of a translation |
| N3 | Numeric ages (Ma) or ICS-chart URIs | needed for `rock_age`; otherwise a lookup from chronostratigraphic names |
| N4 | A solid / interpreted bedrock layer next to the surface layer | removes lesson 1 (Queensland and Western Australia have one; S) |
| N5 | Detailed maps (1:25k-1:100k) in the uplands, seamless | NSW Seamless, Victoria 1:50k, Tasmania 1:25k, Bavaria dGK25, Czech 1:50k |
| N6 | Faults, landslides, karst map | candidate features; karst also for the flow axis |
| N7 | Hydromorphology or river typology per reach (confinement, substrate, bedrock vs alluvial) | validation of the MB1997 types; `bed_material_class` for Track B; NSW River Styles, LAWA types |
| N8 | Hydrogeology (permeability, karst porosity) | flow axis; Germany's HÜK250 (UNVERIFIED) |
| N9 | National 1 m LiDAR DTM (terrain axis) | the 1 m channel-shape features need it; without it only the 10-20 m valley features transfer |

**Red flags**

| Flag | Why |
|---|---|
| Only a WMS, or "view, do not download" terms | features cannot be computed legally (point queries over WMS GetFeatureInfo are not a download licence) |
| Sheet-by-sheet legends of different vintages (1900s-2020s) without a seamless version | the same rock gets different names across a sheet edge; class drift along rivers |
| Legend by age only (for example "Lower Devonian", "Keuper") | lithology has to be inferred by hand per unit |
| > 10 % "undifferentiated" or "unknown" in the uplands | NZ had 3.8 % "unknown" over the domain |
| Licence statements that disagree between the provider and the catalogue | seen for GA, Victoria, Tasmania, NSW (S); resolve with the provider before publishing |
| Map frame not stated (surface vs bedrock vs "near-surface to 2 m") | features mean different things; Germany's GÜK250 maps to 2 m depth (S) |

### 3.2 A cross-country lithology class set (proposal)

Each country keeps its own map; a per-unit lookup table maps every unit to the classes below, and the model
reads only these columns. GLiM's first level (Hartmann & Moosdorf 2012; 16 classes, S) is the anchor because it is
global, published and already used by HydroATLAS, GLHYMPS and erodibility indices; the CGI SimpleLithology
vocabulary (GeoSciML; used by GNS, GA and INSPIRE) is the bridge from local legends.

Proposed columns per unit (and so per reach):

| Column | Type | Content |
|---|---|---|
| `rf_lith` | categorical (15) | class from the table below |
| `glim_l1` | categorical (16) | GLiM code (`su ss sm sc ev py va vi vb pa pi pb mt wb ig nd`; codes UNVERIFIED in detail, check against the GLiM paper) |
| `cgi_lith` | URI | most specific CGI SimpleLithology term the legend supports |
| `strength` | ordinal 1-5 | typical intact strength band (ISRM 1981 UCS: 1 < 5 MPa, 2 = 5-25, 3 = 25-50, 4 = 50-100, 5 > 100 MPa), per unit, from the class default unless the legend says better (weathered, welded, indurated) |
| `consolidated` | 0/1 | 0 for unconsolidated sediments and fill |
| `karst` | 0/1 | carbonate or evaporite able to host karst |
| `age_min_ma`, `age_max_ma` | float | numeric, from the map or the ICS 2023 chart |
| `wall_rf_lith`, `wall_dist_m` | categorical, m | for reaches on `consolidated = 0`: the nearest consolidated unit within 500 m |

`hard` (today's 0/1) becomes `strength >= 4`; `hard_up` becomes the catchment share with `strength >= 4`
(and can be given per class).

| `rf_lith` | GLiM L1 | CGI terms (examples) | Default strength | Karst | NZ GNS rock groups | Australia | Germany | Czechia | Typical whitewater form |
|---|---|---|---|---|---|---|---|---|---|
| `U_alluvial` | su | `clastic_sediment`, gravel, sand, silt, mud | 1 | 0 | gravel, sand, silt, mud | Cenozoic alluvium | Auelehm, Talkies, Schotter | fluviální sedimenty | gravel bed, braids; boulders only from upstream |
| `U_glacial` | su | diamicton, till, outwash | 1-2 | 0 | till, loess | (Tasmania) | Moräne, Schotter (Alpenvorland) | (Krkonoše, Šumava moraines) | boulder lag, moraine dams |
| `U_other` | su | peat, fill, colluvium, landslide deposits | 1 | 0 | peat, fill | colluvium | Hangschutt, Torf | deluvia | landslide-dam rapids |
| `S_weak` | ss / sm | mudstone, siltstone, claystone, marl, shale, poorly lithified sandstone | 2 | 0 | mudstone, siltstone, alternating sandstone/mudstone, shale | Cenozoic and Mesozoic basin rocks | Keuper, Tertiary, Flysch marls | flyš (Beskydy), opuka (marly) | wide valleys, papa (mudstone) slides and ledges |
| `S_strong` | ss | sandstone (indurated), wacke, conglomerate, breccia, chert | 3-4 | 0 | sandstone, greywacke, conglomerate, breccia, argillite, chert | Hawkesbury and Narrabeen sandstone, Lachlan turbidites | Buntsandstein, Grauwacke, Nagelfluh | křídové pískovce (Cretaceous sandstone) | slot canyons, ledges, boulder gardens below cliffs |
| `C_carbonate` | sc | limestone, dolostone, marble, chalk | 3 | 1 | limestone, marble | Gordon limestone (Tas.), Palaeozoic limestones | Muschelkalk, Jura, Kalkalpen, Wetterstein, Hauptdolomit | vápenec (Český, Moravský kras) | canyons, sinks and losing reaches, tufa steps |
| `E_evaporite` | ev | gypsum, rock salt | 1 | 1 | - | - | Zechstein, Gipskeuper | - | subsidence, rare |
| `V_felsic` | va | rhyolite, dacite, welded ignimbrite | 4-5 | 0 | rhyolite, dacite, ignimbrite | Palaeozoic volcanics | Permian rhyolites (Thüringer Wald, Odenwald) | ryolit | caprock falls, gorges in welded sheets |
| `V_mafic` | vb / vi | basalt, andesite, trachyte, dolerite flows | 4-5 | 0 | basalt, andesite, trachyte, agglomerate | Cenozoic basalt (New England, Victoria) | Vogelsberg, Rhön, Eifel basalts | čedič (České středohoří, Doupov) | plateau-edge falls, columnar ledges |
| `P_pyroclastic` | py | tuff (unwelded), pumice, scoria, tephra | 1-2 | 0 | tuff, scoria | - | Eifel tuffs | tufy | soft canyons, unstable banks |
| `I_plutonic` | pa / pi / pb | granite, granodiorite, tonalite, diorite, gabbro, ultramafic | 5 | 0 | granite, granodiorite, tonalite, diorite, gabbro, peridotite, dolerite | New England and Kosciuszko granites | Bayerischer Wald, Schwarzwald, Harz, Erzgebirge granites | žula (Krkonoše, Šumava) | boulder gardens, slabs, pool-drop |
| `M_foliated` | mt | schist, phyllite, slate, semischist, greenschist | 3-4 | 0 | schist, semischist, greenschist, mylonite | Tasmanian and Victorian metasediments | Tonschiefer (Rheinisches Schiefergebirge), Phyllit | svor, fylit | gorges along foliation, ledges |
| `M_massive` | mt | gneiss, amphibolite, quartzite, hornfels, migmatite, metavolcanic | 5 | 0 | gneiss, orthogneiss, paragneiss, amphibolite, quartzite, hornfels, migmatite, metavolcanic | Tasmanian quartzite (Franklin) | Gneis (Erzgebirge, Schwarzwald) | rula, granulit, kvarcit | narrow gorges, boulder gardens |
| `T_tectonic` | mt / nd | mélange, cataclasite, serpentinite | 2 | 0 | melange, cataclasite, serpentinite | - | - | - | weak, landslide-prone |
| `X_none` | wb / ig / nd | water, ice, no data | - | - | unknown | lakes | lakes | lakes | - |

Notes:

- The "Default strength" is a starting value for the class (UNVERIFIED as a rule; it follows the ISRM bands and
  textbook UCS ranges); intact strength is not erodibility (joint spacing and weathering often matter more;
  Selby 1980, Zondervan et al. 2020). The feature should be tested against the NZ `hard_rock` flag (same CV) before
  it replaces it.
- An erodibility index per GLiM class exists (Moosdorf et al. 2018, Applied Geography; UNVERIFIED in detail) and can
  be a second ordinal column.
- Whitewater forms in the last column are textbook associations (Wohl & Merritt 2001; Whipple 2004) and paddling
  experience, given as hypotheses for the known-runs axis to test, not as features.
- Keep the national legend columns as well (for the GIS export and audit), but keep them out of the model.

## 4. Global and continental fallbacks

| Dataset | Provider | Coverage | Scale / resolution | Gives | Access | Licence | Status | Use in river-finder |
|---|---|---|---|---|---|---|---|---|
| GLiM v1.0 (Global Lithological Map) | Hartmann & Moosdorf, Univ. Hamburg (2012) | global land | ~1:3.75M average, 1,235,400 polygons | 16 first-level classes, 2 further levels (12 and 14 subclasses) | 0.5° grid on PANGAEA (doi:10.1594/PANGAEA.788537); full vector via the Hamburg group / CCGM | not stated in the results (S); PANGAEA usually CC BY: **UNVERIFIED** | S | class anchor for 3.2; last-resort lithology; far too coarse for reaches |
| Global erodibility index | Moosdorf, Cohen, von Hagke (2018) | global (GLiM classes) | as GLiM | erodibility factor per lithology | paper supplement | UNVERIFIED | UNVERIFIED | second ordinal column in 3.2 |
| OneGeology portal | OneGeology (BGS-led consortium) | 100+ national surveys | 1:1M nominal, varies | WMS views, some WFS | portal.onegeology.org | per provider; mostly view services | UNVERIFIED | finding a country's services only |
| EGDI / OneGeology-Europe 1:1M surface geology | EuroGeoSurveys (EGDI); metadata catalogue served from egdi.geology.cz, the Czech Geological Survey's domain (S, from result URLs) | EU + neighbours | 1:1M (some countries 1:625k-1:1.5M) | harmonised lithology, age, genesis with CGI/INSPIRE vocabularies | WMS/WFS; some countries GeoSciML/SHP download (Luxembourg: free download, S) | **per country**: Ireland CC BY 4.0 (S), UK WFS "personal, non-commercial" vs OGL (S, conflicting), BRGM 1:1.5M GISEurope non-commercial (S) | S | cross-border harmonised classes for DE/CZ; fallback only |
| IGME 5000 (International Geological Map of Europe 1:5M) | BGR | Europe | 1:5M | chronostratigraphy and main rock types | download (UNVERIFIED) | UNVERIFIED | UNVERIFIED | overview only |
| Macrostrat | Univ. of Wisconsin-Madison | global compilation of 170+ maps, >2.1 M units (S) | "tiny" to "large" map scales | unit name, lithology links, age | API v2, vector tiles (tiles.macrostrat.org) | CC BY 4.0, cite Macrostrat and the original map (S) | S | quick look; cite original source; check whether a country's best map is in it |
| USGS generalized world geology (World Energy Project) | USGS | world regions | ~1:5M-1:20M | age-based units | shapefiles | public domain (UNVERIFIED) | UNVERIFIED | not useful at reach scale |
| GLHYMPS 2.0 | Huscroft, Gleeson, Hartmann, Börker (2018, GRL, doi:10.1002/2017GL075860) | global | GLiM-based polygons | log permeability of unconsolidated and consolidated layers; porosity from GLHYMPS 1.0 | Borealis dataverse | CC BY 4.0 per JRC Aquaknow (S, secondary) | S | flow axis (flood response); not channel form |
| HydroATLAS / RiverATLAS v1.0 | WWF / McGill (Linke et al. 2019, Sci. Data) | global | ~500 m network, 8.5 M reaches of ~4.2 km (S) | per reach and basin: GLiM class (from the **0.5°** grid), karst extent (Rock Outcrops v3.0), soils, land cover, etc. | download (hydrosheds.org) | CC BY 4.0 (S) | S | sanity checks and a global baseline; too coarse for features |
| GloRiC v1.0 (Global River Classification) | Ouellet Dallaire, Lehner et al. (ERL 2019) | global | HydroRIVERS | 127 reach types from hydrologic, physio-climatic and geomorphic sub-classes (S) | download (hydrosheds.org) | UNVERIFIED (HydroSHEDS family is CC BY 4.0) | S | coarse typology for comparing regions |
| WOKAM (World Karst Aquifer Map) | BGR, KIT, IAH, UNESCO (2017; Chen et al. 2017, Hydrogeol. J.) | global | 1:25M print; GIS data on the WHYMAP site (S) | carbonate and evaporite rock outcrops (continuous / discontinuous), karst springs, caves | download (WHYMAP), ArcGIS MapServer `services.bgr.de/.../whymap_wokam` (S) | not stated; "© BGR" only (S) | S | karst fallback where the national map has no karst flag |
| SoilGrids 2.0 | ISRIC (Poggio et al. 2021) | global | 250 m | clay, sand, silt, coarse fragments, bulk density by depth | WCS / WebDAV / GEE | CC BY 4.0 (UNVERIFIED this session) | UNVERIFIED | flow axis; soil depth to bedrock from SoilGrids 2017 (Shangguan et al. 2017) |
| ESA WorldCover 2020 / 2021 | ESA | global | 10 m | 11 land-cover classes | S3 / Terrascope | CC BY 4.0 (UNVERIFIED this session) | UNVERIFIED | urban / forest share upstream; channelised-reach mask |
| CORINE Land Cover 2018, CLC+ Backbone, HRL, Riparian Zones | Copernicus Land Monitoring Service (EEA) | EEA38 | 100 m (CLC, 25 ha MMU); 10 m (CLC+); riparian buffers | land cover; riparian land use along rivers | download (land.copernicus.eu, registration) | Copernicus free and open data policy, attribution (UNVERIFIED this session) | UNVERIFIED | DE, CZ land cover |
| RGI 7.0 | GLIMS / RGI consortium | global glaciers | outlines | glacier polygons | NSIDC | CC BY 4.0 (UNVERIFIED) | UNVERIFIED | glacier-fed flag (flow axis); negligible for AU and CZ, a handful of tiny glaciers in Bavaria |
| GFPLAIN250m | Nardi et al. (2019, Sci. Data) | global | 250 m | floodplain extent | figshare | CC BY 4.0 (UNVERIFIED) | UNVERIFIED | coarse unconfined-valley check |

Bottom line: no global or continental product is fine enough for reach-level lithology (GLiM averages
~1:3.75M; HydroATLAS carries it at 0.5°). The 1:1M EGDI map is the best continental fallback for Europe and the
GA 1:1M map for Australia. Channel form has no global substitute: it has to come from a national DEM (terrain axis).

## 5. Pilot countries (summary)

### 5.1 Australia — [full file](countries/australia/06-geology-channel.md)

- **National background**: Geoscience Australia *Surface Geology of Australia 1:1M, 2012 edition* (S): free
  download (FGDB, MapInfo TAB, SHP), ArcGIS MapServer `services.ga.gov.au/gis/rest/services/GA_Surface_Geology`
  (layer 11 `AUS_GA_1M_GUPoly_Lithology`, fields `mapsymbol, plotsymbol, typename, type_uri, geolhist, ...`), units
  are "outcrop or near-outcrop bedrock and surficial regolith units". Licence CC BY 4.0 on the main data.gov.au
  record, "Not specified" on harvested copies (S).
- **Use the state seamless maps in whitewater country**: NSW Seamless Geology (v2.5 May 2025; v2.6 metadata
  CC BY 4.0, data.gov.au mirror says CC BY 3.0 AU; S), Victoria Seamless Geology `SG_GEOLOGICAL_UNIT_250K` and
  `_50K` (WFS; DataVic says CC BY 4.0, the metadata record says Crown copyright and a licence agreement; S),
  Queensland *Detailed surface geology* **and** *Detailed solid geology* (GSQ Open Data Portal, no registration;
  CC BY 4.0 per the GA catalogue; S), Tasmania 1:25k (~50 % of the state) and 1:250k (SHP/TAB/GDB/GPKG; MRT says
  CC BY 3.0 AU; S). SA, WA and NT matter little for whitewater; WA has separate interpreted-bedrock and Cenozoic
  layers (S).
- **Channel form**: NSW River Styles spatial dataset (220,000 km of reaches with River Style, confinement /
  valley setting, geomorphic condition, recovery potential; Creative Commons Attribution; S) is a ready-made
  confinement label for validating the MB1997 types. MrVBF (valley-bottom flatness, 1"; CSIRO; licence not stated
  in the results) and the Weathering Intensity Index (GA, CC BY 4.0 per GA; S) are national covariates.

### 5.2 Germany — [full file](countries/germany/06-geology-channel.md)

- **National**: BGR *GÜK250* (seamless successor of the 55-sheet GÜK200; near-surface geology to 2 m depth; WMS,
  shapefile download, INSPIRE GML via Atom; MapServer `services.bgr.de/arcgis/rest/services/inspire_ge/guek250`;
  S). *GK1000* (shapefile, WMS, INSPIRE GML; S). Terms: "Nutzungsbestimmungen für die Bereitstellung von Geodaten
  des Bundes" (GeoNutzV) per the GDI-DE records (S); GeoNutzV allows commercial and non-commercial use with a
  source note (UNVERIFIED reading).
- **Länder** (state surveys) hold the 1:25k-1:100k maps where the whitewater is (Bavaria, Baden-Württemberg,
  Saxony, Thuringia, NRW, Rhineland-Palatinate, Hesse, Lower Saxony and Saxony-Anhalt for the Harz). Their open-data
  status and licences could not be checked in this session (**UNVERIFIED**); the file lists what to check per Land.
- **Channel form / typology**: LAWA *Fließgewässertypen* (25 types; the upland types encode geology and substrate,
  for example type 5 "coarse-material siliceous upland brooks", 7 "coarse-material calcareous", 1.1/1.2 Alpine
  limestone; UNVERIFIED details) are attached to WFD river water bodies; the *Gewässerstrukturkartierung*
  (hydromorphological structure, 7 classes per 100 m) flags trained and channelised reaches (UNVERIFIED access).

### 5.3 Czechia — [full file](countries/czechia/06-geology-channel.md)

- **National**: Czech Geological Survey (ČGS) *Geological map of the Czech Republic 1:50 000* (GEOČR50) and
  1:500 000, served from the ČGS map server; licence and vector-download terms are **UNVERIFIED** (open question
  CZ1 in the country file). The EGDI metadata catalogue is served from the ČGS domain (S).
- **Watch-out**: the Beskydy creeks are in weak Carpathian flysch, a natural test of whether the NZ "hard rock"
  signal is real (UNVERIFIED geology, from background knowledge).
- **Channel form / typology**: WFD surface-water-body types (altitude, geology, size classes; VÚV TGM) and
  DIBAVOD, and the HEM hydromorphological monitoring method (Charles University / MŽP): all **UNVERIFIED**.

## 6. Gotchas and traps

| # | Trap | What happened or will happen | Mitigation |
|---|---|---|---|
| G1 | Valley-fill under the reach | NZ: 56 % of guide reaches on Quaternary cover at the midpoint | valley-wall bedrock (nearest consolidated unit within 500 m) or a solid-geology layer (QLD, WA) |
| G2 | Reference-region geology | v1: a local "hard rock + plateau" signature, chance nationally | evaluate geology features only with grouped CV and leave-one-region-out |
| G3 | Substring hardness lists | NZ: ~2,560 resistant units flagged soft; every sandstone soft | full per-unit lookup table, reviewed by hand for the top 95 % of reach length |
| G4 | Class fields mixing consolidated and unconsolidated | GNS `rockclass` "clastic sediment" = gravel and greywacke | CGI URI / genesis field; `consolidated` column |
| G5 | Age as a cover flag | median guide reach 0.0 Ma | keep `age`, but add `consolidated` so the model need not learn cover from age |
| G6 | Country-specific categoricals | `rockgroup` has 61 NZ values | model reads `rf_lith`, `strength`, `karst`, `consolidated` only |
| G7 | Positional accuracy vs reach size | GNS 250 m; Victoria 1:250k 2,500 m (S) | length-weighted share along the reach and a 50-150 m buffer, not a midpoint |
| G8 | Seams | state borders (AU), Land borders and GK25 sheet edges (DE), sheet vintages (CZ) | prefer national seamless maps for features; state maps only where seamless inside the target; check class jumps along rivers that cross a seam |
| G9 | Licence disagreement between portals | GA, NSW, Victoria, Tasmania records disagree (S) | the provider's own licence text wins; record it in `credits.js` |
| G10 | WMS-only "open" data | many surveys publish WMS for viewing; deriving features from it is not a download licence | M1/M2 before any work |
| G11 | Lithology vs chronostratigraphy legends | German and Czech overview maps label units by period (for example "Unterdevon") with rock lists | translate legend texts to classes by hand; keep a dictionary (DE/CS -> CGI) |
| G12 | Map frame "near-surface to 2 m" | GÜK250 maps what lies within 2 m of the surface (S); in the North German Plain that is all Quaternary | features for the uplands; treat lowland cover as `U_*` |
| G13 | DEM resolution | 8 m: only 10-20 m stage features; 1 m: shape features | port the 1 m keep list only where national 1 m LiDAR exists (terrain axis) |
| G14 | Water surface in LiDAR | hydro-flattened rivers look like boxes; capture flow unknown | flag flattened water (as `FLATW`, `PLANW`); compare capture dates by survey |
| G15 | Hydraulic-geometry constant | bankfull = 4.0 x MAF^0.5 is NZ-calibrated | recalibrate per country from 1 m water widths or River Styles confinement |
| G16 | Karst | losing reaches (for example the Danube sink near Immendingen; UNVERIFIED detail) look like rivers but have no water | karst flag in geology; karst share in the flow axis |
| G17 | Deep weathering (Australia) | weathered granite gives sand beds, not slabs; strength by lithology overstates | Weathering Intensity Index (GA) as a covariate |
| G18 | Glacial valleys | U-shaped troughs and moraine-dammed lakes (Alps, Tasmania, Krkonoše/Šumava) shift section shapes | glacial class `U_glacial`; RGI for glacier-fed flags |
| G19 | Language | German and Czech legends | dictionary file with term, translation, CGI term, class |
| G20 | Trained channels | Germany and Czechia have many weirs, straightened and lined beds; sections there are artificial boxes | Gewässerstruktur / land cover mask (cross-axis: dams) |

Cross-axis dependencies (briefly): terrain (1 m DTM, hydro-flattening, capture dates), hydrography (reach network;
typology is attached to WFD water bodies), flow/floods (MAF drives stream power and bankfull width; karst and soils
change flood response), known runs (geology diagnostics for the labels), dams/hydro (weirs and trained channels),
imagery (bedrock visible in aerial photos for validation), model transfer (harmonised categoricals, feature drift).

## 7. Open questions for the project owner

| # | Question | Why it matters |
|---|---|---|
| Q1 | May a later session allow the pilot hosts (for example `services.ga.gov.au`, `data.gov.au`, `services.bgr.de`, `geoportal.bgr.de`, Länder survey hosts, `mapy.geology.cz`, `data.geology.cz`, `dibavod.cz`) to verify licences and fields? | Most of sections 5.2-5.3 is UNVERIFIED because those hosts were blocked |
| Q2 | Is a non-commercial licence acceptable for geology in a new country, as for NIWA's data in NZ? | decides whether GeoNutzV / CC BY-NC sources are allowed |
| Q3 | Should NZ adopt the class set in 3.2 first (re-train v5 with `rf_lith`, `strength`, `consolidated`, wall bedrock) to measure the cost of harmonising before any port? | tells us whether transferable features lose accuracy |
| Q4 | Fix the NZ `hard_rock` list (semischist, gneisses, granodiorite, quartzite, indurated sandstone)? | 2,560 units misflagged; affects `hard_up`, the 4th input |
| Q5 | For Germany and Czechia, national map (GÜK250 / GEOČR50) for all features, or Länder 1:25k maps where available? | detail vs seams and licences |
| Q6 | Use NSW River Styles and LAWA types as validation labels for the MB1997 styles? | first external check of the reach-type classifier |
| Q7 | Pilot first in a part of the country with 1 m LiDAR? (Germany's Länder DGM1 and Czechia's DMR 5G are believed to be national LiDAR DTMs and Australia's coverage is patchy: UNVERIFIED here, the terrain axis owns it) | the 1 m channel features need it |

## 8. Sources (accessed 2026-11-29)

NZ (verified in this session):

- GNS 1:250k geology FeatureServer layer 55 and service info (fields, mapping frame, licence):
  https://gis.gns.cri.nz/server/rest/services/NZL_GNS_250K_Geology_2023/NZL_GNS_250K_geology_FeatureService_NZ/FeatureServer/55
  and `.../FeatureServer/info/iteminfo?f=json`
- Heron, D.W. (custodian) 2023: Geological Map of New Zealand 1:250 000 (4th ed.), https://doi.org/10.21420/5XTJ-5718
- Repository: `src/river_finder/context.py`, `ml.py`, `reachtype.py`, `reaches.py`, `scoring.py`, `lidarspec.py`,
  `nz1m.py`, `nz1mjoin.py`, `national.py`, `web/core/credits.js`, `models/v5.json`, `docs/cross-sections.md`,
  `docs/cross-sections-1m.md`, `docs/PLAN.md`, `docs/data-sources.md`, `.beads/memories.jsonl`

Global (search results, S):

- GLiM: https://doi.pangaea.de/10.1594/PANGAEA.788537 ; https://www.geo.uni-hamburg.de/geologie/forschung/aquatische-geochemie/glim.html ;
  https://csdms.colorado.edu/wiki/Alldata:GLiM ; https://epic.awi.de/id/eprint/31092/
- EGDI / OneGeology-Europe records: https://egdi.geology.cz/record/basic/4c15d72f-d6e4-48df-ab83-06c40a01080d ;
  https://data.gov.uk/dataset/bgs-onegeology-europe-bedrock-onshore-1-625k-geology-ogc-wfs ;
  https://data.gov.ie/dataset/gsi-bedrock-geology-1m-onegeology-inspire-view-service ;
  https://hosted-metadata.bgs.ac.uk/geonetwork/srv/api/records/b5a9d7b966b74ecda87be830cac126bd674ecb2d ;
  https://www.bgr.bund.de/EN/Themen/Sammlungen-Grundlagen/GG_geol_Info/Karten/Europa/OneGeol-Europe/text_intro/intro.html
- Macrostrat: https://tiles.macrostrat.org/ ; https://v2.macrostrat.org/dev/test-site/about
- WOKAM: https://www.bgr.bund.de/whymap/EN/Maps_Data/Wokam/whymap_ed2017_map_g.html ;
  https://services.bgr.de/arcgis/rest/services/grundwasser/whymap_wokam/MapServer ; https://hydro.agw.kit.edu/english/121_742.php
- GLHYMPS: https://aquaknow.jrc.ec.europa.eu/node/18915 ; https://zendy.io/title/10.1002/2017gl075860
- HydroATLAS: https://www.hydrosheds.org/page/hydroatlas ; https://pmc.ncbi.nlm.nih.gov/articles/PMC6901482/
- GloRiC: https://www.hydrosheds.org/page/gloric ; https://data.hydrosheds.org/file/technical-documentation/GloRiC_TechDoc_v10.pdf ;
  https://iopscience.iop.org/article/10.1088/1748-9326/aad8e9
- Confinement from global DEMs (EGU25 abstract): https://meetingorganizer.copernicus.org/EGU25/EGU25-18337.html

Australia and Germany: see the country files (each lists its sources).

Literature (from background knowledge, UNVERIFIED citations; check before quoting):

- Hartmann, J., Moosdorf, N. (2012) The new global lithological map database GLiM. G-cubed 13, Q12004 (doi:10.1029/2012GC004370).
- Montgomery, D.R., Buffington, J.M. (1997) Channel-reach morphology in mountain drainage basins. GSA Bulletin 109(5), 596-611.
- Whipple, K.X., Tucker, G.E. (1999) Dynamics of the stream-power river incision model. JGR 104(B8), 17661-17674.
- Sklar, L.S., Dietrich, W.E. (2001) Sediment and rock strength controls on river incision into bedrock. Geology 29(12), 1087-1090.
- Wohl, E.E., Merritt, D.M. (2001) Bedrock channel morphology. GSA Bulletin 113(9), 1205-1212.
- Whipple, K.X. (2004) Bedrock rivers and the geomorphology of active orogens. Annu. Rev. Earth Planet. Sci. 32, 151-185.
- Selby, M.J. (1980) A rock mass strength classification for geomorphic purposes. Z. Geomorph. 24, 31-51.
- Zondervan, J.R. et al. (2020) Rock strength and structural controls on fluvial erodibility. EPSL 538, 116221.
- Moosdorf, N., Cohen, S., von Hagke, C. (2018) A global erodibility index to represent sediment production potential of different rock types. Applied Geography 101, 36-44.
- Gallant, J.C., Dowling, T.I. (2003) A multiresolution index of valley bottom flatness. WRR 39(12), 1347.
- Brierley, G.J., Fryirs, K.A. (2005) Geomorphology and River Management: Applications of the River Styles Framework. Blackwell.
- Fryirs, K.A., Wheaton, J.M., Brierley, G.J. (2016) An approach for measuring confinement and demonstrating influences on river planform. ESPL 41, 701-710.
- Gurnell, A.M. et al. (2016) A multi-scale hierarchical framework for developing understanding of river behaviour (REFORM). Aquatic Sciences 78, 1-16.
- Rinaldi, M. et al. (2013) A method for the assessment and analysis of the hydromorphological condition of Italian streams: the Morphological Quality Index. Geomorphology 180-181, 96-108.
- Lyche Solheim, A. et al. (2019) A new broad typology for rivers and lakes in Europe. Sci. Total Environ. 697, 134043.
- ISRM (1981) Rock characterization, testing and monitoring: ISRM suggested methods (UCS strength bands).
