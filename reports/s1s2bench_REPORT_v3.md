# Experimental report: baseline vs final routing model (v3, leak-free)

Expenditure: ₹0. No paid API, Jev or cloud call was made in this work. Only local compute and the free-tier answers already stored in `logs/pilot_live_log.jsonl` were used.

## 1. What changed and why
1. **Leakage removed.** The v2 stand-in was trained on pool rows that matched 51 held-out prompts, and SNLI premises repeat across items. Groups touching the held-out set are now removed from training (37 training-split items, 184 pool rows). See `logs/leak_audit.md`.
2. **Dev-only selection.** Six candidate model families per item type were compared by grouped 5-fold CV on dev data (`logs/s1_selection.md`). The held-out set was not used.
3. **Calibrated confidence.** A Platt calibrator maps raw scores to P(correct), fitted on out-of-fold dev predictions.
4. **Nested thresholds.** Routing thresholds are chosen inside outer folds of the held-out set. No item selects its own threshold.
5. **Paired statistics.** Differences against always-S2 use paired bootstrap intervals.

## 2. Baseline vs final (243 held-out items, label-only traffic)

| system | routed accuracy [95% CI] | S2 share | difference vs always-S2 [95% CI] |
|---|---|---|---|
| Baseline: always-S2 (cheap LLM) | 0.844 [0.798, 0.889] | 1.000 | 0 |
| Baseline: always-S1 (typed stand-in) | 0.453 [0.391, 0.514] | 0.000 | −39.1 [−47.3, −30.9] points |
| Earlier HARP (leaky, not valid) | 0.494 | 0.81 | not valid; S1 trained on test-overlapping data |
| Earlier confidence gate (leaky, not valid) | 0.831 | 0.71 | not valid |
| **Final: HARP-v3 (per-family calibrated, nested)** | **0.848 [0.802, 0.893]** | **0.881** | **+0.4 [−2.5, +3.3] points** |
| Final: global confidence threshold | 0.860 [0.815, 0.901] | 0.930 | +1.6 [−0.4, +3.7] points |
| Final: legacy HARP rule with calibrated confidence | 0.840 [0.790, 0.889] | 0.807 | −0.4 [−4.1, +3.3] points |
| Oracle (upper bound, not a policy) | 0.942 [0.914, 0.971] | 0.547 | — |

## 3. The 80% target
- Held-out routed accuracy of the final model is 0.848, so the point estimate clears 80%. The lower 95% bound is 0.802, which is at the target.
- The baseline always-S2 already gives 0.844. The target therefore does not separate routing from no routing on this benchmark.
- The honest result is: routing kept accuracy within about 2.5 points of always-S2 while calling S2 on 88% of items.

## 4. What the final model is and is not
- It is a trained bag-of-words System-1 per family (intent: linear SVM; sentiment: naive Bayes; NLI and multi-hop: logistic regression; MCQ families: logistic matchers). It is not Jev.
- System-1 is useful only for intent (23 of 31 intent items routed; 20 correct). It is near chance on factoid and math, and it is weaker than the cheap LLM on NLI, sentiment and multi-hop.
- Intervals cover items only, not repeated runs.

## 5. Limitations and threats (summary)
- 243 held-out items; per-family counts 31 to 63.
- One cheap LLM, label-only contract; no S2 answers for the other two contracts.
- Family label supplied by the dataset; no domain detector.
- Benchmark artefacts in the MCQ distractors; public-source contamination not checked.
- Free-tier S2 returned HTTP 503 on 5% of calls; counted as wrong.
- Hybrid explanation run used v2 labels; not re-run.
- Two references (Kahneman 2011, Wason 1966) not verified against a primary source.

## 6. Checklist
| item | status |
|---|---|
| Leakage audit and removal | done (`logs/leak_audit.md`) |
| Grouped held-out protocol | done |
| System-1 model comparison by CV on dev data | done (NB, LR, linear SVM; 6 families) |
| Calibration of confidence | done (held-out ECE 0.048, Brier 0.191) |
| Per-family vs global thresholds | done (nested CV) |
| Difficulty-gate ablation | done (H3 vs H3d) |
| Admissibility gate | done offline (violations per contract); inactive on label-only traffic |
| Paired statistics vs baseline | done (`logs/route_v3_paired.md`) |
| Hybrid decision preservation | verified by construction; explanation availability 49/51 on v2 run; not re-run on clean labels |
| Fresh held-out S2 evaluation | not done (needs new free-tier calls; quota resets daily) |
| Jev measurement | not done (no free access) |
| Manuscript updated with v3 numbers | done (abstract, §6–§11, figures, Table 5–8) |
| Manuscript text checked for placeholders | done (`placeholders [X]: 0`) |
| All references verified | not done: 71 cited; two flagged |
| PDF version | not produced (no free converter installed in this environment; the DOCX can be saved as PDF in Word or LibreOffice) |
| Requirements file, reproduction guide | done (`requirements.txt`, `REPRODUCE_v3.md`) |
| README updated | pending (see README v3 section) |
