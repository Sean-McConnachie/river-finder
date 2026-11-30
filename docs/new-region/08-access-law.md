# 08 Access, land and paddling law

Playbook axis 08 for porting River Finder to a new country: who may paddle where, how people may reach
the river, which rules close or limit rivers, which data encode those rules, and what the site must show,
hide and say. The checklist is country-agnostic and starts from what New Zealand needed. The pilot
countries are Australia, Germany and Czechia.

Country files (each stands alone for this axis):

| Country | File | Depth of verification |
|---|---|---|
| New Zealand (reference) | [`countries/new-zealand/08-access-law.md`](countries/new-zealand/08-access-law.md) | Code and data checked; law partly from search extracts |
| Australia | [`countries/australia/08-access-law.md`](countries/australia/08-access-law.md) | **Unverified checklist** (no source reachable) |
| Germany | [`countries/germany/08-access-law.md`](countries/germany/08-access-law.md) | Federal law checked; Bavaria and DKV from search extracts; other Länder unverified |
| Czechia | [`countries/czechia/08-access-law.md`](countries/czechia/08-access-law.md) | **Unverified checklist** (no source reachable) |

**Status and limits (read first).**

- Researched 2026-11-29. **This is not legal advice.** It is research for a software project, written by
  an AI agent, and it has not been reviewed by a lawyer. Rules change, and several German rules are in
  court now.
- Marks: **V** = checked in this session against the primary text, the project's code or its data;
  **S** = taken from a search-result extract of an official or secondary page that could not be opened;
  **U** = **UNVERIFIED**, from background knowledge only.
- Verification was limited. The session's shared web-search budget ran out after 14 queries.
  `docs.overturemaps.org`, `protectedplanet.net`, `gesetze-im-internet.de` and `wiki.openstreetmap.org`
  did not resolve, `catalogue.data.govt.nz` returned a bot wall, and `overpass-api.de` timed out. GitHub
  raw files were reachable, so the federal German texts (WHG, WaStrG, BNatSchG, via the
  `bundestag/gesetze` mirror) and the Overture schema were checked there. **All Australian and Czech
  legal statements, and most Länder details, are U.** A verification pass needs the hosts listed in
  each country file.

## 1. What River Finder needs from this axis

The site publishes leads. For each lead it shows where to put in and take out, roads and tracks, and
distances to access. A new country needs these fields. Every row except the existing distance and class
fields is new.

| Field | Type | Why | NZ today |
|---|---|---|---|
| Access-line class | enum `road`, `track`, `foot` | Map layer; distances | `external.py:45-49`, `:124-148`; `webdata.py:318-361` |
| Access restriction per line | compact code: motor public / private / destination / agricultural-forestry / no motor / foot banned | Correct labels (a German farm track is not a "4WD or private road"); correct distances | Collapsed into `track` by `_private()` (`external.py:114-121`); not sent to the map. Since 2026-11-30: `road` / `restricted` / `track` per line (`external.access_class`), on the map |
| Conditional access | opening-hours string (Overture `when.during`) | Seasonal road closures (Victorian high country), nesting-season path closures | Skipped (`external.py:118`) |
| Road surface | Overture `road_surface` enum (`paved`, `unpaved`, `gravel`, `dirt` …) | 2WD vs 4WD access | Not read (`external.py:155-156`) |
| Gates | point; class (`gate`, `lift_gate`, `swing_gate` …) and access | Locked gates on management trails and in water catchments | None. Overture `base/infrastructure` subtype `barrier` has them (V, schema). |
| Parking | point or polygon (`parking`, `parking_entrance`) | Legal parking at put-ins (Germany and Czechia: parking on forest tracks is illegal) | None. Overture `base/infrastructure` has it (V, schema). |
| `d_road_m`, `d_track_m`, `d_foot_m` | float m, capped 20 km; uint16 in 10 m units in the viewer | Information only (`docs/PLAN.md:476`) | `external.py:176-187`, `:313-326`; `60-detail.js:83-87` |
| Distance to legal public access | float m | Is there a public route to the water (Crown frontage, marginal strip, public path)? | None (`docs/data-sources.md:107` plans DOC land) |
| Tenure at the ends and along the reach | enum `public`, `crown`, `protected`, `private`, `indigenous`, `unknown`, + share | "Permission needed" notes | None |
| Protected areas per reach | list of `{id, name, designation, zone, source}` | Most closures sit in protected areas | None |
| **Paddling status per reach** | enum `open`, `not_checked`, `restricted`, `seasonal`, `gauge`, `permit`, `contested`, `closed`, `no_go` | What the site shows or hides (section 3.4) | None. Pattern to reuse: the hydro mask (`docs/hydro.md:20-26`, `:145-151`; `web/README.md:177-191`; `top.js:14-17`) |
| **Rule record** | `{id, jurisdiction, authority, instrument (ordinance, general order, plan of management …), legal_basis (§), url, language, summary_en, summary_local, geometry or river + km range, valid_from, valid_to, status, checked_on}` | Provenance, staleness and court status | None |
| Season | list of recurring date ranges; time-of-day windows; bank side | German and Czech rules (Wiesent, Ammer, Šumava) | None |
| Gauge rule | `{gauge_id, operator, parameter (W cm or Q m³/s), op (≥ / ≤), threshold, datum, live_url}` | Minimum and maximum levels (Pegnitz 140 cm at Lederersteg) | None; `gauges.json` lists NIWA sites only |
| Limits | boats per group or day, group size, commercial or training ban, registration | Ammer, Wiesent | None |
| Landing, portage, camping | enums + points (designated landing points; Uferbetretungsverbot) | Where a put-in can be shown | None |
| Access-mode limits | aircraft landing ban, vehicle ban | NZ wilderness areas; national parks | None (guide tag `heli_access`) |
| No-go zones | polygons with authority and penalty note | Water-supply special areas, military ranges | None |
| Cultural restriction | flag + public note only | Rāhui; Traditional Owner requests | None |
| Legal text per locale | strings (disclaimer, legal notice) | EU rules on disclaimers and notices | `credits.js:123-135`; `README.md:16-25` |
| Licence and credit per dataset | strings | Redistribution in the site's JSON files | `credits.js:21-77`; `docs/data-sources.md:16-35` |

