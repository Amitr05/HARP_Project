# Derived latency and CI percentiles (both conventions; originals unchanged)

Measured from stored rows. Nearest-rank = `route_v3.py` convention; linear = NumPy default (type 7).

| policy (n) | p50 nearest | p50 linear | p95 nearest | p95 linear | p95 archived nearest |
|---|---:|---:|---:|---:|---:|
| R0 always-S2 (243) | 4933.3 | 4933.3 | 14695.2 | 14700.0 | 14695.2 |
| R1 always-S1 (243) | 0.4 | 0.4 | 1.3 | 1.3 | 1.2 |
| R5 global conf threshold (nested) (243) | 4900.7 | 4900.7 | 14279.0 | 14569.0 | 14279.0 |
| H1 legacy HARP (d<=0.45 & conf>=0.65) (243) | 4606.0 | 4606.0 | 11155.6 | 11573.3 | 11155.6 |
| H3 HARP-v3 per-family conf (nested) (243) | 4789.0 | 4789.0 | 13202.0 | 14171.3 | 13202.0 |
| H3d HARP-v3 + difficulty gate (nested) (243) | 4789.0 | 4789.0 | 13202.0 | 14171.3 | 13202.0 |
| ORC oracle (not a policy) (243) | 1442.8 | 1442.8 | 10663.6 | 11106.4 | 10663.6 |

System-1 per-item timing (heldout table, n=243): p50 nearest 1.52, linear 1.52; p95 nearest 2.74, linear 2.74; mean 1.651 ms.

Nearest-rank reproduces route_v3.json: current mismatches []; archived mismatches [].
Accuracy CI mismatches vs stored (nearest-rank recomputation): [].


Paired differences vs always-S2 (pp; 5000 resamples, seed 0):

| policy | mean | nearest-rank CI | linear CI |
|---|---:|---|---|
| R1 always-S1 | -39.09 | [-47.33, -30.86] | [-47.33, -30.86] |
| R5 global conf threshold (nested) | +1.65 | [-0.41, +3.70] | [-0.41, +3.70] |
| H3 HARP-v3 per-family conf (nested) | +0.41 | [-2.47, +3.29] | [-2.47, +3.29] |
| H3d HARP-v3 + difficulty gate (nested) | +0.82 | [-2.06, +3.70] | [-2.06, +3.70] |
| H1 legacy HARP (d<=0.45 & conf>=0.65) | -0.41 | [-4.12, +3.29] | [-4.12, +3.29] |

Paired nearest-rank endpoints mismatches vs route_v3_paired.json: [].

