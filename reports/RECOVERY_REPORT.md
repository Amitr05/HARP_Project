# RECOVERY_REPORT.md: original HARP experimental artifacts

Date of recovery: 28 November 2026 (workspace clock). Scope: `/home/user` and the snapshot `/tmp/arena-workspace/hydrate.zip`.

No experiment was rerun. No result file was edited, regenerated or adjusted. Every copy in this folder is byte-identical to its source (checked with SHA-256; see `SHA256SUMS.txt`).

## 0. What exists and what does not

- **No Git repository.** There is no `.git` directory anywhere in `/home/user`. The snapshot `hydrate.zip` (395 entries) contains no `.git` entries. There are therefore no commit hashes, branches, tags, reflogs or deleted-file history. Git-based provenance is not available.
- **The snapshot is not an earlier version.** `/tmp/arena-workspace/baseline.json` lists the hash and size of 395 files. All 395 match the current workspace exactly, so the snapshot records the present state. It cannot recover older versions.
- **Timestamps are not provenance.** Every file in the workspace has the same modification time (28 Nov 2026, 09:57:39). This reflects a restore, not when each file was written.
- **The only earlier versions are in `s1s2bench/logs/archive_pre_audit_v5/`.** That folder was created during the audit-v5 patch. It holds the pre-patch `route_v3.py`, `route_v3.json`, `route_v3_rows.jsonl`, `route_v3_paired.*`, `route_v3_summary.md`, and the `requirements.txt.bak` backup.
- **No `pip freeze`, lockfile, conda environment file or Dockerfile exists.**
- `s1s2bench/.env` and `s1s2bench/config_keys.txt` contain credentials. They were deliberately not copied.

## 1. Requested files

