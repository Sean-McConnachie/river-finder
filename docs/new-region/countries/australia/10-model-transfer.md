# Australia: model transfer (axis 10)

How the river-finder runnability model (NZ card v5, LightGBM) would move to Australia. Research only, 2026-11-29.
The NZ reference is [../new-zealand/10-model-transfer.md](../new-zealand/10-model-transfer.md). The generic playbook
for this axis is [../../10-model-transfer.md](../../10-model-transfer.md).

**Research limits.** The shared web search budget ran out early in this research, and WebFetch is blocked for most
hosts. Australian label counts and data details below come from prior knowledge and are marked **UNVERIFIED**. The
known-runs, terrain, flow and geology axes should confirm them.

## 1. Summary

- **Labels:** probably a few hundred whitewater sections (~150-300 grade 2+; UNVERIFIED). They are concentrated in
  western and central Tasmania, the Victorian and NSW Alps (Snowy Mountains), the NSW northern tablelands escarpment
  and the North Queensland wet tropics. Many are dam-release or flood runs. The grade scale is the International scale,
  as in NZ.
- **Class balance:** extreme if the whole continent is the domain (~0.02-0.05 % positive reaches). Around 0.5-1 % if
  the domain is restricted to the humid east and Tasmania (UNVERIFIED estimates, §3).
- **Feature parity:** the feasible tier is T2 (terrain + harmonised geology, no 1 m sections) on a ~30 m national DEM.
  The 1 m section features are possible only where LiDAR exists. There is no MAF equivalent with NZ's definition: it
  has to be derived from ARR 2019 regional flood estimates (RFFE) or a global reanalysis (UNVERIFIED details).
- **Biggest shifts from NZ:** aridity and extreme flow variability; old cratonic and sedimentary rocks; lower relief; a
  30 m DEM; heavy regulation in the Murray-Darling and Snowy schemes; dam-release positives.
- **Recommended design:** declare a restricted paddling domain. Rebuild NZ at 30 m with the same flood product and
  geology classes. Run zero-shot with an AOA map (Tasmania west is the likeliest overlap). Evaluate on all Australian
  labels against a local flood-only baseline. Then train a pooled NZ + AU model with country-balanced weights,
  evaluated leave-one-country-out and by state. Fine-tune once there are ≥ 20-50 Australian training rivers.

## 2. Labels: availability and character

| region (state) | typical runs (examples; UNVERIFIED list) | character |
|---|---|---|
| Tasmania west and central | Franklin, Gordon, Collingwood, Picton, Huon, Mersey, Forth, Leven, South Esk (Cataract Gorge) | wilderness multi-day expeditions (World Heritage area), flood and rain runs, some dam-release (Mersey, South Esk); terrain most like NZ West Coast and Fiordland |
| Victoria (Alps, Gippsland) | Mitta Mitta (Dartmouth release), Kiewa, Thomson (release), Mitchell, Big River, King, Howqua, Snowy (Vic) | snowmelt and rain; dam releases |
| NSW (Snowy Mountains, tablelands, escarpment) | Snowy (environmental releases), Tumut, Murray upper, Thredbo, Goobarragandra, Shoalhaven, Kangaroo, Nymboida, Mann, Clarence, Gwydir (Copeton release) | rain and release; commercial rafting on Nymboida and Gwydir (UNVERIFIED current status) |
| North Queensland wet tropics | Tully (Koombooloomba release, commercial rafting), Barron, North Johnstone, Russell | monsoon season; dam-release commercial runs; heli/expedition creeks |
| WA, SA, ACT, NT | Avon (Avon Descent), Murray (WA), Collie; Murrumbidgee (ACT); very few elsewhere | seasonal, low gradient mostly |

