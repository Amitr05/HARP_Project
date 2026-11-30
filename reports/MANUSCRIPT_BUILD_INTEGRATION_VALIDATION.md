# HARP Manuscript Integration — Phase 3B Validation Report

**Date:** 2026-11-30  
**Repository / Worktree:** `c:\Users\abhis\Desktop\Research Paper\HARP_Project-final-figure-production`  
**Active Branch:** `final-figure-production` (`f69454704cc24151e0ad0ac5d469b4d308d241d3`)  
**Phase Scope:** Phase 3B dependency installation, figure integration (Figures 1–9), DOCX/PDF review candidate generation, and full post-build validation.

---

## Summary Result

- **Dependency Installation (`..\HARP_Project\.venv`):** **PASS** (`python-docx==1.2.0`, `reportlab==5.1.2`, `pymupdf==2.2` + 12 transitive packages added; `0` existing packages upgraded/removed; `pip check` passed cleanly; global Python installations untouched).
- **Phase 1 Canonical Validator:** **PASS** (`88` assertions: `84 PASS`, `0 FAIL`, `4 NOT VERIFIABLE`; `0/13` canonical SHA-256 mismatches).
- **Equation 8 Alignment (`paper_src.md`):** **PASS** (16/16 Boolean combinations match Sections 4.2–4.3 prose and Figure 1 flowchart; `paper_src.md` untouched during Phase 3B).
- **Figure Asset Copy (`final_figures/` → `paper_build/figures/`):** **PASS** (`9/9` PNG files byte-for-byte identical by SHA-256).
- **Review Candidate Builds (`review_candidate/`):** **PASS**
  - `reports/final_manuscript/review_candidate/S1S2_routing_paper_review.docx` (`2,864,754` B; `19` pages rendered via Microsoft Word; `9/9` embedded `word/media/image*.png` SHA-256 match)
  - `reports/final_manuscript/review_candidate/S1S2_routing_paper_review.pdf` (`3,137,251` B; `21` pages via ReportLab)
  - `reports/final_manuscript/review_candidate/references.bib` (`15,023` B; `69` entries)
- **Visual & Layout Inspection:** **PASS** (`21/21` ReportLab PDF pages and `19/19` Word-rendered DOCX pages inspected; zero clipped figures, zero upscaling, zero overlapping text, Equations `(1)–(8)` and Figure `1–9` captions verified).

---

## 0. Dependency Installation Verification

Installed strictly into `C:\Users\abhis\Desktop\Research Paper\HARP_Project\.venv\Scripts\python.exe` (Python `3.13.7 (tags/v3.13.7:bcee1c3, Aug 14 2025, 14:15:11) [MSC v.1944 64 bit (AMD64)]`, `pip 26.3`) with `--upgrade-strategy only-if-needed` after verifying `pip install --dry-run` proposed zero existing-package replacements:

| Item | Result |
|---|---|
| Approved packages installed | `python-docx==1.2.0`, `reportlab==5.1.2`, `pymupdf==2.2` |
| Transitive dependencies added (12) | `PyYAML==6.0.4`, `charset-normalizer==3.5.3`, `flatbuffers==25.12.19`, `lxml==6.2.1`, `networkx==3.7`, `onnxruntime==1.32.0`, `protobuf==7.36.2`, `psutil==7.2.2`, `pymupdf4llm==2.2`, `pymupdf_layout==2.2`, `tabulate==0.10.0`, `typing_extensions==4.16.0` |
| Freeze delta | Before: `20` packages → After: `35` packages (`20` unchanged, `15` added, `0` removed, `0` changed/upgraded) |
| `pip check` | `No broken requirements found.` (`exit code 0`) |
| Global Python interpreters | Untouched: `Python313` and `Python311` both report `{'docx': False, 'reportlab': False, 'pymupdf': False}` |

---

## 1. Equation 8 Alignment Check (`paper_src.md`)

