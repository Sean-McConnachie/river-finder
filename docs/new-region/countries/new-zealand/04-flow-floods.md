# New Zealand: flow gauges and flood statistics (axis 04, reference)

Status: what river-finder uses today (November 2026), written as the reference for other countries.
Researched 2026-11-29 from the repository only (code, config, docs, beads issues and memories). The
main axis report is [`../../04-flow-floods.md`](../../04-flow-floods.md).

## 1. What NZ uses, in one paragraph

Each reach gets a **mean annual flood** (`maf_m3s`) from NIWA's Henderson & Collins (2018) regional
flood statistics (H&C), which are published per REC1 reach. The pipeline takes the **specific MAF**
(m³/s/km²) of the nearest REC1 reach of similar size and multiplies it by our own catchment area. Two
corrections follow: unmatched reaches are refilled from their network neighbours, and specific MAF is
capped at the envelope of the 634 gauges behind H&C. The same 634 flow gauges are a map layer with their
at-site flood statistics. Live flow is not implemented: the river details and the gauge details show a
placeholder.

## 2. Recommended source(s) and why

| Need | Source used | Why it was chosen |
|---|---|---|
| Per-reach flood index | H&C 2018 MAF per REC1 reach (`NZ_Flood_Statistics_Henderson_Collins_V2_REC1_Layer_WFL1`) | National regional regression that covers every REC1 reach (580,293), calibrated on 634 gauges, unbiased at the gauges (median ratio 1.00, 78 % of gauges within 1.5x), public ArcGIS REST, no key |
| Flood quantiles | Same layer: `H_C18_10y`, `H_C18_100y` | Fetched with the MAF; not used as model features |
| Rainfall-intensity floods | `..._HIRDSV3_REC1_Layer_WFL3`: `QIA_10y`, `QIA_100y` (rational method, HIRDS v3 intensities) | Second, rain-driven flood estimate; stored in `flood.gpkg`, not a model feature |
| Gauge envelope and validation | `..._FlowGauges_Layer_WFL2` (634 sites; at-site MAF `Data_2_33y`, area, years) | The gauges behind H&C; used for the cap (`envelope_c` 27.2) and the gauge check (528 gauges matched) |
| Gauge map layer | Same FlowGauges layer | Site list with operator, area, record years and at-site MAF/Q10/Q100 |
| Live flow | **none yet** (placeholder) | Council Hilltop servers, ECan's portal and NIWA's Aquarius portal are the candidates (section 6) |

The MfE/NIWA annual rainfall grid was the first plan for a mean-flow proxy (`rf-xyk.2`), but
data.govt.nz blocks scripts and the MfE portal needs a key, so H&C MAF replaced it. H&C is also used as
a rain-intensity proxy (specific MAF; `context.py` docstring).

## 3. Dataset table

| Name | Provider | URL | Coverage | Variables used | Time resolution / latency | Access | Licence + attribution | Dates |
|---|---|---|---|---|---|---|---|---|
| NZ River Flood Statistics, H&C V2, REC1 layer | NIWA (Earth Sciences NZ since 1 Jul 2025) | `https://services3.arcgis.com/fp1tibNcN9mbExhG/ArcGIS/rest/services/NZ_Flood_Statistics_Henderson_Collins_V2_REC1_Layer_WFL1/FeatureServer/0` | All NZ, 580,293 REC1 reaches | `NZREACH, Rivername, Areakm2, H_C18_MAF, H_C18_10y, H_C18_100y` (also `HCse_MAF`, not used) | Static statistics (gauge records to about 2016-2018) | ArcGIS REST `query`, GeoJSON, `outSR=2193`; by object id in parallel (`national.fetch_layer`) or bbox paging of 2,000 (`context._query_all`) | **CC BY-NC 4.0**; "Flood statistics © NIWA 2016 (now Earth Sciences New Zealand), CC BY-NC 4.0. NIWA accepts no liability arising from their use." | Layer © 2016; method H&C Part 1 2016 (NIWA CR 2016049CH), Part 2 2018 (CR 2018177CH) |
| H&C HIRDS v3 REC1 layer | NIWA | `.../NZ_Flood_Statistics_Henderson_Collins_V2_HIRDSV3_REC1_Layer_WFL3/FeatureServer/0` | All REC1 reaches | `NZREACH, QIA_10y, QIA_100y` | Static | ArcGIS REST, no geometry, joined by `NZREACH` | CC BY-NC 4.0 (same credit) | 2016-2018 |
| H&C flow gauges (flow-recorder sites) | NIWA | `.../NZ_Flood_Statistics_Henderson_Collins_V2_FlowGauges_Layer_WFL2/FeatureServer/0` | 634 sites (593 of 1 km² or more) | `Siteno, Name, NZTM_E, NZTM_N, Region, Operator, Funder, Area_km2, No_years, Data_2_33y, Data_10y, Data_100y` | Static | ArcGIS REST, no geometry (coordinates from the NZTM fields) | CC BY-NC 4.0; "Flow sites © NIWA 2016 (now Earth Sciences New Zealand), CC BY-NC 4.0." | 2016 |
| REC2 (network, areas; validation) | NIWA | `.../REC2_Layers/FeatureServer/0` | 593,517 reaches | `CUM_AREA`, topology, names | Static | ArcGIS REST | CC BY-NC 4.0 | 2019 (names 2021) |
| CliFlo rain stations (context only) | NIWA | `.../Cliflo_Rain_Stations_WFL1/FeatureServer/0` | 238 stations | location, owner | Static | ArcGIS REST | none stated ("check with the data owner"); open issue `rf-325` | — |

