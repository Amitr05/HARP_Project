# HARP Figure Production Foundation — Validation Report

**Date:** 2026-11-29  
**Repository:** `Amitr05/HARP_Project`  
**Isolated Feature Worktree:** `c:\Users\abhis\Desktop\Research Paper\HARP_Project-final-figure-production` (`final-figure-production`, head `f694547`, branched from `master` at `72ff4a1`)  
**Original Specification Path:** `c:\Users\abhis\Desktop\Research Paper\HARP_Project\reports\FIGURE_PRODUCTION_SPECIFICATION.md`  
**Specification Git Status:** Untracked (`??`) in `HARP_Project` (`master`); Tracked (`100644`, commit `f694547`) in `HARP_Project-final-figure-production` (`final-figure-production`, byte-identical LF copy; `core.autocrlf=true` stat flag with zero content diff); pre-`f694547` historical Git status: `NOT RECORDED`  
**Specification Size & SHA-256:** `82,769 B` (`5F566F57CA0F81F144948AD01BBC29193DEFCEE2F3DF3040CB431D59A1EB896D`, identical across both worktrees)  
**Validation Command:** `..\HARP_Project\.venv\Scripts\python.exe -B figure_scripts/validate_figure_data.py`  
**Phase Scope:** Phase 1 Foundation Deliverables Only (zero manuscript figures generated, zero canonical files modified)

---

## 1. Executive Summary

| Metric | Value |
| :--- | :---: |
| **Total Assertions Checked** | **88** |
| **PASS** | **84** |
| **FAIL** | **0** |
| **NOT VERIFIABLE** | **4** |
| **Canonical Allowlisted Source Files Verified** | **13 / 13** |
| **Path-Guard & Style Compatibility Checks** | **12 PASS / 2 NOT VERIFIABLE (OS symlink blocked)** |
| **Validation Exit Status** | `0` (Pass) |

All 84 executed numerical, cross-file consistency, style-mapping (`STYLE-01`–`STYLE-02`), and security path-guard checks (`GUARD-01`–`GUARD-10`) passed without error. Four items are explicitly reported as **`NOT VERIFIABLE`**:
1. `GUARD-11` (in-repo symlinks) and `GUARD-12` (repo-escaping symlink): `os.symlink` creation is blocked on this host OS (`OSError: [WinError 1314] A required privilege is not held by the client`), so runtime symlink execution is unverified on this unprivileged Windows account (defensive checks remain inspected statically in `resolve_canonical_path()`).
2. `F1-03` (`Fig. 1`): Runtime `HYBRID` contract execution (`Section 4.3`) has 0 observations in `original_logs/route_v3_rows.jsonl` (all 243 held-out items ran on admissible `label_only` views).
3. `F8-05` (`Fig. 8`): `out-of-domain errors` and `hybrid seam errors` are unmeasured (`""` in `fig11_failure_counts.csv`).

---

## 2. Canonical Source Allowlist & SHA-256 Digests

All Phase 1–4 figure scripts must read **exclusively** through `validate_figure_data.resolve_canonical_path()` against these 13 canonical source files:

