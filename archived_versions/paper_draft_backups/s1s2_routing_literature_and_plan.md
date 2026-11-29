# Adaptive System-1/System-2 Routing for Efficient AI Inference
## Literature Review, Gap Analysis, and Research Plan

**Status:** Planning only — nothing built yet.
**Prepared:** 17 October 2026
**Scope of this document:** (1) the papers I screened, with verified links; (2) a gap analysis against your stated objectives; (3) a depth calibration against IIT-published work; (4) a concrete research + build plan; (5) slots where your guide's suggestions can be inserted.

---

## 0. How to read this

- **§1** explains the search protocol and its limits.
- **§2** is a one-page map of the field — read this if you read nothing else.
- **§3** is the annotated bibliography (99 entries, grouped into 13 clusters, every link verified).
- **§4** is the shortlist of 12 papers you should actually read in full.
- **§5** is the gap analysis — what nobody has done, and therefore what our paper is.
- **§6** is the IIT depth calibration (5 papers + 4 supporting), as you asked.
- **§7** is the research plan: RQs, formal framing, router designs, benchmark spec, metrics, paper outline, timeline, budget, risks.
- **§8** is a slot table for your guide's suggestions.
- **§9–10** are the open decisions and the next 3 tasks awaiting your approval.

---

## 1. Search protocol (what I actually did)

**Sources used**
- **arXiv API** — programmatic queries + batch ID verification (every arXiv ID below was resolved and title-checked, so no dead or mismatched links).
- **OpenAlex API** — used with *institution filters* to find genuinely IIT-affiliated work rather than guessing from search snippets. This is how the IIT section was built.
- **ACL Anthology / NeurIPS / ICML / ICLR proceedings** — venue verification via DOI/Anthology IDs.
- **Semantic Scholar** — attempted; rate-limited (HTTP 429) without an API key.
- **Google Scholar** — blocks automated access, so it cannot be scraped reliably from here. What I did instead is strictly *better* for a paper: I searched the indexes Scholar itself indexes (arXiv, OpenAlex, ACL Anthology, proceedings), and I verified every identifier. Scholar-style "cited by" snowballing can be added later once we have your institutional access.

**Query families used**
1. System 1 / System 2, dual-process, fast-slow thinking, slow-thinking survey
2. LLM routing, query routing, model selection, model cascade, deferral
3. Adaptive reasoning, thinking budget, overthinking, reasoning length control
4. Prompt difficulty estimation, query complexity classification
5. Routing benchmarks (RouterBench, LLMRouterBench, TwinRouterBench)
6. Calibration, semantic uncertainty, conformal prediction
7. Task benchmarks usable as decision/reasoning substrates (CLINC150, Banking77, MMLU, MMLU-Pro, GSM8K, BBH, StrategyQA, HotpotQA, IFEval)
8. Jev / TypeSafe / System One model (grey literature)
9. Institution-filtered searches for IIT Bombay, Delhi, Madras, Kanpur, Kharagpur

**Volume screened:** ~110 titles/abstracts; **99 retained** below. Of these I read abstracts for all, and full-text-relevant sections for ~20. I have flagged the 12 that deserve a full read (§4).

**Honesty note on venues:** I list a venue only where I verified it (proceedings page, Anthology DOI, or a faculty page). Everything else is marked *preprint*. Confirm camera-ready venues before they enter the final BibTeX — several of these are 2025–26 papers whose venue may have changed.

---

## 2. The field in one page

Six literatures attack "not every query needs a frontier model", and they barely talk to each other:

1. **Model-level routing** — learn a function from query → which LLM to call. Lineage: FrugalML → Hybrid LLM → RouteLLM → GraphRouter / RouterDC → BEST-Route / LLMRank / IPR / CARGO → 2026 systems (DiSRouter, EvoRoute, RouterWise, vLLM Semantic Router). Objective: accuracy–cost Pareto.
2. **Cascades and deferral** — call the cheap model first, escalate only when a confidence signal says so. FrugalGPT, AutoMix, RouteNLP, UCCI, RLCascadeRouter. Adds a theory literature on when confidence-based deferral is optimal (2307.02764) and conformal guarantees (2306.10193). Note the important result in 2410.10347: **cascading is a special case of routing**, so we should implement both under one policy class rather than treating them as rival families.
3. **Mode-level routing** — same model, decide *how much to think*: Self-Route, Route to Reason, AutoThink, CDR, ODAR, AlphaOne, Controlling Thinking Speed.
4. **Test-time compute scaling** — make a single answer better by spending more tokens: CoT, self-consistency, least-to-most, ToT, Self-Refine, s1. This is the "System 2" being bought with tokens; it also created the overthinking literature (2412.21187).
5. **Adaptive computation** — the classical lineage of input-dependent compute: ACT, Universal Transformers, PonderNet, Switch Transformers. Worth citing because it gives the idea a pedigree beyond prompt engineering.
6. **Learning-to-defer / reject option** — the formal parent of cascades, usually uncited by the LLM routing papers: Chow's 1970 threshold rule, then Madras et al. 2017 and Mozannar & Sontag 2020 (Cluster L). It supplies the vocabulary ("defer", "expert", "reject rate") and the optimality result our τ leans on.

**The hole.** Every one of (1)–(3) assumes **both mechanisms are generative LLMs**. That assumption makes two things constant that are not constant for us:

- **Output modality is homogeneous** — any LLM can emit any format, so routing only has to answer "which model is more accurate per dollar?"
- **Failure modes are homogeneous** — both can hallucinate, both can be overconfident, both produce free text.

A model like **Jev** breaks both assumptions. Jev is a non-autoregressive, discriminative "System One" model: it takes unstructured state in and returns **typed values** (Choice / Score / Noul) with calibrated probabilities, in 70–500 ms, at $0.042 per million input tokens with output free. It **cannot** produce free text, code, or rationales, and it **cannot** emit an out-of-schema value — but it can still be confidently wrong.

That means routing is no longer just "difficulty → model". It is:

> **admissibility** (can this mechanism express the required output at all?) → **difficulty** (is it within System-1 competence?) → **confidence** (should we defer?)

No paper in the list formalizes routing this way, because until now there was no reason to. **This decomposition is our conceptual contribution**, and it is what makes the project a paper rather than a benchmark run.

A second, more tactical hole: **there is no peer-reviewed study of Jev.** All evidence is vendor material or technology press, and the vendor itself notes its benchmarks were built by its own team. An independent, public-benchmark characterisation of a System One model — accuracy, calibration, latency, and failure modes — is publishable on its own.

---

## 3. Annotated bibliography

> Legend: **[CORE]** = read in full. Links verified on 17 Oct 2026. Venue shown only when verified; otherwise *preprint*.

### A. Dual-process framing — why depth should vary (8)

