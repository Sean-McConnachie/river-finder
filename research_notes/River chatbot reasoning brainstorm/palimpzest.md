# Palimpzest (MIT DSG) as a foundation for a river/whitewater question-answering "reasoning" chatbot

Research date: 2026-12-02. Sources read via the web (GitHub pages, raw files and the GitHub REST API, arXiv abstracts and HTML, PyPI, palimpzest.org). Nothing was cloned or installed. "Paper says" and "code does" are kept apart below. The CIDR 2025 PDF could not be read on this box (no PDF text tools), so the CIDR paper is covered through its CIDR abstract page and the longer arXiv version 2405.14696v2 it grew from.

## 1. What is Palimpzest, how mature is it, and what does the code support today?

### Takeaway
Palimpzest (PZ) is an MIT-licensed Python library (PyPI `palimpzest`, latest 1.5.3 from 13 Apr 2026, Python >= 3.12, "Beta") for writing pipelines of LLM-powered "semantic operators" over unstructured data. A cost-based optimizer (Abacus) picks models and prompting strategies for each operator. Claude models are supported through LiteLLM, but only those in PZ's built-in model table. Activity peaked in 2025 and early 2026: no release since April 2026, and the last push to any branch is 17 Sep 2026, a work-in-progress optimizer refactor. The research group's newer work has moved to a successor system, Carnot.

