# Czechia: dams, weirs and hydro schemes (axis 07)

Standalone notes for Czechia on this axis: which sources to use for small hydro plants (MVE, *malé vodní
elektrárny*), weirs (*jezy*), dams and reservoirs (*vodní nádrže*, *přehrady*), residual flows (MZP, *minimální
zůstatkový průtok*) and releases (*vypouštění*), what each holds, its terms, the gaps and the traps. Researched
2026-11-29. NZ reference: [`../new-zealand/07-barriers-hydro.md`](../new-zealand/07-barriers-hydro.md); the
cross-country playbook, with the automatic classification method (section 3.2), is
[`../../07-barriers-hydro.md`](../../07-barriers-hydro.md).

**How far this was verified.** No Czech host could be reached from this session (network policy), and the shared
web-search budget ran out before any Czech search. Marks:

- **V-probe**: read from the data itself today: the AMBER atlas export (2025-07-08), Overture Maps `2026-10-21.0`
  (OSM), the JRC hydro-power database and WRI GPPD (GitHub).
- **UNVERIFIED**: prior knowledge; check before use. Cross-axis facts carry the mark of the file they come from.

## 1. Shape of the problem

| feature | Czechia | consequence |
|---|---|---|
| hydro plants | about 1,500 small plants (MVE, mostly < 1 MW, many on mill races, *náhony*) plus the large ČEZ plants of the Vltava cascade (Lipno, Orlík, Kamýk, Slapy, Štěchovice, Vrané), Dalešice-Mohelno and Dlouhé Stráně (pumped storage) (UNVERIFIED counts and list). JRC lists only 15 Czech plants ≥ 3 MW (10 reservoir, 3 pumped storage, 2 run-of-river); GPPD 8 (source ČEZ) (V-probe) | as Germany: the national register plus OSM; the global lists miss almost all MVE |
| OSM (V-probe, CZ box 12.0-18.9 E, 48.5-51.1 N, which takes in parts of Saxony, Bavaria, Austria, Poland and Slovakia; inner box in brackets) | 11,122 weirs (6,439), 2,169 dams (1,191), 3,250 power plants (1,026), **446 hydro plants** in the box (273 `run-of-the-river`, 37 `water-storage`, 10 pumped, 125 untyped; 93 plants in the box carry `ref:mastr`, i.e. are German); `height` on 229 dams (10.6 %) and 118 weirs (1.1 %); 136 canals `usage=headrace` (+10 ditches, +23 streams), 79 `tailrace` (+10 streams), 81 `spillway`; 399 fish passes; 1,043 waterfalls; 8,017 reservoirs and 10,907 basins in `base/water` | OSM is rich in weirs and has the best headrace tagging rate of the pilots |
| AMBER (V-probe) | **5,482** records, 5,376 from `AMBER_CZ_CrossBarriers`: 1,934 weirs, 2,210 dams, 1,331 other, 7 ramps; heights on 64 (1.2 %) | AMBER has about half of OSM's weirs: use the national inventory or OSM, not AMBER |
| fishponds | about 24,000 *rybníky*, many on streams with dams and outlets (axis 02, UNVERIFIED) | small dams on headwaters; the lowland and South Bohemian pond regions are not whitewater |
| release runs | much Czech whitewater runs on releases (Vltava below Lipno at Čertova stěna, Moravice, Kamenice, Jihlava below Mohelno; axes 01 and 03, UNVERIFIED) | `diverted` plus release: the archetype |

## 2. Recommended sources and why

