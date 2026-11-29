# Routing on the held-out 243 items (v3, nested CV, real cheap-LLM S2 answers)

S1 (dev-trained, frozen) standalone accuracy: 0.453; S2 standalone accuracy: 0.844 (S2 errors count as wrong).
S1 selection: {'intent': 'SVC-tfidf-C1-bal', 'sentiment': 'NB-count', 'nli': 'LR-tfidf-C3-bal', 'multihop': 'LR-tfidf-C3-bal', 'factoid': 'LR-tfidf-C30', 'math': 'LR-tfidf-C3'}

Calibration (held-out, calibrated conf): ECE(10 bins) 0.0484, Brier 0.1907.

| policy | accuracy [95% CI] | S2 share | cost /1k (USD) | p50/p95 latency ms | missed escalation | unnecessary escalation |
|---|---|---|---|---|---|---|
| R0 always-S2 | 0.844 [0.798, 0.889] | 1.000 | 0.0215 | 4933/14695 | 0.000 | 0.453 |
| R1 always-S1 | 0.453 [0.391, 0.514] | 0.000 | 0.0000 | 0/1 | 0.547 | 0.000 |
| ORC oracle (not a policy) | 0.942 [0.914, 0.971] | 0.547 | 0.0114 | 1443/10664 | 0.000 | 0.000 |
| R5 global conf threshold (nested) | 0.860 [0.815, 0.901] | 0.930 | 0.0193 | 4901/14279 | 0.004 | 0.387 |
| H3 HARP-v3 per-family conf (nested) | 0.848 [0.802, 0.893] | 0.881 | 0.0180 | 4789/13202 | 0.025 | 0.358 |
| H3d HARP-v3 + difficulty gate (nested) | 0.852 [0.807, 0.897] | 0.885 | 0.0181 | 4789/13202 | 0.021 | 0.358 |
| H1 legacy HARP (d<=0.45 & conf>=0.65) | 0.840 [0.790, 0.889] | 0.807 | 0.0175 | 4606/11156 | 0.045 | 0.304 |

Per-family accuracy by policy:

- R0 always-S2: {'intent': 0.774, 'sentiment': 0.812, 'nli': 0.878, 'multihop': 0.889, 'factoid': 0.875, 'math': 0.778}
- R1 always-S1: {'intent': 0.677, 'sentiment': 0.688, 'nli': 0.463, 'multihop': 0.508, 'factoid': 0.025, 'math': 0.417}
- ORC oracle (not a policy): {'intent': 1.0, 'sentiment': 0.969, 'nli': 0.927, 'multihop': 0.952, 'factoid': 0.875, 'math': 0.944}
- R5 global conf threshold (nested): {'intent': 0.903, 'sentiment': 0.812, 'nli': 0.878, 'multihop': 0.889, 'factoid': 0.875, 'math': 0.778}
- H3 HARP-v3 per-family conf (nested): {'intent': 0.903, 'sentiment': 0.812, 'nli': 0.829, 'multihop': 0.873, 'factoid': 0.875, 'math': 0.778}
- H3d HARP-v3 + difficulty gate (nested): {'intent': 0.903, 'sentiment': 0.812, 'nli': 0.829, 'multihop': 0.889, 'factoid': 0.875, 'math': 0.778}
- H1 legacy HARP (d<=0.45 & conf>=0.65): {'intent': 0.871, 'sentiment': 0.688, 'nli': 0.878, 'multihop': 0.889, 'factoid': 0.875, 'math': 0.778}
