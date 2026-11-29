"""Offline tests for the usage guard. No network: urlopen is replaced with a tripwire."""
import os, json, tempfile, urllib.request
import usage_guard as UG
import llm_adapters as L
from bench import Contract, Item

def fresh_ledger():
    d = tempfile.mkdtemp()
    UG.LEDGER = os.path.join(d, "ledger.jsonl")
    return UG.LEDGER

class Tripwire(Exception):
    pass

def no_network(*a, **k):
    raise Tripwire("network was called")

def test_jev_lifetime_cap_blocks_before_network():
    fresh_ledger()
    urllib.request.urlopen = no_network
    for _ in range(UG.CAPS["jev"]["max"]):
        UG.reserve("jev")                 # simulate prior spends
    j = L.JevAdapter(api_key="k", use_cache=False)
    it = Item(id="t1", family="intent", prompt="hi", gold_label="billing", gold_text="",
              label_space=["billing", "other"], hops=1, ambiguity="low", knowledge="given", oos=False)
    try:
        j.predict(it, Contract("choice", ["billing", "other"]))
        raise AssertionError("cap did not block")
    except UG.QuotaExceeded as e:
        assert "lifetime" in str(e)
    print("PASS jev lifetime cap blocks before any network call")

def test_gemini_daily_cap_blocks():
    fresh_ledger()
    urllib.request.urlopen = no_network
    m = "gemini-3.8-flash"
    for _ in range(UG.CAPS[f"gemini:{m}"]["max"]):
        UG.reserve(f"gemini:{m}")
    llm = L.OpenAICompatLLM(api_key="k", model=m, rpm=600, use_cache=False)
    try:
        llm._http({"model": m, "messages": []})
        raise AssertionError("daily cap did not block")
    except UG.QuotaExceeded:
        pass
    print("PASS gemini daily cap blocks before any network call")

def test_unknown_model_refused():
    fresh_ledger()
    urllib.request.urlopen = no_network
    llm = L.OpenAICompatLLM(api_key="k", model="gemini-3.1-pro", rpm=600, use_cache=False)
    try:
        llm._http({"model": "gemini-3.1-pro", "messages": []})
        raise AssertionError("uncapped model was called")
    except UG.QuotaExceeded:
        pass
    print("PASS uncapped model (no cap defined) is refused, not called")

def test_ledger_persists_across_restart():
    path = fresh_ledger()
    UG.reserve("jev")
    UG.reserve("jev")
    assert UG.used("jev") == 2
    # simulate a fresh process reading the same ledger
    assert len(UG._read_ledger()) == 2
    print("PASS ledger persists; a restart cannot reset the count")

def test_day_rollover_resets_daily_cap_only():
    fresh_ledger()
    key = "gemini:gemini-3.8-flash"
    UG.reserve(key)
    with open(UG.LEDGER, "a") as f:   # forge yesterday's attempts
        for _ in range(20):
            f.write(json.dumps({"key": key, "day_pt": "1999-01-01", "status": "reserved"}) + "\n")
    assert UG.used(key) == 1          # yesterday's attempts do not count today
    fresh_ledger()
    UG.reserve("jev")
    with open(UG.LEDGER, "a") as f:
        for _ in range(20):
            f.write(json.dumps({"key": "jev", "day_pt": "1999-01-01", "status": "reserved"}) + "\n")
    assert UG.used("jev") == 21       # jev is lifetime: old attempts still count
    print("PASS daily caps roll over at Pacific midnight; lifetime caps do not")

if __name__ == "__main__":
    test_jev_lifetime_cap_blocks_before_network()
    test_gemini_daily_cap_blocks()
    test_unknown_model_refused()
    test_ledger_persists_across_restart()
    test_day_rollover_resets_daily_cap_only()
    print("ALL GUARD TESTS PASSED")
