# CHANGELOG — audit v5 (4 November 2026)

Backups of every changed file are kept next to it or in `s1s2bench/logs/archive_pre_audit_v5/` and `paper/paper_src_pre_audit_v5.md`. Earlier versions are preserved (`paper_src_v2_backup.md`, `paper_src_v3_backup.md`, `superseded_v2/` figures).

## Code

| File | Change | Effect on results |
|---|---|---|
| `s1s2bench/route_v3.py` | `d_hat` now includes the prompt-length term `0.10 · 1[len(prompt)//4 > 200]`, matching Eq. 2 and `harp.py`. Docstring updated. Re-run. | **None.** No held-out prompt exceeds 200 tokens (longest 494 characters). Non-timing fields of all 1,701 rows identical to the pre-change run. Only S1 timing changed (0.3 → 0.4 ms p50). Archived in `logs/archive_pre_audit_v5/`. |
| `s1s2bench/analysis_v4.py` | Figure 11 title corrected ("Rows marked not measured have no observations"); colours changed so that "not measured" rows are light grey, not red. Re-run; all 12 figures and 15 CSVs regenerated. | Figure presentation only. Counts unchanged. |
| `s1s2bench/fig_v3.py` | Label offsets for H3 and H3d adjusted so that labels do not overlap. Re-run; four v3 figures regenerated. | Presentation only. |
| `s1s2bench/s1_baselines_dev.py` | **New.** Dev-only baselines (majority, NB, LR, linear SVM, on word, char and word+char TF-IDF) on the same grouped folds. Writes `logs/s1_baselines_dev.{md,json}`. | Adds evidence. **The selected S1 models are unchanged.** Intent selection reproduced exactly (0.912 / 0.779). |
| `s1s2bench/verify_results.py` | **New.** Recomputes 56 manuscript claims from raw logs; numeric comparison with rounding tolerance; exact McNemar tests; independent paired bootstrap. Writes `logs/RESULTS_VERIFICATION.csv` and copies it to `FINAL_SUBMISSION/`. | Adds evidence. |
| `s1s2bench/requirements.txt` | Added `reportlab==5.1.0`, `pypdf==6.21.4`, `pillow==13.0.0`. | None. |
| `paper/build_pdf.py` | **New.** Free reportlab renderer for the manuscript PDF (same citation rules as DOCX). Output is a plain rendering, not a journal proof. | Adds a PDF deliverable. |

## Manuscript (`paper/paper_src.md`; backup `paper/paper_src_pre_audit_v5.md`)

1. **Abstract.** System-1 described as a "typed System-1 stand-in (a bag-of-words model trained on the benchmark; Jev was not measured)". "Adaptive routing kept accuracy" replaced with "did not measurably change accuracy", and the R5 gain is reported as not significant (McNemar p = 0.22).
2. **Section 6 (protocol).** S1 features stated as word 1–2 gram plus character 2–5 gram TF-IDF union; logistic regression and linear SVM described.
3. **Section 6 (difficulty).** Note added: the prompt-length term is inactive on this benchmark; the offline script was corrected and re-run with identical results.
4. **Section 7.2.** Dev-only baseline paragraph added (majority, NB, LR, SVM). Selection unchanged.
5. **Section 7.4 (Table 6 and text).** Cost basis stated: logged per-call estimates using the cheap-profile price (USD 0.25 / 1.50 per million tokens), not invoiced amounts. Latency basis stated (S2 wall-clock per call, S1 local compute, separate Figure 9 timing run).
6. **Table 6.** H1 cost corrected from 0.0175 to 0.0174 (recomputed from logs).
7. **Table 7 text.** McNemar exact p-value for R5 (0.22) and the independent bootstrap check (lower bound 0.0 against −0.4) added.
8. **Contributions (ii).** "Loss decomposition and retry-tax measure" replaced with "an offline count of feasibility violations" (the retry-tax panel was never built).
9. **Section 6.1 (new): Benchmark Provenance and Generator Bias.** Provenance categories and counts; GSM8K distractor artifact (173/180); difficulty metadata; NLI premise repetition; confounding of provenance with family; the absence of human-written or AI-generated items.
10. **Section 9.1 (new): Statistical and error analysis.** Failure counts (Figure 11), ablation (Figure 12), difficulty-only collapse (0.490), threshold sweep labelled exploratory.
11. **Figures added to the manuscript.** v4 Figures 2, 3, 10, 11, 12 (embedded with measured labels). Captions reference descriptive names, not v4 figure numbers.
12. **Limitations.** Items 7 (artifacts, updated) and 8 (premise overlap in the original split, new).
13. **Reference.** `google` entry corrected: arXiv:2508.15734 is by Elsworth et al. (2025), not the blog's authors. Both entries listed.
14. **Organisation sentence in the Introduction.** Section numbering retained (see PROJECT_AUDIT §1). The required 14-section outline was not adopted; the mapping is in the final report.

