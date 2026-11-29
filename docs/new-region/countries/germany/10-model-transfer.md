# Germany: model transfer (axis 10)

How the river-finder runnability model (NZ card v5, LightGBM) would move to Germany. Research only, 2026-11-29.
The NZ reference is [../new-zealand/10-model-transfer.md](../new-zealand/10-model-transfer.md). The generic playbook
for this axis is [../../10-model-transfer.md](../../10-model-transfer.md). Czechia shares basins and geology with
Germany, so see also [../czechia/10-model-transfer.md](../czechia/10-model-transfer.md).

**Research limits.** The shared web search budget ran out early, and WebFetch is blocked for most hosts. German label
counts and data details below come from prior knowledge and are marked **UNVERIFIED**. The known-runs, terrain, flow,
geology, dams and access/law axes should confirm them. **Verification pass, 2026-11-29 (network open):** the label
counts are now counted from the Rivermap CC BY-SA 4.0 extract and marked **[V 2026-11-29]**; details in
[03-known-runs.md](03-known-runs.md) and in the log at the end. Feature-parity rows (§4) were not part of this pass.

## 1. Summary

- **Labels:** the openly licensed set (Rivermap, CC BY-SA 4.0, no key needed) has **140 sections on 96 rivers in
  Germany**, 132 of them WW II+ (lower bound ≥ II-): Bayern 70 sections / 52 rivers, Baden-Württemberg 57 / 32,
  Sachsen 13 / 12, no other Land [V 2026-11-29]. (corrected 2026-11-29: was "probably in the low hundreds
  (~300-800; UNVERIFIED)"; that figure may describe the whole guide literature, which is not openly licensed.) The
  labels sit in the Allgäu and Bavarian Alps, the Bavarian Forest, Nordbayern (Frankenwald, Fichtelgebirge, Upper
  Palatinate), the Black Forest and the Erzgebirge / Saxon Switzerland. The Harz, Sauerland, Bergisches Land, Eifel and
  Thuringian Forest have **no** open labels [V 2026-11-29]. Touring rivers (*Flusswandern*) are far more numerous.
  Several classics run on dam releases (Oker, Wupper, Rur; UNVERIFIED), and many are under legal restrictions.
- **Class balance:** with the open labels, about **0.4 %** of domain reaches nationally and about 1 % in Bayern
  (estimate from the counted sections; reach density and sinuosity UNVERIFIED). The true runnable share is higher
  (DKV guides, unlisted runs), and about 10 % if touring rivers count (UNVERIFIED).
- **Feature parity:** a national 1 m terrain model (DGM1) exists, so T3 is possible where its water-body processing has
  been checked. Flood statistics are a patchwork: gauge MHQ plus Länder regionalisations. Geology is available
  nationally at 1:250k (BGR GÜK250) and must be harmonised.
- **Biggest shifts from NZ:** small upland creeks, which is where NZ has the fewest labels (39 boulder-garden and 481
  pool-drop reaches); the median German section is 4.4 km straight-line put-in to take-out [V 2026-11-29]; old
  Variscan and Mesozoic rocks; lower specific floods; snowmelt; very heavy regulation (weirs, diversions, small
  hydro); legal closures.
- **Recommended design:** labels first. Zero-shot with the harmonised NZ model is a check with an AOA map, not a
  product. Then train a pooled Central-European model (DE + CZ, with NZ at reduced weight), country-balanced and with
  river-level weights. Evaluate by leaving out one mountain region at a time and one country at a time (DE ↔ CZ). Use
  sub-basin folds. **Count check (§2.1):** Germany alone supports a test set and fine-tuning but not its own model
  (96 rivers < 100 training + 30 test); DE + CZ (149 rivers) passes on count.

## 2. Labels: availability and character

| region | examples (Rivermap sections [V 2026-11-29] unless marked) | character |
|---|---|---|
| Allgäu and Bavarian Alps (35 rivers: Allgäu 12, Alps 23) | Ostrach, Stillach, Breitach, Iller (Immenstadt), Gunzesrieder Ach, Weißach, Ammer (Scheibum), Halbammer, Loisach (Griesenschlucht), upper Isar, Rißbach, Walchen, Mangfall, Prien, Weißbach, Ramsauer Ache; Trettach not in Rivermap | Alpine snowmelt and rain; calcareous (Kalkalpen) and flysch; gorges and Klammen; some closures |
| Black Forest (30 rivers in BW, plus Argen and Untere Argen in Upper Swabia) | Wutach, Alb (3 sections), Murg, Wiese, Elz, Wilde Gutach, Schwarza, Steina, Wehra, Menzenschwander Alb, Rotbach / Höllenbach | granite and gneiss creeks; rain and snowmelt; nature-protection closures (UNVERIFIED) |
| Bavarian Forest (12 rivers) | Ilz, Wolfsteiner Ohe, Große Ohe (Steinklamm V+), Kleine Ohe, Reschbach, Saussbach, Erlau, Großer Regen, Teisnach; the Schwarzer Regen main stem has no section | crystalline (Bohemian Massif) boulder creeks, continuous with Šumava in Czechia |
| Nordbayern (5 rivers) | Waldnaab, Haßlach, Itz, Weißer Main, Selbitz (Höllental) | crystalline and slate uplands (Fichtelgebirge, Frankenwald) |
| Harz | **none in Rivermap**; Oker (dam release), Bode, Ilse, Ecker, Kalte/Warme Bode, Söse, Innerste (UNVERIFIED) | dam releases; national park and protection rules |
| Erzgebirge and Saxony (12 rivers) | Schwarzwasser, Pöhlbach, Schwarze Pockau, Natzschung, Zwickauer Mulde, Chemnitz, Müglitz, Gottleuba, Biela, Bahra, Wesenitz, Weiße Elster; Zschopau, Flöha, Wilde/Rote Weißeritz, Preßnitz not in Rivermap | spring snowmelt; on the Czech border (Krušné hory) |
| Sauerland, Bergisches Land, Eifel | **none in Rivermap**; Lenne, Wupper (dam release), Rur (dam release), Kall, Kyll, Lieser, Sieg, Agger, Ahr (UNVERIFIED) | rain runs and releases; the Ahr was reshaped by the 2021 flood |
| Artificial courses | Augsburg Eiskanal (OSM grade-3 canal [V 2026-11-29]), Markkleeberg, Hohenlimburg; none in the Rivermap extract | not natural reaches; exclude |

| source type | examples | notes |
|---|---|---|
| National federation | Deutscher Kanu-Verband (DKV) river guides (*Gewässerführer*, whitewater guides), Länder federations | copyrighted ("Kanu-Datenbank ... © Deutscher Kanu-Verband e.V." [V 2026-11-29]); app-only, no public API; extents as river km and bridges; WW grades per section (UNVERIFIED as fields) |
| Online community guides | Rivermap: public extract under CC BY-SA 4.0 (or ODbL), no key, 2,248 entries in Europe, 140 German sections [V 2026-11-29]; RiverApp shows Rivermap data; regional club pages | (corrected 2026-11-29: was "licence must be checked per dataset ... verified for a station page, not for sections"; the section licence is stated in the extract header and on reuse.php) |
| OSM | in Bayern: 198 graded ways, 85 % grade 0-1; 27 ways at grade 2 or more on about 11 natural rivers and 3 canals; 326 put-in / egress / hazard nodes; 115 rapids [V 2026-11-29] | a touring layer in Bayern, not a whitewater label source. Paddlers map rapids on known runs: never a feature |
| Printed regional guides | *Kajakparadies Nordalpen* (DKV-Verlag), DKV Gewässerführer volumes (V-s) | extents and grades only |

### 2.1 Label counts against the playbook thresholds [V 2026-11-29 for the counts]

Main 10 §3.1 asks for ≥ 30 test rivers in ≥ 10 independent sub-basins and ≥ 3 regions for a test set, 20-50 training
rivers plus a test set for fine-tuning, and ≥ 100 training + ≥ 30 test rivers for an own country model.

| label pool | rivers | test set (≥ 30, ≥ 10 sub-basins, ≥ 3 regions) | fine-tune (20-50 train + test) | own model (≥ 100 + ≥ 30) |
|---|---|---|---|---|
| Bayern only | 52 (13 sub-basins, 4 regions) | yes, if at least 30 of the 52 are held out | marginal (e.g. 20 train / 32 test) | no |
| Germany | 96 (about 24 sub-basins, 6 regions) | yes | yes (e.g. 50 / 46) | **no**: 96 < 130 |
| DE + CZ pooled | 149 (96 + 53 Czech rivers by `country` tag; no shared river names) | yes | yes | **yes on count** (e.g. 110 / 39), with ~19 rivers of slack |
| DE + CZ + NZ (reduced weight) | 149 + 195 NZ | yes (test on DE / CZ only) | yes | yes ("≥ 100 training rivers or pooled", main 10 §3.6) |

Caveats: the effective n is lower than the river count, because rivers cluster in a few sub-basins (Inn 14, Isar 9
and Ilz 7 rivers in Bayern). One source (Rivermap) and three Länder supply all German labels, so a region signature
is possible. Per-style and per-grade claims (≥ 30 rivers per stratum) are unchecked: reach types need the pipeline.
Germany-only fine-tuning leaves no rivers for a second test set.

Label policy questions specific to Germany:

- **Whitewater versus touring.** Touring guides cover thousands of km of grade I and "ZW" (*Zahmwasser*, flat water)
  rivers. NZ's class is grade 2+. Touring reaches should be left out of training (like NZ's "other reaches of known
  sections"), or form a separate class. They should not be positives. Rivermap has 8 German sections graded I-II
  [V 2026-11-29]; each of their rivers also has a WW II+ section.
- **Legal closures.** Many runs have seasonal or water-level restrictions or are closed in protected areas
  (UNVERIFIED specifics; access/law axis). The model predicts physical runnability. Store a legal flag and do not drop
  closed runs from the positives without the owner's decision.
- **Dam releases and diversions.** Release runs (Oker, Wupper, Rur; UNVERIFIED) and diverted reaches below small hydro
  (*Ausleitungsstrecken*, residual flow) have natural-flow features that are wrong. They need hydro flags (dams axis).
  In Bayern, Rivermap includes reaches below reservoirs and power stations, e.g. "Isarburg (Sylvensteinspeicher -
  Arzbach)" and "Wilde Gutach, Untere (Kraftwerk - Simonswald)" in BW [V 2026-11-29].