- **File:** `reports/final_manuscript/paper_build/paper_src.md`
- **Size / Line Endings:** `62,999` bytes, `405` lines (`405` CRLF, `0` LF-only)
- **SHA-256 (post-Phase 3A, unchanged during Phase 3B):** `1FB309CAE90DC56967458E4C3F60EDD06BCFC85329967654260E176E50494695`
- **Line 158 (Equation 8):**
  ```text
  route(z, κ) = HYBRID if A(z, κ) = 0 ∧ D(κ) = 1 ∧ p̂₁(z) ≥ τ_c; S2_hybrid if A(z, κ) = 0 ∧ D(κ) = 1 ∧ p̂₁(z) < τ_c; S2_direct if A(z, κ) = 0 ∧ D(κ) = 0; S1 if A(z, κ) = 1 ∧ d̂(z) ≤ τ_d ∧ p̂₁(z) ≥ τ_c; S2 if A(z, κ) = 1 ∧ [d̂(z) > τ_d ∨ (d̂(z) ≤ τ_d ∧ p̂₁(z) < τ_c)]. {eq}
  ```
- **Verification (`verify_eq8.py`):** All 16 Boolean input combinations across `(A, D, d̂≤τ_d, p̂₁≥τ_c)` partition uniquely across Branches 1–5 (`{1: 2, 2: 2, 3: 4, 4: 2, 5: 6}`, sum `16`) and match Sections 4.2–4.3 prose and `generate_fig01_architecture.py` flowchart simulation identically.

---

## 2. Exact Figure Source → Manuscript Target Mapping

All nine approved PNGs from `final_figures/` were copied cleanly into the manuscript `paper_build/figures/` paths referenced by `paper_src.md`:

| Fig | Approved Source | Manuscript Asset Path (`paper_build/...`) | Bytes | Pixels (`W×H`) | Nominal DPI | SHA-256 (exact match `True`) |
|---:|---|---|---:|---:|---:|---|
| 1 | `final_figures/fig01.png` | `figures/fig01_harp_flow.png` | 540,607 | `3292×1827` | 299.9994 | `4D8CCE1B7162515B0A89CD4D4239083FFB181D5F04755DF95980B0E51BE64164` |
| 2 | `final_figures/fig02.png` | `figures/v3_fig_reliability.png` | 208,277 | `1497×1605` | 299.9994 | `945FAE4CA79A25B3F9F344A286EF4039E31A0A0DFECC6A32CC91B5E4E8F5B6F8` |
| 3 | `final_figures/fig03.png` | `figures/v3_fig_frontier.png` | 361,114 | `2264×1662` | 299.9994 | `D79734D1B65B74828B5E27AABB4C9795C47F5499082C04DCC8FA1DD70270A8C3` |
| 4 | `final_figures/fig04.png` | `figures/v3_fig_per_family.png` | 257,312 | `2343×1315` | 299.9994 | `754C8F6E69AAEC2A659E972117BFA084730C5F15186AE4D13424D8AEAD712095` |
| 5 | `final_figures/fig05.png` | `figures/v4/fig02_accuracy_by_source.png` | 216,519 | `2341×1255` | 299.9994 | `B7A35EF597E462C9C0D30D158AC7FED848A585D3AEA250FE4FDA89F43347BA6B` |
| 6 | `final_figures/fig06.png` | `figures/v4/fig03_cost_accuracy_pareto.png` | 401,084 | `2197×1543` | 299.9994 | `517579CF8C2E02394EEFADC82124404A7CCA40801FC77B5559C942D2673C71D8` |
| 7 | `final_figures/fig07.png` | `figures/v4_resolved/fig10_bootstrap_uncertainty.png` | 274,288 | `2505×1148` | 299.9994 | `9B55AF377C98508712A1F292F3E400078761825A7FED17935D347C80C8EC3B31` |
| 8 | `final_figures/fig08.png` | `figures/v4/fig11_failure_analysis.png` | 339,048 | `2285×1369` | 299.9994 | `0BCB889D779B8D077F2DF528AEB86636DB3F5807951D26CFD6D1370DFC5A2604` |
| 9 | `final_figures/fig09.png` | `figures/v4/fig12_ablation.png` | 333,695 | `2726×1299` | 299.9994 | `A39A8BCFC3D579B5CDD028D5C80911EED5E1AE6BDEA3BEEA06C308E015ABB366` |

