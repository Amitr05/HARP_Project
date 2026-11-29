"""Figures from real pipeline logs (fig plan: s1s2_benchmark_algorithm.md Part VI)."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from collections import defaultdict

import metrics as M


def fig_pareto(rows_a, out):
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    palette = [('tab:blue', 'o'), ('tab:green', 's'), ('tab:red', 'D'), ('tab:purple', '^'),
               ('tab:brown', 'v'), ('tab:pink', 'P')]
    style = {
        "MockS1": ("S1 (typed)",) + palette[0], "TrainedS1": ("S1 (typed)",) + palette[0],
        "MockLLM-cheap": ("S2-cheap",) + palette[1],
        "MockLLM-frontier": ("S2-frontier",) + palette[2],
        "Hybrid-H3": ("Hybrid H3",) + palette[3],
    }
    present = []
    seen = set()
    for r in rows_a:
        if r.mechanism not in seen:
            seen.add(r.mechanism); present.append(r.mechanism)
    for i, mech in enumerate(present):
        label, color, marker = style.get(mech, (mech,) + palette[i % len(palette)])
        rows = [r for r in rows_a if r.mechanism == mech]
        s = M.summarize(rows)
        ax.scatter(s["cost_per_1k_usd"], 100 * s["quality"], color=color, marker=marker,
                   s=120, label=label, edgecolors='white', zorder=3)
    # HARP router point (pass-B rows)
    ax.set_xscale('log')
    ax.set_xlabel('True cost (USD per 1,000 queries, log scale)')
    ax.set_ylabel('Quality (%)')
    ax.set_title('Fig 4 — Cost–quality Pareto (PILOT RUN, mock adapters)')
    ax.grid(True, alpha=0.3, which='both')
    ax.legend()
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)


def fig_retry_tax(rows_b, out):
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    routers = ["R3-difficulty-only", "HARP", "R0-always-S2"]
    names, nominals, taxes, trues = [], [], [], []
    for rn in routers:
        rb = [r for r in rows_b if r.router == rn]
        if not rb:
            continue
        s = M.summarize(rb)
        tax = 1000 * M.retry_tax(rb, 0.0836, 11000.0)
        names.append(rn)
        taxes.append(tax)
        trues.append(s["cost_per_1k_usd"])
        nominals.append(max(0.0, s["cost_per_1k_usd"] - tax))
    import numpy as np
    x = np.arange(len(names))
    ax.bar(x, nominals, 0.55, label='nominal cost', color='tab:gray')
    ax.bar(x, taxes, 0.55, bottom=nominals, label='retry tax (FVR)', color='tab:red')
    for i, (n, t, v) in enumerate(zip(nominals, taxes, trues)):
        ax.annotate(f'{v:.2f}', (i, v + 0.6), ha='center', fontsize=9, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=8.5)
    ax.set_ylabel('True cost (USD per 1,000 queries)')
    ax.set_title('Fig 14 — The feasibility-violation tax (PILOT RUN, mock adapters)')
    ax.legend()
    ax.grid(True, axis='y', alpha=0.3)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)


def fig_heatmap(rows_a, out):
    rho = M.rho_eps(rows_a, "TrainedS1", "MockLLM-frontier")
    families = sorted({f for f, _ in rho})
    hops = sorted({h for _, h in rho})
    Mx = [[rho.get((f, h), float('nan')) for h in hops] for f in families]
    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    im = ax.imshow(Mx, cmap='RdYlGn', vmin=0.0, vmax=1.0, aspect='auto')
    ax.set_xticks(range(len(hops)))
    ax.set_xticklabels([f"{h} hop" if h == 1 else f"{h} hops" for h in hops])
    ax.set_yticks(range(len(families)))
    ax.set_yticklabels(families)
    for i in range(len(families)):
        for j in range(len(hops)):
            v = Mx[i][j]
            if v == v:
                ax.text(j, i, f'{v:.2f}', ha='center', va='center', fontsize=9,
                        color='black' if v > 0.35 else 'white')
    cb = fig.colorbar(im, ax=ax, fraction=0.045)
    cb.set_label(r'$\rho_\varepsilon$ (S1 within $\varepsilon$=0.05 of S2)')
    ax.set_title('Fig 11 — Fast-sufficiency map (PILOT RUN, mock adapters)')
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    plt.close(fig)
