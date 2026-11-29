# Final pre-submission audit: HARP / S1S2-Bench manuscript

Audit date: 2026-10-17 (Asia/Calcutta). Scope: the unresolved items U4, U5, U7, U10, U12 and U16, the manuscript–table–figure–CSV–JSON consistency check, DOCX/PDF versus Markdown, the secret-exclusion check for the GitHub release, and SHA-256 verification of the original artifacts.

Standing constraints kept in this pass: no original experimental result was modified; no model selection, metric or reported result was changed to improve agreement or presentation; author-level methodological decisions are flagged, not made; no paid calls, no Jev calls, no new experiment runs in the live tree. Every number in this document is one of: **measured** (from a stored artifact or an isolated rerun), **exploratory**, **simulated**, **illustrative** or **proposed**. No value is labelled differently from its source.

---

## 1. Verdict

**Not yet submission-ready. The numbers reproduce, but the audit found one protocol statement that conflicts with the evaluation-integrity rule, and three wording decisions that only the author can make.**

- Reproduction: 157 of 158 pre-resolution original artifacts match their recorded SHA-256 values. The one mismatch is `RECOVERY_REPORT.md`, which was edited on purpose in the previous pass. Table 3, Table 4, Table 5, Table 6 and the fig08 per-family values match their source artifacts. Seed sensitivity (U4) does not change any selected model or any route-level decision.
- Corrected in this pass (wording only, no numbers changed): the abstract's threshold statement, the R5 sensitivity wording, the routing-check provenance sentence, the fig09 display labels and title, the per-source interval convention, a hybrid-run retry disclosure, and four supporting records.
- Open for the author (Section 4): the threshold protocol (N1), the conclusion's cost wording against Table 5 (N2), authorship of the routing-check prompts (U17), 11 partially verified and 4 metadata-only references (N8), and the `E8c` label (N4).

---

## 2. Item-by-item results

### U4: LinearSVC `random_state` (both outcomes reported; no replacement of historical scores)

Method: isolated copies `/home/user/audit_iso/u4_unseeded_a`, `u4_unseeded_b`, `u4_seed0`. Only `u4_seed0` has `random_state=0` (added to `LinearSVC(C=0.3)` and `LinearSVC(C=1.0, class_weight="balanced")` in `s1_v3.py`, lines 70–71). The live `/home/user/s1s2bench/logs/` was not written.

| Run | Selected model per family | NLI SVC-tfidf-C1-bal, reported pair |
|---|---|---|
| Original (historical) | unchanged | 0.4583 / 0.4579 |
| Unseeded run A | identical; `s1_selection.json` byte-identical to original | not changed |
| Unseeded run B | identical; no selected model changed | 0.4566 / 0.4561 |
| Seed 0 (sensitivity copy only) | identical; no selected model changed | 0.4566 / 0.4561 |

- Selection outcome: every run selects SVC-tfidf-C1-bal for the intent family, and no family's selected model changes.
- The historical score (0.4583 / 0.4579) is kept as the reported value. The seed-0 values are a sensitivity result (**measured**, isolated), not a replacement.
- Route_v3 reruns (`u4_unseeded_a`, `u4_seed0`): all summary fields and all row-level decisions match the original `route_v3.json` and `route_v3_rows.jsonl`. Latency fields differ by at most 0.853 ms and 0.416 ms. This is measurement noise, and the headline route-level results are unaffected by the seed.
- Seeded heldout analysis (`u4_seed0`): heldout S1 labels, confidences and correctness match `logs/v4_csv/heldout_item_table.csv` at four decimals, with zero differences across 243 rows. Six CSVs match the resolved original byte for byte. The remaining CSV comparison was not re-read in this pass and is listed as a residual check in Section 5.
- Status: **resolved as a sensitivity finding**. Recommended author action: add a one-sentence note that LinearSVC is not seeded, and report the 0.4566 / 0.4561 sensitivity values alongside the 0.4583 / 0.4579 historical values. This was not done in the manuscript, because it would be a new claim the author has not approved.

### U5: fig09 latency labelling (HARP series mixes two measurements)

