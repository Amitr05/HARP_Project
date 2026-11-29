## 6 Evaluation Protocol

**Leakage found and removed.** The earlier stand-in was trained on the benchmark's training split together with a downloaded training pool. An audit found that 51 held-out prompts also appear, after normalisation, in that pool, and that SNLI premises repeat across items. The earlier held-out numbers were therefore inflated and are not used as evidence. The audit is logged in `logs/leak_audit.md`.

**Grouped split.** The 243 test-split items are the held-out set E. They are the only items for which real cheap-model answers exist (the live pilot), so they are used for all final numbers. The development set T contains the training-split items and pool rows whose groups do not touch E. Removal dropped 37 training-split items and 184 pool rows, leaving 3,119 dev rows (intent 1,705; sentiment 336; NLI 587; multi-hop 187; factoid 160; math 144). A group is a normalised prompt, or for NLI the normalised premise, so all hypotheses of one premise stay on one side.

**Selection on dev only.** System-1 candidates were compared per family by grouped five-fold cross-validation on T: multinomial naive Bayes on counts, logistic regression on TF-IDF features with two regularisation strengths and an optional balanced class weight, and linear SVMs with TF-IDF features. The criterion is out-of-fold macro-F1, with accuracy as tie-break. Each family's confidence is mapped to P(correct) by a Platt calibrator fitted on out-of-fold dev predictions. Held-out items never enter selection or calibration.

**Routing thresholds by nested CV.** S2 correctness exists only on E, so routing thresholds are chosen inside an outer five-fold grouped split of E. For each outer fold the threshold is chosen on the other four folds (maximum routed correct count, ties to fewer S2 calls) and applied to the held-out fold. The reported accuracy is pooled over the five outer folds. Thresholds are never chosen on the rows they are scored on.

**Contract scope.** Real S2 answers exist only for the label-only contract. Routing accuracy is therefore reported for label-only traffic. Feasibility violations on the other two contracts are measured separately from contract types and need no S2 answers.

**Metrics.** Routed accuracy is the fraction of the 243 items whose routed system answers correctly; an S2 failure counts as wrong. Escalation (S2 share) is the fraction of items routed to S2. A missed escalation is an item routed to S1 that S1 gets wrong. An unnecessary escalation is an item routed to S2 that S1 gets right. Intervals are 95% percentile bootstraps over items (2,000 resamples for policy accuracy; 5,000 for paired differences against always-S2). Calibration uses ten equal-width bins (ECE) and the Brier score. Latency is measured: S1 is local compute time, and S2 latency is the pilot's wall-clock time. Cost counts only the S2 API calls, using the pilot's measured token counts and the configured price table; S1 is local and carries no API cost.

**Policies.** The nine policies of Table 4 were reduced to the set below for the clean protocol. R2 to R4 and R6 to R8 were not run under it. R0 always-S2; R1 always-S1; R5 a single global calibrated-confidence threshold; H1 the legacy HARP rule (difficulty at most 0.45 and confidence at least 0.65, with the new calibrated confidence); H3 HARP-v3 (the admissibility gate, which is inactive on label-only traffic, followed by a per-family calibrated threshold); H3d H3 with the difficulty gate added (an ablation); and the oracle, which uses S1 when S1 is correct and S2 otherwise. The oracle is an upper bound and is not a policy. H3 was specified in code before its results were computed. Every variant run is reported.

## 7 Results

### 7.1 Status of each result

- **Measured, held-out:** S1 standalone accuracy and calibration; routing policies on the 243 held-out items, with nested CV; paired differences; per-family accuracy; latency of local S1 and the pilot's S2.
- **Measured offline, no model calls:** feasibility-violation rates per contract (the stand-in cannot express rationale or free-form outputs).
- **Measured earlier, not re-run:** the hybrid explanation run (51 items, free tier). Its S1 labels came from the leaky stand-in, so only the explanation-availability result is reported (Section 7.5).
- **Not measured:** Jev typed model (no free access); S2 retry runs (for the retry-tax panel of Figure 5); graded explanation quality; a fresh held-out S2 set.

### 7.2 System-1 selection on dev data

Table 5 lists the dev-only selection. The selected models are the best out-of-fold macro-F1 candidates in each family. Intent, the family with the most dev data, reaches 0.912 accuracy and 0.779 macro-F1 with a class-balanced linear SVM. Sentiment, NLI, and multi-hop reach 0.66, 0.48, and 0.56 accuracy. The MCQ families are weak: the best factoid candidate scores 0.056, below the 0.25 chance rate for four options, and the best math candidate scores 0.354, only modestly above chance.

