# HARP Phase 4A — Figure & Derived Table Correction Validation Report

**Date:** 2026-11-30  
**Worktree:** `HARP_Project-final-figure-production`  
**Branch:** `final-figure-production`  
**Base Commit:** `f69454704cc24151e0ad0ac5d469b4d308d241d3`

---

## 1. Scope & Non-Destructive Artifact Policy

Phase 4A corrects figure wording, `R5` contract-violation provenance, Equation 7/8 clarity, and stale manuscript tables without rerunning experiments or altering any Phase 1 canonical source or Phase 3B approved artifact:

- **13 Canonical Sources (`original_logs/`, `datasets/`, `csv_v4_resolved/`, `violations_offline.json`):** Untouched (`13/13` SHA-256 digests unchanged).
- **Phase 3B Approved Figures (`final_figures/fig01..09.{png,pdf}`) & `paper_build/figures/`:** Untouched.
- **Unmodified Figures (Figures 2, 5, 8):** Kept solely in `final_figures/` and `reports/final_manuscript/paper_build/figures/` (`P4A-UNMOD-FIG02/05/08 PASS`, zero Phase 4A duplicates).
- **Revised Figures (Figures 1, 3, 4, 6, 7, 9):** Generated via standalone Phase 4A scripts under `figure_scripts/phase4a/` to `final_figures_phase4a/fig0{1,3,4,6,7,9}.{png,pdf}` with byte-identical PNGs copied to `reports/final_manuscript/paper_build/figures_phase4a/fig0{1,3,4,6,7,9}_phase4a.png`.

---

## 2. Derived Ablation & `TABLES/` Synchronization

Reproducibly executed via `figure_scripts/phase4a/build_phase4a_ablation_and_tables.py`:

| Target File | Source Used | Pre-Phase-4A SHA-256 (Bytes) | Synchronized SHA-256 (Bytes) | Status |
|---|---|---|---|---|
| `reports/final_manuscript/TABLES/fig10_bootstrap.csv` | `generated_outputs/csv_v4_resolved/fig10_bootstrap.csv` | `9FBCB7E5...` (`382 B`) | `E625317D...` (`385 B`) | Synchronized (`R5 - R0` CI `[-0.41, +3.7]`) |
| `reports/final_manuscript/TABLES/fig09_latency.csv` | `generated_outputs/csv_v4_resolved/fig09_latency.csv` | `A61F60F6...` (`138 B`) | `FA081EE1...` (`137 B`) | Synchronized (`H3d p95 = 13,202.0 ms`) |
| `reports/final_manuscript/TABLES/RESULTS_VERIFICATION.csv` | `original_logs/RESULTS_VERIFICATION.csv` | `53F45CB2...` (`5,836 B`) | `5D7BA1B8...` (`5,970 B`) | Synchronized (`H1 cost = 0.0174` verified) |
| `reports/final_manuscript/TABLES/fig12_ablation.csv` | `generated_outputs/phase4a/fig12_ablation_phase4a.csv` | `0AB75431...` (`567 B`) | `F6B74E95...` (`1,041 B`) | Reconciled (`R5` fold-wise CV `34/729 = 4.7%`; fixed-`0.65` comparator `94/729 = 12.9%` noted) |

- Canonical `generated_outputs/csv_v4_resolved/fig12_ablation.csv` remains byte-identical (`0AB75431...`, `567 B`).
- `generated_outputs/phase4a/responder_only_sensitivity.csv` and `generated_outputs/phase4a/phase4a_metrics_recomputed.json` record the exact 5-decimal S2 list costs, `n=231` responding-item accuracies (`R0 0.8874` vs. `R5 0.8918`, `H3d 0.8831`, `H3 0.8788`, `H1 0.8658`), and 729-row contract-violation cross-check.

---

## 3. Revised Figures Summary & Visual Verification (Figures 1, 3, 4, 6, 7, 9)

All six revised Phase 4A PNGs were visually inspected after generation; no overlapping labels, clipped boxes, or illegible margins were observed.

| Figure | Script (`figure_scripts/phase4a/`) | Outputs & Sizes | Corrections Verified (`validate_phase4a.py` + Visual) |
|---|---|---|---|
| **Fig 1** | `generate_fig01_phase4a.py` | `final_figures_phase4a/fig01.png` (`541,020 B`), `.pdf` (`61,667 B`) | Branch 5 text updated to `"S1 attempted (S1+S2; v3 S1=$0)"`; Eq. 7 displays `⌊chars/4⌋ > 200`; bottom note changed to `"per-family grouped 5-fold CV thresholds τ_{c,f}"`. |
| **Fig 3** | `generate_fig03_phase4a.py` | `final_figures_phase4a/fig03.png` (`370,311 B`), `.pdf` (`46,086 B`) | Subtitle changed to `"grouped 5-fold CV (fold-wise τ)"`; footer distinguishes fold-wise CV `R5` (`τ=0.70`, `34/729 = 4.7%`) from fixed-`0.65` (`94/729 = 12.9%`). |
| **Fig 4** | `generate_fig04_phase4a.py` | `final_figures_phase4a/fig04.png` (`263,280 B`), `.pdf` (`42,455 B`) | Footer distinguishes fold-wise CV `R5` (`34/729 = 4.7%`) from fixed-`0.65` (`94/729 = 12.9%`). |
| **Fig 6** | `generate_fig06_phase4a.py` | `final_figures_phase4a/fig06.png` (`407,751 B`), `.pdf` (`49,391 B`) | Footer clarifies solid teal contract-feasible `[R1, H1, H3, H3d]` vs. dashed blue unchecked `H3d→R5` (`34/729 = 4.7%` CV vs. `12.9%` fixed-`0.65`). |
| **Fig 7** | `generate_fig07_phase4a.py` | `final_figures_phase4a/fig07.png` (`280,091 B`), `.pdf` (`52,599 B`) | Footer distinguishes fold-wise CV `R5` (`34/729 = 4.7%`) from fixed-`0.65` (`94/729 = 12.9%`). |
| **Fig 9** | `generate_fig09_phase4a.py` | `final_figures_phase4a/fig09.png` (`363,503 B`), `.pdf` (`44,257 B`) | Reads `fig12_ablation_phase4a.csv`; `R5` violation bar updated from `94/729 (12.9%)` to fold-wise CV `34/729 (4.7%)*`; role tag updated to `"Unchecked · CV τ=0.70"`; footnote documents fixed-`0.65` comparator (`94/729 = 12.9%`). |

---

## 4. Automated Validation Results (`validate_phase4a.py`)

Command: `..\HARP_Project\.venv\Scripts\python.exe -B figure_scripts\phase4a\validate_phase4a.py`

- `P4A-CANON-13`: **PASS** (`13/13` canonical SHA-256 digests unchanged)
- `P4A-SYNC-{fig10_bootstrap, fig09_latency, RESULTS_VERIFICATION, fig12_ablation}`: **4/4 PASS**
- `P4A-ABL-R5`, `P4A-RESP-231`: **2/2 PASS**
- `P4A-UNMOD-FIG02`, `P4A-UNMOD-FIG05`, `P4A-UNMOD-FIG08`: **3/3 PASS**
- `P4A-FIG01`, `P4A-FIG03`, `P4A-FIG04`, `P4A-FIG06`, `P4A-FIG07`, `P4A-FIG09`: **6/6 PASS** (PNG/PDF presence, exact byte-parity with `paper_build/figures_phase4a/`, PDF text checks)
- **Total:** `16/16 PASS`, `0 FAIL`.
