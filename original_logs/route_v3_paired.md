# Paired differences vs always-S2 (R0), held-out 243 items, 5,000 bootstrap resamples

| policy | accuracy difference (points) | 95% CI | items better / worse than R0 |
|---|---|---|---|
| R1 always-S1 | -39.1 | [-47.3, -30.9] | 24 / 119 |
| R5 global conf threshold (nested) | +1.6 | [-0.4, +3.7] | 5 / 1 |
| H3 HARP-v3 per-family conf (nested) | +0.4 | [-2.5, +3.3] | 7 / 6 |
| H3d HARP-v3 + difficulty gate (nested) | +0.8 | [-2.1, +3.7] | 7 / 5 |
| H1 legacy HARP (d<=0.45 & conf>=0.65) | -0.4 | [-4.1, +3.3] | 9 / 10 |
