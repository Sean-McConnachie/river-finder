# Germany: known runs, guidebooks and sources of new rivers (axis 03)

Standalone notes for Germany on this axis: where the known runs come from, what each source holds, whether its terms
allow training labels and map display, where to look for new rivers, and the traps. Research date 2026-11-29. The NZ
reference is [../new-zealand/03-known-runs.md](../new-zealand/03-known-runs.md). The cross-country playbook is
[../../03-known-runs.md](../../03-known-runs.md).

**Evidence labels:** **V-s** = seen in a web-search result for the page on 2026-11-29 (the page itself could not be
opened from this session); **UNVERIFIED** = background knowledge, not checked in this session.

## 1. Recommended sources and why

| Rank | Source | Why | Condition |
|---|---|---|---|
| 1 | **Rivermap Collaborative Section Database (RCSD)**, rivermap.org / rivermap.ch (merged with Riverzone) | The only openly licensed whitewater section data seen: start and end coordinates, river and section name, grade, reference gauge and calibration. German regions in the index: Allgäu 25, Bayerischer Wald 17, Erzgebirge 12, Nordbayern 7, Schwarzwald 55, Karwendel 1, about 117 in all (index about 2 years old; Harz, Sauerland/Eifel and Saxony not seen). (V-s) | CC BY-SA 4.0 extract or ODbL extract; API key on request. The derived label file must be share-alike. |
| 2 | **DKV central water database** (Deutscher Kanu-Verband): behind the DKV Gewässerführer, the canua app and the eFB logbook | The most complete German data: "über 5.000 beschriebenen Gewässern und mehr als 150.000 kartierten Objekten" (put-ins and take-outs, weirs, locks, bridges, hazards, access rules). (V-s) | All rights reserved (UNVERIFIED for the database; the books are commercial). **Permission from the DKV needed.** Mostly flatwater: filter to WW II and up. |
| 3 | **DKV Befahrungsregelungen database** | Access rules per water body (official restrictions and voluntary agreements), filterable by Land. Not labels: the legal-status flag. (V-s) | Display terms UNVERIFIED. Cross-axis: access/law. |
| 4 | Regional sites (kanu-info-isar.de, kajaktour.de, club pages) | Gap-fillers; many base their grades on the DKV guides. | Owners' copyright; check the licence chain (copies of DKV data). |
| Test runs | Local paddlers | One to three unlisted runs held out. | Owner to arrange. |

Recommended plan: request a Rivermap API key and use the CC BY-SA 4.0 extract for German sections; ask the DKV for
whitewater sections (WW II and up) from its central database for labels, and for the Befahrungsregelungen as an
access layer; keep the rest as leads.

## 2. Source table

