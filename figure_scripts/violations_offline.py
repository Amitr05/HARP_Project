"""Feasibility-violation rate and retry tax on the test split, NO model calls.

Each test item is rendered under three paired contracts (label_only, label_rationale, free_form).
The typed stand-in cannot express the last two, so routing such a row to S1 is a feasibility violation.
Policies:
  R0 always-S2: no S1 routing, no violations.
  R1 always-S1: routes every row to S1.
  R5 confidence-only: routes to S1 when the item's label-only confidence >= 0.65 (no contract check).
  HARP: contract gate first; inadmissible rows go to S2 (no violation).

Retry tax: each violation is charged one S2 call. The S2 cost per call is ESTIMATED as the pilot's
mean cost per call on label-only prompts (no free-form S2 calls were run). This part is an estimate.
Output: logs/violations_offline_summary.md and a JSON with the per-policy numbers.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from adapters import InadmissibleContract  # noqa: E402
from llm_adapters import load_env  # noqa: E402
from run_v02 import load_items  # noqa: E402
from bench import render_paired  # noqa: E402
from real_figures import difficulty, TAU_D, TAU_C  # noqa: E402
from bench import Item, render_paired  # noqa: E402
import s1_v3 as S1V3  # noqa: E402
import clean_protocol as CP  # noqa: E402
import numpy as np  # noqa: E402

CONTRACTS = ["label_only", "label_rationale", "free_form"]
SUMMARY = os.path.join(HERE, "logs", "violations_offline_summary.md")
OUT_JSON = os.path.join(HERE, "logs", "violations_offline.json")


def main():
    load_env()
    # v3: clean protocol. Held-out = 243 test items; S1 = dev-selected, frozen, calibrated (s1_v3).
    held, dev, pool, _ = CP.build()
    frozen, _sel = S1V3.run_selection()
    pilot = [json.loads(l) for l in open(os.path.join(HERE, "logs", "pilot_live_log.jsonl"))]
    s2_cost_est = sum(r.get("cost_usd") or 0.0 for r in pilot if not r.get("error")) / \
        max(1, sum(1 for r in pilot if not r.get("error")))

    rows = []
    for fam in ["intent", "sentiment", "nli", "multihop", "factoid", "math"]:
        fr = [h for h in held if h["family"] == fam]
        if not fr:
            continue
        prompts = np.array([h["prompt"] for h in fr], dtype=object)
        preds, conf = frozen[fam].predict_with_conf(prompts)
        for h, c in zip(fr, conf):
            it = Item(id=h["id"], family=fam, prompt=h["prompt"], gold_label=h["gold_label"],
                      gold_text=h.get("gold_text", ""), label_space=h.get("label_space"),
                      hops=h.get("hops", 1), ambiguity=h.get("ambiguity", "low"),
                      knowledge=h.get("knowledge", "given"), oos=h.get("oos", False))
            views = render_paired(it)
            for name in CONTRACTS:
                c_v, gold = views[name]
                admissible = (name == "label_only")   # S1 is typed: label output only
                rows.append({"id": h["id"], "contract": name, "admissible": admissible,
                             "label_conf": float(c), "d": difficulty(it),
                             "s1_correct": admissible and str(preds[fr.index(h)]).upper() == str(gold).upper()})

    n = len(rows)
    policies = {
        "R0 always-S2": lambda r: "S2",
        "R1 always-S1": lambda r: "S1",
        "R5 confidence-only (fixed 0.65)": lambda r: "S1" if r["label_conf"] >= TAU_C else "S2",
        "HARP": lambda r: ("S1" if r["d"] <= TAU_D else "S2") if r["admissible"] else "S2",
    }
    res = {}
    for pname, fn in policies.items():
        viol = sum(1 for r in rows if fn(r) == "S1" and not r["admissible"])
        s1_routes = sum(1 for r in rows if fn(r) == "S1")
        res[pname] = {
            "violation_rate": viol / n,
            "violations": viol,
            "s1_routes": s1_routes,
            "retry_tax_per_1k_est": 1000 * viol * s2_cost_est / n,
        }

    out = {"rows": n, "s2_cost_per_call_est": s2_cost_est, "policies": res}
    json.dump(out, open(OUT_JSON, "w"), indent=1)
    lines = ["# Feasibility violations on the test split (no model calls)", "",
             f"Rows: {n} (243 items x 3 contracts). S2 cost per call (estimate, pilot mean): ${s2_cost_est:.6f}.",
             "", "| policy | violation rate | violations | rows to S1 | retry tax per 1k (USD, estimate) |",
             "|---|---|---|---|---|"]
    for pname, v in res.items():
        lines.append(f"| {pname} | {v['violation_rate']:.3f} | {v['violations']} | {v['s1_routes']} | "
                     f"{v['retry_tax_per_1k_est']:.5f} |")
    open(SUMMARY, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
