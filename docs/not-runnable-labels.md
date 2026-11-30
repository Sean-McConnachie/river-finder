# Known not-runnable stretches (rf-zmy.6, rf-hyg.14, 2026-11-30)

New Zealand had no labelled not-runnable reaches, so the models' precision could not be measured
([new-region/10-model-transfer.md](new-region/10-model-transfer.md) §2 and §3.3;
[new-region/03-known-runs.md](new-region/03-known-runs.md) §3.5). This note describes a first set of known
not-runnable stretches (portages and spots that nobody runs), built from sources the project already uses. The set
is used to **measure** the models. It is **not** used for training. The map draws the stretches red.

Result in short: only **3 stretches (4 reaches of 2 km² or more)** could be placed. The guides name 15 more
compulsory or un-run spots, but they give no place for them. The OpenStreetMap portages could not be fetched. The
numbers below are therefore anecdotes, not a precision estimate.

## Files and commands

| what | where |
|---|---|
| code | `src/river_finder/nogo.py` (sources, guide-text reader, placement, labels file, audit, metrics) |
| labels (reviewed, versioned) | `labels/not_runnable.toml`: `[[section]]` entries in the `known_runs.toml` layout, `status = "not_runnable"`, with provenance (`source`, `record`, `url`, `snippet`, `summary`, `retrieved`, `coords`, `method`, `reviewed`) |
| loader | `labels.load_not_runnable`; `nogo.all_not_runnable` adds any `not_runnable` run label (none in NZ) |
| placement audit | [audits/not-runnable-2026-11.md](audits/not-runnable-2026-11.md) (written by the build) |
| metrics | `models.evaluate` (`not_runnable` block per card and split) and `models.evaluate_all` (`not_runnable` at the top of `models/evaluations-1m.json`, with `cv`: every recipe's out-of-fold scores) |
| map | `<region>_nogo.json` (`webdata.write_nogo`), `web/pages/map/51-nogo.js`, river details in `60-detail.js` |
| ML page | Registry tab: three columns per card and a table for the CV recipes |
| local caches (not committed) | `data/labels/nogo/`: `riverguide.json`, `candidates.csv`, `records.csv`, `summary.json` |

```bash
uv run river-finder nogo build            # ~15 s: NZ RiverGuide list (1 request), Overpass (1 query), place, write
uv run river-finder nogo build --dry-run  # the same, writes nothing
uv run river-finder models evaluate       # ~2.5 min: every card and split + the CV block -> models/evaluations-1m.json
uv run river-finder web data --only nogo  # ~2 s: <region>_nogo.json into <root>/viewer_nz
uv run river-finder ml page               # ~1 s
```

`nz1m finish` writes `<region>_nogo.json` in its web step and the metrics in its evaluate step.

## Sources and rules

In order of reliability:

1. **NZ RiverGuide markers.** The API's list (`api.riverguide.co.nz/guides?_limit=2000`, one request, 273 sections)
   holds every guide's `marker_list`. 16 guides have markers. One marker has the category *Portage* ("Wolfs
   Portage", Teviot). A marker becomes a label when it is a Portage marker, or when its name, its note or a guide
   sentence that names it says that the spot is not run. The marker gives the point (`coords = "sourced"`). Licence:
   CC BY-SA 3.0 NZ.
2. **Guide text.** Each sentence of the full RiverGuide text (other sources: the research summary) is read by
   `nogo.judge`. Exclusions come first:
   - *past*: "old portage", "now runnable", "has been run";
   - *man-made*: weir, dam, ford, intake, fence (03 §3.5: not terrain);
   - *transient*: wood, logs, slips;
   - *flow*: "at low flows", "above 100 cumecs".

   Then come the hard words, which give a *label*: compulsory or mandatory portage, always, usually or normally
   portaged, unrunnable, un-run, yet to be run, sump, (P), class VI. Then the soft words give *optional*
   ("portageable", "portage options", "easily portaged"). Anything else is a *mention*. A label sentence needs a
   place: a named feature or a distance in the text, located by hand in `nogo.TEXT_SPOTS` (`coords = "inferred"`).
   Without one, the sentence is listed as "no location". The audit quotes a few words of each sentence, never more.
3. **The grade parser's signal** (`labels.grade_info`: "X", "U", "portage", "unfahrbar" ...). The research importer
   (`research._section`) now gives such a section `status = "not_runnable"` when it has a put-in or take-out. It
   drops the section when it has neither, because the name rule would then mark the whole river. `known_runs.toml`
   takes the status from the grade when `status` is left out. A portage spot on a graded stretch ("WW III (X)") sets
   `extra["portage_spot"]`. No NZ record has such a grade, so this adds nothing for New Zealand.
4. **OpenStreetMap** (`whitewater=portage_way`, `canoe=portage`, `portage=*`, with put-ins, egresses, rapids, and the
   weirs and dams within 200 m) from one national Overpass query. A portage on or next to a weir or dam is
   *man-made*. `portage=*` on a rapid only says that a portage is possible (*optional*). A way gives its two ends.
   **Not fetched**: `overpass-api.de` and `download.geofabrik.de` reset the TLS connection through the session proxy
   on 2026-11-30 (`ws_closed_mid_exchange`). `external.py` records the same block, so OSM portages are 0. The code is
   tested on a synthetic Overpass answer. Run `nogo build` where Overpass can be reached. The OSM ways then become
   `sourced` labels, which need a check by eye.
5. **Waterfalls stay hazards**: a mapped fall is never a label. Legal closures and weirs are never labels.

The reaches above and below a stretch stay positive. A no-go reach inside a known run is removed from the run's
positives in the metrics only. The run labels and training do not change.

## Counts

| source | candidates | label (placed) | no location | other |
|---|---|---|---|---|
| RiverGuide markers | 4 | 1 | 0 | 1 man-made (barbed-wire fence), 1 transient (tree at a waterfall), 1 past (Tutaekuri "old portage rapid") |
| guide text (label sentences) | 15 | 2 | 13 | |
| grade signal, `known_runs.toml` status | 0 | 0 | | |
| OpenStreetMap | 0 | 0 | | Overpass not reachable |

113 guide records mention a portage (66 of them have the research tag `portages`). Their strongest sentences are:
optional 41, mention 31, label 15, transient 9, flow 5, man-made 3, past 1, and tag only (no sentence) 8. Most guide
portages are optional carries for less confident paddlers, not spots nobody runs.

The 13 sentences with no location are: Teviot "Slot Machine" (about half way), Cleddau (an un-run rapid near the
start), Tarawera below the falls (a (P) rapid), Mangorewa (a fall "normally portaged" about an hour down, with no
mapped fall on the section), Takaka (above the Asbestos Mine), Mokihinui (above the normal put-in), Makawhio (an
entrance drop not yet run), Lochy (sumps), Crooked and Whitcombe (mandatory portages), Whakatikei (a section above
that has not been run), Tutaekuri (a possible unrunnable bit at the bottom) and Perth (a 12 m fall on Scone Creek, a
side creek).

**Waterfalls.** 12 of the 113 portage records have a mapped OSM fall on their placed section. This is the same share
as for all guide sections (38 of 339, 11 %), so mapped falls do not mark where the guides portage. Of the 3 placed
stretches, 1 lies at a mapped fall: Tarawera, which is placed by that fall.

## Placement

Each stretch uses the known runs' code: `models.map_section` on the live 1 m network (`data/nz1m`). A point snaps to
the nearest reach with the river's name within 3 km, else to any reach within 700 m, and the stretch follows the
network between its points. A stretch is kept only when each point is within 400 m of a placed reach midpoint and the
stretch is at most 3 km long. An OSM path must also be at most 3 times its own length (+ 0.5 km) along the river.

| river | spot | located by | coords | reaches | km | snap m |
|---|---|---|---|---|---|---|
| Teviot River (Otago) | Wolf's Rocks ("Wolfs Portage"), "compulsory portage" | RiverGuide marker | sourced | 1 | 0.26 | 85 |
| Tarawera River (Bay of Plenty) | the sump and Tarawera Falls at the end of "Lake Tarawera to Tarawera Falls" | the mapped fall "Tarawera Falls" (OSM, 65 m) | inferred | 1 | 0.24 | 86 |
| Nevis River (Otago) | Slot Gorge, "mandatory portage" | 2.25-2.75 km below the published Nevis Crossing put-in | inferred | 2 | 0.56 | 0 |

All three stretches lie on rivers in the training split of `guides-v1`. v5 and v6 trained on these reaches as
runnable, because each one is inside a guide section that the cards learned as a whole.

## Metrics

They are computed per model, with N = the no-go reaches of 2 km² or more that the model did not train on as
positives, and P = the known-run reaches without N:

- `auc_vs_not_runnable`: the chance that a known-run reach outranks a no-go reach (ties count half);
- `median_pct`, `share_top10`, `share_top5`: where the no-go reaches sit nationally, among the background (for a
  random reach: 50, 10 %, 5 %);
- `precision_top10_labelled`: of the labelled reaches in the national top 10 %, the share that are on known runs.
  This number depends on how many runs and no-go reaches there are;
- `precision_top10_balanced`: recall at 10 % / (recall + no-go share at 10 %). This is the precision if runs and no-go
  reaches were equally many: 0.5 = no better than chance, 1 = no no-go reach in the top 10 %;
- `below_neighbours`, `median_contrast_pct`: each stretch against the 4 reaches above and below it (the river around
  the portage);
- `reaches_trained_on`: no-go reaches that the card trained on as runnable. They are left out of the metrics above,
  and `including_trained_on` measures them separately.

**Cards** (split `guides-v1`, all test sections, `models/evaluations-1m.json`):

| card | no-go reaches measured | trained on | runs vs no-go AUC | no-go median pct | no-go in top 10 % | precision @10 % (balanced) |
|---|---|---|---|---|---|---|
| baseline-flow-1m | 4 | 0 | 0.899 | 88.1 | 0 % | 1.00 |
| v5 | 0 | 4 | – (all trained on: 0.050, 100.0, 100 %, 0.48) | | | |
| v6 | 0 | 4 | – (all trained on: 0.079, 100.0, 100 %, 0.48) | | | |

The cards cannot be measured on these stretches: v5 and v6 learned all four reaches as part of a run, and they
score them at the 100th percentile. The fair test is the recipes' cross-validated scores, because each reach is
scored by a model that did not see its catchment.

**Cross-validation** (out-of-fold, 5 repeats, mean; `not_runnable.cv`; the ML page Registry tab lists all 11
recipes):

| recipe (card) | runs vs no-go AUC | no-go median pct | no-go in top 10 % | runs in top 10 % | precision @10 % (balanced) | below the river around it |
|---|---|---|---|---|---|---|
| flow (baseline) | 0.855 | 88.1 | 0 % | 77.3 % | 1.00 | 0 % |
| gbm_xsec (v5) | 0.674 | 96.1 | 100 % | 89.6 % | 0.47 | 53 % |
| gbm_xsec_geo2 (v6) | 0.689 | 96.6 | 100 % | 91.2 % | 0.48 | 33 % |

The percentile of each stretch, with the river around it in brackets:

| stretch | flow | gbm_xsec (v5) | gbm_xsec_geo2 (v6) |
|---|---|---|---|
| Teviot, Wolf's Rocks | 81.2 | 95.0 (94.4) | 95.7 (94.4) |
| Tarawera Falls and sump | 88.8 | 93.1 (95.3) | 96.1 (98.2) |
| Nevis, Slot Gorge | 88.1 | 97.2 (96.8) | 96.9 (95.8) |

**Reading.** The terrain models rank these spots as highly as the river around them (the 93rd to 97th percentile,
all in the top 10 %). The models score 250 m reaches by gradient, flood, valley shape and rock, and a portage gorge
or falls looks like the steep end of a good run. The models do not tell a portage spot from the run around it, and
nothing in their inputs could. The flood-only baseline ranks the spots lower only because their rivers are smaller
than the average guide run. That is a property of the rivers, not of the spots. With 4 reaches on 3 rivers, these
numbers cannot give a precision: one stretch more or less changes every figure. What the set does show is how the
measure works and where the models will fail: they flag steep gorges and falls on known runs as "more of the same".

## What still needs Sean

- **A check of the 3 stretches**, mainly the two inferred ones: whether Slot Gorge on the Nevis is 2.25-2.75 km below
  the Nevis Crossing put-in, and whether the Tarawera sump sits on the falls reach.
- **Places for the 13 compulsory or un-run spots** that the guides name without one (listed above and in the audit):
  a point or a distance each, which go into `nogo.TEXT_SPOTS`. Sean's own no-go stretches (local knowledge, e.g. in
  the Kaimai) are the most valuable addition.
- **Grades, put-ins / take-outs and extents for the reference runs** (rf-zmy.6): Waima, Mangakahia, Waipoua,
  Mangakarengorengo, Tuakopae, and the research's Wainui flood run. These are placed by name only, and most of each
  river is dropped. Also check the Mohaka Glenfalls put-in, the Everetts take-out, and the Makatote take-out (at the
  Hoihenga bridge, or the Manganui Valley Rd bridge?).
- **Whether no-go stretches should ever enter training.** They do not now. Add new ones to
  `labels/not_runnable.toml`, not as `status = "not_runnable"` in `known_runs.toml`: the latter feeds
  `models.all_sections` and so becomes a hard training negative. 03 §3.5 says: down-weight, and only once the
  stretches cover more than a handful of rivers.
- **OSM portages**: run `uv run river-finder nogo build` from a machine that can reach Overpass, then check the new
  `osm:` stretches by eye.
