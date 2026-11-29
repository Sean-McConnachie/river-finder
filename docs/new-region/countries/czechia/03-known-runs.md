# Czechia: known runs, guidebooks and sources of new rivers (axis 03)

Standalone notes for Czechia on this axis: where the known runs come from, what each source holds, whether its terms
allow training labels and map display, where to look for new rivers, and the traps. Research date 2026-11-29. The NZ
reference is [../new-zealand/03-known-runs.md](../new-zealand/03-known-runs.md). The cross-country playbook is
[../../03-known-runs.md](../../03-known-runs.md).

**Evidence labels:** **V-s** = seen in a web-search result for the page on 2026-11-29 (the page itself could not be
opened from this session); **V-q** = direct Overpass API query on 2026-11-29; **UNVERIFIED** = background knowledge,
not checked in this session.

> **Coverage warning.** The session's shared web-search budget ran out before the Czech sources could be searched, and
> direct page fetches were blocked. Only the Rivermap, RiverApp and OpenStreetMap facts below were checked. Everything
> else in this file is UNVERIFIED background knowledge and is the first follow-up (open question 1).

## 1. Recommended sources and why

| Rank | Source | Why | Condition |
|---|---|---|---|
| 1 | **Rivermap Collaborative Section Database (RCSD)** (rivermap.org / rivermap.ch) | Openly licensed whitewater sections with start and end coordinates, grade, and gauge calibration. Region index: "Czech Republic" 58, Beskiden (CZ) 4, Böhmerwald 2, Waldviertel 2 (shared with Austria), about 66 in all; the index is about two years old. (V-s for the counts) | CC BY-SA 4.0 or ODbL extract; API key on request. The derived label file must be share-alike. |
| 2 | **raft.cz** (Czech paddling portal: river pages, "kilometráže", water levels, forum) | The main Czech community source; per-river km logs with weirs, put-ins and difficulty; gauge levels with paddleable ranges. (UNVERIFIED) | Terms not checked. Assume all rights reserved; **permission needed**. |
| 3 | **Printed "vodácký průvodce" and "kilometráž" guides** (per river basin), and the **Vodácký atlas** style map books | Complete river logs for touring rivers, incl. the whitewater stretches. (UNVERIFIED) | All rights reserved; EU database right. |
| 4 | **Český svaz kanoistů** (Czech Canoe Union, water-tourism section) | Event calendars, release events, possibly river lists. (UNVERIFIED) | Copyright. |
| 5 | Release calendars of the state river-basin companies (Povodí Vltavy, Povodí Labe, Povodí Odry, Povodí Moravy) | Release-only runs (`dam_release`). (UNVERIFIED) | Facts. |
| Test runs | Local paddlers | One to three unlisted runs held out. | Owner to arrange. |

Recommended plan: request a Rivermap API key and use its Czech sections as the first label set; ask raft.cz for
permission to use its whitewater river logs (WW II and up) as labels; add the river-basin release events as tagged
sections; verify all of this in a follow-up search session first.

## 2. Source table

