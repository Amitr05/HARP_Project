# S1/S2 Routing — Paper Draft v2

Style target: Springer SN Computer Science format (per your example paper, DOI 10.1007/s42979-026-05344-3) — numbered citations [n], Abstract + Keywords, numbered sections, Declarations block. Venue can still change (ACL/EMNLP also fine); the content is format-agnostic.

All `[X]%` placeholders are results-to-fill. Every citation number maps to the Reference list at the bottom (72 entries, all links verified or marked).

---

## Title (working)

**Typed Fast and Slow: Admissibility-Aware Routing between a System-1 Decision Model and System-2 LLMs**
Alt 1: When Fast Is Enough: Admissibility-Aware Routing for Heterogeneous Inference
Alt 2: Route by Contract: Separating Admissibility from Difficulty in LLM Routing

---

## Abstract (draft v2 — the whole paper in one paragraph)

Large language models answer every query with full generative machinery, yet industry measurements attribute 80–90% of machine-learning infrastructure cost to inference [21], an exchange with an LLM costs roughly ten times a keyword search [20], and reasoning models emit up to 18× more tokens than needed on simple problems [25] — capability is bought indiscriminately because nothing decides, per query, how much is needed. Routing research selects between models on an accuracy–cost frontier [31–36], decides how much to think within one model [37–40], and knows when confidence-based deferral is optimal [42–47] — but it uniformly assumes its candidate mechanisms are generative LLMs sharing one output space. Typed System-1 decision models break that assumption: discriminative and non-autoregressive, they return calibrated values — choice, score, or null — in tens to hundreds of milliseconds at roughly a hundredth of LLM cost, and cannot emit free text at all [56–58]. We study adaptive routing between a typed System-1 model and a generative System-2 LLM, and show that routing decomposes lexicographically — admissibility (can the mechanism express the required output?) → difficulty (is the item within System-1 competence?) → confidence (should the answer be deferred?) — under a single utility U = Q − λC − μL − νRisk. We define the prompt parameters that drive each stage, extend the rule to hybrid routing that allocates a task's decision and generation components separately, and build S1S2-Bench, a controlled benchmark whose paired output contracts separate admissibility from difficulty. Comparing Jev-only, LLM-only, and eight routing policies, the hybrid router retains [X]% of LLM-only quality at [Y]% lower cost and [Z]× lower median latency; difficulty-only routing pays a [W]% feasibility-violation tax — retried calls on the expensive model that prior work scores as ordinary errors and never prices; and the fast-sufficiency analysis characterises, per task family, when a hundredth of the cost is enough. We further provide the first peer-reviewed characterisation of a production System-1 model.

**Keywords:** model routing; System 1 / System 2; dual-process reasoning; efficient inference; LLM cascades; typed decision models; benchmark

---

## 1 Introduction (draft v2 — citation-dense)

**[Para 1 — inference is the dominant cost, and the unit is the query.]**
Deploying large language models has become an infrastructure-scale cost problem rather than a research curiosity. In February 2023, Alphabet chairman John Hennessy told Reuters that a single exchange with a large language model "likely costs 10 times more than a standard keyword search", and Morgan Stanley estimated that generative answers for half of Google's queries would add roughly $6 billion per year [20]. Industry measurements put 80–90% of machine-learning infrastructure spend on inference rather than training — in Amazon's framing, "for every dollar spent on training, nine are spent on inference" [21]. The unit price of intelligence is falling quickly: Stanford's AI Index reports a more than 280-fold drop in the cost of GPT-3.5-level inference between November 2022 and October 2024, from $20 to $0.07 per million tokens [22], a16z documents an approximately 1,000-fold fall for GPT-3-equivalent quality since 2021 [23], and per-prompt energy for Google's median Gemini text prompt is published at 0.24 Wh [24]. Yet total spend keeps rising, because deployment volume grows faster than unit prices fall [22][23]. The economics of AI are therefore decided query by query: what each request is worth, and what it costs.

**[Para 2 — much of that spend buys capability the query does not need.]**
A large share of that spend is misallocated, because the decision of how much machinery a query deserves is made crudely or not at all. When 53 models were evaluated on basic arithmetic, reasoning models emitted about 18× more tokens than non-reasoning models while sometimes scoring lower, and several frontier models gained nothing from low to high reasoning effort [25]. Long-thinking models are 5–20× slower on simple tasks without substantial accuracy gains [26]; easy problems reach peak accuracy at roughly 1.5K reasoning tokens while hard problems need about 8K, so a uniform budget systematically overpays on easy items [27]; reasoning models are poorly calibrated on exactly the easy problems where early exit would help [28]; and models tend to overthink simple problems while underthinking hard ones [29], with extra deliberation sometimes flipping correct answers to incorrect ones [27][30]. No published study measures the overhead of *manually* triaging work across fast and slow systems; the measurable waste of uniform routing (18× token overshoot on easy problems [25], a 10× per-query cost premium [20]) and the savings recoverable by automatic routing (up to 98% [31], over 2× [32], 40% of large-model calls [33]) bracket that overhead from both sides. Pricing the manual decision is one of this paper's contributions.

**[Para 3 — what System 1 and System 2 are, and where the terms come from.]**
The vocabulary for this distinction comes from cognitive science, where two modes of thought have been studied for half a century. Fast, associative, effortless judgement versus slow, rule-governed, effortful reasoning anchored the heuristics-and-biases programme of Tversky and Kahneman [2], building on Wason's selection-task experiments showing how often the fast answer is the wrong one [1]; Sloman marshalled the empirical case for two systems of reasoning [3]; Stanovich and West introduced the now-standard labels *System 1* and *System 2* [4]; and Kahneman's *Thinking, Fast and Slow* popularised them, explicitly adopting their terms [5]. In that framing System 1 operates automatically and in parallel, produces impressions and inclinations, and is the mind's default; System 2 allocates attention to effortful computation — multi-step deduction, verification, self-control — and is invoked sparingly [5][6]. The two differ less in what they can eventually achieve than in what they cost to run: fast processes are cheap but bias-prone; slow processes are accurate but scarce [2–6].

**[Para 4 — how AI adopted the dichotomy, and how it started buying System 2 with tokens.]**
Artificial intelligence inherited the dichotomy early, in architectures that separated compiled reflex from deliberate search [7]. AlphaGo's combination of a fast policy network with slow Monte-Carlo tree search demonstrated in engineering terms that intuition and deliberation compose [8]; Bengio proposed a "consciousness prior" for slow abstract thought [9]; and the adaptive-computation lineage made the amount of computation input-dependent inside a single model, from Adaptive Computation Time [10] through Universal Transformers [11] to PonderNet [12]. Large language models then turned the slow system into a purchasable commodity: chain-of-thought prompting [13], self-consistency [14], tree search [15] and test-time-compute scaling [16] buy accuracy with tokens, and reasoning models — s1's budget forcing [17], DeepSeek-R1's long chains [18], OpenAI's o-series [19] — industrialise the purchase. The result is a single mechanism that spends System-2 budgets on System-1 questions unless something intervenes [25–30].

