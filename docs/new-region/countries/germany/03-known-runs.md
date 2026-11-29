# Germany: known runs, guidebooks and sources of new rivers (axis 03)

Standalone notes for Germany on this axis: where the known runs come from, what each source holds, whether its terms
allow training labels and map display, where to look for new rivers, and the traps. Research date 2026-11-29. The NZ
reference is [../new-zealand/03-known-runs.md](../new-zealand/03-known-runs.md). The cross-country playbook is
[../../03-known-runs.md](../../03-known-runs.md). A verification pass with network access ran on 2026-11-29 (Bayern
first); its log is at the end. A second pass the same day checked RiverApp, the DKV and BKV, guidebooks, community
sources, OSM and closures for **Bayern only** (the pilot area); see the addendum at the end.

**Evidence labels:** **[V 2026-11-29]** = page or data opened directly on 2026-11-29 (URL in the row or in §7);
**V-s** = seen in a web-search result only (the page itself was not opened); **UNVERIFIED** = background knowledge, not
checked.

## 1. Recommended sources and why

| Rank | Source | Why | Condition |
|---|---|---|---|
| 1 | **Rivermap Collaborative Section Database (RCSD)**, rivermap.org / rivermap.ch (merged with Riverzone) | The only openly licensed whitewater section data found: start and end coordinates, river and section name, grade and spot grades, reference-gauge id and calibration. **The public extract downloads without a key** (1.9 MB JSON, 2,248 entries, last modified 2026-11-28). **Germany, located by polygon: 140 sections (+10 playspots and drops) on 96 rivers.** Bayern 70 sections / 52 rivers, Baden-Württemberg 57 / 32, Sachsen 13 / 12, no other Land. 132 sections are WW II and up (lower bound ≥ II-). [V 2026-11-29] (corrected 2026-11-29: was "about 117 in all (index about 2 years old)". 117 is the number tagged `country = DE`. 34 Bavarian Alpine sections are tagged `AT` because they sit in Austrian guide regions (Karwendel, Lofer, Unterland Tirol). The region index is regenerated daily.) | CC BY-SA 4.0 extract or ODbL extract; no key needed for either. The API (lengths, POIs, station metadata) needs a key on request. The derived label file must be CC BY-SA 4.0 (the owner accepts share-alike in a separate, credited file). |
| 2 | **DKV central water database** (Deutscher Kanu-Verband): behind the DKV Gewässerführer, the canua app and the eFB logbook | The most complete German data: "über 5.000 beschriebenen Gewässern und mehr als 150.000 kartierten Objekten" (put-ins and take-outs, weirs, locks, bridges, hazards, access rules). [V 2026-11-29] The descriptions come from the DKV guides: the app's abbreviation list names the volumes (NRW, OST, SWD) and "WW Wildwasser". [V 2026-11-29] | "Kanu-Datenbank und elektronisches Fahrtenbuch © Deutscher Kanu-Verband e.V." [V 2026-11-29]. Only the app shows it; no public API or export of the database was found (GPX export covers only one's own planned routes, with Edition PLUS). **Permission from the DKV needed.** Mostly flatwater: filter to WW II and up. |
| 3 | **DKV Befahrungsregelungen database** | Access rules per water body (official restrictions and voluntary agreements), searchable by Land without login. Not labels: the legal-status flag. "Es gibt keine amtliche Sammlung dieser regionalen Regeln und Verordnungen. Daher sind alle Angaben von ehrenamtlichen Mitarbeitern zusammengetragen." [V 2026-11-29] | Clubs and Land federations may embed the search on their own sites ("darf auch auf der eigenen Website ... eingebunden werden", via a support ticket); results print and export to PDF. Reuse of the rule texts in a dataset is not stated: ask. Cross-axis: access/law. [V 2026-11-29] |
| 3b | **BKV Pegel-Liste** (Bayerischer Kanu-Verband) (new 2026-11-29) | 37 Bavarian rivers with paddling stretches by river km (von - bis), the reference gauge and MinP/MaxP levels, sport and legal (e.g. Leitzach Stauden 35 cm, Loisach Griesenschlucht 90 cm, Ammer 6 m³/s at Peißenberg). 23 of the 37 have no Rivermap section. No grades. [V 2026-11-29] https://www.kanu-bayern.de/Umwelt/Gewaesser-Info/Pegel-Info/Pegel-Liste/ | BKV imprint: "Eine Vervielfältigung oder Verwendung solcher Grafiken, Tondokumente, Videosequenzen und Texte in anderen elektronischen oder gedruckten Publikationen ist ohne ausdrückliche Zustimmung des Autors nicht gestattet." **Permission needed**; ask together with the DKV request. |
| 4 | Regional sites (kajaktour.de, kanu-info-isar.de, club pages) | Gap-fillers; many base their grades on the DKV guides (kajaktour.de says so). [V 2026-11-29 for kajaktour.de] | Owners' copyright; check the licence chain (copies of DKV data). |
| 5 | RiverApp (riverapp.net) (new 2026-11-29) | App-only: "Mehr als 4.000 erfasste Wildwasserabschnitte" with put-ins, take-outs, hazards, difficulty, length and gradient, "Hinzufügen und Bearbeiten von Wildwasserabschnitten durch die Community". The website shows gauges only, so the Bavarian section count and any sections Rivermap lacks could not be checked. [V 2026-11-29] | No API or export. ToS: uploaded user content is licensed to RiverApp and "in accordance with the Creative Commons Attribution 4.0 International License (CC BY 4.0)". Imports Rivermap gauges under CC BY-SA 4.0. **Ask for an export with a per-section source flag** only if it holds independent Bavarian sections. |
| Test runs | Local paddlers | One to three unlisted runs held out. | Owner to arrange. |

