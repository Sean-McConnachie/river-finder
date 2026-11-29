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
| **BKV Pegel-Liste** (new 2026-11-29) | https://www.kanu-bayern.de/Umwelt/Gewaesser-Info/Pegel-Info/Pegel-Liste/ ; print version https://www.kanu-bayern.de/storage/download/Umwelt/Pegelliste_Bayern.pdf | "die für den Kanusport in Bayern relevanten Pegelwerte": 37 rivers plus the Ammersee, about 85 rows. In Rivermap: Ammer, Haßlach, Iller, Ilz, Isar, Itz, Königsseer Ache, Loisach, Weißer Main, Mangfall, Ostrach, Rißbach, Selbitz, Waldnaab (14). **Not in Rivermap (23):** Alz, Amper, Attel, Berchtesgadener Ache, Donau, Fichtelnaab, Fränkische Saale, Inn, Leitzach, Main, Regnitz, Rodach, Rott, Schwarzach (Naab), Schwarzer Regen, Sinn, Sächsische Saale, Vils (Naab), Weißach (Tegernsee: "Wildbad Kreuth - Wehr Oberach", not Rivermap's Allgäu Weißach), Wertach, Wilde Rodach, Wörnitz, Würm | Water, gauge, MinP (sport), MinP (gesetz), MaxP (sport), MaxP (gesetz), "Pegelbezugstrecke" (von - bis) and river km; e.g. Schwarzer Regen, gauge Sägmühle, "s.Befahrungsregeln", 72 cm sport minimum, legal minimum 62 cm (15.4.-15.6.) and 58 cm ("übrige Zeit"), stretch "Regen - Viechtach" | none | HTML table and PDF | BKV imprint: reuse in other publications "ohne ausdrückliche Zustimmung des Autors nicht gestattet"; robots.txt allows all. **Permission needed** for a derived file; usable now as leads and for flow windows by hand | Current page | [V 2026-11-29] |
| BKV Gewässermeldungen (new 2026-11-29) | https://www.kanu-bayern.de/Umwelt/Gewaesser-Info/Gewaessermeldungen/ | Hazard and access notes by paddlers and authorities: at least 42 dated notes 2013-2026 on 27 waters (Alz, Ammer, Amper, Donau, Fränkische Saale, Iller, Inn, Isar, Kössener Ache / Tiroler Ache, Lech, Leitzach, Main, Mangfall, Naab, Obere Argen, Paar, Rednitz, Regen, Regnitz, Rott, Salzach, Schwarzer Regen, Wiesent, lakes) | Date, water, kind (Befahrungshinweis, Flussbeschreibung, ...), river km, text | n/a | HTML | © BKV (imprint above) | Active (notes to 2026) | [V 2026-11-29] |
| kajaktour.de "Wildwasserflüsse in Europa" | https://kajaktour.de/fluesse.htm | Germany about 32 rivers in 9 groups: Bayerische Alpen 10 (Ammer, Breitach, Isar, Königsseer Ache, Leitzach, Loisach, Mangfall, Ostrach, Vils, Wertach), Bayerischer Wald (Regen), Schwarzwald 4, Südschwaben 3, Rheinland 10, Lüneburger Heide 2, Mittelhessen (Lahn), others; the rest Austria, Switzerland, France, Italy, Slovenia, Greece (total of about 244 not recounted) | River, grade | WW | HTML | Owner's copyright; grades "basieren im Wesentlichen auf Angaben der verschiedenen DKV-Flussführer" (a DKV-derived licence chain) | "Da diese Flussbeschreibungen nicht immer ganz aktuell sind" | [V 2026-11-29]. Overlap (second pass): of the 11 Bavarian rivers, 8 are in Rivermap; Leitzach and Wertach are not; "Regen" is ambiguous (Rivermap has only the Großer Regen). The MTV München canoe programme 2026 links it as "Flussdatenbank" [V 2026-11-29] |
| kanu-info-isar.de | http://www.kanu-info-isar.de/ | Isar and tributaries (Amper, Würm, ...) | Map symbols for put-in, take-out, gauge | WW / ZW | HTML | Owner's copyright | Unknown | V-s; not reachable: HTTP only (the HTTPS name does not match), and this session's proxy carries HTTPS only |
| Kanu-Wildwasser.de gauge links | https://kanu-wildwasser.de/pegelstaende/ | "Homepage des Ressort Kanu-Wildwasserrennsport" (the DKV whitewater-racing department); gauge links | Gauge links | n/a | HTML | Links only | Active (results to 2026) | [V 2026-11-29] (per-Land list not re-checked) |
| Wassersportgruppe Naturfreunde Lörrach "Flussinfos" | https://wassersportgruppe.de/links/ | Huningue course, Black Forest gauges (HVZ BW, Wiese at Zell), French Jura, Switzerland, Austria, Südtirol, Slovenia, "Befahrungsregeln (D)" | Links | WW | HTML | Owner's copyright | Active | [V 2026-11-29] |
| 4-paddlers.com / kajak.at river database (Linzer Faltboot Club) | https://4-paddlers.com/blog/2008/Neuer_Flussfuehrer_Nordalpen-1001445.html ; https://lfc.at/fluesse.php?map= | "Über 800 Flussbeschreibungen mit Karte, GPS Einstieg/Ausstieg, Pegel, Text, Routenplaner, Fotos und Video", mostly Austria (quote seen on the Lörrach page [V 2026-11-29]) | Points, gauges | WW | HTML | Owner's copyright | Uncertain | V-s (lfc.at not opened) |
| river-info.de "Ein Kanusport-Flußführer im Internet" | http://river-info.de/ | Unknown | Unknown | | HTML | Unknown | Unknown | V-s (exists); not reachable (TLS handshake fails; HTTP only), content UNVERIFIED |
| Faltboot-Wiki "Gewässerwiki" | https://wiki.faltboot.org/ | Folding-kayak community wiki with a water-body section and a literature list for Germany | River descriptions | ZW / WW | Wiki | **CC BY-NC-SA 3.0** (page footer licence link) [V 2026-11-29]; non-commercial and share-alike: keep out of any file that mixes in other licences | Active (edits to 2025) | [V 2026-11-29]. Bayern (second pass, MediaWiki API, `Kategorie:Gewässer in Bayern`): 43 pages, 20 rivers and 7 lakes plus historical trip reports (e.g. "Die Ammer - ein deutsches Wildwasser (Remmel 1934)"); whitewater-relevant rivers (Ammer, Isar, Kössener Ache, Inn, Lech, Salzach) are all touring-level pages or in Rivermap. No river that Rivermap lacks at WW II+ |
| OSM canoe and whitewater tags (DE WikiProject Canoe Maps) | https://wiki.openstreetmap.org/wiki/DE:WikiProject_Canoe_Maps ; Overpass | **Bayern (polygon), 2026-11-29:** 198 ways with `whitewater:section_grade` (grade 0: 106, 1: 62, "B": 3, 2 or more or a range reaching 2: 27); 36 ways with `whitewater=*` (28 `portage_way`, 8 put-in / egress); 0 relations; 326 nodes with `whitewater=*` (125 `put_in;egress`, 87 `put_in`, 86 `egress`, 12 `hazard`, 7 `rapid`, ...); 115 `waterway=rapids` (79 nodes, 36 ways); 693 ways or relations with `canoe=*` (386 yes, 148 no, 138 portage). The 27 grade-2+ ways lie on about 11 named natural rivers (Mangfall, Leitzach, Pegnitz, Waldnaab, Loisach, Ammer, Wiesent, Rednitz, Linker Regnitzarm, Tiroler Achen, Schwarzer Regen) and 3 canals (Augsburg Eiskanal, Illerkanal, Ländkanal). | `canoe=*`, `portage`, `whitewater=put_in/egress/portage_way/hazard`, `whitewater:section_grade` | 0-6 in practice (0 = flatwater) | Overpass (overpass-api.de reset the connection; the maps.mail.ru instance answered, OSM base 2026-11-29T18:45:45Z) | ODbL | Medium: mostly touring grades in Bayern | [V 2026-11-29] (Bayern counts); V-s (national mapping density). **Confirmed by a second query** (OSM base 2026-11-29T20:07:21Z): 198 graded ways (106 grade 0, 62 grade 1, 3 without a digit, 27 at 2 or more: 12 at 2, 12 at 3, one each at 4, 5, 6), 326 `whitewater=*` nodes, 79 rapids nodes, 36 rapids ways, all unchanged. Rivers with grade-2+ ways that Rivermap lacks: Leitzach (1-2), Pegnitz, Wiesent, Rednitz, Linker Regnitzarm, Schwarzer Regen; put-in or egress nodes on rivers Rivermap lacks are on touring rivers (Altmühl, Pegnitz, Wiesent, Main, Fränkische Saale, Regnitz, Regen, Wörnitz, Naab, ...); see the addendum |
| Flussinfo Wasserwanderkarten | https://www.flussinfo.net/shop/wasserwanderkarten/wassersport-wanderkarte-deutschland-suedost/ | Maps (e.g. Deutschland Südost: Altmühl, Naab, Regen) with gauges and minimum levels | | ZW | Print maps | All rights reserved | Current | V-s |
| RiverApp | https://www.riverapp.net/en/country/de ; river list https://www.riverapp.net/en/country/de/riverlist ; terms https://www.riverapp.net/en/terms_and_conditions ; disclaimer https://www.riverapp.net/en/disclaimer ; App Store https://apps.apple.com/de/app/id667012473 | Germany: "1,354 Water bodies", "3,040 Gauges" (corrected 2026-11-29: was 1,341 water bodies). (corrected 2026-11-29, second pass: the 1,354 are **water bodies with gauges**, not runs: the river list holds lakes and canals (Abtsdorfer See, Alpsee, Berlin-Spandauer-Schifffahrtskanal, ...), and each river page shows only gauges and a text about flows.) The "top rivers" are ranked by gauges (Inn 35, Rhein 59, Donau 52, Isar 18, Lech 13, Loisach 9, Iller 8, ...), not by runs. Whitewater sections are **app-only**: "Mehr als 4.000 erfasste Wildwasserabschnitte" app-wide [V 2026-11-29]; the sitemaps hold only river (21,690) and gauge (39,873) pages, no section pages. **The Bavarian section count could not be checked**, nor whether RiverApp holds sections that Rivermap lacks. 38 of Rivermap's 52 Bavarian rivers have a RiverApp water body by name (so a gauge) | App: sections with put-in and take-out, hazards and rapids with photos, "Schwierigkeit, Länge und durchschnittlichem Gefälle", conditions from the current level; web: gauges only | WW (app; scale not seen) | App (free; Premium 6.99 €/year, V-s) + web gauge pages; robots.txt "Allow: /"; no API or export found | **Terms (last updated April 11, 2024):** content users upload is licensed to RiverApp, and "This license allows others to remix, adapt, and build upon your content, even commercially, provided they give appropriate credit to you and indicate if changes were made, in accordance with the Creative Commons Attribution 4.0 International License (CC BY 4.0)". So community-added sections would be CC BY 4.0, but which sections are community-made and which imported is not shown. **Rivermap import confirmed for gauges:** a Rivermap staff-gauge station page reads "Quelle: RiverMap Visual Die Daten sind nicht validiert und werden von Rivermap unter (CC-BY-SA 4.0) veröffentlicht. Die Daten werden automatisch importiert" (https://www.riverapp.net/de/station/649acf3d42df6e427f1dc75a , Taurach, Austria). The App Store text no longer names Rivermap; an older store text quoted in search results named a "Kooperation und Synchronisation einzelner Kajakstrecken mit den Projekten rivermap.org und wikiriver.com" (V-s). Disclaimer: "Any recommended or indicated “runnable” water levels are supplied for general informational purposes only". Run by an individual in Munich (imprint) | Active (Google Play update 28.10.2026) | [V 2026-11-29] |
| Paddelpartner | | Named in the brief. No site or listing found: one web search returned nothing; paddelpartner.de, www.paddelpartner.de and paddelpartner.com gave a proxy 502 (CONNECT failed) [V 2026-11-29]. (corrected 2026-11-29: was "not searched") | | | | | | [V 2026-11-29] (not found) |
| Packraft river sheets (unattributed Shopify store) (new 2026-11-29) | e.g. https://cdn.shopify.com/s/files/1/0796/3823/3430/files/leitzach.pdf ; Ammer_1.pdf, loisach_1.pdf, Rissbach_1.pdf, koenigsee_ache.doc.pdf, oberste_Isar.pdf, Breitach.pdf (same folder) | Bavarian packraft runs: Leitzach "Stauden bis Wörnsmühl ca. 8km fahrbar ab 37cm Pegel Stauden", "Stufen (WW2-)", a "Katarakt (WW3-)"; Ammer Kammerl - Rottenbuch; Loisach; Rißbach; Königsseer Ache; oberste Isar; Breitach. Only the Leitzach is missing from Rivermap | Put-in, take-out, length, gauge minimum, grade | WW | PDF (2021) | No licence; owner's copyright. Leads only | 2021 | [V 2026-11-29] (Leitzach sheet); V-s (others) |
| outdooractive (and alpenvereinaktiv) paddling routes (new 2026-11-29) | https://www.outdooractive.com/en/canoe-trips/bayern/canoe-trips-in-bavaria/1463307/ ; https://www.outdooractive.com/en/kayak-trips/bayern/kayak-trips-in-bavaria/1411195/ ; terms https://www.outdooractive.com/de/terms-and-conditions.html ; robots https://www.outdooractive.com/robots.txt | Bavarian top-10 lists: touring routes plus operator routes ("Rafting route on the upper Iller", "lower Breitach", "Whitewater classic Ostrach", "Kayak enjoyment Leitzach", Vils, "Ammerkongo", a packraft trail with the Griesenschlucht); Wiesent "Franconian whitewater"; total Bavarian count not shown | Route line, length, time, difficulty easy/moderate/difficult (not a WW grade) | none (platform difficulty) | HTML; GPX per route (some Premium) | § 8: "Nutzer dürfen die Inhalte zu privaten Zwecken nutzen und herunterladen"; "Alle weiteren Nutzungen (Beispiel: Vervielfältigung zu gewerblichen Zwecken, Archivierung, Überlassung an Dritte, Verarbeitung durch Dritte ...) ... sind nur mit schriftlicher Zustimmung der Anbieterin erlaubt." robots.txt: "Content-Signal: ai-train=no, search=yes, ai-input=yes" and `Disallow: */download.tour.gpx*`. **Not usable for labels without permission**; leads by hand | Active | [V 2026-11-29] |
| Wikiloc kayak/canoe and rafting trails (new 2026-11-29) | https://www.wikiloc.com/trails/kayaking-canoeing/germany/bavaria | About 162 kayak/canoe trails in Bavaria (search snippet), mostly touring (Vils, Naab, Pegnitz, Iller, Regen, Isar Sylvenstein - Bad Tölz, Loisach, Lech) | GPS track, user difficulty | none | HTML; GPX after registration (UNVERIFIED) | Terms not read: www.wikiloc.com returned 403 to direct requests (robots.txt too) | Active | V-s |
| Rafting operators (via CheckYeti and outdooractive) (new 2026-11-29) | https://www.checkyeti.com/blog/?p=1021 (2018, updated 2019) ; operator routes on outdooractive (above) | Allgäu: Iller and Breitach (Blaichach, Oberstdorf, Immenstadt, Sonthofen); Isar (München, Bad Tölz, Lenggries); Berchtesgadener Land: "Berchtesgadener Ache, der Königsseer Ache und der Saalach"; Garmisch-Partenkirchen (Loisach, V-s); Kiefersfelden: Inn "Wildwasser-Ritt an der Grenze zu Tirol". Not in Rivermap: Berchtesgadener Ache, Saalach (Bavarian part), Inn, Leitzach (MAP-Erlebnis) | Put-in towns; raft grades not given | Rafting class (low confidence) | HTML | Commercial pages; leads only. CheckYeti robots.txt allows all | 2018-2026 | [V 2026-11-29] |
| Club programmes (e.g. MTV München Kanu-Wildwasser 2026) (new 2026-11-29) | https://www.mtv-muenchen.de/files/Abteilungen/Kanu/MTV%20Fahrtenprogramm%202026.pdf | 24-page trip programme: Bavarian waters only Iller and Breitach (I-III), Obere Isar (II-III), Isar (I), Isarkanal and Floßlände (training); the rest is Austria, Switzerland, Slovenia, France (Saalach at Lofer, Lech, Inn, Ötztaler Ache, Salza, Soča, ...). Links RiverApp ("App für Wasserstände") and kajaktour.de ("Flussdatenbank") | Water, grade range per trip | WW | PDF | Club copyright; leads only | 2026 | [V 2026-11-29] |

