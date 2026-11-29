"""v4 analysis: figures and CSVs generated from EXISTING logs and the frozen v3 pipeline. No model calls.

Inputs:  data/bench_v02_items_provenance.jsonl, logs/pilot_live_log.jsonl (real S2 answers, held-out 243),
         frozen System-1 (s1_v3.run_selection, dev-only), logs/route_v3_rows.jsonl (nested-CV routes).
Outputs: ../paper/figures/v4/*.png and *.pdf ; logs/v4_csv/*.csv ; logs/v4_analysis_summary.md

Measured vs exploratory is stated per figure in logs/v4_analysis_summary.md.
Run: python3 analysis_v4.py   (about 4 minutes; System-1 selection is re-run deterministically)
"""
import csv
import json
import os
import random
import re
import time
from collections import Counter, defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import clean_protocol as CP  # noqa: E402
import route_v3 as RV  # noqa: E402
import s1_v3 as S  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "..", "paper", "figures", "v4_resolved")
CSV = os.path.join(HERE, "logs", "v4_csv_resolved")
SUMMARY = os.path.join(HERE, "logs", "v4_analysis_summary_resolved.md")
FAMS = ["intent", "sentiment", "nli", "multihop", "factoid", "math"]
PH = {"R0": "R0 always-S2", "R1": "R1 always-S1", "R5": "R5 global conf threshold (nested)",
      "H1": "H1 legacy HARP (d<=0.45 & conf>=0.65)", "H3": "H3 HARP-v3 per-family conf (nested)",
      "H3d": "H3d HARP-v3 + difficulty gate (nested)", "ORC": "ORC oracle (not a policy)"}
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 300})
RNG_SEED = 0

# Discrepancy-resolution conventions (see DISCREPANCY_RESOLUTION_REPORT.md):
#   latency percentile:      sorted[int(q*(n-1))]           (route_v3.py)
#   bootstrap endpoint:      sorted[int(alpha*B)]            (route_v3.bootstrap, paired_diff.py)
def pct_latency(x, q):
    s = sorted(float(v) for v in x)
    return s[int(q * (len(s) - 1))]


def route_boot(correct, n_boot=2000, seed=0):
    """Same resampling as route_v3.bootstrap (random.Random(seed), file order). Returns sorted means."""
    rng = random.Random(seed)
    vals = [1 if c else 0 for c in correct]
    n = len(vals)
    stats = []
    for _ in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        stats.append(sum(vals[i] for i in idx) / n)
    stats.sort()
    return stats


def paired_boot_route(d_items, n_boot=5000):
    """Same resampling as paired_diff.py (random.Random(0), 5000 resamples). Returns (mean_pp, lo, hi, stats_pp)."""
    d = list(d_items)
    n = len(d)
    rng = random.Random(0)
    stats = []
    for _ in range(n_boot):
        s = sum(d[rng.randrange(n)] for _ in range(n))
        stats.append(100 * s / n)
    stats.sort()
    mean = 100 * sum(d) / n
    return mean, stats[int(0.025 * n_boot)], stats[int(0.975 * n_boot)], stats


def ensure():
    os.makedirs(FIG, exist_ok=True)
    os.makedirs(CSV, exist_ok=True)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, name + ".png"), dpi=300)
    fig.savefig(os.path.join(FIG, name + ".pdf"))
    plt.close(fig)


