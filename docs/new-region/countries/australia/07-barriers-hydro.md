# Australia: dams, weirs and hydro schemes (axis 07)

Standalone notes for Australia on this axis: which sources to use for hydro schemes, dams, weirs, reservoirs and
releases, what each holds, its terms, the gaps and the traps. Researched 2026-11-29. The NZ reference is
[`../new-zealand/07-barriers-hydro.md`](../new-zealand/07-barriers-hydro.md); the cross-country playbook, with the
automatic classification method (section 3.2), is [`../../07-barriers-hydro.md`](../../07-barriers-hydro.md).

**How far this was verified.** No Australian host could be reached from this session (network policy), and the
shared web-search budget ran out before any Australian search. Marks:

- **V-probe**: read from the data itself today: Overture Maps `2026-10-21.0` (OSM), WRI GPPD v1.3.0, and a listing of
  Digital Earth Australia's public S3 bucket.
- **V-s (axis 03)**: seen in a web-search result by the known-runs research ([`03-known-runs.md`](03-known-runs.md)),
  2026-11-29.
- **UNVERIFIED**: prior knowledge; check before use.

## 1. Shape of the problem

Australia looks like NZ, not like central Europe: a small number of large schemes, many big water-supply and
irrigation dams, few weirs in whitewater country, and a very large number of farm dams in farmland.

| feature | Australia (UNVERIFIED unless marked) | consequence |
|---|---|---|
| hydro schemes | Hydro Tasmania (about 30 stations, about 50 major dams; most of western and central Tasmania); Snowy Hydro (Snowy Mountains Scheme: about 16 major dams, 9 stations, about 145 km of tunnels and 80 km of aqueducts; Snowy 2.0 under construction); AGL Kiewa scheme and the hydro at Eildon and Dartmouth (Vic); Shoalhaven scheme (NSW); Kareeya on the Tully and Barron Gorge (Qld) | a hand-built config like NZ's is feasible: perhaps 10-15 schemes, but some with dozens of small intakes (Snowy aqueducts, Tasmanian canals) |
| storage dams | ANCOLD lists several hundred large dams; most whitewater rivers on the Great Dividing Range have a storage somewhere | `regulated` reaches below; release runs (Mitta Mitta, Thomson, Tully, Murray below Khancoban) |
| weirs | many on lowland rivers (town supply, irrigation, Murray locks and weirs); few in whitewater gorges | weir density matters little for runs, except as hazards |
| farm dams | about 1.7 million (Malerba et al. 2021), on-stream "gully dams" in farmland headwaters | small headwater creeks in farmland lose flow; whitewater is mostly in forested ranges, so a small effect |
| OSM (V-probe, AU box, Overture 2026-10-21.0) | 4,426 dams (2,668 in the inner box), 1,587 weirs (943), 1,028 power plants (562), 101 hydro plants (57 untyped, 28 `water-storage`, 11 `run-of-the-river`, 5 pumped); `height` on 35 dams and 17 weirs; 22 canals `usage=headrace`, 26 `tailrace`, 1,730 `irrigation`; about 60 pipelines `usage=penstock`; 8 fish passes; 3,346 waterfalls | positions for the big structures; roles and heights must come from elsewhere |
| WRI GPPD v1.3.0 (V-probe) | 73 hydro plants, 1.1 MW and up, all from AREMI (Australian Renewable Energy Mapping Infrastructure), 8,521 MW in total | a plant list with coordinates, frozen in 2021 |

## 2. Recommended sources and why