## 3. Lead sources for new rivers

| Source | URL | What it gives | Constraint | Evidence |
|---|---|---|---|---|
| Rivermap contributor notes | https://rivermap.org/hinweise.php ; RSS https://rivermap.org/hinweiserss.php | Recent notes per section | CC BY 4.0: "Rivermap Contributor Notes is a collection by Rivermap, incorporating additional works from: RiverApp, used under CC BY 4.0 ... licensed under a CC BY 4.0 license" (corrected 2026-11-29: was "via the Rivermap API"; the notes are public on the site, the API needs a key) | [V 2026-11-29] |
| Rivermap OSM Paths | https://api.rivermap.org/v3/sections/paths/export | Section lines as paths along OSM waterways (8.1 MB JSON; served without a key) | ODbL ("The Rivermap OSM Paths are made available for reuse under the Open Database License") | [V 2026-11-29] (new; licence and size; content not downloaded) |
| OSM `whitewater=*`, `waterway=rapids`, `canoe=*` not on a guide river | Overpass | Mapped sections and rapids. In Bayern, grade-2+ ways on rivers that Rivermap does not list: Leitzach, Pegnitz, Wiesent, Rednitz, Schwarzer Regen (main stem), Linker Regnitzarm; most are touring rivers with one graded spot (Pegnitz ways graded 4, 5 and 6 are single short ways, probably weirs or drops) | ODbL; paddler-mapped, so never a model feature | [V 2026-11-29] |
| BKV list of canoe-relevant waters | see §2 | 53 Bavarian waters, 2009; rivers on it but not in Rivermap are leads only at touring level | BKV copyright; names only | [V 2026-11-29] |
| komoot highlights and tours | e.g. https://www.komoot.com/highlight/4430355 (Zschopau "Wildwater Canoe Course") | User-marked paddling spots | Terms [V 2026-11-29, https://www.komoot.com/terms-of-service]: "The user is explicitly prohibited to export, distribute or publish tours in other ways than with the offered export function", and "the user may not use content and features in any other way except those described". (corrected 2026-11-29: was "terms forbid scraping (UNVERIFIED)": no scraping clause was found; the export and use clauses above have the same effect.) No paddling sport type seen; manual leads only | [V 2026-11-29] (terms); V-s (highlights) |
| GPS-tour.info paddling tracks | https://www.gps-tour.info/ | GPS tracks | Manual only | V-s (site exists) |
| YouTube ("Erstbefahrung", "Wildwasser <river>", "Hochwasser Paddeln") | e.g. https://www.youtube.com/watch?v=NL64LMM24H0 (Wolfsteiner Ohe, Buchberger Leite, about 115 cm), https://www.youtube.com/watch?v=Csv_TLdGmrM (Wolfsteiner Ohe 14 m³/s), https://www.youtube.com/watch?v=e79ZBbzBoWQ (Großer Regen, Bayerisch Eisenstein - Zwiesel), https://www.youtube.com/watch?v=f_geVWIDyCw (Obere Isar II-III) | Proof of descents, flood runs; one search found only rivers already in Rivermap | Manual only; leads | V-s (2026-11-29) |
| Club and race pages (Wildwasser-Rennsport, slalom venues) | https://kanu-wildwasser.de/ | Runnable at race flows; dam-release events | Copyright | [V 2026-11-29] (the DKV racing site exists); content UNVERIFIED |
| Dam operators' release notices (e.g. Harz reservoirs, Rur, Wupper) | | Release runs | Facts | UNVERIFIED (one search found no 2026 release calendar; operator sites not opened; outside Bayern). Bayern (second pass): one more search found no paddling release calendar; see the addendum for regulated stretches |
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
| 4 | Licence chains: kajaktour.de bases grades on DKV guides [V 2026-11-29]; RiverApp imports Rivermap (confirmed for gauges, "RiverMap Visual ... CC-BY-SA 4.0" [V 2026-11-29]; for sections only an older store text, V-s), and Rivermap's contributor notes include RiverApp notes under CC BY 4.0. | Use the original source; from RiverApp take only sections it flags as its own. |
| 5 | Legally closed rivers (e.g. the Rote Weißeritz all year, V-s) look like unlisted leads. | Join the Befahrungsregelungen before ranking; display policy from the owner. |
| 6 | Weirs on most rivers. | Hazard flag, not a negative label; check the weir is not a run's crux. |
| 7 | Mostly flatwater guides (ZW, WW I); OSM grades in Bayern are 85 % grade 0-1 [V 2026-11-29]. | Filter by grade (owner's threshold); do not read OSM grades as section grades. |
| 8 | Dam-release and race-venue runs; regulated sections such as the Isar below the Sylvenstein reservoir ("Isarburg (Sylvensteinspeicher - Arzbach)") are in Rivermap [V 2026-11-29]. | `dam_release` / regulated tag from the dams axis; exclude artificial courses. |
| 9 | Big alpine-foreland rivers (Isar, Lech) are below NZ's 10 m/km name-rule threshold. | Avoid name-only placement. |
| 10 | (corrected 2026-11-29: was "Rivermap index counts are about two years old; coverage of the Harz, Sauerland and Saxony was not seen".) The index is regenerated daily; the Harz, Sauerland and Eifel have no sections; Saxony has 13. | Count from the extract, as done here. |
| 11 | Rivermap's `country` follows the guide region: 34 sections in Bavaria are tagged `AT`, and 13 German sections cross the national border. [V 2026-11-29] (new) | Assign country and Land by polygon, keep a `crosses_border` flag, and include AT-tagged sections whose put-in or take-out is in Germany. |
| 12 | robots.txt: kanu.de allows only Googlebot; rivermap.org disallows `/data`, `/map_data/` and `/paths/`. [V 2026-11-29] (new) | Use the `/public/` extracts and the documented API; do not crawl kanu.de. |
| 13 | RiverApp's "1,354 water bodies" for Germany count gauged water bodies (lakes and canals included), not whitewater runs; its sections exist only in the app. [V 2026-11-29] (new) | Do not count RiverApp water bodies as rivers or runs. |
| 14 | Same name, different river: the BKV Pegel-Liste's Weißach is the Tegernsee Weißach (Wildbad Kreuth), Rivermap's is the Allgäu Weißach (Oberstaufen); Vils (Allgäu) vs Vils (Naab); Saussbach twice in Rivermap. [V 2026-11-29] (new) | Join by location or stretch, never by name alone. |
| 15 | Protected areas under Rivermap sections: 4 Bavarian sections reach a national park (total boating ban, axis 08) and 22 touch an NSG; the NSG Obere Ilz ordinance allows canoes only 1 July - 30 April at listed put-ins. [V 2026-11-29] (new) | Access flag per section from the NP and NSG polygons plus the ordinance text; never a negative label. |
| 16 | Outdooractive signals `ai-train=no` in robots.txt and limits use to private purposes; komoot forbids export other than its own function. [V 2026-11-29] (new) | Manual leads only; no labels or GPX harvesting. |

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
| 8 | The four Rivermap sections that reach a national park (Reschbach Oberer, Große Ohe Steinklamm, Großer Regen Eisenbahnerschwall, Ramsauer Ache Zauberwald): keep as test labels (terrain does not change) but hide from the public map? (new 2026-11-29) |
| 9 | Bayern stays test-only (about 61 rivers): pool with Baden-Württemberg and Sachsen (96 German rivers), with Austria, or ask the DKV/BKV for the touring-and-whitewater rivers to reach 100? (new 2026-11-29) |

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
- Second pass, 2026-11-29 [V]: RiverApp https://www.riverapp.net/en/country/de/riverlist , https://www.riverapp.net/en/river/51b60958e4b082f2a473704c (Loisach) , https://www.riverapp.net/en/station/51b60957e4b082f2a473700e , https://www.riverapp.net/de/station/649acf3d42df6e427f1dc75a , https://www.riverapp.net/en/map , https://www.riverapp.net/sitemap.xml (+ the en rivers and gauges sitemaps) , https://www.riverapp.net/en/terms_and_conditions , https://www.riverapp.net/en/disclaimer , https://www.riverapp.net/en/imprint , https://apps.apple.com/de/app/id667012473 , https://play.google.com/store/apps/details?id=de.android.riverapp ; Rivermap extract again (header date 2026-11-28) for the overlap lists ; canua https://www.canua.info/robots.txt , https://www.canua.info/sitemap.xml ; BKV https://www.kanu-bayern.de/robots.txt , https://www.kanu-bayern.de/Umwelt/Gewaesser-Info/ , .../Pegel-Info/Pegel-Liste/ , .../Gewaessermeldungen/ , https://www.kanu-bayern.de/Impressum/ ; DNB SRU catalogue https://services.dnb.de/sru/dnb (records 1220517569, 1247376346, 1096781824, 1096783509, 102167351X, 1029159378) and tables of contents https://d-nb.info/1220517569/04 , https://d-nb.info/1247376346/04 ; tables of contents https://digitale-objekte.hbz-nrw.de/storage2/2021/08/26/file_7/9062040.pdf , https://www.lehmanns.ch/media/137978/1 , https://www.lehmanns.ch/media/1654630/1 , https://www.lehmanns.ch/media/221701/1 ; Faltboot-Wiki API (`Kategorie:Gewässer in Bayern`, `Literatursammlung - Deutschland`) ; OSM Overpass (maps.mail.ru, one query, base 2026-11-29T20:07:21Z; overpass-api.de reset again) ; LfU protected areas https://www.lfu.bayern.de/gdi/dls/schutzgebiete.xml , `nlp_epsg4258_shp.zip` (0.3 MB), `nsg_epsg4258_shp.zip` (2.6 MB) ; NSG Obere Ilz ordinance https://www.regierung.niederbayern.bayern.de/mam/service/umwelt_naturschutz/naturschutzgebiete/nsg071verordnung.pdf ; komoot https://www.komoot.com/robots.txt , https://www.komoot.com/terms-of-service ; outdooractive https://www.outdooractive.com/robots.txt , https://www.outdooractive.com/de/terms-and-conditions.html and the two Bavarian lists ; CheckYeti https://www.checkyeti.com/robots.txt , https://www.checkyeti.com/blog/?p=1021 ; MTV München programme (URL in §2) ; packraft sheet https://cdn.shopify.com/s/files/1/0796/3823/3430/files/leitzach.pdf ; a paddling-tools working document https://docs.google.com/document/d/1PeCXlUWYZ6eUEwQYBfwu-Zg8ThVCUKA9TOgtFPySlo4/ (RiverApp and Rivermap discussed sharing data and "switching to creative-commons type licenses"; undated, marked as no longer in use).
- Second pass (search only, V-s): https://blackwells.co.uk/bookshop/product/White-Water-Europe-Bk-1-North-Alps-by-Pete-Bandtock-Peter-Knowles/9780951941317 ; https://www.galaxus.ch/en/s18/product/wildwasser-mit-kindern-german-stefanie-bank-2024-guidebooks-47732236 ; https://www.galaxus.ch/en/s18/product/dkv-gewaesserfuehrer-fuer-nord-bayern-german-bavarian-canoe-association-german-canoe-association-202-49884554 ; https://www.wikiloc.com/trails/kayaking-canoeing/germany/bavaria (403 to direct requests) ; https://www.bayerischer-wald.de/attraktion/bootswandern-von-viechtach-flussabwaerts-ba9c9cf099 ; YouTube URLs in §3 ; not reachable: paddelpartner.de, paddelpartner.com (proxy 502), https://paddlerezine.com/quick-guide-to-the-rivers-of-the-german-austria-border/ (406)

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

## Verification addendum: other German sources (2026-11-29)

**Scope:** Bayern only (the owner's pilot area). **Method:** about 80 HTTP requests to about 25 hosts (robots.txt read
first on each), 1 Overpass query (overpass-api.de reset the connection again; the maps.mail.ru instance answered),
about 22 web searches. No login, no key, no app use, no contact, no download over 5 MB. The Rivermap extract
(header date 2026-11-28) was downloaded again to build the overlap lists; Land by polygon as before. One request
(a canua.info region page) was refused by this session's permission check and not retried; the WebFetch tool cannot
reach canua.info or riverapp.net (curl can).

### A. Per-source verdicts for Bayern

Terms columns: (a) training labels, (b) a public map with a link, (c) publishing a derived label file.

| Source | Bavarian coverage | Key fields | Access | (a) / (b) / (c) | Activity | Bavarian rivers it has that Rivermap lacks (WW II+ unless noted) |
|---|---|---|---|---|---|---|
| Rivermap (baseline) | 70 sections on 52 rivers; 66 sections WW II+ (lower bound ≥ II-); every river has a WW II+ section | Put-in and take-out (100 %), grade and spot grade, gauge calibration | Public JSON, no key | yes / yes / yes (CC BY-SA 4.0, separate credited file) | Extract 2026-11-28 | (baseline) |
| RiverApp | Web: gauges only (1,354 gauged German water bodies, 3,040 gauges). App: "4.000+" sections app-wide; **Bavarian count not checkable** | App: put-in, take-out, hazards, difficulty, length, gradient, level-based conditions | App only; no API or export | ask / ask / ask (community content is CC BY 4.0 by the terms, imports are CC BY-SA 4.0, no per-section source shown) | Active (app update 28.10.2026) | **Cannot be listed** from public pages |
| DKV central database / canua | > 5,000 waters in Germany; Bavarian share not seen | Put-ins, take-outs, weirs, hazards, rules, river km | App; no API | permission / permission / permission | Active | Not checkable; probably the touring rivers in §D plus the BKV whitewater rivers (UNVERIFIED) |
| DKV Gewässerführer Süd-Bayern (2021) and Nord-Bayern (2024) | All Bavarian basins; Nord-Bayern "170 paddelbare Gewässer" (V-s) | River-km logs, WW chapters | Print | permission only (all rights reserved) | Current editions | Not checkable (river lists not in the tables of contents) |
| BKV Pegel-Liste | 37 rivers + Ammersee | Stretch (von - bis, river km), gauge, sport and legal min/max | HTML, PDF | permission / link only / permission | Current | 23 rivers (list in §2); at WW II+ probably Leitzach, Wertach, Berchtesgadener Ache, Weißach (Tegernsee), Wilde Rodach, Schwarzer Regen; the rest are touring |
| BKV Gewässermeldungen | 27 waters, at least 42 notes 2013-2026 | Hazard, river km, date | HTML | permission | Active | Touring waters only (Paar, Naab, Rott, Lech, Salzach, ...) |
| BKV list 2009 | 53 waters | Names | PDF | leads | 2009 | (first pass) |
| *Kajakparadies Nordalpen* | Regions 3, 5, 6, 7, 8 overlap Bayern | Sections | Print | permission only | Current | Not checkable (no river list) |
| *Wildwasser mit Kindern* (2024) | 19 runs in the Allgäu, Oberbayern/Karwendel and Lofer chapters, several in Austria | Sections | Print | permission only | 2024 | Wertach, Berchtesgadener Ache; Alz (WW I-II); Saalach (Bavarian share unchecked) |
| *White Water North Alps* (Rivers Publishing) | Germany included; list not seen | Sections | Print, out of print | permission only | 2004 | Not checkable |
| Touring guides (Bruckmann 2013, Kanu Kompass 2022, DKV 50 Touren 2025) | 20-50 tours each | Stages | Print | permission only | 2013-2025 | Touring rivers only (WW I-II) |
| kajaktour.de | 11 Bavarian rivers | River, grade | HTML | permission (owner; DKV-derived grades) | Partly dated | Leitzach, Wertach |
| Faltboot-Wiki | 20 rivers, 7 lakes | Descriptions | Wiki | NC-SA: no for a mixed file | Active | None at WW II+ |
| Packraft sheets (Shopify) | 7 Bavarian runs | Put-in, take-out, gauge minimum, grade | PDF | permission (no licence) | 2021 | Leitzach |
| outdooractive | Top-10 lists; total not shown | Line, platform difficulty | HTML, GPX | private use only; `ai-train=no` | Active | Leitzach; Wiesent (WW I-II) |
| komoot | No paddling sport type seen | Highlights | App, web | export only via komoot | Active | None found |
| Wikiloc | About 162 kayak/canoe trails (V-s) | Tracks | Web (403 here) | not read | Active | Touring rivers only (V-s) |
| Rafting operators | Allgäu, Isar, Berchtesgadener Land, Garmisch, Kiefersfelden | Put-in towns | Web | leads | Active | Berchtesgadener Ache, Saalach (Bavarian part), Inn at Kiefersfelden, Leitzach |
| Clubs (MTV München 2026) | Iller, Breitach, Obere Isar, Isar Floßlände | Trip grade | PDF | leads | 2026 | None |
| Paddelpartner | Not found | | | | | |
| YouTube | Wolfsteiner Ohe, Großer Regen, Obere Isar | Video, level | Web | leads | | None |
| OSM | 198 graded ways, 27 at grade 2+ (confirmed); 326 `whitewater=*` nodes | Grade per way, put-in/egress, hazards | Overpass | ODbL (open), but paddler-mapped and touring-level | Live | Leitzach (1-2), Schwarzer Regen (2), Wiesent (2); spot or artificial: Pegnitz, Rednitz, Linker Regnitzarm, canals |

### B. RiverApp in detail

- **What the public pages show [V 2026-11-29]:** a country page, a river list linking 1,354 water bodies (1,352
  distinct names), river pages with gauges and a text on flows and temperatures, station pages with the gauge
  operator. The sitemaps list 21,690 river and 39,873 station pages and nothing else. The map page loads gauge tiles from
  `gaugemaptiles.riverapp.net` (not probed). No section, grade, put-in or take-out appears on the website.
- **Where its data come from:** gauges from "über 100 offiziellen und öffentlichen hydrometrischen Quellen", among
  them "HDN Bayern" and PEGELONLINE (App Store text [V 2026-11-29]), and Rivermap staff gauges ("Quelle: RiverMap
  Visual ... unter (CC-BY-SA 4.0) veröffentlicht. Die Daten werden automatisch importiert"). Sections: "Hinzufügen und
  Bearbeiten von Wildwasserabschnitten durch die Community"; an older store text quoted by a search engine named a
  "Kooperation und Synchronisation einzelner Kajakstrecken" with rivermap.org and wikiriver.com (V-s). The current
  store text does not name Rivermap. Rivermap's contributor notes contain RiverApp notes under CC BY 4.0 (first pass).
- **Independent sections or gauge levels?** App-wide it claims more than 4,000 sections against Rivermap's 2,133, so
  it likely holds sections of its own somewhere; whether any are Bavarian is unknown. For gauges, RiverApp adds
  nothing a label file needs: it relays HND Bayern and Rivermap data. It does show level-based conditions per section
  in the app (the ranges' source is not stated).
- **Terms:** user content licence quoted in §2 (CC BY 4.0); no clause forbids reuse of RiverApp's own data, and none
  grants it; no API. **Verdict:** not usable without the app or an export. Ask the owner (§H) only after the DKV.

### C. OSM tags in Bayern against Rivermap [V 2026-11-29]

Counts confirmed (same numbers as the first pass, a newer OSM base). Grade-2+ ways: Ammer (2), Loisach (3), Mangfall
(1-3, five ways), Tiroler Achen (2), Waldnaab (3, two ways), all in Rivermap; Leitzach (1-2, two ways), Schwarzer
Regen (2), Wiesent (2), Pegnitz (2, 2, 3, 4, 5, 6), Rednitz (3), Linker Regnitzarm (3), not in Rivermap; canals:
Eiskanal (3), Illerkanal (2), Ländkanal (2); 2 unnamed river ways (2). Nodes snapped to the nearest named waterway
within about 60 m: Rivermap rivers with OSM points: Loisach, Isar, Ammer, Iller, Mangfall, Waldnaab,
Tiroler Achen. **Rivers with OSM put-ins, egresses, hazards or rapids but no Rivermap section:** Altmühl
(57 points), Pegnitz (39), Wiesent (31), Main (22), Fränkische Saale (19), Inn (18 rapids), Regnitz (15), Schwarzer
Regen (14), Regen main stem (11), Wörnitz (9), Wertach (5, rapids and an egress), Donau, Günz, Linker Regnitzarm,
Naab, Saale, Rednitz, Würm, Amper, Hammerbach, Singold, Leitzach, Kieferbach, Saalach (1 egress), Lech, Salzach,
Rott, Rottach (1 rapid each). All but Leitzach, Schwarzer Regen, Wiesent, Wertach and Saalach are touring rivers.

### D. Rivers that other sources add to Rivermap's 52 (Bayern)

| Tier | River | Sources (this pass) | Grade seen | Note |
|---|---|---|---|---|
| B: WW II seen | Leitzach | packraft sheet ("WW2-", a "WW3-" cataract), OSM 1-2, BKV Pegel-Liste (3 stretches), kajaktour.de, outdooractive (MAP-Erlebnis) | II (III- spot) | The best-supported addition |
| B | Schwarzer Regen | OSM 2, BKV gauge rule, Kanu Kompass Bayern | II (OSM) | Mostly WW I-II touring ("Bayerisch Kanada"); commercial and guided ban below Viechtach (V-s) |
| B | Wiesent | OSM 2, Bruckmann ("Fränkisch wildes Wasser"), outdooractive | II (OSM) | Mostly WW I; rental and time rules (axis 08) |
| C: whitewater, grade not seen | Wertach | kajaktour.de, *Wildwasser mit Kindern*, BKV (Haslach - Marktoberdorf), OSM rapids | — | Below a power station (gauge "Haslach-Werksabfluß") |
| C | Berchtesgadener Ache | *Wildwasser mit Kindern*, BKV (Berchtesgaden - Marktschellenberg, 80 cm), rafting | — | |
| C | Saalach (Bavarian part) | rafting at Schneizlreuth, *Wildwasser mit Kindern* ("Untere Saalach"), OSM egress | — | Border river; most paddled sections are at Lofer (Austria) |
| C | Weißach (Tegernsee) | BKV (Wildbad Kreuth - Wehr Oberach, 175 cm) | — | Not Rivermap's Allgäu Weißach |
| C | Wilde Rodach | BKV (two stretches, sport min/max 130-230 cm) | — | Frankenwald |
| C | Inn at Kiefersfelden | rafting ("Wildwasser-Ritt an der Grenze zu Tirol"), OSM rapids | — | Border; the Bavarian Inn is otherwise touring |
| Lead only | Trettach, Partnach, Rottach (Tegernsee), Weißer Regen, Kleiner Regen | none this pass (background; Rottach: one OSM rapid) | — | UNVERIFIED |
| Touring (not WW II+) | Alz, Altmühl, Amper, Attel, Donau, Fichtelnaab, Fränkische Saale, Haidenaab, Lech (Bavarian part), Main, Naab, Paar, Pegnitz, Rednitz, Regen (main stem), Regnitz, Rodach, Rott, Salzach, Schwarzach (Naab), Sinn, Sächsische Saale, Traun, Vils (Naab), Wörnitz, Würm | BKV, touring guides, OSM, Faltboot-Wiki, Wikiloc | WW I or ZW | Out of scope at WW II+ |

Extra **sections** on rivers Rivermap already has (leads for new labels): Iller Oberstdorf - Sonthofen and Bihlerdorf -
Kempten (BKV; *Wildwasser mit Kindern* "Obere Iller", "Mittlere Iller"; Rivermap has only Marinebrücke - Immenstadt);
Isar Sylvenstein - Lenggries (BKV 250 cm) and *Wildwasser mit Kindern* "Mittlere / Untere Isar"; Ammer Ettaler Mühle -
Kammerl (BKV); Ostrach Hinterstein - Sonthofen (BKV; Rivermap has two shorter sections); Loisach Ehrwald -
Staatsgrenze (BKV 130 cm; packraft sheet "WW2-4" in places).

### E. Release-based runs and closures (cross-check with axis 08)

- **Releases:** no scheduled release for paddlers was found in Bayern (two searches). Regulated stretches with a
  named control: Isar below the Sylvenstein dam (Rivermap "Isarburg"; BKV: Sylvenstein gauge ≥ 250 cm for the
  stretch to Lenggries), Wertach below Haslach power station, Schwarzach (Naab) below the Eixendorfer See (Eixendorf
  gauge), Ilz at the Schrottenbaummühle reservoir. Artificial: Augsburg Eiskanal, Isar Floßlände (München). The Rivermap name
  "Eisenbahnerschwall" (Großer Regen) was not explained by any source; do not read it as a release.
- **National parks (total boating ban, § 9 Abs. 4 Nr. 1 of both ordinances, axis 08)**, from the LfU polygons
  (CC BY 4.0) and Rivermap's straight put-in - take-out line [V 2026-11-29]: Reschbach "Oberer" (put-in inside NP
  Bayerischer Wald, 29 % of the line inside), Große Ohe "Steinklamm" (put-in inside), Großer Regen
  "Eisenbahnerschwall" (38 % of the line inside, both ends outside: check along the river line), Ramsauer Ache
  "Zauberwald" (put-in on the NP Berchtesgaden boundary, 14 % inside). Rivermap lists all four with no flag.
- **NSG Obere Ilz** [V 2026-11-29, ordinance "Ausgabe 09/2005"]: Rivermap's Ilz "Diessensteiner Leite" has both ends
  inside. § 4 bans "mit Wasserfahrzeugen zu fahren", but § 5 Nr. 17 c) allows "das Befahren der Ilz mit Booten ohne
  eigene Triebkraft ... vom 01. Juli bis 30. April und nur mit Ruder-, Kanu- und Kanadierbooten", with put-ins and
  take-outs only at listed places (Ettl-Mühle bridge, Furth - Furthsäge, Oh-Mühle, below Ellersdorf, Schneidermühl,
  Schrottenbaummühle) and organised events only with a permit. So the Ilz is a **seasonal closure (1 May - 30 June)**,
  not a total ban. Axis 08 quotes only the § 4 ban; its row should be corrected there (not edited here).
- **Other rules on Rivermap sections:** Ammer "Untere" (closed 16.10. - 30.04., ≥ 6 m³/s at Peißenberg; the BKV list
  agrees: "Peißenberg 6 m³"); Isar "Isarburg" (IsarVO: open 1 June - 15 October); Kössener Ache "Entenlochklamm"
  (put-ins moved for a Tyrolean spawning-protection zone, BKV note of 2018, Austria). 22 Bavarian Rivermap sections
  touch one of 13 NSG (Karwendel und Karwendelvorgebirge 7, Allgäuer Hochalpen 3, Ammergebirge 2, Eistobel 2,
  Ammerschlucht (two NSG) 1, Geigelstein, Obere Ilz, Mitternacher Ohe, Durchbruchstal der Tiroler Achen,
  Saußbachleite, Waldnaabtal, Höllental 1 each). NSG status alone is not a ban (axis 08); each ordinance needs
  reading.
- **Closed waters that guides still list:** none of the opened sources lists a river under a total ban except the
  four Rivermap NP sections above. The touring guides and the BKV lists include rivers with seasonal, gauge or
  commercial rules (Ammer, Isar, Wiesent, Pegnitz in Nürnberg, Schwarzer Regen) and print the rules.

### F. Combined estimate for Bayern (WW II and up)

| Tier | Rivers | Licence fit | Count |
|---|---|---|---|
| A | Rivermap | open (CC BY-SA 4.0) | 52 |
| B | Leitzach, Schwarzer Regen, Wiesent | OSM grade (open, lead quality) plus permission-only sources | 3 |
| C | Wertach, Berchtesgadener Ache, Saalach (Bavarian part), Weißach (Tegernsee), Wilde Rodach, Inn (Kiefersfelden) | permission-only | 6 |
| **Total** | | | **about 61** (55-61: Schwarzer Regen and Wiesent are mostly WW I; Saalach and Inn are border stretches) |
| Leads | Trettach, Partnach, Rottach, Weißer Regen, Kleiner Regen | UNVERIFIED | up to 5 more |

- **Covered only by permission-only sources:** about 6 rivers (tier C); 7 if OSM's "1-2" on the Leitzach is not
  accepted as WW II. The DKV volumes were not seen; they cover far more waters (Nord-Bayern alone about 170) but
  mostly touring ones, so a DKV agreement would add few WW II+ rivers (estimate UNVERIFIED).
- **≥ 40 test rivers:** **yes**, from Rivermap alone (52 rivers, all with put-in and take-out; 4 regions with ≥ 5).
- **≥ 100 training rivers:** **no**. 48 short with Rivermap; about 39 short with every source; about 34 short even with
  every unverified lead. Bayern reaches 100 only by pooling (Baden-Württemberg and Sachsen: 96 German rivers in
  Rivermap; Tirol and Salzburg next door) or by counting WW I touring rivers.

### G. Rating

**Unchanged: Workable with gaps** (Bayern as a test-only pilot). The licence gate passes with Rivermap alone; the
other German sources are permission-only or lead-quality and add about 9 rivers. A Bayern-only country model is not
possible. New gaps: an access flag for the 4 national-park sections and the seasonal Ilz, Ammer and Isar rules.

### H. Permission requests for the owner (priority order; main 03 §3.6 template)

1. **DKV and BKV together:** WW II+ sections in Bayern from the DKV central database (put-in, take-out, grade, river
   km, hazards, gauge and range), the Befahrungsregelungen for Bayern as an access layer, and reuse of the BKV
   Pegel-Liste (stretches and levels). Uses (a), (b) and (c); offer the placement audit and leads back.
2. **RiverApp:** an export of Bavarian sections with a source flag per section (own or community vs Rivermap
   import), and confirmation that community sections are CC BY 4.0 as the terms say.
3. **DKV-Verlag / author of *Kajakparadies Nordalpen*:** the list of Bavarian-Alps sections (river, put-in, take-out,
   grade); low priority, as most will be in Rivermap.
4. Optional, not a permission: a Rivermap API key for lengths and POIs.

### I. Not checked, and why

canua.info region pages (one request refused by this session's permission check, not retried); kanu.de (robots.txt);
RiverApp's app content (app-only; no app use or login); the river lists of the DKV volumes, *Kajakparadies
Nordalpen* and *White Water North Alps* (books not seen); Wikiloc (403); paddlerezine.com (406); Paddelpartner (no
site found); grades of the tier C rivers; the NSG ordinances other than the Obere Ilz; how the national-park
sections run along the actual river line.
