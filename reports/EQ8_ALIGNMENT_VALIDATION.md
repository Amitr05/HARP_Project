# HARP Manuscript Integration — Equation 8 Alignment Validation Report

**Date:** 2026-11-29  
**Phase:** Phase 3A — Correct Equation 8 Routing Definition  
**Repository:** `Amitr05/HARP_Project`  
**Isolated Feature Worktree:** `c:\Users\abhis\Desktop\Research Paper\HARP_Project-final-figure-production` (`final-figure-production`, head `f694547`)  
**Modified Tracked File:** `reports/final_manuscript/paper_build/paper_src.md` (lines 158 and 160 only)  
**Created Report:** `reports/EQ8_ALIGNMENT_VALIDATION.md`

---

## 1. Original Equation 8 Wording

Located at `reports/final_manuscript/paper_build/paper_src.md`, Section 4.2, line 158 (original SHA-256 `511F898F90254A99B0030045631D250723D15F3C0B189914149D1F5D9D53743F`, `62,247 B`, `405 CRLF` lines, unmodified in Git prior to this edit):

```markdown
> route(z) = S1 if A(z, κ) = 1 ∧ d̂(z) ≤ τ_d ∧ p̂₁(z) ≥ τ_c; otherwise S2, or HYBRID when κ is decomposable. {eq}
```

Original adjacent paragraph at line 160:

```markdown
Stage 1 is the admissibility gate. It is evaluated from the declared contract, so it is exact and costs nothing. If the gate fails and the contract is decomposable, the item is sent to hybrid composition; if the contract is monolithic, the item goes to S2. By construction the gate produces no feasibility violation, so FVR = 0 for any router that applies it. Stage 2 is the difficulty gate of Section 4.1. Stage 3 is the confidence gate: S1 runs first, and if p̂₁ < τ_c, the item is deferred to S2. A deferral is a legitimate cascade step, not a violation, so its cost is charged to both attempts. The reference confidence threshold is τ_c = 0.65.
```

---

## 2. Corrected Equation 8 & Adjacent Clarification

Edited Equation 8 at `reports/final_manuscript/paper_build/paper_src.md`, Section 4.2, line 158:

```markdown
> route(z, κ) = HYBRID if A(z, κ) = 0 ∧ D(κ) = 1 ∧ p̂₁(z) ≥ τ_c; S2_hybrid if A(z, κ) = 0 ∧ D(κ) = 1 ∧ p̂₁(z) < τ_c; S2_direct if A(z, κ) = 0 ∧ D(κ) = 0; S1 if A(z, κ) = 1 ∧ d̂(z) ≤ τ_d ∧ p̂₁(z) ≥ τ_c; S2 if A(z, κ) = 1 ∧ [d̂(z) > τ_d ∨ (d̂(z) ≤ τ_d ∧ p̂₁(z) < τ_c)]. {eq}
```