| need | recommended source | why | fallback |
|---|---|---|---|
| hydro plants | **ERÚ** (Energy Regulatory Office) register of electricity-generation licences, with the sites (*provozovny*) and installed capacity by source (UNVERIFIED format: list or open data) | the legal register of every licensed generator | OSM (446 hydro plants in the box, many with `plant:method`); ČEZ plant list for the large ones |
| weirs and dams | **VÚV TGM** transverse-barrier inventory (*příčné překážky* / migration barriers, in HEIS VÚV and DIBAVOD) and **ČÚZK ZABAGED** (weirs, dams, locks as map objects) (both UNVERIFIED) | national, maintained, heights and passability in the VÚV inventory | OSM `waterway=weir/dam` (11,122 / 2,169 in the box); AMBER (5,482) |
| reservoirs and outflows | the five **Povodí** state enterprises (Labe, Vltava, Ohře, Odra, Morava): reservoir list, operating rules (*manipulační řády*), live outflows on their water-management dispatch pages (*vodohospodářský dispečink*) (UNVERIFIED) | they run nearly all large reservoirs and many weirs on significant rivers | DIBAVOD reservoir layer; OSM `water=reservoir` |
| a prior per water body | **WFD pressure reporting** (WISE, EEA): hydropower barrier and hydrological-alteration pressures per water body; HMWB designation (UNVERIFIED codes) | complete and consistent; Czech water bodies carry `CZ...` codes (axis 02) | none |
| weir runnability for boats | **raft.cz** river logs (*kilometráž*: each weir *sjízdný* / *nesjízdný*, runnable or not) (axis 03, UNVERIFIED, permission needed) | the only boat-passage source; paddlers' knowledge | OSM `canoe=*` tags (rare) |
| releases | **Povodí release notices for paddlers** and the Czech Canoe Union (ČSK) event calendar (axes 03, UNVERIFIED) | the release runs are central to Czech whitewater | gauges below the dams (ČHMÚ, Povodí; axis 04) |

## 3. Dataset table

| dataset | provider | URL | coverage | attributes | access | licence and attribution | dates | status |
|---|---|---|---|---|---|---|---|---|
| Licences for electricity generation (*licence na výrobu elektřiny*), with sites | Energetický regulační úřad (ERÚ) | https://www.eru.gov.cz | all licensed generators (small hydro included; very small units may be exempt) | holder, licence number, site address or cadastral area, installed capacity by source type (hydro) | list / open data (UNVERIFIED); coordinates probably absent | Czech open data are usually CC BY 4.0 (UNVERIFIED for ERÚ) | continuous | UNVERIFIED |
| Supported renewable sources | OTE, a.s. (market operator) | https://www.ote-cr.cz | plants receiving support | not public per plant (UNVERIFIED) | — | — | — | UNVERIFIED |
| Transverse barriers / migration permeability | VÚV TGM (T. G. Masaryk Water Research Institute), for MŽP | https://heis.vuv.cz ; https://www.dibavod.cz | significant and many minor watercourses | type (weir, step, ramp, dam), height, fish passability, fish pass, river km, watercourse id (IDVT) | HEIS map; DIBAVOD download (shapefile) | free with attribution to VÚV TGM (UNVERIFIED) | updated with the WFD cycles | UNVERIFIED; AMBER's `AMBER_CZ_CrossBarriers` (5,376 records) is probably an older copy |
| ZABAGED (base geographic data), water structures | ČÚZK | https://geoportal.cuzk.gov.cz | Czechia, 1:10,000 | weir (*jez*), dam (*hráz*), lock, reservoir and pond polygons (UNVERIFIED object list) | WFS / download | ČÚZK open data since 2023, CC BY 4.0 (UNVERIFIED) | continuous | UNVERIFIED |
| DIBAVOD reservoirs and ponds | VÚV TGM | https://www.dibavod.cz | Czechia | polygons, names, ids (axis 02) | shapefile | as above | — | UNVERIFIED (axis 02) |
| Reservoirs, weirs, operating rules, live data | Povodí Labe, Povodí Vltavy, Povodí Ohře, Povodí Odry, Povodí Moravy (state enterprises) | https://www.pla.cz · https://www.pvl.cz · https://www.poh.cz · https://www.pod.cz · https://www.pmo.cz | their basins | reservoir levels, inflow and outflow (*přítok*, *odtok*), weir lists, *manipulační řády*, release notices | HTML dashboards; some open data | terms per enterprise (operational data, "unverified"; UNVERIFIED) | live | UNVERIFIED |
| Large hydro plants | ČEZ (Vltava cascade, Dalešice-Mohelno, Dlouhé Stráně, others) | https://www.cez.cz | ČEZ plants | capacity, location, scheme | HTML | copyright (facts) | — | UNVERIFIED |
| WFD water-body pressures (WISE) | EEA, from the Czech 2022 RBMP reporting (MŽP, MZe, VÚV TGM) | https://www.eea.europa.eu/en/datahub (UNVERIFIED path) | all river water bodies | significant pressures, HMWB, status | Access/CSV + GIS | EEA reuse, CC BY 4.0 (UNVERIFIED) | reported 2022 (axis 02 saw a public v1.9 of Sept 2025 for the water bodies) | UNVERIFIED |
| AMBER atlas (Czech records) | AMBER consortium | https://storage.googleapis.com/amber-exports/1751967734649-amber-project-data.zip | 5,482 records | `LabelAtlas`, `Height`, `RiverName`, `DBName`, position | CSV in a zip | CC BY 4.0 per the paper; "copyright" per the EEA catalogue (conflict) | export 2025-07-08 | V-probe |
| JRC hydro-power database | JRC | https://github.com/energy-modelling-toolkit/hydro-power-database | 15 Czech plants ≥ 3 MW | capacity, type, position, dam height (14 of 15) | CSV | CC BY 4.0 | 2019-2021 | V-probe |
| WRI GPPD v1.3.0 | WRI | https://github.com/wri/global-power-plant-database | 8 Czech hydro plants (1.5 MW and up; source ČEZ) | capacity, position | CSV | CC BY 4.0 | 2021 | V-probe |
| OpenStreetMap via Overture | OSM contributors | `s3://overturemaps-us-west-2/release/2026-10-21.0/` | CZ box | see section 1; water lines carry `dibavod:id` (axis 02) | GeoParquet | ODbL 1.0 | 2026-10-21 | V-probe |
| raft.cz river logs | raft.cz | https://www.raft.cz | most paddling rivers | weirs runnable or not, put-ins, difficulty, levels | HTML | terms not checked; permission needed (axis 03) | active | UNVERIFIED |

