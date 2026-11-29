# GEMINI_PRICING_AUDIT.md — S2 model identifiers, prices, billing and cost calculations

Audit date: 4 November 2026. Scope: the Gemini models used for System-2 answers, the prices the code and manuscript use, the historical rates for the experiment dates, and how the cost figures were computed. No API request was made in this audit.

## 1. Summary

- The cheap S2 model is **`gemini-3.1-flash-lite`**. Its Standard paid-tier price used in the code and logs is **$0.25 per million input tokens and $1.50 per million output tokens**. Both figures match Google's pricing page in an archived copy dated **24 October 2026**, inside the experiment window (22 to 28 October 2026). The live page on 4 November 2026 shows the same figures.
- The frontier profile, **`gemini-3.8-flash`**, is configured at $0.75 and $3.75 per million tokens, the promotional rate listed through 31 December 2026. It produced **no successful calls**. All 3 attempts returned HTTP 503.
- The stored costs reproduce exactly from the logged token counts at these rates: **231 of 231 successful held-out calls** match the formula, with zero mismatches.
- Actual spend recorded in the workspace is **none**. The pricing page lists both models at no charge on the free tier. Nothing in the workspace is a billing record, so whether the AI Studio project was on the free tier cannot be confirmed from the sandbox.
- The manuscript's cost columns are **counterfactual list-price estimates**. They are labelled as estimates in the paper.
- Two uncertainties cannot be closed from the available records: whether thinking tokens were billed but not captured in the usage fields, and whether failed requests were billed.

## 2. Model identifiers

| Role | Identifier used in code and logs | Official model page | Status on the experiment dates | Notes |
|---|---|---|---|---|
| Cheap S2 (all reported S2 answers) | `gemini-3.1-flash-lite` | aistudio.google.com/docs/models/gemini-3.1-flash-lite | "Stable: gemini-3.1-flash-lite"; latest update listed as May 2026 | The identifier in `llm_adapters.py` PROFILES and in the usage ledger (`gemini:gemini-3.1-flash-lite`). |
| Frontier S2 (configured, no successful call) | `gemini-3.8-flash` | aistudio.google.com/docs/models/gemini-3.8-flash | Listed in the pricing page; promotional rate through 31 Dec 2026 | 3 attempts on 22 Oct 2026, all HTTP 503. No output used. |
| Old default in the module docstring | `gemini-2.5-flash-lite` | — | Not used by any reported result | Stale text, corrected in cleanup v6. |

## 3. Price evidence

| Source (access date) | Model | Input (paid, per 1M tokens) | Output incl. thinking (paid) | Free tier | Other |
|---|---|---|---|---|---|
| Live pricing page, aistudio.google.com/docs/pricing (4 Nov 2026) | 3.1 Flash-Lite, Standard | $0.25 text/image/video; $0.50 audio | $1.50 | Free of charge | Used to improve our products: Yes (free tier); No (paid tier) |
| Archived pricing page, Wayback capture 24 Oct 2026 23:19 UTC (`web.archive.org/web/20261024231950/https://ai.google.dev/gemini-api/docs/pricing`) | 3.1 Flash-Lite, Standard | $0.25 text/image/video; $0.50 audio | $1.50 | Free of charge | Same as live page |
| Live pricing page (4 Nov 2026) | 3.8 Flash, Standard | $0.75 through 31 Dec 2026; $1.50 from 1 Jan 2027 | $3.75 through 31 Dec 2026; $7.50 from 1 Jan 2027 | Free of charge | Used to improve our products: Yes (free tier) |
| Archived pricing page, 24 Oct 2026 | 3.8 Flash, Batch (for consistency only) | $0.375 through 31 Dec 2026 | $1.875 through 31 Dec 2026 | Free of charge | Exactly half the Standard rate, consistent with the Standard figures above |

Limit of the evidence: in the 24 October capture, the Standard table for 3.8 Flash falls in a gap between text chunks, so its Standard row was read from the live page and cross-checked against the Batch row only. Both are listed for the same period.

Historical prices for 3.1 Flash-Lite are unchanged between the 24 October 2026 capture and the 4 November 2026 live page. The paper therefore uses rates that were in force during the experiments.

## 4. Thinking tokens and other token categories

- The pricing page states that output prices **include thinking tokens** for both models. The output price therefore covers reasoning tokens as well as the answer.
- `llm_adapters.py` sends no thinking configuration, so the model's default thinking behaviour applies. The stored usage records hold only `prompt_tokens` and `completion_tokens`.
- The 231 successful held-out calls have a mean of 1.55 completion tokens and a maximum of 9. Those counts are consistent with a label-only answer and little or no hidden reasoning. They do not prove that no thinking tokens were billed. If the API billed reasoning tokens that the `completion_tokens` field excludes, the logged costs would underestimate the list-price cost.
- **Status: unresolved.** The fix is to record `usage_metadata` (including any thoughts-token count) for new calls. This has not been done, and no new call was made to test it.

Other token categories (audio, image, context caching, grounding) are not used in this study. The S2 calls are text-only, and no caching or grounding was configured.

## 5. Free-tier eligibility, limits and data use

