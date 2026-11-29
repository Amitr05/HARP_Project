"""v3 figures from the clean protocol (no model calls). Reads logs/route_v3.json and logs/route_v3_rows.jsonl.

Writes to ../paper/figures/:
  v3_fig_frontier.png     accuracy vs S2 share, all policies, 95% CIs (held-out 243, nested CV)
  v3_fig_reliability.png  calibration of the frozen S1 confidence on the held-out items
  v3_fig_per_family.png   per-family accuracy by policy
  v3_fig_latency_ecdf.png latency ECDF of the H3 policy (S1 measured locally; S2 pilot latencies)
Old v2 figures are moved to ../paper/figures/superseded_v2/ (they used the leaky stand-in).
"""
import json
import os
import shutil

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "..", "paper", "figures")
R = json.load(open(os.path.join(HERE, "logs", "route_v3.json")))
ROWS = [json.loads(l) for l in open(os.path.join(HERE, "logs", "route_v3_rows.jsonl"))]
FAMS = ["intent", "sentiment", "nli", "multihop", "factoid", "math"]


def superseded():
    d = os.path.join(FIG, "superseded_v2")
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(FIG):
        p = os.path.join(FIG, f)
        if os.path.isfile(p) and (f.startswith("real_fig") or f.startswith("example")):
            shutil.move(p, os.path.join(d, f))


def frontier():
    names = [k for k in R if not k.startswith("_")]
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    for k in names:
        v = R[k]
        x = v["s2_share"]
        y = v["accuracy"]
        lo, hi = v["accuracy_ci95"]
        ax.errorbar(x, y, yerr=[[y - lo], [hi - y]], fmt="o", ms=5, capsize=3, lw=1)
        code = k.split(" ")[0]
        ax.annotate(code, (x, y), textcoords="offset points", xytext={"R0": (4, 3), "R5": (4, 3), "H3": (-14, 10), "H3d": (6, -12)}.get(code, (4, -9)), fontsize=6)
    ax.axhline(0.80, ls="--", lw=0.8, color="grey")
    ax.text(0.02, 0.805, "80% target", fontsize=6, color="grey")
    ax.set_xlabel("S2 share (fraction of items escalated to the LLM)", fontsize=8)
    ax.set_ylabel("routed accuracy (held-out 243, 95% CI)", fontsize=8)
    ax.set_xlim(-0.03, 1.05)
    ax.set_ylim(0.3, 1.0)
    ax.tick_params(labelsize=7)
    ax.set_title("Accuracy vs escalation (nested CV). R0 always-S2; R1 always-S1; R5 global threshold;\n"
                 "H1 legacy HARP; H3 HARP-v3 per-family; H3d H3 + difficulty; ORC oracle (upper bound).", fontsize=6)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "v3_fig_frontier.png"), dpi=200)
    plt.close(fig)


def reliability():
    cal = R["_calibration"]
    bins = cal["bins_conf_acc_n"]
    fig, ax = plt.subplots(figsize=(4.2, 3.6))
    ax.plot([0, 1], [0, 1], ls="--", color="grey", lw=0.8, label="perfect")
    xs = [b[0] for b in bins]
    ys = [b[1] for b in bins]
    ns = [b[2] for b in bins]
    ax.scatter(xs, ys, s=[10 + n for n in ns], color="#1f8a55", alpha=0.8, label="bins (size = n)")
    ax.set_xlabel("mean calibrated confidence", fontsize=8)
    ax.set_ylabel("accuracy in bin", fontsize=8)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.tick_params(labelsize=7)
    ax.set_title(f"Held-out S1 calibration. ECE {cal['ece_10bin']:.3f}, Brier {cal['brier']:.3f}", fontsize=7)
    ax.legend(fontsize=6, frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "v3_fig_reliability.png"), dpi=200)
    plt.close(fig)


def per_family():
    names = ["R0 always-S2", "R1 always-S1", "R5 global conf threshold (nested)",
             "H3 HARP-v3 per-family conf (nested)", "H1 legacy HARP (d<=0.45 & conf>=0.65)"]
    fig, ax = plt.subplots(figsize=(7.0, 3.2))
    w = 0.16
    x = np.arange(len(FAMS))
    for i, n in enumerate(names):
        vals = [R[n]["per_family_accuracy"].get(f, 0) for f in FAMS]
        ax.bar(x + (i - 2) * w, vals, w, label=n.split(" (")[0])
    ax.set_xticks(x)
    ax.set_xticklabels(FAMS, fontsize=7)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("accuracy", fontsize=8)
    ax.tick_params(labelsize=7)
    ax.legend(fontsize=5.5, frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.12))
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "v3_fig_per_family.png"), dpi=200)
    plt.close(fig)


def latency():
    h3 = [json.loads(l) for l in open(os.path.join(HERE, "logs", "route_v3_rows.jsonl"))]
    h3 = [r for r in h3 if r["policy"].startswith("H3 ")]
    lat = np.sort([r["latency"] for r in h3])
    y = np.arange(1, len(lat) + 1) / len(lat)
    fig, ax = plt.subplots(figsize=(4.4, 3.2))
    ax.step(lat, y, where="post", color="#7a4fd1")
    ax.set_xscale("log")
    ax.set_xlabel("per-item latency, ms (log scale; S1 local, S2 pilot)", fontsize=7)
    ax.set_ylabel("ECDF", fontsize=8)
    ax.tick_params(labelsize=7)
    ax.set_title("H3 policy, held-out 243 items", fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "v3_fig_latency_ecdf.png"), dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    superseded()
    frontier()
    reliability()
    per_family()
    latency()
    print("wrote v3 figures; superseded v2 figures moved to figures/superseded_v2/")
