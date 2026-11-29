# S1S2-Bench v0.2 — run summary

Items: 24 unique (12 train / 12 test) x 3 paired contracts. S1 = **trained** NB typed stand-in (multiclass + MCQ matcher, train split). S2 = LIVE API calls. Models: gemini-2.5-flash-lite (cheap), gemini-3.8-flash (frontier). Headline numbers are computed on the **test split**.

## Mechanisms (test split)

| mechanism | quality | $/1k | p50 ms | p95 ms |
|---|---|---|---|---|
| TrainedS1 (stand-in) | 0.222 | 0.13 | 0 | 250 |
| LLM-cheap (gemini-2.5-flash-lite) | 0.225 | 0.01 | 89 | 99 |
| LLM-frontier (gemini-3.8-flash) | 0.225 | 0.08 | 11 | 99 |
| Hybrid-H3 (Jev/stand-in + LLM-frontier) | 0.222 | 0.16 | 0 | 349 |

## Routers (test split, retry tax charged)

| router | quality | true $/1k | FVR | retry tax $/1k | regret | routing acc |
|---|---|---|---|---|---|---|
| HARP | 0.392 | 0.31 | 0.000 | 0.00 | 0.114 | 0.278 |
| R0-always-S2 | 0.225 | 0.08 | 0.000 | 0.00 | 0.277 | 0.306 |
| R1-always-S1 | 0.336 | 0.19 | 0.667 | 55.74 | 0.501 | 0.333 |
| R3-difficulty-only | 0.281 | 0.16 | 0.500 | 41.80 | 0.473 | 0.306 |
| R4-HARP-learned | 0.392 | 0.32 | 0.000 | 0.00 | 0.115 | 0.278 |
| R5-conf-only | 0.392 | 0.34 | 0.000 | 0.00 | 0.115 | 0.278 |
| R6-javas-router | 0.392 | 0.31 | 0.000 | 0.00 | 0.114 | 0.278 |
| R7-contract-only | 0.447 | 0.32 | 0.000 | 0.00 | 0.059 | 0.278 |
| R8-no-confidence | 0.392 | 0.29 | 0.000 | 0.00 | 0.114 | 0.250 |

## Routers — label_only rows only (the typed-decision economics)

| router | quality | true $/1k | FVR | regret |
|---|---|---|---|---|
| HARP | 0.500 | 0.36 | 0.000 | 0.253 |
| R0-always-S2 | 0.333 | 0.09 | 0.000 | 0.414 |
| R1-always-S1 | 0.667 | 0.40 | 0.000 | 0.087 |
| R3-difficulty-only | 0.500 | 0.32 | 0.000 | 0.252 |
| R4-HARP-learned | 0.500 | 0.39 | 0.000 | 0.253 |
| R5-conf-only | 0.500 | 0.46 | 0.000 | 0.254 |
| R6-javas-router | 0.500 | 0.36 | 0.000 | 0.253 |
| R7-contract-only | 0.667 | 0.40 | 0.000 | 0.087 |
| R8-no-confidence | 0.500 | 0.32 | 0.000 | 0.252 |

## TrainedS1 typed accuracy by family (test, label_only)

| family | acc | mean conf | n |
|---|---|---|---|
| factoid | 0.00 | 0.29 | 2 |
| intent | 1.00 | 1.00 | 2 |
| math | 1.00 | 0.26 | 2 |
| multihop | 1.00 | 0.42 | 2 |
| nli | 0.00 | 0.42 | 2 |
| sentiment | 1.00 | 0.62 | 2 |

## Fast-sufficiency rho_eps (test, eps=0.05)

| family | hops | rho_eps |
|---|---|---|
| factoid | 1 | 1.00 |
| intent | 1 | 0.83 |
| math | 1 | 1.00 |
| math | 3 | 1.00 |
| multihop | 2 | 0.83 |
| nli | 1 | 0.67 |
| sentiment | 1 | 0.67 |

ECE(TrainedS1): 0.165

## Caveats
- S2 outcomes are **live API measurements**.
- TrainedS1 is an NB stand-in for a fine-tuned encoder — real accuracy on held-out items, real calibration.
- S1 = trained NB stand-in (Jev key pending).
- U = Q - 0.5*C/C_ref - 0.2*L/L_ref - 0.5*Risk; Risk=1 on decisions that completed
  only via a forced retry after a feasibility violation (F1->retry).
- Difficulty model fitted on the held-out calibration slice (never S1's train rows).
