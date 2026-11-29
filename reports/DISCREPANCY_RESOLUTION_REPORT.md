# Discrepancy Resolution Report (HARP)

Companion to `/home/user/original_paper_artifacts/RECOVERY_REPORT.md`. Section 6.8 of that report lists the discrepancies; section 7 summarises this report.

**Labels.** *Measured*: recomputed from stored rows, logs or code in this pass. *Stored*: copied from an original artifact, unchanged. *Derived*: computed in this pass from stored data and kept separate from the original. *Decision*: an author-level choice, with its reasons.

**Principles.** No experiment was rerun to obtain different numbers. No selection, metric or label was changed to agree with the manuscript. Original artifacts were not overwritten; new outputs were written to new paths. Where a figure or manuscript value changed, the original value is recorded in Section 8.

---

## 1. Sentiment: NB word-counts (baseline) vs NB-count (selected)

### 1.1 Original discrepancy
- Selected sentiment model: **NB-count** (`MultinomialNB`, alpha 0.5, on word unigram counts and char_wb 3–5 counts). Stored out-of-fold dev accuracy 0.6637, macro-F1 0.6586, n = 336 (`logs/s1_selection.json`).
- `logs/s1_baselines_dev.md` also lists **NB word-counts** (unigram counts only, MultinomialNB alpha 0.5) at accuracy 0.679 and macro-F1 0.675. It is higher than the selected model, and it is not in the six-candidate grid.
- The manuscript's baseline sentence (original text) named "logistic regression word 0.667" as the sentiment comparator and did not mention NB word-counts.

### 1.2 Evidence
- `s1_v3.py`, `CANDIDATES`: six entries. The module docstring lists them as NB-count, LR-tfidf (C in {3, 30}, class_weight None/balanced) and SVC-tfidf (C in {0.3, 1}, class_weight None/balanced). The docstring says the candidate set was "kept small on purpose; sample sizes are small". `select_family` takes only candidates whose names start with NB, LR or SVC.
- `s1_baselines_dev.py`: a separate `MODELS` dictionary. Its docstring says it compares "the baselines named in the audit" and that it is dev-only ("held-out test split is never read"). It includes NB word-counts, and a row labelled "NB word+char counts (as in S1 selection)", which is built from `s1_v3.CANDIDATES["NB-count"]`, that is, the selected model.
- Both use the same grouped five-fold split: `s1_baselines_dev.py` states that its folds are "the same grouped five-fold split used by s1_v3.select_family".
- Neither the code nor the logs record the order in which the baseline check and the selection were run. This cannot be established from the stored files.

### 1.3 Answers to the questions in the request
1. **Why is it absent from the grid?** It was written into the separate baseline script, not into `s1_v3.CANDIDATES`. Nothing in the artifacts shows an intent to make it a candidate. The grid and the baseline check use different code paths.
2. **Baseline or selection candidate?** The artifacts show a **baseline**: dev-only, separate script, and its own docstring. Nothing in the protocol or code makes it eligible for selection.
3. **Does the manuscript describe this accurately?** Not before this pass. The Methods paragraph did not list the six candidates. The baseline sentence omitted the higher-scoring variant. The selection sentence ("best ... in each family") was true only for the six-candidate grid.
4. **Are the metrics comparable?** Yes, on the evidence. Both use the 336 dev rows and the same grouped five-fold split. The baseline row for the selected model (0.664 / 0.659 in the baseline table) agrees with the stored selection value (0.6637 / 0.6586) to rounding.

### 1.4 Measured comparison (dev only; no test data read)

Table values are three decimals (`s1_baselines_dev.md`); the paired check is four decimals (`logs/dev_sentiment_paired_check.json`).

| Model | OOF accuracy | OOF macro-F1 | Status |
|---|---:|---:|---|
| NB-count (selected) | 0.6637 | 0.6586 | in selection grid |
| NB word-counts | 0.679 (0.6786) | 0.675 (0.6748) | baseline; outside grid |
| LR tfidf word (C=3, balanced) | 0.667 | 0.658 | baseline; outside grid |

Paired comparison, word-counts minus selected (`logs/dev_sentiment_paired_check.json`, 10,000 resamples, seed 0, status recorded in the file as "exploratory post-hoc; selection NOT changed; no test data read"): accuracy +0.0149 (95% paired bootstrap −0.0298 to +0.0565); macro-F1 +0.0162 (−0.0282 to +0.0598). Word-counts is ahead on macro-F1 in 76.9% of resamples. Discordant rows: 30 where only word-counts is correct, 25 where only the selected model is correct; exact McNemar p = 0.5901.