def write_csv(name, header, rows):
    with open(os.path.join(CSV, name + ".csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def boot_mean(vals, n_boot=5000, seed=RNG_SEED):
    rng = np.random.default_rng(seed)
    v = np.asarray(vals, dtype=float)
    if len(v) == 0:
        return float("nan"), float("nan"), float("nan")
    idx = rng.integers(0, len(v), size=(n_boot, len(v)))
    m = v[idx].mean(axis=1)
    return float(v.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def paired_boot(a, b, n_boot=5000, seed=RNG_SEED):
    d = np.asarray(a, float) - np.asarray(b, float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(n_boot, len(d)))
    m = d[idx].mean(axis=1)
    return float(d.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5)), m


# ---------------------------------------------------------------- data
def load_provenance():
    out = {}
    for l in open(os.path.join(HERE, "data", "bench_v02_items_provenance.jsonl")):
        r = json.loads(l)
        out[r["id"]] = r
    return out


def time_s1(frozen, held):
    """Per-item S1 latency: time one predict call per held-out item (local compute, not batched)."""
    lat = {}
    for h in held:
        m = frozen[h["family"]]
        arr = np.array([h["prompt"]], dtype=object)
        m.predict_with_conf(arr)  # warm-up
        t0 = time.perf_counter()
        for _ in range(5):
            m.predict_with_conf(arr)
        lat[h["id"]] = (time.perf_counter() - t0) * 1000 / 5
    return lat


def build_tables():
    frozen, sel = S.run_selection()
    held, dev, pool, audit = CP.build()
    rows = RV.build_eval(frozen)
    prov = load_provenance()
    # stored per-item measurement from the original run (source of record); no re-timing here
    s1lat = {r["id"]: float(r["s1_latency_item_ms"])
             for r in csv.DictReader(open(os.path.join(HERE, "logs", "v4_csv", "heldout_item_table.csv")))}
    byid = {r["id"]: r for r in rows}
    for r in rows:
        p = prov[r["id"]]
        r["src"] = p["src"]
        r["category"] = p["provenance_category"]
        r["prompt_len_chars"] = len(r["prompt"])
        r["s1_latency_item_ms"] = s1lat[r["id"]]
        r["hops"] = int(r["hops"] or 1)
    # policy routes from the frozen nested-CV run
    pol = defaultdict(dict)
    for l in open(os.path.join(HERE, "logs", "route_v3_rows.jsonl")):
        e = json.loads(l)
        pol[e["policy"]][e["id"]] = e
    return frozen, sel, rows, pol, audit, held


def policy_frame(rows, pol, key):
    """Per-item correctness and latency for a policy, in the order of `rows`."""
    e = pol[PH[key]]
    out = []
    for r in rows:
        x = e[r["id"]]
        out.append({"id": r["id"], "route": x["route"], "correct": int(x["correct"]),
                    "s2": int(x["s2"]), "cost": x["cost"], "latency": x["latency"]})
    return out


# ---------------------------------------------------------------- figures
def fig01_composition(prov_all, rows):
    fams = FAMS
    srcs = sorted({p["src"] for p in prov_all.values()})
    cnt = Counter((p["family"], p["src"]) for p in prov_all.values())
    held_cnt = Counter((r["family"], r["src"]) for r in rows)
    write_csv("fig01_composition_all_items", ["family", "source", "items"],
              [[f, s, cnt.get((f, s), 0)] for f in fams for s in srcs if cnt.get((f, s), 0)])
    write_csv("fig01_composition_heldout", ["family", "source", "items"],
              [[f, s, held_cnt.get((f, s), 0)] for f in fams for s in srcs if held_cnt.get((f, s), 0)])
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=False)
    palette = plt.cm.tab10(np.linspace(0, 1, len(srcs)))
    for ax, data, title in [(axes[0], cnt, "All 1,135 items"), (axes[1], held_cnt, "Held-out 243 items")]:
        bottom = np.zeros(len(fams))
        for c, s in zip(palette, srcs):
            vals = np.array([data.get((f, s), 0) for f in fams], float)
            ax.bar(fams, vals, bottom=bottom, color=c, label=s)
            bottom += vals
        ax.set_title(title, fontsize=8)
        ax.set_ylabel("items")
        ax.tick_params(axis="x", labelrotation=30)
    axes[1].legend(fontsize=5.5, frameon=False, bbox_to_anchor=(1.02, 1), loc="upper left")
    fig.suptitle("Benchmark composition by family and source. Provenance: 66.5% category A, 33.5% category D.",
                 fontsize=7)
    save(fig, "fig01_benchmark_composition")


def fig02_by_source(rows, pol, prov_all):
    groups = sorted({r["src"] for r in rows})
    systems = [("System-1 (R1)", policy_frame(rows, pol, "R1")), ("System-2 (R0)", policy_frame(rows, pol, "R0")),
               ("HARP (H3d)", policy_frame(rows, pol, "H3d"))]
    table = []
    fig, ax = plt.subplots(figsize=(7.0, 3.0))
    w = 0.27
    x = np.arange(len(groups))
    for i, (name, fr) in enumerate(systems):
        means, lo, hi = [], [], []
        for g in groups:
            vals = [f["correct"] for f, r in zip(fr, rows) if r["src"] == g]
            m, a, b = boot_mean(vals)
            means.append(m); lo.append(m - a); hi.append(b - m)
            table.append([name, g, len(vals), round(m, 4), round(a, 4), round(b, 4)])
        ax.bar(x + (i - 1) * w, means, w, yerr=[lo, hi], capsize=2, label=name)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{g}\n(n={sum(1 for r in rows if r['src']==g)})" for g in groups], fontsize=6)
    ax.set_ylabel("accuracy (95% bootstrap CI)")
    ax.set_ylim(0, 1.05)
    ax.legend(fontsize=6, frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.12))
    ax.set_title("Held-out accuracy by source dataset (category A = SST-2, SNLI, Banking77, CLINC150, BoolQ, StrategyQA; "
                 "category D = TriviaQA, GSM8K)", fontsize=6, pad=18)
    write_csv("fig02_accuracy_by_source", ["system", "source", "n", "accuracy", "ci_lo", "ci_hi"], table)
    save(fig, "fig02_accuracy_by_source")


