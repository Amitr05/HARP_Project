# SECTION_STRUCTURE_AUDIT.md — section numbering decision (cleanup v6, 4 November 2026)

## 1. Question

Should the manuscript keep its 11 numbered sections, or follow the 14-part outline set in the earlier master prompt ("Part 8 paper structure (required)")?

## 2. What the venue requires

Source: Springer Nature, *SN Computer Science* submission guidelines, `link.springer.com/journal/42979/submission-guidelines`, checked 4 November 2026.

| Requirement (official text, paraphrased) | Applies? | Status of manuscript |
|---|---|---|
| Structured abstract of 150 to 250 words, with Purpose, Methods, Results and Conclusion | Yes | **Not met.** One unstructured paragraph of 345 words. Authors decide between shortening and restructuring; the single-paragraph instruction in the earlier brief conflicts with the venue text. |
| 4 to 6 keywords | Yes | **Not met.** A proposed list is marked "authors to confirm". |
| Heading "Statements and Declarations", including competing interests | Yes | **Heading renamed in cleanup.** Content is still placeholders for funding, competing interests, data and code availability. |
| No more than three levels of displayed headings | Yes | Met (level 1 sections, level 2 subsections). |
| Numbered citations in square brackets, numbered consecutively in the reference list | Yes | Met (numbering by first citation, 70 references). |
| Reference list in the journal's style, with full DOI links where available | Yes | **Not met.** Entries use an author-year style. DOIs are given where they were checked. |
| Figure captions begin with a bold "Fig." and number, with no punctuation at the end | Yes | **Met after cleanup** (DOCX and PDF). |
| Tables numbered in Arabic numerals and cited in order | Yes | **Met after cleanup** (Tables 1 to 7; see §5). |
| Manuscript in Word (.docx) with plain 10-point Times text | Yes | Met for the DOCX (Times New Roman 10 pt body). |
| LLM use documented in the Methods (or equivalent) section | Yes | **Needs author action.** The current statement is in the declarations and reads "[Authors to confirm]". |
| Abbreviations defined at first mention | Yes | Not fully audited in this cleanup. |

**What the venue does not require.** The guidelines do not prescribe a section sequence or a section count. They do not mention a 14-part outline.

## 3. What the sample paper shows

The file in the workspace, `/home/user/uploads/s42979-026-05344-3 (1).pdf`, is an SN Computer Science article (2026, volume 7, article 774, 14 pages). Its visible structure is:

- Abstract, then a keywords line.
- Numbered sections: 1 Introduction, 2 Related Work, method sections, 4 Experiments (with subsections), Scope and Limitations, Conclusion.
- Declarations, then References.

The sample uses its own section names and does not follow a fixed 14-part outline. It is an example of the venue's common practice, not a template requirement.

## 4. Origin of the 14-part outline

The 14-part list appears in the earlier master prompt (Part 8, "required"). The user wrote it as a requirement for the paper's structure. It is not a venue requirement, and it is not a template recommendation from Springer. The current task asks which of these it is, and the answer is: a requirement set by the author's brief, not by the journal.

## 5. Decision

**Keep 11 numbered sections.** They cover every component of the 14-part outline, and they fit the content. Creating empty or artificial sections to reach 14 would weaken the paper, and the venue does not require it.

Mapping to the 14-part outline (current numbering after cleanup v6):

| 14-part outline | Current manuscript | Note |
|---|---|---|
| 1 Abstract | Abstract (unnumbered) | Structured-abstract requirement not met; see §2. |
| 2 Introduction | 1 Introduction | Two claims re-sourced in this cleanup. |
| 3 Related Work | 2 Related Work (2.1 to 2.7) | |
| 4 Problem Formulation | 3 Problem Formulation | |
| 5 HARP Architecture | 4 HARP Architecture and Routing Rules (4.1 to 4.4) | Renamed in cleanup. |
| 6 S1S2-Bench and Prompt Provenance | 5 S1S2-Bench and Prompt Provenance (5.1 Benchmark Provenance and Generator Bias) | **Moved in cleanup.** The provenance subsection was under §6; it is now §5.1. |
| 7 Experimental Methodology | 6 Experimental Methodology | Renamed in cleanup; contains the accuracy-target definition and the protocol. |
| 8 Experimental Results | 7 Experimental Results (7.1 to 7.7) | Renamed in cleanup. |
| 9 Statistical and Error Analysis | 8 Statistical and Error Analysis (8.1 Failure counts, ablation and threshold sweep) | **Restructured in cleanup.** The statistical block was under §9 Discussion; it is now §8.1, and §8 carries the error analysis. |
| 10 Discussion | 9 Discussion | Now contains only discussion text. |
| 11 Limitations | 10 Limitations and Threats to Validity | |
| 12 Conclusion | 11 Conclusion | |
| 13 Declarations | Statements and Declarations (unnumbered) | Heading renamed in cleanup; content still needs authors. |
| 14 References | References (unnumbered) | |

## 6. Logical flow check

- **Introduction** states the problem, the gap, and the contributions, and it now gives the organisation sentence that matches the actual section titles.
- **Related work** precedes the formulation, as in the sample.
- **Formulation and HARP** come before the benchmark, so the reader meets the rules before the data.
- **Benchmark and provenance** sit together in §5, so the provenance caveats are read with the data.
- **Methodology** is separate from **Results**, and the metric definition is in §6.
- **Statistical and error analysis** follows the results, and **Discussion** interprets them.
- **Limitations** and **Conclusion** close the paper.

The organisation paragraph in the introduction was rewritten to match these titles.

## 7. Numbering and cross-references

- Section references in the text: 35. All 35 resolve to an existing heading (checked programmatically after the restructure).
- Table captions: 1 to 7, in order. Every table mention in the text refers to an existing caption. A dangling "Table 4" reference was removed. The old Tables 5 to 8 are now 4 to 7.
- Figure labels: 9 figures, "Fig. 1" to "Fig. 9", numbered in the order they appear. The text refers to them by label or by position.
- Abstract, section headings, and captions were not renumbered beyond the changes listed in CHANGELOG.md.

Two earlier references in the audit documents (`PROJECT_AUDIT.md`, `EXPERIMENT_REPRODUCIBILITY.md`, `CHANGELOG.md` from earlier versions) use the pre-cleanup numbers, for example "Table 6" for the routing table. Section 7 of CHANGELOG.md lists the renumbering map for them.

## 8. Items the authors must decide

1. **Abstract.** Choose between (a) a structured abstract of 150 to 250 words (Purpose, Methods, Results, Conclusion), which the venue requires, or (b) keeping the single paragraph, which the earlier brief asked for, after shortening it to 250 words or fewer. Option (a) is what the journal's guidelines say.
2. **Keywords.** Confirm or replace the proposed list (4 to 6 keywords).
3. **Section names.** Accept or change the renamed headings in §4 to §8.
4. **Reference style.** Convert the 70 references to the journal's style, or to the Springer template, before submission.
