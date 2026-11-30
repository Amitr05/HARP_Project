# HARP Research Paper — Final Figure Production Specification (Manuscript Figures 1–9)

**Repository:** `Amitr05/HARP_Project` (`master` commit `72ff4a1`)  
**Scope:** End-to-end production specification for all 9 manuscript figures embedded in `reports/final_manuscript/Research_Paper_Final.docx` and `Research_Paper_Final.pdf` (`reports/final_manuscript/paper_build/paper_src.md`).  
**Authoritative Canonical Source Policy:** All empirical plots **MUST** bind exclusively to the **original preserved experimental artifacts** (`original_logs/`, `generated_outputs/csv_v4_resolved/`, `generated_outputs/analysis/violations_offline.json`, `datasets/bench_v02_items_provenance.jsonl`) so that every figure remains 100% consistent with manuscript Tables 2–7. Alternate branch runs (`visualization-recreation` `Logs/`) **MUST NEVER** be mixed with canonical outputs.

---

## 1. Executive Overview

### 1.1 Findings Summary

Inspection of all source scripts (`figure_scripts/`, `supporting_modules/`, and branch `visualization-recreation`), generated image suites (`figures_v3/`, `figures_v4_original/`, `figures_v4_resolved/`, and `visualization-recreation:figures/`), backing datasets/CSVs, and the final built manuscript (`reports/final_manuscript/paper_build/paper_src.md`, `Research_Paper_Final.docx`) establishes four core conclusions:

1. **Two Distinct Experimental Runs Exist in Git History (Never Mix):**
   - **Original Preserved Run (`original_logs/` on `master`, Canonical):** System-1 dev selection chooses `NB-count` for `sentiment` (`dev acc = 0.6637`, `held-out R1 = 110/243 = 0.4527`, `ECE = 0.0484`, `Brier = 0.1907`, `R5 = 0.8601` at `s2_share = 0.9300`, `H3 = 0.8477` at `0.8807`, `H3d = 0.8519` at `0.8848`, `H1 = 0.8395` at `0.8066`, `ORC = 0.9424` at `0.5473`). Every table and prose claim in `paper_src.md` (Tables 2–7) reports these values.
   - **Current Re-Execution Run (`Logs/` on branch `visualization-recreation`, `307cd53`):** Newer scikit-learn / environment execution shifts System-1 `sentiment` selection to `LR-tfidf-C3` (`held-out R1 = 0.4444`, `ECE = 0.0373`, `Brier = 0.1899`, `R5 = 0.8519` at `0.9136`, `H3d = 0.8519` at `0.8724`). Branch `visualization-recreation` contains well-engineered scripts (`figure01_architecture.py`, `figure02_calibration.py`, `figure03_routing.py`) with superior typography, layout, 300-DPI PNG + vector PDF exports, zoomed cluster inset, and validation checks — **but Figures 2 and 3 on that branch plot current-run `Logs/` data rather than canonical `original_logs/`**.
2. **Every Existing Manuscript Figure Requires Targeted Work Before Publication:**
   - **Critical Logic / Omission / Rendering Failures (Figures 1, 4, 6, 9):**
     - **MS Fig. 1 (`fig01_harp_flow.png`):** Legacy `make_figures.py` output has a **disconnected `HYBRID` box (zero incoming arrows)**, crossing arrows, omits the Section 4.3 hybrid confidence gate ($\hat{p}_1 < \tau_c \to \mathrm{S2}$), omits Eq. 7 / Eq. 8 / threshold values, and exists only as 200-DPI PNG. (`visualization-recreation:figure01_architecture.py` fixes all logic, but its `15.5 in` wide canvas shrinks 7–8 pt text too small if placed at single-column DOCX width `3.135 in`.)
     - **MS Fig. 4 (`v3_fig_per_family.png`):** **Omits `H3d` (the primary full HARP policy!) and `ORC`**, lacks family sample sizes ($n = 31\text{–}63$), lacks gridlines/reference lines, and exists only as 200-DPI PNG.
     - **MS Fig. 6 (`fig03_cost_accuracy_pareto.png`):** Severe marker/label collision between `H3` (`$0.01800, 0.8477`) and `H3d` (`$0.01805, 0.8519`), crowding with `H1`/`R5`, and no zoomed inset.
     - **MS Fig. 9 (`fig12_ablation.png`):** **Right side of the figure title is clipped off** (`"...over three cont"`), the lower-right **legend overlaps the bottom orange S2-share bar**, and white bar text (`"violations: 0..."`) on the short `0.193` `Without confidence gate` bar extends onto white background and becomes **invisible**.
   - **Moderate Clutter / Clipped Markers / Stale Synchronization (Figures 2, 3, 5, 7, 8):**
     - **MS Fig. 2 (`v3_fig_reliability.png`):** Top/bottom markers at $(0.759, 1.0)$, $(0.865, 1.0)$, and $(0.020, 0.0, n=35)$ are **clipped in half** by plot borders; no bin sample sizes ($n$); 200-DPI PNG only. Crucially, we verified that `generated_outputs/csv_v4_resolved/heldout_item_table.csv` preserves all **243 original-run `(s1_conf, s1_correct)` item records**, reproducing `original_logs/route_v3.json["_calibration"]` (`ECE = 0.0484`, `Brier = 0.1907`, all 9 bin triples) **without re-fitting System-1**.
     - **MS Fig. 3 (`v3_fig_frontier.png`):** Tight `H3`/`H3d`/`R5`/`R0` cluster collision, no zoomed inset, solid marker for unattainable `ORC`, no legend, 200-DPI PNG only.
     - **MS Fig. 5 (`fig02_accuracy_by_source.png`):** Lacks visual grouping between native Category A datasets ($n=167$, 6 sources) and MCQ-reformatted Category D datasets ($n=76$, 2 sources) currently buried in tiny `6 pt` title text; CIs on `boolq`/`clinc150` sit flush at `1.0`.
     - **MS Fig. 7 (`fig10_bootstrap_uncertainty.png` resolved):** Already updated in DOCX to resolved CIs matching Tables 5–6, **but** uses dense translucent 3-way overlapping histogram bars that create muddy brown/purple stacking, discrete $1/243$ bin spikes (`R5` reaches `y=1100`), and a legend overlapping the `R5` spike; meanwhile `reports/final_manuscript/TABLES/fig10_bootstrap.csv` still holds the stale pre-resolution CSV!
     - **MS Fig. 8 (`fig11_failure_analysis.png`):** Mixes three incompatible denominators on one x-axis (*243 items* for rows 1–6, *729 contract rows* for row 7, and *unmeasured/blank* for rows 8–9) without visual group separation, and crams subset clarifications into a clipped-looking right-aligned `6 pt` title.
3. **Zero Existing Figures Should Be Left As-Is:** All 9 manuscript figures benefit from unified typography, colorblind-safe Okabe-Ito-derived palette consistency, removal of duplicated `6 pt` multi-line subtitles inside plot canvases, and guaranteed **300-DPI PNG + TrueType vector PDF (`pdf.fonttype=42`)** export.

### 1.2 Triage Summary Across All 9 Manuscript Figures

| MS Fig. | Short Name | Current Action Classification | Canonical Data Source Ready? | Dual PNG+PDF Already Exists? |
| :--- | :--- | :--- | :--- | :--- |
| **Fig. 1** | HARP Routing Architecture | **Logical + Scale Rebuild** (adapt `visualization-recreation` 5-branch logic to readable print width) | Yes (conceptual, Sec. 4.1–4.3) | No on `master` (Yes on `visualization-recreation`) |
| **Fig. 2** | S1 Reliability & Calibration | **Canonical Port + Visual Fix** (port `visualization-recreation` design to `heldout_item_table.csv`) | Yes (`heldout_item_table.csv` = exact match to `original_logs/route_v3.json`) | No on `master` (current-run PDF on branch) |
| **Fig. 3** | Routed Accuracy vs. S2 Share | **Canonical Port + Minor Polish** (port `visualization-recreation` inset design to `original_logs/route_v3.json`) | Yes (`original_logs/route_v3.json` & `route_v3_paired.json`) | No on `master` (current-run PDF on branch) |
| **Fig. 4** | Per-Family Policy Accuracy | **Major Data Expansion + Rebuild** (restore missing `H3d` & `ORC`, add `n`, 300 DPI + PDF) | Yes (`original_logs/route_v3.json` & `route_v3_rows.jsonl`) | No (`v3` 200-DPI PNG only) |
| **Fig. 5** | Accuracy by Source Dataset | **Moderate Visual Upgrade** (add Cat A vs Cat D grouping brackets, gridlines, harmonized palette) | Yes (`csv_v4_resolved/fig02_accuracy_by_source.csv` + `heldout_item_table.csv`) | Yes (300-DPI PNG + PDF) |
| **Fig. 6** | Cost–Accuracy Pareto Frontier | **Major Layout Upgrade** (add zoomed cluster inset + Pareto step line to resolve `H3`/`H3d`/`H1`/`R5` collision) | Yes (`csv_v4_resolved/fig03_cost_accuracy.csv` + `original_logs/route_v3.json`) | Yes (300-DPI PNG + PDF) |
| **Fig. 7** | Bootstrap Uncertainty | **Major Visual Redesign** (replace muddy 3-way bars with clean KDE/step outlines + CI strips; fix stale `TABLES/`) | Yes (`original_logs/route_v3_rows.jsonl`, `csv_v4_resolved/fig10_bootstrap.csv`) | Yes (300-DPI PNG + PDF) |
| **Fig. 8** | Failure Counts & Unmeasured Modes | **Moderate Clarity Upgrade** (separate 243-item vs 729-contract-row vs unmeasured bands; clean rates) | Yes (`csv_v4_resolved/fig11_failure_counts.csv` + `violations_offline.json`) | Yes (300-DPI PNG + PDF) |
| **Fig. 9** | HARP Ablation Study | **Critical Bugfix + Redesign** (fix clipped title, legend-bar overlap, invisible white text via 2-panel layout) | Yes (`csv_v4_resolved/fig12_ablation.csv` + `violations_offline.json`) | Yes (300-DPI PNG + PDF) |

### 1.3 Global Publication Design Standard (Applies to All 9 Figures)

- **Canvas & Resolution:** Export **300 DPI raster PNG** (`bbox_inches="tight", pad_inches=0.12`) AND **vector PDF** (`pdf.fonttype = 42`, `ps.fonttype = 42` for editable embedded TrueType glyphs).
- **Legibility After Manuscript Insertion:** `build_docx.py` currently embeds figures at single-column width **`3.135 in` (`COL_W - 0.1`)**; `build_pdf.py` scales images up to **`150 mm` (`5.91 in`)**. To avoid sub-6 pt rendered text in DOCX:
  - Target natural figure width **`5.5–7.0 in`** for data plots (`8.5–10.0 in` only for Fig. 1 / wide multi-panel figures recommended for full-width spanning), with **base plot font size 9.5–11 pt** (minimum annotation font 8.0–8.5 pt), ensuring effective printed size remains >= 5.5–8.0 pt even at single-column scaling (`>= 8.5 pt` at full width).
- **Unified Restrained Academic Palette (Colorblind-Safe):**
  - Background: Pure white `#FFFFFF`; Primary ink: `#1F2937`; Secondary/muted ink: `#4B5563`; Subtle grid/borders: `#CBD5E1` / `#E5E7EB`.
  - Series Role Colors (consistent across Figs. 1–9):
    - **System-1 (`R1`)**: Cool Steel/Blue-Grey `#64748B` (or Muted Blue `#2563EB` when S1 is sole focal series, as in Fig. 2)
    - **System-2 (`R0`)**: Deep Slate `#1E293B` (or Steel `#334155`)
    - **HARP Full (`H3d`)**: Deep Emerald/Teal `#0F766E` (`#059669` accent)
    - **HARP per-family (`H3`)**: Medium Emerald `#10B981`
    - **Legacy HARP (`H1`) / Hybrid**: Warm Amber `#D97706`
    - **Global Threshold (`R5`)**: Cobalt Blue `#2563EB`
    - **Oracle (`ORC`)**: Hollow Light Grey `#E5E7EB` fill with `#4B5563` / `#6B7280` edge & dotted CI (`non-deployable`)
    - **Errors / Targets / Violations**: Muted Vermilion/Crimson `#B91C1C` / `#DC2626`
