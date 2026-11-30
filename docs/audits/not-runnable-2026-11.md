# Audit: known not-runnable stretches (rf-zmy.6, rf-hyg.14, 2026-11-30)

Written by `uv run river-finder nogo build` (`src/river_finder/nogo.py`); the method and the metric results are in [docs/not-runnable-labels.md](../not-runnable-labels.md). Placement: `models.map_section` on the live national table (`data/nz1m`): each point snaps to the nearest reach of the river's name within 3 km, else any reach within 700 m; a stretch follows the network between its points. A stretch is placed only when every point is within 400 m of a placed reach midpoint and it is at most 3 km long.

Sources: 273 NZ RiverGuide records (16 with markers), 113 guide records that mention a portage (66 tagged `portages` in the research file), the run labels' not-runnable statuses and grades, and OpenStreetMap portages: not reachable on 2026-11-30 (`URLError: <urlopen error [Errno 104] Connection reset by peer>`), so none yet.

## Counts

| source | label | man-made | no location | past | transient |
|---|---|---|---|---|---|
| riverguide marker | 1 | 1 | 0 | 1 | 1 |
| riverguide text | 2 | 0 | 13 | 0 | 0 |

Placed: **3 stretches**, 4 reaches (4 of 2 km² or more, the model domain).

## Placed stretches

