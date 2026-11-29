# EXPERIMENT_REPRODUCIBILITY.md — what was run, with what inputs, and what it cost

## 1. Spend and model use (₹0 target)

| Item | Record | Status |
|---|---|---|
| Cheap LLM (`gemini-3.1-flash-lite`, Google AI Studio free tier) | 716 usage-ledger entries across the project; the code cap is 300 per day | Within the free tier. No billing account in use (per the project notes). Failed calls count toward the quota. |
| Frontier LLM (`gemini-3.8-flash`) | 3 attempts on 2026-10-22, **all HTTP 503**, no output | No successful call. Within the 15/day cap. Nothing billed. |
| Pro models | Never called (no free quota) | Not used. |
| **Jev (TypeSafe)** | **1 call on 2026-10-22**, logged after the fact as "pre-guard decision call (billing example), 310 input tokens" | **Not part of any result.** Whether it consumed account credit is unknown from the sandbox. **Check the Jev balance.** |
| Local models | None. No GPU, no torch, no local LLM weights. | — |
| Offline scripts (all of `route_v3`, `paired_diff`, `violations_offline`, `distractor_audit`, `provenance_v4`, `analysis_v4`, `fig_v3`, `s1_v3`, `s1_baselines_dev`, `verify_results`) | No network and no model calls | Reproducible from files. |

**Total realised spend: none recorded in the sandbox ledgers (₹0 for the free-tier calls), with one open item: the single Jev call.**

## 2. Cost figures in the paper are estimates

Per-call S2 cost = logged prompt tokens × $0.25 per million + logged completion tokens × $1.50 per million (the cheap-model profile in `llm_adapters.py`). Checked against the logged `cost_usd`, e.g. 127 × 0.25e-6 + 5 × 1.50e-6 = 3.925e-5 (logged value 3.925e-05).

These are list-price estimates, not invoices. The free tier charged nothing. The `llm_adapters.py` docstring still lists $0.10 / $0.40, which is a stale default and does not match the profile used (see PROJECT_AUDIT §5, item 3). The "Oct-2026 verified prices" comment has no recorded source, so the price should be re-verified before submission.

Local S1 is zero per call in the cost column. This is not zero in hardware or energy, and the paper says so.

## 3. Pipeline, inputs, outputs

| Step | Script | Inputs | Outputs | Random seed | Runtime (sandbox) |
|---|---|---|---|---|---|
| 1. Benchmark construction (frozen; not re-run) | `collect_data.py` | `data/raw/` cache | `data/bench_v02_items.jsonl` | — | — |
| 2. Provenance audit | `provenance_v4.py` | items | `data/bench_v02_items_provenance.jsonl`, `logs/provenance_audit.{md,json}` | none | seconds |
| 3. Leakage-controlled split | `clean_protocol.py` | items, pool | `logs/leak_audit.md`, `logs/clean_split_manifest.json` | deterministic hashing (`fold_of`) | seconds |
| 4. S1 selection (dev only, grouped 5-fold) | `s1_v3.py` (`run_selection`) | dev and pool rows | `logs/s1_selection.{json,md}` | deterministic solvers | minutes |
| 5. S1 dev baselines (new, audit v5) | `s1_baselines_dev.py` | dev rows, same folds | `logs/s1_baselines_dev.{md,json}` | deterministic; latency timing varies | ~65 s |
| 6. Routing evaluation (nested CV, held-out 243) | `route_v3.py` | frozen S1, cached S2 answers (`logs/pilot_live_log.jsonl`) | `logs/route_v3.json`, `route_v3_rows.jsonl`, `route_v3_summary.md` | bootstrap seed 0, 2,000 resamples for Table 6 CIs; S1 timing varies | ~2 min |
| 7. Paired bootstrap vs always-S2 | `paired_diff.py` | `route_v3_rows.jsonl` | `logs/route_v3_paired.{md,json}` | `random.seed(0)`, 5,000 resamples (Table 7) | seconds |
| 8. Offline feasibility violations | `violations_offline.py` | v3 confidence rows | `logs/violations_offline.{json,md}` | none | seconds |
| 9. Distractor diagnostics | `distractor_audit.py` | dev MCQ | `logs/distractor_audit.md` | none | seconds |
| 10. Figures and CSVs (v4, 12 figures) | `analysis_v4.py` | route rows, provenance, held-out table | `paper/figures/v4/*.{png,pdf}`, `logs/v4_csv/*.csv`, `logs/v4_analysis_summary.md` | bootstrap `RNG_SEED`, 5,000 resamples | ~2 min |
| 11. v3 figures | `fig_v3.py` | route rows | `paper/figures/v3_fig_*.png` | none | seconds |
| 12. Independent verification (new, audit v5) | `verify_results.py` | all of the above | `logs/RESULTS_VERIFICATION.csv` | numpy seed 12345, 10,000 resamples; exact McNemar | ~1 s |
| 13. Manuscript DOCX | `paper/build_docx.py` | `paper/paper_src.md`, `paper/refs.py` | `paper/S1S2_routing_paper.docx`, `paper/references.bib` | — | seconds |
| 14. Manuscript PDF (new, audit v5) | `paper/build_pdf.py` | same | `paper/S1S2_routing_paper.pdf` | — | seconds |