| Name | URL | Coverage | Fields | Grade scale | Access / format | Terms: ML labels / map display | Activity | Evidence |
|---|---|---|---|---|---|---|---|---|
| Rivermap RCSD (rivermap.org, rivermap.ch) | https://rivermap.org/rcd.php ; https://rivermap.org/reuse.php ; https://api.rivermap.org/ ; region index https://rivermap.org/mobile/ | DE about 117 sections (see above); the merged database about 1,800 sections Europe-wide (it4paddlers, undated) | `putInLatLng` / take-out (null if missing), alternative POIs (`putIn` types), river and section name, `grade` + `spotGrades`, reference gauge id and calibration (with HW/MW/NW references), `riverOrdinal`, contributor notes | WW I-VI with +/- | CC BY-SA 4.0 extract (includes Riverzone and Jonathan Riddell data); ODbL extract; API v2 (`GET /v2/sections`, `/v2/sections/:id/notes`) with a key "please contact us for an API key" | **Open licence** (BY-SA 4.0 / ODbL). Rivermap "reserves the right to modify the licenses ... without notice nor compensation". Disclaimer: grades are "merely non-binding guidance"; discharge values are provisional raw data. | Active | V-s |
| rivermap.online | https://rivermap.online/en/ ; imprint https://rivermap.online/en/impressum ; terms https://rivermap.online/en/agb | "Interactive river map of the world"; a private site in Elbe-Parey | Descriptions, maps | WW | HTML | "All texts, photos, maps and other content ... are protected by copyright"; reuse needs the source stated and a link back. **A different site from rivermap.org.** | Unknown | V-s |
| DKV central water database / canua app | https://www.kanu.de/SERVICE/Canua-App-52221.html ; https://canua.info/de/canua-app-features.html ; https://www.kanu-rheinland.de/efb-gewaesserdatenbank-und-canua-app/ | > 5,000 described waters, > 150,000 mapped objects (launch 2017: 76,210 objects on 2,160 waters) | Ein- und Ausstiegsstellen, Wehre, Schleusen, Brücken, Fähren, Gefahrenstellen, Befahrungsregeln; gradient (Gefälle) and difficulty (Schwierigkeiten) | WW / ZW (UNVERIFIED for the app) | App (free basic; "EditionPlus" paid); no public API found | Not stated in the results; assume all rights reserved. **Permission needed.** | Active (canua v3) | V-s |
| DKV Gewässerführer (books) | https://www.toros-outdoors.de/brands/dkv-verlag/ ; https://wiki.faltboot.org/wiki/index.php?title=Literatursammlung_-_Deutschland | Regional volumes: NRW, Baden-Württemberg, Nord-Bayern (170 rivers), Süd-Bayern (Schwaben, Ober- and Niederbayern), Deutschland Mitte-West; reissued every few years | River-km logs, put-ins, weirs, hazards, grades, access rules | WW, ZW | Print / e-book | All rights reserved | Active | V-s |
| *Deutsches Flusswanderbuch* (DKV, ed. Günter Eck) | https://www.sport-schroeer.de/online-shop/medien/buecher/dkv-flussfuehrer/11750/dkv-deutsches-flusswanderbuch | About 200 waters of canoeing interest, incl. Isar and Loisach; 28th ed. 2022 | As above | WW, ZW | Print / e-book | All rights reserved | 2022 | V-s |
| *Kajakparadies Nordalpen* (Matthias Breuel, DKV-Verlag, ISBN 978-3-937743-76-9) | https://www.toros-outdoors.de/product/kajakparadies-nordalpen-matthias-breuel-wildwasserfuehrer/ | Northern Alps in eight regions (Bavarian Alps and Austria); older editions by Pollner Verlag | Whitewater sections | WW | Print | All rights reserved | Current | V-s |
| DKV Befahrungsregelungen | https://www.kanu.de/Befahrungsregelungen-online-75852.html ; https://efb.kanu-efb.de/befahrungsregeln/index ; https://www.kanu-nrw.de/de/freizeitsport/gewaesserinformationen/befahrungsregelungen/ | All Länder and some other countries | Water body, rule (official or voluntary) | n/a | Search tool; embeddable by Land associations | Display terms not stated in the results | Active | V-s |
| kajaktour.de "Wildwasserflüsse in Europa" | https://kajaktour.de/fluesse.htm | About 244 rivers, mostly Austria, Switzerland, France, Italy | River, grade | WW | HTML | Owner's copyright; grades "basieren im Wesentlichen auf Angaben der verschiedenen DKV-Flussführer" (a DKV-derived licence chain) | Not always current (site says so) | V-s |
| kanu-info-isar.de | http://www.kanu-info-isar.de/ | Isar and tributaries (Amper, Würm, ...) | Map symbols for put-in, take-out, gauge | WW / ZW | HTML | Owner's copyright | Unknown | V-s |
| Kanu-Wildwasser.de gauge links | https://kanu-wildwasser.de/pegelstaende/ | Gauge links by Land (NRW: Rur, Sieg; Hessen: Fulda; BW: Enz, Murg; RP) | Gauge links | n/a | HTML | Links only | Unknown | V-s |
| Wassersportgruppe Naturfreunde Lörrach "Flussinfos" | https://wassersportgruppe.de/links/ | Black Forest and Alpine links | Links; an Osttirol whitewater guide PDF with WW grade, length, gauge | WW | HTML / PDF | Owner's copyright | Active (2023 PDF) | V-s |
| 4-paddlers.com / kajak.at river database | https://4-paddlers.com/blog/2008/Neuer_Flussfuehrer_Nordalpen-1001445.html ; https://lfc.at/fluesse.php?map= | "Über 800 Flussbeschreibungen mit Karte, GPS Einstieg/Ausstieg, Pegel, Text, Routenplaner, Fotos und Video" (as reported on the LFC page; another page says most links are dead), mostly Austria | Points, gauges | WW | HTML | Owner's copyright | Uncertain | V-s |
| river-info.de "Ein Kanusport-Flußführer im Internet" | http://river-info.de/ | Unknown | Unknown | | HTML | Unknown | Unknown | V-s (exists), content UNVERIFIED |
| Faltboot-Wiki "Gewässerwiki" | https://wiki.faltboot.org/ | Folding-kayak community wiki with a water-body section | River descriptions | ZW / WW | Wiki | Licence not found | Unknown | V-s (exists) |
| OSM canoe and whitewater tags (DE WikiProject Canoe Maps) | https://wiki.openstreetmap.org/wiki/DE:WikiProject_Canoe_Maps | Germany is one of the better-mapped countries (WikiProject Whitewater progress mostly in the UK, Germany, Slovenia, Switzerland) | `canoe=*`, `portage`, `whitewater=put_in/egress`, `whitewater:section_grade` | WW 1-6 | Overpass / extracts | ODbL | Medium | V-s (counts not measured: the Overpass connection reset) |
| Flussinfo Wasserwanderkarten | https://www.flussinfo.net/shop/wasserwanderkarten/wassersport-wanderkarte-deutschland-suedost/ | Maps (e.g. Deutschland Südost: Altmühl, Naab, Regen) with gauges and minimum levels | | ZW | Print maps | All rights reserved | Current | V-s |
| RiverApp | https://www.riverapp.net | 1,341 German water bodies; gauges from LUBW, PEGELONLINE and others | Sections (community), grade | WW | App | Aggregator; imports Rivermap (CC BY-SA 4.0, unchecked) | Active | V-s |
| Paddelpartner | | Named in the brief; not found | | | | | | UNVERIFIED |