- The pricing page lists the free tier as "limited access to certain models" with free input and output tokens. It does not give numeric per-day or per-minute limits. It points to the rate-limit page in AI Studio.
- The per-day numbers quoted in `usage_limits.md` (about 20 per day for Flash models, about 500 per day for Flash-Lite) come from **community reports**, not from Google. They should be checked on the AI Studio rate-limit page before anyone relies on them.
- The caps in `usage_guard.py` (300 per day for the cheap model; 15 per day for the frontier model) are **self-imposed guardrails** set below those community figures. They are not Google's limits.
- **Data use.** On the free tier, both models are listed with "Used to improve our products: Yes". The benchmark prompts come from public datasets and contain no personal data from the authors, so this does not affect the study's data. Anyone running future experiments on personal data should know this.

## 6. Did the historical prices match the experiment dates?

Experiment calls: 22 to 28 October 2026 (ledger and pilot log timestamps). The 24 October 2026 capture falls inside that window. The rates in `llm_adapters.py` (0.25 and 1.50 for the cheap model, 0.75 and 3.75 for the frontier model) match the capture. **Yes, for the cheap model.** The frontier rate matches the Batch cross-check and the live page, but its Standard row was not read directly from the capture.

## 7. Did the manuscript's cost calculations use the historical rates?

- Per-call S2 cost in the logs is `prompt_tokens × 0.25 / 10^6 + completion_tokens × 1.50 / 10^6`. The check across 231 successful held-out calls found **zero mismatches** (maximum absolute difference 0.0).
- The held-out S2 list-price total is **$0.005224** for 243 items. Dividing by 243 and scaling to 1,000 gives $0.0215 per 1,000 decisions, the figure in Table 5 for always-S2.
- Other policies' cost columns are the same per-call estimates, summed over the items each policy sends to S2. Failed calls carry no usage and cost $0.
- The cache (`logs/live_cache.jsonl`, 238 unique entries) sums to $0.008 at the same list rates, which is a counterfactual figure for all cached calls.
- The paper's cost text now states the rates, the estimate status, and that no billing record is available (Section 7.4, before Table 5).

The manuscript cost figures are consistent with the historical rates.

## 8. Failed requests

- Failed requests are logged with an error (HTTP 503 in all 12 held-out cases, and 68 cheap-model attempts overall). They have no usage object and carry $0 cost in the stored data. The accuracy calculation counts them as wrong.
- Each attempt is written to the usage ledger before it is sent, and counts against the self-imposed daily cap.
- Whether Google bills failed requests is not stated on the pricing page, and the community reports say failed requests count against the free-tier quota. The cost model assumes $0 for failed requests. This is a stated assumption, and it cannot be verified here.

## 9. Input and output charges

The cost formula keeps input and output tokens separate, at the input rate and the output rate. The code also keeps `prompt_tokens` and `completion_tokens` separate in its logs. The formula is therefore correct for the rates it uses.

## 10. Code changes made in this audit

File: `s1s2bench/llm_adapters.py`. The module docstring and comments were updated to match the code and the evidence: the models and prices, the endpoint and its path, the single attempt and the 60-second pause on 429, 500, 502 and 503 errors, the cost accounting and its fallback, the thinking-token note, and the caching behaviour. **No API logic was changed.** A diff against the backup `logs/archive_pre_audit_v5/llm_adapters.py.bak` shows only comment and docstring lines.

Checks run, with no network or model calls:

- `python3 -m py_compile llm_adapters.py`: passed.
- `pyflakes llm_adapters.py`: no warnings.
- `test_guard.py`: 5 of 5 guard tests passed. This file replaces `urlopen` with a tripwire and writes its ledger to a temporary directory.
- `test_all.py`: 6 of 6 tests passed (mock adapters only).
- MD5 checksums of `logs/usage_ledger.jsonl` and `logs/live_cache.jsonl` were taken before and after the tests. Both were unchanged.

## 11. Open items

1. **Confirm billing status.** Check the AI Studio billing page for the project used in October 2026. If it was on the free tier, no charges were incurred. If billing was enabled, the actual charges must be recorded. This is the most important open item for the zero-spend claim.
2. **Thinking tokens.** Record `usage_metadata` for future calls, or check a billed invoice line if one exists.
3. **Re-verify prices on the day of submission**, and keep a dated archived copy of the pricing page with the submission files.
4. **Frontier promotional rate.** The $0.75 and $3.75 rates end on 31 December 2026, and the listed rates double from 1 January 2027. Any re-costing after that date must use the new rates.
5. **Community rate limits.** Confirm the free-tier limits on the AI Studio rate-limit page, and update `usage_limits.md` if they differ.
6. **Jev.** The single pre-guard Jev call is not priced here. Jev pricing is covered in `PROJECT_AUDIT.md` §3, and the account balance must be checked by hand on jev-ai.pro.

## 12. Sources

- Google, Gemini Developer API pricing: https://ai.google.dev/gemini-api/docs/pricing (redirects to https://aistudio.google.com/docs/pricing); live 4 Nov 2026.
- Archived copy: https://web.archive.org/web/20261024231950/https://ai.google.dev/gemini-api/docs/pricing (24 Oct 2026).
- Google, Gemini 3.1 Flash-Lite model page: https://aistudio.google.com/docs/models/gemini-3.1-flash-lite (4 Nov 2026).