Equivalent mathematical LaTeX piecewise representation (rendered in `paper_src.md` using the manuscript's native single-line `> ... {eq}` Unicode format required by `build_docx.py` lines 494–507 and `build_pdf.py` lines 60 and 151–153 so equation numbering remains exact `(8)` and raw LaTeX tokens are not printed verbatim into `.docx`/`.pdf`):

$$\operatorname{route}(z,\kappa)=
\begin{cases}
\mathrm{HYBRID}, & A(z,\kappa)=0,\ D(\kappa)=1,\ \hat p_1(z)\geq\tau_c,\\
\mathrm{S2}_{\mathrm{hybrid}}, & A(z,\kappa)=0,\ D(\kappa)=1,\ \hat p_1(z)<\tau_c,\\
\mathrm{S2}_{\mathrm{direct}}, & A(z,\kappa)=0,\ D(\kappa)=0,\\
\mathrm{S1}, & A(z,\kappa)=1,\ \hat d(z)\leq\tau_d,\ \hat p_1(z)\geq\tau_c,\\
\mathrm{S2}, & A(z,\kappa)=1,\ [\hat d(z)>\tau_d\ \lor\ (\hat d(z)\leq\tau_d\land\hat p_1(z)<\tau_c)].
\end{cases}$$

Edited adjacent clarifying paragraph at line 160:

```markdown
Stage 1 is the admissibility gate. It is evaluated from the declared contract, so it is exact and costs nothing. Here D(κ) ∈ {0, 1} indicates whether κ is decomposable (Section 4.3). If Stage 1 fails (A(z, κ) = 0) and κ is monolithic (D(κ) = 0), the item goes directly to monolithic S2 (S2_direct); if κ is decomposable (D(κ) = 1), gated hybrid composition runs S1 first on the typed component, returning HYBRID when p̂₁(z) ≥ τ_c and escalating to S2 (S2_hybrid) when p̂₁(z) < τ_c. By construction the admissibility gate produces no feasibility violation, so FVR = 0 for any router that applies it. For admissible requests (A(z, κ) = 1), Stage 2 is the difficulty gate of Section 4.1 (d̂(z) > τ_d defers directly to S2), and Stage 3 is the confidence gate: S1 runs first, S1 is selected when p̂₁(z) ≥ τ_c, and the item defers to S2 when p̂₁(z) < τ_c. A deferral is a legitimate cascade step, not a violation, so its cost is charged to both attempts. Here τ_c denotes the applicable confidence threshold: baseline/legacy defaults are τ_d = 0.45 and τ_c = 0.65, whereas HARP-v3 instantiates τ_c per task family via nested cross-validation thresholds τ_c,f (Section 6).
```

---

## 3. Exact Reason for the Correction

The original Equation 8 (`route(z) = ...; otherwise S2, or HYBRID when κ is decomposable`) had three precision gaps:
1. It omitted contract dependence `κ` on the LHS (`route(z)` instead of `route(z, κ)`).
2. It omitted the required `HYBRID` confidence condition (`p̂₁(z) ≥ τ_c`), conflicting with Section 4.3 (`line 168`: *"In the gated implementation, S1 decides first; if its confidence is below τ_c, the item escalates to S2 and is not hybrid"*).
3. It failed to separate the three distinct `S2` paths (`S2_direct` when $A=0, D=0$; `S2_hybrid` when $A=0, D=1, \hat{p}_1 < \tau_c$; and standard `S2` deferral when $A=1$ and either Stage 2 difficulty or Stage 3 confidence fails) and omitted defining $D(\kappa) \in \{0, 1\}$ and qualifying $\tau_{c,f}$.

---

## 4. Sections 4.1–4.3 Consistency Review

- **Section 4.1 (`lines 146–152`, untouched):** Equation 7 (`line 150`) matches `0.18·hops + 0.20·1[ambiguity = high] + 0.15·1[knowledge = external] + 0.10·1[prompt tokens > 200]` and `τ_d = 0.45` (`line 152`). No contradictions.
- **Section 4.2 (`lines 154–164`, lines 158 & 160 updated):** Line 158 now states all 5 mutually exclusive branches (`route(z, κ)`). Line 160 now explicitly defines `D(κ) ∈ {0, 1}`, distinguishes monolithic direct `S2` (`S2_direct`) from decomposable gated hybrid (`HYBRID` for $\hat{p}_1 \ge \tau_c$ vs. `S2_hybrid` escalation for $\hat{p}_1 < \tau_c$), states `S1` selection vs. Stage 2/3 deferral for $A=1$, and qualifies $\tau_c$. Line 162 (`fig01_harp_flow.png` caption link) and line 164 left untouched until authorized integration.
- **Section 4.3 (`lines 166–168`, untouched):** Existing sentence *"In the gated implementation, S1 decides first; if its confidence is below τ_c, the item escalates to S2 and is not hybrid."* already matches Branch 1 (`HYBRID`) and Branch 2 (`S2_hybrid`) verbatim.

---

## 5. Threshold Notation Explanation

- `τ_d = 0.45` and `τ_c = 0.65` are preserved and explicitly qualified as **baseline/legacy defaults** (legacy rule `H1`, consistent with Section 4.1 and Section 6 line 229).
- In the piecewise definition, `τ_c` represents the **applicable confidence threshold**, and the immediately adjacent sentence at line 160 clarifies that **HARP-v3 instantiates `τ_c` per task family via nested cross-validation thresholds `τ_c,f` (Section 6)**, without assuming `0.65` across all HARP-v3 families and without inventing numerical per-family thresholds.

---

## 6. Exhaustive 16-Combination Boolean Truth Table

Verified by parsing all 5 clauses verbatim from `paper_src.md` line 158 (`eval_eq8_branch_clauses`), evaluating Section 4.2–4.3 prose semantics (`eval_prose_rules`), and cross-checking against Figure 1's `simulate_flowchart()` across all $2^4 = 16$ states (`0` mismatches, unique branch match per state):

| Row | `A(z,κ)` | `D(κ)` | `d̂(z) ≤ τ_d` | `p̂₁(z) ≥ τ_c` | Eq. 8 Branch | Prose Branch | Fig. 1 Branch | Outcome |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :--- |
| 1 | `0` | `0` | `False` | `False` | `B3` | `B3` | `B3` | `S2_direct` |
| 2 | `0` | `0` | `False` | `True` | `B3` | `B3` | `B3` | `S2_direct` |
| 3 | `0` | `0` | `True` | `False` | `B3` | `B3` | `B3` | `S2_direct` |
| 4 | `0` | `0` | `True` | `True` | `B3` | `B3` | `B3` | `S2_direct` |
| 5 | `0` | `1` | `False` | `False` | `B2` | `B2` | `B2` | `S2_hybrid` |
| 6 | `0` | `1` | `False` | `True` | `B1` | `B1` | `B1` | `HYBRID` |
| 7 | `0` | `1` | `True` | `False` | `B2` | `B2` | `B2` | `S2_hybrid` |
| 8 | `0` | `1` | `True` | `True` | `B1` | `B1` | `B1` | `HYBRID` |
| 9 | `1` | `0` | `False` | `False` | `B5` | `B5` | `B5` | `S2` |
| 10 | `1` | `0` | `False` | `True` | `B5` | `B5` | `B5` | `S2` |
| 11 | `1` | `0` | `True` | `False` | `B5` | `B5` | `B5` | `S2` |
| 12 | `1` | `0` | `True` | `True` | `B4` | `B4` | `B4` | `S1` |
| 13 | `1` | `1` | `False` | `False` | `B5` | `B5` | `B5` | `S2` |
| 14 | `1` | `1` | `False` | `True` | `B5` | `B5` | `B5` | `S2` |
| 15 | `1` | `1` | `True` | `False` | `B5` | `B5` | `B5` | `S2` |
| 16 | `1` | `1` | `True` | `True` | `B4` | `B4` | `B4` | `S1` |

---

## 7. Branch Reachability Counts

- **B1 (`HYBRID`):** `2` states (Rows 6, 8)
- **B2 (`S2_hybrid`):** `2` states (Rows 5, 7)
- **B3 (`S2_direct`):** `4` states (Rows 1–4)
- **B4 (`S1`):** `2` states (Rows 12, 16)
- **B5 (`S2` deferral):** `6` states (Rows 9–11, 13–15)
- **Total:** `16 / 16` combinations uniquely partitioned; `0` multi-branch hits; `0` uncovered states; all 5 branches reachable.

---

## 8. Files Modified and Created

- **Modified:** `reports/final_manuscript/paper_build/paper_src.md` (lines 158 and 160 only)
- **Created:** `reports/EQ8_ALIGNMENT_VALIDATION.md`

---

## 9. Original and Final Manuscript SHA-256

| State | File Size (Bytes) | Line Count & Endings | SHA-256 Digest |
| :--- | ---: | :--- | :--- |
| **Original (`HEAD`)** | `62,247` | `405` (`crlf=405, lf_only=0`) | `511F898F90254A99B0030045631D250723D15F3C0B189914149D1F5D9D53743F` |
| **Final (Edited)** | `62,999` | `405` (`crlf=405, lf_only=0`) | `1FB309CAE90DC56967458E4C3F60EDD06BCFC85329967654260E176E50494695` |

---

## 10. Git Diff Summary

`git diff --check` exited with code `0` (zero whitespace errors). `git diff --name-only` returned solely `reports/final_manuscript/paper_build/paper_src.md`, containing a single 2-line contiguous replacement at `@@ -155,9 +155,9 @@` (lines 158 and 160).

---

## 11. All 18 Figure-File Hash Comparisons (`fig01`–`fig09`, `0/18` Mismatches)

| File | Bytes | SHA-256 Digest | Status |
| :--- | ---: | :--- | :---: |
| `final_figures/fig01.png` | `540,607` | `4D8CCE1B7162515B0A89CD4D4239083FFB181D5F04755DF95980B0E51BE64164` | Intact |
| `final_figures/fig01.pdf` | `60,902` | `CA795764F687632827510502433529721C40093A42C855A36626F4D39FE24883` | Intact |
| `final_figures/fig02.png` | `208,277` | `945FAE4CA79A25B3F9F344A286EF4039E31A0A0DFECC6A32CC91B5E4E8F5B6F8` | Intact |
| `final_figures/fig02.pdf` | `48,210` | `D1CC7214BFEEB3C2D496EE3C94B7FC135A55ACC7F07C4EA7121D32CAEF09E70C` | Intact |
| `final_figures/fig03.png` | `361,114` | `D79734D1B65B74828B5E27AABB4C9795C47F5499082C04DCC8FA1DD70270A8C3` | Intact |
| `final_figures/fig03.pdf` | `45,963` | `07CBB4A5C273CD76002A4F96193ADFB4E16E1E519651276E9B71426E18212A92` | Intact |
| `final_figures/fig04.png` | `257,312` | `754C8F6E69AAEC2A659E972117BFA084730C5F15186AE4D13424D8AEAD712095` | Intact |
| `final_figures/fig04.pdf` | `42,018` | `4DB42192491229A200F235147D54D32AA98761C7B8C2C59143ACCDB978FF47FD` | Intact |
| `final_figures/fig05.png` | `216,519` | `B7A35EF597E462C9C0D30D158AC7FED848A585D3AEA250FE4FDA89F43347BA6B` | Intact |
| `final_figures/fig05.pdf` | `42,688` | `C8BAD8CD1030B417F08C40D4B09AEB17774BC7F7D436C763602592119A3E0658` | Intact |
| `final_figures/fig06.png` | `401,084` | `517579CF8C2E02394EEFADC82124404A7CCA40801FC77B5559C942D2673C71D8` | Intact |
| `final_figures/fig06.pdf` | `48,951` | `0738E6A839CB854062C3339EB60B7D1D321256367E65A72D3CFB5C09C0FF9552` | Intact |
| `final_figures/fig07.png` | `274,288` | `9B55AF377C98508712A1F292F3E400078761825A7FED17935D347C80C8EC3B31` | Intact |
| `final_figures/fig07.pdf` | `51,560` | `4867A10449ECE52BC8AE4BF6BF71A45AEE3F691AA99C547065C931191089C0A9` | Intact |
| `final_figures/fig08.png` | `339,048` | `0BCB889D779B8D077F2DF528AEB86636DB3F5807951D26CFD6D1370DFC5A2604` | Intact |
| `final_figures/fig08.pdf` | `51,717` | `EB85B2C4CD0BFBB1F36A20E525A39D47E47EAD951B2F2D5B3537AE2029B8B066` | Intact |
| `final_figures/fig09.png` | `333,695` | `A39A8BCFC3D579B5CDD028D5C80911EED5E1AE6BDEA3BEEA06C308E015ABB366` | Intact |
| `final_figures/fig09.pdf` | `43,276` | `2E036E11E4A3E983361224105049E059C3A6BEE60607D304367166E04AE40460` | Intact |

All nine generator scripts (`figure_scripts/generate_fig01..09*.py`), `fig_style_and_io.py`, and `validate_figure_data.py` remain unchanged (`generate_fig01` `409CDD09D7190F99138644FDEB64D6F1760A10B7D77406B0AF313B16B255F8D3`, `generate_fig02` `EC207EA9F7D82BB07847C90AF8AB53DFE388F9511AB4EB8A2B27DB50FD545A7A`, `generate_fig03` `E1DD9C4630CB9779E00F85FCDC7F850EA284546A8FF4B77BCB7E539AC2565530`, `generate_fig04` `6B883EF748A16EC8F92C754D0DB3D0A04FABDBC466185466305EE458504E0133`, `generate_fig05` `CF880D1124C87359236EA267E5861594C5678AA95CFA8460C1EDA60A931D76A0`, `generate_fig06` `373CA8179D6CA5263D50C1612185FB23D74834EF59D0C7D8CD6BB48B84490645`, `generate_fig07` `C1540E7211FBDC788B004B69CC5AFAE8F15E657734DEE7B324A02880F62B9FD1`, `generate_fig08` `0AB7373719073F7C2CC1CE867C9A073254532978298BFAF7F47F1ECD16C818FB`, `generate_fig09` `94DBB0B1F67EC34AD6871BAF090EDA94003285381AE21E7FC15E677AA65F58B3`).

---

## 12. All 13 Canonical Source Hash Comparisons (`0/13` Mismatches)

| # | Canonical Source Path | Observed SHA-256 Digest | Status |
| :-: | :--- | :--- | :---: |
| 1 | `original_logs/route_v3.json` | `0CA5B5449DB4C084FFAEFDA57F6AD0F1ADBF242A3BAA0DB72A6C0C9284A37517` | OK |
| 2 | `original_logs/route_v3_rows.jsonl` | `0F1CCC1CAF98103B8547F9AD7864A77BEEDC3FC4C648CA7256537EEEB7978CCA` | OK |
| 3 | `original_logs/route_v3_paired.json` | `79D14CA520DC5DC2003BA6B646E0A44E05DA0C2828DD23795DDB2C803AF55F2E` | OK |
| 4 | `original_logs/s1_selection.json` | `812BA5F90AAB1DB1125D0442EAD135A838744FF5AC3121486A94179E754F43A6` | OK |
| 5 | `original_logs/clean_split_manifest.json` | `1952BAD0DDE0C9F1242776FA7BF0FB6FC87AF8D4515AC42470149262CF378B95` | OK |
| 6 | `generated_outputs/csv_v4_resolved/heldout_item_table.csv` | `BF44BE30907E40063373511F6D097639ADE7A4703F72D504C7B7ED430056FC11` | OK |
| 7 | `generated_outputs/csv_v4_resolved/fig02_accuracy_by_source.csv` | `F761EEF73123452699D56D4E392E10D299E134FD2A2ED2480C88B00C30FA1614` | OK |
| 8 | `generated_outputs/csv_v4_resolved/fig03_cost_accuracy.csv` | `96B4D6EDBC269366A159663DE77A2215AF0AFB7F31C0BA2B63C7675A41A9C39F` | OK |
| 9 | `generated_outputs/csv_v4_resolved/fig10_bootstrap.csv` | `E625317D56FE5D200108B45151170FD75A1510F56CEDE36614260202C47A504E` | OK |
| 10 | `generated_outputs/csv_v4_resolved/fig11_failure_counts.csv` | `02E28953A54F37DCEE3FFC674512B41F1123C33888555151FABCBBF2EEC5AA03` | OK |
| 11 | `generated_outputs/csv_v4_resolved/fig12_ablation.csv` | `0AB754313BCDB5C4F0F2CF3D5E2FCDE44C70249051EB580E9E6DC68DC573BD65` | OK |
| 12 | `generated_outputs/analysis/violations_offline.json` | `B506CA780D57AFCF9D9147AEDC5AA10377BE53CE3BD84F815624E09DB2C64303` | OK |
| 13 | `datasets/bench_v02_items_provenance.jsonl` | `F3A124EE6D9D731A64ADE667F3D90E509821925B8D45F14DBDD60C2E630DCB3D` | OK |

---

## 13. Non-Modification of Tables & Other Sections

Confirmed untouched: Abstract, Introduction, Related Work, Problem Formulation, Sections 4.1, 4.3–4.4, Sections 5–11, Tables 1–7, `reports/final_manuscript/TABLES/*`, `build_docx.py`, `build_pdf.py`, and Equations 1–7.

---

## 14. Final Git Status & Branch Protection

- `HARP_Project-final-figure-production` (`final-figure-production`, `f69454704cc24151e0ad0ac5d469b4d308d241d3`): only `M reports/final_manuscript/paper_build/paper_src.md` plus untracked Phase 1–3A deliverables (`figure_scripts/`, `final_figures/`, `reports/FIGURE_FOUNDATION_VALIDATION.md`, `reports/FIGURE1_ARCHITECTURE_VALIDATION.md`, `reports/EQ8_ALIGNMENT_VALIDATION.md`); `0` staged/committed changes.
- Original `HARP_Project` (`master`, `72ff4a15a00a9de67d9c16c84c41a01b434ccab1` == `origin/master`): completely untouched.
- Branch `visualization-recreation` (`307cd539761f04147282968c586c9d441eb51f42` == `origin/visualization-recreation`): completely untouched.

---

## 15. Remaining Scientific & Editorial Integration Items (Pending Authorization)

1. **DOCX/PDF Rebuild Not Yet Executed:** `S1S2_routing_paper.docx` and `S1S2_routing_paper.pdf` still hold the pre-Phase-3A manuscript and legacy `v3`/`v4` figure embeds until subsequent manuscript-integration authorization.
2. **Figure Insertion & Full-Width Sizing for Figure 1:** Updating image paths in `paper_src.md` to point to `final_figures/fig01..fig09.png` and configuring `build_docx.py` (`line 430`) to insert Figure 1 at full page width (~`6.3 in` within `TEXT_W = 6.77 in`) remains pending.
3. **Stale Table Synchronization Check:** `reports/final_manuscript/TABLES/fig10_bootstrap.csv` synchronization noted in `FIGURE_PRODUCTION_SPECIFICATION.md` remains out of scope for Phase 3A.