| need | recommended source | why | fallback |
|---|---|---|---|
| scheme layout (intakes, tunnels, tailraces) | **hand-built config per scheme** from Hydro Tasmania and Snowy Hydro scheme descriptions, state water-resource plans and environmental-flow documents (UNVERIFIED) | NZ showed that layout text exists but numbers and intake positions do not; few schemes, so hand work is bounded | OSM headrace/tailrace canals and penstocks (V-probe counts above) to place intakes |
| large dams with height, capacity, purpose | **ANCOLD Register of Large Dams in Australia** (UNVERIFIED access and licence) cross-checked with **GDW v1.0** (CC BY 4.0, V-doc in the playbook) | national technical list; GDW gives positions and reservoir polygons | state dam-safety lists; OSM dams |
| dam and weir positions | **OSM** (via Overture or an extract) and **GA Surface Hydrology Points (National)** (dam walls, weirs, waterfalls; UNVERIFIED feature list) | OSM is current; GA is national and official | state hydrography (Vicmap Hydro, NSW Hydrography, theLIST; axis 02) |
| hydro plants | **GPPD** (73 plants, V-probe) + **GA power-station layer / AEMO registration lists / OpenElectricity facility list** (UNVERIFIED) + OSM (101 hydro plants) | capacity and coordinates; AEMO for the NEM, Hydro Tasmania's list for Tasmania | GEM Global Hydropower Tracker for ≥ 75 MW (form) |
| reservoirs | OSM `water=reservoir` + GDW reservoir polygons; **DEA Waterbodies** for how often water is present (V-probe: on `s3://dea-public-data/projects/WaterBodies/`) | polygons rather than the DEM flatness rule | Geofabric waterbodies (axis 02) |
| regulated rivers | state definitions: NSW Water Sharing Plans for regulated rivers, Victorian declared water systems, Queensland supplemented schemes (UNVERIFIED) | an official "regulated" label per river or water source | below-dam walk from storage dams |
| releases | **Hydro Tasmania upcoming releases** (V-s, axis 03); operators and agencies for the mainland (UNVERIFIED) | release-only runs need dates | paddling clubs and state paddling bodies |

## 3. Dataset table

