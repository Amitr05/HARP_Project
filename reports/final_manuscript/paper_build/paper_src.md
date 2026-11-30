# Typed Fast and Slow: Admissibility-Aware Routing between a System-1 Decision Model and System-2 Language Models

**Authors:** Amit Ravi Mishra, Abhishek Deshmukh
**Affiliation:** [Affiliations to be added]
**Corresponding author:** [Email to be added]

## Abstract

**Purpose.** Typed System-1 (S1) decision models return a choice, a score or an explicit null, whereas System-2 (S2) large language models (LLMs) generate free text at higher cost. We ask whether a router can send each prompt to S1, S2 or a hybrid, with output admissibility as a hard constraint.

**Methods.** We built S1S2-Bench v0.2: 1,135 public-dataset items in six families, each rendered under three output contracts (3,405 decision instances). Items were split into grouped development and 243-item held-out sets. The bag-of-words S1 stand-in was chosen on development data only. Because System-2 labels exist only on the 243 held-out items, tunable thresholds (R5, H3, H3d) used single-loop grouped 5-fold cross-validation across the held-out items (without an inner loop or third split), while always-S1, always-S2, and legacy HARP (H1) used fixed definitions. We evaluated routed accuracy, modeled S2 token cost, and offline contract violations using paired bootstrap intervals and exact McNemar tests.

**Results.** The S1 stand-in scored 0.453 on held-out items (aggregate expected calibration error 0.048). Always-S2 scored 0.844 (205/243, counting 12 HTTP 503 outages as wrong; 0.887 on the 231 responding items). HARP-v3 (H3) scored 0.848 (95% CI 0.802 to 0.893) at 88.1% S2 share (+0.4 pp vs always-S2, 95% CI −2.5 to +3.3, exact McNemar p = 1.000), and H3d scored 0.852 (88.5% S2 share, p = 0.774). Excluding the 12 HTTP 503 outages (n = 231), H3 (0.879) and H3d (0.883) trailed always-S2 (0.887), showing that all net full-set accuracy gains over always-S2 came from avoiding 3 intent HTTP 503 failures. The oracle (0.942) is unattainable. The 80% target is met, but always-S2 already meets it. Offline, admissibility gating reduced contract violations from 66.7% (always-S1) and 4.7%–12.9% (confidence-only routing) to zero. A question-blind rule scores 96% on math against 25% chance, so math does not measure reasoning.

**Conclusion.** On this proof-of-concept benchmark, admissibility-aware routing did not establish a statistically significant accuracy gain over always-S2 (paired CIs cross zero and net gains disappear without HTTP 503 outages). Under the zero-API-fee local bag-of-words S1 stand-in assumption and counterfactual S2 list-price estimates, HARP lowered S2 calls by 12% and modeled S2 token spend by ~16%, whereas no cost or accuracy benefit is established under paid S1 inference, billed API tiers, or Jev (which was not evaluated), calling for replication on independent, human-written prompts with a separate validation split.

**Keywords:** LLM routing; System-1/System-2 routing; typed decision models; admissibility constraints; calibration; benchmark provenance

## 1 Introduction

**For many applications, inference is a large and recurring cost, paid query by query.** Executives and analysts now describe the cost of deploying large language models as an infrastructure-scale problem {@reuters}. In February 2023 Alphabet's chairman, John Hennessy, told Reuters that an exchange with a large language model likely costs ten times more than a standard keyword search, and analysts projected a $6 billion rise in Google's expenses by 2024 if chatbot-style answers with 50-word responses handled half of its queries {@reuters}. These are an executive's estimate and analysts' projections, not measured costs. AWS states, in a 2021 vendor blog post, that for production machine-learning applications inference accounts for up to 90 percent of total compute costs {@aws}. That claim concerns machine-learning workloads in general, not large language models specifically. The unit price of a given capability is falling quickly: Stanford's AI Index 2025 reports that the cost of querying a model at GPT-3.5 level on MMLU fell from $20 to $0.07 per million tokens between November 2022 and October 2024, a reduction of more than 280 times {@hai}. Per-prompt resource use has also been estimated by a provider. Under its full-stack methodology, Google reports that the median Gemini Apps text prompt uses 0.24 Wh of energy, emits 0.03 gCO2e and consumes 0.26 mL of water {@google}. These are company estimates, not independently audited measurements. They describe consumer Gemini app prompts rather than the model used in this study, and the same post reports lower figures under a narrower methodology (0.10 Wh, 0.02 gCO2e and 0.12 mL). A falling unit price lowers the cost of each request; the total bill also depends on how many requests are made. The economics of AI are therefore settled one request at a time, by asking what each request is worth and what it costs.

**A large share of that spend buys capability the query does not need.** When 53 language models were evaluated on basic arithmetic, many produced unnecessarily verbose responses, and the study formalises the trade-off between accuracy and verbosity {@srivastava}. Long-thinking models are reported to be five to twenty times slower on simple tasks without substantial accuracy gains {@trace2025}. The useful amount of reasoning varies with problem difficulty, so a uniform budget is suboptimal {@zhou2026}. Models tend to overthink simple problems {@chen2024} and underthink hard ones {@su2025}, and extra deliberation can flip correct answers to incorrect ones {@zhou2026}. Automatic routing can recover part of this waste: FrugalGPT reports up to 98 percent cost reduction at matched accuracy {@chen2023frugal}, RouteLLM reports cost reductions of over two times in certain cases {@ong2024}, and Hybrid LLM reports up to 40 percent fewer calls to the large model with no drop in response quality {@ding2024}. None of these studies measures the cost of the manual decision that a person or a fixed rule makes when deciding which system should answer. The gap between uniform allocation and automatic routing is where that cost lies.

**The vocabulary comes from cognitive science.** Two modes of thought have been studied for half a century. The heuristics-and-biases programme of Tversky and Kahneman documented systematic and predictable errors in intuitive judgement {@tversky}. Sloman set out the empirical case for two systems of reasoning {@sloman}; Stanovich and West reviewed individual differences in reasoning {@stanovich}; and Kahneman's book presents the two-system framing for a general readership {@kahneman}. System 1 operates automatically and in parallel and is the default; System 2 allocates effort to multi-step deduction and verification and is used sparingly {@kahneman+evans2008}. We read the two systems as differing less in what they can eventually achieve than in what they cost: fast processes are cheap but bias-prone, and slow processes are accurate but scarce. This is the framing used here, not a result reported by the cited studies.

**AI inherited the distinction and then bought System 2 with tokens.** Early cognitive architectures distinguished procedural (production-rule) from declarative knowledge {@anderson}. AlphaGo combined policy and value networks with Monte Carlo tree search {@silver}, and Bengio proposed a consciousness prior built on low-dimensional, attention-selected conscious states {@bengio}. The adaptive-computation line made the amount of computation depend on the input inside a single model: Adaptive Computation Time {@graves}, Universal Transformers {@dehghani} and PonderNet {@banino}. Large language models then made the slow system a purchasable commodity. Chain-of-thought prompting {@wei}, self-consistency {@wang} and tree search {@yao} buy accuracy with tokens, test-time compute scaling {@snell} formalises the purchase, and reasoning models trained with long chains {@muennighoff2025+deepseek2025} industrialise it. A survey describes overthinking, in which reasoning models spend long chains on simple questions without improving the answer {@li2025survey}.

**The routing literature exists to intervene, but it assumes a homogeneous output space.** Cascades call a cheap model first and escalate on low confidence {@chen2023frugal}. Learned routers choose between a strong and a weak model using preference data {@ong2024}, and hybrid routers trade quality against cost with a tunable knob {@ding2024+feng2025ipr}. Self-verification and meta-verifiers decide when to escalate {@aggarwal2023}. Benchmarks such as RouterBench record more than 405,000 inference outcomes for routing comparisons {@hu2024}, and newer benchmarks extend coverage {@li2026llmrouterbench+yang2026twin}. Theory supports threshold deferral when confidence is calibrated {@jitkrittum2023+chow1970}, learning-to-defer methods have consistency results {@mozannar2020}, and risk-controlling thresholds give finite-sample guarantees {@angelopoulos2021}. In all of these settings, the candidate set for every input is the same family of generative models, so a router can be wrong only in degree: it can pay too much or lose too much quality, but it cannot choose an option that cannot produce the required output.

