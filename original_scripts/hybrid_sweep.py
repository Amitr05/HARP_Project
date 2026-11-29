"""Confidence-threshold sweep for the v3 hybrid (domain gate). Offline, no model calls.

CAUTION: this sweep runs on the same test set used for the v2/v3 comparison, so it is
EXPLORATORY. Any threshold picked from it must be re-checked on fresh data before it is
reported as a result. The sweep shows the trade-off curve, not a validated setting.
"""
import os
from hybrid_test import build_s1, dataset_hybrid_rows, hand_rows, admissible_dec
from bench import admissible
from hybrid import route_hybrid_v3
from adapters import InadmissibleContract
from harp import TAU_D

TAUS = [0.65, 0.50, 0.40, 0.30, 0.20]
ROOT = os.path.dirname(os.path.abspath(__file__))


def main():
    items, meta, typed = build_s1()
    rows = dataset_hybrid_rows(items, meta) + hand_rows()
    for r in rows:
        it, c = r["item"], r["contract"]
        dec, _ = c.decompose()
        r["conf"], r["s1_label"] = None, None
        if admissible_dec(dec, it):
            try:
                o = typed.predict(it, dec)
                r["conf"], r["s1_label"] = o.confidence, o.answer
            except InadmissibleContract:
                pass

    out = ["# Hybrid v3 threshold sweep (EXPLORATORY: same test set as v2/v3)\n",
           "Columns: HYBRID routes; correct hybrid routes (label HYBRID); wrong hybrid routes "
           "(label not HYBRID); hybrid routes where S1's label is wrong (accepted errors); "
           "routing accuracy.\n"]
    for src in ("dataset", "handwritten"):
        sub = [r for r in rows if r["source"] == src]
        out.append(f"\n## {src} (n={len(sub)})\n")
        out.append("| tau_c | HYBRID routes | correct | wrong route | accepted S1 errors | routing acc |")
        out.append("|---|---|---|---|---|---|")
        for t in TAUS:
            preds = [route_hybrid_v3(r["item"], r["contract"], r["conf"], TAU_D, t) for r in sub]
            hyb = [(r, p) for r, p in zip(sub, preds) if p == "HYBRID"]
            correct = sum(1 for r, _ in hyb if r["label"] == "HYBRID")
            wrong = len(hyb) - correct
            acc = sum(p == r["label"] for r, p in zip(sub, preds)) / len(sub)
            gold_hyb = [r for r, _ in hyb if r.get("gold")]
            accepted_err = sum(1 for r in gold_hyb if r["s1_label"] != r["gold"])
            out.append(f"| {t:.2f} | {len(hyb)} | {correct} | {wrong} | {accepted_err} of {len(gold_hyb)} | {acc:.3f} |")
    txt = "\n".join(out)
    with open(os.path.join(ROOT, "logs", "hybrid_sweep_summary.md"), "w") as f:
        f.write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
