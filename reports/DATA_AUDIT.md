# DATA_AUDIT.md — S1S2-Bench v0.2 (1,135 items), provenance, leakage and reference audit

Audit date: 4 November 2026. All counts below were recomputed from the files named in each section. The machine-checked subset is in `RESULTS_VERIFICATION.csv`.

## 1. Files and counts

| Item | Value | Source |
|---|---:|---|
| Items | 1,135 | `data/bench_v02_items.jsonl` |
| Original split | train 892 / test 243 | same file, `split` field |
| Families | intent 155, sentiment 150, NLI 200, multi-hop 250, factoid 200, math 180 | recomputed |
| Held-out (test) per family | intent 31, sentiment 32, NLI 41, multi-hop 63, factoid 40, math 36 | recomputed |
| Provenance categories | A 755 (66.5%), D 380 (33.5%); no B, C or E | `data/bench_v02_items_provenance.jsonl`, recomputed |
| Human review recorded | "no" for all 1,135 items | provenance file |
| Independent gold re-check | "no (dataset gold; not re-annotated)" for all items | provenance file |
| Exact duplicate prompts | 0 | recomputed |
| Normalised duplicate prompts | 0 | recomputed |
| NLI items sharing a premise with another item | 116 of 200 (126 distinct premises) | recomputed with a regex on the prompt text |
| MCQ stems distinct | 380 of 380 | `logs/provenance_audit.md` |

Provenance category definitions used here: **A** = original public-dataset text, possibly with a fixed programmatic template (intent, sentiment, NLI, multi-hop). **D** = public item transformed by code (TriviaQA and GSM8K converted to four-option MCQs). No item is B (human-written for this study), C (AI-generated), or E (adversarial). "Unknown" is not needed because each item's origin is recorded.

Per-source counts: TriviaQA 200 (D); GSM8K 180 (D); SNLI 200 (A); SST-2 150 (A); Banking77 99 and CLINC150 56 (intent, A); BoolQ 100 and StrategyQA 150 (multi-hop, A).

**Provenance is confounded with family.** Every category D item is factoid or math, and every category A item is in another family. Accuracy by provenance category therefore cannot be separated from accuracy by family. Provenance is reported as a benchmark property, not as a cause.

## 2. Leakage audit

Protocol (`clean_protocol.py`): group key = normalised NLI premise (text matched by `^premise: ... hypothesis:`) or normalised prompt for other families. Held-out groups are removed from dev and pool.

| Check | Result | Source |
|---|---|---|
| Held-out items | 243 in 241 groups (two within-test groups remain) | `logs/clean_split_manifest.json`; recomputed |
| Training items removed for group overlap with held-out | 37 | manifest; verified |
| Pool rows removed (group or exact-normalised overlap with held-out) | 184 (of which 51 exact normalised matches) | manifest; verified |
| Dev rows kept / dev groups | 3,119 / 2,505 (371 groups with multiple rows) | manifest; verified |
| Dev rows sharing a group with a held-out item | 0 | recomputed |
| Pool rows sharing a group with a held-out item | 0 | recomputed |
| Held-out normalised prompts appearing exactly in the original training split | 0 | recomputed |
| **Held-out NLI items whose premise also appears in the original training split** | **19 of 41** | recomputed |
| Gold-text strings shared between held-out and original training split | 52 | recomputed; these are template strings, not leaks |

**Finding (leakage in the original split).** The original train/test split was not grouped by premise. 19 of the 41 held-out NLI items share a premise with an item in the original training split. This is a real leak *in the original split*. It does **not** affect the reported held-out results, for two reasons: (a) the clean protocol removed every dev and pool row that shares a group key with a held-out item (0 remain), and (b) the frozen System-1 model is fit only on dev and pool rows (`s1_v3._dev_rows` returns `dev + pool` and never the held-out set). The paper now states this (Limitation 8). The earlier v2 results were affected and are labelled superseded.

**Finding (within-test dependence).** The held-out set has two groups with two items each. The bootstrap treats the 243 items as independent. The effect is small, and it is disclosed.

**Finding (distractor leakage).** Distractor generators use the gold value (GSM8K) or other questions' answers (TriviaQA). These are benchmark artifacts (Section 3). They are not leakage between splits because they are generated within each item.

**Finding (preprocessing leakage).** The System-1 TF-IDF vectorisers and calibrator are fit inside each fold on the training fold only (`GroupKFold`), and the held-out set is transformed but never fit. Checked in `s1_v3.py` and `s1_baselines_dev.py`.

## 3. Benchmark quality issues

**3.1 GSM8K distractors are guessable (major).** Math distractors are arithmetic perturbations of the gold value (±1, ±2, ×2, ÷2, +10). A rule that chooses the option most related to the others picks the gold answer on **173 of 180 items (0.961)**, against chance 0.25. This was recomputed independently from the prompt text (`RESULTS_VERIFICATION.csv`). Under random tie-breaking, expected accuracy is 0.967 (12 items have tied maxima), so the finding does not depend on the tie rule. The math family is therefore *not* a measure of arithmetic reasoning in this benchmark. Its accuracies are reported as an upper bound on what a reasoning system would show, with this artifact disclosed.

**3.2 TriviaQA distractors are other questions' answers, sampled at random.** The factoid family is answerable only by knowledge the stand-in lacks; S1 is at chance (0.025 held-out). Distractor diagnostics (`logs/distractor_audit.md`) show no exploitable pattern for factoid beyond the least-frequent heuristic, which is not used as a policy.

