"""Hybrid composition on the test split, FREE Gemini tier only (cheap profile).

Rule (app design, Section 4.3 / 4.4): an explanation request on a closed decision in an S1 domain
(sentiment, intent, NLI) goes to HYBRID when the stand-in confidence is >= 0.65: S1 fixes the label,
S2 writes the explanation with that label fixed. Lower-confidence items are not hybrid.

Usage:
  python3 hybrid_free.py --count      # no model calls: how many items would be hybrid
  python3 hybrid_free.py --run N      # run at most N calls (stops at the quota guard)
Results: logs/hybrid_free_log.jsonl ; summary: logs/hybrid_free_summary.md
"""
import json
import os
import sys
import time
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import usage_guard as UG  # noqa: E402
from llm_adapters import load_env, build_s2  # noqa: E402
from run_v02 import load_items  # noqa: E402
from bench import render_paired  # noqa: E402
from real_figures import fit_stand_in, TAU_C  # noqa: E402

S1_DOMAINS = {"sentiment", "intent", "nli"}
LOG = os.path.join(HERE, "logs", "hybrid_free_log.jsonl")
SUMMARY = os.path.join(HERE, "logs", "hybrid_free_summary.md")


def hybrid_items():
    load_env()
    items, meta = load_items()
    test = [i for i in items if meta[i.id].get("split") == "test"]
    typed = fit_stand_in(items, meta)
    out = []
    for it in test:
        if it.family not in S1_DOMAINS:
            continue
        # S1 is a typed choice model: its label comes from the label-only contract (same item).
        contract, gold = render_paired(it)["label_only"]
        o = typed.predict(it, contract)
        if float(o.confidence or 0.0) >= TAU_C:
            out.append((it, (o.answer or "").strip(), gold, float(o.confidence)))
    return out


def explain_prompt(item, label):
    return (f"Input:\n{item.prompt}\n\nA decision has already been made: the label is \"{label}\". "
            f"Do not change the label. In one or two sentences, explain why the input fits this label.")


def count():
    hits = hybrid_items()
    fams = {}
    for it, *_ in hits:
        fams[it.family] = fams.get(it.family, 0) + 1
    print(f"hybrid items (S1 domain, conf >= {TAU_C}): {len(hits)}; by family: {fams}")
    print("remaining cheap calls today:", UG.remaining("gemini:gemini-3.1-flash-lite"))


def run(limit):
    s2 = build_s2("cheap")
    hits = hybrid_items()
    done = set()
    if os.path.exists(LOG):
        # rows with an error are NOT done: they are retried (each retry is one more counted call)
        done = {r["item_id"] for r in map(json.loads, open(LOG)) if r.get("item_id") and not r.get("error")}
    todo = [h for h in hits if h[0].id not in done][:limit]
    print(f"hybrid items: {len(hits)}, already logged: {len(done)}, running now: {len(todo)}", flush=True)
    with open(LOG, "a") as log:
        for n, (it, s1_label, gold, conf) in enumerate(todo, 1):
            row = {"item_id": it.id, "family": it.family, "gold": gold, "s1_label": s1_label,
                   "s1_conf": conf, "s1_correct": s1_label == gold,
                   "ts": datetime.now().isoformat(timespec="seconds")}
            body = {"model": s2.model, "messages": [{"role": "user",
                    "content": explain_prompt(it, s1_label)}], "temperature": 0.0}
            t0 = time.time()
            try:
                resp = s2._http(body)
                dt = (time.time() - t0) * 1000
                text = (resp["choices"][0]["message"]["content"] or "").strip()
                usage = resp.get("usage", {})
                tin = usage.get("prompt_tokens", 0)
                tout = usage.get("completion_tokens", 0)
                row.update({"explanation": text[:400], "latency_ms": round(dt, 1),
                            "cost_usd": tin * s2.price_in + tout * s2.price_out,
                            "usage": {"prompt_tokens": tin, "completion_tokens": tout}, "error": None})
            except UG.QuotaExceeded as e:
                row.update({"error": "QuotaExceeded", "detail": str(e)[:200]})
                log.write(json.dumps(row) + "\n")
                print("STOP: cap reached", flush=True)
                break
            except Exception as e:
                row.update({"error": type(e).__name__, "detail": str(e)[:200]})
            log.write(json.dumps(row) + "\n")
            log.flush()
            print(f"{n}/{len(todo)} {row.get('error') or 'ok'}", flush=True)
    summarise()


def summarise():
    last = {}
    for l in open(LOG):
        if l.strip():
            r = json.loads(l)
            if r.get("item_id"):
                last[r["item_id"]] = r  # last attempt per item wins
    rows = list(last.values())
    ok = [r for r in rows if not r.get("error")]
    lat = sorted(r["latency_ms"] for r in ok)
    lines = ["# Hybrid composition, free tier (cheap profile), test split", "",
             f"Hybrid items attempted: {len(rows)}; explanations returned: {len(ok)}; "
             f"failed: {len(rows) - len(ok)}.",
             f"S1 label accuracy on these items (decision part): "
             f"{sum(r['s1_correct'] for r in rows) / max(1, len(rows)):.3f} (n={len(rows)}).",
             f"Explanation latency p50 {sorted(lat)[len(lat)//2]:.0f} ms" if lat else "No successful explanations.",
             f"Explanation cost total ${sum(r['cost_usd'] for r in ok):.5f}.",
             "Explanation quality is not scored in this run (no rubric)."]
    open(SUMMARY, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    if "--count" in sys.argv:
        count()
    elif "--run" in sys.argv:
        run(int(sys.argv[sys.argv.index("--run") + 1]))
    else:
        print(__doc__)
