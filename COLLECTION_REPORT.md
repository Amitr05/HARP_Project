# COLLECTION_REPORT.md — HARP Research-Paper Artifacts Recovery & Organization

- **Destination:** `C:\Users\Amit Ravi Mishra\Amit\Coding\HARP_UPDATED`
- **Source workspaces inspected (read-only):**
  - `C:\Users\Amit Ravi Mishra\Downloads\workspace-01a226a3-4cc9-76fe-bb87-0831309d02d4`
  - `C:\Users\Amit Ravi Mishra\Amit\Coding\HARP_Project`
- **Collection date:** 2026-11-29 (Asia/Calcutta)
- **Preservation guarantee:** Nothing in either source directory was modified, moved, renamed, or deleted. No experiments, figures, logs, or datasets were regenerated. No missing files were fabricated or substituted.

---

## 1. Collection Summary (Files Copied)

Total artifact files copied and SHA-256 verified: **417 files** (plus `COLLECTED_FILES_MANIFEST.md` and `COLLECTION_REPORT.md` authored in `HARP_UPDATED/`).

| Folder | Files Copied | Contents |
|---|---:|---|
| `original_logs/` | 38 | 21 primary/derived logs at root (`s1_selection.*`, `route_v3.*`, `route_v3_rows.jsonl`, `route_v3_paired.*`, `s1_baselines_dev.*`, `pilot_live_log.jsonl`, `clean_split_manifest.json`, `leak_audit.md`, `provenance_audit.*`, `distractor_audit.md`, `derived_latency_percentiles.*`, `dev_sentiment_paired_check.*`, `RESULTS_VERIFICATION.csv`) + 17 earlier/auxiliary logs in `additional_experiment_logs/` |
| `original_scripts/` | 24 | Core experimental scripts (`s1_v3.py`, `route_v3.py`, `clean_protocol.py`, `s1_baselines_dev.py`, `paired_diff.py`, `provenance_v4.py`, `verify_results.py`, etc.) + `cells.yaml` |
| `archived_versions/` | 135 | `pre_audit_v5/` (8), `pre_resolution_backups/` (34), `collaborator_alternates_and_NOT_ORIGINAL/` (7), `harp_trial_NOT_ORIGINAL/` (12), `harp_project_existing_crlf/` (2), `superseded_v2_and_pilot_figures/` (45), `paper_draft_backups/` (27) |
| `environment/` | 7 | `requirements.txt`, `requirements_ORIGINAL_six_pins__archive_pre_audit_v5.bak.txt`, `ENVIRONMENT_PROVENANCE.md`, `.env.example`, `.gitignore`, and 2 files in `CURRENT_SANDBOX_NOT_HISTORICAL/` |
| `datasets/` | 43 | `bench_v02_items.jsonl`, `bench_v02_items_provenance.jsonl`, `train_pool.jsonl`, `LICENCES.md`, `routing_test_prompts.md`, and 38 raw dataset snapshots in `raw/` |
| `supporting_modules/` | 14 | Local transitive modules (`adapters.py`, `bench.py`, `figs.py`, `figs2.py`, `harp.py`, `hybrid.py`, `learn_router.py`, `llm_adapters.py`, `metrics.py`, `real_figures.py`, `run_v02.py`, `runner.py`, `textmodel.py`, `usage_guard.py`) |
| `figure_scripts/` | 7 | `analysis_v4.py`, `analysis_v4_resolved.py`, `fig_v3.py`, `make_figures.py`, `violations_offline.py`, `real_fig05_violations.py`, `real_fig10_hybrid.py` |
| `generated_outputs/` | 82 | `figures_v3/` (7), `figures_v4_original/` (24), `figures_v4_resolved/` (4), `csv_v4/` (15), `csv_v4_resolved/` (15), `analysis/` (4), `run_logs/` (13: 3 live logs + 8 `audit_iso_runs/` + 2 `discrepancy_repro_runs/`) |
| `reports/` | 67 | Recovery, audit, discrepancy-resolution, verification, and SHA-256 baseline reports, plus `final_manuscript/` (final DOCX/PDF/MD, `TABLES/`, `reference_checks/`, `paper_build/`) |
| **Total** | **417** | **All 417 source-to-destination SHA-256 hashes match (0 mismatches)** |

---

## 2. Checksum Verification Results

- **Source-to-destination verification:** **417 / 417 OK, 0 mismatches.** Every copied file's SHA-256 digest in `HARP_UPDATED/` matches its exact source file byte-for-byte.
- **Prior workspace baselines preserved in `reports/`:**
  - `ORIGINAL_ARTIFACTS_PRE_RESOLUTION.sha256` (158 entries; documented in `FINAL_SUBMISSION/AUDIT_SHA256_VERIFICATION.txt` as 157 OK + 1 intentional edit to `original_paper_artifacts/RECOVERY_REPORT.md`).
  - `SCRIPT_HASHES_POST_PASS.sha256` (44 `.py` scripts in `s1s2bench/`).
  - `original_paper_artifacts_SHA256SUMS.txt` (61 entries) and `collaborator_SHA256SUMS.txt` (114 entries).