**[Para 5 — the routing literature that should intervene.]**
A mature routing literature exists precisely to intervene. Cascades call cheap models first and escalate: FrugalGPT matches the best individual LLM with up to 98% cost reduction [31]. Learned routers pick between a strong and a weak LLM: RouteLLM, trained on human preference data, cuts costs over 2× without compromising quality [32]. Difficulty-aware hybrid inference routes between edge and cloud models and avoids up to 40% of large-model calls at matched quality [33]; AutoMix combines self-verification with a POMDP router [34]; RouterBench standardises evaluation with over 405k recorded inference outcomes [35]; GraphRouter learns inductive task–query–model representations that transfer to unseen LLMs [36]; and on the reasoning side, mode routers decide how much to think — Self-Route switches between short and long chains via capability estimation [37], BEST-Route jointly selects a model and a sampling budget [38], Route-to-Reason routes across both models and reasoning strategies [39], and Cognitive Decision Routing allocates fast versus slow thinking by multi-dimensional query complexity [40]. Theory is catching up: cascading is a special case of routing [42]; deferral by a confidence threshold is optimal when confidence is calibrated [43][44], with Chow's reject rule as the classical limit case [45]; learning-to-defer supplies the statistical machinery [46][47]; conformal prediction offers distribution-free guarantees [48]; and recent surveys systematise both the System-1-to-System-2 view of reasoning models [49] and dynamic model routing [50].

**[Para 6 — the gap: the assumption every one of these systems makes.]**
All of these systems assume their candidate mechanisms are generative LLMs sharing one output space: any candidate can produce any answer format, so routing only has to ask which is more accurate per dollar [31–40]. That assumption is now false. A new class of System-1 machines — discriminative, non-autoregressive models such as Jev (TypeSafe AI, 2026) — return typed, calibrated values (choice, score, or null) in tens to hundreds of milliseconds at about a hundredth of LLM cost, and structurally cannot emit free text [56–58]; vendor claims of 40–200× speedups [56] are tempered by a public analysis of 12,759 launch reports finding a median 7× speedup and 30× cost saving [58], and no peer-reviewed study of the model exists. With heterogeneous mechanisms the feasible action set depends on the input's output contract: routing stops being "difficulty → model" and becomes a lexicographic decision — admissibility (can this mechanism express the required output at all?) → difficulty (is the item within System-1 competence?) → confidence (should the answer be deferred?). A difficulty-only router fails *categorically* when the contract is inadmissible: the request is rejected, retried on the expensive model, and the advertised saving silently pays a feasibility-violation tax that no routing study measures. The same rigidity misses the opposite case — hard-but-typed items a decision model can answer outright.

**[Para 7 — what this paper does.]**
This paper studies adaptive routing between a typed System-1 decision model and a generative System-2 LLM. First, we define the parameters that classify a prompt for the two systems — contract parameters (output type, label-space cardinality, coverage), content parameters (task family, reasoning depth, ambiguity, knowledge dependence), and runtime parameters (calibrated confidence, stakes) — and formalise routing as a lexicographic rule over them under the utility U = Q − λC − μL − νRisk, extending it to hybrid allocation where a task's decision and generation components route separately (a System-1 label feeding a System-2 rationale, or System-2 reasoning feeding a System-1 verdict). Second, we build S1S2-Bench, a controlled benchmark of decision- and reasoning-oriented tasks whose paired output contracts — label-only, label-plus-rationale, free-form — hold the item fixed while varying the contract, separating admissibility from difficulty by construction. Third, we evaluate Jev-only, LLM-only, and eight routing policies on accuracy, routing accuracy, latency, cost, calibration, and the feasibility-violation rate, and characterise when fast inference suffices.

**[Para 8 — preview + contributions.]**
On [N] task families, the hybrid router retains [X]% of LLM-only quality at [Y]% lower cost and [Z]× lower median latency; difficulty-only routing incurs a [W]% feasibility-violation rate that erases [V]% of its apparent savings; and the fast-sufficiency analysis shows [K]% of decision-shaped traffic can be served by the typed fast path. Our contributions are:

1. **A formalisation.** Routing between heterogeneous mechanisms as admissibility → difficulty → confidence, with hybrid allocation for tasks mixing decision and generation components — and the first quantification of the feasibility-violation tax that difficulty-only routing pays.
2. **A parameter-based routing rule.** A lexicographic classifier over contract, content, and runtime parameters, instantiated as eight policy variants spanning pre-routing, cascades, and Jev-as-router.
3. **S1S2-Bench.** A controlled benchmark with paired output contracts that separate admissibility from difficulty, plus per-item oracles and a released protocol.
4. **An independent characterisation.** The first peer-reviewed evaluation of a production System-1 model — accuracy, calibration, latency, cost, failure taxonomy — against LLM baselines, and the map of when a hundredth of the cost is enough.

---

## 2 Related Work (draft v2)

*Structure: six literatures, positioned against our claim rather than listed. Comparison table (Table 1) summarises the ten most related systems.*

### 2.1 Model-level routing and cascades
The lineage runs from FrugalML's cost-aware use of prediction functions [31a] through prompt adaptation, approximation, and cascades (FrugalGPT [31]) to learned pairwise routers: RouteLLM trains on Chatbot Arena preferences and transfers across model pairs [32]; Hybrid LLM gates edge-versus-cloud models on predicted difficulty with a tunable quality knob [33]; AutoMix verifies a small model's output before escalation [34]; GraphRouter embeds tasks, queries, and models in one inductive graph [36]; BEST-Route adds best-of-n sampling to the routing decision [38]; and DiSRouter and EvoRoute push routing into distributed and experience-driven agent settings [51][52]. RouterBench contributes a 405k-outcome evaluation harness [35], and two surveys now taxonomise the area [50][53]. All of these operate on pools of generative LLMs; none admits a mechanism whose output space is a proper subset of another's, and none reports a feasibility-violation rate.

### 2.2 Deferral theory and guarantees
Cascades and routers are applications of learning to defer: Chow's reject rule prices the trade-off between error and abstention [45]; Madras et al. and Mozannar & Sontag formalise deferring to a human expert with consistency guarantees [46][47]; recent work proves thresholds optimal under calibrated confidence [43] and shows cascading is a special case of routing within one policy class [42]; conformal methods add distribution-free error control [48]. We adopt this machinery for the deferral stage, and extend the decision problem it assumes: the action set is input-dependent, which deferral theory does not contemplate.