def fig03_cost_accuracy():
    res = json.load(open(os.path.join(HERE, "logs", "route_v3.json")))
    names = [k for k in res if not k.startswith("_")]
    pts = []
    for k in names:
        v = res[k]
        pts.append((k, v["cost_per_1k_usd"], v["accuracy"], v["accuracy_ci95"][0], v["accuracy_ci95"][1], v["s2_share"]))
    write_csv("fig03_cost_accuracy", ["policy", "cost_per_1k_usd", "accuracy", "ci_lo", "ci_hi", "s2_share"],
              [list(p) for p in pts])
    # Pareto frontier over policies (not the oracle): minimal cost for at-least-accuracy
    cand = [p for p in pts if not p[0].startswith("ORC")]
    front = []
    for p in sorted(cand, key=lambda q: q[1]):
        if all(p[2] > q[2] for q in front if q[1] <= p[1]) or not front:
            front.append(p)
    fig, ax = plt.subplots(figsize=(5.4, 3.4))
    for p in pts:
        c = "#999999" if p[0].startswith("ORC") else None
        ax.errorbar(p[1], p[2], yerr=[[p[2] - p[3]], [p[4] - p[2]]], fmt="o", ms=4, capsize=2, color=c)
        ax.annotate(p[0].split(" ")[0], (p[1], p[2]), textcoords="offset points", xytext=(4, 3), fontsize=6)
    fx = [p[1] for p in front]
    fy = [p[2] for p in front]
    ax.plot(fx, fy, "--", lw=0.8, color="grey", label="Pareto frontier (policies)")
    ax.set_xlabel("estimated S2 API cost per 1,000 decisions (USD; S1 local, cost 0)")
    ax.set_ylabel("routed accuracy (95% CI)")
    ax.set_ylim(0.4, 1.0)
    ax.legend(fontsize=6, frameon=False)
    ax.set_title("Cost versus accuracy. The oracle is grey and is not a policy. Cost is the price-table estimate.",
                 fontsize=6)
    save(fig, "fig03_cost_accuracy_pareto")


def fig04_reliability(rows):
    panels = [("overall", rows, 10)] + [(f, [r for r in rows if r["family"] == f], 5) for f in FAMS]
    fig, axes = plt.subplots(2, 4, figsize=(7.4, 4.2))
    table = []
    for ax, (name, rs, nb) in zip(axes.flat, panels):
        conf = np.array([r["s1_conf"] for r in rs])
        cor = np.array([1.0 if r["s1_correct"] else 0.0 for r in rs])
        ece, brier = 0.0, float(np.mean((conf - cor) ** 2)) if len(rs) else float("nan")
        xs, ys, ns = [], [], []
        for b in range(nb):
            lo, hi = b / nb, (b + 1) / nb
            m = (conf >= lo) & (conf < hi if b < nb - 1 else conf <= hi)
            if m.sum():
                ece += m.sum() / len(rs) * abs(conf[m].mean() - cor[m].mean())
                xs.append(conf[m].mean()); ys.append(cor[m].mean()); ns.append(int(m.sum()))
                table.append([name, b, int(m.sum()), round(float(conf[m].mean()), 4), round(float(cor[m].mean()), 4)])
        ax.plot([0, 1], [0, 1], "--", color="grey", lw=0.7)
        ax.scatter(xs, ys, s=[6 + n for n in ns], color="#1f8a55", alpha=0.85)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        ax.set_title(f"{name} (n={len(rs)})\nECE {ece:.3f}, Brier {brier:.3f}", fontsize=6)
        ax.tick_params(labelsize=5)
    for ax in axes.flat[len(panels):]:
        ax.axis("off")
    fig.supxlabel("calibrated confidence", fontsize=7)
    fig.supylabel("accuracy in bin", fontsize=7)
    write_csv("fig04_reliability_bins", ["panel", "bin", "n", "mean_conf", "accuracy"], table)
    save(fig, "fig04_reliability_by_family")