| # | Requested item | Status | Original location | Copy in this folder | Git commit | Verified as the paper's version? | Discrepancies |
|---|---|---|---|---|---|---|---|
| 1 | `logs/s1_selection.json` | **Recovered (only copy)** | `/home/user/s1s2bench/logs/` | `current/s1s2bench/logs/s1_selection.json` (+ `s1_selection.md`) | None | **Partly.** Its selections (intent SVC-tfidf-C1-bal; sentiment NB-count; nli, multihop LR-tfidf-C3-bal; factoid LR-tfidf-C30; math LR-tfidf-C3) match the `_s1_selection` block inside `route_v3.json`. No earlier copy exists, so it cannot be shown that it was not regenerated later. | None. There is no pre-patch copy. |
| 2 | `logs/route_v3.json` | **Recovered (current and pre-patch)** | `/home/user/s1s2bench/logs/`; pre-patch in `logs/archive_pre_audit_v5/` | `current/…/logs/route_v3.json`; `archived/…/route_v3.json` | None | **Yes, for the accuracy and S2-share figures.** Every accuracy, S2-share and count value is identical in both versions, and the manuscript numbers were checked against the current file (`RESULTS_VERIFICATION.csv`, 56 rows, none unresolved). | Only two fields differ: R1 always-S1 latency p50 0.3 ms (archived) vs 0.4 ms (current), and p95 1.2 vs 1.3 ms. The current file comes from a later run (`route_v3_rerun.log`). Latency figures therefore depend on which run is cited. |
| 3 | `logs/route_v3_rows.jsonl` | **Recovered (current and pre-patch)** | as above | `current/…/logs/route_v3_rows.jsonl`; `archived/…/route_v3_rows.jsonl` | None | **Yes, for routes and correctness.** Route, correctness and policy fields are identical in all 1,701 rows of the two versions. | 474 rows differ, all in the `latency` field only. |
| 4 | `logs/s1_baselines_dev.md` | **Recovered (only copy)** | `/home/user/s1s2bench/logs/` | `current/…/logs/s1_baselines_dev.md` (+ `.json`) | None | **Spot-checked.** Dev values in `route_v3_rerun.log` (intent 0.912, sentiment 0.664, NLI 0.475, multi-hop 0.561) agree with the file. | None known. No earlier copy. |
| 5 | Original `s1_v3.py` | **Recovered, but historical identity unverified** | `/home/user/s1s2bench/s1_v3.py` | `current/…/s1_v3.py` | None | **No.** The file is identical to the copies in the snapshot and in `harp_trial/`. No pre-change copy exists, so it cannot be shown that this is the exact code that produced `s1_selection.json`. | None found. |
| 6 | Original `route_v3.py` | **Recovered (current and pre-patch)** | `/home/user/s1s2bench/`; pre-patch `logs/archive_pre_audit_v5/route_v3.py.bak` | `current/…/route_v3.py`; `archived/…/route_v3.py.bak` | None | **Probably the current file.** The paper's difficulty formula (Eq. 2) includes the prompt-length term, and the current file has it. The pre-patch backup does not. The workspace records a rerun after the patch (`route_v3_rerun.log`). Because the accuracy results are identical, the patch did not change the routing outcomes (0 of 243 held-out items exceed the 200-token threshold). | The current file differs from the backup in two places: the docstring, and the added line `d += 0.10 * (len(prompt) // 4 > 200)`. |
| 7 | Python environment, `pip freeze` | **NOT RECOVERED** | None | `current/s1s2bench/requirements.txt`, `archived/…/requirements.txt.bak` (pins only) | None | **No.** The only record is `requirements.txt`, which pins versions "tested with Python 3.13". It is not a freeze of the environment that ran the experiments. | The archived `requirements.txt.bak` lacks the three audit-v5 additions (reportlab 5.1.0, pypdf 6.21.4, pillow 13.0.0). The current sandbox has Python 3.13.18, numpy 2.3.5, scikit-learn 1.6.1, scipy 1.17.1, matplotlib 3.11.2, python-docx 1.1.2 and pillow 13.0.0. reportlab and pypdf were not installed at the time of the check, and pandas could not be read. These are current versions, not historical ones. |
| 8 | All v4 plotting scripts | **Partly recovered: only one v4 plotting script exists** | `/home/user/s1s2bench/analysis_v4.py` | `current/…/analysis_v4.py` | None | **Unverified as historical.** It writes `../paper/figures/v4/*.png|pdf` and `logs/v4_csv/*.csv`. Those outputs exist in the workspace but were not copied. | No earlier version. Other figure scripts (`fig_v3.py`, `real_figures.py`, `real_fig05_violations.py`, `real_fig10_hybrid.py`, `figs.py`, `figs2.py`, `paper/make_figures.py`) are not v4 and were not copied. |
| 9 | `violations_offline.py` | **Recovered (only copy)** | `/home/user/s1s2bench/` | `current/…/violations_offline.py` (+ `logs/violations_offline.json`, `logs/violations_offline_summary.md`) | None | **Output consistent with the manuscript.** Always-S1 violates on 0.667 of 729 rows (486); HARP violates on 0 rows; R5 violates on 0.129 (94). | No earlier copy. |

## 2. Additional inputs copied (needed to regenerate the results)

| Item | Location | Copy | Note |
|---|---|---|---|
| `logs/pilot_live_log.jsonl` (243 saved System-2 answers, the input read by `route_v3.py`) | `s1s2bench/logs/` | `current/…/logs/pilot_live_log.jsonl` | Byte-identical. Scanned for key-like strings: none found. Contains model outputs. |
| `data/bench_v02_items.jsonl` (1,135 items) | `s1s2bench/data/` | `current/…/data/bench_v02_items.jsonl` | Byte-identical. Check `data/LICENCES.md` before redistributing. |
| `logs/clean_split_manifest.json`, `logs/leak_audit.md` | `s1s2bench/logs/` | `current/…/logs/` | Outputs of `clean_protocol.py`. |
| `logs/route_v3_rerun.log` | `s1s2bench/logs/` | `current/…/logs/` | Log of the rerun after the patch. |

## 3. Discrepancies between the recovered and current repository

- Latency fields differ between the archived and current `route_v3.json` and `route_v3_rows.jsonl` (see rows 2 and 3). Accuracy, routing and correctness do not differ.
- `route_v3.py`: the pre-patch backup differs from the current file by the prompt-length term (row 6).
- `requirements.txt`: the archived version lacks the three audit-v5 additions (row 7).
- The current `harp_trial/` copies of `route_v3.py` and `s1_v3.py` are identical to the repository copies.

