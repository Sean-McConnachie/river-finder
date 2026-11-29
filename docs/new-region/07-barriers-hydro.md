# 07 Dams, weirs and hydro schemes: new-region research playbook

Axis 07 of the new-region playbook. It asks what river-finder needs to know about dams, weirs, hydro intakes,
diversions, reservoirs, abstractions and scheduled releases in a new country, what New Zealand needed, where the data
are for any country, and what exists in the three pilot countries (Australia, Germany, Czechia).

Per-country files (each stands alone):
[New Zealand (reference)](countries/new-zealand/07-barriers-hydro.md) ·
[Australia](countries/australia/07-barriers-hydro.md) ·
[Germany](countries/germany/07-barriers-hydro.md) ·
[Czechia](countries/czechia/07-barriers-hydro.md)

Researched 2026-11-29. Nothing here is implemented.

## How far this was verified

Read this before you rely on any row.

| mark | meaning |
|---|---|
| **V-probe** | Read from the data itself in this session (2026-11-29): the Overture Maps release `2026-10-21.0` on public S3 (OSM dams, weirs, plants, canals, penstocks, fish passes, waterfalls), the AMBER atlas export (27 MB zip, 2025-07-08), the JRC hydro-power database CSV and the WRI Global Power Plant Database v1.3.0 CSV (both from GitHub), the MaStR XSD-derived schema (`OpenEnergyPlatform/mastr-docs`, `linkml/mastr.yml`), the open-MaStR documentation, and a listing of Digital Earth Australia's public S3 bucket. |
| **V-doc** | Confirmed from the provider's own paper, documentation or download page, read only as a web-search excerpt or through a public catalogue (e.g. the Earth Engine community catalogue). |
| **UNVERIFIED** | Not checked in this session, from prior knowledge. The URL, licence, count or attribute can be wrong or out of date. Check it before use. |

Two limits held for the whole session:

1. **Network policy.** The container reaches only an allowlist. Almost every provider host was refused (HTTP 403 from
   the proxy, or DNS failure in the fetch tool): `www.globaldamwatch.org`, `figshare.com`, `zenodo.org`,
   `globalenergymonitor.org`, `amber.international`, `www.eea.europa.eu`, `discomap.eea.europa.eu`,
   `jeodpp.jrc.ec.europa.eu`, `www.marktstammdatenregister.de`, `data.open-power-system-data.org`,
   `tubcloud.tu-berlin.de`, `www.ancold.org.au`, `services.ga.gov.au`, `data.gov.au`, `www.bom.gov.au`,
   `www.hydro.com.au`, `www.waternsw.com.au`, `www.lfu.bayern.de`, `www.govdata.de`, `www.eru.gov.cz`, `www.pvl.cz`,
   `heis.vuv.cz`, `www.dibavod.cz`, `geoportal.gov.cz`, `wiki.openstreetmap.org`, `taginfo.openstreetmap.org`,
   `rivermap.org`, `www.arcgis.com` and the ArcGIS Online shards other than `services3`. `overpass-api.de` and
   `download.geofabrik.de` are on the allowlist but did not answer. Reachable were the Overture and other public
   S3 buckets, `raw.githubusercontent.com`, `storage.googleapis.com`, `services3.arcgis.com` and the NZ hosts.
2. **Search budget.** The web-search budget is shared by all the agents researching the other axes. It ran out
   after 10 searches by this agent. All the national and state sources for the pilot countries (state dam
   registers, Länder barrier layers, Povodí release calendars, the ERÚ licence register) are therefore
   **UNVERIFIED**. A verification pass needs either the hosts above added to the environment or a new search
   budget. Section 7 lists what to check first.

---

## 1. What river-finder needs from this axis

River-finder scores reaches on terrain and a **natural** flow statistic. In NZ that statistic is the NIWA mean
annual flood, modelled for natural catchments. A hydro scheme breaks the link between catchment area and flow in
three ways:

- **Diverted:** an intake takes most of the water. The bypassed reach is steep (often a gorge, which is why it was
  bypassed) but nearly dry. It looks like a perfect lead. NZ's v3 and v4 audits found such leads near the top of
  the list.
