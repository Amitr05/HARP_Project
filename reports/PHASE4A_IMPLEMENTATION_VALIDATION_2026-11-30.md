# HARP Project — Phase 4A Scientific Consistency Implementation & Validation Report

**Date:** 2026-11-30  
**Worktree:** `HARP_Project-final-figure-production`  
**Branch:** `final-figure-production`  
**Base Commit (`HEAD`):** `f69454704cc24151e0ad0ac5d469b4d308d241d3`  
**Audit Basis:** `reports/PHASE4_SCIENTIFIC_CONTENT_AUDIT_2026-11-30.md` (`D-01` through `D-10`)

---

## 1. Executive Summary & Phase Scope

Phase 4A resolves internal inconsistencies across the HARP manuscript (`paper_src.md`), derived verification/ablation tables (`TABLES/` and `generated_outputs/phase4a/`), manuscript figures (`Figs. 1, 3, 4, 6, 7, 9`), and review builds (`S1S2_routing_paper_review_phase4a.{docx,pdf}`) without rerunning experiments, retuning thresholds, or modifying any canonical log or Phase 3B approved output.

- **Canonical Data & Phase 3B Preservation:** All `70` pre-Phase-4A tracked files in `scratch/phase4a_baseline_hashes.json` were verified after final edits: `63/63` protected files (all `13` canonical sources, `original_scripts/`, `pilot_live_log.jsonl`, Phase 3B `final_figures/fig01..09.*`, `figure_scripts/generate_fig01..09.py`, `validate_figure_data.py`, `paper_build/figures/`, `review_candidate/S1S2_routing_paper_review.{docx,pdf}`, `paper_build/S1S2_routing_paper.{docx,pdf}`, and `Research_Paper_Final.{docx,pdf}`) remained byte-identical; only the `7/7` authorized targets (`paper_src.md`, `build_docx.py`, `build_pdf.py`, and `4` CSVs in `TABLES/`) changed.
- **Validation Status:**
  - `figure_scripts/validate_figure_data.py`: `total=88 | PASS=84 | FAIL=0 | NOT VERIFIABLE=4` (`GUARD-11`, `GUARD-12`, `F1-03`, `F8-05`); `13/13` canonical SHA-256 digests unchanged.
  - `figure_scripts/phase4a/validate_phase4a.py`: `total=16 | PASS=16 | FAIL=0`.
  - Clean workspace hygiene: `0` `__pycache__` directories or `.pyc` files; no commits or pushes executed.

---

## 2. Discrepancy Resolution Register (`D-01` to `D-11`)

