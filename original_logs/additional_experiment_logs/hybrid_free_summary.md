# Hybrid composition, free tier (cheap profile), test split

Hybrid items attempted: 51; explanations returned: 49; failed: 2.
S1 label accuracy on these items (decision part): 0.863 (n=51).
Explanation latency p50 6197 ms
Explanation cost total $0.00417.
Explanation quality is not scored in this run (no rubric).

## Figure 10 numbers (real, 51 hybrid items)

Items: 51; explanations returned: 49 (0.961); S2-only label answers available from pilot: 47.

| system | label accuracy | cost per item (USD) | latency per item (ms, median) |
|---|---|---|---|
| S1-only (stand-in) | 0.863 | 0 (local) | 0.868 |
| S2-only (cheap LLM, label) | 0.830 | 0.000023 | 4985 |
| Hybrid (S1 label + S2 explanation) | 0.863 | 0.000085 | 6198 |

Hybrid latency = S1 local time + S2 explanation latency; hybrid cost = explanation cost (S1 cost is 0). Explanation quality is not scored (no rubric), so the hybrid row shows the label of S1 and the availability of an explanation, not explanation quality.