## 4. Limitations

1. No Git history, so commit hashes cannot be given for any file.
2. Only one earlier version exists (the pre-patch set). Nothing predates the audit-v5 patch.
3. `s1_v3.py`, `s1_selection.json`, `s1_baselines_dev.md`, `violations_offline.py` and `analysis_v4.py` have a single copy each. Their use in the final paper is supported by consistency checks, not by an independent record.
4. No historical Python environment exists. A `pip freeze` cannot be recovered, and none has been reconstructed.
5. Running `s1_v3.py` or `route_v3.py` again would confirm that the current code reproduces the results. That was not done, because it would be a rerun, which was outside the instructions for this recovery.
6. The workspace files carry no independent provenance metadata, so their origin is established only by content comparison.

## 5. Folder layout

```
original_paper_artifacts/
├── RECOVERY_REPORT.md
├── SHA256SUMS.txt
├── current/s1s2bench/
│   ├── s1_v3.py, route_v3.py, violations_offline.py, analysis_v4.py, s1_baselines_dev.py, requirements.txt
│   ├── data/bench_v02_items.jsonl
│   └── logs/  s1_selection.{json,md}, route_v3.json, route_v3_rows.jsonl, route_v3_summary.md,
│              route_v3_paired.{json,md}, route_v3_rerun.log, s1_baselines_dev.{json,md},
│              violations_offline.{json,md-summary}, pilot_live_log.jsonl, clean_split_manifest.json, leak_audit.md
└── archived/s1s2bench/logs/   (pre-patch, audit v5)
    route_v3.py.bak, route_v3.json, route_v3_rows.jsonl, route_v3_paired.{json,md}, route_v3_summary.md, requirements.txt.bak
```

## 6. Forensic verification pass (read-only)

Scope: provenance of the published HARP results. No experiment was rerun, no selection, metric, result or figure was changed, and no original file was modified. Labels: **measured** = recomputed here from the stored rows; **reported** = as stated in the manuscript; **discrepancy** = a genuine inconsistency that is reported, not corrected.

### 6.1 Incident: `SHA256SUMS.txt` was overwritten (corrective note)

- During the pass, `SHA256SUMS.txt` was regenerated over the folder. The previous version listed 29 files and was the only record of the earlier verification. It has been **overwritten and cannot be restored**: no pre-change copy exists in `hydrate.zip` (which predates this folder) or in `changes.zip` (which holds only the post-change file). The 29-entry list cannot be reconstructed with certainty.
- The current `SHA256SUMS.txt` lists all 52 files in this folder. It supersedes the earlier manifest. Section 0 and the earlier per-row checks still stand, because they were made against the source files, not against this manifest.
- Integrity check after the incident: all 44 copies that have a source at the same relative path under `/home/user/s1s2bench/` were compared with `cmp`; **44 of 44 are byte-identical**. The remaining file, `logs/fig09_latency.csv`, has no source at that path. It is identical (same SHA-256) to `logs/v4_csv/fig09_latency.csv`.
- Files re-copied into this folder during the pass: `clean_protocol.py`, `provenance_v4.py`, `data/train_pool.jsonl`, `data/bench_v02_items_provenance.jsonl`, `logs/provenance_audit.{json,md}`, `logs/v4_csv/*.csv`. All are byte-identical to their sources.

### 6.2 Sentiment model identity (measured from code and log)

- `logs/s1_selection.json` selects **NB-count** for sentiment. This is `MultinomialNB(alpha=0.5)` on unigram counts plus char_wb 3–5 counts (candidate definitions in `s1_v3.py`). It is **not** logistic regression. Accuracy 0.6637, macro-F1 0.6586, n = 336.
- Selection rule (`select_family`): highest out-of-fold macro-F1, accuracy as tie-break, over six candidates.
- **Discrepancy:** `logs/s1_baselines_dev.md` lists an "NB word-counts" variant with accuracy 0.679 and macro-F1 0.675. This scores higher than the selected NB-count model, but it is not in the candidate grid of `s1_v3.py`. The manuscript's baseline sentence (lines 225 and 244 of `paper_src.md`) omits this variant. The discrepancy is reported here and has not been fixed. A decision is needed on whether the variant belongs in the candidate set (which would change the selection) or is a baseline only.