Cross-axis dependencies:

- **Hydrography:** rules name rivers and landmarks ("from the Lenora bridge", "from km 12.4") and local
  names. Mapping a rule to reaches needs names and river stationing (Fluss-km, říční km).
- **Flow and floods / gauges:** gauge rules need the gauge id, the datum and live data (PEGELONLINE,
  HND Bayern, ČHMÚ).
- **Dams and hydro:** release calendars (Lipno, Vranov, the Thomson); weirs; the hydro mask is the
  template for a legal mask.
- **Known runs:** guides carry access notes and closures (26 of 339 NZ sections). In Germany and
  Czechia, closed rivers may be missing from guides. A closed river is then "unlisted", which the model
  reads as "unexplored".
- **Model transfer:** apply the legal mask before the audit of new leads, or the top leads in Germany
  will be the closed nature-reserve gorges.

## 2. NZ baseline and lessons

Full detail: [`countries/new-zealand/08-access-law.md`](countries/new-zealand/08-access-law.md).

| What | Where | Lesson |
|---|---|---|
| Overture `transportation/segment`, subtype `road`, three classes | `external.py:40-53`, `:124-148` | OSM highway class is not legal access. The class sets need per-country labels. |
| Private rule | `external.py:114-121` | Reads only `denied` entries. Ignores `allowed` overrides (`using: at_destination`, `to_farm`, `for_forestry`; `recognized: as_permitted`) and conditional rules (`during`). In NZ, 3,118 of 480,003 road-class segments (0.65 %) became `track`, including 188 on motorway, trunk and primary roads, which look like false positives (V counts; U cause). **Fixed 2026-11-30 (rf-hyg.14):** they were height and weight limits (`when.vehicle`); see docs/data-sources.md, "Road access classes". |
| No OSM tags on segments | `external.py:155-156`; Overture schema | Overture segments have no `source_tags` (V). `tracktype`, `4wd_only`, `sac_scale`, `seasonal` and the gates on ways are lost. Gates and parking come from `base/infrastructure`. |
| Distances from any point of the reach | `external.py:176-187` | Not a legal route: no bank, no tenure, no gorge walls. Service roads (205,198) and driveways count as public roads, and urban footways as walking tracks. |
| Map and popups | `webdata.py:325-361`; `80-access.js:8`, `:103-104` | Labels and the "Check DOC" link are NZ-specific. |
| Detail rows | `60-detail.js:83-87` | No legal status row. |
| Disclaimer | `credits.js:123-135` | Says the site does not claim any river is "open to the public". It excludes all liability, which works in NZ (ACC bar) but not fully in the EU. |
| Ranking | `docs/PLAN.md:476` | "Access never enters a ranking." Keep it, but treat a legal ban like the hydro `exclude` (not ranked lower: removed from new leads). |
| Guide notes | `labels/guide_research.json` | 26 of 339 sections mention landowner permission, fees, DOC permits or closures (V). Access law matters in NZ too; it lives in free text. |
| NZ law in one line | NZ file section 2 | On the water broadly fine; no right to cross private land; public strips (marginal strips, esplanade reserves, paper roads) are patchy and only about 2/3-3/4 mapped (S); injury suits are barred by ACC s 317 (S). |