Steps 2–4 and 6–12 make no network or model calls.

## 4. Protocol

- **Held-out set** (243 items, the original test split, filtered only for leakage: no held-out item was removed).
- **Dev set** (3,119 rows, 2,505 groups) = original training items not overlapping held-out groups, plus the pool rows not overlapping held-out.
- **S1 selection** on dev only, by grouped out-of-fold macro-F1 with accuracy as tie-break. The held-out set is not read.
- **Thresholds** for routing (R5, H1, H3, H3d) are chosen by **nested CV on the held-out set**, because S2 answers exist only for the held-out items. This is the main methodological limitation: thresholds are not chosen on a separate validation set. The paper states this.
- **Frozen final evaluation**: the S1 model is frozen before routing evaluation. The held-out set has not been used to re-select S1 at any point in this audit.
- **Costs and latency**: S2 latency = logged wall-clock time of each recorded call; S1 latency = local compute, timed per family batch (`route_v3`) or per item (`analysis_v4`, Figure 9). The two instruments differ and the paper says so.

## 5. Measurements that changed in this audit

| Quantity | Before | After | Reason |
|---|---|---|---|
| H1 cost per 1,000 | 0.0175 | 0.0174 | Four-decimal rounding of the recomputed value (0.01740–0.01745). Paper table corrected. |
| R1 always-S1 latency p50/p95 (ms) | 0.3 / 1.2 | 0.4 / 1.3 | Wall-clock noise on rerun. All other fields identical. |
| Missed and unnecessary escalation counts; accuracies; S2 shares; routes; paired differences | — | unchanged | Verified after the difficulty-term fix (see CHANGELOG). |

## 6. Verification summary

`RESULTS_VERIFICATION.csv` lists 56 claims. 51 match the recomputation (39 verified, 7 within rounding (corrected from 6 at the final audit, which re-counted `RESULTS_VERIFICATION.csv`), 5 point estimates whose bootstrap intervals differ slightly in method, e.g. R5 lower bound 0.0 against −0.4). Five are new (McNemar exact p-values, not previously in the manuscript). None is unresolved.

Key confirmed numbers: held-out n = 243; S1 110/243 = 0.453; always-S2 0.844; HARP-v3 (H3) 0.848 at S2 share 0.881; H3d 0.852 at 0.885; R5 0.860 at 0.930; oracle 0.942 (upper bound, not a policy); ECE 0.048; Brier 0.191; paired H3 +0.4 pp [−2.5, +3.3]; R5 +1.6 pp (exact McNemar p = 0.22).

## 7. What cannot be reproduced

- **Live S2 answers.** Stored answers are the source of truth. Re-querying the Gemini endpoint would give different outputs and would use free-tier quota.
- **Jev.** Not measured; one unexplained call (see §1).
- **Clean hybrid explanation quality.** Not re-run and not scored.
- **Latency values** will differ on other hardware. The paper reports sandbox values.

## 8. Known gaps in the experimental design

1. No separate validation split for S2 answers (thresholds chosen on held-out by nested CV).
2. Small held-out cells (12–63 items per family and source).
3. Single S2 model (the cheap Gemini profile). No frontier-model results.
4. Single S1 stand-in (bag-of-words), not Jev. Results do not transfer to Jev.
5. No human-written or AI-generated prompts, so generator bias is untested.
6. Benchmark artifacts (Section 3 of DATA_AUDIT.md) inflate some family-level numbers (math).
7. Hybrid composition: pilot only.