**3.3 Difficulty metadata is not a reasoning measure.** `hops` for math is the count of digit characters in the question (`collect_data.py`): 102 items with 1 hop, 36 with 2 and 42 with 3. Multi-hop items are fixed at 2, and the other families at 1. The composite difficulty is therefore close to a family label. The paper describes d̂ as a coarse, hand-set heuristic.

**3.4 Templated gold text.** Gold-text strings are fixed templates generated from label text, with three recurring shapes: "TX X X X X X X." (203 items), "TX X X X." (150) and "TX X X X X." (107) (`logs/provenance_audit.md`). The template is a formatting property, not a content property, so it cannot inform classification of prompts. It is reported as template concentration.

**3.5 Premise repetition in NLI.** 116 of 200 NLI items reuse a premise with another item. The grouped protocol keeps premise groups together.

**3.6 No human or AI-generated prompts.** No item was written by a human for this study, and none was generated by an AI model. The benchmark therefore **cannot test whether AI-generated prompts are easier or harder than human-written ones**, and the paper says so. Any claim about generator bias is out of scope for v0.2.

**3.7 Label imbalance and small cells.** Held-out cells are small (intent 31, sentiment 32, NLI 41, factoid 40, math 36, multi-hop 63), and per-source cells are smaller still (CLINC150 12, Banking77 19, BoolQ 25, StrategyQA 38). Source-level accuracies in Figure 2 carry wide intervals and are not used for claims about individual datasets.

## 4. Gold labels

- Gold labels come from the source datasets. None was independently re-annotated.
- For GSM8K and TriviaQA the gold option is the dataset answer. The distractors are synthetic.
- No gold-label error rate has been estimated. This is a known gap.

## 5. Provenance fields

Each item carries: `provenance_category`, `source_dataset`, `transformation`, `prompt_generation` (method), `human_reviewed` ("no"), `gold_independently_checked` ("no"), `dup_group_size` (1 for all items), `gold_source`, and the template string. Items where origin is unclear would be marked `unknown`; none was.

## 6. Reference audit

The bibliography has **71 entries**, all cited. Verification status, from `paper/refs.py`, `paper/ref_check_arxiv.json` and this audit:

| Method | Entries | Status |
|---|---:|---|
| arXiv API (first author, title, year) | 53 | Verified. 52 by the 2026-10-28 check; the 53rd (`google`, arXiv:2508.15734) was checked in this audit on arxiv.org |
| Crossref DOI | 7 | Verified (Chow 1970; Silver 2016; Sloman 1996; Stanovich & West 2000; Tversky & Kahneman 1974; Evans 2008; Anderson 1996) |
| ACL Anthology | 3 | Verified (Socher et al. 2013, EMNLP; Larson et al. 2019, EMNLP; Feng et al. 2025, EMNLP Industry) |
| **Not verified against a registry** | **8** | Kahneman 2011 (book), Wason 1966 (book chapter), and six web sources: Stanford HAI AI Index 2025, Reuters 22 Feb 2023, AWS ML blog, DataCamp and InfoQ articles on Jev, and the TypeSafe blog |

**Correction made in this audit.** The `google` entry attributed the arXiv technical paper arXiv:2508.15734 to the blog post's authors (Vahdat & Dean). The arXiv record shows the technical paper is by Elsworth, Huang, Patterson, Schneider, Sedivy, Goodman, Townsend, Ranganathan, Dean, Vahdat, Gomes and Manyika (submitted 21 August 2025). Both entries are now listed in `refs.py` and `references.bib`. The `ref_check_arxiv.json` ID had a trailing period, which prevented the lookup; this is fixed.

**Action required before submission.** The eight unverified entries must be checked against publisher records (Kahneman; Wason) or the original web pages (the six web sources). Do not submit with these unchecked. The web sources are weak evidence for the claims they support (market figures and vendor descriptions), and the paper should describe them as vendor or press statements.

**Claims not supported by a reference.** The paper's opening cost anecdote (an early-2023 remark by an Alphabet executive about query cost) and the "53 language models evaluated on arithmetic" sentence should be checked against the cited source before submission. Their source keys were not re-verified in this audit.

## 7. Summary of data-quality status

| Area | Status |
|---|---|
| Exact and normalised duplicates | None found |
| Premise repetition | Present (116/200 NLI), handled by grouping |
| Original split leakage (NLI premises) | Present (19/41 held-out NLI). Removed from dev and pool; held-out results unaffected |
| Distractor artifact | Major for math (0.961 by a non-learning rule); moderate for factoid (answers from other items) |
| Difficulty metadata | Weak (digit-count hops for math; fixed hops elsewhere) |
| Provenance | Two categories, confounded with family. No human or AI-generated items |
| Human review and gold checks | None |
| Reference verification | 63 of 71 verified against a registry; 8 pending |

---

## Cleanup v6 update (4 November 2026)

- §6 "Reference audit" above is superseded for the eight entries listed as not verified. Five of them (`hai`, `aws`, `reuters`, `typesafe`, `datacamp`) were checked against their source pages in cleanup v6. `infoq` was removed because its URL returned 404. `kahneman` and `wason` are partly verified. The full status of every cited entry is in `REFERENCE_VERIFICATION.md`.
- The claim-level reading of about 55 arXiv, DOI and ACL entries is still not done. Their metadata was checked in an earlier session.
- Benchmark and leakage findings in §§1 to 4 are unchanged.