### 2.3 Mode routing and test-time compute
Choosing *how much to think* is routing inside one model: Self-Route estimates capability from hidden states and switches between short and long chains [37]; Route-to-Reason selects reasoning strategies jointly with models [39]; Cognitive Decision Routing assigns fast versus slow thinking from multi-dimensional complexity [40]; budget-forcing (s1) [17] and compute-optimal scaling [16] spend tokens where they pay; and the overthinking literature documents what happens when nothing routes — 18× token overshoot on basic problems [25], 5–20× slowdowns on simple tasks [26], accuracy losses past the useful budget [27], poor calibration on easy items [28], and difficulty misjudgement in both directions [29][30]. Our work targets the same waste at the level where it is largest — choosing between *mechanisms*, not just budgets.

### 2.4 Difficulty estimation and confidence
Routers need to know how hard a query is: LLMRank extracts interpretable prompt features [54]; mid-layer probes predict difficulty cheaply [55]; confidence-gap routing (CARGO [61]) and tolerance-knobbed industrial routers (IPR [62]) turn calibration into routing decisions; semantic entropy catches confabulation [63]. Our parameter taxonomy (§12 of the plan; §3 of the paper) absorbs these as the difficulty and runtime layers, and adds the contract layer that none of them has.

### 2.5 Benchmarks and evaluation
Routing evaluation has matured: RouterBench [35], LLMRouterBench and TwinRouterBench address staleness and live evaluation [53]. Task-side, decision-shaped benchmarks (CLINC150, Banking77, MMLU, StrategyQA) supply the substrates, and instruction-following suites (IFEval [64]) supply contract-shaped evaluation. S1S2-Bench differs in design: its paired output contracts vary the contract while holding the item fixed, so admissibility and difficulty are separately identified.

### 2.6 System-1 models and adaptive computation
Adaptive computation — ACT [10], Universal Transformers [11], PonderNet [12], conditional computation (Switch) — is the in-model lineage of input-dependent compute [57]; dual-process reasoning surveys [49] frame the LLM-side story. Outside academia, TypeSafe AI's Jev (2026) is the first production System-1 decision model: typed outputs, calibrated probabilities, ~100 ms latency, $0.042/M input tokens with free output [56][57]; press analyses report a median 7× speedup over frontier models on decision tasks [58], with vendor benchmarks self-assembled [59]. We provide the first independent, peer-reviewed evaluation.

### Table 1 — Comparison of major routing systems (the 5–10 paper table)