Not changed: all held-out numbers, the S1 models, the routing policies, the thresholds, the 80% target definition (routed held-out accuracy, as before), and the hybrid pilot (still caveated).

## Reference files

| File | Change |
|---|---|
| `paper/refs.py`, `paper/references.bib` | `google` entry corrected (see above). |
| `paper/ref_check_arxiv.json` | `google` ID trailing period removed (`2508.15734.` → `2508.15734`). |

## Deliverables

- `FINAL_SUBMISSION/` created: DOCX, PDF, Markdown source, FIGURES (v4 PNG and PDF, v3 PNG, conceptual schematic), TABLES (CSVs and logs), RESULTS_VERIFICATION.csv, PROJECT_AUDIT.md, DATA_AUDIT.md, EXPERIMENT_REPRODUCIBILITY.md, REPRODUCE.md, CHANGELOG.md.
- Mock-up figures in `/home/user/figures/` were **not** included (illustrative only).

## Not done in this audit (carried forward)

- Human-written supplementary set (needs independent annotators; not built).
- Jev measurement (not done; one unexplained pre-guard call, see PROJECT_AUDIT §3).
- Clean hybrid explanation evaluation (not re-run).
- Retry-tax panel (not built).
- Verification of 8 references (see DATA_AUDIT §6).
- Author names, affiliations, declarations and funding (placeholders).
- Visual inspection of all twelve v4 figures (only Figures 11 and the v3 frontier were viewed after generation).

---

# CHANGELOG — cleanup v6 (4 November 2026)

Scope: reference verification, Gemini pricing audit, section structure, and final consistency. The earlier record above (audit v5) is unchanged. Previous versions of changed manuscript files are in `previous_versions/v5_before_cleanup/`.

## Zero-spend confirmation

No paid API call, Jev call, Gemini call, subscription or purchase was made. The only network use was read-only page fetches (Reuters, AWS, Stanford HAI, Google Cloud blog, TypeSafe, DataCamp, arXiv, Annual Reviews DOI page, Open Library, Springer guidelines, Google pricing pages and their Wayback archive), and pip installs of free open-source packages (`pypdf`, `reportlab`, `pillow`, `pyflakes`). The local tests (`test_guard.py`, `test_all.py`) and the static checks ran without network access. The usage ledger and live cache were checksummed before and after the tests, and both were unchanged.

## Reference changes (`paper/refs.py`, `paper/references.bib`)

| Key | Change | Reason |
|---|---|---|
| `hai` | Title set to the HAI page title "AI Index 2025: State of AI in 10 Charts", 7 April 2025 | Previous title did not match the source page |
| `aws` | Authors Guo and Bhavani; date 21 May 2021 | Author index listing |
| `typesafe` | Author Almeida; exact title; 15 September 2026 | Company blog page |
| `datacamp` | Author Crabtree; 16 September 2026; labelled secondary | Article page and search metadata |
| `srivastava` | Four authors; venue "accepted to ACL 2026 Findings" | arXiv record |
| `trace2025` | Full arXiv title; labelled preprint | arXiv record |
| `evans2008` | DOI 10.1146/annurev.psych.59.103006.093629 added | Annual Reviews DOI page |
| `infoq` | **Removed** | URL returned 404; the claim could not be confirmed |

Entries not changed: `reuters`, `google`, `kahneman`, `wason`, `chen2023frugal`, `ong2024`, `ding2024`, `hu2024`, and all other arXiv, DOI and ACL entries. Their status is in `REFERENCE_VERIFICATION.md`.

## Manuscript changes (`paper/paper_src.md`; backups `paper_src_pre_cleanup_v6.md`, `paper_src_pre_restructure_v6.md`, `paper_src_pre_renumber_tables_v6.md`)