## 3. Lead sources for new rivers

| Source | URL | What it gives | Constraint | Evidence |
|---|---|---|---|---|
| Rivermap contributor notes | via the Rivermap API | Recent notes per section | CC BY 4.0 | V-s |
| OSM `whitewater=*`, `waterway=rapids`, `canoe=*` not on a guide river | Overpass | Mapped sections and rapids | ODbL | V-s |
| komoot highlights and tours | e.g. https://www.komoot.com/highlight/4430355 (Zschopau "Wildwater Canoe Course") | User-marked paddling spots | Platform terms forbid scraping (UNVERIFIED); manual only | V-s |
| GPS-tour.info paddling tracks | https://www.gps-tour.info/ | GPS tracks | Manual only | V-s (site exists) |
| YouTube ("Erstbefahrung", "Wildwasser <river>", "Hochwasser Paddeln") | | Proof of descents, flood runs | Manual only | UNVERIFIED |
| Club and race pages (Wildwasser-Rennsport, slalom venues) | | Runnable at race flows; dam-release events | Copyright | UNVERIFIED |
| Dam operators' release notices (e.g. Harz reservoirs, Rur) | | Release runs | Facts | UNVERIFIED |
| Kanu-Magazin and club newsletters | | Trip reports | Copyright | UNVERIFIED |
| Saxon and other Länder publications on paddling | https://publikationen.sachsen.de/bdb/artikel/10933/documents/11052 | Lists of paddling rivers and closed rivers (Saxony: Flöha, Zschopau, Freiberger Mulde named as the best-known; the Rote Weißeritz closed all year) | Government copyright | V-s |

## 4. Notes