---

## 3. Missing Requested Files & Unrecoverable Historical Records

Consistent with `COLLABORATOR_ARTIFACTS_REPORT.md`, `RECOVERY_REPORT.md`, and `DISCREPANCY_RESOLUTION_REPORT.md`:

1. **Original Python `pip freeze`, lockfile, conda export, or Dockerfile:** **Not found** anywhere in the workspace or `HARP_Project`. Only declared pins (`requirements.txt` and `requirements.txt.bak`) and non-historical current sandbox records (`CURRENT_SANDBOX_NOT_HISTORICAL/`) exist.
2. **Verified original Python interpreter version:** **Not independently recorded.** Only an undated comment `# Tested with Python 3.13 on Linux` in `requirements.txt` / `.bak` exists.
3. **Pre-change copies of `s1_v3.py` and `analysis_v4.py`:** **Not found.** No pre-patch or Git-archived versions exist (no `.git` repository exists in either source).
4. **Historical hashes for six code files (`paired_diff.py`, `bench.py`, `adapters.py`, `llm_adapters.py`, `verify_results.py`, `fig_v3.py`):** Not covered in the pre-resolution manifest; only post-pass hashes exist (`SCRIPT_HASHES_POST_PASS.sha256`).
5. **Original 29-entry `SHA256SUMS.txt`:** Overwritten during an earlier forensic pass in `original_paper_artifacts/` and unrecoverable (see `RECOVERY_REPORT.md` §6.1 / U9).
6. **Dated original run logs / execution order:** Original logs carry no host/interpreter/timestamp headers, and all files in the downloaded workspace share the hydrate restore timestamp (`2026-11-29 15:20`). Execution order between `s1_baselines_dev.py` and `s1_v3.py` cannot be reconstructed from surviving files (U11).
7. **Source artifact for withdrawn `1.6 ms` System-1 p50 latency:** **Not found.** No surviving log or CSV produces `1.6 ms` (stored `fig09_latency.csv` gives `1.52 ms` p50, `2.74 ms` p95).

---

## 4. Duplicate & Divergent Versions Identified and Preserved Separately

### A. Divergent versions preserved separately (never overwritten)
1. **`route_v3.json` & `route_v3_rows.jsonl` (Current vs Pre-Audit-v5 Archive):**
   - Current (`original_logs/route_v3.json`, `a923d9d4...`; `route_v3_rows.jsonl`, `d057b6b7...`) vs Archived (`archived_versions/pre_audit_v5/route_v3.json`, `95b69e6c...`; `route_v3_rows.jsonl`, `a47c6a91...`).
   - All route, accuracy, policy, cost, and ID fields agree; only R1 batch-amortised S1 latency (`0.4`/`1.3 ms` vs `0.3`/`1.2 ms`) and 474 row `latency` fields differ.
2. **`route_v3.py` (Current vs `.bak`):**
   - `original_scripts/route_v3.py` (`54dc4c72...`) vs `archived_versions/pre_audit_v5/route_v3.py.bak` (`be0fc563...`). Differ only by docstring and restored Eq. 2 prompt-length term (`d += 0.10 * (len(prompt)//4 > 200)`).
3. **`requirements.txt` (Current vs Original 6-pin `.bak`):**
   - `environment/requirements.txt` (`79f6799b...`, 9 pins) vs `environment/requirements_ORIGINAL_six_pins__archive_pre_audit_v5.bak.txt` (`94b7a1ef...`, 6 original pins).
4. **`s1_selection.json` (Original vs `repro2` regeneration):**
   - `original_logs/s1_selection.json` (`a87cb766...`) vs `archived_versions/collaborator_alternates_and_NOT_ORIGINAL/s1_selection__regenerated_repro2_NOT_ORIGINAL.json` (`90ea16ed...`). Differ in unseeded NLI `SVC-tfidf-C1-bal` score (`0.4583`/`0.4579` vs `0.4566`/`0.4561`).
5. **`s1_v3.py` (Original vs `u4_seed0` sensitivity variant):**
   - `original_scripts/s1_v3.py` (`456d2049...`) vs `archived_versions/collaborator_alternates_and_NOT_ORIGINAL/s1_v3__u4_seed0_SENSITIVITY_NOT_ORIGINAL.py` (`52bfb23a...`).
6. **`route_v3` clean trial (`harp_trial`):**
   - `archived_versions/harp_trial_NOT_ORIGINAL/logs/route_v3.json` (`af144057...`) and `route_v3_rows.jsonl` (`5a89cb93...`) differ from primary in S1 latency (`p95 0.9 ms` vs `1.3 ms`).