- Fact checked: the H3d series uses batch-amortised S1 values for its 28 S1-routed items and S2 wall-clock values for the rest. The stored fig09 title in `analysis_v4_resolved.py` did not say so.
- Change (figure only; data unchanged): in `analysis_v4_resolved.py`, the x-axis labels now name each series, the title says the HARP series is a mixed series, and sub-10 ms values print with two decimals (the S1 annotation now reads 1.52 / 2.74, matching the manuscript instead of rounding to 2 / 3).
- Verification (isolated run in `/home/user/audit_iso/u5/`): all 15 CSVs in `logs/v4_csv_resolved/` are byte-identical to the stored resolved set. The new PNG was viewed and the title and labels render without clipping.
- Manuscript: the Table 5 note now states the mixed-series caveat (edit C4). fig09 is not embedded in the body (unchanged).
- Status: **closed** pending author confirmation of the relabelled figure.

### U7: `verify_results.py` versus the published bootstrap

- Run in the isolated copy `/home/user/audit_iso/u7/s1s2bench` with `HOME=/home/user/audit_iso/u7/home` (exit 0). `logs/RESULTS_VERIFICATION.csv` is byte-identical to the stored log copy and to the FINAL_SUBMISSION copy.
- Result (**measured**, audit sensitivity, not a reported result): 56 claims. 39 verified, 7 verified (rounding), 5 verified at point estimate with a CI-method difference, and 5 new McNemar p-values not in the manuscript before this audit. No hard mismatches.
- R5 paired interval: audit [0.0, +3.7] against manuscript [−0.4, +3.7]. Paired differences on 243 items lie on a 1/243 grid (≈0.41 points), so the two lower bounds differ by one item. Both intervals include zero.
- Correction made (edit C3): the sentence "so the R5 interval touches zero" was misleading, because the reported interval already includes zero. It now states the audit value, the grid explanation, and that both intervals include zero. No numbers were changed.
- Status: **closed**.

### U10: `v3` figure regeneration

- `fig_v3.py` was run in the isolated copy `/home/user/audit_iso/u10/` (exit 0). The four regenerated `v3_fig_*.png` are byte-identical to the stored versions. The live `paper/figures/` was not touched (`fig_v3.py` would move `real_fig*` and `example*` files there).
- Status: **closed**.

### U12: percentile and bootstrap conventions

Checked against the code, then documented consistently in the Metrics paragraph (edit C5):

| Quantity | Procedure | Source |
|---|---|---|
| Table 5 accuracy intervals | 2,000 resamples, `random.Random(0)`, bounds at ⌊0.025B⌋ and ⌊0.975B⌋ | `route_v3.bootstrap` |
| Table 6 paired differences | 5,000 resamples, `random.Random(0)`, indices 125 and 4875 | `paired_diff.py` |
| Fig10 (bootstrap figure) | the two procedures above, as in Tables 5 and 6 | `analysis_v4_resolved.fig10_bootstrap` |
| Fig02 (by source), fig06, fig08 (per family) | 5,000 resamples, `np.random.default_rng(0)`, `np.percentile` | `analysis_v4_resolved.boot_mean` |
| Latency p50 / p95 (Table 5, text) | nearest-rank value at sorted index ⌊q(n−1)⌋ | `route_v3.py` |
| fig09 (latency distributions) | `np.percentile` | `analysis_v4_resolved.py` |

- The text quotes only point estimates from fig02 and fig08. The intervals in those two figures are descriptive and are not directly comparable with Table 5.
- Note: fig09 is plotted with `np.percentile`, while the Table 5 latency values use nearest-rank. The manuscript's stated latency rule is nearest-rank, so fig09's percentile values can differ from Table 5 (the H3d p95 is 13,202 under nearest-rank and 14,171.3 under `np.percentile`). fig09 is not embedded in the body, and its labels show its own values.
- The `bootstrap_ci.py` docstring cites "Section 7.6" for its numbers. Manuscript §7.6 is "Earlier results that are superseded", so the citation is wrong. `bootstrap_ci.py` is not cited in the manuscript, so the error is in a code comment only. It was not edited (see N6).
- Status: **closed in the manuscript**; code comment open.

### U16: fig02 and fig03 provenance and fig08 per-family values

