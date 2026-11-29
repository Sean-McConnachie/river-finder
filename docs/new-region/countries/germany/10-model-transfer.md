# Germany: model transfer (axis 10)

How the river-finder runnability model (NZ card v5, LightGBM) would move to Germany. Research only, 2026-11-29.
The NZ reference is [../new-zealand/10-model-transfer.md](../new-zealand/10-model-transfer.md). The generic playbook
for this axis is [../../10-model-transfer.md](../../10-model-transfer.md). Czechia shares basins and geology with
Germany, so see also [../czechia/10-model-transfer.md](../czechia/10-model-transfer.md).

**Research limits.** The shared web search budget ran out early, and WebFetch is blocked for most hosts. German label
counts and data details below come from prior knowledge and are marked **UNVERIFIED**. The known-runs, terrain, flow,
geology, dams and access/law axes should confirm them.

## 1. Summary

- **Labels:** whitewater (WW II+) sections probably number in the low hundreds (~300-800; UNVERIFIED). They are in the
  Bavarian and Allgäu Alps and the uplands (Mittelgebirge): Black Forest, Bavarian Forest, Harz, Erzgebirge,
  Fichtelgebirge and Frankenwald, Thuringian Forest, Sauerland, Bergisches Land, Eifel. Touring rivers
  (*Flusswandern*) are far more numerous. Several classics run on dam releases (Oker, Wupper, Rur; UNVERIFIED), and
  many are under legal restrictions.
- **Class balance:** about 1-3 % of domain reaches for WW II+, and about 10 % if touring rivers count (UNVERIFIED).
- **Feature parity:** a national 1 m terrain model (DGM1) exists, so T3 is possible where its water-body processing has
  been checked. Flood statistics are a patchwork: gauge MHQ plus Länder regionalisations. Geology is available
  nationally at 1:250k (BGR GÜK250) and must be harmonised.
- **Biggest shifts from NZ:** small upland creeks, which is where NZ has the fewest labels (39 boulder-garden and 481
  pool-drop reaches); old Variscan and Mesozoic rocks; lower specific floods; snowmelt; very heavy regulation (weirs,
  diversions, small hydro); legal closures.
- **Recommended design:** labels first. Zero-shot with the harmonised NZ model is a check with an AOA map, not a
  product. Then train a pooled Central-European model (DE + CZ, with NZ at reduced weight), country-balanced and with
  river-level weights. Evaluate by leaving out one mountain region at a time and one country at a time (DE ↔ CZ). Use
  sub-basin folds.

## 2. Labels: availability and character

| region | examples (UNVERIFIED) | character |
|---|---|---|
| Allgäu and Bavarian Alps | Ostrach, Trettach, Stillach, Breitach, upper Iller, Ammer (Ammerschlucht), Loisach, upper Isar | Alpine snowmelt and rain; calcareous (Kalkalpen) and flysch; gorges; some closures |
| Black Forest | Wutach, Alb, Murg, Wiese, Elz, Gutach | granite and gneiss creeks; rain and snowmelt; nature-protection closures (UNVERIFIED) |
| Bavarian Forest | Ilz, Wolfsteiner Ohe, Große Ohe, Schwarzer Regen, Erlau | crystalline (Bohemian Massif) boulder creeks, continuous with Šumava in Czechia |
| Harz | Oker (dam release), Bode, Ilse, Ecker, Kalte/Warme Bode, Söse, Innerste | dam releases; national park and protection rules |
| Erzgebirge and Saxony | Zschopau, Flöha, Schwarzwasser, Wilde/Rote Weißeritz, Müglitz, Pöhlbach, Preßnitz, Schwarze Pockau | spring snowmelt; on the Czech border (Krušné hory) |
| Sauerland, Bergisches Land, Eifel | Lenne, Wupper (dam release), Rur (dam release), Kall, Kyll, Lieser, Sieg, Agger, Ahr | rain runs and releases; the Ahr was reshaped by the 2021 flood |
| Artificial courses | Augsburg Eiskanal, Markkleeberg, Hohenlimburg, others | not natural reaches; exclude |

| source type | examples (UNVERIFIED) | notes |
|---|---|---|
| National federation | Deutscher Kanu-Verband (DKV) river guides (*Gewässerführer*, whitewater guides), Länder federations | copyrighted; extents as river km and bridges; WW grades per section |
| Online community guides | RiverMap (RiverApp shows RiverMap data as CC-BY-SA 4.0; verified for a station page, not for sections), regional club pages | licence must be checked per dataset |
| OSM | whitewater sections, rapids, put-in and egress points | probably dense in Germany; count unknown (Overpass blocked). Paddlers map rapids on known runs: never a feature |
| Printed regional guides | Alpine and Mittelgebirge kayak guides (titles UNVERIFIED) | extents and grades only |

Label policy questions specific to Germany:

- **Whitewater versus touring.** Touring guides cover thousands of km of grade I and "ZW" (*Zahmwasser*, flat water)
  rivers. NZ's class is grade 2+. Touring reaches should be left out of training (like NZ's "other reaches of known
  sections"), or form a separate class. They should not be positives.
- **Legal closures.** Many runs have seasonal or water-level restrictions or are closed in protected areas
  (UNVERIFIED specifics; access/law axis). The model predicts physical runnability. Store a legal flag and do not drop
  closed runs from the positives without the owner's decision.
- **Dam releases and diversions.** Release runs (Oker, Wupper, Rur; UNVERIFIED) and diverted reaches below small hydro
  (*Ausleitungsstrecken*, residual flow) have natural-flow features that are wrong. They need hydro flags (dams axis).