**Where the whitewater is** (river names from background knowledge, UNVERIFIED unless marked): Black Forest (Rivermap
55 sections, V-s): Alb, Murg, Wiese, Gutach, Schwarza, Menzenschwander Alb, Wutach (its gorge is a nature reserve).
Allgäu (25, V-s): Ostrach, Trettach, Stillach, Iller, Wertach, Starzlach, Lech. Bavarian Alps: Isar, Loisach, Ammer,
Saalach, Weißbach, Ramsauer Ache. Bavarian Forest (17, V-s): Wolfsteiner Ohe, Große Ohe, Kleine Ohe, Ilz, Schwarzer
Regen, Erlau. Erzgebirge and Saxony (12, V-s): Zschopau, Flöha (V-s), Schwarze Pockau, Natzschung, Preßnitz,
Wilde Weißeritz, Müglitz. Harz: Oker, Radau, Ecker, Ilse, Kalte Bode, Söse, Sieber. Eifel and Sauerland: Rur, Lenne,
Volme. Artificial courses (exclude from labels): Augsburg Eiskanal, Markkleeberg, Hohenlimburg.

**Grades.** Germany uses WW I-VI with +/- and ranges, and ZW (Zahmwasser) for flatwater. The current parser fails on
"WW III" (NaN) and mis-reads "WW III-IV" as 4.0 (playbook §6, Q-a). DKV guides mix ZW and WW in one river log.

**Kilometre logs.** DKV guides describe rivers by river kilometre with weirs, bridges and put-ins (UNVERIFIED for the
current editions). Convert with the Länder's river-km stationing (hydrography axis) or digitise named bridges and weirs.
The canua app maps the objects, so the DKV database probably holds coordinates (V-s for "Ein- und Ausstiegsstellen"
on the map).

**Access rules.** Paddling on German rivers is "Gemeingebrauch" under federal and Länder water law, limited by nature
protection orders and voluntary agreements (UNVERIFIED legal detail; cross-axis access/law). The DKV database lists
both official rules and voluntary self-restrictions (V-s). A closed river is not an unrunnable river: keep a separate
access flag and never use closures as negative labels.

**Names.** German river names compound (Wolfsteiner Ohe, Große Ohe, Kleine Ohe, Weiße Traun, Rote Weißeritz, Wilde
Weißeritz, Schwarzer Regen). The colour and size words tell forks apart like NZ's "East Branch". They must not be
stripped as NZ's "upper/lower" are, and the kind words (Bach, Ache, Aach, Fluss) must be. Umlauts and ß break the NZ
normaliser (`models._plain` maps only macrons).

**Code changes needed before import:** a country bounding box in `research._lonlat`; regions from config (Länder or
the guide regions); a WW/ZW grade parser; German kind and fork words; Unicode normalisation; canal and mill-race masking
before snapping (hydrography axis).

## 5. Gotchas

