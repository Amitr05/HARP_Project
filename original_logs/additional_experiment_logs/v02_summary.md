# S1S2-Bench v0.2 — run summary

Items: 1135 unique (892 train / 243 test) x 3 paired contracts. S1 = **trained** NB typed stand-in (multiclass + MCQ matcher, train split). S2 = mock published-anchored profiles.  Headline numbers are computed on the **test split**.

## Mechanisms (test split)

| mechanism | quality | $/1k | p50 ms | p95 ms |
|---|---|---|---|---|
| TrainedS1 | 0.152 | 0.13 | 0 | 250 |
| MockLLM-cheap | 0.737 | 30.40 | 4000 | 4000 |
| MockLLM-frontier | 0.835 | 83.60 | 11000 | 11000 |
| Hybrid-H3 | 0.130 | 28.00 | 0 | 11250 |

## Routers (test split, retry tax charged)

| router | quality | true $/1k | FVR | retry tax $/1k | regret | routing acc |
|---|---|---|---|---|---|---|
| HARP | 0.678 | 75.81 | 0.000 | 0.00 | 0.623 | 0.184 |
| R0-always-S2 | 0.835 | 83.60 | 0.000 | 0.00 | 0.530 | 0.193 |
| R1-always-S1 | 0.717 | 55.87 | 0.667 | 55.74 | 0.750 | 0.309 |
| R3-difficulty-only | 0.720 | 61.23 | 0.538 | 44.95 | 0.728 | 0.281 |
| R4-HARP-learned | 0.684 | 76.35 | 0.000 | 0.00 | 0.622 | 0.184 |
| R5-conf-only | 0.678 | 75.84 | 0.000 | 0.00 | 0.624 | 0.184 |
| R6-javas-router | 0.678 | 75.81 | 0.000 | 0.00 | 0.623 | 0.184 |
| R7-contract-only | 0.570 | 56.00 | 0.000 | 0.00 | 0.566 | 0.225 |
| R8-no-confidence | 0.573 | 61.36 | 0.000 | 0.00 | 0.608 | 0.198 |

## Routers — label_only rows only (the typed-decision economics)

| router | quality | true $/1k | FVR | regret |
|---|---|---|---|---|
| HARP | 0.782 | 59.84 | 0.000 | 0.519 |
| R0-always-S2 | 0.811 | 83.60 | 0.000 | 0.686 |
| R1-always-S1 | 0.457 | 0.40 | 0.000 | 0.347 |
| R3-difficulty-only | 0.465 | 16.49 | 0.000 | 0.473 |
| R4-HARP-learned | 0.798 | 61.45 | 0.000 | 0.515 |
| R5-conf-only | 0.782 | 59.92 | 0.000 | 0.520 |
| R6-javas-router | 0.782 | 59.84 | 0.000 | 0.519 |
| R7-contract-only | 0.457 | 0.40 | 0.000 | 0.347 |
| R8-no-confidence | 0.465 | 16.49 | 0.000 | 0.473 |

## TrainedS1 typed accuracy by family (test, label_only)

| family | acc | mean conf | n |
|---|---|---|---|
| factoid | 0.17 | 0.30 | 40 |
| intent | 0.74 | 0.75 | 31 |
| math | 0.19 | 0.26 | 36 |
| multihop | 0.57 | 0.60 | 63 |
| nli | 0.17 | 0.51 | 41 |
| sentiment | 0.97 | 0.84 | 32 |

## Fast-sufficiency rho_eps (test, eps=0.05)

| family | hops | rho_eps |
|---|---|---|
| factoid | 1 | 0.28 |
| intent | 1 | 0.26 |
| math | 1 | 0.16 |
| math | 2 | 0.21 |
| math | 3 | 0.30 |
| multihop | 2 | 0.44 |
| nli | 1 | 0.11 |
| sentiment | 1 | 0.34 |

ECE(TrainedS1): 0.094

## Caveats
- S2 accuracies are **published-anchored mock values**, not API measurements (key pending).
- TrainedS1 is an NB stand-in for a fine-tuned encoder — real accuracy on held-out items, real calibration.
- S1 = trained NB stand-in (Jev not enabled; run with --jev to use Jev).
- U = Q - 0.5*C/C_ref - 0.2*L/L_ref - 0.5*Risk; Risk=1 on decisions that completed
  only via a forced retry after a feasibility violation (F1->retry).
- Difficulty model fitted on the held-out calibration slice (never S1's train rows).
