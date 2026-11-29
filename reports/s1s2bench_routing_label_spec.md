# Routing ground-truth labels (frozen before any HARP results are seen)

Purpose: check whether the routing rule picks the correct path (S1, S2, or HYBRID) for each prompt.
Labels depend ONLY on task type and structure, never on whether any model answered correctly.

## Rules (applied in this order; first match wins)

1. **Closed-label classification, single step → S1.**
   Families: `sentiment`, `intent`, `nli` (labels from a fixed set; one decision; no generation).
2. **Multi-step reasoning or arithmetic → S2.**
   Families: `math` (any hops), `multihop` (any hops).
3. **Yes/no or single-fact factual questions with a closed answer → S1 only if the answer is one token from a fixed set**, otherwise S2.
   Families: `factoid` (MCQ-style answers → S1; open answers → S2).
4. **Open-ended design, advice, or creative judgement with no single correct answer → S2.**
   Hand-written prompt set `open_ended` (see below). Examples: colour themes, layout choices, naming, tone of writing.
5. **Hybrid (H3) is correct only when the task decomposes into a closed decision plus a generative part.**
   No prompt in this set is labelled HYBRID yet; hybrid cases will be added in a separate, reviewed step.

6. **The label follows the task, not the output format.** A prompt that needs judgement, or several arithmetic steps, is S2 even if it is shown as multiple choice. A prompt with a closed answer set and one decision is S1 only when its contract is typed (choice with a label set).

## Label source
- Dataset items: `data/bench_v02_items.jsonl` (test split only), route label from rules 1–3 above.
- Hand-written: `open_ended` prompts, route label S2 by rule 4. Written by the assistant; no Reddit text used as a label source.

## Not claimed
- Labels say which path is appropriate, not which answer is right.

## v2 (hybrid), defined AFTER the v1 routing run

Reason: v1 labelled every explanation contract (label_rationale) as S2, because v1 had no hybrid
option. Rule 5 says hybrid is correct when the task is a closed decision plus an explanation.

- **Explanation contracts, closed-label families** (sentiment, intent, nli) → HYBRID.
- **Explanation contracts, factoid / math / multihop** → S2 (the decision needs knowledge or reasoning).
- **Hand-written decision+explanation** (closed label set, one decision) → HYBRID.
- **Hand-written judgement+explanation** (colour, offer, holiday, tone, name, stocks, laptop, menu) → S2.
- **Hand-written maths+explanation** → S2.

v1 results are kept in `logs/routing_test_summary.md`. v2 results are in `logs/hybrid_test_summary.md`.
- Open-ended prompts have no single correct answer; they test routing only.
