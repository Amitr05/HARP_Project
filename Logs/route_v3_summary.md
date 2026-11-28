# Routing on the held-out 243 items (v3, nested CV, real cheap-LLM S2 answers)

S1 (dev-trained, frozen) standalone accuracy: 0.444; S2 standalone accuracy: 0.844 (S2 errors count as wrong).
S1 selection: {'intent': 'SVC-tfidf-C1-bal', 'sentiment': 'LR-tfidf-C3', 'nli': 'LR-tfidf-C3-bal', 'multihop': 'LR-tfidf-C3-bal', 'factoid': 'LR-tfidf-C30', 'math': 'LR-tfidf-C3'}

Calibration (held-out, calibrated conf): ECE(10 bins) 0.0373, Brier 0.1899.

| policy | accuracy [95% CI] | S2 share | cost /1k (USD) | p50/p95 latency ms | missed escalation | unnecessary escalation |
|---|---|---|---|---|---|---|
| R0 always-S2 | 0.844 [0.798, 0.889] | 1.000 | 0.0215 | 4933/14695 | 0.000 | 0.444 |
| R1 always-S1 | 0.444 [0.383, 0.502] | 0.000 | 0.0000 | 1/3 | 0.556 | 0.000 |
| ORC oracle (not a policy) | 0.938 [0.909, 0.967] | 0.556 | 0.0115 | 1812/10664 | 0.000 | 0.000 |
| R5 global conf threshold (nested) | 0.852 [0.807, 0.897] | 0.914 | 0.0192 | 4811/13202 | 0.017 | 0.374 |
| H3 HARP-v3 per-family conf (nested) | 0.848 [0.802, 0.893] | 0.868 | 0.0178 | 4762/12058 | 0.029 | 0.342 |
| H3d HARP-v3 + difficulty gate (nested) | 0.852 [0.807, 0.897] | 0.872 | 0.0179 | 4762/12058 | 0.025 | 0.342 |
| H1 legacy HARP (d<=0.45 & conf>=0.65) | 0.840 [0.790, 0.885] | 0.815 | 0.0179 | 4606/11156 | 0.041 | 0.300 |

Per-family accuracy by policy:

- R0 always-S2: {'intent': 0.774, 'sentiment': 0.812, 'nli': 0.878, 'multihop': 0.889, 'factoid': 0.875, 'math': 0.778}
- R1 always-S1: {'intent': 0.677, 'sentiment': 0.625, 'nli': 0.463, 'multihop': 0.508, 'factoid': 0.025, 'math': 0.417}
- ORC oracle (not a policy): {'intent': 1.0, 'sentiment': 0.938, 'nli': 0.927, 'multihop': 0.952, 'factoid': 0.875, 'math': 0.944}
- R5 global conf threshold (nested): {'intent': 0.903, 'sentiment': 0.75, 'nli': 0.878, 'multihop': 0.889, 'factoid': 0.875, 'math': 0.778}
- H3 HARP-v3 per-family conf (nested): {'intent': 0.903, 'sentiment': 0.75, 'nli': 0.878, 'multihop': 0.873, 'factoid': 0.875, 'math': 0.778}
- H3d HARP-v3 + difficulty gate (nested): {'intent': 0.903, 'sentiment': 0.75, 'nli': 0.878, 'multihop': 0.889, 'factoid': 0.875, 'math': 0.778}
- H1 legacy HARP (d<=0.45 & conf>=0.65): {'intent': 0.903, 'sentiment': 0.656, 'nli': 0.878, 'multihop': 0.889, 'factoid': 0.875, 'math': 0.778}