- **Weirs.** Touring and whitewater guides list weirs (*Wehre*) as portages or features. Weir drops can look like steps
  in the 1 m profile. The barrier layer belongs in the audit.
- **Border sections.** 13 German sections start or end in Austria or Switzerland, and 34 Bavarian sections carry
  Rivermap's `country = AT` [V 2026-11-29]. Assign country by polygon and use shared river keys.

## 3. Expected class balance

| domain | area (km²) | domain reaches (2.5 /km², NZ density) | positives | share |
|---|---|---|---|---|
| Germany, WW II+, open labels | 357,600 | ~0.9 M | 140 sections, 680 km straight-line [V 2026-11-29] × 1.2-1.4 sinuosity → ~800-950 km → ~3,300-3,800 reaches (4 /km) | **~0.4 %** |
| Bayern, WW II+, open labels | ~70,550 | ~176,000 | 70 sections, 300 km straight-line [V 2026-11-29] → ~360-420 km → ~1,400-1,700 reaches | **~0.8-1.0 %** |
| Germany, all WW II+ runs (guides) | same | same | 300-800 sections × 5-10 km → ~2,000-6,000 km → ~8,000-24,000 reaches (UNVERIFIED) | ~1-3 % |
| with touring rivers as positives | same | same | ~20,000+ km (UNVERIFIED) | **~10 %** |
| NZ (reference) | 268,000 | 667,796 | 14,699 | 2.2 % |