### 1.5 Decision and justification
- **NB-count is kept as the selected model.** The selection rule was applied as specified and is unchanged. The difference is small and its interval includes zero. Replacing the model because it scores higher on dev would be a post-hoc change, and the reported held-out results were computed with NB-count. Changing the model would need a new held-out evaluation, which the protocol does not allow.
- **The sentiment choice matters for one policy.** Routing: H1 (the legacy rule) sends 26 sentiment items to S1 (S1 correct on 17; the cheap model correct on 21). H3 and H3d send none. This is now stated in the manuscript.

### 1.6 Files
- New: `/home/user/s1s2bench/dev_sentiment_paired_check.py`; `logs/dev_sentiment_paired_check.json` and `.md`.
- Manuscript (`/home/user/paper/paper_src.md`): six candidates listed in Methods; NB word-counts reported in the baseline paragraph with the decision; the selection sentence qualified to "six-candidate grid"; the H1 sentiment routing statement; limitation 10.

### 1.7 Resolution status
**Resolved as a methodological question.** Open as a held-out question: the held-out effect of NB word-counts is not measured and cannot be measured without a fresh held-out set (U1).

---

## 2. System-1 latency: 1.6 ms (manuscript) vs 1.52 ms (fig09 CSV)

### 2.1 Original discrepancy
- Original manuscript, Table 5 note: "the separate timing run in `fig09_latency_distributions` (v4 folder) gives 1.6 ms p50", and, in the same note, "sub-millisecond (0.3 to 0.4 ms p50 across two runs)" for the batch-amortised values.
- `logs/v4_csv/fig09_latency.csv` (stored): System-1 p50 1.52, p95 2.74.
- `FINAL_SUBMISSION/PROJECT_AUDIT.md` (item 4) also cites 1.6 ms.

### 2.2 Measurement procedures (three exist in the code)

| Measurement | Procedure (code) | Stored in | Values |
|---|---|---|---|
| **A. Batch-amortised S1** | `route_v3.py`, `build_eval`: one `predict_with_conf` call on all items of a family; `s1_ms = total time / len(family items)`. One value per family. | `logs/route_v3_rows.jsonl`, `logs/route_v3.json` (R1 row) | p50 0.4 / p95 1.3 (current); 0.3 / 1.2 (archived) |
| **B. Per-item live S1** | `analysis_v4.py`, `time_s1`: for each held-out item, one warm-up call, then five timed calls; the mean of the five is stored for that item. | `logs/v4_csv/heldout_item_table.csv` (per-item column); `fig09_latency.csv` | p50 1.52, p95 2.74 (stored); mean 1.651 |
| **C. Baseline predict timing** | `s1_baselines_dev.py`: median per-item predict time per fold, on dev. | `logs/s1_baselines_dev.md` (last column) | 0.01 to 0.11 ms per item, by model; not used in the manuscript |

### 2.3 Evidence
- The p50 and p95 of measurement B were recomputed from the stored per-item column and agree with `fig09_latency.csv`. The CSV is a correct summary of the stored run.
- No preserved file gives p50 = 1.6 for measurement B. The only textual reference is the manuscript note and `PROJECT_AUDIT.md`; the run they describe is not preserved.
- **Repeat run (measured, isolated copy; originals untouched):** re-running `analysis_v4.py` gave p50 1.56, p95 2.44, mean 1.595; per-item correlation with the stored run 0.897. Timings are machine-dependent, so the rerun is not a source of record (see Section 6).

### 2.4 Root cause
The 1.6 ms value has no surviving artifact. It is within the run-to-run variation seen on measurement B (1.52 vs 1.56 p50). The discrepancy is therefore not a rounding error in the CSV. It is a value from a run that is not preserved. The note also placed measurement A (batch-amortised, sub-millisecond) and measurement B (per-item) in one paragraph, which made the two easy to confuse.

### 2.5 Decision
- The manuscript now reports measurement B from the stored run (1.52 p50, 2.74 p95), gives the repeat run (1.56 and 2.44), and labels measurement A separately as batch-amortised.
- **Justification:** measurement B is the only per-item live timing with a stored file behind it. The repeat run shows the stored values are typical rather than outlying. The 1.6 ms value is not supported by any preserved evidence, so it is withdrawn (not corrected to another value).

### 2.6 Files
- Manuscript: Table 5 note (rewritten). Original kept in `paper/paper_src_pre_discrepancy_resolution.md`.
- Derived values: `logs/derived_latency_percentiles.json` and `.md`.
- Stored CSVs and per-item column: not modified.

### 2.7 Resolution status
**Resolved.** Live timing varies between runs (U3). Withdrawn value: 1.6 ms (U2).

---

## 3. p95 and bootstrap conventions