| # | Relative Canonical Path | Size (Bytes) | SHA-256 Digest | Role |
| :---: | :--- | ---: | :--- | :--- |
| 1 | `original_logs/route_v3.json` | 4,285 | `0CA5B5449DB4C084FFAEFDA57F6AD0F1ADBF242A3BAA0DB72A6C0C9284A37517` | Canonical policy metrics, CIs, per-family acc, calibration |
| 2 | `original_logs/route_v3_rows.jsonl` | 366,651 | `0F1CCC1CAF98103B8547F9AD7864A77BEEDC3FC4C648CA7256537EEEB7978CCA` | 1,701 item × policy records (7 policies × 243 items) |
| 3 | `original_logs/route_v3_paired.json` | 426 | `79D14CA520DC5DC2003BA6B646E0A44E05DA0C2828DD23795DDB2C803AF55F2E` | Paired bootstrap differences vs `R0 always-S2` |
| 4 | `original_logs/s1_selection.json` | 4,800 | `812BA5F90AAB1DB1125D0442EAD135A838744FF5AC3121486A94179E754F43A6` | Canonical S1 dev selection (`NB-count` for `sentiment`) |
| 5 | `original_logs/clean_split_manifest.json` | 591 | `1952BAD0DDE0C9F1242776FA7BF0FB6FC87AF8D4515AC42470149262CF378B95` | Leak-audit split & held-out family counts |
| 6 | `generated_outputs/csv_v4_resolved/heldout_item_table.csv` | 23,233 | `BF44BE30907E40063373511F6D097639ADE7A4703F72D504C7B7ED430056FC11` | Canonical 243-item table (`s1_conf`, `s1_correct`, `d`, `src`) |
| 7 | `generated_outputs/csv_v4_resolved/fig02_accuracy_by_source.csv` | 1,072 | `F761EEF73123452699D56D4E392E10D299E134FD2A2ED2480C88B00C30FA1614` | 24-row source-dataset accuracy table (`Fig. 5`) |
| 8 | `generated_outputs/csv_v4_resolved/fig03_cost_accuracy.csv` | 496 | `96B4D6EDBC269366A159663DE77A2215AF0AFB7F31C0BA2B63C7675A41A9C39F` | 7-policy cost–accuracy Pareto table (`Fig. 6`) |
| 9 | `generated_outputs/csv_v4_resolved/fig10_bootstrap.csv` | 385 | `E625317D56FE5D200108B45151170FD75A1510F56CEDE36614260202C47A504E` | Resolved bootstrap & paired CI table (`Fig. 7`) |
| 10 | `generated_outputs/csv_v4_resolved/fig11_failure_counts.csv` | 344 | `02E28953A54F37DCEE3FFC674512B41F1123C33888555151FABCBBF2EEC5AA03` | 9-row failure count summary (`Fig. 8`) |
| 11 | `generated_outputs/csv_v4_resolved/fig12_ablation.csv` | 567 | `0AB754313BCDB5C4F0F2CF3D5E2FCDE44C70249051EB580E9E6DC68DC573BD65` | 6-row ablation study summary (`Fig. 9`) |
| 12 | `generated_outputs/analysis/violations_offline.json` | 681 | `B506CA780D57AFCF9D9147AEDC5AA10377BE53CE3BD84F815624E09DB2C64303` | Offline contract feasibility violations (729 rows) |
| 13 | `datasets/bench_v02_items_provenance.jsonl` | 941,631 | `F3A124EE6D9D731A64ADE667F3D90E509821925B8D45F14DBDD60C2E630DCB3D` | 1,135-item benchmark & provenance (`Cat A`/`D`) |

### Explicit Forbidden Source Guards

`resolve_canonical_path()` explicitly fails closed (`PermissionError` / `ValueError`) for:
- Branch `visualization-recreation` current-run logs (`Logs/*`, e.g., `LR-tfidf-C3`, `ECE=0.0373`).
- Stale pre-resolution CSVs in `generated_outputs/csv_v4/` (including `fig09_latency.csv` and `fig10_bootstrap.csv` with stale `R5 [0.0, 3.7]`).
- Unsynchronized copies in `reports/final_manuscript/TABLES/` (`fig09_latency.csv`, `fig10_bootstrap.csv`, `RESULTS_VERIFICATION.csv`).
- Legacy files under `archived_versions/`.
- Parent traversal (`..`, both leading and mid-path), POSIX/Windows absolute paths, symlinks (statically enforced; runtime symlink test `NOT VERIFIABLE` on this host due to `WinError 1314`), and any file outside the 13-file allowlist.

---

## 3. Complete Assertion Verification Matrix

### 3.1 Path Guard, Integrity & Style Compatibility Checks