- **Reservoir:** the lake behind a dam, and the dam face itself. The dam face looks like a steep big-water reach.
- **Regulated:** below a storage dam or a tailrace the flow is controlled. Runs can still exist, often on scheduled
  releases (NZ's guide research tags 13 sections `dam_release`).

Barriers matter on their own too: a weir is a portage and a hazard (towback), and a reach with a weir every
kilometre is a poor run.

### 1.1 Inputs per structure (what the NZ model consumes)

The NZ model (`src/river_finder/hydro.py`) reads points grouped into schemes from `config/hydro.toml`. A new
region needs at least these fields, whether they are built by hand or generated.

| field | type | unit | why | NZ reference |
|---|---|---|---|---|
| `lon`, `lat` | float | WGS84 degrees | snap the point to a reach | `hydro.py:65-83` (`Point`), `hydro.py:218-236` (`snap`) |
| `river` | str | — | snap to the nearest reach of the **named** river within `snap_named_m` (3 km), else the nearest reach of ≥ 1 km² within `snap_any_m` (700 m) | `hydro.py:218-236`, `models.py:259` (`_Index.nearest`), `config/hydro.toml:36-44` |
| `role` | enum `intake` / `dam` / `return` | — | decides what the walk down the network does | `hydro.py:8-13`, `hydro.py:54`, `hydro.py:314-331` |
| `take` | float 0-1 | share of natural flow | partial diversions (Wilberforce 0.85, Rangitata Diversion Race 0.25, Piriaka 0.6) | `hydro.py:74`, `hydro.py:323` |
| `reservoir`, `reservoir_km` | bool, float | km | mark the lake upstream (reaches flatter than 0.5 m/km within `reservoir_km`) and the dam (300 m below, 1.5 km above) | `hydro.py:75-76`, `hydro.py:354-378` |
| `until`, `km` | str, float | km | stop the marking at a named confluence or after a distance | `hydro.py:77-78`, `hydro.py:276-293` |
| `returns` | list of point ids | — | which intakes a tailrace gives back (ends their diverted reaches) | `hydro.py:79`, `hydro.py:301-304` |
| `regulates` | bool | — | `false` for a run-of-river bypass: natural again below the tailrace | `hydro.py:80`, `hydro.py:327-329` |
| `area_km2` | float | km² | natural catchment where the network is wrong (Taupo gates: 3,300) | `hydro.py:81`, `hydro.py:313`, `config/hydro.toml:423` |
| scheme `id`, `name`, `operator`, `note`, `sources` | str, list | — | provenance on the map pill and a source link | `hydro.py:86-93`, `webdata.py:183-204`, `web/pages/map/60-detail.js:164-170` |
| position confidence | text (`approx`, `osm`, consent reference) | — | which points to check; 20 of 82 NZ points are `approx` | notes in `config/hydro.toml` |
| `diverted_share`, `regulated_share` | float | — | class thresholds (0.5 each) | `hydro.py:99-100`, `config/hydro.toml:37-38` |

### 1.2 Outputs per reach and per run (what the rest of river-finder reads)

| field | type | meaning | NZ reference |
|---|---|---|---|
| `hydro` | enum `""`, `diverted`, `regulated`, `reservoir` | class | `hydro.py:333-346` |
| `hydro_scheme`, `hydro_point` | str | scheme and point contributing most | `hydro.py:341-345` |
| `hydro_share` | float 0-1 | share behind the class (1 for reservoir) | `hydro.py:346` |
| `div_share`, `reg_share` | float | raw diverted and controlled shares (can exceed 1 below chained stations) | `hydro.py:333`, `hydro.py:347-349` |
| run class | (class, scheme, share of run length) | the class over at least half of a run | `hydro.py:463-476` |
| audit exclusion | classes in `[audit] exclude` | diverted and reservoir reaches never start, join or bridge a candidate run | `ml.py:989-1107`, `config/hydro.toml:46-49` |
| `<region>_hydro.json` | JSON | flagged viewer reaches with scheme record | `webdata.py:183-237`, `web/README.md:177-190` |
| Top rivers status `Hydro-affected` and pills | UI | unlisted runs on mostly excluded reaches leave "New leads" | `web/pages/top/top.js:13-18`, `top.js:84-103`, `web/core/data.js:146-160` |

ML features and labels do not use the hydro classes (`docs/hydro.md:153`).

### 1.3 Fields a new region needs that NZ does not have yet

NZ has few weirs and a short list of schemes. Germany and Czechia have tens of thousands of weirs and thousands of
small hydro plants, so these fields become necessary.

| field | type | unit | why | where it can come from |
|---|---|---|---|---|
| barrier type | enum dam / weir / ramp-bed sill / culvert / sluice / ford / lock | — | portage and hazard flag, weir density per run, which barriers can be intakes | AMBER `LabelAtlas`, OSM `waterway=dam/weir/lock_gate`, national inventories |
| barrier height | float | m | low-head weir (towback hazard, often runnable or a short portage) vs dam | AMBER `Height`/`HClass` (4.6 % of DE records), OSM `height` (rare: 1-11 % of dams) |
| boat passage | enum none / boat chute / portage path | — | whether a weir ends a run | OSM `canoe=portage`, `whitewater=portage_*`, guidebooks (UNVERIFIED tags) |
| fish pass | bool | — | presence of a bypass channel; not a boat route | AMBER barrier tracker `fish_pass`, OSM `waterway=fish_pass` (DE 1,847, CZ 399 in the Overture boxes) |
| plant capacity | float | MW (MaStR: kW) | separate small plants at the weir from big diversion schemes | MaStR `nettonennleistung`, GEM, JRC, GPPD, ERÚ |
| plant type | enum at-weir / diversion / storage / pumped storage / water-supply | — | whether a bypassed reach exists | MaStR `artDesZuflusses` (`Flusskraftwerk`, `Restwasserkraftwerk`, `Ausleitungskraftwerk`) and `artDerWasserkraftanlage`; OSM `plant:method` |
| intake and outfall positions | lon/lat | — | start and end of the bypassed reach | OSM canals with `usage=headrace/tailrace`, penstocks, operator descriptions, consents |
| design flow (Ausbauwassermenge) | float | m³/s | above it the intake spills and the bypass carries natural flow minus the design flow | permits, operator pages; rarely open |
| residual flow (Mindestwasser, MZP) | float | m³/s | whether a bypassed reach is runnable at all | permits; rarely open |
| storage volume | float | hm³ | degree of regulation (storage / annual runoff) for the `regulated` class | GDW, GRanD, national registers |
| reservoir polygon | geometry | — | the `reservoir` class without the DEM-flatness heuristic | GDW reservoir polygons, OSM `water=reservoir`, HydroLAKES (UNVERIFIED), DEA Waterbodies (AU) |
| status and dates | enum + date | — | removed dams restore natural flow; planned plants | GEM, MaStR status, Dam Removal Europe (UNVERIFIED) |
| non-hydro takes | float | m³/s or share | irrigation and water-supply abstractions dewater rivers too (Australian lowlands, German and Czech drinking-water reservoirs) | state water registers, WFD pressure reporting |
| release events | date, start, end, flow, section | m³/s | dam-release runs (runnable on set days only) | operator and agency calendars, paddling clubs |

---

## 2. NZ baseline and lessons

Full detail: [countries/new-zealand/07-barriers-hydro.md](countries/new-zealand/07-barriers-hydro.md) and
`docs/hydro.md`.

### 2.1 What NZ uses

| item | value | file |
|---|---|---|
| schemes / points | 24 schemes, 82 points (63 with an OSM position, 20 marked `approx`) | `config/hydro.toml` |
| classes, 1 m network (2026-11-28) | diverted 2,163 reaches / 532 km; regulated 3,388 / 831 km; reservoir 2,445 / 592 km; all 82 points on their named river | `data/nz1m/hydro_summary.json` |
| classes, 8 m network (rf-6u2, 2026-11-27) | diverted 2,069 / 505 km; regulated 3,441 / 836 km; reservoir 2,593 / 629 km; 8 points not on their named river | `data/nz/hydro_summary.json`, `docs/hydro.md:119-121` |
| largest diverted lengths | Tongariro 139 km, Manapouri 100 km, Waitaki 97 km, Kaimai 43 km, Wheao 28 km, Coleridge 27 km | `data/nz1m/hydro_summary.json` |
| scheme sources | Electricity Authority Hydrological Modelling Dataset Report 4 (WSP 2025, CC BY 4.0), operator pages, ECan consents (Open Data Portal), Kaimai fast-track documents (search excerpts only) | `docs/hydro.md:28-89`, `web/core/credits.js:74-76` |
| positions | OSM via Overture `2026-10-21.0` `base/infrastructure` (`water/dam`, `water/weir`, `power/plant`, `power/generator` with a hydro source tag), ODbL | `docs/hydro.md:91-95`, `web/core/credits.js:64-66` |
| waterfalls and rapids | Overture `base/water` class `waterfall`, `water`/`waterway=rapids`, `whitewater:*`; snapped within 100 m | `external.py:91-111`, `external.py:51-52` |
| work | three issues: rf-8x2 (model, 75 points), rf-6u2 (Kaimai, partial takes, EA check), rf-73f (Monowai) | `.beads/issues.jsonl` |

### 2.2 Lessons

| # | lesson | evidence |
|---|---|---|
| L1 | **Hydro false positives sit at the top of the list.** Bypassed gorges and dam faces score high on terrain with natural flows. | v3 audit: Waikaremoana outlet, Waipori below Mahinerangi, lower Wairoa below Kaimai (`docs/audits/v3-top-runs-2026-11-18.md:74-83`); v4 audit number 1 was the bypassed Rangitaiki at Aniwhenua (`docs/hydro.md:3-7`); the v4 audit left out 172 top-1 % reaches (rf-8x2 close note) |
| L2 | **A hand-built config does not scale.** 24 schemes took three issues. NZ has 36 OSM hydro plants and 163 OSM hydro generators (V-probe); about 20 named small schemes stay unmodelled. Germany has thousands of plants. | `docs/hydro.md:109-115`; section 4.3 counts |
| L3 | **National scheme descriptions give layout, not numbers.** EA Report 4 gave no intake rates, residual flows, shares or intake positions for the Kaimai intakes, Wilberforce, the Rangitata Diversion Race or Piriaka. It corrected one value (Kawarau gates `take` 0.3 → 0). | `docs/hydro.md:56-61`, `docs/hydro.md:68-81` |
| L4 | **Consents were the best numeric source.** ECan's Open Data Portal (consent positions, conditions, allocations) gave the Harper take (40 m³/s, no residual) and the Coleridge layout. | `docs/hydro.md:51-55` |
| L5 | **Positions are approximate.** Intakes without an OSM feature were placed from descriptions, LiDAR crest levels or catchment areas (±100-200 m); a consent grid reference in NZGD49 (100-yard precision) landed 60 m from the LiDAR-derived weir. | `docs/hydro.md:62-66`, `config/hydro.toml:234-240` |
| L6 | **Partial takes stay estimates.** Shares are by catchment area, not flow. Intakes spill in floods: the Mangakarengorengo weir takes up to 7 m³/s of a 6.55 m³/s mean flow but spills on about 103 days a year (53 % on average). | `docs/hydro.md:157-169`, `config/hydro.toml:293-302` |
| L7 | **One wrong snap flips a class.** The McLaren dam point snapped to the Mangakarengorengo's last reach (REC2 named it Wairoa, 114 km²) instead of the lake outflow (167 km², named Ruahihi Canal); the Wairoa below sat just under 0.5. | `docs/hydro.md:170-173`, `config/hydro.toml:304-313` |
| L8 | **The network must be right first.** The 8 m network misrouted Lake Monowai into the Borland Burn and did not carry Lake Taupo's catchment (3 km² at the gates, overridden with `area_km2 = 3300`); the 1 m network fixed Monowai (rf-73f). | `docs/hydro.md:177-187` |
| L9 | **Do not drop regulated reaches.** Dam-release sections are known runs (Kaimai Wairoa about 26 release days a year; 13 `dam_release` tags in `labels/guide_research.json`). NZ excludes only `diverted` and `reservoir` from new leads and labels `regulated`. | `config/hydro.toml:46-49`, `labels/known_runs.toml:24` |
| L10 | **Scripts are refused by some sources.** fasttrack.govt.nz answers scripts with a Cloudflare challenge; EA files were readable only after the owner allowed the host. | rf-6u2 notes |
| L11 | **Rebuilds invalidate the table.** `hydro.pkl` is reused only while it lines up with the reach table; rerun `hydro attach` after any network rebuild. | `hydro.py:440-452`, `docs/hydro.md:188-190` |
| L12 | **OSM gives positions, not roles.** OSM says "dam" or "weir", not "intake" or "control gate". Only 9 of 469 NZ dams and 4 of 496 weirs carry `height` (V-probe). | section 4.3 |

---

## 3. Evaluation criteria for a new region

### 3.1 Checklist

**Must-have (without these, do not publish "New leads" for the region):**

| # | criterion | test |
|---|---|---|
| M1 | A dam and weir inventory with positions to ±100 m on the river line, covering at least the structures over 2 m | compare OSM, the national inventory and AMBER/GDW on a sample basin; count matches within 100 m |
| M2 | A hydro plant register with positions (powerhouse) and capacity, covering plants ≥ 1 MW at least | sum of capacity within 10 % of the national statistic |
| M3 | A way to tell a plant at the weir from a diversion plant (type field, or headrace/penstock geometry) | share of plants ≥ 1 MW with a type or a mapped headrace |
| M4 | Reservoir outlines (polygons) or a DEM fine enough for the flatness rule | reservoir reaches vs polygons on a sample |
| M5 | A licence that allows publishing derived per-reach classes on a free, non-commercial site with attribution | licence text read, attribution string recorded in `credits.js` |
| M6 | A validation set: at least the 10-20 largest schemes checked by hand, ideally with operator or agency layout descriptions | hand-checked list, like `config/hydro.toml` |
| M7 | The region's known-runs list tagged for dam-release and residual-flow runs (cross-axis: known runs) | label count |

**Nice-to-have:**

| # | criterion |
|---|---|
| N1 | Intake design flows and residual flows (permits, WFD documents) to set `take` and the spill threshold |
| N2 | Storage volumes for the degree of regulation |
| N3 | Release calendars, ideally machine-readable, with flows |
| N4 | Live outflow data from reservoirs (operator dashboards, agency APIs) |
| N5 | Fish-pass and boat-passage attributes on barriers |
| N6 | WFD-style pressure reporting per water body (EU): "hydropower" dams/barriers and hydrological alteration as a prior |
| N7 | Abstraction registers for non-hydro takes |
| N8 | Status and dates (removed dams, planned plants) |

**Red flags:**

| # | red flag | why it hurts |
|---|---|---|
| R1 | Hydro plant positions only at postcode or municipality level | cannot pair plant and intake (Germany: MaStR units < 30 kW, V-doc) |
| R2 | Barrier types mixed across sources (a 0.25 m "DAM" in AMBER Austria; Sachsen-Anhalt records 2,027 dams and 53 weirs, Bayern 4,871 weirs and 0 dams) | type-based rules fail; use height and context |
| R3 | Inter-basin tunnels not in any dataset | the dewatered river shows nothing (Tongariro Western Diversion, Snowy Mountains Scheme, Lipno) |
| R4 | Licence unclear or "copyright" (AMBER: CC BY 4.0 in the paper, "copyright" in the EEA catalogue) | cannot publish without asking |
| R5 | Only HTML dashboards or PDFs, scripts refused | no reproducible fetch |
| R6 | Coordinates in a national grid with unusual axis order (Czech S-JTSK, EPSG:5514, negative values) | silent misplacement |
| R7 | Flow statistics already regulated at gauges, mixed with natural model flows | double correction or none (cross-axis: flow) |

### 3.2 Classifying reaches automatically at scale

The NZ model is general. What does not scale is writing its points by hand. The plan below generates the same
points (`intake`, `dam`, `return`, `take`, `reservoir`) from registers and OSM, so `hydro.classify` runs unchanged,
and keeps hand-written schemes as overrides.

**Step 0. Inputs.** Barriers (OSM `waterway=dam/weir`, AMBER, GDW, national inventory); plants (national register,
OSM `power=plant/generator` with `plant:source/generator:source=hydro`, JRC, GEM, GPPD); conduits (OSM
`waterway=canal` with `usage=headrace/tailrace`, `man_made=pipeline` with `usage=penstock` or `headrace`,
`tunnel=*`); reservoirs (OSM `water=reservoir`, `landuse=reservoir`, GDW reservoir polygons).

**Step 1. Reservoirs.** A reach whose line lies at least half inside a reservoir polygon, or that is upstream of a
dam ≥ 5 m and flatter than `reservoir_grad`, is `reservoir`. A dam point with a polygon gets `reservoir = true`.
Weir pools (Stau) on lowland and navigable rivers (Main, Neckar, Mosel, Saale, Elbe, Vltava cascade) count too:
they are not runs.

**Step 2. Storage dams.** Every dam with storage (volume in GDW/national register, or a reservoir polygon over
about 0.5 km²) becomes a `dam` point: the reaches below are `regulated` while the controlled catchment is at least
half of theirs. Optional: use the degree of regulation (storage / mean annual runoff, cross-axis flow) instead of
area, and drop very small storages.

**Step 3. Diversion plants.** For each hydro plant:

1. Snap the powerhouse to the network (named river first, as `hydro.snap`).
2. Find its intake:
   - a. a mapped headrace canal or penstock that ends within 100 m of the plant: its upstream end is the intake,
     snapped to the nearest weir or dam within 300 m;
   - b. else, if the register says diversion (MaStR `Ausleitungskraftwerk`), the first weir or dam upstream on the
     same river within L = 10 km (small plants) or 30 km (≥ 10 MW);
   - c. else, if the plant is more than 50 m from the river line or on a canal, a weir upstream within 3 km;
   - d. else, a plant at the weir (MaStR `Flusskraftwerk`, `Restwasserkraftwerk`, OSM `plant:method=run-of-the-river`
     within 100 m of a weir): no bypass. Mark the weir only.
3. Emit an `intake` at the weir and a `return` at the tailrace (end of the tailrace canal, else the snapped
   powerhouse), with `regulates = false` for run-of-river plants.
4. Set `take = 1` (all but the residual flow at normal flows) unless a residual flow and a flow statistic give a
   better share. Record `take_source = default`.
5. A plant whose flow need exceeds its local catchment is an inter-basin transfer. The flow need is
   Q = P / (ρ g H η), with the head H from the DEM between intake and powerhouse and η ≈ 0.85. Do not guess its
   intakes; send it to the hand list.

**Step 4. Confidence and a risk flag.** Each generated point carries `confidence` (a > b > c) and `source`. A
cheap, high-recall flag goes on every reach that lies between a weir and a hydro plant on the same river within
5 km, or within 10 km below a dam ≥ 15 m: `hydro_risk`. It labels but does not exclude. The audit then reviews by
hand every top candidate run that is `hydro_risk` without a class.

**Step 5. Validate.** First run Steps 0-4 on NZ, with the hand config switched off, and score the reaches against
`config/hydro.toml` (precision and recall per class on reaches ≥ 2 km²). Then hand-check a stratified sample of
about 50 plants per pilot country against aerial imagery (cross-axis: imagery) and operator pages.

**Expected accuracy.** These are estimates from the NZ work and the probe counts below, not measurements. Step 5
measures them.

| class | data situation | expected reach-level precision / recall | main failure |
|---|---|---|---|
| reservoir | polygons mapped (OSM, GDW) | 0.9-0.95 / 0.85-0.95 | weir pools not mapped as reservoirs; seasonal storages |
| regulated | storage dams with volumes or polygons | 0.8-0.9 / 0.7-0.9 | small storages without volume; lake control gates that seldom act (Kawarau gates, L3) |
| diverted, large schemes ≥ 10 MW | headrace or penstock mapped, or a register type | 0.7-0.9 / 0.6-0.85 | tunnels across basins; several intakes per plant (Tongariro: 6 modelled, 22 not) |
| diverted, small plants < 1 MW (DE, CZ) | MaStR type or OSM canals | 0.5-0.7 / 0.4-0.7 | bypass start and end wrong by a weir; mill races without generation; plants < 30 kW unlocated |
| take and residual flow | permits not open | binary flag only (> 90 % of points without a number) | flood spill makes the bypass runnable on some days |

The cost is not symmetric. A wrong `diverted` hides a real lead; a missed one shows a dry lead to a paddler who then
looks at the imagery. Keep `diverted` for structure pairs with evidence a or b, and use `hydro_risk` for the rest.

### 3.3 How OSM tagging supports the inference (V-probe, Overture `2026-10-21.0`)

| evidence | NZ | AU | DE (box) | CZ (box) |
|---|---|---|---|---|
| canals `usage=headrace` | 6 | 22 | 594 | 136 (+10 ditches, +23 streams) |
| canals `usage=tailrace` | 3 | 26 | 503 | 79 (+10 streams) |
| canals `usage=derivation` | 23 | — | — | — |
| pipelines `usage=penstock` | about 107 | about 60 | not read | not read |
| `waterway=pressurised` | 0 | 0 | 0 | 0 |

`waterway=pressurised` (the OSM tag for penstocks and pressure tunnels) appears in none of the four boxes in
Overture's `base/water`. Overture does not seem to carry it (UNVERIFIED whether OSM has it there). Read it from an
OSM extract (Geofabrik or Overpass) if the plan relies on it.

---

## 4. Global and continental datasets

### 4.1 Dams, barriers and reservoirs

| dataset | provider | URL | coverage | key attributes | format / access | licence and attribution | updated | status | use for river-finder |
|---|---|---|---|---|---|---|---|---|---|
| Global Dam Watch (GDW) v1.0 | Global Dam Watch consortium (Lehner et al. 2024, Sci. Data 11:1069) | https://www.globaldamwatch.org ; https://doi.org/10.6084/m9.figshare.25988293 | global; 41,145 barriers, 35,295 reservoir polygons (5,850 barriers without a polygon: locks, diversion barrages, weirs, check dams) | `Dam_type` (dam, lock, lake control structure, ...), `Dam_hgt_m`, `Main_use`, `Use_irri`, `Use_elec`, `Use_supp`, ..., year, volume, discharge; linked to HydroSHEDS/RiverATLAS | 2 zips (FileGDB, Shapefile) on figshare, posted 2024-07-25; Earth Engine copy `projects/sat-io/open-datasets/GDW/` | CC BY 4.0 (Earth Engine catalogue; data record itself not seen). Cite the paper and dataset | v1.0, 2024 | V-doc | best global source for large dams, storage and reservoir polygons; replaces GRanD + GOODD |
| GRanD v1.3 | GWSP / McGill (Lehner et al. 2011) | https://www.globaldamwatch.org | global, 7,320 large dams and reservoirs | height, capacity, area, purpose, year, DOR-ready volume | shapefile | CC BY 4.0 (UNVERIFIED) | 2019 | UNVERIFIED | inside GDW; use GDW |
| GOODD | Mulligan, van Soesbergen, Sáenz 2020 (Sci. Data 7:31) | https://doi.org/10.6084/m9.figshare.9747686.v1 | global, > 38,000 dams digitised from imagery, with catchments | position only (dam wall point), catchment polygon | figshare | CC0 1.0 | 2020 (EE copy 2021-07-24) | V-doc | positions of mid-size dams; inside GDW |
| GDAT | Zhang & Gu 2023 (Sci. Data 10:111) | https://doi.org/10.5281/zenodo.7616852 | global, > 35,000 dams, strong in the Global South | completion year, height, length, purpose, installed capacity, catchment | Zenodo | CC BY 4.0 ("Creative Commons 4.0 International") | v1, 2023 | V-doc | cross-check of heights and purposes |
| GROD v1.1 | Yang et al. 2022 (Water Resour. Res. 58, e2021WR030386) | https://doi.org/10.5281/zenodo.5793918 | rivers ≥ 30 m wide (GRWL); 30,549 obstructions | type: Dam, Lock, Low head dam (weir), Channel dam, Partial dam 1, Partial dam 2; coordinates (7 columns) | CSV | CC BY 4.0 ("Creative Commons 4.0 International") | v1.1, 2021 | V-doc | weirs on big rivers only; not headwater creeks |
| GeoDAR v1.1 | Wang et al. 2022 (ESSD) | https://doi.org/10.5281/zenodo.6163413 (UNVERIFIED DOI) | global, about 22,560 dams and 21,515 reservoirs georeferenced from ICOLD WRD | ICOLD-linked attributes | Zenodo | CC BY 4.0 (UNVERIFIED) | 2022 | UNVERIFIED | links ICOLD records to positions |
| FHReD | Zarfl et al. 2015 (Aquat. Sci.), update 2019 | https://www.globaldamwatch.org (UNVERIFIED) | global, about 3,700 planned or under-construction hydro dams > 1 MW | status, capacity | CSV/shapefile | UNVERIFIED | 2015/2019 | UNVERIFIED | future schemes; low priority |
| ICOLD World Register of Dams | ICOLD | https://www.icold-cigb.org | about 60,000 large dams (> 15 m, or 5-15 m with > 3 hm³) | full technical record | paid subscription, no public positions | proprietary | continuous | UNVERIFIED | not usable for publishing |
| HydroLAKES v1.0 | HydroSHEDS (Messager et al. 2016) | https://www.hydrosheds.org | global, 1.4 M lakes ≥ 10 ha; `Lake_type` 1 lake / 2 reservoir / 3 lake control | polygons, volume, residence time | shapefile | CC BY 4.0 (UNVERIFIED) | 2016 | UNVERIFIED | reservoir polygons where OSM is thin |
| **AMBER Barrier Atlas** | AMBER consortium (Belletti et al. 2020, Nature 588:436-441) | https://amber.international ; export used by the `ramber` R package: https://storage.googleapis.com/amber-exports/1751967734649-amber-project-data.zip | 36 European countries; **668,868 records** in the export (the paper's "1.2 million" is the corrected estimate; walkover surveys found existing records miss about 61 %) | `GUID`, `BasinName`, `RiverName`, `DBName` (source database), `Longitude_WGS84`, `Latitude_WGS84`, `LabelAtlas` (DAM, WEIR, RAMP/BED SILL, CULVERT, SLUICE, FORD, OTHER, UNKNOWN), `Country`, `ZHYD` (CCM2 catchment), `Outlet`, `HClass`, `Height`, `type`, `basin_id` | zip with `atlas.csv` (107 MB unpacked) and `amber-barrier-tracker.csv`; anonymous download | **conflict:** the Nature paper says the atlas data are "freely available under a CC-BY-4.0 license"; the EEA catalogue lists it as copyright-protected; the IGB copy says "Not Specified". Ask AMBER before publishing | export 2025-07-08; atlas v1.0 of 2020-06-29 | **V-probe** (counts, columns); licence V-doc with conflict | the European barrier layer; heights sparse; types inconsistent between source databases |
| AMBER barrier tracker | AMBER (citizen app) | same zip | 58,214 records (38,957 without country) | `type`, `lng`, `lat`, `fish_pass`, `extension`, `depth`, `width`, `usefulness`, `flow_conditions`, `height`, `sub_type`, `country`, `river_name`, `river_width`, `notes`, `created_at` | CSV | as above | 2025-07-08 | V-probe | small; field-checked heights and fish passes |
| ECRINS dams | EEA (2012) | https://www.eea.europa.eu (UNVERIFIED path) | Europe, large dams | name, height, volume | shapefile | EEA reuse (UNVERIFIED) | 2012 | UNVERIFIED (seen as `AMBER_ECRINS_Dams` inside AMBER) | superseded by AMBER/GDW |
| WFD pressures per water body (WISE) | EEA, from member-state RBMP reporting | https://www.eea.europa.eu/en/datahub (UNVERIFIED path) | EU; every river water body (DE about 9,000, CZ about 1,000; UNVERIFIED) | significant pressures: 3.x abstraction (3.5 hydropower), 4.2.x dams, barriers and locks (4.2.1 hydropower, 4.2.3 drinking water, ...), 4.3.x hydrological alteration (4.3.3 hydropower); HMWB designation and its reasons | Access/CSV + GIS | EEA standard reuse, CC BY 4.0 (UNVERIFIED) | 3rd RBMPs, 2022 reporting | UNVERIFIED | coarse prior: a water body without a hydro pressure is unlikely to hide a big bypass |
| Dam Removal Europe | DRE coalition | https://damremoval.eu (UNVERIFIED) | Europe, removed barriers | removal year, type, height | map / list | UNVERIFIED | yearly | UNVERIFIED | drop barriers that no longer exist |
| RESTOR Hydro | EU project (2012-15) | UNVERIFIED | Europe, about 65,000 historic mill and small hydro sites (UNVERIFIED count) | site, status | UNVERIFIED | UNVERIFIED | 2015 | UNVERIFIED | where mill races still divert |

### 4.2 Hydropower plant registers

| dataset | provider | URL | coverage | key attributes | format / access | licence and attribution | updated | status | use |
|---|---|---|---|---|---|---|---|---|---|
| Global Hydropower Tracker (GHPT) | Global Energy Monitor | https://globalenergymonitor.org/projects/global-hydropower-tracker/ | global; units ≥ 75 MW (one GEM page says the threshold drops to 45 MW: check the release); "over 7,000 facilities, 2,600 GW" | status, capacity, type, operator, river, coordinates, dates | XLSX after a download form (name, e-mail); current file `Global-Hydropower-Tracker-March-2026.xlsx` (named in PyPSA powerplantmatching) | CC BY 4.0 per GEM's general notice; attribution text in the file | March 2026 | V-doc | big plants only; good status and river names |
| WRI Global Power Plant Database v1.3.0 | World Resources Institute | https://datasets.wri.org/dataset/globalpowerplantdatabase ; CSV: https://github.com/wri/global-power-plant-database | global, 34,936 plants, 7,156 hydro | `capacity_mw`, `latitude`, `longitude`, `primary_fuel`, `commissioning_year`, `owner`, `source`, generation estimates | CSV (12 MB) | CC BY 4.0 | June 2021; not maintained ("no planned updates", early 2022) | **V-probe** | hydro: AUS 73 (≥ 1.1 MW), DEU 112 (≥ 9.7 MW), CZE 8, NZL 24. Outdated and incomplete for small plants |
| JRC Hydro-power plants database | JRC, energy-modelling-toolkit | https://github.com/energy-modelling-toolkit/hydro-power-database | Europe only; 4,264 plants | `installed_capacity_MW`, `pumping_MW`, `type` (HROR run-of-river, HDAM reservoir, HPHS pumped storage), `lat`, `lon`, `dam_height_m`, `volume_Mm3`, `storage_capacity_MWh`, `avg_annual_generation_GWh`, links to GEO and WRI ids | CSV + datapackage | CC BY 4.0 | releases 2019-2021 on Zenodo | **V-probe** | DE 898 plants (867 HROR, 28 HPHS, 3 HDAM, from 0.032 MW), CZ only 15, AT 195, CH 511 |
| GloHydroRes | Shah, Hu, Edelenbosch, van Vliet 2025 (Sci. Data 12:646) | https://zenodo.org/records/14526360 | global, 7,775 plants in 128 countries (about 80 % of capacity) | 29 attributes: capacity, plant type, head, dam height, reservoir depth, area, volume, river name, plant and dam location | CSV `GloHydroRes_vs1.csv` | not seen (UNVERIFIED) | 2025 | V-doc | plant-to-reservoir pairs and head |
| Global Energy Observatory | GEO (archived) | https://raw.githubusercontent.com/pypsa-meets-earth/ppm-data-backup/main/global_energy_observatory_power_plants.csv | global, old | plant records | CSV backup on GitHub | UNVERIFIED | about 2018 | V-probe (file reachable) | low priority |
| OpenStreetMap power data (Open Infrastructure Map) | OSM contributors; openinframap.org renders it | https://openinframap.org ; data via OSM or Overture | global | `power=plant`, `power=generator`, `plant:source`, `plant:method` (`run-of-the-river`, `water-storage`, `water-pumped-storage`), `plant:output:electricity`, operator, `ref:mastr` (DE) | OSM extracts, Overture GeoParquet | ODbL 1.0, "© OpenStreetMap contributors" | continuous | V-probe (Overture) | positions and plant method; completeness varies |

### 4.3 OSM through Overture: counts per pilot country (V-probe)

Overture `2026-10-21.0`, `base/infrastructure` and `base/water`, read with row-group pruning on the bounding box.
The first number counts every row group that touches the country's bounding box, so it includes border areas (an
upper bound: the DE box takes in parts of nine neighbours, the CZ box parts of four). The number in brackets counts
only row groups lying wholly inside a smaller inner box (a lower bound). NZ needs no bracket. Only the `class`,
`subtype` and `source_tags` columns were read (DE: `class`/`subtype` only).