### 3.1 Original discrepancy
- Table 5 p95: nearest-rank. H3d p95 = 13,202 ms. Stored in `route_v3.json`.
- fig09 p95: `np.percentile` (linear interpolation). H3d p95 = 14,171.3 ms.
- Bootstrap intervals are computed in three places with different code:
  - `route_v3.py`, `bootstrap()`: Python `random.Random(seed)`, seed 0, 2,000 resamples, endpoints at sorted index `int(0.025·B)` and `int(0.975·B)`. Used for Tables 5 and the accuracy intervals.
  - `paired_diff.py`: `random.Random(0)`, 5,000 resamples, endpoints at `int(0.025·5000)` and `int(0.975·5000)`. Used for Table 6 (paired differences).
  - `analysis_v4.py`: `boot_mean` and fig10 use NumPy `default_rng(RNG_SEED)` with `RNG_SEED = 0` and `np.percentile`. This was the source of the original fig10 values.
  - `verify_results.py`: a further resampling with 10,000 resamples (audit script, not a source of reported values).

### 3.2 Evidence
- Both percentile conventions were recomputed for every policy and for the per-item S1 series (`logs/derived_latency_percentiles.json`). The nearest-rank values reproduce every stored `route_v3.json` latency and CI endpoint, with zero mismatches.
- The paired-difference intervals (5,000 resamples) were recomputed under both conventions: the endpoints are identical, so Table 6 is not affected by the choice of percentile convention.
- Accuracy intervals differ between conventions only in the third decimal place (for example, H1 upper 0.889 vs 0.885; R1 upper 0.514 vs 0.510; an endpoint moves by one resample step, 1/243 ≈ 0.004).
- The stored fig10 values did not match Tables 5 and 6, because fig10 used the NumPy resampling stream and `np.percentile`, while the tables use the `route_v3` and `paired_diff` streams. Stored values (`logs/v4_csv/fig10_bootstrap.csv`) against tables:

| Quantity | Stored fig10 (original) | Table | Resolved fig10 |
|---|---|---|---|
| always-S2 accuracy CI | 0.8436 [0.7942, 0.8889] | 0.844 [0.798, 0.889] | 0.8436 [0.7984, 0.8889] |
| H3d accuracy CI | 0.8519 [0.8066, 0.8930] | 0.852 [0.807, 0.897] | 0.8519 [0.8066, 0.8971] |
| R5 accuracy CI | 0.8601 [0.8148, 0.9012] | 0.860 [0.815, 0.901] | 0.8601 [0.8148, 0.9012] |
| R5 − always-S2 paired CI | +1.65 [0.0, 3.7] | +1.6 [−0.4, +3.7] | +1.65 [−0.41, 3.7] |
| H3d − always-S2 paired CI | +0.82 [−2.06, 3.7] | +0.8 [−2.1, +3.7] | +0.82 [−2.06, 3.7] |
| H3 − always-S2 paired CI | +0.41 [−2.47, 3.29] | +0.4 [−2.5, +3.3] | +0.41 [−2.47, 3.29] |

The R5 paired lower bound is the only value that changes materially (0.0 → −0.41).

### 3.3 Chosen convention and justification
- **Latency percentiles:** sorted index ⌊q·(n−1)⌋ (nearest-rank; the convention in `route_v3.py`).
- **Bootstrap endpoints:** sorted index ⌊α·B⌋ on the sorted resample statistics, with the seed stated in the manuscript.
- **Why this convention:** it is the one used to produce every stored `route_v3` summary and Tables 5 and 6. Adopting linear interpolation would have meant changing the stored `route_v3.json` summaries and the table values, not only the figures. The alternative values are recorded in `logs/derived_latency_percentiles.md`, so the choice can be reversed.
- **Not unified in code:** the two index rules differ in form (latency vs bootstrap), and the bootstrap streams differ across scripts (U12). Both are stated in the manuscript Metrics paragraph.

### 3.4 Changes made
- `analysis_v4_resolved.py` (new). Compared with `analysis_v4.py`: fig09 reads the stored per-item S1 timings and uses the nearest-rank convention; fig10 uses the same resampling procedure as Tables 5 and 6, so its intervals equal the tables. Nothing else was changed in the script (the backup `analysis_v4_pre_resolution_backup.py` is identical to the original).
- Outputs (new folders): `logs/v4_csv_resolved/` (15 CSVs) and `logs/v4_analysis_summary_resolved.md`; `paper/figures/v4_resolved/fig09_latency_distributions.{png,pdf}` and `fig10_bootstrap_uncertainty.{png,pdf}`.
- Manuscript: the fig10 image path and caption point to `v4_resolved`. Table 5 and Table 6 values are unchanged.

### 3.5 Original and corrected values (p95)

