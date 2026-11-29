# REFERENCE_VERIFICATION.md

Editorial pass v7, 4 November 2026. Supersedes the cleanup v6 version (kept in `previous_versions/v6_before_editorial_pass/`). Machine-generated from `reference_checks/claim_level_status.csv` by `reference_checks/render_verification_md.py`.

## Scope and counts

- Keys cited in the v6 manuscript: 70. In the v7 manuscript: 69 (removed: `wason`).
- Cleanup v6 categories: A 13 (carried forward, not re-read in v7); B 55; C 2. The 57 B and C keys were audited in v7.
- v7 status for all 70 keys:
  - Verified: 52
  - Partially verified: 11
  - Metadata issue: 4
  - Unsupported: 2
  - Inaccessible: 1

## What the statuses mean

- **Verified**: the cited sentence was matched to the source. For most ML papers this is the full PDF text; for dataset papers it is the title and abstract only, and the table says so. It is not a reading of the whole paper.
- **Partially verified**: the source supports part of the sentence, or only the title, abstract or metadata was accessible. The wording was reduced to what is supported.
- **Metadata issue**: the claim is supported, but the reference details (venue, title or year) were out of date. The reference was updated.
- **Unsupported**: the source does not support the sentence as cited. The claim was removed or moved to a source that supports it.
- **Inaccessible**: the full text could not be read, so the claim could not be checked. The sentence was reduced to the metadata-supported part.

Statuses for the 13 cleanup-v6 A entries are carried forward. Metadata-only statuses are labelled as such in the `source_level` column.

## Limits

- No paid API, Jev or cloud calls were used. Web and publisher pages were read for free.
- Publisher pages for Science, APA, Nature and IEEE returned abstracts, metadata or errors rather than full text. Those entries are labelled with their source level.
- Full-text PDFs were fetched to a temporary folder and are not stored in the workspace. Evidence statements in the table summarise what was matched.
- arXiv identifiers are used as the link for preprints. arXiv DOIs (10.48550/arXiv.<id>) were not individually resolved, except that the arXiv record for 2505.19435 lists one.
- Author lists were not re-verified for every entry. Where an author list is shortened to 'et al.', it is taken from the record used in cleanup v6.

## Per-key results

