# System-1 model selection (dev only, grouped 5-fold CV)

Selection criterion: out-of-fold macro-F1 (accuracy tie-break). Held-out test not used.

## intent (dev rows 1705; selected: **SVC-tfidf-C1-bal**)

| candidate | OOF accuracy | OOF macro-F1 |
|---|---|---|
| NB-count | 0.856 | 0.639 |
| LR-tfidf-C3 | 0.895 | 0.697 |
| LR-tfidf-C30 | 0.903 | 0.719 |
| LR-tfidf-C3-bal | 0.906 | 0.745 |
| SVC-tfidf-C0.3 | 0.901 | 0.728 |
| SVC-tfidf-C1-bal | 0.912 | 0.779 |

## sentiment (dev rows 336; selected: **NB-count**)

| candidate | OOF accuracy | OOF macro-F1 |
|---|---|---|
| NB-count | 0.664 | 0.659 |
| LR-tfidf-C3 | 0.646 | 0.634 |
| LR-tfidf-C30 | 0.646 | 0.639 |
| LR-tfidf-C3-bal | 0.631 | 0.625 |
| SVC-tfidf-C0.3 | 0.643 | 0.634 |
| SVC-tfidf-C1-bal | 0.646 | 0.639 |

## nli (dev rows 587; selected: **LR-tfidf-C3-bal**)

| candidate | OOF accuracy | OOF macro-F1 |
|---|---|---|
| NB-count | 0.429 | 0.428 |
| LR-tfidf-C3 | 0.469 | 0.468 |
| LR-tfidf-C30 | 0.451 | 0.451 |
| LR-tfidf-C3-bal | 0.475 | 0.475 |
| SVC-tfidf-C0.3 | 0.474 | 0.472 |
| SVC-tfidf-C1-bal | 0.458 | 0.458 |

## multihop (dev rows 187; selected: **LR-tfidf-C3-bal**)

| candidate | OOF accuracy | OOF macro-F1 |
|---|---|---|
| NB-count | 0.535 | 0.535 |
| LR-tfidf-C3 | 0.540 | 0.540 |
| LR-tfidf-C30 | 0.529 | 0.529 |
| LR-tfidf-C3-bal | 0.561 | 0.561 |
| SVC-tfidf-C0.3 | 0.540 | 0.540 |
| SVC-tfidf-C1-bal | 0.551 | 0.551 |

## factoid (dev rows 160; selected: **LR-tfidf-C30**)

| candidate | OOF accuracy | OOF macro-F1 |
|---|---|---|
| NB-count | 0.037 | 0.038 |
| LR-tfidf-C3 | 0.044 | 0.045 |
| LR-tfidf-C30 | 0.056 | 0.058 |
| LR-tfidf-C3-bal | 0.044 | 0.045 |
| SVC-tfidf-C0.3 | 0.044 | 0.045 |
| SVC-tfidf-C1-bal | 0.037 | 0.039 |

## math (dev rows 144; selected: **LR-tfidf-C3**)

| candidate | OOF accuracy | OOF macro-F1 |
|---|---|---|
| NB-count | 0.319 | 0.318 |
| LR-tfidf-C3 | 0.354 | 0.356 |
| LR-tfidf-C30 | 0.347 | 0.349 |
| LR-tfidf-C3-bal | 0.354 | 0.356 |
| SVC-tfidf-C0.3 | 0.354 | 0.356 |
| SVC-tfidf-C1-bal | 0.347 | 0.349 |