**Typed decision models change that assumption.** A typed System-1 model returns values drawn from a schema that the application defines in advance, with calibrated probabilities, and it does not generate strings {@typesafe}. The vendor of one such model reports end-to-end response times of 70 to 500 ms and an input price of $0.042 per million tokens, with output tokens free {@typesafe}. These are vendor figures; no independent benchmark-level result for that model had been published when this study was designed. The consequence for routing is structural. For a request whose required output is free text, the typed model is not a cheaper option but an infeasible one. A router that sends such a request to the typed model commits a feasibility violation. Prior routing work does not measure this event because, when every candidate is generative, the feasible set is the whole pool for every input.

**Research question and objectives.** Our research question is: *under what task conditions can adaptive System-1/System-2 routing reduce inference overhead without significantly degrading task performance?* We take "significantly degrading" to mean a loss in quality above a pre-set tolerance ε relative to the S2-only policy (Section 3). The question has six objectives, mapped to the sections of this paper in Table 1.

**Table 1. Objectives and where each is addressed.**

| # | Objective | Where addressed |
|---|---|---|
| O1 | Characterise prompts by complexity, ambiguity, task type and reasoning need | Section 3, Section 4.1 |
| O2 | Design an adaptive routing rule | Section 4 |
| O3 | Integrate a typed S1 model and an LLM in one framework | Section 4.3, Section 7.5 |
| O4 | Build a controlled benchmark of decision and reasoning tasks | Section 5 |
| O5 | Evaluate S1-only, S2-only, and adaptive routing on routed accuracy, S2 share, latency, modeled S2 token cost, offline contract violations, and API reliability | Section 6, Section 7 |
| O6 | Analyse failure cases | Section 8 |

**Contributions.** (i) A lexicographic routing rule, HARP, that separates admissibility from difficulty and confidence, which cannot produce a feasibility violation when the contract gate is applied (Section 4). (ii) An offline count of feasibility violations under each routing rule, which earlier routing evaluations did not report (Section 7.7). (iii) A hybrid rule in which S1 decides a label and S2 writes its explanation with that label fixed (Section 4.3). (iv) S1S2-Bench v0.2, with paired output contracts that vary admissibility while holding the prompt fixed (Section 5). (v) A leak-free evaluation of the routing rules: a grouped dev/held-out protocol, per-family System-1 selection by cross-validation, single-loop fold-wise grouped 5-fold cross-validation threshold selection across held-out items, and paired bootstrap intervals plus exact McNemar tests against always-S2, on 243 held-out items with real cheap-model answers (Sections 6 to 8). The paper does not claim a measured quality retention or cost reduction for Jev; no Jev measurement exists, and the typed model in the experiments is a trained bag-of-words stand-in.

**Paper organisation.** Section 2 reviews related work. Section 3 gives the formulation, and Section 4 gives the HARP architecture and routing rules. Section 5 describes the benchmark and its provenance, and Section 6 the experimental methodology. Section 7 reports the experimental results, including the leak-free routing comparison and the earlier results it supersedes. Section 8 gives the statistical and error analysis, Section 9 discusses the findings, Section 10 states limitations, and Section 11 concludes.

## 2 Related Work

### 2.1 Dual-process accounts and their use in AI

Dual-process theory has a long empirical record in reasoning and judgement {@evans2008}. The heuristics-and-biases results {@tversky} and the empirical synthesis of Sloman {@sloman} describe systematic errors of intuitive judgement and associative versus rule-based reasoning. Stanovich and West {@stanovich} reviewed individual differences in reasoning. A survey of reasoning language models maps current systems onto the same axis {@li2025survey}, and the present work follows that mapping, but with a different claim: the two systems do not differ only in depth. They differ in the set of outputs they can produce.

### 2.2 Adaptive computation and overthinking

Adaptive computation places the choice of compute inside a model. Adaptive Computation Time {@graves}, Universal Transformers {@dehghani} and PonderNet {@banino} let the number of steps depend on the input. Recent reasoning-model studies document the cost of ignoring difficulty: verbose answers to basic math {@srivastava}, latency on easy tasks {@trace2025}, diminishing returns from extra reasoning with an optimal length that varies with difficulty {@zhou2026}, and a failure to match response length to difficulty {@su2025}. Mode-switching methods choose between a short and a long chain {@he2025selfroute}, or decide whether to think fast or slow {@du2025cdr}; {@tu2025autothink+zhang2025alphaone+lin2025speed} control reasoning length or speed directly. These methods change the reasoning budget of one model. Our setting chooses between two systems whose output spaces differ.

### 2.3 LLM routing and cascades

Routing selects a model per query. FrugalGPT learns a scorer for a chain of models and stops when the answer is accepted {@chen2023frugal}; the earlier FrugalML studied the same economics for prediction APIs {@chen2020frugalml}. RouteLLM learns a router from preference data and sets a threshold on the strong-model probability {@ong2024}. Hybrid LLM routes between an edge and a cloud model using predicted quality {@ding2024}, and BEST-Route jointly chooses a model and a sampling budget {@ding2025bestroute}. AutoMix uses few-shot self-verification and a meta-verifier to decide when to escalate {@aggarwal2023}. Route-to-Reason chooses both a model and a reasoning strategy {@pan2025r2r}, and graph-based routers generalise across unseen models {@feng2024}. Industrial work adds explicit quality tolerances {@feng2025ipr} and confidence-aware routing {@barrak2025cargo}. Surveys summarise the area {@moslem2026}, and self-routing agent systems extend it to multi-step tasks {@zheng2025disrouter+zhang2026evoroute}. Table 2 compares these systems on the properties that matter for typed S1 routing.

**Table 2. Comparison of routing systems on the properties that matter for typed System-1 routing.**

| Work (year, venue) | Decision problem | Benchmarks | Router signal | Models share one output space? | Feasibility violation measured? |
|---|---|---|---|---|---|
| FrugalGPT {@chen2023frugal} (2023, TMLR 2024) | LLM cascade | HEADLINES, OVERRULING, COQA | learned scorer over an LLM chain | Yes | No |
| RouteLLM {@ong2024} (2024, ICLR 2025) | strong/weak LLM pair | Chatbot Arena preferences; MT-Bench, MMLU | preference-trained router | Yes | No |
| Hybrid LLM {@ding2024} (2024, ICLR 2024) | edge vs cloud LLM | multi-task NLP mix | predicted quality gap | Yes | No |
| AutoMix {@aggarwal2023} (2023, NeurIPS 2024) | small-to-large cascade | multi-dataset LM mix | few-shot self-verification, POMDP | Yes | No |
| RouterBench {@hu2024} (2024) | evaluation harness | 405k+ outcomes | — (benchmark) | Yes | No |
| GraphRouter {@feng2024} (2024, ICLR 2025) | inductive LLM selection | task-query-model graph | GNN over graph | Yes | No |
| Self-Route {@he2025selfroute} (2025) | short vs long reasoning mode | reasoning benchmarks | capability estimate from hidden states | Yes (one model) | No |
| BEST-Route {@ding2025bestroute} (2025) | model and sampling budget | QA and reasoning | difficulty and quality threshold | Yes | No |
| Route-to-Reason {@pan2025r2r} (2025, WWW 2026) | model and reasoning strategy | reasoning under budget | compressed embeddings | Yes | No |
| Cognitive Decision Routing {@du2025cdr} (2025) | fast vs slow thinking | multi-dimensional complexity | metacognitive complexity layer | Yes | No |
| IPR {@feng2025ipr} (2025, EMNLP Industry) | quality-constrained model choice | 1.5M annotated prompts, 11 LLMs | quality estimators, tolerance τ | Yes | No |
| CARGO {@barrak2025cargo} (2025) | confidence-aware routing | — | confidence gap | Yes | No |
| **This work** | typed S1 vs generative S2, with hybrid | S1S2-Bench v0.2 (paired contracts) | admissibility, then difficulty, then confidence | **No** | **Yes: defined, priced and instrumented** |