| Name | URL | Coverage | Fields | Grade scale | Access / format | Terms: ML labels / map display | Activity | Evidence |
|---|---|---|---|---|---|---|---|---|
| Rivermap RCSD | https://rivermap.org/rcd.php ; https://rivermap.org/reuse.php ; https://api.rivermap.org/ ; index https://rivermap.org/mobile/ | CZ about 66 sections (index) | Start/end coordinates, river and section name, grade + spot grades, reference gauge and calibration, POIs | WW I-VI | CC BY-SA 4.0 extract; ODbL extract; API v2 with a key | Open licence (share-alike). Rivermap may change the licences without notice. | Active | V-s |
| RiverApp Czechia | https://www.riverapp.net/en/country/cz | Gauges (ČHMÚ and others) and community sections. One search summary said "4,000+ whitewater runs for Czechia", but RiverApp's own pages say 4,000+ sections *worldwide*: treat the Czech figure as wrong. | Grade, length, gradient, put-in/take-out | WW | App + web | Aggregator; imports Rivermap (CC BY-SA 4.0, unchecked) | Active | V-s |
| OpenStreetMap whitewater tags | https://overpass-api.de/api/interpreter | **64 ways with `whitewater:section_grade`, 87 nodes with `whitewater=*`** (2026-11-29) | Section grade, put-in, egress, rapids | 1-6 | Overpass / extracts | ODbL | Low-medium | V-q |
| raft.cz | https://www.raft.cz | Most Czech paddling rivers | River pages, "kilometráž" (km log: jez sjízdný / nesjízdný = weir runnable / not, bridges, camps, put-ins), "obtížnost" (difficulty), water levels with paddleable ranges, forum | ZWA-ZWC, WW I-VI | HTML | Not checked | Active | UNVERIFIED |
| Printed river guides ("vodácký průvodce", "kilometráž" booklets, river atlases) | | Touring rivers incl. whitewater stretches | River-km logs, weirs, difficulty, minimum levels | ZWA-ZWC, WW I-VI | Print | All rights reserved | Unknown | UNVERIFIED |
| Český svaz kanoistů (ČSK), water-tourism section | (kanoe.cz, UNVERIFIED) | National | Events, possibly river lists and release events | | HTML | Copyright | Unknown | UNVERIFIED |
| River-basin companies (Povodí Vltavy, Labe, Odry, Moravy) | | Dams; release notices for paddling events | Date, river, flow | | HTML | Facts | Unknown | UNVERIFIED |
| ČHMÚ water levels (hlásné profily) | | National gauges | Level, discharge | | Web | Cross-axis: flow | Active | UNVERIFIED |
| Canoe slalom and wildwater venues (natural and artificial) | | Natural venues on release rivers; artificial courses (e.g. Praha-Troja, České Vrbné, Roudnice nad Labem) | Venue | | | Exclude artificial courses from labels | Active | UNVERIFIED |

## 3. Lead sources for new rivers

| Source | What it gives | Constraint | Evidence |
|---|---|---|---|
| Rivermap contributor notes (CZ sections) | Recent notes | CC BY 4.0 | V-s (licence) |
| OSM `whitewater=*` nodes and graded ways not in Rivermap | Mapped sections (64 graded ways) | ODbL | V-q |
| raft.cz forum and trip reports | Recent descents, flood runs, closures | Manual only; copyright | UNVERIFIED |
| YouTube ("sjezd <řeka>", "prvosjezd", "kajak <řeka>") | Proof of descents | Manual only | UNVERIFIED |
| River-basin release calendars | Release-only runs | Facts | UNVERIFIED |
| National-park visitor rules (Šumava, Krkonoše, České Švýcarsko, Podyjí) | Which rivers are closed or limited by season or level | Cross-axis: access/law | UNVERIFIED |
| Mapy.com (Czech outdoor maps) water-sport layers | Put-ins and weirs on touring rivers | Terms not checked | UNVERIFIED |

## 4. Notes (all UNVERIFIED unless marked)

**Where the whitewater is.** Šumava (Vltava, Teplá Vltava, Vydra, Křemelná, Otava), the Vltava below Lipno
(Čertova stěna, a reach left short of water by the Lipno power scheme and run on releases), the Krkonoše and Jizera
Mountains (Úpa, Labe, Jizera, Jizerka, Kamenice, Smědá, Černá and Bílá Desná), the Orlické hory (Divoká Orlice), the
Jeseníky and Beskydy (Bílá Opava, Moravice below the Slezská Harta / Kružberk dams on releases, Desná, Ostravice),
and the Bohemian-Moravian highlands (Sázava at Stvořidla, Doubrava, Bobrůvka, Svratka). Rivermap's index has 58 + 4 + 2
+ 2 Czech sections (V-s).

**Grades.** Czech guides use ZWA, ZWB, ZWC (Zahmwasser, flatwater) and WW I-VI, often as ranges ("ZWC-WW I",
"WW II-III"). The current parser reads all ZW grades and "WW III" as NaN and "WW III-IV" as 4.0 (playbook §6, Q-a).
Most guide kilometres are ZW or WW I-II, so the owner's grade threshold decides how many labels remain.