7. **`analysis_v4.py` vs `analysis_v4_resolved.py` vs pre-label-change:**
   - Original (`figure_scripts/analysis_v4.py`, `8635aeab...`), post-resolution (`figure_scripts/analysis_v4_resolved.py`, `f90b6756...`), and pre-label-change (`archived_versions/collaborator_alternates_and_NOT_ORIGINAL/analysis_v4_resolved__before_fig09_label_change.py`, `fcbe3164...`), along with corresponding `csv_v4/` vs `csv_v4_resolved/` and `figures_v4_original/` vs `figures_v4_resolved/` vs `fig09_before_label_change/`.
   - **Note on `FINAL_SUBMISSION/FIGURES/fig10_bootstrap_uncertainty.{pdf,png}`:** In the downloaded workspace, `FINAL_SUBMISSION/FIGURES/fig10_bootstrap_uncertainty.*` (`3df4fb02...`, `f28e9183...`) still matched `figures_v4_original/` rather than `paper/figures/v4_resolved/` (`b9b1057d...`, `a2e52a29...`), even though the manuscript text points to `v4_resolved`. Both sets are preserved separately in `generated_outputs/figures_v4_original/` and `generated_outputs/figures_v4_resolved/`.
8. **`HARP_Project` vs downloaded workspace line-ending duplicates:**
   - In `C:\Users\Amit Ravi Mishra\Amit\Coding\HARP_Project`, `clean_protocol.py`, `route_v3.py`, `s1_v3.py`, `Data/bench_v02_items.jsonl`, `Data/train_pool.jsonl`, and `Logs/pilot_live_log.jsonl` are byte-identical (same SHA-256) to `s1s2bench/`.
   - `HARP_Project\Logs\clean_split_manifest.json` (`1952bad0...`, 591 B) and `HARP_Project\Logs\leak_audit.md` (`6faf4fa3...`, 850 B) have identical text to `s1s2bench/logs/`, differing only in CRLF vs LF line endings; both CRLF copies are preserved separately in `archived_versions/harp_project_existing_crlf/`.

### B. Identical copies present across multiple archived/reference bundles
Several files appear identically in both their primary location and an archived snapshot (for example `harp_trial_NOT_ORIGINAL/` shares identical copies of `clean_protocol.py`, `route_v3.py`, `s1_v3.py`, `bench_v02_items.jsonl`, `train_pool.jsonl`, `pilot_live_log.jsonl`, `s1_selection.*`; `FINAL_SUBMISSION/TABLES/` shares CSVs with `csv_v4/`; and `pre_resolution_backups/` holds historical snapshots of manuscript DOCX/PDF/MD files). Full per-hash mapping is recorded in `COLLECTED_FILES_MANIFEST.md`.

---

## 5. Unresolved Provenance & Audit Issues (Carried Forward from Source Audits)

- **No Git history & uniform restore timestamps:** Neither source contains `.git`; historical identity of single-copy scripts (`s1_v3.py`, `analysis_v4.py`, `violations_offline.py`, etc.) is supported by consistency checks rather than commit logs.
- **Unresolved audit items (see `reports/DISCREPANCY_RESOLUTION_REPORT.md` §10 & `reports/FINAL_PRE_SUBMISSION_AUDIT.md`):**
  - **U1:** Dev-only `NB word-counts` baseline (`0.679`/`0.675`) outscores selected `NB-count` (`0.6637`/`0.6586`); held-out impact unmeasured.
  - **U2:** Origin of withdrawn `1.6 ms` S1 latency value cannot be recovered.
  - **U3:** Live per-item S1 timing varies across runs (`1.52` vs `1.56 ms` p50; `2.74` vs `2.44 ms` p95).
  - **U4:** `LinearSVC` candidates lack a fixed `random_state`; one NLI candidate moved `0.4583` -> `0.4566` on regeneration (no selected model changed).
  - **U5 / U6 / U12:** Percentile convention (`route_v3.py` nearest-rank vs `np.percentile`) and bootstrap stream differences across scripts.
  - **U8 / U9 / U11 / U15:** Missing historical `pip freeze`, overwritten 29-entry `SHA256SUMS.txt`, unknown execution order, and 6 scripts without pre-pass preserved hashes.
  - **U16:** Provenance of `generated_outputs/figures_v3/fig02_threshold_sweep.png` and `fig03_s1_family_accuracy.png` is not established (neither is embedded in the manuscript body).
  - **U17:** `datasets/routing_test_prompts.md` (block B) was AI-drafted for offline checks and not part of the benchmark.

---

## 6. Intentionally Excluded Items

1. **Secrets / credentials (strictly excluded):** `s1s2bench/.env`, `s1s2bench/config_keys.txt`, and all copies of `.env` / `config_keys.txt` under `audit_iso/` and `discrepancy_backups/repro*/`.
2. **Caches & build artifacts (strictly excluded):** `HARP_Project/__pycache__/*.pyc` and any `__pycache__`, `*.pyc`, `.pytest_cache`, virtual environments, or `node_modules`.
3. **Redundant full-workspace clones:** Complete duplicate trees inside `audit_iso/` and `discrepancy_backups/repro*/` (unique log outputs from those runs were extracted into `generated_outputs/run_logs/`, and unique variant scripts/JSONs were placed in `archived_versions/`).
4. **Companion non-paper tools & uploaded reference PDFs left in place in source workspace:** `router_app/`, `router_eval/`, and `uploads/` (`s42979-026-05344-3 (1).pdf`, `Typed_Fast_and_Slow__Admissibility_Aware_Routing_between_a_System_1_Decision_Model_and_System_2_Language_Models (1).pdf`).