### 6.3 Selection reproducibility (measured)

- `s1_selection.json` and `s1_selection.md` are **rewritten on every `run_selection()` call**. `route_v3.py` and `analysis_v4.py` both call it, so the file is an output of the run, not a fixed input.
- Regenerating the selection in `/home/user/harp_trial/` gives a file that is **byte-identical** to the original (SHA-256 `a87cb766…` for the JSON; `6c0a68c1…` for the Markdown).
- Dev counts (`clean_protocol.build()` returns training-split rows and pool rows as separate lists): intent 1,705; sentiment 336; NLI 587; multi-hop 187; factoid 160; math 144; **total 3,119**. No row is counted twice.
- Trial reproduction (earlier): 111 numeric fields match; 2 latency fields differ.

### 6.4 Latency: which source feeds which number (measured and reported)

Recomputed from `logs/route_v3_rows.jsonl` (current) and `logs/archive_pre_audit_v5/route_v3_rows.jsonl` (archived). Values in ms.

| Series | Source in manuscript | p50 | p95 | Method |
|---|---|---|---|---|
| H3d routed, all 243 (current and archived, identical) | Table 5 (`route_v3.json`) | 4,789.0 | 13,202.0 | nearest-index: `sorted[int(0.95·(n−1))]` |
| H3d routed, all 243 | fig09 CSV | 4,789.0 | 14,171.3 | `np.percentile` (linear interpolation) |
| R0 always-S2, 243 | Table 5 | 4,933.3 | 14,695.2 | nearest-index |
| R0 always-S2, 243 | fig09 CSV (as "System 2") | 4,933.3 | 14,700.0 | `np.percentile` |
| R1 always-S1, current | `route_v3.json` current | 0.4 | 1.3 | nearest-index (`np.percentile` gives the same) |
| R1 always-S1, archived | `route_v3.json` archived | 0.3 | 1.2 | nearest-index |
| S1 (local), fig09 live timing | fig09 CSV; manuscript text says "1.6 ms p50" | 1.52 | 2.74 | per-item live timing in `analysis_v4.py` |

Findings:

1. **Table 5 and fig09 use different percentile methods.** For the same series, nearest-index and interpolated p95 differ by about 1 s (13,202 vs 14,171 for H3d). Neither is wrong, but the paper must state the method, and the two figures cannot both be cited as the same p95. Table 5 has not been changed.
2. **The manuscript's S1 timing sentence does not match the CSV.** The text says the separate timing run gives "1.6 ms p50". The CSV gives 1.52 ms. Rounded to one decimal, 1.52 is 1.5, not 1.6. This is a discrepancy to report, not to fix.
3. **Two S1 latency sources exist.** `route_v3` times the S1 path in batch (about 0.2–0.4 ms per item). `analysis_v4` times each item individually (about 1.5 ms). The Table 5 note cites the batch values, and the separate timing run cites the per-item values. Both should be labelled as such.
4. **Which `route_v3.json` version does the manuscript cite?** Every manuscript latency row I checked (R0, R5, H1, H3d) is identical in the current and archived files. The Table 5 note's range "0.3 to 0.4 ms p50 across two runs" matches the R1 values of the archived (0.3) and current (0.4) files. So the manuscript is consistent with both versions and does not identify one. The R1 latency difference is the only difference between the versions.
5. S2 latency is wall-clock time from the pilot. It includes queueing and retries (whether retries are included was not logged; this is already stated in the Table 5 note).

### 6.5 Analysis code: inputs per figure (read-only)

- `analysis_v4.py` reads `data/bench_v02_items_provenance.jsonl` (present, 940,496 bytes, now copied), `logs/pilot_live_log.jsonl`, `logs/route_v3_rows.jsonl`, `logs/violations_offline.json` and `logs/route_v3.json` (fig03). It calls `S.run_selection()` and `RV.build_eval(frozen)` in-process, and times System 1 live for fig09.
- The fig09 CSV therefore depends on a live timing run. It is not reproducible bit for bit, and its S1 numbers should be labelled "measured on the sandbox, live".
- Earlier fig09 recomputation failed (`IndexError`). The cause was that the code used short policy keys. The stored policy names are full strings, for example `H3d HARP-v3 + difficulty gate (nested)` and `R1 always-S1`. With the correct keys, the recomputation succeeds (values in 6.4).

