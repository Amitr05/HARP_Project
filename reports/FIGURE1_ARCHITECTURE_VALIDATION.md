# HARP Figure 1 — Routing Architecture Validation Report

**Date:** 2026-11-29  
**Repository:** `Amitr05/HARP_Project`  
**Isolated Feature Worktree:** `c:\Users\abhis\Desktop\Research Paper\HARP_Project-final-figure-production` (`final-figure-production`)  
**Script Created:** `figure_scripts/generate_fig01_architecture.py`  
**Outputs Generated:** `final_figures/fig01.png`, `final_figures/fig01.pdf`  
**Scope:** Conceptual schematic only — zero experimental data loaded, fitted, simulated, or plotted. Zero changes to `paper_src.md`, Equation 8, `build_docx.py`, manuscript tables, canonical sources, Figures 2–9, `master`, or `visualization-recreation`.

---

## 1. Approved Five-Branch Routing Semantics & Diagram Correspondence

Figure 1 depicts the three-stage lexicographic cascade (`Stages 1–3`), the contract-decomposability sub-check (`D(κ)`), and the Section 4.3 gated `HYBRID` confidence gate as five mutually exclusive and exhaustive branches:

| Branch | Condition | Flowchart Path | Diagram Outcome Label & Visual Treatment |
| :---: | :--- | :--- | :--- |
| **B1** | $A(z,\kappa)=0 \wedge D(\kappa)=1 \wedge \hat{p}_1(z) \ge \tau_c$ | Stage 1 (`NO`, $A=0$) $\to$ Contract Structure (`YES`, $D=1$) $\to$ Sec. 4.3 HYBRID Gate (`YES`, $\hat{p}_1 \ge \tau_c$) | `HYBRID` (amber `#FFFBEB` / `#D97706` solid border) |
| **B2** | $A(z,\kappa)=0 \wedge D(\kappa)=1 \wedge \hat{p}_1(z) < \tau_c$ | Stage 1 (`NO`, $A=0$) $\to$ Contract Structure (`YES`, $D=1$) $\to$ Sec. 4.3 HYBRID Gate (`NO`, $\hat{p}_1 < \tau_c$) | `S2 — HYBRID confidence escalation (Section 4.3)` (red `#FEF2F2` / `#DC2626` **dashed** border; distinct Section 4.3 gate path) |
| **B3** | $A(z,\kappa)=0 \wedge D(\kappa)=0$ | Stage 1 (`NO`, $A=0$) $\to$ Contract Structure (`NO`, $D=0$) | `S2 — direct monolithic route` (slate `#F1F5F9` / `#334155` solid border; zero S1 call) |
| **B4** | $A(z,\kappa)=1 \wedge \hat{d}(z) \le \tau_d \wedge \hat{p}_1(z) \ge \tau_c$ | Stage 1 (`YES`) $\to$ Stage 2 (`YES`) $\to$ Stage 3 (`YES`) | `S1` (emerald `#ECFDF5` / `#059669` solid border) |
| **B5** | $A(z,\kappa)=1 \wedge (\hat{d}(z) > \tau_d \lor (\hat{d}(z) \le \tau_d \wedge \hat{p}_1(z) < \tau_c))$ | Stage 2 (`NO`, $\hat{d} > \tau_d$) $\downarrow$ OR Stage 3 (`NO`, $\hat{p}_1 < \tau_c$) $\downarrow$ | `S2 — difficulty/confidence deferral` (red `#FEF2F2` / `#DC2626` **solid** border; explicit dual-case breakdown) |

Both the rendered five-branch piecewise definition and the logical assertions read from the same `BRANCH_SPECS` definition in `generate_fig01_architecture.py`.

---

## 2. Exhaustive 16-Row Boolean Truth-Table Verification

`validate_fig01_architecture()` enumerates all $2^4 = 16$ Boolean combinations of $(A, D, \hat{d}(z)\le\tau_d, \hat{p}_1(z)\ge\tau_c)$, evaluating every `BRANCH_SPECS` predicate independently and cross-checking against `simulate_flowchart()`:

| Row | `A` | `D` | `diff <= τd` | `p̂1 >= τc` | Matched Branch | Outcome Label | Partition Check |
| :---: | :-: | :-: | :-: | :-: | :---: | :--- | :---: |
| 1 | 0 | 0 | `False` | `False` | **B3** | `S2 — direct monolithic route` | Unique (1/1) |
| 2 | 0 | 0 | `False` | `True` | **B3** | `S2 — direct monolithic route` | Unique (1/1) |
| 3 | 0 | 0 | `True` | `False` | **B3** | `S2 — direct monolithic route` | Unique (1/1) |
| 4 | 0 | 0 | `True` | `True` | **B3** | `S2 — direct monolithic route` | Unique (1/1) |
| 5 | 0 | 1 | `False` | `False` | **B2** | `S2 — HYBRID confidence escalation (Section 4.3)` | Unique (1/1) |
| 6 | 0 | 1 | `False` | `True` | **B1** | `HYBRID` | Unique (1/1) |
| 7 | 0 | 1 | `True` | `False` | **B2** | `S2 — HYBRID confidence escalation (Section 4.3)` | Unique (1/1) |
| 8 | 0 | 1 | `True` | `True` | **B1** | `HYBRID` | Unique (1/1) |
| 9 | 1 | 0 | `False` | `False` | **B5** | `S2 — difficulty/confidence deferral` | Unique (1/1) |
| 10 | 1 | 0 | `False` | `True` | **B5** | `S2 — difficulty/confidence deferral` | Unique (1/1) |
| 11 | 1 | 0 | `True` | `False` | **B5** | `S2 — difficulty/confidence deferral` | Unique (1/1) |
| 12 | 1 | 0 | `True` | `True` | **B4** | `S1` | Unique (1/1) |
| 13 | 1 | 1 | `False` | `False` | **B5** | `S2 — difficulty/confidence deferral` | Unique (1/1) |
| 14 | 1 | 1 | `False` | `True` | **B5** | `S2 — difficulty/confidence deferral` | Unique (1/1) |
| 15 | 1 | 1 | `True` | `False` | **B5** | `S2 — difficulty/confidence deferral` | Unique (1/1) |
| 16 | 1 | 1 | `True` | `True` | **B4** | `S1` | Unique (1/1) |

- **Partition & reachability counts:** `B1: 2`, `B2: 2`, `B3: 4`, `B4: 2`, `B5: 6` (total = `16`, zero overlapping matches, zero uncovered states, all 5 branches reachable, 100% agreement between `BRANCH_SPECS` predicates and `simulate_flowchart()`).

---

## 3. Equation 7 & Threshold Verification

- **Equation 7 formula verified verbatim** (matching `paper_src.md` Section 4.1, line 150):
  $$\hat{d}(z) = \min\{1,\; 0.18\cdot\mathrm{hops} + 0.20\cdot I[\mathrm{ambig}=\mathrm{high}] + 0.15\cdot I[\mathrm{know}=\mathrm{ext}] + 0.10\cdot I[\mathrm{tokens}>200]\}$$
- **Exact coefficient check:** `hops: 0.18`, `ambig_high: 0.20`, `know_ext: 0.15`, `tokens_gt_200: 0.10` (`compute_eq7_difficulty` verified on `0.18`, `0.63`, and `1.0` clamp).
- **Threshold qualification:**
  - `τd = 0.45` and `τc = 0.65` are displayed and explicitly labeled: `"Baseline/legacy defaults: τd = 0.45, τc = 0.65 (Secs. 4.1–4.2)."`
  - Per-family policy note is displayed and verified: `"HARP-v3 uses per-family nested-CV confidence thresholds τc,f."` No unverified numerical `τc,f` constants were invented.

---

## 4. Manuscript Equation 8 Discrepancy (Outstanding Integration Action)

Inspection of `reports/final_manuscript/paper_build/paper_src.md` Sections 4.1–4.3 (lines 146–168) confirms **one known wording discrepancy** (and **no additional contradictions** across Sections 4.1–4.3):