| feature (Overture class / OSM tag) | NZ | AU | DE | CZ |
|---|---|---|---|---|
| `water/dam` (`waterway=dam`) | 469 | 4,426 (2,668) | 5,950 (2,645) | 2,169 (1,191) |
| `water/weir` (`waterway=weir`) | 496 | 1,587 (943) | 33,702 (17,151) | 11,122 (6,439) |
| `power/plant`, all sources | 113 | 1,028 (562) | 14,072 (9,629) | 3,250 (1,026) |
| `power/plant` with `plant:source=hydro` | 36 | 101 | not read | 446 (box) |
| `power/generator` with `generator:source=hydro` | 163 | not read | not read | not read |
| dams with `height` | 9 (1.9 %) | 35 (0.8 %) | not read | 229 (10.6 %) |
| weirs with `height` | 4 | 17 | not read | 118 (1.1 %) |
| `waterway=fish_pass` | < 5 | 8 | 1,847 | 399 |
| waterfalls (`base/water`) | 2,356 | 3,346 | 4,223 | 1,043 |

### 4.4 Other registers for comparison (V-probe)

| | NZ | AU | DE | CZ |
|---|---|---|---|---|
| AMBER atlas records | — | — | 178,996 (19,236 weirs, 4,250 dams, 76,895 ramps/bed sills, 72,795 culverts); heights on 8,308 | 5,482 (1,934 weirs, 2,210 dams, 1,331 other); heights on 64 |
| JRC hydro plants | — | — | 898 | 15 |
| WRI GPPD hydro plants | 24 | 73 | 112 | 8 |