| Quantity | Original | Corrected or resolved | Note |
|---|---|---|---|
| H3d p95 | 13,202 (Table 5); 14,171.3 (fig09) | 13,202.0 (fig09 resolved; Table 5 unchanged) | nearest-rank |
| always-S2 p95 | 14,695.2 (Table 5); 14,700.0 (fig09) | 14,695.2 (both) | nearest-rank |
| Linear-convention values (not used in the paper) | — | H3d 14,171.3; R0 14,700.0; R5 14,569.0; H1 11,573.3; ORC 11,106.4 | in `logs/derived_latency_percentiles.md` |

### 3.6 Resolution status
**Resolved and documented.** One convention is stated; every figure and table that presents the same quantity uses it; the alternative is recorded. The H3d-vs-always-S2 p95 comparison (13.2 s vs 14.7 s) has the same direction under both conventions, but the gap is smaller under linear interpolation (14.2 s vs 14.7 s). The paper reports the nearest-rank value and says so.

---

## 4. Historical environment and reproducibility

### 4.1 Discrepancy
No historical `pip freeze`, lockfile or environment record exists for the original runs.

### 4.2 Evidence
- `s1s2bench/requirements.txt` exists and declares: numpy 2.3.5, scikit-learn 1.6.1, scipy 1.17.1, matplotlib 3.11.2, python-docx 1.1.2, pandas 2.2.3, then (in a block headed "Added in audit v5") reportlab 5.1.0, pypdf 6.21.4, pillow 13.0.0. Its header says "Tested with Python 3.13 on Linux".
- The archived `logs/archive_pre_audit_v5/requirements.txt.bak` declares the first six pins only. Those six are identical to `requirements.txt`.
- The earlier report that `requirements.txt` was missing was a path error. The file exists, so the conflict is resolved.
- Measured in the audit sandbox (`pip show`): Python 3.13.18; numpy 2.3.5; scikit-learn 1.6.1; scipy 1.17.1; matplotlib 3.11.2; pandas 2.2.3; python-docx 1.1.2; pillow 13.0.0; reportlab 5.1.0 and pypdf 6.21.4 (the last two were not installed at the first check).
- Usage checked by grep: scipy in `dev_sentiment_paired_check.py` and `verify_results.py`; pillow in `paper/build_pdf.py`; python-docx in `paper/build_docx.py`; no scanned `.py` file imports pandas.

### 4.3 Resolution
- `s1s2bench/environment/requirements-reconstructed-current.txt`: the declared pins, with comments giving the sandbox-installed versions and the scripts that use each package. It is labelled reconstructed/current. Its pins are the same as `requirements.txt` (checked).
- `s1s2bench/environment/ENVIRONMENT_PROVENANCE.md`: what is and is not established.
- `s1s2bench/environment/pip_freeze_CURRENT_audit_sandbox_not_historical.txt`: a 181-line freeze of the audit sandbox. It is not the historical environment.
- `s1s2bench/.gitignore`: excludes `.env`, `config_keys.txt`, `__pycache__`, `*.pyc` and `.pytest_cache`.

### 4.4 Limits
- Historical versions are not claimed.
- Results that depend on library numerics may differ on other versions. `LinearSVC` is the known case (Section 6).

### 4.5 Resolution status
**Partly resolved.** A reproducible current environment is recorded. The historical environment cannot be recovered (U8).

---

## 5. Missing dependencies for `violations_offline.py`

### 5.1 Discrepancy
The recovery report said `run_v02.py` and `real_figures.py` were missing from the HARP set.

### 5.2 Evidence
- Both exist in `/home/user/s1s2bench/`. The earlier statement was wrong: they were absent only from the recovery folder and the nine-file list.
- `violations_offline.py` imports: `adapters`, `bench`, `clean_protocol`, `llm_adapters`, `real_figures`, `run_v02`, `s1_v3`. Scanning these modules for local imports gives a longer chain: `run_v02.py` imports `adapters`, `bench`, `figs`, `figs2`, `harp`, `learn_router`, `llm_adapters`, `metrics`, `runner` and `textmodel`; `real_figures.py` imports `bench`, `llm_adapters`, `run_v02` and `textmodel`; `llm_adapters.py` imports `adapters`, `bench` and `usage_guard`. All these files exist in `s1s2bench/`.
- Import-time behaviour: the top-level code of `run_v02.py` and `real_figures.py` is module-level assignments and an `if __name__ == "__main__"` block (so importing does not run the experiment). `real_figures.py` inserts its folder into `sys.path` and sets matplotlib's non-interactive backend. `llm_adapters.load_env()` is called only inside adapter constructors, which `violations_offline.py` does not create.
- **Reproduction (measured, isolated copy `discrepancy_backups/repro2/`):** `violations_offline.py` regenerated `logs/violations_offline.json` and `_summary.md`, byte-identical to the stored files.

