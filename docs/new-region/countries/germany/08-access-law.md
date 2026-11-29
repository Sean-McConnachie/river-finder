# 08 Access, land and paddling law: Germany

Axis 08 of the new-region playbook, Germany file. Main axis report: [`../../08-access-law.md`](../../08-access-law.md).
New Zealand reference: [`../new-zealand/08-access-law.md`](../new-zealand/08-access-law.md).

- Researched: 2026-11-29; verification pass (Bayern first) the same day, see the log at the end. **Not legal
  advice.** This is a research summary for a software project. It is not a legal opinion, and paddling rules in
  Germany change often (some go to court). Always check the current rule with the responsible authority
  (Landratsamt or Kreisverwaltung, Regierung, Nationalpark- or Naturschutzverwaltung).
- Marks: **[V 2026-11-29]** = primary text read in the verification pass (official law portal, authority PDF, court
  decision, data portal); **V** = primary text checked in the first pass; **S** = search-result extract of an
  official or secondary page (page not opened); **U** = **UNVERIFIED** (background knowledge only). The first pass
  read the federal texts from the `bundestag/gesetze` GitHub mirror (last changes WHG and BNatSchG 18.8.2021, WaStrG
  29.11.2018). The verification pass re-read them on `gesetze-im-internet.de` and read the Bavarian texts on
  `gesetze-bayern.de` (BayWG "Text gilt ab: 01.01.2026").

## 1. Summary

1. **Paddling is a regulated common use (Gemeingebrauch), not a free right.** Federal law (§ 25 WHG) lets anyone use
   surface waters as far as **Land law** allows. In Bayern, Art. 18 Abs. 1 BayWG includes "Befahren mit kleinen
   Fahrzeugen ohne eigene Triebkraft", outside reed beds and without unlawful use of others' land, and the Bavarian
   Constitution (Art. 141 Abs. 3) names "das Befahren der Gewässer" as everyone's right [V 2026-11-29]. The authorities
   may restrict it by ordinance, general order (Allgemeinverfügung) or single order (Art. 18 Abs. 3 BayWG)
   [V 2026-11-29]. All 16 Länder include paddling (U for the other 15).
2. **Restrictions are local, numerous and mostly PDFs.** They come from Landkreise and kreisfreie Städte, Regierungen,
   national-park, nature-reserve and fish-protection ordinances. Checked Bavarian examples combine seasonal closures,
   minimum flows or levels, flood-warning bans, time-of-day windows, group and boat caps, craft-type bans, landing
   bans and commercial bans in one instrument (Ammer, Isar, Nürnberg; [V 2026-11-29]).
3. **No open, machine-readable national dataset of the rules exists, and no official Bavarian list was found.** The
   DKV database (Befahrungsregelungen online / eFB) is public and searchable, without login, but is an HTML table with
   no API and no stated licence [V 2026-11-29]. Its printed 2018 list allows non-commercial reprint with the source
   named (section 6). OSM `canoe=*` is sparse.
4. **Rules are litigated and change.** Wiesent: VG Bayreuth dismissed the Bund Naturschutz suit (27.07.2022); appeal
   stage BayVGH 8 ZB 22.2082 (24.01.2024). Isar (Landkreis Bad Tölz-Wolfratshausen): the BayVGH upheld the boating
   ordinance (13.05.2022). Fränkische Saale: the BayVGH restored the suspensive effect of a lawsuit against the
   9 Feb 2024 ban from 1 March 2025, and the Landratsamt then **revoked the ban on 8 May 2025** [V 2026-11-29]. A
   static copy goes stale.
5. **Liability:** using the water under Gemeingebrauch is at one's own risk (Art. 18 Abs. 4 BayWG), as is entering
   the countryside (§ 60 BNatSchG) and the forest (§ 14 BWaldG) [V 2026-11-29]. Advice by itself creates no liability
   (§ 675 Abs. 2 BGB). Standard terms cannot exclude liability for injury caused by negligence (§ 309 Nr. 7a BGB). The
   site's blanket "no liability" sentence is therefore weaker in Germany. A legal notice (Impressum) is required for
   any telemedium that is not purely personal or family (§ 18 Abs. 1 MStV); § 5 DDG adds duties for business-like
   services offered as a rule for payment [V 2026-11-29].

## 2. Federal law