- Embedded figures in the manuscript body (line numbers from `paper_src.md`): line 330 is the accuracy-by-source figure from `analysis_v4.py` (computed from logs, not hard-coded). The other embedded figures (lines 162, 263, 299, 301, 332, 334, 354, 358) were not individually traced to their generating script in this pass; this is a gap in the audit.
- Hard-coded versions in `make_figures.py`: `fig_sweep` (a fig02 variant) hard-codes the values in `logs/hybrid_sweep_summary.md`, which is labelled EXPLORATORY and was tuned on the test set. `fig_s1_family` (a fig03 variant) hard-codes the TrainedS1 values in `logs/v02_summary.md`, which come from a leaky NB stand-in with a mock S2. Neither variant is embedded in the body.
- fig08 per-family values: `logs/v4_csv/fig08_per_family.csv` and the resolved copy match manuscript line 261 after rounding (intent 0.677, sentiment 0.688, NLI 0.463, multi-hop 0.508, factoid 0.025, math 0.417).
- Recommendation for the author: do not submit the `make_figures.py` fig02/fig03 variants. The figures in the body come from `analysis_v4.py`.
- Status: **flagged**; no figure changed.

### U17: routing-check prompts (authorship and cross-reference)

- Found: `route_test.py` block B (81 prompts) is headed "Written by the assistant before this test ran". The manuscript, line 193, said "hand-written" and "labelled as such", and cross-referenced "Section 7.2". Section 7.2 is the selection section, so the cross-reference was wrong.
- Correction (edit C2): line 193 now says the set was drafted by an AI assistant, not by a human author or annotator; that it is not part of the benchmark; that it was used only for offline routing checks; and that no reported result uses it. The "Section 7.2" reference is removed.
- Verified: a repository search finds `route_test.py` and `routing_test_prompts.md` referenced only by themselves. Their output (`logs/routing_test_summary.md`, a set-A routing accuracy of 0.513 and a set-B summary) is not cited anywhere in the manuscript. The prompts were not altered.
- Open for the author: confirm the authorship statement, and decide whether this set belongs in the release at all. It must not be described as human-written, and human validation has not occurred.
- Status: **wording corrected; author decision open**.

### Table, figure and text consistency

| Check | Result |
|---|---|
| Table 3 composition | Matches `data/bench_v02_items.jsonl`: intent 155, sentiment 150, NLI 200, factoid 200, multi-hop 250, math 180 (1,135 total). Sources: banking77 99 + clinc150 56; sst2 150; snli 200; triviaqa 200; boolq 100 + strategyqa 150; gsm8k 180. |
| Table 4 dev counts | Sum to 3,119 and match the definition at manuscript line 217. |
| Table 5 | Matches `route_v3.json` on accuracy, intervals, S2 share and escalation rates. |
| Table 6 | Unchanged. Matches `paired_diff.py` and `route_v3_paired.json`. |
| Table 7 "earlier (leaky)" | Traces to `logs/real_eval_summary.md`, marked "not valid" in `REPORT_v3.md`. |
| Text §7.3–7.4 | H3 intent 23 routed (20 S1-correct vs 16 cheap); NLI 5 routed (3 vs 5); multi-hop 1. H1 sentiment 26 routed (17 vs 21). Distractor range 0.090–0.369. |
| 0.863 hybrid-subset accuracy | Traces to `logs/hybrid_free_summary.md` (n = 51). |
| Token prices | USD 0.25 / 1.50 per 1M tokens, from `llm_adapters.py`. |
| Line 307 "49 of 51" | Supported by `logs/hybrid_free_summary.md` and `hybrid_free_log.jsonl` (see N3). |
| Abstract vs body | The threshold statement was inconsistent with the body (edit C1, N1). Other abstract numbers match the body. |
| Abstract length | 250 words after edits (Springer structured limit 150–250; at the upper bound). |
| Math "96%" | Supported by line 203 and `logs/provenance_audit.md`: 173/180 = 0.961 for a rule that ignores the question. |
| fig11 counts | 133, 38, 12, 5, 87, 31, 56 match the text. |

### DOCX and PDF versus Markdown

- Rebuilt after the last edit (`build_docx.py` and `build_pdf.py`, exit 0). 69 cited references; 9 figures; 8 equations; 0 placeholders. `references.bib` unchanged.
- Text extracted from the DOCX and the PDF (not from the build logs) contains every corrected sentence and none of the superseded wording. Checks: abstract thresholds, routing-check provenance, R5 wording, fig09 series note, Table 6 seed, the retry disclosure, the 96% sentence, and the abstract trim.
- Status: **match** for the edited passages. A full line-by-line diff of the DOCX/PDF against Markdown was not run in this pass.

### Secret-exclusion check (GitHub release)

