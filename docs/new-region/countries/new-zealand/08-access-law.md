# 08 Access, land and paddling law: New Zealand (reference)

Axis 08 of the new-region playbook, New Zealand file. It records what the live site uses for access and
what the law says, so that the other country files have a reference to compare against. Main axis report:
[`../../08-access-law.md`](../../08-access-law.md).

- Researched: 2026-11-29. **Not legal advice.** This is a research summary for a software project. It is
  not a legal opinion. Check the current law and any closures with the responsible authority before you
  rely on it.
- Verification marks used in the tables: **V** = checked in this session against the primary text or the
  project's own code and data; **S** = taken from a search-result extract of an official or secondary
  page (the page itself could not be opened); **U** = **UNVERIFIED**: from background knowledge, not
  checked in this session. The session's web-search budget ran out and most legal hosts were blocked, so
  many legal rows are **U**. A verification pass needs `legislation.govt.nz`, `herengaanuku.govt.nz`,
  `doc.govt.nz` and `data.linz.govt.nz` allowed.

## 1. What the NZ site uses today (code)

| Piece | Where | What it does | Lesson for other countries |
|---|---|---|---|
| Access classes | `src/river_finder/external.py:45-49` | Overture `transportation/segment`, subtype `road` only. `road` = motorway … service + unknown; `track` = `track`; `foot` = path, footway, bridleway, steps, cycleway, pedestrian | The classes are OSM highway classes, not legal access. `track` mixes public 4WD roads, forestry roads and farm tracks. |
| Private rule | `external.py:53`, `:114-121` (`_private`) | A road-class segment becomes `track` when it has an `access_restrictions` entry with `access_type = denied`, no `when.during`, no `when.heading`, and a motor mode (none, `motor_vehicle`, `vehicle`, `car`; `motorcar` is not an Overture mode) | It reads only the `denied` entry. It does not check later `allowed` entries (`using: at_destination`, `to_farm`, `for_forestry`; `recognized: as_permitted`). It also skips conditional (`during`) closures. See section 5. **Fixed 2026-11-30 (rf-hyg.14):** `external.access_class` reads `allowed` exceptions and adds a `restricted` class (private, permit-only, destination); see docs/data-sources.md, "Road access classes". |
| Columns read | `external.py:155-156` | `subtype, class, names, access_restrictions, sources, geometry, bbox` | Overture segments have **no `source_tags`**. The schema has no `osmPropertiesContainer` for segments (V: `OvertureMaps/schema` `transportation/segment.yaml`, main branch, 2026-11-29). So OSM `tracktype`, `4wd_only`, `smoothness`, `sac_scale`, `seasonal` and gates on ways are not available. Only `access_restrictions`, `road_surface`, `road_flags` and `subclass` are. |
| Distances | `external.py:176-187` (`reach_access`) | Nearest line of each class to **any point** of the reach line, capped at `MAX_DIST` 20 km (`:50`) | Distance is "as the crow flies" to the reach. It is not a legal route, it ignores land tenure, and it ignores which bank. |
| Viewer blob | `external.py:313-326` | 3 × uint16 (10 m units) + uint8 falls count + uint8 tallest fall | Easy to extend with a status byte per reach (see main report section 1). |
| Map lines | `src/river_finder/webdata.py:318-361` (`access_lines`) | Drops unnamed `service` roads and unnamed footways that are not `path`/`bridleway`; merges same-name lines; `major` flag for motorway to secondary | The distances still use every foot line, including urban footways and sidewalks (`reach_access` does not filter them). |
| Map layer and popups | `src/river_finder/web/pages/map/80-access.js:8`, `:103-104` | Labels "Road", "4WD or private road", "Walking track". Popup notes: "Closed to the public or 4WD only in OpenStreetMap: check access and permission before using it." / "Walking track … Check DOC for closures" | The labels and the link to DOC are NZ-specific. Germany, Czechia and Australia need their own wording (main report section 3.3). |
| River details | `src/river_finder/web/pages/map/60-detail.js:83-87` | "Road access" (from the top · from the bottom), "Nearest foot track", "Mapped waterfalls" | No legal status, tenure or closure rows. |
| Disclaimer | `src/river_finder/web/core/credits.js:123-135`; `README.md:16-25` | "It does not say that any river is safe, runnable or open to the public." "Check access, land ownership and permission before crossing private land" (`:130`). The liability sentence excludes all liability (`:133`). | In NZ this is low-stakes because of the ACC bar (section 2). In the EU it partly does not work (main report section 3.4). |
| Credits | `credits.js:64-66`, `:97` | ODbL credit "© OpenStreetMap contributors, Overture Maps Foundation" | Keep the same credit in every country. |
| Ranking rule | `docs/PLAN.md:476` | "Access never enters a ranking. Road and track distances stay information for the person reading the map." | Keep it. A **legal closure** is not access cost, though. Treat it like the hydro mask (next row). |
| Exclusion precedent | `docs/hydro.md:20-26`, `:145-151`; `src/river_finder/web/README.md:177-191`; `web/pages/top/top.js:14-17` | Hydro classes in `[audit] exclude` never start, join or bridge a lead. Top rivers files them under "Hydro-affected" instead of "New leads". | This is the pattern to reuse for "Closed to paddling" (main report section 3.3). |
| Planned, not built | `docs/data-sources.md:105-107` | LINZ Topo50 roads; "DOC Public Conservation Land: access and land-tenure flags" | NZ has no tenure layer either. |
| Guide access notes | `labels/guide_research.json` (`put_in_description`, `access_type`, `tags`) | `access_type`: roadside/short shuttle 175, walk-in 125, multi-day 56, heli 38 (of 339 sections) | **26 of 339** researched sections mention landowner permission, fees, permits or closures (V, counted 2026-11-29). Examples: Tuakopai "Contact landowner first (fee per person)"; Mohaka "ask permission first" at Te Hoe Station; Polnoon Burn "Branches Station pastoral lease (station permission required)"; Arthur "DOC permit needed (didymo)"; Kaituna "Reopened after 2019 closure". So access law matters in NZ too. It is just not in the data model. |

