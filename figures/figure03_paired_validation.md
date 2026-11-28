# Figure 3 Statistical Verification Report (Current Repository Run)

**Data Source:** [Logs/route_v3_rows.jsonl](file:///C:/Users/abhis/Desktop/Research%20Paper/HARP_Project/Logs/route_v3_rows.jsonl) ($N = 243$ paired held-out evaluation items)  
**Figure Script Verified:** [figures/figure03_routing.py](file:///C:/Users/abhis/Desktop/Research%20Paper/HARP_Project/figures/figure03_routing.py)  
**Reference Baseline:** `R0 always-S2` (`205 / 243` correct; accuracy = `0.8436`)

---

## Methodology

To test whether any adaptive routing policy (`R5`, `H1`, `H3`, `H3d`) differs statistically from `R0 always-S2` **without inferring significance from independent confidence interval overlap**:

1. **Exact Item Pairing:** Aligned binary correctness vectors $y_{i,\text{policy}}, y_{i,\text{R0}} \in \{0, 1\}$ strictly by `id` across all $N = 243$ held-out items.
2. **Paired Bootstrap Resampling ($B = 5{,}000$ iterations):** Drew identical item index samples $I_b \in \{0, \dots, 242\}^{243}$ for each policy and `R0` simultaneously, computing $\Delta^{(b)} = 100 \times (\bar{y}_{\text{policy}}^{(b)} - \bar{y}_{\text{R0}}^{(b)})$ in percentage points (pp). Evaluated using `random.Random(0)` (matching `route_v3.py`'s RNG family) and cross-checked with `numpy.random.default_rng(12345)`.
3. **Exact McNemar Test:** Computed the two-sided exact binomial test (`scipy.stats.binomtest`) on discordant item counts:
   - **Better than R0 ($n_{10}$):** `policy == True` and `R0 == False`
   - **Worse than R0 ($n_{01}$):** `policy == False` and `R0 == True`

---

## Paired Comparison Results vs. `R0 always-S2` ($N = 243$)

| Policy | Correct / 243 (Acc) | Paired Diff (pp) | 95% Paired Bootstrap CI (`seed=0`, 5,000 iters) | 95% Paired Bootstrap CI (`np seed=12345`, 5,000 iters) | Better / Worse vs. `R0` ($n_{10} / n_{01}$) | Concordant (Both OK / Both Wrong) | Exact McNemar $p$-value | CI Contains 0? |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`R5` global conf threshold** | `207 / 243` (`0.8519`) | **`+0.82` (`+0.8`)** | `[-1.65, +3.29]` (`[-1.6, +3.3]`) | `[-1.65, +3.29]` (`[-1.6, +3.3]`) | **`6 / 4`** (`10` discordant) | `201 / 32` | **`0.7539`** | **Yes** |
| **`H1` legacy HARP** | `204 / 243` (`0.8395`) | **`-0.41` (`-0.4`)** | `[-4.12, +3.29]` (`[-4.1, +3.3]`) | `[-4.12, +2.88]` (`[-4.1, +2.9]`) | **`9 / 10`** (`19` discordant) | `195 / 29` | **`1.0000`** | **Yes** |
| **`H3` HARP-v3 per-family** | `206 / 243` (`0.8477`) | **`+0.41` (`+0.4`)** | `[-2.88, +3.70]` (`[-2.9, +3.7]`) | `[-2.47, +3.70]` (`[-2.5, +3.7]`) | **`8 / 7`** (`15` discordant) | `198 / 30` | **`1.0000`** | **Yes** |
| **`H3d` HARP-v3 + difficulty** | `207 / 243` (`0.8519`) | **`+0.82` (`+0.8`)** | `[-2.06, +3.70]` (`[-2.1, +3.7]`) | `[-2.06, +3.70]` (`[-2.1, +3.7]`) | **`8 / 6`** (`14` discordant) | `199 / 30` | **`0.7905`** | **Yes** |

---

## Footer Verification & Conclusion

- **Existing Footer Statement in [figures/figure03_routing.py](file:///C:/Users/abhis/Desktop/Research%20Paper/HARP_Project/figures/figure03_routing.py#L358-L359):**
  > *"CURRENT REPOSITORY RUN from Logs/route_v3.json (not a reproduction of published Table 5 / Fig. 3). Adaptive policies show no statistically significant difference vs. R0."*
- **Verification Verdict:** **SUPPORTED — Footer Retained Unchanged.**
  - Every adaptive policy (`R5`, `H1`, `H3`, `H3d`) has a 95% paired bootstrap confidence interval that comfortably contains `0.0 pp` across both RNG implementations.
  - Exact McNemar two-sided $p$-values range from `0.7539` to `1.0000` (all $p \gg 0.05$).
  - Neither `figures/figure03_routing.py`, nor any experimental source files, datasets, or `Logs/` files required modification.