**Table 5.** System-1 selection on dev data (grouped 5-fold CV, out-of-fold).

| family | dev rows | selected model | OOF accuracy | OOF macro-F1 |
|---|---|---|---|---|
| intent | 1,705 | linear SVM, TF-IDF, balanced | 0.912 | 0.779 |
| sentiment | 336 | naive Bayes, counts | 0.664 | 0.659 |
| NLI | 587 | logistic regression, TF-IDF, balanced | 0.475 | 0.475 |
| multi-hop | 187 | logistic regression, TF-IDF, balanced | 0.561 | 0.561 |
| factoid (MCQ) | 160 | logistic regression, TF-IDF, C=30 | 0.056 | 0.058 |
| math (MCQ) | 144 | logistic regression, TF-IDF, C=3 | 0.354 | 0.356 |

The factoid result is below chance because of a property of the benchmark, not a fault in the pipeline. In the math items the correct option tends to be the least frequent option across questions, and the factoid distractors have a similar pattern. Simple frequency rules, which learn nothing, score between 0.09 and 0.37 on these items (`logs/distractor_audit.md`). We do not build any such rule into System-1. The learned matcher's below-chance accuracy is reported as measured, and the router is expected to escalate these items.

### 7.3 Held-out System-1 quality and calibration

On the 243 held-out items, the frozen System-1 is correct on 110 of 243 items (0.453). Its per-family accuracy is: intent 0.677, sentiment 0.688, NLI 0.463, multi-hop 0.508, factoid 0.025, math 0.417. Its calibrated confidence is well calibrated on held-out items: ECE 0.048 over ten bins and Brier score 0.191 (`v3_fig_reliability.png`). The calibration is good in aggregate, but it cannot make the MCQ families reliable, because their accuracy is low at every confidence level.

### 7.4 Routing policies on the held-out items

Table 6 gives the main comparison. Every policy is evaluated on the same 243 items with real cheap-model S2 answers. The cheap model is correct on 205 of 243 (0.844). Twelve S2 calls returned HTTP 503 errors and count as wrong.

**Table 6.** Routing on the 243 held-out items (label-only traffic; nested CV for thresholds; 95% bootstrap intervals).

| policy | routed accuracy [95% CI] | S2 share | cost per 1k decisions (USD) | p50 / p95 latency (ms) | missed escalation | unnecessary escalation |
|---|---|---|---|---|---|---|
| R0 always-S2 | 0.844 [0.798, 0.889] | 1.000 | 0.0215 | 4,933 / 14,695 | 0.000 | 0.453 |
| R1 always-S1 | 0.453 [0.391, 0.514] | 0.000 | 0.0000 | 0 / 1 | 0.547 | 0.000 |
| R5 global threshold | 0.860 [0.815, 0.901] | 0.930 | 0.0193 | 4,901 / 14,279 | 0.004 | 0.387 |
| H1 legacy HARP | 0.840 [0.790, 0.889] | 0.807 | 0.0175 | 4,606 / 11,156 | 0.045 | 0.304 |
| **H3 HARP-v3 (per-family)** | **0.848 [0.802, 0.893]** | **0.881** | **0.0180** | **4,789 / 13,202** | **0.025** | **0.358** |
| H3d H3 + difficulty gate | 0.852 [0.807, 0.897] | 0.885 | 0.0181 | 4,789 / 13,202 | 0.021 | 0.358 |
| ORC oracle (upper bound) | 0.942 [0.914, 0.971] | 0.547 | 0.0114 | 1,443 / 10,664 | 0.000 | 0.000 |

Paired differences against always-S2 (Table 7) show that every adaptive policy is within a few points of always-S2. None of the differences is significant in either direction.

**Table 7.** Accuracy difference against always-S2, in percentage points (paired bootstrap, 5,000 resamples).

| policy | difference | 95% CI | items better / worse than R0 |
|---|---|---|---|
| R1 always-S1 | −39.1 | [−47.3, −30.9] | 24 / 119 |
| R5 global threshold | +1.6 | [−0.4, +3.7] | 5 / 1 |
| H1 legacy HARP | −0.4 | [−4.1, +3.3] | 9 / 10 |
| H3 HARP-v3 | +0.4 | [−2.5, +3.3] | 7 / 6 |
| H3d | +0.8 | [−2.1, +3.7] | 7 / 5 |

