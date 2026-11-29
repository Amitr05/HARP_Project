# ABSTRACT_AND_KEYWORDS_v7.md

Editorial pass v7, 4 November 2026. Replaces the single-paragraph abstract (about 345 words) with the structured abstract required by SN Computer Science (Purpose, Methods, Results, Conclusion; 150–250 words).

## Abstract (structured)

**Purpose.** Typed System-1 (S1) decision models return a choice, a score or an explicit null, whereas System-2 (S2) large language models (LLMs) generate free text at higher cost. We ask whether a router can send each prompt to S1, S2 or a hybrid, with output admissibility as a hard constraint.

**Methods.** We built S1S2-Bench v0.2: 1,135 public-dataset items in six families, each rendered under three output contracts (3,405 decision instances). Items were split into grouped development and 243-item held-out sets. The bag-of-words S1 stand-in and all thresholds were chosen on development data only. We compared always-S1, always-S2, HARP variants and an oracle, using paired bootstrap intervals and exact McNemar tests.

**Results.** The S1 stand-in scored 0.453 on held-out items (aggregate expected calibration error 0.048). Always-S2 scored 0.844; HARP-v3 scored 0.848 (95% CI 0.802 to 0.893) and sent 88.1% of items to S2. Its paired difference from always-S2 was +0.4 points (95% CI −2.5 to +3.3), so no accuracy gain was shown. The oracle (0.942) is an unattainable reference. The 80% target is met, but always-S2 already meets it. In the math family a question-blind rule scores 96% against 25% chance, so math results do not measure reasoning.

**Conclusion.** On this proof-of-concept benchmark, admissibility-aware routing did not measurably change accuracy relative to always-S2 and saved 12% of S2 calls. The typed model Jev was not evaluated. The findings show no cost or accuracy benefit and call for replication on independent, human-written prompts.

**Word count:** 241 words including the four section labels (50 / 60 / 87 / 44 per section). Within 150–250.

## Keywords (6)

LLM routing; System-1/System-2 routing; typed decision models; admissibility constraints; calibration; benchmark provenance.

Status: proposed by the editor and not yet confirmed by the authors. The list is in the manuscript as "Keywords:" so the DOCX and PDF show it; the confirmation status is recorded here and in `FINAL_SUBMISSION_CHECKLIST.md`.

## Where each number in the abstract comes from

Each value was recomputed from the logs by `/home/user/s1s2bench/verify_results.py` (no model calls). Result: 56 rows, 51 verified (including rounding), 5 new McNemar tests, 0 unresolved. Source: `RESULTS_VERIFICATION.csv`.

| Abstract value | Meaning | Source | Check |
|---|---|---|---|
| 1,135 items; six families | benchmark size | `data/bench_v02_items.jsonl` | counted |
| 3,405 decision instances | 1,135 items × three output contracts (composition, not evaluated) | manuscript §6 | arithmetic |
| 243-item held-out set | test split | `logs/clean_split_manifest.json` (clean protocol); `route_v3_rows.jsonl` | verified |
| 0.453 | S1 stand-in held-out accuracy (110/243) | `route_v3_rows.jsonl` | verified |
| 0.048 | aggregate ECE, 10 equal-width bins | `route_v3.json` `_calibration` | verified |
| 0.844 | always-S2 accuracy (205/243) | `route_v3_rows.jsonl` | verified |
| 0.848, CI 0.802–0.893 | HARP-v3 accuracy, bootstrap CI | `route_v3_rows.jsonl`; manuscript Table 6 | verified |
| 88.1% | HARP-v3 S2 share | `route_v3_rows.jsonl` | verified |
| +0.4 points, CI −2.5 to +3.3 | paired difference vs always-S2 | manuscript Table 6; independent recompute | verified (point); CI differs slightly by method, noted in RESULTS_VERIFICATION |
| 0.942 | oracle (upper bound, not a policy) | `route_v3_rows.jsonl` | verified |
| 12% fewer S2 calls | 1 − 0.881 | derived | verified |
| 96% vs 25% chance | question-blind rule on GSM8K distractors (173/180, 0.961) | `data/bench_v02_items.jsonl` (recomputed); RESULTS_VERIFICATION row 'GSM8K related-option probe' | verified (rounding) |
| "80% target met by always-S2" | 0.844 ≥ 0.80 | derived | verified |

## Points the authors must confirm

- The abstract says the 80% target is met but is not a useful test, because always-S2 meets it. This follows the manuscript's wording and the open decision on the target metric (routed held-out accuracy vs S1 accuracy on routable families). The abstract uses routed held-out accuracy, the definition the manuscript already uses.
- "Typed model Jev was not evaluated" is stated because no Jev output was used. The one pre-guard Jev call (ledger, 22 Oct 2026, 310 input tokens) produced no result used in the paper. The balance is not verified.
- The abstract has no claim about human-written prompts. The benchmark has no human-written items (provenance A 755, D 380), so the conclusion asks for replication on independent, human-written prompts.
