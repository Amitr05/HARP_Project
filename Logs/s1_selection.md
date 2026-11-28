# System-1 model selection (dev only, grouped 5-fold CV)

Selection criterion: out-of-fold macro-F1 (accuracy tie-break). Held-out test not used.

## intent (dev rows 1705; selected: **SVC-tfidf-C1-bal**)

| candidate | OOF accuracy | OOF macro-F1 |
|---|---|---|
| NB-count | 0.863 | 0.650 |
| LR-tfidf-C3 | 0.887 | 0.673 |
| LR-tfidf-C30 | 0.897 | 0.714 |
| LR-tfidf-C3-bal | 0.901 | 0.749 |
| SVC-tfidf-C0.3 | 0.904 | 0.755 |
| SVC-tfidf-C1-bal | 0.906 | 0.782 |

## sentiment (dev rows 336; selected: **LR-tfidf-C3**)

| candidate | OOF accuracy | OOF macro-F1 |
|---|---|---|
| NB-count | 0.667 | 0.660 |
| LR-tfidf-C3 | 0.694 | 0.684 |
| LR-tfidf-C30 | 0.681 | 0.673 |
| LR-tfidf-C3-bal | 0.691 | 0.683 |
| SVC-tfidf-C0.3 | 0.688 | 0.679 |
| SVC-tfidf-C1-bal | 0.681 | 0.675 |

## nli (dev rows 587; selected: **LR-tfidf-C3-bal**)

| candidate | OOF accuracy | OOF macro-F1 |
|---|---|---|
| NB-count | 0.440 | 0.438 |
| LR-tfidf-C3 | 0.472 | 0.472 |
| LR-tfidf-C30 | 0.470 | 0.470 |
| LR-tfidf-C3-bal | 0.477 | 0.477 |
| SVC-tfidf-C0.3 | 0.475 | 0.475 |
| SVC-tfidf-C1-bal | 0.469 | 0.468 |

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

