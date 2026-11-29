"""Paired bootstrap of accuracy differences vs R0 (always-S2), held-out 243 items, from route_v3_rows.jsonl."""
import json, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
rows = [json.loads(l) for l in open(os.path.join(HERE, "logs", "route_v3_rows.jsonl"))]
by = {}
for r in rows:
    by.setdefault(r["policy"], {})[r["id"]] = 1 if r["correct"] else 0
ids = sorted(by["R0 always-S2"])
base = by["R0 always-S2"]
rng = random.Random(0)
out = ["# Paired differences vs always-S2 (R0), held-out 243 items, 5,000 bootstrap resamples", "",
       "| policy | accuracy difference (points) | 95% CI | items better / worse than R0 |", "|---|---|---|---|"]
res = {}
for pol in by:
    if pol == "R0 always-S2" or pol.startswith("ORC"):
        continue
    d = [by[pol][i] - base[i] for i in ids]
    n = len(d)
    stats = []
    rng.seed(0)
    for _ in range(5000):
        s = sum(d[rng.randrange(n)] for _ in range(n))
        stats.append(100 * s / n)
    stats.sort()
    mean = 100 * sum(d) / n
    lo, hi = stats[int(0.025 * 5000)], stats[int(0.975 * 5000)]
    better = sum(1 for x in d if x > 0); worse = sum(1 for x in d if x < 0)
    res[pol] = [round(mean, 2), round(lo, 2), round(hi, 2), better, worse]
    out.append(f"| {pol} | {mean:+.1f} | [{lo:+.1f}, {hi:+.1f}] | {better} / {worse} |")
open(os.path.join(HERE, "logs", "route_v3_paired.md"), "w").write("\n".join(out) + "\n")
json.dump(res, open(os.path.join(HERE, "logs", "route_v3_paired.json"), "w"), indent=1)
print("\n".join(out))
