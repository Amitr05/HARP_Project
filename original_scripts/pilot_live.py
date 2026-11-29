"""Live pilot: Gemini cheap profile (S2) on the 243 TEST items, label_only contract.

Scope (user decision, 2026-10-28): pilot first, Gemini free tier, existing test split.
Jev is NOT called here: Jev takes one prompt per call, so 243 items need 243 calls,
far above the 10-call lifetime cap (see usage_limits.md).
Every request is reserved in logs/usage_ledger.jsonl by usage_guard before it is sent.
Results: logs/pilot_live_log.jsonl (one row per item) and logs/pilot_live_summary.md.
"""
import json
import os
import re
import statistics
import sys
import time
from collections import Counter
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import usage_guard as UG  # noqa: E402
from llm_adapters import load_env, build_s2  # noqa: E402
from run_v02 import load_items  # noqa: E402
from bench import render_paired  # noqa: E402

LOG = os.path.join(HERE, "logs", "pilot_live_log.jsonl")
SUMMARY = os.path.join(HERE, "logs", "pilot_live_summary.md")


def parse_label(answer, labels):
    """Return the label(s) that appear as whole tokens in the answer."""
    a = answer.lower()
    hits = []
    for lab in labels:
        if re.search(r"(?<![a-z_])" + re.escape(lab.lower()) + r"(?![a-z_])", a):
            hits.append(lab)
    return hits


def main():
    load_env()
    items, meta = load_items()
    test = [it for it in items if meta[it.id].get("split") == "test"]
    print(f"test items: {len(test)}")
    s2 = build_s2("cheap")
    print("S2 model:", s2.model)

    done = set()
    if os.path.exists(LOG):
        with open(LOG) as f:
            done = {json.loads(l)["item_id"] for l in f if l.strip()}
    todo = [it for it in test if it.id not in done]
    print(f"already logged: {len(done)}; to run: {len(todo)}")

    t_start = time.time()
    with open(LOG, "a") as log:
        for n, it in enumerate(todo, 1):
            contract, gold = render_paired(it)["label_only"]
            row = {"item_id": it.id, "family": it.family, "gold": gold,
                   "ts": datetime.now().isoformat(timespec="seconds")}
            try:
                out = s2.predict(it, contract)
                hits = parse_label(out.answer, it.label_space or [])
                row.update({
                    "answer": out.answer[:300],
                    "hits": hits,
                    "correct": hits == [gold],
                    "unparsed": len(hits) == 0,
                    "latency_ms": round(out.latency_ms, 1),
                    "cost_usd": out.cost_usd,
                    "usage": out.meta.get("usage"),
                    "error": None,
                })
            except UG.QuotaExceeded as e:
                row.update({"error": "QuotaExceeded", "detail": str(e)[:200]})
                log.write(json.dumps(row) + "\n")
                print("STOP: quota cap reached:", e)
                break
            except Exception as e:  # HTTP/network failures are logged, not hidden
                row.update({"error": type(e).__name__, "detail": str(e)[:200]})
            log.write(json.dumps(row) + "\n")
            log.flush()
            if n % 25 == 0:
                print(f"{n}/{len(todo)} done, {time.time() - t_start:.0f}s elapsed", flush=True)

    summarise()


def summarise():
    rows = [json.loads(l) for l in open(LOG) if l.strip()]
    ok = [r for r in rows if not r.get("error")]
    errs = Counter(r["error"] for r in rows if r.get("error"))
    lat = sorted(r["latency_ms"] for r in ok)
    lines = [
        "# Live pilot summary (Gemini cheap profile, label_only, test split)",
        "",
        f"Attempts logged: {len(rows)}. Successful answers: {len(ok)}. Errors: {sum(errs.values())}.",
        f"Error types: {dict(errs) if errs else 'none'}.",
        "",
    ]
    if ok:
        acc = sum(r["correct"] for r in ok) / len(ok)
        unp = sum(r["unparsed"] for r in ok) / len(ok)
        p50 = statistics.median(lat)
        p95 = lat[min(len(lat) - 1, int(round(0.95 * (len(lat) - 1))))]
        cost = sum(r["cost_usd"] for r in ok)
        lines += [
            f"- Accuracy on successful answers: {acc:.3f} (n={len(ok)}).",
            f"- Unparsed answers (no label found): {unp:.3f}.",
            f"- Latency p50 {p50:.0f} ms, p95 {p95:.0f} ms (successful calls only).",
            f"- Estimated cost: ${cost:.4f} total for {len(ok)} calls.",
            "",
            "## By family (successful answers)",
            "",
            "| family | n | accuracy |",
            "|---|---|---|",
        ]
        for fam in sorted({r["family"] for r in ok}):
            sub = [r for r in ok if r["family"] == fam]
            lines.append(f"| {fam} | {len(sub)} | {sum(r['correct'] for r in sub) / len(sub):.3f} |")
    lines += ["", "Test split was used for threshold tuning earlier; treat as pilot evidence only."]
    with open(SUMMARY, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    if "--summary" in sys.argv:
        summarise()
    else:
        main()