---

## 3. Changes Made to Build Scripts

Only the two manuscript build scripts were modified for Phase 3B review candidate generation (`paper_src.md` was left untouched):

1. **`reports/final_manuscript/paper_build/build_docx.py`**
   - Output isolation: writes solely to `REVIEW_DIR` (`reports/final_manuscript/review_candidate/S1S2_routing_paper_review.docx` and `references.bib`).
   - Per-figure layout (`FIGURE_LAYOUT`, `FULL_FIG_W = 6.30`, `SINGLE_FIG_W = COL_W - 0.1 = 3.135`): keeps narrow single-panel Figure 2 in 2-column mode at `3.135 in`, and uses continuous sections (`ensure_col_mode`, `WD_SECTION.CONTINUOUS`, `different_first_page_header_footer = False`) to render Figure 1 and dense/multi-panel Figures 3–9 in 1-column full-width span (`6.300 in`), capped at natural 300-DPI width.
   - Image clipping fix & caption keeping: overrides the inherited `Normal` exact line spacing (`Pt(12.2)`) on figure paragraphs with `WD_LINE_SPACING.SINGLE` (`line_spacing = 1.0`), preventing Word vertical bottom-to-top image slicing; sets `keep_with_next = True` and `keep_together = True` on figure paragraphs and aligns full-width captions via symmetric `left_indent`/`right_indent`.
   - Equation formatting: centers Equations `(1)–(7)` with right-aligned `(n)` tab stops (`COL_W / 2.0`, `COL_W`), and renders multi-branch Equation 8 inside a borderless 2-column table (`eq_tbl`: `COL_W - 0.34 in` for left-aligned 5-branch lines with break after `∨`, `0.34 in` vertically centered `(8)`, zero left/right cell padding).

2. **`reports/final_manuscript/paper_build/build_pdf.py`**
   - Cross-platform font lookup: falls back to Matplotlib's bundled `fonts/ttf/` directory (`DejaVuSerif.ttf`, `DejaVuSans*.ttf`) when `/usr/share/fonts/truetype/dejavu/` is absent on Windows. (Verified all 29 non-ASCII codepoints in `paper_src.md` are supported in `DejaVuSerif.ttf`.)
   - Output isolation: writes solely to `reports/final_manuscript/review_candidate/S1S2_routing_paper_review.pdf`.
   - Per-figure non-upscaling sizing (`FIGURE_WIDTH_PDF_IN`): sets `4.500 in` for Figure 2 (`< 4.990 in` natural width) and `6.300 in` for Figures 1 and 3–9 (`target_w_in = min(FIGURE_WIDTH_PDF_IN[rel], nat_w_in, W / inch)`), preserving aspect ratio inside `KeepTogether([img, caption])`.
   - Equations `(1)–(8)`: adds `EQ_COUNT` and borderless 2-column `eq_tbl` (`W - 12 mm`, `12 mm`) wrapped in `KeepTogether`, preserving right-aligned `(1)–(8)` and clean indented branch lines (`eq_multi` style) for Equation 8.

---

## 4. Generated Review Candidate Artifacts

| Artifact | Bytes | Pages | SHA-256 |
|---|---:|---:|---|
| `reports/final_manuscript/review_candidate/S1S2_routing_paper_review.docx` | 2,864,754 | 19 (Word render) | `613173C5592A0980B36B237B0752A7B3E2E301F7B914F59B0C59B01FC9670037` |
| `reports/final_manuscript/review_candidate/S1S2_routing_paper_review.pdf` | 3,137,251 | 21 (ReportLab) | `5DFF6945DE6C17D9FEC323889F29F4C66B5C421866B3459D6088FEBB7A97E779` |
| `reports/final_manuscript/review_candidate/references.bib` | 15,023 | — | `A0B9B3A728D958B8D8F8DF273C03A4173E140C77CF072A76DABCA7832287FA1C` |

---