- **Titles vs. Manuscript Captions:** Remove verbose `6 pt` wrapped figure captions currently baked into `v3`/`v4` figure titles (`build_docx.py` and `build_pdf.py` already render the full caption below each figure). Use crisp 1-line bold titles (`11–12 pt`) plus at most one compact contextual subtitle (`8.5–9.5 pt`) — never multi-line prose duplicating the caption.

---

## 2. Definitive Manuscript Figure Mapping

### 2.1 Master Mapping Table (Manuscript Figures 1–9)

| MS Fig. | Manuscript Source Path (`paper_src.md` Line) | Verbatim Caption (`paper_src.md`, period retained; builders strip trailing `.`) | DOCX Embedded Asset (`word/media/` \| SHA-256[:8] \| Pixels \| DPI) | Canonical Repo Output (`master`) | Internal ID & Script (`master`) | Alternate Branch Script (`visualization-recreation`) | Canonical Backing Data |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | `figures/fig01_harp_flow.png` (`L162`) | *Decision flow of HARP. Stages are evaluated in order, and the first failing stage decides the route. This is a schematic of the rule and reports no data.* | `image1.png` \| `c93189a7` \| `1187×717` \| `200` | `generated_outputs/figures_v3/fig01_harp_flow.png` (no PDF) | `fig01_harp_flow` in `figure_scripts/make_figures.py` | `figures/figure01_architecture.py` -> `.png`, `.pdf` (300 DPI) | None (conceptual, Sec. 4.1–4.3, Eq. 7–8) |
| **2** | `figures/v3_fig_reliability.png` (`L263`) | *Reliability of the frozen System-1 confidence on the 243 held-out items, ten equal-width bins; marker size shows bin count. Measured.* | `image2.png` \| `ec031bf3` \| `840×720` \| `200` | `generated_outputs/figures_v3/v3_fig_reliability.png` (no PDF) | `plot_reliability` in `figure_scripts/fig_v3.py` | `figures/figure02_calibration.py` -> `*_current_run.*` ⚠️ **CURRENT RUN** | `original_logs/route_v3.json["_calibration"]`, `original_logs/route_v3_rows.jsonl`, `generated_outputs/csv_v4_resolved/heldout_item_table.csv` |
| **3** | `figures/v3_fig_frontier.png` (`L299`) | *Routed accuracy against S2 share on the 243 held-out items, with 95% bootstrap intervals (nested CV for thresholds). R0 always-S2; R1 always-S1; R5 global confidence threshold; H1 legacy HARP; H3 HARP-v3 per-family; H3d H3 with difficulty gate; ORC oracle, an upper bound and not a policy. Measured; no model calls in this figure.* | `image3.png` \| `46bcce67` \| `1240×720` \| `200` | `generated_outputs/figures_v3/v3_fig_frontier.png` (no PDF) | `plot_frontier` in `figure_scripts/fig_v3.py` | `figures/figure03_routing.py` -> `*_current_run.*` ⚠️ **CURRENT RUN** | `original_logs/route_v3.json`, `original_logs/route_v3_rows.jsonl`, `original_logs/route_v3_paired.json` |
| **4** | `figures/v3_fig_per_family.png` (`L301`) | *Per-family accuracy of the policies on the 243 held-out items. Measured; the factoid and math rows show the MCQ weakness of the typed model.* | `image4.png` \| `a390c0eb` \| `1400×640` \| `200` | `generated_outputs/figures_v3/v3_fig_per_family.png` (no PDF) | `plot_per_family` in `figure_scripts/fig_v3.py` | None | `original_logs/route_v3.json["*"]["per_family_accuracy"]`, `original_logs/route_v3_rows.jsonl`, `original_logs/s1_selection.json` |
| **5** | `figures/v4/fig02_accuracy_by_source.png` (`L330`) | *Held-out accuracy by source dataset, with 95% bootstrap intervals, for System-1, System-2 and the full HARP policy (H3d). Measured. Sample sizes are in the axis labels; intervals for groups of 12 to 19 items are wide.* | `image5.png` \| `0e6eada6` \| `2100×900` \| `300` | `generated_outputs/figures_v4_original/fig02_accuracy_by_source.{png,pdf}` | `fig02_accuracy_by_source` in `figure_scripts/analysis_v4_resolved.py` (`analysis_v4.py`) | None | `generated_outputs/csv_v4_resolved/fig02_accuracy_by_source.csv`, `heldout_item_table.csv`, `original_logs/route_v3_rows.jsonl`, `datasets/bench_v02_items_provenance.jsonl` |
| **6** | `figures/v4/fig03_cost_accuracy_pareto.png` (`L332`) | *Cost versus accuracy for each policy with 95% intervals. The dashed line is the Pareto frontier over policies. The oracle (grey) is an unattainable reference. Cost is the S2 price-table estimate; S1 is local and costs zero. Measured.* | `image6.png` \| `dea507db` \| `1620×1020` \| `300` | `generated_outputs/figures_v4_original/fig03_cost_accuracy_pareto.{png,pdf}` | `fig03_cost_accuracy_pareto` in `figure_scripts/analysis_v4_resolved.py` (`analysis_v4.py`) | None | `generated_outputs/csv_v4_resolved/fig03_cost_accuracy.csv`, `original_logs/route_v3.json` |
| **7** | `figures/v4_resolved/fig10_bootstrap_uncertainty.png` (`L334`) | *Bootstrap uncertainty: left, distributions of accuracy under resampling of the 243 held-out items (2,000 resamples); right, paired differences against always-S2 (points; 5,000 resamples). The intervals match Tables 5 and 6. Measured.* | `image7.png` \| `a2e52a29` \| `2160×840` \| `300` | `generated_outputs/figures_v4_resolved/fig10_bootstrap_uncertainty.{png,pdf}` | `fig10_bootstrap_uncertainty` in `figure_scripts/analysis_v4_resolved.py` | None | `original_logs/route_v3_rows.jsonl`, `original_logs/route_v3_paired.json`, `generated_outputs/csv_v4_resolved/fig10_bootstrap.csv` |
| **8** | `figures/v4/fig11_failure_analysis.png` (`L354`) | *Failure counts from recorded observations on the 243 held-out items, with feasibility violations counted over 729 contract rows. Rows marked not measured have no observations. Measured.* | `image8.png` \| `1f27cf29` \| `1800×960` \| `300` | `generated_outputs/figures_v4_original/fig11_failure_analysis.{png,pdf}` | `fig11_failure_analysis` in `figure_scripts/analysis_v4_resolved.py` (`analysis_v4.py`) | None | `generated_outputs/csv_v4_resolved/fig11_failure_counts.csv`, `original_logs/route_v3_rows.jsonl`, `generated_outputs/analysis/violations_offline.json`, `heldout_item_table.csv` |
| **9** | `figures/v4/fig12_ablation.png` (`L358`) | *HARP ablation on the 243 held-out items: routed accuracy and S2 share for the full policy, variants with one component removed, and the difficulty-only rule. Feasibility violations are offline counts over the three contracts. Measured.* | `image9.png` \| `1d320028` \| `1980×900` \| `300` | `generated_outputs/figures_v4_original/fig12_ablation.{png,pdf}` | `fig12_ablation` in `figure_scripts/analysis_v4_resolved.py` (`analysis_v4.py`) | None | `generated_outputs/csv_v4_resolved/fig12_ablation.csv`, `original_logs/route_v3.json`, `generated_outputs/analysis/violations_offline.json`, `heldout_item_table.csv` |

### 2.2 Critical Internal vs. Manuscript Numbering Disambiguation

Never confuse manuscript numbering (`MS Fig. 1–9`) with internal script numbering across `v3`, `v4`, and `visualization-recreation`:
- `fig01_harp_flow.png` (`make_figures.py`) is **MS Fig. 1**, whereas `fig01_benchmark_composition.png` (`analysis_v4*.py`) is **NOT in the manuscript**.
- `fig02_threshold_sweep.png` (`make_figures.py`, **NOT in MS**) != `fig02_accuracy_by_source.png` (`analysis_v4*.py`, **MS Fig. 5**) != `figure02_calibration_current_run.png` (`visualization-recreation`, **MS Fig. 2 template, wrong run**).
- `fig03_s1_family_accuracy.png` (`make_figures.py`, **NOT in MS**) != `fig03_cost_accuracy_pareto.png` (`analysis_v4*.py`, **MS Fig. 6**) != `figure03_routing_current_run.png` (`visualization-recreation`, **MS Fig. 3 template, wrong run**).
- `fig04_reliability_by_family.png` (`analysis_v4*.py`, **NOT in MS**) is a 6-panel exploratory diagnostic, whereas `v3_fig_reliability.png` (`fig_v3.py`) is **MS Fig. 2**.
- `fig08_per_family_performance.png` (`analysis_v4*.py`, **NOT in MS**, 4 policies + CIs) is distinct from `v3_fig_per_family.png` (`fig_v3.py`, **MS Fig. 4**, currently 5/7 policies without `H3d`/`ORC`).
- `figures_v4_original/fig10_bootstrap_uncertainty.png` (`104,756 B`, SHA `f28e9183`) is **STALE/SUPERSEDED** (`R5 - R0` CI clipped at `[0.0, 3.7]`); `figures_v4_resolved/fig10_bootstrap_uncertainty.png` (`111,677 B`, SHA `a2e52a29`) is the **active MS Fig. 7**.

---

## 3. Detailed Individual Figure Production Specifications (Figures 1–9)

---

### Figure 1 — HARP Routing Architecture

1. **Manuscript Figure Number & Verbatim Caption:**
   - **Figure 1** (`paper_src.md` L162): *"Decision flow of HARP. Stages are evaluated in order, and the first failing stage decides the route. This is a schematic of the rule and reports no data."*
2. **Scientific Purpose in Manuscript:**
   - Appears at Section 4.2 (immediately following Eq. 8 at L158) to visualize the three-stage lexicographic routing cascade—Stage 1 Admissibility ($A(z,\kappa)$), Stage 2 Difficulty ($\hat{d}(z) \le \tau_d$), Stage 3 Confidence ($\hat{p}_1(z) \ge \tau_c$)—plus Stage 1 failure branching into monolithic direct System-2 routing versus Section 4.3 decomposable `HYBRID` composition (and its $\hat{p}_1(z) < \tau_c$ confidence escalation back to System-2).
3. **Existing Script(s):**
   - `master`: `figure_scripts/make_figures.py` (`fig01_harp_flow`).
   - `visualization-recreation` (`307cd53`): `figures/figure01_architecture.py` (519 lines, mature clean-room rebuild).
4. **Exact Authoritative Source Data & Backing CSV(s):**
   - **None** (conceptual schematic; zero experimental data plotted or simulated). Parameter constants specified in Section 4.1–4.3 (`paper_src.md` L122–168): $\tau_d = 0.45$, $\tau_c = 0.65$ (baseline/legacy threshold; HARP-v3 notes per-family nested-CV $\tau_{c,f}$), Eq. 7 difficulty formula:
     $$\hat{d}(z) = \min\big\{1,\; 0.18\cdot\mathrm{hops} + 0.20\cdot\mathbb{1}[\mathrm{ambig}=\mathrm{high}] + 0.15\cdot\mathbb{1}[\mathrm{know}=\mathrm{ext}] + 0.10\cdot\mathbb{1}[\mathrm{tokens}>200]\big\}$$
5. **Existing PNG / PDF Outputs:**
   - `master`: `generated_outputs/figures_v3/fig01_harp_flow.png` (`89,804 B`, `1187×717 px`, `200 DPI`, no PDF) -> embedded as DOCX `image1.png`.
   - `visualization-recreation`: `figures/figure01_architecture.png` (`571,943 B`, `3711×1932 px`, `300 DPI`) and `figures/figure01_architecture.pdf` (`84,331 B`).
6. **Provenance / Run Identification:**
   - **Conceptual / Rule Schematic** (run-independent). Matches Section 4.1–4.3 specification.