Read: OSM has twice as many weirs as AMBER in Czechia, but AMBER has more than OSM in Germany, where it pools the
Länder inventories (see the Germany file). No single global register comes near the thousands of small plants in
Germany and Czechia; that needs the national register.

### 4.5 Release calendars

No global or European release calendar exists that this session found (American Whitewater's release calendar
covers the USA only; UNVERIFIED for its API terms). What was found:

| source | country | form | status |
|---|---|---|---|
| Whitewater NZ events, `https://whitewater.nz/wp-json/tribe/events/v1/events?search=release&start_date=...&end_date=...` | NZ | **JSON API** (WordPress *The Events Calendar*), no key: 25 release events 2024-2026 with date, time, time zone and the flow in the title ("Tongariro Poutū release – 30 cumecs", "Whakapapa release – natural flow release if flows are over 16 cumecs", Waikaretaheke weekends, Wairoa season dates, Waipori) | **V-probe** |
| Hydro Tasmania upcoming releases, https://www.hydro.com.au/water/water-releases/upcoming-releases | AU (Tasmania) | HTML calendar: Mersey below Rowallan, Forth, King, Cataract Gorge, Woodwards Canal; releases "voluntarily" met and cancellable; 2026 without Mersey and Forth | V-s (search result, known-runs axis) |
| operators' and agencies' notices (Snowy, Tully, Mitta Mitta, Thomson; Oker, Wupper, Rur; Lipno, Moravice, Kamenice, Mohelno) | AU, DE, CZ | HTML or PDF, per operator | UNVERIFIED |