### 6.6 Environment (measured)

- No `pip freeze`, lockfile or environment file exists (confirmed again).
- **`reportlab` and `pypdf` are not installed** in the current sandbox. `requirements.txt` pins `reportlab==5.1.0` and `pypdf==6.21.4`. Install these exact versions before any PDF rebuild. This was not done in this pass, because no PDF was rebuilt.

### 6.7 HARP code dependencies (read from import statements; measured)

| File | Local modules imported | External |
|---|---|---|
| `harp.py` | `bench` | none |
| `route_v3.py` | `clean_protocol`, `s1_v3` | numpy, sklearn |
| `s1_v3.py` | `clean_protocol` | numpy, sklearn |
| `clean_protocol.py` | none | stdlib only (read this pass) |
| `bench.py` | none | stdlib only (read this pass) |
| `adapters.py` | `bench` | none |
| `textmodel.py` | `adapters`, `bench` | none |
| `llm_adapters.py` | `adapters`, `bench`, `usage_guard` | stdlib; reads `config_keys.txt` and `.env` through `load_env()` |
| `usage_guard.py` | none | stdlib only |
| `analysis_v4.py` | `clean_protocol`, `route_v3`, `s1_v3` | numpy, matplotlib |
| `violations_offline.py` | `adapters`, `bench`, `clean_protocol`, `llm_adapters`, **`real_figures`**, **`run_v02`**, `s1_v3` | numpy |

Consequences:

- Routing and selection can be reproduced from `route_v3.py`, `s1_v3.py`, `clean_protocol.py` and the data and logs. No API call is needed.
- The nine-file GitHub list is complete for `harp.py`, `route_v3.py`, `s1_v3.py`, `clean_protocol.py`, `bench.py`, `adapters.py`, `textmodel.py`, `llm_adapters.py` and `usage_guard.py`. The local imports of those files resolve within the list.
- **Correction (discrepancy-resolution pass).** `violations_offline.py` imports `run_v02.py` and `real_figures.py`. My earlier statement that these files were missing was wrong. Both exist in `/home/user/s1s2bench/`. They were absent only from the recovery folder and from the nine-file list. Copies are now in `current/s1s2bench/`. All imported names resolve, and the script reproduces its stored outputs byte for byte. See `DISCREPANCY_RESOLUTION_REPORT.md`, section 5.
- `config_keys.txt` and `.env` must not be committed. No `.gitignore` exists yet. Create one before the first push.

### 6.8 Summary of discrepancies to resolve (none changed)

1. Sentiment baseline: "NB word-counts" (0.679 / 0.675) scores higher than the selected NB-count, but is not in the candidate grid. The manuscript omits it. (6.2)
2. S1 timing: the text says 1.6 ms p50; the CSV says 1.52 ms. (6.4-2)
3. p95 method: Table 5 uses nearest-index; fig09 uses interpolation. The paper must state which one it uses. (6.4-1)
4. The earlier 29-entry `SHA256SUMS.txt` was overwritten and cannot be restored. (6.1)
5. Environment: `reportlab` and `pypdf` are missing. (6.6)
6. Dependencies: `run_v02.py` and `real_figures.py` are needed by `violations_offline.py`. They exist and are now copied (corrected; see 6.7 and section 7).

## 7. Discrepancy resolution (later pass)

The discrepancies in section 6.8 were investigated, and they are resolved as far as the preserved evidence allows. The full evidence, root causes, changed files, original and corrected values, justifications and remaining limitations are in **`/home/user/FINAL_SUBMISSION/DISCREPANCY_RESOLUTION_REPORT.md`**.

