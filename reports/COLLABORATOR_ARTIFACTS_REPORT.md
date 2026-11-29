# Collaborator artifact report: HARP experimental files

Prepared 2026-10-17 (Asia/Calcutta). Package root: `/home/user/collaborator_requested_original_artifacts/`.

**How this package was made.** Every log, script, environment and figure file here is a byte-for-byte copy of a file in the workspace (this report and the manifest are the only files written here). Each copy was hash-checked against its source when it was made. No original file was moved, renamed or overwritten. No experiment was rerun, no result was edited, no model selection was changed, and no secret file was copied. `SHA256SUMS.txt` in the package root lists all 114 files (including the report) and verifies.

**Words used in this report.**
- *Verified (identical copies)*: the same bytes appear in more than one independent workspace location. This shows the file has not changed since it was copied. It does **not** show that the file is the one used for the original run.
- *Primary*: the copy I placed in the main folder for a requested name.
- *Alternate*: a different surviving version, kept so the collaborator can compare.
- *Not original*: a rerun, trial, sensitivity variant or regenerated copy. Labelled `NOT_ORIGINAL` or `NOT ORIGINAL` in the filename or folder.

**Requested name note.** The request says `Logs/`. The project folder is `logs/` (lower case). I used the project's name.

---

## 0. Short answer

- **Can be sent now (with the caveats in Section 6):** the four requested logs, the two requested scripts, the v4 figure and analysis scripts, `violations_offline.py`, the v4 and v3 figure outputs, the v4 CSVs, and the declared requirements.
- **Surviving versions that disagree:** `route_v3.json` and `route_v3_rows.jsonl` exist in two versions. They differ only in the S1 latency fields. `route_v3.py` also exists in two versions, which differ only by a docstring and by a term that cannot change any result on this benchmark.
- **Missing and not recoverable:** the original `pip freeze`, the Python version used for the original runs, and any dated run record. The workspace also has no pre-change copy of `s1_v3.py` or `analysis_v4.py`.
- **Not original:** the environment listings from the current audit sandbox, the regenerated `s1_selection.json`, the seed-0 `s1_v3.py`, the `harp_trial` outputs, and the post-resolution figure script `analysis_v4_resolved.py`.

---

## 1. Every requested filename

Hashes are the first 16 hex characters. Full hashes are in `SHA256SUMS.txt`.