## 4. Scheduled release sources

All UNVERIFIED. The first two are named by the known-runs and terrain axes; the rest are candidates to check.

| river (run) | dam / operator | what is reported |
|---|---|---|
| Vltava below Lipno (Čertova stěna, Vyšší Brod) | Lipno I and II, Povodí Vltavy / ČEZ | the reach is "left short of water by the Lipno power scheme and run on releases" (axis 03): Lipno I's station returns its water by a tailrace tunnel to the Lipno II pond at Vyšší Brod, so the river between is bypassed; releases on set days for paddlers and slalom events |
| Moravice below Slezská Harta / Kružberk | Povodí Odry | release events (axis 03) |
| Kamenice (Jizerské hory) below Josefův Důl | Povodí Labe | spring release events (candidate) |
| Divoká Orlice below Pastviny | Povodí Labe | release events (candidate) |
| Labe below Labská (Špindlerův Mlýn) | Povodí Labe | possibly (axis 03) |
| Jihlava below Mohelno | ČEZ (Dalešice-Mohelno), Povodí Moravy | releases for the Mohelno slalom course and paddlers (candidate) |
| Svratka below Vír | Povodí Moravy | release events (candidate) |
| Desná, Ostravice, Bílá Opava | various | natural or partly regulated (candidates; axis 03 lists them among whitewater rivers) |

Where to find the dates: each Povodí's news and "for paddlers" pages, the ČSK (Czech Canoe Union) calendar, raft.cz
news (UNVERIFIED). No machine-readable calendar is known. Gauges below the dams (axis 04) show what was released.

## 5. Residual flow (MZP) and the law

| item | content | status |
|---|---|---|
| Water Act 254/2001 Sb. | § 36: the water authority sets a *minimální zůstatkový průtok* in the permit for a take or a hydro plant | UNVERIFIED (not read today) |
| method | Ministry of the Environment guideline (1998) setting MZP from flow quantiles (Q330, Q355 and similar) by flow class; a newer government regulation discussed (UNVERIFIED) | UNVERIFIED |
| abstraction records | takes above a size threshold are reported to the Povodí and kept in the water-balance records (UNVERIFIED) | UNVERIFIED |

As in Germany, a bypassed reach below an MVE carries the residual flow most of the time and natural flow minus the
design flow when the river is high. Label it; do not drop known runs.

## 6. Gaps and fallbacks

| gap | effect | fallback |
|---|---|---|
| ERÚ sites without coordinates (probably) | plants must be placed from addresses or OSM | geocode the cadastral area, then match to OSM hydro plants and weirs within 2 km |
| no intake positions | bypass start uncertain | OSM headrace canals (136 in the box) and the first weir upstream (playbook 3.2) |
| MZP and design flow not open in bulk | `take` unknown | binary flag |
| AMBER CZ incomplete | weir counts too low | VÚV TGM inventory, ZABAGED or OSM |
| release calendars | manual | Povodí notices, ČSK, raft.cz, gauges |
| border rivers (Ohře and Svatava from Germany, Lužnice and Malše from Austria, Odra and Olše with Poland) | foreign plants upstream | MaStR (Germany file), Austrian sources, OSM |