| # | Gotcha | Mitigation |
|---|---|---|
| 1 | Rivermap's open extract is share-alike (CC BY-SA 4.0 or ODbL), and Rivermap can change the licences. | Record the licence and date of each download; one label file per licence. |
| 2 | rivermap.online is a different, all-rights-reserved site. | Use rivermap.org / the API only. |
| 3 | The DKV database and books are commercial products; the EU database right protects a substantial extraction (UNVERIFIED legal detail). | Written permission. |
| 4 | Licence chains: kajaktour.de and club sites base grades on DKV guides; RiverApp imports Rivermap. | Use the original source. |
| 5 | Legally closed rivers (e.g. the Rote Weißeritz all year, V-s) look like unlisted leads. | Join the Befahrungsregelungen before ranking; display policy from the owner. |
| 6 | Weirs on most rivers. | Hazard flag, not a negative label; check the weir is not a run's crux. |
| 7 | Mostly flatwater guides (ZW, WW I). | Filter by grade (owner's threshold). |
| 8 | Dam-release and race-venue runs. | `dam_release` tag; exclude artificial courses. |
| 9 | Big alpine-foreland rivers (Isar, Lech) are below NZ's 10 m/km name-rule threshold. | Avoid name-only placement. |
| 10 | Rivermap index counts are about two years old; coverage of the Harz, Sauerland and Saxony was not seen. | Count from the extract once the key arrives. |

## 6. Open questions

| # | Question |
|---|---|
| 1 | Will the owner request a Rivermap API key (and confirm the CC BY-SA 4.0 extract fits the published label file)? |
| 2 | Will the owner ask the DKV for whitewater sections (WW II and up) from its central database, and for the Befahrungsregelungen as a map layer? |
| 3 | Which grades count: WW II and up, or WW I too? |
| 4 | Closed rivers: hide, flag or show? |
| 5 | Can a German paddler name 1-3 unlisted runs (e.g. a Black Forest or Bavarian Forest flood creek) as held-out tests? |

## 7. Sources (accessed 2026-11-29; all seen in web-search results, pages not opened)

- Rivermap: https://rivermap.org/reuse.php ; https://rivermap.org/rcd.php ; https://rivermap.org/contributorAgreement.php ; https://api.rivermap.org/ ; https://api.rivermap.ch/doc/v2/ ; http://api.riverzone.eu/ ; https://rivermap.org/mobile/ ; https://rivermap.org/haftungsausschluss.php ; https://rivermap.org/hinweise.php ; https://system.rivermap.org/stations ; https://www.it4paddlers.org/node/6 ; https://www.swisscanoe.ch/download/pictures/cd/ftd23zh6rnufk0shwhkmup8uuasx3v/2018_sicherheitshinweise_erfassen_rivermap.pdf
- rivermap.online: https://rivermap.online/en/ ; https://rivermap.online/en/impressum ; https://rivermap.online/en/agb
- DKV: https://www.kanu.de/Befahrungsregelungen-online-75852.html ; https://efb.kanu-efb.de/befahrungsregeln/index ; https://www.kanu-nrw.de/de/freizeitsport/gewaesserinformationen/befahrungsregelungen/ ; https://www.kanu-nrw.de/content/index.php/bezirke/bezirk-3-westfalen-west/gewaesser/gewaesserbaustellen-bezirk-3/1947-neue-datenbank-fuer-befahrungsregelungen-beim-dkv ; http://www.kanu-verlag.de/go/dkvgmbh/home/verlag/gewaesserfuehrer.xhtml ; https://www.kanu.de/SERVICE/Canua-App-52221.html ; https://www.kanu.de/canua-die-App-fuer-alle-Paddler-offiziell-gestartet-54385.html ; https://canua.info/de/canua-app-features.html ; https://www.kanu-rheinland.de/efb-gewaesserdatenbank-und-canua-app/ ; https://www.dosb.de/aktuelles/news/detail/canua-die-app-fuer-alle-paddler-gestartet
- Books: https://www.toros-outdoors.de/brands/dkv-verlag/ ; https://www.toros-outdoors.de/product/kajakparadies-nordalpen-matthias-breuel-wildwasserfuehrer/ ; https://www.sport-schroeer.de/online-shop/medien/buecher/dkv-flussfuehrer/11750/dkv-deutsches-flusswanderbuch ; https://www.amazon.de/Deutsches-Flusswanderbuch-Kanuf%C3%BChrer-Deutschland-DKV-Regionalf%C3%BChrer/dp/3937743278 ; https://wiki.faltboot.org/wiki/index.php?title=Literatursammlung_-_Deutschland ; https://4-paddlers.com/blog/2008/Neuer_Flussfuehrer_Nordalpen-1001445.html
- Regional sites: https://kajaktour.de/fluesse.htm ; http://www.kajaktour.de/pegelwetter.htm ; http://www.kanu-info-isar.de/ ; https://kanu-wildwasser.de/pegelstaende/ ; https://wassersportgruppe.de/links/ ; https://ksc-neckarau.de/wildwasser/links.php ; https://lfc.at/fluesse.php?map= ; http://river-info.de/ ; https://shinguz.ch/kanu/gewaesser
- OSM: https://wiki.openstreetmap.org/wiki/DE:WikiProject_Canoe_Maps ; https://wiki.openstreetmap.org/wiki/WikiProject_Whitewater_Maps
- Saxony: https://publikationen.sachsen.de/bdb/artikel/10933/documents/11052
- Leads: https://www.komoot.com/highlight/4430355 ; https://www.flussinfo.net/shop/wasserwanderkarten/wassersport-wanderkarte-deutschland-suedost/
- RiverApp: https://www.riverapp.net/en/rivers