| dataset | provider | URL | coverage | attributes | access | licence and attribution | dates | status |
|---|---|---|---|---|---|---|---|---|
| Upcoming water releases | Hydro Tasmania | https://www.hydro.com.au/water/water-releases/upcoming-releases | Mersey (below Rowallan), Forth, King River, Cataract Gorge (South Esk), Woodwards Canal | dates, river | HTML calendar | facts; releases met "voluntarily", "when possible"; Hydro "reserves the right to cancel releases at any time" | 2026: Mersey and Forth off; King, Woodwards Canal, Cataract Gorge on (Tassie Whitewater Week); 2027 week eyed for 19-26 Jan | V-s (axis 03) |
| Mersey-Forth Water Management Review | Hydro Tasmania | https://www.hydro.com.au/sites/default/files/2026-02/mersey-forth-water-management-review-report.pdf | Mersey-Forth scheme | water releases for canoeing and rafting; scheme operation | PDF | copyright (facts usable) | Feb 2026 | V-s (axis 03) |
| Lake levels, river flows, scheme pages | Hydro Tasmania | https://www.hydro.com.au | Tasmania | storages, stations, schemes | HTML | terms unknown | — | UNVERIFIED |
| Snowy Mountains Scheme pages; Snowy 2.0 | Snowy Hydro | https://www.snowyhydro.com.au | NSW Snowy Mountains | dams, stations, tunnels, aqueducts; storage levels | HTML | copyright | — | UNVERIFIED |
| Snowy River increased (environmental) flows | NSW government water department (DCCEEW Water) | https://water.dpie.nsw.gov.au (UNVERIFIED path) | Snowy River below Jindabyne, Snowy montane rivers | annual release plan, daily release volumes | HTML/PDF | NSW CC BY 4.0 (UNVERIFIED) | yearly | UNVERIFIED |
| ANCOLD Register of Large Dams in Australia | Australian National Committee on Large Dams | https://www.ancold.org.au | Australia, large dams (several hundred) | name, river, state, owner, year, type, height, crest length, capacity, purpose; coordinates not known | spreadsheet download (UNVERIFIED whether free) | UNVERIFIED | UNVERIFIED | UNVERIFIED |
| Global Dam Watch v1.0 | GDW consortium | https://www.globaldamwatch.org | global incl. AU | `Dam_type`, `Dam_hgt_m`, `Main_use`, use flags, volume, reservoir polygons | figshare zips | CC BY 4.0 (V-doc) | 2024 | V-doc (AU counts not read) |
| Surface Hydrology Points (National) | Geoscience Australia | https://data.gov.au (search the title) | Australia | point features: dam walls, weirs, locks, waterfalls, rapids, springs (UNVERIFIED feature list) | download, web services | CC BY 4.0 or "Not Specified" (axis 02 saw "Not Specified" on the matching Lines listing) | about 2015 | UNVERIFIED |
| Major power stations (Digital Atlas of Australia) | Geoscience Australia | https://digital.atlas.gov.au (UNVERIFIED path) | Australia | station, fuel (hydro), capacity, operator, coordinates | web services | CC BY 4.0 (UNVERIFIED) | UNVERIFIED | UNVERIFIED |
| NEM registration and exemption list; generation information | AEMO | https://aemo.com.au | NEM states (not WA, NT) | unit, station, fuel, capacity; no coordinates (UNVERIFIED) | XLSX | AEMO copyright permissions (UNVERIFIED) | monthly | UNVERIFIED |
| OpenElectricity facility list | OpenElectricity (formerly OpenNEM) | https://openelectricity.org.au | NEM + WEM | facilities, fuel, capacity, coordinates | API | CC BY 4.0 (UNVERIFIED) | live | UNVERIFIED |
| WRI Global Power Plant Database v1.3.0 | WRI | https://github.com/wri/global-power-plant-database | 73 AU hydro plants ≥ 1.1 MW (source: AREMI) | capacity, coordinates, owner, commissioning year | CSV | CC BY 4.0 | June 2021, unmaintained | V-probe |
| OpenStreetMap via Overture | OSM contributors | `s3://overturemaps-us-west-2/release/2026-10-21.0/` | AU | see section 1 | GeoParquet | ODbL 1.0 | 2026-10-21 | V-probe |
| DEA Waterbodies | Geoscience Australia (Digital Earth Australia) | `s3://dea-public-data/projects/WaterBodies/` (`water_bodies.geojson`, 640 MB, 2020-11-05; also `timeseries/`) | Australia, water bodies seen by Landsat | polygon, wet-area time series | public S3 | CC BY 4.0 (UNVERIFIED) | 2020 polygons; series later | V-probe (listing only) |
| Farm dams of Australia | Malerba et al. 2021 (UNVERIFIED citation details) | UNVERIFIED | Australia, about 1.7 M farm dams | polygons/points | UNVERIFIED | UNVERIFIED | 2021 | UNVERIFIED |
| BoM water storage dashboard | Bureau of Meteorology | https://www.bom.gov.au/water/dashboards/ | public storages (several hundred) | storage level and volume, daily | web, CSV | CC BY 4.0 (UNVERIFIED) | daily | UNVERIFIED |
| State dam-safety registers | Dams Safety NSW (declared dams); Queensland referable dams; NRE Tas dam permits (Water Information System of Tasmania); Victoria (DEECA) | https://www.damsafety.nsw.gov.au ; https://nre.tas.gov.au (UNVERIFIED paths) | per state | name, owner, consequence category; Tasmania: all permitted dams incl. farm dams | lists, map layers | state licences (mostly CC BY 4.0 / 3.0 AU, UNVERIFIED) | — | UNVERIFIED |
| Fish-passage barriers and fishways | NSW DPI Fisheries; MDBA (Sea to Hume fishways); Victorian and Queensland fisheries | https://www.dpi.nsw.gov.au ; https://www.mdba.gov.au (UNVERIFIED paths) | lowland and coastal rivers mainly | barrier type, height, passability, fishway | layers | state licences (UNVERIFIED) | — | UNVERIFIED |
| Real-time flows, storage releases | WaterNSW (KISTERS, developer API with registration and key reported), Victoria WMIS, Queensland WMIP, NRE Tas | see axis 04 ([`04-flow-floods.md`](04-flow-floods.md)) | per state | gauges below dams show releases | APIs, portals | CC BY 4.0 per axis 04 | live | axis 04 marks |

## 4. Scheduled release sources