def fig05_confusion(rows):
    fams = ["intent", "sentiment", "nli", "multihop"]
    fig, axes = plt.subplots(1, 4, figsize=(7.4, 2.6))
    conf_rows = []
    for ax, fam in zip(axes, fams):
        rs = [r for r in rows if r["family"] == fam]
        labs = sorted({str(r["gold"]) for r in rs} | {str(r["s1_label"]) for r in rs})
        idx = {l: i for i, l in enumerate(labs)}
        M = np.zeros((len(labs), len(labs)), int)
        for r in rs:
            M[idx[str(r["gold"])], idx[str(r["s1_label"])]] += 1
        ax.imshow(M, cmap="Blues")
        for i in range(len(labs)):
            for j in range(len(labs)):
                if M[i, j]:
                    ax.text(j, i, str(M[i, j]), ha="center", va="center", fontsize=5,
                            color="white" if M[i, j] > M.max() / 2 else "black")
        ax.set_xticks(range(len(labs)))
        ax.set_yticks(range(len(labs)))
        ax.set_xticklabels([l[:10] for l in labs], rotation=60, fontsize=4.5)
        ax.set_yticklabels([l[:10] for l in labs], fontsize=4.5)
        ax.set_title(f"{fam} (n={len(rs)}, acc {np.mean([r['s1_correct'] for r in rs]):.2f})", fontsize=6)
        ax.set_xlabel("S1 label", fontsize=6)
        ax.set_ylabel("gold", fontsize=6)
        for i in range(len(labs)):
            for j in range(len(labs)):
                if i != j and M[i, j]:
                    conf_rows.append([fam, labs[i], labs[j], int(M[i, j])])
    conf_rows.sort(key=lambda x: (x[0], -x[3]))
    write_csv("fig05_confusions_offdiagonal", ["family", "gold", "s1_label", "count"], conf_rows)
    save(fig, "fig05_confusion_matrices")


def fig06_difficulty(rows, pol):
    d = np.array([r["d"] for r in rows])
    s1 = np.array([r["s1_correct"] for r in rows], float)
    s2 = np.array([r["s2_correct"] for r in rows], float)
    h3d = policy_frame(rows, pol, "H3d")
    route_s1 = np.array([1.0 if f["route"] == "S1" else 0.0 for f in h3d])
    bins = [0, 0.2, 0.35, 0.45, 0.6, 1.01]
    lab = ["<=0.20", "0.20-0.35", "0.35-0.45", "0.45-0.60", ">0.60"]
    table = []
    fig, ax = plt.subplots(figsize=(5.6, 3.0))
    xs = np.arange(len(lab))
    for name, arr, c in [("S1 accuracy", s1, "#7a4fd1"), ("S2 accuracy", s2, "#1f8a55")]:
        means, lo, hi = [], [], []
        for i in range(len(lab)):
            m_ = (d > bins[i]) & (d <= bins[i + 1]) if i else (d <= bins[1])
            vals = arr[m_]
            mm, a, b = boot_mean(vals) if len(vals) else (np.nan, np.nan, np.nan)
            means.append(mm); lo.append(mm - a); hi.append(b - mm)
            table.append([name, lab[i], int(m_.sum()), round(mm, 4)])
        ax.errorbar(xs, means, yerr=[lo, hi], fmt="o-", ms=3, capsize=2, label=name, color=c)
    share = []
    for i in range(len(lab)):
        m_ = (d > bins[i]) & (d <= bins[i + 1]) if i else (d <= bins[1])
        share.append(route_s1[m_].mean() if m_.sum() else np.nan)
        table.append(["HARP full (H3d) S1 share", lab[i], int(m_.sum()), round(float(share[-1]), 4)])
    ax.plot(xs, share, "s--", ms=3, color="#d9822b", label="HARP full: share routed to S1")
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{l}\n(n={int(((d > bins[i]) & (d <= bins[i+1])).sum()) if i else int((d <= bins[1]).sum())})"
                        for i, l in enumerate(lab)], fontsize=6)
    ax.set_xlabel("composite difficulty d (legacy formula)")
    ax.set_ylabel("accuracy or S1 share (95% CI for accuracy)")
    ax.set_ylim(0, 1.05)
    ax.legend(fontsize=6, frameon=False)
    ax.set_title("Accuracy and HARP routing versus composite difficulty. Measured on the 243 held-out items.", fontsize=6)
    write_csv("fig06_difficulty_bins", ["series", "bin", "n", "value"], table)
    save(fig, "fig06_accuracy_vs_difficulty")
    # also prompt length
    L = np.array([r["prompt_len_chars"] for r in rows])
    write_csv("fig06b_prompt_length_quartiles", ["quartile", "lo_chars", "hi_chars", "n", "S1_acc", "S2_acc"],
              [[q, int(np.percentile(L, q_lo)), int(np.percentile(L, q_hi)),
                int(((L >= np.percentile(L, q_lo)) & (L <= np.percentile(L, q_hi))).sum()),
                round(float(s1[(L >= np.percentile(L, q_lo)) & (L <= np.percentile(L, q_hi))].mean()), 4),
                round(float(s2[(L >= np.percentile(L, q_lo)) & (L <= np.percentile(L, q_hi))].mean()), 4)]
               for q, q_lo, q_hi in [("Q1", 0, 25), ("Q2", 25, 50), ("Q3", 50, 75), ("Q4", 75, 100)]])


