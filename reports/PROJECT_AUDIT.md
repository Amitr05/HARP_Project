# PROJECT_AUDIT.md — HARP / S1S2-Bench v0.2 (audit v5)

Audit date: 4 November 2026 (sandbox clock). Scope: everything under `/home/user/s1s2bench`, `/home/user/paper`, and the root-level drafts. No API calls were made in this audit. The only network use was a read-only arXiv lookup and pip installs of free packages.

## 1. Directory structure and purpose

| Path | Purpose | Status |
|---|---|---|
| `s1s2bench/clean_protocol.py` | Grouped train/dev/held-out builder and leakage audit. Group key = normalised premise (NLI) or normalised prompt. | **Current protocol.** Verified. |
| `s1s2bench/s1_v3.py` | System-1 candidates, grouped 5-fold selection on dev, calibrator, MCQ option scorer, `run_selection()`. | **Current.** Reproduces `logs/s1_selection.md`. |
| `s1s2bench/s1_baselines_dev.py` | **New (audit v5).** Dev-only baselines: majority, NB, LR, linear SVM on word, char, word+char TF-IDF. | New; reproduces the selected intent model exactly (0.912 / 0.779). |
| `s1s2bench/route_v3.py` | Nested-CV routing evaluation on the 243 held-out items; writes `logs/route_v3*.{json,md,jsonl}`. | **Current.** Offline (reads cached S2 answers). Difficulty term fixed in audit v5 (no effect; see CHANGELOG). |
| `s1s2bench/paired_diff.py` | Paired bootstrap vs always-S2 → `logs/route_v3_paired.*`. | Current. Independent recomputation agrees (see RESULTS_VERIFICATION.csv). |
| `s1s2bench/violations_offline.py` | Offline feasibility-violation counts per contract (729 rows). | Current. Output `logs/violations_offline.json`. |
| `s1s2bench/distractor_audit.py` | MCQ option-frequency and relatedness diagnostics → `logs/distractor_audit.md`. | Diagnostic only; not a policy. |
| `s1s2bench/provenance_v4.py` | Provenance categories, duplicate and premise checks, GSM8K probe → `data/bench_v02_items_provenance.jsonl`, `logs/provenance_audit.*`. | Current. |
| `s1s2bench/analysis_v4.py` | Figures 1–12 and CSVs for existing data → `paper/figures/v4/`, `logs/v4_csv/`. | Current; re-run after a title fix. |
| `s1s2bench/verify_results.py` | **New (audit v5).** Recomputes manuscript numbers from raw logs → `logs/RESULTS_VERIFICATION.csv`. | New. |
| `s1s2bench/fig_v3.py` | v3 figures (frontier, per-family, reliability, latency). | Current; H3/H3d label offsets fixed in audit v5. |
| `s1s2bench/collect_data.py` | Benchmark construction (dataset download, templates, MCQ rendering). | Reads `data/raw/` cache; writes `bench_v02_items.jsonl` (not re-run, to keep the frozen file). |
| `s1s2bench/harp.py` | HARP rule (admissibility → difficulty → confidence), legacy formula including the prompt-length term. | Current implementation of Eq. 2. |
| `s1s2bench/llm_adapters.py` | OpenAI-compatible adapters for the cheap and frontier Gemini profiles, plus a **Jev adapter**. | See §3 (Jev). Price docstring is stale (see §4). |
| `s1s2bench/usage_guard.py`, `usage_limits.md` | Code-enforced daily caps and lifetime Jev cap. | Working in code; one Jev call predates the guard (see §3). |
| `s1s2bench/hybrid*.py`, `real_fig10_hybrid.py` | Hybrid explanation pilot (free tier, 51 items). | Pilot only. Not a clean evaluation. |
| `s1s2bench/pilot*.py`, `run_v02.py`, `runner.py`, `bench.py`, `adapters.py`, `metrics.py`, `bootstrap_ci.py`, `figs*.py`, `real_figures.py`, `real_fig05_violations.py` | Earlier (v0.2) pipeline, mock and live runs. | Superseded by v3/v4 for results. Kept for provenance. Do not cite v0.2 numbers. |
| `s1s2bench/test_all.py`, `test_guard.py`, `route_test.py` | Unit tests (6/6 pass) on the v0.2 harness with mock adapters. | Verify code paths, **not** the paper's numbers. |
| `s1s2bench/README.md`, `REPORT_v3.md`, `REPRODUCE_v3.md` | Earlier documentation. README still describes the v0.2 mock setup. | README outdated; see `REPRODUCE.md` in this folder. |
| `s1s2bench/requirements.txt` | Pinned versions. | Updated in audit v5 (reportlab, pypdf, pillow added). |
| `paper/paper_src.md` | Authoritative manuscript source. | Updated in audit v5 (see CHANGELOG). |
| `paper/build_docx.py` | DOCX builder (two-column layout, citation numbering). | Current. |
| `paper/build_pdf.py` | **New (audit v5).** Free reportlab renderer for the PDF. | New; plain single-column rendering. |
| `paper/refs.py`, `paper/references.bib` | Reference entries (71 cited). | Google entry corrected in audit v5; see DATA/RESULTS notes. |
| `paper/ref_check_arxiv.json` | Earlier arXiv metadata check (2026-10-28). | Covered 52 of 53 arXiv IDs. The 53rd (`google`) had a typo, now fixed, and was checked manually on arxiv.org in this audit. |
| `paper/figures/` | v3 figures (measured), `fig01_harp_flow.png` (conceptual schematic), `v4/` figures, `superseded_v2/`. | See FIGURES/. |
| `/home/user/figures/*_mockup.png` | Three mock-up figures (`fig04_pareto_mockup`, `fig11_fast_sufficiency_mockup`, `fig14_retry_tax_mockup`). | **Illustrative mock-ups. Not evidence. Excluded from FINAL_SUBMISSION.** |
| `/home/user/router_app/`, `/home/user/router_eval/` | Separate earlier prototypes (prompt-router app; router accuracy harness). Their READMEs describe mock or local models. | Not part of the paper's evidence. Not audited line by line. |
| `/home/user/s1s2_paper_draft.md`, `s1s2_routing_literature_and_plan.md`, `s1s2_benchmark_algorithm.md`, `s1s2_references.bib` | Earlier drafts and planning notes. | Superseded by `paper/paper_src.md`. |
| `/home/user/uploads/s42979-026-05344-3 (1).pdf` | Springer Nature SN Computer Science sample paper (formatting reference). | Reference only. |