### 5.3 Resolution
- Copies are in `/home/user/original_paper_artifacts/current/s1s2bench/`: `run_v02.py`, `real_figures.py`, and the transitive local modules `figs.py`, `figs2.py`, `harp.py`, `learn_router.py`, `metrics.py`, `runner.py`, `textmodel.py`. Each copy was verified with `cmp`.
- The complete set to include for `violations_offline.py` is: `violations_offline.py`, `adapters.py`, `bench.py`, `clean_protocol.py`, `llm_adapters.py`, `usage_guard.py`, `s1_v3.py`, `run_v02.py`, `real_figures.py`, `figs.py`, `figs2.py`, `harp.py`, `learn_router.py`, `metrics.py`, `runner.py`, `textmodel.py`.
- `harp.py` is in this set. It is identical to the copy in `router_app/` (checked earlier in the session).

### 5.4 Resolution status
**Resolved.** Writing replacement implementations was not needed and was not done.

---

## 6. Figures and reproducibility

### 6.1 Method
`analysis_v4.py` was run in an isolated copy (`discrepancy_backups/repro/`), and the resolved version in a second copy (`repro2/`), so that `run_selection()` (which rewrites `logs/s1_selection.*`) could not touch the originals.

- **First run (stored code, live timing):** 13 of 15 CSVs byte-identical. `fig09_latency.csv` differs (live timing). `heldout_item_table.csv` differs only in the S1 per-item latency column; all other columns are identical. `s1_selection.json` and `.md` identical.
- **Second run (resolved code, stored timings):** 13 of 15 CSVs byte-identical. `fig09` and `fig10` differ, as intended (Section 3). `s1_selection.json` differs in one candidate's NLI accuracy and macro-F1: SVC-tfidf-C1-bal, 0.4583 → 0.4566 (macro-F1 0.4579 → 0.4561). The cause is `LinearSVC` without a fixed `random_state`. No selected model changed.

### 6.2 Per-figure record
Key: **V** verified (regenerated output identical, or manuscript values checked against the stored file); **C** changed in this pass (Section 3); **N** not embedded or not checked in this pass.

| Figure | Generator | Source | Metric and method (from code) | Manuscript check | Status |
|---|---|---|---|---|---|
| v4 fig01 composition | `analysis_v4.py` | `bench_v02_items_provenance.jsonl`; route rows | item counts by family and source | held-out counts checked against the text (e.g. 12 CLINC150 and 19 Banking77 among 31 intent items) | V |
| v4 fig02 by source | `analysis_v4.py` | held-out rows | per-source accuracy; `boot_mean` (5,000 resamples, NumPy seed 0, `np.percentile`) | intervals not quoted in the text (small groups; U6) | V (numbers); U6 |
| v4 fig03 cost vs accuracy | `analysis_v4.py` | `route_v3.json` | policy accuracy, cost, interval | checked against the text and Table 4 | V |
| v4 fig04 reliability | `analysis_v4.py` | route rows (S1 confidence) | reliability bins as coded in the script | overall ECE 0.0484 (`route_v3.json`, `_calibration.ece_10bin`) | V (overall); per-family not checked |
| v4 fig05 confusions | `analysis_v4.py` | route rows | off-diagonal counts | no quoted numbers | V (reproduced) |
| v4 fig06 difficulty and length | `analysis_v4.py` | route rows | accuracy by difficulty bin and prompt-length quartile | no quoted numbers | V (reproduced) |
| v4 fig07 threshold sweep | `analysis_v4.py` | held-out rows | exploratory sweep on held-out | labelled exploratory in the manuscript | V (reproduced); exploratory |
| v4 fig08 per family | `analysis_v4.py` | route rows | per-family accuracy | per-family text values not checked in this pass | N (checked later if needed) |
| v4 fig09 latency | `analysis_v4.py` (resolved: `analysis_v4_resolved.py`) | stored per-item S1; S2 wall-clock; H3d routed | p50 and p95 | Table 5 note; not embedded in the body | **C**: nearest-rank, `v4_resolved`; U5 |
| v4 fig10 bootstrap | `analysis_v4.py` (resolved as above) | route rows | accuracy CIs (2,000); paired CIs (5,000) | embedded at manuscript bootstrap figure; matches Tables 5 and 6 | **C**: `v4_resolved` |
| v4 fig11 failures | `analysis_v4.py` | route rows; `violations_offline.json` | counts | counts 133, 38, 12, 5, 87, 31, 56 match the text | V |
| v4 fig12 ablation | `analysis_v4.py` | route rows; violations | routed accuracy, S2 share, violations | matches Table 4 and the text | V |
| v3 frontier, reliability, per-family, latency ECDF (`v3_fig_*`) | `fig_v3.py` | `route_v3.json`; `route_v3_rows.jsonl` | as in `fig_v3.py` | `v3_fig_frontier` embedded | **N**: not regenerated in this pass (U10) |
| paper fig01 HARP flow | `make_figures.py` | none (schematic) | none | embedded | N/A |
| `paper/figures/fig02_threshold_sweep.png`, `fig03_s1_family_accuracy.png` | not established | not established | not established | not checked | **N**: provenance not established in this pass |

