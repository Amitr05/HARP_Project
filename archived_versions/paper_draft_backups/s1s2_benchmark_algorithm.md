# S1S2-Bench — Benchmarking Algorithm, Metric Formulas, and Figure Plan

Companion to `s1s2_paper_draft.md` (§3–7 will be written from this) and plan doc §12. This file is the *measurement* spec: the algorithm that produces every number, the formula behind every metric, and the complete graph plan (25 figures), each specified so it can be plotted directly once data exists.

---

## Part I — The benchmarking algorithm

### 1. Objects

- **Task instance** z = (x, κ, y*): prompt x, output contract κ (required output type + answer space Y_κ + coverage/OOS requirement), gold answer y*.
- **Mechanisms**
  - **S1**: typed decision model (Jev; later: fine-tuned encoder stand-in). Input x → value in K = {Choice, Score, Noul} + calibrated confidence p̂₁.
  - **S2**: generative LLM (one cheap, one frontier). Input x → free text y*.
  - **H**: hybrid policies H1/H2/H3 (plan §12.4).
- **Routers** r ∈ {R0…R8} incl. HARP (plan §12.3) and R6 = Jev-as-router.
- **Parameters** θ(z) = contract layer c1–c5, content layer d1–d7, risk layer r1–r3, runtime layer p1–p3 (plan §12.1).

### 2. The algorithm (what the harness executes per item)

1. **Materialise contract.** Render z under each contract condition κ ∈ {label-only, label+rationale, free-form} (paired-contract trick). Each (z, κ) is a separate evaluation row.
2. **Run every mechanism** m ∈ {S1, S2-cheap, S2-frontier, H1, H2, H3} with 3–5 repeats (temperature-controlled), recording output, raw confidence, wall-clock latency, token counts, and USD cost at published prices.
3. **Validate output** against κ: in-schema? answer in Y_κ? exact match / F1 / judged score → Q(m, z, κ) ∈ [0,1].
4. **Compute per-item oracle**: o(z,κ) = argmax_{m ∈ A(z,κ)} U(m,z,κ); ties → cheaper mechanism. A(z,κ) = feasible set (S1 excluded when contract inadmissible).
5. **Run each router** r(z,κ) → route decision; log decision, signals used, and whether it matches the oracle route.
6. **Aggregate** per metric formulas (Part II) × per cell × per task family; bootstrap CIs (Part III).
7. **Failure-log**: every item tagged with one of 6 failure classes (§Part V).

### 3. Cost and latency accounting

- Cost: USD per call = (input_tokens × p_in + output_tokens × p_out) at the provider's published price sheet (Jev: $0.042/M input, output free [56]).
- Latency: wall-clock end-to-end per call; report p50, p95, mean; hybrid policies report the *sum* of their stage latencies.
- **Retry tax accounting (novel):** when a router sends an inadmissible item to S1 and the validator rejects it, the harness *forces a retry on S2* and attributes (C_S2 + L_S2) to the router. This is the difference between nominal and true cost.

---

## Part II — Metric formulas (what every graph plots)

Let n items, quality Q ∈ [0,1], cost C (USD per 1k queries), latency L (ms), risk R ∈ {0,1} (item flagged high-stakes), weights λ, μ, ν.

**(M1) Utility.** U(m,z) = Q(m,z) − λ·C_norm(m,z) − μ·L_norm(m,z) − ν·Risk(m,z).
**(M2) Oracle.** o(z) = argmax_{m ∈ A(z)} U(m,z); tie → cheaper.
**(M3) Regret.** Regret(r) = (1/n) Σ_z [ U(o(z),z) − U(r(z),z) ].
**(M4) Routing accuracy.** RA(r) = (1/n) Σ_z 1[ r(z) = o(z) ].
**(M5) Feasibility-violation rate (novel).** FVR(r) = (1/n) Σ_z 1[ r(z) = S1 ∧ κ(z) ⊄ K ].
**(M6) Retry tax (novel).** RT(r) = FVR(r) · ( C(S2) + μ·L_norm(S2) ) — expected per-query penalty.
**(M7) True cost (novel).** C_true(r) = C_nominal(r) + RT(r).
**(M8) Quality retention.** QR(r) = Q(r) / Q(S2-frontier only).
**(M9) Cost reduction.** CR(r) = 1 − C_true(r) / C(S2-frontier only).
**(M10) Fast-sufficiency set.** F_ε = { z : Q(S1,z) ≥ Q(S2,z) − ε }; **routeability** ρ_ε(cell) = E[1(z ∈ F_ε)] per cell → heatmap.
**(M11) Over/under-escalation.** OE(r) = P(route = S2 | z ∈ F_ε); UE(r) = P(route = S1 | z ∉ F_ε).
**(M12) Calibration.** ECE and Brier of p̂₁ against correctness; deferral AUROC = AUROC(p̂₁, correct).
**(M13) Consistency.** Repeat agreement = P(same answer across 3–5 runs).
**(M14) Latency percentiles.** p50, p95 per mechanism and per router (router = routed latency incl. retry tax).
**(M15) Win rate.** WR(m1 > m2) = P(U(m1,z) > U(m2,z)) pairwise → matrix.