1. **Introduction, inference cost.** "Inference is now the main cost" was an overgeneralisation. It now reads "For many applications, inference is a large and recurring cost". The AWS 90% figure is attributed to a 2021 vendor post about ML workloads in general. The Reuters figures are labelled an executive's estimate and analysts' projections, and the 50-word condition is stated.
2. **Introduction, energy.** The Google figures are now described as company estimates for consumer Gemini app prompts, not audited, with the narrower methodology's figures (0.10 Wh, 0.02 gCO2e, 0.12 mL) given alongside.
3. **Routing literature numbers** now match the abstracts: FrugalGPT "up to 98 percent cost reduction at matched accuracy"; RouteLLM "over two times in certain cases"; Hybrid LLM "up to 40 percent fewer calls ... with no drop in response quality".
4. **Section 2.7 (Jev).** The InfoQ-based speed and cost sentence was removed. The DataCamp sentence now states the figures as vendor-run and secondhand, and the "price ratio of about 76" was removed.
5. **Wason sentence.** "showing how often the fast answer is wrong" was replaced by "on systematic reasoning errors", which matches the Evans (2016) account.
6. **Srivastava sentence.** Now "53 LLMs" (was "53 language models") and the arXiv abstract is the source.
7. **Results wording.** "no significant loss in accuracy" → "no statistically significant change in accuracy. The intervals do not exclude a loss of up to 2.5 points for H3." The conclusion's "matches always-LLM accuracy" → "does not measurably change accuracy relative to always-LLM ... the paired intervals do not exclude small losses."
8. **Cost text (Section 7.4).** Now says the free tier lists both models at no charge, but the workspace holds no billing record, so any actual charge must be confirmed on the AI Studio billing page.
9. **Table numbering.** The text cited "Table 4", which did not exist. The sentence now reads "The nine policies of the original design". Tables 5 to 8 were renumbered 4 to 7. Captions and mentions were renumbered in one pass, and the table list is now 1 to 7 with no gaps.
10. **Section structure.** Provenance subsection moved from 6.1 to 5.1 (benchmark). Statistical block moved from 9.1 to 8.1, under §8, which is renamed "Statistical and Error Analysis". §4 "HARP Architecture and Routing Rules", §5 "S1S2-Bench and Prompt Provenance", §6 "Experimental Methodology", §7 "Experimental Results". The organisation paragraph in §1 was rewritten to match. The structure is still 11 numbered sections; see `SECTION_STRUCTURE_AUDIT.md`.
11. **Cross-references.** Two references to subsections that do not exist ("Section 3.2", "Section 6.2") were retargeted to "Section 3" and "Section 7.5". All 35 section references now resolve.
12. **Statements and Declarations.** Heading renamed from "Declarations" to the venue's wording. The content is unchanged and still has placeholders for the authors.
13. **Keywords.** A proposed list of six keywords was added and marked "authors to confirm".
14. **Abstract.** Not changed. It is 345 words in one paragraph. The venue asks for 150 to 250 words in a structured form. This conflicts with the brief, and it is recorded as an author decision.

## Build changes

- `paper/build_docx.py`: captions no longer end with punctuation (SN CS rule). Otherwise unchanged.
- `paper/build_pdf.py`: figure captions now carry a bold "Fig. n" label (they had none), and the same no-trailing-punctuation rule applies.
- Both builds: 70 cited references, 9 figures, 7 tables.

## Figures

No figure image was changed in this cleanup. The v3 frontier labels were fixed in audit v5. The FIGURES folder contains no mock-up images (checked).

## Code (`s1s2bench/llm_adapters.py`)

- Module docstring rewritten to describe the actual endpoint (`POST {base}/chat/completions`), the two profiles and their prices, the thinking-token note, the single-attempt and 60-second-pause behaviour, the cost formula and its fallback, and the cache.
- Comments on the price table and the fallback defaults were corrected. **No API logic was changed.** A diff against `logs/archive_pre_audit_v5/llm_adapters.py.bak` shows only comment and docstring lines. The previous file is kept in `previous_versions/v5_before_cleanup/llm_adapters.py.pre_cleanup_v6`.
- Checks: `py_compile` passed, `pyflakes` reported nothing, `test_guard.py` 5 of 5, `test_all.py` 6 of 6.

## Files added

- `REFERENCE_VERIFICATION.md`
- `GEMINI_PRICING_AUDIT.md`
- `SECTION_STRUCTURE_AUDIT.md`
- `FINAL_SUBMISSION_CHECKLIST.md`

## Files updated

- `Research_Paper_Final.docx`, `Research_Paper_Final.pdf`, `Research_Paper_Final_source.md`, `references.bib` (rebuilt from the cleanup source)
- `DATA_AUDIT.md`, `PROJECT_AUDIT.md`: dated update notes appended (earlier text kept)
- `CHANGELOG.md`: this section

## Table and section renumbering map (for older documents)

| Old | New | Content |
|---|---|---|
| Table 5 | Table 4 | System-1 selection on dev data |
| Table 6 | Table 5 | Routing on the 243 held-out items |
| Table 7 | Table 6 | Paired differences |
| Table 8 | Table 7 | Earlier results (leaky stand-in) |
| §6.1 Benchmark Provenance | §5.1 | |
| §9.1 Statistical analysis | §8.1 | |
| §8 Failure Analysis | §8 Statistical and Error Analysis | |

