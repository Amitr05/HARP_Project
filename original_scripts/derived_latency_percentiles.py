"""Derived latency and CI percentile check (added in the discrepancy-resolution pass). Read-only.

Recomputes, for every policy and for the per-item System-1 timing, the p50 and p95 under two
percentile conventions and records both:

  nearest-rank (lower)  : sorted[int(q * (n - 1))]          -- the convention in route_v3.py
  linear (NumPy default): np.percentile(x, 100 q)           -- Hyndman & Fan type 7

It also re-derives the routed-accuracy bootstrap intervals with the route_v3.bootstrap code (seed 0,
2000 resamples) and with np.percentile on the same resamples, and checks that the nearest-rank values
reproduce the stored logs/route_v3.json values exactly.

Reads only: logs/route_v3_rows.jsonl, logs/route_v3.json, logs/v4_csv/heldout_item_table.csv,
logs/archive_pre_audit_v5/{route_v3_rows.jsonl, route_v3.json}. Writes NEW files only:
  logs/derived_latency_percentiles.json
  logs/derived_latency_percentiles.md
Run: python3 derived_latency_percentiles.py
"""
import csv
import json
import random

import numpy as np

H3D = "H3d HARP-v3 + difficulty gate (nested)"
POLICIES = ["R0 always-S2", "R1 always-S1", "R5 global conf threshold (nested)",
            "H1 legacy HARP (d<=0.45 & conf>=0.65)", "H3 HARP-v3 per-family conf (nested)", H3D,
            "ORC oracle (not a policy)"]


def nearest(v, q):
    s = sorted(v)
    return s[int(q * (len(s) - 1))]


def linear(v, q):
    return float(np.percentile(np.asarray(v, dtype=float), 100 * q))


def boot_stats(correct, n_boot=2000, seed=0):
    # identical to route_v3.bootstrap (same RNG call sequence), returning the sorted resample means
    rng = random.Random(seed)
    n = len(correct)
    stats = []
    for _ in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        stats.append(sum(correct[i] for i in idx) / n)
    stats.sort()
    return stats


def load_rows(path):
    pol = {}
    for line in open(path):
        e = json.loads(line)
        pol.setdefault(e["policy"], []).append(e)
    return pol


def latency_block(pol, label):
    out = {}
    for p in POLICIES:
        ev = pol[p]
        lat = [e["latency"] for e in ev]
        out[p] = {"n": len(ev),
                  "p50_nearest_rank": round(nearest(lat, 0.5), 1),
                  "p95_nearest_rank": round(nearest(lat, 0.95), 1),
                  "p50_linear": round(linear(lat, 0.5), 1),
                  "p95_linear": round(linear(lat, 0.95), 1)}
    return out


def paired_block(cur):
    """paired_diff.py settings (5000 resamples, random.Random(0)); nearest-rank vs linear endpoints."""
    by = {}
    for p, ev in cur.items():
        by[p] = {e["id"]: (1 if e["correct"] else 0) for e in ev}
    ids = sorted(by["R0 always-S2"])
    base = by["R0 always-S2"]
    res = {}
    for pol in by:
        if pol == "R0 always-S2" or pol.startswith("ORC"):
            continue
        d = [by[pol][i] - base[i] for i in ids]
        n = len(d)
        rng = random.Random(0)
        stats = []
        for _ in range(5000):
            s = sum(d[rng.randrange(n)] for _ in range(n))
            stats.append(100 * s / n)
        stats.sort()
        mean = 100 * sum(d) / n
        lo_nr, hi_nr = stats[int(0.025 * 5000)], stats[int(0.975 * 5000)]
        arr = np.asarray(stats)
        lo_l, hi_l = float(np.percentile(arr, 2.5)), float(np.percentile(arr, 97.5))
        res[pol] = {"mean_pp": round(mean, 2), "nearest_rank_ci": [round(lo_nr, 2), round(hi_nr, 2)],
                    "linear_ci": [round(lo_l, 2), round(hi_l, 2)]}
    return res


