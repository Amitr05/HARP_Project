# HARP Project — Final Phase 4A Closeout Report

**Date:** 2026-11-30  
**Worktree:** `c:\Users\abhis\Desktop\Research Paper\HARP_Project-final-figure-production`  
**Branch:** `final-figure-production`  
**HEAD:** `f69454704cc24151e0ad0ac5d469b4d308d241d3`  
**Mode:** Read-only verification closeout (no repository source/table/figure files modified)

---

## Verdict: **GO** *(Phase 4A Closeout Verified; Not Yet Journal-Submission Ready)*

All Phase 4A scientific consistency corrections, table synchronizations, figure updates (Figures 1, 3, 4, 6, 7, 9), and review DOCX/PDF builds pass automated and manual closeout verification without altering any canonical source, Phase 3B deliverable, or clean baseline threshold/experiment. Journal submission remains gated on author-supplied metadata/declarations and experimental items deferred to Phase 4B.

---

## 1. Git & Artifact Integrity

- **Working Tree & Diff Checks:**
  - `git diff --check`: `0` errors (`EXT_DIFF_CHECK=0`).
  - `git diff --stat`: `7 files changed, 275 insertions(+), 97 deletions(-)` — zero commits, zero stages, zero branch switches.
  - Modified tracked files (`7/7` strictly within Phase 4A scope):
    - `reports/final_manuscript/paper_build/paper_src.md` (`62,999 B` -> `70,216 B`)
    - `reports/final_manuscript/paper_build/build_docx.py` (`25,507 B` -> `25,602 B`)
    - `reports/final_manuscript/paper_build/build_pdf.py` (`10,387 B` -> `11,155 B`)
    - `reports/final_manuscript/TABLES/fig10_bootstrap.csv` (synced to `generated_outputs/csv_v4_resolved/fig10_bootstrap.csv`, `385 B`, `E625317D56FE...`)
    - `reports/final_manuscript/TABLES/fig09_latency.csv` (synced to `generated_outputs/csv_v4_resolved/fig09_latency.csv`, `137 B`, `FA081EE17E65...`)
    - `reports/final_manuscript/TABLES/RESULTS_VERIFICATION.csv` (synced to `original_logs/RESULTS_VERIFICATION.csv`, `5,970 B`, `5D7BA1B86D4C...`)
    - `reports/final_manuscript/TABLES/fig12_ablation.csv` (reconciled to `generated_outputs/phase4a/fig12_ablation_phase4a.csv`, `1,041 B`, `F6B74E9571BB...`)
  - New Phase 4A untracked deliverables: `figure_scripts/phase4a/` (`8` scripts), `generated_outputs/phase4a/` (`3` files), `final_figures_phase4a/` (`12` PNG/PDF files for Figs. 1, 3, 4, 6, 7, 9), `reports/final_manuscript/paper_build/figures_phase4a/` (`6` byte-identical PNGs), `reports/final_manuscript/review_candidate/phase4a/` (`3` build outputs), and `reports/PHASE4A_*.md`.
- **Immutable Baseline Protection:**
  - `13/13` canonical source SHA-256 digests unchanged.
  - `63/63` protected baseline files (Phase 3B `final_figures/fig01..09.*`, `figure_scripts/generate_fig01..09.py`, `validate_figure_data.py`, `paper_build/figures/`, `review_candidate/S1S2_routing_paper_review.{docx,pdf}`, `paper_build/S1S2_routing_paper.{docx,pdf}`, `Research_Paper_Final.{docx,pdf}`, `original_scripts/`, `pilot_live_log.jsonl`) verified byte-identical; `0` `__pycache__` directories or `.pyc` files.

---

## 2. Automated & Qualitative Validation Results