(corrected 2026-11-29: the first row was "300-800 sections" with ~1-3 %; that estimate is kept as the third row.)
Reach densities, sinuosity and the guide-wide counts are UNVERIFIED estimates. The north German lowland has many
reaches and almost no whitewater. A national AUC will look better than it is, so report results by region and
size-matched; the unlabelled runs (DKV, Harz, Sauerland) also make a low positive share look like low precision.

## 4. Feature parity (NZ v5 features)

| NZ feature(s) | needs | German source (UNVERIFIED) | parity | note |
|---|---|---|---|---|
| `maf`, `power`, `confine`, style strata | MAF-equivalent | MHQ (mean of annual maxima) at gauges in the Länder yearbooks; regionalised products per Land (e.g. Baden-Württemberg's LUBW "Abfluss-BW" with MQ/MHQ/HQ-T along the network); European and global reanalysis (EFAS/GloFAS) | **partial, patchwork** | check per Land whether MHQ comes from instantaneous peaks or daily means. Daily maxima understate peaks most on small creeks, which are the German runs. Flow/floods axis |
| DEM features (`gradient`, `ksn`, `knick`, `gorge`, `head`, `melton`, `h_to_w`, `valley_w`, `plateau`, `steep50`) | DEM | DGM1 (1 m, airborne LiDAR) from the Länder survey offices, open data in most or all Länder (UNVERIFIED by Land) | **yes** | the same 2 m routing as NZ v5 is possible; survey years and water-body treatment differ by Land |
| `x1_*` (10 features) | 1 m LiDAR sections | DGM1 | **yes, with checks** | water areas in DGM1 may be interpolated or flattened (UNVERIFIED by Land). `x1_b` and `x1_ffbf` partly measure water processing in NZ. Compare their distributions on matched reach types before using T3 |
| `hard_up`, `bed_hard` | resistant-rock list | BGR GÜK250 (1:250k national geology) | **yes after mapping** | map granite, gneiss, Variscan slate and greywacke, quartzite, volcanic rocks to the resistant class; flysch and Buntsandstein need a decision |
| `rockclass`, `rockgroup` | GNS categories | GÜK250 legend → GLiM-like classes | **no as is** | harmonise both sides; NZ "other" fallback is silent (`ml.py:971`) |
| `rock_age` | unit minimum age (Ma) | GÜK250 stratigraphy → Ma lookup | **yes, partly out of range** | Variscan basement (~300-400 Ma) and older; NZ positives are mostly on young rocks |
| `karst_bed`, `karst_up` | karst rocks | GÜK250 carbonates; BGR karst maps; WOKAM | yes | Swabian and Franconian Jura: dry valleys and sinking streams; Kalkalpen |
| hydro flags | scheme list | Länder hydropower registers, Marktstammdatenregister (UNVERIFIED), barrier atlas (AMBER) | needed, large | many small run-of-river plants with diverted reaches (dams axis) |
| typology (stratum, optional covariate) | — | LAWA river types (about 25 types; UNVERIFIED count): e.g. Alpine calcareous brooks, coarse silicate upland brooks, coarse carbonate upland brooks, upland rivers | **useful** | strata for "does the model find runs in every upland type", and a covariate check |
| channel modification (optional) | — | *Gewässerstrukturgüte* (hydromorphological condition, 7 classes; UNVERIFIED) | **useful** | flags channelised reaches that the DEM still sees as steep or confined |

Expected tier: **T2 nationally, T3 where DGM1 water processing is checked.** In NZ, T3 over T2 adds +0.0065
style × size. Germany's runs are small creeks, where bank and bed features may matter more (NZ cannot tell: it has few
creek labels).

