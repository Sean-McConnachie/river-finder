# Czechia: flow gauges and flood statistics (axis 04)

Researched 2026-11-29 for porting river-finder. Main axis report:
[`../../04-flow-floods.md`](../../04-flow-floods.md). NZ reference:
[`../new-zealand/04-flow-floods.md`](../new-zealand/04-flow-floods.md).

**How far this was verified.** No Czech host could be reached from this session: Bash and WebFetch
were refused outside the `river-finder` environment's NZ allowlist, and the shared web-search budget ran
out early. Facts are marked:

- **V-pkg**: confirmed in the source of `wetterdienst` 0.203.0 (PyPI, downloaded 2026-11-29), whose ČHMÚ
  provider quotes ČHMÚ's open-data licence page.
- **V-web**: confirmed by a provider page or abstract in a web search on 2026-11-29.
- **UNVERIFIED**: from prior knowledge; check before use.

## 1. Recommendation

| Need | Recommended source | Why | Fallback |
|---|---|---|---|
| Per-reach flood index | **Our own regression** of the mean annual flood on ČHMÚ gauge statistics (N-year floods Q_N, converted to a MAF; section 3), with national predictors (area, design rainfall, mean precipitation, slope, soils). Ask ČHMÚ whether its regionalised values for ungauged profiles can be licensed in bulk. | No open per-reach flood layer is known. ČHMÚ is the legal source of hydrological data for any profile (ČSN 75 1400), but such data have been supplied on request and for a fee, under a use-limited licence (UNVERIFIED for 2026 terms). | EFAS v5 (1 arcmin) return-period thresholds; ČHMÚ values bought for chosen profiles |
| Gauge statistics (Q_N, M-day flows, Qa) | ČHMÚ reporting-profile pages (HPPS) and the hydrological yearbook | Published per gauge with flood-activity levels (UNVERIFIED in detail) | CAMELS-CZ attributes once released |
| Calibration series | CAMELS-CZ (453 catchments; release and licence not found), LamaH-CE (Morava/Dyje part; UNVERIFIED), EStreams catalogue | Large-sample sets with attributes | ČHMÚ open data (daily series if published; UNVERIFIED) |
| Live flow | **ČHMÚ HPPS** (`hydro.chmi.cz`) and **ČHMÚ open data** (`opendata.chmi.cz`, CC BY 4.0) for ČHMÚ gauges; **Povodí** "Stavy a průtoky" pages for the state river enterprises' gauges and **reservoir outflows** | ČHMÚ runs the national gauge network; the five Povodí run reservoirs whose releases make many whitewater runs | Open-Meteo flood API (GloFAS, daily, big rivers) |

## 2. Datasets

| Name | Provider | URL | Coverage | Variables | Time res. / latency | Access / API | Licence + attribution | Dates | Verified |
|---|---|---|---|---|---|---|---|---|---|
| ČHMÚ open data portal | Český hydrometeorologický ústav (ČHMÚ) | `https://opendata.chmi.cz/` | National | Meteorology (verified path `meteorology/climate/historical_csv/`, station metadata `metadata/meta1.csv`, 10 min to annual); a `hydrology` section is expected (UNVERIFIED: content, history depth) | CSV/JSON files, key-less | Static files over HTTPS (V-pkg for meteorology) | **CC BY 4.0**, author "Český hydrometeorologický ústav (ČHMÚ)"; ČHMÚ: "Otevřená data ČHMÚ můžete využívat bezplatně při respektování licence Creative Commons BY 4.0" (V-pkg) | live | V-pkg (licence, meteorology) |
| ČHMÚ HPPS (flood forecasting and warning service) | ČHMÚ | `https://hydro.chmi.cz/hpps/` (older `.../hppsoldv/`) | Reporting profiles of ČHMÚ and Povodí (UNVERIFIED: about 500) | Stage (cm), discharge (m³/s), flood-activity levels SPA 1-3, forecasts at some profiles, N-year floods per profile (UNVERIFIED) | 10-60 min, provisional | Web pages; machine interface unknown (UNVERIFIED) | ČHMÚ terms; operational, unverified data (UNVERIFIED) | live | UNVERIFIED |
| ČHMÚ hydrological data on request ("hydrologické údaje", ČSN 75 1400) | ČHMÚ | `https://www.chmi.cz/` (data services) | Any river profile, gauged or not | Qa (long-term mean), M-day flows Q30d…Q364d, N-year floods Q1, Q2, Q5, Q10, Q20, Q50, Q100, with accuracy classes (UNVERIFIED) | Static, on order | Order and contract | Fee per ČHMÚ price list, use limited to the stated purpose (UNVERIFIED for 2026) | reference period 1981-2010 (UNVERIFIED) | UNVERIFIED |
| Hydrologická ročenka (hydrological yearbook) | ČHMÚ | `https://www.chmi.cz/` | Gauges | Annual statistics per gauge | Annual | PDF | ČHMÚ terms | annual | UNVERIFIED |
| CAMELS-CZ | Jeníček et al. (Charles University, ČHMÚ) | EGU26-5442 abstract | 453 catchments with ≥ 15 years of daily runoff (2026); 389 with ≥ 30 years in the 2024 version | Daily runoff, 1 km daily climate grids, attributes (Landsat, CORINE), HBV-simulated water balance | Daily; one 2026 study used a 1978-2024 subset of 173 stations | **No data release or DOI found** | unknown | 2024-2026 | V-web (abstracts only) |
| LamaH-CE | Klingler et al. (2021) | Zenodo (UNVERIFIED DOI) | Upper Danube basin to Bratislava; the Czech part is the Morava/Dyje basin (UNVERIFIED) | Daily and hourly discharge, attributes, gauge network topology | 1981-2017 (UNVERIFIED) | Zenodo | CC BY 4.0 (UNVERIFIED) | 2021 | UNVERIFIED |
| EStreams | Nascimento et al. (2024) | Zenodo + scripts | 17,130 European catchments incl. Czech ones (e.g. `CZ000043`) | Streamflow indices and signatures; series via provider scripts | Static | Zenodo | per provider | 2024-2025 | V-web |
| Gridded rainfall-streamflow dataset for Central Europe | Vischer et al. (2026), ESSD 18, 3099 | ESSD | Central Europe (UNVERIFIED extent) | UNVERIFIED | — | — | UNVERIFIED (ESSD data are usually CC BY 4.0) | 2026 | title only (V-web) |
| EFAS v5 reanalysis and thresholds | Copernicus EMS | `https://ewds.climate.copernicus.eu/` | Europe, 1 arcmin | 6-hourly discharge from 1992; thresholds 1.5-500 yr | Archive > 30 days open; real time partner-only | EWDS API, ECMWF account | CEMS-FLOODS licence | 2023-2024 | V-web |