- The release folder `/home/user/FINAL_SUBMISSION/` contains no `.env` or `config_keys.txt`.
- Key-pattern scans (names and counts only; no values printed): no `sk-`-shaped or `AIza`-shaped strings in the changed files. A scan of 462 release-candidate files in the previous pass found none. No real key value was present in any release file.
- `.gitignore` excludes `.env`, `config_keys.txt`, `**/.env` and `**/config_keys.txt`.
- Not in the release, but present on disk: `.env` and `config_keys.txt` are in the live project tree (`/home/user/s1s2bench/`), in `discrepancy_backups/repro*/`, and in the scratch copies under `/home/user/audit_iso/`. Those must be excluded from any package and must never be committed.
- Status: **pass for the release folder**; scratch copies flagged for deletion after author sign-off.

---

## 3. Manuscript edits made in this pass (all in `paper/paper_src.md`; DOCX/PDF rebuilt and synced)

| ID | Location | Change | Reason |
|---|---|---|---|
| C1 | Abstract | "all thresholds were chosen on development data only" replaced by "routing thresholds used nested cross-validation on the held-out items" | Methods (line 221) say thresholds are chosen inside an outer grouped split of the 243 held-out items. The abstract contradicted the body. (See N1.) |
| C2 | Line 193 | "hand-written routing checks … labelled as such" and "Section 7.2" replaced by an AI-drafted, offline-only, unreported statement | `route_test.py` says "Written by the assistant"; Section 7.2 is the selection section. |
| C3 | Table 6 / R5 text | "so the R5 interval touches zero" replaced by the audit value, the 1/243 grid explanation, and "both intervals include zero" | U7. The reported interval already includes zero. |
| C4 | Table 5 note | Adds: fig09 mixes batch-amortised S1 and S2 wall-clock values for the HARP series | U5. |
| C5 | Metrics | Adds the per-source and per-family interval convention (NumPy, seed 0), and that the text quotes only point estimates from those figures | U12 and U16. |
| C6 | Table 6 caption | Adds "seed 0; conventions as in Metrics" | U12. |
| E-abs | Abstract | Shortened the new sentence and the math sentence, and removed "so" from the H3 sentence, to keep the abstract at 250 words | Springer structured-abstract limit (150–250). |
| E-307 | Line 307 | Adds: "Nine of the 51 items were retried after a first error, giving 60 logged calls in total; the counts above are final outcomes per item." | `hybrid_free_log.jsonl` contains 60 rows for 51 items (42 items called once, 9 twice). The 49 / 2 final outcomes are correct, but the retries were not disclosed. |

No number, table value, model selection, metric or figure value was changed by any of these edits.

---

## 4. Author decisions (flagged, not made)

**N1. Threshold protocol and the evaluation-integrity rule (high priority).**
- Facts: the Methods (line 221) say routing thresholds are chosen by nested CV inside the 243 held-out items, and that each threshold is never chosen on the rows it is scored on. The Methods also present the 243 items as the held-out set. The project's rule is threshold tuning on validation only, with test evaluation once after freezing. The nested CV uses the test items to pick thresholds, even though each outer fold is scored on items its threshold never saw.
- Consequence: the reported held-out routing numbers (Table 5) are not the single frozen evaluation the rule requires.
- Options, all for the author: (a) keep the nested-CV protocol and say so as a limitation; (b) fix thresholds on the development split and report the 243 items once (a new analysis, which I did not run here); (c) reclassify the Table 5 routing rows as exploratory. I have not run any of these, and I have not changed any result.

**N2. Conclusion cost wording versus Table 5 (medium priority).**
- The Conclusion says "The findings show no cost or accuracy benefit". Table 5 gives H3 at 0.0180 and always-S2 at 0.0215 cost per 1,000 decisions (about 16% lower), and the abstract reports a 12% reduction in S2 calls.
- Recommended wording for the author to consider: "no measurable accuracy benefit; a 12% reduction in S2 calls and a 16% lower per-call cost estimate, both from a single 243-item set". This was not changed.

**N3. Hybrid-run retries (disclosed; author to confirm).** The log shows 9 items retried after HTTP 503 errors or a `KeyError` on `'content'`. The disclosure is now in line 307 (E-307). The author should confirm that the retries are acceptable as described.