| source type | examples (UNVERIFIED) | notes |
|---|---|---|
| State canoe/paddle bodies and clubs | Paddle Australia and state bodies (Paddle Victoria, Paddle NSW, Canoe Tasmania / Tasmanian clubs), club trip reports | content and licence vary; extents often written as road names |
| Commercial rafting operators | Tully, Nymboida, Franklin expeditions, Mitta Mitta | well-known put-ins; dam-release runs |
| Multi-country apps | RiverApp / RiverMap (RiverApp lists > 4,000 whitewater sections across Europe, North America, Australia and NZ; data credited CC-BY-SA 4.0) | verified as a claim on RiverApp; the Australian share is unknown |
| OSM whitewater tags | sections, rapids, put-ins and egress points | count unknown (Overpass blocked from this session) |
| Printed guides | Australian whitewater guidebooks (titles UNVERIFIED) | copyright; extents and grades only |

Expected label problems:

- **Dam-release runs** (Tully, Mitta Mitta, Thomson, Gwydir, Snowy, Mersey; UNVERIFIED list) are positives whose natural
  flood statistic is wrong. NZ precedent: the Wairoa and 13 `dam_release` sections. They need hydro flags (dams axis)
  and probably a "regulated" class or `held_out`.
- **Wilderness expedition rivers** (Franklin, Gordon) are long (tens of km). In NZ a river can contribute up to 938
  reaches, so a few expeditions would dominate a reach-weighted model. Use river-level weights.
- **Geographic concentration.** Most labels sit in Tasmania and the south-east highlands. Folds and leave-one-region-out
  (LORO) by state will have few test rivers per region (NZ: regions with 4-5 rivers give unstable recall).

## 3. Expected class balance

Method: domain reaches ≈ NZ density (2.5 reaches ≥ 2 km² per km² of land on a DEM network, 250 m reaches) × area. A
DEM network has a channel wherever the drainage area is ≥ 2 km², whether or not water flows there. Positive reaches ≈
sections × length / 250 m.

| domain | area (km²) | domain reaches | positives (150-300 sections × 10-15 km) | share |
|---|---|---|---|---|
| whole continent + Tasmania | 7.69 M | ~19 M | ~6,000-18,000 | **~0.03-0.09 %** |
| humid east + Tasmania (e.g. the eastern highlands and wet coast; area UNVERIFIED, ~0.6-0.9 M km²) | ~0.75 M | ~1.9 M | same | **~0.3-1 %** |
| NZ (reference) | 0.268 M | 667,796 | 14,699 | 2.2 % |

All Australian numbers are UNVERIFIED estimates. At continental scale the background is mostly dry channels that any
model separates easily. Plain AUC would be very high and meaningless, and "top 10 % of background" would be a huge,
mostly irrelevant set.

## 4. Feature parity (NZ v5 features)