- **Exact location:** `reports/final_manuscript/paper_build/paper_src.md`, **Section 4.2, line 158 (Equation 8)**:
  > `route(z) = S1 if A(z, κ) = 1 ∧ d̂(z) ≤ τ_d ∧ p̂₁(z) ≥ τ_c; otherwise S2, or HYBRID when κ is decomposable.`
- **Conflict with Section 4.3 (`paper_src.md`, line 168):** Section 4.3 specifies for the gated implementation:
  > *"In the gated implementation, S1 decides first; if its confidence is below τ_c, the item escalates to S2 and is not hybrid."*
- **Nature of ambiguity:** Equation 8's `"otherwise S2, or HYBRID when κ is decomposable"` shorthand omits the `p̂₁(z) ≥ τ_c` guard on `HYBRID` and omits the distinction between `S2 (HYBRID confidence escalation)` ($A=0, D=1, \hat{p}_1 < \tau_c$) and `S2 (direct monolithic)` ($A=0, D=0$).
- **Status in this phase:** Figure 1 implements the user-approved five-branch semantics cleanly, while **`paper_src.md` (including Equation 8) has been left 100% unmodified**. Updating Equation 8 prose/formula during manuscript integration is flagged as an **outstanding required action before final manuscript build/submission**.

---

## 5. Export Metadata, Visual Inspection & Manuscript Insertion Guidance

- **PNG Output (`final_figures/fig01.png`):** `540,607 B`, `3292 × 1827 px`, `RGBA`, `dpi=(299.9994, 299.9994)` (~`11.0 × 6.2 in` padded tight bbox), SHA-256 `4D8CCE1B7162515B0A89CD4D4239083FFB181D5F04755DF95980B0E51BE64164`.
- **PDF Output (`final_figures/fig01.pdf`):** `60,902 B`, vector TrueType glyphs (`FontFile2=5`, `Type3=0`, `BaseFonts=['CQYJFU+DejaVuSansDisplay', 'EDNUVZ+DejaVuSans-Bold', 'GBEOUG+DejaVuSans-Oblique', 'GYPEUQ+DejaVuSans', 'VRLGEB+DejaVuSans-Bold']`), `pdf.fonttype=42`, `ps.fonttype=42`, SHA-256 `CA795764F687632827510502433529721C40093A42C855A36626F4D39FE24883`.
- **Visual inspection (`fig01.png` & `fig01.pdf`):** Zero crossing arrows, orthogonal/straight routing throughout, `HYBRID` visibly connected via an unobstructed 3-segment incoming route from `SEC. 4.3 HYBRID GATE`, all `YES`/`NO` halo labels clear, all 5 outcomes visually distinct, renderer-measured two-column alignment in the formalism panel prevents any overlap on branches 2, 3, and 5, all fonts `>= 8.5 pt` at natural size.
- **Full-Width Manuscript Insertion Recommendation (Future Integration Action):** `reports/final_manuscript/paper_build/build_docx.py` (`lines 32–34, 430`) currently embeds every figure at single-column width `COL_W - 0.1 = 3.135 in` inside usable page width `TEXT_W = 6.77 in`. Because Figure 1 spans `11.0 × 6.2 in`, embedding it at `3.135 in` (`0.285×` scale) shrinks `8.5 pt` annotations to `2.42 pt`. During authorized manuscript integration, update `build_docx.py` so Figure 1 renders full-page-width at **~`6.3 in`** (spanning across the two-column page width within `TEXT_W = 6.77 in`). `build_docx.py` was **not modified** in this phase.

---

## 6. Repository, Canonical Hash & Prior-Figure Integrity

- **Phase 1 Validator (`validate_figure_data.py`):** `Summary: total=88 | PASS=84 | FAIL=0 | NOT VERIFIABLE=4` (`GUARD-11`, `GUARD-12`, `F1-03`, `F8-05`).
- **Canonical Sources (`13 / 13`):** `0/13` SHA-256 mismatches against recorded baseline.
- **Approved Figures 2–9 (`16 / 16` PNG+PDF files):** `0/16` SHA-256 mismatches.
- **Cleanliness:** `18` total files in `final_figures/` (`fig01..fig09.{png,pdf}`); `0` `__pycache__`/`.pyc` files outside `.venv`; `master` and `visualization-recreation` untouched.
