# Real evaluation on the test split (no new model calls)

Items: 243 test. S1 = TrainedS1/TrainedMCQ stand-in (NOT Jev). S2 = Gemini cheap profile, label_only, from the live pilot (231 successful calls).
Failed S2 calls count as wrong with zero cost. Hybrid is not measured.
S1 cost = Jev vendor list price x estimated tokens (not measured). S1 latency = measured local compute time of the stand-in.

| router | accuracy | cost / 1k (USD) | S1 share | S2 failures | latency p50 / p95 (ms) |
|---|---|---|---|---|---|
| R0 always-S2 | 0.844 | 0.0215 | 0.000 | 12 | 4999 / 14700 |
| R1 always-S1 | 0.457 | 0.0020 | 1.000 | 0 | 1 / 5 |
| HARP (d-hat gate) | 0.494 | 0.0049 | 0.807 | 3 | 1 / 5560 |
| R5 confidence-only | 0.831 | 0.0151 | 0.288 | 8 | 4402 / 9760 |

Stand-in reliability: ECE 0.094; bins (conf, acc, n): (0.11, 0.50, 2); (0.23, 0.50, 4); (0.29, 0.24, 85); (0.45, 0.38, 45); (0.56, 0.41, 32); (0.68, 0.50, 16); (0.82, 0.62, 13); (0.98, 0.91, 46)