All checked against each item's ArcGIS `licenseInfo` on 2026-11-28 (`docs/data-sources.md`). The site
credits live in `src/river_finder/web/core/credits.js:43-53`.

## 4. Fields river-finder keeps

| Field | Where | Unit | Meaning |
|---|---|---|---|
| `specific_maf` | `reaches.py:382` `_attach_flood`; `nz1mmerge.py:1072` `rec1_match` | m³/s/km² | H&C MAF / REC1 `Areakm2` of the matched REC1 reach |
| `specific_maf_matched` | same | bool | a REC1 reach was found (within 400 m, area 0.4-2.5x ours, score d² + (100 ln r)²) |
| `rec1_nzreach` | `nz1mmerge.py:1072` | id | the REC1 reach used |
| `maf_m3s` | same, then `maf.apply` | m³/s | specific MAF x our area, corrected |
| `maf_raw_m3s` | `maf.py:264` | m³/s | before correction (so apply/revert always start from raw) |
| `maf_flag` | `maf.py:202` | text | `refill`, `cap`, `refill+cap`, `drop`, `monotone` |
| `power_kw_m` | `scoring.py:123`, `maf.py:257` | kW/m | ρg · MAF · gradient |
| gauges.json `flow` rows | `webdata.py:394` | — | `[site no, name, lat, lon, council, operator, funder, area km², years, MAF, Q10, Q100]` |

How MAF reaches the scores: model features `maf` (log10, `scoring.py:37`) and `power`; the flow band of
the run finder (2-8-300-2000 m³/s) and the flow-scaled gradient `clip(sqrt(MAF/20), 1, 3)`
(`scoring.py:211`); reach style through bankfull width `4·MAF^0.5` (`reachtype.py:48`); the `auc_size`
strata (10 bins of log10 MAF, `ml.py:720`); the 1 m Manning flood hydraulics (`xsec1m.py:714`). MAF has
the largest LightGBM gain (0.36-0.39), and flood size alone gets AUC 0.905-0.92 (`docs/PLAN.md`).

## 5. Lessons and gotchas (the NZ experience)

1. **The join is the main error, not the source.** 11 % of reaches of 2 km² or more (30 % over
   1,000 km²) found no REC1 reach: braided beds, lakes and river mouths put the REC1 line more than 400 m
   from our channel. They used to get the tile median specific MAF, which is a small-stream value: the
   lower Buller got 45,240 m³/s against 4,868 gauged. The fix refills from the nearest matched reaches up
   the main stem and downstream, scaled by `(A/A_ref)^-0.25` (within 1.5x of REC1 98 % of the time; the
   median fill 41 %). Never fill with a regional median. (`docs/audits/maf-outliers-2026-11.md`, `rf-xyk.6`)
2. **Regressions extrapolate badly on small, steep, wet catchments.** H&C reaches 15-45 m³/s/km² on
   Mt Taranaki, the Tararua, Raukumara and Southern Alps, 2-8x the highest gauge of that size. The cap
   is the national gauge envelope `E(A) = 27.2 · A^-0.25` (Whataroa at SH bridge sets c). This needs a
   gauge table with areas and at-site MAF (`maf.fit_envelope`, `config/maf.toml`).
3. **The published uncertainty is useless per reach.** `HCse_MAF / H_C18_MAF` = 0.4998 on every
   sampled reach: a flat ±50 %.
4. **Natural statistics overstate diverted rivers.** Waikaremoana outlet, Waipori, lower Wairoa (BoP),
   upper Whanganui. Handled by the hydro axis (`config/hydro.toml`, `hydro.py`, `rf-8x2`): diverted and
   reservoir reaches are excluded from candidate runs. Keep `monotone` off: lakes and diversions really
   lower floods downstream; flag drops instead.
5. **Specific MAF differs about 5x between regions** (Kaimai pumice median 0.7, Northland clay about 3
   m³/s/km²), so one national flow band finds three times more runs in Northland. A per-region default is
   still open (`rf-70u.4`).