| river (run) | operator (UNVERIFIED unless marked) | pattern | source | status |
|---|---|---|---|---|
| Mersey below Rowallan (Upper Mersey whitewater course, grade 3), Forth | Hydro Tasmania | Tassie Whitewater Week in January-February; 2026 without Mersey and Forth | Hydro Tasmania upcoming releases | V-s (axis 03) |
| King River | Hydro Tasmania | release weekend(s) | same | V-s (axis 03) |
| Cataract Gorge, South Esk (grade 4-5) | Hydro Tasmania (Trevallyn) | release weekend(s) | same; paddle.org.au reports | V-s (axis 03) |
| Woodwards Canal | Hydro Tasmania | release weekend | same | V-s (axis 03) |
| Tully (commercial rafting) | Koombooloomba Dam / Kareeya station (CleanCo Queensland) | releases on most days in the rafting season (UNVERIFIED) | operator release schedule | UNVERIFIED |
| Barron (rafting) | Barron Gorge hydro (CleanCo Queensland); Tinaroo Falls Dam (Sunwater) | releases (UNVERIFIED) | operators | UNVERIFIED |
| Mitta Mitta below Dartmouth | Goulburn-Murray Water / MDBA | irrigation and environmental releases; past whitewater releases (UNVERIFIED) | GMW notices | UNVERIFIED |
| Murray below Khancoban, Tumut | Snowy Hydro; WaterNSW (Blowering) | high regulated flows in the irrigation season | operator and WaterNSW data | UNVERIFIED |
| Snowy River below Jindabyne | Snowy Hydro under the NSW environmental-flow plan | annual environmental flow plan with spring high-flow days | NSW water department | UNVERIFIED |
| Thomson below the Thomson Reservoir | Melbourne Water | releases | Melbourne Water notices | UNVERIFIED |
| King River below Lake William Hovell (Vic) | Goulburn-Murray Water | spill and releases | RACV kayak guide mentions it (V-s, axis 03) | partly V-s |

There is no machine-readable release calendar for Australia that this session found (NZ has the Whitewater NZ
events API). Plan for dated manual capture per release season, and use gauges below the dams (axis 04) to see what
happened.

## 5. Gaps and fallbacks