**U17. Routing-check authorship.** Confirm the AI-drafted statement in line 193. Decide whether the 81-prompt set stays in the release. It must not be described as human-written.

**N4. `E8c` label.** The carry-over asks to verify the "E8c family attribution". `E8c` does not appear in any record in the workspace (manuscript, recovery report, discrepancy report, FINAL_SUBMISSION, or discrepancy_backups). It cannot be verified from the records. The author or the person who assigned the label needs to identify it.

**N8. References (see Section 8).** 11 partially verified and 4 metadata-only entries must be resolved before submission, or labelled as such. `madras2018` is cited once, in the reworded learning-to-defer sentence, and is recorded as "Unsupported" at claim level. The author should confirm the reworded sentence or drop the citation.

**Author details.** The author name in the manuscript is unchanged, as instructed. No change to name, affiliation or contact details was made.

**Human validation.** None occurred. Nothing in the manuscript claims human annotation or human validation of the benchmark or the routing-check prompts.

---

## 5. Unresolved issues list

| ID | Issue | Status | Owner / next step |
|---|---|---|---|
| U1 | Sentiment NB word-counts (0.6786 / 0.6748 dev) fall outside the six-candidate grid; post-hoc paired check +0.0149 [−0.0298, +0.0565], McNemar p = 0.5901 (exploratory) | Documented; selection unchanged (NB-count, dev 0.6637 / 0.6586) | Author: decide whether the baseline is reported as a candidate |
| U2 | "1.6 ms" latency value has no matching artifact | Withdrawn from the manuscript (E5); the origin is unknown | Closed in text; origin cannot be recovered |
| U3 | Live S1 timing is not exactly reproducible (single-call p50 1.52 vs repeat 1.56 ms) | Disclosed (E5) | Closed |
| U4 | LinearSVC `random_state` unset; NLI SVC-tfidf-C1-bal 0.4583 / 0.4579 vs 0.4566 / 0.4561 | Both reported; no selection change | Author: add the sensitivity note (Section 2) |
| U5 | fig09 HARP series mixes batch-amortised and wall-clock values | Figure labels and Table 5 note corrected; CSVs byte-identical | Author: confirm relabel |
| U6 | fig02 per-source bootstrap convention | Documented (C5) | Closed |
| U7 | `verify_results.py` R5 bound and `bootstrap_ci.py` "Section 7.6" citation | R5 wording corrected (C3); code comment open (N6) | Author: none for the manuscript |
| U8 | Historical Python environment not recorded (no historical `pip freeze`) | Not recoverable; `environment/` holds the reconstructed and current-sandbox records, labelled as such | Cannot be resolved; state in the release |
| U9 | Original 29-entry `SHA256SUMS.txt` overwritten | Not recoverable; not reconstructed as original | Cannot be resolved |
| U10 | `v3` figure regeneration | Byte-identical in isolation | Closed |
| U11 | Run order not establishable from the logs | Open | Cannot be resolved |
| U12 | Two percentile index rules | Documented consistently (C5, C6, Section 2 table) | Closed in the manuscript |
| U13 | S2 retry logging | Table 5 note states retries were not logged; the hybrid retries are now disclosed (E-307) | Open for other runs |
| U14 | Single 243-item held-out set | Limitation; the pilot uses the test split for tuning | Needs a fresh held-out set from the user (not approved to run) |
| U15 | Code files lacking preserved copies | 10 files copied into `original_paper_artifacts/current/s1s2bench/` in this pass. Six closure modules (`adapters`, `bench`, `clean_protocol`, `llm_adapters`, `s1_v3`, `usage_guard`) exist only in the live tree and scratch copies | Partly resolved; copy the six into the recovery folder |
| U16 | fig02 and fig03 literal-value variants in `make_figures.py` | Body figures verified as computed; literal variants not embedded | Author: do not submit the literal variants |
| U17 | Routing-check authorship and line 193 cross-reference | Wording corrected (C2) | Author: confirm; decide on release |
| N1 | Threshold protocol uses the held-out set (nested CV), conflicting with the integrity rule | Open | Author decision (Section 4) |
| N2 | Conclusion "no cost benefit" vs Table 5 (0.0180 vs 0.0215) | Open | Author wording decision |
| N3 | Hybrid-run retries | Disclosed (E-307) | Author to confirm |
| N4 | `E8c` label cannot be found in any record | Open | Identify the label |
| N5 | Manifest entry count: the memory described 52 entries and "19 files" for `current/s1s2bench`; the disk holds 61 manifest entries and 17 top-level files in `current/s1s2bench` | Manifest regenerated from disk (61 entries, all verified); count difference recorded | Closed; record in release notes |
| N6 | `bootstrap_ci.py` docstring cites manuscript "Section 7.6" (superseded results) | Code comment; not cited in the manuscript | Fix comment in a later code pass |
| N7 | `madras2018` in `references.bib` and cited once in reworded text | Claim-level "Unsupported" (reworded) | Author to confirm or drop |
| N8 | References: 52 verified; 11 partially verified; 4 metadata issues (`pan2025r2r`, `feng2024`, `moslem2026`, `quach2023`); 2 unsupported (`madras2018` reworded, `wason` removed); 1 inaccessible (`stanovich`) | Open; see Section 8 | Resolve or label before submission |
| N9 | Residual CSV comparison for the seeded run (`u4_seed0` analysis) | Six of the resolved CSVs were compared byte for byte; the remaining CSVs were not re-read in this pass | Run the byte comparison |
| N10 | Scratch copies with `.env` and `config_keys.txt` on disk | Not in the release folder; present in `audit_iso/`, `discrepancy_backups/repro*` and the live project | Delete scratch copies after author sign-off; never commit |
| N11 | Carry-over: `PROJECT_AUDIT.md` item 4 and `EXPERIMENT_REPRODUCIBILITY.md` rounding | Updated in this pass (see Section 6) | Closed |
| N12 | Embedded figures at lines 162, 263, 299, 301, 332, 334, 354 and 358 not traced individually to their generating script (only line 330 was traced) | Open audit gap | Trace each to its script and CSV before submission |