def main():
    cur = load_rows("logs/route_v3_rows.jsonl")
    arc = load_rows("logs/archive_pre_audit_v5/route_v3_rows.jsonl")
    cur_json = json.load(open("logs/route_v3.json"))
    arc_json = json.load(open("logs/archive_pre_audit_v5/route_v3.json"))

    lat_cur = latency_block(cur, "current")
    lat_arc = latency_block(arc, "archived")

    # check: nearest-rank reproduces the stored route_v3.json values
    checks = {}
    for tag, lat, js in [("current", lat_cur, cur_json), ("archived", lat_arc, arc_json)]:
        mism = []
        for p in POLICIES:
            if p not in js:
                continue
            if abs(lat[p]["p50_nearest_rank"] - js[p]["latency_p50_ms"]) > 1e-6 or \
               abs(lat[p]["p95_nearest_rank"] - js[p]["latency_p95_ms"]) > 1e-6:
                mism.append(p)
        checks[tag] = {"policies_compared": len([p for p in POLICIES if p in js]),
                       "nearest_rank_mismatches_vs_json": mism}

    # accuracy bootstrap intervals (route_v3 code path) under both percentile conventions
    ci = {}
    for p in POLICIES:
        corr = [1 if e["correct"] else 0 for e in cur[p]]
        st = boot_stats(corr)
        n_b = len(st)
        nr = [round(st[int(0.025 * n_b)], 4), round(st[int(0.975 * n_b)], 4)]
        lin = [round(float(np.percentile(st, 2.5)), 4), round(float(np.percentile(st, 97.5)), 4)]
        stored = cur_json[p].get("accuracy_ci95")
        ci[p] = {"stored_accuracy_ci95": stored, "recomputed_nearest_rank": nr,
                 "recomputed_linear": lin}
    ci_mism = [p for p in POLICIES if ci[p]["stored_accuracy_ci95"] != ci[p]["recomputed_nearest_rank"]]

    paired = paired_block(cur)
    paired_mism = [p for p in paired if [paired[p]["mean_pp"]] and
                   [paired[p]["nearest_rank_ci"][0], paired[p]["nearest_rank_ci"][1]] !=
                   [json.load(open("logs/route_v3_paired.json"))[p][1], json.load(open("logs/route_v3_paired.json"))[p][2]]]

    # per-item System-1 timing from the stored held-out table (analysis_v4 time_s1)
    s1 = [float(r["s1_latency_item_ms"]) for r in csv.DictReader(open("logs/v4_csv/heldout_item_table.csv"))]
    s1_block = {"n": len(s1), "p50_nearest_rank": round(nearest(s1, 0.5), 2),
                "p95_nearest_rank": round(nearest(s1, 0.95), 2),
                "p50_linear": round(linear(s1, 0.5), 2), "p95_linear": round(linear(s1, 0.95), 2),
                "mean": round(float(np.mean(s1)), 3)}

    out = {
        "status": "measured (recomputed from stored rows); derived values; originals not modified",
        "conventions": {"nearest_rank": "sorted[int(q*(n-1))] (route_v3.py)",
                        "linear": "np.percentile (type 7, NumPy default)"},
        "policy_latency_current_route_v3_rows": lat_cur,
        "policy_latency_archived_route_v3_rows": lat_arc,
        "nearest_rank_reproduces_route_v3_json": checks,
        "accuracy_ci95_by_policy": ci,
        "accuracy_ci95_mismatches_vs_stored": ci_mism,
        "paired_difference_vs_always_S2": paired,
        "paired_nearest_rank_mismatches_vs_route_v3_paired_json": paired_mism,
        "system1_per_item_timing_heldout_table": s1_block,
        "fig09_H3d_series_check": {
            "n": len(cur[H3D]),
            "p95_nearest_rank": lat_cur[H3D]["p95_nearest_rank"],
            "p95_linear": lat_cur[H3D]["p95_linear"]},
    }
    json.dump(out, open("logs/derived_latency_percentiles.json", "w"), indent=2)

    L = ["# Derived latency and CI percentiles (both conventions; originals unchanged)", "",
         "Measured from stored rows. Nearest-rank = `route_v3.py` convention; linear = NumPy default (type 7).", "",
         "| policy (n) | p50 nearest | p50 linear | p95 nearest | p95 linear | p95 archived nearest |",
         "|---|---:|---:|---:|---:|---:|"]
    for p in POLICIES:
        c = lat_cur[p]
        L.append(f"| {p} ({c['n']}) | {c['p50_nearest_rank']:.1f} | {c['p50_linear']:.1f} | "
                 f"{c['p95_nearest_rank']:.1f} | {c['p95_linear']:.1f} | {lat_arc[p]['p95_nearest_rank']:.1f} |")
    L += ["", f"System-1 per-item timing (heldout table, n={s1_block['n']}): p50 nearest {s1_block['p50_nearest_rank']}, "
          f"linear {s1_block['p50_linear']}; p95 nearest {s1_block['p95_nearest_rank']}, linear {s1_block['p95_linear']}; "
          f"mean {s1_block['mean']} ms.", "",
          f"Nearest-rank reproduces route_v3.json: current mismatches {checks['current']['nearest_rank_mismatches_vs_json']}; "
          f"archived mismatches {checks['archived']['nearest_rank_mismatches_vs_json']}.",
          f"Accuracy CI mismatches vs stored (nearest-rank recomputation): {ci_mism}.", ""]
    L += ["", "Paired differences vs always-S2 (pp; 5000 resamples, seed 0):", "",
          "| policy | mean | nearest-rank CI | linear CI |", "|---|---:|---|---|"]
    for p, v in paired.items():
        L.append(f"| {p} | {v['mean_pp']:+.2f} | [{v['nearest_rank_ci'][0]:+.2f}, {v['nearest_rank_ci'][1]:+.2f}] | "
                 f"[{v['linear_ci'][0]:+.2f}, {v['linear_ci'][1]:+.2f}] |")
    L += ["", f"Paired nearest-rank endpoints mismatches vs route_v3_paired.json: {paired_mism}.", ""]
    open("logs/derived_latency_percentiles.md", "w").write("\n".join(L) + "\n")
    print(json.dumps({k: out[k] for k in ["nearest_rank_reproduces_route_v3_json", "accuracy_ci95_mismatches_vs_stored",
                                          "system1_per_item_timing_heldout_table", "fig09_H3d_series_check"]}, indent=2))
    for p in POLICIES:
        print(p, lat_cur[p]["p95_nearest_rank"], lat_cur[p]["p95_linear"], "CI", ci[p]["recomputed_nearest_rank"], ci[p]["recomputed_linear"])


if __name__ == "__main__":
    main()
