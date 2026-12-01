# Audit: model leads and reference-run extents against public sources (rf-eeu, rf-zmy.6, 2026-11-30)

Desk research for two beads that asked for a human check:

- **rf-eeu**: are the model's new leads documented whitewater? The leads are the `river_in_guides = False` rows of
  `models/audits/v6_top_runs.csv` (15 runs) and the v3 list in the bead (7 more rivers not in that set).
  It also asks for two data checks: the Roaring Lion and the Waiapu.
- **rf-zmy.6**: put-ins, take-outs and grades that "only Sean knows", and the 13 no-go spots without a place.

No label or code file was changed in this pass; the labels were applied on 2026-12-01 (see "Applied" at the end). Proposed labels are in the session scratchpad:
`proposed_labels.toml` (4 runs) and `proposed_not_runnable.toml` (4 spots). Their content is repeated below.

## Method and limits

- **Read directly**: NZ RiverGuide (the API cache `data/labels/nogo/riverguide.json`, fetched 2026-11-30, with
  full entry, exit and description text) and whitewater.nz (site search and articles).
- **Through web-search results only**: packraftingtrips.nz, doc.govt.nz, nzherald.co.nz, Wikipedia,
  community.nrs.com and NIWA (webstatic). The session proxy refuses these hosts (HTTP 403, host not allowed),
  so I could not open the pages. Facts from them are what the search results quote. They are marked
  "(via search)" and are worth a check by eye.
- **Placing points**: OSM roads and tracks (`data/nz1m/access.gpkg`), LINZ river names (`data/nz/linz/`), mapped
  waterfalls (`data/nz1m/waterfalls.gpkg`) and the live 1 m network (`data/nz1m/reaches.parquet`), all read only.
  I put every proposed point through `models.map_section` on a light frame built from the 1 m reaches. The frame
  snaps to reach ends, not midpoints, so it can differ by half a reach from the live table.
- **Accuracy terms** follow `guide_research.json`: *high* is under about 0.5 km (a named bridge or road end found in
  OSM), *medium* is about 1–2 km, and *low* is worse, or only an order of features.
- I sent no messages and used no forms. I read a handful of pages per river.
- An unread source that could settle several North Island questions: the *New Zealand Recreational River Survey*
  (Egarr & Egarr 1981; NIWA Water & Soil Misc. Publ. 14 for the North Island and 15 for the South Island). Its
  search snippets cover the Mangakahia, a Waima "tributary of the Kaihu" and the Awaroa, but the OCR is garbled
  and the PDF host is blocked here.

## Summary

| | count |
|---|---|
| Leads checked | **22** (15 from v6, 7 more from the v3 bead list) |
| Documented as paddled whitewater (grade 2 or more) | **2**: Otoko (kayak; no section or grade online), Mikonui (packraft II with one III, plus a Whitewater NZ access note on the kayak put-in) |
| Packraft only, easy water | **6**: Dart, Moeraki, Poulter, Pyke, Clarke (all I/II) and Siberia Stream (I+/III−) |
| No evidence found | **14**: Mahitahi, the unnamed Taramakau reach, Joe, Joe's, Te Naihi, Mueller, Ongarue, Haast (Gates of Haast), Mangaturuturu, Olivine, Hidden Falls Creek, Esk, Mangakino Stream, Awaroa |
| Proposed run labels | **4**: Tuakopae, Mangakahia and Mangakarengorengo (each replaces the name-only reference entry), and Mikonui (new) |
| Proposed no-go spots | **4**, all of low accuracy: Teviot Slot Machine, Cleddau un-run rapid, and two Makawhio spots (Stop Sign and the slip-rapid entrance drop) |
| OSM portage tags | Still blocked: two tries at `overpass-api.de`, both ended in a TLS connection reset |

Main points:

1. **Most of the strongest new leads are unexplored, or at least unpublished, South Westland and Fiordland
   rivers.** These are Mahitahi, Joe, Te Naihi, Mueller, Olivine and the Gates of Haast. "No evidence found"
   does **not** mean "not runnable".
2. **The packraft-documented leads are grade I/II valley rivers** (Dart, Poulter, Moeraki, Pyke, Clarke). Their
   1.5 grade is below the project's grade-2 floor. This repeats the v3 finding that the model rewards big rivers
   in confined valleys.
