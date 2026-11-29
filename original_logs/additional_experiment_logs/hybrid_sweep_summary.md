# Hybrid v3 threshold sweep (EXPLORATORY: same test set as v2/v3)

Columns: HYBRID routes; correct hybrid routes (label HYBRID); wrong hybrid routes (label not HYBRID); hybrid routes where S1's label is wrong (accepted errors); routing accuracy.


## dataset (n=243)

| tau_c | HYBRID routes | correct | wrong route | accepted S1 errors | routing acc |
|---|---|---|---|---|---|
| 0.65 | 51 | 51 | 0 | 7 of 51 | 0.782 |
| 0.50 | 68 | 68 | 0 | 19 of 68 | 0.852 |
| 0.40 | 87 | 87 | 0 | 34 of 87 | 0.930 |
| 0.30 | 96 | 96 | 0 | 38 of 96 | 0.967 |
| 0.20 | 102 | 102 | 0 | 42 of 102 | 0.992 |

## handwritten (n=30)

| tau_c | HYBRID routes | correct | wrong route | accepted S1 errors | routing acc |
|---|---|---|---|---|---|
| 0.65 | 4 | 4 | 0 | 2 of 4 | 0.467 |
| 0.50 | 6 | 6 | 0 | 3 of 6 | 0.533 |
| 0.40 | 8 | 8 | 0 | 5 of 8 | 0.600 |
| 0.30 | 10 | 10 | 0 | 5 of 10 | 0.667 |
| 0.20 | 11 | 11 | 0 | 6 of 11 | 0.700 |