The 80% accuracy target is met at the point estimate by always-S2 (0.844) and by every adaptive policy except the legacy rule's lower bound. The lower bound of H3 (0.802) sits at the target. This means the target is not a useful test of routing here, because the cheap model alone already clears it. The useful question is how many S2 calls each policy saves at the same accuracy. H3 saves 12 percent of S2 calls, with a paired loss of at most 2.5 points not ruled out. R5 saves 7 percent of calls. The oracle shows the headroom: if S1 were used whenever it is correct, 45 percent of S2 calls would be avoidable.

`v3_fig_frontier.png` plots routed accuracy against S2 share for each policy with 95% intervals, and `v3_fig_per_family.png` gives per-family accuracy. The per-family pattern explains the result. H3 routes 23 of the 31 intent items to S1. S1 is correct on 20 of those 23 (0.870), against 16 of the same 23 for the cheap model. Intent is therefore the one family where the typed model helps. H3 also routes 5 NLI items and 1 multi-hop item to S1. S1 is right on 3 of the 5 NLI items, where the cheap model is right on all 5, and that accounts for H3's small loss on NLI. The policy routes no sentiment, factoid or math items to S1. Their S1 accuracy is too low to beat the cheap model at any confidence the calibrator produced.

### 7.5 Hybrid composition (not re-run)

The earlier hybrid run asked the cheap model for an explanation of the stand-in's label on 51 test items. The run returned 49 explanations; two failed (one HTTP 503, one malformed response). Explanation quality was not scored. The stand-in labels used for those items came from the leaky model, so the S1 label accuracy on them (0.863) is not a clean estimate. It is not reported as a result, and the hybrid composition was not re-run with the clean model, because free quota was exhausted. The design property that the typed S1 label is fixed and the explanation cannot change it was verified by construction (the prompt states the label and forbids changing it). Re-running the 51 calls on the clean labels is the first item on the next-steps list.

### 7.6 Earlier results that are superseded

The earlier stand-in had the leakage described in Section 6. Its numbers are retained in the logs and compared below, so that readers can see how much the clean protocol changed.

**Table 8.** Earlier results (leaky stand-in) against the clean protocol, all on the same 243 items.

| policy | earlier (leaky) | clean (v3) |
|---|---|---|
| always-S2 | 0.844 | 0.844 |
| confidence gate (R5) | 0.831 at 29% S1 | 0.860 at 7% S1 |
| difficulty gate (HARP) | 0.494 at 81% S1 | 0.840–0.852 at 12–19% S1 (H1 and H3d) |
| offline routing agreement, third hybrid version | 0.782 (threshold chosen on the same split) | not used; not a task-accuracy measure |

The earlier HARP figure of 0.494 came from a stand-in that routed 81 percent of items to S1 and was wrong on most of them. The clean legacy rule (H1) uses the new calibrated confidence and routes 19 percent of items to S1, so the earlier collapse was mostly a calibration failure of the old model. This is an inference from the two runs, not a separate ablation. The 0.782 offline agreement measured agreement with the authors' route labels, not task accuracy, and was chosen on the test split; it is not reported as a result.

### 7.7 Feasibility violations (offline)

Feasibility violations are counted on the 243 items rendered under all three contracts (729 rows). The stand-in cannot produce rationale or free-form outputs, so routing those rows to S1 is a violation. Always-S1 violates on 0.667 of rows. The confidence-only rule with the fixed threshold 0.65 violates on 0.129, because it has no contract check. HARP and always-S2 have no violations. The retry-tax panel of the earlier draft is not built, because it needs measured S2 retry runs.

## 8 Failure Analysis

**Where S1 fails.** The MCQ families fail completely. Factoid is at chance or below, and math is at 0.42 on held-out items. Neither can be fixed by a bag-of-words typed model, because the answers need world knowledge or arithmetic. The router correctly sends most of them to S2, but a confidence threshold cannot separate them from the few items S1 gets right, so some unnecessary escalations remain.

**Where S2 fails.** The cheap model returned 12 HTTP 503 errors out of 243 calls. A production system needs a retry or a fallback here. We count these as wrong, which lowers the always-S2 baseline. Routing that avoids some of these calls raises routed accuracy for the same reason. This is a reliability effect, not evidence that routing is more accurate.