7. **Observed Visual & Scientific Deficiencies:**
   - **In existing `master` (`fig01_harp_flow.png`):**
     - **Disconnected `HYBRID` terminal box:** Zero incoming arrows connect to the bottom-left `HYBRID` box despite being one of the four architectural destinations.
     - **Arrow crossing collision:** The vertical `no: S2` arrow from Stage 1 drops straight through the horizontal Stage 3 $\to$ `S1` flow.
     - **Omitted Section 4.3 logic:** Fails to depict the contract decomposability sub-check ($D(\kappa)$), the $\hat{p}_1 < \tau_c$ escalation inside `HYBRID`, Eq. 7, the 5-branch piecewise definition of $\mathrm{route}(z,\kappa)$, or numeric thresholds ($\tau_d=0.45, \tau_c=0.65$).
     - **Typography & format:** Uses raw ASCII underscores (`p_hat_1`, `tau_c`), inconsistent arrow alignment, and lacks a 300-DPI PNG / vector PDF.
   - **In `visualization-recreation` (`figure01_architecture.py`):**
     - Logic, arrows, and math are correct, **EXCEPT** its `15.5 × 7.9 in` canvas uses `6.9–8.7 pt` math/body text (`ax.set_xlim(0, 16.8)`). When inserted at DOCX single-column width (`3.135 in`), text scales down by `3.135 / 15.5 = 0.20×` to **`1.4–1.8 pt`**, which is unreadable without zooming!
8. **Required Modifications:**
   - Adopt `visualization-recreation:figures/figure01_architecture.py` as the **logical template** (all 4 nodes + contract decomposability sub-gate + 5-branch piecewise formalism box + Eq. 7 + Section 4.3 callout).
   - **Compact canvas & enlarge typography:** Rebuild layout on a tighter **`11.0 × 6.2 in`** figure canvas (matching aspect ~1.77:1) with **`9.5–12.0 pt` box headers, `8.5–10.0 pt` body/formula text, and `11–12 pt` concise title**, AND flag in `build_docx.py` / layout notes that Fig. 1 should either render full-page-width (`6.3 in`) in DOCX or maintain readable high-contrast typography at compact zoom.
   - **Clarify threshold note in formalism panel:** Keep $\tau_d = 0.45$, $\tau_c = 0.65$ (legacy/default) while noting `(per-family nested CV τ_{c,f} in HARP-v3)`.
   - **Fix `HYBRID` arrow clarity:** Ensure `HYBRID` visually distinguishes between passing $\hat{p}_1 \ge \tau_c$ (composite S1+S2 output) and failing $\hat{p}_1 < \tau_c$ (escalating to S2 per Sec. 4.3), or clearly includes a small return/escalation connector or unambiguous internal gate badge.
   - **Clean title separation:** Remove `"Fig. 1 Decision flow of HARP..."` embedded subtitle from inside the graphic so it does not duplicate the Word/LaTeX caption below.
9. **Publication-Quality Design Requirements:**
   - Palette from Section 1.3 (`#EFF6FF`/`#2563EB` gates, `#ECFDF5`/`#059669` System-1, `#F1F5F9`/`#334155` System-2 direct, `#FEF2F2`/`#DC2626` System-2 after deferral, `#FFFBEB`/`#D97706` Hybrid, `#FAFAFA` dashed formalism panel).
   - Orthogonal/straight non-crossing arrows (`FancyArrowPatch`, `zorder=4`) with crisp white halo `bbox` around `"YES"`/`"NO"` edge labels.
   - Export both 300-DPI PNG and TrueType vector PDF (`pdf.fonttype=42`).
10. **Numerical & Scientific Validation Criteria:**
    - Piecewise equation must display **all 5 mutually exclusive and exhaustive branches**:
      1. $\mathrm{HYBRID}$ if $A(z,\kappa)=0 \land D(\kappa)=1 \land \hat{p}_1(z)\ge\tau_c$
      2. $\mathrm{S2}$ (hybrid escalation, Sec. 4.3) if $A(z,\kappa)=0 \land D(\kappa)=1 \land \hat{p}_1(z)<\tau_c$
      3. $\mathrm{S2}$ (direct monolithic) if $A(z,\kappa)=0 \land D(\kappa)=0$
      4. $\mathrm{S1}$ if $A(z,\kappa)=1 \land \hat{d}(z)\le\tau_d \land \hat{p}_1(z)\ge\tau_c$
      5. $\mathrm{S2}$ otherwise ($\hat{d}(z) > \tau_d$ direct, or $A=1 \land \hat{d}\le\tau_d \land \hat{p}_1<\tau_c$ cascade deferral).
    - Verify zero synthetic data, zero arrow/box overlaps via visual check at target print size, exact Eq. 7 coefficients (`0.18, 0.20, 0.15, 0.10`), and exact thresholds (`\tau_d=0.45`, `\tau_c=0.65`).

---

### Figure 2 — System-1 Reliability and Calibration Diagram

1. **Manuscript Figure Number & Verbatim Caption:**
   - **Figure 2** (`paper_src.md` L263): *"Reliability of the frozen System-1 confidence on the 243 held-out items, ten equal-width bins; marker size shows bin count. Measured."*
2. **Scientific Purpose in Manuscript:**
   - Appears in Section 7.3 (`Calibration and confidence`, Table 4 narrative) to demonstrate that dev-trained OOF-calibrated System-1 probabilities across the 6 task families remain reasonably calibrated out-of-sample on the 243 held-out items (`ECE = 0.0484`, `Brier = 0.1907`, with expected slight degradation at mid-confidence `0.4–0.5` where `acc = 0.286` vs `conf = 0.434`, and empty `[0.2, 0.3)` bin).
3. **Existing Script(s):**
   - `master`: `figure_scripts/fig_v3.py` (`plot_reliability`, L12–43). Also exploratory per-family breakdown `analysis_v4_resolved.py` (`fig04_reliability_by_family`).
   - `visualization-recreation`: `figures/figure02_calibration.py` (419 lines; reads `figure02_calibration_data.csv` — ⚠️ **current run!**).
4. **Exact Authoritative Source Data & Backing CSV(s):**
   - **Summary Check:** `original_logs/route_v3.json["_calibration"]` & `"R1 always-S1"`; `original_logs/s1_selection.json`.
   - **Item-Level Data (Critical Discovery):** `original_logs/route_v3_rows.jsonl` does not serialize `s1_conf`, **however `generated_outputs/csv_v4_resolved/heldout_item_table.csv` (243 rows, columns `id, family, s1_conf, s1_correct, ...`) preserves the exact original-run item-level predictions**. Python verification directly against `heldout_item_table.csv` reproduces `ECE = 0.0484`, `Brier = 0.1907`, `S1 acc = 110/243 = 0.4527`, and all 9 non-empty bin triples identically.
   - *(Optional reproducibility cache)*: Export `figure02_calibration_data_canonical.csv` (`item_id, family, s1_conf, s1_correct`) directly from `heldout_item_table.csv` so **zero** re-fitting of `s1_v3.py` is ever triggered.
5. **Existing PNG / PDF Outputs:**
   - `master`: `generated_outputs/figures_v3/v3_fig_reliability.png` (`48,630 B`, `840×720 px`, `200 DPI`, no PDF) -> DOCX `image2.png`.
   - `visualization-recreation`: `figures/figure02_calibration_current_run.{png,pdf}` (`317,520 B` PNG, `2418×2042 px`, `300 DPI`; `57,933 B` PDF) + `figure02_calibration_data.csv` (**current run!**).
6. **Provenance / Run Identification:**
   - **Original Preserved Run (`original_logs/`):** `sentiment` model = `NB-count`, `R1 acc = 0.4527`, `ECE(10) = 0.0484`, `Brier = 0.1907`.
   - **Conflict to Avoid:** `visualization-recreation` uses `LR-tfidf-C3` (`ECE = 0.0373`, `Brier = 0.1899`, `acc = 0.4444`) — **DO NOT USE for manuscript Fig. 2**.
7. **Observed Visual & Scientific Deficiencies:**
   - **In existing `master` (`v3_fig_reliability.png`):**
     - **Clipped markers:** Axis spines fixed strictly at `[0.0, 1.0]` **slice markers in half** at $(0.759, 1.000, n=3)$, $(0.865, 1.000, n=1)$, and especially $(0.020, 0.000, n=35)$.
     - **Missing sample-size annotations & empty-bin note:** No $n_b$ count labels beside points (forcing readers to guess circle sizes ranging from `n=1` to `n=77`), no disclosure of empty `[0.2, 0.3)` bin, no size legend (`n=5, 25, 75`).
     - **Cluttered box styling:** Closed 4-spine box, no gridlines, raw `"ECE(10) = ..."` subtitle inside title area without Brier/N summary box, 200-DPI PNG only.
   - **In `visualization-recreation:figure02_calibration.py`:**
     - Clean visual grammar (scatter-only without blue connecting zig-zag line, `[-0.04, 1.04]` padded axes, alternating bin shading, size legend, summary box), **but hardcoded to Current Run** (`Logs/route_v3.json`, `LR-tfidf-C3` label offsets & warnings).
8. **Required Modifications:**
   - Adapt `figure02_calibration.py` to read canonical **`generated_outputs/csv_v4_resolved/heldout_item_table.csv`** (cross-verified against `original_logs/route_v3.json["_calibration"]` and `original_logs/route_v3_rows.jsonl`).
   - Keep **scatter markers only** (no connecting line between adjacent bins), marker area proportional to $n_b$, dashed $y=x$ perfect-calibration diagonal, and `[-0.05, 1.05]` axis padding so no marker clips.
   - Re-tune `n={count}` annotation offsets cleanly for **Original-Run coordinates**: specifically avoid collisions around `(0.759, 1.000, n=3)`, `(0.865, 1.000, n=1)`, `(0.973, 0.923, n=13)`, `(0.356, 0.409, n=44)`, `(0.434, 0.286, n=28)`, `(0.553, 0.532, n=77)`, `(0.669, 0.703, n=37)`, and `(0.020, 0.000, n=35)`.
   - Replace `visualization-recreation`'s `"CURRENT REPOSITORY RUN"` title/subtitle/footer with publication text (`System-1 Confidence Reliability Diagram` / subtle subtitle `243 held-out items; 10 equal-width bins; ECE = 0.0484, Brier = 0.1907` and clean inset metrics card showing `N = 243`, `10-bin ECE = 0.0484`, `Brier score = 0.1907`, `Empty bin: [0.2, 0.3)`).
9. **Publication-Quality Design Requirements:**
   - Compact nearly-square aspect **`6.2 × 5.6 in` at `300 DPI`** (`1:1` axis aspect ratio), base fonts `10–11 pt`, open top/right spines, dotted `#E5E7EB` grid, subtle `#F9FAFB` odd-bin vertical bands, marker palette `#2563EB` fill (`alpha=0.88`) with `#1E3A8A` edge. Export 300-DPI PNG + TrueType PDF.
10. **Numerical & Scientific Validation Criteria:**
    - Assert exact item count `N == 243`, all `s1_conf` finite in `[0.0, 1.0]`, strictly binary `s1_correct`, `sum(s1_correct) == 110` (`acc = 0.4527`), all 243 `(id, s1_correct)` match `original_logs/route_v3_rows.jsonl` (`R1 always-S1`).
    - Assert recomputed **ECE = `0.0484`** (exact to 4 d.p.), **Brier = `0.1907`** (exact to 4 d.p.), empty bin = `[0.2, 0.3)` (`n=0`), and all 9 non-empty `(mean_conf, emp_acc, n)` triples match `original_logs/route_v3.json["_calibration"]["bins_conf_acc_n"]`:
      - `[0.020, 0.000, 35]`, `[0.144, 0.200, 5]`, `[0.356, 0.409, 44]`, `[0.434, 0.286, 28]`, `[0.553, 0.532, 77]`, `[0.669, 0.703, 37]`, `[0.759, 1.000, 3]`, `[0.865, 1.000, 1]`, `[0.973, 0.923, 13]`.

---

### Figure 3 — Routed Accuracy versus S2 Share

1. **Manuscript Figure Number & Verbatim Caption:**
   - **Figure 3** (`paper_src.md` L299): *"Routed accuracy against S2 share on the 243 held-out items, with 95% bootstrap intervals (nested CV for thresholds). R0 always-S2; R1 always-S1; R5 global confidence threshold; H1 legacy HARP; H3 HARP-v3 per-family; H3d H3 with difficulty gate; ORC oracle, an upper bound and not a policy. Measured; no model calls in this figure."*
2. **Scientific Purpose in Manuscript:**
   - Core routing trade-off figure in Section 7.4 comparing all seven evaluated systems (`R0, R1, R5, H1, H3, H3d, ORC`) on escalation fraction (`S2 share`) versus routed accuracy with 95% bootstrap uncertainty, showing that adaptive policies (`H1, H3, H3d, R5`) save `7–19%` of S2 calls while staying statistically indistinguishable from `R0 always-S2` (`~84–86%`, above the `80%` target) and well below the unattainable `ORC` upper bound (`94.2%`).