---

## Part III — Statistical protocol

- **Paired bootstrap** over items: 10,000 resamples, 95% CIs on every metric difference (same resampled indices across mechanisms — this is why per-item logs matter).
- **Significance:** McNemar for accuracy differences on shared items; report effect sizes alongside p-values.
- **Power (design target):** with ~200 items/cell, detectable effect at α=0.05, power 0.8 is ≈ 5–6 pp on paired accuracy (McNemar, discordant-pair rate ~0.2) — enough to detect the quality-retention claims, not fine deltas; the 12–16-cell design (2.4k–3.2k items) is the mitigation.
- **Multiple comparisons:** Holm–Bonferroni over the 8 routers × 6 metrics family.

---

## Part IV — HARP (the router algorithm) — frozen spec

Given z = (x, κ):

1. **Gate.** A(z) = 1[κ ⊆ K]·1[Y_κ enumerable]·1[coverage OK]·1[|x| ≤ W_S1]. If A=0 and κ not decomposable → S2. If decomposable → split into (κ_dec, κ_gen) components (H3).
2. **Difficulty.** d̂(z) = g(θ_content) ∈ [0,1] (LightGBM over d1–d7; ablate with rule-based baseline).
3. **Fast path.** If A=1 and d̂ ≤ τ_d: call S1 in one pass → (answer, p̂₁, sufficiency flag, multi-step flag).
4. **Deferral.** Accept S1 iff p̂₁ ≥ τ_c(stakes); else cascade to S2 (retry-tax event recorded if validator rejects at step 0/3).
5. **Hybrid modes.** H1: S1 typed extraction → S2 generation conditioned on it. H2: S2 reasoning → S1 typed verdict. H3: split contract per component.
6. **Log everything** (signals, decision, outcome) for the FVR/regret analyses.

Special cases under one policy class: pre-routing (skip step 3 call; use d̂ only), pure cascade (always call S1 first), R6 Jev-as-router (the step-3 call *is* the router — zero marginal routing cost).

---

## Part V — Failure taxonomy (6 classes, tagged per item)

1. **F1 Inadmissible-route** (feasibility violation) — routed to a mechanism that cannot express κ.
2. **F2 Competence miss** — admissible but S1 wrong (hard-but-typed).
3. **F3 Over-escalation** — paid S2 for an F_ε item.
4. **F4 Under-escalation** — cheap answer accepted outside F_ε.
5. **F5 Coverage failure** — OOS/label-set gap → confident wrong label.
6. **F6 Pipeline error (hybrid only)** — wrong typed intermediate poisoned the composed answer.

---

## Part VI — Figure plan (25 figures)

Format: **Fig# | type | axes | series | metric(s) | claim it proves.** All figures get 95% bootstrap CIs (error bars/ribbons) except diagrams.

### A. Framing & system (paper §1–3)

| Fig | Type | Axes / content | Series | Metric | Claim |
|---|---|---|---|---|---|
| 1 | System diagram | admissibility → difficulty → confidence pipeline + hybrid paths H1–H3 | — | — | The mechanism at a glance (Figure-1 skim test) |
| 2 | 2×2 quadrant map | difficulty (easy/hard) × admissibility (typed/free) | 4 quadrants with example prompts + what a difficulty-only router does wrong | FVR intuition | Why difficulty alone is insufficient |
| 3 | Decision-flowchart | HARP algorithm boxes (gate→score→call→defer) | — | M4–M7 | The rule in one figure |

### B. Pareto comparisons (the "everything vs everything" core, paper §6)

| Fig | Type | Axes | Series | Metric | Claim |
|---|---|---|---|---|---|
| 4 | Pareto scatter | cost (log, $/1k queries) vs accuracy | S1-only, S2-cheap, S2-frontier, H1, H2, H3, R0–R8, oracle | M8, M9 | Hybrid routers dominate single mechanisms |
| 5 | Pareto scatter (latency) | p50 latency (log) vs accuracy | same as Fig 4 | M14, M8 | The latency side of the trade |
| 6 | 3-D trade | cost vs latency vs accuracy (or parallel-coordinates) | same | M8, M9, M14 | One figure showing all three axes |
| 7 | Budget sweep | allowed $/1k queries vs quality | S2-only, HARP, oracle | M8(M10) | HARP is near-oracle across budgets |