Items on hold (not part of this audit's scope; unchanged): editorial v7 items; user actions (Jev balance check, Gemini billing status, human-annotator and 80%-metric questions); the router-app preview on port 8000 (not HTTP-tested through the preview).

---

## 6. Modified files, with reasons

Backups of every file changed in this pass are in `/home/user/discrepancy_backups/final_audit/pre_audit/`.

| File | Change | Reason |
|---|---|---|
| `/home/user/s1s2bench/analysis_v4_resolved.py` | fig09 labels, title, S1 annotation format | U5. The CSVs were verified byte-identical in an isolated run. Backup: `pre_audit/analysis_v4_resolved.py`. |
| `/home/user/paper/paper_src.md` | Edits C1–C6, E-abs, E-307 (Section 3) | Consistency and disclosure. No numbers changed. Backup: `pre_audit/paper_src.md`. |
| `/home/user/paper/S1S2_routing_paper.docx` and `.pdf` | Rebuilt from the edited source | Keep the build in step with the source. Backups: `pre_audit/`. |
| `/home/user/paper/figures/v4_resolved/fig09_latency_distributions.png` and `.pdf` | Regenerated from the relabelled script in an isolated copy | U5. Backups: `pre_audit/`. |
| `/home/user/FINAL_SUBMISSION/Research_Paper_Final.docx`, `.pdf`, `Research_Paper_Final_source.md` | Synced to the rebuilt paper | Release copies. The pre-edit copies matched the backups before the sync. |
| `/home/user/FINAL_SUBMISSION/FIGURES/fig09_latency_distributions.png` and `.pdf` | Synced | Release copy. |
| `/home/user/FINAL_SUBMISSION/EXPERIMENT_REPRODUCIBILITY.md` | "6 within rounding" changed to "7" | N11. `RESULTS_VERIFICATION.csv` gives 39 verified, 7 rounding, 5 point with method difference, 5 new (56). |
| `/home/user/FINAL_SUBMISSION/PROJECT_AUDIT.md` | Item 4 updated (the 1.6 ms value withdrawn; single-call and batch-amortised values distinguished) | N11. |
| `/home/user/original_paper_artifacts/RECOVERY_REPORT.md` | Appended section 8 (corrected 16-module transitive closure and copy status) | Carry-over of §5.3 / §7.1. Earlier sections unchanged. |
| `/home/user/original_paper_artifacts/SHA256SUMS.txt` | Regenerated from disk (61 entries, all verified) | Carry-over. Previous version: `pre_audit/SHA256SUMS_before_final_audit.txt`. |
| `/home/user/FINAL_SUBMISSION/FINAL_PRE_SUBMISSION_AUDIT.md` | New (this file) | Deliverable. |
| `/home/user/FINAL_SUBMISSION/AUDIT_SHA256_VERIFICATION.txt` | New | SHA-256 verification output (Section 7). |

Not modified: all original experimental results, logs, JSON, JSONL, CSVs and raw datasets; `route_v3.json`, `s1_selection.json`, `heldout_item_table.csv`, `bench_v02_items.jsonl`; `references.bib`; `config_keys.txt` and `.env` (not read or printed); the live `paper/figures/` other than fig09.

Scratch (not release; not a source of record): `/home/user/audit_iso/` (`u4_unseeded_a`, `u4_unseeded_b`, `u4_seed0`, `u5`, `u7`, `u10`). These contain copies of the live tree, including `.env` and `config_keys.txt`. Delete them after author sign-off.

---

## 7. SHA-256 verification of original artifacts

- Baseline: `/home/user/discrepancy_backups/ORIGINAL_ARTIFACTS_PRE_RESOLUTION.sha256` (158 entries). Command: `sha256sum -c`. Result: **157 OK; 1 FAILED** (`original_paper_artifacts/RECOVERY_REPORT.md`). The failure is intentional: that file was edited in the discrepancy-resolution pass (§6.7, §6.8, §7), and again in this pass (§8). Full output: `FINAL_SUBMISSION/AUDIT_SHA256_VERIFICATION.txt`.
- Spot check of originals against the baseline (match):
  - `s1s2bench/logs/s1_selection.json`: a87cb766c6ada2b1…
  - `s1s2bench/logs/route_v3.json`: a923d9d4bcb4899b…
  - `s1s2bench/logs/v4_csv/heldout_item_table.csv`: bf44be30907e4006…
  - `s1s2bench/data/bench_v02_items.jsonl`: da104199e22ceaf9…
- Recovery manifest (`original_paper_artifacts/SHA256SUMS.txt`): regenerated from disk, 61 entries, 61 OK. The earlier 29-entry manifest is unrecoverable (U9) and was not reconstructed as original.
- New or changed files (SHA-256, first 16 hex characters): `analysis_v4_resolved.py` f90b675626c9c52f (previous fcbe31644980f206); `paper_src.md` e95e2cda7cda684f (previous 1f78d0fed5521c9d); `S1S2_routing_paper.docx` a3d2461759222170; `S1S2_routing_paper.pdf` f2d8b01feeed6faf; `fig09` PNG 65ae2bc4985a56c9; `fig09` PDF 62a3941239f5aea9; `RECOVERY_REPORT.md` dc99fd83e64c33c6; `SHA256SUMS.txt` 6b9f87c1d42b2f60.

---

## 8. Reference verification status (carried from `REFERENCE_VERIFICATION.md` and `reference_checks/claim_level_status.csv`)

70 keys in the earlier version; 69 cited in the current manuscript (`wason` removed).

| Status | Count | Keys (where applicable) |
|---|---|---|
| Verified (claim level, full text or abstract as noted) | 52 | — |
| Partially verified | 11 | Includes `tversky` (abstract only) |
| Metadata issue | 4 | `pan2025r2r`, `feng2024`, `moslem2026`, `quach2023` |
| Unsupported | 2 | `madras2018` (reworded; still cited once); `wason` (removed from the text) |
| Inaccessible | 1 | `stanovich` |

Verification method: web and publisher pages (free). Full texts are not persisted, so statuses are recorded here, not as a stored full text. No paid or Jev call was used for any reference check. Metadata-only entries are labelled as such in the reference-check records. The Science DOI, the APA PsycNet records and the Nature record were checked at abstract level only.

---

## 9. Run and tool notes

- Isolated runs used: `analysis_v4_resolved.py` (U5, exit 0, 118 s); `s1_v3.py` selection runs (U4, exit 0); `route_v3.py` (U4, exit 0); `verify_results.py` (U7, exit 0, isolated `HOME`); `fig_v3.py` (U10, exit 0, isolated copy).
- Per-run timings are not comparable with the manuscript's measurement: S1 timing on this sandbox is not exactly reproducible (U3).
- Zero spend: no paid API, no GPU or cloud, no Jev call, no paid billing. The Gemini free tier was not used in this pass.
- A multi-command shell call returned `shell_error` without executing during this pass; those steps were re-run as separate calls.
