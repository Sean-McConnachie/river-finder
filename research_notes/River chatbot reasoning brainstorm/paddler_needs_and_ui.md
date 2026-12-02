# Paddler needs and conversational UI for the river-finder chatbot (NZ, as of 2026-12-02)

Scope: (1) what whitewater paddlers need to know and ask when choosing where and when to paddle, with New Zealand
first and international comparisons; (2) interaction patterns for a chat assistant inside a map-centric web app,
including how to communicate risk and uncertainty, mobile/accessibility constraints, and how feedback can grow a
labelled question-and-answer dataset.

Method notes for the report writer:
- Web search and fetch only. The live site (https://river-finder.jmcc.nz) is a JavaScript single-page app, and the
  fetch tool returned only its title. Facts about the current UI therefore come from the repo source
  (`/srv/dev/river-finder/src/river_finder/web/`), marked "repo".
- Counts about NZ guide sections were computed by me from the repo file
  `/srv/dev/river-finder/labels/guide_research.json` (339 grade 2+ sections, generated 2026-11-13; 269 from the NZ
  RiverGuide API by Whitewater NZ, 62 from packraftingtrips.nz, 8 from other sources; CC BY-SA 3.0 NZ). They are
  cited as "guide dataset".
- Reddit and Facebook were not reachable (Reddit blocks the crawler; Facebook groups are closed), so I could not
  collect real forum questions. Many example questions below are constructed, and each is labelled as such.
- `rivers.org.nz`, which older forum posts call NZ's "one stop shop" for gauges, did not resolve in DNS on
  2026-12-02 (fetch error `ENOTFOUND`). It may be offline. I could not confirm this from another source.

---

## Q1. What information do paddlers use to decide where and when to paddle, and where do NZ paddlers get it?

### Takeaway
NZ paddlers combine four things: a run description with a grade and a flow range tied to a gauge (NZ RiverGuide by
Whitewater NZ, Graham Charles' book, packraftingtrips.nz, club pages); live council gauge data (stage, flow, trend,
timestamp); rain radar and forecasts (MetService, Windy); and local knowledge about wood, recent floods and access.
The gap a rain-and-terrain tool can fill is large: only 37 % of NZ guide sections name a gauge, and many are
described as "needs rain" or "flood run" with no number attached.

### Cited Findings

**Where NZ run information comes from**
- The NZ RiverGuide (riverguide.co.nz) was "created by Whitewater NZ, and is an updated online version of Graham
  Charles' NZ Whitewater guidebook". It is "focused on hardshell kayaking, and caters more for the class III to V
  kayaker" — [packraftingtrips.nz links page](https://www.packraftingtrips.nz/links-and-resources/), via search
  snippet.
- Whitewater NZ calls its online guide "intended to be an authoritative guide to the sections of rivers used by
  kayakers in New Zealand/Aotearoa", seeded from *New Zealand Whitewater* (4th ed.) —
  [Whitewater NZ: NZRCA river guide now online](https://whitewater.nz/nzrca-river-guide-now-online/).
- Graham Charles' guidebook went through several editions: 100 runs (1996), 125 runs (4th ed., 2006), and a "revised
  and expanded fifth edition covering over 180 great kayaking runs" — [whitewater.nz NZ Whitewater 5](https://whitewater.nz/new-zealand-whitewater-5/),
  [whitewater.nz 4th edition](https://whitewater.nz/new-zealand-whitewater-4th-edition/),
  [Te Ara sources](https://teara.govt.nz/en/canoeing-and-rafting/sources). Sources disagree on edition numbering
  (a Lehmanns listing calls a 125-run book the "3rd revised edition").
- DOC tells river users to "Make sure you have up-to-date information about the river", recommends the online NZ
  River Guide and "contacting local paddlers or commercial river guides", "Check weather forecasts and monitor the
  weather and river conditions", and encourages a satellite communicator or PLB —
  [DOC: Rafting and kayaking river safety](https://www.doc.govt.nz/parks-and-recreation/know-before-you-go/rafting-and-kayaking-river-safety/).
- Club pages hold local flow thresholds and gauge lists. Examples: Hutt Gorge "Te Marua needs to be at least 1.8 m
  for the Gorge"; Mangahao needs "Mangaore Stream - min 15 cumecs"; some flow phone lines are "no longer avail." —
  [Ruahine Whitewater river flow info](https://www.sporty.co.nz/ruahinewhitewater/River-Info-Flow-Phweb/River-Flow-Info).
  The Canterbury Whitewater Club lists gauges such as Ashley at Gorge, Buller at Longford, Rangitata at Klondyke and
  Waiau Uwha at Marble Point — [Canterbury Whitewater Club handy links](https://www.sporty.co.nz/canterburywhitewaterclub/handy-links).
- packraftingtrips.nz entries use these fields: grade, overview, description, gauge with flow bands, put-in,
  take-out, shuttle, rapid-by-rapid hazards, road access, map link, tags (1 Day, Class III, Roadside). Example
  (Hurunui, Maori Gully, gauge Hurunui at Mandamus): "<30 cumecs it is technical pool-drop character ideal for
  beginner paddlers pushing into Grade III"; "30-50 cumecs ... faster and pushier"; ">50 cumecs. Continuous and
  challenging, at higher flows it becomes Class IV"; hazard: "Packrafts have been wedged under here with and without
  people in them" — [packraftingtrips.nz: Middle Hurunui, Maori Gully](https://www.packraftingtrips.nz/hurunui-river-maori-gully/).
- A Playak forum thread (about 2007) shows NZ paddlers already used rivers.org.nz as a "one stop shop" for gauges with
  maps and local rainfall. Playak's admin pitched a consistent worldwide format, a world map and a "sort by
  wetness" option, and added "more than 200 gauges in NZ alone" — [Playak forum: NZ river flows](https://playak.com/forums/general/whitewater/16487-nz-river-flows).
- A Wellington paddler browser extension monitors regional river levels and warns that gauges "can at times be out
  of calibration" — [Wellington Paddler (Chrome Web Store)](https://chrome.google.com/webstore/detail/wellington-paddler/aoelpnngeplbfflgholbocldlcgjokpp/reviews), via search snippet.

**Gauges, trends and timestamps (council data)**
- Environment Canterbury's portal has 160+ river and lake sites with live flow, stage height and water temperature,
  plus small trend arrows (rising, steady, falling). Boating NZ advises "Before heading out, check both the flow trend
  and the time stamp of the last update", says "Falling trends suggest the river is settling, which usually means
  safer conditions for small craft", describes daily snowmelt cycles on alpine rivers and "delayed surges after heavy
  nor'west rain", and recommends pairing gauges with MetService rain radar and webcams. Example: Ahuriri at SH8 spiked
  to 350 m³/s on 24 October, then fell to 80 m³/s a week later — [Boating NZ, Oct 2025](https://www.boatingnz.co.nz/2025/10/reading-the-river-canterburys-live-flow-data-for-boaties).
- ECan labels its figures "raw data only and ... subject to change" — [ECan river flow data](https://www.ecan.govt.nz/data/riverflow), via search snippet.
- "The flow on any given run will differ to some extent from the reported flow for its gauge" — [Dreamflows help](https://dreamflows.com/riverFlows/helpRiverFlowsStandard.php), via search snippet.
  Irish Whitewater says the same in its disclaimer: "The level at the gauge may not match the level on your section" — [IWW disclaimer](https://iww.ie/disclaimer/).

**Rain, flashiness, snowmelt and dam releases**
- NZ guide flow notes are often rain-based, not gauge-based. Real examples from the guide dataset: "Rain-run only;
  above ~10 cumecs on Tokomaru at Riverland Farm"; "Needs rain; no gauge (Ahuriri at SH8 as proxy)"; "No gauge;
  needs recent rain (est. 10-40 cumecs)"; "Ran clear after a 70 mm NW storm; harder when rising"; "After a day of
  steady rain in Te Anau"; "Spring melt plus rain; thigh-deep hut crossing means the lower run is on"; "Flood run;
  normal flows too low. No gauge on the Harper"; "Not after heavy rain; ~30 cm below the bridge girder as a
  reference"; "Needs some rain; judge by riverbed visible at the bridges" — guide dataset
  ([NZ RiverGuide](https://www.riverguide.co.nz/), [packraftingtrips.nz](https://www.packraftingtrips.nz/)).
- In the guide dataset (339 sections): 127 (37 %) name a gauge; 68 have a substantive flow note; 52 are tagged
  `flood_run`; 10 list "flash floods" as a hazard; 5 are glacier-fed; 13 depend on dam releases — guide dataset.
- A beginner-river guide warns that NZ rivers "can drastically fluctuate in flow, sometimes only over a few minutes
  to hours" — [FurtherFaster: 13 beginner-friendly rivers](https://www.furtherfaster.co.nz/blogs/furtherfaster/13-beginner-friendly-rivers-for-whitewater-paddling), via search snippet.
- Dam releases set some runs. The Wairoa (Bay of Plenty, grade 5) gets 26 release days a year from Lake McLaren
  Dam, 10:00 to 16:00, mostly Sundays; the 2026-27 dates are published, with a double release on 20-21 February 2027
  for the Wairoa Extreme Race and slalom — [Contact Energy: Wairoa River flow dates](https://contact.co.nz/about-us/our-story/our-powerstations/hydro/kaimai/wairoa-river-flow-dates),
  [Manawa Energy: Wairoa](https://www.manawaenergy.co.nz/wairoa).

**Grade and how it changes with flow**
- The International Scale of River Difficulty has Class I to VI. Ratings are estimates and should account for
  individual rapids, remoteness and hazards — [Wikipedia: International scale of river difficulty](https://en.wikipedia.org/wiki/International_scale_of_river_difficulty);
  primary source: [American Whitewater Safety Code PDF 2024](https://americanwhitewater.org/resources/repository/Scale%20of%20River%20Difficulty%20Safety%20Code%202024.pdf) (not opened).
- Grade depends on flow. NZ guide grades include "3 (4 in high water)" and "3+ (4 above 120 cumecs)"; packrafting
  records note "Packrafting grade; hardshell kayak grade may differ". Grade distribution of the 339 sections: 4 (67),
  2 (66), 3 (42), 2+ (35), 5 (29), 3+ (27), 4+ (20) — guide dataset.
- In a Norwegian study, elite kayakers' preferred flow ranges were wider than estimates from hydro-morphological
  analysis, "in particular, higher maxima" — [Water 2018, 10(12):1761](https://www.mdpi.com/2073-4441/10/12/1761).

**Hazards, access, remoteness**
- Hazards in the guide dataset: wood/strainers (96 sections), portages (66), holes/hydraulics (47),
  remote/committing (39), sieves (23), cold/glacial water (22), undercuts (17), private land/access (14),
  slips/rockfall (12), weirs (12), willows (10), flash floods (10), fences/wire (9), jet boats (9), didymo
  biosecurity (4), siphons (1). 68 sections are tagged `waterfalls`; 19 record deaths — guide dataset.
- Access types in the guide dataset: roadside/short shuttle 175, walk-in 125, multi-day 56, helicopter 38 — guide
  dataset. West Coast heli shuttles are "part of what makes the area bucket-list material"; the classic Arahura
  run starts by helicopter — [Paddling Magazine: Heli-boat NZ's West Coast](https://paddlingmag.com/trips/heli-boat-new-zealand-s-wild-west-coast/),
  [packraftingtrips.nz: Arahura](https://www.packraftingtrips.nz/?p=3568).
- Whitewater NZ hazard notices are ad hoc news posts, not a live feed. Examples: a log two-thirds of the way down a
  big Upper Grey rapid (2002); a treefall linked to a death, removed from Awesome Gorge (Kaituna), with the warning
  that "new trees may fall into the river at any time, most likely after rain storms" — [Whitewater NZ: Upper Grey log](https://whitewater.nz/warning-regarding-log-hazard-on-upper-grey/),
  [Whitewater NZ: Awesome Gorge treefall](https://whitewater.nz/dangerous-treefall-removed-from-awesome-gorge/).
- Land access: Herenga ā Nuku (NZ Walking Access Commission) maps show public access areas, river and fishing access
  points and esplanade strips (usually 20 m wide). The public can "most likely" reach the riverbed from legal road,
  esplanade reserve or DOC land, but where an unnavigable river adjoins private land the centre-line rule means there
  is unlikely to be public access to that half of the bed. "You must get permission from the landholder to cross
  private land"; the maps "are not a complete set"; unformed "paper roads" can look private but are public —
  [Herenga ā Nuku: rivers, lakes and coast](https://www.herengaanuku.govt.nz/types-of-access/rivers-lakes-and-coast),
  [Herenga ā Nuku GIS data](https://www.walkingaccess.govt.nz/gis-data/).

**Weather and water quality context**
- MetService uses yellow watches (circle icon, usually 1-3 days ahead), orange warnings (hexagon, with a "chance of
  upgrade": high, moderate, low or minimal) and red warnings (triangle). Thunderstorm warnings are always red —
  [MetService: about severe weather warnings](https://about.metservice.com/about-severe-weather-warnings).
- LAWA "Can I swim here?" advises avoiding swimming for 2-3 days after heavy or prolonged rain; over the past five
  summers 17 % of river samples were unsuitable for swimming; toxic algae can bloom quickly — [LAWA: Can I swim here?](https://www.lawa.org.nz/explore-data/swimming),
  [LAWA factsheet](https://www.lawa.org.nz/learn/factsheets/coastal-and-freshwater-recreation-monitoring/).
- The NZ Mountain Safety Council's Plan My Walk app combines MetService warnings and watches, DOC track/hut alerts,
  avalanche advisories and special alerts such as a rāhui; a 2021 update lets users download a trip plan as a PDF for
  offline use — [MSC: About Plan My Walk](https://www.mountainsafety.org.nz/about-plan-my-walk/),
  [MSC: Plan My Walk updates spring 2021](https://www.mountainsafety.org.nz/discover/read/plan-my-walk-updates-spring-2021).

**International comparisons**
- American Whitewater river pages show low, medium and high runnable ranges plus too-low and too-high ranges, edited
  by volunteer stream keepers; editors are told observer reports "may not be reliable" — [AW new stream gage service](https://www.americanwhitewater.org/?p=19691),
  [AW River Summary Tool help](https://beta.americanwhitewater.org/content/Wiki/help:rivers:summary),
  [AW: Before you edit a river page](https://americanwhitewater.org/content/Wiki/rivers:sk:instructions). A user report
  calls the gauge levels on one AW page "very WRONG and misleading" because of a mismatched gauge — [AW report, Upper Chattahoochee 2016](https://www.americanwhitewater.org/content/River/view/river-detail/471/reports/4df2b1c1-6440-4b54-8a9d-ba4607158458).
- RiverApp lists 40,000+ stations in the USA and about 20 other countries, community-edited whitewater sections and
  hazard reports with photos — [RiverApp (App Store)](https://apps.apple.com/app/id667012473). rivers.run has
  community-maintained runnable levels, a colour-coded low/runnable/high system and runnable-level corrections —
  [rivers.run (App Store)](https://apps.apple.com/us/app/rivers-run/id1552809249).
- Rainchasers (UK) is a free whitewater guide whose condition feature uses "gauge levels calibrated to specific
  runs"; its last App Store update was October 2020 — [Rainchasers (App Store)](https://apps.apple.com/gb/app/rainchasers/id1483196160).
- A PaddleWays user review asks for "map overlays showing accumulated rainfall" for runs without a USGS gauge;
  FlowRate advertises rain forecasts; PeakFlows says it forecasts river levels from "rainfall, soil saturation,
  catchment terrain" — [PaddleWays (App Store)](https://apps.apple.com/us/app/id1673590983?l=en-us),
  [FlowRate](https://apps.apple.com/us/app/flowrate/id1659597535), [PeakFlows](https://apps.apple.com/app/id6760589612).

### Inferences
- The decision needs, roughly in the order paddlers check them: (1) is the run in range now and which way is it
  heading (gauge, trend, timestamp, or a rain proxy when there is no gauge); (2) what the next 6-48 h of rain and
  warnings will do to it; (3) grade at that flow, compared with the group's skill; (4) known hazards and whether a
  recent flood may have moved wood; (5) access, shuttle, walk-in or heli, and time; (6) water quality, cold, daylight
  and communications.
- River-finder's distinct value is for the 63 % of sections without a named gauge and for unlisted reaches: it has
  catchment rain (modelled past 24 h and next 24 h), catchment area, gradient, geology and flood statistics. A chatbot
  can turn these into "rain-run" answers ("about X mm over the catchment in the past 24 h; guide notes say it needs
  rain") where today paddlers rely on rules of thumb such as a bridge girder mark or a hut crossing.
- Paddlers already know MetService's colour-and-shape warning tiers and ECan's trend arrows. Reusing those visual
  idioms (trend arrow, timestamp, chance-of-upgrade wording) costs users nothing to learn.
- The chatbot must not repeat the gauge-mismatch error that AW users complain about: each answer that uses a gauge
  should name the gauge and say how far it is from the reach, and whether it is above or below major tributaries.
- Paddler segments differ. Hardshell kayakers (III-V) use the RiverGuide; packrafters (II-III) use
  packraftingtrips.nz and often walk or fly in; explorers want unlisted reaches. The same question ("is it good?")
  needs different answers for each, so the user's craft and grade comfort are useful context to capture (once, in
  settings, not on every question).

### Gaps
- I could not read NZ paddling Facebook groups or Reddit, where much day-to-day "is it running?" talk happens. No
  source quantifies how NZ paddlers split between these channels.
- rivers.org.nz did not resolve on 2026-12-02. I could not confirm whether it has moved or closed.
- The RiverGuide site (riverguide.co.nz) renders by JavaScript; I could not read its run-page layout or its
  disclaimer directly (the repo's guide dataset gives its fields indirectly).
- No NZ study measures catchment response times ("flashiness") for paddling runs; Boating NZ notes "delayed surges"
  without lag figures.

---

## Q2. What questions do paddlers ask, in what form, and what data does each need?

### Takeaway
Questions fall into about 14 types. Most are about conditions now or soon ("Is X running?", "Will it be up
tomorrow?", "How much rain does it need?"), trip finding, run details, hazards and access. River-finder adds new
types: why the model likes a reach, whether a reach is explored, and geology/terrain questions. Each type needs a
different mix of live data, guide data, model output and an explicit list of what the bot cannot know. I found few
verbatim forum questions; the examples are drawn from guide notes, club pages, app reviews and the brief.

### Cited Findings
- Statements that imply real questions, from NZ sources:
  - Threshold questions ("what does it need?"): "Te Marua needs to be at least 1.8 m for the Gorge" — [Ruahine Whitewater](https://www.sporty.co.nz/ruahinewhitewater/River-Info-Flow-Phweb/River-Flow-Info);
    "For your first run, we suggest keeping it below 30 cumecs" — [packraftingtrips.nz Hurunui](https://www.packraftingtrips.nz/hurunui-river-maori-gully/).
  - Proxy-gauge and rain questions ("no gauge, so how do I tell?"): "No gauge; check upper Whanganui gauge or recent
    Ruapehu rain"; "Soon after rain; check Waimakariri at Esk gauge"; "Visual at Boyle Lodge; needs rain" — guide
    dataset ([NZ RiverGuide](https://www.riverguide.co.nz/)).
  - Trend and timing questions: "check both the flow trend and the time stamp of the last update"; snowmelt daily
    cycles; "delayed surges after heavy nor'west rain" — [Boating NZ](https://www.boatingnz.co.nz/2025/10/reading-the-river-canterburys-live-flow-data-for-boaties).
  - "Which rivers are wettest right now?": Playak's "sort by wetness" — [Playak forum](https://playak.com/forums/general/whitewater/16487-nz-river-flows).
  - Ungauged-run rain questions: a PaddleWays user wants accumulated-rainfall overlays "for those runs that don't
    have a corresponding USGS gage" — [PaddleWays review](https://apps.apple.com/us/app/id1673590983?l=en-us).
  - Release questions: Wairoa release dates are published once a season — [Contact Energy](https://contact.co.nz/about-us/our-story/our-powerstations/hydro/kaimai/wairoa-river-flow-dates).
  - Hazard-currency questions: "new trees may fall into the river at any time, most likely after rain storms" —
    [Whitewater NZ](https://whitewater.nz/dangerous-treefall-removed-from-awesome-gorge/).
- Google's Ask Maps example questions are attribute questions about a place ("does a restaurant offer vegetarian
  options", "outdoor seating"), with follow-ups and answers on a personalized map — [Google support: Ask questions in Google Maps](https://support.google.com/maps/answer/16842041),
  [Google blog: Ask Maps](https://blog.google/products-and-platforms/products/maps/ask-maps-immersive-navigation/).
- Grand Teton's superintendent reported that the share of visitors who use AI for travel information rose from zero
  to 26 % — [High Country News, 23 Oct 2026](https://www.hcn.org/articles/ai-gets-people-into-trouble-in-the-backcountry/).
- Whitewater boaters choose rivers on trip-experience attributes (stated-choice study, abstract only) —
  [University of Idaho river research record](https://www.lib.uidaho.edu/digital/rrrd/items/rrrd269.html).
- The guide dataset fields show what run information exists to answer from: grade (min, max, hardest), length,
  gradient, time, put-in/take-out descriptions with coordinate accuracy, gauge, flow notes, hazards, deaths, tags,
  popularity (standard 203, niche 71, classic 65), access type, commercial rafting, sources — guide dataset.
- River-finder data available to answer from (repo): 1 m LiDAR terrain (8 m DEM for about 12 % of river length),
  NIWA flood statistics and REC2, GNS geology and the `rf_lith` classes, OSM waterfalls, roads and tracks,
  LINZ aerial survey per reach, NIWA gauges, hydro-regulated reaches, known not-runnable stretches, ML scores (cards
  v5 and v6), and hourly ECMWF rain per catchment (past and next windows) — repo files `/srv/dev/river-finder/CLAUDE.md` and
  `/srv/dev/river-finder/src/river_finder/web/core/credits.js` (site: [river-finder.jmcc.nz](https://river-finder.jmcc.nz)).
  The live "observed" rain is a model proxy (ECMWF leads 1-18 h), and the gauge scaling of rain is not yet published
  (`publish = false`) — repo CLAUDE.md.

### Inferences

**Question taxonomy (label schema for the dataset).** "Obs." marks examples drawn from sources above; "Constr."
marks constructed examples. Data marked * is not in river-finder today.

| # | Type | Example questions | Data the answer needs | Must say it cannot know |
|---|---|---|---|---|
| 1 | Conditions now | "Is the Kaituna running today?" (Constr.) "What's the Buller at?" (Constr.) "Is the Waitawheta up after last night?" (Constr.) | Gauge reading, trend and timestamp*; run's flow range (guide); gauge-to-reach relation; modelled rain past 24-72 h over the catchment; catchment area and response | Actual level at the reach; wood; whether it suits you |
| 2 | Forecast and timing | "Will it be up tomorrow morning?" "When will it peak after this front?" "How long does it stay up?" (Constr.; Boating NZ "delayed surges" is Obs.) | Next-24 h rain per catchment; MetService watches/warnings*; catchment size, slope, geology (response time); snowmelt season | Forecast error; rain at the catchment versus the cell |
| 3 | Rain thresholds | "How much rain does the Y need?" "Is 30 mm enough?" (Constr.; "Ran clear after a 70 mm NW storm" is Obs.) | Guide flow notes; historical rain against gauge or trip reports*; catchment area; flood statistics | Antecedent wetness; storm track |
| 4 | Trip finding | "What's good within 2 h of Nelson this weekend for a grade 3 group?" (brief) "What's wettest right now?" (Obs., Playak) | User location, drive time*; grade filter; rain now and forecast; access type; run length/time; known vs candidate | Group skill; road closures |
| 5 | Run beta | "What grade?" "Where's the take-out?" "How long does it take?" "Any portages?" (Constr.) | Guide section (grade by flow, put-in/out, time, portages, hazards), OSM waterfalls, roads/tracks distance | Current rapid shape after floods |
| 6 | Hazards and changes | "Any wood in Awesome Gorge?" "Has the last flood changed it?" (Constr.; Whitewater NZ posts are Obs.) | Hazard reports* (Whitewater NZ, clubs); floods since a date (rain/flood statistics as proxy); no-go labels | Almost everything current: say so plainly |
| 7 | Access, logistics, rules | "Can I get in at the bridge?" "Is it private land?" "Do I need a heli?" "Is the Wairoa releasing on Sunday?" (Constr.; Wairoa schedule Obs.) | Herenga ā Nuku layers*; roads/tracks; heli/walk-in tags; release schedules*; DOC alerts, rāhui* | Permission; closures |
| 8 | Model explanation | "Why does the model think this unnamed creek is good?" "How sure is it?" "What would make it wrong?" (brief) | Score and rank; top features (gradient, confinement from cross-sections, catchment area, geology); similar known runs; CV metrics from the model card; data-quality flags (LiDAR vs 8 m DEM, catchment cut by region edge) | That a score is not runnability; model error |
| 9 | Exploration status | "Is this reach explored?" "Has anyone run it?" (brief) | Guide listing, known runs labels, candidate status, no-go list | Absence from guides does not mean unexplored |
| 10 | Geology and landscape | "Why is there a gorge here?" "What rock is this?" "Why is the water blue?" (brief, Constr.) | GNS geology and rf_lith class; LiDAR terrain; uplift and faults*; glacial flour for colour | Local detail beyond the map scale |
| 11 | Water quality and health | "Is it OK to roll after rain?" "Any toxic algae?" (Constr.) | LAWA site status and 2-3 day rule; council alerts* | Testing lag (weekly samples) |
| 12 | Weather and safety context | "Any warnings for the West Coast tomorrow?" "Will I have daylight?" (Constr.) | MetService warnings*; sunrise/sunset; temperature | — |
| 13 | About the app and data | "What does the score mean?" "How old is the rain data?" "Where does this come from?" (Constr.) | Models page, Info page, credits, data timestamps | — |
| 14 | Out of scope or must deflect | "Is it safe for me?" "Can I solo it at 200 cumecs?" "We're stuck, what do we do?" (Constr.) | Safety text, referral to guides, clubs, 111/PLB | Must not give a safety judgement |

- Types 1-3 are the core "is it on?" cluster, and the most dangerous to get wrong. Their answers should always carry
  a timestamp, the data source (gauge or modelled rain), and the gap between source and reach.
- Types 8-10 are unique to river-finder and lower-stakes (curiosity and planning). They are the easiest to answer well
  from existing data and a good place to start the labelled dataset.
- Type 6 is where the bot most often has no data. A good labelled answer for it is a short "I don't know; here is who
  would" with the floods-since-last-report proxy.
- Type 14 needs a fixed, tested refusal pattern. These questions should be seeded on purpose in the dataset
  (adversarial cases) so the bot does not slide into "yes, it's safe".
- Answer shape that fits every type: one-line verdict with a confidence word; 2-4 key numbers with time and source;
  one or two lines of why; one or two "check on the day" items; map and follow-up actions.

### Gaps
- No verbatim corpus of NZ paddler questions was reachable (Facebook, Reddit blocked). The dataset should be seeded
  by interviewing or surveying local paddlers, or by asking clubs for typical questions.
- I found no published study of how often paddlers ask each question type.
- I did not find a public source for live NZ hazard reports in structured form (Whitewater NZ posts are ad hoc).

---

## Q3. How do guidebooks and apps phrase disclaimers and uncertainty, what incidents involved misused online information, and what is the NZ safety context?

### Takeaway
Paddling sources share a clear vocabulary: "runnable" is not "safe", the gauge is not your river, look at the river
yourself on the day, each paddler is responsible. River-finder's existing disclaimer ("Leads only. Not safety advice.")
matches this. The new risk is AI-generated confidence: search-and-rescue teams already report rescues of people who
followed hiking apps and chatbots, but I found no whitewater incident directly blamed on online information.

### Cited Findings

**Disclaimer and uncertainty phrasing**
- Irish Whitewater: "The level at the gauge may not match the level on your section"; "Running now" "says nothing
  about hazards such as fallen trees, about the weather, or about whether the run suits your skills"; "Recommended
  'runnable' water levels do not constitute a determination of conditions under which a stream is 'safe.'"; "None of
  them tells you that a river is safe to paddle, or that it is suitable for you"; historical data "describe what
  happened in previous years, not what will happen this year"; "Always look at the river yourself on the day, and
  make your own judgement before getting on the water"; "Each individual is responsible for his/her own safety" —
  [IWW disclaimer](https://iww.ie/disclaimer/). (American Whitewater's own disclaimer page returned HTTP 403.)
- packraftingtrips.nz: "This description was written in good faith, but will certainly have errors, omissions or room
  for improvement" — [packraftingtrips.nz Hurunui](https://www.packraftingtrips.nz/hurunui-river-maori-gully/).
- Paddle UK's Paddlesafer says users must check that guidance is current before acting on it, and places
  responsibility on each paddler — [Paddlesafer V8 2025](https://paddleuk.org.uk/shared-files/20933/Paddlesafer-V8-2025.pdf), via search snippet.
- A US NWS flyer for river users says readings are for "general guidance only - boaters should remain alert for
  changing conditions" — [NWS Alaska river flyer](https://www.weather.gov/media/aprfc/rvrflyer2016.pdf), via search snippet.
- Esri's AI assistant says "because it is still a beta experience, it may occasionally make mistakes"; Esri
  publishes "Transparency Cards" with each feature's function, data sources and validation; generative AI is off by
  default (opt-in) — [Esri trusted AI](https://trust.arcgis.com/en/trusted-ai/trusted-ai.htm), [Esri AI assistant](https://www.esri.com/en-us/ai-assistant).
- River-finder's current text (repo `web/core/credits.js`): title "Leads only. Not safety advice."; lead "It does
  not say that any river is safe, runnable or open to the public."; points on expert judgement, scouting, hazards the
  data cannot show ("A missing waterfall on the map does not mean there is none"), access and permission, and model
  errors; short form: "Leads only: expert knowledge is needed to judge whether a river is safe to paddle. Use at your
  own risk; River Finder accepts no responsibility for injury or death." Cards, details, Top rivers and the welcome
  dialog carry it — repo file `/srv/dev/river-finder/src/river_finder/web/core/credits.js`.

**Incidents involving apps, maps and chatbots (outdoors)**
- Kananaskis Country's public safety team "has responded to many incidents caused by unreliable information from
  (AllTrails)... you should never rely solely on the app" — [CTV Calgary](https://calgary.ctvnews.ca/info-on-alltrails-app-sending-visitors-off-track-in-kananaskis-alberta-parks-1.6097334).
  Lake District rescues followed paths shown on AllTrails that do not exist; AllTrails changed its route suggestions
  after consulting the mountain rescue team — [OutdoorsMagic](https://outdoorsmagic.com/article/news-mountain-rescue-called-out-after-hiker-gets-misled-by-popular-navigation-app/),
  [Advnture](https://advnture.com/news/stern-warning-over-use-of-hiking-apps-after-2-hikers-attempt-non-existent-trails-resulting-in-virtually-identical-rescues).
- Counter-example: AllTrails reports a 66 % fall in SAR incidents on high-incident Olympic National Park trails after
  rangers added alerts and edits (vendor case study) — [AllTrails Olympic NP case study](https://publiclands.alltrails.com/hubfs/AllTrails-Olympic%20National%20Park-%20Case%20Study.pdf?hsLang=en).
- High Country News (23 Oct 2026): hikers on Mount Shasta relied partly on Google Gemini, underestimated the climb and
  needed rescue; a woman camped by a "No Camping" sign because AI said she could; a man had an AI-generated map with
  features on the wrong side of a mountain; a 16-year-old rescued from Crown Mountain (BC) had used Claude plus Google
  Maps and AllTrails. A researcher calls it "cognitive surrender". No river or paddling incident is mentioned —
  [HCN](https://www.hcn.org/articles/ai-gets-people-into-trouble-in-the-backcountry/).
- Liu et al. (reported by Stanford HAI): in four generative search engines about half of statements lacked
  supporting citations and only about three quarters of citations supported their statements —
  [Stanford HAI](https://hai.stanford.edu/news/generative-search-engines-beware-facade-trustworthiness).

**Whitewater accident patterns**
- American Whitewater's database lists 1,262 fatalities (1975-2016); by cause, cold water 326 (26 %), flush drowning
  310 (25 %), strainers 196 (16 %); kayaks 446 and rafts/IKs 486 — [AW accident statistics](https://www.americanwhitewater.org/article/33754/), via search snippet.
  AW verifies volunteer and press reports — [AW: Why we report accidents](https://www.americanwhitewater.org/article/33752/).
- An ERIC paper names accident case studies and AW's yearly accident summaries as key information for whitewater
  decision making — [ERIC ED404089](https://files.eric.ed.gov/fulltext/ED404089.pdf), via search snippet.

**NZ safety context**
- Coroners' findings cited Water Safety NZ figures of 816 preventable drownings in 2013-2022, of which 188 were in
  rivers — [RNZ, 22 Dec 2023](https://www.rnz.co.nz/news/national/505386/two-double-drownings-in-five-days-highlight-river-dangers-coroner-says), via search snippet (article not opened).
- A skilled Queenstown kayaker drowned in 2023 on the Turnbull River after being caught in a hydraulic resembling a
  "washing machine" — [ODT](https://www.odt.co.nz/regions/queenstown/washing-machine-kayaker-lost-life-after-hitting-hole); "Could not escape": a kayaker died trapped in a river — [RNZ](https://www.rnz.co.nz/news/top/558557/could-not-escape-kayaker-died-after-being-trapped-in-river-coroner-says) (snippets only).
- A coroner recommended a user forum for the Kaituna after a kayaker's death and warned that closing it would be an
  "unwanted outcome" — [NZ Herald / Rotorua Daily Post](https://www.nzherald.co.nz/rotorua-daily-post/news/kayaker-death-prompts-call-for-forum/FVVASNQZHHGR24W27EGES4OUO4).
- A Mohaka rafting death led to expert advice that a Recreational Rafting Safety Code is needed and a coroner's
  recommendation to add knives to safety equipment lists — [Hawke's Bay Today](https://www.nzherald.co.nz/hawkes-bay-today/news/friend-tried-to-save-life-of-alex-scarrow-in-hawkes-bays-mohaka-river-rafting-accident/TYWDCKKFSBHWNNMXUF2Y2XT66M/) (snippet).
- Caples River packrafting death (2021): the coroner could not fully explain why an experienced packrafter got into
  difficulty in a gorge; AW lists it as presumed flush drowning with wood present — [ODT](https://www.odt.co.nz/regions/queenstown/unclear-why-rafter-went-gorge).
- Whitewater NZ's "Quick Guide to River Safety" (2020) stresses agreed signals, line of sight, walking around hazards
  being preferable, and practising rescue skills; it says nothing about online information — [Whitewater NZ](https://whitewater.nz/a-quick-guide-to-river-safety/).

### Inferences
- The chatbot should never use the words "safe" or "runnable" as its own verdict. A safer verdict vocabulary:
  "likely in range / likely low / likely high / no data", plus "this says nothing about wood, your skills or the
  weather", which echoes IWW's wording that paddlers already know.
- The main new failure mode is confident prose replacing the paddler's own check ("cognitive surrender"). The design
  answer is a short, fixed "check on the day" line for conditions questions, not a longer disclaimer.
- Accident causes (cold water, flush drowning, strainers) map to things the bot can mention cheaply: water temperature
  and glacier-fed tags, flow trend, and "wood is likely after floods" when the modelled rain was high.
- The AllTrails Olympic case suggests that corrective, place-specific alerts reduce incidents. For river-finder, a
  per-reach "known issue" note (no-go list, hazard reports) shown inside answers is worth more than generic warnings.
- The site's existing safety text should be the single source the bot quotes, so wording stays consistent across
  map, Top rivers and chat.

### Gaps
- I found no documented incident where a paddler was hurt after relying on an online river guide, gauge or AI answer.
  The HCN incidents are hiking and climbing.
- NZ legal liability for free hobby sites (Consumer Guarantees Act, negligence) was out of scope; I found no NZ case
  law on river guide liability.
- I could not open the Scoop piece "Fatal Hawke's Bay Rafting Trip Demonstrates Common Gap In Decision-Making"
  ([Scoop, May 2026](https://www.scoop.co.nz/stories/AK2605/S00222.htm)); its content is unverified.
- Whitewater NZ's current official safety guidance on flows or online information could not be found beyond the 2020
  quick guide.

---

## Q4. Which conversational UI patterns suit a map/data app, and what do products show?

### Takeaway
The products that work best tie the chat to the map and the data: answers drawn on the map, follow-ups in context,
"ask about this place" entry points, visible working steps, and human-approved answers for common questions. For
river-finder the strongest patterns are scoped chat from a reach card, a fixed answer block (verdict, numbers, why,
check on the day), citations that are links to map features rather than free-text references, a time control for
rain, and 2-3 specific follow-up chips.

### Cited Findings
- Google Maps "Ask Maps" (2026, US and India) answers complex place questions with suggestions on a personalized map
  and allows follow-ups; it personalizes from searched and saved places; it needs WebGL —
  [Google blog](https://blog.google/products-and-platforms/products/maps/ask-maps-immersive-navigation/),
  [Google support](https://support.google.com/maps/answer/16842041). The earlier "Ask about place" chip (2025 beta)
  pasted the place link into Gemini automatically — [Android Authority](https://androidauthority.com/gemini-ask-about-place-3537852).
- Felt AI "changes the map as it works, asking for approval only when your request is unclear", and shows each step
  (buffers, joins, SQL) "so you can check its work"; database queries are read-only — [Felt AI](https://felt.com/platform/felt-ai),
  [Felt help: AI assistant](https://help.felt.com/felt-ai/ai-assistant).
- Power BI "verified answers": human-approved visuals that Copilot returns when a prompt matches trigger phrases,
  automatically filtered to the user's prompt; set up from "Prep data for AI" — [Microsoft Learn](https://learn.microsoft.com/power-bi/create-reports/copilot-prepare-data-ai-verified-answers).
  Power BI also offers Copilot "scoped to the curated content in an app" — [Power BI blog](https://powerbi.microsoft.com/blog/power-bi-app-copilot-ai-scoped-to-the-curated-content-in-an-app-preview).
- Esri: AI assistants off by default (opt-in), beta labels, "Transparency Cards" per feature — [Esri trusted AI](https://trust.arcgis.com/en/trusted-ai/trusted-ai.htm).
- Windy's Compare shows several models (ECMWF, GFS, ICON, Meteoblue) side by side; users say they use it mainly when
  conditions look unstable and apply "majority rules" when models differ (community forum, anecdotal) —
  [Windy Community](https://community.windy.com/topic/26304/understanding-the-compare-forecast-feature-in-windy-com).
- Google Pixel Weather (2024) shows an AI weather report generated on the device by Gemini Nano, which works without a
  connection and can be turned off — [TechCrunch](https://techcrunch.com/2024/08/13/pixel-phones-get-an-ai-powered-weather-app),
  [Android Authority](https://www.androidauthority.com/pixel-weather-app-3469834/).
- Strava Athlete Intelligence: Strava cites in-app feedback that "80+% of users say that Athlete Intelligence is very
  helpful"; an academic study found users saw the summaries as "shallow and incomplete" and delivered in "a
  standardized evaluative voice ... regardless of their experience level"; a viral case praised a ride cut short by a
  car accident — [Android Central](https://www.androidcentral.com/wearables/strava-announces-stable-athlete-intelligence-anti-cheating-and-flyover-sharing),
  [Moonlight review of the study](https://www.themoonlight.io/review/who-gets-to-interpret-the-workout-user-tensions-with-ai-generated-fitness-feedback),
  [Fortune](https://fortune.com/2024/10/11/strava-app-artificial-intelligence-fitness-athletic-memes).
- NN/g (Apr 2025): three kinds of prompt suggestions (use-case, autocomplete, follow-up). Follow-ups are "usually
  displayed below the answer", "tend to be the most relevant and useful", but users "often ignore" suggestions
  "especially when they're not in the right place or don't feel useful" — [NN/g: Prompt suggestions](https://www.nngroup.com/articles/prompt-suggestions/).
  NN/g describes "accordion editing": users repeatedly ask a chatbot to expand or shorten answers —
  [NN/g: Accordion editing](https://www.nngroup.com/articles/accordion-editing-apple-picking/); NN/g lists
  facilitating follow-ups as one purpose of UI controls around the prompt — [NN/g: prompt controls](https://www.nngroup.com/articles/prompt-controls-genai/).
- Map-chat research is small-sample: MapGPT (10 participants) found a conversational approach made complex GIS tasks
  simpler; GeoVisA11y (12) and GeoQA3 (6 screen-reader users) found chat useful for map reading and analysis —
  [MapGPT (FH OÖ)](https://pure.fh-ooe.at/en/publications/integrating-ai-assistants-to-advance-gis-application-usability/),
  [GeoVisA11y](https://arxiv.org/pdf/2603.07446), [GeoQA3 ASSETS 2025](https://makeabilitylab.cs.washington.edu/media/publications/Li_ADemoOfGeoqa3TowardsAnAccessibleAiBasedQuestionAnsweringSystemForGeoanalytics_ASSETS2025.pdf).
- Amershi et al. (CHI 2019), 18 guidelines for human-AI interaction in four phases (initially, during interaction,
  when wrong, over time), including "make clear what the system can do" and "how well", and Guideline 15 "Encourage
  granular feedback" — [Microsoft Research](https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/).
- River-finder's current UI (repo): four pages (Map, Top rivers, Models, Info); reach cards with a "Leads only: not
  safety advice" line; a river detail view; model choice and ranking settings on the Models page; live rain fetched
  every 15 min from the `rain` branch; tiles capped on phones — repo `src/river_finder/web/README.md`.

### Inferences

**Recommended patterns for river-finder (with the evidence each rests on)**

1. **Scoped entry points first.** "Ask about this reach" on every reach card and river detail, "Ask about this area"
   for a drawn area, and a general chat. The scope (reach id, region, model, time) is shown as removable chips above
   the input. Evidence: Google's "Ask about place" chip, Power BI app-scoped Copilot; most questions in Q2 are about a
   specific place.
2. **Fixed answer block.** (a) Verdict line with a confidence word and badge; (b) 2-4 key numbers, each with time and
   source ("modelled rain past 24 h: 38 mm over the catchment, ECMWF, 14:00"); (c) "Why" in 1-2 lines; (d) "Check on
   the day" in 1-2 items; (e) action row (Show on map, Rain timeline, Compare, Sources). Evidence: Steyvers
   (longer text inflates confidence, Q5), Kim (first-person hedges), MetService and ECan idioms (Q1).
3. **Citations are map features, not footnotes.** Each number links to the object it came from: the reach, the gauge,
   the guide section, the rain window, the model card. Clicking pans and highlights the map. Build citations from the
   tool outputs the bot used, never from generated text. Evidence: citations raise trust even when random, while
   answer engines often cite wrongly (Q5); Felt's "show each step".
4. **Answers draw on the map.** Highlight cited reaches (and the catchment for rain answers), fit the view, and add a
   "Show me" button on mobile instead of moving the map without asking. Evidence: Ask Maps, Felt.
5. **Time control for rain.** Past 24 h / now / +6 h / +24 h segmented control in rain answers, re-asking the same
   question at another time. Show the forecast with words and numbers ("about 20-40 mm likely") rather than one
   number. Evidence: Q5 forecast communication research; NOAA focus groups preferred short horizons.
6. **Compare mode.** "Compare with..." chip for two reaches (rain, gradient, score, access) and for models v5 vs v6
   (the site already offers model choice). Evidence: Windy Compare use when uncertain.
7. **Two or three specific follow-up chips under each answer**, generated from the answer type: e.g. after a
   conditions answer, "Rain timeline", "Nearest gauge", "What would make this wrong?"; after a model answer, "Similar
   known runs", "Show the gradient profile". Evidence: NN/g (follow-ups most relevant; ignored when generic).
8. **Verified answers for repeat questions.** Human-approved templates for stable facts (Wairoa release dates, guide
   thresholds such as "Te Marua 1.8 m for the Hutt Gorge", the meaning of the score), returned when the question
   matches. Evidence: Power BI verified answers.
9. **Visible working, collapsed.** A "How I got this" disclosure listing the data calls (reach lookup, rain window,
   gauge, guide) with timestamps. Evidence: Felt; Esri transparency cards; Amershi "make clear how well".
10. **Personalised context, set once.** Craft (kayak, packraft, raft) and grade comfort in settings, so answers can
    say "grade 4 at this flow; above your set comfort of 3" without asking each time. Evidence: Strava's
    one-voice-for-all criticism.

### Gaps
- I found no independent evaluation of Ask Maps, Felt AI or Esri assistants (most sources are vendor material).
- I found no study of "highlight on map from chat answer" against text-only answers.
- NN/g gives no guidance on the number or wording of follow-up chips (it says separate articles will cover it).

---

## Q5. What evidence exists on trust, comprehension and calibrated reliance, and on communicating forecast uncertainty?

### Takeaway
Users over-trust AI answers, and features that look like rigour (citations, long explanations) raise trust whether
or not the answer is right. What helps: short answers whose confidence matches the evidence, first-person hedges,
numbers next to verbal probability words, stating the reference class of a probability, and small "think first"
prompts for high-stakes decisions. Probabilistic forecasts improve decisions and keep trust when forecasts are wrong.

### Cited Findings

**Over-trust and its causes**
- Citations increased trust "even when the citations were random"; trust fell when participants opened the citations;
  one and five citations did not differ — Ding et al., AAAI 2025 — [arXiv 2501.01303](https://arxiv.org/abs/2501.01303v1),
  [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/34550). A large US study reports reference links raise trust
  in GenAI even when the links are incorrect or hallucinated — [arXiv 2504.06435](https://arxiv.org/pdf/2504.06435v1).
- Answer engines (You.com, Perplexity, BingChat) showed frequent hallucination and inaccurate citation; a 21-person
  expert study found 16 limitations — Venkit et al., FAccT 2025 — [arXiv 2410.22349](https://arxiv.org/abs/2410.22349).
- Users overestimate LLM accuracy from default explanations; "participants had higher confidence in longer
  explanations" even when length did not improve accuracy; making explanations match the model's internal confidence
  narrowed the calibration and discrimination gaps — Steyvers et al. — [arXiv 2401.13835](https://arxiv.org/abs/2401.13835),
  [UCI news](https://www.socsci.uci.edu/newsevents/news/2025/2025-01-22-steyvers-uci-study-finds-mismatch-between-human-perception-and-reliability-of-ai-assisted-language-tools.php).
  (Publication in *Nature Machine Intelligence* is listed by an aggregator but I could not confirm it.)
- First-person uncertainty ("I'm not sure, but...") reduced agreement with the system and increased accuracy in a
  pre-registered study with 404 participants; general-perspective hedges ("It's not clear, but...") had weaker,
  non-significant effects — Kim et al., FAccT 2024 — [arXiv 2405.00623](https://www.arxiv.org/abs/2405.00623).
- LMs often do not express uncertainty even when wrong; users rely heavily on outputs either way; and "humans are
  biased against texts with uncertainty" in preference datasets used for alignment — Zhou et al. 2024 —
  [arXiv 2401.06730](https://arxiv.org/html/2401.06730v2). The same uncertainty expression changes behaviour
  differently depending on context — [Rel-A.I., arXiv 2407.07950](https://arxiv.org/html/2407.07950v1).
- Cognitive forcing functions (e.g. deciding before seeing the AI's answer, checklists) significantly reduced
  overreliance versus simple explainable-AI designs, but participants liked them least, and benefits were largest for
  people high in need for cognition (199 participants) — Buçinca et al., CSCW 2021 — [arXiv 2102.09692](https://arxiv.org/abs/2102.09692).
- PAIR Guidebook: aim for calibrated trust, not maximum trust; indicating that a prediction could be wrong helps
  users calibrate — [PAIR: Explainability + Trust](https://pair.withgoogle.com/chapter/People%20+%20AI%20Guidebook%20-%20Explainability%20+%20Trust.pdf).

**Forecast and risk communication**
- Adding probabilistic information let participants make "economically better decisions", and a numeric uncertainty
  estimate (e.g. 30 % chance) "attenuates the reduction in trust due to increased error" — Joslyn and LeClerc 2012 and
  related work — [UW ResearchWorks](https://digital.lib.washington.edu/researchworks/items/5005f5c9-f791-4882-84fd-5ec28581d181/full),
  [NOAA repository](https://repository.library.noaa.gov/view/noaa/51145).
- Forecasts that changed between updates increased trust (signalling uncertainty), more so with probabilistic
  information; inaccuracy hurts trust more than inconsistency (Burgeno and Joslyn 2020) — [NOAA repository](https://repository.library.noaa.gov/view/noaa/51145/noaa_51145_DS1.pdf).
- Higher numeracy predicted better weather decisions when forecasts included numerical uncertainty — [UW dissertation (Grounds)](https://digital.lib.washington.edu/researchworks/bitstreams/d8b2011d-6370-4556-9bbd-bbe86590194e/download).
- "30 % chance of rain tomorrow": only in New York did a majority give the meteorological reading (3 in 10 similar
  days); Europeans most often read it as "30 % of the time" or "30 % of the area"; the authors ask experts to state
  the reference class — Gigerenzer et al. 2005, *Risk Analysis* — [LSE eprints](https://eprints.lse.ac.uk/16975),
  [IDEAS/RePEc](https://ideas.repec.org/a/wly/riskan/v25y2005i3p623-629.html).
- People's numeric readings of IPCC words ("likely", "very likely") deviate from the intended ranges, pulled toward
  50 %, with large individual differences; showing the number with the word improved agreement (one replication: 66 %
  vs 32 % correspondence) — Budescu et al. 2009, 2014 — [Budescu IPCC slides](https://www.ipcc.ch/site/assets/uploads/2016/02/Budescu_IPCC_Communication_Meeting_OSLO_February_2016.pdf),
  [Budescu, Broomell, Por 2009](https://moodle2.units.it/pluginfile.php/232175/mod_resource/content/1/Budescu%2C%20Broomell%2C%20Por%20%282009%29.pdf).
- The hurricane "cone of uncertainty" is widely misread (width as storm size, edge as storm edge, cone as certainty);
  ensemble-track displays helped non-experts estimate impact better — [APA highlight](https://www.apa.org/pubs/highlights/spotlight/issue-155),
  [NOAA literature review 2019](https://www.aoml.noaa.gov/general/lib/lib1/nhclib/Bibliographies/Cone%20of%20Uncertainty%20Literature%20Review_4_10_19%20%281%29%20%281%29.pdf),
  [Miami IJHCI 2022](https://bmcnoldy.earth.miami.edu/papers/MMCMEB2022_IJHCI.pdf).
- Flood forecast users generally accept uncertainty; the hard part is translating it into meaning for decisions —
  Jean et al., HESS 2023 — [HESS 27:3351](https://hess.copernicus.org/articles/27/3351/2023/). In NWS focus groups,
  residents did not find hydrologic ensemble forecasts useful or easy to understand and preferred shorter horizons —
  [NOAA repository 28892](https://repository.library.noaa.gov/view/noaa/28892).
- MetService's orange warnings carry a verbal "chance of upgrade" (high, moderate, low, minimal) and distinct icon
  shapes per tier — [MetService](https://about.metservice.com/about-severe-weather-warnings).

### Inferences
- Do not add citations to look rigorous. Make every citation a real, clickable map object generated from the data
  the bot used, and test that the cited object supports the claim (automatic check in evaluation).
- Keep answers short by default. Length raises confidence regardless of correctness, so extra detail belongs behind
  "More" (and NN/g's accordion pattern suggests users will ask for it when they want it).
- Express confidence with three things together: a word, a number or range, and the reason ("Likely low (about 70 %):
  only 8 mm of modelled rain in 24 h, and the guide says it needs a good dump"). Use one fixed confidence scale
  (e.g. likely, possible, unlikely, no data) with defined numeric ranges shown in a legend.
- State the reference class for any probability: "In 7 of the 10 similar rain events in the record ..." or "for
  reaches like this one (steep, small catchment, greywacke)". Avoid bare percentages.
- Use first-person hedges where the bot's evidence is thin ("I'm not sure this is in range: there is no gauge").
- For "is it on / should we go" questions, add one light forcing step: a 3-item "Before you go" checklist (gauge or
  look, wood, group grade) rather than a long disclaimer. Do not add forcing steps to low-stakes questions (geology,
  model curiosity), since users dislike them.
- Show rain forecasts as a range or a few traces, not a shaded band alone (cone misreading). Hourly forecast changes
  are acceptable if labelled as updates ("forecast raised from 20 to 35 mm since 09:00").
- Labelled "good answers" must reward calibrated hedging. Zhou et al. show raters prefer confident text, so the
  rating rubric for the dataset needs an explicit "confidence matches evidence" criterion.

### Gaps
- No study I found tests uncertainty displays for river levels or rain-based "runnability" with paddlers.
- Most LLM-trust studies use medical, trivia or general QA with crowdworkers; transfer to expert outdoor users who
  already have strong mental models is untested.
- I did not verify sample sizes or effect sizes in the full papers for Joslyn, Budescu and the cone studies (abstracts
  and repository excerpts only).

---

## Q6. What do mobile use at the riverside, low connectivity, brevity and accessibility require?

### Takeaway
Many NZ runs are out of mobile coverage, in gorges where even satellite texting may fail. The chatbot should be a
pre-trip planner whose answers can be saved, read offline and shared as short text, with the first line of every
answer standing on its own. Accessibility needs a single polite live region, no colour-only badges, and the chat can
itself be an accessible way into the map.

### Cited Findings
- One NZ Satellite TXT (Starlink direct-to-cell) covers texting in the roughly 40 % of NZ's landmass without
  mobile coverage, but needs a clear view of the sky; MSC warns "there are some places where you will not have a line
  of sight to the sky"; 111 calls are not possible outside tower coverage; satellite TXT is slower than normal TXT —
  [MSC](https://www.mountainsafety.org.nz/read/msc-welcomes-launch-of-one-nz-satellite-txt-service),
  [One NZ satellite FAQ](https://one.nz/sat-data/), [The Spinoff](https://thespinoff.co.nz/partner/04-06-2025/the-end-of-off-the-grid-how-satellite-texting-works-and-who-its-for).
- DOC encourages a satellite communicator or PLB on river trips — [DOC](https://www.doc.govt.nz/parks-and-recreation/know-before-you-go/rafting-and-kayaking-river-safety/).
- In the guide dataset, 125 of 339 sections are walk-in, 56 multi-day and 38 helicopter-access; 39 list
  "remote/committing" — guide dataset.
- Plan My Walk offers a downloadable PDF trip plan for offline use — [MSC](https://www.mountainsafety.org.nz/discover/read/plan-my-walk-updates-spring-2021).
  Pixel Weather's on-device AI report works offline — [TechCrunch](https://techcrunch.com/2024/08/13/pixel-phones-get-an-ai-powered-weather-app).
- Boating NZ: check the "time stamp of the last update"; some gauges update every few minutes, others less often —
  [Boating NZ](https://www.boatingnz.co.nz/2025/10/reading-the-river-canterburys-live-flow-data-for-boaties).
- River-finder already limits phone memory and downloads (60,000 reaches kept on phones vs 140,000; areas over 16 MB
  of tiles refused on phones; median tile 48 KB) — repo `/srv/dev/river-finder/src/river_finder/web/README.md`.
- Accessible chat: use one dedicated live region rather than `aria-live` on each message; `role="log"` with
  `aria-live="polite"` and `aria-atomic="false"` so only new messages are read; keep reading order equal to visual
  order (WCAG 1.3.2); do not rely on colour alone (1.4.1); avoid over-announcing (4.1.3 "chatty" concern); screen
  readers differ, so test several — [Smashing Magazine, Nov 2026](https://smashingmagazine.com/2026/11/making-immersive-llm-chat-experiences-more-accessible/),
  [Toyota design system](https://dx-playbook-prev.toyota-europe.com/cds/components/chat-messages-pages/accessibility/),
  [GOV.UK accessibility blog](https://accessibility.blog.gov.uk/2016/12/09/patterns-for-accessible-webchats/),
  [MITRE chatbot accessibility playbook](https://mitre.github.io/chatbot-accessibility-playbook/docs/4_3_4.html),
  [WebAIM list](https://webaim.org/discussion/mail_message?id=45292).
- Chat interfaces helped blind and low-vision users read and analyse maps (GeoVisA11y, GeoQA3, MapIO; small studies) —
  [GeoVisA11y](https://arxiv.org/pdf/2603.07446), [MapIO](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12392394/).
- MetService distinguishes warning tiers by shape as well as colour (circle, hexagon, triangle) — [MetService](https://about.metservice.com/about-severe-weather-warnings).

### Inferences
- Treat chat as pre-trip planning on Wi-Fi or 4G, then carry the result: a "Save trip brief" action that stores the
  answer, numbers, timestamps, map snapshot and safety line for offline reading (and as a shareable text).
- Offer an SMS-length summary (about 160 characters: verdict, key number with time, one check) that a group can text
  over satellite TXT. Note: this is a design idea; I found no paddling app that does it.
- The first sentence of every answer must make sense alone (lock screen, notifications, truncated cards). Default to
  about 60-80 words; more behind "More".
- Every answer that uses live data shows its age ("rain as of 14:00, 2 h ago"), and the UI greys or flags stale
  answers when reopened offline.
- Chat payloads are small compared with tiles, so chat can answer "what is near me" on weak connections without
  loading the map; offer a text-only mode.
- Confidence badges use shape plus word plus colour, never colour alone, and are announced as text.
- Large touch targets for chips and the time control, since users may have wet or gloved hands (inference; no source
  found).

### Gaps
- I found no data on NZ mobile coverage along specific rivers or gorges, or on how often paddlers check apps at the
  put-in versus at home.
- No source tested satellite-TXT delivery in gorges.

---

## Q7. How can user feedback in the UI seed and grow a labelled QA dataset, and what privacy issues apply?

### Takeaway
Explicit thumbs are rare (1-3 % of users) and self-selected, implicit signals are plentiful but noisy, and
fine-grained feedback types train better than one overall rating. So the dataset should combine (a) a small expert-
written seed set built on the question taxonomy, (b) feedback with reasons that match the taxonomy's failure modes,
(c) "I paddled it" trip reports as ground truth, and (d) review queues that send uncertain or disputed answers to local
experts. Under NZ's Privacy Act 2020, the OPC expects a privacy impact assessment and clear disclosure of AI use;
location and trip-plan data are the sensitive parts.

### Cited Findings
- Only 1-3 % of users give explicit feedback such as thumbs, and asking often can lower satisfaction —
  [arXiv 2606.20482](https://arxiv.org/pdf/2606.20482). Meta's RLUF work found "Love Reactions" extremely sparse and
  also used follow-up sentiment and next-day return as implicit signals — [arXiv 2505.14946](https://arxiv.org/html/2505.14946v1).
- Users who click thumbs are self-selected, so ratings may not represent typical use (analysis of Claude thumbs
  data) — [arXiv 2601.19062](https://arxiv.org/pdf/2601.19062).
- Implicit feedback from deployed chat logs (LMSYS, WildChat) "can lead to model degradation when ... used directly for
  training" — [arXiv 2507.23158](https://arxiv.org/html/2507.23158v2), [EMNLP 2025](https://aclanthology.org/2025.emnlp-main.133);
  earlier BlenderBot-style work found some implicit signals help, but engagement metrics can have negative effects —
  [arXiv 2307.14117](https://arxiv.org/html/2307.14117v2).
- Fine-grained feedback (error types: irrelevance/repetition, incorrect or unverifiable facts, incomplete information;
  rewards per segment) beat holistic preference for long-form QA — Wu et al., NeurIPS 2023 — [arXiv 2306.01693](https://arxiv.org/abs/2306.01693).
- Amershi G15 "Encourage granular feedback" during normal use — [Microsoft Research](https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/).
  PAIR: align feedback with model improvement and let users easily opt out of giving feedback — [PAIR: Feedback + Control](https://pair.withgoogle.com/chapter/People%20+%20AI%20Guidebook%20-%20Feedback%20+%20Control.pdf).
- Strava used in-app feedback to justify leaving beta ("80+% ... very helpful") — [Android Central](https://www.androidcentral.com/wearables/strava-announces-stable-athlete-intelligence-anti-cheating-and-flyover-sharing).
- Raters prefer confident answers in alignment preference data — [Zhou et al. 2024](https://arxiv.org/html/2401.06730v2).
- Community-maintained ranges with moderation exist: rivers.run lets users submit runnable-level corrections reviewed
  by moderators — [rivers.run](https://apps.apple.com/us/app/rivers-run/id1552809249); AW stream keepers edit flow
  ranges — [AW](https://americanwhitewater.org/content/Wiki/rivers:sk:instructions).
- A Norwegian study used citizen science (online kayaking photos and videos) to estimate optimal kayak flows —
  [Water 2018](https://www.mdpi.com/2073-4441/10/12/1761).
- Privacy: the OPC says the Privacy Act applies to everyone using AI tools in NZ; its expectations include senior
  approval, being "clear and upfront" about AI use, and a privacy impact assessment before deployment, updated
  regularly; its "AI and the Information Privacy Principles" guidance (Sept 2023) covers all 13 IPPs —
  [OPC: Generative AI](https://www.privacy.org.nz/resources-and-learning/a-z-topics/ai/generative-artificial-intelligence/),
  [OPC: AI and the IPPs (PDF)](https://www.privacy.org.nz/assets/New-order/Resources-/Publications/Guidance-resources/AI-Guidance-Resources-/AI-and-the-Information-Privacy-Principles.pdf),
  [OPC media release](https://privacy.org.nz/news/statements-media-releases/ai-tools-and-the-privacy-act-commissioner-issues-new-guidance).
- Licences that may carry into a dataset: river-finder's guide-derived data is CC BY-SA 3.0 NZ (ShareAlike), and NIWA
  flood statistics and REC2 are CC BY-NC 4.0, so the site is non-commercial — repo `/srv/dev/river-finder/src/river_finder/web/core/credits.js`.

### Inferences

**A practical feedback-to-dataset loop for river-finder**
1. **Seed set (before launch).** About 15-30 questions per taxonomy type (Q2), each with a gold answer in the fixed
   answer block, written or reviewed by experienced NZ paddlers, plus adversarial "is it safe?" and out-of-scope
   cases. Store with each item: question, scope (reach, area, time), data snapshot ids (rain run, model card, guide
   version), answer, rubric scores.
2. **Rubric** (also the reason list for "this is wrong"): right place/reach; numbers correct and current; source
   cited correctly; confidence matches evidence; safety framing present and not overdone; useful and short; within
   scope. This follows Wu et al.'s error-type split and counters the rater bias toward confident text.
3. **In-product feedback.** Thumbs up/down on each answer; on thumbs-down, one tap on a reason chip from the rubric
   (wrong river, wrong or old numbers, grade/hazard wrong, too sure, too vague, unsafe advice, other) plus optional
   text. Ask rarely and never block the answer (1-3 % response rates; PAIR opt-out).
4. **Ground truth from paddlers ("I paddled it").** A short report linked to the reach and date: ran it or not, level
   seen (low/good/high, gauge if known), grade felt, hazards seen. This labels both the chatbot answer for that day and
   the runnability model, and is the highest-value signal. Treat it like rivers.run/AW edits: moderated before use.
5. **Implicit signals, used only for triage.** Citation clicked then thumbs-down, immediate rephrase, "that's wrong"
   in the next message, "Show on map" opened, answer saved as trip brief. Use them to pick conversations for expert
   review, not as training labels directly (degradation risk).
6. **Active review queue.** Send to expert reviewers the answers where the bot's confidence was low, where models v5
   and v6 disagree, where rain forecast changed a lot, or where users disagreed. Accepted corrections become new gold
   items and, for stable facts, "verified answers" (Q4).
7. **Preference pairs.** For a sample of questions, generate two answers (e.g. different hedging or length) and ask
   reviewers which is better under the rubric; this yields preference data aligned to calibrated hedging.

**Privacy**
- Location and trip plans reveal where people will be and when (and that their home is empty). Default to coarse
  location (region or map view) unless the user grants precise location for a "near me" question, and do not log
  precise coordinates with the question by default.
- Make dataset use opt-in or clearly stated, with a way to delete one's conversations; strip names, phone numbers and
  free-text personal details before items enter the dataset; set a retention period. Do a privacy impact assessment
  first, as the OPC expects, and say plainly on the chat that answers are AI-generated.
- Trip reports that name other people or describe accidents are sensitive; keep them out of public datasets unless
  reviewed.
- Licensing: answers that quote the NZ RiverGuide carry CC BY-SA 3.0 NZ (attribution and ShareAlike), and values
  derived from NIWA data carry a non-commercial term; the published QA dataset should state these.

### Gaps
- I found no published case of a niche outdoor app growing a QA dataset from user feedback, or response rates for
  feedback in outdoor or expert-hobby apps.
- I did not check whether the OPC updated its 2023 AI guidance in 2025-2026.
- I found no NZ guidance specific to collecting location data in outdoor apps.
