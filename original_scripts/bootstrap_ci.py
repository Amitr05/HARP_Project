"""Paired bootstrap over the 243 test items (5,000 resamples), no model calls.

Reports accuracy differences and cost ratios of each policy against always-S2 (cheap LLM).
Numbers quoted in the paper (Section 7.6) come from this script.
"""
import math
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import real_figures as RF  # noqa: E402


def route(r, name):
    if name == "R0":
        return "S2"
    if name == "HARP":
        return "S1" if r["d"] <= RF.TAU_D else "S2"
    if name == "R5":
        return "S1" if r["s1_conf"] >= RF.TAU_C else "S2"
    raise ValueError(name)


def outcome(r, rt):
    return r["s1_correct"] if rt == "S1" else r["s2_correct"]


def cost(r, rt):
    return r["s1_cost"] if rt == "S1" else r["s2_cost"]


def main():
    rows, _ = RF.main()
    n = len(rows)
    rng = random.Random(0)
    print("\nPaired bootstrap vs always-S2 (5,000 resamples, seed 0)")
    for name in ["R5", "HARP"]:
        obs = (sum(outcome(r, route(r, name)) for r in rows)
               - sum(outcome(r, route(r, "R0")) for r in rows)) / n
        diffs, ratios = [], []
        for _ in range(5000):
            idx = [rng.randrange(n) for _ in range(n)]
            a = sum(outcome(rows[i], route(rows[i], name)) for i in idx) / n
            b = sum(outcome(rows[i], route(rows[i], "R0")) for i in idx) / n
            ca = sum(cost(rows[i], route(rows[i], name)) for i in idx)
            cb = sum(cost(rows[i], route(rows[i], "R0")) for i in idx)
            diffs.append(a - b)
            ratios.append(ca / cb)
        diffs.sort()
        ratios.sort()
        print(f"{name}: accuracy diff {obs:+.3f}, 95% CI [{diffs[125]:+.3f}, {diffs[4874]:+.3f}]; "
              f"cost ratio median {ratios[2500]:.2f}, 95% CI [{ratios[125]:.2f}, {ratios[4874]:.2f}]")
    p = sum(outcome(r, "S2") for r in rows) / n
    print(f"Always-S2 accuracy {p:.3f}; normal-approx half-width {1.96 * math.sqrt(p * (1 - p) / n):.3f}")


if __name__ == "__main__":
    main()
