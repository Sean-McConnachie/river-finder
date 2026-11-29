# Australia: known runs, guidebooks and sources of new rivers (axis 03)

Standalone notes for Australia on this axis: where the known runs come from, what each source holds, whether its
terms allow training labels and map display, where to look for new rivers, and the traps. Research date 2026-11-29.
The NZ reference is [../new-zealand/03-known-runs.md](../new-zealand/03-known-runs.md). The cross-country playbook is
[../../03-known-runs.md](../../03-known-runs.md).

**Evidence labels:** **V-s** = seen in a web-search result for the page on 2026-11-29 (the page itself could not be
opened from this session); **UNVERIFIED** = background knowledge, not checked in this session.

## 1. Recommended sources and why

| Rank | Source | Why | Condition |
|---|---|---|---|
| 1 | **PaddleNSW Waterways Guide** (waterwaysguide.org.au) | The official, structured guide: waterways, "Sections" (trip suggestions) and "Access Points" as separate records, grades on a 1-6 scale, distances, launch and exit points. It holds the old *Canoeing Guide to New South Wales* (1990) and the *Canoeing Guide to Victoria* (6th ed.). Australian Canoeing endorses extending it to all states. (V-s) | **Written permission from PaddleNSW.** Content is "copyright © Paddle NSW Inc."; programmatic access "must be made through the ... API"; commercial use needs permission. (V-s) |
| 2 | **WikiRiver** (wikiriver.com) | Whitewater-specific section pages for NSW, Victoria and Queensland (Tasmania not seen): grade at medium water, gauge and level bands (minimum, low, medium, high), shuttle notes, trip reports. A "community based site with guides, water levels and maps of whitewater rivers in Australia". (V-s) | Operator and licence **not found**. Ask before any use beyond links. |
| 3 | **Rivermap / RiverApp / PeakFlows** | Rivermap's open extract is the only openly licensed section data seen, but its Australian coverage is unknown (UNVERIFIED). RiverApp and PeakFlows are aggregators. | Use only with a clear licence chain. |
| 4 | State and club material (Paddle Victoria, Canoe Tasmania, Paddle WA, Paddle Queensland, clubs) | Fills gaps, especially Tasmania and Queensland creeks. | Each its own copyright. |
| Test runs | Local paddlers | One to three unlisted runs held out (as NZ's Mangakarengorengo). | Owner to arrange. |

Recommended plan: ask PaddleNSW for the Waterways Guide sections with grade of 2 and up (fields only); ask the
WikiRiver operators for the same; add Hydro Tasmania release runs from its public calendar as `dam_release`
sections; use the rest as leads.

## 2. Source table

| Name | URL | Coverage | Fields | Grade scale | Access / format | Terms: ML labels / map display | Activity | Evidence |
|---|---|---|---|---|---|---|---|---|
| PaddleNSW Waterways Guide | https://www.waterwaysguide.org.au/ ; Policies https://www.waterwaysguide.org.au/Policies ; Copyright https://waterwaysguide.org.au/content/copyright | Starts in NSW; "there will be less information in other States, however it has started"; SA and WA canoe association logos on the home page. Count of sections not found. | Waterways, Sections (trips), Access Points; launch and exit points, distances, grades, facilities, hazards; whitewater pages name the Nymboida, Mann and Snowy | "Grade 1 to Grade 6", "a general guide only"; "the grade of a river may change with the level of flow"; the scale "is not linear, nor is it fixed" | Web pages per section (`/section-detail/<id>`) and access point (`/accesspoint-detail/<id>`); an API is mentioned ("all programmatic access must be made through the Waterways guide Management Application Programming Interface"); no export format found | "Unless otherwise indicated, all information contained in this website is copyright © Paddle NSW Inc." No copying, framing, modifying or distributing without consent beyond the Copyright Act 1968. "Mixed copyright": some pages belong to their contributors (e.g. one access point "copyright Brian Cork"). User contributions: one page says CC Attribution Non-Commercial Share Alike, another says CC BY-SA. "You may seek permission from the Waterways Guide Management to use the content commercially." **Labels and display: need permission.** | Pages several years old; some 2023 | V-s |
| Canoeing Guide to Victoria, 6th ed. (Victorian Amateur Canoe Association, ed. Alan Jones, 1988) | https://www.waterwaysguide.org.au/content/canoeing-guide-victoria-6th-edition-0 | All canoeable Victorian rivers with the grade of each rapid (forum description) | Rapids, grades | 1-6 | Hosted on the Waterways Guide | As above | Old | V-s |
| Canoeing Guide to New South Wales (1990) | via the Waterways Guide | NSW | Sections | 1-6 | Hosted on the Waterways Guide; reproduction rights reserved to Paddle NSW | As above | Old | V-s |
| WikiRiver | https://wikiriver.com/list/new-south-wales ; /list/victoria ; /list/queensland | NSW (regions such as Hunter, Canberra), Victoria (Mitta Mitta, Snowy, Tanjil, Yarra, Thomson, Rubicon, Dargo, Macalister, ...), Queensland (North Johnstone "5 (p)", Tully sections 2-4, Barron 3, Herbert). Tasmania not seen. | Section (put-in to take-out names), grade at medium water, gauge reading with level bands (minimum for kayaks), shuttle, trip reports | 1-6, "(p)" for portage | Web pages per section (`/<state>/<slug>`) | Operator, licence and terms not found. **Ask first.** | Live levels; active | V-s |
| RiverApp | https://www.riverapp.net | "Australia 1,371 water bodies"; BOM gauges; whitewater sections community-added | Grade, length, gradient, put-in/take-out | WW / 1-6 | App + web | Aggregator; imports Rivermap (CC BY-SA 4.0, quality not checked); own terms not read | Active | V-s |
| PeakFlows | https://peakflows.app/rivers/australia | 430+ curated rivers in 34 countries, incl. North Johnstone (Tung Oil) and Tully (Gorge) at Grade IV | Grade, live level, go/no-go | I-VI | App (Peak Media Limited) | ToS not found | New | V-s |
| Rivermap RCSD | https://rivermap.org/reuse.php | Australian coverage not seen in the region index (UNVERIFIED) | Start/end points, grade, gauge calibration | WW | CC BY-SA 4.0 / ODbL extracts; API key on request | Open licence | Active | V-s (licence), UNVERIFIED (AU coverage) |
| Paddle Australia and state bodies | https://paddle.org.au ; https://nsw.paddle.org.au ; https://vic.paddle.org.au | National and state | Events, release weeks, wildwater racing ("natural rivers containing class 2 to 4") | | HTML | Copyright | Paddle Victoria's downriver page "still under construction" | V-s |
| Hydro Tasmania water releases | https://www.hydro.com.au/water/water-releases/upcoming-releases | Mersey (below Rowallan), Forth, King River, Cataract Gorge (South Esk), Woodwards Canal | Dates, river | | HTML calendar | Facts; releases "voluntarily" met "when possible"; Hydro "reserves the right to cancel releases at any time" | 2026: Mersey and Forth off; King, Woodwards Canal and Cataract Gorge on (Tassie Whitewater Week); 2027 week eyed for 19-26 Jan | V-s |
| Hydro Tasmania Mersey-Forth Water Management Review (2026) | https://www.hydro.com.au/sites/default/files/2026-02/mersey-forth-water-management-review-report.pdf | Mersey and Forth | Water releases for canoeing and rafting | | PDF | Facts | 2026 | V-s |
| Tassie Whitewater Week reports | https://paddle.org.au/2026/02/23/tassie-whitewater-week-2026/ ; https://paddle.org.au/2021/02/25/tasmanian-paddle-week-2021/ | Tasmanian release runs: Cataract Gorge Grade 4-5; Upper Mersey Whitewater Course grade 3 | Grade, river | 1-6 | HTML | Copyright | Annual | V-s |
| *The Paddler's Guide to Victoria* (Scott Rawstorne, 2022) | https://www.collinsbooks.com.au/p/the-paddler-s-guide-to-victoria-revised-1st-edition-82-great-kayaking-canoeing-and-stand-up-paddling-destinations | 82 destinations, mostly flatwater | | | Book | All rights reserved | 2022 | V-s |
| RACV kayak guide to Victoria (2018) | https://www.racv.com.au/royalauto/travel/victoria/kayak-guide-victoria.html | Includes the King River below the Lake William Hovell spillway; Snowy at Grade III-IV | | | Article | Copyright | 2018 | V-s |
| Visit Gippsland rafting page | https://www.visitgippsland.com.au/do-see/nature-outdoors/boating-watersports/white-water-rafting | Mitta Mitta (grade 2-4, 16 km, Bundarra Bridge to Hinnomunjie Bridge); Thomson (grade 2, 19 km, Thomson Reservoir to Walhalla Road Bridge) | Grade, length, put-in/take-out names | 1-6 | HTML | Facts | Current | V-s |
| Operators and tourism (Tully, Barron, North Johnstone heli trips, Nymboida, Snowy, Mitta, Franklin) | e.g. https://www.cairnstourism.com.au/white-water-rafting-cairns/ ; https://www.rafting.com/australia/north-queensland/ ; https://www.nationalparks.nsw.gov.au/things-to-do/guided-tours/snowy-river-whitewater-adventure-tours ; https://www.raftingmag.com/franklin-river | Commercial runs | Grade, duration | Rafting class | HTML | Facts only | Current | V-s |
| Penrith Whitewater Stadium | https://www.sport.nsw.gov.au/penrithwhitewater/whats-on | Artificial course (Sydney 2000) | | | | Exclude from labels (artificial) | Active | V-s |
| Western Australia (DBCA Explore Parks, Paddle WA, Avon Descent levels) | https://exploreparks.dbca.wa.gov.au/activity/canoeing-and-kayaking ; https://www.wa.gov.au/service/natural-resources/water-resources/avon-descent-river-levels | Avon (Bells Rapids), Murray (Lane Poole Reserve), Collie, Blackwood, Harvey | Descriptions, seasonality | | HTML | Government copyright (licence UNVERIFIED) | Current | V-s |
| Acacia Canoes trip list (Brisbane) | https://sites.google.com/site/acaciacanoes/trip-preparation/white-water-trips/white-water-trip-details-1-0 | White-water trips within an hour of Brisbane | Levels, grades | 1-6 | Google Site | Copyright | Unknown | V-s |
| Clarence Canoe and Kayak Trail | https://wisdom-site-myclarencevalley-com.s3.amazonaws.com/uploads/2021/04/clarence-canoe-and-kayak-trail-section-4-.pdf | Nymboida / Mann system, "the largest whitewater trail in NSW" | Sections, access | 1-6 | PDF | Council copyright (licence UNVERIFIED) | 2021 | V-s |

## 3. Lead sources for new rivers

| Source | URL | What it gives | Constraint | Evidence |
|---|---|---|---|---|
| WikiRiver trip reports and level pages | https://wikiriver.com | Recent descents, levels on small creeks | Ask the operator | V-s |
| Packraft Australia | https://packraftaustralia.com.au/mitchell-river | Remote river trips (e.g. the Mitchell River, Victoria) | Copyright | V-s |
| bushwalk.com forum | https://bushwalk.com/forum/viewtopic.php?p=286652 | "Rivers to kayak in Victoria" threads; remote trips | Manual reading only | V-s |
| Canyoning forum (canyoning.org.au) | (named in a search result; URL not opened) | Blue Mountains and other gorges: steep, with water, but usually abseil canyons | Copyright; mostly unrunnable for kayaks | V-s (exists) |
| Club trip lists (MUMC, UQ Canoe Club, Whitehorse Canoe Club links) | https://www.mumc.org.au/trips/3768-friends-of-the-mitta-whitewater-weekend ; https://www.uqcanoeclub.net/ ; https://www.whitehorsecanoeclub.com/links.php | Club runs and grades | Copyright | V-s |
| Seabreeze and paddling.com forums | https://www.seabreeze.com.au/forums/Stand-Up-Paddle/SUP/White-waterriver-paddling?page=1 | River notes (e.g. Nymboida "Class III-IV", "Class V after heavy rain") | Manual only | V-s |
| Hydro Tasmania release calendar | https://www.hydro.com.au/water/water-releases/upcoming-releases | Release-only runs | Facts | V-s |
| Snowy Hydro, Goulburn-Murray Water, Melbourne Water release notices (Snowy, Tumut, Murray below Khancoban, Mitta below Dartmouth, Thomson) | (not searched) | Regulated runs | Facts | UNVERIFIED |
| YouTube / Vimeo ("<river> kayak", "creeking Australia") | | Proof of descents | Manual only | UNVERIFIED |
| Strava heatmap (water sports) | | Popular stretches | Login; no automated use; Strava API bans ML training (UNVERIFIED) | UNVERIFIED |
| BOM Water Data Online (gauges) | https://www.bom.gov.au/water/about/agencyDataAuxNav.shtml | Gauges on rivers with whitewater: a gauge with a kayak band on WikiRiver marks a paddled river | Creative Commons Attribution 3.0 Australia (V-s) | V-s |

## 4. Notes

**Regions.** Tasmania (west and north-west: Franklin, King, Mersey, Forth, Leven, Picton, Huon, Cataract Gorge on the
South Esk), the Great Dividing Range in NSW and Victoria (Nymboida, Mann, Barrington, Snowy, Murray, Mitta Mitta,
Thomson, King, Ovens, Kiewa, Rubicon, Macalister, Dargo) and Far North Queensland (Tully, Barron, North and South
Johnstone, Herbert) hold most of the whitewater (V-s for the named rivers; the grouping is UNVERIFIED). WA, SA and NT are
mostly seasonal: "most canoeing in Western Australia is done in our winter months from May to October"; the Harvey and
Collie are dam-fed (V-s, older DBCA article).

**Grades.** Australia uses grades 1-6 like NZ (PaddleNSW, V-s). WikiRiver writes "5 (p)" for a portaged grade 5,
which the current parser reads as NaN (see the playbook §6, Q-a). Grades are stated at medium water (WikiRiver, V-s).

**Release runs.** Tasmania's release runs are discretionary and change year to year (2026: no Mersey or Forth). Mark
them `dam_release` and decide whether to train on them (playbook Q5). Cross-axis: dams/hydro.

**Coordinates.** WikiRiver and operator pages name the put-in and take-out (bridges, reserves) without coordinates
(V-s). The Waterways Guide has access-point records, which probably carry coordinates (UNVERIFIED). Expect to digitise
put-ins from named bridges, as NZ did for rf-bl3.

**Code changes needed before import** (from the NZ code): `research._lonlat` accepts only NZ coordinates
(`research.py:101-113`); region aliases and filters are NZ regions (`research.py:54-64`, `national.py:303`).
Australian coordinates (lat -10 to -44, lon 113 to 154) are never confused with each other, so the lat/lon order
check can stay simple.

## 5. Gotchas

| # | Gotcha | Mitigation |
|---|---|---|
| 1 | The Waterways Guide licence is stated differently on different pages (CC NC-SA vs CC BY-SA for contributions), and the default is "copyright © Paddle NSW Inc." | Get one written answer covering labels, display and the published label file. |
| 2 | Mixed copyright: some pages belong to individual contributors. | Exclude contributor-owned pages unless covered by the permission. |
| 3 | WikiRiver has no visible operator or licence. | Links only until the operator answers. |
| 4 | Release-only and regulated runs (Hydro Tasmania; Snowy; Mitta below Dartmouth; Thomson below the reservoir; King below Lake William Hovell). | `dam_release` tag; hydro mask from the dams axis. |
| 5 | Seasonal and ephemeral rivers; flood-only creeks. | Season and flood-run tags; flow-regime features (flow axis). |
| 6 | Commercial rafting grades differ by source (Tully 3-4 vs 2-4; Johnstone IV vs V). | Prefer kayak guides; keep the source per grade. |
| 7 | Old guides (1988, 1990) describe rivers dammed or closed since. | Leads only; check against dams and access data. |
| 8 | National parks and World Heritage areas (Franklin) have their own rules. | Cross-axis: access/law. |
| 9 | Australian copyright has no fair use and no TDM exception (UNVERIFIED). | Permission. |
| 10 | Canyoning gorges look like steep creeks to the model. | Use canyon lists as weak negatives or leads, not positives. |

## 6. Open questions

| # | Question |
|---|---|
| 1 | Will the owner ask PaddleNSW for permission (fields only; labels, map display, published file)? |
| 2 | Will the owner ask WikiRiver's operators the same? |
| 3 | Which states first? Suggested: Tasmania, NSW, Victoria, Queensland. |
| 4 | Release-only runs as positives or not? |
| 5 | Can a local paddler name 1-3 unlisted runs as held-out tests? |
| 6 | Does Rivermap's database hold Australian sections? (Ask with the API key request.) |

## 7. Sources (accessed 2026-11-29; all seen in web-search results, pages not opened)

- PaddleNSW Waterways Guide: https://www.waterwaysguide.org.au/ ; https://www.waterwaysguide.org.au/Policies ; https://waterwaysguide.org.au/content/copyright ; https://www.waterwaysguide.org.au/AboutUs ; https://waterwaysguide.org.au/vision ; https://www.waterwaysguide.org.au/Disclaimer ; https://www.waterwaysguide.org.au/GradingSystem ; https://www.waterwaysguide.org.au/discover ; https://waterwaysguide.org.au/explore ; https://www.waterwaysguide.org.au/section-detail/6253 ; https://www.waterwaysguide.org.au/accesspoint-detail/21737 ; https://www.waterwaysguide.org.au/content/canoeing-guide-victoria-6th-edition-0
- PaddleNSW: https://nsw.paddle.org.au/waterways-guide ; https://nsw.paddle.org.au/paddlesports/recreation
- WikiRiver: https://wikiriver.com/list/new-south-wales ; https://wikiriver.com/list/victoria ; https://wikiriver.com/list/queensland ; https://wikiriver.com/victoria/yarrariver5 ; https://wikiriver.com/new-south-wales/spencerscreek
- RiverApp: https://www.riverapp.net ; PeakFlows: https://peakflows.app/rivers/australia ; https://mwm.ai/apps/peakflows-river-levels/6760589612
- Rivermap licences: https://rivermap.org/reuse.php
- Paddle Australia: https://paddle.org.au/2026/02/23/tassie-whitewater-week-2026/ ; https://paddle.org.au/2021/02/25/tasmanian-paddle-week-2021/ ; Paddle Victoria: https://vic.paddle.org.au/sample-page/competition/wild-water/ ; https://vic.paddle.org.au/paddlesports/downriver/
- Hydro Tasmania: https://www.hydro.com.au/water/water-releases/upcoming-releases ; https://www.hydro.com.au/articles/media-releases/paddle-power-gorge ; https://www.hydro.com.au/sites/default/files/2026-02/mersey-forth-water-management-review-report.pdf
- Tasmania NRE Mersey protocols: https://nre.tas.gov.au/Documents/Mersey%20River%20Catchment%20Water%20Management%20Protocols.pdf
- Victoria: https://www.visitgippsland.com.au/do-see/nature-outdoors/boating-watersports/white-water-rafting ; https://www.victoriashighcountry.com.au/great-outdoors/adrenaline/whitewater-rafting/ ; https://www.racv.com.au/royalauto/travel/victoria/kayak-guide-victoria.html ; https://www.collinsbooks.com.au/p/the-paddler-s-guide-to-victoria-revised-1st-edition-82-great-kayaking-canoeing-and-stand-up-paddling-destinations ; https://bushwalk.com/forum/viewtopic.php?p=286652 ; https://www.mumc.org.au/trips/3768-friends-of-the-mitta-whitewater-weekend
- Queensland: https://www.cairnstourism.com.au/white-water-rafting-cairns/ ; https://www.rafting.com/australia/north-queensland/ ; https://sites.google.com/site/acaciacanoes/trip-preparation/white-water-trips/white-water-trip-details-1-0
- NSW: https://www.nationalparks.nsw.gov.au/things-to-do/guided-tours/snowy-river-whitewater-adventure-tours ; https://www.sport.nsw.gov.au/penrithwhitewater/whats-on ; https://wisdom-site-myclarencevalley-com.s3.amazonaws.com/uploads/2021/04/clarence-canoe-and-kayak-trail-section-4-.pdf
- Tasmania: https://www.raftingmag.com/franklin-river ; https://www.kayaksession.com/whitewater-kayaking-tasmania/
- WA: https://exploreparks.dbca.wa.gov.au/activity/canoeing-and-kayaking ; https://www.wa.gov.au/service/natural-resources/water-resources/avon-descent-river-levels ; https://library.dbca.wa.gov.au/static/Journals/080043/080043-25.003.pdf
- Forums and leads: https://packraftaustralia.com.au/mitchell-river ; https://www.seabreeze.com.au/forums/Stand-Up-Paddle/SUP/White-waterriver-paddling?page=1 ; https://forums.paddling.com/t/kayaking-australia/73818 ; https://www.whitehorsecanoeclub.com/links.php
- BOM water data: https://www.bom.gov.au/water/about/agencyDataAuxNav.shtml
