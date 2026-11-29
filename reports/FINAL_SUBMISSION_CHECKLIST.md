# FINAL_SUBMISSION_CHECKLIST.md — cleanup v6 (4 November 2026)

Manuscript: *Typed Fast and Slow: Admissibility-Aware Routing between a System-1 Decision Model and System-2 Language Models*. Venue: *SN Computer Science* (Springer Nature).

## A. Deliverables and their status

| File | Status | Notes |
|---|---|---|
| `Research_Paper_Final.docx` | Rebuilt | 9 figures, 7 tables, 70 cited references. Bold "Fig. n" captions without end punctuation. |
| `Research_Paper_Final.pdf` | Rebuilt | Plain reportlab rendering for review. Not a Springer typeset proof. Now carries "Fig. n" labels. |
| `Research_Paper_Final_source.md` | Updated | Copy of `paper/paper_src.md`. |
| `references.bib` | Rebuilt | 70 entries from `paper/refs.py`. Not in the venue's reference style (see §C). |
| `REFERENCE_VERIFICATION.md` | New | Status of all 70 cited references. 13 checked against the source this cleanup, 2 partly verified, 55 metadata-verified only. |
| `GEMINI_PRICING_AUDIT.md` | New | Model identifiers, historical price evidence, cost formula, billing caveats. |
| `SECTION_STRUCTURE_AUDIT.md` | New | Venue requirements, sample paper, decision to keep 11 numbered sections, mapping to the 14-part outline. |
| `FINAL_SUBMISSION_CHECKLIST.md` | New | This file. |
| `RESULTS_VERIFICATION.csv` | Unchanged | 51 verified, 5 new (McNemar), 0 unresolved (from audit v5). Re-checked: no result values changed. |
| `PROJECT_AUDIT.md`, `DATA_AUDIT.md` | Updated | Dated cleanup v6 notes appended; earlier text kept. |
| `EXPERIMENT_REPRODUCIBILITY.md`, `REPRODUCE.md` | Unchanged | Still correct for the results. The pricing note matches `GEMINI_PRICING_AUDIT.md`. |
| `CHANGELOG.md` | Updated | Cleanup v6 section added, with a table-renumbering map. |
| `FIGURES/`, `TABLES/` | Unchanged | No mock-up images present (checked). |
| `previous_versions/v5_before_cleanup/` | New | Earlier manuscript, bibliography, `refs.py`, `llm_adapters.py` (preserved). |

## B. Consistency check (Task 6)

| Check | Result |
|---|---|
| Abstract matches the findings | Yes for each number in it (0.453; 0.844; 0.848, CI 0.802 to 0.893; 88% escalation; +0.4 points, CI −2.5 to +3.3; 0.860 at 93%; 7 to 12% saved; ECE 0.048; 96% vs 25%). The abstract's "did not measurably change accuracy" matches the paired intervals. |
| Results match `RESULTS_VERIFICATION.csv` | Yes. No result values changed in cleanup v6. |
| Cost figures match the pricing audit | Yes. Per-call costs use $0.25 and $1.50 per million tokens; 231 of 231 successful calls reconcile exactly. |
| Figures match experiment outputs | Yes for the 9 figures in the manuscript. They were not regenerated in cleanup v6. |
| Captions describe the figures | Yes. Each caption states the source (measured, or schematic for Figure 1). |
| References match in-text citations | Yes. 70 cited keys, all present; numbering by first appearance; no missing-key warnings. |
| Section numbering consistent | Yes. 11 numbered sections, subsections in order, 35 section references all resolve. |
| Table and figure numbering consistent | Yes. Tables 1 to 7 with no gap; Figures 1 to 9 in order. |
| Jev not described as evaluated | Yes. Abstract, §2.7, §7, §10 and the Conclusion all state that Jev was not measured or that the figures are vendor claims. |
| Provenance described accurately | Yes. Category A (755) and D (380); no B, C or E; no human-written or AI-generated items; provenance confounded with family (§5.1). |
| No mock-up figures included | Yes. |
| No unsupported claims found in the cleanup pass | Partly. Overstatements found and fixed (see CHANGELOG). Claim-level reading of about 55 references is not complete (see §C). |
| No placeholders presented as completed declarations | Yes. The declarations content is still bracketed placeholders, marked "to be completed by the authors". |

## C. Still open (not closed by this cleanup)

1. **Claim-level reference check.** About 55 entries have metadata verified only. Their venues as cited, and whether each sentence matches its source, are not checked. Priority: the entries that carry numbers or strong claims (`ong2024`, `ding2024` are checked; others such as `aggarwal2023`, `chen2024`, `zhou2026`, `su2025`, `li2025survey`, `dekoninck2024` still need reading).
2. **Reference style.** The journal's style differs from the author-year format used here. The entries need converting to the journal's example format, with full DOI links where available.
3. **Abstract.** The venue asks for 150 to 250 words in a structured form (Purpose, Methods, Results, Conclusion). The current abstract is 345 words in one paragraph.
4. **Keywords.** Four to six keywords are required. A proposed list is in the manuscript, marked for confirmation.
5. **LLM use statement.** The declarations text says LLMs were used as programming and drafting assistants. The guidelines require LLM use to be documented in the Methods (or an equivalent section). The wording needs confirming.
6. **Thinking-token billing** (see `GEMINI_PRICING_AUDIT.md` §4). Not resolvable from stored logs.
7. **Billing status** of the AI Studio project for October 2026 (see `GEMINI_PRICING_AUDIT.md` §11).