Note: "v4 fig01" (data composition, from `analysis_v4.py`) and "paper fig01" (HARP flow schematic, from `make_figures.py`) are different figures.

### 6.3 Changes to figures
- fig09 and fig10 were regenerated as `v4_resolved` because they presented the same quantities as Tables 5 and 6 under different conventions or resampling streams. This is a methodological correction. The stored v4 files are preserved.
- No other figure was changed. No figure was redesigned.

---

## 7. Files

### 7.1 Created (new paths; no existing file overwritten)

| Path | Purpose | Section |
|---|---|---|
| `/home/user/s1s2bench/dev_sentiment_paired_check.py` and `logs/dev_sentiment_paired_check.json` / `.md` | dev-only paired sentiment comparison | 1 |
| `/home/user/s1s2bench/derived_latency_percentiles.py` and `logs/derived_latency_percentiles.json` / `.md` | both percentile conventions; CI and paired recomputation; checked against `route_v3_paired.json` (zero mismatches) | 2, 3 |
| `/home/user/s1s2bench/analysis_v4_resolved.py` | resolved analysis script | 3, 6 |
| `/home/user/s1s2bench/analysis_v4_pre_resolution_backup.py` | byte-identical copy of `analysis_v4.py` | 3, 6 |
| `/home/user/s1s2bench/logs/v4_csv_resolved/` (15 CSVs); `logs/v4_analysis_summary_resolved.md` | regenerated outputs | 3, 6 |
| `/home/user/paper/figures/v4_resolved/` (fig09, fig10; PNG and PDF) | regenerated figures | 3 |
| `/home/user/s1s2bench/environment/` (3 files) | environment provenance | 4 |
| `/home/user/s1s2bench/.gitignore` | excludes secrets and caches | 4 |
| `/home/user/original_paper_artifacts/current/s1s2bench/`: `run_v02.py`, `real_figures.py`, `figs.py`, `figs2.py`, `harp.py`, `learn_router.py`, `metrics.py`, `runner.py`, `textmodel.py` | copies of dependencies | 5 |
| `/home/user/paper/paper_src_pre_discrepancy_resolution.md` | manuscript source before this pass | 8 |
| `/home/user/discrepancy_backups/` | pre-pass manifest; manuscript backups; `repro/`, `repro2/` (isolated reproduction copies, not sources of record); `SCRIPT_HASHES_POST_PASS.sha256` | 9 |
| `/home/user/FINAL_SUBMISSION/previous_versions/pre_discrepancy_resolution/` | FINAL DOCX, PDF and source before this pass | 7.2 |
| `/home/user/FINAL_SUBMISSION/DISCREPANCY_RESOLUTION_REPORT.md` | this report | — |

### 7.2 Modified

| Path | Change |
|---|---|
| `/home/user/paper/paper_src.md` | Ten exact-match replacements (E1–E8) in the first edit pass, and one correction in the second pass (the Table 5 note now names the `v4_resolved` folder). Section 8.2 lists them |
| `/home/user/paper/S1S2_routing_paper.docx` and `.pdf` | Rebuilt from the edited source. The DOCX differs from the pre-pass build in 19 paragraphs, all intended (checked paragraph by paragraph). The PDF text contains the new strings |
| `/home/user/paper/references.bib` | Regenerated by `build_docx.py`; byte-identical to the pre-pass file (`cmp`) |
| `/home/user/FINAL_SUBMISSION/Research_Paper_Final.docx`, `Research_Paper_Final.pdf`, `Research_Paper_Final_source.md` | Synchronised with the rebuilt paper (`cmp`) |
| `/home/user/original_paper_artifacts/RECOVERY_REPORT.md` | Corrections to the dependency items in sections 6.7 and 6.8; new section 7 |

### 7.3 Not modified
The original logs, data and code: `s1s2bench/logs/` (including `s1_selection.*`, `route_v3.*`, `route_v3_rows.jsonl`, `route_v3_paired.*`, `violations_offline.*`, `s1_baselines_dev.*`, `v4_csv/*`, `heldout_item_table.csv`, `RESULTS_VERIFICATION.csv`, `archive_pre_audit_v5/`), `s1s2bench/data/` (including `bench_v02_items.jsonl`), the original `.py` files (listed in Section 9), the stored v4 figures in `paper/figures/v4/`, and the recovered copies in `original_paper_artifacts/` (apart from the report). Verified in Section 9.