def fig07_sweep(rows):
    taus = np.round(np.arange(0.0, 1.0001, 0.025), 3)
    out = []
    for t in taus:
        ok = []
        s2n = missed = unnec = 0
        for r in rows:
            if r["s1_conf"] >= t:
                ok.append(r["s1_correct"]); 
                if not r["s1_correct"]:
                    missed += 1
            else:
                ok.append(r["s2_correct"]); s2n += 1
                if r["s1_correct"]:
                    unnec += 1
        n = len(rows)
        out.append([t, np.mean(ok), s2n / n, missed / n, unnec / n])
    write_csv("fig07_threshold_sweep_exploratory", ["tau", "routed_accuracy", "s2_share", "missed_escalation_rate",
                                                    "unnecessary_escalation_rate"], [[round(x, 4) for x in o] for o in out])
    fig, ax = plt.subplots(figsize=(5.4, 3.2))
    t = [o[0] for o in out]
    ax.plot(t, [o[1] for o in out], label="routed accuracy", color="#1f8a55")
    ax.plot(t, [o[2] for o in out], label="S2 share", color="#d9822b")
    ax.plot(t, [o[3] for o in out], label="missed escalation (rate of all items)", color="#c0392b")
    ax.plot(t, [o[4] for o in out], label="unnecessary escalation (rate of all items)", color="#7a4fd1")
    ax.axvline(0.65, ls=":", color="grey", lw=0.8)
    ax.text(0.66, 0.92, "legacy 0.65", fontsize=6, color="grey")
    ax.set_xlabel("global confidence threshold tau")
    ax.set_ylabel("rate")
    ax.set_ylim(0, 1.02)
    ax.legend(fontsize=5.5, frameon=False, loc="center left", bbox_to_anchor=(0.0, 0.5))
    ax.set_title("EXPLORATORY: sweep on the held-out 243 (no dev S2 answers exist). Not used for selection.",
                 fontsize=6)
    save(fig, "fig07_threshold_sweep_exploratory")


def fig08_per_family(rows, pol):
    systems = [("System-1", policy_frame(rows, pol, "R1")), ("System-2", policy_frame(rows, pol, "R0")),
               ("HARP full (H3d)", policy_frame(rows, pol, "H3d")), ("R5 global", policy_frame(rows, pol, "R5"))]
    fig, ax = plt.subplots(figsize=(7.0, 3.0))
    w = 0.2
    x = np.arange(len(FAMS))
    table = []
    for i, (name, fr) in enumerate(systems):
        means, lo, hi = [], [], []
        for fam in FAMS:
            vals = [f["correct"] for f, r in zip(fr, rows) if r["family"] == fam]
            m, a, b = boot_mean(vals)
            means.append(m); lo.append(m - a); hi.append(b - m)
            table.append([name, fam, len(vals), round(m, 4), round(a, 4), round(b, 4)])
        ax.bar(x + (i - 1.5) * w, means, w, yerr=[lo, hi], capsize=1.5, label=name)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{f}\n(n={sum(1 for r in rows if r['family']==f)})" for f in FAMS], fontsize=6)
    ax.set_ylabel("accuracy (95% bootstrap CI)")
    ax.set_ylim(0, 1.1)
    ax.legend(fontsize=6, frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.13))
    write_csv("fig08_per_family", ["system", "family", "n", "accuracy", "ci_lo", "ci_hi"], table)
    save(fig, "fig08_per_family_performance")


