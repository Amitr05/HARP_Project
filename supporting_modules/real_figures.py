"""Real-data evaluation on the 243 TEST items, no new model calls.

  S1 = TrainedS1 + TrainedMCQ stand-in (trained on the TRAIN split, same recipe as run_v02.py).
       NOT Jev. Jev is not measured here.
  S2 = Gemini cheap profile (gemini-3.1-flash-lite), label_only contract, read from
       logs/pilot_live_log.jsonl. Failed calls (HTTP 503) count as wrong and cost nothing.

Routers compared (label_only contract, so every item is admissible):
  R0 always-S2, R1 always-S1, HARP (difficulty gate d-hat <= 0.45), R5 confidence-only (tau 0.65).
Hybrid is NOT included: it needs S2 answers with the S1 label fixed, which were not run.

Writes figures/real_*.png into /home/user/paper/figures/ and logs/real_eval_summary.md.
"""
import json
import math
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from llm_adapters import load_env  # noqa: E402
from run_v02 import load_items, TypedS1, SEMANTIC, MCQ_FAM  # noqa: E402
from textmodel import TrainedS1, TrainedMCQ  # noqa: E402
from bench import render_paired  # noqa: E402

FIG_DIR = "/home/user/paper/figures"
SUMMARY = os.path.join(HERE, "logs", "real_eval_summary.md")
PILOT = os.path.join(HERE, "logs", "pilot_live_log.jsonl")
TAU_D, TAU_C = 0.45, 0.65
JEV_PRICE_PER_TOKEN = 0.042 / 1e6   # Jev list price, vendor-stated (jev-ai.pro); NOT measured


def jev_est_cost(it, contract):
    """Estimated Jev input cost: ~4 characters per token over prompt + label list."""
    toks = (len(it.prompt) + len(" ".join(contract.label_space or []))) / 4
    return toks * JEV_PRICE_PER_TOKEN


class _PoolItem:
    def __init__(self, prompt, gold_label, family):
        self.prompt, self.gold_label, self.family = prompt, gold_label, family


def difficulty(it):
    """d-hat from harp.py (router_eval): hops, ambiguity, knowledge, prompt length."""
    d = 0.18 * it.hops + 0.20 * (it.ambiguity == "high") \
        + 0.15 * (it.knowledge == "external") + 0.10 * (it.prompt_tokens() > 200)
    return round(min(1.0, d), 3)


def fit_stand_in(items, meta):
    train = [i for i in items if meta[i.id].get("split") == "train"]
    pool = []
    pool_path = os.path.join(HERE, "data", "train_pool.jsonl")
    if os.path.exists(pool_path):
        with open(pool_path) as f:
            for line in f:
                d = json.loads(line)
                pool.append(_PoolItem(d["prompt"], d["gold_label"], d["family"]))
    allowed = set()
    for i in train:
        if i.family == "intent" and i.label_space:
            allowed.update(i.label_space)
    sem_train = [i for i in train if i.family in SEMANTIC]
    for p in pool:
        if p.family in ("intent", "sentiment", "nli"):
            if p.family == "intent" and allowed and p.gold_label not in allowed:
                continue
            sem_train.append(p)
    multi = TrainedS1().fit(sem_train)
    mcq = TrainedMCQ().fit([i for i in train if i.family in MCQ_FAM])
    return TypedS1(multi, mcq)


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(q * (len(xs) - 1))))]