| NZ feature(s) | needs | Australian source (UNVERIFIED) | parity | note |
|---|---|---|---|---|
| `maf`, `power`, `confine`, style strata | MAF-equivalent (NZ: H&C 2018 mean annual flood per REC1 reach) | ARR 2019 RFFE (regional flood quantiles by AEP for ungauged catchments); Bureau of Meteorology gauges; global reanalysis (GloFAS, GRADES) | **partial** | RFFE gives AEP quantiles, so MAF must be interpolated (MAF ≈ 2.33-year flood under Gumbel; an assumption). Australian floods are much more variable, so MAF says less about typical flow than in NZ. Check RFFE coverage in the arid zone. Flow/floods axis |
| `gradient`, `ksn`, `knick`, `gorge`, `head`, `melton`, `h_to_w`, `valley_w`, `plateau` | DEM | 1-arcsec (~30 m) national DEM-H (SRTM-derived); LiDAR-derived 1-5 m DEMs in ELVIS for many areas | **yes at 30 m; better in LiDAR blocks** | NZ was trained at 2 m routing (v5) or 8 m (v1-v4). Every feature changes with cell size, so NZ must be rebuilt at the same resolution. SRTM is a surface model in forest (canopy), and the project rule is "route flow on DEMs only, never DSMs": check DEM-H's vegetation removal (terrain axis) |
| `steep50` | ≤ 10 m cells | LiDAR blocks only | **no nationally** | a 50 m window on 30 m cells is under two cells |
| `x1_*` (10 features) | 1 m LiDAR sections | ELVIS LiDAR (patchy; wilderness Tasmania coverage UNVERIFIED) | **no nationally** | use the gbm_terrain-type recipe (T2). NZ cost of dropping x1: −0.0065 style × size |
| `hard_up`, `bed_hard` | resistant-rock list | Geoscience Australia 1:1M surface geology; state 1:250k maps | **yes after mapping** | NZ's list (`context.HARD_ROCKGROUPS`) has NZ terms; map Australian lithologies to GLiM-like classes |
| `rockclass`, `rockgroup` | GNS categories | the same, harmonised | **no as is** | unseen categories become "other" silently (`ml.py:971`); harmonise on both sides |
| `rock_age` | unit minimum age (Ma) | GA age fields | **yes, out of range** | Australian rocks reach > 1,000 Ma; NZ's are mostly young. Trees predict a constant beyond the training range |
| `karst_bed`, `karst_up` | karst rocks | GA lithology; WOKAM | yes | Tasmanian karst (Mole Creek, Junee-Florentine; UNVERIFIED) where rivers sink |
| hydro flags (audit, labels) | scheme list | Snowy Hydro, Hydro Tasmania, Murray-Darling storages, Tully/Koombooloomba | needed | dams axis |
| typology (optional stratum) | — | River Styles (NSW statewide; Brierley & Fryirs framework); GloRiC globally | optional | River Styles is an Australian geomorphic classification, good for checking style coverage |

Expected tier: **T2 nationally** (terrain + harmonised geology on ~30 m), T3 only inside LiDAR blocks. Do not mix
resolutions inside one model without a resolution feature.

## 5. Recommended training and evaluation design