## 3. Evaluation criteria for a new region

### 3.1 Must-have answers before any lead is published

| # | Question | Evidence to collect |
|---|---|---|
| M1 | Is paddling on non-navigable or non-tidal rivers a public right, a common use under statute, or a matter of bed ownership? | Statute and section (for example § 25 WHG + the Land water law; Czech water and navigation acts; state law; common law) |
| M2 | Who may restrict it, with which instrument, and where are the instruments published? | Authority list; instrument types (ordinance, general order, NSG-VO, plan of management, park visitor rules); publication channel (Amtsblatt, gazette, PDF) |
| M3 | Are there total bans with penalties (water-supply catchments, military ranges, strict reserves, NP core zones)? | Polygons and legal basis |
| M4 | Are there seasonal, gauge, time-of-day, boat-cap, landing or commercial rules? Which gauges do they name, and are those gauges live? | Examples per region; gauge operators |
| M5 | Is there a right to cross land to reach the river (Betretungsrecht, volný průchod, none)? Where do public strips exist (Crown frontage, marginal strips)? | Statute; tenure data |
| M6 | Protected-area boundaries with a licence that allows redistribution in the site's data files | Dataset + licence (not WDPA, section 4) |
| M7 | Indigenous or cultural restrictions, and how the owners want them shown | Public statements; no restricted registers |
| M8 | Liability regime: can a disclaimer exclude injury liability? Is there a recreational-risk statute? Any publisher case law? | Statute; cases |
| M9 | Legal-notice duties (Impressum) and language requirements | Statute |
| M10 | Access-network tagging: what `highway=track`, `access=destination`, `motor_vehicle=agricultural/forestry` mean locally, and how Overture encodes them | Sample of Overture rows in the region |
| M11 | Licence of every rule source (the DKV database, guidebooks, park pages) | Terms |

### 3.2 Nice-to-have

- Per-reach tenure and the nearest legal public access point.
- Legal parking and gates near the ends of each lead.
- Camping and landing rules.
- Dam-release calendars (cross-axis: dams and hydro).
- A live closures feed (park alerts APIs; ELWIS notices on German federal waterways).
- Community closure reports with dates (the DKV database, raft.cz).
- Rules in machine-readable form from the authority, with geometry.

### 3.3 Red flags

| Red flag | Why it matters | Example |
|---|---|---|
| Rules only as PDFs, without geometry | Hand-built rule table; stale quickly | Bavarian Allgemeinverfügungen; Czech park rules (U) |
| Non-redistributable data | The site ships its data to every browser | WDPA (section 4); DKV database (U) |
| Rules in court or often amended | A rule can be suspended between site builds | Fränkische Saale: general order of 9 Feb 2024 (falling trees), stayed by BayVGH 24.07.2024 (8 CS 24.676), revoked 08.05.2025 ([V 2026-11-29], `countries/germany/08-access-law.md`) |
| Total bans in remote, steep, wet terrain | The model's favourite terrain; fines | WaterNSW Schedule 1; Melbourne closed catchments (U) |
| Culturally restricted places with restricted registers | Publishing even a "closed" flag can expose a site | AHIMS, ACHRIS (U) |
| Rules that differ by bank side or time of day | One status per reach is not enough | Wiesent (S) |
| Closed rivers left out of guides | The model reads unlisted as unexplored | Germany, Czechia (U) |
| Publishing increases use of a sensitive river | Lawsuits by conservation groups and new bans | Wiesent (Bund Naturschutz, S) |

### 3.4 What the site must show or hide

