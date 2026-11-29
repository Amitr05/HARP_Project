# Live pilot summary (Gemini cheap profile, label_only, test split)

Attempts logged: 243. Successful answers: 231. Errors: 12.
Error types: {'HTTPError': 12}.

- Accuracy on successful answers: 0.887 (n=231).
- Unparsed answers (no label found): 0.004.
- Latency p50 4999 ms, p95 14700 ms (successful calls only).
- Estimated cost: $0.0052 total for 231 calls.

## By family (successful answers)

| family | n | accuracy |
|---|---|---|
| factoid | 35 | 1.000 |
| intent | 28 | 0.857 |
| math | 36 | 0.778 |
| multihop | 60 | 0.933 |
| nli | 41 | 0.878 |
| sentiment | 31 | 0.839 |

Test split was used for threshold tuning earlier; treat as pilot evidence only.