## 3. Czech flow statistics and how to map them to river-finder

Definitions (UNVERIFIED; ČSN 75 1400 "Hydrologické údaje povrchových vod" and ČHMÚ practice):

| Czech term | Symbol | Meaning | Use in river-finder |
|---|---|---|---|
| dlouhodobý průměrný roční průtok | Qa | long-term mean flow | mean-flow feature, seasonality context |
| M-denní průtoky | Q30d, Q60d, ..., Q330d, Q355d, Q364d | flow reached or exceeded on average M days a year (points of the flow duration curve) | "how often runnable": a section runnable above Q90d runs about 90 days a year |
| N-leté průtoky | Q1, Q2, Q5, Q10, Q20, Q50, Q100 | peak flow reached or exceeded on average once in N years | flood index; Q10/Q100 for the gauge layer |
| stupně povodňové aktivity | SPA 1-3 | flood-activity levels per reporting profile, in cm and m³/s | upper end of a runnable range; warning on the map |

Converting to a MAF (the NZ index, the mean of annual maxima):

- Do not use Q1 as the MAF. Q1 is often below the median annual maximum.
- Under EV1 (Gumbel), the mean of the annual maxima sits at the reduced variate 0.5772, between Q2
  (0.3665) and Q5 (1.4999): `MAF ≈ Q2 + 0.186 · (Q5 − Q2)`, or from Q2 and Q10:
  `MAF ≈ Q2 + 0.112 · (Q10 − Q2)`. Check it on gauges with long annual-maximum series.
- Accuracy classes that come with ČHMÚ values (UNVERIFIED) are a per-profile uncertainty, which NZ's
  H&C does not have (flat ±50 %). Keep them.

## 4. Povodí state enterprises (reservoirs, own gauges)

All UNVERIFIED (hosts not reachable). Each enterprise publishes a "Stavy a průtoky na vodních tocích"
(water levels and flows) section and reservoir levels and outflows, mostly as HTML tables.

| Enterprise | Basins | Portal | What it shows | Whitewater relevance (examples) |
|---|---|---|---|---|
| Povodí Vltavy | Vltava, Otava, Berounka, Sázava, Lužnice | `https://www.pvl.cz/` (section "Stavy a průtoky") | Gauges, reservoir inflow and outflow (Lipno, Orlík, Slapy, ...), precipitation | High: Vltava below Lipno (Čertova stěna; releases), Otava and Vydra (Šumava), Křemelná, Sázava |
| Povodí Labe | upper Labe, Jizera, Úpa, Orlice, Chrudimka, Doubrava | `https://www.pla.cz/` | Gauges, reservoirs | High: upper Labe and Úpa (Krkonoše), Jizera, Divoká Orlice, Kamenice, Doubrava |
| Povodí Ohře | Ohře, Bílina, Ploučnice | `https://www.poh.cz/` | Gauges, reservoirs | Medium: Krušné hory creeks (Rolava, Svatava), Teplá |
| Povodí Odry | Odra, Opava, Moravice, Ostravice, Olše | `https://www.pod.cz/` | Gauges, reservoirs (Slezská Harta, Kružberk, Šance) | High: Moravice (scheduled releases for paddlers), Bílá Opava, Ostravice |
| Povodí Moravy | Morava, Bečva, Desná, Svratka, Jihlava, Dyje | `https://www.pmo.cz/` | Gauges, reservoirs | Medium-high: Desná, Branná, Bečva headwaters, Svratka, Oslava, Jihlava |