---

## 8. Original and corrected values

### 8.1 Values

| Item | Original | Corrected or resolved | Status |
|---|---|---|---|
| S1 p50 (Table 5 note) | 1.6 ms | 1.52 ms (stored per-item run); repeat run 1.56 ms | Corrected to the stored value; 1.6 withdrawn |
| S1 p95 (Table 5 note) | not stated | 2.74 ms (stored); repeat run 2.44 ms | Added |
| Batch-amortised S1 (Table 5 note) | "sub-millisecond (0.3 to 0.4 ms p50 across two runs)" | same values, explicitly labelled batch-amortised (measurement A) | Labels clarified |
| Sentiment baseline comparator | "logistic regression word 0.667" | also NB word-counts 0.679 (0.675 F1); difference +0.016 F1, interval includes zero | Added |
| Selection claim | "best out-of-fold macro-F1 candidates in each family" | "in each family's six-candidate grid"; baseline exception stated | Qualified |
| H1 sentiment routing | not stated | H1 routes 26 sentiment items to S1 (S1 correct on 17, cheap model on 21); H3 and H3d route none | Added |
| fig10 always-S2 accuracy CI | 0.7942–0.8889 | 0.7984–0.8889 (= Table 5) | Figure regenerated |
| fig10 H3d accuracy CI | 0.8066–0.8930 | 0.8066–0.8971 (= Table 5) | Figure regenerated |
| fig10 R5 paired CI | +1.65 [0.0, 3.7] | +1.65 [−0.41, 3.7] (= Table 6) | Figure regenerated |
| fig09 H3d p95 | 14,171.3 | 13,202.0 (nearest-rank; = Table 5) | Figure regenerated |
| fig09 always-S2 p95 | 14,700.0 | 14,695.2 (= Table 5) | Figure regenerated |
| Table 5 and Table 6 values | as published | unchanged | Confirmed |
| Limitations numbering | duplicate item 9; no item 10 | items 1–12 in order; item 10 is new (run-to-run variation and sentiment choice) | Corrected |

### 8.2 Manuscript edits (`paper_src.md`)
1. Methods, selection: six candidates listed; baselines stated not to enter the selection.
2. Baseline paragraph: NB word-counts reported with the decision.
3. Results, selection sentence: qualified.
4. Routing: H1 sentiment statement; H3 and H3d statement.
5. Table 5 note: measurements A and B separated; stored values; repeat run; percentile conventions; retries not logged (existing statement kept).
6. Metrics paragraph: bootstrap endpoint and latency percentile conventions; seed.
7. Bootstrap figure: path changed to `figures/v4_resolved/`; caption updated.
8. Limitations: items renumbered; item 10 added.
9. Table 5 note: `v4` changed to `v4_resolved` folder (second pass).

### 8.3 Justification
Each edit states a fact the evidence supports. No number in Table 4, 5 or 6 was changed. The only figures that changed present the same quantities as Tables 5 and 6, and now agree with them.

---

## 9. Preservation check

- Before any change in this pass, SHA-256 hashes were recorded for 158 files: `s1s2bench/logs` (63), `s1s2bench/data` (42), and `original_paper_artifacts` (`current/` 44, `archived/` 7, `RECOVERY_REPORT.md`, `SHA256SUMS.txt`). Manifest: `/home/user/discrepancy_backups/ORIGINAL_ARTIFACTS_PRE_RESOLUTION.sha256`.
- After all changes, `sha256sum -c` gave **157 OK**. The one mismatch is `original_paper_artifacts/RECOVERY_REPORT.md`, edited on purpose (Section 7.2). All other 157 files are unchanged.
- **Original `.py` code files are not covered by that baseline.** For these, the evidence is: (a) the action log records no edit to any original script in this pass; (b) seven scripts have identical copies in `original_paper_artifacts/current/` and match them (`s1_v3.py`, `route_v3.py`, `analysis_v4.py`, `clean_protocol.py`, `violations_offline.py`, `s1_baselines_dev.py`, and `provenance_v4.py`, which is listed in the recovery manifest); (c) 41 of the 44 `.py` files in `s1s2bench/` still have the restore timestamp, and the three created in this pass do not. Six scripts (`paired_diff.py`, `bench.py`, `adapters.py`, `llm_adapters.py`, `verify_results.py`, `fig_v3.py`) have no preserved copy. A SHA-256 manifest of all 44 `.py` files as they stand after this pass is at `/home/user/discrepancy_backups/SCRIPT_HASHES_POST_PASS.sha256`, so future changes can be detected. This is a post-pass baseline, not evidence of the pre-pass state.
- New files under the baseline folders (not modifications): `current/s1s2bench/{run_v02, real_figures, figs, figs2, harp, learn_router, metrics, runner, textmodel}.py`; `s1s2bench/logs/{dev_sentiment_paired_check.*, derived_latency_percentiles.*, v4_analysis_summary_resolved.md}`; `s1s2bench/logs/v4_csv_resolved/` (15 files).
- `SHA256SUMS.txt` in the recovery folder was **not** changed in this pass. It does not cover the new copies or the edited report. The earlier 29-entry version cannot be recovered (RECOVERY_REPORT section 6.1).