Note. "Feasibility violation measured?" asks whether the cited work counts outputs that fall outside the declared output contract of the decision, for example a free-text answer where only a label is admissible. "No" means that no such count appears in the accessible text of the work (checked by keyword search for feasib, violation, admissib and invalid output). It does not claim that the method cannot produce such outputs. The "feasible set" in IPR refers to its quality tolerance, not to output admissibility.

*Table 2 lists each system's own reported setting. Dashes mark papers without a single headline benchmark.*

### 2.4 Deferral, calibration and risk control

Deferral rules send a query to a stronger system when confidence is low. Chow's reject rule gives the optimal error and reject trade-off {@chow1970}, and cascade-deferral analysis asks when such a rule suffices {@jitkrittum2023}. Conformal language modelling gives sets with a coverage guarantee {@quach2023}, and learn-then-test calibrates thresholds to control risk {@angelopoulos2021}. Learning to defer treats the choice of expert as part of the learning problem {@madras2018+mozannar2020}. Semantic uncertainty estimates uncertainty over meanings rather than strings {@kuhn2023}. Unified views place routing and cascading under one policy class {@dekoninck2024}. Each of the works above supplies the confidence stage of our rule; none addresses admissibility.

### 2.5 Difficulty estimation

Routers estimate query difficulty from prompt features and internal representations. Recent work predicts difficulty from intermediate model representations for reasoning efficiency {@zhao2025difficulty} and studies interpretable features for routing {@agrawal2025llmrank}. Our difficulty stage uses a fixed, interpretable function of four content parameters (hops, ambiguity, knowledge demand and prompt length), so that the measured effect of each parameter can be read directly.

### 2.6 Benchmarks

Decision-shaped benchmarks supply most of our items. CLINC150 adds out-of-scope queries to intent classification {@larson2019}; Banking77 supplies a fine-grained banking intent task {@casanueva2020}; SST gives sentiment labels {@socher2013}; SNLI gives entailment labels {@bowman2015}. Reasoning items come from TriviaQA {@joshi2017}, StrategyQA {@geva2021}, BoolQ {@clark2019} and GSM8K {@cobbe2021}. Instruction-following evaluations test output format {@zhou2023ifeval}. Routing benchmarks {@hu2024+li2026llmrouterbench} evaluate routers that choose among generative models. S1S2-Bench differs in holding the prompt fixed while varying the output contract, so that admissibility and difficulty can be separated.

### 2.7 Typed System-1 models

Typed decision models are new, and their documentation is mostly vendor material. TypeSafe describes its first System One model, Jev, as producing structured values with calibrated probabilities, and it states that the model does not generate free text {@typesafe}. A secondary article repeats TypeSafe's four-workflow benchmark figures: 67.8 percent accuracy and about $0.0004 per case for Jev, against 67.9 percent for GPT-5.6 Terra and $0.0304 to $0.1761 per case for three LLM comparators {@datacamp}. These are vendor-run benchmark figures reported secondhand; we did not verify them. We found no independent, peer-reviewed benchmark-level evaluation of a production typed model, and this paper does not supply one.

## 3 Problem Formulation

**Instances and mechanisms.** A task instance is z = (x, κ, y*): a prompt x, an output contract κ and a gold answer y*. The contract specifies the required output type, the answer space Y_κ (its cardinality and whether it can be enumerated at call time) and coverage requirements, such as whether an out-of-scope option must exist. S1 is a typed decision model, S1: X → K, with K = {Choice, Score, Null}; it returns a value and a confidence p̂₁ and cannot emit free text. S2 is a generative language model, S2: X → Y*.

**Admissibility.** S1 can serve z if and only if

> A(z, κ) = 1[κ ⊆ K] · 1[Y_κ enumerable at call time] · 1[coverage satisfied] · 1[|x| ≤ W_S1]. {eq}

Admissibility is a hard constraint. No utility setting makes an output that S1 cannot express the best action. This is the structural difference from LLM-to-LLM routing, where A(z) is the whole model pool for every input.

**Utility.** For a mechanism m on item z, with quality Q ∈ [0, 1], cost C, latency L and risk R,

> U(m, z) = Q(m, z) − λ C(m, z) − μ L(m, z) − ν R(m, z). {eq}

The feasible set is A(z) = {S2} ∪ {S1 if A(z, κ) = 1}. The oracle is o(z) = argmax over m in A(z) of U(m, z), with ties broken toward the cheaper mechanism.

**Loss decomposition.** For any router r: (x, κ) → {S1, S2, H}, the utility loss splits into two terms:

> L(r) = L_cat · P[r(z) ∉ A(z)] + E[ U(o(z), z) − U(r(z), z) | r(z) ∈ A(z) ]. {eq}

Here L_cat is the utility penalty for a violation. The first term is a feasibility violation. The second is ordinary regret. Earlier routing work has no first term, because its feasible set is constant.

**Feasibility-violation rate and retry tax.** We define the feasibility-violation rate of a router as

> FVR(r) = P[ r(z) ∉ A(z) ]. {eq}

Production systems commonly retry a rejected request on the generative model, so the cost of a violation is

> RT(r) = FVR(r) · ( C(S2) + μ L(S2) ). {eq}

We call RT(r) the retry tax. It is the amount that a quality-versus-cost plot omits when a router's violations are treated as free. The retry tax is defined here as conceptual formulation notation and was not empirically measured in this study because S2 retry runs were not executed (Section 7; Section 7.7 instead computes counterfactual offline violation rates).

**Degradation tolerance.** Let Q(S2) be the quality of the S2-only policy on the same items. A router causes significant degradation when Q(S2) − Q(r) > ε. The paper fixes ε = 0.05 for the fast-sufficiency analysis, and reports the tolerance as a parameter, not as a verdict.

**Routing accuracy.** Routing accuracy is the fraction of items for which a router's route equals the reference route assigned by the labelling specification:

> RA(r) = (1/n) Σ 1[ r(z_i) = ρ(z_i) ], {eq}

where ρ(z) is the reference route. Routing accuracy can rise while the S1 labels accepted by the router become less accurate, so in general formulations it should always be paired with accepted-error counts.

**Fast sufficiency.** The fast-sufficiency set is F_ε = { z : Q(S1, z) ≥ Q(S2, z) − ε }, the items that S1 can serve at a tolerance ε. For a benchmark cell c, the routeability is ρ_ε(c) = E[ 1(z ∈ F_ε) | z ∈ c ]. Together with expected utility U(m, z) (Eq. 2), retry tax RT(r), and routing accuracy RA(r), these quantities form the conceptual decision formulation only; none of U(m, z), RT(r), RA(r), or ρ_ε(c) is computed as an empirical outcome in the clean v3 evaluation of Sections 7–8 (which evaluates routed task accuracy, S2 share, held-out calibration in Section 7.3, and offline feasibility violations in Section 7.7).

## 4 HARP Architecture and Routing Rules

### 4.1 Difficulty

The difficulty estimate is a fixed function of content parameters:

> d̂(z) = min( 1, 0.18·hops + 0.20·1[ambiguity = high] + 0.15·1[knowledge = external] + 0.10·1[prompt tokens > 200] ). {eq}

The difficulty threshold is τ_d = 0.45. The prompt-length term is implemented in the benchmark and routing pipeline via the four-character token approximation ⌊chars / 4⌋ > 200 (while validation cross-checks also confirm whitespace word count > 200): neither threshold triggers anywhere on this benchmark, as the longest held-out prompt is 494 characters (⌊chars / 4⌋ = 123, 95 words; maximum 578 characters across all 1,135 items). An earlier version of the offline evaluation script omitted this term; it was restored, and the routing evaluation was re-run with identical accuracies, routes and costs. The weights were set by hand and are not fitted to data. They are an interpretable starting point for the characterisation in objective O1, and a learned variant is part of the planned evaluation.

### 4.2 HARP

HARP routes in three stages. Its stages are evaluated in order, and the first failing stage decides the route:

> route(z, κ) = HYBRID if A(z, κ) = 0 ∧ D(κ) = 1 ∧ p̂₁(z) ≥ τ_c; S2_hybrid if A(z, κ) = 0 ∧ D(κ) = 1 ∧ p̂₁(z) < τ_c; S2_direct if A(z, κ) = 0 ∧ D(κ) = 0; S1 if A(z, κ) = 1 ∧ d̂(z) ≤ τ_d ∧ p̂₁(z) ≥ τ_c; S2 if A(z, κ) = 1 ∧ [d̂(z) > τ_d ∨ (d̂(z) ≤ τ_d ∧ p̂₁(z) < τ_c)]. {eq}