def fig09_latency(rows, pol):
    h3 = policy_frame(rows, pol, "H3d")
    s1 = [r["s1_latency_item_ms"] for r in rows]
    s2 = [r["s2_latency"] for r in rows]
    hybrid = [f["latency"] for f in h3]
    series = [("System-1 (local)", s1), ("System-2 (cheap LLM)", s2), ("HARP full, routed", hybrid)]
    fig, ax = plt.subplots(figsize=(5.4, 3.2))
    ax.boxplot([v for _, v in series], showfliers=False)
    table = []
    for i, (name, v) in enumerate(series):
        p50, p95 = pct_latency(v, 0.5), pct_latency(v, 0.95)
        ax.scatter([i + 1], [p50], color="black", s=8, zorder=3)
        fmt = (lambda x: f"{x:.2f}") if p95 < 10 else (lambda x: f"{x:.0f}")  # sub-10 ms values need decimals
        ax.annotate(f"p50 {fmt(p50)} / p95 {fmt(p95)}", (i + 1, p50), textcoords="offset points", xytext=(18, -2), fontsize=5.5)
        table.append([name, len(v), round(p50, 2), round(p95, 2)])
    # Display labels only (the CSV keeps the short series names above). The third series mixes two S1
    # measurements: its S1-routed items carry batch-amortised family values, its S2-routed items carry S2 wall-clock.
    n_s1_routed = sum(1 for f in h3 if f["route"] == "S1")
    display = ["System-1, per item\n(measured live)", "System-2, wall-clock\n(pilot, free tier)",
               f"HARP routed (H3d)\nS1 batch-amortised for {n_s1_routed} items;\nS2 wall-clock for the rest"]
    ax.set_xticks([1, 2, 3])
    ax.set_xticklabels(display, fontsize=5.5)
    ax.set_yscale("log")
    ax.set_ylabel("per-item latency, ms (log scale)")
    ax.set_title("Latency distributions (box = IQR, whiskers hidden). S1 and S2 series are per-item timings.\n"
                 "The HARP series mixes batch-amortised S1 values with S2 wall-clock values; it is not a per-item S1 measurement.",
                 fontsize=5)
    write_csv("fig09_latency", ["series", "n", "p50_ms", "p95_ms"], table)
    save(fig, "fig09_latency_distributions")


def fig10_bootstrap(rows, pol):
    # Accuracy intervals: route_v3.bootstrap procedure (2,000 resamples, file order), as in Table 5.
    # Paired differences: paired_diff.py procedure (5,000 resamples, sorted-id order), as in Table 6.
    def corr_in_file_order(name):
        return [1 if e["correct"] else 0 for e in pol[PH[name]].values()]
    R0 = [f["correct"] for f in policy_frame(rows, pol, "R0")]
    H3d = [f["correct"] for f in policy_frame(rows, pol, "H3d")]
    R5 = [f["correct"] for f in policy_frame(rows, pol, "R5")]
    H3 = [f["correct"] for f in policy_frame(rows, pol, "H3")]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8))
    table = []
    for name, key, c in [("always-S2", "R0", "#1f8a55"), ("HARP full (H3d)", "H3d", "#d9822b"),
                         ("R5 global", "R5", "#7a4fd1")]:
        stats = route_boot(corr_in_file_order(key))
        axes[0].hist(stats, bins=40, alpha=0.5, color=c, label=name)
        table.append(["bootstrap accuracy", name, round(float(np.mean(corr_in_file_order(key))), 4),
                      round(stats[int(0.025 * 2000)], 4), round(stats[int(0.975 * 2000)], 4)])
    axes[0].set_xlabel("bootstrap accuracy (2,000 resamples)", fontsize=7)
    axes[0].set_ylabel("count", fontsize=7)
    axes[0].legend(fontsize=5.5, frameon=False)
    ids = sorted(pol[PH["R0"]].keys())
    base = {i: (1 if pol[PH["R0"]][i]["correct"] else 0) for i in ids}
    for name, key in [("HARP full (H3d) - always-S2", "H3d"), ("H3 - always-S2", "H3"), ("R5 - always-S2", "R5")]:
        d = [((1 if pol[PH[key]][i]["correct"] else 0) - base[i]) for i in ids]
        mean, lo, hi, bs = paired_boot_route(d)
        axes[1].hist(bs, bins=40, alpha=0.5, label=f"{name}: {mean:+.1f} [{lo:+.1f}, {hi:+.1f}]")
        table.append(["paired difference (points)", name, round(mean, 2), round(lo, 2), round(hi, 2)])
    axes[1].axvline(0, color="black", lw=0.7)
    axes[1].set_xlabel("paired accuracy difference, percentage points (5,000 resamples)", fontsize=7)
    axes[1].legend(fontsize=5, frameon=False)
    fig.suptitle("Bootstrap distributions (paired over the 243 held-out items)", fontsize=7)
    write_csv("fig10_bootstrap", ["quantity", "policy", "estimate", "ci_lo", "ci_hi"], table)
    save(fig, "fig10_bootstrap_uncertainty")