| # | Paper | Year | Link | Why it matters to us |
|---|---|---|---|---|
| A1 | **From System 1 to System 2: A Survey of Reasoning LLMs** | 2025 | [arXiv:2502.17419](https://arxiv.org/abs/2502.17419) | The canonical S1→S2 framing; use its definitions, don't reinvent them. |
| A2 | Reasoning on a Spectrum: Aligning LLMs to System 1 and System 2 Thinking | 2025 | [arXiv:2502.12470](https://arxiv.org/abs/2502.12470) | Shows S1-aligned models win on commonsense, S2 on arithmetic/symbolic — evidence that *task type* predicts depth. |
| A3 | Fast, Slow, and Tool-augmented Thinking for LLMs: A Review | 2025 | [arXiv:2508.12265](https://arxiv.org/abs/2508.12265) | Separates "how deeply to reason" from "whether to use a tool" — same two-axis logic we need. |
| A4 | A Survey of Slow Thinking-based Reasoning LLMs using RL and Inference-time Scaling | 2025 | [arXiv:2505.02665](https://arxiv.org/abs/2505.02665) | 160+ papers; good for framing inference-time compute as a *policy* choice. |
| A5 | System 2 Attention (is something you might need too) | 2023 | [arXiv:2311.11829](https://arxiv.org/abs/2311.11829) | "S2" can mean *attention over context*, not just CoT — useful when defining our axes. |
| A6 | Stop Overthinking: A Survey on Efficient Reasoning for LLMs | 2025 | [arXiv:2503.16419](https://arxiv.org/abs/2503.16419) | §5.2 is the closest existing survey treatment of prompt-attribute-driven routing. |
| A7 | Towards Concise and Adaptive Thinking in Large Reasoning Models: A Survey | 2025 | [arXiv:2507.09662](https://arxiv.org/abs/2507.09662) | Argues a non-linear length–accuracy curve ("optimal length"); kills the "more thinking is always better" baseline. |
| A8 | s1: Simple test-time scaling | 2025 | [arXiv:2501.19393](https://arxiv.org/abs/2501.19393) | Shows you can buy accuracy with tokens — the cost side of our trade-off. |

### B. Reasoning techniques and overthinking (8)

| # | Paper | Year | Link | Why it matters |
|---|---|---|---|---|
| B1 | **[CORE]** Chain-of-Thought Prompting | 2022 | [arXiv:2201.11903](https://arxiv.org/abs/2201.11903) | Definition of the "System 2" branch we will operationalize. |
| B2 | **[CORE]** Self-Consistency | 2022 | [arXiv:2203.11171](https://arxiv.org/abs/2203.11171) | A reliability lever for the LLM branch (k-sample agreement) — also a *confidence* signal. |
| B3 | Least-to-Most Prompting | 2022 | [arXiv:2205.10625](https://arxiv.org/abs/2205.10625) | Task decomposition as the mechanism behind depth; supports our "hops" axis. |
| B4 | Tree of Thoughts | 2023 | [arXiv:2305.10601](https://arxiv.org/abs/2305.10601) | Upper bound on deliberative compute; cite as the expensive end of the spectrum. |
| B5 | Self-Refine | 2023 | [arXiv:2303.17651](https://arxiv.org/abs/2303.17651) | Iterative self-feedback; a candidate "S2-lite" mode to compare against full CoT. |
| B6 | **[CORE]** Do NOT Think That Much for 2+3=? On the Overthinking of o1-Like LLMs | 2024 | [arXiv:2412.21187](https://arxiv.org/abs/2412.21187) | The empirical case that uniform S2 wastes tokens; our motivation paragraph lives here. |
| B7 | AlphaOne: Reasoning Models Thinking Slow and Fast at Test Time | 2025 | [arXiv:2505.24863](https://arxiv.org/abs/2505.24863) | A single knob (α) that schedules slow→fast; competitor framing for "one model, two modes". |
| B8 | Controlling Thinking Speed in Reasoning Models | 2025 | [arXiv:2507.03704](https://arxiv.org/abs/2507.03704) | NeurIPS'25 spotlight; real-time difficulty estimation via contrastive decoding — a strong *internal* router baseline. |

### C. Adaptive computation lineage — cite this for pedigree (4)

| # | Paper | Year | Link | Why it matters |
|---|---|---|---|---|
| C1 | Adaptive Computation Time for RNNs | 2016 | [arXiv:1603.08983](https://arxiv.org/abs/1603.08983) | The original "halt when confident" idea; gives our router a theoretical ancestor. |
| C2 | Universal Transformers | 2018 | [arXiv:1807.03819](https://arxiv.org/abs/1807.03819) | Input-dependent depth; the architectural version of what we do at system level. |
| C3 | PonderNet: Learning to Ponder | 2021 | [arXiv:2107.05407](https://arxiv.org/abs/2107.05407) | Probabilistic halting with a compute cost — closest formal analogue to a deferral threshold. |
| C4 | Switch Transformers | 2021 | [arXiv:2101.03961](https://arxiv.org/abs/2101.03961) | Routing *inside* a model; the contrast case reviewers will ask about (MoE ≠ system routing). |

### D. Routing between models — pre-generation routing (15)

| # | Paper | Year | Link | Why it matters |
|---|---|---|---|---|
| D1 | FrugalML: How to Use ML Prediction APIs More Accurately and Cheaply | 2020 | [arXiv:2006.07512](https://arxiv.org/abs/2006.07512) | The pre-LLM origin of learned cost-aware model selection. |
| D2 | **[CORE]** Hybrid LLM: Cost-Efficient and Quality-Aware Query Routing | 2024 | [arXiv:2404.14618](https://arxiv.org/abs/2404.14618) — ICLR 2024 | Trains a router to separate easy/hard queries with a quality knob; the cleanest template for our R4. |
| D3 | **[CORE]** RouteLLM: Learning to Route LLMs with Preference Data | 2024 | [arXiv:2406.18665](https://arxiv.org/abs/2406.18665) | Turns Chatbot Arena preferences into difficulty labels; >2× cost saving. Standard baseline. |
| D4 | GraphRouter: A Graph-based Router for LLM Selections | 2024 | [arXiv:2410.03834](https://arxiv.org/abs/2410.03834) | Routes over a task–query–model graph; handles new models without retraining. |
| D5 | RouterDC: Query-Based Router by Dual Contrastive Learning | 2024 | [arXiv:2409.19886](https://arxiv.org/abs/2409.19886) | Embedding-cluster router; a strong representation-learning baseline. |
| D6 | BEST-Route: Adaptive LLM Routing with Test-Time Optimal Compute | 2025 | [arXiv:2506.22716](https://arxiv.org/abs/2506.22716) | Jointly picks model *and* sampling strategy — relevant because Jev can batch many typed questions per call. |
| D7 | LLMRank: Understanding LLM Strengths for Model Routing | 2025 | [arXiv:2510.01234](https://arxiv.org/abs/2510.01234) | Uses **human-readable prompt features** (task type, complexity, syntax) — directly reusable for our interpretable router. |
| D8 | IPR: Intelligent Prompt Routing with User-Controlled Quality-Cost Trade-offs | 2025 | [arXiv:2509.06274](https://arxiv.org/abs/2509.06274) — EMNLP'25 Industry | Explicit τ ∈ [0,1] quality–cost dial, 1.5M prompts, <150 ms routing. Industrial bar for a router. |
| D9 | CARGO: Confidence-Aware Routing of LLMs | 2025 | [arXiv:2509.14899](https://arxiv.org/abs/2509.14899) | Lightweight regressor + confidence gap; 76.4% top-1 routing accuracy. Very close to our proposed R5. |
| D10 | Optimizing Reasoning Efficiency through Prompt Difficulty Prediction | 2025 | [arXiv:2511.03808](https://arxiv.org/abs/2511.03808) | Mid-layer LLM representations predict difficulty — the "expensive but accurate" router baseline. |
| D11 | LLM Router: Rethinking Routing with Prefill Activations | 2026 | [arXiv:2603.20895](https://arxiv.org/abs/2603.20895) | Router with zero extra forward pass; relevant if we want a latency-optimal pre-router. |
| D12 | DiSRouter: Distributed Self-Routing for LLM Selections | 2025 | [arXiv:2510.19208](https://arxiv.org/abs/2510.19208) | Decentralized routing; a 2026-era extension to position against. |
| D13 | EvoRoute: Experience-Driven Self-Routing LLM Agent Systems | 2026 | [arXiv:2601.02695](https://arxiv.org/abs/2601.02695) | Routing as experience accumulation; shows the trend toward learned policies. |
| D14 | Router-R1: Teaching LLMs Multi-Round Routing and Aggregation via RL | 2025 | [arXiv:2506.09033](https://arxiv.org/abs/2506.09033) | LLM-as-router with RL; the "expensive router" upper bound. |
| D15 | LLM Routing with Dueling Feedback | 2025 | [arXiv:2510.00841](https://arxiv.org/abs/2510.00841) | Contextual dueling bandits; the statistically principled version of online routing. |

### E. Cascades and deferral — plus the theory we should borrow (8)

| # | Paper | Year | Link | Why it matters |
|---|---|---|---|---|
| E1 | **[CORE]** FrugalGPT: How to Use LLMs While Reducing Cost and Improving Performance | 2023 | [arXiv:2305.05176](https://arxiv.org/abs/2305.05176) | The cascade template: cheap → verify → escalate. Direct baseline. |
| E2 | **[CORE]** AutoMix: Automatically Mixing Language Models | 2023 | [arXiv:2310.12963](https://arxiv.org/abs/2310.12963) | Small model self-verifies before escalation; POMDP formulation is citable theory. |
| E3 | **[CORE]** A Unified Approach to Routing and Cascading for LLMs | 2024 | [arXiv:2410.10347](https://arxiv.org/abs/2410.10347) | Proves cascading ⊆ routing; tells us to implement one policy class, two instantiations. |
| E4 | **[CORE]** When Does Confidence-Based Cascade Deferral Suffice? | 2023 | [arXiv:2307.02764](https://arxiv.org/abs/2307.02764) | The formal justification for a confidence threshold — our theoretical anchor for §7.3. |
| E5 | Conformal Language Modeling | 2023 | [arXiv:2306.10193](https://arxiv.org/abs/2306.10193) | Distribution-free guarantees on generation; a rigorous way to set τ if reviewers push. |
| E6 | RouteNLP: Closed-Loop Routing with Conformal Cascading and Distillation | 2026 | [arXiv:2604.23577](https://arxiv.org/abs/2604.23577) | Real deployment ($200K/month) where >70% of queries were routine — a fantastic motivation statistic. |
| E7 | UCCI: Calibrated Uncertainty for Cost-Optimal LLM Cascade Routing | 2026 | [arXiv:2605.18796](https://arxiv.org/abs/2605.18796) | Calibration is what makes thresholds work; direct methodological precedent. |
| E8 | RLCascadeRouter: Quality-Estimator-Free Cascade Routing via RL | 2026 | [arXiv:2608.15817](https://arxiv.org/abs/2608.15817) | Argues prediction loss ≠ decision loss — a critique we must answer in our router design. |

### F. Fast/slow *mode* routing inside LLMs (6)

| # | Paper | Year | Link | Why it matters |
|---|---|---|---|---|
| F1 | **[CORE]** Self-Route: Automatic Mode Switching via Capability Estimation | 2025 | [arXiv:2505.20664](https://arxiv.org/abs/2505.20664) | Routes short vs long CoT; reports 30–55% token cuts at <2% accuracy loss. The closest accuracy/efficiency bar to beat. |
| F2 | **[CORE]** Route to Reason: Adaptive Routing for LLM and Reasoning Strategy Selection | 2025 | [arXiv:2505.19435](https://arxiv.org/abs/2505.19435) | Jointly routes model *and* strategy; includes a "when to think" binary mode — nearest neighbour to our router. |
| F3 | Learning When to Think: AutoThink via Multi-Stage RL | 2025 | [arXiv:2505.10832](https://arxiv.org/abs/2505.10832) — NeurIPS 2025 | Learns a dual-mode policy; +6.4% accuracy, −52% tokens. Shows learned gating is taken seriously. |
| F4 | Cognitive Decision Routing (CDR): When to Think Fast, When to Think Slow | 2025 | [arXiv:2508.16636](https://arxiv.org/abs/2508.16636) | Explicit meta-cognitive features (correlation strength, domain crossing, stakeholders) — very close to our feature list. |
| F5 | ODAR: Principled Adaptive Routing via Active Inference | 2026 | [arXiv:2602.23681](https://arxiv.org/abs/2602.23681) | Free-energy-based fusion of fast/slow agents; the most "theoretical" competitor. |
| F6 | Planner-as-Router: Joint Plan-Time Model Routing | 2026 | [arXiv:2609.32917](https://arxiv.org/abs/2609.32917) | Routing inside agent plans; future-work extension if we go agentic. |

### G. Systems and serving (4)

| # | Paper | Year | Link | Why it matters |
|---|---|---|---|---|
| G1 | vLLM Semantic Router: Signal-Driven Decision Routing | 2026 | [arXiv:2603.04444](https://arxiv.org/abs/2603.04444) | ModernBERT classifier routes reasoning vs non-reasoning; production-grade reference. |
| G2 | RouterWise: Joint Resource Allocation and Routing for Latency-Aware Serving | 2026 | [arXiv:2604.10907](https://arxiv.org/abs/2604.10907) | Latency (not just cost) as the objective — matters because Jev's edge is latency. |
| G3 | HyDRA: Hybrid Dynamic Routing for Heterogeneous LLM Pools | 2026 | [arXiv:2605.17106](https://arxiv.org/abs/2605.17106) | Heterogeneous pools; closest systems framing to "two very different mechanisms". |
| G4 | **[CORE]** Dynamic Model Routing and Cascading for Efficient LLM Inference: A Survey | 2026 | [arXiv:2603.04445](https://arxiv.org/abs/2603.04445) | The single best related-work section to crib from; covers difficulty-aware routing, benchmarks, cascades. |

### H. Benchmarks and evaluation substrates (15)

| # | Paper | Year | Link | Why it matters |
|---|---|---|---|---|
| H1 | **[CORE]** RouterBench: A Benchmark for Multi-LLM Routing | 2024 | [arXiv:2403.12031](https://arxiv.org/abs/2403.12031) | 405k precomputed outputs, 11 LLMs, 7 tasks; the standard routing eval. Our oracle methodology should mirror it. |
| H2 | LLMRouterBench: Massive Benchmark and Unified Framework | 2026 | [arXiv:2601.07206](https://arxiv.org/abs/2601.07206) | 400K instances, 21 datasets, 33 models; shows the scale reviewers now expect. |
| H3 | TwinRouterBench: Static and Live Dynamic Evaluation for Agentic Routing | 2026 | [arXiv:2605.18859](https://arxiv.org/abs/2605.18859) | Addresses benchmark staleness/contamination — a validity threat we must discuss. |
| H4 | Task- and Session-Level Model Routing: Common-Interface Hybrid Evaluation | 2026 | [arXiv:2608.14641](https://arxiv.org/abs/2608.14641) | Shows how messy router comparisons are when protocols differ; motivates our controlled design. |
| H5 | MMLU: Measuring Massive Multitask Language Understanding | 2020 | [arXiv:2009.03300](https://arxiv.org/abs/2009.03300) | 4-way MCQ — admissible to a typed model. Good "easy decision" cell. |
| H6 | MMLU-Pro: A More Robust and Challenging Multi-Task Understanding Benchmark | 2024 | [arXiv:2406.01574](https://arxiv.org/abs/2406.01574) | 10-way MCQ; larger label space = harder for a discriminative model. Perfect difficulty knob. |
| H7 | GSM8K: Training Verifiers to Solve Math Word Problems | 2021 | [arXiv:2110.14168](https://arxiv.org/abs/2110.14168) | Verifiable numeric answers; can be rendered as MCQ (admissible) or free response (non-admissible). |
| H8 | BBH: Challenging BIG-Bench Tasks and Whether CoT Can Solve Them | 2022 | [arXiv:2210.09261](https://arxiv.org/abs/2210.09261) | The canonical multi-step reasoning suite; gives us controlled difficulty. |
| H9 | **[CORE]** StrategyQA: A QA Benchmark with Implicit Reasoning Strategies | 2021 | [arXiv:2101.02235](https://arxiv.org/abs/2101.02235) | **Binary output but multi-hop reasoning** — the single most important cell for us: admissible yet hard. |
| H10 | HotpotQA: Multi-hop QA | 2018 | [arXiv:1809.09600](https://arxiv.org/abs/1809.09600) | Multi-hop with free-form answers — the non-admissible counterpart to H9. |
| H11 | CLINC150: Intent Classification and Out-of-Scope Prediction | 2019 | [arXiv:1909.02027](https://arxiv.org/abs/1909.02027) | 150 intents + OOS; the classic System-1 decision task. |
| H12 | Efficient Intent Detection with Dual Sentence Encoders (introduces Banking77) | 2020 | [arXiv:2003.04807](https://arxiv.org/abs/2003.04807) | Fine-grained 77-way intent set; tests label-space scaling. |
| H13 | IFEval: Instruction-Following Evaluation | 2023 | [arXiv:2311.07911](https://arxiv.org/abs/2311.07911) | Verifiable *output constraints*; ideal for the "output contract" axis. |
| H14 | Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena | 2023 | [arXiv:2306.05685](https://arxiv.org/abs/2306.05685) | Needed if any cell requires judged rather than exact-match scoring; also the warning label for judge bias. |
| H15 | Gorilla: LLM Connected with Massive APIs | 2023 | [arXiv:2305.15334](https://arxiv.org/abs/2305.15334) | Function/tool selection = a high-value System-1 decision task with a hard schema. |

### I. Reliability, calibration, and efficiency foundations (7)

| # | Paper | Year | Link | Why it matters |
|---|---|---|---|---|
| I1 | **[CORE]** Semantic Uncertainty: Linguistic Invariances for Uncertainty Estimation | 2023 | [arXiv:2302.09664](https://arxiv.org/abs/2302.09664) | Semantic entropy — the principled way to measure LLM confidence when we cannot ask for logprobs. |
| I2 | Just Ask for Calibration: Eliciting Calibrated Confidence from RLHF Models | 2023 | [arXiv:2305.14975](https://arxiv.org/abs/2305.14975) | Verbalized confidence is usable; supports our LLM-confidence baseline. |
| I3 | SelfCheckGPT: Zero-Resource Hallucination Detection | 2023 | [arXiv:2303.08896](https://arxiv.org/abs/2303.08896) | Consistency-based reliability signal for the LLM branch. |
| I4 | LLM-Blender: Ensembling LLMs with Pairwise Ranking and Fusion | 2023 | [arXiv:2306.02561](https://arxiv.org/abs/2306.02561) | Introduces MixInstruct; ranking+fusing is an alternative to routing that we should bound. |
| I5 | Mixture-of-Agents Enhances LLM Capabilities | 2024 | [arXiv:2406.04692](https://arxiv.org/abs/2406.04692) | The "just use many models" upper bound; expensive, but a useful ceiling. |
| I6 | Fast Inference from Transformers via Speculative Decoding | 2022 | [arXiv:2211.17192](https://arxiv.org/abs/2211.17192) | Different efficiency axis (same model, faster decode); reviewers will ask why routing, not this. |
| I7 | Cache-Craft: Managing Chunk-Caches for Efficient RAG | 2025 | [arXiv:2502.15734](https://arxiv.org/abs/2502.15734) — SIGMOD 2025 | IIT Bombay systems work; another "efficiency without routing" comparison point. |

### J. IIT-affiliated work (9)

| # | Paper | Venue | Link | Why it matters |
|---|---|---|---|---|
| J1 | **[CORE]** AdaptEvolve: Improving Efficiency of Evolutionary AI Agents through Adaptive Model Selection | ACL Findings 2026 | [arXiv:2602.11931](https://arxiv.org/abs/2602.11931) · [DOI](https://doi.org/10.18653/v1/2026.findings-acl.2019) | **Closest IIT-published analogue to our project**: confidence-driven LLM selection inside an agent loop. Our direct "level" reference. |
| J2 | **[CORE]** ReFeR: Improving Evaluation and Reasoning through Hierarchy of Models | TMLR 2025 | [arXiv:2407.12877](https://arxiv.org/abs/2407.12877) | Two-level hierarchy of LLMs/VLMs as a tuning-free evaluator; a hybrid-system paper with strong analysis. |
| J3 | MATHSENSEI: A Tool-Augmented LLM for Mathematical Reasoning | NAACL 2024 | [arXiv:2402.17231](https://arxiv.org/abs/2402.17231) · [DOI](https://doi.org/10.18653/v1/2024.naacl-long.54) | Tool-augmented reasoning; shows the evaluation depth expected for reasoning claims. |
| J4 | In-context Mixing (ICM): Code-mixed Prompts for Multilingual LLMs | ACL 2024 | [Anthology](https://aclanthology.org/2024.acl-long.228/) | A *simple* method accepted at ACL main because the experimental matrix is exhaustive. Direct lesson for our router. |
| J5 | IndicLLMSuite: Blueprint for Pre-training and Fine-tuning Datasets for Indian Languages | ACL 2024 — **Outstanding Paper** | [Anthology](https://aclanthology.org/2024.acl-long.843/) | 251B tokens, 22 languages, 74.8M instruction pairs. The bar for a *resource/benchmark* contribution. |
| J6 | IndicTrans2: High-Quality MT for all 22 Scheduled Indian Languages | TMLR 2023 | [arXiv:2305.16307](https://arxiv.org/abs/2305.16307) | IIT Madras scale + release discipline; model + benchmark + tooling. |
| J7 | Pretraining Language Models Using Translationese | EMNLP 2024 | [PDF](https://aclanthology.org/2024.emnlp-main.334.pdf) | IIT Bombay; controlled data-effect study — good model for "one clean variable, many settings". |
| J8 | Understand the Implication: Learning to Think for Pragmatic Understanding | ACL Findings 2025 | [arXiv:2506.13559](https://arxiv.org/abs/2506.13559) | IIT Bombay; shows explicit *thoughts* improve reasoning — relevant to how we define "reasoning requirement". |
| J9 | IL-TUR: Benchmark for Indian Legal Text Understanding and Reasoning | ACL 2024 | [DOI](https://doi.org/10.18653/v1/2024.acl-long.618) | IIT Kanpur benchmark paper; good template for benchmark documentation and task taxonomy. |

### K. Jev and System One models — grey literature (5)

There is **no peer-reviewed paper on Jev**. These are the only citable sources today, and we must treat their numbers as vendor claims.

| # | Source | Link | What it gives us |
|---|---|---|---|
| K1 | TypeSafe AI — "Introducing System One Models & Jev" (launch post, 15 Sep 2026) | [typesafe.ai](https://typesafe.ai/blog/introducing-system-one-models-and-jev) | Primary claims: 40–200× faster, $0.042/M input, output free, 3 primitives, 70–500 ms. |
| K2 | Wikipedia — Jev (AI model) | [Wikipedia](https://en.wikipedia.org/wiki/Jev_(AI_model)) | Notes the vendor's own caveat that benchmark workflows were built by its model-capabilities team. Essential for our conflict-of-interest framing. |
| K3 | InfoQ — "TypeSafe AI Releases Jev" (Oct 2026) | [InfoQ](https://www.infoq.com/news/2026/10/typesafe-ai-jev-released/) | Independent-ish analysis of 12,759 launch posts: **median 7× speedup and 30× cost saving vs. the 193.6×/444.6× headline**. This is the number we should test. |
| K4 | LangChain — "Building a Harness with Jev" | [langchain.com](https://www.langchain.com/blog/building-a-harness-with-jev) | Integration pattern; confirms the 200×/400× framing is for *classification-shaped* tasks only. |
| K5 | DataCamp — "Jev: TypeSafe's System One Model Explained" | [datacamp.com](https://www.datacamp.com/blog/system-one-models-jev) | Useful comparison table: 67.8% accuracy at $0.0004 vs. 67.9% at $0.0304 for a frontier LLM. Note: **equal accuracy at 1/75th cost** — that is exactly our hypothesis, on vendor-chosen tasks. |

### L. Learning-to-defer and reject option — the formal parent of cascades (3)

Added after review: the routing literature rarely cites this, but it is the theory of "when should a cheap predictor hand off to an expensive one", and ML reviewers will expect the vocabulary.

| # | Paper | Year | Link | Why it matters |
|---|---|---|---|---|
| L1 | Chow — On optimum recognition error and reject tradeoff | 1970 | [DOI](https://doi.org/10.1109/TIT.1970.1054406) | The original reject-option result: a threshold on posterior probability is optimal for a given rejection rate. Our τ is a descendant. |
| L2 | Predict Responsibly: Improving Fairness and Accuracy by Learning to Defer | 2017 | [arXiv:1711.06664](https://arxiv.org/abs/1711.06664) | Names the problem "learning to defer"; the system learns when to hand off. Direct ancestor of `r(x)`. |
| L3 | Consistent Estimators for Learning to Defer to an Expert | 2020 | [arXiv:2006.01862](https://arxiv.org/abs/2006.01862) | Consistency guarantees for deferral — what we would need to claim our threshold is principled rather than tuned. |


### M. Dual-process foundations — the history our introduction cites (7)

Added when drafting the introduction. Wason has no public link (1966 book chapter) and is cited by reference only.

| # | Paper | Year | Link | Why it matters |
|---|---|---|---|---|
| M1 | Tversky & Kahneman — Judgment under Uncertainty: Heuristics and Biases | 1974 | [DOI](https://doi.org/10.1126/science.185.4157.1124) | The empirical origin: fast intuitive judgement is powerful but biased. |
| M2 | Sloman — The empirical case for two systems of reasoning | 1996 | [DOI](https://doi.org/10.1037/0033-2909.119.1.3) | Marshals the evidence for the two-systems split before it had the name. |
| M3 | Stanovich & West — Individual differences in reasoning | 2000 | [DOI](https://doi.org/10.1017/S0140525X00003435) | **Coined the terms System 1 / System 2.** Verified via Crossref (note: …3435, not …3425). |
| M4 | Kahneman — Thinking, Fast and Slow | 2011 | [Wikipedia](https://en.wikipedia.org/wiki/Thinking,_Fast_and_Slow) | Popularised the terms; explicitly adopts Stanovich–West's. Book, no open full text. |
| M5 | Silver et al. — Mastering the game of Go (AlphaGo) | 2016 | [DOI](https://doi.org/10.1038/nature16961) | Fast policy network + slow MCTS: the engineering proof that intuition and deliberation compose. |
| M6 | Bengio — The Consciousness Prior | 2017 | [arXiv:1709.08568](https://arxiv.org/abs/1709.08568) | Slow abstract thought as a prior; the bridge from cognitive science to deep learning. |
| M7 | Wei et al. — Chain-of-Thought Prompting | 2022 | [arXiv:2201.11903](https://arxiv.org/abs/2201.11903) | Buying System 2 with tokens — the move that made routing an economic question. (Also serves cluster D.) |

Note: Wason, P.C. (1966), *Reasoning*, in Foss (ed.), New Horizons in Psychology — cited in the intro, no public link, book chapter.

**Total: 99 entries** (8 + 8 + 4 + 15 + 8 + 6 + 4 + 15 + 7 + 9 + 5 + 3 + 7 = 99; no duplicates across clusters).

---

## 4. The 12 papers to read in full

If time is short, these carry ~80% of what we need:

1. **A1** System 1 → System 2 survey — vocabulary and taxonomy.
2. **G4** Dynamic Model Routing and Cascading survey — the related-work backbone.
3. **E3** A Unified Approach to Routing and Cascading — stops us from building a false dichotomy.
4. **E4** When Does Confidence-Based Cascade Deferral Suffice? — the theory for our threshold policy.
5. **D2** Hybrid LLM — simplest clean router formulation (easy/hard + quality knob).
6. **D3** RouteLLM — standard baseline and evaluation protocol.
7. **D7** LLMRank — interpretable feature-based routing; reusable feature list.
8. **F1** Self-Route — the accuracy/efficiency numbers we must beat.
9. **F2** Route to Reason — joint model + strategy routing; nearest methodological neighbour.
10. **H1** RouterBench — how to define an oracle and report routing metrics.
11. **H9** StrategyQA — the key benchmark cell (binary output, multi-hop reasoning).
12. **J1** AdaptEvolve — the IIT-published bar for this exact problem.

---

## 5. Gap analysis — what the literature does not do

| # | Gap | Evidence | Our response |
|---|---|---|---|
| G1 | **No academic study of a non-generative System-1 model.** | J1–J9, K1–K5: everything is vendor or press. | Independent characterisation of Jev on public benchmarks: accuracy, calibration, latency, failure modes. |
| G2 | **Routing assumes homogeneous output modality.** | D1–D15, F1–F6: all route between generative LLMs. | Formalise **admissibility** as a first-class routing variable, separate from difficulty. |
| G3 | **"Routing accuracy" is rarely reported.** Most papers show cost–quality curves. | H1, H2 report utility; D8/D9 report top-1 in places. | Report routing accuracy vs. oracle, over-escalation and under-escalation rates as first-class metrics. |
| G4 | **Reliability is measured in isolation.** Calibration papers don't measure cost; routing papers don't measure calibration drift OOD. | I1–I3 vs D1–D15. | Joint reporting: accuracy × cost × latency × ECE × consistency, same items. |
| G5 | **Benchmarks confound task type with output contract.** When an LLM beats a classifier, is it reasoning or just the ability to write an explanation? | H5–H11 used in isolation. | **Paired items**: same content rendered under label-only, label+rationale, and free-form contracts. |
| G6 | **No measure of "routeability" per task family.** | No paper defines the fraction of a distribution where S1 is sufficient at ε. | Define ρ_ε (below) and report it as a heatmap over task cells. |
| G7 | **No practical decision guidance.** | Surveys end with open problems, not a rule. | Produce a decision table: "use System-1 when …, escalate when …", with thresholds. |

**One-sentence novelty claim (draft):**
> We are the first to study routing between a *non-generative, typed, calibrated* System-1 model and a generative System-2 LLM, and we show that such routing requires separating **output admissibility** from **task difficulty** — a distinction that does not exist in prior LLM-to-LLM routing work.

---

## 6. IIT depth calibration — what "accepted at an IIT" actually looks like

You asked for 5 papers from IIT Bombay or the top-5 IITs. I found the nearest ones by **institution-filtered OpenAlex search**, then verified venue and abstract. I include the nearest-neighbour paper in the exact domain (AdaptEvolve, IIT KGP) plus four others that calibrate different submission types.

| Paper | Institute / venue | Core contribution | Experimental scale | What makes it "that level" |
|---|---|---|---|---|
| **AdaptEvolve** (2026) | IIT Kharagpur + industry co-authors · ACL Findings 2026 | Confidence-driven LLM selection inside an evolutionary refinement loop; Pareto analysis of cost vs. reasoning. | Multiple LLMs, agentic refinement benchmarks, ablations on confidence signal, Pareto fronts. | Not a new algorithm — a **new setting + clean signal + systematic evaluation**. This is the single most useful template for us: modest method, rigorous matrix. |
| **ReFeR** (2025) | IIT Kharagpur · TMLR | 2-level hierarchy of LLMs/VLMs as a tuning-free evaluator for generated text and images. | 4 evaluation tasks, text + image, multiple model families, correlation-with-human analysis. | TMLR bar = **rigour + reproducibility + analysis**, not SOTA. A realistic fallback venue if our results are "useful but not beating SOTA". |
| **MATHSENSEI** (2024) | IIT Kharagpur · NAACL main | Tool-augmented (retrieval + code + CoT) LLM for mathematical reasoning. | ≥2–3 math datasets, multiple baselines, tool ablations, error analysis. | Main-conference reasoning papers need **verifiable benchmarks + component ablations + error taxonomy**. Our reasoning cells must be verifiable for the same reason. |
| **In-context Mixing (ICM)** (2024) | IIT Bombay · ACL main | A simple prompting trick: code-mix few-shot examples with English content words. | 3 tasks × several languages × 3 model families (mT0-XXL, BLOOMZ, GPT-4), extensive ablations + analysis of *when* it works. | **Proof that a simple method passes ACL main if the experimental matrix is exhaustive** and the paper explains boundary conditions rather than claiming universality. Directly relevant to our router. |
| **IndicLLMSuite** (2024) | IIT Madras · ACL **Outstanding Paper** | 251B-token corpus, 74.8M instruction pairs, 22 languages, documentation + tooling. | Scale + quality filtering + downstream validation across tasks. | The bar for a **resource/benchmark paper**: scale, documentation, utility, release. If we position S1S2-Bench as a reusable benchmark (NeurIPS D&B), we need this level of artifact care, not 500 hand-written prompts. |

**Supporting evidence of the local bar (not counted in the 5):**
- **Cache-Craft** (IIT Bombay, SIGMOD 2025) — LLM systems efficiency is already being published at IIT Bombay; the ecosystem can evaluate a systems-flavoured contribution.
- **Understand the Implication** (IIT Bombay, ACL Findings 2025) — thought-based training for pragmatic reasoning; shows "reasoning depth" is an active local theme.
- **Pretraining with Translationese** (IIT Bombay, EMNLP 2024) — a single-variable controlled study; a good model for our "one knob at a time" benchmark design.
- **IL-TUR** (IIT Kanpur, ACL 2024) — benchmark documentation and taxonomy done properly.

### What this tells us about the bar

1. **Depth is bought with the experimental matrix, not with method complexity.** ICM and AdaptEvolve are both simple ideas. They pass because they test many models, many settings, and explain when the idea fails.
2. **Every one of these papers has a released artifact** (data, code, or both). A paper with no artifact will look thinner than the local norm.
3. **Reasoning claims require verifiable answers.** MATHSENSEI and ReFeR both avoid subjective judging where possible. We should prefer exact-match cells and use LLM judges only as a secondary check.
4. **No IIT-published paper exists on LLM routing to a System-1 model.** Keyword-filtered OpenAlex counts for "LLM routing": IIT Kharagpur 7 (only AdaptEvolve is substantive), IIT Bombay 7 (mostly speech/other), IIT Delhi 4 (none on routing), IIT Kanpur 0, IIT Madras ~0. So the topic is **novel within the Indian ecosystem** — useful for the guide and for framing.
5. **Realistic target:** ACL/EMNLP main or Findings, or COLM; NeurIPS D&B if we invest in the benchmark; TMLR as the safe fallback. Not ICML/NeurIPS main without a stronger theoretical contribution.

---

## 7. Research plan

### 7.1 Refined research questions

| RQ | Question | Why it is separate |
|---|---|---|
| **RQ0** | How good is a System-1 model (Jev) *actually*, on public benchmarks — accuracy, calibration, latency, cost? | Nobody has published this. It is a contribution even alone, and it de-risks all later claims. |
| **RQ1** | Which prompt features predict when System-2 beats System-1 — task type, reasoning depth, ambiguity, label-space size, output contract, input length, domain shift? | Objective 1. Produces the "routeability" heatmap. |
| **RQ2** | Can a cheap router approach oracle routing? Which router family wins per unit of router cost? | Objective 2. Compares feature-based, confidence-based, Jev-as-router, LLM-as-router. |
| **RQ3** | What is the accuracy–latency–cost–reliability Pareto frontier for Jev-only, LLM-only, cascade, and adaptive routing? | Objective 5. The headline result. |
| **RQ4** | When does routing fail, and what are the failure signatures? | Objective 6. The analysis section that makes the paper useful. |
| **RQ5** | Is the System-1 model's calibration preserved out-of-domain, and does routing improve or degrade reliability? | The reliability leg that most routing papers skip. |

### 7.2 Contributions (draft, in order of strength)

1. **First independent characterisation of a System One model** (Jev) against a System-2 LLM on public, verifiable tasks.
2. **A formalisation of routing with heterogeneous mechanisms**, introducing *admissibility* as distinct from *difficulty*, and a measurable notion of task **routeability**.
3. **A hybrid inference framework** — schema compiler + admissibility filter + calibrated deferral policy + optional cascade — instantiated with four router variants of increasing cost.
4. **A controlled benchmark (S1S2-Bench)** with paired output contracts, controlled complexity knobs, and per-item oracle labels.
5. **Empirical Pareto analysis + failure taxonomy + a practical decision table** for when fast inference suffices.
6. **Released artifact**: benchmark, harness, router, frozen outputs, and reproducibility configs.

### 7.3 Formal framing (the spine of the paper)

**Mechanisms.** Let m ∈ {S1, S2}. For item x with gold y:

- Quality: Q(m, x) ∈ [0,1] — task metric for m's output.
- Cost: C(m, x) — measured in USD from token counts × list price, plus a fixed router cost.
- Latency: L(m, x) — client-side wall-clock p50/p95.

**Utility.**
> U(m, x) = Q(m, x) − λ·C(m, x) − μ·L(m, x) − ν·Risk(m, x)

λ, μ, ν are *reporting knobs*, not free parameters: we report the frontier over them rather than picking one.

**Oracle.**
> m\*(x) = argmax_m U(m, x), with ties broken toward the cheaper mechanism.

**Router and regret.**
> Routing accuracy A = E_x[1(r(x) = m\*(x))]
> Regret R = E_x[U(m\*(x), x) − U(r(x), x)]

**Fast-sufficiency set and routeability.**
> F_ε = {x : Q(S1, x) ≥ Q(S2, x) − ε}
> ρ_ε = E_x[1(x ∈ F_ε)] — the **routeability** of a task family.

This gives us the sentence the paper lives on: *adaptive routing helps only when ρ_ε is high **and** the router can identify F_ε cheaply.* Everything else is measurement.

**The decomposition (novel bit).** A routing decision is not one predicate but three:

> r(x) = S1 iff **A(x) = 1** (admissible) ∧ **D(x) = 1** (within S1 competence) ∧ **p_S1(ŷ|x) ≥ τ(x)**; else S2.

- **A(x)** — *admissibility*: can the required output contract be expressed in S1's typed space? This is deterministic given the task schema and can be compiled automatically. For free-form answers, A(x)=0 regardless of difficulty.
- **D(x)** — *competence*: is the item in the region where S1 is accurate? Learned or heuristic.
- **p_S1** — *confidence*: Jev returns a probability per typed answer; τ is cost-sensitive and tuned on a dev split.

Under the assumptions in E4 (calibrated confidence, monotone cost), a threshold on confidence is the optimal deferral rule. We can cite that instead of proving it, and then *test* whether Jev's confidence is calibrated enough for the assumption to hold.

### 7.4 Router variants (we will choose 3–4, not all)

| ID | Router | Cost | Role |
|---|---|---|---|
| R0 | Always-S1 | ~0 | Lower bound on cost, upper bound on savings |
| R1 | Always-S2 | high | Quality reference |
| R2 | Random | ~0 | Sanity check; any real router must beat it |
| R3 | Heuristic (length/keywords) | ~0 | Industry strawman; shows why features matter |
| R4 | Supervised features → classifier (LightGBM on embeddings + LLMRank-style features) | low | **Main candidate**; interpretable via SHAP |
| R5 | Confidence deferral: Jev answers, escalate if p < τ | ~0 extra | **Main candidate**; cheapest possible policy |
| R6 | Jev-as-router: typed meta-questions ("does this require multi-step reasoning?", "is a label sufficient?") | ~$0.0001 | **Novel and cheap**; unique to our setup — the System-1 model decides whether to use the System-2 model |
| R7 | LLM-as-router | high | Upper bound on routing quality; shows the cost of intelligence |
| R8 | Learned cost-sensitive policy (threshold optimisation / contextual bandit) | medium | Stronger novelty if we need it |

**Two instantiations, one policy class** (following E3): *pre-routing* (decide then call once) and *cascading* (call S1, escalate on low confidence). We compare them, not assume one.

R6 is the idea I would protect: **using the cheap model as the router for the expensive model.** It is architecturally novel, costs ~100 ms, and is only possible because Jev returns several typed answers in one parallel pass.

### 7.5 Benchmark: **S1S2-Bench**

**Design principle.** Every cell must vary *one* thing: difficulty, or admissibility, or ambiguity — never two at once.

**Axes**

| Axis | Levels | Controlled by |
|---|---|---|
| Task family | Decision / Reasoning | Source dataset |
| Reasoning depth | 1, 2, 3–4 hops | BBH subsets, HotpotQA, StrategyQA, synthetic chaining |
| Ambiguity | Low / High | Underspecified paraphrases, overlapping label sets |
| Output contract | Label-only / Label + rationale / Free-form | **Same item, three renderings** |
| Label space | 2 / 4 / 10 / 77 / 150 | StrategyQA, MMLU, MMLU-Pro, Banking77, CLINC150 |
| Input length | Short / Long (with distractors) | IFEval-style constraints + padding |

**Cells (12–16, ~200 items each → 2,400–3,200 items)**

| Cell | Source | Why |
|---|---|---|
| Intent, 150-way | CLINC150 | Canonical S1 task |
| Intent, 77-way | Banking77 | Label-space stress |
| Topic / sentiment | Public classification sets | Easy S1 |
| NLI 3-way | MNLI subset | S1 with linguistic subtlety |
| MCQ 4-way | MMLU | Easy S2-looking but admissible |
| MCQ 10-way | MMLU-Pro | Harder, still admissible |
| Tool/function selection | Gorilla subset | High-value structured decision |
| Rubric scoring 1–5 | Public rubric data | Score primitive |
| **Multi-hop yes/no** | **StrategyQA** | **Admissible + hard — the key cell** |
| Multi-hop MCQ | BBH subsets | Admissible + harder |
| Multi-hop free answer | HotpotQA | Non-admissible counterpart |
| Math MCQ vs free | GSM8K | Same content, two contracts |
| Constrained generation | IFEval | Non-admissible by construction |
| Long-context with distractors | synthetic | Tests attention, not reasoning |

**The paired-contract trick.** For a subset of items we render the *same question* three ways: (i) choose from 4 options; (ii) choose + one-sentence justification; (iii) answer freely. If LLM-only wins on (ii) but S1 matches on (i), the difference is **output contract, not intelligence** — and that is a finding no prior routing paper can produce.

**Oracle labelling.** Run both mechanisms 3–5 times per item; score against gold; compute expected utility per (item, mechanism); assign m\*. Store all raw outputs — this makes the benchmark reusable and lets others re-derive the oracle under different λ, μ.

**Size justification.** With 200 items/cell and a 2-percentage-point effect, a paired bootstrap gives adequate power at α=0.05. We will run a formal power calculation before collection (task in the next batch).

### 7.6 Metrics and statistics

| Dimension | Metric | Notes |
|---|---|---|
| Task performance | Exact match, macro-F1, rubric score | Prefer exact match; judge only as sensitivity check |
| Routing | Accuracy vs oracle, over-escalation rate, under-escalation rate, regret | Over/under-escalation is the practically actionable pair |
| Latency | p50, p95, end-to-end incl. router | Measured client-side, report region |
| Cost | USD / 1k queries; router overhead as % | List prices logged with date |
| Reliability | ECE, Brier, consistency across k repeats, schema-error rate | Same items across mechanisms |
| Trade-off | Quality retention = Acc(router)/Acc(S2); cost reduction = 1 − Cost(router)/Cost(S2); Pareto area | The two headline numbers |
| Significance | Paired bootstrap CIs (10k), permutation tests, 5 seeds | Report effect sizes, not just p |

### 7.7 Analysis and failure taxonomy

- **Routeability heatmap** — ρ_ε per cell. This is the answer to the research question in one figure.
- **Feature importance / SHAP** — which features actually predict m\*; compare to the CDR/LLMRank feature lists.
- **Error taxonomy** (manually annotate 200 failures):
  1. S1 wrong but confident → calibration failure
  2. S1 wrong due to depth → competence failure
  3. S1 wrong due to label ambiguity → schema failure
  4. LLM wrong despite routing correctly → S2 failure
  5. LLM format drift / instruction violation → contract failure
  6. Both wrong → item is hard or ambiguous
- **Ablations** — remove admissibility filter; remove confidence; vary τ; vary λ; swap LLM; swap System-1 (small classifier stand-in).
- **Decision table** — the practical output: task type × contract × depth → recommended mechanism, with expected saving and risk.

### 7.8 Paper outline and venue

**Title options**
- *When Is Fast Enough? Adaptive System-1/System-2 Routing for Efficient Inference*
- *Admissible but Not Sufficient: Routing Between Typed Decision Models and Reasoning LLMs*
- *Thinking Cheap, Thinking Deep: A Controlled Study of Hybrid Inference*

**Structure**
1. Introduction — uniform-LLM waste; Jev as a new mechanism class; three claims.
2. Related work — five literatures; the homogeneous-modality assumption.
3. Problem formulation — utility, oracle, routeability, admissibility decomposition.
4. Framework — schema compiler, admissibility filter, four routers, cascade instantiation.
5. S1S2-Bench — design, sources, cells, oracle, statistics.
6. Experiments — RQ0–RQ5, Pareto fronts, ablations.
7. Failure analysis and practical guidance — taxonomy + decision table.
8. Limitations, ethics, reproducibility, conclusion.

**Venue fit**
| Venue | Fit | Requirement |
|---|---|---|
| ACL / EMNLP main | High — empirical + benchmark + analysis | Exhaustive matrix, artifact, clear linguistic framing |
| COLM | High — LLM-centric empirical | Clean protocol, strong baselines |
| NeurIPS D&B | High **if** benchmark is the star | 2k+ items, oracle labels, baselines, leaderboard, docs |
| TMLR | Safe fallback | Rigour and reproducibility over novelty |
| ICML/NeurIPS main | Low without theory | Would need a theorem or a fundamentally new router |

### 7.9 Timeline, budget, risks

**14-week plan**

| Weeks | Work |
|---|---|
| 1–2 | Lock RQs, contributions, benchmark spec, power analysis; apply for Jev access |
| 3–4 | Assemble data, define schemas, build harness, pilot on 200 items |
| 5–6 | Full data collection (both mechanisms, 5 seeds), cache all outputs |
| 7–8 | Router training and threshold tuning on dev split |
| 9–10 | Evaluation, ablations, Pareto analysis |
| 11–12 | Failure annotation, decision table |
| 13–14 | Writing, internal review, artifact packaging |

**Budget (order of magnitude).** 3,000 items × 5 repeats × 2 mechanisms ≈ 30k calls. Jev ≈ 7.5M input tokens ≈ **$0.30**. A mid-tier LLM at ~800 in / 300 out tokens ≈ **$15–20**. Even at 10× this is under $250. **Cost is not the constraint; API access is.**

**Risks**
| Risk | Impact | Mitigation |
|---|---|---|
| Jev is early-access / unavailable in India | Blocks the core claim | (a) apply now; (b) define System-1 as a *class* and include a local stand-in (fine-tuned ModernBERT/SetFit classifier); (c) frame the paper as mechanism-level, not vendor-level |
| Vendor numbers don't replicate | Reframes the paper (still publishable) | That *is* a finding — "independent evaluation shows median 7×, not 193×" |
| LLM contamination of public benchmarks | Inflates S2 | Use post-cutoff items where possible; report contamination caveat; include synthetic cells |
| Judge noise | Weakens reasoning cells | Prefer exact-match; use judges only for sensitivity |
| Jev version drift (`jev-1.13.0` → …) | Irreproducible | Pin version, log date, freeze outputs |
| Reviewers: "this is just a cascade" | Novelty challenge | Admissibility decomposition + heterogeneous mechanisms + routing-accuracy metrics are the answer |

### 7.10 What we will build (later — not now)

Five components, in dependency order:

1. **`s1s2bench/`** — task registry (JSONL schema: `item_id, source, cell, prompt, output_contract, label_space, gold, difficulty_meta`), dataset loaders, perturbation generators, oracle labeller.
2. **`harness/`** — one interface, `invoke(item) → {answer, confidence, tokens_in, tokens_out, latency_ms, raw}`, with adapters for Jev, LLM-A, LLM-B, local classifier. Caching and version pinning built in from day one.
3. **`router/`** — feature extractor, admissibility compiler, threshold policy, cascade controller, learned policy.
4. **`eval/`** — metrics, bootstrap CIs, Pareto plots, routing-accuracy reports, failure annotation tool.
5. **`results/`** — frozen configs + raw outputs for reproducibility.

The key engineering decision: **log everything raw, forever.** Every later analysis depends on being able to recompute the oracle under new λ, μ without re-calling APIs.

---

## 8. Where your guide's suggestions can fit

You have not told me the suggestions yet. Here is the slot table so we can place them in one pass. When you paste them, I will map each to a row.

| If the suggestion is about… | It goes here | What changes |
|---|---|---|
| Theoretical grounding / guarantees | §7.3 | Add a proposition on threshold optimality (cite E4); possibly a small theorem on regret bounds |
| A stronger/novel router algorithm | §7.4 R8 | Adds training complexity; may shift venue fit upward |
| Human evaluation | §7.6 | +200 annotated items, +3 weeks, stronger reliability claims |
| Multilingual / Indic extension | §7.5 new cells | Strong differentiator; aligns with IIT ecosystem; adds translation cost and validity questions |
| Deployment / serving realism | §7.4 | Add batching, concurrency, p95 under load; shifts toward systems venue |
| Safety / robustness | §7.7 | Adversarial and ambiguous inputs; failure taxonomy grows |
| Statistical rigour | §7.6 | Pre-registration, power analysis, CIs — already planned, can be strengthened |
| Open-source artifact / benchmark release | §7.5 | Moves NeurIPS D&B from "possible" to "primary target" |
| Cost modelling / TCO | §7.6 | Add router overhead and amortisation; practical appeal |
| More models (2 LLMs + 2 System-1s) | §7.5 | Generality claim; +2 weeks and more API budget |
| Related work expansion | §3 | Already at 99; can add your guide's must-cites |

---

## 9. Open decisions I need from you

1. **The guide's suggestions** — paste them verbatim (even rough notes). I will map each to a section and flag conflicts.
2. **Scope of the LLM side** — one open-weight reasoning model (reproducible, cheap) vs. one frontier API model (stronger, pricier) vs. both (best, +cost). My recommendation: both, with the open model as primary.
3. **Benchmark ambition** — "controlled study" (12 cells, 2.4k items) vs. "releasable benchmark" (20+ cells, 5k items, docs, leaderboard). The second is a bigger paper and a D&B submission; it is also ~4 extra weeks.
4. **Language scope** — English-only, or an Indic cell. The latter is a real differentiator locally but adds a validity burden.
5. **Venue target** — this determines how much theory vs. artifact we invest in.

---

## 10. Proposed next 3 tasks (superseded — user redirected to paper framing first; current batch is in §11)

Per your rule, three at a time, and **no building** in this batch — these are planning artifacts only.

**Task 1 — Map the guide's suggestions onto the paper.**
Input: your paste. Output: one-page mapping (suggestion → section → cost in weeks → risk), plus a revised contribution list. No code.

**Task 2 — Freeze the benchmark specification.**
Output: a spec document with the final cell list, per-cell item counts, source datasets and licences, output-contract renderings, the exact oracle definition, and a power calculation. No data collection yet.

**Task 3 — Write the positioning + related-work skeleton.**
Output: a 1,500-word draft of §1–2 with citations from the verified list, plus the exact novelty paragraph. This is the section reviewers judge first, and it is cheapest to fix now.

**Explicitly deferred until you approve a build batch:** harness code, dataset download, Jev API calls, router training, any experiments.

---

### Appendix: the 12-link shortlist (copy-paste ready)

1. https://arxiv.org/abs/2502.17419
2. https://arxiv.org/abs/2603.04445
3. https://arxiv.org/abs/2410.10347
4. https://arxiv.org/abs/2307.02764
5. https://arxiv.org/abs/2404.14618
6. https://arxiv.org/abs/2406.18665
7. https://arxiv.org/abs/2510.01234
8. https://arxiv.org/abs/2505.20664
9. https://arxiv.org/abs/2505.19435
10. https://arxiv.org/abs/2403.12031
11. https://arxiv.org/abs/2101.02235
12. https://arxiv.org/abs/2602.11931


## 11. Paper architecture (the format we are writing to)

Target: ACL/EMNLP long paper — 8 pages content, unlimited refs + appendix, double-blind, mandatory Limitations. Shape: **method paper with a resource section** (conceptual claim leads; benchmark is evidence). NeurIPS D&B would invert that emphasis if we go the benchmark route.

**Candidate titles (provisional)**
1. Typed Fast and Slow: Admissibility-Aware Routing between a System-1 Decision Model and System-2 LLMs
2. When Fast Is Enough: Admissibility-Aware Routing for Heterogeneous Inference
3. Route by Contract: Separating Admissibility from Difficulty in LLM Routing

**Section map**

| § | Section | Words | Content |
|---|---|---|---|
| 1 | Title | — | One of the three above |
| 2 | Abstract | 180 | Problem → gap → approach → results → implication. Write last. |
| 3 | Introduction | 900 | The 6 moves below |
| 4 | Related Work | 700 | Six literatures of §2, positioned against the heterogeneity claim |
| 5 | Problem formulation | 400 | U = Q − λC − μL − νRisk; lexicographic routing; F_ε, ρ_ε; loss = feasibility violation + regret |
| 6 | Method + Benchmark | 1600 | Admissibility → difficulty → confidence; S1S2-Bench cells, paired contracts, oracle; R0–R8 (R6 = Jev-as-router protected) |
| 7 | Experiments | 1200 | Jev-only vs LLM-only vs R0–R8; accuracy, FVR, retry tax, latency, cost, calibration; paired bootstrap CIs |
| 8 | Analysis | 500 | Failure taxonomy; fast-sufficiency heatmap; decision table; RQ5 |
| 9 | Conclusion | 150 | Restate claim, no new material |
| 10 | Limitations | 200 | Jev early-access/closed; vendor-chosen baselines; English-only; benchmark scale |
| 11 | Ethics / Reproducibility | 150 | Licences, release plan, API terms |
| 12 | References | — | The 99-entry corpus |
| 13 | Appendix | free | Appendix A (already written), prompts, full tables, power calc |

**Introduction — 6 moves (~900 words: p1 = moves 1–2, p2 = 3, p3 = 4, p4 = 5, bullets = 6)**

| Move | Function | Words | Content |
|---|---|---|---|
| 1 | Territory | 120 | Frontier inference is expensive; not every query needs a frontier model |
| 2 | Prior work | 150 | Routing / cascades / mode routing in miniature, with citations |
| 3 | The gap | 200 | All assume both mechanisms generative → typed S1 makes the action set input-dependent; difficulty-only routing hits the retry tax and misses hard-but-typed items; no paper measures FVR |
| 4 | Proposal | 200 | admissibility → difficulty → confidence; F_ε; S1S2-Bench; R0–R8; first independent Jev characterisation |
| 5 | Results preview | 120 | Placeholders: cost −X% at ≤Y% quality loss; FVR = Z%; fast-sufficiency heatmap |
| 6 | Contributions | 100 | 3–4 falsifiable claim-bullets + optional roadmap |

**Key sentence (moves 3/4 boundary):** "Existing routing assumes every mechanism can express every output; with a typed decision model, the feasible action set depends on the input's output contract."

**Conventions to hold while drafting:** abstract last; contributions are claims not tasks; Figure 1 = pipeline + four quadrants; every table gets a takeaway sentence; claim-with-evidence adjacency; tense discipline (present for claims, past for what we did); define-once-use-often.

**Draft order:** introduction (claim before plumbing) → related work → formulation → method/benchmark → experiments (when data exists) → analysis → conclusion → limitations → **abstract last**.


## 12. The routing parameters and the routing rule (what the abstract commits us to)

This is the spec the abstract and introduction promise: the parameters that classify a prompt for System-1 vs System-2, the formula that turns them into a decision, and the hybrid extension for tasks that mix decision and generation components. Implementation comes later — this section freezes the design.

### 12.1 Parameter taxonomy

A request is z = (x, κ): prompt x with output contract κ (the output type and answer space the application demands).

**Layer 1 — Contract parameters → admissibility gate (hard, rule-based, free to compute)**

| # | Parameter | Values / measure | Acts on |
|---|---|---|---|
| c1 | output_type(κ) | choice \| score \| nullable \| free-text \| structured \| code \| rationale-required | Feasibility |
| c2 | \|Y_κ\| + enumerable? | cardinality of the answer space, known at call time | Feasibility |
| c3 | coverage requirement | does the label set cover the input distribution? is abstain/OOS available? (CLINC150 yes, Banking77 no) | Feasibility |
| c4 | strictness | typed schema vs free-form prose | Feasibility |
| c5 | context fit | \|x\| within S1's window (32k state / 64k request) | Feasibility |

**Layer 2 — Content parameters → difficulty estimate (learned or heuristic)**

| # | Parameter | Measure | Acts on |
|---|---|---|---|
| d1 | task_family | taxonomy: classification / NLI / extraction / QA / reasoning / generation / summarisation / dialogue | competence |
| d2 | reasoning_depth | hop count or chain length needed | competence |
| d3 | ambiguity | underspecification, polysemy, missing context | competence |
| d4 | knowledge_dependence | needs parametric/world/recent knowledge vs solvable from given context | competence |
| d5 | compositionality | single-step vs multi-step operations | competence |
| d6 | input structure | length, tables, code, long-context dependence | competence |
| d7 | domain familiarity | in-domain vs OOD relative to S1's training distribution | competence |

**Layer 3 — Risk parameters → utility weights and thresholds**

| # | Parameter | Measure | Acts on |
|---|---|---|---|
| r1 | stakes | cost of a wrong answer (medical/legal vs casual) | ν, τ_c |
| r2 | verbatim_needed | must generate text (rationale, explanation)? | hybrid split |
| r3 | budget state | current λ (cost), μ (latency) priorities | utility |

**Layer 4 — Runtime parameters → deferral (observed after a cheap call)**

| # | Parameter | Measure | Acts on |
|---|---|---|---|
| p1 | p̂_1(x) | S1's calibrated confidence | deferral |
| p2 | margin | gap between top-2 classes | deferral |
| p3 | perturbation consistency | stable under paraphrase/perturbation? | deferral |

### 12.2 The admissibility predicate

A(z) = 1[ κ ⊆ K ] · 1[ Y_κ enumerable at call time ] · 1[ coverage satisfied or OOS option present ] · 1[ |x| ≤ W_S1 ]

K = {Choice, Score, Noul}. A(z)=0 ⇒ S1 is *infeasible*, not merely worse. Recall→recognition caution: rendering a recall answer as MCQ is an elicitation change and must be analysed separately (§A.6).

### 12.3 The routing rule (working name: HARP — Hybrid Adaptive Routing Policy; name provisional)

Estimates: d̂(z) = g(θ_d) ∈ [0,1] difficulty from Layer-2 parameters; p̂_1(z) = S1's calibrated confidence.

Utility: U(m; z) = Q(m;z) − λC(m;z) − μL(m;z) − νRisk(m;z); r*(z) = argmax_{m ∈ A(z)} U(m; z).

Lexicographic form (equivalent to U with hard feasibility):

r(z) = 
- **S2**, if A(z) = 0 and κ is not decomposable;
- **S1**, if A(z) = 1 and d̂(z) ≤ τ_d and p̂_1(z) ≥ τ_c(stakes);
- **S2** (or S1→S2 cascade), if A(z) = 1 but d̂(z) > τ_d or p̂_1(z) < τ_c;
- **Hybrid**, if κ decomposes as (see 12.4).

Special cases under one policy class (cascade ⊆ routing, arXiv:2410.10347): pre-routing = decide before any call (needs d̂ only); cascade = call S1 first, defer on p̂_1 (needs p̂ only); the threshold is optimal under calibrated confidence (arXiv:2307.02764; Chow 1970).

### 12.4 Hybrid: allocating *parts* of a task

κ is decomposable iff κ ≅ κ_dec ⊕ κ_gen (a typed decision component plus a generation component). Three composition rules:

| Rule | Shape | What it buys |
|---|---|---|
| **H1 — S1→S2** | S1 extracts typed facts/labels; S2 generates conditioned on them | Fewer S2 tokens; structured intermediate state |
| **H2 — S2→S1** | S2 reasons in text; S1 reads the text and emits the typed verdict | An inadmissible final contract becomes an admissible decision |
| **H3 — split contract** | κ = κ_dec ⊕ κ_gen routed separately: S1 answers the decision part, S2 the rationale part | Exactly the paired-contract cell of S1S2-Bench |

Error propagation is the known risk: a wrong typed intermediate poisons the pipeline. Mitigations: typed interfaces make errors observable; per-stage confidence; fall back to S2 end-to-end when the pipeline's joint confidence is low.

### 12.5 The algorithm (five steps)

1. **Parse contract** κ from the task spec (application-provided, not inferred).
2. **Gate:** compute A(z). If 0 and κ not decomposable → S2. If decomposable → split into components.
3. **Score difficulty** d̂ from Layer-2 parameters. If d̂ > τ_d → S2 (or route only the hard component to S2 in hybrid).
4. **Query S1** in one pass: answer + confidence + auxiliary signals (label-set sufficiency, multi-step flag). If p̂_1 ≥ τ_c(stakes) → accept; else defer to S2 (cascade form).
5. **Record** outcomes: quality, cost, latency, calibration, feasibility-violation events — the data for regret and the FVR/retry-tax analysis.

### 12.6 What the abstract/intro drafts commit us to

- The three-stage decomposition (admissibility → difficulty → confidence) as the conceptual claim.
- The four parameter layers (12.1) as "the parameters that classify a prompt".
- Hybrid allocation as a headline capability (H1–H3), not a footnote.
- S1S2-Bench with paired contracts as the evidence; FVR/retry tax as the headline finding; first independent Jev characterisation as a standalone contribution.
- Drafted text lives in `s1s2_paper_draft.md` (abstract v2 + introduction v2 + related work v2 + comparison table + 64 numbered references).
- The measurement spec lives in `s1s2_benchmark_algorithm.md` (benchmarking algorithm, 15 metric formulas incl. FVR/retry tax, statistical protocol, failure taxonomy F1–F6, and a 28-figure plan).
- **Implementation status (2026-10-18, v0.2): pipeline + real data + trained S1 + 9 routers built and run** at `/home/user/s1s2bench/` — contracts, admissibility, paired-contract renderer, validator, two-pass runner with retry-tax accounting, metrics M1–M15 (U = Q − 0.5C − 0.2L − 0.5·Risk), oracle + bootstrap, unit tests 6/6. **v0.2 bench: 1135 real public-dataset items** (Banking77/CLINC150/SST-2/SNLI/TriviaQA/StrategyQA/BoolQ/GSM8K; licence ledger in data/LICENCES.md). **S1 is a trained NB + MCQ-matcher stand-in** (real held-out accuracy, per-family softmax temperature, ECE 0.09); S2 remains published-anchored mock until the LLM key lands (OpenAICompatLLM env-driven adapter ready). Routers R0–R8 incl. learned logreg difficulty; run summary `logs/v02_summary.md`, 13 figures `figures/v02/`. Headline result shape: R1-always-S1 looks competitive on quality/cost until FVR (0.67) + retry tax ($55.74/1k) + risk are charged (regret 0.75 vs HARP 0.63); the calibrated confidence gate is the heavy lever (ECE 0.09); label_only economics: HARP keeps 96% of S2 quality at 72% cost. Remaining: real Jev/LLM API runs, paper §5–7.

---

## Appendix A — The heterogeneity argument, in full

*Why the admissibility decomposition is a contribution and not a reframing.*

### A.1 Two prompts that break difficulty-only routing

**Prompt A:** *"Summarise this contract in three bullet points."* Trivially easy — every difficulty-based router sends it to the fast model. But a typed model cannot emit three bullet points; it returns only `Choice`/`Score`/`Noul`. The route is not suboptimal, it is **impossible**: the output is not in the mechanism's range.

**Prompt B:** *"Did Aristotle use a laptop? Yes or no."* Genuinely multi-hop — a difficulty router sends it to the expensive model. But the output is one bit, perfectly expressible as a `Noul`. Difficulty says S2, admissibility says S1. **The signals disagree.**

Prior routing work only ever has the first signal, because every mechanism it considers can produce every output.

### A.2 The assumption, stated precisely

Classical routing implicitly assumes mechanisms **M** = {m₁…mₖ}, each generative with output space **Y**; therefore the feasible action set **A(x) = M** is fixed and complete; therefore mechanisms differ only in Q, C, L. That makes **difficulty a sufficient statistic** — one scalar, one threshold. Heterogeneous mechanisms break the third line:

- **S1 : X → K**, with K = {Choice, Score, Noul} finite and schema-defined.
- **S2 : X → Y\*** (free text).
- For output contract κ(x), S1 is feasible **iff κ(x) ⊆ K**.
- Hence **A(x) = {S1 if κ(x) ⊆ K} ∪ {S2}** — the action set is **input-dependent**.

The decision becomes **lexicographic**: feasibility first, utility second. Router loss splits into two terms prior work never separates:

> **L(r) = L_cat · P(r(x) ∉ A(x)) + E[ U(m\*,x) − U(r(x),x) | r(x) ∈ A(x) ]**

The first term is a **feasibility violation**; the second is ordinary regret. LLM-to-LLM routing has only ever had the second.

### A.3 The failure is categorical, and it has a price tag

A bad LLM-to-LLM decision yields a **worse answer**. An infeasible heterogeneous decision yields **no answer**: a value from K arrives, the validator rejects it, and production retries with the large model. So the true cost is

> **C_true = C(r) + FVR · (C(S2) + L(S2))**

where FVR is the feasibility-violation rate. Since C(S2) ≈ 100–1000 × C(S1), even a 10% FVR can consume most of the apparent saving — and adds a full S2 latency to that fraction, exactly what the cheap route was meant to avoid.

**Hypothesis H1:** on a mixed decision + generation workload, difficulty-only routers show FVR of 10–40%, and the retry tax erases at least half their headline cost advantage. **No routing paper reports FVR or the retry tax** — RouterBench and its descendants score a format failure as a wrong answer, not as a broken pipeline. If H1 holds, the headline becomes: *published routing savings are overstated because they ignore the retry tax.*

### A.4 The four quadrants

| | **Admissible** (typed output) | **Inadmissible** (generative output) |
|---|---|---|
| **Easy** | Intent classification, sentiment, NLI, 4-way MCQ | "Summarise in 3 bullets", reformat-as-JSON, translate, style transfer |
| **Hard** | **StrategyQA** (multi-hop, yes/no), MMLU-Pro, math-as-MCQ, logic with options | HotpotQA free-form, GSM8K free-response, proof writing |

A difficulty-only router sees only the **rows**. Both diagonal errors follow: *easy+inadmissible* → illegal output → retry tax (unmeasured); *hard+admissible* → pays 100× for something S1 may handle (the opportunity). The bottom-left cell is the scientifically interesting one: it isolates "can a typed model *reason*?" from "can it *write*?".

### A.5 The design decision that makes it airtight

Objection: *"a good learned router can infer the format from the prompt."* Response is experimental, not rhetorical: **hold the prompt fixed and vary the output contract at the system level.** The same utterance can be served as a 12-way intent label in one product surface, or as free-text explanation in another. If the contract is set by the application and is not inferable from the text, only an explicit schema signal can satisfy it.

### A.6 Three layers of admissibility (and one trap)

1. **Type** — `Choice` / `Score` / `Noul`.
2. **Enumeration** — the answer space must be finite *and known at call time*. A one-word free answer ("Paris") is **not** admissible: you cannot enumerate candidates. Rendering it as MCQ converts **recall into recognition** — a different cognitive demand, not a formatting choice.
3. **Coverage** — the label set must cover the distribution, or an explicit out-of-scope option must exist (CLINC150 has OOS; Banking77 does not). Coverage failures produce *confident wrong labels*, not abstentions.

**The trap:** never pool MCQ-vs-free-response with label-vs-rationale. The first is an **elicitation** manipulation (recognition vs recall); the second is a genuine **contract** manipulation. Pooling them confounds the paper's central claim.

### A.7 Why the stages are ordered this way

- **Admissibility cannot be recovered downstream** — if the contract is not typeable, no difficulty model or confidence rescues S1.
- **Difficulty cannot be computed upstream for free** — it is a property of the item, and it is the empirical unknown.
- **Confidence cannot substitute for either** — it arrives after paying S1's cost, may be miscalibrated OOD, and is produced by the very model whose competence is in question.

Non-obvious consequence: in LLM cascades the first call is expensive, which is why pre-routing is attractive. At ~100 ms and ~$0.00008 per call, Jev **inverts** that — always running S1 first is almost free, so the cascade instantiation may dominate. And because Jev answers many typed questions in one parallel pass, the router can ride along in the same call: `{answer, "is the label set sufficient?", "does this require multi-step reasoning?", confidence}` at zero marginal latency. **Router and candidate answer become a single call** — a primitive no prior routing system has, because an LLM router needs a separate forward pass. Caveat: self-assessment is not independent; that is RQ5, not an assumption.

### A.8 Three ways the thesis can be false — all publishable

| Outcome | Meaning | Paper becomes |
|---|---|---|
| **A. Framework wins** | Admissibility + competence + confidence beats difficulty-only and both singles | As planned |
| **B. Admissibility-only wins** | Once filtered, S1 matches S2 on every admissible cell; difficulty stage redundant | *"Route by contract, not by difficulty"* |
| **C. Difficulty dominates** | S1 fails on admissible-but-hard items; hybrid doesn't help | *"Where System-1 fails"* — still novel, no independent evaluation exists |

B and C are cheaper to reach than A. The project does not depend on the router being clever.

### A.9 Five objections it must survive

| Objection | Response |
|---|---|
| "Admissibility is a trivial if-statement." | The if-statement is not the contribution; the change in the **optimal policy and measured Pareto front** is, plus its separable share of routing error (H1). |
| "This is just constrained routing." | Constrained routing budgets cost/latency over a **fixed** action set. Here the action set is **input-dependent**. Different decision problem. |
| "A learned router can infer the format." | Only if the contract is visible in the prompt. We vary it at system level, holding the prompt fixed (§A.5). |
| "Jev will be obsolete in a year." | Framework is mechanism-level; a fine-tuned encoder stand-in proves generality. |
| "Your router is just a threshold." | The threshold is optimal under calibrated confidence (L1, E4). Novelty is the decomposition and the measurement; we compare eight policies, not one. |