## 7. Gotchas

1. **S-JTSK (Křovák)**: EPSG:5514 with negative coordinates, older EPSG:2065 with south-west axes; a wrong axis order
   mirrors the country (axis 02). Heights in Bpv.
2. **The Vltava cascade is impounded** from Lipno to Vrané: a chain of reservoirs, not runs; Orlík and Slapy are long
   lakes.
3. **Fishponds everywhere** (about 24,000): many small dams on streams; mostly outside whitewater country.
4. **Mill races** (*náhony*) beside most weirs: a mapped canal can capture routed flow (playbook G13) and marks a
   probable bypass reach.
5. **A *nesjízdný jez* is a portage, not a terrain negative** (axis 03): do not use it as a `not_runnable` label.
6. **Artificial courses** (Praha-Troja, České Vrbné, Roudnice nad Labem; axis 03) are fed by canals: exclude them.
7. **OSM boxes include Germany**: 93 of the box's plants carry `ref:mastr`; clip by the national border, not by a box
   (and AMBER's country field fails at borders: playbook G5).
8. **AMBER labels**: 2,210 "dams" vs 1,934 weirs in Czechia: the label follows the Czech source's categories, not
   height.
9. **Release runs are the classics**: excluding `diverted` would remove Čertova stěna. Label `diverted` +
   `dam_release`.
10. **Operational data** on Povodí dashboards are provisional; do not train on them without the ČHMÚ checked series
    (axis 04).

## 8. Open questions for the owner

| # | question |
|---|---|
| 1 | Allow the hosts for a verification pass: `www.eru.gov.cz`, `www.ote-cr.cz`, `data.gov.cz`, `www.pla.cz`, `www.pvl.cz`, `www.poh.cz`, `www.pod.cz`, `www.pmo.cz`, `heis.vuv.cz`, `www.dibavod.cz`, `www.vuv.cz`, `geoportal.cuzk.gov.cz`, `ags.cuzk.gov.cz`, `www.chmi.cz`, `opendata.chmi.cz`, `www.cez.cz`, `www.raft.cz`, `www.kanoe.cz`, `eagri.cz`, `www.mzp.cz`, `www.zakonyprolidi.cz`, `amber.international`, `www.eea.europa.eu`? |
| 2 | Ask raft.cz (owner contact) for permission to use weir runnability and release notes? (shared with axis 03) |
| 3 | Treat Čertova stěna and the other release runs as `diverted` + `dam_release` labels, or hold them out (playbook Q6)? |
| 4 | Is CZ a pilot together with Germany (axis 10 proposes a pooled DE + CZ model), so that one automatic method serves both? |

## 9. Sources

Accessed 2026-11-29.

- AMBER export: https://storage.googleapis.com/amber-exports/1751967734649-amber-project-data.zip (V-probe).
- Overture Maps `2026-10-21.0`, CZ box 12.0-18.9 E, 48.5-51.1 N (V-probe; ODbL).
- JRC hydro-power database: https://github.com/energy-modelling-toolkit/hydro-power-database (V-probe).
- WRI GPPD v1.3.0: https://github.com/wri/global-power-plant-database (V-probe).
- Cross-axis: [`02-hydrography.md`](02-hydrography.md) (DIBAVOD, ZABAGED, IDVT, S-JTSK, fishponds, OSM `dibavod:id`),
  [`03-known-runs.md`](03-known-runs.md) (raft.cz, release runs, weir runnability, artificial courses),
  [`01-terrain.md`](01-terrain.md) (reservoirs in the DTM, release-dependent runs), [`04-flow-floods.md`](04-flow-floods.md),
  [`10-model-transfer.md`](10-model-transfer.md).
- Global sources (GDW, GEM, GloHydroRes, WISE): the playbook [`../../07-barriers-hydro.md`](../../07-barriers-hydro.md), section 8.
- UNVERIFIED (not reachable, not searched): https://www.eru.gov.cz ; https://www.ote-cr.cz ; https://heis.vuv.cz ;
  https://www.dibavod.cz ; https://geoportal.cuzk.gov.cz ; https://www.pla.cz ; https://www.pvl.cz ;
  https://www.poh.cz ; https://www.pod.cz ; https://www.pmo.cz ; https://www.cez.cz ; https://www.raft.cz ;
  Act 254/2001 Sb. (https://www.zakonyprolidi.cz/cs/2001-254).