| # | Requested name | Found? | Where it was found (original workspace location) | Archived or current | Provenance verdict | Package location |
|---|---|---|---|---|---|---|
| 1 | `Logs/s1_selection.json` (= `logs/s1_selection.json`) | Yes | `/home/user/s1s2bench/logs/s1_selection.json` (a87cb766c6ada2b1). Identical copies in `harp_trial/logs/`, `original_paper_artifacts/current/`, `discrepancy_backups/repro/`. | Current | **Verified (identical copies); primary; original run not independently verified.** Only surviving copy with this content. Its `_s1_selection` block matches both `route_v3.json` versions. The regenerated copy differs (see Section 3). | `original_logs/s1_selection.json` |
| 2 | `Logs/route_v3.json` | Yes, **two versions** | Current: `/home/user/s1s2bench/logs/route_v3.json` (a923d9d4bcb4899b). Pre-patch: `/home/user/s1s2bench/logs/archive_pre_audit_v5/route_v3.json` (95b69e6c05a399c1). | Current and archived | **Primary: current. Alternate: pre-patch archive. Neither is verified as the single manuscript run.** The two agree on every reported non-timing value. They differ only in R1 batch-amortised S1 latency. | `original_logs/route_v3.json` (current); `original_logs/alternate_versions/route_v3__archive_prepatch.json` |
| 3 | `Logs/route_v3_rows.jsonl` | Yes, **two versions** | Current: `/home/user/s1s2bench/logs/route_v3_rows.jsonl` (d057b6b7860d41f2). Pre-patch: `logs/archive_pre_audit_v5/route_v3_rows.jsonl` (a47c6a9191156046). | Current and archived | **Same status as #2.** 1,701 rows in each. All route, correctness, policy, cost and id fields are identical. 474 `latency` fields differ. | `original_logs/route_v3_rows.jsonl`; `original_logs/alternate_versions/route_v3_rows__archive_prepatch.jsonl` |
| 4 | `Logs/s1_baselines_dev.md` | Yes | `/home/user/s1s2bench/logs/s1_baselines_dev.md` (55da8aaea833c27c). Identical copy in `FINAL_SUBMISSION/TABLES/` and in the archived snapshot. | Current | **Verified (identical copies); probable original; single surviving version.** Sentiment row "NB word+char counts (as in S1 selection)" gives 0.664 / 0.659, which agrees with the selected NB-count dev values (0.6637 / 0.6586). The companion `s1_baselines_dev.json` is included. | `original_logs/s1_baselines_dev.md` (+ `.json`) |
| 5 | `s1_v3.py` | Yes, one version | `/home/user/s1s2bench/s1_v3.py` (456d2049d387bcd8). Identical in `harp_trial/`, `original_paper_artifacts/current/`, and all audit and discrepancy copies. A seed-0 variant (52bfb23ace55106f) exists only in `audit_iso/u4_seed0/` and is **not original**. | Current | **Recovered; historical identity not verified.** No pre-change copy exists. | `original_scripts/s1_v3.py`; the seed-0 variant is in `original_scripts/alternate_versions/` and labelled not original |
| 6 | `route_v3.py` | Yes, **two versions** | Current: `/home/user/s1s2bench/route_v3.py` (54dc4c72…). Pre-patch: `logs/archive_pre_audit_v5/route_v3.py.bak` (be0fc5638fd87d11). | Current and archived | **Primary: current. Alternate: pre-patch. Which one ran the original is not established.** The manuscript (line 152) says an earlier script omitted the prompt-length term, that the term was restored, and that the routing evaluation was re-run with identical accuracies, routes and costs. The current file includes the term that manuscript Eq. 2 states. The code approximates prompt tokens as characters ÷ 4. | `original_scripts/route_v3.py`; `original_scripts/alternate_versions/route_v3.py.bak__archive_prepatch` |
| 7 | Original Python environment (`pip freeze`) | **No** | Not found. A search of the workspace for `pip freeze` files, lock files, conda files, Dockerfiles and `pyproject`/`Pipfile` returned none that describe the original run. | n/a | **Not recovered.** | None (see Section 4) |
| 8 | Python version of the original run | **No** | Only a comment in `requirements.txt`: "Tested with Python 3.13 on Linux." It is undated and unverified. | n/a | **Declared only.** | `environment/requirements.txt` (comment) |
| 9 | Declared package versions (`requirements.txt` or equivalent) | Yes, two versions | Current: `/home/user/s1s2bench/requirements.txt` (79f6799bfd6eb103). Archived: `logs/archive_pre_audit_v5/requirements.txt.bak` (94b7a1ef4b48f33c), also in `original_paper_artifacts/archived/`. | Current and archived | **Declared; not measured.** The `.bak` has the six original pins. The current file adds reportlab, pypdf and pillow in a block commented "Added in audit v5". | `environment/requirements.txt` (current); `environment/requirements_ORIGINAL_six_pins__archive_pre_audit_v5.bak.txt` |
| 10 | Environment record of the audit sandbox | Yes | `environment/` in the project (ENVIRONMENT_PROVENANCE.md, a requirements listing, and a 181-line `pip freeze`). | Current | **Reconstructed/current. Not a record of the original environment.** The file says so itself. | `environment/ENVIRONMENT_PROVENANCE.md`; `environment/CURRENT_SANDBOX_NOT_HISTORICAL/` |
| 11 | `analysis_v4.py` | Yes, one version | `/home/user/s1s2bench/analysis_v4.py` (8635aeab2600677f). Identical in `analysis_v4_pre_resolution_backup.py` and in all copies. | Current | **Recovered; probable original; historical identity not verified** (no pre-change copy). In a rerun in `discrepancy_backups/repro/`, 13 of 15 CSVs were byte-identical. The two that differed (`fig09_latency.csv` and `heldout_item_table.csv`) differ only in timing fields. | `figure_scripts/analysis_v4.py` |
| 12 | `violations_offline.py` | Yes, one version | `/home/user/s1s2bench/violations_offline.py` (1d7fab7cb40baf54). Identical in all copies. | Current | **Verified reproducible.** Its outputs `logs/violations_offline.json` (1aa82c64b330fecd…) and `_summary.md` (62d7951108d96f1c…) are byte-identical between the workspace and the `repro2` rerun. Historical code identity not verified. | `figure_scripts/violations_offline.py`; outputs in `generated_outputs/analysis/` |
| 13 | Other v4 plotting or figure scripts | Yes | See Section 2 (figure scripts table). | Current | See Section 2. | `figure_scripts/` |
| 14 | Corresponding generated outputs | Yes | `paper/figures/v4/`, `paper/figures/v4_resolved/`, `logs/v4_csv/`, `logs/v4_csv_resolved/`, `paper/figures/v3_*`, `logs/*_rerun.log`, `logs/v4_run.log`. | Current | See Section 2. | `generated_outputs/` |