**Weirs.** Most Czech rivers have many weirs (jezy), each logged as runnable or not (sjízdný / nesjízdný). A
"nesjízdný jez" is a man-made portage, not a terrain negative: flag it, and do not use it as a `not_runnable` label.

**Release runs.** Several Czech whitewater runs depend on dam releases for events (Vltava below Lipno, Moravice,
possibly the Labe below the Špindlerův Mlýn dam). Natural flood statistics describe none of them. Tag `dam_release`
(cross-axis: dams/hydro).

**Closures.** National parks restrict paddling by season and water level (Šumava on the upper Vltava; Krkonoše;
České Švýcarsko's Kamenice gorges are boat-tour sections). A closure is an access flag, not a negative label
(cross-axis: access/law).

**Names.** Czech names carry diacritics (č, ř, š, ž, ů, ě, á, í, é, ý) and grammatical case changes them in prose
("na Vltavě", "z Jizery"). Fork words are adjectives: Divoká / Tichá Orlice, Teplá / Studená Vltava, Bílá / Černá
Opava, Černá / Bílá Desná. They must be kept as fork words; the kind words "řeka" and "potok" must be stripped. The NZ
normaliser turns every accented letter into a space (`models._plain` maps only macrons). Use Unicode NFKD and a
Czech alias table. River names in the national water-body register may differ from the paddlers' names
(cross-axis: hydrography).

**Kilometre logs.** Czech guides locate everything by river kilometre (counted from the mouth). Convert with the
national river-km stationing if the hydrography axis finds one; otherwise digitise named bridges and weirs.

**Code changes needed before import:** a country bounding box in `research._lonlat` (Czech coordinates, lat 48.5-51.1,
lon 12.1-18.9, are never confused with each other); regions from config (kraje or river basins); a ZW/WW grade parser;
Czech kind and fork words; Unicode normalisation; mill-race (náhon) masking before snapping.

## 5. Gotchas

| # | Gotcha | Mitigation |
|---|---|---|
| 1 | Almost nothing Czech was verified in this session. | Follow-up search session before any decision. |
| 2 | Rivermap's open extract is share-alike, and Rivermap can change the licences. | Record licence and date per download. |
| 3 | EU database right on Czech guide databases (UNVERIFIED legal detail). | Permission from raft.cz and publishers. |
| 4 | Weirs everywhere; mill races beside them. | Hazard flags; canal masking before snapping. |
| 5 | Release-only runs. | `dam_release`; owner policy (playbook Q5). |
| 6 | National-park closures look like unlisted leads. | Access flag before ranking. |
| 7 | ZW-dominated guides; low-gradient WW I-II stretches below NZ's 10 m/km name-rule threshold. | Grade filter; no name-only placement. |
| 8 | Diacritics and case forms break name matching. | Unicode normalisation; alias table. |
| 9 | A search summary claimed "4,000+ whitewater runs for Czechia" on RiverApp; RiverApp's own text says 4,000+ worldwide. | Do not cite the Czech figure. |

## 6. Open questions

| # | Question |
|---|---|
| 1 | May a follow-up session search the Czech sources (raft.cz terms and coverage, Czech guide books, ČSK, river-basin release calendars, national-park rules)? |
| 2 | Will the owner request a Rivermap API key and ask raft.cz for permission? |
| 3 | Which grades count: WW II and up, or also WW I / ZWC? |
| 4 | Release-only runs (Čertova stěna, Moravice) as positives or not? |
| 5 | Can a Czech paddler name 1-3 unlisted runs as held-out tests? |

## 7. Sources (accessed 2026-11-29)

- Rivermap (search): https://rivermap.org/mobile/ ; https://rivermap.org/reuse.php ; https://rivermap.org/rcd.php ; https://api.rivermap.org/ ; https://www.it4paddlers.org/node/6
- RiverApp (search): https://www.riverapp.net/en/country/cz ; https://www.riverapp.net
- OpenStreetMap (query): https://overpass-api.de/api/interpreter , query `area["ISO3166-1"="CZ"][admin_level=2]; way["whitewater:section_grade"]; node["whitewater"]; out count;`, OSM base timestamp 2026-11-29T07:13:55Z
- raft.cz: https://www.raft.cz (not reached; UNVERIFIED)
