# System-1 baselines, dev only (grouped 5-fold CV; held-out not used)

Same folds as `s1_v3.select_family`. Macro-F1 is over the observed classes. Latency is the median per-item predict time per fold (local, this sandbox).

## intent (dev rows 1705, groups 1624)

| model | OOF accuracy | OOF macro-F1 | predict ms/item |
|---|---:|---:|---:|
| majority (most frequent class) | 0.042 | 0.005 | 0.0079 |
| NB word-counts | 0.777 | 0.532 | 0.0089 |
| NB word+char counts (as in S1 selection) | 0.856 | 0.639 | 0.0543 |
| LR tfidf word (C=3, balanced) | 0.864 | 0.692 | 0.0172 |
| LinearSVC tfidf word (C=1, balanced) | 0.887 | 0.727 | 0.0156 |
| LR tfidf char (C=3, balanced) | 0.898 | 0.748 | 0.0909 |
| LinearSVC tfidf char (C=1, balanced) | 0.906 | 0.756 | 0.0645 |
| LR tfidf word+char (C=3, balanced) | 0.906 | 0.745 | 0.1108 |
| LinearSVC tfidf word+char (C=1, balanced) | 0.912 | 0.779 | 0.0802 |

## sentiment (dev rows 336, groups 218)

| model | OOF accuracy | OOF macro-F1 | predict ms/item |
|---|---:|---:|---:|
| majority (most frequent class) | 0.527 | 0.345 | 0.0113 |
| NB word-counts | 0.679 | 0.675 | 0.0154 |
| NB word+char counts (as in S1 selection) | 0.664 | 0.659 | 0.0682 |
| LR tfidf word (C=3, balanced) | 0.667 | 0.658 | 0.0385 |
| LinearSVC tfidf word (C=1, balanced) | 0.652 | 0.641 | 0.0244 |
| LR tfidf char (C=3, balanced) | 0.643 | 0.637 | 0.0856 |
| LinearSVC tfidf char (C=1, balanced) | 0.652 | 0.645 | 0.0844 |
| LR tfidf word+char (C=3, balanced) | 0.631 | 0.625 | 0.1022 |
| LinearSVC tfidf word+char (C=1, balanced) | 0.646 | 0.639 | 0.1098 |

## nli (dev rows 587, groups 172)

| model | OOF accuracy | OOF macro-F1 | predict ms/item |
|---|---:|---:|---:|
| majority (most frequent class) | 0.325 | 0.318 | 0.0160 |
| NB word-counts | 0.441 | 0.439 | 0.0193 |
| NB word+char counts (as in S1 selection) | 0.429 | 0.428 | 0.1279 |
| LR tfidf word (C=3, balanced) | 0.467 | 0.466 | 0.0340 |
| LinearSVC tfidf word (C=1, balanced) | 0.469 | 0.468 | 0.0300 |
| LR tfidf char (C=3, balanced) | 0.467 | 0.465 | 0.1595 |
| LinearSVC tfidf char (C=1, balanced) | 0.460 | 0.459 | 0.1557 |
| LR tfidf word+char (C=3, balanced) | 0.475 | 0.475 | 0.3972 |
| LinearSVC tfidf word+char (C=1, balanced) | 0.458 | 0.458 | 0.1957 |

## multihop (dev rows 187, groups 187)

| model | OOF accuracy | OOF macro-F1 | predict ms/item |
|---|---:|---:|---:|
| majority (most frequent class) | 0.412 | 0.406 | 0.0315 |
| NB word-counts | 0.497 | 0.497 | 0.0400 |
| NB word+char counts (as in S1 selection) | 0.535 | 0.535 | 0.2332 |
| LR tfidf word (C=3, balanced) | 0.545 | 0.544 | 0.0619 |
| LinearSVC tfidf word (C=1, balanced) | 0.545 | 0.544 | 0.0601 |
| LR tfidf char (C=3, balanced) | 0.551 | 0.550 | 0.2884 |
| LinearSVC tfidf char (C=1, balanced) | 0.551 | 0.551 | 0.2908 |
| LR tfidf word+char (C=3, balanced) | 0.561 | 0.561 | 0.5764 |
| LinearSVC tfidf word+char (C=1, balanced) | 0.551 | 0.551 | 0.3359 |

Calibration (ECE, Brier per family and provenance) for the selected models is in `logs/route_v3.json` (`_calibration`) and `logs/v4_csv/`; this script does not re-measure calibration.