- **Weirs.** Touring and whitewater guides list weirs (*Wehre*) as portages or features. Weir drops can look like steps
  in the 1 m profile. The barrier layer belongs in the audit.

## 3. Expected class balance

| domain | area (km²) | domain reaches (2.5 /km², NZ density) | positives | share |
|---|---|---|---|---|
| Germany, WW II+ | 357,600 | ~0.9 M | 300-800 sections × 5-10 km → ~2,000-6,000 km → ~8,000-24,000 reaches | **~1-3 %** |
| with touring rivers as positives | same | same | ~20,000+ km (UNVERIFIED) | **~10 %** |
| NZ (reference) | 268,000 | 667,796 | 14,699 | 2.2 % |

All German figures are UNVERIFIED estimates. The north German lowland has many reaches and almost no whitewater. A
national AUC will look better than it is, so report results by region and size-matched.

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
| 1 Labels | ≥ 100 rivers with put-in/take-out points from at least six mountain regions; placement audit (like rf-bl3) | < 15 % name-rule fallbacks |
| 2 Harmonised NZ | NZ features with the German flood definition, GLiM-like classes and the same DEM processing; NZ CV loss recorded | — |
| 3 Zero-shot check | harmonised NZ model on Germany; area of applicability (Meyer & Pebesma 2021), MESS, adversarial validation; evaluate on German labels against a German flood-only baseline by region and style | expect weak creek performance; do **not** publish unless it beats the local baseline on size-matched AUC by ≥ 0.10 inside the AOA |
| 4 Pooled model | DE + CZ (+ NZ at reduced weight), country-balanced and river-level weights, no country or region ids; hydro-diverted reaches out of training | — |
| 5 Evaluation | leave one mountain region out (Alps, Black Forest, Bavarian Forest, Harz, Erzgebirge, Sauerland-Eifel, ...); leave one country out (DE ↔ CZ); sub-basin folds; kNNDM check that the test distances match prediction distances | ≥ 30 test rivers; style × size beats the local baseline by ≥ 0.05 |
| 6 Active learning | DKV clubs review diversified candidates; record not-runnable reaches (weirs, siphons, closed gorges) for precision | ≥ 50 audited candidates |
| 7 Calibrate and freeze | German pool quantiles; audited precision@k; frozen split (strata region × grade band) | card records tier, AOA, class policy |

Folds: never sea outlets. The Rhine, Danube, Elbe, Weser, Ems and Oder would each be one fold. Use sub-basins
(HydroBASINS level 7-8, or Länder basin codes; UNVERIFIED) and keep whole rivers together. Cross-border rivers must
use shared keys (Elbe/Labe; aliases) so that a Czech section and a German section of one river cannot fall in
different folds or sets.

## 6. Risks

| risk | why it matters | mitigation |
|---|---|---|
| Label-space extrapolation | German runs are small creeks; NZ positives are big gorged rivers (median MAF 362 m³/s) | German labels for training; report by style |
| Flood definition patchwork | the top NZ feature; each Land may use another statistic | one definition nationally (instantaneous MHQ or a corrected reanalysis); gauge check |
| Heavy regulation | weirs, small hydro diversions, reservoirs; Europe has > 1 million barriers (Belletti et al. 2020, UNVERIFIED here) | barrier and hydro layers; audit exclusion |
| Legal closures | runs exist but cannot be paddled | legal flag; owner's policy |
| Touring labels | thousands of km of grade I | class policy; left out, not positive |
| LiDAR water processing | x1 features partly measure it | distribution checks; T2 fallback |
| Snowmelt and seasonality | Alpine and upland runs run in spring | regime feature later (flow/rainfall axes) |
| Karst | Jura: sinking streams, dry valleys | `karst_up`; audit |
| Channel change after floods | Ahr 2021: the DEM and the guides may describe different channels | survey year vs guide date |
| OSM documentation density | paddler-mapped rapids leak labels | keep OSM out of features |
| Cross-border catchments | Rhine and Inn from the Alps, Elbe from Czechia, Moselle from France | full upstream areas; `truncated` flag |

## 7. Open questions for the owner

1. Positive class: WW II+ only, or WW I and touring too?
2. Legally closed runs: positive (physically runnable) or excluded?
3. Dam-release runs (Oker, Wupper, Rur): positive, held out, or "regulated"?
4. One Central-European model (DE + CZ) or separate cards per country?
5. Which flood definition, given the Länder patchwork?
6. Can DKV or Länder federations provide section data under a licence that allows storing extents and grades?
7. Use DGM1 x1 features (T3), or stay at T2 until water processing has been compared with NZ?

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

From knowledge, not re-verified (UNVERIFIED):

- AdV / Länder survey offices, DGM1 open data; BGR GÜK250 geology; Deutsches Gewässerkundliches Jahrbuch (MHQ);
  LUBW Abfluss-BW; LAWA river typology (Pottgiesser & Sommerhäuser) and Gewässerstrukturgüte; Deutscher Kanu-Verband
  river guides.
- Belletti, B. et al. (2020). More than one million barriers fragment Europe's rivers. *Nature* 588: 436-441 (AMBER).
- Hartmann & Moosdorf (2012), GLiM; Chen et al. (2017), WOKAM.
- NZ baseline and methods: [../new-zealand/10-model-transfer.md](../new-zealand/10-model-transfer.md),
  [../../10-model-transfer.md](../../10-model-transfer.md).