**The original one-page research proposal was not found in the workspace** (no file matching "proposal"). This audit therefore checks the manuscript against the experiment logs, not against the proposal.

**The project ZIP was not provided as a single archive.** The audit used the workspace folders above.

## 2. What works

- **Leakage-controlled protocol.** `clean_protocol.py` produces a held-out set with zero group overlap with dev (checked: 0 dev rows and 0 pool rows share a group key with held-out items).
- **System-1 selection** reproduces exactly from scratch (intent SVC word+char: 0.912 / 0.779; sentiment NB 0.664; NLI LR 0.475; multi-hop LR 0.561).
- **Routing evaluation** reproduces: a rerun of `route_v3.py` gives identical accuracies, routes, costs and escalation counts. Only wall-clock S1 timing changed (0.3 → 0.4 ms p50).
- **Headline numbers** reproduce from raw logs (`verify_results.py`: 51 of 56 claims match, 5 are new McNemar tests and none is unresolved; see RESULTS_VERIFICATION.csv).
- **Offline analyses** (provenance, violations, distractor diagnostics, figures and CSVs) run without any model call.
- **Cost enforcement in code**: `usage_guard.py` refuses calls at the daily caps and at the Jev lifetime cap.

## 3. Jev — status (important)

- **Jev was not evaluated.** No result file contains Jev outputs (`grep -il jev logs/route_v3*.json* logs/s1_selection.json logs/v02_log.jsonl` returns nothing).
- The `llm_adapters.py` file contains a complete Jev adapter (endpoint `POST {base}/v1/systemone`, bearer auth read from the environment). It is not used by any routing result.
- **One Jev API call did occur.** `logs/usage_ledger.jsonl` contains two Jev entries on 2026-10-22: a `reserved` entry and an `ok` entry marked "recorded retroactively", with the note "pre-guard decision call (billing example), 310 input tokens". The call predates the usage guard. Its output is not in any result file. **Whether it consumed any credit on the Jev account could not be verified from the sandbox. Please check the Jev balance at jev-ai.pro.** This is a deviation from the standing instruction that Jev calls are not allowed, and it should be disclosed in the submission if the account was charged.
- The paper states that Jev was not measured (Section 7, "Not measured"; Limitation 5). Those statements are correct.

## 4. What is incomplete

- Clean hybrid explanation evaluation (not re-run; quality not scored).
- Retry-tax panel (not built). The paper no longer claims a retry-tax measure in the contributions.
- S2 answers on the dev set (none exist), so thresholds cannot be tuned on dev data. Thresholds are chosen by nested CV on the held-out set. This is a real limitation, not a solved problem.
- Human-written or independently authored supplementary set (not built; needs human annotators).
- Out-of-domain and hybrid-seam failure categories (no observations; shown as "not measured" in Figure 11).
- PDF typesetting to Springer SN CS style (a free renderer is used; not the journal proof).

## 5. What is broken or inconsistent (found in this audit)