def fig11_failures(rows, pol, viol):
    h3d = policy_frame(rows, pol, "H3d")
    n = len(rows)
    s1_wrong = sum(1 for r in rows if not r["s1_correct"])
    s2_wrong = sum(1 for r in rows if not r["s2_correct"])
    s2_503 = sum(1 for r in rows if r["s2_error"])
    missed = sum(1 for f, r in zip(h3d, rows) if f["route"] == "S1" and not r["s1_correct"])
    unnec = sum(1 for f, r in zip(h3d, rows) if f["route"] == "S2" and r["s1_correct"])
    h3_wrong_routed = sum(1 for f, r in zip(h3d, rows) if f["route"] == "S2" and not r["s2_correct"])
    cats = [("wrong System-1 answers (all items)", s1_wrong), ("wrong System-2 answers (all items)", s2_wrong),
            ("System-2 HTTP 503 failures", s2_503), ("HARP full: missed escalations", missed),
            ("HARP full: unnecessary escalations", unnec), ("HARP full: S2 wrong on routed-S2 items", h3_wrong_routed),
            ("feasibility violations, no admissibility gate (rows)", viol["no_gate_rows"]),
            ("out-of-domain errors", None), ("hybrid seam errors", None)]
    fig, ax = plt.subplots(figsize=(6.0, 3.2))
    labels = [c[0] for c in cats]
    vals = [c[1] if c[1] is not None else 0 for c in cats]
    y = np.arange(len(cats))
    ax.barh(y, vals, color=["#c0392b" if c[1] is not None else "#dddddd" for c in cats])
    for yi, c in zip(y, cats):
        txt = "not measured (no observations)" if c[1] is None else f"{c[1]}"
        ax.text((c[1] or 0) + 2, yi, txt, va="center", fontsize=5.5)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=5.5)
    ax.invert_yaxis()
    ax.set_xlabel(f"count (243 held-out items; feasibility rows out of {3*n})")
    ax.set_title("Failure counts from recorded observations. Rows marked not measured have no observations.", fontsize=6)
    write_csv("fig11_failure_counts", ["category", "count"], [[c[0], "" if c[1] is None else c[1]] for c in cats])
    save(fig, "fig11_failure_analysis")