3. **Existing Script(s):**
   - `master`: `figure_scripts/fig_v3.py` (`plot_frontier`, L45–81).
   - `visualization-recreation`: `figures/figure03_routing.py` (391 lines) + paired audit script/report `figure03_paired_validation.md` (⚠️ **current run!**).
4. **Exact Authoritative Source Data & Backing CSV(s):**
   - `original_logs/route_v3.json` (authoritative point estimates + `accuracy_ci95`), cross-checked against `original_logs/route_v3_rows.jsonl` (1,701 rows) and `original_logs/route_v3_paired.json` (paired diffs vs `R0`).
5. **Existing PNG / PDF Outputs:**
   - `master`: `generated_outputs/figures_v3/v3_fig_frontier.png` (`63,531 B`, `1240×720 px`, `200 DPI`, no PDF) -> DOCX `image3.png`.
   - `visualization-recreation`: `figures/figure03_routing_current_run.{png,pdf}` (`403,231 B` PNG, `2888×2068 px`, `300 DPI`; `64,100 B` PDF) + `figure03_routing_data_current_run.csv` (**current run!**).
6. **Provenance / Run Identification:**
   - **Original Preserved Run (`original_logs/`):** Canonical values matching Table 5 & Table 6 in `paper_src.md`. (`visualization-recreation` uses `Logs/route_v3.json` current run where `R1=0.4444, R5=0.8519, H3d s2=0.8724, ORC=0.9383`.)
7. **Observed Visual & Scientific Deficiencies:**
   - **In existing `master` (`v3_fig_frontier.png`):**
     - **Dense label & errorbar collision:** `H3` (`0.8807, 0.8477`) and `H3d` (`0.8848, 0.8519`) differ by only `0.0041` on the x-axis; their vertical errorbars overlap almost identically, and the `H3d` text label sits on top of `R5`/`H3d` errorbars.
     - **No zoomed inset:** Vast whitespace spans `x ∈ [0.10, 0.75]` while 5 of 7 policies are cramped into `x ∈ [0.80, 1.00]`, leaving fine differences unreadable.
     - **Weak non-policy distinction & legend:** `ORC` shares the same solid marker style as deployable policies; definitions are stuffed into a `6 pt` multi-line title rather than a legend; 200-DPI PNG only.
8. **Required Modifications:**
   - Port `visualization-recreation:figures/figure03_routing.py` architecture (main `[0,1]` scatter + dashed `0.80` target line + upper-left legend + hollow-diamond `ORC` + **zoomed inset in bottom-right empty space** via `inset_axes` + `mark_inset`) to read exclusively from **`original_logs/route_v3.json`** (and export `figure03_routing_data_canonical.csv`).
   - Recalibrate zoomed inset limits (`x ∈ [0.74, 1.022], y ∈ [0.775, 0.918]`) and **callout anchor coordinates for Canonical Original-Run positions**:
     - `H1`: `(0.8066, 0.8395)` (call out left)
     - `H3`: `(0.8807, 0.8477)` (call out lower-left cleanly away from `H3d` errorbar)
     - `H3d`: `(0.8848, 0.8519)` (call out upper-left)
     - `R5`: `(0.9300, 0.8601)` (call out upper-right)
     - `R0`: `(1.0000, 0.8436)` (call out lower-left of `1.00`)
   - Remove `"CURRENT REPOSITORY RUN"` banners/disclaimers; replace with clean academic title (`Routed Accuracy vs. System-2 Share`) and concise subtitle (`243 held-out items; nested 5-fold CV; vertical bars show 95% bootstrap CIs`); optionally retain a clean muted footnote stating *"No adaptive policy differs significantly from R0 (all paired 95% CIs include 0; McNemar p ≥ 0.219)."*
9. **Publication-Quality Design Requirements:**
   - Compact **`7.6 × 5.6 in` (`300 DPI`)** canvas with larger base typography (`10 pt` axis/tick labels, `8.5 pt` inset labels) so inset callouts remain legible when embedded in DOCX/PDF; open top/right spines; distinct markers (`R0`: square `#1E293B`, `R1`: up-triangle `#64748B`, `R5`: circle `#2563EB`, `H1`: plus `#D97706`, `H3`: down-triangle `#10B981`, `H3d`: filled circle `#0F766E`, `ORC`: hollow diamond `#E5E7EB`/`#4B5563` with dotted errorbar). Export 300-DPI PNG + TrueType vector PDF.
10. **Numerical & Scientific Validation Criteria:**
    - Assert `n == 243`, asymmetric errors `lower_error = acc - ci_lo >= 0`, `upper_error = ci_hi - acc >= 0`, and exact match to `original_logs/route_v3.json` (and Table 5):
      - `R0 always-S2`: `s2 = 1.0000`, `acc = 0.8436`, CI `[0.7984, 0.8889]` (`-0.0452 / +0.0453`)
      - `R1 always-S1`: `s2 = 0.0000`, `acc = 0.4527`, CI `[0.3909, 0.5144]` (`-0.0618 / +0.0617`)
      - `R5 global`: `s2 = 0.9300`, `acc = 0.8601`, CI `[0.8148, 0.9012]` (`-0.0453 / +0.0411`)
      - `H1 legacy HARP`: `s2 = 0.8066`, `acc = 0.8395`, CI `[0.7901, 0.8889]` (`-0.0494 / +0.0494`)
      - `H3 HARP-v3`: `s2 = 0.8807`, `acc = 0.8477`, CI `[0.8025, 0.8930]` (`-0.0452 / +0.0453`)
      - `H3d HARP-v3 + diff`: `s2 = 0.8848`, `acc = 0.8519`, CI `[0.8066, 0.8971]` (`-0.0453 / +0.0452`)
      - `ORC oracle`: `s2 = 0.5473`, `acc = 0.9424`, CI `[0.9136, 0.9712]` (`-0.0288 / +0.0288`)
    - Verify paired stats (`original_logs/route_v3_paired.json` & `RESULTS_VERIFICATION.csv`): `R5 - R0 = +1.65 pp [-0.41, +3.70]` (`p=0.219`), `H1 - R0 = -0.41 [-4.12, +3.29]` (`p=1.000`), `H3 - R0 = +0.41 [-2.47, +3.29]` (`p=1.000`), `H3d - R0 = +0.82 [-2.06, +3.70]` (`p=0.774`) — all intervals contain 0.

---

### Figure 4 — Per-Family Policy Accuracy

1. **Manuscript Figure Number & Verbatim Caption:**
   - **Figure 4** (`paper_src.md` L301): *"Per-family accuracy of the policies on the 243 held-out items. Measured; the factoid and math rows show the MCQ weakness of the typed model."*
2. **Scientific Purpose in Manuscript:**
   - Companion to Fig. 3 in Section 7.4 showing *where* System-1 succeeds vs fails across the six benchmark families (`intent`, `sentiment`, `nli`, `multihop`, `factoid`, `math`) and *which* adaptive policies recover accuracy or over-defer (`H1` hurting `sentiment` at `0.688` vs `H3`/`H3d` recovering to `0.812`, `H3d` fixing `H3`'s `multihop` dip from `0.873` back to `0.889`, `intent` rising to `0.903` above `R0`'s `0.774`, and S1 failing at `0.025` on 40-choice MCQ `factoid`).
3. **Existing Script(s):**
   - `master`: `figure_scripts/fig_v3.py` (`plot_per_family`, L84–113). (Unembedded v4 sibling: `analysis_v4_resolved.py` `fig08_per_family_performance`.)
   - `visualization-recreation`: None.
4. **Exact Authoritative Source Data & Backing CSV(s):**
   - `original_logs/route_v3.json["*"]["per_family_accuracy"]`, verified from `original_logs/route_v3_rows.jsonl` (exact integer fractions) and `original_logs/s1_selection.json["_audit"]["held_family_counts"]`. *(Note: existing `csv_v4_resolved/fig08_per_family.csv` only covers 4 series: `System-1, System-2, HARP full (H3d), R5 global`.)*
5. **Existing PNG / PDF Outputs:**
   - `master`: `generated_outputs/figures_v3/v3_fig_per_family.png` (`34,883 B`, `1400×640 px`, `200 DPI`, no PDF) -> DOCX `image4.png`.
   - *(Non-MS sibling)*: `generated_outputs/figures_v4_original/fig08_per_family_performance.{png,pdf}` (`66,202 B` PNG, `300 DPI`).
6. **Provenance / Run Identification:**
   - **Original Preserved Run (`original_logs/`).**
7. **Observed Visual & Scientific Deficiencies:**
   - **Severe omission of flagship policy `H3d` and `ORC`:** `fig_v3.py` (`v3_fig_per_family.png`) plots only 5 policies (`R0, R1, R5, H1, H3`), completely omitting **`H3d` (HARP-v3 + difficulty gate)**—the primary HARP policy discussed throughout Section 7.4—as well as **`ORC`**.
   - **Uninformative labels & styling:** X-axis lacks family sample counts (`n=31..63`) and clean capitalization (`Intent`, `Sentiment`, `NLI`, `Multihop`, `Factoid`, `Math`); lacks faint gridlines or value clarity; closes all 4 spines; 200-DPI PNG only.
8. **Required Modifications:**
   - **Include all 6 deployable policies** ordered logically (`R1 always-S1`, `H1 legacy`, `H3 per-family`, `H3d full HARP`, `R5 global`, `R0 always-S2`), plus **`ORC` upper bound** clearly differentiated (e.g., light hatched grey bar or horizontal dashed/diamond reference marker above each family cluster so `ORC` does not read as a deployable policy!).
   - Annotate x-axis labels with exact family sizes: `Intent (n=31)`, `Sentiment (n=32)`, `NLI (n=41)`, `Multihop (n=63)`, `Factoid (n=40)`, `Math (n=36)`.
   - Order families meaningfully (e.g., left-to-right matching Table 2–5: `Intent`, `Sentiment`, `NLI`, `Multihop`, `Factoid`, `Math`, highlighting the MCQ boundary or `Factoid (40-choice MCQ)`).
   - Add crisp horizontal dotted gridlines (`0.2, 0.4, 0.6, 0.8, 1.0`), light `0.80` dashed target reference, compact horizontal legend **above** the plot area, and optional subtle rotated/staggered bar value labels only if uncluttered (`H3d` vs `R0` highlighted; or switch to clean **multi-series Cleveland dot plot / lollipop + shaded IQR/CI** if 7 bars × 6 families = 42 bars looks dense!).
     - *Recommendation:* Either **7-series grouped bars on a wider `7.8 × 4.4 in` canvas with hatched `ORC` bar** OR **grouped vertical bars for the 6 deployable policies + diamond `ORC` markers overlaid cleanly above each group** — the diamond `ORC` overlay reduces visual bar clutter by 14% while making `ORC`'s "unattainable upper bound" role visually unmistakable! *(Confirm exact choice with authors in Section 6.)*
9. **Publication-Quality Design Requirements:**
   - Canvas **`7.8 × 4.4 in` (`300 DPI`)**, open top/right spines, exact shared policy palette from Section 1.3 (`R1` `#64748B`, `H1` `#D97706`, `H3` `#10B981`, `H3d` `#0F766E`, `R5` `#2563EB`, `R0` `#1E293B`, `ORC` diamond `#6B7280`), `y ∈ [0.0, 1.08]`, fonts `9.5–10.5 pt`, 300-DPI PNG + vector PDF + companion CSV `figure04_per_family_all_policies.csv`.
10. **Numerical & Scientific Validation Criteria:**
    - Exact accuracy verification across all 6 families ($N = 31+32+41+63+40+36 = 243$) from `original_logs/route_v3_rows.jsonl` & `route_v3.json`:
      - `intent (31)`: `R1=0.6774`, `H1=0.8710`, `H3=0.9032`, `H3d=0.9032`, `R5=0.9032`, `R0=0.7742`, `ORC=1.0000`
      - `sentiment (32)`: `R1=0.6875`, `H1=0.6875`, `H3=0.8125`, `H3d=0.8125`, `R5=0.8125`, `R0=0.8125`, `ORC=0.9688`
      - `nli (41)`: `R1=0.4634`, `H1=0.8780`, `H3=0.8293`, `H3d=0.8293`, `R5=0.8780`, `R0=0.8780`, `ORC=0.9268`
      - `multihop (63)`: `R1=0.5079`, `H1=0.8889`, `H3=0.8730`, `H3d=0.8889`, `R5=0.8889`, `R0=0.8889`, `ORC=0.9524`
      - `factoid (40)`: `R1=0.0250`, `H1=0.8750`, `H3=0.8750`, `H3d=0.8750`, `R5=0.8750`, `R0=0.8750`, `ORC=0.8750`
      - `math (36)`: `R1=0.4167`, `H1=0.7778`, `H3=0.7778`, `H3d=0.7778`, `R5=0.7778`, `R0=0.7778`, `ORC=0.9444`