def main():
    load_env()
    items, meta = load_items()
    test = [i for i in items if meta[i.id].get("split") == "test"]
    typed = fit_stand_in(items, meta)

    s2 = {}
    for line in open(PILOT):
        r = json.loads(line)
        s2[r["item_id"]] = r

    rows = []
    for it in test:
        contract, gold = render_paired(it)["label_only"]
        t0 = time.perf_counter()
        o = typed.predict(it, contract)
        wall_ms = (time.perf_counter() - t0) * 1000
        s1_ans = (o.answer or "").strip()
        r2 = s2.get(it.id, {})
        s2_ok = not r2.get("error")
        rows.append({
            "id": it.id, "family": it.family, "gold": gold,
            "s1_correct": s1_ans == gold, "s1_conf": float(o.confidence or 0.0),
            "s1_cost": jev_est_cost(it, contract), "s1_lat": wall_ms,
            "s2_ok": s2_ok, "s2_correct": bool(r2.get("correct")) and s2_ok,
            "s2_cost": float(r2.get("cost_usd") or 0.0) if s2_ok else 0.0,
            "s2_lat": float(r2.get("latency_ms") or 0.0) if s2_ok else None,
            "d": difficulty(it),
        })

    routers = {
        "R0 always-S2": lambda r: "S2",
        "R1 always-S1": lambda r: "S1",
        "HARP (d-hat gate)": lambda r: "S1" if r["d"] <= TAU_D else "S2",
        "R5 confidence-only": lambda r: "S1" if r["s1_conf"] >= TAU_C else "S2",
    }
    res = {}
    for name, fn in routers.items():
        q, c, lat, s2_fail, s1_share = [], [], [], 0, 0
        for r in rows:
            route = fn(r)
            if route == "S1":
                s1_share += 1
                q.append(r["s1_correct"])
                c.append(r["s1_cost"])
                lat.append(r["s1_lat"])
            else:
                if not r["s2_ok"]:
                    s2_fail += 1
                q.append(r["s2_correct"])
                c.append(r["s2_cost"])
                if r["s2_lat"] is not None:
                    lat.append(r["s2_lat"])
        n = len(rows)
        res[name] = {
            "acc": sum(q) / n, "cost_per_1k": 1000 * sum(c) / n,
            "lat_p50": statistics.median(lat), "lat_p95": pct(lat, 0.95),
            "s2_fail": s2_fail, "s1_share": s1_share / n,
            "s1_cost_part": 1000 * sum(r["s1_cost"] for r, rt in zip(rows, [fn(r) for r in rows]) if rt == "S1") / n,
        }
        res[name]["s2_cost_part"] = res[name]["cost_per_1k"] - res[name]["s1_cost_part"]

    # reliability of the stand-in confidence (8 equal-width bins)
    bins = []
    for b in range(8):
        lo, hi = b / 8, (b + 1) / 8
        sel = [r for r in rows if lo <= r["s1_conf"] < hi or (b == 7 and r["s1_conf"] == 1.0)]
        if sel:
            bins.append((sum(r["s1_conf"] for r in sel) / len(sel),
                         sum(r["s1_correct"] for r in sel) / len(sel), len(sel)))
    n = len(rows)
    ece = sum(cnt / n * abs(conf - acc) for conf, acc, cnt in bins)

    os.makedirs(FIG_DIR, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "figure.dpi": 100, "savefig.dpi": 200})

    # --- Fig 8 replacement: reliability diagram (stand-in S1, test split)
    fig, ax = plt.subplots(figsize=(4.2, 3.6))
    ax.plot([0, 1], [0, 1], ls="--", c="grey", lw=1, label="perfect calibration")
    ax.scatter([b[0] for b in bins], [b[1] for b in bins],
               s=[max(20, b[2] / 2) for b in bins], c="#1f5fa8", zorder=3,
               label="stand-in S1 (bin mean)")
    for conf, acc, cnt in bins:
        ax.annotate(f"n={cnt}", (conf, acc), textcoords="offset points", xytext=(4, -10), fontsize=7)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.set_xlabel("stated confidence")
    ax.set_ylabel("observed accuracy")
    ax.set_title(f"Stand-in S1 reliability, test split (ECE {ece:.3f})", fontsize=9)
    ax.legend(fontsize=7, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "real_fig08_reliability.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # --- Fig 4 replacement: cost-quality frontier (real cost, real accuracy)
    fig, ax = plt.subplots(figsize=(4.6, 3.6))
    for name, v in res.items():
        ax.scatter(v["cost_per_1k"], v["acc"], s=40, zorder=3)
        ax.annotate(name, (v["cost_per_1k"], v["acc"]), textcoords="offset points",
                    xytext=(5, 4), fontsize=7)
    ax.set_xlabel("cost per 1k decisions (USD)")
    ax.set_ylabel("accuracy (exact label match)")
    ax.set_title("Cost-quality, test split, label-only contract (hybrid not measured)", fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "real_fig04_cost_quality.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # --- Fig 6 replacement: cost decomposition (stacked by mechanism)
    names = list(res)
    fig, ax = plt.subplots(figsize=(4.6, 3.4))
    s1p = [res[n_]["s1_cost_part"] for n_ in names]
    s2p = [res[n_]["s2_cost_part"] for n_ in names]
    ax.bar(names, s1p, label="S1 stand-in (Jev list-price estimate)", color="#8fbf8f")
    ax.bar(names, s2p, bottom=s1p, label="S2 cheap (token cost, configured price)", color="#b0a0d0")
    ax.set_ylabel("cost per 1k decisions (USD)")
    ax.tick_params(axis="x", labelrotation=20, labelsize=7)
    ax.legend(fontsize=6.5)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "real_fig06_cost_decomposition.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # --- Fig 9 replacement: latency ECDF (real S2 latency; stand-in S1 latency)
    s2_lat = sorted(r["s2_lat"] for r in rows if r["s2_lat"] is not None)
    s1_lat = sorted(r["s1_lat"] for r in rows)
    fig, ax = plt.subplots(figsize=(4.6, 3.4))
    for xs, lab, col in [(s2_lat, f"S2 cheap, real calls (n={len(s2_lat)})", "#b0a0d0"),
                         (s1_lat, f"S1 stand-in, measured local compute (n={len(s1_lat)})", "#8fbf8f")]:
        if xs:
            ax.step(xs, [(i + 1) / len(xs) for i in range(len(xs))], where="post", label=lab, color=col)
    ax.set_xscale("log")
    ax.set_xlabel("latency, ms (log scale)")
    ax.set_ylabel("cumulative share")
    ax.legend(fontsize=7)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "real_fig09_latency_ecdf.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # --- summary
    lines = [
        "# Real evaluation on the test split (no new model calls)",
        "",
        f"Items: {n} test. S1 = TrainedS1/TrainedMCQ stand-in (NOT Jev). "
        f"S2 = Gemini cheap profile, label_only, from the live pilot ({len(s2_lat)} successful calls).",
        "Failed S2 calls count as wrong with zero cost. Hybrid is not measured.",
        "S1 cost = Jev vendor list price x estimated tokens (not measured). S1 latency = measured local compute time of the stand-in.",
        "",
        "| router | accuracy | cost / 1k (USD) | S1 share | S2 failures | latency p50 / p95 (ms) |",
        "|---|---|---|---|---|---|",
    ]
    for name, v in res.items():
        lines.append(f"| {name} | {v['acc']:.3f} | {v['cost_per_1k']:.4f} | {v['s1_share']:.3f} | "
                     f"{v['s2_fail']} | {v['lat_p50']:.0f} / {v['lat_p95']:.0f} |")
    lines += ["", f"Stand-in reliability: ECE {ece:.3f}; bins (conf, acc, n): "
              + "; ".join(f"({c:.2f}, {a:.2f}, {k})" for c, a, k in bins), ""]
    with open(SUMMARY, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return rows, res


if __name__ == "__main__":
    main()