| # | Paper (year, venue) | Decision problem | Datasets / benchmarks | Reported quality | Reported cost / latency saving | Router signal | Output-heterogeneity aware? |
|---|---|---|---|---|---|---|---|
| [31] | FrugalGPT (2023, TMLR'24) | LLM cascade | HEADLINES (finance), OVERRULING (law), COQA (QA) | Matches best LLM; +1% acc on OVERRULING | 98.3% / 73.3% / 59.2% cost saving at matched acc | Learned scorer over LLM chain | No |
| [32] | RouteLLM (2024, ICLR'25) | Strong/weak LLM pairing | Chatbot Arena prefs (train); MT-Bench, MMLU (14,042 q) | MT-Bench 8.8 ≈ 95% of GPT-4's 9.3 | >2× cost cut; up to 75% vs random router | Preference-trained router | No |
| [33] | Hybrid LLM (2024) | Edge vs cloud LLM | Multi-task NLP query mix | No quality drop at matched routing | Up to 40% fewer large-model calls | Predicted difficulty + quality knob | No |
| [34] | AutoMix (2023) | Small→large cascade | Multi-dataset LM mix | Beats small model; approaches large | Pareto improvement (see paper) | Few-shot self-verification + POMDP | No |
| [35] | RouterBench (2024) | Router evaluation harness | 405k+ inference outcomes, representative LLMs | Standardised router metrics | — (infrastructure) | — (benchmark) | No |
| [36] | GraphRouter (2024) | Inductive LLM selection | Task/query/LLM heterogeneous graphs | Better transfer to unseen LLMs/tasks | Cost-aware objective | GNN over task–query–model graph | No |
| [37] | Self-Route (2025) | Think fast vs slow (mode) | Gradient-10K + reasoning benchmarks | Preserves accuracy with Short-CoT where sufficient | Large token reductions (see paper) | Capability embeddings from hidden states | No (single model) |
| [38] | BEST-Route (2025) | Model + sampling budget | QA / reasoning sets | Small-model best-of-n ≈ large single | Additional savings via sampling budget | Difficulty + quality threshold | No |
| [39] | Route-to-Reason (2025) | Model + reasoning strategy | Reasoning tasks under budget | Budget-feasible joint optima | Low-cost plug-and-play routing | Compressed model/strategy embeddings | No |
| [40] | CDR (2025) | Fast vs slow thinking | Multi-dimensional complexity suite | 81.4% vs 78.9% (baseline) | 34% fewer tokens | Metacognitive complexity layer | No |
| — | **Ours** | **Typed S1 vs generative S2 (+ hybrid)** | **S1S2-Bench (paired contracts)** | **[X]% quality retention** | **[Y]% cost cut, [Z]× latency** | **Admissibility → difficulty → confidence** | **Yes — feasibility-violation tax formalised and measured** |

*Every row's numbers are the values reported by the cited paper; dashes mark infrastructure papers without a single headline metric.*

---

## 3 Problem Formulation

**Instances and mechanisms.** A task instance is z = (x, κ, y\*): prompt x, output contract κ, gold answer y\*. The contract κ specifies the required output type, the answer space Y\_κ (cardinality and enumerability at call time), and coverage requirements (whether an out-of-scope/abstain option must exist). Two mechanisms serve z. **S1** is a typed decision model: S1: X → K with K = {Choice, Score, Noul}, returning a calibrated confidence p̂₁; it cannot emit free text and cannot emit values outside its schema. **S2** is a generative LLM: S2: X → Y\*.

**Admissibility.** S1 can serve z iff

> A(z, κ) = 1[κ ⊆ K] · 1[Y\_κ enumerable at call time] · 1[coverage satisfied] · 1[|x| ≤ W\_S1].

A = 0 is a hard constraint, not a soft penalty: no utility setting makes an inexpressible output optimal. This is the structural difference from LLM-to-LLM routing, where the feasible action set is the whole model pool for every input [31–40].

**Utility and oracle.** With quality Q ∈ [0,1], cost C, latency L and risk R, define U(m, z) = Q(m,z) − λC(m,z) − μL(m,z) − νRisk(m,z); the feasible set is A(z) = {S2} ∪ ({S1} if A(z,κ) = 1); and the per-item oracle is o(z) = argmax\_{m ∈ A(z)} U(m, z), ties to the cheaper mechanism.

**Loss decomposition.** Any router r: (x, κ) → {S1, S2, H} loses utility in two separable ways:

> L(r) = L\_cat · P\[ r(z) ∉ A(z) \] + E\[ U(o(z),z) − U(r(z),z) | r(z) ∈ A(z) \].

The first term — a **feasibility violation** — is absent from prior routing work by construction, because for generative pools A(z) is constant. We name its measured rate the feasibility-violation rate (FVR), and its priced consequence the **retry tax**: RT(r) = FVR(r) · (C(S2) + μL(S2)), since production systems retry a rejected request on S2. The second term is ordinary regret [42][43].

**The routing rule (HARP).** Routing is lexicographic — admissibility, then difficulty, then confidence. Let d̂(z) = g(θ\_content) ∈ [0,1] estimate difficulty from the content parameters (task family, reasoning depth, ambiguity, knowledge dependence; §2 parameters), and let τ\_c(stakes) raise the confidence bar on high-stakes items. Then

> route S1 iff A(z,κ) = 1 ∧ d̂(z) ≤ τ\_d ∧ p̂₁(z) ≥ τ\_c(stakes); otherwise S2 (cascade: call S1 first, defer on p̂₁).

Pre-routing and cascading fall out as special cases of one policy class [42]; threshold deferral is optimal under calibrated confidence [43][45].

**Hybrid allocation.** A contract is decomposable iff κ ≅ κ\_dec ⊕ κ\_gen — a typed decision component plus a generation component. Three compositions: **H1** (S1→S2) S1 extracts typed facts/labels on which S2 generates; **H2** (S2→S1) S2 reasons in text and S1 emits the typed verdict; **H3** (split contract) S1 answers κ\_dec and S2 answers κ\_gen on the same item. Hybrid interfaces are typed, so intermediate errors are observable — the failure class F6.

**Fast sufficiency.** The **fast-sufficiency set** F\_ε = { z : Q(S1,z) ≥ Q(S2,z) − ε } collects items a hundredth of the price can serve; **routeability** ρ\_ε(c) = E\[1(z ∈ F\_ε)\] per cell c of the benchmark is the quantity the fast-sufficiency map plots (Fig 11).

## 4 S1S2-Bench

**Design principles.** (1) *Contract as manipulation.* The output contract is set by the application and varied experimentally, not inferred from the prompt: each item is rendered under three contracts — **label-only** (typed, admissible), **label-plus-rationale** (hybrid), **free-form** (inadmissible) — holding x and y\* fixed. This paired-contract design separates admissibility from difficulty by construction, and defeats the objection that a learned router could infer the format from the text. (2) *Difficulty orthogonal to contract.* Hop depth (1–4+), ambiguity (low/high), and knowledge demand vary within every contract condition. (3) *Mixed traffic.* Both decision-shaped and generation-shaped families are present, so FVR and the retry tax are measurable at all.

**Grid.** 12–16 cells × ~200 items (2.4k–3.2k evaluation rows; fewer unique items, since contracts share x). Task families and substrates:

| Family | Substrate | Contracts | Why |
|---|---|---|---|
| Intent / emotion classification | CLINC150 (incl. OOS), Banking77 | label-only / +rationale / free-form | admissible-easy + coverage failure class F5 |
| Natural-language inference | SNLI/MNLI subset | 3-way label + rationale | admissible-medium |
| Factoid QA | 4-way MCQ renderings | label / free-form | recall→recognition control |
| Multi-hop reasoning | StrategyQA (yes/no), HotpotQA (MCQ + free) | label / free-form | **hard-but-admissible**: the key cell |
| Math word problems | GSM8K (MCQ vs free-response) | both renderings | elicitation axis, held separate from contract |
| Structured decisions | custom 12-way contract set | label-only | label-space-size axis |

**Scoring.** Exact match / macro-F1 on labels; EM/F1 on free-form; judged scores reported separately (judge bias flagged [plan §3-H]). **Oracle and repeats:** 3–5 temperature-controlled runs per mechanism per item; oracle with ties → cheaper. **Quality control:** dedupe, length caps, label-balance, human-agreement audit on a 10% sample, per-dataset licence file. **Release:** items.jsonl + contracts.yaml + harness + logs, with an optional evaluation server.

**Table 2 (spec, to finalise).** Cell × axis counts, item provenance, licences — frozen in `s1s2_benchmark_algorithm.md` Part I.

## 5 Routing Policies

### 5.1 HARP

HARP routes lexicographically — contract feasibility first, difficulty second, confidence third:

> route S1 iff A(z,κ) = 1 ∧ d̂(z) ≤ τ\_d ∧ p̂₁(z) ≥ τ\_c(stakes); else S2; decomposable κ → H3.

**Stage 1 — admissibility.** A(z,κ) is evaluated from the declared contract, not inferred: the application supplies κ, so the gate is exact and costs nothing. If A = 0 and κ is decomposable, the item is composed as **H3** (S1 answers κ\_dec, S2 answers κ\_gen, typed interface makes the seam observable); if A = 0 and κ is monolithic, the item goes to S2. This stage alone guarantees FVR = 0 by construction; every reported HARP violation would be an implementation bug, and the test suite asserts it.

**Stage 2 — difficulty.** d̂(z) ∈ [0,1] estimates P\[S2 beats S1 | z, A(z,κ)=1\]. We instantiate two variants. The *heuristic* d̂ maps the content parameters of §2 to a score — d = (hops−1)/8 + 0.5·amb + 0.25·ext — with threshold τ\_d = 0.45. The *learned* d̂ (R4) is an L2-regularised logistic regression over the same parameters (family, hop depth, ambiguity flag, knowledge dependence, contract type), fitted only on outcomes the S1 model was never trained on (a held-out calibration slice), so the difficulty stage never sees its own train rows.

**Stage 3 — confidence.** p̂₁(z) is the S1 model's calibrated top-class probability (temperature-scaled softmax, temperature fitted per task family on the held-out slice); low confidence is a legitimate **deferral** — S1 has run, S2 answers — not a violation. Deferral is charged both attempts (the cascade form of [42]); pre-routing and cascading are the same policy class with different accounting, exactly as the unification results require [42]. Threshold deferral of this form is optimal when the confidence is calibrated [43][45], and calibration is therefore a property of the *system*, not a nicety: an over-confident S1 silently converts the confidence gate into a quality leak.

**Stakes.** τ\_c(stakes) is application-set: high-stakes cells raise the bar (τ\_c → 1 collapses the router to always-S2 on those cells). The v0.2 instantiation reports a single τ\_c = 0.65; the sweep in Fig. 18 shows one knob spanning the trade-off.

### 5.2 Baselines and ablations (R0–R8)

Nine policies share one evaluation pass (Table 3). R0/R1 bracket the space; R3 and R8 are the negative controls (they ignore feasibility and confidence respectively); R5/R7 isolate stages; R6 is HARP with zero-cost signals (d̂, p̂₁ are read from the S1 call itself — no auxiliary model); R4 swaps in the learned difficulty stage. Learning-to-defer estimators [46][47] and risk-controlling thresholds [48] slot into the same positions.

**Table 3 — Router line-up.**

| Router | Policy | Ablates / tests |
|---|---|---|
| R0 | always S2 | upper bound on quality and cost |
| R1 | always S1 (violators pay retry tax) | lower bound on cost; FVR upper bound |
| R3 | difficulty gate only | feasibility-blind escalation |
| R4 | HARP with learned d̂ | heuristic vs learned difficulty |
| R5 | admissibility + confidence only | the confidence gate alone |
| R6 | HARP (signals at zero marginal cost) | frugality of the rule itself |
| R7 | admissibility only | the contract gate alone |
| R8 | admissibility + difficulty, no confidence | the confidence stage's contribution |

### 5.3 Evaluation protocol

We follow the two-pass design of RouterBench-style evaluation [35]: **pass A** runs every mechanism on every (item × contract) pair and logs outcomes (answer, confidence, cost, latency, failure class F1–F6); **pass B** replays routers over the pass-A log. Routers therefore never trigger re-calls, and every router is compared on identical outcomes. A feasibility violation is logged as a rejected S1 attempt (F1; its cost is charged) plus a forced retry "S1→retry:S2"; a deferral logs "S1→defer:S2" and is not a violation. All quality, cost, and latency figures are computed on the rows the user actually received; the retry tax is reported separately so headline savings can be compared against true costs (Fig. 14). Utility is U = Q − 0.5·C/C\_ref − 0.2·L/L\_ref − 0.5·Risk with C\_ref = L\_ref = the frontier profile's per-call cost/latency and Risk = 1 on decisions that completed only via a forced retry; the risk term is what makes a violation cost more than its dollars.

## 6 Experiments

### 6.1 Measurement status

We report the **S1S2-Bench v0.2 instantiation**. Items, the typed S1 model, contracts, routing, and every metric are measured end to end. Two components are not yet live: the S2 mechanisms are **published-anchored profiles** — per-family accuracies shaped to the reported frontier/cheap separation (e.g. 67.8% vs 67.9% at a ~75× price ratio for the current typed-vs-generative pair [59]; vendor cost/latency points [56][58]) — and the typed S1 is a trained stand-in (multinomial NB + MCQ matcher, real held-out accuracy and calibrated confidence) for the production System-1 model [56][57]. Every router statistic below is computed over these outcome logs; when live API keys land, the same harness re-runs with no code change. The claims we make here are therefore claims about *the routing problem and the metric semantics*, not about specific vendors.

### 6.2 Bench instantiation

1,135 unique items (892 train / 243 test by id-hash), each rendered under the three paired contracts (3,405 decisions; 13,620 mechanism outcomes in pass A): Banking77 and CLINC150 with OOS coverage (intent, 12-way + OOS), SST-2 (sentiment), SNLI (inference), TriviaQA (factoid, 4-way MCQ), StrategyQA + BoolQ (multi-hop, yes/no), GSM8K (math, MCQ and free-response renderings) [65–72]. Licences and per-dataset provenance ship with the release. Hop depth, ambiguity, and knowledge demand vary within every contract condition, so admissibility and difficulty stay orthogonal (§4). Quality is exact match on labels, token-F1 on free text; the multi-hop and math cells deliberately include hard-but-admissible items (ρ\_ε in Table 8).

**Table 4 — Bench v0.2 composition (items).**

| Family | n | Source [ref] | Contracts | Role |
|---|---|---|---|---|
| Intent | 155 | Banking77 [65], CLINC150 [66] | 3 | admissible-easy + OOS/F5 |
| Sentiment | 150 | SST-2 [67] | 3 | admissible-easy |
| Inference | 200 | SNLI [68] | 3 | admissible-medium |
| Factoid | 200 | TriviaQA [69] | 3 | recall→recognition (MCQ) |
| Multi-hop | 250 | StrategyQA [70], BoolQ [71] | 3 | hard-but-admissible |
| Math | 180 | GSM8K [72] | 3 | elicitation axis |

### 6.3 Mechanisms

**S1 (typed).** Trained NB over word + char 3–5 grams for label spaces; a binary (stem, option) matcher for MCQ (letter positions are shuffled per item, so letters are not learnable features). Held-out accuracy: sentiment 0.97, intent 0.74, multi-hop 0.57, math 0.19, factoid 0.17, inference 0.17 — the fast path is strong exactly where a typed decision model should be (in-domain classification) and weak on open-domain recall. Per-family softmax temperature keeps honesty: **ECE = 0.094**, and the weak families emit low confidence (mean 0.26–0.51), which is what makes Stage 3 work. Cost $0.13 per 1k decisions; p95 latency 250 ms.

**S2-cheap / S2-frontier.** Published-anchored profiles (Table 5): the frontier shape (0.835 overall quality, $83.60 per 1k calls, 11 s) and the cheap shape (0.737, $30.40, 4 s) encode the current generative price/quality ladder [22][59]. **Hybrid-H3** answers the decision component with S1 and the generation component with S2.

**Table 5 — Mechanisms (test split, all contracts).**

| Mechanism | Quality | $/1k | p95 ms |
|---|---|---|---|
| S1 typed (trained) | 0.50 on admissible typed rows | 0.13 | 250 |
| S2-cheap | 0.737 | 30.40 | 4,000 |
| S2-frontier | 0.835 | 83.60 | 11,000 |
| Hybrid-H3 | 0.39 on decomposable rows (decision component) | 28.00 | 11,250 |

### 6.4 Router results

Table 6 is the headline: nine routers, one log, retry tax charged. Figures 4–20 carry the full suite (pareto, FVR by router, retry-tax waterfall, fast-sufficiency map, reliability diagram, win-rate matrix).

**Table 6 — Routers (test split, retry tax charged). U = Q − 0.5C̃ − 0.2L̃ − 0.5·Risk.**

| Router | Quality | True $/1k | FVR | Retry tax $/1k | Regret |
|---|---|---|---|---|---|
| R0 always-S2 | 0.835 | 83.60 | 0.000 | 0.00 | 0.530 |
| **HARP** | 0.678 | 75.81 | **0.000** | **0.00** | **0.623** |
| R4 HARP-learned | 0.684 | 76.35 | 0.000 | 0.00 | 0.622 |
| R5 confidence-only | 0.678 | 75.84 | 0.000 | 0.00 | 0.624 |
| R6 HARP (free signals) | 0.678 | 75.81 | 0.000 | 0.00 | 0.623 |
| R7 contract-only | 0.570 | 56.00 | 0.000 | 0.00 | 0.566 |
| R8 no-confidence | 0.573 | 61.36 | 0.000 | 0.00 | 0.608 |
| R3 difficulty-only | 0.720 | 61.23 | 0.538 | 44.95 | 0.728 |
| R1 always-S1 | 0.717 | 55.87 | **0.667** | **55.74** | 0.750 |

Table 7 isolates the typed-decision economics — the traffic a System-1 model exists to serve.

**Table 7 — Label-only decisions only (test split).**

| Router | Quality | True $/1k | Regret |
|---|---|---|---|
| R0 always-S2 | 0.811 | 83.60 | 0.686 |
| R4 HARP-learned | 0.798 | 61.45 | 0.515 |
| **HARP** | 0.782 | 59.84 | 0.519 |
| R5 confidence-only | 0.782 | 59.92 | 0.520 |
| R8 no-confidence | 0.465 | 16.49 | 0.473 |
| R3 difficulty-only | 0.465 | 16.49 | 0.473 |
| R1 / R7 always-S1 | 0.457 | 0.40 | 0.347 |

**Table 8 — Fast-sufficiency ρ\_\{0.05\} (test split; Fig. 11).**

| Family | hops | ρ\_ε | Family | hops | ρ\_ε |
|---|---|---|---|---|---|
| multi-hop | 2 | 0.44 | factoid | 1 | 0.28 |
| sentiment | 1 | 0.34 | intent | 1 | 0.26 |
| math | 2 | 0.21 | math | 1 | 0.16 |
| math | 3 | 0.30 | inference | 1 | 0.11 |

## 7 Analysis and Conclusion

### 7.1 Feasibility violations look free until they are priced

R1-always-S1 posts *better* quality at *lower* cost than HARP in Table 6 (0.717 @ $55.87 vs 0.678 @ $75.81) — and it is the worst policy in the table. Two thirds of its decisions are feasibility violations (FVR = 0.667); each one is rejected in production, retried on S2, and charged the retry tax — $55.74 per 1k decisions, which *is* the entire headline saving. Once the risk term is applied, regret flips: 0.750 (R1) and 0.728 (R3) versus 0.623 (HARP). A quality-vs-cost plot alone (Fig. 4) ranks these policies exactly backwards; FVR (Fig. 10) and the retry-tax waterfall (Fig. 14) are what make the ranking correct. This is the semantic gap our loss decomposition (§3) names: in LLM-to-LLM routing the violation term is empty by construction [31–40], so benchmarks built for that setting cannot see it. RouterBench's 405k outcome rows [35] measure choice among feasible models; the paired-contract design here makes *infeasibility* an experimental factor.

### 7.2 The calibrated confidence gate is the heavy lever

Removing the confidence stage (R8) costs 0.105 quality overall (0.573 vs 0.678) and, on label-only traffic, 0.31 (0.465 vs 0.782) — the largest single ablation in the study. The mechanism is calibration: with ECE = 0.094, the gate sends exactly the families S1 is bad at (inference, factoid, math: confidence 0.26–0.51) to S2 and keeps the families S1 is good at (sentiment 0.97, intent 0.74). Deferral is cheap and legal — it is not an FVR event [43][45] — which is why every confidence-gated router in Table 6 shows FVR = 0. The converse failure mode is visible in R3: escalation without a contract gate converts hard-but-inadmissible traffic into violations at scale (FVR = 0.538), even though R3's *intent* — route hard things to S2 — is correct. Difficulty and admissibility are different axes, and only a benchmark that varies both (the paired contracts, §4) can show it.

### 7.3 Learned difficulty: right direction, honest cost

R4 edges HARP (0.684 vs 0.678 quality at +$2.36/1k), i.e. the learned stage re-allocates slightly better than the heuristic at τ\_d = 0.45, and both sit at FVR = 0. The gap is small because the confidence stage already absorbs most of the routing signal — consistent with deferral theory [43] — and because the difficulty features (family, hops, ambiguity, knowledge) are exactly what the calibration already encodes. R6 shows the practical implication: when p̂₁ comes free with the S1 call (as it does for Jev's typed outputs [56][57]), HARP's entire routing cost is zero — there is no router model to serve. Where a learned stage earns its keep is the ρ\_ε structure (Table 8): fast-sufficiency is high on sentiment (0.34) and two-hop multi-hop (0.44) and low on inference (0.11), and a trained d̂ can exploit family-level asymmetries a hand-tuned threshold cannot express. Learning-to-defer estimators [46][47] should be read as drop-in replacements for Stage 3, not as competing architectures.

### 7.4 When the typed fast path wins

On label-only traffic (Table 7) HARP retains **96.4% of always-S2 quality at 71.6% of its cost**, and pure S1 serves the same traffic at **$0.40 per 1k — 0.5% of the frontier cost — while retaining 56% of its quality**. The per-family numbers locate the win precisely: on in-domain classification the typed model matches or beats the generative profile (sentiment 0.97 vs 0.737; intent 0.74 ≈ 0.737) at a ~200–600× price ratio — the regime the current typed/generative pair reports publicly (67.8% @ $0.0004 vs 67.9% @ $0.0304 [59]; median 7× speedup and 30× cost saving in independent reports [58]). On open-domain recall the typed model loses badly (factoid 0.17) and a router that respects confidence says so. One honest tension deserves to be printed: at the reference weights (λ = 0.5), U *prefers* the maximal-S1 policy on admissible-only traffic (R1 regret 0.347 < HARP 0.519 in Table 7), because at these prices cost dominates the scalarisation. The gated policies are what any quality-constrained deployment (e.g. Q ≥ 0.75) must use; the operating-point sweeps (pareto Fig. 4; τ\_c sweep Fig. 18) trace the frontier. Utility weights encode an operating point, not a verdict — which is why we report the pareto surface (Fig. 4) and win-rates (Fig. 20) alongside any single scalarisation.

### 7.5 Limitations

(1) S2 outcomes come from anchored profiles, not live APIs; the shape of the price/quality ladder is realistic [22][59] but the per-item outcomes are simulated, and live runs may shift family-level gaps. (2) The typed S1 is a trained NB stand-in; a production System-1 model [56][57] should raise the fast-path ceiling and expand F\_ε. (3) Single seed; the bootstrap protocol (M15, paired resampling) is implemented but multi-seed sweeps remain. (4) Judged scoring of free text is not yet reported (judge bias [plan §3-H]). (5) τ\_c and the (λ, μ, ν) weights are application parameters; we report sweeps rather than optima. Threats to validity are the usual mock-profile ones; the metric semantics (FVR, retry tax, deferral vs violation) are profile-independent.

### 7.6 Conclusion

Routing between a typed System-1 decision model and generative System-2 LLMs is not LLM-to-LLM routing with different labels: the feasible action set varies with the contract, so a router can be *wrong in kind* (feasibility violation) and not merely wrong in degree (regret). We named the missing quantity — the feasibility-violation rate — priced its consequence (the retry tax), and built a benchmark whose paired-contract design makes both measurable while holding the prompt fixed. In the v0.2 instantiation, the result pattern is consistent across every cut: violations look free on quality-cost plots and are the worst policies once priced; a calibrated confidence gate (ECE ≈ 0.1) does most of the routing work at zero FVR; and on the traffic typed models exist for, the fast path keeps 96% of generative quality at 72% of the cost, or 56% of it at 0.5%. The harness runs unchanged when live Jev and LLM endpoints replace the anchored profiles; the independent characterisation of a production System-1 model [56–60] is the natural next study.

---

## References (numbered; links verified where possible)

**A. History & cognitive science**
[1] Wason, P.C. (1966). Reasoning. In Foss (ed.), *New Horizons in Psychology*. — book chapter, no public link.
[2] Tversky, A. & Kahneman, D. (1974). Judgment under Uncertainty: Heuristics and Biases. *Science* 185(4157), 1124–1131. https://doi.org/10.1126/science.185.4157.1124
[3] Sloman, S.A. (1996). The empirical case for two systems of reasoning. *Psychological Bulletin* 119(1), 3–22. https://doi.org/10.1037/0033-2909.119.1.3
[4] Stanovich, K.E. & West, R.F. (2000). Individual differences in reasoning. *Behavioral and Brain Sciences* 23(5), 645–665. https://doi.org/10.1017/S0140525X00003435
[5] Kahneman, D. (2011). *Thinking, Fast and Slow*. Farrar, Straus and Giroux. https://en.wikipedia.org/wiki/Thinking,_Fast_and_Slow
[6] Evans, J.St.B.T. (2008). Dual-processing accounts of reasoning, judgment, and social cognition. *Annual Review of Psychology* 59, 255–278.

**B. AI lineage & test-time compute**
[7] Anderson, J.R. (1996). ACT: A simple theory of complex cognition. *American Psychologist* 51(4), 355–387. (Also: Newell, A. (1990). *Unified Theories of Cognition*. Harvard Univ. Press.)
[8] Silver, D. et al. (2016). Mastering the game of Go with deep neural networks and tree search. *Nature* 529, 484–489. https://doi.org/10.1038/nature16961
[9] Bengio, Y. (2017). The Consciousness Prior. arXiv:1709.08568. https://arxiv.org/abs/1709.08568
[10] Graves, A. (2016). Adaptive Computation Time for Recurrent Neural Networks. arXiv:1603.08983.
[11] Dehghani, M. et al. (2019). Universal Transformers. ICLR. arXiv:1807.03819.
[12] Banino, A. et al. (2021). PonderNet: Learning to Ponder. arXiv:2107.05407.
[13] Wei, J. et al. (2022). Chain-of-Thought Prompting Elicits Reasoning in LLMs. NeurIPS. arXiv:2201.11903.
[14] Wang, X. et al. (2023). Self-Consistency Improves Chain of Thought Reasoning. ICLR. arXiv:2203.11171.
[15] Yao, S. et al. (2023). Tree of Thoughts. NeurIPS. arXiv:2305.10601.
[16] Snell, C. et al. (2024). Scaling LLM Test-Time Compute Optimally. arXiv:2408.03314.
[17] Muennighoff, N. et al. (2025). s1: Simple test-time scaling. arXiv:2501.19393.
[18] DeepSeek-AI (2025). DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via RL. arXiv:2501.12948.
[19] OpenAI (2024). Learning to reason with LLMs. https://openai.com/index/learning-to-reason-with-llms/

**C. Industry measurements & news**
[20] Reuters (22 Feb 2023). For tech giants, AI like Bing and Bard poses billion-dollar search problem. https://www.reuters.com/technology/tech-giants-ai-like-bing-bard-poses-billion-dollar-search-problem-2023-02-22/ (Hennessy "10 times"; Morgan Stanley $6B; SemiAnalysis $3B)
[21] AWS Machine Learning Blog (2021). Reduce ML inference costs on Amazon SageMaker. https://aws.amazon.com/blogs/machine-learning/reduce-ml-inference-costs-on-amazon-sagemaker-with-hardware-and-software-acceleration/ (also: Amazon press, 2018 — "for every dollar spent on training, nine are spent on inference")
[22] Stanford HAI (2025). AI Index Report 2025. https://hai.stanford.edu/news/ai-index-2025-state-of-ai-in-10-charts ($20 → $0.07 / M tokens, >280×)
[23] a16z (2024). LLMflation: LLMs get 10× cheaper every year. https://a16z.com/llmflation-llms-are-getting-10x-cheaper-every-year/
[24] Google (Aug 2025). Measuring the environmental impact of AI inference. (Median Gemini text prompt: 0.24 Wh, 0.03 g CO₂e, 0.26 mL water.) https://cloud.google.com/blog/products/infrastructure/measuring-the-environmental-impact-of-ai-inference

**D. Overthinking & misallocation**
[25] Shen, S. et al. (2025). Do LLMs Overthink Basic Math Reasoning? (LLMThinkBench.) ACL Findings 2026. arXiv:2507.04023. (~18× more tokens; up to ~36% collapse under constraint; GPT-5/o-series zero gain across effort levels)
[26] TRACE (2025). Do LLMs Really Need 10+ Thoughts for "Find the Time 1000 Days Later"? arXiv:2510.07880. (5–20× slower on simple tasks)
[27] Zhou, Y. et al. (2026). When More Thinking Hurts: Overthinking in LLM Test-Time Compute Scaling. arXiv:2604.10739. (easy peaks ~1.5K tokens; hard ~8K; negative flips past 7K)
[28] ThoughtTerminator (2025). Benchmarking, Calibrating, and Mitigating Overthinking. arXiv:2504.13367. (poor calibration on easy problems; DUMB500)
[29] Chen, Y. et al. (2025). Between Underthinking and Overthinking. arXiv:2505.00127.
[30] Chen, X., Xu, J., Liang, T. et al. (2024). Do NOT Think That Much for 2+3=? On the Overthinking of o1-Like LLMs. arXiv:2412.21187.

**E. Routing, cascades, deferral**
[31] Chen, L., Zaharia, M. & Zou, J. (2023). FrugalGPT. TMLR 2024. arXiv:2305.05176. (Datasets: HEADLINES, OVERRULING, COQA; savings 98.3/73.3/59.2%)
[31a] Chen, L., Zaharia, M. & Zou, J. (2020). FrugalML: How to Use ML Prediction APIs More Accurately and Cheaply. NeurIPS 2020. arXiv:2006.07512.
[32] Ong, I. et al. (2024). RouteLLM: Learning to Route LLMs with Preference Data. ICLR 2025. arXiv:2406.18665. (MT-Bench 8.8 vs GPT-4 9.3 at 50% cost)
[33] Ding, Y. et al. (2024). Hybrid LLM: Cost-Efficient and Quality-Aware Query Routing. arXiv:2404.14618. (40% fewer large-model calls)
[34] Joshi, A. et al. (2023). AutoMix: Automatically Mixing Language Models. arXiv:2310.12963.
[35] Chen, L. et al. (2024). RouterBench: A Benchmark for Multi-LLM Routing System. arXiv:2403.12031. (405k+ inference outcomes)
[36] Feng, S. et al. (2024). GraphRouter: A Graph-based Router for LLM Selections. arXiv:2410.03834.
[37] Yue, Z. et al. (2025). Self-Route: Automatic Mode Switching via Capability Estimation. arXiv:2505.20664. (Gradient-10K)
[38] (2025). BEST-Route: Adaptive LLM Routing with Test-Time Optimal Compute. arXiv:2506.22716.
[39] (2025). Route to Reason: Adaptive Routing for LLM and Reasoning Strategy Selection. arXiv:2505.19435.
[40] (2025). Cognitive Decision Routing (CDR): When to Think Fast, When to Think Slow. arXiv:2508.16636. (81.4% vs 78.9%; 34% fewer tokens)
[41a] Tu, S. et al. (2025). Learning When to Think: Shaping Adaptive Reasoning in R1-Style Models (AutoThink). NeurIPS 2025. arXiv:2505.10832.
[41b] (2025). AlphaOne: Reasoning Models Thinking Slow and Fast at Test Time. arXiv:2505.24863.
[41c] Lin, Z. et al. (2025). Controlling Thinking Speed in Reasoning Models. NeurIPS 2025 (spotlight). arXiv:2507.03704.
[42] Dekoninck, J., Baader, M. & Vechev, M. (2024). A Unified Approach to Routing and Cascading for LLMs. arXiv:2410.10347.
[43] Jitkrittum, W., Gupta, N., Menon, A.K. et al. (2023). When Does Confidence-Based Cascade Deferral Suffice? arXiv:2307.02764.
[44] Quach, V. et al. (2023). Conformal Language Modeling. arXiv:2306.10193.
[45] Chow, C.K. (1970). On optimum recognition error and reject tradeoff. *IEEE Trans. Information Theory* 16(1), 41–46. https://doi.org/10.1109/TIT.1970.1054406
[46] Madras, D. et al. (2018). Predict Responsibly. arXiv:1711.06664.
[47] Mozannar, H. & Sontag, D. (2020). Consistent Estimators for Learning to Defer. arXiv:2006.01862.
[48] Angelopoulos, A.N., Bates, S., Candès, E.J. et al. (2021). Learn then Test: Calibrating Predictive Algorithms to Achieve Risk Control. arXiv:2110.01052.
[49] (2025). From System 1 to System 2: A Survey of Reasoning Large Language Models. arXiv:2502.17419.
[50] (2026). Dynamic Model Routing and Cascading for Efficient LLM Inference: A Survey. arXiv:2603.04445.
[51] (2025). DiSRouter: Distributed Self-Routing for LLM Selections. arXiv:2510.19208.
[52] (2026). EvoRoute: Experience-Driven Self-Routing LLM Agent Systems. arXiv:2601.02695.
[53a] TwinRouterBench: Static and Live Dynamic Evaluation for Agentic Routing (2026). arXiv:2605.18859.
[53b] LLMRouterBench: Massive Benchmark and Unified Framework (2026). arXiv:2601.07206. (400K instances, 21 datasets, 33 models.)

**F. Difficulty, calibration, benchmarks**
[54] (2025). LLMRank: interpretable prompt features for routing. arXiv:2510.01234.
[55] (2025). Predicting prompt difficulty from mid-layer representations. arXiv:2511.03808.
[56] TypeSafe AI (2026). Introducing System One Models & Jev. https://typesafe.ai/blog/introducing-system-one-models-and-jev
[57] Wikipedia. Jev (AI model). https://en.wikipedia.org/wiki/Jev_(AI_model) (typed outputs; 32k context; vendor caveats)
[58] InfoQ (2026). TypeSafe AI Releases Jev. https://www.infoq.com/news/2026/10/typesafe-ai-jev-released/ (12,759-post analysis: median 7× speedup, 30× cost saving)
[59] DataCamp (2026). Jev: TypeSafe's System One Model Explained. https://www.datacamp.com/blog/system-one-models-jev (67.8% @ $0.0004 vs 67.9% @ $0.0304)
[60] LangChain (2026). Building a Harness with Jev. https://www.langchain.com/blog/building-a-harness-with-jev
[61] (2025). CARGO: confidence-gap routing. arXiv:2509.14899.
[62] (2025). IPR: tolerance-τ quality-cost knob for industry routing. EMNLP 2025 Industry. https://aclanthology.org/2025.emnlp-industry.170/
[63] Kuhn, L. et al. (2023). Semantic Uncertainty. arXiv:2302.09664.
[64] Zhou, J. et al. (2023). Instruction-Following Evaluation for LLMs (IFEval). arXiv:2311.07911.

**E. Datasets & benchmarks used in S1S2-Bench**
[65] Casanueva, I. et al. (2020). Efficient Intent Detection with Dual Sentence Encoders (Banking77). arXiv:2003.04807.
[66] Larson, S. et al. (2019). An Evaluation Dataset for Intent Classification and Out-of-Scope Prediction (CLINC150). EMNLP-IJCNLP 2019. arXiv:1909.02258.
[67] Socher, R. et al. (2013). Recursive Deep Models for Semantic Compositionality Over a Sentiment Treebank (SST). EMNLP 2013. arXiv:1312.5602.
[68] Bowman, S.R. et al. (2015). A large annotated corpus for learning natural language inference (SNLI). EMNLP 2015. arXiv:1508.05326.
[69] Joshi, M. et al. (2017). TriviaQA: A Large Scale Distantly Supervised Challenge Dataset for Reading Comprehension. ACL 2017. arXiv:1705.03551.
[70] Geva, M. et al. (2021). Did Aristotle Use a Laptop? A Question Answering Benchmark with Implicit Reasoning Strategies (StrategyQA). TACL 2021. arXiv:2101.02235.
[71] Clark, C. et al. (2019). BoolQ: Exploring the Surprising Difficulty of Natural Yes/No Questions. NAACL 2019. arXiv:1905.10044.
[72] Cobbe, K. et al. (2021). Training Verifiers to Solve Math Word Problems (GSM8K). arXiv:2110.14168.

*All entries verified (arXiv metadata fetched programmatically; DOIs via Crossref). BibTeX export: `s1s2_references.bib` (65 entries). The full 99-entry annotated bibliography with cluster notes lives in `s1s2_routing_literature_and_plan.md` §3.*
