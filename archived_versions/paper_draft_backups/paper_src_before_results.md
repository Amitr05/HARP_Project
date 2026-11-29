# Typed Fast and Slow: Admissibility-Aware Routing between a System-1 Decision Model and System-2 Language Models

**Authors:** [Author names to be added]
**Affiliation:** [Affiliations to be added]
**Corresponding author:** [Email to be added]

## Abstract

Large language models answer every query with the same generative machinery, although the cost of that machinery is now a first-order infrastructure problem: AWS reports that inference can account for up to 90 percent of compute costs in production machine-learning systems {@aws}, Reuters reported that an exchange with a large language model likely costs ten times a standard keyword search {@reuters}, and a benchmark of 53 language models on basic math found that many produce unnecessarily verbose answers {@srivastava}. Routing research chooses between models on an accuracy-cost frontier {@chen2023frugal+ong2024+ding2024+hu2024+feng2024}, decides how much to think inside one model {@he2025selfroute+du2025cdr+tu2025autothink+lin2025speed}, and defers when confidence is low {@jitkrittum2023+dekoninck2024+chow1970}. Almost all of this work assumes that every candidate is a generative model sharing one output space. Typed System-1 decision models break that assumption: they are discriminative, return a choice, a score or an explicit null, and cannot emit free text at all {@typesafe}. We study adaptive routing between such a typed System-1 model (S1) and a generative System-2 language model (S2). We show that the routing decision decomposes lexicographically into admissibility (can S1 express the required output?), difficulty (is the item within S1's competence?) and confidence (should the answer be deferred?), and that a single utility makes the trade-off explicit. We define the loss decomposition that separates feasibility violations from ordinary regret, and the retry tax that prices them. We extend the rule to hybrid routing, in which a single task is split between S1 (the typed decision) and S2 (the explanation). We build S1S2-Bench v0.2, a controlled set of 1,135 items from public decision and reasoning datasets, rendered under three output contracts that hold the prompt fixed while varying admissibility. The evaluation design compares S1-only, S2-only and eight adaptive policies on accuracy, routing accuracy, latency, cost and reliability. In this version, the routing rules and the benchmark are implemented and the offline routing checks have been run, with an offline routing accuracy of 0.782 on the benchmark test split. That split was also used to choose the routing version, so this figure is not a held-out estimate. The full comparison between a live typed model and a live language model has not yet been run on the authors' data, so the headline reduction in cost and latency and the quality retention at a fixed tolerance are reported as placeholders [X]. The research question is: under what task conditions can adaptive System-1/System-2 routing reduce inference overhead without significantly degrading task performance? We state the conditions under which the answer should be sought, the metrics that decide it, and the failure modes we observed in offline checks.

**Keywords:** model routing; System 1 and System 2; dual-process reasoning; efficient inference; LLM cascades; typed decision models; benchmark

## 1 Introduction

**Inference is now the main cost, and it is paid query by query.** Deploying large language models has become an infrastructure-scale cost problem rather than a research curiosity. In February 2023 Alphabet's chairman, John Hennessy, told Reuters that an exchange with a large language model likely costs ten times more than a standard keyword search, and analysts projected a $6 billion rise in Google's expenses by 2024 if chatbot-style answers handled half of its queries {@reuters}. AWS states that inference accounts for up to 90 percent of total compute costs in production machine-learning applications {@aws}. The unit price of a given capability is falling quickly: Stanford's AI Index 2025 reports that the cost of querying a model at GPT-3.5 level on MMLU fell from $20 to $0.07 per million tokens between November 2022 and October 2024, a reduction of more than 280 times {@hai}. Per-prompt resource use is also published: Google estimates that the median Gemini text prompt uses 0.24 Wh of energy, emits 0.03 gCO2e and consumes 0.26 mL of water {@google}. A falling unit price lowers the cost of each request; the total bill also depends on how many requests are made. The economics of AI are therefore settled one request at a time, by asking what each request is worth and what it costs.

**A large share of that spend buys capability the query does not need.** When 53 language models were evaluated on basic arithmetic, many produced unnecessarily verbose responses, and the study formalises the trade-off between accuracy and verbosity {@srivastava}. Long-thinking models are reported to be five to twenty times slower on simple tasks without substantial accuracy gains {@trace2025}. The useful amount of reasoning varies with problem difficulty, so a uniform budget is suboptimal {@zhou2026}. Models tend to overthink simple problems and underthink hard ones {@su2025}, and extra deliberation can flip correct answers to incorrect ones {@zhou2026+chen2024}. Automatic routing can recover part of this waste: FrugalGPT reports savings of up to 98 percent at matched accuracy {@chen2023frugal}, RouteLLM reports more than a two-fold cost reduction {@ong2024}, and Hybrid LLM reports 40 percent fewer large-model calls at matched quality {@ding2024}. None of these studies measures the cost of the manual decision that a person or a fixed rule makes when deciding which system should answer. The gap between uniform allocation and automatic routing is where that cost lies.

**The vocabulary comes from cognitive science.** Two modes of thought have been studied for half a century. Fast, associative judgement and slow, rule-governed reasoning were central to the heuristics-and-biases programme of Tversky and Kahneman {@tversky}, which built on Wason's experiments showing how often the fast answer is wrong {@wason}. Sloman set out the empirical case for two systems of reasoning {@sloman}; Stanovich and West introduced the labels System 1 and System 2 in their review of individual differences in reasoning {@stanovich}; and Kahneman's book popularised them {@kahneman}. System 1 operates automatically and in parallel and is the default; System 2 allocates effort to multi-step deduction and verification and is used sparingly {@kahneman+evans2008}. The two systems differ less in what they can eventually achieve than in what they cost: fast processes are cheap but bias-prone, and slow processes are accurate but scarce {@tversky+sloman+stanovich}.

**AI inherited the distinction and then bought System 2 with tokens.** Early architectures separated compiled reflex from deliberate search {@anderson}. AlphaGo combined a fast policy network with slow tree search {@silver}, and Bengio proposed a consciousness prior for slow abstract thought {@bengio}. The adaptive-computation line made the amount of computation depend on the input inside a single model: Adaptive Computation Time {@graves}, Universal Transformers {@dehghani} and PonderNet {@banino}. Large language models then made the slow system a purchasable commodity. Chain-of-thought prompting {@wei}, self-consistency {@wang} and tree search {@yao} buy accuracy with tokens, test-time compute scaling {@snell} formalises the purchase, and reasoning models trained with long chains {@muennighoff2025+deepseek2025} industrialise it. Current reasoning systems therefore spend System-2 budgets on System-1 questions unless something intervenes {@li2025survey}.

**The routing literature exists to intervene, but it assumes a homogeneous output space.** Cascades call a cheap model first and escalate on low confidence {@chen2023frugal}. Learned routers choose between a strong and a weak model using preference data {@ong2024}, and hybrid routers trade quality against cost with a tunable knob {@ding2024+feng2025ipr}. Self-verification and meta-verifiers decide when to escalate {@aggarwal2023}. Benchmarks such as RouterBench record more than 405,000 inference outcomes for routing comparisons {@hu2024}, and newer benchmarks extend coverage {@li2026llmrouterbench+yang2026twin}. Theory supports threshold deferral when confidence is calibrated {@jitkrittum2023+chow1970}, and learning-to-defer and risk-controlling thresholds give statistical guarantees {@madras2018+mozannar2020+angelopoulos2021}. In all of these settings, the candidate set for every input is the same family of generative models, so a router can be wrong only in degree: it can pay too much or lose too much quality, but it cannot choose an option that cannot produce the required output.

**Typed decision models change that assumption.** A typed System-1 model returns values drawn from a schema that the application defines in advance, with calibrated probabilities, and it does not generate strings {@typesafe}. The vendor of one such model reports end-to-end response times of 70 to 500 ms and an input price of $0.042 per million tokens, with output tokens free {@typesafe}. These are vendor figures; no independent benchmark-level result for that model had been published when this study was designed. The consequence for routing is structural. For a request whose required output is free text, the typed model is not a cheaper option but an infeasible one. A router that sends such a request to the typed model commits a feasibility violation. Prior routing work does not measure this event because, when every candidate is generative, the feasible set is the whole pool for every input.

**Research question and objectives.** Our research question is: *under what task conditions can adaptive System-1/System-2 routing reduce inference overhead without significantly degrading task performance?* We take "significantly degrading" to mean a loss in quality above a pre-set tolerance ε relative to the S2-only policy (Section 3). The question has six objectives, mapped to the sections of this paper in Table 1.

**Table 1. Objectives and where each is addressed.**

| # | Objective | Where addressed |
|---|---|---|
| O1 | Characterise prompts by complexity, ambiguity, task type and reasoning need | Section 3.2, Section 4.1 |
| O2 | Design an adaptive routing rule | Section 4 |
| O3 | Integrate a typed S1 model and an LLM in one framework | Section 4.3, Section 6.2 |
| O4 | Build a controlled benchmark of decision and reasoning tasks | Section 5 |
| O5 | Evaluate S1-only, S2-only and adaptive routing on accuracy, routing accuracy, latency, cost and reliability | Section 6, Section 7 |
| O6 | Analyse failure cases | Section 8 |

**Contributions.** (i) A lexicographic routing rule, HARP, that separates admissibility from difficulty and confidence, which cannot produce a feasibility violation when the contract gate is applied (Section 4). (ii) A loss decomposition and a retry-tax measure that price feasibility violations, which earlier routing evaluations cannot observe (Section 3). (iii) A hybrid rule in which S1 decides a label and S2 writes its explanation with that label fixed (Section 4.3). (iv) S1S2-Bench v0.2, with paired output contracts that vary admissibility while holding the prompt fixed (Section 5). (v) Offline routing checks with their limits stated, and an evaluation protocol with example figures for the results that are still to be measured (Sections 6 to 8). The paper does not claim a measured quality retention or cost reduction for a live typed model; those values are placeholders.

**Paper organisation.** Section 2 reviews related work. Section 3 gives the formulation, and Section 4 gives the routing rules. Section 5 describes the benchmark, and Section 6 the evaluation protocol. Section 7 reports the measurements that exist and shows example figures where measurements are pending. Section 8 analyses failures, Section 9 discusses the findings, Section 10 states limitations, and Section 11 concludes.

## 2 Related Work

### 2.1 Dual-process accounts and their use in AI

Dual-process theory has a long empirical record in reasoning and judgement {@evans2008}. The heuristics-and-biases results {@tversky} and the empirical synthesis of Sloman {@sloman} established that fast and slow processes can be separated by their error profiles, and the later terminology of Stanovich and West {@stanovich} made the labels standard. Popular accounts {@kahneman} brought the framing to AI discussions. Surveys of reasoning language models now map current systems onto the same axis {@li2025survey}, and the present work follows that mapping, but with a different claim: the two systems do not differ only in depth. They differ in the set of outputs they can produce.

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
| GraphRouter {@feng2024} (2024) | inductive LLM selection | task-query-model graph | GNN over graph | Yes | No |
| Self-Route {@he2025selfroute} (2025) | short vs long reasoning mode | reasoning benchmarks | capability estimate from hidden states | Yes (one model) | No |
| BEST-Route {@ding2025bestroute} (2025) | model and sampling budget | QA and reasoning | difficulty and quality threshold | Yes | No |
| Route-to-Reason {@pan2025r2r} (2025) | model and reasoning strategy | reasoning under budget | compressed embeddings | Yes | No |
| Cognitive Decision Routing {@du2025cdr} (2025) | fast vs slow thinking | multi-dimensional complexity | metacognitive complexity layer | Yes | No |
| IPR {@feng2025ipr} (2025, EMNLP Industry) | quality-constrained model choice | 1.5M annotated prompts, 11 LLMs | quality estimators, tolerance τ | Yes | No |
| CARGO {@barrak2025cargo} (2025) | confidence-aware routing | — | confidence gap | Yes | No |
| **This work** | typed S1 vs generative S2, with hybrid | S1S2-Bench v0.2 (paired contracts) | admissibility, then difficulty, then confidence | **No** | **Yes: defined, priced and instrumented** |

*Table 2 lists each system's own reported setting. Dashes mark papers without a single headline benchmark.*

### 2.4 Deferral, calibration and risk control

Deferral rules send a query to a stronger system when confidence is low. Chow's reject rule gives the classical optimum for calibrated confidence {@chow1970}, and cascade-deferral analysis asks when such a rule suffices {@jitkrittum2023}. Conformal language modelling gives sets with a coverage guarantee {@quach2023}, and learn-then-test calibrates thresholds to control risk {@angelopoulos2021}. Learning to defer treats the choice of expert as part of the learning problem {@madras2018+mozannar2020}. Semantic uncertainty estimates uncertainty over meanings rather than strings {@kuhn2023}. Unified views place routing and cascading under one policy class {@dekoninck2024}. Each of the works above supplies the confidence stage of our rule; none addresses admissibility.

### 2.5 Difficulty estimation

Routers estimate query difficulty from prompt features and internal representations. Recent work predicts difficulty from prompt features for reasoning efficiency {@zhao2025difficulty} and studies interpretable features for routing {@agrawal2025llmrank}. Our difficulty stage uses a fixed, interpretable function of four content parameters (hops, ambiguity, knowledge demand and prompt length), so that the measured effect of each parameter can be read directly.

### 2.6 Benchmarks

Decision-shaped benchmarks supply most of our items. CLINC150 adds out-of-scope queries to intent classification {@larson2019}; Banking77 supplies a fine-grained banking intent task {@casanueva2020}; SST gives sentiment labels {@socher2013}; SNLI gives entailment labels {@bowman2015}. Reasoning items come from TriviaQA {@joshi2017}, StrategyQA {@geva2021}, BoolQ {@clark2019} and GSM8K {@cobbe2021}. Instruction-following evaluations test output format {@zhou2023ifeval}. Routing benchmarks {@hu2024+li2026llmrouterbench} measure choice among feasible generative models. S1S2-Bench differs in holding the prompt fixed while varying the output contract, so that admissibility and difficulty can be separated.

### 2.7 Typed System-1 models

Typed decision models are new, and their documentation is mostly vendor material. TypeSafe describes its first System One model, Jev, as producing structured values with calibrated probabilities, and it states that the model does not generate free text {@typesafe}. Press analyses report a median speed-up of about seven times and a cost saving of about thirty times over frontier models on decision workloads {@infoq}, and a second article reports 67.8 percent accuracy at $0.0004 per unit for the typed model against 67.9 percent at $0.0304 for the generative model, a price ratio of about 76 {@datacamp}. These are secondary reports of vendor or third-party measurements. We found no independent, peer-reviewed benchmark-level evaluation of a production typed model, and this paper does not supply one.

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

We call RT(r) the retry tax. It is the amount that a quality-versus-cost plot omits when a router's violations are treated as free.

**Degradation tolerance.** Let Q(S2) be the quality of the S2-only policy on the same items. A router causes significant degradation when Q(S2) − Q(r) > ε. The paper fixes ε = 0.05 for the fast-sufficiency analysis, and reports the tolerance as a parameter, not as a verdict.

**Routing accuracy.** Routing accuracy is the fraction of items for which a router's route equals the reference route assigned by the labelling specification:

> RA(r) = (1/n) Σ 1[ r(z_i) = ρ(z_i) ], {eq}

where ρ(z) is the reference route. Routing accuracy can rise while the S1 labels accepted by the router become less accurate (Section 7.3), so it is always reported with the accepted-error count.

**Fast sufficiency.** The fast-sufficiency set is F_ε = { z : Q(S1, z) ≥ Q(S2, z) − ε }, the items that S1 can serve at a tolerance ε. For a benchmark cell c, the routeability is ρ_ε(c) = E[ 1(z ∈ F_ε) | z ∈ c ]. This quantity identifies the task conditions under which routing to S1 is worth considering.

## 4 Routing Rules

### 4.1 Difficulty

The difficulty estimate is a fixed function of content parameters:

> d̂(z) = min( 1, 0.18·hops + 0.20·1[ambiguity = high] + 0.15·1[knowledge = external] + 0.10·1[prompt tokens > 200] ). {eq}

The difficulty threshold is τ_d = 0.45. The weights were set by hand and are not fitted to data. They are an interpretable starting point for the characterisation in objective O1, and a learned variant is part of the planned evaluation.

### 4.2 HARP

HARP routes in three stages. Its stages are evaluated in order, and the first failing stage decides the route:

> route(z) = S1 if A(z, κ) = 1 ∧ d̂(z) ≤ τ_d ∧ p̂₁(z) ≥ τ_c; otherwise S2, or HYBRID when κ is decomposable. {eq}

Stage 1 is the admissibility gate. It is evaluated from the declared contract, so it is exact and costs nothing. If the gate fails and the contract is decomposable, the item is sent to hybrid composition; if the contract is monolithic, the item goes to S2. By construction the gate produces no feasibility violation, so FVR = 0 for any router that applies it. Stage 2 is the difficulty gate of Section 4.1. Stage 3 is the confidence gate: S1 runs first, and if p̂₁ < τ_c, the item is deferred to S2. A deferral is a legitimate cascade step, not a violation, so its cost is charged to both attempts. The reference confidence threshold is τ_c = 0.65.

![Decision flow of HARP. Stages are evaluated in order, and the first failing stage decides the route. This is a schematic of the rule and reports no data.](figures/fig01_harp_flow.png)

Figure 1 summarises the flow.

### 4.3 Hybrid composition

A contract is decomposable when it can be split into a typed decision component and a generation component. We consider three compositions. In H1, S1 extracts typed labels that S2 then uses. In H2, S2 reasons in text and S1 emits the typed verdict. In H3, which is the one implemented, S1 decides the label and S2 writes the explanation with the label fixed. In the gated implementation, S1 decides first; if its confidence is below τ_c, the item escalates to S2 and is not hybrid. Accepted S1 labels are not revised by S2, so an S1 error stays an error in the hybrid output. A typed interface makes the seam between the two systems observable, which is the basis for the seam-error class in Section 8.

### 4.4 Application-level routing

The interactive routing application implements the same staged logic on free-form prompts. It splits a prompt into parts on line breaks and list items, classifies each part as generation, judgement, multi-step, vague, closed decision, closed without options or open, and routes each part. Closed decisions with answer choices in a supported domain go to S1; the others go to S2. The overall route is S1, S2, HYBRID, or HYBRID (split) when parts go to both systems. The application does not call a model unless one is connected, and it counts calls against a per-session limit.

## 5 S1S2-Bench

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

**Licences and provenance.** Items are taken from public datasets, and each source's licence is recorded in the release. No item was written by the authors for the benchmark, except the hand-written routing checks described in Section 7.2, which are labelled as such.

## 6 Evaluation Protocol

**Mechanisms.** The protocol compares four mechanisms: a typed S1 model; a cheap generative S2; a frontier generative S2; and the hybrid composition H3. The typed model in this version is a trained stand-in, a multinomial naive Bayes classifier over word and character n-grams with a multiple-choice matcher, trained on the train split. It is not Jev. The planned evaluation replaces it with the typed model under study, and the stand-in remains as a control.

**Policies.** Table 4 defines the nine policies. R0 and R1 bound the space. R3 and R8 are negative controls, because they ignore feasibility and confidence respectively. R5 and R7 isolate single stages. R6 reads difficulty and confidence from the S1 call itself, at no extra cost. R4 uses a learned difficulty stage.

**Table 4. Routing policies.**

| Policy | Definition | Tests |
|---|---|---|
| R0 | always S2 | quality and cost upper bound |
| R1 | always S1 (violations pay the retry tax) | cost lower bound; FVR upper bound |
| R3 | difficulty gate only | feasibility-blind escalation |
| R4 | HARP with learned difficulty | heuristic against learned difficulty |
| R5 | admissibility and confidence only | the confidence gate alone |
| R6 | HARP with signals at zero marginal cost | cost of the rule itself |
| R7 | admissibility only | the contract gate alone |
| R8 | admissibility and difficulty, no confidence | contribution of the confidence stage |

**Two-pass design.** Pass A runs every mechanism on every item and contract, and logs answer, confidence, cost, latency and failure class. Pass B replays every router over the pass-A log, so that routers never trigger new calls and are compared on identical outcomes. A feasibility violation is logged as a rejected S1 attempt plus a forced retry on S2. A deferral is logged as an S1 attempt followed by an S2 call, and is not counted as a violation.

**Reported metrics.** For each router the protocol reports accuracy on the test split, routing accuracy (Section 3), accepted-error count, latency (median and 95th percentile), true cost including the retry tax, FVR, and the reliability of the S1 confidence (expected calibration error with eight bins). For reliability, the outcome of a call is a failure if the provider returns an error or an invalid output. Failures are counted separately, so that they cannot be silently scored as wrong answers.

**Acceptance rule.** Before the comparison is run, the protocol specifies that an adaptive policy is considered to preserve task performance if Q(S2) − Q(r) ≤ ε with ε = 0.05 on the label-only traffic, and that it reduces overhead if its true cost is lower than R0 by a margin reported with a bootstrap interval over items. These rules are fixed here so that the outcome is not chosen after the fact.

**Hypotheses.** H1: any router that applies the contract gate has FVR = 0. H2: on label-only traffic, the confidence gate preserves quality within ε while reducing cost. H3: the hybrid composition retains the quality of S2 on explanation contracts at lower cost than S2-only. H4: ungated difficulty routing (R3) produces a retry tax large enough to change its ranking under the utility in Section 3.

## 7 Results

### 7.1 Measurement status

Table 5 states what has been measured, what has been run only in part, and what has not been run. The distinction matters for the interpretation of every figure in this section.

**Table 5. Status of each component at the time of writing.**

| Component | Status | Where reported |
|---|---|---|
| Routing rules (HARP, gated hybrid, application) | implemented; offline checks run | Section 7.2 |
| Typed S1 stand-in (naive Bayes) | trained on the benchmark train split; measured on the test split | Section 7.3, Figure 2 |
| Jev (typed S1 model) | one small decision call to check the account balance and request format; no benchmark run | not reported |
| Live LLM System 2 (Gemini) | one smoke run on 12 test items under three contracts; the usage ledger records HTTP 503 responses for most calls | Section 7.4 |
| Mock S2 pipeline run | a pipeline check with simulated S2 profiles; not evidence about any model | not reported |
| Full three-way comparison on the benchmark | not run | example figures only (Section 7.5) |
| Authors' own labelled dataset | not yet supplied | not reported |

### 7.2 Offline routing checks

The checks in this section involve no model calls. They test the routing rules on fixed items, and they report the proportion of items whose route matches a reference route written from a labelling specification. The reference routes were written by the authors, not by an external annotator, so these numbers measure internal consistency and not task accuracy.

**Routing rule, first version (HARP, ungated).** On the benchmark test split (n = 729 item-contract rows across the three contracts), the routing accuracy was 0.513. The rule sent 93 rows that should have gone to S1 to S2, and 19 rows that should have gone to S2 to S1. On the 81 hand-written routing prompts, the routing accuracy was 0.704.

**Gated hybrid, second version.** For explanation rows on the benchmark test split (n = 243), the gated hybrid reached a routing accuracy of 0.704, with 19 rows wrongly sent to hybrid (all multi-hop items) and 53 missed hybrid rows. The decision accuracy of the S1 label on the 70 rows routed to hybrid was 0.786. On 30 hand-written prompts, the routing accuracy was 0.500.

**Domain-gated hybrid, third version.** A third version restricted the hybrid route to the families in which S1 is trained (sentiment, intent and NLI). On the benchmark, the routing accuracy rose to 0.782, with no rows wrongly sent to hybrid. On the hand-written prompts it fell to 0.467, because the domain gate sent nine closed prompts from outside the S1 domains to S2 (seven hand-written hybrid rows were missed). The decision-plus-explanation subset of the hand-written prompts fell from 0.682 to 0.273 in routing accuracy. This regression is the main reason the third version should not be read as an improvement on the hand-written set.

**Caveat on the sequence.** The second and third versions were defined after the first version's results were seen, and the third after the second's errors were seen. All three were evaluated on the same test split. The reported gains are therefore optimistic, and they are not held-out estimates. A correct estimate requires new items, labelled by someone other than the authors, which is part of the plan in Section 9.

**Table 6. Offline routing checks (no model calls). Labels are the authors' reference routes.**

| Check | Version | Items | Routing accuracy | Wrongly sent to hybrid | Missed hybrid |
|---|---|---|---|---|---|
| Benchmark, all rows | HARP, first | 729 rows | 0.513 | — | — |
| Benchmark, explanation rows | gated, second | 243 | 0.704 | 19 | 53 |
| Benchmark, explanation rows | domain-gated, third | 243 | 0.782 | 0 | 53 |
| Hand-written prompts | HARP, first | 81 | 0.704 | — | — |
| Hand-written prompts | gated, second | 30 | 0.500 | 8 | 7 |
| Hand-written prompts | domain-gated, third | 30 | 0.467 | 0 | 7 |

### 7.3 Accuracy of the stand-in typed model

The routing checks depend on how accurate and how well calibrated the S1 label is. Figure 2 reports the label accuracy of the stand-in on the label-only test rows, by family, together with its mean confidence. The stand-in has an expected calibration error of 0.094 (eight bins) on the test split. Its accuracy is high on sentiment and intent, where its training data are closest to the test items, and close to chance on factoid, NLI and math. Its low confidence on those families is what lets the confidence gate defer them, but the same stand-in also produced confident errors in the application (Section 8). The stand-in's accuracy is a property of the stand-in, not of the typed model under study.

![Label accuracy and mean confidence of the stand-in typed model by family, on the label-only test rows (benchmark v0.2, n = 243 test items across families). The accuracy values are measured; the stand-in was trained on the train split.](figures/fig03_s1_family_accuracy.png)

### 7.4 Sweep of the confidence threshold

Figure 3 shows how routing accuracy and the share of hybrid routes with a wrong S1 label change with the confidence threshold τ_c. The sweep was run on the same test split as Section 7.2, so it is exploratory. Routing accuracy rises from 0.782 to 0.992 as τ_c falls from 0.65 to 0.20 on the benchmark. Over the same range, the share of hybrid routes with a wrong S1 label rises from 7 of 51 to 42 of 102. A router that is judged only by routing accuracy would prefer the lowest threshold, but that threshold accepts the most incorrect labels. For this reason, the paper reports routing accuracy only together with accepted errors.

![Routing accuracy (blue) and the share of HYBRID routes with a wrong S1 label (red) against the confidence threshold τ_c, on the benchmark test items (left) and the hand-written prompts (right). Values are measured by the offline checks of Section 7.2; the sweep is exploratory on the same split.](figures/fig02_threshold_sweep.png)

The hand-written set shows the same direction. On its 30 prompts, the routing accuracy rises from 0.467 to 0.700 as τ_c falls to 0.20, while the number of accepted S1 errors rises from 2 of 4 to 6 of 11. The hand-written set is small, and the sweep does not change the conclusion that the threshold trades routing accuracy for label accuracy.

### 7.5 Live smoke run and reliability

A single live smoke run was made against a generative S2 model (a cheap and a frontier Gemini model through an OpenAI-compatible endpoint) on 24 items (12 train, 12 test), each under three contracts. The run was intended to test the request path, not to measure accuracy. Its summary table reports quality values, but the test split contains only two items per family, and the usage ledger records a high share of HTTP 503 (service unavailable) responses against the number of reserved calls. Of the 124 usage-ledger entries across all recorded runs, 62 are call reservations, 50 record an HTTP 503 response and 12 record a successful response. With so few answered calls, its quality values cannot be interpreted and are not reported. The run does show that reliability has to be measured as its own outcome. A router that sends items to a service that fails under load has a cost that quality-and-price plots do not show.

### 7.6 Example figures for the pending comparison

The full comparison (Section 6) has not been run on the authors' data. The figures below show the layout that the results will use. They are **examples**: the values are synthetic and carry no information about any model, router or dataset. Each figure has a red banner that says so. They are included so that the analysis plan can be read as a set of figures, and they must be replaced by measured figures before any conclusion is drawn.

Figure 4 is the cost-quality frontier with one point per policy (R0 to R8), which is the usual first plot. Figure 5 shows the feasibility-violation rate and the retry tax for each policy. Figure 6 decomposes the true cost of a policy into S1 attempts, forced retries and deferrals. Figure 7 maps the fast-sufficiency routeability ρ_ε by family and hop depth. Figure 8 is the reliability diagram of the S1 confidence. Figure 9 gives the latency distributions as empirical cumulative distribution functions. Figure 10 is the template for the three-way comparison of Jev-only, LLM-only and adaptive routing on accuracy, cost and latency.

![EXAMPLE. Cost-quality frontier with one point per policy. Synthetic positions; not a result.](figures/example01_cost_quality_frontier.png)

![EXAMPLE. Feasibility-violation rate (red) and retry tax (purple) by policy. Synthetic values; not a result.](figures/example02_violations_retry_tax.png)

![EXAMPLE. Decomposition of the true cost of a policy into S1 attempts, forced retries and deferrals. Synthetic values; not a result.](figures/example03_retry_tax_waterfall.png)

![EXAMPLE. Fast-sufficiency routeability ρ_ε by family and hop depth. Synthetic values; not a result.](figures/example04_fast_sufficiency_map.png)

![EXAMPLE. Reliability diagram of the S1 confidence. Synthetic curve; not a result.](figures/example05_reliability_diagram.png)

![EXAMPLE. Latency empirical cumulative distribution functions for three mechanisms. Synthetic samples; not a result.](figures/example06_latency_ecdf.png)

![EXAMPLE. Template for the three-way comparison of Jev-only, LLM-only and adaptive routing. Synthetic values; not a result.](figures/example07_three_way_comparison.png)

### 7.7 Headline results (placeholders)

The results that the paper must eventually report are listed in Table 7 with blank cells. No value is entered until it has been measured on the benchmark or the authors' dataset under the protocol of Section 6.

**Table 7. Headline results to be filled from the full evaluation. Blank cells are not results.**

| Quantity | Jev-only | LLM-only | Adaptive (HARP) |
|---|---|---|---|
| Accuracy on label-only traffic | [X] | [X] | [X] |
| Quality retention relative to LLM-only (%) | — | 100 | [X] |
| Routing accuracy (with accepted errors) | — | — | [X] |
| True cost per 1k decisions, including retry tax | [X] | [X] | [X] |
| Median and 95th-percentile latency (ms) | [X] | [X] | [X] |
| Feasibility-violation rate | [X] | — | [X] |
| Failure rate (provider errors) | [X] | [X] | [X] |

## 8 Failure Analysis

We define six failure classes for analysis. F1 is a feasibility violation: an item routed to a system that cannot express the required output. F2 is an accepted wrong answer: the S1 label is taken and is wrong. F3 is an unnecessary escalation, where an item S1 could serve goes to S2. F4 is a mis-routed explanation, in which the explanation requirement changed the route incorrectly. F5 is a coverage failure, in which an out-of-scope query is forced into an in-scope label. F6 is a seam error, in which a hybrid output is wrong because of the hand-off between the two systems. The offline checks and one application test produced the following observed cases.

**Table 8. Observed failure cases and their status.**

| Class | Observed case | Evidence | Status |
|---|---|---|---|
| F4 | Judgement items with an explanation request were routed to hybrid (8 of 8) | second version, hand-written set | fixed by the domain gate in the third version |
| F4 | Multi-hop explanation items were routed to hybrid (19 items) | second version, benchmark | fixed by the domain gate in the third version |
| F3 and F4 | The domain gate sent nine non-domain closed prompts to S2 and cut hand-written decision-plus-explanation routing accuracy from 0.682 to 0.273 | third version, hand-written set | open; the gate trades false hybrid routes for missed ones |
| F2 | At τ_c = 0.65, 7 of 51 hybrid routes carry a wrong S1 label; at τ_c = 0.20, 42 of 102 do | threshold sweep | open; routing accuracy hides this error |
| F2 | The stand-in labelled a clearly positive review as negative, with confidence 0.77 to 0.86 | application test | open; confidence is not calibrated for this domain |
| F3 | A single line that mixes a closed question and a generation request receives one route | application design | known limit; put the requests on separate lines |
| — | Provider errors: 50 HTTP 503 responses against 62 reserved calls in the usage ledger | smoke run | open; reliability must be measured separately |
| F6 | Hybrid outputs were not evaluated for seam errors | — | not measured |

Two of these cases deserve comment. The first is the domain gate. Restricting hybrid routing to the families in which S1 is trained removed the false hybrid routes, but it also removed many correct ones on the hand-written set, so it trades one error for another. The second is the calibration failure. A confident wrong label on a simple sentence is the case the confidence gate is designed to catch, and it was not caught, because the stand-in's confidence is not calibrated outside its training distribution. Both cases argue that the routing rule cannot be evaluated without items that the authors did not write and a typed model whose calibration has been measured on the target domain.

## 9 Discussion

**What the offline checks support.** The offline checks support three narrow statements. First, the admissibility gate prevents the violation class that generative-only routing cannot observe, because the gate is a check on the declared contract. Second, the confidence threshold controls a trade-off between routing accuracy and the number of accepted wrong labels, and routing accuracy by itself favours a permissive threshold. Third, a routing rule that is tuned on one set of items can look better on that set and worse on hand-written items, so the evaluation must use items that were not used to tune it.

**What the offline checks do not support.** They do not support any claim about quality retention, cost reduction or latency for a live typed model, because no such model has been run on the benchmark. They do not show that adaptive routing reduces overhead without significant degradation under any task condition. The research question remains open.

**Where the evaluation should look.** The conditions under which routing to a typed model is most likely to succeed are the ones the benchmark design isolates: label-only traffic with a fixed, enumerable answer space; high in-domain accuracy with calibrated confidence; and low hop depth. The conditions under which it is most likely to fail are the ones Section 8 records: out-of-domain items, free-text outputs that the typed model cannot emit, and miscalibrated confidence. The planned comparison is designed to measure how the boundary between these conditions moves when the typed model is replaced, and whether the boundary is stable across families.

**Economics.** The arithmetic of routing depends on the price ratio between the two systems and on the share of traffic that the typed model can serve. Published price points show that the ratio can be large {@typesafe+datacamp}, but the price of an admissible request is only part of the cost. The retry tax, the deferral cost and the latency of a failed call all enter the total. For this reason the paper reports the true cost with the retry tax included, and does not report a headline saving without it.

## 10 Limitations and Threats to Validity

1. **No typed model was evaluated on the benchmark.** The stand-in is a naive Bayes classifier, and the results of Section 7.3 describe it, not the typed model under study. Jev was used once, for a balance and request check.
2. **The reference routes were written by the authors.** The routing accuracies in Section 7.2 measure agreement with the authors' specification. They are not accuracy on an external annotation.
3. **Second and third routing versions were tuned on the test split.** The reported gains are optimistic, and the sweep is exploratory.
4. **The live smoke run is not interpretable as a result.** Its sample is 12 test items, and most calls failed with HTTP 503.
5. **The benchmark items come from public datasets, and their licences vary.** Some items may appear in model training data; no contamination check has been run.
6. **The endpoint used for the Jev access check is documented at jev-ai.pro {@jevdocs}.** That documentation was used for the request format and the usage rules. The official TypeSafe documentation was not used for any call. The provenance of the jev-ai.pro endpoint relative to TypeSafe was not established here.
7. **Single seed and no confidence intervals.** The bootstrap protocol is specified (Section 6) but not yet run on the outcomes.
8. **Judged scoring of free text is not reported**, because judge bias has not been measured.
9. **Utility weights are application parameters.** We report sweeps rather than optima, and the weights used in Section 3 encode one operating point.
10. **Vendor figures.** The latency and price figures for the typed model are the vendor's and are cited as such.

## 11 Conclusion

Routing between a typed System-1 model and a generative System-2 model is not routing between two generative models with different labels. The feasible set changes with the output contract, so a router can be wrong in kind as well as in degree. This paper defines the feasibility-violation rate, prices it through the retry tax, and builds a benchmark whose paired contracts make it measurable while holding the prompt fixed. It gives a lexicographic routing rule, a hybrid composition, and offline checks of both, with the limits of those checks stated. It also states the evaluation protocol that would answer the research question, with the acceptance rules fixed in advance. The headline results of that evaluation are placeholders in this version. When they are measured on the authors' labelled data with a live typed model and a live language model, the paper's answer to the research question will rest on those measurements.

## Declarations

**Funding:** [To be completed by the authors.]

**Competing interests:** [To be completed by the authors.]

**Data availability:** The benchmark items are derived from public datasets, whose licences are listed in the release. The authors' own labelled dataset is not included in this version. [To be completed by the authors.]

**Code availability:** The routing harness, benchmark construction code and interactive routing application are part of the authors' project. [Repository link to be added.]

**Ethics:** The study involves no human participants.

**AI assistance:** Large language models were used as programming and drafting assistants. All results were produced by the authors' code, and all cited sources were checked against their original records. [Authors to confirm the wording of this statement.]

## References