A release-event record needs: river and section (put-in and take-out positions or the reaches), operator, date,
start and end time with time zone, flow (m³/s; ML/d in Australia), purpose (recreation, environment, irrigation,
maintenance), the source URL and the date it was captured, and a confidence (scheduled, conditional on natural flow
as on the Whakapapa, cancelled). Gauges below the dam (flow axis) confirm what was released.

---

## 5. Pilot countries (summary; details in the country files)

| | Australia | Germany | Czechia |
|---|---|---|---|
| file | [australia](countries/australia/07-barriers-hydro.md) | [germany](countries/germany/07-barriers-hydro.md) | [czechia](countries/czechia/07-barriers-hydro.md) |
| shape of the problem | few, large schemes (Snowy Mountains, Hydro Tasmania, Kiewa, Tully-Barron); many water-supply and irrigation dams; about 1.7 M farm dams (UNVERIFIED) | about 7,000-8,000 hydro units, most < 1 MW, mostly diversion and at-weir plants on mill races (UNVERIFIED count); 179,000 barriers in AMBER | about 1,500 small hydro plants (UNVERIFIED); a dense network of weirs (OSM 6,400-11,100); a Vltava and Moravian dam cascade |
| plant register | AEMO registration lists, GA power-station layer (UNVERIFIED); GPPD 73 hydro | **MaStR** (BNetzA): every unit, DL-DE-BY-2.0, daily XML; `artDesZuflusses` = Flusskraftwerk / Restwasserkraftwerk / **Ausleitungskraftwerk**; no coordinates < 30 kW (V-doc) | ERÚ licence register (production licences with sites and capacity; UNVERIFIED format); OSM 446 hydro plants (box) |
| barriers | GA national surface hydrology points (dam walls, weirs; UNVERIFIED), ANCOLD register, state fish-barrier layers | AMBER (pools the Länder inventories; types inconsistent; Saarland missing), Länder WRRL Querbauwerke layers (UNVERIFIED) | VÚV TGM transverse barriers (HEIS, DIBAVOD; UNVERIFIED), ČÚZK ZABAGED weirs/dams (UNVERIFIED), AMBER 5,482 |
| releases | Hydro Tasmania upcoming-releases calendar (Mersey, Forth, King, Cataract Gorge; V-s via the known-runs axis); Tully (CleanCo), Mitta Mitta (GMW), Snowy River environmental flows (UNVERIFIED) | Oker, Bode, Wupper, Weißeritz and others reported (all UNVERIFIED); WFD Mindestwasser in permits | Povodí "vypouštění" calendars for vodáci: Vltava below Lipno (Čertova stěna), Kamenice, Divoká Orlice, Moravice, Jihlava below Mohelno, Svratka below Vír (all UNVERIFIED) |
| verdict for this axis | feasible with a hand-built config for about 10 schemes (like NZ) plus OSM; the main risk is Tasmania, where the classic runs sit in hydro catchments | **decides feasibility.** Only an automatic method with MaStR + OSM + AMBER works; expect many bypass reaches (Restwasserstrecken) that are runnable at high flows | automatic method with ERÚ + OSM + VÚV barriers; release calendars are rich; the Lipno bypass is the archetype "diverted + release run" |

