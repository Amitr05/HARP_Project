# Dev-only paired check: sentiment NB-count (selected) vs NB word-counts (baseline)

Measured, dev only (336 rows, grouped 5-fold OOF, identical folds to the selection). No test data read. Selection unchanged. Exploratory post-hoc comparison.

| model | OOF accuracy | OOF macro-F1 |
|---|---:|---:|
| NB-count (selected; in selection grid) | 0.6637 | 0.6586 |
| NB word-counts (baseline; outside grid) | 0.6786 | 0.6748 |

Difference (word-counts minus selected): accuracy +0.0149 (95% paired bootstrap -0.0298 to +0.0565); macro-F1 +0.0162 (95% -0.0282 to +0.0598).
Word-counts is ahead on macro-F1 in 76.9% of 10000 resamples.
Discordant rows: word-counts only correct 30, selected only correct 25; exact McNemar p = 0.5901.