## 5 & 6. Per-Figure Dimensions, Scaling, Effective DPI & Non-Upscaling Proof

All nine figures are downscaled relative to their natural 300-DPI PNG sizes (`0.574×` to `0.902×`), achieving effective print resolutions of **332.7–522.5 DPI** with zero upscaling and exact aspect-ratio preservation:

| Fig | Natural W (`px/300`) | DOCX Rendered `W×H` (in) | DOCX Layout / Scale / EffDPI | Word Page | PDF Rendered `W×H` (in) | PDF Scale / EffDPI | PDF Page |
|---:|---:|---:|---|---:|---:|---|---:|
| 1 | `10.973` | `6.300 × 3.496` | `1-col full` / `0.574×` / `522.5` | 6 | `6.300 × 3.496` | `0.574×` / `522.5` | 7 |
| 2 | `4.990` | `3.135 × 3.361` | `2-col single` / `0.628×` / `477.5` | 9 | `4.500 × 4.825` | `0.902×` / `332.7` | 11 |
| 3 | `7.547` | `6.300 × 4.625` | `1-col full` / `0.835×` / `359.4` | 11 | `6.300 × 4.625` | `0.835×` / `359.4` | 13 |
| 4 | `7.810` | `6.300 × 3.536` | `1-col full` / `0.807×` / `371.9` | 11 | `6.300 × 3.536` | `0.807×` / `371.9` | 13 |
| 5 | `7.803` | `6.300 × 3.377` | `1-col full` / `0.807×` / `371.6` | 13 | `6.300 × 3.377` | `0.807×` / `371.6` | 15 |
| 6 | `7.323` | `6.300 × 4.425` | `1-col full` / `0.860×` / `348.7` | 13 | `6.300 × 4.425` | `0.860×` / `348.7` | 15 |
| 7 | `8.350` | `6.300 × 2.887` | `1-col full` / `0.754×` / `397.6` | 14 | `6.300 × 2.887` | `0.754×` / `397.6` | 16 |
| 8 | `7.617` | `6.300 × 3.774` | `1-col full` / `0.827×` / `362.7` | 15 | `6.300 × 3.774` | `0.827×` / `362.7` | 17 |
| 9 | `9.087` | `6.300 × 3.002` | `1-col full` / `0.693×` / `432.7` | 15 | `6.300 × 3.002` | `0.693×` / `432.7` | 17 |

---

## 7. DOCX Embedded Media Hash Verification

Inspecting `word/document.xml` blips and `word/media/` inside `S1S2_routing_paper_review.docx` confirms `9/9` byte-for-byte matches against `final_figures/fig01.png`..`fig09.png`:

- `rId11 → word/media/image1.png`: MATCH (`4D8CCE1B7162515B0A89CD4D4239083FFB181D5F04755DF95980B0E51BE64164`)
- `rId12 → word/media/image2.png`: MATCH (`945FAE4CA79A25B3F9F344A286EF4039E31A0A0DFECC6A32CC91B5E4E8F5B6F8`)
- `rId13 → word/media/image3.png`: MATCH (`D79734D1B65B74828B5E27AABB4C9795C47F5499082C04DCC8FA1DD70270A8C3`)
- `rId14 → word/media/image4.png`: MATCH (`754C8F6E69AAEC2A659E972117BFA084730C5F15186AE4D13424D8AEAD712095`)
- `rId15 → word/media/image5.png`: MATCH (`B7A35EF597E462C9C0D30D158AC7FED848A585D3AEA250FE4FDA89F43347BA6B`)
- `rId16 → word/media/image6.png`: MATCH (`517579CF8C2E02394EEFADC82124404A7CCA40801FC77B5559C942D2673C71D8`)
- `rId17 → word/media/image7.png`: MATCH (`9B55AF377C98508712A1F292F3E400078761825A7FED17935D347C80C8EC3B31`)
- `rId18 → word/media/image8.png`: MATCH (`0BCB889D779B8D077F2DF528AEB86636DB3F5807951D26CFD6D1370DFC5A2604`)
- `rId19 → word/media/image9.png`: MATCH (`A39A8BCFC3D579B5CDD028D5C80911EED5E1AE6BDEA3BEEA06C308E015ABB366`)