---

## 6. Gotchas and traps

| # | trap | detail and fix |
|---|---|---|
| G1 | **OSM roles are missing.** | OSM says dam or weir, not intake. Infer the role from plant pairing (section 3.2) and keep `approx`-style confidence. |
| G2 | **Heights are missing.** | OSM: 1-11 % of dams carry `height`; AMBER Germany 4.6 %, Czechia 1.2 %, Switzerland 0.2 % (V-probe). Use the DEM step across the structure (cross-axis: terrain) where height matters. |
| G3 | **Barrier types differ between sources.** | In AMBER, Sachsen-Anhalt has 2,027 "dams" and 53 weirs, Bayern 4,871 weirs and no dams, Baden-Württemberg no dams; an Austrian "DAM" can be 0.25 m high (V-probe). Use height classes and context, not the label. |
| G4 | **Duplicates across source databases.** | AMBER pools national and basin databases: the same Thaya structure appears as `AMBER_AUSTRIA_Stream_barriers` and `AMBER_Danube_ICPDR` (ramber example). Deduplicate within 25-50 m on the same river. |
| G5 | **The country field is unreliable at borders.** | An `AMBER_GERMANY_SACHSEN` record on the Pöhlbach (border stream) is labelled Czech Republic. Clip by geometry, not by field. |
| G6 | **Small plants have no coordinates (Germany).** | MaStR withholds exact coordinates, street and parcel for units < 30 kW: postcode or municipality only (V-doc). Their bypasses can only come from OSM or AMBER weirs with a nearby mill race. |
| G7 | **The powerhouse is not the intake.** | All plant registers give the powerhouse (or a site address). The bypassed reach runs from the intake, up to tens of kilometres upstream. |
| G8 | **Tunnels and inter-basin transfers are invisible.** | The Tongariro Western Diversion, the Snowy Mountains Scheme, the Lipno tailrace tunnel: the dewatered river shows no plant. Use the flow-need test (section 3.2, step 3.5) and a hand list. |
| G9 | **Bypass reaches are often runnable.** | In Germany and the Alps many whitewater runs are Restwasserstrecken that run when the intake spills or on releases. Label them (`diverted`, with "runs above the design flow" when known); do not delete known runs. |
| G10 | **Release runs are in the labels.** | NZ: 13 `dam_release` sections. A model trained on them learns terrain that is runnable only on release days. Cross-axis: known runs and model transfer should tag them. |
| G11 | **Regulated gauges.** | Flow statistics from gauges below dams already include regulation; model flows (GloFAS, regional regressions) usually do not include diversions. Do not apply the hydro share twice (cross-axis: flow). |
| G12 | **Shares by area, not flow.** | Intakes spill in floods (Mangakarengorengo: 103 days a year). The class describes normal flows, which is what decides runnability; the flood statistic stays overstated. |
| G13 | **Canals in the network.** | Headrace and tailrace canals can capture the routed flow in a DEM, giving the river's catchment to the canal (NZ: McLaren outflow named "Ruahihi Canal" in REC2). Burn or exclude canals in the hydrography step (cross-axis: hydrography). |
| G14 | **Weir pools look like lakes.** | Navigable rivers with weir chains (Main, Neckar, Elbe, Vltava) are a string of flat reaches. The flatness rule marks them `reservoir`, which is right for runs; do not count them as natural lakes. |
| G15 | **Overture drops some OSM tags.** | `waterway=pressurised` is absent from `base/water` in all four boxes; `man_made=pipeline` with `usage=penstock` is present in `base/infrastructure` (V-probe). Use an OSM extract when needed. |
| G16 | **ODbL share-alike.** | A per-reach hydro table derived mainly from OSM is a derivative database. Publishing it (e.g. `<region>_hydro.json`) obliges offering it under the ODbL. NZ's classes come from a cited config with OSM positions; an OSM-generated config abroad is a clearer case. |
| G17 | **Licence conflicts.** | AMBER: CC BY 4.0 (paper) vs copyright (EEA catalogue) vs not specified (IGB copy). GEM: CC BY 4.0 behind a form. MaStR: DL-DE-BY-2.0 requires attribution to the Bundesnetzagentur. Record each in `credits.js`. |
| G18 | **Removed and new structures.** | Dam removals (many in Europe since 2020) and new plants make old inventories wrong. Prefer sources with status and dates; check top candidates on recent imagery. |
| G19 | **National grids.** | Czech data often come in S-JTSK/Křovák (EPSG:5514, negative coordinates, axis order traps); German Länder in ETRS89/UTM 32 or 33 or Gauss-Krüger; Australia in GDA2020 MGA zones. Reproject explicitly. |
| G20 | **Scripts refused.** | NZ fast-track site (Cloudflare challenge); many operator dashboards are HTML only. Plan for manual capture with dated snapshots. |
| G21 | **Lake control gates that seldom act.** | The Kawarau gates (mining-era, "very seldom used") were wrongly modelled as a 0.3 take until the EA report. Check whether a structure operates before calling the river regulated. |
| G22 | **Thresholds flip classes.** | 0.5 diverted share: a reach at 0.49 is "natural" (Wairoa below McLaren before the snap fix). Show `hydro_share` and use `hydro_risk` near the threshold. |