## 5. Recommended training and evaluation design

| step | what | gate |
|---|---|---|
| 0 Class policy | positives = WW II+ natural-flow runs; touring = left out of training; dam-release = flagged, held out or a "regulated" class; artificial courses excluded; legal flag kept | written rule (owner) |
| 1 Labels | ≥ 100 rivers with put-in/take-out points from at least six mountain regions; placement audit (like rf-bl3). Rivermap gives 96 German rivers, all with both points, in 6 regions (Allgäu, Bavarian Alps, Bavarian Forest, Nordbayern, Black Forest, Erzgebirge) [V 2026-11-29]: 4 short alone, met with Czechia (§2.1) | < 15 % name-rule fallbacks |
| 2 Harmonised NZ | NZ features with the German flood definition, GLiM-like classes and the same DEM processing; NZ CV loss recorded | — |
| 3 Zero-shot check | harmonised NZ model on Germany; area of applicability (Meyer & Pebesma 2021), MESS, adversarial validation; evaluate on German labels against a German flood-only baseline by region and style | expect weak creek performance; do **not** publish unless it beats the local baseline on size-matched AUC by ≥ 0.10 inside the AOA |
| 4 Pooled model | DE + CZ (+ NZ at reduced weight), country-balanced and river-level weights, no country or region ids; hydro-diverted reaches out of training | — |
| 5 Evaluation | leave one mountain region out: Allgäu (12 rivers), Bavarian Alps (23), Bavarian Forest (12), Nordbayern (5), Black Forest (30), Erzgebirge-Saxony (12) [V 2026-11-29]; leave one country out (DE ↔ CZ); sub-basin folds; kNNDM check that the test distances match prediction distances. (corrected 2026-11-29: was "Alps, Black Forest, Bavarian Forest, Harz, Erzgebirge, Sauerland-Eifel"; the Harz and Sauerland-Eifel have no open labels) | ≥ 30 test rivers; style × size beats the local baseline by ≥ 0.05 |
| 6 Active learning | DKV clubs review diversified candidates; record not-runnable reaches (weirs, siphons, closed gorges) for precision | ≥ 50 audited candidates |
| 7 Calibrate and freeze | German pool quantiles; audited precision@k; frozen split (strata region × grade band) | card records tier, AOA, class policy |