- **`figure_scripts/validate_figure_data.py`:** `total=88 | PASS=84 | FAIL=0 | NOT VERIFIABLE=4` (`GUARD-11`, `GUARD-12` blocked unprivileged Windows symlinks; `F1-03` unexecuted `HYBRID`; `F8-05` unmeasured OOD/hybrid seam).
- **`figure_scripts/phase4a/validate_phase4a.py`:** `total=16 | PASS=16 | FAIL=0` (4/4 `TABLES/` syncs, `34/729` R5 ablation, `n=231` sensitivity & `5`-decimal costs, unmodified Figs. 2/5/8 byte parity, and revised Figs. 1/3/4/6/7/9 PNG/PDF parity + PDF text checks).
- **`R5` & `94/729` Manuscript Scan (`paper_src.md` + `final_figures_phase4a/*.pdf`):** Zero remaining conflations. Every reference in `paper_src.md` (L13, L303, L305, L330, L336, L338, L356, L360, L362, L370) and Figures 3, 4, 6, 7, 9 explicitly distinguishes evaluated fold-wise CV `R5` (`τ = 0.70`, `17` S1 routes -> `34/729 = 4.7%`) from the fixed-`0.65` comparator (`47` S1 routes -> `94/729 = 12.9%`).
- **Responder-Only (`n = 231`) Analysis & Bootstrap Scope:** Presented cleanly after primary Tables 5–6 (`n = 243`) under `Sensitivity excluding API HTTP 503 outages (n = 231 S2-responding items)` (L297) and as secondary context in Abstract (L13) and Sections 8–9; Section 6 (L227) defines all paired bootstraps as item-level resamples on pooled predictions without claiming threshold-refitting variance.
- **Cost Distinction (Section 7.4 L269–283, Section 9 L374, Section 11 L393):** Explicitly separates counterfactual S2 token list-price estimates (`$0.25/$1.50` per 1M tokens), unbilled free-tier pilot status (no workspace invoice), `$0` local bag-of-words S1 API fee assumption (with local CPU/energy), and omitted S2 retries / paid S1 inference (`Jev`).

---

## 3. Exact Paths, Sizes, Hashes & Page Counts of Phase 4A Review Builds

Matched identically against `reports/PHASE4A_IMPLEMENTATION_VALIDATION_2026-11-30.md`:

- **DOCX:** `c:\Users\abhis\Desktop\Research Paper\HARP_Project-final-figure-production\reports\final_manuscript\review_candidate\phase4a\S1S2_routing_paper_review_phase4a.docx`
  - Size / SHA-256: `2,924,460 B` | `BA54D3C73CFA2C12A6BE30C62E9C686B398FE56CB2EE3CCF25730F7C2BCA765A`
  - Structure / Pages: `8` Word tables, `9` unclipped inline figures, `69` numbered references; `19` rendered pages (Word COM export).
- **PDF:** `c:\Users\abhis\Desktop\Research Paper\HARP_Project-final-figure-production\reports\final_manuscript\review_candidate\phase4a\S1S2_routing_paper_review_phase4a.pdf`
  - Size / SHA-256: `3,197,226 B` | `A3AD34A5EE5F71C50F732622BB0EEF87486591928CB118CB89570B47EFF8FA8D`
  - Structure / Pages: `22` pages (`pymupdf` verified), `9` figures, `8` equations, `69` references.

---

## 4. Remaining Minor Observations & Pre-Submission Work Required

- **Minor Residual Textual/Layout Nuances (Non-blocking for Phase 4A; preserved untouched per read-only closeout):**
  1. `paper_src.md` L297 titles the `n = 231` block `"Sensitivity excluding API HTTP 503 outages"` and L227/L297 do not literally add `"secondary"` or `"holding fold-chosen routes fixed without refitting thresholds per resample"` (though bootstrap is never claimed to account for refitting variance and the block is clearly positioned after primary Tables 5–6).
  2. Minor pre-existing builder/style items deferred out of Phase 4A: `build_docx.py` narrow Table 5 header wrapping/split without repeated header row across columns, `build_pdf.py` `note[:120]` footer truncation (`"This is not the Spr"`), and two pre-existing backticked code identifiers in prose (`` `hops` `` L205, `` `random_state` `` L387).
- **Unresolved Experimental Limitations (Require Phase 4B / New Data Collection):**
  1. Independent untouched holdout `E_new` with frozen routing thresholds learned on a separate dev-with-S2 split (`V_thresh`), plus learned domain classifier rather than oracle dataset family labels.
  2. Live `Jev` evaluation (accuracy, calibration, and billed API cost), live clean `HYBRID` execution (`F1-03`), OOD & hybrid seam measurements (`F8-05`), rationale/free-form S2 runs, S2 retry-tax (`RT(r)`) instrumentation, and replacement of GSM8K/TriviaQA distractor & digit-count `hops` artifacts.
- **Author-Dependent Placeholders Required Before Submission:**
  1. `paper_src.md` L4–5: `[Affiliations to be added]`, `[Email to be added]`.
  2. `paper_src.md` L397–407 (`Statements and Declarations`): `Funding: [To be completed by the authors.]`, `Competing interests: [To be completed by the authors.]`, `Data availability: ... [To be completed by the authors.]`, `Code availability: ... [Repository link to be added.]`, `AI assistance: ... [Authors to confirm the wording of this statement.]`.
  3. Final bibliographic/external check sign-off (e.g., `kahneman` metadata-only check noted in Section 10 `#12`) and promotion of approved Phase 4A build over stale root `Research_Paper_Final.{docx,pdf}` / `review_candidate/` exports once completed.