## D. Author input required

- Author names, affiliations, corresponding e-mail, ORCID (all in the title page placeholders).
- Funding, competing interests, data availability, and code availability statements.
- Decision on the supplementary human-written prompt set (not created; no annotators). The paper says so.
- Decision on the abstract format and length, and on the keywords.
- Decision on section names (the renamed headings are listed in `SECTION_STRUCTURE_AUDIT.md`).
- Confirmation of the AI-assistance statement.
- Jev: check the balance on jev-ai.pro; disclose the single pre-guard Jev call if it was charged.
- Confirm billing status for the Gemini project (free tier, or billed). Record any actual charge.

## E. Zero-spend confirmation

- No paid API call was made in this cleanup: no Gemini, Jev, OpenAI, Anthropic or other model call.
- No subscription, purchase, upgrade, paid trial, paid reference manager, paid template, or paid annotation was used.
- Network use was read-only page fetches and pip installs of free open-source packages.
- The usage ledger and live cache were checked before and after the local tests. Both were unchanged.
- No additional credits or quota were used.

## F. Submission status

**Ready for author review.**

The manuscript content has been corrected and checked against its sources, and the figures, tables, sections, and citations are internally consistent. It is not ready for submission. The items in §C and §D remain open, and the venue's abstract, keyword, declaration, and reference-style requirements are not met.

## G. Final file paths

- `/home/user/FINAL_SUBMISSION/Research_Paper_Final.docx`
- `/home/user/FINAL_SUBMISSION/Research_Paper_Final.pdf`
- `/home/user/FINAL_SUBMISSION/Research_Paper_Final_source.md`
- `/home/user/FINAL_SUBMISSION/references.bib`
- `/home/user/FINAL_SUBMISSION/REFERENCE_VERIFICATION.md`
- `/home/user/FINAL_SUBMISSION/GEMINI_PRICING_AUDIT.md`
- `/home/user/FINAL_SUBMISSION/SECTION_STRUCTURE_AUDIT.md`
- `/home/user/FINAL_SUBMISSION/FINAL_SUBMISSION_CHECKLIST.md`
- `/home/user/FINAL_SUBMISSION/CHANGELOG.md`
- `/home/user/FINAL_SUBMISSION/RESULTS_VERIFICATION.csv`
- Code: `/home/user/s1s2bench/llm_adapters.py` (docstring only; backup in `/home/user/FINAL_SUBMISSION/previous_versions/v5_before_cleanup/`)

## C. Editorial pass v7 (4 November 2026): status

| Item | Status | Where |
|---|---|---|
| Structured abstract, 150–250 words | Done (241 words incl. labels) | `ABSTRACT_AND_KEYWORDS_v7.md`; manuscript §Abstract |
| Keywords, 4–6 | Done, six proposed; author confirmation pending | manuscript "Keywords:" line |
| Reference list in SN CS numbered style, DOI links, LTWA abbreviations | Done; LTWA list not checked against the ISSN file | `REFERENCE_STYLE_AUDIT.md`; `paper/refs_springer.py` |
| Claim-level reference verification (57 B/C keys) | Done; 52 verified total, 11 partial, 4 metadata issues, 2 unsupported, 1 inaccessible | `REFERENCE_VERIFICATION.md`; `reference_checks/` |
| Unsupported or over-broad sentences corrected | Done (see CHANGELOG v7) | manuscript §1, §2 |
| Table 2 feasibility column defined | Done (footnote) | manuscript Table 2 |
| Numbers in the manuscript match logs | Verified (`verify_results.py`, 56 rows, 0 unresolved) | `RESULTS_VERIFICATION.csv` |
| Author details, declarations content, LLM-use statement | Open (author input) | manuscript placeholders |
| Confirm keywords and abstract format with authors | Open | — |
| Stanovich & West labels claim; Chow calibrated-confidence condition | Open (full text not accessible) | `REFERENCE_VERIFICATION.md` open items |
| Springer declarations and author-list rules (guidelines pages 3–8) | Open (not read) | `REFERENCE_STYLE_AUDIT.md` §4 |
| Jev balance check (one pre-guard call, 22 Oct 2026) | Open (user) | — |
| Gemini billing status | Open (user) | `GEMINI_PRICING_AUDIT.md` |

## D. Author names (4 November 2026)

| Item | Status |
|---|---|
| Author names: Amit Ravi Mishra, Abhishek Deshmukh | Done (DOCX, PDF, source) |
| Affiliations | Open (author input) |
| Corresponding-author email | Open (author input) |
| AI-assistance statement wording | Open (author to confirm) |