Older documents in this folder (for example the audit v5 notes above) use the old numbers. They are kept as history.

## Not done (carried forward)

- Claim-level reading of about 55 arXiv, DOI and ACL references, and venue verification for entries whose venue appears in the bibliography.
- Kahneman publisher and Wason page numbers.
- Journal reference style (Springer SN CS), keywords and abstract format, and declarations content.
- Jev account balance check and the single pre-guard Jev call disclosure.
- Thinking-token billing question and billing-status confirmation (see `GEMINI_PRICING_AUDIT.md`).

## Editorial pass v7 (4 November 2026)

Backups: `previous_versions/v6_before_editorial_pass/` (DOCX, PDF, source, BibTeX, checklist, changelog, reference verification). Paper-side backups: `paper/*_pre_editorial_v7.*`.

- **Abstract (Task 2):** replaced the one-paragraph abstract (about 345 words) with a structured abstract (Purpose, Methods, Results, Conclusion), 241 words including labels. Every number was rechecked against `RESULTS_VERIFICATION.csv` (56 rows, 0 unresolved). See `ABSTRACT_AND_KEYWORDS_v7.md`.
- **Keywords (Task 3):** six keywords in the manuscript (LLM routing; System-1/System-2 routing; typed decision models; admissibility constraints; calibration; benchmark provenance). Proposed; not confirmed by the authors.
- **Reference style (Task 4):** citation style kept numbered (SN CS). The list is generated from `paper/refs_springer.py`: Springer numbered form, full DOI links where resolved, arXiv links otherwise, LTWA-style journal abbreviations (not checked against the ISSN list). 69 entries. Wason removed (no longer cited). See `REFERENCE_STYLE_AUDIT.md`.
- **Reference verification (Task 1):** claim-level audit of the 57 B/C keys, with source level recorded for each. Results: 39 verified in this pass and 13 A carried forward (52 total), 11 partially verified, 4 metadata issues, 2 unsupported, 1 inaccessible. Outputs: `REFERENCE_VERIFICATION.md` (rewritten) and `reference_checks/claim_level_status.csv` (generated by `reference_checks/build_reference_checks.py` and `render_verification_md.py`).
- **Claim corrections in the manuscript:** learning-to-defer "statistical guarantees" reworded (mozannar2020 consistency; angelopoulos2021 finite-sample); Wason attribution removed; "fast policy network" (AlphaGo) and "compiled reflex" (Anderson) reworded to the abstracts; "consciousness prior" reworded; Stanovich and West labels claim reworded (labels not found in readable text); "popular accounts" sentence removed; "prompt features" changed to "intermediate model representations" (Zhao); "underthink" and "flip" claims moved from Chen to Su and Zhou; "measure choice among feasible generative models" removed from Li; "classical optimum for calibrated confidence" reworded (Chow); cost-bearing claim in §2.1 marked as the authors' framing.
- **Venue and metadata:** GraphRouter (ICLR 2025), Route-to-Reason (WWW 2026; DOI 10.1145/3774904.3792556 resolved), moslem2026 (TMLR 2026), quach2023 (ICLR 2024), zheng2025disrouter (ICLR 2026), banino (ICML AutoML workshop 2021); all from saved headers or the ACM record. tu2025autothink venue removed (not confirmed).
- **Table 2:** venue cells aligned with the reference list; footnote added defining "Feasibility violation measured?".
- **Limitation 10** now states the metadata-only status of Kahneman (2011).
- **Builds:** `build_docx.py` (abstract renders as multiple paragraphs; references from `SPRINGER`; BibTeX from `SPRINGER`) and `build_pdf.py` (references from `SPRINGER`). Rebuilt DOCX and PDF: 69 cited references, 9 figures, 8 equations. `reportlab==5.1.0` and `pypdf==6.21.4` reinstalled from `requirements.txt` after an environment reset (free).
- **Not changed:** no result, table value, figure or methodology sentence was changed. The R5 lower-bound discrepancy (logged -0.4 vs recomputed 0.0) is still open and is listed in `logs/stats_verification.md` work.

### Author names (4 November 2026)

- Author line set to "Amit Ravi Mishra, Abhishek Deshmukh" in `paper_src.md`, the DOCX front matter and the PDF metadata. Backups: `paper/paper_src_pre_authors_v7b.md`, `paper/build_pdf_pre_authors_v7b.py`.
- Still placeholders: affiliations, corresponding-author email, and the AI-assistance wording confirmation.
