# REFERENCE_STYLE_AUDIT.md

Editorial pass v7, 4 November 2026. Target: Springer Nature SN Computer Science (submission guidelines read 4 Nov 2026; pages 0–2 of 9 read, pages 3–8 not read).

## 1. Citation style: numbered, not author-year

The request assumed author-year citations. The manuscript already uses numbered square-bracket citations in order of first appearance, which is the SN CS requirement. Converting to author-year would have been wrong, so the style was kept.

## 2. What changed in the reference list

- The list is now generated from `paper/refs_springer.py` (dictionary `SPRINGER`). Both `build_docx.py` and `build_pdf.py` read from it, and so does the BibTeX export. `paper/refs.py` is unchanged as a record of the earlier metadata.
- Entries are in the form: `Surname Initials, ... Title. Journal abbreviation. Year;Volume(Issue):pages. DOI link` or `... arXiv:ID. arXiv link`.
- Journal names use the abbreviations listed below. They follow the usual LTWA forms but were not checked against the ISSN LTWA list in this pass: Am Psychol, Annu Rev Psychol, Behav Brain Sci, IEEE Trans Inf Theory, Psychol Bull, Trans Assoc Comput Linguist, Trans Mach Learn Res. Nature and Science are not abbreviated.
- Conference papers are written as "In: Proceedings of <venue>; <year>" with the full venue name. LTWA abbreviation applies to journal titles, not to conference names.
- Eight entries have full DOI links: anderson, chow1970, evans2008, pan2025r2r, silver, sloman, stanovich, tversky. All eight were resolved in this or the cleanup-v6 pass. Pan et al. resolved to the ACM record on 4 Nov 2026.
- The 69 entries that remain in the list are the 69 keys cited in the text. Four keys in `refs.py` are uncited and excluded by the builder: a16z, jevdocs, pu2025 and wason.

## 3. Entries whose content changed in v7

| Key | Change | Reason |
|---|---|---|
| wason | Removed from the text and list | The Tversky and Kahneman (1974) abstract does not cite Wason; the chapter was not accessed. |
| pan2025r2r | arXiv title replaced by the published title, venue WWW 2026 (ACM Web Conference 2026), pages 5568–5578, DOI 10.1145/3774904.3792556 | DOI resolves; published title differs from the arXiv v1 title. |
| feng2024 | Venue ICLR 2025 added | Header of the saved PDF: "Published as a conference paper at ICLR 2025". |
| moslem2026 | Venue TMLR 2026 added | Header: "Published in Transactions on Machine Learning Research (08/2026)". |
| quach2023 | Venue ICLR 2024 added | Header: "Published as a conference paper at ICLR 2024". |
| zheng2025disrouter | Venue ICLR 2026 added | Header: "Published as a conference paper at ICLR 2026". |
| banino | Venue: ICML AutoML workshop 2021 | Header: "8th ICML Workshop on Automated Machine Learning (2021)". |
| tu2025autothink | "NeurIPS 2025" removed; arXiv form kept | Venue not confirmed in this pass. |
| srivastava | "accepted to ACL 2026 Findings" removed | Not confirmed in this pass (entry is not in the list; kept for the record). |
| stanovich | Pages 645–665 kept, flagged | Pages not confirmed on the accessed page. |

## 4. Entries not changed but flagged

- Venues recorded from earlier metadata and not re-read in this pass: Wei (NeurIPS 2022), Yao (NeurIPS 2023), Aggarwal (NeurIPS 2024), Madras (NeurIPS 2018), Mozannar (ICML 2020).
- arXiv entries: the arXiv identifier and link are given. arXiv-issued DOIs (10.48550/arXiv.<id>) exist, but they were not individually resolved, so they are not added. Authors may add them after checking.
- Silver: "Silver D, et al." is used because the author list was not re-checked on the Nature record. Complete it from the DOI page before submission.
- The Springer declarations section and the author-list length rule (pages 3–8 of the guidelines) were not read.

## 5. Manuscript-side changes that came with the style pass

- Table 2 venue cells updated to match the reference list (GraphRouter "(2024, ICLR 2025)"; Route-to-Reason "(2025, WWW 2026)").
- Table 2 gained a footnote defining "Feasibility violation measured?": the cited work's accessible text was keyword-checked; "No" does not claim the method cannot produce such outputs.
- Structured abstract (Purpose, Methods, Results, Conclusion; 241 words including labels). See `ABSTRACT_AND_KEYWORDS_v7.md`.
- Six keywords (see the same file).

## 6. Not done

- No DOI was invented. Where a DOI was not resolved, the arXiv link is used.
- The LTWA list itself was not fetched. Before submission, check each abbreviation in the list above against it.
