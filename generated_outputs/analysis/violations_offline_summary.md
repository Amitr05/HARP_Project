# Feasibility violations on the test split (no model calls)

Rows: 729 (243 items x 3 contracts). S2 cost per call (estimate, pilot mean): $0.000023.

| policy | violation rate | violations | rows to S1 | retry tax per 1k (USD, estimate) |
|---|---|---|---|---|
| R0 always-S2 | 0.000 | 0 | 0 | 0.00000 |
| R1 always-S1 | 0.667 | 486 | 729 | 0.01508 |
| R5 confidence-only (fixed 0.65) | 0.129 | 94 | 141 | 0.00292 |
| HARP | 0.000 | 0 | 196 | 0.00000 |