Recommended plan (updated 2026-11-29): download the CC BY-SA 4.0 extract (no key) as the first German label set,
assign Land and country by polygon (not by the extract's `country` tag), and record the licence and download date.
Ask for an API key only if lengths, POIs or station metadata are wanted; labels do not need them. Ask the DKV for
whitewater sections (WW II and up) from its central database and for the Befahrungsregelungen as an access layer.
Keep the rest as leads. (Added 2026-11-29, Bayern pilot:) ask the DKV and the BKV together, with the BKV Pegel-Liste
in the same request; ask RiverApp second, for an export with a source flag per section.

**Against the playbook gates (main 03 §3.1), Rivermap alone [V 2026-11-29]:** licence covers training, display with a
link and a published label file (share-alike): **pass**. Distinct rivers: 96 in Germany: **pass** for test-only
(≥ 40, of which ≥ 25 with put-in and take-out: all 140 sections have both); **4 short** of the 100 a Germany-only model
needs. Regions with ≥ 5 rivers: Allgäu, Bavarian Alps, Bavarian Forest, Nordbayern (5), Black Forest, Erzgebirge
(at least 6). Coordinates: put-in 100 %, take-out 100 %. Grade on a convertible scale: yes. Legal-status flag: not in
Rivermap; needs the DKV rules or the access/law axis.

**Bayern only (the pilot), all sources [V 2026-11-29]:** Rivermap 52 rivers (all WW II and up in at least one
section, all with put-in and take-out): **pass** for test-only (≥ 40; ≥ 25 with coordinates). Regions with ≥ 5 rivers:
Allgäu 12, Bavarian Alps 23, Bavarian Forest 12, Nordbayern 5 (4 regions). All other sources together add about 9
rivers (3 with a WW II grade in a source opened here, 6 named as whitewater or rafting rivers without a grade seen), so
about **61 rivers in all, about 39 short of the 100** a country model needs. About 6 of the 9 are known only from
permission-only sources. Details in the addendum.

## 2. Source table

| Name | URL | Coverage | Fields | Grade scale | Access / format | Terms: ML labels / map display | Activity | Evidence |
|---|---|---|---|---|---|---|---|---|
| Rivermap RCSD (rivermap.org, rivermap.ch) | https://rivermap.org/rcd.php ; https://rivermap.org/reuse.php ; extracts https://rivermap.org/public/CC-BY-SA-4.0/extract.json and https://rivermap.org/public/ODBL/extract.json ; API docs https://api.rivermap.org/ ; region index https://rivermap.org/mobile/ | 2,248 entries in 19 countries (2,133 sections, 50 playspots, 45 slalom, 20 drops); the region index sums to the same 2,248, so the extract is the whole public set. Germany by polygon: 140 sections on 96 rivers (Bayern 70 / 52, BW 57 / 32, Sachsen 13 / 12); 13 of them cross the national border. (corrected 2026-11-29: was "about 1,800 sections Europe-wide (it4paddlers, undated)" and "DE about 117") | Extract: `id`, `uuid`, `river`, `section`, `type`, `latstart`/`lngstart`, `latend`/`lngend` (present for all 140 German sections), `generalGrade`, `spotGrades`, `country`, `url`, `calibration` (`stationUuid`, `units` cm or m³/s, `lw`, `mwMin`, `mw`, `mwMax`, `hw`, `isIndirect`; 137 of 140 German sections, 78 stations). API v2 adds `lengthMt`, `verticalMt`, `durationMins`, `putInLatLng` / `takeOutLatLng`, POIs, `riverGuideLinks`, `category` (whitewater, play, slalom, flatwater, drop) and station metadata. | Roman I-VI with +/- and ranges, no "WW" prefix ("III-IV", "II+"); spot grades in a separate field ("(IV,X)"; X = unrunnable spot) | Extracts: plain HTTPS GET, no key, JSON. API v2: "Contact us at info@rivermap.org to get an API key"; without a key `GET /v2/sections` returns 401 ("Missing API key in request"). "Throttling and rate-limiting schemes are applied on a per-key and per-request-type basis". robots.txt disallows `/data`, `/map_data/`, `/paths/`, `/wmts`, not `/public/`. | **Open licence.** reuse.php: "The Rivermap Collaborative Section Database CC Extract, a derived work by Rivermap (https://rivermap.org/) incorporating data from Riverzone (https://riverzone.eu/) and Jonathan Riddell (https://www.edinburghlinux.co.uk/), made available under CC BY-SA 4.0"; the ODbL extract, with "Rights in individual contents are licensed under the Database Contents License". rcd.php: "Irrevocable public licenses are granted to the RCSD" and "Rivermap has the right and reserves the right to modify the licenses that apply to all or part of the RCSD, without notice nor compensation". API docs: "All Section data ... is licensed under a Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) License". Disclaimer (haftungsausschluss.php): grades "sind lediglich unverbindliche Hinweise"; discharge values "provisorische Rohdaten". | Active: extract regenerated 2026-11-28, index written 2026-11-29 | [V 2026-11-29] |
| rivermap.online | https://rivermap.online/en/ ; terms https://rivermap.online/en/agb | "Interactive River Map of the World": a general waterway map (canals, stream categories 2-5, "flows into sea"); no whitewater grades or sections seen | River names, tributary structure | none seen | HTML map, embeddable | § 4: "All texts, photos, maps, and other content on rivermap.online are protected by copyright." "Private and commercial use is expressly permitted provided that - the source is clearly stated: “rivermap.online” and - a working link to the original website https://rivermap.online is included." Run by a private individual, "purely on a private and non-commercial basis". **A different site from rivermap.org, and not a label source.** (corrected 2026-11-29: was "Descriptions, maps", treated as all rights reserved) | Active | [V 2026-11-29] |
| DKV central water database / canua app | https://canua.info/de/canua-app-features.html ; https://canua.info/de/kanu-app-faq.html ; https://www.kanu.de/SERVICE/Canua-App-52221.html ; https://www.kanu-rheinland.de/efb-gewaesserdatenbank-und-canua-app/ | > 5,000 described waters, > 150,000 mapped objects [V 2026-11-29]; launch 2017: 76,210 objects on 2,160 waters (V-s) | "Ein- und Ausstiegsstellen, Wehre, Schleusen, Brücken, Fähren, Gefahrenstellen und Befahrungsregeln"; river-km course ("kilometergenaue Gewässerverlauf", Edition PLUS) [V 2026-11-29]; gradient and difficulty fields UNVERIFIED | WW in the descriptions ("WW Wildwasser" in the abbreviation list) [V 2026-11-29]; ZW UNVERIFIED | App (free basic; Edition PLUS paid); no public API found; the website's tour catalogue loads from the app backend by script (not probed) | "Kanu-Datenbank und elektronisches Fahrtenbuch © Deutscher Kanu-Verband e.V."; canua is "ein Joint-Venture der TouchingCode Distribution GmbH und der Deutscher Kanu-Verband Wirschafts- & Verlags GmbH". **Permission needed.** kanu.de robots.txt: "User-agent: * Disallow: /" (only Googlebot allowed), so kanu.de pages were not opened. canua.info robots.txt is different: "User-agent: * Disallow:" (all allowed); its sitemap lists 17 region pages, 4 of them Bavarian ("Allgäu und Bayrisch-Schwaben", "Franken", "Oberbayern", "Ostbayern") [V 2026-11-29 https://www.canua.info/robots.txt , https://www.canua.info/sitemap.xml]; the region pages were not opened in the second pass. | Active (canua v3) | [V 2026-11-29] (canua.info); V-s (kanu.de) |
| DKV Gewässerführer (books) | https://www.toros-outdoors.de/brands/dkv-verlag/ ; https://wiki.faltboot.org/wiki/index.php?title=Literatursammlung_-_Deutschland ; DNB records and tables of contents https://d-nb.info/1220517569/04 (Süd-Bayern) , https://d-nb.info/1247376346/04 (Nord-Bayern) , https://www.lehmanns.ch/media/137978/1 (Bayern 2012) | Regional volumes: NRW, Baden-Württemberg, Nord-Bayern (170 rivers, V-s), Süd-Bayern (Schwaben, Ober- and Niederbayern), Deutschland Mitte-West; reissued every few years. **Bayern [V 2026-11-29, DNB catalogue]:** *DKV-Gewässerführer für Süd-Bayern*, 13th ed. 2021, ISBN 978-3-96806-004-0, basins Donau (p. 32), Inn (203), Isar (344), Bodensee (471), Gewässerverzeichnis p. 497; *DKV-Gewässerführer für Nord-Bayern: Kanuwanderführer für Franken und die Oberpfalz*, 2024, ISBN 978-3-96806-018-7, basins Donau below / above Kelheim, lower Main, Regnitz, Obermain, Elbe (p. 33-504); both by the BKV with the DKV. Split into Nord and Süd in 2016 (12th ed.); before that one volume, *DKV-Gewässerführer für Bayern* (BKV, 2012, ISBN 978-3-937743-32-5, about 650 pages). The river lists are not in the tables of contents. | River-km logs, put-ins, weirs, hazards, grades, access rules; a chapter "Fahrten auf Wildwasser" / "Wildwasser" in both volumes [V 2026-11-29] | WW, ZW | Print / e-book | All rights reserved | Active (2021, 2024 editions) | [V 2026-11-29] (DNB records and tables of contents); V-s (contents) |
| *Deutsches Flusswanderbuch* (DKV, ed. Günter Eck) | https://www.sport-schroeer.de/online-shop/medien/buecher/dkv-flussfuehrer/11750/dkv-deutsches-flusswanderbuch | About 200 waters of canoeing interest, incl. Isar and Loisach; 28th ed. 2022 | As above | WW, ZW | Print / e-book | All rights reserved | 2022 | V-s |
| *Kajakparadies Nordalpen* (Matthias Breuel, DKV-Verlag, ISBN 978-3-937743-76-9) | https://www.toros-outdoors.de/product/kajakparadies-nordalpen-matthias-breuel-wildwasserfuehrer/ ; table of contents https://digitale-objekte.hbz-nrw.de/storage2/2021/08/26/file_7/9062040.pdf | Northern Alps in eight regions (Bavarian Alps and Austria); older editions by Pollner Verlag. Table of contents [V 2026-11-29]: "Von der Surselva bis ins Salzkammergut"; Region 1 Vorder- and Hinterrhein, Ostschweiz und Vorarlberg; 2 Engadin; **3 Allgäu und Außerfern (p. 105)**; 4 Tiroler Oberland; **5 Rund um Wetterstein und Karwendel (p. 203)**; **6 Tiroler Unterland (p. 251)**; **7 Rund um Lofer (p. 289)**; **8 Salzkammergut, Salzachtal und Lammertal (p. 327)**, Ennstal. Bavarian rivers sit in regions 3, 5-8; river names are not in the table of contents | Whitewater sections | WW | Print | All rights reserved | Current | [V 2026-11-29] (table of contents); V-s (rest) |
| *Wildwasser mit Kindern* (Stefanie Bank, 2024) (new 2026-11-29) | table of contents https://www.lehmanns.ch/media/1654630/1 ; title V-s https://www.galaxus.ch/en/s18/product/wildwasser-mit-kindern-german-stefanie-bank-2024-guidebooks-47732236 | 108 numbered runs in Europe. Bavarian or border runs [V 2026-11-29]: Allgäu "07 Argen, 08 Obere Iller, 09 Mittlere Iller, 10 Vils, 11 Wertach, 12 Ostrach-Klamm"; Oberbayern/Karwendel "13 Loisach/Griesenschlucht, 14 Loisach, 15 Ammer, 16 Obere Isar, 17 Mittlere Isar, 18 Untere Isar, 19 Walchenklamm"; Rund um Lofer "20 Kössener Ache, 21 Saalach-Standardstrecke, 22 Untere Saalach, 23 Königseer Ache, 24 Berchtesgadener Ache, ... 27 Alz". Not in Rivermap: Wertach, Berchtesgadener Ache, Alz (Saalach: Bavarian share not checked) | Family whitewater runs | WW | Print | All rights reserved | 2024 | [V 2026-11-29] (contents); V-s (title, author) |
| *White Water North Alps* / *White Water Europe Book 1* (Peter Knowles, Pete Bandtock; Rivers Publishing UK) (new 2026-11-29) | https://blackwells.co.uk/bookshop/product/White-Water-Europe-Bk-1-North-Alps-by-Pete-Bandtock-Peter-Knowles/9780951941317 | "60 Classic Runs for Kayakers and Rafters in Switzerland, Austria, Germany & N.E. Italy"; 1995, 2nd ed. 2004; out of stock at the retailers seen. German runs not listed in the results | Whitewater sections | International (UK) | Print | All rights reserved | Out of print | V-s |
| Touring guides for Bayern (Bruckmann, Kettler, DKV-Verlag) (new 2026-11-29) | Bruckmann table of contents https://www.lehmanns.ch/media/221701/1 ; lists in the Faltboot-Wiki literature page (above) | *Die schönsten Kanutouren Bayern* (Norbert Blank, Bruckmann 2013, ISBN 978-3-7654-6175-0 [V 2026-11-29, DNB]): 22 rivers and 10 lakes, all touring (Ammer "Sportliches Übungsgelände für ambitionierte Paddler 14 km", Wiesent "Fränkisch wildes Wasser") [V 2026-11-29]. *Kanu Kompass Bayern* (Hennemann, 2nd ed. 2022) adds Schwarzer Regen and Vils; *Die 50 schönsten Kanu- und SUP-Touren in Bayern* (Zaunhuber, DKV 3rd ed. 2025) adds Wolfsteiner Ohe, Tiroler Ache, Traun, Haidenaab (lists from the Faltboot-Wiki, CC BY-NC-SA) [V 2026-11-29] | Touring stages | ZW, WW I-II | Print | All rights reserved | 2013-2025 | [V 2026-11-29] |
| DKV Befahrungsregelungen | https://efb.kanu-efb.de/befahrungsregeln/index ; help https://www.kanu-efb.de/support/online-handbuch/fahrtenbuch/befahrungsregeln ; https://www.kanu.de/Befahrungsregelungen-online-75852.html | All 16 Länder, "Deutschland gesamt" and "alle Länder" (border waters) | Water body, rule (time, gauge level, group size, boat type, bank-landing bans); search by name (min. 3 characters) within a Land | n/a | Public search form, no login; print / PDF; embeddable by clubs and Land federations | Embedding allowed on request; dataset reuse not stated; "(C)opyright 2009 - 2025 Deutscher Kanu-Verband e.V." | Active (eFB v2026.3) | [V 2026-11-29] (eFB pages); V-s (kanu.de) |
| Bayerischer Kanu-Verband (BKV) "Übersicht kanusportlich relevante Gewässer" (annex to its water map) | https://www.kanu-bayern.de/uploads/downloads/1509289852-Kanurelevante-Gewaesser-in-Bayern-Liste.pdf | Bayern: 53 waters by basin (Main 15, Elbe 5, Danube 33, incl. the Staffelsee); "Stand: Februar 2009" | Names only; selection criteria ("Häufig befahrene Flußstrecken", "Ausleitungsstrecken mit geringer Restwassermenge", "Keine sensible Oberläufe", "Keine ganzjährig gesperrte Gewässer") | none | 1-page PDF | BKV copyright; an advocacy list of touring and whitewater waters, not labels | 2009 | [V 2026-11-29] (new) |
| kajaktour.de "Wildwasserflüsse in Europa" | https://kajaktour.de/fluesse.htm | Germany about 32 rivers in 9 groups: Bayerische Alpen 10 (Ammer, Breitach, Isar, Königsseer Ache, Leitzach, Loisach, Mangfall, Ostrach, Vils, Wertach), Bayerischer Wald (Regen), Schwarzwald 4, Südschwaben 3, Rheinland 10, Lüneburger Heide 2, Mittelhessen (Lahn), others; the rest Austria, Switzerland, France, Italy, Slovenia, Greece (total of about 244 not recounted) | River, grade | WW | HTML | Owner's copyright; grades "basieren im Wesentlichen auf Angaben der verschiedenen DKV-Flussführer" (a DKV-derived licence chain) | "Da diese Flussbeschreibungen nicht immer ganz aktuell sind" | [V 2026-11-29] |
| kanu-info-isar.de | http://www.kanu-info-isar.de/ | Isar and tributaries (Amper, Würm, ...) | Map symbols for put-in, take-out, gauge | WW / ZW | HTML | Owner's copyright | Unknown | V-s; not reachable: HTTP only (the HTTPS name does not match), and this session's proxy carries HTTPS only |
| Kanu-Wildwasser.de gauge links | https://kanu-wildwasser.de/pegelstaende/ | "Homepage des Ressort Kanu-Wildwasserrennsport" (the DKV whitewater-racing department); gauge links | Gauge links | n/a | HTML | Links only | Active (results to 2026) | [V 2026-11-29] (per-Land list not re-checked) |
| Wassersportgruppe Naturfreunde Lörrach "Flussinfos" | https://wassersportgruppe.de/links/ | Huningue course, Black Forest gauges (HVZ BW, Wiese at Zell), French Jura, Switzerland, Austria, Südtirol, Slovenia, "Befahrungsregeln (D)" | Links | WW | HTML | Owner's copyright | Active | [V 2026-11-29] |
| 4-paddlers.com / kajak.at river database (Linzer Faltboot Club) | https://4-paddlers.com/blog/2008/Neuer_Flussfuehrer_Nordalpen-1001445.html ; https://lfc.at/fluesse.php?map= | "Über 800 Flussbeschreibungen mit Karte, GPS Einstieg/Ausstieg, Pegel, Text, Routenplaner, Fotos und Video", mostly Austria (quote seen on the Lörrach page [V 2026-11-29]) | Points, gauges | WW | HTML | Owner's copyright | Uncertain | V-s (lfc.at not opened) |
| river-info.de "Ein Kanusport-Flußführer im Internet" | http://river-info.de/ | Unknown | Unknown | | HTML | Unknown | Unknown | V-s (exists); not reachable (TLS handshake fails; HTTP only), content UNVERIFIED |
| Faltboot-Wiki "Gewässerwiki" | https://wiki.faltboot.org/ | Folding-kayak community wiki with a water-body section and a literature list for Germany | River descriptions | ZW / WW | Wiki | **CC BY-NC-SA 3.0** (page footer licence link) [V 2026-11-29]; non-commercial and share-alike: keep out of any file that mixes in other licences | Active | [V 2026-11-29] |
| OSM canoe and whitewater tags (DE WikiProject Canoe Maps) | https://wiki.openstreetmap.org/wiki/DE:WikiProject_Canoe_Maps ; Overpass | **Bayern (polygon), 2026-11-29:** 198 ways with `whitewater:section_grade` (grade 0: 106, 1: 62, "B": 3, 2 or more or a range reaching 2: 27); 36 ways with `whitewater=*` (28 `portage_way`, 8 put-in / egress); 0 relations; 326 nodes with `whitewater=*` (125 `put_in;egress`, 87 `put_in`, 86 `egress`, 12 `hazard`, 7 `rapid`, ...); 115 `waterway=rapids` (79 nodes, 36 ways); 693 ways or relations with `canoe=*` (386 yes, 148 no, 138 portage). The 27 grade-2+ ways lie on about 11 named natural rivers (Mangfall, Leitzach, Pegnitz, Waldnaab, Loisach, Ammer, Wiesent, Rednitz, Linker Regnitzarm, Tiroler Achen, Schwarzer Regen) and 3 canals (Augsburg Eiskanal, Illerkanal, Ländkanal). | `canoe=*`, `portage`, `whitewater=put_in/egress/portage_way/hazard`, `whitewater:section_grade` | 0-6 in practice (0 = flatwater) | Overpass (overpass-api.de reset the connection; the maps.mail.ru instance answered, OSM base 2026-11-29T18:45:45Z) | ODbL | Medium: mostly touring grades in Bayern | [V 2026-11-29] (Bayern counts); V-s (national mapping density) |
| Flussinfo Wasserwanderkarten | https://www.flussinfo.net/shop/wasserwanderkarten/wassersport-wanderkarte-deutschland-suedost/ | Maps (e.g. Deutschland Südost: Altmühl, Naab, Regen) with gauges and minimum levels | | ZW | Print maps | All rights reserved | Current | V-s |
| RiverApp | https://www.riverapp.net/en/country/de | Germany: "1,354 Water bodies", "3,040 Gauges" (corrected 2026-11-29: was 1,341 water bodies); "4,000+ whitewater runs" is the app-wide figure; top rivers listed: Loisach, Iller, Ammer, Lech, Isar, Inn, Tiroler Achen, Mangfall, Saalach, Donau, Rur, Rhein, Murg, Sieg | Sections (community), grade | WW | App + web; robots.txt allows all | Aggregator; run by an individual in Munich; imports Rivermap (CC BY-SA 4.0, unchecked for sections) | Active | [V 2026-11-29] (counts) |
| Paddelpartner | | Named in the brief; not found | | | | | | UNVERIFIED (not searched in this pass) |

## 3. Lead sources for new rivers

| Source | URL | What it gives | Constraint | Evidence |
|---|---|---|---|---|
| Rivermap contributor notes | https://rivermap.org/hinweise.php ; RSS https://rivermap.org/hinweiserss.php | Recent notes per section | CC BY 4.0: "Rivermap Contributor Notes is a collection by Rivermap, incorporating additional works from: RiverApp, used under CC BY 4.0 ... licensed under a CC BY 4.0 license" (corrected 2026-11-29: was "via the Rivermap API"; the notes are public on the site, the API needs a key) | [V 2026-11-29] |
| Rivermap OSM Paths | https://api.rivermap.org/v3/sections/paths/export | Section lines as paths along OSM waterways (8.1 MB JSON; served without a key) | ODbL ("The Rivermap OSM Paths are made available for reuse under the Open Database License") | [V 2026-11-29] (new; licence and size; content not downloaded) |
| OSM `whitewater=*`, `waterway=rapids`, `canoe=*` not on a guide river | Overpass | Mapped sections and rapids. In Bayern, grade-2+ ways on rivers that Rivermap does not list: Leitzach, Pegnitz, Wiesent, Rednitz, Schwarzer Regen (main stem), Linker Regnitzarm; most are touring rivers with one graded spot (Pegnitz ways graded 4, 5 and 6 are single short ways, probably weirs or drops) | ODbL; paddler-mapped, so never a model feature | [V 2026-11-29] |
| BKV list of canoe-relevant waters | see §2 | 53 Bavarian waters, 2009; rivers on it but not in Rivermap are leads only at touring level | BKV copyright; names only | [V 2026-11-29] |
| komoot highlights and tours | e.g. https://www.komoot.com/highlight/4430355 (Zschopau "Wildwater Canoe Course") | User-marked paddling spots | Platform terms forbid scraping (UNVERIFIED); manual only | V-s |
| GPS-tour.info paddling tracks | https://www.gps-tour.info/ | GPS tracks | Manual only | V-s (site exists) |
| YouTube ("Erstbefahrung", "Wildwasser <river>", "Hochwasser Paddeln") | | Proof of descents, flood runs | Manual only | UNVERIFIED |
| Club and race pages (Wildwasser-Rennsport, slalom venues) | https://kanu-wildwasser.de/ | Runnable at race flows; dam-release events | Copyright | [V 2026-11-29] (the DKV racing site exists); content UNVERIFIED |
| Dam operators' release notices (e.g. Harz reservoirs, Rur, Wupper) | | Release runs | Facts | UNVERIFIED (one search found no 2026 release calendar; operator sites not opened; outside Bayern) |
| Kanu-Magazin and club newsletters | | Trip reports | Copyright | UNVERIFIED |
| Saxon and other Länder publications on paddling | https://publikationen.sachsen.de/bdb/artikel/10933/documents/11052 | Lists of paddling rivers and closed rivers (Saxony: Flöha, Zschopau, Freiberger Mulde named as the best-known; the Rote Weißeritz closed all year) | Government copyright | V-s (the URL returned 404 on 2026-11-29; the document has moved or been withdrawn) |

## 4. Notes

**Where the whitewater is** (Rivermap sections by polygon, [V 2026-11-29]; the rest UNVERIFIED):

- **Bayern, 52 rivers.** Allgäu: Iller, Breitach, Stillach, Ostrach, Ostertalbach, Gunzesrieder Ach, Vils, Weißach,
  Bolgenach, Obere Argen, Jugetach, Leiblach. Bavarian Alps (mostly tagged `AT`): Isar, Ammer, Halbammer, Loisach,
  Rißbach, Fermersbach, Dürrach, Krottenbach, Walchen, Mangfall, Valepp, Thierseer Ache, Auerbach, Prien,
  Grattenbach, Kössener Ache (the Tiroler Achen), Mühlbach (Dalsenbach), Wössener Bach, Urschlauer Ache, Weißbach,
  Ramsauer Ache, Königsseer Ache, Almbach. Bavarian Forest: Großer Regen, Asbach, Rothbach, Teisnach, Ilz, Große Ohe,
  Kleine Ohe, Mitternacher Ohe, Wolfsteiner Ohe, Reschbach, Saussbach, Erlau. Nordbayern: Waldnaab, Haßlach, Itz,
  Weißer Main, Selbitz. Not in Rivermap as sections (corrected 2026-11-29: listed before): Trettach, Wertach, Lech,
  Saalach, Schwarzer Regen main stem; the Starzlachklamm is only a `drop`.
- **Baden-Württemberg, 32 rivers.** Black Forest: Alb, Bernauer Alb, Menzenschwander Alb (spelt "Menzenschwamnder"
  in the extract), Schwarza, Schlücht, Steina, Wutach, Wehra, Wiese, Elz, Wilde Gutach, Dreisam, Brugga, Rotbach /
  Höllenbach (one river, two names), Murg, Raumünzach, Schönmünz, Acher, Breg and small creeks (Ibach, Prägbach,
  Langenbach, Wiedenbach, ...). Upper Swabia: Argen, Untere Argen. The Wutach has three sections, including the
  gorge reach "Mittlere Wutach / Wanderstrecke (Schattenmühle - Wutachmühle)" graded I-II. The "Gutach" listed before
  is the Wilde Gutach (Elz basin); the Kinzig's Gutach has no section.
- **Sachsen, 12 rivers.** Bahra, Biela, Chemnitz, Gottleuba, Müglitz, Natzschung, Pöhlbach, Schwarze Pockau,
  Schwarzwasser, Weiße Elster, Wesenitz, Zwickauer Mulde. Not in Rivermap (corrected 2026-11-29: listed before as
  Erzgebirge runs): Zschopau, Flöha, Preßnitz, Wilde Weißeritz.
- **No Rivermap sections** in the Harz (Oker, Radau, Ecker, Ilse, Kalte Bode, Söse, Sieber), the Eifel and Sauerland
  (Rur, Lenne, Volme), the Thuringian Forest or any other Land. These remain UNVERIFIED runs from background knowledge.
- Artificial courses (exclude from labels): Augsburg Eiskanal (in OSM as a grade-3 canal [V 2026-11-29]),
  Markkleeberg, Hohenlimburg. The Rivermap extract has no German `slalom` entries and no artificial course by name.

**Grades.** Germany uses WW I-VI with +/- and ranges, and ZW (Zahmwasser) for flatwater. Rivermap writes the Roman
numerals without "WW" and keeps spot grades apart ("III (IV,X)"). German sections by band [V 2026-11-29]: I-II 8,
II 24, II-III 17, III 26, III-IV 18, IV 18, IV-V 13, V and up 16. Nine sections carry an X spot (an unrunnable drop):
spot-level negative records. The current parser fails on "WW III" (NaN) and mis-reads "WW III-IV" as 4.0 (playbook §6,
Q-a); Rivermap's "III-IV" needs the range rule too. DKV guides mix ZW and WW in one river log.

**Kilometre logs.** DKV guides describe rivers by river kilometre with weirs, bridges and put-ins (UNVERIFIED for the
current editions). Convert with the Länder's river-km stationing (hydrography axis) or digitise named bridges and weirs.
The canua map shows put-ins, take-outs, weirs and hazards as objects, and the river course "kilometergenau"
[V 2026-11-29], so the DKV database holds coordinates.

**Access rules.** Paddling on German rivers is "Gemeingebrauch" under federal and Länder water law, limited by nature
protection orders and voluntary agreements (UNVERIFIED legal detail; cross-axis access/law). The DKV database lists
both official rules and voluntary self-restrictions, collected by volunteers [V 2026-11-29]. A closed river is not an
unrunnable river: keep a separate access flag and never use closures as negative labels.

**Names.** German river names compound (Wolfsteiner Ohe, Große Ohe, Kleine Ohe, Weiße Traun, Rote Weißeritz, Wilde
Weißeritz, Schwarzer Regen). The colour and size words tell forks apart like NZ's "East Branch". They must not be
stripped as NZ's "upper/lower" are, and the kind words (Bach, Ache, Aach, Fluss) must be. Umlauts and ß break the NZ
normaliser (`models._plain` maps only macrons). Rivermap adds its own traps [V 2026-11-29]: Austrian names for border
rivers (Kössener Ache for the Bavarian Tiroler Achen / Großache), double names (Rotbach and "Höllenbach (Rotbach)"),
typos ("Menzenschwamnder Alb"), the same name for different rivers (Saussbach: an Erlau section and a Wolfsteiner Ohe
tributary), and a `country` tag that follows the guide region, not the location.

**Code changes needed before import:** a country bounding box in `research._lonlat`; regions from config (Länder or
the guide regions); Land and country from polygons, not the extract's `country`; a WW/ZW grade parser that also reads
Rivermap's bare Roman ranges and separate spot grades; German kind and fork words; Unicode normalisation; an alias
table (Tiroler Achen = Kössener Ache = Großache; Rotbach = Höllenbach); canal and mill-race masking before snapping
(hydrography axis).

## 5. Gotchas

| # | Gotcha | Mitigation |
|---|---|---|
| 1 | Rivermap's open extract is share-alike (CC BY-SA 4.0 or ODbL). The licences already granted are "irrevocable", but Rivermap may add or change licences for later versions. [V 2026-11-29] | Record the licence and date of each download (the extract's `header.date`); one label file per licence. |
| 2 | rivermap.online is a different site: a general waterway map, reusable with its name and a link, but with no whitewater sections. (corrected 2026-11-29: was "a different, all-rights-reserved site") | Use rivermap.org extracts or the API only. |
| 3 | The DKV database and books are commercial products ("© Deutscher Kanu-Verband e.V." [V 2026-11-29]); the EU database right protects a substantial extraction (UNVERIFIED legal detail). | Written permission. |
| 4 | Licence chains: kajaktour.de bases grades on DKV guides [V 2026-11-29]; RiverApp imports Rivermap. | Use the original source. |
| 5 | Legally closed rivers (e.g. the Rote Weißeritz all year, V-s) look like unlisted leads. | Join the Befahrungsregelungen before ranking; display policy from the owner. |
| 6 | Weirs on most rivers. | Hazard flag, not a negative label; check the weir is not a run's crux. |
| 7 | Mostly flatwater guides (ZW, WW I); OSM grades in Bayern are 85 % grade 0-1 [V 2026-11-29]. | Filter by grade (owner's threshold); do not read OSM grades as section grades. |
| 8 | Dam-release and race-venue runs; regulated sections such as the Isar below the Sylvenstein reservoir ("Isarburg (Sylvensteinspeicher - Arzbach)") are in Rivermap [V 2026-11-29]. | `dam_release` / regulated tag from the dams axis; exclude artificial courses. |
| 9 | Big alpine-foreland rivers (Isar, Lech) are below NZ's 10 m/km name-rule threshold. | Avoid name-only placement. |
| 10 | (corrected 2026-11-29: was "Rivermap index counts are about two years old; coverage of the Harz, Sauerland and Saxony was not seen".) The index is regenerated daily; the Harz, Sauerland and Eifel have no sections; Saxony has 13. | Count from the extract, as done here. |
| 11 | Rivermap's `country` follows the guide region: 34 sections in Bavaria are tagged `AT`, and 13 German sections cross the national border. [V 2026-11-29] (new) | Assign country and Land by polygon, keep a `crosses_border` flag, and include AT-tagged sections whose put-in or take-out is in Germany. |
| 12 | robots.txt: kanu.de allows only Googlebot; rivermap.org disallows `/data`, `/map_data/` and `/paths/`. [V 2026-11-29] (new) | Use the `/public/` extracts and the documented API; do not crawl kanu.de. |

## 6. Open questions

| # | Question |
|---|---|
| 1 | Does the owner confirm a CC BY-SA 4.0 German label file built from the public extract (no key needed)? Request an API key only for lengths, POIs and station metadata? |
| 2 | Will the owner ask the DKV for whitewater sections (WW II and up) from its central database, and for the Befahrungsregelungen as a map layer? |
| 3 | Which grades count: WW II and up, or WW I too? (Eight German sections are graded I-II.) |
| 4 | Closed rivers: hide, flag or show? |
| 5 | Can a German paddler name 1-3 unlisted runs (e.g. a Black Forest or Bavarian Forest flood creek) as held-out tests? |
| 6 | Germany has 96 Rivermap rivers, 4 short of a country model: pool with Czechia (53 rivers), add DKV data, or stay test-only? (new) |
| 7 | Keep the 13 border-crossing sections (put-in or take-out in Austria or Switzerland) as German labels? (new) |

## 7. Sources (accessed 2026-11-29; [V] = opened in the verification pass, the rest seen in web-search results only)

- Rivermap [V]: https://rivermap.org/reuse.php ; https://rivermap.org/rcd.php ; https://rivermap.org/contributorAgreement.php ; https://rivermap.org/haftungsausschluss.php ; https://rivermap.org/mobile/ ; https://rivermap.org/robots.txt ; https://rivermap.org/public/CC-BY-SA-4.0/extract.json ; https://rivermap.org/public/ODBL/extract.json ; https://api.rivermap.org/ (API v2 reference) ; https://api.rivermap.org/v3/sections/paths/export (headers only)
- Rivermap (search only): https://rivermap.org/hinweise.php ; https://api.rivermap.ch/doc/v2/ (TLS name mismatch on 2026-11-29; the same docs are at api.rivermap.org) ; http://api.riverzone.eu/ ; https://system.rivermap.org/stations ; https://www.it4paddlers.org/node/6 ; https://www.swisscanoe.ch/download/pictures/cd/ftd23zh6rnufk0shwhkmup8uuasx3v/2018_sicherheitshinweise_erfassen_rivermap.pdf ; rivermap.eu does not resolve (2026-11-29)
- rivermap.online [V]: https://rivermap.online/en/ ; https://rivermap.online/en/agb
- DKV [V]: https://canua.info/de/canua-app-features.html ; https://canua.info/de/kanu-app-faq.html ; https://canua.info/de/catalog ; https://www.canua.info/sitemap.xml ; https://efb.kanu-efb.de/befahrungsregeln/index ; https://www.kanu-efb.de/support/online-handbuch/fahrtenbuch/befahrungsregeln ; https://www.kanu.de/robots.txt
- DKV (search only; kanu.de disallows crawlers): https://www.kanu.de/Befahrungsregelungen-online-75852.html ; https://www.kanu-nrw.de/de/freizeitsport/gewaesserinformationen/befahrungsregelungen/ ; https://www.kanu-nrw.de/content/index.php/bezirke/bezirk-3-westfalen-west/gewaesser/gewaesserbaustellen-bezirk-3/1947-neue-datenbank-fuer-befahrungsregelungen-beim-dkv ; http://www.kanu-verlag.de/go/dkvgmbh/home/verlag/gewaesserfuehrer.xhtml ; https://www.kanu.de/SERVICE/Canua-App-52221.html ; https://www.kanu.de/canua-die-App-fuer-alle-Paddler-offiziell-gestartet-54385.html ; https://www.kanu-rheinland.de/efb-gewaesserdatenbank-und-canua-app/ ; https://www.dosb.de/aktuelles/news/detail/canua-die-app-fuer-alle-paddler-gestartet
- BKV [V]: https://www.kanu-bayern.de/uploads/downloads/1509289852-Kanurelevante-Gewaesser-in-Bayern-Liste.pdf ; https://www.kanu-bayern.de/robots.txt
- Books (search only): https://www.toros-outdoors.de/brands/dkv-verlag/ ; https://www.toros-outdoors.de/product/kajakparadies-nordalpen-matthias-breuel-wildwasserfuehrer/ ; https://www.sport-schroeer.de/online-shop/medien/buecher/dkv-flussfuehrer/11750/dkv-deutsches-flusswanderbuch ; https://www.amazon.de/Deutsches-Flusswanderbuch-Kanuf%C3%BChrer-Deutschland-DKV-Regionalf%C3%BChrer/dp/3937743278 ; https://4-paddlers.com/blog/2008/Neuer_Flussfuehrer_Nordalpen-1001445.html
- Regional sites [V]: https://kajaktour.de/fluesse.htm ; https://kanu-wildwasser.de/pegelstaende/ ; https://wassersportgruppe.de/links/ ; https://wiki.faltboot.org/wiki/index.php?title=Literatursammlung_-_Deutschland ; (not reachable) http://www.kanu-info-isar.de/ , http://river-info.de/ ; (search only) http://www.kajaktour.de/pegelwetter.htm ; https://ksc-neckarau.de/wildwasser/links.php ; https://lfc.at/fluesse.php?map= ; https://shinguz.ch/kanu/gewaesser
- OSM [V]: Overpass at https://maps.mail.ru/osm/tools/overpass/api/interpreter , one query, bbox 47.26,8.97,50.57,13.85 clipped to the Bayern polygon (Länder outlines from https://github.com/isellsoap/deutschlandGeoJSON , `2_bundeslaender/3_mittel.geo.json`), tags `whitewater`, `whitewater:section_grade`, `waterway=rapids`, `canoe`, OSM base 2026-11-29T18:45:45Z; (search only) https://wiki.openstreetmap.org/wiki/DE:WikiProject_Canoe_Maps ; https://wiki.openstreetmap.org/wiki/WikiProject_Whitewater_Maps
- Saxony (search only; 404 on 2026-11-29): https://publikationen.sachsen.de/bdb/artikel/10933/documents/11052
- Leads (search only): https://www.komoot.com/highlight/4430355 ; https://www.flussinfo.net/shop/wasserwanderkarten/wassersport-wanderkarte-deutschland-suedost/
- RiverApp [V]: https://www.riverapp.net/en/country/de ; https://www.riverapp.net/robots.txt

## Verification log (2026-11-29)

**Checked (about 35 facts in 25 table rows; about 65 HTTP requests to about 20 hosts, failed attempts and robots.txt
included; 1 Overpass query that completed, after resets on overpass-api.de and an area timeout on the mirror; 5 web
searches).** Rivermap: robots.txt,
reuse.php, rcd.php, the contributor agreement, the disclaimer, the region index, both public extracts (downloaded,
1.9 MB each), the API reference and an unauthenticated API call (401), the OSM-paths export (headers). DKV: kanu.de
robots.txt (all crawlers but Googlebot disallowed, so no kanu.de page was opened), canua.info features, FAQ, catalogue
and sitemap, the eFB Befahrungsregeln search and its help page. Others: BKV PDF, kajaktour.de, kanu-wildwasser.de,
wassersportgruppe.de, Faltboot wiki footer, rivermap.online home and terms, RiverApp Germany page, the Saxon
publication (404), OSM in Bayern.

**Counted (Rivermap CC BY-SA 4.0 extract of 2026-11-28, Länder by polygon):**

| Land | Sections | Rivers | WW II+ sections (lower bound ≥ II-) | III and up | IV and up |
|---|---|---|---|---|---|
| Bayern | 70 | 52 | 66 | 42 | 21 |
| Baden-Württemberg | 57 | 32 (33 names) | 53 | 42 | 25 |
| Sachsen | 13 | 12 | 13 | 7 | 1 |
| **Germany** | **140** | **96** (97 names) | **132** | **91** | **47** |

All 96 rivers have at least one WW II+ section. Plus 10 playspots and drops (not counted). 117 entries carry
`country = DE`; 34 AT-tagged sections lie in Bavaria. Czechia, for pooling: 64 sections on 53 rivers by `country`
tag, all WW II+ (2-3 AT- or SK-tagged border sections may also be Czech; not checked by polygon); no river name is
shared with Germany.

**Changed:** Rivermap counts, the "2-year-old index" claim, the Europe-wide total, the key requirement (the extract
needs none), the Saxon and Bavarian river lists, the contributor-notes access, rivermap.online's terms and nature,
RiverApp's count, the Faltboot wiki licence; added the BKV list, Rivermap OSM paths, OSM counts for Bayern, the
gate check in §1 and gotchas 11-12.

**Still unverified, and why:** every kanu.de page (robots.txt forbids crawlers); DKV database terms beyond the
copyright line, and whether it stores grades as fields (app-only, no public API); the DKV books and Kajakparadies
Nordalpen (retail pages only); kanu-info-isar.de and river-info.de (HTTP-only hosts, unreachable through the HTTPS
proxy); lfc.at; komoot terms; dam-release calendars (none found by search; operators are outside Bayern and were not
opened); the Rote Weißeritz closure (the Saxon document is gone); OSM density outside Bayern (one query was the
budget); Paddelpartner (not searched).

**Readiness: Blocker → Workable with gaps.** The licence gate passes without a key, and Germany meets the test-only
thresholds (96 rivers, all with put-in and take-out, at least 6 regions). It stays 4 rivers short of a Germany-only
country model (pool with Czechia, or add DKV data), and the legal-status flag still depends on axis 08 (Blocker for
leads).
