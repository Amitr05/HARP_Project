# Usage limits and the caps I will not cross

Last checked: 22 October 2026. Two providers are involved: **Jev AI** (small model) and
**Google Gemini** (big LLM). Caps are enforced in code by `usage_guard.py`, not just promised here.

## 1. Jev AI (jev-ai.pro)

| Fact | Source |
|---|---|
| Your balance: **20 credits, 0 input tokens** (after my first call). | Your account, reported to me |
| Once tokens run out, each request costs **1 credit** for the whole request (Jev model rate 1x). | jev-ai.pro/docs (billing) |
| Your purchased or existing credits are used as the balance. The docs also give 11 free credits per 7-day cycle plus a daily check-in. Check the live balance at jev-ai.pro/jev-api. | jev-ai.pro/docs |
| Output tokens are free. | jev-ai.pro/docs |

**Threshold I will not cross: 10 Jev calls in total, lifetime.**
- One is already used (the first decision call), so **9 remain**.
- I keep 10 as the hard ceiling and leave the rest of your 20 credits untouched.
- Cached answers are free and are not counted.
- Jev retries are off except for one resend after a 429 rate-limit response, and that resend is also counted.

## 2. Google Gemini free tier (AI Studio)

| Fact | Source |
|---|---|
| Google's official page no longer prints per-model free numbers. It points to your live limits in AI Studio: aistudio.google.com/rate-limit | ai.google.dev/gemini-api/docs/rate-limits |
| Limits apply per **project**, not per key. RPD resets at **midnight Pacific**. | Same page |
| Free-tier Gemini 3.x Flash models show a limit of **20 requests per day** in 429 errors. | Community reports, Sep–Oct 2026 (web search; not official) |
| Flash-Lite models show about **500 requests per day**, and about 15 requests per minute. | Community reports, Sep–Oct 2026 (web search; not official) |
| **Pro models have no free quota** ("limit: 0"). Retrying does not help. | Community reports, Sep–Oct 2026; official page says free tier is Flash/Flash-Lite |
| Failed or 503 requests **also count** toward the daily quota. | Community reports, Sep 2026 (not official) |
| Reports conflict on the reset time. The official page says Pacific; one Oct 2026 report says UTC. The guard uses Pacific. | Official page vs. one report |

These numbers come from community reports and search results, not from an official table. Confirm the live numbers in AI Studio before the first real call.

**Thresholds I will not cross, per Pacific day:**

| Model | Role | Reported free limit | My cap | Why |
|---|---|---|---|---|
| `gemini-3.8-flash` | frontier (big LLM) | ~20/day | **15/day** | 5 spare for failed attempts |
| `gemini-3.1-flash-lite` | cheap LLM | ~500/day | **300/day** | 40% margin |
| `gemini-3.1-pro` (any Pro) | — | none (limit 0) | **never called** | Not on the free tier |

Also paced: frontier at most 4 requests per minute, cheap at most 12 per minute.
Retries: a request gets at most 3 attempts, and each attempt is counted.

## 3. What this means for the benchmark (honest)

- The full benchmark needs about **3,400 decisions**, each run through both big-LLM profiles.
- On the free tier, the frontier profile at 15/day would take **over 200 days**. The cheap profile at 300/day would take about **11 days**.
- So **the full benchmark cannot run on the free tier.** A paid billing account is required, and it costs money.
- The free tier can run a **pilot**: about 15 items per day on the frontier model, plus cheap-model comparisons.

## 4. How the guard works

1. Before every network call, it checks the count for that model in `logs/usage_ledger.jsonl`.
2. If the cap is reached, it raises an error and makes **no call**.
3. Each attempt is written to the ledger **before** it is sent. Failed attempts count too.
4. The ledger persists across restarts, so a restart cannot reset the count.
5. Models with no cap defined are refused entirely.
6. Tests in `test_guard.py` confirm this with no network access.

Check current usage any time: `python3 -c "import usage_guard as U; print(U.status_report())"`