### Cited Findings
- **Identity.** The repo tagline is "A System for Optimized Semantic Computation". The licence is MIT. At the time of reading: 250 stars, 54 forks, 896 commits on `main`. The README cites two papers: the CIDR 2025 Palimpzest paper and the Abacus paper (arXiv 2505.14661). — [GitHub repo](https://github.com/mitdbg/palimpzest)
- **Docs site.** The site's tagline is "Optimized Execution for Semantic Operators". It claims "multi-modal joins, maps, and filters over text, images, audio, and tables" and an optimizer that "can use labels, an LLM judge, or both". It is listed as an MIT Data Systems Group project. — [palimpzest.org](https://palimpzest.org)
- **Releases.** PyPI history runs from 0.1.0 (28 May 2024) through 0.3.0 (18 Jan 2025), 0.8.0 (25 Aug 2025) and 1.0.0 (19 Oct 2025) to 1.5.3 (13 Apr 2026). There are about 80 releases, many of them same-day patch bumps. The single maintainer on PyPI is `mdrusso`, and the author is "MIT DSG Semantic Management Lab". — [PyPI release history](https://pypi.org/project/palimpzest/#history)
- **Main-branch commits, 2026.** Jan 2026: reasoning-effort controls. Feb 2026: "loosen anthropic version", and "Improved Caching and Support for Local Model Execution w/vLLM" (#287). Mar 2026: "Add Support For Azure OpenAI Models; Deprecate Llama 3.2 3B" (#293), and "Security Patch for LiteLLM" (#296). Apr 2026: "Added policy parametrization from kwargs" (#301). The 2025 history includes "Renamed `retrieve()` --> `sem_topk()`" (#245, 19 Oct 2025) and "Adding Min, Max, and Semantic Aggregation Operators" (#243, 3 Oct 2025). — [GitHub commits (main)](https://github.com/mitdbg/palimpzest/commits/main)
- **Repo activity (GitHub API).** The repo was created on 20 Jan 2024; its last push was 17 Sep 2026. The `cluster_optimizer` branch has "In flight changes to interface of optimizer and sampler", dated 17 Sep 2026. Other branches: `273-create-initial-bayesianoptimizer-class` (last commit May 2026), semantic group-by (`sem-gby-staging-dev`, Mar 2026) and SemBench evaluation scripts. Nine contributors are listed. The top contributor (`mdr223`) has 508 commits and the next (`vitaglianog`) has 160. — [GitHub branches](https://github.com/mitdbg/palimpzest/branches), [contributors](https://github.com/mitdbg/palimpzest/graphs/contributors)
- **Open issues and PRs.** These include "`sem_filter` with images and local vLLM model hangs" (#297, Apr 2026) and "`sem_agg` TypeError" (#300, Apr 2026). The fix PR for #300 (#304, opened 14 Sep 2026) was still open. Also open: "sentence-transformers as an optional dependency" (#289) and "per-operator physical implementation hints" (#295). — [GitHub issues/PRs](https://github.com/mitdbg/palimpzest/pulls?q=is%3Apr)
- **Anthropic and other providers (code).** `constants.py` maps providers to API-key environment variables: openai, anthropic (`ANTHROPIC_API_KEY`), together_ai, vertex_ai, gemini, azure and hosted_vllm. Model constants include `CLAUDE_3_7_SONNET`, `CLAUDE_4_SONNET`, `CLAUDE_4_5_SONNET` (claude-sonnet-4-5-20250929), `CLAUDE_3_5_HAIKU` and `CLAUDE_4_5_HAIKU` (claude-haiku-4-5-20251001), with Claude 3.5 Sonnet commented out as "retired 10/28/2025". The other constants are GPT-4o/4.1/5/5.2, o4-mini, Gemini 2.0/2.5/3 (Vertex and AI Studio), Llama 3.x and DeepSeek on Together, Llama 4 Maverick, Azure OpenAI, and the embedding models `text-embedding-3-small`, `clip-ViT-B-32` and `ollama/nomic-embed-text`. — [constants.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/constants.py)
- **Model registry gating.** `Model.__init__` raises "Palimpzest currently does not contain information about this model" for any model id missing from its metrics table, unless an `api_base` is given (local vLLM). The table, `pz_models_information.json`, has 52 entries. Each holds per-token USD prices, cache prices, seconds per output token and an MMLU-Pro score, which serves as the quality prior. Claude Opus 4.5 (`anthropic/claude-opus-4-5-20251101`) is in the JSON but has no named constant. — [constants.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/constants.py), [pz_models_information.json](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/utils/pz_models_information.json)
- **Dependencies (pyproject 1.5.3).** About 31 runtime dependencies: `anthropic>=0.79.0`, `openai`, `google-genai`, `together`, `litellm>=1.81.11,<1.82.7`, `chromadb>=1.0.15`, `sentence-transformers==5.0.0`, `smolagents[toolkit]`, `gradio`, `fastapi`, `datasets`, `numpy==2.0.2` (pinned), `psutil==5.9.5` (pinned), `pandas`, `pyarrow`, `pypdf`, and even `pytest`, `pytest-mock` and `ruff` as runtime dependencies. `vllm` is an optional extra. — [pyproject.toml](https://github.com/mitdbg/palimpzest/blob/main/pyproject.toml)

### Inferences
- PZ is a research artifact with real users, not an abandoned project. But the release cadence fell sharply after April 2026, and the lead author's newer work (the Deep-Research/Context extension, then Carnot) has moved on to its own repo. Expect slow fixes. Also expect API churn: `retrieve()` was renamed to `sem_topk()` in October 2025, and the policy kwargs changed in April 2026.
- Claude works, but only models in PZ's table can be used. A newer model (for example Opus 4.6+, which Carnot already lists) needs an edit to `pz_models_information.json` or a fork. Price and latency entries also drive the optimizer's cost model, so stale or wrong entries bias plan choice. Example: the Haiku 4.5 entry lists output at $1.25/MTok and cache reads at $2/MTok, which looks inconsistent with Anthropic's list price. This was not checked against Anthropic's pricing page in this session.
- **Conflict with river-finder.** The `numpy==2.0.2` pin conflicts with the river-finder venv, which has numpy 2.5.4 installed and requires `numpy>=2.0`. `sentence-transformers` pulls in torch. Any trial needs its own venv or service, not the river-finder environment.

### Gaps
- No exact download counts were collected. The PyPI badge exists, but the number was not captured.
- It is not known whether the `cluster_optimizer` refactor will land, or whether any 2.x release is planned. Nothing public was found.

## 2. What abstractions does Palimpzest give, and what does a pipeline look like in code?

### Takeaway
PZ is a lazily evaluated, DataFrame-like `Dataset` API. Semantic operators (`sem_map`, `sem_flat_map`, `sem_filter`, `sem_join`, `sem_agg`, `sem_topk`) sit beside relational and UDF operators. The program compiles to a logical plan, and the optimizer maps each logical operator to one of many physical implementations: model choice, mixture-of-agents, critique-and-refine, reduced-context RAG, split-merge, nested-loop or embedding join. Code synthesis and model cascades appear in the 2024 paper but are not in today's rule set.

### Cited Findings
- **Quickstart pipeline (docs).**
  ```python
  import palimpzest as pz
  emails = pz.TextFileDataset(id="enron-emails", path="emails/")
  emails = emails.sem_map([
      {"name": "subject", "type": str, "desc": "the subject of the email"},
      {"name": "sender", "type": str, "desc": "the email address of the sender"},
      {"name": "summary", "type": str, "desc": "a brief summary of the email"},
  ])
  emails = emails.sem_filter('The email refers to one of the following business transactions: "Raptor", "Deathstar", "Chewco", and/or "Fat Boy"')
  emails = emails.sem_filter("The email contains a first-hand discussion of the business transaction")
  output = emails.run(max_quality=True)        # or:
  validator = pz.Validator(model=pz.Model.GPT_5)
  output = emails.optimize_and_run(max_quality=True, validator=validator)
  print(output.to_df(cols=["filename", "sender", "subject", "summary"]))
  print(output.execution_stats.total_execution_cost)
  ```
  Columns can be given as a list of dicts or as a pydantic `BaseModel`. — [Quickstart](https://github.com/mitdbg/palimpzest/blob/main/website/docs/getting-started/quickstart.mdx)
- **Dataset API (code).** `Dataset` exposes:
  - Semantic: `sem_join(other, condition, how)`, `sem_filter(filter, depends_on)`, `sem_map(cols)`, `sem_add_columns`, `sem_flat_map(cols)`, `sem_agg(col, agg)`, and `sem_topk(index: chromadb Collection, search_attr, output_attrs, search_func, k)`.
  - Relational and UDF: `join(other, on, how)` (relational), `filter`, `map`, `flat_map`, `add_columns(udf)`, `count`, `average`, `sum`, `min`, `max`, `groupby(GroupBySig)`, `limit`, `distinct` and `project`.
  - Execution: `run(config, **kwargs)` and `optimize_and_run(config, train_dataset, validator, **kwargs)`.

  — [dataset.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/core/data/dataset.py)
- **Readers (code).** `MemoryDataset` (a list of dicts or a pandas DataFrame), `TextFileDataset`, `PDFFileDataset`, `HTMLFileDataset`, `ImageFileDataset`, `XLSFileDataset` and `AudioFileDataset`. Custom sources subclass `pz.IterDataset` and implement `__len__` and `__getitem__`, returning dicts. Multimodal fields use `pz.ImageFilepath` and `pz.AudioFilepath`. — [iter_dataset.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/core/data/iter_dataset.py), [dataset guide](https://github.com/mitdbg/palimpzest/blob/main/website/docs/user-guide/dataset.mdx)
- **`sem_topk` is the retrieval operator.** It works per row: each row is augmented with the top-K entries from a vector index. "currently PZ only supports `chromadb.Collection` objects as indices". If `k` is not set, the optimizer can search for it under `optimize_and_run()`. — [sem_topk docs](https://github.com/mitdbg/palimpzest/blob/main/website/docs/user-guide/operators/sem_topk.mdx)
- **`sem_join`** supports `how` = inner/left/right/outer and multimodal joins (images to text, even images to audio). — [sem_join docs](https://github.com/mitdbg/palimpzest/blob/main/website/docs/user-guide/operators/sem_join.mdx)
- **Physical implementation rules (code, `rules.py`).** `NonLLMConvertRule`, `LLMConvertBondedRule` (single call, model selection), `RAGRule` (chunk sizes 1000/2000/4000 characters; 1, 2 or 4 chunks per field), `MixtureOfAgentsRule`, `CritiqueAndRefineRule`, `SplitRule`, `TopKRule`, `NonLLMFilterRule`, `LLMFilterRule`, `RelationalJoinRule`, `NestedLoopsJoinRule`, `EmbeddingJoinRule`, `SemanticAggregateRule`, `AggregateRule`, `AddContextsBeforeComputeRule` and `BasicSubstitutionRule`. — [rules.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/query/optimizer/rules.py)
- **Config switches.** `QueryProcessorConfig` has `allow_model_selection`, `allow_rag_reduction`, `allow_mixtures` and `allow_critic` (all True), `allow_split_merge` (False), and `available_models` / `remove_models`. Execution settings: `execution_strategy="parallel"`, `max_workers=64`, `join_parallelism=64`, `reasoning_effort`. Sampling settings: `k=6`, `j=4`, `sample_budget=100`, `sample_cost_budget`, `seed=42`, `priors`. — [config.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/query/processor/config.py)
- **Abacus physical space (paper).**
  - Map and filter: Model Selection; Mixture-of-Agents (1–3 proposers, temperatures 0.0, 0.4 or 0.8, an aggregator model); Reduced-Context Generation (chunk and embed, keep top-k); Critique-and-Refine.
  - Join: Nested Loops (one LLM call per pair) and Embedding Join (embedding thresholds, with in-between pairs sent to an LLM).
  - Size: about 2,800 physical operators per map and about 3,000 in total with all LLMs.
  - Logical operators: Scan, Map, Filter, Join, Top-K, Project, Aggregate, Limit.

  — [Abacus, arXiv 2505.14661v3](https://arxiv.org/html/2505.14661v3)
- **2024 prototype (paper).**
  - Operators: Convert (schema to schema) and Filter (natural language or UDF), with lazy execution.
  - Logical rewrites: filter and convert reordering, with dependencies declared by the user (`depends_on`).
  - Physical optimizations implemented: model selection, code synthesis, multi-data prompt marshaling, input token reduction.
  - Described but not implemented: output token reduction, model cascades, knowledge distillation, workload-aware KV-cache scheduling.

  — [arXiv 2405.14696v2](https://arxiv.org/html/2405.14696v2)
- **Prompt caching (code).** The caching demo shows provider prompt caching for a large static context reused across many inputs: "OpenAI ... Automatic prefix caching; Anthropic ... Explicit cache_control markers; Gemini: Implicit caching". Execution stats report cache-read and cache-creation tokens. — [caching-demo.py](https://github.com/mitdbg/palimpzest/blob/main/demos/caching-demo.py), [commit #287](https://github.com/mitdbg/palimpzest/commits/main)

### Inferences
- **No model cascades today.** Searches of the current file tree and rule list found no code-synthesis or model-cascade operator. The only "cascades" in the code is the Pareto-Cascades plan-search algorithm, which is unrelated to cheap-then-expensive model cascades. Treat the code synthesis and cascades of the 2024 paper as historical. The 2024 paper itself described cascades as not implemented.
- **What fits the river data.** The programming model fits "for every record, extract/classify/filter with an LLM". The reach table could be loaded with `MemoryDataset(vals=DataFrame)`. But the semantic operators issue one LLM call per row (or per row pair for joins), so they suit text-bearing subsets (guidebook passages, geology descriptions, a shortlist of reaches), not 100k-row metric tables.

### Gaps
- It was not confirmed whether a chosen physical plan can be serialized and replayed later without re-optimizing. No such API was found in the docs read.
- The 2024 paper's "operators are not pipelined" limitation was not checked against the current parallel strategy.

## 3. How does the optimizer (Abacus) work, and how does it measure "quality"? What labelled data does it need?

### Takeaway
Abacus (Russo et al., PVLDB 19(5), 2026) runs multi-armed-bandit sampling of physical operators on a few inputs, then runs Pareto-Cascades to pick the plan that best meets an objective. Objectives can be constrained, such as max quality at a fixed cost. Quality comes from user score functions over labels (a "typical" validation set is 5–10 inputs, labels possibly partial), from an LLM judge (default o4-mini), or from priors. Plan quality is the product of operator qualities, which assumes the operators are independent.

### Cited Findings
- **Paper metadata.** "Abacus: A Cost-Based Optimizer for Semantic Operator Systems". Authors: Matthew Russo, Chunwei Liu, Sivaprasad Sudhir, Gerardo Vitagliano, Michael Cafarella, Tim Kraska, Samuel Madden. Versions: v1 20 May 2025, v2 17 Jun 2025, v3 3 Feb 2026. "To be published in VLDB'26"; PVLDB 19(5): 1060–1073. — [arXiv abs 2505.14661](https://arxiv.org/abs/2505.14661)
- **Algorithm (paper).**
  1. Compile the program to a logical plan and apply implementation rules.
  2. Sample an initial frontier of *k* physical operators per logical operator.
  3. Process *j* inputs per round and update the cost model.
  4. Replace dominated operators, using UCB/LCB = μ ± α·√(log N / n_i) per metric, with α = 0.5 × the observed spread.
  5. Repeat until budget *B* (dollars or operator calls) is spent, then run ParetoCascades.

  ParetoCascades keeps a Pareto frontier per group rather than a single best plan; Theorem 3.1 says sub-plans of Pareto-optimal plans are Pareto-optimal under independence. The cost model: plan quality is the product of operator qualities, cost is the sum, latency is the longest path. — [Abacus HTML](https://arxiv.org/html/2505.14661v3)
- **Quality data (paper).** "A typical validation dataset contains 5-10 inputs with (possibly partial) labels". Without validation data, sampling draws from the input dataset. An LLM judge (default o4-mini) scores outputs when labels are missing, including intermediate outputs. Two kinds of prior:
  - "Naive" priors: quality from the models' MMLU-Pro, cost from token prices.
  - "Sample-based" priors: each operator run on 5 training samples.

  No fully label-free results are reported. — [Abacus HTML](https://arxiv.org/html/2505.14661v3)
- **Quality data (docs and code).** `.run()` uses prior beliefs only, with no sampling. `.optimize_and_run()` runs Abacus with default k=6, j=4 and a sample budget of n=100 operator-input pairs. It asserts that a `train_dataset` or a `validator` is given. Labels go in by subclassing `pz.Validator` and implementing `map_score_fn`, `filter_score_fn`, `flat_map_score_fn`, `join_score_fn` or `topk_score_fn`. Each returns a score in [0,1] or `None`; unimplemented functions fall back to the LLM judge. The docs say "even using as few as 5-10 labels can significantly improve the quality of the optimized plan" and recommend labels over the judge. `train_dataset` must share the test dataset's `id`. — [optimization guide](https://palimpzest.org/docs/user-guide/optimization), [validator.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/validator/validator.py), [dataset.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/core/data/dataset.py)
- **Policies (code).** `MaxQuality`, `MinCost`, `MinTime`, `MaxQualityAtFixedCost(max_cost)`, `MaxQualityAtFixedTime(max_time)`, `MinCostAtFixedQuality(min_quality)` and `MinTimeAtFixedQuality(min_quality)`. Cost and time bounds apply to the whole dataset run. — [policy.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/policy.py), [optimization guide](https://palimpzest.org/docs/user-guide/optimization)
- **2024 prototype, for contrast.** Quality was estimated against a "champion model" (GPT-4 output as proxy ground truth). "Sentinel plans" (GPT-3.5, Mixtral-8x7B, GPT-4) ran on 5% of the input to gather statistics. There were 234 / 10,140 / 1,950 candidate physical plans for the three workloads. The authors call the algorithm "admittedly naive", with no rigorous termination criterion. — [arXiv 2405.14696v2](https://arxiv.org/html/2405.14696v2)
- **Stated limitations (Abacus).** The operator-independence assumption can mislead estimates; Bayesian optimization is planned. Frontier updates are sequential, which slows optimization. High variance in EmbeddingJoin hurt MMQA cost and latency minimization. — [Abacus HTML](https://arxiv.org/html/2505.14661v3)

### Inferences
- **"Quality first" fits this design.** Labels plug in per operator as Python score functions. One labelled dataset of question to expected intermediate fields and final answer can drive optimization of each sub-step. But "5–10 labels" is enough to rank operators during a sample, not to certify a chatbot's accuracy. A held-out evaluation set of hundreds of graded questions is still needed. That is an inference: the papers report test splits of 100–250 items for evaluation, separate from optimization.
- The product-of-qualities model assumes errors compound independently. In a multi-hop chatbot answer, a wrong retrieval makes downstream steps fail together. Expect optimizer estimates to be optimistic for deep pipelines.
- **OpenAI defaults.** The default judge is OpenAI o4-mini and the default embeddings are OpenAI's. A Claude-only deployment must pass `pz.Validator(model=<Claude model>)` and configure non-OpenAI embeddings; PR #283 "Allowing other provider than OpenAI for embeddings" was merged in Feb 2026.

### Gaps
- No public evidence was found on how stable the optimizer's plan choice is across reruns on the same small validation set. Only mean ± SD of final metrics over 10 trials is reported.
- No guidance was found on label counts for multi-operator programs beyond "5–10", or on the number of labels per operator versus per pipeline.

## 4. What are the reported results, and on which benchmarks?

### Takeaway
The papers report large cost and runtime cuts at equal or better quality, against GPT-4-only (2024) and against LOTUS/DocETL (Abacus, 2025–26). The gains depend on the workload: on CUAD, LOTUS was cheaper and faster, and on MMQA the gain was about 7%. An independent benchmark (SemBench, run with the optimizer turned off) puts PZ mid-pack: good quality on filters, costliest on one scenario's averages, and very slow on one large join.

### Cited Findings
- **2024 arXiv paper.** "A Declarative System for Optimizing AI Workloads", Liu, Russo, Cafarella, Cao, Chen, Chen, Franklin, Kraska, Madden, Vitagliano; v1 23 May 2024, v2 29 May 2024. Workloads:
  - Legal Discovery: 1,000 Enron emails.
  - Real Estate Search: 100 listings.
  - Medical Schema Matching: 11 spreadsheets, 49 tables.

  Single-threaded: plans up to 3.3x faster and 2.9x cheaper than a GPT-4 baseline, with better F1. With parallelism (32 workers, Policy A): Legal Discovery fell from 16,712 s / $51.00 / F1 0.97 (GPT-4, single-threaded) to 185 s / $5.60 / F1 0.81, a "90.3x speedup at 9.1x lower cost" for 83.5% of the baseline F1. Real Estate: 20.0x faster, 2.9x cheaper, F1 0.80 vs 0.75. Medical: 5.6x faster, 1.5x cheaper, F1 0.46 vs 0.45. 7 of 9 policy constraints were met. The prototype was about 9,200 lines of Python. — [arXiv abs](https://arxiv.org/abs/2405.14696), [HTML v2](https://arxiv.org/html/2405.14696v2)
- **CIDR 2025 version.** "Palimpzest: Optimizing AI-Powered Analytics with Declarative Query Processing". It adds Rana Shahout to the authors. Its abstract reports plans "up to 3.3x faster and 2.9x cheaper" than a baseline in a single-thread setup, with better F1. — [CIDR 2025 page](https://vldb.org/cidrdb/2025/palimpzest-optimizing-ai-powered-analytics-with-declarative-query-processing.html)
- **Abacus results (paper, Table 2, max quality, 10 trials).** Test splits: BioDEX 250, CUAD 100, MMQA 100. Baselines were restricted to GPT-4o-mini, text-embedding-3-small and clip-ViT-B-32. Sample budget: 50 × the number of semantic operators, with k=6, j=4. — [Abacus HTML](https://arxiv.org/html/2505.14661v3)

  | Benchmark | System | Quality | Total cost | Total time | Optimization cost / time |
  |---|---|---|---|---|---|
  | BioDEX (RP@K) | DocETL | 0.193 | $6.54 | 1,435 s | $3.50 / 427 s |
  | BioDEX | LOTUS | 0.216 | $18.9 | 2,348 s | – |
  | BioDEX | **Abacus** | **0.261** | **$0.89** | **450 s** | **$0.18 / 303 s** |
  | CUAD (F1) | DocETL | 0.475 | $7.05 | 1,820 s | $6.04 / 1,540 s |
  | CUAD | LOTUS | 0.234 | $0.20 | 125 s | – |
  | CUAD | **Abacus** | **0.662** | **$0.69** | **450 s** | **$0.19 / 318 s** |
  | MMQA (F1) | GPT-4o-mini, no context | 0.160 | <$0.003 | 78 s | – |
  | MMQA | LOTUS | 0.284 | $14.3 | 1,208 s | – |
  | MMQA | **Abacus** | **0.304** | **$13.1** | **1,149 s** | **$0.17 / 598 s** |
- **Abacus headline.** The abstract claims "6.7%–39.4% better quality", "10.8x cheaper and 3.4x faster on average" than the next-best system. — [arXiv abs 2505.14661](https://arxiv.org/abs/2505.14661). Recomputed from Table 2:
  - Quality: +20.8% (BioDEX), +39.4% (CUAD), +7.0% (MMQA).
  - Cost versus the next-best-quality system: about 21x, about 10x and about 1.1x cheaper, which averages to about 10.8x.
  - Runtime: about 5.2x, about 4.0x and about 1.05x faster, which averages to about 3.4x.

  So the average is dominated by BioDEX. (The web-fetch summarizer also reported different Section 4.3 percentages, 20.3/18.7/39.2%, which could not be checked directly.)
- **Abacus, other objectives.** Min-cost and min-time plans (Table 3) cut quality sharply on CUAD: 0.05 at $0.12, and 0.10 at 55 s. On MMQA the min-cost plan cost more than the max-quality plan ($16.0). Priors improved quality at a fixed budget by up to 1.60x (CUAD) and 1.43x (BioDEX), and by up to 3.02x and 2.01x in the constrained setting. 91.6% (BioDEX) and 93.3% (CUAD) of constrained plans met their constraint. In the ablation, priors gave a 3.5x better objective and 1.8x more constraint satisfaction. — [Abacus HTML](https://arxiv.org/html/2505.14661v3)
- **Independent benchmark (SemBench).** "SemBench: A Benchmark for Semantic Query Processing Engines", Lao, Zimmerer, Ovcharenko, Cong, Russo, Vitagliano, …, Schelter, Kipf, Trummer; v2 16 Mar 2026; VLDB 2026 per its listing. It has 5 scenarios and 55 queries over text, image, audio and tables. PZ 0.8.2 was run with "the Abacus optimizer turned off", MaxQuality from priors and model selection disabled. All systems used gemini-2.5-flash with parallelism 20.
  - Movie-scenario averages:

    | System | Cost | Quality | Latency |
    |---|---|---|---|
    | PZ | $0.82 | 0.73 | 115.2 s |
    | LOTUS | $0.62 | 0.68 | 147.9 s |
    | ThalamusDB | $0.02 | 0.82 | 82.6 s |
    | BigQuery | $0.55 | 0.75 | 42.2 s |
  - PZ Movie Q1 (filter): $0.001, quality 1.00, 3.8 s, against LOTUS 33.1 s and BigQuery 26.3 s.
  - PZ Movie Q7 (join): $7.72, quality 0.68, 1,056 s.
  - PZ supported all visible Movie and E-Commerce queries, including ranking, which ThalamusDB did not.

  — [SemBench arXiv HTML v2](https://arxiv.org/html/2511.01716v2), [VLDB PDF](https://www.vldb.org/pvldb/vol19/p1754-trummer.pdf)

### Inferences
- **Weak absolute quality on hard tasks.** BioDEX RP@K is 0.26 and MMQA F1 is 0.30, even for the best plans. The optimizer improves relative to baselines; it does not make hard multi-hop QA reliable.
- **Self-evaluation.** The Abacus results are the authors' own system against competitors limited to one cheap model. SemBench, co-authored by PZ authors but run with the optimizer off, shows no clear PZ advantage. Weigh the headline numbers with that in mind.

### Gaps
- The SemBench HTML was cut off before its system-comparison and conclusions sections, so the paper's own verdict on PZ and its scalability findings (memory over 200 GB "for some academic systems") could not be tied to PZ.

## 5. Has Palimpzest (or related MIT DSG work) been used for interactive or conversational QA? Is there a natural-language-to-pipeline front end?

### Takeaway
Yes, three times, each early-stage:
- **PalimpChat** (SIGMOD 2025 demo): a ReAct agent (Archytas) that writes PZ code from chat, inside a Jupyter-based chat notebook.
- **Context + `compute`/`search`** (in PZ's code; CIDR 2026 vision paper): smolagents CodeAgents that write and run optimized PZ programs from natural-language instructions.
- **Carnot** (VLDB 2026 demo, own repo, depends on PZ): natural language compiled into an editable execution graph in a notebook UI, with a conversation module and Claude support.

None reports interactive latency. Measured runs take minutes per question.

### Cited Findings
- **PalimpChat.** "PalimpChat: Declarative and Interactive AI analytics", Liu, Vitagliano, Rose, Prinz, Samson (Jataware), Cafarella; arXiv 2502.03368, 5 Feb 2025; SIGMOD Companion 2025 demo. It uses Archytas (ReAct). Tools are `@tool()` Python functions wrapping templated PZ snippets, and the authors found docstring examples improved agent quality. The loop: the user picks an optimization goal, runs, then refines by chat or downloads a Jupyter notebook. It runs inside Beaker (a Jupyter-based notebook chat). Case study: 11 papers, 6 datasets extracted, about 240 s, about $0.35. The authors call it an "early, but promising, prototype". — [PalimpChat HTML](https://arxiv.org/html/2502.03368v1)
- **PalimpChat demo.** The website links a demo at a raw IP address, `http://3.213.4.62:8888/`. Its availability was not verified. — [palimpzest.org/palimpchat](https://palimpzest.org/palimpchat)
- **Deep Research paper.** "Deep Research is the New Analytics System: Towards Building the Runtime for AI-Driven Analytics", Russo & Kraska; arXiv 2509.02751, 2 Sep 2025; listed for CIDR 2026.
  - It adds a `Context` (a Dataset with a natural-language description, an index method and custom tools) and `compute`/`search` operators. Both are implemented as smolagents CodeAgents that can call a tool which writes and runs an optimized PZ program.
  - A ContextManager embeds and caches descriptions of materialized Contexts for reuse, compared to materialized views.
  - Kramabench legal-easy-3 (132 CSV/HTML files):

    | System | Error | Cost | Time |
    |---|---|---|---|
    | PZ compute | 0.02% | $1.17 | 583 s |
    | Hand-built semantic-operator program | 17.00% | $1.66 | 215 s |
    | CodeAgent | 27.56% | $0.03 | 77 s |
  - Enron (250 emails):

    | System | F1 | Cost | Time |
    |---|---|---|---|
    | PZ compute | 98.67% | $0.87 | 546 s |
    | CodeAgent | 50.53% | $0.08 | 37 s |
    | CodeAgent+ | 98.67% | $3.76 | 2,000 s |
  - Headline: 1.95x F1, and 76.8% / 72.7% cost and time savings.
  - Evaluation: two queries, three runs each; multi-turn dialogue was not studied.

  — [arXiv HTML 2509.02751](https://arxiv.org/html/2509.02751v1), [CIDR 2026 listing](https://vldb.org/cidrdb/2026/deep-research-is-the-new-analytics-system-towards-building-the-runtime-for-ai-driven-analytics.html)
- **Context in PZ's code.** `Context(Dataset)` exposes `compute(instruction)` and `search(search_query)` and collects `tool_*` methods as agent tools. The embedded PZ_INSTRUCTION prompt teaches a CodeAgent to write PZ programs. The ContextManager stores contexts in a persistent chromadb under `PZ_DIR`, with OpenAI `text-embedding-3-small` when a key is present. The `search` operator hard-codes `openai/gpt-4o-mini-2024-07-18`; `claude-3-7-sonnet` is commented out. — [context.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/core/data/context.py), [context_manager.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/core/data/context_manager.py), [search.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/query/operators/search.py)
- **Carnot paper.** "Carnot: Interpretable, Interactive, and Optimized Execution of Deep Research Queries", Russo, Agarwal, Li, Gu, Cafarella, Khattab, Kraska, Madden; arXiv 2608.09532, 10 Aug 2026; VLDB 2026 demo, PVLDB 19(12): 4642–4645. It compiles natural-language requests into physical execution graphs shown in a notebook. Users can critique the plan, run operators step by step, inspect intermediate data, and edit code or operator instructions. An optimizer tunes to user cost or latency constraints. — [arXiv abs 2608.09532](https://arxiv.org/abs/2608.09532)
- **Carnot repo.** MIT licence, 8 stars, created 15 Sep 2025, last push 12 Oct 2026. Live demo at dev.carnot-research.org (Gmail login). It is package `carnot-ai` 0.1.0 and depends on `palimpzest>=1.2.0`, `smolagents`, `faiss-cpu`, `chromadb`, `PyMuPDF`, `python-docx/pptx` and `s3fs`. Modules include `agents/planner.py`, `conversation/conversation.py` (multi-turn messages, `condense(query)`), `memory`, `index/sem_indices.py`, `index/summary_layer.py`, `plan/feedback.py`, and operators `sem_filter`, `sem_map`, `sem_flat_map`, `sem_join`, `sem_topk`, `sem_groupby`, `sem_agg`, `code` and `reasoning`. The model list includes `anthropic/claude-opus-4-6-20260205` and `claude-sonnet-4-5`. — [Carnot repo](https://github.com/mitdbg/carnot), [pyproject](https://github.com/mitdbg/carnot/blob/dev/pyproject.toml), [model_ids.py](https://github.com/mitdbg/carnot/blob/dev/src/carnot/optimizer/model_ids.py)

### Inferences
- MIT DSG's own path toward "chat over data" runs through agentic planning on top of PZ (PalimpChat, then Context/compute, then Carnot), not PZ's batch optimizer alone. That matches the river chatbot's shape: plan, then call tools, then show evidence. Carnot is the closest analogue, but it is a 4-page demo with a single main developer and few users.
- **Latency.** Every measured agentic run took 37 s to 2,000 s, and PalimpChat took about 240 s for 11 papers. None of these systems is tuned for sub-10-second answers to a chat question.

### Gaps
- No user studies, multi-turn evaluations or latency percentiles were found for PalimpChat, PZ Context or Carnot.
- Carnot's planner and optimizer internals were not read beyond file names and the model list.

## 6. Limitations for an interactive paddler chatbot (latency, determinism, structured/numeric, geospatial, time series, dependency footprint)

### Takeaway
PZ is built for batch semantic ETL and analytics over many unstructured records, not for low-latency QA. It has no SQL, geospatial or time-series operators: numeric and relational work happens in Python UDFs and simple aggregates. Optimization costs minutes per program, and the dependency stack is heavy and pinned.

### Cited Findings
- **Optimization overhead.** Abacus optimization took 303–598 s and $0.17–0.19 per program on the paper benchmarks; full runs took 450–1,149 s. — [Abacus HTML](https://arxiv.org/html/2505.14661v3)
- **Per-query latencies elsewhere.**
  - SemBench (optimizer off): a PZ filter query took 3.8 s, the worst join 1,056 s.
  - Context `compute`: 546–583 s per query.
  - PalimpChat case: about 240 s.

  — [SemBench](https://arxiv.org/html/2511.01716v2), [Deep Research paper](https://arxiv.org/html/2509.02751v1), [PalimpChat](https://arxiv.org/html/2502.03368v1)
- **Determinism.**
  - Generators default to `temperature=0.0`. — [generators.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/query/generators/generators.py)
  - The optimizer config has `seed=42`. — [config.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/query/processor/config.py)
  - Mixture-of-agents proposers sample at temperatures 0.0, 0.4 or 0.8, and Abacus reports results as mean ± SD over 10 trials. — [Abacus HTML](https://arxiv.org/html/2505.14661v3)
- **Structured and numeric operators.** The relational side is `join(on=…)`, UDF `filter`/`map`/`add_columns`, `count`, `average`, `sum`, `min`, `max`, `groupby`, `distinct`, `project` and `limit`. Semantic group-by is still a draft PR (#291). — [dataset.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/core/data/dataset.py), [PR list](https://github.com/mitdbg/palimpzest/pulls?q=is%3Apr)
- **Retrieval index.** Only `chromadb.Collection` is supported for `sem_topk`. — [sem_topk docs](https://github.com/mitdbg/palimpzest/blob/main/website/docs/user-guide/operators/sem_topk.mdx)
- **Paper-stated limitations (2024).** Records whose conversion fails are dropped silently. The result cache works per dataset, not per record, and does not record quality. Users declare operator dependencies themselves. Parallel operators are not pipelined. — [arXiv 2405.14696v2](https://arxiv.org/html/2405.14696v2)
- **Dependencies.** These include `numpy==2.0.2`, `psutil==5.9.5`, `sentence-transformers==5.0.0`, `litellm<1.82.7`, `chromadb`, `gradio`, `fastapi`, `smolagents[toolkit]`, and the four provider SDKs (anthropic, openai, google-genai, together); Python >= 3.12. — [pyproject.toml](https://github.com/mitdbg/palimpzest/blob/main/pyproject.toml)
- **Open bugs.** `sem_filter` with images on local vLLM hangs (#297), and a `sem_agg` TypeError (#300) is unfixed as of the last activity. — [GitHub PRs/issues](https://github.com/mitdbg/palimpzest/pulls?q=is%3Apr)

### Inferences
- **Geospatial and time series are out of scope.** Nothing in PZ understands geometries, CRS, catchment topology or hourly series. In river-finder these live in parquet/gpkg/npz: reaches, network, `rain/obs|fc_ecmwf.npz`, `rain/totals.npz`. They would have to be pre-computed by existing code (geopandas, numpy) and handed to PZ as plain columns or text. For those parts PZ adds nothing over direct tool calls.
- **Determinism is not guaranteed.** Temperature 0 does not make provider outputs bit-identical, and plan choice depends on sampled inputs. A chatbot that must give stable answers (for example, "is reach X runnable after this rain?") should compute facts deterministically and use LLMs only to phrase answers or reason over retrieved text.
- **Hosting.** The 2024 paper's failure mode of silently dropping records is a correctness risk for "list all reaches that…" questions; whether it persists in 1.5.x was not verified. Together with the numpy pin conflict and the pinned stack, this argues against embedding PZ in river-finder's process or in prod. An isolated venv or service, or borrowing the ideas without the library, is safer.

### Gaps
- No PZ documentation was found on streaming or early results, timeouts, or cancellation, which an interactive UI needs.
- It was not verified whether 1.5.x still drops failed conversions silently or now logs them.

## 7. How does Palimpzest compare with related semantic-operator systems?

### Takeaway
All these systems apply LLM-backed filter, map, join, rank and aggregate operators to tables or documents. PZ stands out for a cost-based, constraint-aware optimizer that chooses among many physical implementations from a few labels. LOTUS stresses operator-level approximations with accuracy guarantees. DocETL stresses agentic rewrites for long, complex documents. Aryn/Sycamore and Carnot put a natural-language planner in front. Snowflake and BigQuery ship SQL-embedded AI functions with proxy-model and cascade optimizations at warehouse scale.

### Cited Findings
- **LOTUS** (Stanford/Berkeley; Patel, Jha, Pan, Gupta, Asawa, Guestrin, Zaharia). "Semantic Operators: A Declarative Model for Rich, AI-based Data Processing", arXiv 2407.11418 (v3 1 Mar 2025). Optimizations reach "up to 1,000×" with "accuracy guarantees relative to a gold reference algorithm". It runs up to 3.6× faster than the highest-quality baselines and improves quality by up to 170% over other LLM analytics systems. — [arXiv abs](https://arxiv.org/abs/2407.11418). It also appears in PVLDB vol. 18. — [VLDB PDF](https://www.vldb.org/pvldb/vol18/p4171-patel.pdf)
- **DocETL** (Berkeley; Shankar, Chambers, Shah, Parameswaran, Wu). arXiv 2410.12189 (v3 1 Apr 2025). Agentic "rewrite directives" plus agent-synthesized validation prompts. Plans are "25 to 80% more accurate than well-engineered baselines", and the project had more than 1.7k GitHub stars by March 2025. — [arXiv abs](https://arxiv.org/abs/2410.12189)
- **Comparative positioning (survey and SABER).** DocETL is described as the only one of LOTUS, DocETL and PZ that handles documents longer than the context window. SABER (Sept 2025) claims PZ lacks semantic join and has only partial aggregation. — [SABER](https://arxiv.org/pdf/2509.00277). This contradicts PZ's code and docs, which have `sem_join` (NestedLoops/Embedding joins, evaluated in Abacus v1 in May 2025) and `sem_agg` (added Oct 2025): [dataset.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/core/data/dataset.py), [Abacus](https://arxiv.org/html/2505.14661v3).
- **Aryn (Sycamore + Luna + DocParse).** "The Design of an LLM-powered Unstructured Analytics System", CIDR 2025. Luna turns natural-language questions into Sycamore semantic plans over DocSets, with an explainability interface. It beats RAG on NTSB accident-report analytics and is Apache 2.0. — [arXiv 2409.00847](https://arxiv.org/abs/2409.00847), [CIDR page](https://vldb.org/cidrdb/2025/the-design-of-an-llm-powered-unstructured-analytics-system.html)
- **ThalamusDB and BigQuery in SemBench.** ThalamusDB had the best Movie-scenario quality (0.82) and lowest cost ($0.02) but lacked rank, map and classify queries. BigQuery was fastest (42.2 s average). — [SemBench](https://arxiv.org/html/2511.01716v2)
- **Snowflake Cortex AISQL.** "Cortex AISQL: A Production SQL Engine for Unstructured Data", arXiv 2511.07663. It uses AI-aware predicate placement (one example went from more than 110,000 model calls to 330), adaptive proxy-to-oracle model cascades, and rewriting semantic joins as classification, which gave 15x–70x. It reports 2x–8x faster plans. — [arXiv](https://arxiv.org/abs/2511.07663), [Snowflake engineering blog](https://www.snowflake.com/en/blog/engineering/cortex-aisql-query-optimization/). An AI_FILTER optimization has been in preview since 23 Sep 2025, claiming 2–10x speed and up to 60% fewer tokens. — [Snowflake release note](https://docs.snowflake.com/en/release-notes/2025/other/2025-09-23-ai-filter-optimization)
- **BigQuery managed AI functions.** `AI.IF` (filter/join), `AI.SCORE` (rank), `AI.CLASSIFY` and `AI.AGG`. An "optimized mode" (preview) uses on-the-fly distillation and proxy models; launch post 12 Nov 2025. — [Google Cloud blog](https://cloud.google.com/blog/products/data-analytics/sql-reimagined-for-the-ai-era-with-bigquery-ai-functions), [BigQuery docs](https://docs.cloud.google.com/bigquery/docs/semantic-analysis), [codelab](https://codelabs.developers.google.com/bigquery-managed-ai-operators)

### Inferences
- For the river chatbot, the useful axis is not which operator set is richest. It is which optimization idea transfers to per-question tool use:
  - PZ/Abacus: label-driven choice of model and strategy per step, under a cost cap.
  - LOTUS and Cortex: proxy-to-oracle cascades with accuracy targets.
  - DocETL: agentic decomposition for long documents.
  - Aryn and Carnot: natural-language planner plus inspectable plan.
- None of these handles geospatial or time-series reasoning natively.

### Gaps
- LOTUS, DocETL and ThalamusDB repos were not checked for current (late 2026) activity or Claude support.
- The 2026 preprint survey (preprints.org 202608.1168) and the Zeng et al. taxonomy (PVLDB 19) were seen only in search snippets.

## 8. Which parts would and would not fit a chatbot answering paddlers' questions over river-finder data?

### Takeaway
Adopting PZ as the chatbot's runtime is a poor fit: it is batch-oriented, slow to optimize, offers no geo or time-series operators, has a pinned and heavy dependency stack, and has slowed down. Its ideas fit well for "quality first, then efficiency":
- a logical/physical split per reasoning step;
- per-step model and strategy choice;
- a validator interface that mixes small labelled sets with an LLM judge;
- MMLU-Pro and price priors;
- bandit sampling under a cost budget;
- Pareto selection under constraints like "max quality at ≤ $X per answer".

PZ itself may still help offline, for semantic ETL over text sources.

### Cited Findings
- PZ's design target is "AI-powered analytical queries" over "arbitrary unstructured data", with optimization trading off runtime, cost and quality. — [CIDR 2025 page](https://vldb.org/cidrdb/2025/palimpzest-optimizing-ai-powered-analytics-with-declarative-query-processing.html)
- The optimizer API takes per-operator score functions over labels, with LLM-judge fallback and constraint policies. — [optimization guide](https://palimpzest.org/docs/user-guide/optimization), [validator.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/validator/validator.py), [policy.py](https://github.com/mitdbg/palimpzest/blob/main/src/palimpzest/policy.py)
- Priors from MMLU-Pro and token prices, or from about 5 samples per operator, improved constrained quality by up to 2–3x in the paper. — [Abacus HTML](https://arxiv.org/html/2505.14661v3)
- Agentic front ends that write PZ programs from natural language exist but measured minutes per query (Sections 5 and 6 above). — [Deep Research paper](https://arxiv.org/html/2509.02751v1), [PalimpChat](https://arxiv.org/html/2502.03368v1)

### Inferences
- **Fits as an offline tool.** Batch extraction and enrichment of the text corpus that grounds answers:
  - `sem_map` to pull grade, portage, access and hazard facts from guidebook or trip-report text into columns;
  - `sem_filter` to triage documents per reach;
  - `sem_join` to link text passages to reach ids;
  - `sem_topk` over a chromadb index of geology, hydrology and region notes.

  Each pipeline can be tuned once with `optimize_and_run(validator=<labels>, policy=MaxQualityAtFixedCost(...))` and the results stored as tables river-finder already understands. This keeps LLM cost out of the chat path.
- **Fits as a design pattern for the online chatbot.** Treat each tool-using step (classify the question type, retrieve background text, summarize a rain outlook, explain a model score) as a logical operator with several physical options (Haiku vs Sonnet vs Opus, with or without retrieval, with or without critique-and-refine). Score options on a labelled question set and pick per step under a per-answer cost or latency cap. This is the Abacus recipe without the library. Bandit sampling with k≈6 options and j≈4 inputs per round needs only small labelled sets per step. A larger held-out set is still required to report end-to-end accuracy.
- **Does not fit.**
  - Structured, numeric, geospatial and time-series facts, such as reach metrics, model scores, `rain totals` per catchment, and flags for forecast windows. These should come from deterministic code or SQL (for example duckdb over the parquet files) exposed as tools, not from per-row LLM operators.
  - Sub-10-second answers: no PZ-family system reports them.
  - Claude-only operation without edits: the default judge and embeddings are OpenAI, and new Claude ids need table entries.
  - Co-installation with river-finder: numpy 2.0.2 is pinned against the 2.5.4 now installed.
- **Watch Carnot.** If a conversational reference implementation from the same group is wanted, Carnot is it: natural language to an editable execution graph, a conversation module, Claude Opus 4.6 and Sonnet 4.5 in its model list. Its immaturity (demo paper, 8 stars, Gmail-gated demo) argues for reading it, not depending on it.

### Gaps
- No case was found of PZ or Carnot applied to geospatial, hydrological or time-series data, or to any domain like river or whitewater QA.
- PZ was not benchmarked with Claude models in any paper read. Abacus used GPT-4o/4o-mini, Llama 3.x, Mixtral and DeepSeek distills; SemBench used gemini-2.5-flash.