| Audit ID | Discrepancy Summary | Phase 4A Action Taken | Status |
|---|---|---|---|
| **D-01** | `route_v3.py` performs single-loop `GroupKFold(n_splits=5)` inside `243` held-out items `E` (no inner CV loop, no untouched third split; `H3` varies across `n=25–50` per-family fold slices; `H3d` tunes `tau_f` without conditioning on `d <= 0.45`) | Replaced `"nested CV"` terminology across `paper_src.md` (Abstract, Contributions, Secs. 4.2, 6, 7.1, 7.4/Table 5, Fig. 3 caption, Sec. 10 `#3`, Sec. 11) and Figures 1, 3, 9 with exact `"single-loop grouped 5-fold CV"` / `"fold-wise grouped 5-fold CV"` descriptions plus explicit disclosure of small per-family slice variance and `H3d` threshold-search mechanics. | **Resolved (disclosure & terminology)** |
| **D-02** | `100%` of `H3`/`H3d` net full-set advantage over `R0` (`+1` and `+2` items on `n=243`) comes from avoiding `3` intent HTTP `503` outages; paired CIs all cross zero | Added exact responder-only sensitivity (`n = 231` excluding `12` HTTP `503` calls: `R0 = 205/231` [0.8874], `R5 = 206/231` [0.8918], `H3d = 204/231` [0.8831], `H3 = 203/231` [0.8788], `H1 = 200/231` [0.8658]) in Abstract Results, Sec. 7.4 (`Table 6` follow-up), Sec. 9, Sec. 11, and `generated_outputs/phase4a/responder_only_sensitivity.csv`; reported exact McNemar `p` alongside Table 6. | **Resolved (sensitivity analysis added)** |
| **D-03** | Cross-definition `R5` mixing: `csv_v4_resolved/fig12_ablation.csv`, Figs. 3/4/6/7/9, and Secs. 7.7/8.1/9 paired fold-wise CV `R5` (`tau=0.70`, `17` S1 routes, `0.8601/0.9300`) with fixed-`0.65` `R5` violations (`47` S1 routes, `94/729 = 12.9%`) instead of fold-wise CV `R5` (`34/729 = 4.7%`); `violations_offline.json["HARP"]` logs `s1_routes=196` (`d<=0.45` difficulty-only) | Reconciled in `generated_outputs/phase4a/fig12_ablation_phase4a.csv` (`34/729 = 0.047` for fold-wise CV `R5`), `TABLES/fig12_ablation.csv`, Figures 3, 4, 6, 7, 9 (`34/729 = 4.7%` vs. `94/729 = 12.9%` fixed-`0.65` explicitly distinguished), and `paper_src.md` (Abstract, Secs. 7.7, 8.1, 9), including clarification of the `196`-item difficulty-only offline check. Canonical `csv_v4_resolved/fig12_ablation.csv` and `violations_offline.json` preserved untouched. | **Resolved (reconciled & disclosed)** |
| **D-04** | Abstract Conclusion flatly stated *"no cost or accuracy benefit"*, contradicting Table 5 (`-16%` S2 list cost for `H3`/`H3d`) and Fig. 6 (`R0` dominated) | Revised Abstract Conclusion, Sec. 7.4, Sec. 9, and Sec. 11 to state conditionally that accuracy superiority is not established (`CIs` cross zero; net gain vanishes on `n=231`), while ~`16%` S2 token-spend savings hold only under `$0` local BoW S1 and counterfactual S2 list-price estimates, with no net benefit established under paid S1/Jev or billed API conditions. | **Resolved (aligned with evidence)** |
| **D-05** | Three files in `reports/final_manuscript/TABLES/` (`fig10_bootstrap.csv`, `fig09_latency.csv`, `RESULTS_VERIFICATION.csv`) were stale pre-resolution snapshots | Synchronized all three files from `generated_outputs/csv_v4_resolved/` and `original_logs/RESULTS_VERIFICATION.csv` via `build_phase4a_ablation_and_tables.py` and updated `TABLES/fig12_ablation.csv` to match `fig12_ablation_phase4a.csv`. | **Resolved (synchronized)** |
| **D-06** | Fig. 6 caption and Sec. 7.7 text claimed the Pareto frontier was drawn *"with a dashed line"*, conflicting with solid teal (`[R1, H1, H3, H3d]`) and dashed blue (`H3d -> R5`) in Fig. 6 | Updated Sec. 7.7 prose, Fig. 6 caption in `paper_src.md`, and Fig. 6 footer to distinguish the solid teal contract-feasible frontier (`[R1, H1, H3, H3d]`) from the dashed blue contract-unchecked extension to `R5`. | **Resolved (visual/text alignment)** |
| **D-07** | Table 1 `O5` and Sec. 3 defined `U(m,z)`, `RT(r)`, `RA(r)` (with dangling `(Section 7.3)` ref), and `rho_epsilon(c)` uncomputed in `v3`; Eq. 7 prompt-length proxy varied (`tokens > 200` vs `chars//4 > 200` vs `split() > 200`) | Updated Table 1 `O5` to match evaluated metrics; removed dangling `(Section 7.3)` ref at `RA(r)`; explicitly labeled `U(m,z)`, `RT(r)`, `RA(r)`, `rho_epsilon(c)` as conceptual formulation terms uncomputed in clean `v3` (Sec. 3); aligned Sec. 4.1 text and Fig. 1 Eq. 7 (`⌊chars/4⌋ > 200`, noting `max = 494` chars / `123` `⌊chars/4⌋` / `95` words held-out, `578` chars benchmark-wide, so inactive under either proxy). | **Resolved (formulation & proxy alignment)** |
| **D-08** | Eq. 8 prose and Fig. 1 Branch 5 stated deferrals charge `"both attempts"` (`"S1 + S2 charged"`), whereas `route_v3.py` sets `S1=$0` and `latency=s2_latency` | Updated Eq. 8 prose (Sec. 4.2), Sec. 6 Metrics, Table 5 note, and Fig. 1 Branch 5 (`"S1 attempted (S1+S2; v3 S1=$0)"`) to distinguish conceptual cascade cost from clean `v3` log accounting (`$0` local S1 API, `S2` wall-clock latency omitting `~0.4–1.5 ms` local S1 compute). | **Resolved (accounting clarified)** |
| **D-09** | `H1` cost per 1k varied between `0.0174` (Table 5), `0.01745` (Fig. 6), and `0.0175` (`route_v3_summary.md` & stale `TABLES/RESULTS_VERIFICATION.csv`) | Recomputed exact `sum(cost)/243*1000 = $0.01744959` (`$0.01745` at 5 d.p., `$0.0174` at 4 d.p.). Standardized Table 5 cost column in `paper_src.md` to 5 decimal places (`0.02150`, `0.00000`, `0.01932`, `0.01745`, `0.01800`, `0.01805`, `0.01138`) matching Fig. 6, documented rounding in `Note (Table 5)`, and synced `TABLES/RESULTS_VERIFICATION.csv` (`0.0174`). | **Resolved (`0.01745` standardized)** |
| **D-10** | Sec. 5.1 said `"source figure below"` before Fig. 5 in Sec. 7.7; `paper_src.md` exposed internal filenames/folders (`data/...`, `logs/...`, `v4_resolved`, `fig07_threshold...`, `fig09_latency_distributions`, legacy `figures/v3_*`, `v4/*`) | Replaced Sec. 5.1 `"source figure below"` with `"Fig. 5 (Section 7.7)"`; replaced internal script/folder/file strings across Secs. 5.1, 6, 7.2, 7.4, and 8.1 with clean prose descriptions; pointed Fig. 1/3/4/6/7/9 links to `figures_phase4a/` while keeping untouched Figs. 2, 5, 8 in `figures/`. | **Resolved (editorial cleanup)** |
| **D-11** | Author/affiliation/declaration placeholders; stale root `Research_Paper_Final.*` / `paper_build/S1S2_routing_paper.*`; pre-existing Word table narrow wrapping & `build_pdf.py` `note[:120]` | Preserved placeholders (`[Affiliations to be added]`, `[Email to be added]`, Statements & Declarations) and untouched Phase 3B root artifacts per Phase 4A scope. Fixed a newly surfaced Word image-clipping regression in `build_docx.py` (`WD_LINE_SPACING.SINGLE` on figure paragraphs) so all 9 DOCX figures render unclipped. | **Out of Scope / Guarded (`D-11` placeholders preserved)** |