---

### Figure 5 — Held-Out Accuracy by Source Dataset

1. **Manuscript Figure Number & Verbatim Caption:**
   - **Figure 5** (`paper_src.md` L330): *"Held-out accuracy by source dataset, with 95% bootstrap intervals, for System-1, System-2 and the full HARP policy (H3d). Measured. Sample sizes are in the axis labels; intervals for groups of 12 to 19 items are wide."*
2. **Scientific Purpose in Manuscript:**
   - Disaggregates `System-1 (R1)`, `System-2 (R0)`, and `HARP full (H3d)` across the 8 underlying source datasets in Section 7.5, highlighting both HARP's strongest complementary gain on `banking77` (`H3d = 0.895` > `S1 = 0.842` > `S2 = 0.632`) and the dataset provenance confound (native Category A datasets vs MCQ-reformatted Category D `triviaqa` and `gsm8k`).
3. **Existing Script(s):**
   - `master`: `figure_scripts/analysis_v4_resolved.py` (`fig02_accuracy_by_source`, matches `analysis_v4.py`).
4. **Exact Authoritative Source Data & Backing CSV(s):**
   - `generated_outputs/csv_v4_resolved/fig02_accuracy_by_source.csv` (24 rows), derived from `generated_outputs/csv_v4_resolved/heldout_item_table.csv` + `original_logs/route_v3_rows.jsonl` + `datasets/bench_v02_items_provenance.jsonl`.
5. **Existing PNG / PDF Outputs:**
   - `generated_outputs/figures_v4_original/fig02_accuracy_by_source.{png,pdf}` (`93,076 B` PNG, `2100×900 px`, `300 DPI`; `23,070 B` PDF) -> DOCX `image5.png`.
6. **Provenance / Run Identification:**
   - **Original Preserved Run (`original_logs/` / `csv_v4_resolved/`).** Exact item counts and accuracies verified against `route_v3_rows.jsonl`.
7. **Observed Visual & Scientific Deficiencies:**
   - **Provenance grouping missing in plot body:** The split between **Provenance Category A (`n=167` held-out: 6 native datasets)** and **Provenance Category D (`n=76` held-out: 2 MCQ-reformatted datasets `triviaqa`, `gsm8k`)** is only mentioned in tiny `6 pt` title prose rather than visually structured in the axis layout!
   - **Zero-height CI cap artifact & top boundary crowding:** `boolq` (`S2, H3d` = `1.000 [1.0, 1.0]`) and `clinc150` (`S2` = `1.000 [1.0, 1.0]`, `H3d` `ci_hi = 1.0`) sit flush near top frame limits with flat error caps atop `1.00` bars.
   - **Readability & palette cohesion:** Tiny `6 pt` wrapped title text, absent horizontal gridlines, no visual distinction between `H3d` (focal) and baselines (`S1`, `S2`), and legacy Seaborn colors (`#4C72B0, #DD8452, #55A868`) differing from Figs. 1–4.
8. **Required Modifications:**
   - Sort and group x-axis cleanly into **Category A (Native Classification / NLI / Yes-No, `n=167`)** vs **Category D (MCQ-Reformatted, `n=76`)** separated by a clean vertical dashed divider + subtle top group span labels (`"Category A: Native Benchmarks (n=167)"` vs `"Category D: MCQ-Reformatted (n=76)"`):
     - Left group (Cat A): `Banking77 (19)`, `CLINC150 (12)`, `SST-2 (32)`, `SNLI (41)`, `BoolQ (25)`, `StrategyQA (38)`.
     - Right group (Cat D): `TriviaQA (40)`, `GSM8K (36)`.
   - Adopt unified palette (`S1`: `#64748B`, `S2`: `#1E293B`, `H3d`: `#0F766E`), add subtle horizontal dotted gridlines (`0.2..1.0`), extend y-axis to `1.09` with top ticks `0.0..1.0` so `[1.0, 1.0]` tops and `ci_hi=1.0` caps have breathing room (skip empty zero-span cap bars when `ci_lo == ci_hi == 1.0` or render unobtrusively), place horizontal legend cleanly above plot, and remove the `6 pt` multi-line title.
9. **Publication-Quality Design Requirements:**
   - Canvas **`7.8 × 4.2 in` (`300 DPI`)**, open top/right spines, `8.5–10 pt` legible labels, 300-DPI PNG + TrueType vector PDF.
10. **Numerical & Scientific Validation Criteria:**
    - Exact verification against `heldout_item_table.csv` + `route_v3_rows.jsonl` (`sum(n) == 243`; Cat A = `167`, Cat D = `76`):
      - `banking77 (19, Cat A, intent)`: `S1=0.8421 (16/19)`, `S2=0.6316 (12/19)`, `H3d=0.8947 (17/19)`
      - `clinc150 (12, Cat A, intent)`: `S1=0.4167 (5/12)`, `S2=1.0000 (12/12)`, `H3d=0.9167 (11/12)`
      - `sst2 (32, Cat A, sentiment)`: `S1=0.6875 (22/32)`, `S2=0.8125 (26/32)`, `H3d=0.8125 (26/32)`
      - `snli (41, Cat A, nli)`: `S1=0.4634 (19/41)`, `S2=0.8780 (36/41)`, `H3d=0.8293 (34/41)`
      - `boolq (25, Cat A, multihop)`: `S1=0.5200 (13/25)`, `S2=1.0000 (25/25)`, `H3d=1.0000 (25/25)`
      - `strategyqa (38, Cat A, multihop)`: `S1=0.5000 (19/38)`, `S2=0.8158 (31/38)`, `H3d=0.8158 (31/38)`
      - `triviaqa (40, Cat D, factoid)`: `S1=0.0250 (1/40)`, `S2=0.8750 (35/40)`, `H3d=0.8750 (35/40)`
      - `gsm8k (36, Cat D, math)`: `S1=0.4167 (15/36)`, `S2=0.7778 (28/36)`, `H3d=0.7778 (28/36)`
    - Check all bootstrap CIs match `fig02_accuracy_by_source.csv` (and document exact seed/method in script docstring).

---

### Figure 6 — Cost versus Accuracy & Pareto Frontier

1. **Manuscript Figure Number & Verbatim Caption:**
   - **Figure 6** (`paper_src.md` L332): *"Cost versus accuracy for each policy with 95% intervals. The dashed line is the Pareto frontier over policies. The oracle (grey) is an unattainable reference. Cost is the S2 price-table estimate; S1 is local and costs zero. Measured."*
2. **Scientific Purpose in Manuscript:**
   - Translates routing escalation share (Fig. 3) into estimated USD API spend per 1,000 queries (`$0.25/1M in, $1.50/1M out` list-price counterfactual, local S1 = `$0`, failed HTTP 503 calls = `$0`), demonstrating that deployable policies `R1, H1, H3, H3d, R5` lie on the empirical Pareto frontier while `R0` (`$0.02150, 0.8436`) is dominated in point estimate by `H3d` (`$0.01805, 0.8519`, −16% cost) and `R5` (`$0.01932, 0.8601`).
3. **Existing Script(s):**
   - `master`: `figure_scripts/analysis_v4_resolved.py` (`fig03_cost_accuracy_pareto`, matches `analysis_v4.py`).
4. **Exact Authoritative Source Data & Backing CSV(s):**
   - `generated_outputs/csv_v4_resolved/fig03_cost_accuracy.csv` (7 rows), directly sourced from `original_logs/route_v3.json` (`cost_per_1k_usd`, `accuracy`, `accuracy_ci95`, `s2_share`).
5. **Existing PNG / PDF Outputs:**
   - `generated_outputs/figures_v4_original/fig03_cost_accuracy_pareto.{png,pdf}` (`96,131 B` PNG, `1620×1020 px`, `300 DPI`; `20,387 B` PDF) -> DOCX `image6.png`.
6. **Provenance / Run Identification:**
   - **Original Preserved Run (`original_logs/` / `csv_v4_resolved/`).**
7. **Observed Visual & Scientific Deficiencies:**
   - **Severe `H3` / `H3d` point & label overlap:** `H3` (`$0.01800, 0.8477`) and `H3d` (`$0.01805, 0.8519`) differ by only **`$0.00005/1k`** on the full `$0.000–$0.023` x-axis; markers visually coalesce into one dot, vertical CIs overprint, and text annotations collide (`H3`/`H3d`/`H1`/`R5` crowded right side).
   - **Missing zoomed cluster inset:** Mirroring Fig. 3's empty space, the large blank lower-right region (`x ∈ [0.005, 0.022], y ∈ [0.35, 0.77]`) is unused instead of hosting a high-resolution zoomed inset of `[0.0165, 0.0223] × [0.775, 0.918]`.
   - **Cluttered `6 pt` title & misleading diagonal Pareto jump:** Long prose title duplicates pricing disclaimers, and a straight diagonal dashed line across empty `$0.000 -> $0.01745` looks superficially like an achievable continuous trade-off curve (better styled lightly or with subtle annotation *"convex/step frontier over evaluated policies"*).
8. **Required Modifications:**
   - Add a clean **zoomed cluster inset** (`inset_axes` + `mark_inset`) covering `x ∈ [$0.0166, $0.0224], y ∈ [0.775, 0.915]` placed in the open bottom-right quadrant, cleanly calling out all five active/baseline policies (`H1`, `H3`, `H3d`, `R5`, `R0`) with non-overlapping callout lines, **exact cost + accuracy labels**, and an explicit muted indicator on `R0` showing Pareto domination (`higher cost, lower pt acc vs H3d/R5`).
   - Distinguish `ORC` (`$0.01138, 0.9424`) with hollow diamond `#E5E7EB` + dotted CI + callout `"ORC (unattainable upper bound)"`.
   - Add explicit unit clarity on x-axis (`Estimated S2 API Cost per 1,000 Decisions (USD, counterfactual list price)`), compact upper-left policy legend, clean dotted gridlines, and 1-line bold title + concise subtitle.
9. **Publication-Quality Design Requirements:**
   - Canvas **`7.4 × 5.2 in` (`300 DPI`)**, open top/right spines, exact shared colors/markers matching Fig. 3 (`R0, R1, R5, H1, H3, H3d, ORC`) so visual encoding is identical across Figs. 3 and 6. Export 300-DPI PNG + TrueType vector PDF.
10. **Numerical & Scientific Validation Criteria:**
    - Assert exact match to `fig03_cost_accuracy.csv` & `original_logs/route_v3.json`:
      - `R1`: cost `$0.00000`, acc `0.4527 [0.3909, 0.5144]`
      - `H1`: cost `$0.01745`, acc `0.8395 [0.7901, 0.8889]`
      - `H3`: cost `$0.01800`, acc `0.8477 [0.8025, 0.8930]`
      - `H3d`: cost `$0.01805`, acc `0.8519 [0.8066, 0.8971]`
      - `R5`: cost `$0.01932`, acc `0.8601 [0.8148, 0.9012]`
      - `R0`: cost `$0.02150`, acc `0.8436 [0.7984, 0.8889]` (Pareto-dominated)
      - `ORC`: cost `$0.01138`, acc `0.9424 [0.9136, 0.9712]` (excluded from deployable Pareto frontier calculation!)
    - Assert deployable Pareto frontier set (increasing cost, strictly increasing accuracy): **`[R1, H1, H3, H3d, R5]`** (`R0` strictly excluded).

---

### Figure 7 — Bootstrap Uncertainty & Paired Differences

1. **Manuscript Figure Number & Verbatim Caption:**
   - **Figure 7** (`paper_src.md` L334): *"Bootstrap uncertainty: left, distributions of accuracy under resampling of the 243 held-out items (2,000 resamples); right, paired differences against always-S2 (points; 5,000 resamples). The intervals match Tables 5 and 6. Measured."*
