"""Collect cheap-model (S2) answers for the full v0.2 item set, under the usage guard.

- Calls ONLY the cheap Gemini profile (gemini-3.1-flash-lite). The frontier model and Jev are not touched.
- Test-split items first (needed for evaluation), then train-split items (needed for the
  difficulty model, which is trained on these answers; see README deviation note).
- Every answer is appended to logs/cheap_pass_a.jsonl immediately, so the run is resumable.
- When the daily cap is reached, the guard raises QuotaExceeded and this script stops cleanly.
  Run it again on another day and it continues where it left off.

Usage:  python3 collect_cheap.py            # run until done or daily cap reached
        python3 collect_cheap.py --status   # show progress only, no calls
"""
import json
import os
import sys
import time

import usage_guard as UG
from bench import render_paired
from llm_adapters import build_s2
from runner import quality_score
from adapters import validate, InadmissibleContract
from run_v02 import load_items

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "logs", "cheap_pass_a.jsonl")


def done_keys():
    keys = set()
    if os.path.exists(OUT):
        with open(OUT) as f:
            for line in f:
                try:
                    d = json.loads(line)
                    err = d.get("error", "")
                    if err == "" or err.startswith("inadmissible"):   # finished rows only
                        keys.add((d["item_id"], d["contract_type"]))
                except (ValueError, KeyError):
                    pass
    return keys


def main():
    items, meta = load_items()
    # test first, then train
    items = sorted(items, key=lambda it: 0 if meta[it.id].get("split") == "test" else 1)
    total = 3 * len(items)
    seen = done_keys()
    print(f"items {len(items)} x 3 contracts = {total} rows; already done {len(seen)}; "
          f"remaining {total - len(seen)}")
    if "--status" in sys.argv:
        print(UG.status_report())
        return

    cheap = build_s2("cheap")
    print(f"S2-cheap = {cheap.model} (live). Guard: {UG.used(f'gemini:{cheap.model}')} used today.")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    n_new = n_err = 0
    consec_err = 0
    MAX_CONSEC_ERR = 3   # server unhealthy: stop instead of burning the daily cap
    with open(OUT, "a") as out:
        for it in items:
            split = meta[it.id].get("split")
            for ctype, (contract, gold) in render_paired(it).items():
                if (it.id, ctype) in seen:
                    continue
                rec = {"item_id": it.id, "split": split, "family": it.family,
                       "contract_type": ctype, "hops": it.hops, "gold": gold}
                try:
                    o = cheap.predict(it, contract)
                    valid, parsed = validate(contract, o.answer)
                    rec.update(answer=str(o.answer)[:500], valid=bool(valid),
                               quality=round(quality_score(contract, parsed, gold) if valid else 0.0, 3),
                               confidence=o.confidence, latency_ms=o.latency_ms,
                               cost_usd=o.cost_usd, error="")
                    n_new += 1
                except UG.QuotaExceeded as e:
                    print(f"\nDAILY CAP REACHED — stopping cleanly. {e}")
                    print(f"collected this run: {n_new}; errors: {n_err}. Re-run on the next Pacific day.")
                    return
                except InadmissibleContract as e:
                    rec.update(answer="", valid=False, quality=0.0, confidence=None,
                               latency_ms=0.0, cost_usd=0.0, error=f"inadmissible: {e}")
                except Exception as e:  # network / HTTP after 3 guarded attempts
                    n_err += 1
                    consec_err += 1
                    rec.update(answer="", valid=False, quality=0.0, confidence=None,
                               latency_ms=0.0, cost_usd=0.0, error=f"{type(e).__name__}: {str(e)[:200]}")
                if rec["error"] == "" or rec["error"].startswith("inadmissible"):
                    consec_err = 0
                if consec_err >= MAX_CONSEC_ERR:
                    print(f"\nSTOPPING: {consec_err} failures in a row (server errors). "
                          f"Failed rows are not saved; they will be retried later.")
                    return
                out.write(json.dumps(rec) + "\n")
                out.flush()
                if (n_new + n_err) % 25 == 0:
                    print(f"  progress: +{n_new} ok, {n_err} errors; {[l for l in UG.status_report().splitlines() if 'flash-lite' in l][0].strip()}", flush=True)
    print(f"ALL ROWS DONE. +{n_new} ok, {n_err} errors.")


if __name__ == "__main__":
    main()