Stage 1 is the admissibility gate. It is evaluated from the declared contract, so it is exact and costs nothing. Here D(κ) ∈ {0, 1} indicates whether κ is decomposable (Section 4.3). If Stage 1 fails (A(z, κ) = 0) and κ is monolithic (D(κ) = 0), the item goes directly to monolithic S2 (S2_direct); if κ is decomposable (D(κ) = 1), gated hybrid composition runs S1 first on the typed component, returning HYBRID when p̂₁(z) ≥ τ_c and escalating to S2 (S2_hybrid) when p̂₁(z) < τ_c. By construction the admissibility gate produces no feasibility violation, so FVR = 0 for any router that applies it. For admissible requests (A(z, κ) = 1), Stage 2 is the difficulty gate of Section 4.1 (d̂(z) > τ_d defers directly to S2), and Stage 3 is the confidence gate: S1 runs first, S1 is selected when p̂₁(z) ≥ τ_c, and the item defers to S2 when p̂₁(z) < τ_c. A deferral is a legitimate cascade step, not a violation; conceptually both attempts incur cost, while in the clean v3 evaluation logs the local bag-of-words S1 carries $0 per-call API fee and Stage-3 deferral latency records S2 wall-clock time only (omitting ~0.4–1.5 ms of local S1 compute). Here τ_c denotes the applicable confidence threshold: baseline/legacy defaults are τ_d = 0.45 and τ_c = 0.65, whereas HARP-v3 instantiates τ_c per task family via fold-wise grouped 5-fold cross-validation thresholds τ_c,f across held-out folds (Section 6).

![Decision flow of HARP (Section 4). Stages are evaluated in order, and the first failing stage decides the route; Stage 3 defers report S1 = $0 API cost and S2 charges in the clean v3 logs. This is a schematic of the rule and reports no benchmark data.](figures_phase4a/fig01_phase4a.png)

Figure 1 summarises the flow.

### 4.3 Hybrid composition

A contract is decomposable when it can be split into a typed decision component and a generation component. We consider three compositions. In H1, S1 extracts typed labels that S2 then uses. In H2, S2 reasons in text and S1 emits the typed verdict. In H3, which is the one implemented, S1 decides the label and S2 writes the explanation with the label fixed. In the gated implementation, S1 decides first; if its confidence is below τ_c, the item escalates to S2 and is not hybrid. Accepted S1 labels are not revised by S2, so an S1 error stays an error in the hybrid output. A typed interface makes the seam between the two systems observable, which is the basis for the seam-error class in Section 8.

### 4.4 Application-level routing

The interactive routing application implements the same staged logic on free-form prompts. It splits a prompt into parts on line breaks and list items, classifies each part as generation, judgement, multi-step, vague, closed decision, closed without options or open, and routes each part. Closed decisions with answer choices in a supported domain go to S1; the others go to S2. The overall route is S1, S2, HYBRID, or HYBRID (split) when parts go to both systems. The application does not call a model unless one is connected, and it counts calls against a per-session limit.

## 5 S1S2-Bench and Prompt Provenance

**Design.** Each item is rendered under three output contracts: label-only (typed and admissible), label-plus-rationale (decomposable), and free-form (inadmissible). The prompt x and the gold answer y* are held fixed across contracts. Hop depth (one to four or more), ambiguity (low or high) and knowledge demand vary within every contract. The paired design separates admissibility from difficulty, and it means that a learned router cannot infer the format from the item alone, because the same item appears under all three contracts.

**Composition.** The v0.2 release contains 1,135 unique items (892 train, 243 test, assigned by a hash of the item identifier). Each item appears under three contracts, giving 3,405 decisions. Table 3 lists the families.

**Table 3. S1S2-Bench v0.2 composition (unique items per family).**

| Family | Items | Source | Role |
|---|---|---|---|
| Intent (incl. out-of-scope) | 155 | Banking77 {@casanueva2020}, CLINC150 {@larson2019} | admissible-easy; coverage (out-of-scope) |
| Sentiment | 150 | SST {@socher2013} | admissible-easy |
| Natural-language inference | 200 | SNLI {@bowman2015} | admissible-medium |
| Factoid | 200 | TriviaQA {@joshi2017} | recall converted to multiple choice |
| Multi-hop | 250 | StrategyQA {@geva2021}, BoolQ {@clark2019} | hard but admissible |
| Math | 180 | GSM8K {@cobbe2021} | elicitation axis |

**Scoring.** Labels are scored by exact match, and free-form answers by token-level F1. Judged scores are not used in this version because judge bias has not been measured. Oracle and repeat runs are planned at three to five temperature-controlled runs per mechanism and item, with ties broken toward the cheaper mechanism.

**Licences and provenance.** Items are taken from public datasets, and each source's licence is recorded in the release. No item was written by the authors for the benchmark. A separate set of routing-check prompts was drafted by an AI assistant, not by a human author or annotator. It is not part of the benchmark, it was used only for offline routing checks, and no result reported in this paper uses it.

### 5.1 Benchmark Provenance and Generator Bias

Every item carries a provenance record in the release documentation and provenance audit. No item in v0.2 was written by a human for this study, and none was generated by an AI model. The benchmark therefore cannot yet answer whether AI-generated prompts are easier than human-written ones, so that question is open and is not tested here.

Of the 1,135 items, 755 (66.5%) are category A (original public text, with at most a programmatic template): intent from Banking77 and CLINC150, sentiment from SST-2, NLI from SNLI, and yes/no multi-hop from StrategyQA and BoolQ. The other 380 (33.5%) are category D: TriviaQA and GSM8K items converted to four-option multiple choice by a program. TriviaQA distractors are answers to other questions. GSM8K distractors are arithmetic perturbations of the gold answer. No item is marked as human-reviewed, and no gold label was re-annotated. Gold labels are the source datasets' labels.

The audit found three benchmark-quality problems that bear directly on the results.

First, the GSM8K distractors are guessable. A rule that chooses the option most related to the others (equal to ±1, ±2, ×2, ÷2 or +10 of another option) is correct on 173 of 180 items (0.961), against a chance rate of 0.25. The math family therefore cannot support a claim about reasoning. Its accuracies are reported but should be read as an upper bound on reasoning ability.

Second, the difficulty metadata is not a reasoning measure for math. The `hops` value for math items counts digit characters in the question, which gives 102 items with one hop, 36 with two and 42 with three. Multi-hop items are all set to two hops, and the other families are set to one. The composite difficulty score is therefore close to a family label, so a difficulty gate acts largely as a family gate.

Third, the NLI items repeat premises: 116 of 200 items share their premise with another item. Duplicate prompts are absent (no exact duplicates), but near-duplicate structure is common. The grouped protocol in Section 6 keeps premise groups together for this reason.

Source effects are visible in the held-out accuracies presented in Section 7.7 (Fig. 5). Some source groups contain very few items (for example, 12 CLINC150 and 19 Banking77 items among the 31 intent items), so their intervals are wide and they are not used for claims about individual datasets. The provenance categories A and D are also confounded with family: every category-D item is a factoid or math item. Accuracy by category therefore cannot be separated from accuracy by family in this benchmark.

A supplementary evaluation set with human-written or independently authored prompts, and two annotators with adjudication, is the proper test of generator bias. It has not been built. The benchmark, its sources, and its annotation status are therefore limitations, not findings.

## 6 Experimental Methodology

**Leakage found and removed.** The earlier stand-in was trained on the benchmark's training split together with a downloaded training pool. An audit found that 51 held-out prompts also appear, after normalisation, in that pool, and that SNLI premises repeat across items. The earlier held-out numbers were therefore inflated and are not used as evidence, as documented in the leakage audit.

**Grouped split.** The 243 test-split items are the held-out set E. They are the only items for which real cheap-model answers exist (the live pilot), so they are used for all final numbers. The development set T contains the training-split items and pool rows whose groups do not touch E. Removal dropped 37 training-split items and 184 pool rows, leaving 3,119 dev rows (intent 1,705; sentiment 336; NLI 587; multi-hop 187; factoid 160; math 144). A group is a normalised prompt, or for NLI the normalised premise, so all hypotheses of one premise stay on one side.