2. **Scientific Purpose in Manuscript:**
   - Visually confirms the central statistical finding of Section 7.4 / Tables 5–6: although `H3d` (`0.852`) and `R5` (`0.860`) achieve slightly higher sample accuracies than `always-S2 (R0)` (`0.844`), their marginal accuracy distributions largely overlap (left panel) and **all paired 95% confidence intervals against `always-S2` include 0** (right panel: `H3d - R0 = +0.82 [-2.06, +3.70]`, `H3 - R0 = +0.41 [-2.47, +3.29]`, `R5 - R0 = +1.65 [-0.41, +3.70]` percentage points).
3. **Existing Script(s):**
   - `master`: `figure_scripts/analysis_v4_resolved.py` (`fig10_bootstrap_uncertainty`, which superseded buggy `analysis_v4.py`).
4. **Exact Authoritative Source Data & Backing CSV(s):**
   - `original_logs/route_v3_rows.jsonl` (item-level correctness for exact 2,000/5,000 resamples matching `route_v3.py` `random.Random(0)` / `paired_diff.py` convention), verified against `original_logs/route_v3.json`, `original_logs/route_v3_paired.json`, and **`generated_outputs/csv_v4_resolved/fig10_bootstrap.csv`**.
   - ⚠️ **Data Hygiene Warning:** `generated_outputs/csv_v4/fig10_bootstrap.csv` AND **`reports/final_manuscript/TABLES/fig10_bootstrap.csv` STILL CONTAIN STALE PRE-RESOLUTION NUMBERS** (`always-S2 CI [0.7942, 0.8889]`, `H3d CI [0.8066, 0.893]`, `R5 diff CI [0.0, 3.7]`). Never read `TABLES/fig10_bootstrap.csv` or `csv_v4/`; read only `csv_v4_resolved/` + `original_logs/`.
5. **Existing PNG / PDF Outputs:**
   - **Active (in DOCX `image7.png`):** `generated_outputs/figures_v4_resolved/fig10_bootstrap_uncertainty.{png,pdf}` (`111,677 B` PNG, `2160×840 px`, `300 DPI`; `25,456 B` PDF).
   - *(Stale backup to keep archived, never use)*: `generated_outputs/figures_v4_original/fig10_bootstrap_uncertainty.{png,pdf}` (`104,756 B`, SHA `f28e9183`).
6. **Provenance / Run Identification:**
   - **Original Preserved Run (`original_logs/` + `csv_v4_resolved/`).** Exact agreement with manuscript Tables 5 & 6.
7. **Observed Visual & Scientific Deficiencies:**
   - **Muddy 3-way overlapping histogram bars:** Both panels plot 3 filled histograms (`alpha=0.5`, 40 bins) layered atop one another; color mixing produces dark brown/olive mud (`always-S2` vs `H3d` nearly indistinguishable).
   - **Discrete $1/243$ lattice teeth:** Because held-out sample size is $N=243$, bootstrap means and paired diffs fall strictly on multiples of $1/243 \approx 0.4115\%$ (`0.4115 pp`). Fixed 40-bin histograms cause severe bin-aliasing spikes and empty tooth gaps (`R5 - R0` shoots up to `y=1100` while adjacent bins drop near zero).
   - **Legend overlaps data spike:** In `figures_v4_resolved/fig10_bootstrap_uncertainty.png` right panel, the green `R5` spike collides into the legend box (`bbox`), reducing legibility.
   - **Unclear 95% CI intervals on distribution curves:** Quantitative CIs (`[0.798, 0.889]`, `[-2.06, +3.70]`) are not drawn as explicit horizontal whisker intervals with point markers, forcing visual estimation from jagged bars.
8. **Required Modifications:**
   - Retain **exact resampling distributions** (2,000 draws left; 5,000 paired draws right, `random.Random(0)` matching Tables 5–6), **AND replace muddy overlapping bar fills with one of two clean academic encodings**:
     - **Recommended Encoding (Stacked Ridgeline / Smoothed KDE + Bottom Forest CI Whiskers):** Keep a clean 2-panel side-by-side canvas:
       - **Left (`2,000` bootstrap resamples):** Clean **unfilled / lightly-tinted (`alpha=0.14`) step/KDE density curves** (`lw=2.0`) for `always-S2 (R0)`, `HARP full (H3d)`, and `R5 global`, paired with three clean **stacked horizontal 95% CI bars + point markers** along the upper or lower band (`mean [ci_lo, ci_hi]`) so exact Tables 5 numbers are immediately readable with zero muddiness.
       - **Right (`5,000` paired resamples vs `always-S2`):** Discrete PMF/KDE curves OR **clean vertical-aligned forest-interval + miniature distribution strip (half-violin / raincloud / KDE ridges)** for `H3d - R0`, `H3 - R0`, and `R5 - R0`, anchored by a prominent dashed vertical `0.0 pp (no difference)` line clearly showing all three 95% paired intervals crossing zero!
   - Place shared or well-spaced legends completely outside/above peak data zones (zero legend collision). Remove verbose `6 pt` wrapped title.
9. **Publication-Quality Design Requirements:**
   - Canvas **`8.2 × 3.8 in` (`300 DPI`)**, consistent palette (`always-S2`: `#1E293B`, `H3d`: `#0F766E`, `H3`: `#10B981`, `R5`: `#2563EB`), open top/right spines, `9–10 pt` fonts, 300-DPI PNG + TrueType vector PDF.
10. **Numerical & Scientific Validation Criteria:**
    - Exact match to `csv_v4_resolved/fig10_bootstrap.csv`, `original_logs/route_v3.json`, `original_logs/route_v3_paired.json`, and Tables 5–6:
      - **Left panel (`B = 2,000`):**
        - `always-S2 (R0)`: `0.8436`, 95% CI `[0.7984, 0.8889]` (`205/243`)
        - `HARP full (H3d)`: `0.8519`, 95% CI `[0.8066, 0.8971]` (`207/243`)
        - `R5 global`: `0.8601`, 95% CI `[0.8148, 0.9012]` (`209/243`)
      - **Right panel (`B = 5,000` paired vs `R0`):**
        - `H3d - R0`: `+0.82 pp`, 95% CI `[-2.06, +3.70]` (McNemar exact `p = 0.774`)
        - `H3 - R0`: `+0.41 pp`, 95% CI `[-2.47, +3.29]` (`p = 1.000`)
        - `R5 - R0`: `+1.65 pp`, 95% CI `[-0.41, +3.70]` (`p = 0.219`) — strictly confirm lower CI bound is `-0.41`, NOT stale `0.0`!

---

### Figure 8 — Failure Counts and Unmeasured Error Categories

1. **Manuscript Figure Number & Verbatim Caption:**
   - **Figure 8** (`paper_src.md` L354): *"Failure counts from recorded observations on the 243 held-out items, with feasibility violations counted over 729 contract rows. Rows marked not measured have no observations. Measured."*
2. **Scientific Purpose in Manuscript:**
   - Summarizes Section 7.6 error taxonomy: standalone System-1 (`133/243`) and System-2 (`38/243`, including `12` HTTP 503 API errors) errors, routed `HARP full (H3d)` error modes (`5` missed escalations, `87` unnecessary escalations, `31` S2 errors on routed-S2 items), offline counterfactual contract violations if admissibility were removed (`56/729` rows), and transparent acknowledgment of two unmeasured categories (`out-of-domain`, `hybrid seam`).
3. **Existing Script(s):**
   - `master`: `figure_scripts/analysis_v4_resolved.py` (`fig11_failure_analysis`, matches `analysis_v4.py`). Also offline check script `figure_scripts/violations_offline.py`.
4. **Exact Authoritative Source Data & Backing CSV(s):**
   - `generated_outputs/csv_v4_resolved/fig11_failure_counts.csv` (9 rows), derived from `original_logs/route_v3_rows.jsonl`, `generated_outputs/csv_v4_resolved/heldout_item_table.csv`, and `generated_outputs/analysis/violations_offline.json`.
5. **Existing PNG / PDF Outputs:**
   - `generated_outputs/figures_v4_original/fig11_failure_analysis.{png,pdf}` (`121,799 B` PNG, `1800×960 px`, `300 DPI`; `18,107 B` PDF) -> DOCX `image8.png`.
6. **Provenance / Run Identification:**
   - **Original Preserved Run (`original_logs/` + `csv_v4_resolved/` + `violations_offline.json`).**
7. **Observed Visual & Scientific Deficiencies:**
   - **Denominator conflation on a shared ungrouped axis:** Rows 1–6 count **items out of `243`** (with overlapping subsets: `12 ⊂ 38`; `87 = 70 S2-right + 17 S2-wrong`, overlapping `31` S2-wrong!), whereas row 7 counts **contract rows out of `729`** (`28 × 2 = 56`), and rows 8–9 are **unmeasured (`N/A`)**. Plotting all 9 bars identically invites false apples-to-apples summation or denominator confusion (`56 / 243` vs `56 / 729`).
   - **Cramped right-aligned title:** Existing right-aligned `6 pt` title crowds near the right margin and duplicates the caption.
8. **Required Modifications:**
   - Keep all 9 rows from `fig11_failure_counts.csv` in clear top-to-bottom order, **adding clean subtle horizontal section dividers and muted right/left denominator group tags**:
     - *Group A — Standalone Model Errors (`N = 243 items`)*: Wrong S1 (`133`, `54.7%`), Wrong S2 (`38`, `15.6%`; annotated *includes 12 HTTP 503s*), S2 HTTP 503 failures (`12`, `4.9%`).
     - *Group B — HARP Full (`H3d`) Routing Outcomes (`N = 243 items`)*: Unnecessary escalations (`87`, `35.8%`; *S1 was right*), S2 wrong on routed-S2 items (`31`, `12.8%`), Missed escalations (`5`, `2.1%`; *routed to S1, S1 wrong*). *(Optional subtle note: `5 + 31 = 36` total H3d errors; 17 overlap between `87` and `31`.)*
     - *Group C — Counterfactual Contract Violations (`729 contract rows` = 243 × 3)*: Feasibility violations if admissibility removed (`56`, `7.7% of 729`; *H3d with gate active = 0*).
     - *Group D — Unmeasured Categories*: `Out-of-domain errors` and `Hybrid seam errors`, styled distinctly with light gray dashed placeholder badge **`Not measured (no held-out OOD/hybrid observations)`**.
   - Remove right-aligned `6 pt` wrapped prose title; use clean centered/left-aligned 1-line title + crisp bar value annotations (`count (% of denom)`).
9. **Publication-Quality Design Requirements:**
   - Canvas **`7.4 × 4.6 in` (`300 DPI`)**, open top/right spines, restrained categorical shading (muted slate for standalone, teal/amber for `H3d` subsets, vermilion accent `#B91C1C` for counterfactual violations/503s, muted grey for unmeasured), `x ∈ [0, 165]` to fit inline percentage tags without crowding, 300-DPI PNG + TrueType vector PDF.
10. **Numerical & Scientific Validation Criteria:**
    - Assert exact integer match to `fig11_failure_counts.csv` AND recompute directly from `original_logs/route_v3_rows.jsonl`:
      - `wrong System-1 answers (all items)` == **`133`** (`243 - 110`)
      - `wrong System-2 answers (all items)` == **`38`** (`243 - 205`)
      - `System-2 HTTP 503 failures` == **`12`** (`heldout_item_table.csv` `s2_error == 1`)
      - `HARP full: missed escalations` == **`5`** (`H3d` `route=='S1' & not correct`)
      - `HARP full: unnecessary escalations` == **`87`** (`H3d` `route=='S2' & s1_correct`)
      - `HARP full: S2 wrong on routed-S2 items` == **`31`** (`H3d` `route=='S2' & not correct`; verify `5 + 31 == 36` total errors, `207/243 = 0.8519`)
      - `feasibility violations, no admissibility gate (rows)` == **`56`** (`28` H3d S1-routed items × `2` non-label contracts; `56/729 = 0.0768`; compare `violations_offline.json` `R5 = 94/729`, `R1 = 486/729`, `HARP = 0`)
      - `out-of-domain errors` & `hybrid seam errors` == empty/`NaN` (not measured).

---

### Figure 9 — HARP Component Ablation

1. **Manuscript Figure Number & Verbatim Caption:**
   - **Figure 9** (`paper_src.md` L358): *"HARP ablation on the 243 held-out items: routed accuracy and S2 share for the full policy, variants with one component removed, and the difficulty-only rule. Feasibility violations are offline counts over the three contracts. Measured."*