Measured on `data/nz/access.gpkg` (Overture 2026-10-21.0, 759,076 lines; V, 2026-11-29):

| OSM class | → road | → track | → foot |
|---|---:|---:|---:|
| service | 205,198 | 1,490 | |
| residential | 117,761 | 548 | |
| unclassified, tertiary, secondary | 100,288 | 478 | |
| motorway, trunk, primary | 22,180 | 188 | |
| living_street, unknown | 31,458 | 414 | |
| track | | 54,444 | |
| footway / path / cycleway / steps / pedestrian / bridleway | | | 163,750 / 30,847 / 20,435 / 8,775 / 552 / 270 |

So 3,118 of 480,003 road-class segments (0.65 %) were reclassified as closed or private. The 188 on
motorways, trunk and primary roads are suspicious (probably `access=no` with a later
`motor_vehicle=yes`, or a pedestrian restriction coded without a mode; **U**, not inspected). Only 8 % of
foot lines and 10 % of tracks are named.

## 2. Legal position (summary)

| Topic | Rule | Basis | Mark |
|---|---|---|---|
| Being on the water | No statute gives a general public right to paddle every river. In practice, paddling on rivers is not challenged. Access over land is the issue. | Herenga ā Nuku guidance | S |
| Riverbed ownership | The beds of **navigable** rivers are vested in the Crown. | Coal-mines Act Amendment Act 1903 s 14; preserved by Resource Management Act 1991 s 354 (U) | S (s 14), U (s 354) |
| Which stretches | The vesting covers only the navigable stretches of a river. Non-navigable stretches stay with the riparian owner. | *Paki v Attorney-General* [2012] NZSC 50; *Paki* [2014] NZSC 118 | S |
| Non-navigable beds | The riparian owner is presumed to own the bed to the middle line (*usque ad medium filum aquae*). There is "unlikely to be public access to that half of the riverbed where the riverbank is private". | Common law; Herenga ā Nuku | S |
| Māori customary rights | The Coal-mines Acts may not have extinguished Māori customary rights to the beds of navigable rivers. | Court of Appeal (*Whakatōhea*), cited by Herenga ā Nuku | S |
| Crossing private land | No general right to roam. Entering after a warning to leave or to stay off is an offence. | Trespass Act 1980 ss 3-4 | U |
| Marginal strips ("Queen's Chain") | A 20 m strip is reserved from the water's edge when Crown land next to the sea, a lake of 8 ha or more, or a river or stream averaging 3 m or more in width is sold or disposed of. Strips can be fixed or moving. They are not continuous: many titles granted before 1892 have none. | Conservation Act 1987 Part 4A, s 24 | U |
| Esplanade reserves, strips, access strips | Councils take 20 m esplanade reserves or strips on subdivision (allotments under 4 ha next to rivers at least 3 m wide), unless a rule waives it. Access strips can be negotiated. | Resource Management Act 1991 ss 229-237H (s 230) | U |
| Unformed legal roads ("paper roads") | Legal roads that were never built. The public has the same right of passage as on any road, but fences and gates are common. | Common law; Local Government Act 1974 Part 21 | U |
| Walking access agency | The Walking Access Act 2008 set up the Walking Access Commission. It is now **Herenga ā Nuku Aotearoa, the Outdoor Access Commission**. Its map is still called **WAMS**. WAMS is incomplete: in Nelson, more than 4,000 esplanade strips are registered on titles but fewer than 1,000 are shown. The Commission estimates WAMS shows two-thirds to three-quarters of public access, and aims for 95 %. | Walking Access Act 2008; Herenga ā Nuku news posts | S |
| Public conservation land | The public has freedom of entry and access to national parks, subject to conditions and restrictions. | National Parks Act 1980 s 4(2)(e); Conservation Act 1987 | U |
| Commercial use and aircraft | Commercial activities on conservation land need a concession; heli operators hold them. Aircraft land only at authorised sites. **Wilderness areas** (for example Olivine; Hooker/Landsborough) allow no aircraft landings, vehicles or structures. | Conservation Act 1987 Part 3B; General Policy for National Parks 2005; Conservation General Policy 2005; park management plans | U |
| Crown pastoral leases (high country) | The leaseholder controls access except where public access easements exist. Guide example: Polnoon Burn. | Crown Pastoral Land Act 1998 (amended 2022) | U |
| Māori land | Māori freehold land (about 1.4 M ha, about 5 % of NZ) is private. Access needs the owners' or trustees' permission. Wāhi tapu sites may be culturally restricted. | Te Ture Whenua Māori Act 1993 | U |
| Rāhui | A customary temporary closure (for example after a drowning). It is not a statute but is widely respected. Statutory backing exists for fishing only. | Tikanga; Fisheries Act 1996 ss 186A-186B (fishing) | U |
| Navigation safety | Regional councils make navigation safety bylaws (lifejackets, speed, some rafting rules). Commercial rafting follows Maritime Rules Part 82, jet boats Part 81. | Maritime Transport Act 1994 s 33M; Maritime Rules | U |
| Biosecurity | Didymo: Check, Clean, Dry. DOC asks for a permit for the Arthur River on the Milford Track. | Biosecurity Act 1993; DOC; guide record | V (guide), U (law) |
| Seasonal and gauge rules | No statutory minimum-gauge or nesting-season paddling rules are known for recreational paddlers. There are hydro exclusion zones near intakes and spillways, and scheduled releases. | Hydro operators (cross-axis: dams and hydro) | U |
| Liability for injury | Personal injury covered by ACC cannot be sued for compensatory damages ("arising directly or indirectly out of personal injury"). Exemplary damages remain possible. | Accident Compensation Act 2001 s 317 (bar), s 319 (exemplary); *Couch v Attorney-General* (Supreme Court, 2010; citation [2010] NZSC 27 is U); *Donselaar* (CA) | S |
| Consumer law | The Fair Trading Act 1986 and the Consumer Guarantees Act 1993 apply "in trade". A free, non-commercial site is outside them. | — | U |
| Adventure activity rules | The Health and Safety at Work (Adventure Activities) Regulations 2016 apply to commercial operators, not to a free information site. | HSWA 2015 | U |

