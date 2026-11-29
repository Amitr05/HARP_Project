"""Real Figure 10: hybrid composition on the 51 test items routed to hybrid (free tier, no new calls).

Systems on the same 51 items:
  S1-only : stand-in label (typed model). Cost = 0 API cost; latency = measured local predict time.
  S2-only : cheap-model label-only answer from the pilot log (logs/pilot_live_log.jsonl).
  Hybrid  : S1 label (fixed) + S2 explanation (logs/hybrid_free_log.jsonl).
Panels: (a) label accuracy, (b) cost per item, (c) latency per item.
Explanation availability (returned / attempted) is printed in the caption summary.
Writes figures/real_fig10_hybrid.png and logs/hybrid_free_summary.md (appends the table).
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from llm_adapters import load_env  # noqa: E402
from run_v02 import load_items  # noqa: E402
from bench import render_paired  # noqa: E402
from real_figures import fit_stand_in, TAU_C  # noqa: E402
from hybrid_free import hybrid_items, S1_DOMAINS  # noqa: E402

FIG = os.path.join(HERE, "..", "paper", "figures", "real_fig10_hybrid.png")
LOG_H = os.path.join(HERE, "logs", "hybrid_free_log.jsonl")
LOG_P = os.path.join(HERE, "logs", "pilot_live_log.jsonl")
SUM = os.path.join(HERE, "logs", "hybrid_free_summary.md")


def main():
    load_env()
    hits = hybrid_items()
    ids = [h[0].id for h in hits]
    s1_label = {h[0].id: h[1] for h in hits}
    gold = {h[0].id: h[2] for h in hits}

    # S1 latency: measured local predict time (median of 5 passes over the 51 items)
    items, meta = load_items()
    typed = fit_stand_in(items, meta)
    by_id = {it.id: it for it in items}
    times = []
    for _ in range(5):
        for i in ids:
            it = by_id[i]
            c, _g = render_paired(it)["label_only"]
            t0 = time.perf_counter()
            typed.predict(it, c)
            times.append((time.perf_counter() - t0) * 1000)
    s1_lat = float(np.median(times))

    pilot = {}
    for l in open(LOG_P):
        r = json.loads(l)
        if r["item_id"] in gold and not r.get("error"):
            pilot[r["item_id"]] = r
    hyb = {}
    for l in open(LOG_H):
        r = json.loads(l)
        hyb[r["item_id"]] = r  # last attempt wins
    ok_h = [hyb[i] for i in ids if i in hyb and not hyb[i].get("error")]
    attempted = len(ids)

    acc_s1 = np.mean([s1_label[i] == gold[i] for i in ids])
    acc_s2 = np.mean([pilot[i]["correct"] for i in ids if i in pilot])
    n_s2 = sum(1 for i in ids if i in pilot)
    cost_s2 = np.mean([pilot[i]["cost_usd"] or 0 for i in ids if i in pilot])
    lat_s2 = np.median([pilot[i]["latency_ms"] for i in ids if i in pilot])
    cost_h = sum(r["cost_usd"] for r in ok_h) / max(1, len(ok_h))
    lat_h = np.median([r["latency_ms"] for r in ok_h]) + s1_lat
    avail = len(ok_h) / attempted

    lines = ["", "## Figure 10 numbers (real, 51 hybrid items)", "",
             f"Items: {attempted}; explanations returned: {len(ok_h)} ({avail:.3f}); "
             f"S2-only label answers available from pilot: {n_s2}.",
             "",
             "| system | label accuracy | cost per item (USD) | latency per item (ms, median) |",
             "|---|---|---|---|",
             f"| S1-only (stand-in) | {acc_s1:.3f} | 0 (local) | {s1_lat:.3f} |",
             f"| S2-only (cheap LLM, label) | {acc_s2:.3f} | {cost_s2:.6f} | {lat_s2:.0f} |",
             f"| Hybrid (S1 label + S2 explanation) | {acc_s1:.3f} | {cost_h:.6f} | {lat_h:.0f} |",
             "",
             "Hybrid latency = S1 local time + S2 explanation latency; hybrid cost = explanation cost "
             "(S1 cost is 0). Explanation quality is not scored (no rubric), so the hybrid row shows "
             "the label of S1 and the availability of an explanation, not explanation quality."]
    txt = "\n".join(lines) + "\n"
    open(SUM, "a").write(txt)
    print(txt)

    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.8))
    names = ["S1-only", "S2-only", "Hybrid"]
    cols = ["#1f8a55", "#7a4fd1", "#d9822b"]
    for ax, vals, title, fmt in [
        (axes[0], [acc_s1, acc_s2, acc_s1], "Label accuracy", "{:.2f}"),
        (axes[1], [0.0, cost_s2 * 1e5, cost_h * 1e5], "Cost per item (x1e-5 USD)", "{:.2f}"),
        (axes[2], [s1_lat, lat_s2, lat_h], "Latency per item (ms)", "{:.0f}"),
    ]:
        b = ax.bar(names, vals, color=cols)
        ax.set_title(title, fontsize=8)
        ax.tick_params(labelsize=7)
        for rect, v in zip(b, vals):
            ax.text(rect.get_x() + rect.get_width() / 2, rect.get_height(), fmt.format(v),
                    ha="center", va="bottom", fontsize=6)
    axes[0].set_ylim(0, 1.05)
    fig.suptitle(f"Hybrid composition, 51 test items (free tier). Explanations returned: {len(ok_h)}/{attempted}",
                 fontsize=8)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(FIG, dpi=200)
    print("wrote", FIG)


if __name__ == "__main__":
    main()