6. **MAF dominates the model**, so its errors move styles (bankfull width), strata and stream power.
   Size-matched AUC exists because flood size alone ranks well. The correction moved logistic models
   (+0.003 to +0.005 style AUC); LightGBM was unchanged within noise. The case for correcting was physical
   plausibility on the map, not CV.
7. **Area mismatch was not a cause**: our area / REC1 has a median of 0.986. Use our area, the source's
   specific value.
8. **MAF at gauges is `Data_2_33y`**, the 2.33-year flood (the mean of an EV1 annual-maximum series), from
   instantaneous peaks. Other countries publish the median (2-year) flood or daily-mean maxima; see the
   main report.
9. **Gauge-to-reach matching for validation**: nearest reach within 800 m whose area is within ±50 % of
   the gauge's (528 of 634 gauges matched to our reaches, 588 to REC1).
10. **Licence**: CC BY-NC 4.0 makes the whole site and its data non-commercial (`credits.js:114`).
11. **Network access**: data.govt.nz bot protection and key-only portals cost a data source. Get hosts
    allowlisted before a port (the `river-finder` environment allows only NZ hosts).
12. **LiDAR has no water**: the 1 m cross-sections cannot see below the water surface, so flood hydraulics
    need the flow at LiDAR capture time (a historical gauge record). Not available yet (`rf-lxa.4`).

## 6. Live flow: not implemented, and the candidates

Placeholders: `src/river_finder/web/pages/map/60-detail.js:239` ("Flow rate ... To do") and
`85-gauges.js:109` ("Live readings ... To do"). The river details link the three nearest gauges within
25 km (`M.nearGauges`, `85-gauges.js:85`) and the operator's portal (`OPERATORS`, `85-gauges.js:10`).

| Candidate | What it is | Status in the repo |
|---|---|---|
| Regional council Hilltop servers (WCRC `hilltop.wcrc.govt.nz`, TDC `envdata.tasman.govt.nz`, others) | Hilltop XML (`SiteList`, `MeasurementList`, `GetData`); the same servers carry flow and stage | Used for **rain** (`rainfall/hilltop.py`, `docs/rain-gauges.md`); WCRC and TDC state no licence (`rf-t26.14` open) |
| ECan Open Data Portal (`data.ecan.govt.nz`) | Portal API, a month back at most | Used for rain; CC BY 4.0, name ECan, values provisional |
| NIWA Hydro Web Portal (`hydrowebportal.niwa.co.nz`) | Aquarius WebPortal for NIWA sites | Linked only |
| LAWA | national aggregator | not used |

Gotchas already seen on the rain side that will repeat for flow: raw vs verified series under different
names (WCRC `Rainfall (raw)` vs `Rainfall`), `%20` vs `+` in measurement names, closed sites in site
lists, duplicate stations published by two councils, time zones (NZST/NZDT).

## 7. Gaps and fallbacks

- No per-reach mean flow, flow duration or low flow is used. NIWA's REC2 carries modelled mean and low
  flows (`docs/data-sources.md`, section 4); not fetched.
- No per-reach uncertainty (flat ±50 %).
- No regulated-flow statistics: hydro flags only.
- Live flow: none (section 6).

## 8. Open questions (NZ)

- Ask Earth Sciences NZ about the CliFlo station licence (`rf-325`) and the councils about WCRC/TDC terms
  (`rf-t26.14`) before showing gauge values.
- Per-region flow band (`rf-70u.4`).
- Live flow: which councils first, and may the site show council values (licences per council)?

## 9. Sources (accessed 2026-11-29 unless stated)

- Repository: `config/maf.toml`; `src/river_finder/maf.py`, `context.py`, `national.py`, `reaches.py`,
  `nz1mmerge.py`, `scoring.py`, `reachtype.py`, `ml.py`, `xsec1m.py`, `webdata.py`;
  `src/river_finder/web/core/credits.js`, `web/pages/map/60-detail.js`, `85-gauges.js`;
  `docs/data-sources.md` (licences checked 2026-11-28), `docs/audits/maf-outliers-2026-11.md`,
  `docs/PLAN.md`, `docs/rain-gauges.md`, `docs/nz1m-finish.md`; beads `rf-xyk.6`, `rf-8x2`, `rf-70u.4`,
  `rf-aq6.14`, `rf-aq6.11`, `rf-t26.14`, `rf-325`, `rf-lxa.4`.
- NIWA ArcGIS services (URLs in section 3), licence checked 2026-11-28 per `docs/data-sources.md`.
- Henderson, R. and Collins, D. (2016, 2018) *Regional Flood Estimation Tool for New Zealand*, Parts 1
  and 2, NIWA Client Reports 2016049CH and 2018177CH (cited from the audit; not opened in this session).
