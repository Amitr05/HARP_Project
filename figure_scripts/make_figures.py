"""Builds the paper's figures.
REAL    = drawn from measured or logged values in this workspace (source named in the caption).
EXAMPLE = synthetic illustrative values. Each carries a red banner. These are NOT results.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import os

OUT = "/home/user/paper/figures"
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.dpi": 100, "savefig.dpi": 200})
BANNER = "EXAMPLE: synthetic illustration, NOT measured data"


def banner(fig):
    fig.text(0.5, 0.985, BANNER, ha="center", va="top", color="white", fontsize=8.5, fontweight="bold",
             bbox=dict(boxstyle="round,pad=0.35", fc="#c0392b", ec="none"))


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------- REAL 1: HARP decision flow (schematic of the method, no data) ----------
def fig_flow():
    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")

    def box(x, y, w, h, text, fc):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=fc, ec="#333", lw=0.8))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8)

    def arrow(x1, y1, x2, y2, label=""):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", lw=0.8, color="#333"))
        if label:
            ax.text((x1 + x2) / 2 + 0.05, (y1 + y2) / 2 + 0.1, label, fontsize=7, color="#333")

    box(0.1, 4.9, 2.0, 0.8, "Prompt x,\noutput contract κ", "#eef3fb")
    box(2.9, 4.9, 2.4, 0.8, "Stage 1: admissible?\nA(z,κ) = 1", "#e8f6ee")
    box(6.2, 4.9, 2.4, 0.8, "Stage 2: difficulty\nd̂(z) ≤ τ_d ?  (no: S2)", "#e8f6ee")
    box(6.2, 2.9, 2.4, 0.8, "Stage 3: S1 confidence\np̂₁(z) ≥ τ_c ?", "#e8f6ee")
    box(0.1, 2.9, 2.4, 0.8, "S1 answers\n(typed decision)", "#e8f6ee")
    box(0.1, 1.0, 2.4, 0.8, "HYBRID: S1 label,\nS2 explanation", "#fdf1e4")
    box(2.9, 1.0, 2.4, 0.8, "S2 answers\n(generative LLM)", "#f3ecfb")
    box(6.2, 1.0, 2.4, 0.8, "S2 answers\n(after S1 deferral)", "#f3ecfb")
    arrow(2.1, 5.3, 2.9, 5.3)
    arrow(5.3, 5.3, 6.2, 5.3, "yes")
    arrow(4.1, 4.9, 4.1, 1.8)
    ax.text(4.2, 4.2, "no: S2", fontsize=7, color="#333")
    arrow(7.4, 4.9, 7.4, 3.7, "yes")
    arrow(7.4, 2.9, 7.4, 1.8, "no: defer to S2")
    arrow(6.2, 3.3, 2.5, 3.3)
    ax.text(5.9, 3.45, "yes", fontsize=7, color="#333")
    ax.text(0.1, 0.35, "Explanation requested on a closed decision: HYBRID (S1 decides, S2 explains).\n"
            "Items with no fixed answer choices go straight to S2.", fontsize=7, color="#333")
    save(fig, "fig01_harp_flow.png")


# ---------- REAL 2: threshold sweep (values from logs/hybrid_sweep_summary.md) ----------
def fig_sweep():
    tau = [0.65, 0.50, 0.40, 0.30, 0.20]
    d_route = [0.782, 0.852, 0.930, 0.967, 0.992]
    d_err = [7 / 51, 19 / 68, 34 / 87, 38 / 96, 42 / 102]
    h_route = [0.467, 0.533, 0.600, 0.667, 0.700]
    h_err = [2 / 4, 3 / 6, 5 / 8, 5 / 10, 6 / 11]
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.1), sharey=True)
    for ax, r, e, title in [(axs[0], d_route, d_err, "Benchmark items (n = 243)"),
                            (axs[1], h_route, h_err, "Hand-written prompts (n = 30)")]:
        ax.plot(tau, r, "o-", color="#2a5bd7", label="routing accuracy")
        ax.plot(tau, e, "s--", color="#c0392b", label="HYBRID routes with a wrong S1 label")
        ax.set_xlabel("confidence threshold τ_c")
        ax.set_title(title, fontsize=9)
        ax.invert_xaxis()
        ax.set_ylim(0, 1.05)
        ax.grid(alpha=0.25)
    axs[0].set_ylabel("value")
    axs[0].legend(fontsize=7, loc="lower left", frameon=False)
    save(fig, "fig02_threshold_sweep.png")


# ---------- REAL 3: stand-in S1 accuracy by family (logs/v02_summary.md, label-only test rows) ----------
def fig_s1_family():
    fams = ["sentiment", "intent", "multihop", "nli", "factoid", "math"]
    acc = [0.97, 0.74, 0.57, 0.17, 0.17, 0.19]
    conf = [0.84, 0.75, 0.60, 0.51, 0.30, 0.26]
    n = [32, 31, 63, 41, 40, 36]
    fig, ax = plt.subplots(figsize=(6.4, 3.1))
    x = np.arange(len(fams))
    ax.bar(x, acc, color="#2a5bd7", width=0.55, label="accuracy")
    ax.scatter(x, conf, color="#d9822b", zorder=3, label="mean confidence")
    for i, (a, k) in enumerate(zip(acc, n)):
        ax.text(i, a + 0.03, f"{a:.2f}\nn={k}", ha="center", fontsize=7)
    ax.set_xticks(x)
    ax.set_xticklabels(fams)
    ax.set_ylim(0, 1.25)
    ax.set_ylabel("value")
    ax.legend(fontsize=7, frameon=False, loc="upper right", ncol=2)
    save(fig, "fig03_s1_family_accuracy.png")


# ---------- EXAMPLE 1: cost-quality frontier ----------
def fig_pareto():
    names = ["R0", "R1", "R3", "R4", "R5", "R6", "R7", "R8"]
    cost = np.array([80, 30, 60, 62, 58, 58, 25, 45])
    qual = np.array([0.82, 0.70, 0.74, 0.76, 0.75, 0.75, 0.62, 0.66])
    fig, ax = plt.subplots(figsize=(5.8, 3.8))
    ax.scatter(cost, qual, s=40, color="#2a5bd7")
    for n_, c, q in zip(names, cost, qual):
        ax.annotate(n_, (c, q), xytext=(4, 3), textcoords="offset points", fontsize=8)
    fr = [(25, 0.62), (58, 0.75), (80, 0.82)]
    ax.plot([f[0] for f in fr], [f[1] for f in fr], "--", color="#888", lw=1)
    ax.set_xlabel("cost per 1k decisions (illustrative units)")
    ax.set_ylabel("quality (illustrative)")
    ax.grid(alpha=0.25)
    banner(fig)
    fig.subplots_adjust(top=0.86)
    save(fig, "example01_cost_quality_frontier.png")


# ---------- EXAMPLE 2: feasibility violations and retry tax by router ----------
def fig_fvr():
    names = ["R0", "R1", "R3", "R4", "R5", "R6", "R7", "R8"]
    fvr = [0.00, 0.40, 0.30, 0.00, 0.00, 0.00, 0.00, 0.00]
    tax = [0, 25, 18, 0, 0, 0, 0, 0]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    x = np.arange(len(names))
    ax.bar(x - 0.2, fvr, 0.4, color="#c0392b", label="feasibility-violation rate")
    ax2 = ax.twinx()
    ax2.spines["right"].set_visible(True)
    ax2.bar(x + 0.2, tax, 0.4, color="#7a4fd1", alpha=0.7, label="retry tax (illustrative units)")
    ax.set_xticks(x)
    ax.set_xticklabels(names)
    ax.set_ylabel("violation rate")
    ax2.set_ylabel("retry tax")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=7, frameon=False, loc="upper right")
    banner(fig)
    fig.subplots_adjust(top=0.84)
    save(fig, "example02_violations_retry_tax.png")


# ---------- EXAMPLE 3: retry-tax decomposition ----------
def fig_waterfall():
    labels = ["S1 attempts", "Forced retry\non S2", "Deferral\nto S2", "Total"]
    vals = [4, 22, 18]
    fig, ax = plt.subplots(figsize=(5.8, 3.5))
    base = 0
    cols = ["#2a5bd7", "#c0392b", "#d9822b"]
    for i, v in enumerate(vals):
        ax.bar(i, v, bottom=base, color=cols[i])
        base += v
    ax.bar(3, base, color="#333")
    ax.set_xticks(range(4))
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("cost per 1k decisions (illustrative)")
    banner(fig)
    fig.subplots_adjust(top=0.84)
    save(fig, "example03_retry_tax_waterfall.png")


# ---------- EXAMPLE 4: fast-sufficiency map ----------
def fig_fast():
    fams = ["sentiment", "intent", "factoid", "nli", "multihop", "math"]
    M = np.array([[0.6, np.nan, np.nan], [0.5, np.nan, np.nan], [0.4, np.nan, np.nan],
                  [0.3, np.nan, np.nan], [0.4, 0.5, 0.3], [0.2, 0.3, 0.4]])
    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    im = ax.imshow(np.ma.masked_invalid(M), cmap="Blues", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(3))
    ax.set_xticklabels(["1", "2", "3"])
    ax.set_yticks(range(6))
    ax.set_yticklabels(fams)
    ax.set_xlabel("hop depth")
    fig.colorbar(im, ax=ax, label="ρ_ε (illustrative)")
    for i in range(6):
        for j in range(3):
            if not np.isnan(M[i, j]):
                ax.text(j, i, f"{M[i, j]:.2f}", ha="center", va="center", fontsize=7)
    banner(fig)
    fig.subplots_adjust(top=0.84)
    save(fig, "example04_fast_sufficiency_map.png")


# ---------- EXAMPLE 5: reliability diagram ----------
def fig_reliability():
    conf = np.linspace(0.05, 0.95, 10)
    acc = np.clip(conf - 0.03 + 0.04 * np.sin(conf * 9), 0, 1)
    fig, ax = plt.subplots(figsize=(4.4, 4.2))
    ax.plot([0, 1], [0, 1], ":", color="#888", label="perfect calibration")
    ax.plot(conf, acc, "o-", color="#2a5bd7", label="S1 (illustrative)")
    ax.set_xlabel("stated confidence")
    ax.set_ylabel("observed accuracy")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.legend(fontsize=7, frameon=False)
    ax.grid(alpha=0.25)
    banner(fig)
    fig.subplots_adjust(top=0.86)
    save(fig, "example05_reliability_diagram.png")


# ---------- EXAMPLE 6: latency ECDF ----------
def fig_latency():
    rng = np.random.default_rng(7)
    fig, ax = plt.subplots(figsize=(5.8, 3.5))
    for name, mu, sd, col in [("System 1 (typed)", 5.0, 0.4, "#1f8a55"),
                              ("System 2 (LLM)", 7.5, 0.6, "#7a4fd1"),
                              ("Adaptive router", 5.8, 0.7, "#d9822b")]:
        s = np.sort(rng.lognormal(mu, sd, 400))
        ax.plot(s, np.arange(1, len(s) + 1) / len(s), color=col, label=name)
    ax.set_xscale("log")
    ax.set_xlabel("latency, ms (illustrative, log scale)")
    ax.set_ylabel("cumulative share")
    ax.legend(fontsize=7, frameon=False)
    ax.grid(alpha=0.25)
    banner(fig)
    fig.subplots_adjust(top=0.86)
    save(fig, "example06_latency_ecdf.png")


# ---------- EXAMPLE 7: three-way comparison template ----------
def fig_three():
    systems = ["Jev-only", "LLM-only", "Adaptive"]
    metrics = ["accuracy", "cost (relative)", "latency (relative)"]
    vals = np.array([[0.70, 0.90, 0.85], [0.90, 1.00, 0.95], [0.20, 0.10, 0.30]])
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    x = np.arange(len(metrics))
    cols = ["#1f8a55", "#7a4fd1", "#d9822b"]
    for i, s in enumerate(systems):
        ax.bar(x + (i - 1) * 0.26, vals[:, i], 0.26, color=cols[i], label=s)
    ax.set_xticks(x)
    ax.set_xticklabels(metrics)
    ax.set_ylim(0, 1.2)
    ax.set_ylabel("value (illustrative)")
    ax.legend(fontsize=7, frameon=False, ncol=3, loc="upper right")
    banner(fig)
    fig.subplots_adjust(top=0.84)
    save(fig, "example07_three_way_comparison.png")


if __name__ == "__main__":
    fig_flow()
    fig_sweep()
    fig_s1_family()
    fig_pareto()
    fig_fvr()
    fig_waterfall()
    fig_fast()
    fig_reliability()
    fig_latency()
    fig_three()
    print(sorted(os.listdir(OUT)))