| Law, section | What it says | Quote (short) | Mark |
|---|---|---|---|
| **§ 25 WHG** Gemeingebrauch | Anyone may use surface waters as Land law allows, unless others' rights are affected | "Jede Person darf oberirdische Gewässer in einer Weise und in einem Umfang benutzen, wie dies nach Landesrecht als Gemeingebrauch zulässig ist, soweit nicht Rechte anderer dem entgegenstehen und soweit Befugnisse oder der Eigentümer- oder Anliegergebrauch anderer nicht beeinträchtigt werden." | [V 2026-11-29] |
| § 26 WHG Eigentümer- und Anliegergebrauch | Owners and riparian owners may use the water for their own needs. This does not apply on federal waterways, waters that serve shipping, or artificial waters (Abs. 3). | "An Bundeswasserstraßen und an sonstigen Gewässern, die der Schifffahrt dienen oder künstlich errichtet sind, findet ein Gebrauch nach Absatz 2 nicht statt." | [V 2026-11-29] |
| **§ 5 WaStrG** | On **Bundeswasserstraßen** anyone may navigate under shipping law. Federally owned reservoirs only where an ordinance allows. In nature reserves and national parks navigation can be "geregelt, eingeschränkt oder untersagt" by federal ordinance (now issued by the Transport Ministry with the "Bundesministerium für Umwelt, Klimaschutz, Naturschutz und nukleare Sicherheit"). | "Jedermann darf im Rahmen der Vorschriften des Schifffahrtsrechts sowie der Vorschriften dieses Gesetzes die Bundeswasserstraßen mit Wasserfahrzeugen befahren." "Das Befahren der bundeseigenen Talsperren und Speicherbecken ist nur zulässig, soweit es durch Rechtsverordnung nach § 46 Nr. 2 gestattet wird." | [V 2026-11-29] |
| § 6 WaStrG | Gemeingebrauch on federal waterways can be restricted to keep them fit for shipping | — | V |
| Binnenschifffahrtsstraßen-Ordnung (BinSchStrO) | Traffic rules for small craft on federal waterways | — | U |
| Befahrensverordnung NSG/NP on Bundeswasserstraßen (NSGBefV) | Federal ordinance under § 5 Satz 3 WaStrG with zones and seasons (mostly coast and big rivers) | — | U |
| § 23 BNatSchG Naturschutzgebiete (NSG) | "Alle Handlungen, die zu einer Zerstörung, Beschädigung oder Veränderung … oder zu einer nachhaltigen Störung führen können, sind nach Maßgabe näherer Bestimmungen verboten." **The NSG ordinance (NSG-VO) is where paddling bans sit.** Current text also bans new water-use installations (Abs. 3) and new lighting (Abs. 4) in NSG. | quoted | [V 2026-11-29] |
| § 24 BNatSchG Nationalparke | National parks; rules in the Land NP law or ordinance | — | V (heading) |
| §§ 31-36 BNatSchG Natura 2000 | FFH and SPA sites; impact assessment (Verträglichkeitsprüfung). Used to justify paddling rules (Wiesent: § 34 BNatSchG in the 2022 judgment's norm list [V 2026-11-29]). | — | U (text not read) |
| § 44 BNatSchG | Ban on significant disturbance of strictly protected species and European birds during breeding and other sensitive times (the basis for seasonal closures for kingfisher, dipper, sandpiper and others) | "wild lebende Tiere der streng geschützten Arten und der europäischen Vogelarten während der Fortpflanzungs-, Aufzucht-, Mauser-, Überwinterungs- und Wanderungszeiten erheblich zu stören" | [V 2026-11-29] |
| **§ 59 BNatSchG** | "Das Betreten der freien Landschaft auf Straßen und Wegen sowie auf ungenutzten Grundflächen zum Zweck der Erholung ist allen gestattet (allgemeiner Grundsatz)." Forests follow the federal and Land forest laws. Länder may restrict. Bayern deviates via Art. 26 Abs. 1 Satz 2 BayNatSchG (footnote on the official page). | quoted | [V 2026-11-29] |
| **§ 60 BNatSchG** Haftung | "Das Betreten der freien Landschaft erfolgt auf eigene Gefahr. Durch die Betretungsbefugnis werden keine zusätzlichen Sorgfalts- oder Verkehrssicherungspflichten begründet. Es besteht insbesondere keine Haftung für typische, sich aus der Natur ergebende Gefahren." | quoted | [V 2026-11-29] |
| § 62 BNatSchG | The federal state, the Länder and public bodies make suitable land (including access to it) available for recreation | — | V |
| § 14 BWaldG | Entering the forest for recreation is allowed. Cycling and riding only on roads and paths. Own risk. Länder regulate the details. | "Die Benutzung geschieht auf eigene Gefahr. Dies gilt insbesondere für waldtypische Gefahren." | [V 2026-11-29] |
| **§ 823 Abs. 1 BGB** | Tort liability for negligent injury; Verkehrssicherungspflicht (duty to make safe what you open to traffic) | "Wer vorsätzlich oder fahrlässig das Leben, den Körper, die Gesundheit … eines anderen widerrechtlich verletzt, ist dem anderen zum Ersatz des daraus entstehenden Schadens verpflichtet." | [V 2026-11-29] |
| **§ 675 Abs. 2 BGB** | Whoever gives advice or a recommendation is not liable for damage from following it, unless liability follows from a contract, a tort or another statute | "Wer einem anderen einen Rat oder eine Empfehlung erteilt, ist, unbeschadet der sich aus einem Vertragsverhältnis, einer unerlaubten Handlung oder einer sonstigen gesetzlichen Bestimmung ergebenden Verantwortlichkeit, zum Ersatz des aus der Befolgung des Rates oder der Empfehlung entstehenden Schadens nicht verpflichtet." | [V 2026-11-29] |
| **§ 309 Nr. 7a BGB** | Standard terms (AGB) cannot exclude or limit liability for injury to life, body or health caused by negligence | "Auch soweit eine Abweichung von den gesetzlichen Vorschriften zulässig ist, ist in Allgemeinen Geschäftsbedingungen unwirksam … ein Ausschluss oder eine Begrenzung der Haftung für Schäden aus der Verletzung des Lebens, des Körpers oder der Gesundheit, die auf einer fahrlässigen Pflichtverletzung des Verwenders … beruhen" | [V 2026-11-29] |
| ProdHaftG; **Directive (EU) 2024/2853** | The new Product Liability Directive treats software as a product (for products placed on the market from **9 Dec 2026**), and death and personal injury are covered. Free and open-source software supplied outside a commercial activity is excluded. Information content as such is not a product (recitals). The German transposition is due by 9 Dec 2026. | — | U (EUR-Lex answered with an empty bot-check page) |
| **§ 5 DDG** (since May 2024, replaced § 5 TMG); **§ 18 Abs. 1 MStV** | DDG: an Impressum for business-like services offered as a rule for payment. MStV: name and address for any telemedium not purely personal or family. | DDG: "Diensteanbieter haben für geschäftsmäßige, in der Regel gegen Entgelt angebotene digitale Dienste folgende Informationen … ständig verfügbar zu halten: den Namen und die Anschrift …, Angaben, die eine schnelle elektronische Kontaktaufnahme … ermöglichen, einschließlich der Adresse für die elektronische Post". MStV: "Anbieter von Telemedien, die nicht ausschließlich persönlichen oder familiären Zwecken dienen, haben folgende Informationen leicht erkennbar, unmittelbar erreichbar und ständig verfügbar zu halten: Name und Anschrift" | [V 2026-11-29] |
| § 5 Abs. 1 UrhG | Laws, ordinances, official decrees and notices, and court decisions have no copyright | "Gesetze, Verordnungen, amtliche Erlasse und Bekanntmachungen sowie Entscheidungen und amtlich verfaßte Leitsätze zu Entscheidungen genießen keinen urheberrechtlichen Schutz." (added 2026-11-29) | [V 2026-11-29] |

## 3. Länder

Every Land puts paddling with small unpowered boats under Gemeingebrauch and lets the authorities
restrict it. The section numbers below are **U** unless marked; the instruments are what to look for.

| Land | Water law; Gemeingebrauch provision | Who restricts, how | Bank access (Betretungsrecht) | Whitewater relevance; known or reported rules (to verify) |
|---|---|---|---|---|
| **Bayern** | **BayWG Art. 18 Abs. 1** [V 2026-11-29]: "Jede Person darf unter den Voraussetzungen des § 25 WHG und soweit es ohne rechtswidrige Benutzung fremder Grundstücke geschehen kann und, soweit eine erhebliche Beeinträchtigung des Gewässers und seiner Ufer sowie der Tier- und Pflanzenwelt nicht zu erwarten ist, außerhalb von Schilf- und Röhrichtbeständen oberirdische Gewässer zum Baden, … und Befahren mit kleinen Fahrzeugen ohne eigene Triebkraft benutzen." **Art. 18 Abs. 3**: "Die Kreisverwaltungsbehörde kann durch Rechtsverordnung, Allgemeinverfügung oder Anordnung im Einzelfall … die Ausübung des Gemeingebrauchs regeln, beschränken oder verbieten, um Gefahren für Leben, Gesundheit, Eigentum … zu verhüten, die Sicherheit und Leichtigkeit des Verkehrs zu erhalten, die Natur, insbesondere die Tier- und Pflanzenwelt oder das Gewässer und seine Ufer zu schützen, den Erholungsverkehr zu regeln oder die Benutzung eines Gewässers auf Grund von Erlaubnissen, Bewilligungen, alten Rechten … sicherzustellen." **Art. 18 Abs. 4**: "Die Ausübung des Gemeingebrauchs erfolgt auf eigene Gefahr." **Art. 28** BayWG: navigable waters by ministry decision; shipping elsewhere needs a permit of the Kreisverwaltungsbehörde (Abs. 4), and so does "das Bereithalten von Wasserfahrzeugen … für die Ausübung des Gemeingebrauchs durch Dritte" (boat rental, Abs. 5); ordinances for all waters (Abs. 6) [V 2026-11-29]. **BaySchiffV** (Bayerische Schifffahrtsverordnung of 9 Aug 1977; corrected 2026-11-29: was "BaySchiffO"): § 2 Nr. 3 "Kleine Fahrzeuge ohne eigene Triebkraft: Fahrzeuge ohne Maschinenantrieb, die nicht länger als 9,20 m sind, sowie Ruderboote"; § 3 Abs. 1 "Kleine Fahrzeuge ohne eigene Triebkraft sind genehmigungsfrei"; § 52 Abs. 1: sports events with such boats must be notified two weeks ahead [V 2026-11-29]. **Bavarian Constitution Art. 141 Abs. 3**: "Der Genuß der Naturschönheiten und die Erholung in der freien Natur, insbesondere das Betreten von Wald und Bergweide, das Befahren der Gewässer … ist jedermann gestattet." [V 2026-11-29] | Kreisverwaltungsbehörde = Landratsamt or kreisfreie Stadt (Art. 18 Abs. 3, Art. 28 Abs. 6 BayWG); untere or höhere Naturschutzbehörde by ordinance or single order (Art. 31 Abs. 1 BayNatSchG); Regierung (NSG-VO, district-wide Gemeingebrauch ordinances: Wiesent, Fränkische Saale); national parks (Bayerischer Wald, Berchtesgaden: total boating ban, § 9 Abs. 4 Nr. 1 of both ordinances); fish-protection districts (Fischschonbezirk ordinances under Art. 70 BayFiG can restrict Gemeingebrauch under Art. 18 Abs. 1 Satz 1 BayWG; Landtag Drs. 17/4851) [V 2026-11-29] | **BayNatSchG Art. 27 Abs. 1**: "Alle Teile der freien Natur, insbesondere Wald, Bergweide, Fels, Ödungen, Brachflächen, Auen, Uferstreifen und landwirtschaftlich genutzte Flächen, können von jedermann unentgeltlich betreten werden." Abs. 3: not where owners bar entry by fences, other obstacles or signs (signs only with a legal ground). Art. 28 Abs. 1: walking on private paths; "Den Fußgängern gebührt der Vorrang." Art. 30 Abs. 1: farmland during the growing season only on existing paths [V 2026-11-29] | **Highest.** Checked [V 2026-11-29]: **Ammer** (Landkreis Weilheim-Schongau, VO of 19.04.2013, amended 03.01.2014; Fluss-km 169.09 Kraftwerk Kammerl to 143.0 Böbinger Brücke): closed 16.10.-30.04.; open only from 6 m³/s at the Peißenberg station; 9:00-17:30, put-in until 16:00; no rafting, inflatables or rafts except "Schlauchcanadier"; no commercial, training or group trips over five boats; max two persons per boat; landing only at listed points (corrected 2026-11-29: was "minimum 6.0, unit as given", 2014 BKV list). **Isar** (Landkreis Bad Tölz-Wolfratshausen, IsarVO of 18.04.2019 as amended 05.01.2022, Fkm 244.04-230.50 and 224.00-169.40): open only 1 June-15 Oct (Bad Tölz to Schäftlarn 1 June-31 Dec), 7:00-20:30, max 12 persons per craft; upheld by the BayVGH. **Wiesent**: Regierung von Oberfranken ordinance of 11.05.2005, amended 09.04.2008, plus permits for rental firms (Art. 28 Abs. 5) capping rental trips at 101 per section and day and closing Sachsenmühle-Muggendorf 17:00-9:00 for them; BKV and fishing-club times (S, 2014, voluntary). **Fränkische Saale**: Regierung von Unterfranken ordinance of 11.08.2000 (amended 2009, 2010) applies; the Landratsamt Bad Kissingen tree-fall ban of 9 Feb 2024 was revoked on 8 May 2025. **Nürnberg** (GewGemVO of 6 March 2025): Pegnitz banned km 18.20-11.33 and 10.00-6.49; Lederersteg to Fürth closed 1 Mar-15 Jul, banned below 140 cm at the HND gauge Lederersteg and at HND flood-warning level 2 or higher, no SUP or rafting, groups max three boats; Rednitz closed 1 Mar-30 Jun, banned below 250 cm at Katzwang. **München**: Allgemeinverfügung of 03.04.2020 bans boats through the Floßgasse at the Marienklausensteg "bis auf Weiteres" (still in force: U). **NSG Obere Ilz** (VO of 29.08.1997): "in der Ilz zu baden, Schwimmkörper einzusetzen oder mit Wasserfahrzeugen zu fahren" is banned. Schwarzer Regen: joint position paper on boating 2020 (S). To verify (U): Loisach, Obere Isar in Landkreis Garmisch-Partenkirchen, Ostrach, Iller, Trettach, Breitach, Wertach, Lech, Saalach, Regen, Große Ohe. |
| **Baden-Württemberg** | Wassergesetz BW (WG 2013) § 20 Gemeingebrauch (U) | Untere Wasserbehörde (Landratsamt) by Rechtsverordnung or Allgemeinverfügung; NSG-VO (Regierungspräsidium) | NatSchG BW and LWaldG BW (U) | High (Black Forest, Swabian Jura). Reported regulated (U): Wutach (Wutachschlucht NSG), Obere Donau (Beuron-Sigmaringen; gauge and season), Jagst, Kocher, Murg, Alb, Enz, Argen. |
| **Sachsen** | SächsWG § 16 Gemeingebrauch (U) | Untere Wasserbehörde; NSG-VO; NP Sächsische Schweiz | SächsNatSchAG, SächsWaldG (U) | Medium-high (Erzgebirge). Reported (U): Wilde and Rote Weißeritz, Zschopau, Flöha, Natzschung, Schwarzwasser, Müglitz; Kirnitzsch in the NP (U: closed). |
| **Thüringen** | ThürWG (2019) Gemeingebrauch, section U | Untere Wasserbehörde; NSG-VO | ThürNatG, ThürWaldG (U) | Medium. Reported (U): Schwarza (Schwarzatal), Loquitz, Saale, Ilm. |
| **Nordrhein-Westfalen** | LWG NRW Gemeingebrauch, section U | Untere Wasserbehörde (Kreis or Stadt) by ordinance or general order; NSG via Landschaftspläne | LNatSchG NRW, LFoG (U) | Medium (Sauerland, Eifel, Bergisches Land). Kanu-Verband NRW publishes a "Befahrungsregeln" page (S). DKV list 2018 [V 2026-11-29]: Wupper gauge rule (no boating when the previous day's mean at Opladen is below 73 cm or 60 cm), Agger only from a 5 m³/s release at Kraftwerk Vilkerath, max 50 boats a day. Reported (U): Rur (NP Eifel), Lenne, Sieg, Bigge, Ruhr. |
| **Niedersachsen** | NWG § 32 Gemeingebrauch (U) | Untere Wasserbehörde; NSG-VO; NP Harz | NAGBNatSchG, NWaldLG (U) | Medium (Harz). Oker below the Okertalsperre runs while the power station runs (axis 07 [V 2026-11-29]). Reported (U): Innerste, Söse, Sieber and Oder (NP Harz); heath rivers Örtze, Böhme, Seeve (seasonal rules). |
| **Hessen** | HWG Gemeingebrauch, section U | Untere Wasserbehörde; NSG-VO | HeNatG, HWaldG (U) | Low-medium. Reported (U): upper Lahn, Eder, Diemel, Fulda, Kinzig, Nidda. |
| **Rheinland-Pfalz** | LWG RLP Gemeingebrauch, section U | Untere Wasserbehörde (Kreisverwaltung); NSG-VO | LNatSchG RLP, LWaldG (U) | Medium (Eifel, Westerwald, Pfalz). Reported (U): Ahr, Kyll, Our and Sauer (border with Luxembourg), Nahe, Glan, Wieslauter, Wied, Nister, Holzbach, Elzbach. |
| **Sachsen-Anhalt** | WG LSA Gemeingebrauch, section U | Untere Wasserbehörde; NSG-VO; NP Harz | NatSchG LSA (U) | Low-medium (Harz). Reported (U): Bode (Bodetal NSG), Selke, Ilse. |
| Brandenburg, Mecklenburg-Vorpommern, Schleswig-Holstein, Berlin, Hamburg, Bremen, Saarland | Each Land's water law (U) | As above; national parks (Müritz, Unteres Odertal), biosphere reserves (Spreewald) with zoning and seasonal closures | (U) | Flatwater touring; almost no whitewater. Saarland: minor. |

## 4. Rule types found (with examples)

| Rule type | Example | Encoding need | Mark |
|---|---|---|---|
| Minimum flow or gauge level | Ammer: from 6 m³/s at Peißenberg (flow); Nürnberg Pegnitz: no boating below 140 cm at HND Lederersteg; Rednitz below 250 cm at Katzwang; Wupper: previous day's mean at Opladen below 73 / 60 cm (DKV list); Isar Krün-Sylvenstein: 32 cm at Rißbachdücker (DKV "ökologische Empfehlung", voluntary) | gauge id, operator, parameter (W in cm or Q in m³/s), statistic (current or previous-day mean), threshold, datum | [V 2026-11-29] |
| Release-dependent opening | Agger: only from a 5 m³/s release at Kraftwerk Vilkerath (DKV list); Oker: while the power station runs (axis 07) | link to the release source | [V 2026-11-29] |
| Flood ban | Nürnberg: no boating at HND warning level 2 or above, at a named gauge (Lauf, Lederersteg, Katzwang) | link to the flood-warning service level | [V 2026-11-29] |
| Time-of-day window | Ammer 9:00-17:30, put-in until 16:00; Isar 7:00-20:30; Wiesent rental boats closed 17:00-9:00 Sachsenmühle-Muggendorf; Wiesent 9-17 (both banks), 17-21 (left bank only), 21-9 closed (voluntary, S) | opening-hours string; bank side; user class | [V 2026-11-29] / S |
| Group, boat or person cap | Ammer: groups of more than five boats banned, max two persons per boat; Nürnberg Pegnitz groups max three, Rednitz max six; Isar max 12 persons per craft; Wiesent rental: 101 trips per section and day | per group, per boat, per day; private vs commercial | [V 2026-11-29] |
| Craft-type ban (added 2026-11-29) | Ammer: rafting, inflatables and rafts banned except "Schlauchcanadier"; Nürnberg: SUP and rafting banned below Lederersteg, SUP on the Rednitz; max length 6 m, width 1.5 m | craft class list | [V 2026-11-29] |
| Commercial or training ban | Ammer: commercial and training trips banned; boat rental needs a permit everywhere (Art. 28 Abs. 5 BayWG) | user class | [V 2026-11-29] |
| General ban | National parks Bayerischer Wald and Berchtesgaden (§ 9 Abs. 4 Nr. 1); Nürnberg Pegnitz km 18.20-11.33 and 10.00-6.49; Marienklause (München); side and old arms in Nürnberg | polygon or river stretch | [V 2026-11-29] |
| Seasonal closure | Ammer 16.10.-30.04.; Isar outside 1 June-15 Oct; Nürnberg Pegnitz 1 Mar-15 Jul, Rednitz 1 Mar-30 Jun; reason given for the Isar: spawning of brown trout, huchen and grayling ends by 1 June | recurring date ranges | [V 2026-11-29] |
| Landing ban (UV) and designated landing points | Ammer: landing on banks, islands and gravel bars banned except at listed put-in, portage and rest points; Nürnberg: no landing on gravel or sand bars; DKV code "UV" = Uferbetretungsverbot | points or bank lines | [V 2026-11-29] |
| Rule in court | Fränkische Saale (suspended from 1 Mar 2025, revoked 8 May 2025); Isar (upheld 13.05.2022); Wiesent (VG Bayreuth 2022, BayVGH 2024) | status `contested` with date; then `revoked` | [V 2026-11-29] |

## 5. Court decisions found

| Court, date, file | Subject | Holding (as summarised) | Mark |
|---|---|---|---|
| VG Bayreuth, 27.07.2022, B 7 K 21.703 (BeckRS 2022, 25460) | Wiesent: Bund Naturschutz against the Schifffahrtsgenehmigung for rental boats (Art. 28 Abs. 5 with Abs. 4 BayWG) | Suit dismissed. Nature-conservation interests count as "Wohl der Allgemeinheit" under Art. 28 Abs. 4 Satz 2; no significant harm to the Natura 2000 site. The permit caps rental trips (101 per section and day) and makes boat drivers follow the Wiesent ordinance "in der jeweils gültigen Fassung". | [V 2026-11-29] |
| BayVGH, 24.01.2024, 8 ZB 22.2082 | Wiesent, appeal stage | Named as the appeal instance on the VG judgment; outcome not read | [V 2026-11-29] (existence) |
| VG Bayreuth, 27.07.2022, B 7 K 21.714 (BeckRS 2022, 25383) | Wiesent: rental firms against permit conditions (Art. 28 Abs. 4, 5 BayWG) | Time limit and daily cap on rental boats are within discretion ("um die Störwirkung auf die Fische in der Wiesent zu begrenzen"). (corrected 2026-11-29: was "Art. 18 Abs. 3 BayWG … 'to protect nature', read in the nature-conservation-law sense"; that holding is the BayVGH Isar judgment below) | [V 2026-11-29] |
| **BayVGH, 13.05.2022, 8 N 19.2035, 8 N 19.2037 (BeckRS 2022, 18944); 8 N 19.2038, 8 N 19.2039 (BeckRS 2022, 18968)** (added 2026-11-29) | Isar ordinance of the Landkreis Bad Tölz-Wolfratshausen (IsarVO of 18.04.2019 / 05.01.2022), judicial review by canoe clubs and active paddlers | Applications rejected. Leitsätze: "Das Befahren von Gewässern mit kleinen Wasserfahrzeugen ohne eigene Triebkraft wie z.B. Kanus kann zum Schutz der Natur eingeschränkt werden." "Die in Art. 18 Abs. 3 BayWG gewählte Gesetzesbezeichnung „die Natur zu schützen" ist im Sinne des naturschutzrechtlichen Begriffs zu verstehen." | [V 2026-11-29] |
| VG Würzburg, 12.04.2024, W 4 S 24.388 | Fränkische Saale: Allgemeinverfügung of the Landratsamt Bad Kissingen of 9 Feb 2024 banning small unpowered craft on the whole river in the Landkreis except two stretches, under Art. 18 Abs. 3 BayWG, because of trees at risk of falling ("Gefahr für Leib und Leben") | Urgent application rejected | [V 2026-11-29] |
| BayVGH, 24.07.2024, 8 CS 24.676 (BeckRS 2024, 18906) | Fränkische Saale, appeal | "Die aufschiebende Wirkung der Klage … wird mit Wirkung vom 1. März 2025 wiederhergestellt." Leitsatz: "Wer den Gemeingebrauch an einem Gewässer ausübt, muss grundsätzlich jederzeit damit rechnen, dass ein Baum umfällt … Es handelt sich regelmäßig um eine naturtypische Gefahr." The ban was "nicht strikt am Ziel der gebotenen weiteren Sachverhaltsaufklärung orientiert"; "alles dafür spricht, dass die Ausübung des wasserrechtlichen Gemeingebrauchs grundsätzlich auf eigenes Risiko erfolgt." (corrected 2026-11-29: was "BayVGH (2025)", "considerable legal doubts") | [V 2026-11-29] |
| Landratsamt Bad Kissingen, Allgemeinverfügung of 08.05.2025 (Sonderamtsblatt 3) (added 2026-11-29) | Fränkische Saale | The 9 Feb 2024 order, last amended 19.11.2024, "wird mit Wirkung für die Zukunft vollständig widerrufen" after tree work; stretches had been reopened on 20.06.2024 and 19.11.2024 | [V 2026-11-29] |
| OLG Nürnberg, 24.03.2021, 4 W 362/21 | § 59 / § 60 BNatSchG; accident on a meadow in a Landschaftsschutzgebiet by the Pegnitz (legal-aid decision) | The "own risk" clause puts the risk of harm in the open countryside on the visitor | [V 2026-11-29] (decision and subject); holding S |
| OLG Koblenz, 2013 | Organiser of a guided walk | Must check known danger spots but need not inspect every path; liability for bodily injury cannot be excluded in advance | S |
| LG München I, 2023 | Private mountain tour | A purely private shared trip does not create contractual liability | S |
| OGH (Austria), 07.12.2000, 2 Ob 45/00g | Mountain-bike route brochure | The brochure's exact warning about a danger spot (with km) met the duty to inform; typical risks need no extra warning (not German law, but the nearest publisher case found) | S |
| None found | German case holding a guidebook or route-portal publisher liable for an error | — | — |

## 6. Datasets

| Dataset | Provider | URL | Restricts or shows | Machine-readable | Access | Licence | Cadence | Mark |
|---|---|---|---|---|---|---|---|---|
| DKV "Befahrungsregelungen online" / eFB "Befahrungsregeln" | Deutscher Kanu-Verband | <https://www.kanu.de/Befahrungsregelungen-online-75852.html> (launch note of 23.09.2020), <https://efb.kanu-efb.de/befahrungsregeln/index> | Known restrictions in Germany and abroad, by Land and water name. One central database since 2020 that also feeds canua, the DKV river guides and the eFB; Landesverbände may embed it. Result table: Land, Gewässer, von, bis (DKV km), Abschnitt, rule text; codes BV (Befahrungsverbot), UV (Uferbetretungsverbot). Names and km differ from official ones. Disclaimer: "Eine Gewähr für vollständige bzw. richtige Darstellung kann nicht übernommen werden." | No: HTML form (POST) and HTML table, no API | Public, no login (corrected 2026-11-29: was "login for the logbook; rules page public, U") | No licence stated; eFB footer "(C)opyright 2009 - 2025 Deutscher Kanu-Verband e.V."; treat as © DKV | Continuous ("Team Umwelt" maintains it) | [V 2026-11-29] |
| DKV list "Befahrungsregelungen aus Naturschutzgründen auf den Wasserwanderwegen des Kanusports (Stand: November 2018)", in the DKV Sportprogramm 2019 | DKV, hosted by the BKV | <https://www.kanu-bayern.de/storage/download/2019/Befahrungsregeln_2019.pdf> (corrected 2026-11-29: was listed as "BKV Befahrungsregeln": it is the DKV's national list) | About 110 Bavarian rows on about 60 waters (Isar 9, Loisach 4, Pegnitz 4, Wiesent 4, Rott 4 …) and all other Länder; only waters in the DKV guides | PDF table (name, Land, km from-to, stretch, rule) | Open | "Der vollständige oder teilweise Nachdruck bzw. sonstige Veröffentlichung der Befahrungsregelungen zu nichtkommerziellen Zwecken ist nur unter Angabe der Quelle (Deutscher Kanu-Verband - Sportprogramm 2019) statthaft." | 2018 snapshot; superseded by the database | [V 2026-11-29] |
| BKV Befahrungsregeln page | Bayerischer Kanu-Verband | <https://www.kanu-bayern.de/Umwelt/Gewaesser-Info/Befahrungsregeln/> | Defines BV and UV only; the BKV 2014 PDF (<https://www.kanu-bayern.de/storage/download/Umwelt/Befahrungsregeln-2014.pdf>) is older | — | Open | © BKV | Irregular | [V 2026-11-29] (page); 2014 PDF S |
| Kanu-Verband NRW Befahrungsregeln | KV NRW | <https://www.kanu-nrw.de/content/index.php/2012-01-01-19-49-52/2015-11-18-14-22-22/befahrungsregeln> | NRW rules | Web, PDF | Open | © | Irregular | S |
| Amtsblätter (Landkreis, Regierung) and authority PDFs | each authority | e.g. Amtsblatt des Landratsamtes Bad Kissingen; Weilheim-Schongau and Nürnberg publish their ordinances as PDF | The legal text of ordinances and general orders, with Fluss-km and a non-scale map | PDF | Open | Official works: no copyright (§ 5 Abs. 1 UrhG) [V 2026-11-29] | As issued | [V 2026-11-29] |
| BfN Schutzgebiete | Bundesamt für Naturschutz | `geodienste.bfn.de` (WMS/WFS) | NP, biosphere reserves, nature parks, FFH, SPA; NSG and LSG compiled from the Länder | WMS/WFS, downloads | The server answered "403 - Zugriff verweigert" to this session (page and WFS capabilities); the download page path tried was 404 | dl-de/by-2-0 (U) | About yearly (U) | U |
| **Bayern: Schutzgebiete des Naturschutzes** | Bayerisches Landesamt für Umwelt (LfU) | <https://www.lfu.bayern.de/natur/schutzgebiete/schutzgebietsabgrenzungen/index.htm>; download service <https://www.lfu.bayern.de/umweltdaten/geodatendienste/pretty_downloaddienst.htm?dld=schutzgebiete.xml>; e.g. `.../gdi/dls/daten/schutzgebiete/nsg_epsg4258_shp.zip`, `nlp_...`, `lsg_...` | Biosphere reserves, national parks, national natural monuments, nature parks, **606 NSG**, LSG, protected landscape parts, natural monuments, Ramsar; NSG fields `id`, `name`, `nr`, `status`, `area_ha`. No ordinance text or link: "Rechtsverbindlich sind ausschließlich der Verordnungstext und die Verordnungskarte." | Shapefile, EPSG:25832 and 4258 | Open, anonymous | **CC BY 4.0**: "Datenquelle: Bayerisches Landesamt für Umwelt, www.lfu.bayern.de" (Ramsar has its own terms) | About yearly per category | [V 2026-11-29] |
| Länder NSG/LSG with ordinance texts | Regierungen (e.g. Regierung von Niederbayern NSG PDFs), LUBW, LANUK NRW, LfULG Sachsen … | Regierung sites, Länder geoportals | **The ordinance text that holds the paddling ban** (PDF; polygons come from the LfU in Bayern) | PDF | Open | Official works (§ 5 UrhG); polygons per Land: CC BY 4.0 (Bayern [V 2026-11-29]), dl-de/by-2-0 or dl-de/zero-2-0 (U) | As issued | Bayern [V 2026-11-29]; others U |
| EEA Natura 2000; EEA CDDA | European Environment Agency | `eea.europa.eu` | Site polygons; no paddling rules | Yes | Open | EEA reuse policy, CC BY 4.0 (U) | Yearly (end-of-year release) | U |
| PEGELONLINE | Wasserstraßen- und Schifffahrtsverwaltung (WSV) | `pegelonline.wsv.de` | Gauge levels on federal waterways (REST API) | Yes (JSON) | Open | dl-de/zero-2-0 ("DL-DE->Zero-2.0" on the usage-terms page) | Live | [V 2026-11-29] |
| Länder gauge services | HND and GKD Bayern (LfU), LUBW HVZ, LHWZ Sachsen, NRW, NLWKN, HLNUG, RLP | <https://www.hnd.bayern.de/impressum> | Gauges that the rules name (Lederersteg, Katzwang, Lauf, Peißenberg; cross-axis: flow and floods) | Bayern: "Derzeit gibt es noch keine Public-API für eine maschinenlesbare Bereitstellung der Daten" | Open | Bayern GKD download data CC BY 4.0, "Datenquelle: Bayerisches Landesamt für Umwelt, www.lfu.bayern.de"; HND web pages copyright; LfU gauge-site geodata CC BY-SA 4.0; others U | Live | Bayern [V 2026-11-29]; others U |
| ELWIS notices to skippers (NfB / NtS) | WSV | `elwis.de` | Closures on federal waterways | Yes (NtS XML, U) | Open | U | Live | U |
| OSM `canoe=*`, `whitewater=*`, `portage=*` | OSM (DE WikiProject Canoe Maps) | OSM wiki | `canoe=no/permissive/private/designated`, put-ins and egress, portages | Yes | Overture `base/water` `source_tags` (U if passed) | ODbL | Continuous | S |
| ALKIS parcels; ATKIS Basis-DLM | Länder survey offices; BKG | Länder | Public vs private land; paths. Owner data are not open. Many Länder publish parcels without owners. | Yes | Varies | Varies (U) | Continuous | U |
| Gewässernetz with stationing (river km) | Länder (e.g. LfU Bayern) | Länder | Needed to place rules given as "from km x to km y" (Ammer, Isar, Nürnberg, Saale use official Fluss-km [V 2026-11-29]) or "from bridge A to weir B" | Yes | Varies | Varies (U) | — | U |

## 7. How paddlers find the rules

The DKV database (also inside canua, the eFB and the DKV river guides), the Landesverband pages (BKV, KV NRW, Kanu
Bremen), the Amtsblätter and authority PDFs, signs at put-ins (the Ammer ordinance requires boards at the access
points and shows the Peißenberg flow on them daily from 8:00 [V 2026-11-29]), and the gauge portals for level rules.
The Kanu Bremen page warns that the DKV database uses different water names than its maps (S); the DKV 2018 list
says its km were renumbered to the modern count from the mouth [V 2026-11-29]. National-park web pages carry their own
rules (U).

## 8. What the site must show or hide in Germany

| Status | Map line | Run finder, Top rivers | Details panel | Note |
|---|---|---|---|---|
| No known rule (Gemeingebrauch only) | Normal | Normal, plus the flag "Rules not checked" until a check exists | "Paddling is common use under Land law, at your own risk (Bayern: Art. 18 Abs. 4 BayWG); local rules may apply" + link to the DKV database and the Landkreis | Default for Germany must be "not checked", not "open" |
| Seasonal closure | Normal, plus "closed now" styling inside the dates | Lead kept, with the pill "Seasonal closure dd.mm.-dd.mm." | Dates, authority, instrument, link, date checked | Recompute "closed now" in the browser from the dates. Most checked Bavarian rules combine season, gauge, hours and caps: store a list of rules per stretch |
| Gauge rule (minimum or maximum, flood-warning level) | Normal | Pill "Gauge rule" | Gauge name, operator, threshold with unit (cm or m³/s), statistic, live-level link | Never say "open now" unless the site reads the live gauge itself. Bayern's HND has no public API yet [V 2026-11-29]: link, do not compute |
| Time window, boat cap, bank side, craft type, commercial cap | Normal | Pill "Restricted" | The rule summary in German and English | Craft-type bans (SUP, rafts) added 2026-11-29 |
| Landing ban (UV) | Normal | Pill "No landing" | Mark banned banks; no put-in or take-out suggestion on them; show the designated points where the ordinance lists them (Ammer) | — |
| Total ban (NSG-VO, Allgemeinverfügung, national park, drinking-water reservoir) | Grey, "Closed to paddling" | **Excluded** from new leads (like the hydro `exclude`), listed under "Closed" | Rule and source only; **no** put-in, take-out or access distances | Avoid steering people there. Bayern: both national parks (§ 9 Abs. 4 Nr. 1, polygons from the LfU, CC BY 4.0) can be masked automatically [V 2026-11-29]; NSG polygons cannot (most NSG-VO do not ban boating; the ban is in the text) |
| Rule in court or suspended | As the rule's status says | Pill "Rule contested" | Court and date | Re-check monthly; keep revoked rules with `status = revoked` and the date (Fränkische Saale) |

Access-line wording for Germany: `highway=track` = "Feld- oder Waldweg (meist kein öffentlicher
Kfz-Verkehr)" / "Farm or forest track (usually no public driving)", not "4WD or private road". Add legal
parking (Overture `base/infrastructure` `parking`) and gates (`barrier` `gate`, `lift_gate`).

## 9. Gotchas

1. **Thousands of instruments.** 16 water laws, about 400 Kreise and kreisfreie Städte, plus every NSG-VO,
   national-park ordinance and fish-protection ordinance along a river. A river with no Befahrungsregelung can still
   be closed or restricted by the NSG ordinance it flows through: the NSG Obere Ilz ordinance (Ausgabe 09/2005) allows
   canoes, kayaks and Canadians only from 1 July to 30 April and only from listed put-ins, so the Ilz there is
   **seasonal**, not a total ban (corrected 2026-11-29: was listed as a general ban; see `03-known-runs.md`
   verification addendum) [V 2026-11-29].
2. **Natura 2000 status is not a ban**, but it triggers rules and lawsuits (Wiesent, Isar). Do not mark FFH or SPA
   reaches as closed. Flag them "sensitive".
3. **Rules change and get suspended or revoked** (Fränkische Saale: banned 9 Feb 2024, suspended from 1 Mar 2025,
   revoked 8 May 2025 [V 2026-11-29]). Store `valid_from`, `valid_to`, `status` and `checked_on` for every rule.
4. **Gauge rules name a gauge, a unit, a statistic and a datum.** The Ammer rule is a flow (6 m³/s), Nürnberg's are
   levels (140 cm, 250 cm), the Wupper's a previous-day mean (DKV list) [V 2026-11-29]. A Pegelnullpunkt change or a
   gauge move silently changes the threshold.
5. **Bank-side and time-of-day rules** (Wiesent left bank only 17-21) need more than one status per reach.
6. **Private and commercial use differ.** Boat rental needs a permit (Art. 28 Abs. 5 BayWG), and caps such as the
   Wiesent's 101 trips a day bind the rental firms, not private paddlers [V 2026-11-29]. The site's audience is
   private paddlers. Say so.
7. **Fishing-club agreements** (BKV and fishing clubs) and DKV "ökologische Empfehlungen" are not law but are
   expected. Label them "voluntary".
8. **Names and km do not match.** DKV names and km differ from map names and from the official Fluss-km in the
   ordinances (the DKV renumbered from the mouth; the Ammer ordinance uses Fluss-km 169.09-143.0) [V 2026-11-29]. Rules
   use local names and landmarks (bridge, weir, power station), so the hydrography axis must supply names and
   stationing.
9. **OSM track semantics.** Most `highway=track` are farm and forest tracks with
   `motor_vehicle=agricultural/forestry` (Overture: `denied` plus `allowed` `using: to_farm/for_forestry`,
   U). Walking is allowed, driving is not. Many residential streets are `motor_vehicle=destination`
   ("Anlieger frei"), which the NZ `_private()` rule would class as private roads.
10. **Parking.** Parking on forest and farm tracks is generally illegal. Point to Wanderparkplätze.
11. **Federal waterways and reservoirs.** Bundeswasserstraßen follow WaStrG and BinSchStrO. Federal reservoirs are
    closed unless an ordinance opens them (§ 5 Satz 2 WaStrG, [V 2026-11-29]). Drinking-water reservoirs of the Länder
    are usually closed (U).
12. **Liability text.** "We accept no liability" does not work for injury caused by negligence in standard terms
    (§ 309 Nr. 7a BGB). Better framing: information, not advice (§ 675 Abs. 2 BGB), no warranty, and own risk on the
    water (Art. 18 Abs. 4 BayWG) and in nature (§ 60 BNatSchG) [V 2026-11-29]. The BayVGH (8 CS 24.676) treats falling
    trees as a typical natural danger of Gemeingebrauch.
13. **Impressum.** § 18 Abs. 1 MStV asks name and address of every provider of a telemedium "die nicht ausschließlich
    persönlichen oder familiären Zwecken dienen"; § 5 DDG adds e-mail and register data for "geschäftsmäßige, in der
    Regel gegen Entgelt angebotene" services [V 2026-11-29]. A public map for other paddlers is probably not purely
    personal (reading U, not legal advice). This is an owner decision with personal-data implications.
14. **Language.** Rules and Amtsblätter are in German. Summaries need German and English, and the German
    original must win.
15. **Weirs and portages.** Weirs are lethal hazards (cross-axis: dams and hydro). In Bayern the right to enter
    includes "Uferstreifen" (Art. 27 Abs. 1 BayNatSchG) but not fenced or signed land (Abs. 3), farmland only on paths
    during the growing season (Art. 30 Abs. 1), and Art. 18 Abs. 1 BayWG excludes Gemeingebrauch that needs unlawful
    use of others' land [V 2026-11-29]; ordinances may ban landing (Ammer).
16. **Licences.** LfU Bayern protected areas are CC BY 4.0 [V 2026-11-29]; BfN unverified (403). WDPA is not open
    (main report section 4). DKV, BKV and KV NRW material is copyrighted: link, summarise in our own words, do not
    copy, except the 2018 DKV list's non-commercial reprint clause (with the source named). Ordinance texts are free
    of copyright (§ 5 UrhG).
17. **Craft-specific rules** (added 2026-11-29). Some ordinances ban SUP, rafts or inflatables but allow kayaks and
    canoes (Ammer, Nürnberg) [V 2026-11-29]. Show the craft list; do not collapse it into "open" or "closed".
18. **Fish-protection districts** (added 2026-11-29). Fischschonbezirk ordinances under fishery law can restrict
    Gemeingebrauch on a stretch (Landtag Drs. 17/4851) [V 2026-11-29]; they are a further instrument to collect.

## 10. Open questions for the owner (Germany)

1. Ask the DKV for a data licence or export (with the rule geometry), or build our own rule table from the
   ordinances, Amtsblätter and the DKV 2018 list (non-commercial reprint allowed with the source named)? The DKV
   database itself carries no licence [V 2026-11-29].
2. Default status for rivers with no known rule: "not checked" (recommended) or "open"?
3. Exclude closed reaches from leads only, or hide them from the map too?
4. Which Länder first? Recommended: Bayern, Baden-Württemberg and Sachsen (the most whitewater and the
   most rules).
5. Publish an Impressum (name and address) for a German audience, or keep the site outside Germany's
   scope and accept the risk? (§ 18 Abs. 1 MStV text verified; the reading is not legal advice.)
6. Is the site "commercial" under any licence or law (donations, ads)? This decides CC BY-NC and WDPA use, the DKV
   reprint clause and the DDG question.
7. Should the site read live gauges to say "within gauge rule now", or only link the gauge? (Bayern's HND has no
   public API yet.)
8. (new) Show "voluntary" rules (DKV ecological recommendations, fishing-club agreements) with the same pills as
   legal rules, or only in the details panel?

## 11. Sources (accessed 2026-11-29)

Primary texts, verification pass [V 2026-11-29]:
- Federal (gesetze-im-internet.de): WHG § 25 <https://www.gesetze-im-internet.de/whg_2009/__25.html>, § 26; WaStrG § 5
  <https://www.gesetze-im-internet.de/wastrg/__5.html>; BNatSchG §§ 23, 44, 59, 60
  <https://www.gesetze-im-internet.de/bnatschg_2009/__60.html>; BWaldG § 14; BGB §§ 309, 675, 823
  <https://www.gesetze-im-internet.de/bgb/__309.html>; DDG § 5 <https://www.gesetze-im-internet.de/ddg/__5.html>;
  UrhG § 5 <https://www.gesetze-im-internet.de/urhg/__5.html>.
- Bayern (gesetze-bayern.de): BayWG Art. 18 <https://www.gesetze-bayern.de/Content/Document/BayWG-18>, Art. 28
  <https://www.gesetze-bayern.de/Content/Document/BayWG-28>; BayNatSchG Art. 26-31
  <https://www.gesetze-bayern.de/Content/Document/BayNatSchG-27>; BV Art. 141
  <https://www.gesetze-bayern.de/Content/Document/BayVerf-141>; BaySchiffV
  <https://www.gesetze-bayern.de/Content/Document/BaySchiffO/true>; MStV § 18
  <https://www.gesetze-bayern.de/Content/Document/MStV-18>; NP Bayerischer Wald § 9
  <https://www.gesetze-bayern.de/Content/Document/BayNatWaldV-9>; NP Berchtesgaden § 9
  <https://www.gesetze-bayern.de/Content/Document/BayNatBGLV-9>.
- Ordinances and orders: Ammer <https://www.weilheim-schongau.de/media/6447/3-verordnung-zur-regelung-des-gemeingebrauchs-an-der-ammer-bootsverordnung.pdf>;
  Nürnberg GewGemVO <https://www.nuernberg.de/imperia/md/zentral/dokumente/stadtrecht/325_250_gewgemvo.pdf>;
  München Marienklause <https://stadt.muenchen.de/dam/jcr:e6aec8bb-995c-4441-968c-3de5cb58a8f4/allg_verf_verbot_bootfahren_marienklause.pdf>;
  Fränkische Saale revocation <https://www.wwa-kg.bayern.de/wir/aktuelles/doc/kanu-amtsblatt_03_2025.pdf>;
  NSG Obere Ilz <https://www.regierung.niederbayern.bayern.de/mam/service/umwelt_naturschutz/naturschutzgebiete/nsg071verordnung.pdf>.
- Decisions (gesetze-bayern.de): VG Bayreuth B 7 K 21.703 <https://www.gesetze-bayern.de/Content/Document/Y-300-Z-BECKRS-B-2022-N-25460>;
  B 7 K 21.714 <https://www.gesetze-bayern.de/Content/Document/Y-300-Z-BECKRS-B-2022-N-25383>; BayVGH 8 N 19.2035
  <https://www.gesetze-bayern.de/Content/Document/Y-300-Z-BECKRS-B-2022-N-18944>, 8 N 19.2038
  <https://www.gesetze-bayern.de/Content/Document/Y-300-Z-BECKRS-B-2022-N-18968>; BayVGH 8 CS 24.676
  <https://www.gesetze-bayern.de/Content/Document/Y-300-Z-BECKRS-B-2024-N-18906>; VG Würzburg W 4 S 24.388
  <https://www.vgh.bayern.de/mam/gerichte/vgwuerzburg/presse/24a00388b.pdf> (the decision, not a press release); OLG
  Nürnberg 4 W 362/21 <https://www.gesetze-bayern.de/Content/Document/Y-300-Z-BECKRS-B-2021-N-57668>.
- Landtag Drs. 17/4851 (Fischschonbezirke, Wiesent): <https://www.bayern.landtag.de/www/ElanTextAblage_WP17/Drucksachen/Schriftliche%20Anfragen/17_0004851.pdf>.
- Data and rule sources: DKV <https://www.kanu.de/Befahrungsregelungen-online-75852.html>, eFB
  <https://efb.kanu-efb.de/befahrungsregeln/index> (one Isar query), eFB terms page
  <https://www.kanu-efb.de/mitmachen/nutzungsvereinbarung>; DKV 2018 list
  <https://www.kanu-bayern.de/storage/download/2019/Befahrungsregeln_2019.pdf>; BKV page
  <https://www.kanu-bayern.de/Umwelt/Gewaesser-Info/Befahrungsregeln/>; LfU protected areas (URLs in section 6);
  HND terms <https://www.hnd.bayern.de/impressum>; PEGELONLINE terms <https://pegelonline.wsv.de/gast/nutzungsbedingungen>.

First pass (V, via the `bundestag/gesetze` GitHub mirror):
- WHG §§ 25-26: <https://raw.githubusercontent.com/bundestag/gesetze/master/w/whg_2009/index.md>
- BNatSchG §§ 23, 24, 59-62: <https://raw.githubusercontent.com/bundestag/gesetze/master/b/bnatschg_2009/index.md>
- WaStrG §§ 5-6: <https://raw.githubusercontent.com/bundestag/gesetze/master/w/wastrg/index.md>

Search extracts (S), not reopened:
- Bund Naturschutz press releases on the Wiesent: <https://www.bund-naturschutz.de/fileadmin/Bilder_und_Dokumente/Presse_und_Aktuelles/2022/Wasser/PM-074-22-Wiesent-Urteil_im_Kanustreit.pdf>
- BKV Befahrungsregeln 2014: <https://www.kanu-bayern.de/storage/download/Umwelt/Befahrungsregeln-2014.pdf>
- LBV et al., position on boating on the Schwarzer Regen (2020): <https://www.lbv.de/files/user_upload/Presse/2020/GP-15-20%20Gemeinsame%20Position%20Bootsbetrieb%20am%20Schwarzen%20Regen.pdf>
- DKV Gewässerinfo: <https://www.kanu.de/FREIZEITSPORT/Infothek-fuer-Paddler/Gewaesserinfo-52126.html>; Kanu Bremen: <https://www.kanu-bremen.de/freizeitsport/befahrungsregelungen.html>
- OLG Koblenz 2013 and LG München I 2023 summaries: <https://xn--rabro-mva.de/zum-umfang-der-verkehrssicherungspflicht-des-veranstalters-einer-wanderung/>, <https://www.drlippmann.de/aktuelle-urteile/verbraucherrecht/haftung-private-bergtour-ersatzansprueche-gegen-reisefuehrer-frage-des-einzelfalls>
- OGH 2 Ob 45/00g: <https://www.ris.bka.gv.at/Dokumente/Justiz/JJT_20001207_OGH0002_0020OB00045_00G0000_000/JJT_20001207_OGH0002_0020OB00045_00G0000_000.html>
- OSM canoe tagging (DE): <https://wiki.openstreetmap.org/wiki/DE:WikiProject_Canoe_Maps>, <https://wiki.openstreetmap.org/wiki/Key:canoe>

To verify (U): the water, nature and forest laws of the 15 other Länder named in section 3; Directive (EU) 2024/2853
(<https://eur-lex.europa.eu/eli/dir/2024/2853/oj>; EUR-Lex returned a bot-check page); BfN geodata licence (403);
BayFiG Art. 70 text (the portal ID tried was 404).

## Verification log (2026-11-29)

**Checked: 46 facts or sources**, by direct requests to gesetze-im-internet.de, gesetze-bayern.de, authority sites,
the DKV and the LfU; 8 web searches (to find decision numbers, the Saale revocation, the Ammer ordinance, NSG and NP
ordinances, the BfN download, and the DKV terms).

- Federal law (14): WHG §§ 25, 26; WaStrG § 5; BNatSchG §§ 23, 44, 59, 60; BWaldG § 14; BGB §§ 309 Nr. 7a, 675 Abs. 2,
  823 Abs. 1; DDG § 5; MStV § 18; UrhG § 5.
- Bavarian law (9): BayWG Art. 18 Abs. 1-4 and Art. 28; BaySchiffV §§ 1-3, 52; BV Art. 141 Abs. 3; BayNatSchG
  Art. 26, 27, 28, 30, 31; both national-park ordinances § 9 Abs. 4.
- Ordinances and orders (7): Ammer, Isar (via the BayVGH text), Wiesent (via the VG text), Fränkische Saale (2000
  ordinance, 2024 ban, 2025 revocation), Nürnberg, München Marienklause, NSG Obere Ilz.
- Decisions (8): VG Bayreuth B 7 K 21.703 and 21.714; BayVGH 8 ZB 22.2082 (existence); BayVGH 8 N 19.2035 and
  19.2038; VG Würzburg W 4 S 24.388; BayVGH 8 CS 24.676; OLG Nürnberg 4 W 362/21.
- Datasets and rule sources (8): DKV database (access, fields, no API, no licence), DKV 2018 list (terms, Bavarian
  rows), BKV page, LfU protected areas (licence, fields, 606 NSG), BfN (403), HND/GKD (licence, no API), PEGELONLINE
  (dl-de/zero), Landtag note on fish-protection districts.

**Changed:** Fränkische Saale (ban revoked 8 May 2025; BayVGH decision dated 24.07.2024, not 2025; the ban was for tree
hazard); BeckRS 2022, 25383 (is the rental firms' case B 7 K 21.714; the "Natur schützen" holding is BayVGH 8 N
19.2035 on the Isar, added); Ammer (6 m³/s flow, seasonal closure 16.10.-30.04., more rules; from the 2013/2014
ordinance, not the 2014 BKV list); Pegnitz (rule confirmed in the new GewGemVO of 6 March 2025, with season and
group rules); BaySchiffO renamed BaySchiffV; the "BKV 2019" PDF is the DKV national list with a non-commercial
reprint clause; the DKV database is public without login; Impressum and civil-law texts verified and quoted; Art. 18
Abs. 4 BayWG own-risk rule added; new rule types (release-dependent, craft-type), new instruments (NP ordinances,
fish-protection districts), new gotchas 17 and 18, owner question 8.

**Still unverified, and why:** BayVGH 8 ZB 22.2082 outcome (not found in the portal or by search); whether the
Marienklause order and the 2005/2008 Wiesent ordinance are unchanged today (no newer text found, not proven absent);
BfN licence (server returned 403 to this session); EU Product Liability Directive text (EUR-Lex bot check); BayFiG
Art. 70 text (wrong portal ID); all other Länder (Bayern first); OSM and Overture tag handling; the OLG Koblenz, LG
München I and OGH summaries (search extracts only); whether an official central list of Bavarian Befahrungsregelungen
exists (none found on the LfU leisure pages; not proven absent; the StMUV was not searched).

**Readiness: still a Blocker for leads**, but with a concrete way out for a Bayern pilot. The legal frame (M1, M2,
M5, M8, M9) is now verified from primary texts. M3 is partly automatic: both national parks ban boating and their
polygons are open (CC BY 4.0). M4 and M11 remain hand work: no official machine-readable rule list exists, the DKV
database has no licence or API, and checked ordinances are PDFs with Fluss-km and non-scale maps. A seed for a
Bavarian rule table exists (the DKV 2018 list, about 110 Bavarian rows, reusable non-commercially with the source
named), to be checked against the ordinances one by one.