| ID | Status | Description | Expected | Observed | Tolerance | Source Path |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| `GUARD-01` | **PASS** | All 13 canonical allowlisted files exist as regular non-symlink files | `13` | `13` | exact | `original_logs/route_v3.json` (+12) |
| `GUARD-02` | **PASS** | Blocks `visualization-recreation` `Logs/route_v3.json` | `True` | `Blocked (PermissionError)` | exact | `Logs/route_v3.json` |
| `GUARD-03` | **PASS** | Blocks stale pre-resolution `csv_v4/fig10_bootstrap.csv` | `True` | `Blocked (PermissionError)` | exact | `generated_outputs/csv_v4/fig10_bootstrap.csv` |
| `GUARD-04` | **PASS** | Blocks stale manuscript `TABLES/fig10_bootstrap.csv` | `True` | `Blocked (PermissionError)` | exact | `reports/final_manuscript/TABLES/fig10_bootstrap.csv` |
| `GUARD-05` | **PASS** | Blocks `archived_versions/` read attempt | `True` | `Blocked (PermissionError)` | exact | `archived_versions/old/route_v3.json` |
| `GUARD-06` | **PASS** | Blocks parent traversal `../original_logs/route_v3.json` | `True` | `Blocked (PermissionError)` | exact | `../original_logs/route_v3.json` |
| `GUARD-07` | **PASS** | Blocks non-allowlisted arbitrary file | `True` | `Blocked (PermissionError)` | exact | `figure_scripts/make_figures.py` |
| `GUARD-08` | **PASS** | Blocks POSIX absolute paths (`/etc/passwd`, `/original_logs/route_v3.json`) | Both `Blocked (PermissionError)` | Both `Blocked (PermissionError)` | exact | `/etc/passwd, /original_logs/route_v3.json` |
| `GUARD-09` | **PASS** | Blocks Windows absolute paths (`C:\Windows\...` and real canonical path) | Both `Blocked (PermissionError)` | Both `Blocked (PermissionError)` | exact | `C:\Windows\..., <repo>\original_logs\route_v3.json` |
| `GUARD-10` | **PASS** | Blocks mid-path traversal (`original_logs/../...`, `/` and `\`) | All 3 `Blocked (PermissionError)` | All 3 `Blocked (PermissionError)` | exact | `original_logs/../Logs/route_v3.json` (+2) |
| `GUARD-11` | **NOT VERIFIABLE** | Blocks symlinks inside temporary repository fixture (file & dir links) | `Blocked (PermissionError)` | OS `WinError 1314` prevented `os.symlink` creation | N/A | `temp fixture (unprivileged OS symlink blocked)` |
| `GUARD-12` | **NOT VERIFIABLE** | Blocks symlink escaping repository root in temporary fixture | `Blocked (PermissionError)` | OS `WinError 1314` prevented `os.symlink` creation | N/A | `temp fixture (unprivileged OS symlink blocked)` |
| `STYLE-01` | **PASS** | `POLICY_NAME_MAP` keys match canonical `route_v3.json` keys 1-to-1 (`R0, R1, R5, H1, H3, H3d, ORC`) | `(True, 7 canonical keys)` | `(True, 7 canonical keys)` | exact | `fig_style_and_io.py + original_logs/route_v3.json` |
| `STYLE-02` | **PASS** | Every mapped short policy code resolves in `POLICY_SPECS` | `(True, 7 short codes)` | `(True, 7 short codes)` | exact | `figure_scripts/fig_style_and_io.py` |

### 3.2 Figure 1 — HARP Routing Architecture

| ID | Status | Description | Expected | Observed | Tolerance | Source Path |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| `F1-01` | **PASS** | Eq. 7 (`0.18*hops + 0.20*(ambig=="high") + 0.15*(know=="external") + 0.10*(tokens>200)`) reproduces `d` on all 243 held-out items | `0` mismatches | `0` mismatches | exact | `heldout_item_table.csv` + `bench_v02_items_provenance.jsonl` |
| `F1-02` | **PASS** | Thresholds `tau_d=0.45`, `tau_c=0.65` reproduce `H1` routes on all 243 items | `0` mismatches | `0` mismatches | exact | `route_v3_rows.jsonl` + `heldout_item_table.csv` |
| `F1-03` | **NOT VERIFIABLE** | Runtime execution trace of `HYBRID` branch (`A=0, D=1`) in original logs | Empirical `HYBRID` execution trace | 0 `HYBRID` routes in `route_v3_rows.jsonl` (all 243 items evaluated on admissible `label_only` view) | N/A | `original_logs/route_v3_rows.jsonl` |

### 3.3 Figure 2 — System-1 Reliability & Calibration Diagram

| ID | Status | Description | Expected | Observed | Tolerance | Source Path |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| `F2-01` | **PASS** | Canonical sentiment S1 model is `NB-count` (not `LR-tfidf-C3`) | `'NB-count'` | `'NB-count'` | exact | `original_logs/route_v3.json` |
| `F2-02` | **PASS** | `heldout_item_table.csv` row count | `243` | `243` | exact | `csv_v4_resolved/heldout_item_table.csv` |
| `F2-03` | **PASS** | All 243 `s1_conf` finite in `[0, 1]` and `s1_correct` in `{0, 1}` | `(True, True)` | `(True, True)` | exact | `csv_v4_resolved/heldout_item_table.csv` |
| `F2-04` | **PASS** | `sum(s1_correct) == 110` (`acc = 0.4527`) | `110` | `110` | exact | `csv_v4_resolved/heldout_item_table.csv` |
| `F2-05` | **PASS** | All 243 `(id, s1_correct)` match `R1 always-S1` in JSONL | `0` mismatches | `0` mismatches | exact | `heldout_item_table.csv` + `route_v3_rows.jsonl` |
| `F2-06` | **PASS** | Recomputed 10-bin ECE from `heldout_item_table.csv` | `0.0484` | `0.0484366` | `1.0e-04` | `heldout_item_table.csv` |
| `F2-07` | **PASS** | `route_v3.json["_calibration"]["ece_10bin"]` | `0.0484` | `0.0484` | `1.0e-04` | `original_logs/route_v3.json` |
| `F2-08` | **PASS** | Recomputed Brier score from `heldout_item_table.csv` | `0.1907` | `0.190681` | `1.0e-04` | `heldout_item_table.csv` |
| `F2-09` | **PASS** | `route_v3.json["_calibration"]["brier"]` | `0.1907` | `0.1907` | `1.0e-04` | `original_logs/route_v3.json` |
| `F2-10` | **PASS** | Only bin 2 (`[0.2, 0.3)`) is empty (`n=0`) | `[2]` | `[2]` | exact | `csv_v4_resolved/heldout_item_table.csv` |
| `F2-11` | **PASS** | All 9 non-empty bin triples `(mean_conf, emp_acc, n)` match spec & JSON | `[[0.02,0.0,35], ..., [0.973,0.923,13]]` | Identical across recomputation, spec & JSON | exact | `heldout_item_table.csv` + `route_v3.json` |

### 3.4 Figure 3 — Routed Accuracy vs. S2 Share & Paired Tests

| ID | Status | Description | Expected | Observed | Tolerance | Source Path |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| `F3-01` | **PASS** | `route_v3_rows.jsonl` record count (`7 × 243`) | `1701` | `1701` | exact | `original_logs/route_v3_rows.jsonl` |
| `F3-02a..d` | **PASS** | `R0 always-S2`: `s2=1.0`, `acc=0.8436`, CI `[0.7984, 0.8889]` + JSONL boot | `(1.0, 0.8436, 0.7984, 0.8889)` | `(1.0, 0.8436, 0.7984, 0.8889)` | `1.0e-04` | `route_v3.json` + `route_v3_rows.jsonl` |
| `F3-03a..d` | **PASS** | `R1 always-S1`: `s2=0.0`, `acc=0.4527`, CI `[0.3909, 0.5144]` + JSONL boot | `(0.0, 0.4527, 0.3909, 0.5144)` | `(0.0, 0.4527, 0.3909, 0.5144)` | `1.0e-04` | `route_v3.json` + `route_v3_rows.jsonl` |
| `F3-04a..d` | **PASS** | `R5 global`: `s2=0.93`, `acc=0.8601`, CI `[0.8148, 0.9012]` + JSONL boot | `(0.93, 0.8601, 0.8148, 0.9012)` | `(0.93, 0.8601, 0.8148, 0.9012)` | `1.0e-04` | `route_v3.json` + `route_v3_rows.jsonl` |
| `F3-05a..d` | **PASS** | `H1 legacy`: `s2=0.8066`, `acc=0.8395`, CI `[0.7901, 0.8889]` + JSONL boot | `(0.8066, 0.8395, 0.7901, 0.8889)` | `(0.8066, 0.8395, 0.7901, 0.8889)` | `1.0e-04` | `route_v3.json` + `route_v3_rows.jsonl` |
| `F3-06a..d` | **PASS** | `H3 HARP-v3`: `s2=0.8807`, `acc=0.8477`, CI `[0.8025, 0.8930]` + JSONL boot | `(0.8807, 0.8477, 0.8025, 0.893)` | `(0.8807, 0.8477, 0.8025, 0.893)` | `1.0e-04` | `route_v3.json` + `route_v3_rows.jsonl` |
| `F3-07a..d` | **PASS** | `H3d + diff`: `s2=0.8848`, `acc=0.8519`, CI `[0.8066, 0.8971]` + JSONL boot | `(0.8848, 0.8519, 0.8066, 0.8971)` | `(0.8848, 0.8519, 0.8066, 0.8971)` | `1.0e-04` | `route_v3.json` + `route_v3_rows.jsonl` |
| `F3-08a..d` | **PASS** | `ORC oracle`: `s2=0.5473`, `acc=0.9424`, CI `[0.9136, 0.9712]` + JSONL boot | `(0.5473, 0.9424, 0.9136, 0.9712)` | `(0.5473, 0.9424, 0.9136, 0.9712)` | `1.0e-04` | `route_v3.json` + `route_v3_rows.jsonl` |
| `F3-10a..b` | **PASS** | Paired `R1 - R0`: `-39.09 pp [-47.33, -30.86]`, disc `24/119`, `p=0.000` | Identical | Identical | exact | `route_v3_paired.json` + `route_v3_rows.jsonl` |
| `F3-11a..b` | **PASS** | Paired `R5 - R0`: `+1.65 pp [-0.41, +3.70]`, disc `5/1`, `p=0.219` | Identical | Identical | exact | `route_v3_paired.json` + `route_v3_rows.jsonl` |
| `F3-12a..b` | **PASS** | Paired `H3 - R0`: `+0.41 pp [-2.47, +3.29]`, disc `7/6`, `p=1.000` | Identical | Identical | exact | `route_v3_paired.json` + `route_v3_rows.jsonl` |
| `F3-13a..b` | **PASS** | Paired `H3d - R0`: `+0.82 pp [-2.06, +3.70]`, disc `7/5`, `p=0.774` | Identical | Identical | exact | `route_v3_paired.json` + `route_v3_rows.jsonl` |
| `F3-14a..b` | **PASS** | Paired `H1 - R0`: `-0.41 pp [-4.12, +3.29]`, disc `9/10`, `p=1.000` | Identical | Identical | exact | `route_v3_paired.json` + `route_v3_rows.jsonl` |

*(Note: each `F3-02..08` expands into 4 distinct sub-assertions `a..d` = 28 assertions, and each `F3-10..14` expands into 2 sub-assertions `a..b` = 10 assertions; plus `F3-01` = 39 assertions total for Fig. 3.)*

### 3.5 Figure 4 — Per-Family Policy Accuracy

| ID | Status | Description | Expected | Observed | Tolerance | Source Path |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| `F4-01` | **PASS** | Family counts match `intent=31, sentiment=32, nli=41, multihop=63, factoid=40, math=36` (`N=243`) | Exact dict + `243` | Exact match in both files | exact | `s1_selection.json` + `clean_split_manifest.json` |
| `F4-02` | **PASS** | All 42 (`7 policies × 6 families`) accuracies recomputed from `route_v3_rows.jsonl` match spec | `0` mismatches | `0` mismatches | exact (`1e-4` cell tol) | `original_logs/route_v3_rows.jsonl` |
| `F4-03` | **PASS** | All 42 `per_family_accuracy` entries in `route_v3.json` match spec 3-d.p. values | `0` mismatches | `0` mismatches | exact | `original_logs/route_v3.json` |

### 3.6 Figure 5 — Held-Out Accuracy by Source Dataset & Provenance

| ID | Status | Description | Expected | Observed | Tolerance | Source Path |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| `F5-01` | **PASS** | `fig02_accuracy_by_source.csv` row count (`3 systems × 8 datasets`) | `24` | `24` | exact | `csv_v4_resolved/fig02_accuracy_by_source.csv` |
| `F5-02` | **PASS** | All 8 sources × 3 systems match exact item fractions & CSV (`1e-4` tol) | `0` mismatches | `0` mismatches | exact (`1e-4` acc tol) | `fig02_accuracy_by_source.csv` + `heldout_item_table.csv` + `route_v3_rows.jsonl` |
| `F5-03` | **PASS** | Provenance Cat A/D counts: all `1,135 (A=755, D=380)`, held-out `243 (A=167, D=76)` | `(1135, 755, 380, 243, 167, 76, 0)` | `(1135, 755, 380, 243, 167, 76, 0)` | exact | `bench_v02_items_provenance.jsonl` + `heldout_item_table.csv` |

### 3.7 Figure 6 — Cost vs. Accuracy & Pareto Frontier

| ID | Status | Description | Expected | Observed | Tolerance | Source Path |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| `F6-01` | **PASS** | `fig03_cost_accuracy.csv` row count | `7` | `7` | exact | `csv_v4_resolved/fig03_cost_accuracy.csv` |
| `F6-02` | **PASS** | All 7 policy costs, accuracies, and `s2_share` match CSV, JSON, and spec | `0` mismatches | `0` mismatches | exact | `fig03_cost_accuracy.csv` + `route_v3.json` |
| `F6-03` | **PASS** | Deployable Pareto frontier (`R0` dominated; `ORC` excluded) | `['R1', 'H1', 'H3', 'H3d', 'R5']` | `['R1', 'H1', 'H3', 'H3d', 'R5']` | exact | `csv_v4_resolved/fig03_cost_accuracy.csv` |

### 3.8 Figure 7 — Bootstrap Uncertainty & Paired Differences (Resolved Only)

| ID | Status | Description | Expected | Observed | Tolerance | Source Path |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| `F7-01` | **PASS** | `csv_v4_resolved/fig10_bootstrap.csv` all 6 rows match resolved Tables 5 & 6 | All 6 tuples exact | Identical | exact | `csv_v4_resolved/fig10_bootstrap.csv` |
| `F7-02` | **PASS** | Anti-stale guard: resolved `R5 - R0` lower CI bound == `-0.41` (not stale `0.0`) | `-0.41` | `-0.41` | `1.0e-04` | `csv_v4_resolved/fig10_bootstrap.csv` |
| `F7-03` | **PASS** | All 6 rows reproduced identically from `route_v3_rows.jsonl` (`2,000` / `5,000` resamples, `seed=0`) | All 6 tuples exact | Identical | exact | `original_logs/route_v3_rows.jsonl` |

### 3.9 Figure 8 — Failure Counts & Unmeasured Error Categories

| ID | Status | Description | Expected | Observed | Tolerance | Source Path |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| `F8-01` | **PASS** | `fig11_failure_counts.csv` all 9 rows match spec (`[133, 38, 12, 5, 87, 31, 56, '', '']`) | 9 exact category/count pairs | Identical | exact | `csv_v4_resolved/fig11_failure_counts.csv` |
| `F8-02` | **PASS** | Direct recomputation of 7 measured failure counts from items + `H3d` routes | `[133, 38, 12, 5, 87, 31, 56]` | `[133, 38, 12, 5, 87, 31, 56]` | exact | `heldout_item_table.csv` + `route_v3_rows.jsonl` |
| `F8-03` | **PASS** | `H3d` error conservation: `missed (5) + S2-wrong-on-routed (31) == 36 == 243 - 207` | `(36, 207)` | `(36, 207)` | exact | `original_logs/route_v3_rows.jsonl` |
| `F8-04` | **PASS** | `violations_offline.json`: `rows=729`, `R0=0`, `R1=486`, `R5=94`, `HARP=0` | `(729, 0, 486, 94, 0)` | `(729, 0, 486, 94, 0)` | exact | `generated_outputs/analysis/violations_offline.json` |
| `F8-05` | **NOT VERIFIABLE** | Unmeasured categories (`out-of-domain errors`, `hybrid seam errors`) | Empty/not measured | 0 observations in canonical logs (`""` in CSV) | N/A | `csv_v4_resolved/fig11_failure_counts.csv` |

### 3.10 Figure 9 — HARP Component Ablation

| ID | Status | Description | Expected | Observed | Tolerance | Source Path |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| `F9-01` | **PASS** | `fig12_ablation.csv` row count | `6` | `6` | exact | `csv_v4_resolved/fig12_ablation.csv` |
| `F9-02` | **PASS** | All 6 ablation variants match spec accuracy, S2 share, and violation rate | `0` mismatches | `0` mismatches | exact | `csv_v4_resolved/fig12_ablation.csv` |
| `F9-03` | **PASS** | Counterfactual difficulty-only (`d <= 0.45`) recomputed on held-out items | `(0.4897, 0.1934)` | `(0.4897, 0.1934)` | exact | `csv_v4_resolved/heldout_item_table.csv` |
| `F9-04` | **PASS** | Counterfactual no-admissibility violation rate (`56 / 729`) | `0.0768176` | `0.0768176` | `1.0e-04` | `original_logs/route_v3_rows.jsonl` |

---

## 4. Phase 1 Foundation Deliverables

1. **`figure_scripts/fig_style_and_io.py`**: Shared colorblind-safe Okabe-Ito-derived palette, `POLICY_SPECS` (matching policy markers/colors across Figs. 3–7 & 9), exact canonical `POLICY_NAME_MAP` (`R0, R1, R5, H1, H3, H3d, ORC`), recommended canvas/font constants, `configure_rcparams()` (`DejaVu Sans`, `pdf.fonttype = 42`, `ps.fonttype = 42`, `dpi = 300`), `setup_axes()`, and dual `.png` + `.pdf` `save_figure()` export helper.
2. **`figure_scripts/validate_figure_data.py`**: Strict allowlist/blocklist path validator (`resolve_canonical_path()`), canonical loaders (`load_canonical_json`, `load_canonical_jsonl`, `load_canonical_csv`), SHA-256 baseline checker, style-mapping checks (`STYLE-01`–`STYLE-02`), and the 88-assertion end-to-end validation suite covering Figures 1–9.
3. **`reports/FIGURE_FOUNDATION_VALIDATION.md`**: This validation report.