---

## 8. Caption Association and Formatting

- **DOCX:** All 9 figure paragraphs carry `keepNext=True`, `keep_together=True`, `lineRule=auto`, `line=240` (`SINGLE` `1.0`). All 9 captions carry `fig1`–`fig9` bookmarks and a bold `Fig. N` prefix, and sit directly below their figures on the same page (`dpage_06, 09, 11, 13, 14, 15`).
- **PDF:** All 9 figures and captions are grouped via `KeepTogether([img, Paragraph(...)])`, bold `<b>Fig. N</b>` prefix, verified on the same PDF page (`capOnSamePage=True` `9/9`: Pages 7, 11, 13, 15, 16, 17).
- **Verbatim Agreement:** All 9 captions match `100%` verbatim between DOCX and PDF after whitespace normalization (`verify_phase3b.py`).

---

## 9 & 10. Equation 8 Readability & Equations `(1)–(8)` Consistency

- **Equation 8 (`route(z, κ)`):**
  - Rendered cleanly on Word-rendered Page 6 (`eq_tbl`, Table 3 in DOCX structure) and ReportLab PDF Page 6 (`eq_tbl` + `KeepTogether`), with right-aligned `(8)` and all 5 branches (`HYBRID`, `S2_hybrid`, `S2_direct`, `S1`, `S2`) plus all Unicode operators (`κ`, `∧`, `∨`, `≤`, `≥`, `p̂₁`, `d̂`, `τ_c`, `τ_d`) intact.
- **Equations `(1)–(8)`:** All 8 numbered equations `(1)` through `(8)` appear sequentially and cleanly in both DOCX (`Paragraph` equations `(1)–(7)` + `eq_tbl` `(8)`, Word Pages 4–6) and PDF (`eq_tbl` `(1)–(8)`, PDF Pages 5–6).

---

## 11. Cross-Format Consistency (DOCX vs PDF)

| Element | DOCX Review Candidate | PDF Review Candidate | Status |
|---|---|---|---|
| Title | `Typed Fast and Slow: Admissibility-Aware Routing between a System-1 Decision Model and System-2 Language Models` | Identical (`True`) | Match |
| Authors | `Amit Ravi Mishra, Abhishek Deshmukh` | Identical (`True`) | Match |
| Headings | `33` (`1 Introduction` … `References`) | `33` (`missing_in_pdf: []`) | Match |
| Equations | `(1)–(8)` | `(1)–(8)` | Match |
| Figures & Captions | Figs. `1–9` (9 embedded PNGs) | Figs. `1–9` (9 embedded images) | Match (`100%` verbatim captions) |
| Data Tables | `7` data tables (Tables 1–7) | `7` data tables (Tables 1–7) | Match (note pre-existing `Table 1` vs `Table 1.` caption punctuation difference) |
| Bibliography | `69` numbered references (`1.`–`69.`) + `69`-entry `references.bib` | `69` cited refs (`[1]`–`[69]`) | Match |

---

## 12. Original Untouched Files & `TABLES/*` Verification

All pre-existing manuscript outputs and `TABLES/*` snapshots remain bit-for-bit untouched:

- `reports/final_manuscript/Research_Paper_Final.docx`: `723,282` B | SHA-256 `A3D2461759222170DAD88F898F7D1E3AF47DB0A44FE41A817D5B4BBAF70E6826`
- `reports/final_manuscript/Research_Paper_Final.pdf`: `929,080` B | SHA-256 `F2D8B01FEEED6FAF082A408AFE5DF9BDC1971CD085BB0498817FF9D10ED48938`
- `reports/final_manuscript/Research_Paper_Final_source.md`: `62,247` B | SHA-256 `511F898F90254A99B0030045631D250723D15F3C0B189914149D1F5D9D53743F`
- `reports/final_manuscript/paper_build/S1S2_routing_paper.docx`: `723,282` B | SHA-256 `A3D2461759222170DAD88F898F7D1E3AF47DB0A44FE41A817D5B4BBAF70E6826`
- `reports/final_manuscript/paper_build/S1S2_routing_paper.pdf`: `929,080` B | SHA-256 `F2D8B01FEEED6FAF082A408AFE5DF9BDC1971CD085BB0498817FF9D10ED48938`
- `reports/final_manuscript/paper_build/references.bib`: `15,023` B | SHA-256 `A0B9B3A728D958B8D8F8DF273C03A4173E140C77CF072A76DABCA7832287FA1C`
- `reports/final_manuscript/TABLES/*`: all `24` files unchanged, including baseline hashes:
  - `fig09_latency.csv`: `138` B | `A61F60F6B59E8A3230FCC41B630EC951F061ADFABE691A2C23A5E2DEC745BA17`
  - `fig10_bootstrap.csv`: `382` B | `9FBCB7E5E2657E2EE9321D5E19DE08D6BFC3E44ACB143304C53949DB47E8F206`
  - `RESULTS_VERIFICATION.csv`: `5,836` B | `53F45CB2500A9032AF0492357CE6ECC93829AA10ABA4F1C61D0BD0735D3A49D3`

---

## 13. Canonical Sources & Phase 1 Validator

Running `..\HARP_Project\.venv\Scripts\python.exe -B figure_scripts\validate_figure_data.py` after the review builds passed cleanly:

- **Summary:** `total=88 | PASS=84 | FAIL=0 | NOT VERIFIABLE=4` (`GUARD-11`, `GUARD-12` OS unprivileged symlink; `F1-03` unexecuted conceptual `HYBRID`; `F8-05` unmeasured OOD/hybrid categories).
- **13 Canonical Source SHA-256 Hashes (`0/13` mismatches):**
  - `original_logs/route_v3.json`: `0CA5B5449DB4C084FFAEFDA57F6AD0F1ADBF242A3BAA0DB72A6C0C9284A37517`
  - `original_logs/route_v3_rows.jsonl`: `0F1CCC1CAF98103B8547F9AD7864A77BEEDC3FC4C648CA7256537EEEB7978CCA`
  - `original_logs/route_v3_paired.json`: `79D14CA520DC5DC2003BA6B646E0A44E05DA0C2828DD23795DDB2C803AF55F2E`
  - `original_logs/s1_selection.json`: `812BA5F90AAB1DB1125D0442EAD135A838744FF5AC3121486A94179E754F43A6`
  - `original_logs/clean_split_manifest.json`: `1952BAD0DDE0C9F1242776FA7BF0FB6FC87AF8D4515AC42470149262CF378B95`
  - `generated_outputs/csv_v4_resolved/heldout_item_table.csv`: `BF44BE30907E40063373511F6D097639ADE7A4703F72D504C7B7ED430056FC11`
  - `generated_outputs/csv_v4_resolved/fig02_accuracy_by_source.csv`: `F761EEF73123452699D56D4E392E10D299E134FD2A2ED2480C88B00C30FA1614`
  - `generated_outputs/csv_v4_resolved/fig03_cost_accuracy.csv`: `96B4D6EDBC269366A159663DE77A2215AF0AFB7F31C0BA2B63C7675A41A9C39F`
  - `generated_outputs/csv_v4_resolved/fig10_bootstrap.csv`: `E625317D56FE5D200108B45151170FD75A1510F56CEDE36614260202C47A504E`
  - `generated_outputs/csv_v4_resolved/fig11_failure_counts.csv`: `02E28953A54F37DCEE3FFC674512B41F1123C33888555151FABCBBF2EEC5AA03`
  - `generated_outputs/csv_v4_resolved/fig12_ablation.csv`: `0AB754313BCDB5C4F0F2CF3D5E2FCDE44C70249051EB580E9E6DC68DC573BD65`
  - `generated_outputs/analysis/violations_offline.json`: `B506CA780D57AFCF9D9147AEDC5AA10377BE53CE3BD84F815624E09DB2C64303`
  - `datasets/bench_v02_items_provenance.jsonl`: `F3A124EE6D9D731A64ADE667F3D90E509821925B8D45F14DBDD60C2E630DCB3D`