---

## 3. Recomputed Verification Metrics & Data Synchronization

Executed reproducibly via [`figure_scripts/phase4a/build_phase4a_ablation_and_tables.py`](file:///c:/Users/abhis/Desktop/Research%20Paper/HARP_Project-final-figure-production/figure_scripts/phase4a/build_phase4a_ablation_and_tables.py):

### 3.1 Exact Policy & Responder-Only (`n = 231`) Summary

From `original_logs/route_v3_rows.jsonl` (`243` items) partitioned by `original_logs/pilot_live_log.jsonl` `error` (`12` HTTP `503` outages: `3` intent, `1` sentiment, `3` multi-hop, `5` factoid; `231` S2-responding items):

| Policy | `n=243` Acc (`k/243`) | S2 Share | Exact Modeled Cost / 1k (`5 d.p.`) | McNemar `p` (`n=243`) | `n=231` Acc (`k/231`) | `n=231` `Δ vs R0` [`5k` Boot CI] | `n=231` `b/w` (`net`) | `n=231` McNemar `p` | `503` Wins |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `R0 always-S2` | `0.8436` (`205`) | `1.000` | `$0.02150` | `1.0000` | `0.8874` (`205`) | ref | `0/0` (`+0`) | `1.0000` | `0` |
| `R1 always-S1` | `0.4527` (`110`) | `0.000` | `$0.00000` | `0.0000` | `0.4502` (`104`) | `-43.72 pp [-51.52, -35.50]` | `18/119` (`-101`) | `0.0000` | `6` |
| `R5 global (CV)` | `0.8601` (`209`) | `0.930` | `$0.01932` | `0.2188` | `0.8918` (`206`) | `+0.43 pp [-0.87, +2.16]` | `2/1` (`+1`) | `1.0000` | `3` |
| `H1 legacy` | `0.8395` (`204`) | `0.807` | `$0.01745` | `1.0000` | `0.8658` (`200`) | `-2.16 pp [-5.63, +0.87]` | `5/10` (`-5`) | `0.3018` | `4` |
| `H3 HARP-v3` | `0.8477` (`206`) | `0.881` | `$0.01800` | `1.0000` | `0.8788` (`203`) | `-0.87 pp [-3.46, +1.73]` | `4/6` (`-2`) | `0.7539` | `3` |
| `H3d HARP-v3+d` | `0.8519` (`207`) | `0.885` | `$0.01805` | `0.7744` | `0.8831` (`204`) | `-0.43 pp [-3.03, +2.16]` | `4/5` (`-1`) | `1.0000` | `3` |
| `ORC oracle` | `0.9424` (`229`) | `0.547` | `$0.01138` | `0.0000` | `0.9654` (`223`) | `+7.79 pp [+4.33, +11.26]` | `18/0` (`+18`) | `0.0000` | `6` |

### 3.2 Offline 729-Row Contract Violation Reconciliation

- Fold-wise CV `R5` (`tau = 0.70` across all 5 folds, `17/243` S1 routes): `17 × 2 = 34/729` (`4.66%`, `0.047` at 3 d.p., retry tax `$0.00105/1k`).
- Fixed-`0.65` `R5` comparator (`heldout_item_table.csv` `s1_conf >= 0.65`, `47/243` S1 routes): `47 × 2 = 94/729` (`12.89%`, `0.129` at 3 d.p., retry tax `$0.00292/1k`).
- `H3d` without admissibility gate (`28/243` S1 routes): `28 × 2 = 56/729` (`7.68%`, `0.077`).
- `violations_offline.json` `"HARP"` entry (`s1_routes = 196`, `violations = 0`): reflects `d <= 0.45` difficulty-only gating on `admissible` items (`196/243`), distinct from active calibrated `H3d` (`28/243`).

### 3.3 `TABLES/` Synchronization Record

| Synchronized Target | Source | Old Size / SHA-256 | New Size / SHA-256 |
|---|---|---|---|
| `reports/final_manuscript/TABLES/fig10_bootstrap.csv` | `generated_outputs/csv_v4_resolved/fig10_bootstrap.csv` | `382 B` / `9FBCB7E5E265...` | `385 B` / `E625317D56FE...` |
| `reports/final_manuscript/TABLES/fig09_latency.csv` | `generated_outputs/csv_v4_resolved/fig09_latency.csv` | `138 B` / `A61F60F6B59E...` | `137 B` / `FA081EE17E65...` |
| `reports/final_manuscript/TABLES/RESULTS_VERIFICATION.csv` | `original_logs/RESULTS_VERIFICATION.csv` | `5,836 B` / `53F45CB2500A...` | `5,970 B` / `5D7BA1B86D4C...` |
| `reports/final_manuscript/TABLES/fig12_ablation.csv` | `generated_outputs/phase4a/fig12_ablation_phase4a.csv` | `567 B` / `0AB754313BCD...` | `1,041 B` / `F6B74E9571BB...` |

---

## 4. Manuscript & Build Integration Review

- **Source (`reports/final_manuscript/paper_build/paper_src.md`):** Updated from `62,999 B` (`1FB309CAE90D...`) to `70,216 B` (`8E2D567EC665...`). Cite-key integrity preserved (`69` cited references, `8` equations, `9` embedded figures: Figs. 1, 3, 4, 6, 7, 9 from `figures_phase4a/` and Figs. 2, 5, 8 untouched in `figures/`).
- **Builders (`build_docx.py`, `build_pdf.py`):**
  - Added `argparse` `--src`, `--out-docx`, `--out-bib`, and `--out-pdf` options with unchanged Phase 3B defaults so prior build behavior remains preserved.
  - Registered all six `figures_phase4a/fig0{1,3,4,6,7,9}_phase4a.png` paths at `6.30 in` (`full_width=True` in DOCX).
  - In `build_docx.py`, explicitly set `line_spacing = 1.0` and `line_spacing_rule = WD_LINE_SPACING.SINGLE` on figure image paragraphs so Microsoft Word does not inherit `Normal`'s `Pt(12.2)` exact line height and crop inline figures.
- **Visual & Structural Inspection:**
  - **ReportLab PDF (`S1S2_routing_paper_review_phase4a.pdf`, `22` pages, `3,197,226 B`):** All `22` pages visually inspected; clean equations, tables (including repeated Table 6 header on Page 13), unclipped Figures 1–9, `[1]–[69]` references, zero `"nested"` occurrences.
  - **Microsoft Word DOCX (`S1S2_routing_paper_review_phase4a.docx`, `2,924,460 B`, exported via Word COM to `19` PDF pages):** All `19` Word-rendered pages visually inspected; all `9` figures render at full unclipped height (`Fig. 1` p.6, `Fig. 2` p.10, `Fig. 3` p.11, `Fig. 4` p.12, `Fig. 5` p.13, `Figs. 6–7` p.14, `Fig. 8` p.15, `Fig. 9` p.16), zero Phase 4A literal backticks remain, `69` numbered references, `8` Word tables, and all author/declaration placeholders intact.

---

## 5. Complete Phase 4A Deliverables Inventory (Observed SHA-256 Digests)

| Deliverable Artifact | Bytes | SHA-256 |
|---|---:|---|
| `generated_outputs/phase4a/fig12_ablation_phase4a.csv` | `1,041` | `F6B74E9571BBBF77498584F0FC35FBD012E86870D766583FE6FF042D64E5224A` |
| `generated_outputs/phase4a/responder_only_sensitivity.csv` | `1,040` | `3377E237255566ECA291BFC950E6F8D689B2B53E6D56CC4323A92D2B25D058B4` |
| `generated_outputs/phase4a/phase4a_metrics_recomputed.json` | `8,931` | `89A9CE8BAB3072333E8D94EA9DECF18E9E18B07DB403004A945A023C6B3DE42F` |
| `figure_scripts/phase4a/build_phase4a_ablation_and_tables.py` | `15,421` | `CB7584F430DD69B4D8523D92C679B10DC708BE57E4B30888ABCE95B25B226CA6` |
| `figure_scripts/phase4a/generate_fig01_phase4a.py` | `28,521` | `3BA4D23E987B4DC2DC5B98A0FE0F36F1D144AA237726E852883C28EEBF59C826` |
| `figure_scripts/phase4a/generate_fig03_phase4a.py` | `19,861` | `E13DD3B813A3EB70A707A87EF97F95A3555C3705341845ED616F4A6F80F6E8C0` |
| `figure_scripts/phase4a/generate_fig04_phase4a.py` | `17,031` | `8FE40178442B923653FA63A879A36D59BB01CF4CEB749A25F5DA0D19C544DC9F` |
| `figure_scripts/phase4a/generate_fig06_phase4a.py` | `21,372` | `A04B86245C5E47D3C2586E339093D2F73D71F1243509E73A1BD46721B8BDADA9` |
| `figure_scripts/phase4a/generate_fig07_phase4a.py` | `23,422` | `96DDBAF8DA4BAED55FC1626C8372D67B8F49E128F591F014DFD597432DEF3422` |
| `figure_scripts/phase4a/generate_fig09_phase4a.py` | `21,482` | `8474A75303A6D448E5FCDF0CCBC3ED238E50782A328D6F0DFCEA2094D71DF0E7` |
| `figure_scripts/phase4a/validate_phase4a.py` | `9,372` | `017094173AE27DE7BE0577D9E30C4CB7CEB1CF3CBA1009C937FFDF45C89BBBE7` |
| `final_figures_phase4a/fig01.png` / `.pdf` | `541,020` / `61,667` | `AA820C77...` / `1ED4E5FE...` |
| `final_figures_phase4a/fig03.png` / `.pdf` | `370,311` / `46,086` | `7A9F3EE8...` / `0CC53E6B...` |
| `final_figures_phase4a/fig04.png` / `.pdf` | `263,280` / `42,455` | `1A0D37FB...` / `898EE0FC...` |
| `final_figures_phase4a/fig06.png` / `.pdf` | `407,751` / `49,391` | `0EC5D1C9...` / `5EB313A7...` |
| `final_figures_phase4a/fig07.png` / `.pdf` | `280,091` / `52,599` | `85F68267...` / `F37B204C...` |
| `final_figures_phase4a/fig09.png` / `.pdf` | `363,503` / `44,257` | `5EED8281...` / `CE62AE47...` |
| `reports/final_manuscript/paper_build/figures_phase4a/fig01_phase4a.png`..`fig09_phase4a.png` | Byte-identical copies (`6/6`) | Match `final_figures_phase4a/fig0{1,3,4,6,7,9}.png` |
| `reports/final_manuscript/review_candidate/phase4a/S1S2_routing_paper_review_phase4a.docx` | `2,924,460` | `BA54D3C73CFA2C12A6BE30C62E9C686B398FE56CB2EE3CCF25730F7C2BCA765A` |
| `reports/final_manuscript/review_candidate/phase4a/S1S2_routing_paper_review_phase4a.pdf` | `3,197,226` | `A3AD34A5EE5F71C50F732622BB0EEF87486591928CB118CB89570B47EFF8FA8D` |
| `reports/final_manuscript/review_candidate/phase4a/references_phase4a.bib` | `15,023` | `A0B9B3A728D958B8D8F8DF273C03A4173E140C77CF072A76DABCA7832287FA1C` |
| `reports/PHASE4A_FIGURE_CORRECTION_VALIDATION.md` | `5,530` | `CB4FBB64A18637CE93BE1F9FFCB964E4E6A83EBEE218348FC0511A6464B16BE8` |

---

## 6. Remaining Open Scientific Items (Requires Phase 4B / New Experiments or Author Action)

1. Fresh untouched holdout set `E_new` with frozen routing thresholds calibrated on a separate dev-with-S2 split (`V_thresh`).
2. Live evaluation of `Jev`, clean `HYBRID` execution (`F1-03`), OOD / hybrid seam errors (`F8-05`), rationale/free-form S2 runs, learned domain classifier, and retry-tax `RT(r)` measurement.
3. Replacement of synthetic MCQ distractor artifacts and author submission placeholders (`[Affiliations to be added]`, `[Email to be added]`, `Statements and Declarations`, and open bibliography metadata checks).