---

## 7. Open questions for the project owner

| # | question | why it matters | default if no answer |
|---|---|---|---|
| Q1 | Allow the hosts listed under "How far this was verified" (at least `www.marktstammdatenregister.de`, `amber.international`, `www.globaldamwatch.org`/figshare, `www.eea.europa.eu`, `globalenergymonitor.org`, `www.eru.gov.cz`, the Povodí sites, `heis.vuv.cz`, `services.ga.gov.au`, `www.ancold.org.au`) and a new search budget for a verification pass? | most pilot-country rows are UNVERIFIED | keep the marks; verify one country at a time when it is built |
| Q2 | Is a published per-reach class derived from OSM under ODbL acceptable (share-alike on the hydro JSON)? | G16 | publish the class files under ODbL, with "© OpenStreetMap contributors" |
| Q3 | Ask AMBER for written licence terms before using the atlas on the site? (contact needed: the owner, not an agent) | G17 | use AMBER only internally for validation until confirmed |
| Q4 | For Germany and Czechia, should `diverted` reaches be excluded from new leads, as in NZ, or only labelled, since many bypass reaches are known runs at high flows? | G9 | label only; exclude `reservoir`; keep `diverted` out of "New leads" only where evidence a or b and no known run |
| Q5 | Add a `hydro_risk` flag (between a weir and a plant, or below a high dam, with no confirmed class) to the web contract? | section 3.2 step 4; `web/README.md:177-190` is owned by core | add it to the audit CSV first, web later |
| Q6 | Model release runs as a separate run status ("release run") with dates, or only as a note? | L9, G10; needs a release-event table | note plus source link |
| Q7 | Accept GEM's download form (name and e-mail, the owner's decision) for the ≥ 75 MW plant list? | registration | skip; use GPPD, JRC and national registers |
| Q8 | Validate the automatic method on NZ first (switch off the hand config, score against it) before any pilot country? | section 3.2 step 5 | yes |
| Q9 | Should weirs become a feature or a run penalty (portages per km, towback hazard), beyond hydro? | Europe: one weir per 1-2 km on many rivers | barrier count per run in the audit CSV only |
| Q10 | Include non-hydro abstraction (irrigation, water supply) in `diverted`, or a separate class? | Australian lowlands; German and Czech drinking-water reservoirs | same classes, scheme operator names the purpose |