**Where the difficulty gate fails.** The difficulty score in the legacy rule is a fixed formula over hops, ambiguity, knowledge and prompt length. It does not learn from errors. The ablation (H3 against H3d) shows that adding it changes accuracy by 0.4 points, within noise. The calibrated confidence does most of the routing work, but we did not run a version without confidence to confirm it.

**Where calibration matters.** The earlier collapse of the difficulty gate (0.494) came from confidence that was miscalibrated for the families it was asked to answer. After clean fitting, held-out calibration is good (ECE 0.048), and the same gate reaches 0.840 to 0.852.

**Where the domain is assumed.** All routing uses the true family label from the dataset. A deployed router would need a domain detector, which we did not build. Errors in that detector would route items to the wrong System-1 model. This is a limitation of the evaluation, not a measured result.

**Overlap with training data.** Even after grouping, the benchmark's sources (Banking77, CLINC150, SST-2, SNLI, TriviaQA, StrategyQA, BoolQ, GSM8K) are public and may appear in the cheap model's training data. We have not run a contamination check, so S2 accuracy may be optimistic.

## 9 Discussion

The clean results answer the research question narrowly. On this benchmark, adaptive routing between a typed System-1 and a cheap LLM reduces S2 calls by 12 percent (H3) or 7 percent (R5) with no significant loss in accuracy. The loss could be as large as 2.5 points for H3 (Table 7). Most of the saving comes from intent, the one family where the typed model is competitive with the cheap LLM. The oracle shows that a perfect router could avoid 45 percent of S2 calls. We did not measure directly why the realised saving is smaller, but the families where S1 is correct yet has low confidence are the likely cause.

The admissibility gate does not change routing accuracy on label-only traffic, because every label-only item is admissible. Its value is on the other contracts, where the offline violation counts show it removes all feasibility violations while the confidence-only rule still violates on 13 percent of rows. The gate is necessary for contracts that a typed model cannot express, and it costs nothing in accuracy when it is inactive.

The hybrid composition is a design claim in this version. The typed decision is fixed by construction, and explanation availability was 49 of 51 on the earlier run. Explanation quality and the effect of explanation on user trust are not measured.

For the cost claim, the comparison favours routing only when S1 is free. The S2 price table is a free-tier configuration, and the S1 cost of Jev is unmeasured (no free access). Any cost statement is therefore conditional on the price table used.

## 10 Limitations and Threats to Validity

1. **Small held-out set.** The 243 held-out items give intervals of about ±5 points. Differences below that are not resolvable. The per-family counts (31 to 63 items) are smaller still.
2. **Single cheap S2 model, label-only contract.** Results do not transfer to other S2 models or to the rationale and free-form contracts, for which no S2 answers exist.
3. **Thresholds from nested CV on 243 items.** Chosen thresholds vary across folds, so the nested estimate is the honest figure but has more variance than a fixed threshold would.
4. **Policy selection.** H3 was specified before its results, but the set of policies was chosen by the authors. All policies run are reported in Table 6.
5. **No Jev measurement.** The typed model in the title is a bag-of-words stand-in trained on this benchmark. It is not Jev and is not a fine-tuned encoder. Claims about Jev are not made.
6. **Domain given.** The family label is supplied by the dataset.
7. **Benchmark artefacts.** The MCQ families carry distractor patterns that make some learned matchers below chance. Public-source contamination is not checked.
8. **Free-tier reliability.** The S2 service returned 503 errors on 5 percent of calls. Latency and reliability of a paid service would differ.
9. **Hybrid explanations.** Not re-run on clean labels; explanation quality is not scored.
10. **Reference verification.** Two references (Kahneman 2011 and Wason 1966, book and chapter entries) are not verified against a primary source and are flagged in the bibliography.

## 11 Conclusion

Under a leak-free protocol, adaptive routing between a typed System-1 model and a cheap LLM matches always-LLM accuracy on this benchmark while calling the LLM on 88 percent of items. The routed accuracy of 0.848 clears the 80 percent target, but the cheap model alone reaches 0.844, so the target does not distinguish routing from no routing. The saving is concentrated in intent classification and is small. The earlier stand-in's numbers were inflated by leakage, and its HARP result of 0.494 reflected miscalibrated confidence rather than a failure of the gate. A fresh held-out S2 evaluation, a clean hybrid re-run, and the Jev measurement are the three steps needed before any broader claim.