2. **Scientific Purpose in Manuscript:**
   - Concludes Section 7.6 (`Ablation`) by isolating the contribution of each architectural component in `H3d`: removing difficulty gate (`H3`: `0.852 -> 0.848` acc, `0.885 -> 0.881` S2 share), replacing per-family thresholds with global (`R5`: `0.860` acc at `0.930` S2 share, **but `12.9%` (`94/729`) feasibility violations**), legacy fixed thresholds (`H1`: `0.840` acc, `0.807` S2 share), removing confidence gate (`0.490` acc catastrophe despite `0.193` S2 share), and removing admissibility gate (`0.852` label-only accuracy unchanged, **but `7.7%` (`56/729`) contract feasibility violations**).
3. **Existing Script(s):**
   - `master`: `figure_scripts/analysis_v4_resolved.py` (`fig12_ablation`, matches `analysis_v4.py`).
4. **Exact Authoritative Source Data & Backing CSV(s):**
   - `generated_outputs/csv_v4_resolved/fig12_ablation.csv` (6 rows), backed by `original_logs/route_v3.json`, `generated_outputs/analysis/violations_offline.json`, and `heldout_item_table.csv` (counterfactual difficulty-only check: `d <= 0.45 -> S1` gives `47/243 = 0.1934` S2 share, `119/243 = 0.4897` accuracy).
5. **Existing PNG / PDF Outputs:**
   - `generated_outputs/figures_v4_original/fig12_ablation.{png,pdf}` (`107,158 B` PNG, `1980×900 px`, `300 DPI`; `21,062 B` PDF) -> DOCX `image9.png`.
6. **Provenance / Run Identification:**
   - **Original Preserved Run (`original_logs/` + `csv_v4_resolved/` + `violations_offline.json`).**
7. **Observed Visual & Scientific Deficiencies (CRITICAL — Most Damaged Plot in Current Suite):**
   - **Title Clipped Past Right Canvas Edge:** Top title line literally truncates mid-word (`"...Violations are offline counts over three cont"`, losing `"racts."`!) in the delivered DOCX image.
   - **Legend Overlaps Bottom Data Bar:** Bottom-right legend (`Routed accuracy` / `S2 share`) collides directly over the orange `0.885` bar of `"Without admissibility gate"`.
   - **Invisible White-on-White Text:** On `"Without confidence gate"`, the orange bar ends at `0.193`, yet white overlay text `"violations: 0 (typed gate active)"` starts inside the bar and spills across pure white space, turning `"lations: 0 (typed gate active)"` white-on-white and nearly invisible!
   - **Low-contrast bar text:** White violation labels overlaid across `#DD8452` orange bars clutter the numeric story and fail WCAG contrast standards.
8. **Required Modifications (Full Layout Redesign):**
   - **Redesign into a synchronized two-column panel layout** (`gridspec`, `width_ratios=[2.4, 1.35]`, shared y-axis of 6 variants):
     - **Panel A (Left — Performance & Cost Trade-Off):** Clean grouped horizontal bars for **Routed Accuracy** (`#1E293B` / `#0F766E`) and **S2 Share** (`#D97706` / `#64748B`), `x ∈ [0.0, 1.08]`, crisp **dark `#1F2937` numeric labels (`0.852`, `0.885`, ...)** positioned strictly **outside to the right of every bar** (`x_bar + 0.015`). Highlight row 1 (`Full HARP`) cleanly.
     - **Panel B (Right — Contract Safety / Feasibility Violations over `729` rows):** Dedicated aligned horizontal bar / status strip (`0%–16%`) showing exact violation rate & row count in dark legible text:
       - Safe zero bars (`0.0% (0/729)` — subtle emerald pill/tick `"0 violations (admissibility active)"`) for Full HARP, Without difficulty gate, Legacy HARP, Without confidence gate.
       - Red alert bars (`#DC2626` / `#B91C1C`) for `Without admissibility gate` (**`7.7% (56/729)`**) and `Global threshold (R5)` (**`12.9% (94/729)`**).
   - **Legend & Title Hygiene:** Place Panel A's 2-item legend horizontally **above** the axes (`loc="lower left", bbox_to_anchor=(0.0, 1.02)`), and use a concise 1-line figure title (`HARP Component Ablation (N = 243 Held-Out Items)`) well inside margins — guaranteeing zero clipping, zero overlaps, and zero unreadable text.
9. **Publication-Quality Design Requirements:**
   - Canvas **`8.4 × 4.4 in` (`300 DPI`)**, open top/right spines on both panels, minimum `8.5–9.5 pt` annotations, shared colors consistent with Section 1.3, 300-DPI PNG + TrueType vector PDF.
10. **Numerical & Scientific Validation Criteria:**
    - Assert exact match to `fig12_ablation.csv`, `original_logs/route_v3.json`, `violations_offline.json`, and `heldout_item_table.csv`:
      1. `Full HARP (H3d)`: `acc = 0.8519 (207/243)`, `s2 = 0.8848 (215/243)`, violations = `0 / 729 (0.0%)`
      2. `Without difficulty gate (H3)`: `acc = 0.8477 (206/243)`, `s2 = 0.8807 (214/243)`, violations = `0 / 729 (0.0%)`
      3. `Global threshold (R5)`: `acc = 0.8601 (209/243)`, `s2 = 0.9300 (226/243)`, violations = `94 / 729 (12.89% -> 0.129)`
      4. `Legacy HARP (H1)`: `acc = 0.8395 (204/243)`, `s2 = 0.8066 (196/243)`, violations = `0 / 729 (0.0%)`
      5. `Without confidence gate (d<=0.45 + A=1)`: `acc = 0.4897 (119/243)`, `s2 = 0.1934 (47/243)`, violations = `0 / 729 (0.0%)`
      6. `Without admissibility gate (label-only counterfactual)`: `acc = 0.8519`, `s2 = 0.8848`, violations = `56 / 729 (7.68% -> 0.077)`

---

## 4. End-to-End Source-Data Mapping

| Authoritative File (`master` repo path) | Role & Verification Status | Directly Consumed By MS Figures | Conflicts / Alternatives to Guard Against |
| :--- | :--- | :--- | :--- |
| *(None — Schematic)* | Section 4.1–4.3, Eq. 7 (`0.18, 0.20, 0.15, 0.10`), Eq. 8, `τ_d=0.45, τ_c=0.65` | **Fig. 1** | Legacy `make_figures.py` omitted Sec. 4.3 hybrid S2 gate & arrows; `paper_src.md` L158 Eq. 8 prose needs alignment check |
| `original_logs/route_v3.json` | Verified canonical policy metrics, 95% CIs, per-family acc, cost, ECE (`0.0484`), Brier (`0.1907`), 9 bin triples | **Figs. 2, 3, 4, 6, 9** | ⚠️ `visualization-recreation:Logs/route_v3.json` (`LR-tfidf-C3`, ECE `0.0373`, R5 `0.8519`) is current run — DO NOT USE |
| `original_logs/route_v3_rows.jsonl` | Verified 1,701 item×policy records (7 policies × 243 items) | **Figs. 2, 3, 4, 5, 7, 8** | ⚠️ `visualization-recreation:Logs/route_v3_rows.jsonl` is current run — DO NOT USE |
| `original_logs/route_v3_paired.json` | Verified paired bootstrap diffs (`R1, R5, H3, H3d, H1` vs `R0`) | **Figs. 3, 7** | `generated_outputs/csv_v4/fig10_bootstrap.csv` & `TABLES/fig10_bootstrap.csv` have stale `R5 [0.0, 3.7]` — DO NOT USE |
| `original_logs/s1_selection.json` | Verified dev selection (`NB-count` for sentiment, `n=3119` dev, `n=243` held-out family counts) | **Figs. 2, 4** | ⚠️ `visualization-recreation:Logs/s1_selection.json` selects `LR-tfidf-C3` — DO NOT USE |
| `generated_outputs/csv_v4_resolved/heldout_item_table.csv` | **CRITICAL:** 243 canonical items incl. `s1_conf, s1_correct, s2_correct, s2_error, src, category, d`; exact match to `route_v3.json` | **Figs. 2, 5, 8, 9** | Identical SHA (`bf44be30907e`) to `csv_v4/`; note `visualization-recreation:figure02_calibration_data.csv` is current run |
| `generated_outputs/csv_v4_resolved/fig02_accuracy_by_source.csv` | Verified 24 rows (3 systems × 8 source datasets) | **Fig. 5** | Identical across `csv_v4/` and `csv_v4_resolved/` |
| `generated_outputs/csv_v4_resolved/fig03_cost_accuracy.csv` | Verified 7 policy cost/accuracy rows matching `route_v3.json` | **Fig. 6** | Identical across `csv_v4/` and `csv_v4_resolved/` |
| `generated_outputs/csv_v4_resolved/fig10_bootstrap.csv` | Verified resolved bootstrap accuracy & paired CI summary matching Tables 5–6 | **Fig. 7** | ⚠️ **`csv_v4/` & `reports/final_manuscript/TABLES/fig10_bootstrap.csv` ARE STALE** |
| `generated_outputs/csv_v4_resolved/fig11_failure_counts.csv` | Verified 9 error/counterfactual/unmeasured failure rows | **Fig. 8** | Identical across `csv_v4/` and `csv_v4_resolved/` |
| `generated_outputs/csv_v4_resolved/fig12_ablation.csv` | Verified 6 ablation variants (accuracy, S2 share, feasibility violations) | **Fig. 9** | Identical across `csv_v4/` and `csv_v4_resolved/` |
| `generated_outputs/analysis/violations_offline.json` | Verified offline contract violations over 729 rows (`R0=0, R1=486, R5=94, HARP=0`) | **Figs. 8, 9** | Check `56/729` counterfactual (`28` H3d S1-routed items × `2` non-label contracts) vs `0` active |
| `datasets/bench_v02_items_provenance.jsonl` | Verified 1,135 item provenance labels (`Cat A = 755`, `Cat D = 380`; held-out `A = 167`, `D = 76`) | **Fig. 5** | None |

---

## 5. Complete Current Asset Inventory

### 5.1 Scripts (`master`)
- `figure_scripts/make_figures.py` (260 lines): Generates `figures_v3/` `fig01_harp_flow.png`, `fig02_threshold_sweep.png`, `fig03_s1_family_accuracy.png`.
- `figure_scripts/fig_v3.py` (124 lines): Generates `figures_v3/` `v3_fig_reliability.png`, `v3_fig_frontier.png`, `v3_fig_per_family.png`, `v3_fig_latency_ecdf.png`.
- `figure_scripts/analysis_v4_resolved.py` (607 lines, **canonical v4 script**): Generates `figures_v4_resolved/` (`fig09`, `fig10` resolved; plus all 15 `csv_v4_resolved/*.csv` and `v4_analysis_summary_resolved.md`).
- `figure_scripts/analysis_v4.py` (560 lines, superseded for `fig09`/`fig10` only): Original `figures_v4_original/` (`fig01–fig12` + `fig06b`) and `csv_v4/`.
- `figure_scripts/violations_offline.py` (98 lines): Produces `generated_outputs/analysis/violations_offline.json` & `_summary.md`.
- `figure_scripts/real_fig05_violations.py` (27 lines) & `real_fig10_hybrid.py` (117 lines): Earlier v2/real-run violation/hybrid scripts (archival/supporting).
- `supporting_modules/`: `figs.py`, `figs2.py`, `real_figures.py`, `harp.py` (earlier v2/pilot figure helpers; not used by MS Figs. 1–9).

### 5.2 Branch `visualization-recreation` (`307cd53`) Assets
- `figures/`:
  - `figure01_architecture.{py,png,pdf}` (conceptual Fig. 1 — valid design template; wide `3711×1932 px` @ 300 DPI needs scale adjustment for narrow columns).
  - `figure02_calibration.py`, `figure02_calibration_data.csv`, `figure02_calibration_current_run.{png,pdf}` (243 current-run items; design template valid, data must switch to canonical).
  - `figure03_routing.py`, `figure03_routing_data_current_run.csv`, `figure03_routing_current_run.{png,pdf}`, `figure03_paired_validation.md` (current-run routing + paired stats; inset design valid, data must switch to canonical).
- `Logs/` (8 files, `LR-tfidf-C3` current run): `route_v3.json`, `route_v3_rows.jsonl`, `route_v3_summary.md`, `s1_selection.json`, `s1_selection.md`, `clean_split_manifest.json`, `leak_audit.md`, `pilot_live_log.jsonl`.