| Status | Map line | Run finder and Top rivers | Details panel | Default in |
|---|---|---|---|---|
| `open` (checked, no rule) | Normal | Normal | "No known restriction (checked dd.mm.yyyy)" | NZ outside special areas |
| `not_checked` | Normal | Pill "Rules not checked" | "Paddling may be restricted here; check with …" + authority links | DE, CZ, AU by default |
| `restricted` (caps, time windows, bank side, commercial) | Normal | Pill "Restricted" | Rule summary (local language + English), source, date checked | — |
| `seasonal` | Normal; "closed now" style inside the dates | Pill with the dates | Dates; computed in the browser | — |
| `gauge` | Normal | Pill "Gauge rule" | Gauge, threshold, unit, live link. Never "open now" without a live reading. | — |
| `permit` | Normal | Pill "Permit needed" | Who issues it; link | — |
| `contested` | As the rule says | Pill "Rule in court" | Court and date | — |
| `closed` (statutory paddling ban) | Grey, "Closed to paddling" | **Excluded from new leads** (like the hydro `exclude`); own list "Closed" | Rule and source only; **no put-in, take-out, access distances or access lines highlighted** | — |
| `no_go` (water-supply, military, cultural request) | Grey or hidden (owner choice) | Excluded | Zone name and agency only | — |

Rules for every country:

1. Never label a river "open", "legal" or "allowed" without a dated check. Use "no known restriction".
2. Never suggest a put-in or take-out across private land or inside a closed stretch.
3. Show `checked_on` on every rule. Re-check `contested` and `seasonal` rules before each build.
4. Keep "access never enters a ranking" (`docs/PLAN.md:476`). A legal mask is an exclusion, not a weight.
5. Rename the access classes per country (DE: "Feld- oder Waldweg (meist kein öffentlicher
   Kfz-Verkehr)"; CZ: "Lesní nebo polní cesta"; AU: "4WD or management track").

### 3.5 Disclaimer and liability changes

| Country | Injury suits against a free publisher | Effect of "we accept no liability" | Statutes that help | Publisher case law found | Legal notice | Mark |
|---|---|---|---|---|---|---|
| New Zealand | Barred for compensatory damages (ACC s 317); exemplary damages possible (s 319) | Mostly irrelevant | ACC Act 2001 | None | None | S |
| Australia | Possible in negligence (duty of care for a free publisher unclear) | Limited | Civil Liability Acts: obvious risks of dangerous recreational activities; risk warnings (NSW ss 5L-5M) | None found (not searched) | None | U |
| Germany | Possible (§ 823 BGB) | Void in standard terms for negligent injury (§ 309 Nr. 7a BGB) | § 60 BNatSchG own risk in nature (V); § 675 Abs. 2 BGB no liability for advice as such (U) | None in Germany; OGH (Austria) 2 Ob 45/00g route brochure (S) | Impressum: § 18 MStV, § 5 DDG (U) | V/S/U |
| Czechia | Possible (§ 2900 OZ) | Disregarded for harm to life or health (§ 2898 OZ) | § 2950 OZ: free information is actionable only if knowingly harmful (U) | None found | Zákon 480/2004 Sb. (U) | U |
| EU (DE, CZ) | Product Liability Directive (EU) 2024/2853 from 9 Dec 2026: software is a product; free and open-source software outside a commercial activity excluded; information content is not a product (U) | — | — | — | — | U |
| USA (for reference) | *Winter v. G.P. Putnam's Sons*, 938 F.2d 1033 (9th Cir. 1991): a book's content is not a "product", and a publisher has no duty to investigate its accuracy (S) | — | First Amendment | Yes (S) | — | S |

Changes for every new country:

1. Add a legal block to the disclaimer (`credits.js` `SAFETY`): "Not legal advice. Paddling can be banned,
   seasonal, limited to certain water levels or need a permit, and landing or crossing land may be
   forbidden. River Finder's rule data are incomplete and can be out of date (checked: <date>). Check the
   current rules with <authority> before you go. A road or track on the map does not mean you may use it
   or cross the land next to it."
2. In EU locales, replace "accept no liability" with "provided without warranty, to the extent the law
   allows", and frame the site as information, not advice.
3. Translate the disclaimer and the rule summaries. The local-language rule text wins.
4. Decide on a legal notice (Germany) before launch.
5. Keep the safety text visible on every lead (as now, `credits.js:137-149`).

## 4. Global and continental datasets