| Section 6.8 item | Outcome |
|---|---|
| 1. Sentiment baseline | Resolved. NB word-counts (0.679 / 0.675 on dev) is a dev-only baseline outside the six-candidate grid. The selection (NB-count) is retained, not replaced. The manuscript now says this. Paired dev check: +0.016 macro-F1, 95% interval −0.028 to +0.060, McNemar p = 0.59. |
| 2. S1 latency | Resolved. The stored per-item value is 1.52 ms p50 and 2.74 ms p95. No artifact supports 1.6 ms. A repeat run in this pass gave 1.56 / 2.44 ms, so run-to-run variation is about 0.3 ms at p95. The manuscript now states the stored values and separates batch-amortised from per-item timing. |
| 3. p95 convention | Resolved and documented. The nearest-rank convention is retained (it matches the stored `route_v3.json` values, Tables 5 and 6, and fig03). Figures 09 and 10 were regenerated as `v4_resolved` so they match the tables. The original v4 files are preserved. |
| 4. Environment | Resolved as far as the evidence allows. `s1s2bench/environment/` holds a reconstructed/current file and a provenance table. Historical versions are not claimed. reportlab 5.1.0 and pypdf 6.21.4 were installed at the pinned versions. |
| 5. Missing `run_v02.py` / `real_figures.py` | Resolved. Both exist, and copies are in `current/s1s2bench/`. `violations_offline.py` reproduces its stored outputs byte for byte. |
| 6. Figure reproducibility | Resolved for the v4 set. The regenerated CSVs match the stored ones, apart from the live-timing columns. All 12 v4 figures were regenerated. See the resolution report for the per-figure table. |

New findings from this pass, documented in the resolution report:

- `LinearSVC` candidates have no fixed `random_state`. One regeneration changed one NLI candidate's score (0.4583 to 0.4566) without changing any selected model.
- The legacy rule H1 routes 26 sentiment items to S1, so the sentiment model choice affects H1 (not H3 or H3d).
- The stored `fig10` bootstrap intervals differed from Tables 5 and 6 (for example always-S2 lower bound 0.7942 against 0.7984, and R5 paired lower bound 0.0 against −0.4). This is now corrected in `v4_resolved`.
- `verify_results.py` uses an independent resampling stream, so its paired intervals differ from Table 6 at the 0.4 point level. This is documented and not used as the source of any reported value.

Preservation: the original logs, JSON, JSONL, CSV and dataset files were checked by SHA-256 against a pre-pass manifest (`/home/user/discrepancy_backups/ORIGINAL_ARTIFACTS_PRE_RESOLUTION.sha256`). The results of that check are in the resolution report, section 9. `SHA256SUMS.txt` was not changed in this pass. It does not cover the new copies or the edited report, and the discrepancy-resolution pre-pass manifest (158 entries) is the baseline for the preservation check. The earlier 29-entry manifest remains unrecoverable (section 6.1).

## 8. Final pre-submission audit correction to the transitive-module list (§5.3 / §7.1)

Re-derived with an AST walk of local imports (final audit, read-only). The local-import closure of `violations_offline.py` is 16 modules: `adapters`, `bench`, `clean_protocol`, `figs`, `figs2`, `harp`, `learn_router`, `llm_adapters`, `metrics`, `real_figures`, `run_v02`, `runner`, `s1_v3`, `textmodel`, `usage_guard`, `violations_offline`.

- **Copied into `current/s1s2bench/` (10):** `figs.py`, `figs2.py`, `harp.py`, `learn_router.py`, `metrics.py`, `real_figures.py`, `run_v02.py`, `runner.py`, `textmodel.py`, `violations_offline.py`.
- **Not copied here, present in the live project tree and on the GitHub list (6):** `adapters.py`, `bench.py`, `clean_protocol.py`, `llm_adapters.py`, `s1_v3.py`, `usage_guard.py`.

The earlier statement in §5.3 that the nine-file list "is complete" applies to the nine listed modules. It does not cover the full 16-module closure. The list above is the corrected closure.

`SHA256SUMS.txt` was regenerated at the final audit. It now lists 61 files, covering the 10 copies above, the edited `RECOVERY_REPORT.md`, and the rest of the tree. The earlier entry count of 52 is superseded. The previous manifest is preserved at `discrepancy_backups/final_audit/pre_audit/SHA256SUMS_before_final_audit.txt`.
