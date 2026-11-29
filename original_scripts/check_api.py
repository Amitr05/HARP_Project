#!/usr/bin/env python3
"""One-command API health check. Run BEFORE the live benchmark.

  python3 check_api.py          # check whatever keys are configured
  python3 check_api.py --est    # also print a cost estimate for a full run

It makes ONE tiny call per configured endpoint (costs fractions of a cent),
prints model availability, and tells you exactly what is missing if anything.
"""
import sys
import os

from llm_adapters import load_env, build_s2, OpenAICompatLLM, JevAdapter, APINotConfigured, PROFILES

FULL_RUN_CALLS = 7000     # ~3,405 decisions x 2 S2 profiles + hybrid parts
AVG_TOK_IN, AVG_TOK_OUT = 500, 120


def check_s2(profile, est):
    try:
        m = build_s2(profile)
    except APINotConfigured as e:
        print(f"[{profile}] NOT CONFIGURED — {e}")
        return False
    try:
        out = m.predict(_tiny_item(), _tiny_contract())
        print(f"[{profile}] OK — model={m.model}  "
              f"answer={out.answer[:40]!r}  latency={out.latency_ms:.0f}ms  "
              f"cost=${out.cost_usd:.6f}")
        if est:
            full = FULL_RUN_CALLS / 2 * (AVG_TOK_IN * m.price_in + AVG_TOK_OUT * m.price_out)
            print(f"[{profile}] est. full-run cost (~{FULL_RUN_CALLS//2} calls): ${full:.2f}")
        return True
    except Exception as e:
        print(f"[{profile}] FAILED — {type(e).__name__}: {e}")
        return False


def _tiny_item():
    from bench import Item
    return Item(id="check_api", family="sentiment", prompt="I love this product!",
                gold_label="positive", gold_text="", label_space=["positive", "negative"],
                hops=1, ambiguity="low", knowledge="given", oos=False)


def _tiny_contract():
    from bench import Contract
    return Contract("choice", ["positive", "negative"])


def main():
    load_env()
    est = "--est" in sys.argv
    print("== S1S2-Bench API health check ==")
    ok = True
    ok &= check_s2("cheap", est)
    ok &= check_s2("frontier", est)

    jev = JevAdapter()
    if jev.available():
        print(f"[jev] key present. destination={jev.endpoint()} model={jev.model}")
        try:
            names = jev.list_models()          # GET /v1/models: no inference, no balance
            print(f"[jev] GET /v1/models OK — {len(names)} models visible to this key")
            if "--jev-call" in sys.argv:       # one tiny decision call (uses balance; counted by usage_guard, cap 10 lifetime)
                from bench import Contract, Item
                it = Item(id="check_jev", family="intent",
                          prompt="I was charged twice for my order, please fix this.",
                          gold_label="billing", gold_text="",
                          label_space=["billing", "technical", "other"], hops=1,
                          ambiguity="low", knowledge="given", oos=False)
                out = jev.predict(it, Contract("choice", ["billing", "technical", "other"]))
                print(f"[jev] decision call OK — answer={out.answer!r} "
                      f"confidence={out.confidence} model={out.meta.get('model')} "
                      f"latency={out.latency_ms:.0f}ms")
        except Exception as e:
            print(f"[jev] FAILED — {type(e).__name__}: {e}")
            ok = False
    else:
        print("[jev] no key yet. Add S1S2_JEV_API_KEY in config_keys.txt (line 12)")

    if not ok:
        print("\nSome endpoints are not ready. To fix: open s1s2bench/config_keys.txt,")
        print("paste your Google AI Studio key after S1S2_LLM_API_KEY=, save, and rerun.")
    else:
        print("\nAll configured endpoints responded. Ready for:")
        print("  python3 run_v02.py --live --smoke 10     # ~60 calls, cents")
        print("  python3 run_v02.py --live                # full run")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
