"""Figure suite (Figs 5-28 of the plan, data-driven subset) from real logs."""
import os
from collections import defaultdict

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import metrics as M
from runner import received_rows

S1 = "TrainedS1"


def _save(fig, outdir, name):
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, name), dpi=180)
    plt.close(fig)


def suite(rows_a, rows_b, test_ids, outdir):
    A = [r for r in rows_a if r.item_id in test_ids]
    mechs = ["TrainedS1", "MockLLM-cheap", "MockLLM-frontier", "Hybrid-H3"]
    colors = {"TrainedS1": 'tab:blue', "MockLLM-cheap": 'tab:green',
              "MockLLM-frontier": 'tab:red', "Hybrid-H3": 'tab:purple'}

    # Fig 5: quality per family per mechanism
    fams = sorted({r.family for r in A})
    fig, ax = plt.subplots(figsize=(8, 4.4))
    width = 0.2
    for k, m in enumerate(mechs):
        vals = []
        for f in fams:
            rows = [r for r in A if r.mechanism == m and r.family == f]
            vals.append(sum(r.quality for r in rows) / max(1, len(rows)))
        ax.bar([i + k * width for i in range(len(fams))], vals, width, label=m, color=colors[m])
    ax.set_xticks([i + 1.5 * width for i in range(len(fams))])
    ax.set_xticklabels(fams, fontsize=8)
    ax.set_ylabel('Quality')
    ax.set_title('Fig 5 — Quality by task family (test split)')
    ax.legend(fontsize=7)
    ax.grid(True, axis='y', alpha=0.3)
    _save(fig, outdir, "fig05_quality_by_family.png")

    # Fig 6: cost per family per mechanism
    fig, ax = plt.subplots(figsize=(8, 4.4))
    for k, m in enumerate(mechs):
        vals = []
        for f in fams:
            rows = [r for r in A if r.mechanism == m and r.family == f]
            vals.append(1000 * sum(r.cost_usd for r in rows) / max(1, len(rows)))
        ax.bar([i + k * width for i in range(len(fams))], vals, width, label=m, color=colors[m])
    ax.set_xticks([i + 1.5 * width for i in range(len(fams))])
    ax.set_xticklabels(fams, fontsize=8)
    ax.set_yscale('log')
    ax.set_ylabel('Cost (USD / 1k, log)')
    ax.set_title('Fig 6 — Cost by task family')
    ax.legend(fontsize=7)
    ax.grid(True, axis='y', alpha=0.3, which='both')
    _save(fig, outdir, "fig06_cost_by_family.png")

    # Fig 7: latency ECDF
    fig, ax = plt.subplots(figsize=(7, 4.4))
    for m in mechs:
        lats = sorted(r.latency_ms for r in A if r.mechanism == m)
        if not lats:
            continue
        y = [i / len(lats) for i in range(1, len(lats) + 1)]
        ax.plot(lats, y, label=m, color=colors[m])
    ax.set_xscale('log')
    ax.set_xlabel('Latency (ms, log)')
    ax.set_ylabel('ECDF')
    ax.set_title('Fig 7 — Latency distribution')
    ax.legend(fontsize=7)
    ax.grid(True, alpha=0.3, which='both')
    _save(fig, outdir, "fig07_latency_ecdf.png")

    # Fig 10: FVR per router (incl. per-contract for difficulty-only)
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    routers = sorted({r.router for r in rows_b})
    fvrs = [M.fvr([r for r in rows_b if r.router == rn and r.item_id in test_ids]) for rn in routers]
    ax.barh(routers, fvrs, color=['tab:red' if v > 0 else 'tab:blue' for v in fvrs])
    for i, v in enumerate(fvrs):
        ax.text(v + 0.01, i, f"{v:.2f}", va='center', fontsize=8)
    ax.set_xlabel('Feasibility-violation rate (FVR)')
    ax.set_title('Fig 10 — FVR by router (test split)')
    ax.set_xlim(0, 1.05)
    ax.grid(True, axis='x', alpha=0.3)
    _save(fig, outdir, "fig10_fvr_by_router.png")

    # Fig 12: cost-quality scatter of routers
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    for rn in routers:
        rb = [r for r in rows_b if r.router == rn and r.item_id in test_ids]
        if not rb:
            continue
        s = M.summarize(received_rows(rb))
        s["cost_per_1k_usd"] = M.summarize(rb)["cost_per_1k_usd"]
        ax.scatter(s["cost_per_1k_usd"], s["quality"], s=110, label=rn)
        ax.annotate(rn, (s["cost_per_1k_usd"], s["quality"]), fontsize=7,
                    xytext=(5, 4), textcoords='offset points')
    ax.set_xlabel('True cost (USD / 1k)')
    ax.set_ylabel('Quality')
    ax.set_title('Fig 12 — Routers on the cost–quality plane (test split)')
    ax.grid(True, alpha=0.3)
    _save(fig, outdir, "fig12_router_plane.png")

    # Fig 13: routing accuracy + regret
    oracle = M.oracle_routes(A)
    akey = {(r.item_id, r.contract_type, r.mechanism): r for r in rows_a}
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ras, regs = [], []
    for rn in routers:
        rb = [r for r in rows_b if r.router == rn and r.item_id in test_ids]
        ras.append(M.routing_accuracy(rb, oracle))
        regs.append(M.regret(rb, oracle, akey))
    x = range(len(routers))
    ax.bar([i - 0.2 for i in x], ras, 0.4, label='routing accuracy', color='tab:blue')
    ax.bar([i + 0.2 for i in x], [1 - min(1, max(0, r)) for r in regs], 0.4,
           label='1 - regret (clipped)', color='tab:orange')
    ax.set_xticks(list(x))
    ax.set_xticklabels(routers, rotation=35, ha='right', fontsize=7)
    ax.set_title('Fig 13 — Routing accuracy and regret vs oracle')
    ax.legend(fontsize=8)
    ax.grid(True, axis='y', alpha=0.3)
    _save(fig, outdir, "fig13_routing_acc_regret.png")

    # Fig 16: paired-contract effect per mechanism
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ctypes = ["label_only", "label_rationale", "free_form"]
    for m in mechs:
        vals = []
        for ct in ctypes:
            rows = [r for r in A if r.mechanism == m and r.contract_type == ct]
            vals.append(sum(r.quality for r in rows) / max(1, len(rows)))
        ax.plot(ctypes, vals, marker='o', label=m, color=colors[m])
    ax.set_ylabel('Quality')
    ax.set_title('Fig 16 — Paired contracts: same items, three output contracts')
    ax.legend(fontsize=7)
    ax.grid(True, alpha=0.3)
    _save(fig, outdir, "fig16_paired_contracts.png")

    # Fig 17: reliability diagram (TrainedS1)
    pts = [(r.confidence, r.quality) for r in A
           if r.mechanism == S1 and r.confidence is not None and r.valid]
    if pts:
        fig, ax = plt.subplots(figsize=(5.6, 5.2))
        bins = 8
        xs, ys = [], []
        for b in range(bins):
            lo, hi = b / bins, (b + 1) / bins
            grp = [(c, q) for c, q in pts if lo <= c < hi or (b == bins - 1 and c == 1.0)]
            if grp:
                xs.append(sum(c for c, _ in grp) / len(grp))
                ys.append(sum(q for _, q in grp) / len(grp))
        ax.plot([0, 1], [0, 1], '--', color='gray', label='perfect calibration')
        ax.plot(xs, ys, 'o-', color='tab:blue', label='TrainedS1')
        ax.set_xlabel('Confidence')
        ax.set_ylabel('Empirical accuracy')
        ax.set_title(f'Fig 17 — Reliability (ECE={M.ece(A, S1):.3f})')
        ax.legend()
        ax.grid(True, alpha=0.3)
        _save(fig, outdir, "fig17_reliability.png")

    # Fig 18: failure taxonomy per mechanism
    classes = ["F1", "F2"]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for k, m in enumerate(mechs):
        rows = [r for r in A if r.mechanism == m]
        n = max(1, len(rows))
        f1 = sum(1 for r in rows if r.failure_class == "F1") / n
        f2 = sum(1 for r in rows if r.failure_class == "F2") / n
        ok = 1 - f1 - f2
        ax.bar(k, ok, 0.55, color='tab:green', label='success' if k == 0 else None)
        ax.bar(k, f1, 0.55, bottom=ok, color='tab:red', label='F1 inadmissible' if k == 0 else None)
        ax.bar(k, f2, 0.55, bottom=ok + f1, color='tab:orange', label='F2 wrong' if k == 0 else None)
    ax.set_xticks(range(len(mechs)))
    ax.set_xticklabels(mechs, fontsize=8)
    ax.set_ylabel('Share of rows')
    ax.set_title('Fig 18 — Failure taxonomy (mechanisms, test split)')
    ax.legend(fontsize=8)
    _save(fig, outdir, "fig18_failure_taxonomy.png")

    # Fig 20: win-rate matrix vs frontier
    fig, ax = plt.subplots(figsize=(6.4, 5.2))
    n = len(mechs)
    W = [[0.0] * n for _ in range(n)]
    for i, a in enumerate(mechs):
        for j, b in enumerate(mechs):
            qa = {(r.item_id, r.contract_type): r.quality for r in A if r.mechanism == a}
            qb = {(r.item_id, r.contract_type): r.quality for r in A if r.mechanism == b}
            keys = set(qa) & set(qb)
            W[i][j] = sum(1 for k in keys if qa[k] > qb[k]) / max(1, len(keys))
    im = ax.imshow(W, cmap='RdYlGn', vmin=0, vmax=1)
    ax.set_xticks(range(n)); ax.set_xticklabels(mechs, rotation=35, ha='right', fontsize=7)
    ax.set_yticks(range(n)); ax.set_yticklabels(mechs, fontsize=7)
    for i in range(n):
        for j in range(n):
            ax.text(j, i, f"{W[i][j]:.2f}", ha='center', va='center', fontsize=7)
    fig.colorbar(im, ax=ax, fraction=0.045)
    ax.set_title('Fig 20 — Win-rate matrix (row beats column)')
    _save(fig, outdir, "fig20_winrate.png")