---

## 10. Unresolved discrepancies and limitations

| ID | Item | Why it remains open | What would close it |
|---|---|---|---|
| **U1** | NB word-counts scores higher on dev (macro-F1 0.675 vs 0.659) but is not selected. Its held-out effect is unmeasured. | A change would need a second held-out evaluation. The dev difference is within noise. | Author decision on extending the grid; a fresh held-out set; or report as is. |
| **U2** | Origin of the 1.6 ms value (earlier manuscript text and `PROJECT_AUDIT.md`). | No preserved run produces it. | Not possible from the workspace. Withdrawn. |
| **U3** | Live S1 timing varies between runs (p50 1.52 vs 1.56; p95 2.74 vs 2.44). | Depends on machine state. | Fixed timing protocol; repeated runs with reported spread. |
| **U4** | `LinearSVC` candidates have no fixed `random_state`. One candidate's NLI accuracy moved from 0.4583 to 0.4566 between regenerations. No selected model changed. | Fixing the seed would change stored candidate scores, so it was not done. | Set `random_state=0`, regenerate, check whether any selection changes, and report both. |
| **U5** | fig09's HARP series combines measurement A (batch-amortised, for S1-routed items) with S2 wall-clock times. | fig09 is not embedded in the manuscript body. | Caption note, or per-item S1 timings in the routed series. |
| **U6** | fig02 per-source intervals use a separate bootstrap. | Not quoted in the text; groups are small. | Same procedure as Table 5, if per-source intervals are quoted. |
| **U7** | `verify_results.py` uses 10,000 resamples on another stream. Its R5 lower bound is 0.0; Table 6 gives −0.41. | Audit script, not a source of reported values. | Describe as a Monte-Carlo sensitivity check. |
| **U8** | The historical Python environment cannot be recovered. reportlab and pypdf were absent at the first check. | No record exists. | Not possible from the workspace. |
| **U9** | The earlier 29-entry `SHA256SUMS.txt` was overwritten and cannot be restored. | No pre-change copy. | Not possible. |
| **U10** | The `v3_fig_*` figures were not regenerated in this pass. | Inputs were checked; the script was not run in an isolated copy. | Run `fig_v3.py` in an isolated copy and compare. |
| **U11** | The order in which the baseline check and the selection were run cannot be established from the files. | No timestamps or logs record it. | Git history, or an author statement. |
| **U12** | Two index rules are used for percentiles (latency: ⌊q(n−1)⌋; bootstrap: ⌊αB⌋), and the bootstrap streams differ across scripts. | Both reproduce stored values. Unifying them would change stored values. | Documented. A future version could use one rule and report both. |
| **U13** | S2 latency is wall-clock time; whether retries are included was not logged. | Logging limitation (stated in the Table 5 note). | A logged retry count. |
| **U14** | Only one held-out set (243 items). Intervals are about ±5 points. | Benchmark size. | A fresh held-out dataset. |
| **U15** | Six code files have no preserved copy, so their pre-pass hashes are unknown (Section 9). | Not recorded before this pass. | Git history, or the author's own copy. |
| **U16** | Provenance of `paper/figures/fig02_threshold_sweep.png` and `fig03_s1_family_accuracy.png` is not established. Per-family text values for v4 fig08 were not checked. `v3_fig_*` not regenerated (U10). | Not checked in this pass. | Checks on the generators and text. |

### 10.1 Summary
- **Resolved:** the sentiment baseline is characterised and documented (held-out question U1 remains); the latency value matches the stored evidence; the percentile convention is stated and the two figures that disagreed with the tables are regenerated; the environment is recorded as reconstructed; the missing dependencies were found and copied, and the complete import set is listed; figure provenance is recorded for the figures checked.
- **Not resolvable from the workspace:** U2, U8, U9, U11, U15.
- **Decisions for the author:** U1 (grid extension and any new held-out evaluation); U4 (fixing the seed and whether to re-select).