| gap | effect | fallback |
|---|---|---|
| intake positions for the Snowy aqueducts and Tasmanian canal intakes | many small diverted headwater creeks (as Tongariro's 22 unmodelled Eastern Diversion intakes) | OSM canals and pipelines; aqueduct lines from state hydrography (`CONSTRUCTION`/`USAGE` in Vicmap Hydro; axis 02); hand placement marked `approx` |
| intake rates and residual flows | partial takes unknown | `take = 1` at normal flows, flagged; environmental-flow documents for the Snowy montane rivers |
| a current national plant list with coordinates | GPPD frozen 2021 | OSM + Hydro Tasmania and Snowy station lists |
| ANCOLD access and licence | unknown | GDW + OSM + state lists |
| farm dams | headwater flow reduction not modelled | ignore for whitewater ranges; flag farmland headwaters if a candidate appears there |
| release calendars | manual | Hydro Tasmania page; operator notices; gauges |

## 6. Gotchas

1. **Tasmania is the hardest region.** The classic runs (Franklin, Collingwood, Picton are natural) sit next to
   heavily regulated rivers (Gordon, Pieman, King, Derwent, Mersey-Forth; axis 04). Build the Hydro Tasmania config
   first if Tasmania is the pilot (axis 01 suggests it).
2. **Inter-basin transfers** (Snowy → Murray and Murrumbidgee; Tasmanian schemes across catchments; axis 02): the
   dewatered rivers show no plant. Use the flow-need test (playbook 3.2, step 3.5) and a hand list.
3. **Regulated can mean more water.** Rivers below irrigation storages (Tumut, Murray below Hume, Mitta Mitta) can
   carry higher than natural flows in the dry season. `regulated` is not a reason to drop a run.
4. **Releases are discretionary.** Hydro Tasmania cancels or skips releases (2026: no Mersey or Forth). Treat a
   release run as possible, not scheduled.
5. **Units**: flows often in ML/d (1 m³/s = 86.4 ML/d; axis 04).
6. **Datums**: GDA2020 (EPSG:7844; MGA zones 7849-7856) and GDA94 data mixed; AHD heights.
7. **Water-supply catchments** (Thomson, Upper Yarra, Warragamba, Sydney catchment areas) are often closed to
   entry: the access axis (08) decides, not this one.
8. **Licences differ by state and listing.** "Not Specified" appears on some national listings (axis 02); Hydro
   Tasmania and Snowy Hydro pages are copyright (facts usable, text not).
9. **OSM is thin on roles**: 22 headrace and 26 tailrace canals for the whole box (V-probe).
10. **Dam walls as lines.** OSM and GA map many dam walls as lines across the valley; snap the line's crossing with
    the river, not its centroid.

## 7. Open questions for the owner

| # | question |
|---|---|
| 1 | Allow the hosts for a verification pass: `www.hydro.com.au`, `www.snowyhydro.com.au`, `water.dpie.nsw.gov.au`, `www.waternsw.com.au`, `realtimedata.waternsw.com.au`, `www.g-mwater.com.au`, `www.melbournewater.com.au`, `www.cleancoqueensland.com.au`, `www.ancold.org.au`, `www.damsafety.nsw.gov.au`, `data.gov.au`, `ecat.ga.gov.au`, `services.ga.gov.au`, `digital.atlas.gov.au`, `www.bom.gov.au`, `aemo.com.au`, `openelectricity.org.au`, `www.mdba.gov.au`, `www.dpi.nsw.gov.au`, `nre.tas.gov.au`, `listdata.thelist.tas.gov.au`, `www.globaldamwatch.org`, `figshare.com`? |
| 2 | Pilot Tasmania with a hand-built Hydro Tasmania config (about 10 schemes), as NZ, before any automatic method? |
| 3 | Treat the Tasmanian and mainland release runs as `dam_release` labels or hold them out (playbook Q6; axis 03 Q4)? |
| 4 | Is the ANCOLD register worth a request to ANCOLD (owner contact) if it is not freely downloadable? |
| 5 | Model Snowy aqueduct intakes individually, or mark whole aqueduct-crossed headwaters as `hydro_risk`? |

## 8. Sources

Accessed 2026-11-29.

- Overture Maps `2026-10-21.0`, `theme=base/type=infrastructure` and `type=water`, AU bounding box 112-154.5 E,
  44.5-9 S (V-probe; ODbL).
- WRI Global Power Plant Database v1.3.0:
  https://raw.githubusercontent.com/wri/global-power-plant-database/master/output_database/global_power_plant_database.csv (V-probe).
- Digital Earth Australia bucket listing: `s3://dea-public-data/projects/WaterBodies/` (V-probe).
- Hydro Tasmania upcoming releases: https://www.hydro.com.au/water/water-releases/upcoming-releases ; Mersey-Forth
  Water Management Review: https://www.hydro.com.au/sites/default/files/2026-02/mersey-forth-water-management-review-report.pdf ;
  Tassie Whitewater Week 2026: https://paddle.org.au/2026/02/23/tassie-whitewater-week-2026/ (all V-s via
  [`03-known-runs.md`](03-known-runs.md); not reachable here).
- Cross-axis: [`02-hydrography.md`](02-hydrography.md) (inter-basin transfers, irrigation channels, Vicmap Hydro),
  [`04-flow-floods.md`](04-flow-floods.md) (state flow portals, ML/d, regulated rivers),
  [`03-known-runs.md`](03-known-runs.md) (release runs).
- Global sources (GDW, GEM, GloHydroRes): see the playbook [`../../07-barriers-hydro.md`](../../07-barriers-hydro.md), section 8.
- UNVERIFIED (not reachable, not searched): https://www.snowyhydro.com.au ; https://water.dpie.nsw.gov.au ;
  https://www.ancold.org.au ; https://data.gov.au ; https://digital.atlas.gov.au ; https://aemo.com.au ;
  https://openelectricity.org.au ; https://www.bom.gov.au/water/dashboards/ ; https://www.damsafety.nsw.gov.au ;
  https://nre.tas.gov.au ; https://www.dpi.nsw.gov.au ; https://www.mdba.gov.au ; https://www.g-mwater.com.au ;
  https://www.melbournewater.com.au ; https://www.cleancoqueensland.com.au ; Malerba et al. 2021 (farm dams).