3. **Some reference runs are already published.** NZ RiverGuide has the Tuakopai (Sean's spelling), the
   Mangakarengorengo ("Ngamuwahine Bridge to McLaren Falls"; Sean's note says "not in online guides") and the
   Mangakahia Gorge. Their guide points place cleanly from put-in to take-out. The "Waima" is ambiguous: the
   RiverGuide Waima is a Kaihu tributary, not the Hokianga Waima that the name rule now labels.
4. **Two placement faults were found along the way.**
   - The research record "Ngamuwahine Bridge to McLaren Falls" snaps its put-in to REC2's upper "Mangakarengorengo"
     (LINZ: Te Ahuru Stream, 1.4 km away). On the light frame the section runs 6.0 km: first about 2.9 km of
     flat Te Ahuru (21–64 km²), then the gorge. It misses the Ngamuwahine. It needs
     `put_in_river = "Ngamuwahine River"`.
   - In the v3 audit, the Mueller is a Turnbull tributary, not a Landsborough tributary.

## Part 1: rf-eeu leads

Rank is the v6 rank (or v3, marked). "Run" is the model's stretch from the CSV. Points are given only where a
source names a place.

| River (region) | Rank | Model run | Verdict | Section and grade from the source | Points (accuracy) | Sources and notes |
|---|---|---|---|---|---|---|
| Mahitahi River (West Coast) | 3 (v3 37) | 8.7 km, 7.6 m/km, MAF 852, 2.6 km from a road | **No evidence** | – | – | Fish & Game access brochure: access up and down from the SH6 bridge, jet boats on the lower river; Mahitahi Lodge lends kayaks for flat water (via search). No whitewater trip found. |
| Dart River (Otago) | 19 | 1.3 km, 13.5 m/km, just above the Beans Burn confluence (8 m DEM) | **Packraft only** | packraftingtrips.nz "Dart River (I/II) from Daley's Flat Hut" to Chinamans Bluff; solid II at about 250 m³/s; a landslide portage before Chinamans Bluff | not placed (grade below 2) | [packraftingtrips ?p=40](https://www.packraftingtrips.nz/?p=40) (via search). DOC: the Dart Track has been closed by a large slip between Daleys Flat and Chinamans Bluff until at least December 2026. Te Korokā (Slip Stream) is a specially protected area. |
| unnamed, = Taramakau above Jacksons (West Coast) | 27 | 1.4 km, 4.3 m/km; ends 0.1 km above the RiverGuide put-in | **No evidence for the stretch** (next to a guide run) | RiverGuide "Jacksons to Kumara" (2) starts where this run ends | – | REC2 leaves these reaches unnamed, so `river_in_guides` is False. This is a low-value lead. |
| Joe River (West Coast, Arawhata tributary) | 34 | 3.5 km, 37.6 m/km, more than 20 km from a road | **No evidence** | – | – | No trip found. The NRS Olivine trip (below) paddled out on the Arawhata. |
| Joe's River (Southland, Arthur River tributary) | 36 | 1.1 km, 19 m/km (8 m DEM) | **No evidence** | – | – | DOC Fiordland kayaking rules limit paddling on rivers that flow into Milford Sound (Arthur: clean-craft rule) (via search). |
| Te Naihi River (West Coast, Waiatoto tributary) | 47 | 4.8 km, 30.5 m/km, remote | **No evidence** | – | – | No trip found. The packraft "Waiatoto via the Wilkin" does not mention it. |
| Moeraki River (West Coast) | 55 (v3 78) | 2.3 km, 8.3 m/km, above Lake Moeraki | **Packraft only** | "Moeraki River (I/II) from Boulder Creek to the ocean", across Lake Moeraki; carries at low flow | Boulder Creek joins at about 169.329, −43.765 (LINZ; the lower half of the run) | [packraftingtrips ?p=654](https://www.packraftingtrips.nz/?p=654) (via search). A micro-hydro scheme for the lodge is on the river. |
| Mueller River (West Coast, **Turnbull** tributary) | 59 (v3 47) | 5.5 km, 33 m/km, 7.4 km from a road | **No evidence** | – | – | Wikipedia: 17 km, joins the Turnbull 14 km from its mouth. A 2018 Turnbull–Okuru packraft blog crossed nearby. The v3 audit's "Landsborough tributary" is wrong. |
| Poulter River (Canterbury) | 62 (v3 22) | 1.7 km, 4.3 m/km, near the Waimakariri confluence | **Packraft only** | "Poulter River (I/II) via Casey Saddle": Casey Hut to Mt White Bridge; a few grade II spots | not placed (grade below 2) | [packraftingtrips ?p=458](https://www.packraftingtrips.nz/?p=458) (via search). DOC: a stock-exclusion fence crosses the lower river (a strainer). It is man-made, so not a no-go label. |
| Otoko River (West Coast, Paringa tributary) | 64 | 6.3 km, 7.9 m/km, to the Paringa confluence | **Documented (kayak)** | Whitewater NZ "Solo on the Otoko": a solo run by Kerry Hoglund, with photos of an earlier descent by Tony Ward-Holmes, Erik Bradshaw, Richard Lang and Jonathan Hunt. No section or grade online. | – (no place given) | [whitewater.nz/solo-on-the-otoko](https://whitewater.nz/solo-on-the-otoko/) (article dated 2003; the text is in the club magazine). The Paringa packraft trip notes that the "glacier-fed Otoko" makes the Paringa murkier below the forks. |
| Ongarue River (Wanganui) | 69 (v3 79) | 1.9 km, 7.5 m/km, near Waimiha, 62 m from a road | **No evidence for this stretch** | Commercial one-day canoe trips run "on the Ongarue" (grade 1, Taumarunui area) | – | Blazing Paddles listings (via search). Wikipedia lists Wilton Falls and Kawauariki Falls on the upper Ongarue, which are mapped at 175.50–175.53 E, not on this run. |
| Siberia Stream (Otago) | 70 | 1.1 km, 12.8 m/km, on the Siberia flats (8 m DEM) | **Packraft only** | Gillespie Pass circuit: "Siberia Stream (I+/III−)", gentle I+ wave trains on the flats down to about Siberia Hut. The Siberia Gorge below "isn't paddleable unless in flood"; a packrafter was rescued in a steep section. | not placed (ends unclear) | [packraftingtrips ?p=3031](https://www.packraftingtrips.nz/?p=3031) (via search). |
| Haast River (West Coast) = **Gates of Haast** | 77 | 3.3 km, 43 m/km, 141 m drop, on SH6 | **No evidence found** | – | The mapped waterfall "Gates of Haast" (LINZ/OSM, 4 m) is at 169.3801, −44.0398, on the run | Tourism sources call it "a series of rapids"; jet boats run the lower river. No kayak report or video was found in two searches. It may have been run without a write-up: Sean to say. |
| Pyke River (Southland) | 78 | 1.5 km, 10.9 m/km, at Durwards Creek (8 m DEM) | **Packraft only** | Hollyford–Pyke loop (I/II): packrafters walk up the Pyke to Durwards Creek and paddle down past Lakes Wilmot and Alabaster | not placed (grade below 2) | [packraftingtrips hollyford-pyke](https://www.packraftingtrips.nz/hollyford-pyke/) (via search). |
| Mangaturuturu River (Wanganui) | 82 | 1.1 km, 18.6 m/km: the last km above the Manganui-o-te-ao | **No evidence** | It joins the Manganui-o-te-ao **inside** the RiverGuide Makatote section, 3.3 km above its Hoihenga-bridge take-out | – | Packraft pages note the Manganui-a-te-ao's sensitive access (iwi, private land). |
| Olivine River (Southland), v3 only | v3 38 | 2.8 km, 23 m/km, above the Olivine gorge (8 m DEM), remote | **No evidence of a descent** | A 2021 NRS trip report walked into the Olivine headwaters, scouted "the rapids hidden in this gorge" on foot, and paddled out on the Arawhata ("we will be back with whitewater kayaks"). | – | community.nrs.com "Extreme Tramping … Olivine Wilderness" (via search). Wilderness area: no helicopter access. |
| Clarke River (West Coast, Landsborough tributary), v3 only | v3 52 | 5.2 km, 11.3 m/km | **Packraft only** (lower part) | "Clarke River (I/II) from Rough Creek": out and back from Clarke Bluff. Above Rough Creek, "class III drops initially, then … probably class IV or more" (not paddled). | Rough Creek confluence at about 169.559, −43.894 (network); the v3 run starts about 1 km above it, in the steep part | [packraftingtrips ?p=1210](https://www.packraftingtrips.nz/?p=1210) (via search). The Whitewater NZ "Exploring the Clarke" article is about a Grey River tributary, not this river. |
| Hidden Falls Creek (Southland), v3 only | v3 41 | 1.1 km, 36.5 m/km, about 4.5 km above Hidden Falls (31 m, OSM) | **No evidence** | – | – | Only the Hollyford Track and the Hidden Falls walk are documented. |
| Mikonui River (West Coast), v3 only | v3 83 | 8.8 km, 6.2 m/km, down to the coast | **Documented (packraft II, kayak access)** | packraftingtrips: grade II with one III (portageable) from the end of Totara Valley Rd to the SH6 bridge 4.5 km past Ross; no gauge, drops fast | Put-in: OSM end of Totara Valley Rd, **170.8579, −43.0007** (medium: 0.3 km from the channel). Take-out: OSM SH6 × Mikonui, **170.7687, −42.9088** (high). 16.9 km on the 1 m network. | [packraftingtrips ?p=602](https://www.packraftingtrips.nz/?p=602) (via search) and [Whitewater NZ access note](https://whitewater.nz/road-access-to-mikonui-and-totara-in-jeopardy/) ("the access road to the put-in for the Totara and Mikonui Rivers"). **Proposed.** |
| Esk River (Canterbury), v3 only | v3 48 | 4.9 km, 12 m/km, gorge | **No evidence** | – | – | Only the Waimakariri gorge trips are documented. |
| Mangakino Stream (Waikato), v3 only | v3 50 | 1.7 km, 22.7 m/km, ignimbrite, 45 m³/s MAF | **No evidence** | – | – | – |
| Awaroa River (Waikato), v3 only | v3 91 | 1.1 km, 6.8 m/km, mudstone gorge | **No evidence** | – | – | The NIWA survey's "Awaroa" is a Northland river (Herekino), a different one. |

### Data check: the Roaring Lion (0 m/km on the 8 m DEM)

- **On the 1 m network the flat is gone.** The Roaring Lion falls at 10–16 m/km over its lower 24 km (from about
  126 km² down). It eases to 4–5 m/km over the last 2 km above the Karamea, where it is 220 m high, and LiDAR
  covers the whole reach. The 0 m/km was an 8 m DEM artefact. The same profile has the Karamea flat (a pool) for
  1.3 km below the confluence, then a 35–45 m/km drop over about 0.5 km. That drop matches the **Roaring Lion
  rapid** on the Karamea.
- **Sources do not describe a steep gorge river.** Packrafting guides call the Roaring Lion "mostly grade II/III−
  with one outstanding grade IV boulder garden about 2 km from the hut". Another page has two grade IV rapids
  before Roaring Lion Hut, both easy to portage. The serious feature is the Karamea's Roaring Lion rapid below
  the confluence: about 800 m of class V with "house-sized boulders". Commercial raft trips run it; packrafters
  usually portage it on the left. Sources: [packraftingtrips karamea](https://www.packraftingtrips.nz/karamea/),
  [?p=4003](https://www.packraftingtrips.nz/?p=4003), [rivers.co.nz 3-day Karamea](https://rivers.co.nz/expeditions/3-day-karamea)
  (via search).
- **Conclusion.** The Roaring Lion is a moderate-gradient bouldery river, II–IV, not the "steep gorge river"
  of the v3 audit. Its rank came from flood size and gorge depth. The 1 m table now measures it properly.

### Data check: the Waiapu MAF (646 m³/s from 79 km²)

- **Which reach.** The run (v3 rank 85, −37.86, 178.04–178.06) is the upper **Tapuaeroa River**, which LINZ names.
  REC2 calls it "Waiapu River" all the way up, and REC1 uses the same name. It drains the north side of Mt
  Hikurangi.
- **The join is not the fault.** Each of our reaches matches its own REC1 reach (5002469, 5002457, 5002420,
  5002452 …), and the areas agree (for example REC1 77.7 km² against our 76.7–78.0 km²). The 1 m table has the
  same values as REC1: Henderson & Collins (2018) MAF 475 m³/s at 58.7 km², 629–654 m³/s at 77–80 km², and
  1,012 m³/s at 123 km². That is 8.1–8.2 m³/s/km². The MAF outliers audit
  (`docs/audits/maf-outliers-2026-11.md`) also kept the value as H&C's own estimate.
- **Is it plausible? Probably not; it looks about 2× too high.**
  - The same H&C series is inconsistent along the river: 1,012 m³/s at 123 km², then only 1,122 m³/s at
    233 km² (4.8 m³/s/km²) and 1,269 m³/s at 324 km² (3.9).
  - The gauge **Waiapu at Rotokautuku Br** (1,378 km², 37 years) has a gauged 2.33-year flood of 2,454 m³/s
    (1.78 m³/s/km²; `data/nz1m/gauges.json`), and H&C agrees there (2,346).
  - Scaled to 79 km² with A^−0.25, that gauge gives about 3.6 m³/s/km², or about 290 m³/s. H&C is 2.2× that.
    Hikurangi is wetter than the basin average, but the step from 8.2 down to 4.8 m³/s/km² between 123 and
    233 km² says the upper value is a regression artefact.
- **Suggestion.** Flag the reach (or use the `maf.toml` cap and refill). Treat the lead as a mid-size
  (about 300 m³/s MAF) creek. No paddling record of the Tapuaeroa was found. Trampers use its bed and the gorges
  above the Huitatariki as the route to Oronui Hut.

## Part 2: rf-zmy.6 extents and points

| Run | Verdict | Public section and grade | Points (accuracy) | Placed (1 m frame) | Notes |
|---|---|---|---|---|---|
| **Tuakopae Stream** (Kaimai; "Tuakopai") | **Documented** | RiverGuide "Tuakopai", **4+** (hardest 5), 5.5 km, 80 m/km; first run in 2004; landowner permission and fee | Put-in: SH29 Tuakopae Bridge, 175.96046, −37.85018 (high). Take-out: "next bridge on SH29" = SH29 Kaukaumoutiti Stream bridge, 175.99634, −37.8242 (high). Same as the rf-bl3 research record. | 5.54 km, put-in to take-out (the name rule now keeps 2.75 km) | **Proposed** as a replacement. It needs `take_out_river = "Kaukaumoutiti Stream"`, or the take-out snaps 2.4 km up the Tuakopae. |
| **Mangakahia River** (Tutamoe) | **Documented** | RiverGuide "Mangakahia Gorge", **3+**, 8 km, 15 m/km | Put-in: the guide point at the Kaikohe Rd bridge, 173.7112, −35.6004 (high; 15 m from the OSM bridge). Take-out: "where the river first meets the Waimatenui road at **G.Ref 799 214**", read as NZMS260/NZMG E2579900 N6621400, which is **173.7637, −35.6062**. It is 15 m from OSM Waimatenui Rd and 51 m from the river (about 100 m, the precision of the grid reference). | 8.28 km (stated 8 km); the name rule now keeps 15.4 km from a 3 km² headwater | **Proposed** as a replacement. The research record's take-out (−35.63, 173.76, "low") is 0.56 km off the river, but it still snaps to the same path; the decoded point is better. |
| **Mangakarengorengo River** (Kaimai; held out) | **Documented** (contradicts "not in online guides") | RiverGuide "Ngamuwahine Bridge to McLaren Falls", **3** (The Abyss 5), 3 km; classic flood run | Put-in: "the Ngamuwahine bridge" = SH29 over the Ngamuwahine, 176.01601, −37.81733 (high, about 100 m). Take-out: McLaren Falls Rd bridge, 176.04515, −37.80564 (high). | 3.85 km (stated 3 km) | **Proposed**, still `held_out`. The only steep REC2 "Mangakarengorengo" is this lower 3 km; the REC2 piece above is LINZ's Te Ahuru Stream at about 2 m/km. v6 already puts the RiverGuide record in the test split, so there is no leakage. **Research fault**: that record's put-in snaps to the Te Ahuru (6.0 km, the first 2.9 km on the flat Te Ahuru) and needs `put_in_river = "Ngamuwahine River"`. |
| **Waima River** (Tutamoe) | **Ambiguous**: two rivers | RiverGuide "Waima – To Donnellys Crossing", **4+** (hardest 5), 6 km. This Waima drains **south to the Kaihu**. Sean's entry says "near Omapere/Kaikohe", and the name rule labels the **Hokianga** Waima (outlet 173.583, −35.422); no source describes a run on that one. | If the RiverGuide run is meant: put-in at the OSM end of Waima River Rd, 173.63472, −35.67542 (high, "top end of Waima River Road where the road becomes 4WD track"). Take-out at the Katui Rd bridge at Donnellys Crossing, 173.61887, −35.71015 (medium; the guide names only the locality). | 7.74 km (stated 6 km) | **Not proposed.** It is a commented alternative in the file. The research take-out ("settlement", −35.716, 173.609) is 0.7 km off the river; the Katui Rd bridge is better. An unnamed mapped fall at 173.6207, −35.7056 lies about 6 km down the run, perhaps the "second gorge". |
| **Waipoua River** (Tutamoe; "Waipo") | **Not placeable** | RiverGuide "Waipoua", **2**, with no text and no take-out | The guide point is where Waoku Rd crosses the 7 km² headwater, 173.6432, −35.6317 (as published). SH12 crosses 13.2 km down. That pair is a guess, not a source. | – | Needs Sean. |
| **Wainui River** (Kaimai flood run) | **No published extent** | NZ Herald (Bay of Plenty Times, 2011): a Wainui near **Apata**, which drains an alpine swamp on the Kaimai and reaches Tauranga Harbour just north of Omokoroa. First run in 2007 (McCormick, Anderson, Greg Thomas, Tim Pickering, Arnt Schäflein), run a handful of times since; a 20 m waterfall is in the photos. | – | – | Needs Sean. The DOC "Wainui Falls" track is in Golden Bay, a different river. |
| **Mohaka: Glenfalls put-in** | **Confirmed by DOC** | – | DOC Glenfalls Campsite: −39.14135756, 176.67343644 (as published; 138 m from the Mohaka) | – | Matches the research record. |
| **Mohaka: Everetts take-out** | **Confirmed by DOC**, with a change | packraftingtrips (via search): the run "used to end at Everetts", but a slip has closed the access road. It now ends at **Bridget's Clearing** (camping, toilets), "through the pines off Auroa Road", about 11 km from Glenfalls. The biggest rapid (II/II+) is just before it. | DOC Everetts Campsite: NZTM E1920499 N5667015, −39.08391287, 176.70598949 (as published), the same as the research point. Bridget's Clearing has no published coordinates; the Auroa Rd track ends near 176.706, −39.111, about 0.6 km from the river, roughly 7.5–8 km below Glenfalls (low). | Glenfalls → Everetts 13.8 km | Keep Everetts as the documented extent. REC2 calls the Mohaka "Mangakara Stream" for 2 km at Everetts; the path still follows the main stem. The Te Hoe joins about 6 km below Glenfalls. |
| **Makatote take-out** | **The Hoihenga bridge is supported** | RiverGuide "SH4 to Upper Manganui Valley bridge", 4, **25 km, 18 m/km**. Take-out text: "See directions for Manganui-a-teo put-in", and that section's put-in is "the old Hoihenga Bridge". | Hoihenga Rd bridge, 175.25758, −39.31383 (high) | Hoihenga: 20.9 km, 403 m drop, **19.3 m/km**. Manganui Valley Rd bridge: 13.8 km, 22.3 m/km. | The stated length and gradient both fit the Hoihenga bridge better. Against it, the guide's gorge "over nine kilometres" from the Makatote junction would end near the Manganui Valley Rd bridge (8.6 km below the junction). **Keep the Hoihenga bridge.** |

### "Check the Nevis and Tarawera inferred stretches"

- **Tarawera Falls and sump**: supported. DOC and Wikipedia (via search) say the river disappears into flooded
  lava caves about 30 m back from the clifftop and bursts out of the cliff face. So the sump and the falls are
  one reach-scale spot. The current point, on the mapped fall, places on the falls reach (on the joined name;
  REC2 leaves that reach unnamed).
- **Nevis, Slot Gorge**: no public source gives a better place. On the 1 m profile below Nevis Crossing there is
  a 75 m/km pitch at 0.5–0.8 km, the Nevis Burn joins at about 2.2 km, there is a ponded flat at 2.2–2.6 km, and
  a **68 m/km pitch at 2.62–2.84 km** followed by 25 m/km to 3.06 km. The current two reaches (about 2.28–2.84
  km) cover the pool and the first half of the pitch. If Slot Gorge is the pitch, extend the stretch to 3.06 km.
  The packraft guide (via search) has the Nevis Burn 1.5 km below Nevis Crossing and grade IV–VI water below it,
  which is consistent.

### The 13 no-go spots with no place

| Spot (guide record) | Located? | How | Proposed |
|---|---|---|---|
| Teviot, "Slot Machine", "about half way", a compulsory portage | Roughly | The 1 m profile has the rapids in the first 3.2 km below the put-in marker. Half way is about km 1.6 (anywhere from km 1.4 to 2.9). | Spot 169.5774, −45.55056 (**low**) |
| Cleddau, an un-run rapid "not long after starting", portaged along the road | Roughly | 0.3–1.1 km below the mapped fall "The Chasm". It could also be the 60–76 m/km pitch at 1.1–1.8 km. | Stretch 167.94998, −44.72129 → 167.95417, −44.71817 (**low**) |
| Makawhio, entrance drop of the slip rapid "yet to be run" | Roughly | The guide gives the order (gorge, Stop Sign, lake, slip rapid). The 1 m profile has one ponded stretch (about 0.7 km at about 0–1.5 m/km) about 2.3 km below the guide point, which then drops at 25–29 m/km. | Spot at the lake outlet, 169.70889, −43.64808 (**low**; check on imagery) |
| *(new)* Makawhio, "Stop Sign", "completely shut down" by a rock (portage) | Roughly | The first big rapid in the starting gorge: the first steep pitch, 0.9 km below the Jumbo Creek confluence (115 m/km steepest 50 m), at the guide's own point. `nogo.judge` missed this sentence. | Spot 169.72562, −43.66255 (**low**) |
| Mokihinui (Johnson), an unrun V+ in "an extra kilometre" between the hut and the Johnson/Allen confluence | Partly | The confluence is at the guide point (172.2888, −41.4774). The spot is somewhere in the lowest km of the Johnson River. | No: the km is run as class IV around the spot |
| Perth, Scone Creek 12 m fall, "unrunnable" | Partly | "Walk up Scone Creek about 30 min + 300 m". Scone Creek joins at about 170.574, −43.383 (LINZ); the fall is not mapped. | No: a waterfall on a side creek, at the top of its run |
| Takaka, "unrunnable section above the Asbestos Mine" | No | Neither the Gridiron shelter nor the mine has a coordinate in the text or local data | – |
| Mangorewa, a fall "about an hour from the put-in", normally portaged | No | Only a time is given, and no fall is mapped on the section | – |
| Tarawera (Falls to Wooden Rd), "class V (P) … yet to be run" | No | No place in the text | – |
| Lochy, "a couple of portages around sumps" | No | – | – |
| Crooked, "a couple short mandatory portages" | No | – | – |
| Whitcombe, "some mandatory portages" (first and second gorge portages) | No | The gorges are not located | – |
| Whakatikei, "section above … has not yet been run" | – | **Drop this candidate.** It is unexplored (expected class II–III), not unrunnable. | – |
| Tutaekuri, "may be another unrunnable bit" at low flow | – | **Drop this candidate.** It depends on flow, and the nearby portage is in a slip "as at May 2025" (transient). | – |

**OSM portage tags**: I tried once more with one Overpass query (`portage=*`, `canoe=portage`, `whitewater=*`,
`whitewater:*` within NZ) on `overpass-api.de`, twice. Both tries failed with `curl: (35) Recv failure:
Connection reset by peer` during the TLS handshake, the same block as before. The host is on the environment's
allow-list, but the connection is reset, so the fix lies outside this session. I gave up as instructed.

## Proposed labels (applied 2026-12-01, see below)

`proposed_labels.toml` (scratchpad `…/scratchpad/leads/`). Each entry parses with `labels.load_sections` and
places put-in to take-out with `models.map_section`:

| Entry | Grade | Extent | Replaces |
|---|---|---|---|
| Tuakopae Stream (kaimai) | 4+ | SH29 Tuakopae Bridge → SH29 Kaukaumoutiti bridge, 5.5 km | the name-only entry |
| Mangakahia River (tutamoe) | 3+ | Kaikohe Rd bridge → Waimatenui Rd (G.Ref 799 214), 8.3 km | the name-only entry (grade 3) |
| Mangakarengorengo River (kaimai, held out) | 3 | SH29 Ngamuwahine bridge → McLaren Falls Rd bridge, 3.9 km | the name-only entry |
| Mikonui River (West Coast) | 2 | Totara Valley Rd end → SH6 bridge, 16.9 km | new |
| *(commented)* Waima River (tutamoe) | 4+ | Waima River Rd end → Katui Rd bridge, 7.7 km | only if Sean means the Kaihu Waima |

`proposed_not_runnable.toml`: the four low-accuracy spots in the table above, in the `not_runnable.toml` layout
(`coords = "inferred"`; the ids are provisional).

Not proposed, though documented: the Otoko (no extent), and the I/II packraft rivers (below grade 2): Dart,
Moeraki, Poulter, Pyke and Clarke. Siberia is I+/III−, but its ends are unclear.

## Fixes to `guide_research.json` found on the way (made 2026-12-01, but the Mohaka)

- **Ngamuwahine Bridge to McLaren Falls** (riverguide:…6682c): add `put_in_river = "Ngamuwahine River"`, or move
  the put-in to the SH29 Ngamuwahine bridge. Today the put-in snaps to REC2's upper "Mangakarengorengo" (the Te
  Ahuru), so the section runs down the wrong branch.
- **Mangakahia Gorge** (…668c5): take-out to 173.7637, −35.6062 (from the guide's own grid reference).
- **Waima, To Donnellys Crossing** (…6689b): take-out to the Katui Rd bridge, 173.61887, −35.71015.
- **Mohaka, Glenfalls to Everetts**: both points are confirmed by DOC's own coordinates; note that the run now
  ends at Bridget's Clearing.

## What still needs the owner

1. **Which Waima** is the reference run: the Hokianga Waima (no public run found; give a put-in and take-out) or
   the RiverGuide Waima to Donnellys Crossing (then use the commented entry).
2. **Waipoua** extent: RiverGuide has only a point and grade 2.
3. **Wainui** flood run: put-in, take-out and grade. Only a 2011 news story exists.
4. **Confirm the three replacements**: that the Tuakopai, the Mangakarengorengo and the Mangakahia references are
   the RiverGuide sections. The Mangakarengorengo note "not in online guides" is out of date.
5. **Otoko**: the section and grade of the 2003 descents (the Whitewater NZ magazine article).
6. **Gates of Haast** and the remote South Westland leads (Mahitahi, Joe, Te Naihi, Mueller, Olivine): run or not
   run, from local knowledge. No public source.
7. **Mohaka**: keep Everetts, or move the take-out to Bridget's Clearing (no published location).
8. **No-go spots**: check the 4 low-accuracy spots on imagery or from memory. Give places for Takaka, Mangorewa,
   Tarawera (P), Lochy, Crooked and Whitcombe. Agree to drop Whakatikei and Tutaekuri as candidates. Decide whether
   the Nevis Slot Gorge stretch should move 0.2 km down to cover the whole 68 m/km pitch.
9. **OSM portages**: run `river-finder nogo build` from a machine that can reach Overpass.
10. **Whether I/II packraft rivers should count** as positives. If they do, Dart, Poulter, Moeraki, Pyke and the
    lower Clarke can be added from the same pages.

## Applied (2026-12-01)

`labels/known_runs.toml`: the Tuakopae, Mangakahia and Mangakarengorengo entries replaced (each keeps its original
note, then the guide, then "extent from the public guide, 2026-12-01; revert if Sean's run is a different section"),
the Mikonui added; the Waima alternative and `proposed_not_runnable.toml` not applied. Two differences from the
proposal: the Mangakarengorengo has **no** `take_out_river = "Wairoa River"` (that reach, with McLaren Falls, is the
first reach of the Wairoa section, a training river, so the held-out test river would drop out of the guides-v1
evaluation), and the Mangakahia has `coords = "inferred"` (the take-out's map sheet is assumed).
`labels/guide_research.json` (data_notes "leads-check"): the "Ngamuwahine Bridge to McLaren Falls" put-in snaps to the
Ngamuwahine (`put_in_river`), the Mangakahia Gorge take-out is the decoded grid reference, the Waima take-out the Katui
Rd bridge.

On the national 1 m table (put-in to take-out; km and drop along the network):

| section | reaches | km (guide) | drop, m/km (guide) | before |
|---|---|---|---|---|
| Tuakopae Stream (known_runs, 4+) | 23 | 5.79 (5.5) | 210 m, 36 (80) | name rule, 11 reaches, 2.75 km |
| Mangakarengorengo River (known_runs, 3, held out) | 15 | 3.54 (3) | 57 m, 16 | name rule, 12 reaches, 2.71 km |
| Mangakahia River (known_runs, 3+) | 33 | 8.19 (8) | 121 m, 15 (15) | name rule, 59 reaches, 14.33 km |
| Mikonui River (known_runs, 2) | 71 | 16.89 (–) | 102 m, 6 | new |
| Ngamuwahine Bridge to McLaren Falls (research, 3) | 22 | 5.21 (3) | 78 m, 15 | 21 reaches, 5.0 km on the Te Ahuru |
| Mangakahia Gorge (research, 3+) | 33 | 8.19 (8) | 121 m, 15 (15) | 34 reaches, 8.51 km |
| Waima, To Donnellys Crossing (research, 4+) | 36 | 8.73 (6) | 199 m, 23 | 40 reaches, 9.76 km |

The McLaren record keeps the guide's own put-in up the Ngamuwahine dirt road (the entry text's put-in; the guide's
3 km is from the SH29 bridge), so its first 1.98 km are the Ngamuwahine record's reaches; the Waima's published put-in
is 0.4 km above the road end. The refresh (`nz1m finish`) and the metric changes are in
[`nz1m-finish.md`](../nz1m-finish.md) ("Labels from the leads check").