def ablation(rows, pol, viol):
    R0 = [f["correct"] for f in policy_frame(rows, pol, "R0")]
    variants = []
    for name, key in [("Full HARP (conf + difficulty + admissibility, per-family)", "H3d"),
                      ("Without difficulty gate", "H3"),
                      ("Global threshold instead of per-family (R5)", "R5"),
                      ("Legacy HARP rule (fixed d and conf thresholds)", "H1")]:
        fr = policy_frame(rows, pol, key)
        variants.append((name, np.mean([f["correct"] for f in fr]), np.mean([f["s2"] for f in fr]),
                         "0 (typed gate active)" if key != "R5" else "0.129 (no contract check)", key))
    # difficulty-only (R3-style) with admissibility gate: S1 iff d <= 0.45
    dd = [1 if r["d"] <= 0.45 else 0 for r in rows]
    acc_d = np.mean([r["s1_correct"] if x else r["s2_correct"] for r, x in zip(rows, dd)])
    s2_d = 1 - np.mean(dd)
    variants.append(("Without confidence gate (difficulty only + admissibility)", acc_d, s2_d, "0 (typed gate active)", "D"))
    # without admissibility gate: full HARP routes S1 on label_only; the other two contracts become violations
    h3d = policy_frame(rows, pol, "H3d")
    s1_routes = sum(1 for f in h3d if f["route"] == "S1")
    no_gate_rows = 2 * s1_routes
    variants.append(("Without admissibility gate (label-only accuracy unchanged)", variants[0][1], variants[0][2],
                     f"{no_gate_rows/(3*len(rows)):.3f} ({no_gate_rows} rows)", "NOGATE"))
    write_csv("fig12_ablation", ["variant", "routed_accuracy", "s2_share", "feasibility_violations"],
              [[v[0], round(float(v[1]), 4), round(float(v[2]), 4), v[3]] for v in variants])
    fig, ax = plt.subplots(figsize=(6.6, 3.0))
    names = [v[0].split(" (")[0] for v in variants]
    acc = [v[1] for v in variants]
    s2 = [v[2] for v in variants]
    y = np.arange(len(variants))
    ax.barh(y - 0.18, acc, 0.36, label="routed accuracy", color="#1f8a55")
    ax.barh(y + 0.18, s2, 0.36, label="S2 share", color="#d9822b")
    for yi, v in zip(y, variants):
        ax.text(0.01, yi, f"violations: {v[3]}", va="center", fontsize=5, color="white")
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=5.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 1.05)
    ax.legend(fontsize=6, frameon=False, loc="lower right")
    ax.set_title("HARP ablation on the 243 held-out items (nested CV where thresholds are used). "
                 "Violations are offline counts over three contracts.", fontsize=6)
    save(fig, "fig12_ablation")
    return variants


def main():
    ensure()
    t0 = time.time()
    frozen, sel, rows, pol, audit, held = build_tables()
    prov_all = load_provenance()
    # held-out item table (for the record)
    write_csv("heldout_item_table", ["id", "family", "src", "category", "gold", "s1_label", "s1_conf", "s1_correct",
                                     "s2_correct", "s2_error", "s2_latency_ms", "s1_latency_item_ms", "d", "hops",
                                     "ambiguity", "knowledge", "prompt_len_chars"],
              [[r["id"], r["family"], r["src"], r["category"], r["gold"], r["s1_label"], round(r["s1_conf"], 4),
                int(r["s1_correct"]), int(r["s2_correct"]), int(r["s2_error"]), round(r["s2_latency"], 1),
                round(r["s1_latency_item_ms"], 4), r["d"], r["hops"], r["ambiguity"], r["knowledge"],
                r["prompt_len_chars"]] for r in rows])
    # feasibility violations (offline, from violations_offline.json, recomputed in the same script family)
    viol_json = json.load(open(os.path.join(HERE, "logs", "violations_offline.json")))
    h3d = policy_frame(rows, pol, "H3d")
    s1_routes = sum(1 for f in h3d if f["route"] == "S1")
    viol = {"no_gate_rows": 2 * s1_routes, "R5_rate": viol_json["policies"]["R5 confidence-only (fixed 0.65)"]["violation_rate"]}
    fig01_composition(prov_all, rows)
    fig02_by_source(rows, pol, prov_all)
    fig03_cost_accuracy()
    fig04_reliability(rows)
    fig05_confusion(rows)
    fig06_difficulty(rows, pol)
    fig07_sweep(rows)
    fig08_per_family(rows, pol)
    fig09_latency(rows, pol)
    fig10_bootstrap(rows, pol)
    fig11_failures(rows, pol, viol)
    variants = ablation(rows, pol, viol)
    lines = ["# v4 analysis summary (figures from existing logs; no model calls)", "",
             f"Held-out items: {len(rows)}. System-1 selection re-run deterministically (dev only).",
             "", "Classification of each figure: measured = computed from recorded held-out outcomes; "
             "exploratory = computed on the held-out set without a separate validation set (threshold sweep); "
             "illustrative = none (no synthetic figures in v4).", "",
             "## Ablation", "", "| variant | routed accuracy | S2 share | feasibility violations |", "|---|---|---|---|"]
    for v in variants:
        lines.append(f"| {v[0]} | {v[1]:.3f} | {v[2]:.3f} | {v[3]} |")
    lines += ["", f"Runtime: {time.time()-t0:.0f} s."]
    open(SUMMARY, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
