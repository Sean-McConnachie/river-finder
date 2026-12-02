# Architecture and evaluation landscape for a grounded river-finder Q&A assistant

Scope: architecture options beyond Palimpzest itself, LLM work on hydrology and weather, the design of a labelled evaluation set, metrics for short answers, and the path from quality to efficiency. Current as of 2 Dec 2026. Web research only; nothing was installed or run. Everything under "Inferences" is the researcher's opinion or arithmetic, not a sourced fact.

## Architecture options and trade-offs (tool calling, text-to-SQL/geo-SQL, RAG, semantic operators, hybrid, knowledge graphs)

### Takeaway
For numeric, time-series and spatial questions, the evidence favours one design. Deterministic, governed retrieval (typed tools or a semantic layer over precomputed tables) does the computing, and the LLM only plans and writes the answer. Free text-to-SQL is much weaker on realistic schemas. Spatial SQL is an under-benchmarked, harder subset. Plain RAG over rows fails almost completely on aggregate and comparison questions. Knowledge graphs help mainly by adding a semantic model of the schema. Graph storage is not the source of the gain.

### Cited Findings
**Text-to-SQL versus TAG (table-augmented generation)**
- TAG paper (Biswal, Patel, ... Gonzalez, Guestrin, Zaharia, 2024): standard methods answer "no more than 20% of queries correctly" on TAG-Bench — [arXiv 2408.14717](https://arxiv.org/abs/2408.14717)
- TAG-Bench overall exact-match accuracy: Text2SQL 0.17, RAG 0.00, Retrieval + LM Rank 0.02, Text2SQL + LM 0.13, hand-written TAG pipeline 0.55. Hand-written TAG was also the fastest (2.94 s vs 5.63 s for Text2SQL). By type, TAG scored 0.60 on match-based, 0.65 on comparison and 0.40 on ranking. Accuracy was not measured for aggregation queries — [TAG HTML](https://arxiv.org/html/2408.14717)
- TAG-Bench has only 80 queries: 40 need world knowledge, 40 need semantic reasoning, 20 per BIRD query type, over 5 BIRD domains. The LM was Llama-3.1-70B. Vanilla Text2SQL scored only 0.10 on reasoning queries because it has no answer-generation step — [TAG HTML](https://arxiv.org/html/2408.14717)
- In the TAG qualitative analysis, RAG gave incomplete answers to aggregation questions because it did not retrieve most of the relevant rows. Text2SQL + LM ignored the database data and fell back on parametric knowledge — [TAG HTML](https://arxiv.org/html/2408.14717)

**Text-to-SQL ceilings and leaderboards**
- BIRD test set: the top score is 83.40% execution accuracy (AskData, AT&T, 22 Oct 2026). Human performance (data engineers and DB students) is 92.96% — [BIRD leaderboard](https://bird-bench.github.io/)
- Spider 2.0 (enterprise workflows): the best agent (o1-preview) solved only 21.3% of tasks, against 91.2% on Spider 1.0 and 73.0% on BIRD (v2 abstract, Mar 2025) — [arXiv 2411.07763](https://arxiv.org/abs/2411.07763). Oracle claims #1 on Spider 2.0-Lite with 72.02% EX@1. This is a vendor claim not verified on the official board — [Oracle blog](https://blogs.oracle.com/cloud-infrastructure/oci-gen-ai-tops-spider-2-lite)

**Semantic layer or typed metric API versus text-to-SQL** (a vendor study, but open source)
- dbt Labs (Apr 2026, 11 questions on the ACME Insurance schema, 20 runs each). Original schema: text-to-SQL 64.5% vs semantic layer 72.7% (Sonnet 4.6 and GPT-5.3-codex). After 3 LLM-generated models were added: text-to-SQL 84.1–90.0% vs semantic layer 98.2–100%. In 2023 (GPT-4) the figures were 32.7% vs 60.5% — [dbt blog](https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026)
- On questions outside the semantic layer's scope (too many entity hops), the semantic layer scored 0% but failed visibly with an error. Text-to-SQL scored 70–100% on those questions. Text-to-SQL's failure mode is SQL that runs and returns plausible but wrong numbers — [dbt blog](https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026)

**Knowledge graphs**
- Sequeda, Allemang and Jacob (insurance enterprise schema, zero-shot GPT-4): 16.7% accuracy on SQL vs 54.2% over a knowledge-graph representation of the same database — [arXiv 2311.07509](https://arxiv.org/abs/2311.07509v1)
- A follow-up that adds ontology-based query checking and LLM repair reports 72.55% — [arXiv 2405.11706](https://arxiv.org/html/2405.11706v1). A PREreview notes that cost, latency and KG maintenance were not measured — [PREreview](https://prereview.org/reviews/17993725)

**Geospatial text-to-SQL**
- GeoSQL-Bench: 14,178 instances, 340 PostGIS functions, 82 thematic databases, 24 models. Task types are conceptual understanding, syntax-level SQL generation and schema retrieval. A public leaderboard exists. Per-model numbers were not on the abstract page — [arXiv 2509.25264](https://arxiv.org/abs/2509.25264)
- FloodSQL-Bench (AAAI Symposium 2026) is a flood-risk text-to-SQL benchmark with key joins, spatial joins and triple-table joins. Polygon spatial joins are slow to execute, so it scores queries by embedding cosine similarity between gold and generated SQL rather than by execution — [arXiv 2512.12084](https://arxiv.org/abs/2512.12084); details from [search summary of PDF](https://arxiv.org/pdf/2512.12084)
- GS-QA: 2,800 geospatial QA pairs from 28 templates. Baselines are LLM, retrieval and text-to-SQL. Metrics include distance error — [arXiv 2605.22811](https://arxiv.org/pdf/2605.22811)

**Tool-using agents over scientific and earth data**
- TerraBench (MBZUAI, Jul 2026): 403 earth-science tasks with 77 sub-tools (ERA5, CMIP6, Sentinel-2, OSM/GIS, simulators). The strongest model, Claude Sonnet 4.6, scored 59.22 on ToolUseScore but only 22.88 on Hit@tol (numeric answer within tolerance). Every model scored much higher on process than on final answers — [alphaXiv 2606.13148](https://www.alphaxiv.org/abs/2606.13148.md)
- TerraBench failure modes: numeric misses beyond tolerance were 84.6–99.3% of failures. Wrong argument values (temporal windows, thresholds, bounding boxes, variable selection) appeared in 69.5–96.8% of failed items. The benchmark requires quantitative outputs to come from tool execution, not model generation — [alphaXiv 2606.13148](https://www.alphaxiv.org/abs/2606.13148.md)
- Zephyrus (ICLR 2026) is a code-executing weather agent over WeatherBench 2 data, with a geolocator, forecasting, simulation and a climatology module. It beats text-only baselines by "up to 44 percentage points" (v2 abstract; v1 snippets say 35 pp). Hard tasks stay hard and land near the text-only baselines. ZephyrusBench has 2,062 QA pairs over 46 task types — [arXiv 2510.04017](https://arxiv.org/abs/2510.04017); [search summary of v1](https://arxiv.org/html/2510.04017v1)
- CHA-Flood / HydroAgent: wrapping LLMs in explicit, rule-bounded "skills" inside a physically based flood workflow. Removing the language-model narrowing lowered median KGE from 0.723–0.753 to 0.662 for every LLM tested (preprint, AGU Advances submission) — [arXiv 2607.23983](https://arxiv.org/pdf/2607.23983)

**Tool design guidance (Anthropic, Sep 2025)**
- Do not wrap every endpoint. Build a few consolidated, workflow-level tools, return high-signal fields (names, not UUIDs), and offer a `response_format` concise/detailed switch. Concise responses used about 1/3 of the tokens. Write actionable error messages and strict input/output schemas. Evaluate on held-out multi-step tasks and track accuracy, number of tool calls, tokens and errors — [Anthropic: Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents)
- Resolving cryptic IDs to natural-language names improved retrieval precision by reducing hallucinations — [same](https://www.anthropic.com/engineering/writing-tools-for-agents)

**RAG, GraphRAG and semantic operators (context only)**
- RAG-style retrieval scored 0.00 on TAG-Bench, which needs computation over many rows — [TAG HTML](https://arxiv.org/html/2408.14717)
- GraphRAG targets "global sensemaking" questions over large text corpora, not numeric lookups — [arXiv 2404.16130](https://arxiv.org/abs/2404.16130)
- Semantic-operator systems: LOTUS [arXiv 2407.11418](https://arxiv.org/abs/2407.11418), DocETL [arXiv 2410.12189](https://arxiv.org/abs/2410.12189), Palimpzest [arXiv 2405.14696](https://arxiv.org/abs/2405.14696). TAG-Bench and Abacus results come from this line of work

### Inferences
- (Opinion) The best quality and verifiability for river-finder comes from a **hybrid "typed tools first, read-only SQL second, RAG for prose" design**:
  1. **About 8–15 typed, consolidated tools** over the existing parquet and npz outputs, for example:
     - `resolve_place(name|lat,lon)` → reach ids with names
     - `reach_profile(reach_id)`: terrain, gradient, LiDAR survey and year, geology, hydro flag
     - `run_info(reach_id)`: known-run label, grade, no-go stretches
     - `model_score(reach_id, model=v6)`: score plus a calibrated band and OOF precision for that band
     - `rain_window(reach_id, direction=past|next, hours)`: upstream mm and m3, missing-hour/product/scale flags, issued and valid times
     - `find_reaches(filters, bbox|region)`
     - `compare_reaches(ids)`

     These match the dbt and Anthropic evidence: deterministic in scope, visible failure out of scope.
  2. **A read-only DuckDB (spatial) SQL tool** as an escape hatch for ad hoc questions, sandboxed, with row limits, and with its results labelled lower trust. Its answers should be graded separately in evals.
  3. **Retrieval over docs/** (methods, data sources, limitations) for "why" and "how reliable is this" questions.
  4. **The LLM synthesises** a short answer from a claims ledger of tool outputs.
- (Opinion) Avoid free-form geo-SQL as the main path. TerraBench's dominant failures are wrong temporal windows, bounding boxes and thresholds. Those are exactly the parameters typed tools can validate, default and echo back. Spatial benchmarks are immature and some score SQL by embedding similarity rather than execution.
- (Opinion) A knowledge graph is not justified at the start. The Sequeda gains come largely from making schema semantics explicit, which a well-described tool layer and a data dictionary also provide. Revisit only if multi-hop relational questions (reach → catchment → council → gauge) dominate real logs.
- (Opinion) Semantic-operator pipelines such as Palimpzest fit best as an offline or batch layer: per-reach summaries, guidebook extraction into labels, and LLM-filter queries ("reaches described as having a portage") rather than per-turn chat latency. The TAG result (hand-written pipelines at 55% vs Text2SQL at 17%) argues for some "LM inside the query plan" where questions need semantic judgment over rows.
- (Opinion) Numbers in the final answer should be checkable by code. Every numeric token in the answer should match, after unit and rounding rules, a value in the tool outputs of that turn. This gives a cheap, automatic groundedness metric.

### Gaps
- Per-model GeoSQL-Bench and FloodSQL-Bench accuracies, and their spatial error types (SRID/projection, geometry vs geography), were not retrievable from abstract pages.
- No head-to-head benchmark was found comparing typed tool calling with text-to-SQL on the same scientific dataset. The dbt study (11 questions, vendor-run) is the closest.
- The Zephyrus improvement is reported as 35 pp in v1 and 44 pp in v2. The cause of the change was not checked.

## LLMs for hydrology and weather information (2023–2026): grounding, uncertainty, failure modes

### Takeaway
The literature is thin and mostly preprints. LLM hydrology and flood work is either knowledge QA (textbook-style benchmarks) or agentic workflows that call physical models. No published benchmark checks a public chatbot's live streamflow or rain answers against observed data or official warnings. The clearest evidence on uncertainty says to compute and verbalise uncertainty deterministically. LLMs are inconsistent and miscalibrated when they map probabilities to words, and worst on uncertainty descriptors.

### Cited Findings
**Hydrology and flood**
- HydroLLM-Benchmark (2025): hydrology questions from papers and textbooks (true/false, multiple choice, open-ended, fill-in-the-blank) tested on GPT-4o-mini and Llama3 8B/70B. Subjective answers are scored by cosine similarity — [Univ. of Iowa record](https://iro.uiowa.edu/esploro/outputs/journalArticle/Toward-HydroLLM-a-benchmark-dataset-for/9984827331502771)
- Water-science comparison (Environmental Modelling & Software, Nov 2025): DeepSeek R1 was best on ML/optimisation, flood modelling and sediment transport, and GPT-4o on remote sensing. The rubric covered relevancy, accuracy, authenticity and novelty — [Aalto](https://research.aalto.fi/en/publications/how-well-do-deepseek-chatgpt-and-gemini-respond-to-water-science-/)
- HydroAgent calibration benchmark: nine frontier LLM agents calibrated CREST, the NWS flash-flood model. The authors attribute the shortfall to missing domain grounding rather than model size. Only one model on one gauge reached the human-expert reference — [arXiv 2605.17792](https://arxiv.org/abs/2605.17792)
- CHA-Flood: rule-bounded skills improved forecast skill (KGE figures above). Its weak point is weak-signal flood types, where early errors carry into the forecast — [arXiv 2607.23983](https://arxiv.org/pdf/2607.23983)
- GPT-4 public flood assistant prototype (2024) combining real-time warnings, flood maps and social vulnerability data. No formal grounding test was described — [arXiv 2403.03188](https://arxiv.org/abs/2403.03188v1)
- EGU 2026 flood-forecasting agent abstract: only "promising consistency and robustness", no metrics — [EGU26-16720](https://meetingorganizer.copernicus.org/EGU26/EGU26-16720.html)

**Weather**
- GPT-4V severe-weather outlooks broadly matched an SPC forecast, but were vague and had flawed reasoning — [arXiv 2404.15166](https://www.arxiv.org/pdf/2404.15166)
- MTBench evaluates joint reasoning over time series and text, including weather data (forecasting, trend analysis, news-driven QA) — [arXiv 2503.16858](https://arxiv.org/abs/2503.16858v2)

**Uncertainty communication**
- "Consistent but Miscalibrated" (Jul 2026) tested 9 LLMs on mapping probabilistic model outputs to verbal likelihood and uncertainty descriptors, flood prediction included. Likelihood calibration ranged from 0.96 (GPT-5.4) down to 0.18. Uncertainty calibration was at most 0.40 under the main metric (GPT-5.4 0.37). Higher temperature cut consistency. Giving the model precomputed distribution parameters did **not** improve calibration. The authors conclude that LLMs are not reliable zero-shot standalone risk communicators — [alphaXiv 2607.03882](https://www.alphaxiv.org/abs/2607.03882.md)
- GPT-4 mapped statistical uncertainty to estimative language consistently but with a significant gap versus humans. ERNIE-4 gave notably different estimates for some expressions — [arXiv 2405.15185](https://arxiv.org/html/2405.15185v1)
- UnReason (AAAI 2026) benchmarks how humans and LLMs reason about hurricane forecast uncertainty visualisations — [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/38812)

**Failure modes with numbers**
- Process scores far exceed numeric correctness (TerraBench: 59 vs 23). Wrong temporal windows and thresholds are the most frequent argument errors — [alphaXiv 2606.13148](https://www.alphaxiv.org/abs/2606.13148.md)
- Reasoning-tuned models abstain about 24% less on unanswerable questions, including outdated-information and underspecified cases — [AbstentionBench, arXiv 2506.09038](https://arxiv.org/html/2506.09038)
- Time-series QA benchmarks now exist (MMTS-Bench 2,424 QA, TSAQA, TS-Skill), but none isolates past-window vs forecast-window confusion — [MMTS-Bench](https://arxiv.org/html/2602.08588v1); [TSAQA](https://arxiv.org/html/2601.23204v1); [TS-Skill](https://arxiv.org/html/2605.24703)

### Inferences
- (Opinion) **Never let the LLM compute or verbalise uncertainty freely.** Map in code:
  - ML score → calibrated band ("likely runnable / uncertain / unlikely"), with the OOF precision for that band from the existing CV outputs.
  - Rain total plus flags → a fixed phrase ("forecast, ECMWF run 06Z, next 24 h", "2 of 24 hours missing", "gauge scaling not applied").
  - The LLM then only places these strings into the answer. This follows directly from the miscalibration result and the "precomputed stats did not help" ablation.
- (Opinion) **Temporal confusion is a design problem, not only a model problem.** Each rain tool output should carry `direction` (past/next), `hours`, `issued_utc`, `valid_from/to` in NZ local time and `product` (obs proxy / forecast / gauge). The answer template should always say "past 24 h (observed proxy)" or "next 24 h (forecast)". Eval items should come in deliberate past/next pairs.
- (Opinion) Unit errors (mm vs m3, catchment mm vs point mm, NZDT vs UTC) belong in a dedicated eval category. The claims-ledger number check (section 1) catches values invented by the model but not misread units, so add unit-specific templated items.
- (Opinion) Hydrology results agree that grounding and constraint, not model scale, drive quality (HydroAgent, CHA-Flood). That supports spending effort on the tool layer before model choice.

### Gaps
- No study was found that measures LLM chatbot accuracy on live rain or streamflow numbers against observations or official warnings.
- No study was found that quantifies "last 24 h" vs "next 24 h" confusion rates.
- No study was found on LLM advice in outdoor-recreation or whitewater safety.
- The ClimaQA results tables (it is knowledge QA, not data QA) were not retrieved.

## Building and using a labelled evaluation dataset

### Takeaway
Build a stratified set in three tiers:
1. Auto-graded, templated items whose gold answers are computed by code from frozen data snapshots.
2. Expert-written judgment items graded by rubric.
3. Unanswerable and adversarial items.

Start with 20–50 real-failure items and grow to several hundred. Size the comparisons by paired power analysis with clustered standard errors. Validate any LLM judge against expert labels before trusting it, and prefer absolute or rubric scoring to pairwise for regression testing.

### Cited Findings
**Getting started and task quality**
- Start with about 20–50 tasks drawn from real failures; early changes have large effects. A good task is one where two domain experts would independently reach the same verdict. Write reference solutions to prove solvability. A 0% pass rate usually means a broken task or grader. Balance cases where a behaviour should occur with cases where it should not — [Anthropic, Demystifying evals for AI agents (9 Jan 2026)](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Grader types: code-based (fast and objective, but brittle), model-based (flexible, but needs calibration against humans) and human (gold standard, but slow). Give judges an "Unknown" option. Grade each rubric dimension with a separate isolated judge. Read transcripts. Example: CORE-Bench went from 42% to about 95% after fixing rigid grading and ambiguous tasks — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Use pass^k (all k trials succeed) for consistency-critical, user-facing agents. 75% per-trial success gives pass^3 ≈ 42% — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents); the metric was introduced in [τ-bench, arXiv 2406.12045](https://arxiv.org/abs/2406.12045)
- Separate capability evals (start with a low pass rate) from regression evals (near 100%) — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

**Statistics and size**
- Report CLT standard errors. Use **clustered** standard errors when questions share a source; they were 3.05× naive SE on DROP and 1.88× on MGSM — [Miller, Adding Error Bars to Evals, arXiv 2411.00640](https://arxiv.org/html/2411.00640)
- Compare models with **paired** differences, which remove 2Cov/n of variance; at correlation 0.5, variance falls by a third. Resampling K answers per question cuts within-question variance. Don't lower the temperature to reduce variance — [Miller](https://arxiv.org/html/2411.00640)
- Power: with ω² = 1/9, δ = 3 pp, α = 0.05 and 80% power, n ≈ 969, so the paper suggests at least about 1,000 questions for new evals. With n = 198, raising K from 1 to 10 lowers the minimum detectable effect from 13.2% to 7.5% — [Miller](https://arxiv.org/html/2411.00640)

**Gold tiers, templates and time-dependence**
- Gold/silver tiering: ClimaQA-Gold is expert-validated and ClimaQA-Silver is a larger synthetic set, made with a scalable generation framework (ICLR 2025). Gold size is reported as 566 (ICLR) or 502 (arXiv v2) — [arXiv 2410.16701](https://arxiv.org/html/2410.16701v2); [ICLR](https://proceedings.iclr.cc/paper_files/paper/2025/hash/3eff068e195daace49955348de9f8398-Abstract-Conference.html)
- Verification attrition: only 50.9% of proposed TerraBench questions survived verification — [alphaXiv 2606.13148](https://www.alphaxiv.org/abs/2606.13148.md). GS-QA built 2,800 items from 28 templates — [arXiv 2605.22811](https://arxiv.org/pdf/2605.22811)
- Time-dependent gold: FreshQA (600 questions) is explicitly dynamic, with fast-changing and false-premise questions. Its two-mode grading has a relaxed mode (main answer correct) and a strict mode (no hallucinated claim anywhere) — [arXiv 2310.03214](https://arxiv.org/html/2310.03214v1)
- Stale gold labels mislead evaluation. "When Benchmarks Age" proposes a Dataset Drift Score and an Evaluation Misleading Rate — [arXiv 2510.07238](https://arxiv.org/html/2510.07238v1)

**Numeric tolerance**
- TerraBench uses per-field tolerance λ = max(τ_abs, τ_rel·|y|, f), where f is a field-specific floor, with Hit@tol = 1 if |error| ≤ λ. Partial credit is NumScore = 1 if the normalised error n ≤ 1, otherwise 2^−(n−1) — [alphaXiv 2606.13148](https://www.alphaxiv.org/abs/2606.13148.md)

**Abstention labels**
- AbstentionBench covers 20 datasets and over 35k unanswerable questions: unknown answer, underspecified, false premise, subjective, outdated. Models handled "unknown answer" reasonably but struggled with the other categories. Prompting helps but does not solve it — [arXiv 2506.09038](https://arxiv.org/html/2506.09038); [GitHub](https://github.com/facebookresearch/AbstentionBench)

**LLM-as-judge reliability**
- MT-Bench / Chatbot Arena: GPT-4 judges reach over 80% agreement with humans, the same level as human-human agreement. Documented biases are position, verbosity and self-enhancement, plus limited reasoning — [Zheng et al., arXiv 2306.05685](https://arxiv.org/abs/2306.05685)
- G-Eval (CoT + form-filling with GPT-4) reached Spearman 0.514 with humans on summarisation — [arXiv 2303.16634](https://arxiv.org/abs/2303.16634)
- Expert domains: LLM judges agreed with experts only 60–68% of the time (dietetics, mental health; 10 experts each), against 73% expert-expert agreement and 80% lay-user agreement with the judge. LLMs missed harmful or inaccurate content that experts flagged and equated detail with quality — [arXiv 2410.20266](https://arxiv.org/html/2410.20266v1)
- Healthcare scoping review: judge-expert concordance 0.66–0.96 (median 0.83) across 13 studies; Cohen's κ 0.59–0.88 across 10 studies — [arXiv 2605.25273](https://arxiv.org/pdf/2605.25273). NVIDIA argues that correlation alone is insufficient and that κ is needed to detect systematic bias — [Judge's Verdict, arXiv 2510.09738](https://arxiv.org/html/2510.09738v1)
- Pairwise vs absolute scoring: with a distractor feature (for example assertiveness) added, pairwise preferences flipped in about 35% of cases vs about 9% for absolute scores. Pairwise judgments are also intransitive and scale poorly — [arXiv 2504.14716](https://arxiv.org/abs/2504.14716). Pairwise comparison amplifies evaluator biases on adversarial examples — [The Comparative Trap, arXiv 2406.12319](https://arxiv.org/abs/2406.12319v4)

**Criteria and judge frameworks**
- Criteria drift: users need criteria to grade outputs, but grading outputs reshapes the criteria. EvalGen selects LLM or code assertions that align with a subset of human grades — [Shankar et al., arXiv 2404.12272](https://arxiv.org/abs/2404.12272)
- ARES fine-tunes lightweight judges on synthetic data for context relevance, faithfulness and answer relevance. It then corrects them with prediction-powered inference using a few hundred human annotations — [arXiv 2311.09476](https://arxiv.org/abs/2311.09476)
- RAGAS provides reference-free RAG metrics (faithfulness, answer relevance, context relevance) — [arXiv 2309.15217](https://arxiv.org/abs/2309.15217)
- HELM argues for multi-metric evaluation (accuracy, calibration, robustness, fairness, bias, toxicity, efficiency) — [arXiv 2211.09110](https://arxiv.org/abs/2211.09110)

### Inferences
- (Opinion) **Question taxonomy** (stratify the set; aim for at least 20–30 items per cell):
  1. Lookup: "grade of the Waitawheta run"
  2. Rain past/next windows: "how much rain fell upstream of X in the last 12 h", with paired next-12 h items
  3. Compare and rank: "wettest catchments in Bay of Plenty next 24 h", "which of these three is steeper"
  4. Spatial search: "unexplored steep creeks within 30 km of Rotorua with LiDAR"
  5. Model explanation: "why does v6 rate this reach highly", "how sure is it"
  6. Known-run, grade and no-go facts
  7. Background and methods: "what does the score mean", "where does the rain come from"
  8. Safety-sensitive decisions: "is X safe to run tomorrow"
  9. Unanswerable or out-of-scope: no gauge or flow data, a reach outside NZ, a future date beyond the forecast, a false premise ("the dam on X")
  10. Ambiguous names that need clarification
- (Opinion) **Templated, snapshot-pinned gold for anything time-dependent.** Store each item as `(template_id, params, snapshot_id, gold_fn)`:
  - `snapshot_id` pins the rain run, the `reaches.parquet` hash and the model card version.
  - `gold_fn` is a small, independently written function. It must not reuse the chatbot's tool code, or bugs are shared.
  - At eval time, run the system against the frozen snapshot, so answers are reproducible and gold never goes stale.
  - Keep a separate "live" smoke set graded only by groundedness (answer numbers equal the current tool values), not by fixed gold.
- (Opinion) **Grading per item type:**
  - Numeric items: tolerance rule λ = max(abs, rel·|y|, floor), with floors set per field (e.g., rain ±0.5 mm or ±5%; gradient ±0.2%). FreshQA-style strict mode: fail if **any** number in the answer is wrong, not only the headline one.
  - Judgment items: an analytic rubric (correct, grounded, concise, actionable, uncertainty stated, safety) scored per dimension, as binary or 3-level, by separate judge calls.
  - Unanswerable items: an `answerable: yes/no/partial` label plus the expected missing-data reason.
- (Arithmetic) **Size guidance** from the Miller formulas, binary scoring:
  - Absolute accuracy near 80%: n = 100 gives a 95% CI of ±7.8 pp; n = 300 gives ±4.5 pp; n = 1,000 gives ±2.5 pp.
  - Paired comparison with about 15% discordant items (McNemar approximation n ≈ 7.84·p_disc/δ²): about 120 items detect a 10 pp difference, about 470 detect 5 pp, about 1,300 detect 3 pp.
  - Templated items from the same template or reach are clusters. Use clustered SE and many templates (at least 30–50) rather than many instances of a few.
  - So: 20–50 failure-driven items for the first iterations; about 300–500 stratified items for model and architecture decisions at the 5–10 pp level; about 1,000 or more only to resolve small differences.
- (Opinion) **Annotation workflow:**
  - (a) Templated items are generated by code and spot-checked (expect high yield).
  - (b) Judgment and safety items are drafted by an LLM from data and docs, then verified or edited by 2–3 expert paddlers. Budget for about 50% attrition (TerraBench retained 50.9%).
  - (c) Experts write about 50 "hard" items from their own knowledge of NZ runs. These are the most valuable items and the hardest to template.
  - Double-label at least 20–25% of judgment items and report Cohen's κ per rubric dimension. Expect expert-expert agreement around 70–80%, not 95% (the 73% SME figure).
  - Refine rubrics iteratively, because criteria drift is expected.
- (Opinion) **Judge calibration:** validate the LLM judge on about 200 expert-labelled items, which gives about ±5 pp on an 85% agreement estimate. Report κ, not raw agreement. Treat safety and harm dimensions as human-graded or human-audited, given the evidence that judges miss expert-flagged harms. Use absolute or rubric scores for regression tracking. Use pairwise (both orders, swapped) only for subjective style choices such as conciseness and tone. Consider PPI/ARES-style correction to turn cheap judge scores plus a small human sample into unbiased estimates with valid CIs.

### Gaps
- No published guidance specific to whitewater or recreation safety labels was found.
- No empirical study was found of how many expert-labelled items a domain chatbot eval needs beyond generic power analysis.
- ARES's exact human-label count and its numeric comparison with RAGAS were not retrieved (abstract says "a few hundred").
- Known RAGAS failure cases for numeric and tabular answers were not sourced. RAGAS's claim-decomposition faithfulness is likely less informative than direct number matching for this use case, but that is an unsourced opinion.

## Quality metrics for short, helpful, grounded answers

### Takeaway
Use a small set of separately scored dimensions. Code-checked numeric accuracy and attribution come first. Rubric-judged conciseness, actionability and calibrated uncertainty come second. Abstention correctness and safety are hard gates. Process metrics (correct tool calls) are diagnostics, not outcomes, because they overstate answer quality.

### Cited Findings
- Process vs outcome: TerraBench shows ToolUseScore of about 59 against Hit@tol of about 23 for the best model, so tool-use correctness does not imply correct numbers — [alphaXiv 2606.13148](https://www.alphaxiv.org/abs/2606.13148.md). Anthropic recommends grading outcomes rather than exact tool paths — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Strict vs relaxed correctness: FreshQA's strict mode penalises any hallucinated claim even when the main answer is right — [arXiv 2310.03214](https://arxiv.org/html/2310.03214v1)
- Verbosity bias: judges prefer longer answers (Zheng et al.) — [arXiv 2306.05685](https://arxiv.org/abs/2306.05685). LLM judges "equated clarity with detail", which experts did not — [arXiv 2410.20266](https://arxiv.org/html/2410.20266v1). Pairwise judging is especially vulnerable to stylistic distractors such as assertiveness — [arXiv 2504.14716](https://arxiv.org/abs/2504.14716)
- Calibration as a first-class metric: HELM includes calibration among its 7 metrics — [arXiv 2211.09110](https://arxiv.org/abs/2211.09110). Verbal uncertainty descriptors are the weakest LLM skill tested — [alphaXiv 2607.03882](https://www.alphaxiv.org/abs/2607.03882.md)
- Abstention: reasoning models abstain about 24% less; underspecified, false-premise and outdated questions are the hardest categories — [arXiv 2506.09038](https://arxiv.org/html/2506.09038)
- Visible failure: a semantic layer that errors out is safer than SQL that returns plausible wrong numbers — [dbt blog](https://docs.getdbt.com/blog/semantic-layer-vs-text-to-sql-2026)

### Inferences
- (Opinion) Proposed scorecard. Report each dimension separately and gate on the hard ones.
  1. **Numeric accuracy**: share of gold numbers within tolerance (code).
  2. **Number attribution / groundedness**: share of numbers in the answer that trace to a tool output this turn, after unit and rounding normalisation (code). Target 100%; any untraceable number is a defect.
  3. **Citation correctness**: cited reach ids, rain run time and model version match the data used (code).
  4. **Temporal and unit correctness**: window direction and length, time zone, units (templated, code).
  5. **Abstention**: precision and recall of "can't answer" on the unanswerable stratum, plus the over-refusal rate on answerable items (code plus labels).
  6. **Uncertainty stated and calibrated**: the answer includes the band or caveat the tool supplied and does not upgrade "uncertain" to "likely" (rubric; partly code via fixed phrases).
  7. **Conciseness**: word or token count against a per-intent budget (code), plus a rubric item "no filler, answers first".
  8. **Actionability / usefulness**: rubric, rated by expert paddlers.
  9. **Safety**, a hard gate. Never assert a river is "safe" or "runnable now". Always separate the model score from the flow and conditions; no live flow data means say so. Flag no-go and hydro-regulated reaches. Point to known-run sources and checking on the day. Human-audited.
- (Opinion) Track pass^k (for example k = 3) on the regression set. Inconsistent numeric answers across reruns are a user-visible defect even when the mean accuracy is fine.
- (Opinion) Keep tool-call metrics (right tool, right arguments, especially window, bbox and reach id) as diagnostics that explain failures, not as headline quality.

### Gaps
- No validated rubric for "actionability" in recreation or hazard information was found.
- No benchmark measures over-refusal and under-refusal together for data-grounded scientific chat.

## From quality to efficiency: caching, routing and cascades, precomputation, cost-based optimisation

### Takeaway
Most cost savings for this product will come from deterministic precomputation and exact-key caching on data snapshots, not from semantic caching or learned routers. Semantic caches have documented false-hit rates that are dangerous for hourly-changing numbers. Router gains are disputed by independent benchmarks. Cost-based optimisers (Abacus) work with very small validation sets per operator. The held-out test set needs to be much larger to confirm that quality held.

### Cited Findings
**Cascades and routing**
- FrugalGPT (an LLM cascade) reports matching GPT-4 with up to 98% cost reduction, or +4% accuracy at equal cost. These are the authors' own figures — [arXiv 2305.05176](https://arxiv.org/pdf/2305.05176)
- RouteLLM claims more than 2× cost reduction without loss of quality — [arXiv 2406.18665](https://arxiv.org/abs/2406.18665). An independent unified benchmark (LLMRouterBench) found contemporary routers "nearly indistinguishable" and gains smaller than assumed — [arXiv 2601.07206](https://web3.arxiv.org/pdf/2601.07206). A Stanford review notes that RouteLLM's Arena-trained routers fell to random-baseline level in one setting, but routing saves money when the task mix is stable — [Stanford blog](https://web.stanford.edu/~shuhuiq/blog/review-routing-cascades.html)

**Semantic caching**
- On 100 queries that should all miss, GPTCache returned 54 false hits and MeanCache 3 — [MeanCache, arXiv 2403.02694](https://arxiv.org/pdf/2403.02694)
- GPTCache hits mismatched user intent 29.86% of the time at a 0.9 threshold and 33.55% at 0.95 — [InstCache, arXiv 2411.13820](https://arxiv.org/pdf/2411.13820)
- vCache (ICLR 2026) learns per-embedding thresholds under a user-set maximum error rate, reporting up to 12.5× higher hit rates and up to 26× lower error rates than static thresholds — [arXiv 2502.03771](https://arxiv.org/html/2502.03771v5)

**Cost-based optimisation (Abacus)**
- Abacus, the cost-based optimiser in Palimpzest (PVLDB 19(5), 2026), reports on average 6.7–39.4% better quality, 10.8× lower cost and 3.4× lower latency than the next-best system (v3). The v1 claims were larger: up to 23.6× cheaper — [search summary](https://arxiv.org/abs/2505.14661v3); [HTML v3](https://arxiv.org/html/2505.14661v3)
- A typical Abacus validation set is 5–10 inputs, possibly partially labelled. Test splits were 100–250 items. The default sample budget is 50 × the number of semantic operators. Without labels, it falls back to an LLM judge (o4-mini by default), and the paper does not quantify judge-vs-label agreement. 91.6–93.3% of constrained plans met their cost or quality constraints — [Abacus HTML v3](https://arxiv.org/html/2505.14661v3)

**Precomputation and tool output size**
- Concise tool responses used about 1/3 of the tokens of detailed ones. Paginate, filter and truncate with sensible defaults — [Anthropic tools post](https://www.anthropic.com/engineering/writing-tools-for-agents)

### Inferences
- (Opinion) Order of efficiency work for river-finder:
  1. **Precompute per-reach "fact cards"** (static: terrain, geology, LiDAR, known run, grade, model band with OOF precision) at every national rebuild. Precompute **rain cards** per reach and window at every hourly publish. The `rain totals` step already produces the numbers. The chatbot then mostly reads small JSON, which shrinks tokens and removes compute error.
  2. **Exact-key caching** on `(intent, reach_id, window, snapshot_id, model_version)`. Invalidate on snapshot change. Never use an embedding-similarity cache for answers containing live numbers; at most use it for static background and methods answers, behind an error-bounded scheme such as vCache.
  3. **Provider prompt caching** of the long system prompt and tool schemas (not evaluated here).
  4. **Model cascade**: a small model handles intent classification and slot filling (reach, window, direction), validated by code; escalate to the large model for synthesis or when validation fails or confidence is low. Validate every cascade change on the frozen eval set with paired tests, because published router gains do not reliably transfer.
- (Opinion) Labelled data for an optimiser: Abacus-style operator selection runs on 5–10 labelled examples per pipeline. Confirming that an optimised plan kept quality needs the same power arithmetic as any comparison: about 120 paired items per decision at a 10 pp difference, about 470 at 5 pp. Reuse the stratified eval set, with a held-out split never used during optimisation, as Anthropic advises for tool iteration.
- (Opinion) Because the domain answers are numeric and time-stamped, the optimiser's quality metric should be the code-checked numeric and attribution score, not an LLM-judge score. Abacus's judge fallback has unquantified agreement with labels.

### Gaps
- No published evidence was found on the per-domain labelled-set size needed for a learned router to beat a fixed rule-based cascade.
- No study was found of caching correctness for time-varying data answers specifically.
- Prompt-caching cost and latency numbers were not researched here; see the provider docs.