| No. | Key | v6 cat. | v7 status | Source level | Evidence | Issue | Recommended correction | Applied in v7 | Open action |
|---:|---|:---:|---|---|---|---|---|---|---|
| 1 | `reuters` | A | Verified | cleanup v6 record | Verified in cleanup v6 (claim and metadata read against source); carried forward, not re-read in v7. | — | — | No change | — |
| 2 | `aws` | A | Verified | cleanup v6 record | Verified in cleanup v6 (claim and metadata read against source); carried forward, not re-read in v7. | — | — | No change | — |
| 3 | `hai` | A | Verified | cleanup v6 record | Verified in cleanup v6 (claim and metadata read against source); carried forward, not re-read in v7. | — | — | No change | — |
| 4 | `google` | A | Verified | cleanup v6 record | Verified in cleanup v6 (claim and metadata read against source); carried forward, not re-read in v7. | — | — | No change | — |
| 5 | `srivastava` | A | Verified | cleanup v6 record | Verified in cleanup v6 (claim and metadata read against source); carried forward, not re-read in v7. | — | — | No change | — |
| 6 | `trace2025` | A | Verified | cleanup v6 record | Verified in cleanup v6 (claim and metadata read against source); carried forward, not re-read in v7. | — | — | No change | — |
| 7 | `zhou2026` | B | Verified | full text (PDF) | Passage on difficulty-dependent reasoning length and answer flips located. | — | — | No change | — |
| 8 | `su2025` | B | Verified | full text (PDF) | Passage on underthinking of hard problems and overthinking located. | — | — | No change | — |
| 9 | `chen2024` | B | Partially verified | full text (PDF) | Supports overthinking on simple problems. Does not support 'underthink hard ones' or 'flip correct answers to incorrect ones'. | Over-broad attribution in §2.2. | Attach overthinking to chen2024; attach underthinking to su2025 and answer flips to zhou2026. | Yes | — |
| 10 | `chen2023frugal` | A | Verified | cleanup v6 record | Verified in cleanup v6 (claim and metadata read against source); carried forward, not re-read in v7. | — | — | No change | — |
| 11 | `ong2024` | A | Verified | cleanup v6 record | Verified in cleanup v6 (claim and metadata read against source); carried forward, not re-read in v7. | — | — | No change | — |
| 12 | `ding2024` | A | Verified | cleanup v6 record | Verified in cleanup v6 (claim and metadata read against source); carried forward, not re-read in v7. | — | — | No change | — |
| 13 | `tversky` | B | Partially verified | abstract only | Abstract: representativeness, availability and adjustment heuristics produce systematic and predictable errors. No fast/slow, associative/rule-based or Wason mention. | Fast/slow framing and Wason attribution are not in the source. | The heuristics-and-biases programme documented systematic and predictable errors in intuitive judgement. | Yes | Check full text if the wording is to be stronger. |
| 14 | `wason` | C | Unsupported | secondary sources only; primary chapter not accessed | Chapter metadata confirmed by secondary sources (entry 303). The Tversky and Kahneman (1974) abstract does not cite Wason. | Attribution of the heuristics programme to Wason's experiments unsupported. | Remove the citation from the text; entry excluded from the bibliography. | Yes (removed) | Restore only if the primary chapter supports a specific claim. |
| 15 | `sloman` | B | Partially verified | abstract only | Abstract supports an empirical case for two systems, associative and rule-based. Error-profile and cost claims are not in the abstract. | 'Separated by error profiles' and cost characterisation not supported. | Describe associative versus rule-based reasoning only. | Yes | Check full text for error-profile claim if retained. |
| 16 | `stanovich` | B | Inaccessible | landing-page abstract; readable text lacks 'System 1' and 'System 2' labels; full text not accessible | Labels not found in the readable text (entry 301). Review of individual differences in reasoning confirmed by metadata. | Claim that Stanovich and West introduced the labels is unverified. | Stanovich and West reviewed individual differences in reasoning. | Yes | Obtain full text to verify or drop the labels claim. Pages 645–665 not confirmed on the accessed page. |
| 17 | `kahneman` | C | Partially verified | publisher metadata only; text not read | Book metadata (Farrar, Straus and Giroux, 2011) confirmed. System 1/2 wording and popularisation not checked against the text. | 'Popularised them' and 'brought the framing to AI discussions' not sourced. | Kahneman's book presents the two-system framing for a general readership. | Yes | Read the book text to verify the framing if retained. |
| 18 | `evans2008` | A | Verified | cleanup v6 record | Verified in cleanup v6 (claim and metadata read against source); carried forward, not re-read in v7. | — | — | No change | — |
| 19 | `anderson` | B | Partially verified | abstract only | Abstract: procedural (production-rule) vs declarative knowledge. 'Compiled reflex vs deliberate search' is not in the abstract. | Paraphrase not supported. | Early cognitive architectures distinguished procedural (production-rule) from declarative knowledge. | Yes | — |
| 20 | `silver` | B | Partially verified | abstract only | Abstract: policy and value networks combined with Monte Carlo tree search. 'Fast policy network' not stated. | Paraphrase not supported. | AlphaGo combined policy and value networks with Monte Carlo tree search. | Yes | — |
| 21 | `bengio` | B | Partially verified | full text (PDF) | Consciousness prior: low-dimensional conscious states selected by attention. 'Slow abstract thought' is not in the paper. | Paraphrase not supported. | A consciousness prior built on low-dimensional, attention-selected conscious states. | Yes | — |
| 22 | `graves` | B | Verified | full text (PDF) | Adaptive computation time for recurrent networks; input-dependent computation. | — | — | No change | — |
| 23 | `dehghani` | B | Verified | full text (PDF) | Universal Transformers; header 'Published as a conference paper at ICLR 2019'. | — | — | No change | — |
| 24 | `banino` | B | Verified | full text (PDF) | PonderNet; header '8th ICML Workshop on Automated Machine Learning (2021)'. | Venue was arXiv-only in refs.py; header confirms the workshop version. | Cite ICML AutoML workshop 2021. | Yes (Springer reference) | — |
| 25 | `wei` | B | Verified | full text (PDF) | Chain-of-thought prompting; reasoning elicitation. | Venue NeurIPS 2022 from earlier metadata; not re-read in this pass. | — | No change | Confirm venue against NeurIPS record. |
| 26 | `wang` | B | Verified | full text (PDF) | Self-consistency; header 'Published as a conference paper at ICLR 2023'. | — | — | No change | — |
| 27 | `yao` | B | Verified | full text (PDF) | Tree of thoughts; deliberate search over thoughts. | Venue NeurIPS 2023 from earlier metadata; not re-read in this pass. | — | No change | Confirm venue against NeurIPS record. |
| 28 | `snell` | B | Verified | full text (PDF) | Test-time compute scaling versus parameter scaling. | — | — | No change | — |
| 29 | `muennighoff2025` | B | Verified | full text (PDF) | s1: simple test-time scaling. | — | — | No change | — |
| 30 | `deepseek2025` | B | Verified | full text (PDF) | DeepSeek-R1: reasoning via reinforcement learning. | — | — | No change | — |
| 31 | `li2025survey` | B | Partially verified | full text (PDF) | Survey supports overthinking on simple problems and mapping onto System 1/2. Not 'spend System-2 budgets on System-1 questions unless something intervenes' as worded. | Survey claim too strong. | A survey describes overthinking, in which reasoning models spend long chains on simple questions. | Yes | — |
| 32 | `feng2025ipr` | B | Verified | full text (PDF) | Tolerance tau; 1.5M annotated prompts and 11 LLM candidates confirmed. | — | — | No change | — |
| 33 | `aggarwal2023` | B | Verified | full text (PDF) | AutoMix: meta-verifier and self-verification present. | Venue 'NeurIPS 2024' from earlier metadata; the arXiv header was not re-read in this pass. | — | No change | Confirm venue against NeurIPS record. |
| 34 | `hu2024` | A | Verified | cleanup v6 record | Verified in cleanup v6 (claim and metadata read against source); carried forward, not re-read in v7. | — | — | No change | — |
| 35 | `li2026llmrouterbench` | B | Verified | full text (PDF) | Large routing benchmark; supports 'newer benchmarks extend coverage'. | Sentence also said routing benchmarks 'measure choice among feasible generative models'; that characterisation is not in the source. | Remove 'feasible' and attach the claim to the benchmark only. | Yes | — |
| 36 | `yang2026twin` | B | Verified | full text (PDF) | TwinRouterBench: a newer agentic routing benchmark. The 405k figure is attributed to RouterBench in the text. | — | — | No change | — |
| 37 | `jitkrittum2023` | B | Partially verified | full text (PDF) | Title matches the cascade-deferral claim ('When does confidence-based cascade deferral suffice?'). Claim-level reading limited. | — | — | No change | Read the calibration condition in the text before final submission. |
| 38 | `chow1970` | B | Partially verified | Crossref metadata; full text not accessible (IEEE HTTP 500) | Crossref: IEEE Trans. Inf. Theory 16(1), 41–46, 1970; title 'On optimum recognition error and reject tradeoff'. | 'Classical optimum for calibrated confidence' not confirmed from the paper. | Chow's reject rule gives the optimal error and reject trade-off. | Yes | Verify the calibrated-confidence condition from full text or a citing source. |
| 39 | `madras2018` | B | Unsupported | full text (PDF) | Empirical learning-to-defer paper; does not give statistical guarantees for risk-controlling thresholds. Still supports 'learning to defer treats the choice of expert as part of the learning problem'. | Guarantee claim unsupported. | Move the guarantee claim to angelopoulos2021 (finite-sample) and mozannar2020 (consistency). | Yes | — |
| 40 | `mozannar2020` | B | Verified | full text (PDF) | Consistency of learning-to-defer estimators. | — | Cited for consistency, not finite-sample guarantees. | Yes | — |
| 41 | `angelopoulos2021` | B | Verified | full text (PDF) | Learn-then-test: risk control with finite-sample guarantees. | — | Cited for finite-sample risk-control guarantees. | Yes | — |
| 42 | `typesafe` | A | Verified | cleanup v6 record | Vendor company source; verifies that the vendor makes the stated claim, not that the claim is independently true. | — | — | No change | — |
| 43 | `he2025selfroute` | B | Verified | full text (PDF) | Self-Route: mode switching by capability estimation. | — | — | No change | — |
| 44 | `du2025cdr` | B | Verified | full text (PDF) | Cognitive decision routing: fast vs slow thinking. | — | — | No change | — |
| 45 | `tu2025autothink` | B | Verified | full text (PDF) | Adaptive reasoning in R1-style models; claim matched. | Venue 'NeurIPS 2025' not verified in this pass and removed from the Springer entry. | Cite arXiv record unless a venue is confirmed. | Yes (venue removed) | Confirm venue or keep arXiv form. |
| 46 | `zhang2025alphaone` | B | Verified | full text (PDF) | AlphaOne: slow and fast thinking at test time. | — | — | No change | — |
| 47 | `lin2025speed` | B | Verified | full text (PDF) | Controlling thinking speed in reasoning models. | — | — | No change | — |
| 48 | `chen2020frugalml` | B | Verified | full text (PDF) | FrugalML: cost-accuracy trade-off of prediction APIs. | — | — | No change | — |
| 49 | `ding2025bestroute` | B | Verified | full text (PDF) | BEST-Route: adaptive routing with test-time compute. | — | — | No change | — |
| 50 | `pan2025r2r` | B | Metadata issue | arXiv abstract; ACM landing-page abstract of the published version | Claim supported: joint model and strategy selection under budget. Published as 'Adaptive Model and Strategy Routing for Cost-Efficient LLM Services', Proceedings of the ACM Web Conference 2026, DOI 10.1145/3774904.3792556 (resolves). | arXiv title and venue outdated. | Cite the published version. | Yes | Author list taken from the arXiv record; not checked against the ACM author list. |
| 51 | `feng2024` | B | Metadata issue | full text (PDF) | Claim supported. Header 'Published as a conference paper at ICLR 2025'. | Venue missing in refs.py. | Cite ICLR 2025. | Yes (Springer reference and Table 2) | — |
| 52 | `barrak2025cargo` | B | Verified | full text (PDF) | CARGO: confidence-aware routing (earlier claim pass). | — | — | No change | — |
| 53 | `moslem2026` | B | Metadata issue | full text (PDF) | Claim supported. Header 'Published in Transactions on Machine Learning Research (08/2026)'. | Venue missing in refs.py. | Cite TMLR 2026. | Yes | — |
| 54 | `zheng2025disrouter` | B | Verified | full text (PDF) | Distributed self-routing across LLM agent networks; header 'Published as a conference paper at ICLR 2026'. | — | — | No change | — |
| 55 | `zhang2026evoroute` | B | Verified | full text (PDF) | Experience-driven self-routing LLM agent systems. | — | — | No change | — |
| 56 | `quach2023` | B | Metadata issue | full text (PDF) | Claim supported. Header 'Published as a conference paper at ICLR 2024'. | Venue missing in refs.py. | Cite ICLR 2024. | Yes | — |
| 57 | `kuhn2023` | B | Verified | full text (PDF) | Semantic uncertainty; header 'Published as a conference paper at ICLR 2023'. | — | — | No change | — |
| 58 | `dekoninck2024` | B | Verified | full text (PDF) | Unified routing and cascading; one policy class. | — | — | No change | — |
| 59 | `zhao2025difficulty` | B | Partially verified | full text (PDF) | Predicts difficulty from intermediate model representations, not prompt features. | Feature type misstated. | Predicts difficulty from intermediate model representations. | Yes | — |
| 60 | `agrawal2025llmrank` | B | Verified | full text (PDF) | LLMRank: interpretable features for routing. | — | — | No change | — |
| 61 | `larson2019` | B | Verified | full text (PDF); claim matched on title/abstract only | Intent classification with out-of-scope queries (dataset description). | — | — | No change | — |
| 62 | `casanueva2020` | B | Verified | full text (PDF); claim matched on title/abstract only | Banking77 intent dataset (dataset description). | — | — | No change | — |
| 63 | `socher2013` | B | Verified | full text (PDF); claim matched on title/abstract only | Sentiment treebank (dataset description). | — | — | No change | — |
| 64 | `bowman2015` | B | Verified | full text (PDF); claim matched on title/abstract only | SNLI entailment corpus (dataset description). | — | — | No change | — |
| 65 | `joshi2017` | B | Verified | full text (PDF); claim matched on title/abstract only | TriviaQA (dataset description). | — | — | No change | — |
| 66 | `geva2021` | B | Verified | full text (PDF); claim matched on title/abstract only | StrategyQA implicit reasoning (dataset description). | — | — | No change | — |
| 67 | `clark2019` | B | Verified | full text (PDF); claim matched on title/abstract only | BoolQ yes/no questions (dataset description). | — | — | No change | — |
| 68 | `cobbe2021` | B | Verified | full text (PDF); claim matched on title/abstract only | GSM8K math word problems (dataset description). | — | — | No change | — |
| 69 | `zhou2023ifeval` | B | Verified | full text (PDF); claim matched on title/abstract only | IFEval: verifiable instruction categories including format. | — | — | No change | — |
| 70 | `datacamp` | A | Verified | cleanup v6 record | Secondary source repeating vendor benchmark figures; verifies the repetition only. | — | — | No change | — |

## Open items for the authors

1. Stanovich and West: obtain full text to verify the System 1 / System 2 labels claim, or keep the reworded sentence.
2. Chow (1970): verify the calibrated-confidence condition from full text or a citing source.
3. Kahneman (2011) and Sloman (1996): check the book or full text if the framing wording is to be stronger than the current sentences.
4. Confirm venues recorded as 'not re-verified in this pass' (Wei, Yao, Aggarwal, tu2025autothink).
5. Pan et al.: confirm the author list against the ACM record.
6. Silver et al.: the Nature record author list should be completed from the DOI page; the entry currently uses 'Silver D, et al.'.