| # | Issue | Severity | Status after audit v5 |
|---|---|---|---|
| 1 | Difficulty formula in `route_v3.d_hat` omitted the prompt-length term (0.10 · 1[tokens > 200]) that the paper's Eq. 2 and `harp.py` include. | Medium (documentation/code mismatch) | **Fixed.** Term restored; routing rerun; no change (no held-out prompt exceeds 200 tokens; longest 494 characters). |
| 2 | Paper's `Google` reference attributed the arXiv technical report to the blog's authors. | Medium (citation accuracy) | **Fixed** (arXiv 2508.15734 is by Elsworth et al.; checked on arxiv.org). |
| 3 | Stale price defaults in `llm_adapters.py` docstring ($0.10 / $0.40) disagree with the profile actually used ($0.25 / $1.50 per M tokens, which reproduce the logged costs). | Medium (documentation) | **Documented.** Paper states the profile used. Code docstring still stale; fix recommended. |
| 4 | Latency: `route_v3.json` S1 latency (0.3 ms p50, batch-amortised) and the single-call S1 timing (1.52 ms p50, `heldout_item_table.csv`) use different measurements. The earlier 1.6 ms value has no matching artifact and was withdrawn from the manuscript (edit E5). | Low | **Resolved in text** (E5); Figure 9 relabelled at the final audit so the HARP series is marked as mixed batch-amortised and wall-clock values. |
| 5 | Intro paragraph claimed a "retry-tax measure", which was never built. | Medium (overclaim) | **Fixed.** |
| 6 | Figure 11 title said "Grey rows" but the rows were not grey. | Low | **Fixed** and regenerated. |
| 7 | v3 frontier figure had overlapping labels (H3/H3d). | Low | **Fixed** and regenerated. |
| 8 | Paper described S1 features as "TF-IDF"; the selected features are the word 1–2 gram and char 2–5 gram union. | Low–medium (method detail) | **Fixed** in the protocol section. |
| 9 | Per-family "S1" accuracy 0.903 (intent) exists only as a policy-level number in `route_v3.json`. It is not S1 standalone (0.677). | Medium if mis-cited | **Checked.** The manuscript uses 0.677. |
| 10 | Cost of Jev billing example unknown (see §3). | Medium | **Disclosed; user action required.** |
| 11 | `README.md` in `s1s2bench` describes the v0.2 mock setup and says "No API keys needed for the pilot". | Low | **Not fixed**; superseded by `REPRODUCE.md`. |
| 12 | Unit tests (`test_all.py`) pass but use v0.2 mock adapters and synthetic metrics. | Low (interpretation) | Documented; they test code paths only. |
| 13 | Paper front matter has placeholders for author names, affiliations and email. | Blocking for submission | **Left for the author** (not invented). |
| 14 | Original proposal not present in the workspace. | Low | Noted. |

## 6. Which results are reproducible

Reproducible from the stored logs (no model calls): all S1 selection and held-out S1 numbers; all routing policy numbers (accuracy, S2 share, escalations, costs as logged estimates); paired bootstrap; McNemar tests; ECE and Brier; ablation; provenance counts; leakage counts; all 12 v4 figures and their CSVs; v3 figures.

Reproducible only from stored S2 answers: anything involving the cheap LLM. The S2 answers are in `logs/pilot_live_log.jsonl`, `logs/live_cache.jsonl` and `logs/route_v3` inputs. Re-querying the Gemini endpoint would give different outputs over time and would consume free-tier quota. It is not part of the reproduction path.

Not reproducible: the Jev model (not measured); the clean hybrid explanations (not re-run); the v0.2 mock results (superseded).

## 7. Missing artifacts

- A single archive of the original project ZIP and the original one-page proposal (not in the workspace).
- Raw S2 HTTP responses (only parsed answers and error details are logged).
- Explanation-quality rubric and scores for the hybrid (none exist).
- Human annotations for the supplementary set (none exist; see DATA_AUDIT.md).

## 8. Recommended fixes, ranked

1. **Check the Jev account balance and disclose the single pre-guard Jev call** in the submission if it was charged (§3).
2. **Add author names, affiliations, email and declarations** (Declarations section) — required for submission.
3. **Decide on the supplementary human-written set.** Without human annotators the paper must keep saying the benchmark has no human-written prompts. A fresh independent evaluation set is the only way to test generator bias.
4. **Fix the stale price docstring** in `llm_adapters.py` and re-verify the Gemini price sheet before submission (the "Oct-2026 verified" note has no recorded source).
5. **Re-read every Section 6–11 claim against RESULTS_VERIFICATION.csv** after any further edit.
6. **Replace the outdated `s1s2bench/README.md`** with `FINAL_SUBMISSION/REPRODUCE.md` in the repository.
7. **Verify the remaining 8 references** that have no registry check (Kahneman 2011; Wason 1966; six web sources). See DATA_AUDIT.md §6.
8. **Typeset the PDF** in the journal template (Springer SN CS) with a word processor. The bundled PDF is a plain rendering.

---

## Cleanup v6 update (4 November 2026)

- §5 item 3 (price docstring) is fixed in `llm_adapters.py`: the docstring now states the models and prices actually used. The logic is unchanged. See `GEMINI_PRICING_AUDIT.md`.
- §8 item 7 (remaining references) is now narrower: `REFERENCE_VERIFICATION.md` lists the status of each entry. Claim-level checks remain for about 55 entries.
- The table and section numbers in this document are from before cleanup v6. The renumbering map is in `CHANGELOG.md`.
- The single Jev call (§3) is unchanged. The account balance still needs checking by hand.