## 5. How Czech paddlers use gauges

- Guides give a **minimum runnable level** (*minimální sjízdný stav*) and often a range, in cm at a named
  ČHMÚ or Povodí gauge, and sometimes in m³/s (UNVERIFIED in detail). Common sources: raft.cz and other
  club and guide sites, guidebooks, `rivermap.eu` (UNVERIFIED coverage of CZ).
- Many of the best-known whitewater sections run on **reservoir releases** announced by the Povodí
  (UNVERIFIED schedules): the flow is the reservoir outflow, not a natural flood. Coordinate with the
  dams/hydro axis and with known runs.

## 6. Gotchas

1. **Q1 ≠ MAF** (section 3). Record which N-year values come from peaks.
2. **Provisional data**: HPPS values are operational and unchecked; Q from ratings is extrapolated in
   floods.
3. **Datums**: staff-gauge readings in cm above the gauge zero (*nula vodočtu*), whose altitude is in
   m above sea level in the Baltic datum (Bpv) (UNVERIFIED).
4. **Influenced profiles**: below reservoirs (Vltava cascade, Lipno, Slezská Harta and others) statistics
   are influenced (*ovlivněné*) or natural; know which.
5. **Licensing split**: ČHMÚ **open data are CC BY 4.0** (V-pkg); data bought on request are not open and
   cannot be republished as derived per-reach values without permission (UNVERIFIED terms).
6. **Language and encoding**: Czech-only pages; some older pages may use Windows-1250 (UNVERIFIED).
7. **Station identifiers** differ between ČHMÚ and the Povodí; match on name, river and coordinates.
8. **Cross-border catchments**: Ohře/Eger rises in Bavaria; Lužnice and Dyje/Thaya cross with Austria;
   Labe/Elbe flows to Saxony; Odra and Olše with Poland. Upstream statistics need the neighbour's data.
9. **Global models** (GloFAS 0.05°) do not resolve the many small highland creeks (2-100 km²); EFAS
   (1 arcmin) is better but still coarse for creeks.

## 7. Gaps and fallbacks

| Gap | Fallback |
|---|---|
| No open per-reach flood statistics | Own regression on gauge Q_N; EFAS v5 thresholds; buy ČHMÚ values for chosen profiles |
| CAMELS-CZ not released (as far as found) | LamaH-CE (Morava basin), EStreams scripts, ČHMÚ open data |
| Live data machine interface unknown | Open-data files if `hydrology` is live; HPPS and Povodí HTML adapters |

## 8. Open questions for the owner

1. May we ask ČHMÚ about (a) bulk licensing of regionalised hydrological data for ungauged reaches,
   (b) what the `hydrology` open-data section contains, and (c) reuse of HPPS values on a public map?
2. Is buying ČHMÚ data acceptable, given that derived values could then not be published openly?
3. Should release-driven runs (Moravice, Vltava below Lipno) count as known runs?
4. Allow the hosts for a verification pass: `hydro.chmi.cz`, `opendata.chmi.cz`, `www.chmi.cz`,
   `www.pvl.cz`, `www.pla.cz`, `www.poh.cz`, `www.pod.cz`, `www.pmo.cz`, `zenodo.org`,
   `ewds.climate.copernicus.eu`.

## 9. Sources (accessed 2026-11-29)

- `wetterdienst` 0.203.0, `wetterdienst/provider/chmi/observation/api.py` and `metadata.py` (open-data
  paths, CC BY 4.0, attribution; quotes <https://www.chmi.cz/-/jak-mohu-použít-otevřená-data-čhmú->):
  <https://pypi.org/project/wetterdienst/>
- ČHMÚ open data: <https://opendata.chmi.cz/> (not opened)
- CAMELS-CZ abstracts: EGU26-5442 <https://meetingorganizer.copernicus.org/EGU26/EGU26-5442.html>;
  EGU24-3872 <https://meetingorganizer.copernicus.org/EGU24/EGU24-3872.html>
- EStreams: <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11322309/>; <https://zenodo.org/records/15756335/latest>
- Vischer et al. (2026), ESSD 18, 3099: <https://essd.copernicus.org/articles/18/3099/2026/essd-18-3099-2026.pdf> (title only)
- EFAS data access: <https://european-flood.emergency.copernicus.eu/en/node/260>
- Not opened (UNVERIFIED): <https://hydro.chmi.cz/hpps/>, <https://www.chmi.cz/>, the five Povodí sites in
  section 4, ČSN 75 1400.