| Dataset | Provider | URL | What it restricts or shows | Machine-readable | Access | Licence | Cadence | Quirks | Mark |
|---|---|---|---|---|---|---|---|---|---|
| Overture `transportation/segment` | Overture Maps Foundation (OSM) | `s3://overturemaps-us-west-2/release/<date>/theme=transportation/type=segment` | Classes `motorway` … `track`, `path`, `footway`, `bridleway`, `cycleway`, `steps`, `pedestrian`; `access_restrictions` with `access_type` `allowed`/`denied`/`designated` and `when` {`during` (opening hours), `heading`, `using` (`as_customer`, `at_destination`, `to_deliver`, `to_farm`, `for_forestry`), `recognized` (`as_permitted`, `as_private`, `as_disabled`, `as_employee`, `as_student`), `mode` (`vehicle`, `motor_vehicle`, `car`, `foot`, `bicycle` …), `vehicle` dimensions}; `road_surface`; `subclass` (`driveway`, `parking_aisle`, `sidewalk` …) | Yes (GeoParquet) | Anonymous S3 | ODbL 1.0 | Monthly | **No `source_tags`** on segments; OSM `access=private` vs `destination` vs `permissive` only via the normalised `when` fields | V (schema) |
| Overture `base/infrastructure` | Overture (OSM) | same bucket, `theme=base/type=infrastructure` | `barrier` (`gate`, `lift_gate`, `swing_gate`, `kissing_gate`, `cycle_barrier` …), `parking`, `parking_entrance`, `pier`; with `source_tags` (so `access`, `locked` survive, U) | Yes | Anonymous S3 | ODbL | Monthly | Gates are points, not linked to segments | V (schema) |
| Overture `base/land_use` | Overture (OSM) | same bucket | `national_park`, `nature_reserve`, `protected`, `strict_nature_reserve`, `wilderness_area`, `species_management_area`, `aboriginal_land`, `military`, `danger_area` … | Yes | Anonymous S3 | ODbL | Monthly | OSM boundaries are uneven; not an official source | V (schema) |
| Overture `base/water` | Overture (OSM) | same bucket | Rivers and streams with `source_tags` (in use for waterfalls, `external.py:91-111`) | Yes | Anonymous S3 | ODbL | Monthly | Whether `canoe=*` survives in `source_tags` is U | V (schema) |
| OSM `canoe=*`, `portage=*`, `whitewater=*` | OSM community | OSM wiki `Key:canoe`, `Key:portage`, `Key:whitewater` | `canoe=yes/designated/permissive/private/no` (access); `canoe=put_in/egress`; `portage=designated/yes/permissive`; `whitewater=put_in/egress/…` (widely used because of OsmAnd) | Yes | via Overture or OSM extracts | ODbL | Continuous | Sparse; unresolved tagging debates | S |
| **WDPA / WD-OECM** (Protected Planet) | UNEP-WCMC, IUCN | `protectedplanet.net` | Protected areas worldwide, IUCN category, designation | Yes | Download (account terms) | **Restricted**: commercial use (including derivative works) needs written permission; "If you wish to provide a service through which the WDPA … Data are downloadable or otherwise made available for redistribution you must contact … for permission"; online use must link to the source; citation required | Monthly | The site's JSON data are downloadable, so publishing WDPA polygons needs permission. Use national sources instead. | S |
| Natura 2000 | EEA | `eea.europa.eu` datahub | FFH (SCI/SAC) and SPA polygons, Standard Data Forms | Yes | Open | EEA reuse policy, CC BY 4.0 (U) | Yearly ("end-YYYY" release) | No paddling rules; a trigger for rules, not a ban | U |
| CDDA (nationally designated areas) | EEA | `eea.europa.eu` datahub | NSG, LSG, CHKO, NPR … for Europe | Yes | Open (some countries' geometry restricted, U) | EEA reuse, CC BY 4.0 (U) | Yearly | National designation codes differ | U |
| UNESCO World Heritage boundaries | UNESCO WHC | `whc.unesco.org` | WH properties and buffer zones | Yes (KML, U) | Open | Terms U | Irregular | Plans of management hold the rules | U |
| Ramsar sites | Ramsar Sites Information Service | `rsis.ramsar.org` | Wetlands of international importance | Yes (U) | Open | Terms U | Irregular | Rarely relevant to whitewater | U |

There is no global or EU dataset of paddling rules. All rule data are national, regional or community.

## 5. Pilot countries

### 5.1 Australia — [`countries/australia/08-access-law.md`](countries/australia/08-access-law.md)

**Unverified checklist** (no source reachable in this session).

| State | Key access instrument | Hard no-go zones | Parks | Recreational liability |
|---|---|---|---|---|
| NSW | Crown Land Management Act 2016; beds of many non-tidal rivers kept by the Crown (U) | **WaterNSW Special Areas, Schedule 1** (Water NSW Regulation 2020) | NPW Act 1974; wild rivers | Civil Liability Act 2002 ss 5L-5M |
| Victoria | Licensed Crown water frontages open for recreation and (since about 2021) camping (Land Act 1958) | **Melbourne closed water-supply catchments** | National Parks Act 1975; Heritage Rivers Act 1992 | Wrongs Act 1958 Part X |
| Queensland | Land Act 1994; Water Act 2000 | Some storage catchments | Nature Conservation Act 1992; Wet Tropics plan | Civil Liability Act 2003 s 19 |
| Tasmania | Crown Lands Act 1976 | Hydro Tasmania areas (partly) | TWWHA Management Plan 2016 (Franklin) | Civil Liability Act 2002 s 20 |
| South Australia | Crown Land Management Act 2009 | SA Water reserves (partly opened) | NPW Act 1972 | Civil Liability Act 1936 |
| Western Australia | Land Administration Act 1997 | **PDWSA reservoir protection and prohibited zones** | CALM Act 1984 | Civil Liability Act 2002 ss 5H-5J |

Datasets: CAPAD (CC BY 4.0, U) instead of WDPA; state tenure (Qld DCDB, Tas LIST, Vicmap, NSW Spatial
Services); WaterNSW Special Areas; WA DWER-033 (PDWSA); park-alert feeds (U). Aboriginal heritage
registers are restricted: do not use them.

### 5.2 Germany — [`countries/germany/08-access-law.md`](countries/germany/08-access-law.md)

| Level | Instrument | Mark |
|---|---|---|
| Federal | § 25 WHG (common use as Land law allows), § 5 WaStrG (federal waterways; NSG and NP rules by federal ordinance), §§ 23-24 BNatSchG (NSG, NP), § 59 (entering the countryside), **§ 60 (own risk)** | V |
| Bayern | Art. 18 BayWG (common use incl. small unpowered craft; Abs. 3: Kreisverwaltungsbehörde restricts by ordinance, general order or single order); Art. 27 BayNatSchG | S |
| Other Länder | Each water law's Gemeingebrauch section; Untere Wasserbehörde; NSG-VO | U |
| Examples | Ammer (gauge Peißenberg, 9:00-17:30, max 5 boats; 2014); Wiesent (ordinance 2005/2008, rental cap, VG Bayreuth 2022, BayVGH 2024); Fränkische Saale (general order 9 Feb 2024 for falling trees; BayVGH 8 CS 24.676 of 24.07.2024; revoked 08.05.2025, [V 2026-11-29]); Pegnitz (< 140 cm at Lederersteg banned; HND level ≥ 2 banned); Marienklause (ban) | S |

Datasets: the DKV database (Gewässerinfo, eFB "Befahrungsregeln"; codes BV and UV; not open, U); BKV and
KV NRW PDFs; Amtsblätter; BfN and Länder protected areas (dl-de or CC BY, U); PEGELONLINE and Länder gauges.

### 5.3 Czechia — [`countries/czechia/08-access-law.md`](countries/czechia/08-access-law.md)

**Unverified checklist** (no source reachable in this session).

| Level | Instrument | Mark |
|---|---|---|
| Water and navigation | Water Act 254/2001 Sb. § 6 (general use, restrictable); Inland Navigation Act 114/1995 Sb. | U |
| Land | ZOPK 114/1992 Sb. § 63 (free passage, with exceptions); Forest Act 289/1995 Sb. § 19-20 | U |
| Protected areas | ZOPK § 16-19 (NP conditions, zones, quiet zones, visitor rules), § 26 (CHKO), §§ 34-36 (reserves) | U |
| National parks | Šumava (Vydra, Otava, Teplá Vltava: stretch, season, gauge), Krkonoše (Labe, Úpa), České Švýcarsko (Kamenice gorges), Podyjí (Dyje below Vranov) | U |
| Liability | Civil Code §§ 2898, 2900, 2950 | U |

Datasets: AOPK ČR open data (ZCHÚ, zones, quiet zones, Natura 2000; CC BY 4.0, U); ÚSOP texts; ČÚZK
parcels and ZABAGED; DIBAVOD river km; ČHMÚ gauges; Povodí release calendars; raft.cz.

### 5.4 Comparison

| | New Zealand | Australia | Germany | Czechia |
|---|---|---|---|---|
| Paddling on the river | Broadly fine | Broadly fine; non-tidal navigation right unclear (U) | Common use, restrictable locally | General use, restrictable; NP rules (U) |
| Crossing land to the river | No right; public strips patchy | No right; Crown frontages and roads (U) | Betretungsrecht for open countryside (V federal) | Free passage with exceptions (U) |
| Seasonal and gauge rules | Practically none | Rare (U) | Common | Common in NPs (U) |
| Hard no-go zones | Hydro zones; wilderness (aircraft) | **Water-supply special areas** | NSG and NP bans, drinking-water reservoirs | NP closed stretches (U) |
| Machine-readable rules | None | Some no-go polygons (U) | None open | None |
| Publisher injury risk | Very low (ACC) | Moderate (U) | Moderate; disclaimer partly void | Moderate; disclaimer void, free info limited (U) |

## 6. Gotchas and traps

1. **Unlisted is not unexplored.** Closed rivers drop out of guides, so the model's top "new leads" in
   Germany and Czechia will include banned nature-reserve gorges, and in NSW and Victoria the water-supply
   special areas. Apply the legal mask before `ml audit` and before Top rivers.
2. **"No rule found" is not "open".** Default to `not_checked`.
3. **WDPA cannot go into the site's data files** without UNEP-WCMC permission (S). Use CAPAD, BfN/Länder,
   AOPK and EEA data.
4. **The NZ private rule reads only `denied`.** Destination traffic (German "Anlieger frei"), farm and
   forestry exceptions and permissive access come as `denied` plus `allowed` with `using` or
   `recognized`. The NZ code turns these into private roads (encoding U; check sample rows).
   *Checked and fixed 2026-11-30 (rf-hyg.14):* in NZ data `access=private` and `access=destination` come as a lone
   `allowed` rule (no `denied` before it), so the old rule called them public roads. `external.access_class` now
   reads them as `restricted`; see `docs/data-sources.md`, "Road access classes".
5. **Conditional access is skipped.** Seasonal closures in `when.during` stay "road" (kept on purpose in the 2026-11-30 rule).
6. **Overture segments carry no OSM tags** (V), so `tracktype`, `4wd_only` and `seasonal` are lost. Gates
   and parking come from `base/infrastructure`.
7. **A track means different things.** NZ and AU: a 4WD or forestry road. DE and CZ: a farm or forest
   track you may walk but not drive.
8. **Distances are from any point of the reach**, ignoring the bank, tenure and gorge walls. Do not
   present them as access routes.
9. **Rules are bank-specific, time-specific and user-specific** (Wiesent left bank 17-21; rental caps;
   commercial bans). One status per reach is not enough: keep the rule record and show its summary.
10. **Rules go to court** and get stayed or revoked (Fränkische Saale, 2024-2025). Store `status` and `checked_on`.
11. **Gauge rules depend on gauge datums and units.** A gauge zero change shifts the threshold. Some
    staff gauges have no live data.
12. **Rule geometry is textual** ("from the bridge at X to the weir at Y", river km). Placing rules needs
    names and stationing from the hydrography axis, and manual checks.
13. **Names differ** between rule sources, maps and guides (the DKV warns of this, S).
14. **Water-supply special areas look perfect for the model**: remote, steep, wet, roadless. They carry
    fines (AU, U).
15. **Wilderness areas** (NZ) forbid aircraft landings. A lead that needs a helicopter there is not
    accessible (U).
16. **Cultural restrictions** (rāhui; Traditional Owner requests) are not in datasets, and restricted
    registers must not be used. Showing a precise "culturally closed" point can itself cause harm.
17. **Publishing can provoke bans.** The Wiesent dispute grew from paddler numbers. Leads on sensitive
    rivers may harm access for everyone.
18. **Disclaimers do not travel.** "No liability for injury or death" is void in German standard terms
    and disregarded under the Czech Civil Code (U for both). NZ's ACC bar has no equivalent elsewhere.
19. **Legal notices.** A site aimed at German users may need an Impressum (U). That means publishing a
    name and address.
20. **Product liability from 9 Dec 2026** (EU 2024/2853, U): software is a product. Free, open-source,
    non-commercial software is excluded, and information content is not a product, but check if the site
    ever takes money.
21. **Rule sources are copyrighted** (DKV, BKV, guides). Summarise in our own words and link, as the NZ
    site does for packraftingtrips.nz (`credits.js:71-73`). Official texts (Amtsblatt, ordinances) are
    usually free of copyright (§ 5 UrhG in Germany, U).
22. **Border rivers** (Dyje/Thaya, Kirnitzsch/Křinice, Our/Sauer) fall under two legal systems.
23. **Locked gates** turn tracks into non-access (AU management trails; water catchments).
24. **Language.** German and Czech rule texts; machine translation can flip "permitted" and "prohibited".
    Keep the original text and a human check.
25. **This report's own limits.** Most AU, CZ and Länder rows are U. Do not ship a closure layer built
    from this report without the verification pass.

## 7. Open questions for the project owner

1. **Mask policy:** remove closed and no-go reaches from new leads only (like the hydro mask), or also
   hide them from the map?
2. **Default status** for unchecked rivers in DE, CZ and AU: `not_checked` (recommended) or `open`?
3. **Rule data source:** ask the DKV, the NP administrations (Šumava, KRNAP) and the state agencies for
   data or licences, or build the rule tables by hand from official texts?
4. **Pilot scope:** which region first? The legal work per region is the bottleneck. Suggested: one
   German Land (Bayern), NP Šumava, and one Australian state (NSW or Victoria).
5. **Legal review:** have a lawyer in each country review the disclaimer and the rule summaries before
   launch?
6. **Legal notice:** publish an Impressum (name and address) for Germany?
7. **Commercial status:** will the site ever take money (donations, ads, sponsors)? This decides the WDPA,
   CC BY-NC and product-liability questions.
8. **Live gauges:** should the site read gauges to say "within the gauge rule now", or only link them?
9. **Cultural restrictions:** how should rāhui and Traditional Owner requests be handled: a generic note,
   or listed areas agreed with the owners?
10. **Access network:** fix the NZ classification gaps (`allowed` overrides, conditional access, gates,
    parking) first, so all countries share one rule?
11. **Sensitive rivers:** hold back leads on rivers where conservation conflicts are active, even if
    paddling is legal?
12. **Translations:** translate the whole site, or only the disclaimer and rule summaries?

## 8. Sources (accessed 2026-11-29)

Project files (V): `src/river_finder/external.py`, `src/river_finder/webdata.py`,
`src/river_finder/web/pages/map/80-access.js`, `src/river_finder/web/pages/map/60-detail.js`,
`src/river_finder/web/core/credits.js`, `src/river_finder/web/README.md`, `src/river_finder/web/pages/top/top.js`,
`docs/PLAN.md`, `docs/data-sources.md`, `docs/hydro.md`, `labels/guide_research.json`, `data/nz/access.gpkg`,
`.beads/memories.jsonl`.

Fetched (V):
- Overture schema (main branch): <https://raw.githubusercontent.com/OvertureMaps/schema/main/schema/transportation/segment.yaml>, <https://raw.githubusercontent.com/OvertureMaps/schema/main/schema/base/infrastructure.yaml>, <https://raw.githubusercontent.com/OvertureMaps/schema/main/schema/base/land_use.yaml>, <https://raw.githubusercontent.com/OvertureMaps/schema/main/schema/base/water.yaml>, <https://raw.githubusercontent.com/OvertureMaps/schema/main/schema/base/defs.yaml>
- WHG, BNatSchG, WaStrG (GitHub mirror of gesetze-im-internet.de): <https://raw.githubusercontent.com/bundestag/gesetze/master/w/whg_2009/index.md>, <https://raw.githubusercontent.com/bundestag/gesetze/master/b/bnatschg_2009/index.md>, <https://raw.githubusercontent.com/bundestag/gesetze/master/w/wastrg/index.md>

Search extracts (S):
- Protected Planet terms: <https://protectedplanet.net/c/terms-and-conditions>; Earth Engine WDPA listing: <https://developers.google.com/earth-engine/datasets/catalog/WCMC_WDPA_current_polygons>
- OSM wiki: <https://wiki.openstreetmap.org/wiki/Key:canoe>, <https://wiki.openstreetmap.org/wiki/Key:portage>, <https://wiki.openstreetmap.org/wiki/Key:whitewater>, <https://wiki.openstreetmap.org/wiki/Tag:canoe=put_in>
- *Winter v. G.P. Putnam's Sons*, 938 F.2d 1033 (9th Cir. 1991): <https://law.resource.org/pub/us/case/reporter/F2/938/938.F2d.1033.89-16308.html>
- Austrian OGH 2 Ob 45/00g: <https://www.ris.bka.gv.at/Dokumente/Justiz/JJT_20001207_OGH0002_0020OB00045_00G0000_000/JJT_20001207_OGH0002_0020OB00045_00G0000_000.html>
- NZ, German and other sources: see each country file.

Not reachable in this session (to verify): `docs.overturemaps.org`, `protectedplanet.net` (full terms),
`eea.europa.eu`, `eur-lex.europa.eu` (Directive (EU) 2024/2853), and the national sources in the country files.