---

## 14. Repository Hygiene & Protected Scope Verification

- **`final_figures/`:** Contains exclusively the 18 approved outputs (`fig01.{png,pdf}` through `fig09.{png,pdf}`); `0/16` mismatches on prior figures `2–9`, Figure 1 unchanged (`fig01.png` SHA-256 `4D8CCE1B...`, `fig01.pdf` `CA795764F687632827510502433529721C40093A42C855A36626F4D39FE24883`).
- **`figure_scripts/`:** All 9 figure generator scripts unchanged (verified SHA-256s in `verify_eq8.py`).
- **Python bytecode:** `0` `__pycache__` directories or `.pyc` files inside the repository (excluding `.venv`).
- **Branches & worktrees:** `HARP_Project` (`master`, commit `72ff4a15a00a9de67d9c16c84c41a01b434ccab1`) and `visualization-recreation` (`307cd539761f04147282968c586c9d441eb51f42`) remain untouched. Only `paper_src.md`, `build_docx.py`, and `build_pdf.py` are modified tracked files in `final-figure-production`; no git commit or push was performed.

---

## 15. Visual Page Inspection (Word Render & ReportLab PDF)

- **ReportLab PDF (`S1S2_routing_paper_review.pdf`, 21 pages):** All `21/21` pages exported at `150 DPI` and visually inspected. Clean margins, running footer, crisp vector/300-DPI figure renders, Equations `(1)–(5)` on Page 5 and `(6)–(8)` on Page 6, Figure 1 (Page 7), Figure 2 (Page 11), Figures 3–4 (Page 13), Figures 5–6 (Page 15), Figure 7 (Page 16), Figures 8–9 (Page 17), zero cropped or overlapping elements.
- **Microsoft Word DOCX Render (`S1S2_routing_paper_review.docx`, 19 pages):** Exported via Word COM automation to PDF and rasterized across all `19/19` pages (`nonws_chars` from `413` on dual-figure full-width pages up to `5,702` on dense prose/reference pages). Visually inspected all `19/19` pages (`dpage_01`–`dpage_19`): continuous section switching and `"Page X of 19"` headers (`SN Computer Science` / `Draft manuscript, not yet submitted` on Page 1) render cleanly, Equation 8 (`dpage_06`) is legible with `(8)` right-aligned, and all 9 figures (`dpage_06, 09, 11, 13, 14, 15`) display completely unclipped.

---

## 16. Remaining Non-Phase-3B / Pre-Existing Observations

1. **Pre-existing `TABLES/fig10_bootstrap.csv` snapshot:** `reports/final_manuscript/TABLES/fig10_bootstrap.csv` retains its original pre-resolution SHA-256 (`9FBCB7E5E2657E2EE9321D5E19DE08D6BFC3E44ACB143304C53949DB47E8F206`) because modifying `TABLES/*` is outside Phase 3B scope; Figure 7 and manuscript prose match `generated_outputs/csv_v4_resolved/fig10_bootstrap.csv`.
2. **Pre-existing `build_pdf.py` footer slice:** The pre-existing `note[:120]` truncation in `build_pdf.py`'s footer callback leaves `"This is not the Spr"` at the end of the footer string; retained unchanged outside Phase 3B scope.
3. **Pre-existing PDF `Table 1` caption / body split:** On ReportLab PDF Page 2, `Table 1.` caption sits at the bottom of Page 2 while its 7-row table starts at the top of Page 3 (`table_block` wrapping inherited from original `build_pdf.py`).
4. **Pre-existing DOCX narrow column wrapping in `Table 2` / `Table 5`:** Inside the 2-column body (`COL_W = 3.235 in`), multi-column `Table 2` (Pages 3–4) and `Table 5` wrap tightly across column boundaries; all data remain readable and original table structure/content were not altered.
5. **Working tree status:** Phase 1–3B outputs remain uncommitted on `final-figure-production`, awaiting explicit user instruction before any git commit or branch merge.