Folds: never sea outlets. The Rhine, Danube, Elbe, Weser, Ems and Oder would each be one fold. Use sub-basins
(HydroBASINS level 7-8, or Länder basin codes; UNVERIFIED) and keep whole rivers together. Cross-border rivers must
use shared keys (Elbe/Labe; aliases) so that a Czech section and a German section of one river cannot fall in
different folds or sets. The same holds at the Austrian border: Rivermap calls the Bavarian Tiroler Achen "Kössener
Ache" [V 2026-11-29].

**Bayern: rivers per sub-basin** (Rivermap sections by polygon [V 2026-11-29]; basin assigned from river name and
coordinates, not yet checked against a basin layer):

| sub-basin | rivers | sections | rivers |
|---|---|---|---|
| Iller (Danube, right bank) | 6 | 8 | Iller, Breitach, Stillach, Ostrach, Ostertalbach, Gunzesrieder Ach |
| Lech | 1 | 1 | Vils (Pfronten); no section on the Lech itself |
| Isar (incl. Amper / Ammer, Loisach) | 9 | 14 | Isar, Ammer, Halbammer, Loisach, Rißbach, Fermersbach, Dürrach, Krottenbach, Walchen |
| Inn, main stem tributaries | 4 | 5 | Mangfall, Valepp, Thierseer Ache, Auerbach |
| Inn via Alz / Chiemsee | 6 | 6 | Prien, Grattenbach, Kössener Ache (Tiroler Achen), Mühlbach, Wössener Bach, Urschlauer Ache |
| Inn via Salzach / Saalach | 4 | 6 | Weißbach, Ramsauer Ache, Königsseer Ache, Almbach |
| Danube, left bank: Regen | 4 | 4 | Großer Regen, Asbach, Rothbach, Teisnach |
| Danube, left bank: Ilz | 7 | 9 | Ilz, Große Ohe, Kleine Ohe, Mitternacher Ohe, Wolfsteiner Ohe, Reschbach, Saussbach |
| Danube, left bank: Erlau, Naab | 2 | 3 | Erlau, Waldnaab |
| Main | 3 | 4 | Haßlach, Itz, Weißer Main |
| Elbe (Saale) | 1 | 1 | Selbitz |
| Rhine via Lake Constance (Allgäu west) | 5 | 9 | Weißach, Bolgenach, Obere Argen, Jugetach, Leiblach |
| **Bayern** | **52** | **70** | Inn total 14 rivers / 17 sections; Danube left bank 13 / 16 |