**What this means for River Finder in NZ:** being on the water is broadly fine, and the publisher's
injury liability is close to nil because of the ACC bar (exemplary damages need outrageous conduct). The
real risks are (a) sending people across private, Māori or pastoral-lease land without permission, (b)
leads in wilderness areas where the only practical access (helicopter) is not allowed, and (c) rāhui. The
other countries reverse this: liability is higher and paddling itself can be illegal.

## 3. Datasets

| Dataset | Provider | URL | What it restricts or shows | Machine-readable | Access | Licence | Cadence | Mark |
|---|---|---|---|---|---|---|---|---|
| **In use:** Overture `transportation/segment` (OSM) | Overture Maps Foundation | `s3://overturemaps-us-west-2/release/2026-10-21.0/` | Road, track and foot classes; `access_restrictions` (`allowed/denied/designated`; `when`: `during`, `heading`, `using`, `recognized`, `mode`, `vehicle`); `road_surface`; `subclass` (`driveway`, `parking_aisle` …) | Yes (GeoParquet) | Anonymous S3 | ODbL 1.0 | Monthly | V |
| Overture `base/infrastructure` | Overture | same bucket | `barrier` subtype: `gate`, `lift_gate`, `swing_gate`, `kissing_gate` …; `parking`, `parking_entrance`; with `source_tags` | Yes | Anonymous S3 | ODbL | Monthly | V (schema) |
| Overture `base/land_use` | Overture | same bucket | Classes `national_park`, `nature_reserve`, `protected`, `wilderness_area`, `aboriginal_land`, `military`, `danger_area` … from OSM | Yes | Anonymous S3 | ODbL | Monthly | V (schema) |
| DOC Public Conservation Areas | Department of Conservation | DOC open data hub (ArcGIS) | Tenure and legal status (national park, conservation area, reserve classes); wilderness-area status inside them | Yes (shapefile, GeoJSON, FeatureServer) | Open | CC BY 4.0 | Irregular | U |
| DOC tracks, huts, campsites | DOC | DOC open data hub | Official tracks (better than OSM `path`), huts, campsites | Yes | Open | CC BY 4.0 | Irregular | U |
| DOC alerts (track and hut closures) | DOC | DOC API (`api.doc.govt.nz`) | Current closures and warnings | Yes (JSON) | Free API key | Terms to check | Live | U |
| WAMS / Herenga ā Nuku GIS | Herenga ā Nuku Aotearoa | `data-walkingaccess.opendata.arcgis.com`; WAMS | Public access land: marginal strips, esplanade reserves and strips, unformed legal roads, easements (about 2/3-3/4 complete) | Yes (ArcGIS hub), licence not confirmed | Open | Not confirmed | data.govt.nz harvest updated 2025-04-27 | S |
| NZ Primary Parcels | LINZ | `data.linz.govt.nz` | Parcel geometry and intent (road, hydro …); legal roads, including unformed ones | Yes | LDS key (Sean's works; see `.beads/memories.jsonl` `lds-key`) | CC BY 4.0 | Weekly | U |
| NZ Topo50 roads and tracks | LINZ | `data.linz.govt.nz` | Road centrelines and tracks (official, but no access status) | Yes | LDS key | CC BY 4.0 | Irregular | U (listed in `docs/data-sources.md:105`) |
| Māori land (Māori Land Online) | Māori Land Court | — | Māori freehold land blocks | Partial (web map) | Open web | Terms to check | Irregular | U |
| Regional navigation bylaws | 11 regional and unitary councils | Council websites | Lifejackets, speed, some river-specific rules | No (PDF) | Open | Crown copyright (NZ government copyright is often CC BY) | Irregular | U |
| Rāhui notices | Iwi and hapū; media; sometimes DOC or the council | — | Temporary closures | No | — | — | Ad hoc | U |

## 4. What the NZ site must show or hide

| Case | Now | Should be (if added) |
|---|---|---|
| Reach on public conservation land, marginal strip or esplanade reserve | Nothing shown | "Public access land at put-in" (DOC, WAMS); keep the distance rows |
| Put-in or take-out only over private, pastoral-lease or Māori land | Nothing shown, except a generic disclaimer bullet (`credits.js:130`) | "Access over private land: permission needed" (tenure layer) |
| Lead inside a wilderness area | Nothing shown | "Wilderness area: no aircraft landings, no vehicles" next to the access rows |
| Rāhui or DOC closure | Nothing shown | Show only if a reliable feed exists. Otherwise keep the bullet "check for rāhui and DOC alerts" in the disclaimer. |
| Hydro intake or spillway zone | Hydro mask (`docs/hydro.md`) | Already handled by the hydro axis |

## 5. Gotchas

1. `d_road_m` is the distance from any point of the reach to any road. It is not the distance to a legal
   put-in. It ignores the bank, private land between the road and the river, and gorges.
2. `service` roads (205,198) count as public roads, including farm and forestry roads with no access tag,
   and driveways (Overture `subclass: driveway`). So `d_road_m` is optimistic, and most so on farmland.
3. `_private()` ignores `allowed` overrides. A road with `access=destination` is likely encoded as `denied`
   plus `allowed` with `using: at_destination`, and it then becomes `track`. That is wrong legally, though
   rare in NZ (U: the encoding needs a check on real Overture rows).
4. Conditional and seasonal closures (`when.during`) are skipped, so the segment stays `road`.

   *Update 2026-11-30 (rf-hyg.14):* items 3 and 4 are fixed. Overture writes `access=private` as a lone
   `allowed` rule with `recognized: [as_private]` (45,796 NZ road segments) and `access=destination` as
   `allowed` with `using: [at_destination]`, with no `denied` before them, so the old rule called them
   public roads; they are now `restricted`. The 188 main-road "tracks" were mostly height and weight limits
   (`when.vehicle`). Time-window rules stay `road` on purpose. Numbers: docs/data-sources.md, "Road access classes".
5. All `highway=track` lines are shown as "4WD or private road". Many are public gravel roads or forest
   roads, and many forestry roads are private with no tag at all.
6. Foot distances include urban footways and sidewalks, so a reach in town looks well served.
7. Most NZ access constraints sit in guide text (26 of 339 sections), not in any dataset. A new region will
   have the same problem, so the known-runs axis should capture access notes as structured fields.
8. OSM rarely tags private land. Absence of `access=private` does not mean public.

## 6. Open questions for the owner (NZ)

1. Add DOC Public Conservation Areas and the Herenga ā Nuku layers (marginal strips, esplanade, paper
   roads) as a "public access land" layer and a per-reach flag? Licence and coverage need a check first.
2. Show Māori land? It matters for permission, but it may be sensitive. Ask iwi or Herenga ā Nuku how to
   present it.
3. Add a "Wilderness area: no aircraft landings" note for leads such as the Olivine?
4. Should the NZ disclaimer mention rāhui and DOC alerts explicitly?
5. Fix the two classification gaps (`allowed` overrides; conditional closures) in NZ before porting, so
   that every country shares one rule?
   *Done 2026-11-30 (rf-hyg.14): `external.access_class` is the shared rule; conditional closures stay `road`.*

## 7. Sources (accessed 2026-11-29)

Code and data (V): `src/river_finder/external.py`, `src/river_finder/webdata.py`,
`src/river_finder/web/pages/map/80-access.js`, `src/river_finder/web/pages/map/60-detail.js`,
`src/river_finder/web/core/credits.js`, `docs/PLAN.md`, `docs/data-sources.md`, `docs/hydro.md`,
`labels/guide_research.json`, `data/nz/access.gpkg`, `.beads/memories.jsonl` (`external-data`).

- Overture schema, transportation segment (V): <https://raw.githubusercontent.com/OvertureMaps/schema/main/schema/transportation/segment.yaml>
- Overture schema, base infrastructure and land use (V): <https://raw.githubusercontent.com/OvertureMaps/schema/main/schema/base/infrastructure.yaml>, <https://raw.githubusercontent.com/OvertureMaps/schema/main/schema/base/land_use.yaml>
- Herenga ā Nuku, "Access along rivers, lakes and the coast" (S): <https://www.herengaanuku.govt.nz/knowledge/rivers-lakes-and-coast/access-along-rivers-lakes-and-the-coast/>
- Herenga ā Nuku, "Roads, water margins and riverbeds: the law on public access" (S): <https://www.herengaanuku.govt.nz/assets/Publication/Files/ab089154d7/Roads-water-margins-and-riverbedsthe-law-on-public-accesselectronic.pdf>
- Herenga ā Nuku, FAQ 9 "Access along rivers" (S): <https://www.herengaanuku.govt.nz/assets/Publication/Files/d8b927a691/2016-06-31-NZWAC-FAQ-9-Access-along-rivers-WEB.pdf>
- Herenga ā Nuku, "What's missing on our maps?" (S): <https://walkingaccess.govt.nz/our-work/news/news/whats-missing-on-our-maps>
- Herenga ā Nuku, "How complete is the public access data shown on WAMS?" (S): <https://www.walkingaccess.govt.nz/news/news/how-complete-is-the-public-access-data-shown-on-wams/>
- Herenga ā Nuku, "WAMS is dead, long live WAMS" (S): <https://walkingaccess.govt.nz/our-work/news/news/wams-is-dead-long-live-wams>
- data.govt.nz harvest record "Herenga ā Nuku GIS data" (S): <https://catalogue.data.govt.nz/harvest/about/herenga-a-nuku-gis-data-walking-access>
- *Paki v Attorney-General* [2012] NZSC 50 (S): <https://courtsofnz.govt.nz/assets/cases/2012/2012-NZSC-50.pdf>; [2014] NZSC 118 (S): <https://courtsofnz.govt.nz/assets/cases/2014/2014-NZSC-118.pdf>
- *Couch v Attorney-General* (S): <https://www.courtsofnz.govt.nz/assets/cases/2010/sc-49-2006-susan-couch-v-the-attorney-general-civil-judgment.pdf>
- Mondaq, "High Court reaffirms New Zealand's stance on suing for personal injury" (S): <https://www.mondaq.com/newzealand/personal-injury/578886/high-court-reaffirms-new-zealands-stance-on-suing-for-personal-injury>
- Legislation (U, to verify on <https://www.legislation.govt.nz/>): Accident Compensation Act 2001; Conservation Act 1987; National Parks Act 1980; Resource Management Act 1991; Trespass Act 1980; Walking Access Act 2008; Te Ture Whenua Māori Act 1993; Maritime Transport Act 1994; Biosecurity Act 1993; Crown Pastoral Land Act 1998; Fisheries Act 1996.