**Selection on dev only.** System-1 candidates were compared per family by grouped five-fold cross-validation on T. Each family has six candidates (the six-model selection grid): NB-count, a multinomial naive Bayes model on word unigram and character 3–5 gram counts (α = 0.5); logistic regression on word 1–2 and character 2–5 gram TF-IDF features with C = 3, C = 30, or C = 3 with balanced class weights; and linear SVMs on the same TF-IDF features with C = 0.3, or C = 1 with balanced class weights. The criterion is out-of-fold macro-F1, with accuracy as tie-break. A wider set of word-only and character-only baselines was evaluated separately (Baseline check below) and did not enter the selection. Each family's confidence is mapped to P(correct) by a Platt calibrator fitted on out-of-fold dev predictions. Held-out items never enter selection or calibration.

**Routing thresholds by single-loop grouped 5-fold cross-validation on E.** S2 correctness exists only on the 243 held-out items E (not on the 3,119 development rows T). Accordingly, tunable confidence thresholds for R5 (global τ), H3 (per-family τ_f), and H3d are selected via single-loop five-fold grouped cross-validation (GroupKFold, 5 folds across 241 prompt/premise groups) inside E, without an inner CV loop or an untouched third holdout split. For each fold (n = 48–49 test items), thresholds are chosen on the other four training folds (n = 194–195; grid spanning {0.0, 0.50, 0.53, ..., 0.95, 1.01}, maximising routed correct count with ties broken toward fewer S2 calls) and then applied to that fold's test items, pooling all 243 out-of-fold predictions. No item's own outcome selects the threshold applied to that item. Note two procedural consequences revealed by code audit: first, while R5 selects τ = 0.70 across all five folds, per-family training slices in H3 have only 25–50 items per fold and exhibit fold-to-fold threshold variance across NLI, multi-hop, and intent; second, the H3d evaluation optimizes τ_f using the unconstrained per-family selector (identical to H3) before applying d̂(z) ≤ 0.45 at fold test prediction, rather than conditioning threshold search on d̂(z) ≤ 0.45. Thus R5, H3, and H3d measure pooled fold-wise CV procedure performance on E rather than frozen-threshold tests on a separate holdout set, whereas R0, R1, and H1 (τ_d = 0.45, τ_c = 0.65) require no S2 threshold fitting on E.

**Contract scope.** Real S2 answers exist only for the label-only contract. Routing accuracy is therefore reported for label-only traffic. Feasibility violations on the other two contracts are measured separately from contract types and need no S2 answers.

**Baseline check (dev only).** To check the selection against simple baselines, we re-ran the four multiclass families on the same grouped folds with majority-class, multinomial NB, logistic regression and linear SVM on word-only, character-only and word+character features (recorded in the development baseline verification). The selected models were not changed. Intent: majority 0.042, NB word counts 0.777, linear SVM word+character 0.912 (selected; the highest-scoring model in the table). Sentiment: majority 0.527, selected NB-count 0.664 accuracy (macro-F1 0.659), NB word counts 0.679 (0.675), logistic regression word 0.667 (0.658). NB word counts is outside the selection grid and scores higher than the selected model on dev. The difference is 0.016 macro-F1 (paired bootstrap 95% interval −0.028 to +0.060 over 336 rows; exact McNemar p = 0.59 in the paired development check), so it is within noise. We keep NB-count as the selected model. The selection rule was applied as specified, and the held-out results (Section 7) were already computed with NB-count, so switching would require a new held-out evaluation. NLI: majority 0.325, selected logistic regression word+character 0.475 (the highest-scoring model in the table). Multi-hop: majority 0.412, selected logistic regression word+character 0.561 (the highest-scoring model in the table). The two MCQ families were not part of this check.

**Metrics.** Routed accuracy is the fraction of the 243 items whose routed system answers correctly; an S2 failure counts as wrong. Escalation (S2 share) is the fraction of items routed to S2. A missed escalation is an item routed to S1 that S1 gets wrong. An unnecessary escalation is an item routed to S2 that S1 gets right. Intervals are 95% percentile bootstraps over items (2,000 resamples for policy accuracy; 5,000 for paired differences against always-S2), with seed 0. Bootstrap endpoints are the sorted resample statistics at indices ⌊0.025B⌋ and ⌊0.975B⌋. Latency percentiles are the value at sorted index ⌊q(n−1)⌋. These conventions are used in Tables 5 and 6 and in the bootstrap figure (Fig. 7). The intervals in the per-family and by-source analyses (Figs. 4–5) reflect point estimates without CIs in Fig. 4 and a different descriptive 5,000-resample NumPy percentile procedure in Fig. 5 (seed 0); the text quotes only point estimates from those figures, and they are not directly comparable with Table 5. Calibration uses ten equal-width bins (ECE) and the Brier score. Latency is measured: S1 is local compute time, and S2 latency is the pilot's wall-clock time; on Stage-3 S2 deferrals, logged routing latency records S2 wall-clock latency only, omitting ~0.4–1.5 ms of local S1 pre-check compute. Cost counts only the S2 API calls, using the pilot's measured token counts and the configured price table; local bag-of-words S1 carries zero API fee in the evaluation logs.

**Policies.** The nine policies of the original design were reduced to the set below for the clean protocol. R2 to R4 and R6 to R8 were not run under it. R0 always-S2; R1 always-S1; R5 a single global calibrated-confidence threshold; H1 the legacy HARP rule (difficulty at most 0.45 and confidence at least 0.65, with the new calibrated confidence); H3 HARP-v3 (the admissibility gate, which is inactive on label-only traffic, followed by a per-family calibrated threshold); H3d H3 with the difficulty gate added (an ablation); and the oracle, which uses S1 when S1 is correct and S2 otherwise. The oracle is an upper bound and is not a policy. H3 was specified in code before its results were computed. Every variant run is reported.

**Accuracy target.** The 80% target is applied to routed task accuracy on the 243 held-out items, the end-to-end quality a deployed router delivers. Accuracy on the routed-to-System-1 subset is reported separately and is not used to meet the target. Under this definition HARP-v3 (84.8%) and the full policy (85.2%) meet 80%. Always-S2 (84.4%) also meets it, so the target alone does not show that routing helps; the relevant question is how much S2 use is saved for a given accuracy, which Section 7 reports.

## 7 Experimental Results

### 7.1 Status of each result