Outside Bayern (same method): Baden-Württemberg's 32 rivers drain mostly to the High and Upper Rhine (Wutach, Alb,
Wiese, Wehra, Elz-Dreisam, Murg-Acher), with the Breg (Danube) and the Argen (Lake Constance); Sachsen's 12 drain to
the Elbe directly (5), the Mulde (6) and the Weiße Elster (1). That gives Germany roughly 24 sub-basins with labels,
more than the 10 a test set needs, but 9 of Bayern's 13 sub-basins hold ≤ 6 rivers.

## 6. Risks

| risk | why it matters | mitigation |
|---|---|---|
| Label-space extrapolation | German runs are small creeks (median 4.4 km straight-line sections [V 2026-11-29]); NZ positives are big gorged rivers (median MAF 362 m³/s) | German labels for training; report by style |
| Label-source concentration | one open source, three Länder, 96 rivers; the Harz and Sauerland-Eifel have none [V 2026-11-29] | pool with CZ; ask the DKV; report by region; no region ids |
| Flood definition patchwork | the top NZ feature; each Land may use another statistic | one definition nationally (instantaneous MHQ or a corrected reanalysis); gauge check |
| Heavy regulation | weirs, small hydro diversions, reservoirs; Europe has > 1 million barriers (Belletti et al. 2020, UNVERIFIED here) | barrier and hydro layers; audit exclusion |
| Legal closures | runs exist but cannot be paddled | legal flag; owner's policy |
| Touring labels | thousands of km of grade I | class policy; left out, not positive |
| LiDAR water processing | x1 features partly measure it | distribution checks; T2 fallback |
| Snowmelt and seasonality | Alpine and upland runs run in spring | regime feature later (flow/rainfall axes) |
| Karst | Jura: sinking streams, dry valleys | `karst_up`; audit |
| Channel change after floods | Ahr 2021: the DEM and the guides may describe different channels | survey year vs guide date |
| OSM documentation density | paddler-mapped rapids leak labels; in Bayern OSM grades are mostly touring (85 % grade 0-1) [V 2026-11-29] | keep OSM out of features |
| Cross-border catchments | Rhine and Inn from the Alps, Elbe from Czechia, Moselle from France; 13 German sections cross the border [V 2026-11-29] | full upstream areas; `truncated` flag |

## 7. Open questions for the owner

1. Positive class: WW II+ only, or WW I and touring too?
2. Legally closed runs: positive (physically runnable) or excluded?
3. Dam-release runs (Oker, Wupper, Rur): positive, held out, or "regulated"?
4. One Central-European model (DE + CZ) or separate cards per country? (Germany alone has 96 open-label rivers,
   short of the 130 an own model needs; DE + CZ has 149.)
5. Which flood definition, given the Länder patchwork?
6. Can DKV or Länder federations provide section data under a licence that allows storing extents and grades?
7. Use DGM1 x1 features (T3), or stay at T2 until water processing has been compared with NZ?
8. Is a Bayern-only pilot to be evaluated (52 rivers: enough for a test set, not for training), or the pilot run on
   all three Länder with labels? (new)

## 8. Sources (accessed 2026-11-29)

Verified by web search in this session:

- Meyer & Pebesma (2021), area of applicability: https://arxiv.org/abs/2005.07939
- Linnenbrink et al. (2024), kNNDM: https://gmd.copernicus.org/articles/17/5897/2024/
- Roberts et al. (2017), block CV: https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf
- Carolli et al., rafting suitability in a hydropower-regulated Alpine river (Noce, Italy):
  https://pubmed.ncbi.nlm.nih.gov/27887836/