| river | spot | kind | source | coords | located by | reaches | km | snap m | nearest mapped fall m | region | source page |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Tarawera River | Tarawera Falls and the sump above them | sump and waterfall | riverguide text | inferred | the mapped waterfall 'Tarawera Falls' (OSM) | 1 | 0.24 | 86 | 0 | Bay of Plenty | [link](https://www.riverguide.co.nz/guides/kayaking/Lake%20Tarawera%20to%20Tarawera%20Falls/5d16ba7b7b83b60017c668ec) |
| Nevis River | Slot Gorge | gorge portage | riverguide text | inferred | 2.25-2.75 km below the published put-in | 2 | 0.56 | 0 | 1062 | Otago | [link](https://www.riverguide.co.nz/guides/kayaking/Nevis%20Crossing%20to%20Kawarau%20River/5d16ba7b7b83b60017c668ac) |
| Teviot River | Wolfs Portage | portage | riverguide marker | sourced | NZ RiverGuide marker | 1 | 0.26 | 85 | 9882 | Otago | [link](https://www.riverguide.co.nz/guides/kayaking/Teviot/610f5d5e0c6b920d29d9389e) |

## Candidates not used

Guide sentences that call a spot compulsory, unrunnable or un-run but give no place for it are "no location" (a distance or a named feature in the text is needed: `nogo.TEXT_SPOTS`). Optional, past, man-made (weirs, dams, fences), transient (wood, slips) and flow-dependent portages are not labels.

| river | section | source | decision | words | source page |
|---|---|---|---|---|---|
| Mason | The Mason | riverguide marker | man-made | fence | [link](https://www.riverguide.co.nz/guides/kayaking/The%20Mason/5d16ba7b7b83b60017c66865) |
| Cleddau River | The Chasm to Milford Lodge | riverguide text | no location | un-run | [link](https://www.riverguide.co.nz/guides/kayaking/The%20Chasm%20to%20Milford%20Lodge/5d16ba7b7b83b60017c668be) |
| Crooked River | Upper Upper Gorge | riverguide text | no location | mandatory portages | [link](https://www.riverguide.co.nz/guides/kayaking/Upper%20Upper%20Gorge/5d16ba7b7b83b60017c66832) |
| Lochy River | The Lochy | riverguide text | no location | sumps | [link](https://www.riverguide.co.nz/guides/kayaking/The%20Lochy/5d16ba7b7b83b60017c668f6) |
| Makawhio | Jumbo Creek to SH6 | riverguide text | no location | yet to be run | [link](https://www.riverguide.co.nz/guides/kayaking/Jumbo%20Creek%20to%20SH6/5d16ba7c7b83b60017c6690b) |
| Mangorewa River | Pyes Pa to Maungarangi Road | riverguide text | no location | normally portaged | [link](https://www.riverguide.co.nz/guides/kayaking/Pyes%20Pa%20to%20Maungarangi%20Road/5d16ba7b7b83b60017c6689e) |
| Mokihinui River | Johnson | riverguide text | no location | unrun | [link](https://www.riverguide.co.nz/guides/kayaking/Johnson/5d16ba7b7b83b60017c668f2) |
| Perth | Upper Perth | riverguide text | no location | unrunnable | [link](https://www.riverguide.co.nz/guides/kayaking/Upper%20Perth/5d16ba7b7b83b60017c668e4) |
| Takaka | Asbestos Hut track to Cobb Dam | riverguide text | no location | unrunnable | [link](https://www.riverguide.co.nz/guides/kayaking/Asbestos%20Hut%20track%20to%20Cobb%20Dam/5d16ba7b7b83b60017c66834) |
| Tarawera River | Tarawera Falls to Wooden Road Bridge | riverguide text | no location | (P) | [link](https://www.riverguide.co.nz/guides/kayaking/Tarawera%20Falls%20to%20Wooden%20Road%20Bridge/5d16ba7c7b83b60017c668fe) |
| Teviot River | Teviot | riverguide text | no location | compulsory portage | [link](https://www.riverguide.co.nz/guides/kayaking/Teviot/610f5d5e0c6b920d29d9389e) |
| Tutaekuri | Lawrence to Dampney (Lower Tutaekuri) | riverguide text | no location | unrunnable | [link](https://www.riverguide.co.nz/guides/kayaking/Lawrence%20to%20Dampney%20%28Lower%20Tutaekuri%29/68424200e3da7f4fe22df31a) |
| Whakatikei | Bulls Run Road to Hutt River | riverguide text | no location | not yet been run | [link](https://www.riverguide.co.nz/guides/kayaking/Bulls%20Run%20Road%20to%20Hutt%20River/5d16ba7b7b83b60017c6685a) |
| Whitcombe River | Cave Camp to Cropp River | riverguide text | no location | mandatory portages | [link](https://www.riverguide.co.nz/guides/kayaking/Cave%20Camp%20to%20Cropp%20River/5d16ba7a7b83b60017c66823) |
| Tutaekuri | Lawrence to Dampney (Lower Tutaekuri) | riverguide marker | past | old portage | [link](https://api.riverguide.co.nz/guides/68424152e3da7f4fe22df319) |
| Orari River | Lower Gorge | riverguide marker | transient | tree | [link](https://www.riverguide.co.nz/guides/kayaking/Lower%20Gorge/615abf430c6b920d29d938b6) |

## Guide records that mention a portage

One row per record: the strongest sentence (label > optional > flow > transient > man-made > past > mention), a few of its words, how many sentences fell in each class, and whether a mapped waterfall (OpenStreetMap via Overture) lies on the section as placed.

Mapped waterfalls: 12 of 113 placed portage sections have one on a reach, against 38 of 339 guide sections overall. Of the placed stretches, 1 lies within 300 m of a mapped fall.

| river | section | strongest | words | sentences | placed | fall on section |
|---|---|---|---|---|---|---|
| Cleddau River | The Chasm to Milford Lodge | label | un-run | lab 1 |  | yes |
| Crooked River | Upper Upper Gorge | label | mandatory portages | lab 1 men 1 |  | no |
| Lochy River | The Lochy | label | sumps | lab 1 |  | no |
| Makawhio | Jumbo Creek to SH6 | label | yet to be run | lab 1 men 1 |  | no |
| Mangorewa River | Pyes Pa to Maungarangi Road | label | normally portaged | lab 1 opt 1 flo 1 |  | no |
| Mokihinui River | Johnson | label | unrun | lab 1 men 1 |  | no |
| Nevis River | Nevis Crossing to Kawarau River | label | mandatory portage | lab 1 pas 1 men 4 | yes | no |
| Perth | Upper Perth | label | unrunnable | lab 1 opt 1 |  | no |
| Takaka | Asbestos Hut track to Cobb Dam | label | unrunnable | lab 1 men 1 |  | no |
| Tarawera River | Lake Tarawera to Tarawera Falls | label | sump | lab 1 | yes | yes |
| Tarawera River | Tarawera Falls to Wooden Road Bridge | label | (P) | lab 1 |  | no |
| Teviot River | Teviot | label | compulsory portage | lab 2 |  | no |
| Tutaekuri | Lawrence to Dampney (Lower Tutaekuri) | label | unrunnable | lab 1 tra 1 men 2 |  | no |
| Whakatikei | Bulls Run Road to Hutt River | label | not yet been run | lab 1 |  | no |
| Whitcombe River | Cave Camp to Cropp River | label | mandatory portages | lab 1 men 1 |  | no |
| Anatoki | Anatoki Hut to Anatoki Valley sawmill | optional | can be portaged | opt 1 men 1 |  | no |
| Aorere River | Fifteen Mile Creek to James Road bridge | optional | if necessary | opt 1 |  | no |
| Arthur | Lake Ada to Milford Sound | optional | if you need | opt 1 |  | no |
| Ashley River | Ashley Gorge | optional | Portaging is easy | opt 1 |  | no |
| Burke | Monument to Haast River | optional | portage or scout | opt 1 men 1 |  | no |
| Cobb | Cobb | optional | scouting and portag | opt 1 men 1 |  | no |
| Falls Creek | Falls Creek | optional | or portage | opt 1 tra 1 men 1 |  | yes |
| Glenroy | Glenroy Valley road to Glenroy River bridge | optional | easily portaged | opt 1 |  | no |
| Hokitika River | Mungo River to Nogo Creek | optional | can be portaged | opt 1 men 2 |  | no |
| Hokitika River | Nogo Creek to Kakariki Canyon | optional | Portaging and scout | opt 1 pas 1 men 2 |  | no |
| Hollyford | Marian Creek to Gunn's Camp | optional | sneak route | opt 1 tra 1 |  | no |
| Hutt | Twin Bridges to Poet's Corner | optional | Can be portaged | opt 1 |  | no |
| Kaituna River | Lower Gorges (Lowers) | optional | can be portaged | opt 1 flo 1 men 1 |  | yes |
| Landsborough | Kea Flat to Clarke Bluff | optional | portageable | opt 1 |  | no |
| Lee Stream | Lee Stream | optional | if necessary | opt 1 flo 1 tra 1 men 2 |  | no |
| Manuherikia River | Manuherikia Gorge | optional | easily portaged | opt 1 |  | no |
| Mason | The Mason | optional | Portaging/scout | opt 1 man 1 |  | no |
| Mokihinui River | Mokihinui Forks down | optional | easily portaged | opt 1 |  | no |
| Motu River | Motu Falls to SH35 | optional | Portaging is no problem | opt 1 |  | no |
| Okuku River | Lees Valley to Whiterocks | optional | or portage | opt 1 |  | no |
| Oparara | Top Oparara Road Bridge to Quarry | optional | or portage | opt 1 men 1 |  | no |
| Pokaiwhenua River | Pokaiwhenua | optional | or portage | opt 2 |  | yes |
| Polnoon Burn | Blue Creek to Branches Station (Shotover) | optional | portageable | opt 1 |  | no |
| Rangitaiki River | Motutua Rapids | optional | portageable | opt 1 tra 1 men 1 |  | no |
| Rangitikei River | Upper Rangitikei (Otamateanui Stream to Springvale Bridge) | optional | portageable | opt 1 |  | no |
| Ruakituri | Mangatahae Stream to Papuni Station | optional | scouting and portag | opt 1 |  | no |
| Taharua | Red Hut to Mohaka confluence | optional | Portage/scout | opt 1 |  | no |
| Taipo | Julia Creek Hut to Mid | optional | scouting and portag | opt 1 men 2 |  | no |
| Tauwharenikau River | Cone Hut to Bucks Rd | optional | portage options | opt 1 |  | no |
| Tawarau | Were Road to Te Anga | optional | easily portaged | opt 2 men 1 |  | no |
| Tuakopai River | Tuakopai | optional | Portaging is fine | opt 1 tra 2 man 1 |  | no |
| Waiatoto | Bonar Flats to Waiatoto Bridge | optional | if necessary | opt 1 |  | no |
| Waikaia River | Canton Bridge to Piano Flat | optional | portagable | opt 2 |  | no |
| Waikaia River | West Branch Waikaia | optional | portageable | opt 1 |  | no |
| Waipapa River | To Waipapa Lake | optional | portaging is possible | opt 1 men 1 |  | no |
| Wairoa River | McLaren Falls to Powerstation | optional | can be portaged | opt 1 |  | no |
| Waitaha River | Morgan Gorge | optional | scout/portag | opt 1 men 2 |  | no |
| Wanganui River | Lower Wanganui | optional | or portage | opt 1 |  | no |
| Wanganui River | Upper Wanganui | optional | or portage | opt 1 |  | no |
| Whangaehu | Tirorangi Marae bridge to Fields Rd bridge | optional | if you need | opt 1 |  | yes |
| Whataroa River | Barrowman Flat to old SH6 bridge | optional | portageable | opt 1 men 2 |  | no |
| Aorere River | Shakespeare Flat to Heaphy Track carpark | flow | at low flows | flo 1 |  | no |
| Hutt | Hutt Gorge | flow | depandant on the flow | flo 1 |  | no |
| Nina River | Nina Hut to Lewis River (SH7) | flow | at higher flows | flo 1 |  | no |
| Pearse | Upper Pearse | flow | at lower flows | flo 1 men 1 |  | no |
| Turnbull | Turnbull Power Station Intake to river flats | flow | At lower flows | flo 1 |  | no |
| Blackball | Smokeho Creek to Blackball Creek bridge | transient | tree | tra 1 |  | no |
| Eglinton River | Cascade Creek to Mistake Creek (upper West Branch) | transient | strainers | tra 1 |  | no |
| Hokitika River | Kakariki Canyon | transient | slip | tra 1 |  | no |
| Parapara | Richmond Flat | transient | log | tra 2 men 3 |  | no |
| Slate | Above Snow to Devil's Boots | transient | log | tra 1 |  | no |
| Stanley | Lake Stanley to Forks Hut | transient | wood | tra 1 men 1 |  | no |
| Tutaekuri | Mackintosh to Lawrence | transient | wood | tra 1 men 1 |  | yes |
| Waipara | Source lake to Arawhata Road Bridge | transient | wood | tra 1 men 1 |  | yes |
| Wangapeka River | Kings Creek Hut to Rolling River junction | transient | Slip | tra 1 |  | no |
| Perth | Five Finger Stream to old SH6 bridge site | man-made | Weir | man 1 |  | no |
| Perth | Scone Hut to old SH6 Bridge Site | man-made | Weir | man 1 |  | no |
| Whakapapanui | Matariki Falls to Whakapapa Dam | man-made | dam | man 1 |  | yes |
| Toaroha River | Toaroha Canyon (T-Canyon) | past | Regarded as unrunnable | pas 1 |  | no |
| Akatarawa River | Karapoti to Hutt River | mention | portag | men 1 |  | no |
| Arahura | Arahura Gorges | mention | portag | men 1 |  | no |
| Broken River | Cave Stream to Avoca / Waimakariri | mention | portag | men 1 |  | no |
| Crawford Stream | Crawford Stream (Crawford Kokatahi) | mention | portag | men 1 |  | no |
| Crooked River | Upper Gorge | mention | portag | men 1 |  | no |
| Hawdon River | Discovery Stream confluence to Hawdon shelter | mention | portag | men 1 |  | no |
| Hollyford | Monkey Creek to Falls Creek | mention | portag | men 1 |  | no |
| Hurunui River | Jollie Brook to Maori Gully | mention | portag | men 1 |  | no |
| Hurunui River | Maori Gully | mention | portag | men 1 |  | no |
| Kakapotahi | Mid Gorge to SH6 | mention | Portag | men 1 |  | no |
| Karamea River | Venus Creek to Gauge | mention | portag | men 2 |  | no |
| Karangarua River | Cassel Flat to Copland confluence | mention | portag | men 1 |  | no |
| Kokatahi | Crawford Junction to bridge | mention | portag | men 2 |  | no |
| Mangakarengorengo River | Ngamuwahine Bridge to McLaren Falls | mention | portag | men 1 |  | no |
| Poutu Stream | Poutu Stream | mention | portag | men 1 |  | yes |
| Styx | Tyndall Stream to Styx bridge | mention | portag | men 1 |  | no |
| Taieri River | Taioma to Outram | mention | Portag | men 1 |  | no |
| Thomas River | Thomas River Hut to Haast River (SH6) | mention | portag | men 1 |  | no |
| Toaroha River | Upper Toaroha | mention | portag | men 1 |  | no |
| Tutoko River | River Flats to Tutoko River bridge | mention | portag | men 1 |  | no |
| Waiari River | Waiari Gorge | mention | Portag | men 1 |  | no |
| Waiau River | Upper Waiau | mention | portag | men 1 |  | no |
| Waihohonu | SH1 to Waihohonu intake | mention | Portag | men 1 |  | no |
| Waihopai | Powerhouse to Avon Valley Road | mention | portag | men 1 |  | no |
| Waingaro | Forks Hut to Hamama Road | mention | portag | men 1 |  | no |
| Waipunga | Lower Waipunga | mention | portag | men 1 |  | no |
| Waipunga | Upper Waipunga | mention | portag | men 1 |  | yes |
| Whatakao | Whatakao River | mention | portag | men 6 |  | yes |
| Whataroa River | Butler Hut to old SH6 bridge site (Upper Whataroa) | mention | portag | men 3 |  | no |
| Whitcombe River | Cropp River to Hokitika River | mention | portag | men 1 |  | no |
| Wilkin River | Upper airstrip to Makarora River | mention | portag | men 3 |  | no |
| Anatoki | Anatoki Bend to McCallum Rd (lower Anatoki) | (tag only) |  |  |  | no |
| Blue Grey River | Lake Christabel outlet to Palmer Rd (loop via Robinson Saddle) | (tag only) |  |  |  | no |
| Cromel Stream | Cromel Branch Hut to Selbie Rd bridge | (tag only) |  |  |  | no |
| Greenstone River | Middle Gorge / Slip Flat to Caples confluence | (tag only) |  |  |  | no |
| Kokatahi River | Lower Kokatahi (starter gorge to Middlebranch Rd bridge) | (tag only) |  |  |  | no |
| Okuru River | Ngatau / Emily Creek confluence to Jackson Bay Rd bridge | (tag only) |  |  |  | no |
| Paringa River | Tunnel Creek Hut / Otoko confluence to SH6 bridge | (tag only) |  |  |  | no |
| Whanganui River | Upper Whanganui (Tongariro Forest to Piriaka) | (tag only) |  |  |  | no |