---

## 8. Sources

Accessed 2026-11-29 unless stated. "Not reachable" means the container's network policy refused the host; the entry
was seen in a web-search excerpt or comes from prior knowledge, as marked.

**Read directly (V-probe):**

- Overture Maps Foundation, release `2026-10-21.0`, `s3://overturemaps-us-west-2/release/2026-10-21.0/theme=base/type=infrastructure` and `type=water` (anonymous S3; footers and `class`, `subtype`, `source_tags` columns). ODbL, © OpenStreetMap contributors.
- AMBER export used by `ramber`: https://storage.googleapis.com/amber-exports/1751967734649-amber-project-data.zip (27,325,979 bytes, last modified 2025-07-08); `ramber` package: https://github.com/AnthonyBasooma/ramber (README, `R/utils.R`).
- JRC hydro-power database: https://raw.githubusercontent.com/energy-modelling-toolkit/hydro-power-database/master/data/jrc-hydro-power-plant-database.csv
- WRI Global Power Plant Database v1.3.0: https://raw.githubusercontent.com/wri/global-power-plant-database/master/output_database/global_power_plant_database.csv
- PyPSA powerplantmatching source configuration (current GEM, MaStR, JRC file names): https://raw.githubusercontent.com/PyPSA/powerplantmatching/master/powerplantmatching/package_data/config.yaml
- open-MaStR documentation (licence, < 30 kW location restriction, bulk XML, hydro tables): https://raw.githubusercontent.com/OpenEnergyPlatform/open-MaStR/production/docs/dataset.md, `.../docs/advanced.md`, `.../README.rst`
- MaStR LinkML schema from the official XSD: https://raw.githubusercontent.com/OpenEnergyPlatform/mastr-docs/main/linkml/mastr.yml (`EinheitWasser`, `ArtDerWasserkraftanlage`, `Zuflussart`)
- Earth Engine community catalogue entries (GDW, GROD, GOODD, GDAT, GPPD): https://raw.githubusercontent.com/samapriya/awesome-gee-community-datasets/master/docs/projects/gdw.md (and `grod.md`, `goodd.md`, `gdat.md`, `pwplants.md`)
- Digital Earth Australia public bucket listing: `s3://dea-public-data/projects/WaterBodies/` (`water_bodies.geojson`, 640 MB, 2020-11-05; not downloaded)
- Whitewater NZ events API: https://whitewater.nz/wp-json/tribe/events/v1/events?search=release&per_page=50&start_date=2024-01-01&end_date=2027-12-31
- Hydro Tasmania upcoming releases (V-s through the known-runs axis, `countries/australia/03-known-runs.md`): https://www.hydro.com.au/water/water-releases/upcoming-releases

**Seen in web-search excerpts (V-doc; hosts not reachable):**

- Lehner et al. 2024, The Global Dam Watch database…, Sci. Data 11:1069: https://pmc.ncbi.nlm.nih.gov/articles/PMC11461629 ; dataset https://figshare.com/articles/dataset/Global_Dam_Watch_database_version_1_0/25988293 ; technical documentation https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GDW/GDW_TechDoc_v1_delta.pdf
- Yang et al. 2022, Mapping flow-obstructing structures on global rivers (GROD): https://zenodo.org/record/5793918 ; Swansea press release https://www.swansea.ac.uk/press-office/news-events/news/2022/01/swansea-university-academics-support-nasa-mission-with-mapping-of-dams-across-rivers.php
- Belletti et al. 2020, More than one million barriers fragment Europe's rivers, Nature 588:436-441: https://www.nature.com/articles/s41586-020-3005-2 ; EEA catalogue entry https://www.eea.europa.eu/data-and-maps/data/external/the-amber-barrier-atlas ; IGB snapped copy https://geo.igb-berlin.de/layers/geonode:amber_atlas_snapped
- Global Energy Monitor, Global Hydropower Tracker: https://globalenergymonitor.org/projects/global-hydropower-tracker/download-data/ ; methodology https://www.gem.wiki/Global_Hydropower_Tracker_Methodology
- Shah et al. 2025, GloHydroRes, Sci. Data 12:646: https://zenodo.org/records/14526360
- WRI Global Power Plant Database: https://datasets.wri.org/dataset/globalpowerplantdatabase ; https://github.com/wri/global-power-plant-database

**NZ baseline (repository):** `docs/hydro.md`, `config/hydro.toml`, `src/river_finder/hydro.py`,
`src/river_finder/external.py`, `src/river_finder/ml.py`, `src/river_finder/webdata.py`,
`src/river_finder/web/core/credits.js`, `src/river_finder/web/pages/top/top.js`,
`src/river_finder/web/pages/map/60-detail.js`, `docs/data-sources.md`, `docs/audits/v3-top-runs-2026-11-18.md`,
`labels/guide_research.json`, `.beads/issues.jsonl` (rf-8x2, rf-6u2, rf-73f), `data/nz1m/hydro_summary.json`,
`data/nz/hydro_summary.json`.

**UNVERIFIED (prior knowledge; not reachable or not searched):** GRanD (https://www.globaldamwatch.org), GeoDAR,
FHReD, ICOLD WRD (https://www.icold-cigb.org), HydroLAKES (https://www.hydrosheds.org), ECRINS, WISE WFD
(https://www.eea.europa.eu), Dam Removal Europe (https://damremoval.eu), RESTOR Hydro, Open Infrastructure Map
(https://openinframap.org), OSM wiki pages for `waterway=pressurised`, `usage=headrace`, `plant:method`
(https://wiki.openstreetmap.org). Pilot-country sources: see each country file.

### Cross-axis dependencies

| axis | dependency |
|---|---|
| hydrography | named river network for snapping; canals removed or flagged in routing (G13); lakes as nodes |
| flow and floods | natural vs regulated flow statistics (G11); mean flow for takes and degree of regulation |
| known runs | `dam_release` and residual-flow tags (L9, G10); release dates |
| access and law | release-day access; German and Czech navigation rules on bypass reaches and near weirs |
| imagery | checking dry bypass reaches and new or removed structures (G18) |
| model transfer | hydro classes are not features; labels on release runs |
| terrain | dam and weir heights from the DEM step (G2) |