| step | what | gate |
|---|---|---|
| 0 Class and domain | positives = grade 2+ natural or regulated runs (owner's policy on dam-release); domain = a declared humid and upland region (climate or flood threshold), plus Tasmania | written rule; share of labels inside the domain ≥ 95 % |
| 1 Harmonised NZ | rebuild NZ features at ~30 m with the same flood product and geology classes; re-run `ml cv` | record the NZ loss against `gbm_xsec` 0.826 style × size |
| 2 Zero-shot | score the Australian domain with the harmonised NZ model; area of applicability (Meyer & Pebesma 2021); MESS per feature; adversarial validation NZ vs AU | AOA share of domain reaches and of labelled reaches |
| 3 Evaluate | every Australian label as test: AUC, size-matched, style × size, recall@10 %, by state and style, against an Australian flood-only baseline | ≥ 30 test rivers in ≥ 3 states; beats the local baseline on size-matched AUC by ≥ 0.10 to publish an AOA-masked map |
| 4 Active learning | paddlers review top and uncertain candidates in the AOA (Tasmania first), diversified by sub-basin; record not-runnable too | ≥ 50 reviewed candidates for a precision estimate |
| 5 Pooled / fine-tune | NZ + AU with country-balanced and river-level weights, no country id; leave-one-country-out (LOCO) + within-AU sub-basin CV; compare with LightGBM warm start from the NZ booster | ≥ 20-50 AU training rivers |
| 6 Calibrate and freeze | Australian pool quantiles; audited precision@k; frozen AU split (strata state × grade band) | card records domain, tier, AOA |

Folds: not sea outlets. The Murray-Darling (~1 M km², UNVERIFIED) would be one fold. Use sub-basins (HydroBASINS level
7-8 or national basin units, UNVERIFIED) with whole rivers kept together. LORO units: states, with Tasmania split
west and east, or drainage divisions.

## 6. Risks

| risk | why it matters | mitigation |
|---|---|---|
| Arid background inflates every metric | millions of dry channels | restricted domain; size-matched and style × size AUC; per-climate strata |
| Flood statistic mismatch | MAF is NZ's top feature (30 % gain); Australian MAF from AEP quantiles or reanalysis has another definition | the same product on the NZ side (step 1); gauge check |
| Flow variability | Australian rivers have very high inter-annual variability (UNVERIFIED magnitude); MAF poorly represents runnable flows | regime feature later (flow and rainfall axes) |
| 30 m DEM | gradient, gorge and valley widths blur; steep creeks are missed; possible canopy bias | retrain NZ at 30 m; LiDAR blocks as a check set |
| Old rocks and other lithologies | `rock_age` and categories out of the NZ range | harmonised classes; clip age |
| Regulation | Snowy scheme, Murray-Darling storages, Hydro Tasmania: diverted reaches look like big rivers | hydro flags; exclude diverted reaches from audits |
| Dam-release positives | Tully, Mitta Mitta and others run on releases | label policy; flags |
| Label concentration | few states, few independent basins | river-level weights; LORO by state; report n rivers per region |
| Wilderness access bias | the Franklin is documented because it is famous; other SW Tasmanian rivers are unlisted | bias-covariate training (Warton et al. 2013) as an owner's decision |
| Karst sinks | rivers disappear underground in Tasmanian karst | `karst_up` and the audit |

## 7. Open questions for the owner

1. Which domain rule: climate (aridity index), flood size, or named regions (Tasmania + eastern highlands + wet
   tropics)?
2. Are dam-release runs (Tully, Mitta Mitta) positives, held out, or a "regulated" class?
3. Which flood product, given that NZ must be rebuilt with the same one for a pooled model?
4. Is a 30 m transfer acceptable, or should Australia wait for LiDAR coverage of the paddling regions?
5. Who can review candidates in Tasmania and the Alps (clubs, guides), and how are their answers licensed?
6. Should Tasmania go first as a pilot within the pilot, since it is the region most like NZ?

## 8. Sources (accessed 2026-11-29)

Verified by web search in this session:

- Meyer & Pebesma (2021), area of applicability: https://arxiv.org/abs/2005.07939
- Warton, Renner & Ramp (2013), observer-bias covariates (case study in the Blue Mountains near Sydney):
  https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3832482/
- Phillips et al. (2009), target-group background: https://www.whoi.edu/cms/files/Phillips_EcolApp_2009_53454.pdf
- Elith, Kearney & Phillips (2010), MESS (cane toad in Australia):
  https://methodsblog.com/2020/05/20/10th-anniversary-the-art-of-modelling-range-shifting-species/
- Linke et al. (2019), HydroATLAS / RiverATLAS: https://pmc.ncbi.nlm.nih.gov/articles/PMC6901482/
- Ouellet Dallaire et al. (2019), GloRiC: https://iopscience.iop.org/article/10.1088/1748-9326/aad8e9
- RiverApp (sections across Europe, North America, Australia, NZ; RiverMap data CC-BY-SA 4.0):
  https://www.riverapp.net/en
- American Whitewater, International Scale of River Difficulty:
  https://americanwhitewater.org/resources/repository/Scale%20of%20River%20Difficulty%20Safety%20Code%202024.pdf

From knowledge, not re-verified (UNVERIFIED):

- Geoscience Australia / ELVIS elevation portal (LiDAR and 1-arcsec DEM-H, Gallant et al. 2011).
- Australian Rainfall and Runoff 2019 (Ball et al.), Regional Flood Frequency Estimation model.
- Bureau of Meteorology Australian Hydrological Geospatial Fabric (Geofabric); Hydrologic Reference Stations.
- Geoscience Australia 1:1 million surface geology of Australia.
- Brierley, G. & Fryirs, K. (2005). *Geomorphology and River Management: Applications of the River Styles Framework*;
  NSW River Styles spatial dataset.
- Chen et al. (2017), WOKAM; Hartmann & Moosdorf (2012), GLiM.
- NZ baseline and methods: [../new-zealand/10-model-transfer.md](../new-zealand/10-model-transfer.md),
  [../../10-model-transfer.md](../../10-model-transfer.md).