- **Measured, held-out:** S1 standalone accuracy and calibration; routing policies on the 243 held-out items, using single-loop grouped 5-fold CV for tunable thresholds (R5, H3, H3d) and fixed definitions for R0, R1, and H1; paired differences; per-family accuracy; latency of local S1 and the pilot's S2.
- **Measured offline, no model calls:** feasibility-violation rates per contract (the stand-in cannot express rationale or free-form outputs).
- **Measured earlier, not re-run:** the hybrid explanation run (51 items, free tier). Its S1 labels came from the leaky stand-in, so only the explanation-availability result is reported (Section 7.5).
- **Not measured:** Jev typed model (no free access); S2 retry runs (for the retry-tax panel of the earlier draft's Figure 5); graded explanation quality; a fresh held-out S2 set.

### 7.2 System-1 selection on dev data

Table 4 lists the dev-only selection. The selected models are the best out-of-fold macro-F1 candidates in each family's six-candidate grid. In the wider baseline check, the sentiment baseline NB word counts scores higher, as reported above. Intent, the family with the most dev data, reaches 0.912 accuracy and 0.779 macro-F1 with a class-balanced linear SVM. Sentiment, NLI, and multi-hop reach 0.66, 0.48, and 0.56 accuracy. The MCQ families are weak: the best factoid candidate scores 0.056, below the 0.25 chance rate for four options, and the best math candidate scores 0.354, only modestly above chance.

**Table 4.** System-1 selection on dev data (grouped 5-fold CV, out-of-fold).

| family | dev rows | selected model | OOF accuracy | OOF macro-F1 |
|---|---|---|---|---|
| intent | 1,705 | linear SVM, TF-IDF, balanced | 0.912 | 0.779 |
| sentiment | 336 | naive Bayes, counts | 0.664 | 0.659 |
| NLI | 587 | logistic regression, TF-IDF, balanced | 0.475 | 0.475 |
| multi-hop | 187 | logistic regression, TF-IDF, balanced | 0.561 | 0.561 |
| factoid (MCQ) | 160 | logistic regression, TF-IDF, C=30 | 0.056 | 0.058 |
| math (MCQ) | 144 | logistic regression, TF-IDF, C=3 | 0.354 | 0.356 |

The factoid result is below chance because of a property of the benchmark, not a fault in the pipeline. In the math items the correct option tends to be the least frequent option across questions, and the factoid distractors have a similar pattern. Simple frequency rules, which learn nothing, score between 0.09 and 0.37 on these items (as confirmed in the distractor audit). We do not build any such rule into System-1. The learned matcher's below-chance accuracy is reported as measured, and the router is expected to escalate these items.

### 7.3 Held-out System-1 quality and calibration

On the 243 held-out items, the frozen System-1 is correct on 110 of 243 items (0.453). Its per-family accuracy is: intent 0.677, sentiment 0.688, NLI 0.463, multi-hop 0.508, factoid 0.025, math 0.417. Its calibrated confidence is well calibrated on held-out items: ECE 0.048 over ten bins and Brier score 0.191.

![Reliability of the frozen System-1 confidence on the 243 held-out items, ten equal-width bins; marker size shows bin count. Measured.](figures/v3_fig_reliability.png)

The calibration is good in aggregate, but it cannot make the MCQ families reliable, because their accuracy is low at every confidence level.

### 7.4 Routing policies on the held-out items

Table 5 gives the main comparison. Every policy is evaluated on the same 243 items with real cheap-model S2 answers. The cheap model is correct on 205 of 243 (0.844). Twelve S2 calls returned HTTP 503 errors ($0 token charge) and count as wrong. Cost interpretation requires four explicit caveats: (i) values are modeled counterfactual token-count list-price estimates using logged prompt and completion tokens times the configured rate card (USD 0.25 per million input tokens and 1.50 per million output tokens), (ii) the local bag-of-words System-1 stand-in assumes zero per-call API fee ($0.00000, though it consumes modest local CPU/energy), (iii) Google's pricing tier during the pilot offered free-tier quota without an invoice in the workspace so live billed API spend is unverified, and (iv) modeled totals reflect executed single-attempt S2 responses only, excluding paid S1 inference fees (if a paid API such as Jev were billed on prompts) and S2 production retry costs.

**Table 5.** Routing on the 243 held-out items (label-only traffic; single-loop grouped 5-fold CV thresholds for R5/H3/H3d; 95% bootstrap intervals; costs in USD per 1k decisions to five decimal places matching Fig. 6).

| policy | routed accuracy [95% CI] | S2 share | cost per 1k decisions (USD) | p50 / p95 latency (ms) | missed escalation | unnecessary escalation |
|---|---|---|---|---|---|---|
| R0 always-S2 | 0.844 [0.798, 0.889] | 1.000 | 0.02150 | 4,933 / 14,695 | 0.000 | 0.453 |
| R1 always-S1 | 0.453 [0.391, 0.514] | 0.000 | 0.00000 | 0 / 1 | 0.547 | 0.000 |
| R5 global threshold | 0.860 [0.815, 0.901] | 0.930 | 0.01932 | 4,901 / 14,279 | 0.004 | 0.387 |
| H1 legacy HARP | 0.840 [0.790, 0.889] | 0.807 | 0.01745 | 4,606 / 11,156 | 0.045 | 0.304 |
| **H3 HARP-v3 (per-family)** | **0.848 [0.802, 0.893]** | **0.881** | **0.01800** | **4,789 / 13,202** | **0.025** | **0.358** |
| H3d H3 + difficulty gate | 0.852 [0.807, 0.897] | 0.885 | 0.01805 | 4,789 / 13,202 | 0.021 | 0.358 |
| ORC oracle (upper bound) | 0.942 [0.914, 0.971] | 0.547 | 0.01138 | 1,443 / 10,664 | 0.000 | 0.000 |

Note (Table 5). H1 exact modeled cost ($0.0174496) rounds to $0.01745 at five decimal places and $0.0174 at four decimal places. Latency: S2 values are logged wall-clock times of each live call (whether retries are included was not logged; Stage-3 deferrals omit ~0.4–1.5 ms local S1 compute). S1 values in the routing rows are batch-amortised (one predict call per family divided by its items; 0.3–0.4 ms p50 across two runs), whereas separate per-item S1 timing measures 1.52 ms p50 / 2.74 ms p95 (repeat: 1.56 ms / 2.44 ms); both are negligible beside S2. Percentiles use sorted index ⌊q(n−1)⌋; bootstrap endpoints use sorted index ⌊αB⌋.

Paired differences against always-S2 (Table 6) show that every adaptive policy is within a few points of always-S2. None of the differences is significant in either direction (exact McNemar p = 0.219 for R5, 1.000 for H1, 1.000 for H3, and 0.774 for H3d). A separate 10,000-resample Monte-Carlo verification audit (seed 12345) gives the R5 paired interval as [0.0, +3.7] instead of the reported [−0.4, +3.7]. This is a Monte-Carlo sensitivity check, not a reported result. Paired differences on 243 items lie on a grid of 1/243 (0.41 points), so the two lower bounds differ by one item, and both intervals include zero.

**Table 6.** Accuracy difference against always-S2, in percentage points (paired bootstrap, 5,000 resamples, seed 0; conventions as in Metrics).

| policy | difference | 95% CI | items better / worse than R0 |
|---|---|---|---|
| R1 always-S1 | −39.1 | [−47.3, −30.9] | 24 / 119 |
| R5 global threshold | +1.6 | [−0.4, +3.7] | 5 / 1 |
| H1 legacy HARP | −0.4 | [−4.1, +3.3] | 9 / 10 |
| H3 HARP-v3 | +0.4 | [−2.5, +3.3] | 7 / 6 |
| H3d | +0.8 | [−2.1, +3.7] | 7 / 5 |

**Sensitivity excluding API HTTP 503 outages (n = 231 S2-responding items).** Separating the 12 HTTP 503 S2 outages (3 intent, 1 sentiment, 3 multi-hop, 5 factoid) from the 231 items where S2 returned a valid response isolates algorithmic routing accuracy from S2 API availability. On those 231 responding items, every HARP variant slightly trails always-S2: R0 achieves 205/231 (0.8874), H3d achieves 204/231 (0.8831, −0.43 pp, paired 5,000-resample 95% CI [−3.03, +2.16] pp, 4 better / 5 worse, McNemar p = 1.000), H3 achieves 203/231 (0.8788, −0.87 pp, CI [−3.46, +1.73] pp, 4 / 6, p = 0.754), and H1 achieves 200/231 (0.8658, −2.16 pp, CI [−5.63, +0.87] pp, 5 / 10, p = 0.302), while R5 reaches 206/231 (0.8918, +0.43 pp, CI [−0.87, +2.16] pp, 2 / 1, p = 1.000). Because adaptive routers avoid the 3 failing intent 503 calls (and H1 also avoids the 1 sentiment 503 call) while sending all 8 multi-hop/factoid 503s to S2, 100% of H3 and H3d's net full-set advantage over R0 (+1 and +2 items) originates strictly from dodging HTTP 503 outages rather than higher label accuracy on responding S2 calls.

The 80% accuracy target is met at the point estimate by always-S2 (0.844) and by every adaptive policy except the legacy rule's lower bound. The lower bound of H3 (0.802) sits at the target. This means the target is not a useful test of routing here, because the cheap model alone already clears it. The useful question is how many S2 calls each policy saves at the same accuracy. H3 saves 12 percent of S2 calls, with a paired loss of at most 2.5 points not ruled out. R5 saves 7 percent of calls. The oracle shows the headroom: if S1 were used whenever it is correct, 45 percent of S2 calls would be avoidable.

The frontier figure below (Fig. 3) plots routed accuracy against S2 share for each policy with 95% intervals, and the per-family figure (Fig. 4) gives per-family accuracy. The per-family pattern explains the result.

![Routed accuracy against S2 share on the 243 held-out items, with 95% bootstrap intervals (grouped 5-fold CV for R5, H3, H3d thresholds; R5 is a contract-unchecked comparator with 34/729 = 4.7% fold-wise CV vs. 94/729 = 12.9% fixed-0.65 violations). R0 always-S2; R1 always-S1; R5 global confidence threshold; H1 legacy HARP; H3 HARP-v3 per-family; H3d H3 with difficulty gate; ORC oracle, an upper bound and not a policy. Measured; no model calls in this figure.](figures_phase4a/fig03_phase4a.png)

![Per-family accuracy of the policies on the 243 held-out items. R5 is contract-unchecked (34/729 = 4.7% fold-wise CV vs. 94/729 = 12.9% fixed-0.65 violations, Fig. 9); ORC is non-deployable. Measured; the factoid and math rows show the MCQ weakness of the typed model.](figures_phase4a/fig04_phase4a.png)

H3 routes 23 of the 31 intent items to S1. S1 is correct on 20 of those 23 (0.870), against 16 of the same 23 for the cheap model. Intent is therefore the one family where the typed model helps. H3 also routes 5 NLI items and 1 multi-hop item to S1. S1 is right on 3 of the 5 NLI items, where the cheap model is right on all 5, and that accounts for H3's small loss on NLI. H3 and H3d route no sentiment, factoid or math items to S1. For sentiment, S1 accuracy on the family (0.688) is below the cheap model's (0.812). The legacy rule H1 does send 26 sentiment items to S1, where S1 is correct on 17 and the cheap model on 21, so the sentiment model choice affects H1's routed results but not H3's. For factoid and math, S1 accuracy is too low to beat the cheap model at any confidence the calibrator produced.

### 7.5 Hybrid composition (not re-run)

The earlier hybrid run asked the cheap model for an explanation of the stand-in's label on 51 test items. The run returned 49 explanations; two failed (one HTTP 503, one malformed response). Nine of the 51 items were retried after a first error, giving 60 logged calls in total; the counts above are final outcomes per item. Explanation quality was not scored. The stand-in labels used for those items came from the leaky model, so the S1 label accuracy on them (0.863) is not a clean estimate. It is not reported as a result, and the hybrid composition was not re-run with the clean model, because free quota was exhausted. The design property that the typed S1 label is fixed and the explanation cannot change it was verified by construction (the prompt states the label and forbids changing it). Re-running the 51 calls on the clean labels is the first item on the next-steps list.

### 7.6 Earlier results that are superseded

The earlier stand-in had the leakage described in Section 6. Its numbers are retained in the logs and compared below, so that readers can see how much the clean protocol changed.

**Table 7.** Earlier results (leaky stand-in) against the clean protocol, all on the same 243 items.

| policy | earlier (leaky) | clean (v3) |
|---|---|---|
| always-S2 | 0.844 | 0.844 |
| confidence gate (R5) | 0.831 at 29% S1 | 0.860 at 7% S1 |
| difficulty gate (HARP) | 0.494 at 81% S1 | 0.840–0.852 at 12–19% S1 (H1 and H3d) |
| offline routing agreement, third hybrid version | 0.782 (threshold chosen on the same split) | not used; not a task-accuracy measure |

The earlier HARP figure of 0.494 came from a stand-in that routed 81 percent of items to S1 and was wrong on most of them. The clean legacy rule (H1) uses the new calibrated confidence and routes 19 percent of items to S1, so the earlier collapse was mostly a calibration failure of the old model. This is an inference from the two runs, not a separate ablation. The 0.782 offline agreement measured agreement with the authors' route labels, not task accuracy, and was chosen on the test split; it is not reported as a result.

### 7.7 Feasibility violations (offline)

Feasibility violations are counted on the 243 items rendered under all three contracts (729 rows). The stand-in cannot produce rationale or free-form outputs, so routing those rows to S1 is a violation. Always-S1 violates on 0.667 of rows (486/729). Without a contract check, the evaluated fold-wise CV global confidence policy R5 (τ = 0.70; 17 S1 routes) violates on 34/729 rows (0.047, 4.7%), whereas the fixed-0.65 confidence-only comparator (47 S1 routes) violates on 94/729 rows (0.129, 12.9%). Active admissibility-gated HARP (H3d, H3, H1) and always-S2 have zero violations across all 729 contract rows (offline audit logs also record zero violations on an uncalibrated difficulty-only HARP admissibility check across 196 admissible low-difficulty items, distinct from H3d's 28 S1 routes). The retry-tax panel of the earlier draft is not built, because it needs measured S2 retry runs.

The cost-accuracy comparison below (Fig. 6) places each policy with its interval; the contract-feasible Pareto frontier over deployable policies ([R1, H1, H3, H3d]) is drawn as a solid teal line, and its contract-unchecked extension from H3d to R5 is drawn as a dashed blue line. The oracle is shown in grey and is not a policy.

![Held-out accuracy by source dataset, with 95% bootstrap intervals, for System-1, System-2 and the full HARP policy (H3d). Measured. Sample sizes are in the axis labels; intervals for groups of 12 to 19 items are wide.](figures/v4/fig02_accuracy_by_source.png)

![Cost versus accuracy for each policy with 95% intervals. The solid teal line traces the contract-feasible Pareto frontier ([R1, H1, H3, H3d]); the dashed blue segment traces the contract-unchecked extension to R5 (34/729 = 4.7% fold-wise CV vs. 12.9% fixed-0.65 violations, Fig. 9). The oracle (grey) is an unattainable reference. Cost is the S2 price-table estimate; local S1 carries zero API charge in evaluation logs. Measured.](figures_phase4a/fig06_phase4a.png)

![Bootstrap uncertainty: left, distributions of accuracy under resampling of the 243 held-out items (2,000 resamples); right, paired differences against always-S2 (points; 5,000 resamples). The intervals match Tables 5 and 6; *R5 is contract-unchecked (34/729 = 4.7% fold-wise CV vs. 94/729 = 12.9% fixed-0.65 violations, Fig. 9). Measured.](figures_phase4a/fig07_phase4a.png)

## 8 Statistical and Error Analysis

**Where S1 fails.** The MCQ families fail completely. Factoid is at chance or below, and math is at 0.42 on held-out items. Neither can be fixed by a bag-of-words typed model, because the answers need world knowledge or arithmetic. The router correctly sends most of them to S2, but a confidence threshold cannot separate them from the few items S1 gets right, so some unnecessary escalations remain.

**Where S2 fails.** The cheap model returned 12 HTTP 503 errors out of 243 calls. A production system needs a retry or a fallback here. We count these as wrong, which lowers the always-S2 baseline. Routing that avoids some of these calls raises routed accuracy for the same reason. This is a reliability effect, not evidence that routing is more accurate.

**Where the difficulty gate fails.** The difficulty score in the legacy rule is a fixed formula over hops, ambiguity, knowledge and prompt length. It does not learn from errors. The ablation (H3 against H3d) shows that adding it changes accuracy by 0.4 points, within noise. The calibrated confidence does most of the routing work, but we did not run a version without confidence to confirm it.

**Where calibration matters.** The earlier collapse of the difficulty gate (0.494) appears to have come from confidence that was miscalibrated for the families it was asked to answer. After clean fitting, held-out calibration is good (ECE 0.048), and the same gate reaches 0.840 to 0.852.

**Where the domain is assumed.** All routing uses the true family label from the dataset. A deployed router would need a domain detector, which we did not build. Errors in that detector would route items to the wrong System-1 model. This is a limitation of the evaluation, not a measured result.

**Overlap with training data.** Even after grouping, the benchmark's sources (Banking77, CLINC150, SST-2, SNLI, TriviaQA, StrategyQA, BoolQ, GSM8K) are public and may appear in the cheap model's training data. We have not run a contamination check, so S2 accuracy may be optimistic.

### 8.1 Failure counts, ablation and threshold sweep

Failure counts are taken from recorded observations (failure figure below). Of the 243 held-out items, the cheap LLM is wrong on 38 and the stand-in on 133. The full HARP policy (H3d) misses 5 escalations and makes 87 unnecessary escalations, and the routed-to-S2 items are wrong for the LLM on 31 items. Feasibility violations are counted over three contracts (729 rows): without a contract check, the evaluated fold-wise CV global confidence policy (R5, τ = 0.70, 17 S1 routes) violates on 34/729 rows (0.047, 4.7%) while the fixed-0.65 comparator (47 S1 routes) violates on 94/729 rows (0.129, 12.9%), and the full policy (H3d, 28 S1 routes) with the admissibility gate removed would violate on 56 rows (0.077). The gate removes these violations on the contracts it governs. Out-of-domain errors and hybrid seam errors were not observed in any run and are shown as not measured.

![Failure counts from recorded observations on the 243 held-out items, with feasibility violations counted over 729 contract rows. Rows marked not measured have no observations. Measured.](figures/v4/fig11_failure_analysis.png)

The ablation figure below (Fig. 9) separates the components. Routing on the difficulty score alone, with the admissibility gate on, reaches 0.490 at an S2 share of 0.193. This is far below every policy that uses calibrated confidence, because the difficulty formula sends factoid items to the stand-in, which answers them at chance. Removing the difficulty term from the per-family policy changes accuracy by 0.4 points (H3d 0.852 against H3 0.848), within the interval. The global threshold (R5) keeps the highest accuracy among adaptive policies but escalates 93% of items and has no contract check (incurring 34/729 = 4.7% violations under fold-wise CV τ = 0.70, vs. 94/729 = 12.9% under fixed-0.65). The legacy rule (H1) escalates least among the adaptive policies (80.7%) at 0.840. No policy here is significantly better than always-S2 on accuracy, and the differences among the adaptive policies are within the intervals in the bootstrap figure in Section 7.

![HARP ablation on the 243 held-out items: routed accuracy and S2 share for the full policy, variants with one component removed, and the difficulty-only rule. Feasibility violations are offline counts over the three contracts (34/729 = 4.7% for fold-wise CV R5 vs. 94/729 = 12.9% for fixed-0.65). Measured.](figures_phase4a/fig09_phase4a.png)

An exploratory threshold sweep across the 243 held-out items (not used to set thresholds) and companion per-family reliability diagnostics were inspected separately (omitted from the main figures); because no S2 answers exist on the development set, per-family calibration on 31 to 63 items per family remains noisy.

## 9 Discussion

The clean results answer the research question narrowly. On this benchmark, adaptive routing between a typed System-1 and a cheap LLM reduces S2 calls by 12 percent (H3) or 7 percent (R5) with no statistically significant change in accuracy, and excluding the 12 HTTP 503 outages leaves H3 and H3d slightly behind always-S2 on responding calls (Section 7.4). The intervals do not exclude a loss of up to 2.5 points for H3 (Table 6). Most of the saving comes from intent, the one family where the typed model is competitive with the cheap LLM. The oracle shows that a perfect router could avoid 45 percent of S2 calls. We did not measure directly why the realised saving is smaller, but the families where S1 is correct yet has low confidence are the likely cause.

The admissibility gate does not change routing accuracy on label-only traffic, because every label-only item is admissible. Its value is on the other contracts, where the offline violation counts show it removes all feasibility violations while contract-unchecked confidence routing still violates on 4.7% of rows under the evaluated fold-wise CV R5 threshold (34/729) and 12.9% under the fixed-0.65 comparator (94/729). The gate is necessary for contracts that a typed model cannot express, and it costs nothing in accuracy when it is inactive.

The hybrid composition is a design claim in this version. The typed decision is fixed by construction, and explanation availability was 49 of 51 on the earlier run. Explanation quality and the effect of explanation on user trust are not measured.

For the cost claim, the modeled S2 token-spend comparison favours routing only under the zero-API-fee local bag-of-words stand-in assumption. The S2 price table reflects counterfactual list rates alongside an unbilled free-tier pilot, retries are omitted, and the inference cost of Jev is unmeasured (no free access); under any non-negligible per-call fee for S1, modest S2 token savings can narrow or vanish. Any cost statement is therefore strictly conditional on these pricing assumptions.

## 10 Limitations and Threats to Validity

1. **Small held-out set.** The 243 held-out items give intervals of about ±5 points. Differences below that are not resolvable. The per-family counts (31 to 63 items) are smaller still.
2. **Single cheap S2 model, label-only contract.** Results do not transfer to other S2 models or to the rationale and free-form contracts, for which no S2 answers exist.
3. **Thresholds selected inside single-loop grouped 5-fold CV on 243 held-out items.** Because development data lacks S2 labels, tunable thresholds for R5, H3, and H3d were selected in a single grouped 5-fold CV loop over E without an inner CV loop or an untouched third validation split. Chosen per-family thresholds vary across small fold slices (n = 25–50), and H3d selects τ_f without conditioning on d̂(z) ≤ 0.45, so these pooled CV accuracy figures carry more variance and cannot serve as frozen out-of-sample tests (unlike R0, R1, and H1).
4. **Policy selection.** H3 was specified before its results, but the set of policies was chosen by the authors. All policies run are reported in Table 5.
5. **No Jev measurement.** The typed model in the title is a bag-of-words stand-in trained on this benchmark. It is not Jev and is not a fine-tuned encoder. Claims about Jev are not made.
6. **Domain given.** The family label is supplied by the dataset.
7. **Benchmark artefacts.** The MCQ families carry distractor patterns: the factoid distractors are other questions' answers, and the math distractors are guessable by a rule that ignores the question (96% accuracy). The math difficulty metadata counts digits, not reasoning hops. Public-source contamination is not checked. No item is human-written or AI-generated, so generator bias is untested.
8. **Premise overlap in the original split.** The original benchmark split was not grouped: 19 of the 41 held-out NLI items share a premise with a training item. The clean protocol removed such dev items, and the frozen System-1 is trained on dev and pool rows only, so the held-out results are not affected by this overlap. The 243 held-out items still contain two within-set groups, which slightly violates independence in the bootstrap.
9. **Free-tier reliability.** The S2 service returned 503 errors on 5 percent of calls. Latency and reliability of a paid service would differ.
10. **Run-to-run variation and sentiment choice.** The LinearSVC candidates are built without a fixed `random_state`. In one regeneration, one candidate's NLI accuracy moved from 0.4583 to 0.4566 without changing any selected model. Live System-1 timings also vary between runs (Table 5 note). The sentiment baseline NB word counts scores higher on dev but was not selected (Section 6); its held-out effect was not measured.
11. **Hybrid explanations.** Not re-run on clean labels; explanation quality is not scored.
12. **Reference verification.** The Kahneman (2011) entry is checked at metadata level only; claim-level verification status is recorded in the project's reference audit.

## 11 Conclusion

Under a leak-free protocol, adaptive routing between a typed System-1 model and a cheap LLM does not measurably improve accuracy relative to always-LLM on this benchmark, and it still calls the LLM on 88 percent of items; paired intervals cross zero and do not exclude small losses, and excluding 12 HTTP 503 outages leaves H3 and H3d slightly below always-S2 on responding calls. The routed accuracy of 0.848 clears the 80 percent target, but the cheap model alone reaches 0.844, so the target does not distinguish routing from no routing; moreover, tunable thresholds were selected by single-loop grouped 5-fold CV inside the held-out set rather than tested on a fresh split, and modeled ~16% S2 token-spend savings depend on zero-API-fee local S1 and counterfactual list-price assumptions. The saving is concentrated in intent classification and is small. The earlier stand-in's numbers were inflated by leakage, and its HARP result of 0.494 reflected miscalibrated confidence rather than a failure of the gate. A fresh held-out S2 evaluation with a separate threshold-validation split, a clean hybrid re-run, and the Jev measurement are the steps needed before any broader claim.

## Statements and Declarations

**Funding:** [To be completed by the authors.]

**Competing interests:** [To be completed by the authors.]

**Data availability:** The benchmark items are derived from public datasets, whose licences are listed in the release. The authors' own labelled dataset is not included in this version. [To be completed by the authors.]

**Code availability:** The routing harness, benchmark construction code and interactive routing application are part of the authors' project. [Repository link to be added.]

**Ethics:** The study involves no human participants.

**AI assistance:** Large language models were used as programming and drafting assistants. All results were produced by the authors' code, and all cited sources were checked against their original records. [Authors to confirm the wording of this statement.]

## References
