# v4 analysis summary (figures from existing logs; no model calls)

Held-out items: 243. System-1 selection re-run deterministically (dev only).

Classification of each figure: measured = computed from recorded held-out outcomes; exploratory = computed on the held-out set without a separate validation set (threshold sweep); illustrative = none (no synthetic figures in v4).

## Ablation

| variant | routed accuracy | S2 share | feasibility violations |
|---|---|---|---|
| Full HARP (conf + difficulty + admissibility, per-family) | 0.852 | 0.885 | 0 (typed gate active) |
| Without difficulty gate | 0.848 | 0.881 | 0 (typed gate active) |
| Global threshold instead of per-family (R5) | 0.860 | 0.930 | 0.129 (no contract check) |
| Legacy HARP rule (fixed d and conf thresholds) | 0.840 | 0.807 | 0 (typed gate active) |
| Without confidence gate (difficulty only + admissibility) | 0.490 | 0.193 | 0 (typed gate active) |
| Without admissibility gate (label-only accuracy unchanged) | 0.852 | 0.885 | 0.077 (56 rows) |

Runtime: 116 s.