- Zinke et al. (2018), optimum kayak flows in Western Norway (stream power and MAF for European runs):
  https://doi.org/10.3390/w10121761
- RiverApp / RiverMap (CC-BY-SA 4.0 credit on station pages): https://www.riverapp.net/en
- Linke et al. (2019), HydroATLAS: https://pmc.ncbi.nlm.nih.gov/articles/PMC6901482/

Opened in the verification pass ([V 2026-11-29]):

- Rivermap CC BY-SA 4.0 extract (2,248 entries, header date 2026-11-28): https://rivermap.org/public/CC-BY-SA-4.0/extract.json ;
  licences https://rivermap.org/reuse.php , https://rivermap.org/rcd.php ; region index https://rivermap.org/mobile/
- Länder outlines for the polygon assignment: https://github.com/isellsoap/deutschlandGeoJSON (`2_bundeslaender/3_mittel.geo.json`)
- OSM in Bayern: Overpass at https://maps.mail.ru/osm/tools/overpass/api/interpreter , OSM base 2026-11-29T18:45:45Z
- DKV / canua: https://canua.info/de/canua-app-features.html ; https://canua.info/de/kanu-app-faq.html
- Full source list: [03-known-runs.md §7](03-known-runs.md)

From knowledge, not re-verified (UNVERIFIED):

- AdV / Länder survey offices, DGM1 open data; BGR GÜK250 geology; Deutsches Gewässerkundliches Jahrbuch (MHQ);
  LUBW Abfluss-BW; LAWA river typology (Pottgiesser & Sommerhäuser) and Gewässerstrukturgüte; Deutscher Kanu-Verband
  river guides.
- Belletti, B. et al. (2020). More than one million barriers fragment Europe's rivers. *Nature* 588: 436-441 (AMBER).
- Hartmann & Moosdorf (2012), GLiM; Chen et al. (2017), WOKAM.
- NZ baseline and methods: [../new-zealand/10-model-transfer.md](../new-zealand/10-model-transfer.md),
  [../../10-model-transfer.md](../../10-model-transfer.md).

## Verification log (2026-11-29)

**Checked (14 facts).** Label counts by Land, grade band and river (from the Rivermap extract, Länder by polygon);
section lengths (straight-line, put-in to take-out); regions with labels; Czech counts for pooling (same extract,
`country` tag); Bayern sub-basin tallies (name and coordinates); OSM grades in Bayern (one Overpass query); the
section licence; dam-regulated sections in the extract; border sections.

**Changed:** the label count (~300-800 sections UNVERIFIED → 140 sections, 96 rivers [V]); the class-balance row
(~1-3 % → ~0.4 % for open labels; the guide-wide estimate kept as UNVERIFIED); the regions with labels (the Harz and
Sauerland-Eifel have none; removed from the LORO list); the Rivermap licence note (verified for sections). Added
§2.1 (counts against the thresholds), the Bayern sub-basin table and a label-concentration risk.

**Answers to the pass's questions:** Germany alone reaches ≥ 30 test rivers (96 available, about 24 sub-basins,
6 regions) but **not** ≥ 100 training + ≥ 30 test (96 < 130). Bayern alone supports a test set only (52 rivers in
13 sub-basins). A pooled DE + CZ model reaches both thresholds on count (149 rivers), with little slack and a lower
effective n.

**Still unverified, and why:** all of §4 (feature parity; outside this pass); the guide-wide count of German WW II+
runs (DKV data is app-only and copyrighted; kanu.de forbids crawlers); dam-release runs (no calendar found; operators
outside Bayern not opened); per-style counts (need reach types from the pipeline, not run); the basin assignment
(needs a basin layer, not loaded); Czech sections tagged AT or SK near the border (not checked by polygon).

**Readiness: Blocker → Workable with gaps** for a German test set and for a pooled DE + CZ model: the labels exist,
are openly licensed and need no key. **Still a Blocker for a Germany-only country model** (4 rivers short) and until
the owner fixes M1 (class policy) and the placement audit for M2 has been run.