### 5.3 Generated Image Outputs (`master`)
- `generated_outputs/figures_v3/` (7 PNGs, all **200 DPI, 0 PDFs**):
  - **In MS:** `fig01_harp_flow.png` (`89,804 B`), `v3_fig_reliability.png` (`48,630 B`), `v3_fig_frontier.png` (`63,531 B`), `v3_fig_per_family.png` (`34,883 B`).
  - **Not in MS:** `fig02_threshold_sweep.png` (`64,654 B`), `fig03_s1_family_accuracy.png` (`38,075 B`), `v3_fig_latency_ecdf.png` (`29,151 B`).
- `generated_outputs/figures_v4_original/` (12 PNG + 12 PDF = 24 files, all **300 DPI**; includes `fig01..fig12`):
  - **In MS:** `fig02_accuracy_by_source`, `fig03_cost_accuracy_pareto`, `fig11_failure_analysis`, `fig12_ablation`.
  - **Superseded in MS by `figures_v4_resolved/`:** `fig10_bootstrap_uncertainty` (`104,756 B` stale).
  - **Not in MS:** `fig01_benchmark_composition` (`112,162 B`), `fig04_reliability_by_family` (`213,050 B`), `fig05_confusion_matrices` (`181,029 B`), `fig06_accuracy_vs_difficulty` (`125,398 B`), `fig07_threshold_sweep_exploratory` (`126,070 B`), `fig08_per_family_performance` (`66,202 B`), `fig09_latency_distributions` (`73,027 B` stale).
- `generated_outputs/figures_v4_resolved/` (2 PNG + 2 PDF = 4 files, **300 DPI**):
  - **In MS:** `fig10_bootstrap_uncertainty.{png,pdf}` (`111,677 B` PNG, `25,456 B` PDF).
  - **Not in MS (resolved latency):** `fig09_latency_distributions.{png,pdf}` (`100,660 B` PNG, `19,971 B` PDF).

### 5.4 CSV & Verification Tables Inventory (`master`)
- `generated_outputs/csv_v4/` (15 CSVs) vs `generated_outputs/csv_v4_resolved/` (15 CSVs):
  - **13/15 files are byte-identical (`SHA-256` match)**; ONLY **`fig09_latency.csv`** and **`fig10_bootstrap.csv`** differ cleanly in `csv_v4_resolved/`.
- `reports/final_manuscript/TABLES/` (24 files):
  - ⚠️ **12/14 matching figure CSVs match `csv_v4_resolved/`, BUT `TABLES/fig09_latency.csv` (`138 B`) and `TABLES/fig10_bootstrap.csv` (`382 B`) STILL HOLD STALE `csv_v4/` COPIES**, and `TABLES/RESULTS_VERIFICATION.csv` differs from the updated `original_logs/RESULTS_VERIFICATION.csv`!
- Root vs Manuscript Archive note: `c:\Users\abhis\Desktop\Research Paper\Research_Paper_Final.docx` (`715,172 B`) is a pre-resolution draft vs authoritative `reports/final_manuscript/Research_Paper_Final.docx` (`723,282 B`); `archived_versions/` stores 7 subdirectories of legacy v2/pilot/pre-resolution/non-original trial outputs.

---

## 6. Outstanding Issues & Open Author Decisions

| ID | Severity | Issue / Decision Needed | Evidence & Impact | Recommended Action |
| :--- | :--- | :--- | :--- | :--- |
| **ISS-1** | **P0 Critical** | **Sync `TABLES/` stale CSVs & `RESULTS_VERIFICATION.csv`** | `reports/final_manuscript/TABLES/fig09_latency.csv` & `fig10_bootstrap.csv` match stale `csv_v4/`, contradicting Table 5/6 & MS Fig. 7 (`H3d p95` & `R5 [0.0, 3.7]`); `TABLES/RESULTS_VERIFICATION.csv` is older draft | Copy `csv_v4_resolved/{fig09_latency,fig10_bootstrap}.csv` and `original_logs/RESULTS_VERIFICATION.csv` into `TABLES/` after sign-off |
| **ISS-2** | **P1 High** | **Manuscript Eq. 8 prose vs. Fig. 1 / §4.3** | `paper_src.md` L158 Eq. 8 reads *"otherwise S2, or HYBRID when κ is decomposable"*, omitting the $\hat{p}_1 \ge \tau_c$ condition explicitly required in §4.2 L160, §4.3 L168, and `figure01_architecture.py` L439–445 | Author decision: tighten `paper_src.md` L158 Eq. 8 prose to *"or HYBRID when κ is decomposable and $\hat{p}_1(z) \ge \tau_c$ (escalating to S2 otherwise)"* |
| **ISS-3** | **P1 High** | **MS Fig. 4 Policy & CI Scope** | Existing `v3_fig_per_family.png` omits **`H3d`** (flagship full HARP!) & **`ORC`**. Also decide whether to show 95% CIs on per-family points/bars (CIs on `n=31..40` are wide) | Strongly recommend showing **all 6 deployable policies (`R1, H1, H3, H3d, R5, R0`)** + visually distinct **`ORC` diamond marker**, with optional subtle error bars or bar+dot format |
| **ISS-4** | **P1 High** | **DOCX Width Scaling (`3.135 in` vs full page)** | `build_docx.py` shrinks all figures to `COL_W - 0.1 = 3.135 in`. Wide canvases (`figure01_architecture.py` `15.5 in`, Fig. 9 2-panel) become `<2–4 pt` in single-column DOCX | Compact figure canvas widths (`5.5–8.5 in`), boost label fonts (`9–12 pt`), and enable **full-width (`~6.4 in`)** DOCX option in `build_docx.py` for complex figures (Figs. 1, 4, 5, 7, 9) |
| **ISS-5** | **P2 Med** | **Root-folder older PDFs/DOCX confusion** | Workspace root (`c:\Users\abhis\Desktop\Research Paper\`) holds older `Research_Paper_Final.docx` (`715,172 B`) & draft PDFs alongside `HARP_Project/reports/final_manuscript/` (`723,282 B`) | Archive or remove superseded root-folder drafts once final figures and rebuilt manuscript are approved |
| **ISS-6** | **P2 Med** | **Fig. 2 Reproducibility CSV Naming** | `visualization-recreation` caches `figures/figure02_calibration_data.csv` (current run) | Keep any canonical cache strictly distinct (`figure02_calibration_data_canonical.csv`) generated exclusively from `csv_v4_resolved/heldout_item_table.csv` (zero model re-fitting) |
| **ISS-7** | **P2 Med** | **Fig. 8 `"Not measured"` row presentation** | Rows 8–9 (`out-of-domain`, `hybrid seam`) sit on a shared numeric axis with `0`-bars | Decide whether to keep `"not measured"` horizontal rows cleanly boxed/badged (matches MS Fig. 8 caption) vs moving strictly to caption |
| **ISS-8** | **P3 Low** | **Exploratory non-MS v4 figures disposition** | `fig01, fig04, fig05, fig06, fig06b, fig07, fig08, fig09_resolved` exist cleanly in `generated_outputs/` | Confirm keeping out of main body (`MS Figs. 1–9`) or placing selected diagnostics in an appendix |

---

## 7. Final Generation & Quality Assurance Checklist

Before accepting any regenerated manuscript figure (`final_figures/fig01..fig09.{png,pdf}`), every item below must pass:

### A. Data Integrity & Provenance
- [ ] Every script loads **only** canonical `master` sources (`original_logs/`, `generated_outputs/csv_v4_resolved/`, `violations_offline.json`, `bench_v02_items_provenance.jsonl`) — **zero** reads from `visualization-recreation:Logs/`, `csv_v4/` (pre-resolution), or `archived_versions/`.
- [ ] Zero API calls and zero re-training / re-fitting of `s1_v3.py` (Fig. 2 reads verified `heldout_item_table.csv` / canonical cache).
- [ ] Every plotted policy, count, accuracy, confidence bin, CI bound, cost, and violation count matches **Section 3 item (10) validation assertions** verbatim (Tables 2–7 alignment verified to `1e-4`).

### B. Typography, Layout & Vector Export
- [ ] Exported as **both** `300 DPI` PNG (`bbox_inches="tight", pad_inches=0.12`) AND editable TrueType vector PDF (`pdf.fonttype=42`, `ps.fonttype=42`).
- [ ] Pure white `#FFFFFF` background, restrained colorblind-safe Section 1.3 palette used uniformly across Figures 1–9 (identical marker & color for each policy across Figs. 3, 4, 5, 6, 7, 9).
- [ ] Zero clipped text, zero clipped markers (padded axis limits e.g. `[-0.05, 1.05]`), zero legend-overlaps-data, zero colliding callout boxes, zero unreadable low-contrast text.
- [ ] Effective font sizes remain legible (`>= 6 pt` minimum for annotations, `>= 8 pt` for axes/titles) when scaled to `build_docx.py` (`3.135 in` / `6.4 in` full-width) and `build_pdf.py` (`150 mm`).
- [ ] Multi-line `6 pt` caption-duplicating titles removed; concise headers only.

### C. Post-Generation Manuscript Verification
- [ ] Inspect every generated PNG visually via viewer/image read at final rendered size AND inspect vector PDF pages after `build_docx.py` / `build_pdf.py` rebuild.
- [ ] Update `paper_src.md` image paths to point cleanly to the unified final figure directory and verify `word/media/image1.png..image9.png` hashes match newly exported PNGs.

---

## 8. Recommended Implementation Order

Execute production in **five sequential phases** to enforce stylistic consistency early and eliminate the worst defects first:

1. **Phase 1 — Shared Style Module & Canonical Data Validator (`fig_style_and_io.py`):**
   - Define unified Okabe-Ito-derived palette, policy markers/labels (`R0, R1, R5, H1, H3, H3d, ORC`), `rcParams` (`DejaVu Sans`, `pdf.fonttype=42`, `300 DPI`), dual PNG/PDF writer, and strict assertion helpers checking `original_logs/route_v3.json`, `route_v3_rows.jsonl`, `heldout_item_table.csv`, and `violations_offline.json`.
2. **Phase 2 — Critical Bugfixes & Structural Rebuilds (`Fig. 9`, `Fig. 1`, `Fig. 4`):**
   - **Fig. 9 (`fig12` ablation):** Eliminate clipped title, legend overlap, and invisible white-on-white text via two-panel Accuracy/S2-Share + Violations layout.
   - **Fig. 1 (`fig01` architecture):** Adapt `visualization-recreation:figure01_architecture.py` onto an `11.0 × 6.2 in` readable canvas with verified arrows and 5-branch rule.
   - **Fig. 4 (`fig04` per-family):** Rebuild to include all 6 deployable policies (restoring missing **`H3d`**) + **`ORC`** diamond markers + sample sizes `n`.
3. **Phase 3 — High-Value Branch Ports & High-Density Redesigns (`Fig. 2`, `Fig. 3`, `Fig. 6`, `Fig. 7`):**
   - **Fig. 2:** Port `visualization-recreation:figure02_calibration.py` design cleanly to canonical `heldout_item_table.csv` (`ECE = 0.0484`, `Brier = 0.1907`, unclipped scatter + $n_b$ labels).
   - **Fig. 3:** Port `visualization-recreation:figure03_routing.py` zoomed-inset design to canonical `original_logs/route_v3.json`.
   - **Fig. 6:** Add matching bottom-right zoomed cluster inset + clean deployable Pareto frontier to eliminate `H3`/`H3d` collision.
   - **Fig. 7:** Replace muddy overlapping lattice histograms with clean KDE/step density outlines + stacked 95% CI interval strips matching Tables 5–6.
4. **Phase 4 — Contextual & Denominator Polish (`Fig. 5`, `Fig. 8`):**
   - **Fig. 5:** Reorder/group sources into Category A (`n=167`) vs Category D (`n=76`) with harmonized colors and clean top headroom.
   - **Fig. 8:** Add denominator group dividers (`243 items` vs `729 contract rows` vs `Not measured`), inline percentage labels, and concise title.
5. **Phase 5 — Hygiene Sync & Manuscript Rebuild:**
   - Synchronize stale CSVs in `reports/final_manuscript/TABLES/` (`fig09_latency.csv`, `fig10_bootstrap.csv`, `RESULTS_VERIFICATION.csv`), resolve ISS-2 Eq. 8 wording with authors, update `paper_src.md` paths + `build_docx.py` width rules where appropriate, rebuild DOCX/PDF, and inspect every rendered manuscript page visually.