### C. Per-family and per-cell breakdowns (paper §6)

| Fig | Type | Axes | Series | Metric | Claim |
|---|---|---|---|---|---|
| 8 | Grouped bars | task family (x) vs accuracy | S1, S2, H3 | Q | Where each mechanism wins |
| 9 | Grouped bars | task family vs cost per 1k | S1, S2, H3 | C | The price of each family |
| 10 | Latency ECDF | latency (log x) vs cumulative fraction | S1, S2-cheap, S2-frontier | M14 | Distribution, not just medians |
| 11 | Heatmap | hop depth × ambiguity vs ρ_ε | one panel per contract type | M10 | **Fast-sufficiency map** — when a hundredth of the cost suffices |
| 12 | Heatmap | task family × contract type vs FVR | difficulty-only routers | M5 | Where feasibility violations concentrate |

### D. The retry-tax story (the headline finding, paper §6–7)

| Fig | Type | Axes | Series | Metric | Claim |
|---|---|---|---|---|---|
| 13 | Bar | router (x) vs FVR | R0–R8 + naive difficulty router | M5 | Difficulty-only routing violates feasibility at scale |
| 14 | Waterfall | cost breakdown: nominal → +retry tax → true cost | per router | M6, M7 | The tax erases [V]% of headline savings |
| 15 | Line | FVR threshold (traffic mix %) vs true cost saving | HARP vs difficulty-only | M7 | Savings survive (or die) as the workload mixes decision + generation |

### E. Routing quality & thresholds (paper §6)

| Fig | Type | Axes | Series | Metric | Claim |
|---|---|---|---|---|---|
| 16 | Bar | router vs routing accuracy (vs oracle) | R0–R8 | M4 | HARP's decisions match the oracle's |
| 17 | Line | λ (cost weight) vs regret | R0–R8 | M3 | Stability across utility preferences |
| 18 | Line | τ_c sweep: cost (x) vs quality (y), arrows for over/under-escalation | HARP curve + S1/S2 endpoints | M11 | One knob spans the trade-off |

### F. Confidence & calibration (paper §6–7)

| Fig | Type | Axes | Series | Metric | Claim |
|---|---|---|---|---|---|
| 19 | Reliability diagram | confidence bin vs empirical accuracy | S1 (Jev), S2-self-consistency | M12 | Typed model's probabilities are (or aren't) calibrated |
| 20 | Histogram + AUROC | p̂₁ distribution for correct vs wrong; deferral AUROC | S1 | M12 | Confidence separates right from wrong well enough to defer |
| 21 | Bar | repeat count (3–5) vs answer consistency | S1 vs S2 | M13 | Determinism/consistency differences |

### G. Hybrid & ablations (paper §6–7)

| Fig | Type | Axes | Series | Metric | Claim |
|---|---|---|---|---|---|
| 22 | Grouped bars | policy (S2-only, H1, H2, H3) vs accuracy & cost (2 panels) | hybrid modes | Q, C | Which hybrid composition pays |
| 23 | Ablation bars | full HARP vs −admissibility gate vs −difficulty stage vs −confidence stage | 4 bars × (QR, CR, FVR) | M5, M8, M9 | Each stage earns its place |
| 24 | Paired-contract lines | contract type (label / label+rationale / free-form) vs accuracy | S1, S2, H3 | Q | Contract, not capability, decides admissibility errors |
| 25 | Claim-vs-measured | vendor claim vs measured speedup & cost ratio | Jev vs S2-frontier | M14, C | Independent characterisation of a production S1 model |

### H. Failure & case analysis (paper §7)

| Fig | Type | Content | Claim |
|---|---|---|---|
| 26 | Stacked bars / sunburst | 6 failure classes (F1–F6) per mechanism & per router | Where systems actually fail |
| 27 | Win-rate matrix | pairwise WR heatmap (M15) over all mechanisms | Global ranking in one glance |
| 28 | Case-strip | 4 annotated items: 1 F1, 1 F2, 1 F3, 1 F6 with prompts, contracts, outputs | Qualitative grounding |

*28 plots planned; 1–3 are diagrams, 25 are data figures — comfortably "many graphs", all derived from the Part-II formulas so the numbers in text, tables, and figures cannot disagree.*

---

## Part VII — Data-per-figure checklist (what the harness must log)

To draw the plan above without re-runs, every call log row needs:
`item_id, contract_type, task_family, hops, ambiguity, mechanism, router, attempt# (incl. retries), valid_output (bool), quality, confidence, latency_ms, tokens_in/out, usd_cost, oracle_route, router_route, failure_class, flags(p1–p3)`.

This row schema is the single source for Figs 4–28; Fig 1–3 are static diagrams.