---

## 2. Figure-generation and analysis scripts

| Script | Versions found | Used for (manuscript figures) | Status | Package location |
|---|---|---|---|---|
| `analysis_v4.py` | One (8635aeab…), plus an identical `analysis_v4_pre_resolution_backup.py` | Embedded fig02 (accuracy by source), fig03 (cost–accuracy), fig11 (failures), fig12 (ablation) and the other v4 figures (`paper/figures/v4/`) | Recovered; probable original | `figure_scripts/analysis_v4.py` |
| `analysis_v4_resolved.py` | Current (f90b675626c9c52f, includes this pass's fig09 label change). Before the label change: fcbe31644980f206. | fig10 (bootstrap, embedded from `figures/v4_resolved/`), fig09 (latency, not embedded in the body) | **Post-resolution; not original.** Its fig10 uses the route_v3 and paired_diff bootstrap procedures, which differs from `analysis_v4.py` (see Section 3). | `figure_scripts/analysis_v4_resolved.py`; the pre-label version in `figure_scripts/alternate_versions/` |
| `violations_offline.py` | One (1d7fab7c…) | Violation counts (`logs/violations_offline*`) | Verified reproducible (Section 1, #12) | `figure_scripts/violations_offline.py` |
| `fig_v3.py` | One (4cf77a97…), identical in all copies | `v3_fig_frontier`, `v3_fig_reliability`, `v3_fig_per_family` (embedded in the body) and `v3_fig_latency_ecdf` | Verified in isolation: the four regenerated `v3_fig_*.png` are byte-identical to the stored files (audit U10). | `figure_scripts/fig_v3.py` |
| `paper/make_figures.py` | One (a06f04f7…) | `fig01_harp_flow.png` (embedded; a REAL schematic with no data). Its `fig_sweep` and `fig_s1_family` variants (fig02 and fig03 names) hard-code values and are **not** embedded. Its EXAMPLE functions are synthetic and carry a red banner. | Mixed. Only the flow schematic is embedded. | `figure_scripts/make_figures.py` |
| `real_figures.py` | One (5ff0a7fb…) | Imported by `violations_offline.py`; not an embedded figure source | Transitive dependency | `figure_scripts/supporting_modules/real_figures.py` |
| Other local modules needed by `violations_offline.py` (`adapters`, `bench`, `figs`, `figs2`, `harp`, `learn_router`, `llm_adapters`, `metrics`, `run_v02`, `runner`, `textmodel`, `usage_guard`) | One version each | Transitive dependencies | Copied unchanged. `llm_adapters.py` reads API keys only inside its constructors. No key is in the package. | `figure_scripts/supporting_modules/` |

**Figure reproduction checks.**
- The post-resolution script, run in an isolated copy, produced 9 of 12 figure PNGs byte-identical to the stored v4 figures (fig01, 02, 03, 05, 06, 07, 08, 11, 12).
- fig04 differs by 48 pixels, each by at most one intensity level. This is rendering-level noise. Its CSV inputs were identical in the same run. The cause was not traced.
- fig09 and fig10 differ by design. These are the two figures changed in the discrepancy-resolution pass.

**Generated outputs in the package** (`generated_outputs/`):
- `figures_v4/` (24 files, from `analysis_v4.py`)
- `figures_v4_resolved/` (fig09 with this pass's label change; fig10). The fig09 file before the label change is in `previous_before_label_change/`.
- `figures_v3/` (4 `v3_fig_*` plus `fig01_harp_flow.png`)
- `csv_v4/` (15 CSVs), `csv_v4_resolved/` (15 CSVs)
- `analysis/` (`violations_offline.json`, `violations_offline_summary.md`)
- Run logs: `original_logs/run_logs/` (`route_v3_rerun.log`, `v4_run.log`, `fig_v3_rerun.log`)

---

## 3. Differences between versions

| Pair | What differs | Size | Interpretation |
|---|---|---|---|
| `route_v3.json` current vs archive | R1 always-S1 `latency_p50_ms` 0.4 vs 0.3; `latency_p95_ms` 1.3 vs 1.2 | 2 fields | S1 batch-amortised timing from two runs. The manuscript states "0.3 to 0.4 ms p50 across two runs". |
| `route_v3_rows.jsonl` current vs archive | `latency` field in 474 of 1,701 rows | 474 fields | Same cause as above. All other fields are identical. |
| `route_v3.json` current vs `harp_trial` | R1 p50 0.4 vs 0.3; p95 1.3 vs **0.9** | 2 fields | The `harp_trial` run is a separate clean trial, not an original. Not in the main folder. |
| `route_v3.py` current vs `.bak` | Line 43: docstring. Line 46: added `d += 0.10 * (len(prompt)//4 > 200)` | 2 lines | The added term matches manuscript Eq. 2. On the 243 held-out items the longest prompt is 494 characters (123 tokens by len//4), so the term never fires on the held-out set. |
| `s1_selection.json` current vs regenerated (`discrepancy_backups/repro2`) | NLI `SVC-tfidf-C1-bal` accuracy 0.4583 → 0.4566; macro-F1 0.4579 → 0.4561 | 2 values | The LinearSVC candidate has no fixed `random_state`, so regenerated runs can differ (audit U4). No selected model changes. The regenerated file is **not** the source of record. The historical value 0.4583 appears in the manuscript's limitations paragraph (line 383). |
| `s1_v3.py` current vs `u4_seed0` | `random_state=0` added to two LinearSVC calls | 2 lines | Sensitivity variant only. Not original. |
| `requirements.txt` current vs `.bak` | Three lines added in audit v5: reportlab 5.1.0, pypdf 6.21.4, pillow 13.0.0 | 3 lines | The original declared set is the six-pin `.bak`. |
| `analysis_v4_resolved.py` before vs after this pass's label change | fig09 axis labels, title and S1 annotation format | Display only | Same CSVs (15/15 identical). |

Modification times are not usable as evidence. The copies share one restore timestamp (2026-11-29 09:29), which is later than the current date (2026-10-17). They reflect the workspace restore, not the experiment.

---

## 4. Missing files and unavailable historical information

1. **Original `pip freeze`.** Not recovered. No lock file, conda file, Dockerfile or dated environment record exists in the workspace. The only environment record is `requirements.txt` (six original pins, plus three audit-v5 additions).
2. **Python version of the original run.** Not recovered. The only statement is the comment "Tested with Python 3.13 on Linux" in `requirements.txt`. It has no date and is unverified.
3. **Measured versions of numpy, scikit-learn, scipy, pandas and others.** Not available for the original runs. The declared pins are in `environment/requirements.txt`. The versions in `CURRENT_SANDBOX_NOT_HISTORICAL/` were measured on the current audit sandbox and are **not** the original versions.
4. **Pre-change copies of `s1_v3.py` and `analysis_v4.py`.** None exist. Their identity with the original code cannot be shown.
5. **Historical hashes for four code files.** `s1_v3.py`, `route_v3.py`, `analysis_v4.py` and `violations_offline.py` are not in the pre-resolution hash baseline (`discrepancy_backups/ORIGINAL_ARTIFACTS_PRE_RESOLUTION.sha256`). Their present hashes are recorded now, but identical copies in other snapshots were made from the same workspace, so they do not prove the historical state.
6. **Earlier SHA-256 manifest.** The original 29-entry `SHA256SUMS.txt` was overwritten and cannot be recovered. The package manifest is new.
7. **Dated run records.** No original run log has a timestamp, host or interpreter line. `s1_selection.json` has an `_audit` block with split counts only.
8. **The 1.6 ms latency value** cited in an earlier draft has no artifact. It was withdrawn from the manuscript.
9. **Dataset needed to rerun.** Not copied into this package, because the request asked for logs and code. It is `data/bench_v02_items.jsonl` (SHA-256 da104199e22ceaf9…; 1,135 items), plus `train_pool.jsonl` and `clean_split_manifest.json` in the project `data/` and `logs/` folders. Provide these on request.
10. **Timing reproducibility.** S1 latency is measured wall-clock time on one sandbox. Reruns differ (repeat p50 1.56 ms against 1.52 ms in the stored single-call file). Timing fields cannot be reproduced exactly.
11. **Run order.** Not establishable from the logs.

---

## 5. Reconstructed, regenerated or trial files (not original)

These files are in the package only for comparison, and each is labelled.

| File in package | What it is | Why it is not original |
|---|---|---|
| `environment/CURRENT_SANDBOX_NOT_HISTORICAL/*` | Versions measured in the current audit sandbox (Python 3.13.18 and others) | Measured now, not at the time of the experiments |
| `original_logs/alternate_versions/s1_selection__regenerated_repro2_NOT_ORIGINAL.json` | Regenerated selection run | Differs in NLI SVC row (Section 3) |
| `original_logs/alternate_versions/route_v3__harp_trial_NOT_ORIGINAL.json` and `route_v3_rows__harp_trial_NOT_ORIGINAL.jsonl` | Clean trial run | Separate run; S1 latency differs |
| `original_scripts/alternate_versions/s1_v3__u4_seed0_SENSITIVITY_NOT_ORIGINAL.py` | Seed-0 variant | Added `random_state=0`; sensitivity analysis only |
| `figure_scripts/analysis_v4_resolved.py` and `generated_outputs/figures_v4_resolved/fig09_*`, `fig10_*` | Post-resolution script and its figures | Written in the discrepancy-resolution pass; fig10 uses a different bootstrap procedure from `analysis_v4.py` |
| `figure_scripts/alternate_versions/analysis_v4_resolved__before_fig09_label_change.py` | Earlier resolved script | Same as above, before this pass's label change |
| `generated_outputs/figures_v4_resolved/previous_before_label_change/fig09_*` | Earlier fig09 | Before this pass's label change |
| `environment/requirements.txt` | Current declared set | Includes three audit-v5 additions; the original six pins are in the `.bak` |

---

## 6. Caveats to send with the package

1. **Do not describe any file as the exact original run's file** unless the author confirms it. The strongest claim the workspace supports is: the primary files are the surviving versions, and their non-timing values match the manuscript.
2. **Two route_v3 versions exist.** The primary pair is the current one (restored term; matches manuscript Eq. 2). The archived pre-patch pair is equally valid for every reported non-timing value. Ask the author which pair was used for the manuscript's latency sentence.
3. **No environment can be reproduced exactly** from the workspace. The collaborator should use the declared pins and expect differences in LinearSVC results (no fixed `random_state` in the original).
4. **The manuscript has not been checked against the package for the latency range** beyond the statement "0.3 to 0.4 ms p50 across two runs".

---

## 7. Files deliberately not included

- `.env` and `config_keys.txt`, in the project and in scratch copies (`audit_iso/`, `discrepancy_backups/repro*/`). These contain credentials and must never be shared or committed. The package contains no key-shaped string (checked by pattern, names and counts only).
- The scratch folders `audit_iso/` and `discrepancy_backups/`, which hold full project copies. They stay in place and are not part of this package.
- The dataset (see Section 4, item 9).

---

## 8. Hash verification

- `SHA256SUMS.txt` in the package root: 114 entries (all files except itself, including this report). Run `sha256sum -c SHA256SUMS.txt` from the package root.
- Each copy was verified against its source at the time it was made.
- The original workspace files still match the pre-resolution baseline for `logs/s1_selection.json`, `logs/route_v3.json`, `logs/route_v3_rows.jsonl`, `logs/s1_baselines_dev.md`, and the data file.
