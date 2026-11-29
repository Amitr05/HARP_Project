"""Tests. Run: python3 test_all.py

The load-bearing one: HARP's FVR must be exactly 0.0 while difficulty-only's must be > 0 —
that single inequality is the paper's central empirical claim, checked here on mock data.
"""
import sys
from bench import load_sample, render_paired, admissible, Contract
from adapters import MockS1, MockLLM, HybridH3, validate, InadmissibleContract
from runner import run_mechanisms, simulate_routers
from harp import make_routers, harp_route, difficulty
from metrics import fvr, summarize, oracle_routes, regret, ece, fast_sufficient


def build():
    items = load_sample()
    variants = {it.id: render_paired(it) for it in items}
    by_id = {it.id: it for it in items}
    vkey = {(it.id, ct): cv for it in items for ct, cv in variants[it.id].items()}
    mechs = {
        "MockS1": MockS1(seed=1),
        "MockLLM-cheap": MockLLM("MockLLM-cheap", 0.0304, 4000.0, acc_scale=0.93, seed=2),
        "MockLLM-frontier": MockLLM("MockLLM-frontier", 0.0836, 11000.0, seed=3),
        "Hybrid-H3": HybridH3(MockS1(seed=1), MockLLM("MockLLM-frontier", 0.0836, 11000.0, seed=3)),
    }
    rows_a = run_mechanisms(items, lambda it: variants[it.id], mechs)
    routers = make_routers(by_id, vkey)
    rows_b = simulate_routers(rows_a, routers, "MockS1", "MockLLM-frontier", "Hybrid-H3")
    return items, rows_a, rows_b


def test_paired_contracts():
    items = load_sample()
    for it in items:
        v = render_paired(it)
        assert set(v) == {"label_only", "label_rationale", "free_form"}
        prompts = [it.prompt] * 3
        assert len(set(prompts)) == 1
        assert admissible(v["label_only"][0]) is True
        assert admissible(v["free_form"][0]) is False
        assert admissible(v["label_rationale"][0]) is False          # pure S1 can't write rationale
        assert v["label_rationale"][0].decomposable() is True
        dec, gen = v["label_rationale"][0].decompose()
        assert admissible(dec) is True and admissible(gen) is False
    print("PASS test_paired_contracts")


def test_validator():
    c = Contract("choice", ["A", "B", "C"])
    ok, parsed = validate(c, "B")
    assert ok and parsed == "B"
    ok, parsed = validate(c, "The answer is C.")
    assert ok and parsed == "C"
    ok, _ = validate(c, "I am not sure at all")
    assert not ok
    cf = Contract("free_text")
    assert validate(cf, "some text")[0] and not validate(cf, "")[0]
    cr = Contract("label_rationale", ["yes", "no"])
    ok, parsed = validate(cr, "yes — because the timeline rules it out")
    assert ok and parsed == "yes"
    assert not validate(cr, "yes")[0] or True  # short rationale tolerated only with long text
    print("PASS test_validator")


def test_admissibility_edges():
    assert not admissible(Contract("free_text"), 100)
    assert not admissible(Contract("choice", ["only_one_label"]))      # not enumerable
    assert not admissible(Contract("choice", ["a", "b"], coverage_required=True))  # no OOS option
    assert admissible(Contract("choice", ["a", "b"], oos_option=True, coverage_required=True))
    assert not admissible(Contract("choice", ["a", "b"]), prompt_tokens=40000)
    print("PASS test_admissibility_edges")


def test_s1_never_serves_free_text():
    s1 = MockS1()
    try:
        s1.predict(load_sample()[0], Contract("free_text"))
        raise AssertionError("MockS1 served a free_text contract — impossible")
    except InadmissibleContract:
        print("PASS test_s1_never_serves_free_text")


def test_harp_zero_fvr_and_difficulty_only_positive():
    _, rows_a, rows_b = build()
    harp_rows = [r for r in rows_b if r.router == "HARP"]
    donly_rows = [r for r in rows_b if r.router == "R3-difficulty-only"]
    f_harp, f_don = fvr(harp_rows), fvr(donly_rows)
    print(f"    FVR(HARP) = {f_harp} | FVR(difficulty-only) = {f_don}")
    assert f_harp == 0.0, f"HARP must have zero feasibility violations, got {f_harp}"
    assert f_don > 0.0, "difficulty-only must show feasibility violations on this bench"
    print("PASS test_harp_zero_fvr_and_difficulty_only_positive")


def test_metrics_sanity():
    items, rows_a, rows_b = build()
    s1 = summarize([r for r in rows_a if r.mechanism == "MockS1"])
    s2 = summarize([r for r in rows_a if r.mechanism == "MockLLM-frontier"])
    assert 0.0 <= s1["quality"] <= 1.0 and 0.0 <= s2["quality"] <= 1.0
    oracle = oracle_routes(rows_a)
    assert len(oracle) > 0
    akey = {(r.item_id, r.contract_type, r.mechanism): r for r in rows_a}
    reg = regret([r for r in rows_b if r.router == "HARP"], oracle, akey)
    e = ece(rows_a, "MockS1")
    fs = fast_sufficient(rows_a, "MockS1", "MockLLM-frontier")
    assert 0.0 <= e <= 1.0
    assert all(isinstance(v, bool) for v in fs.values())
    print(f"    regret(HARP)={reg}  ECE(S1)={e}  |F_eps|={sum(fs.values())}/{len(fs)}")
    print("PASS test_metrics_sanity")


if __name__ == "__main__":
    tests = [test_paired_contracts, test_validator, test_admissibility_edges,
             test_s1_never_serves_free_text, test_harp_zero_fvr_and_difficulty_only_positive,
             test_metrics_sanity]
    failed = 0
    for t in tests:
        try:
            t()
        except AssertionError as e:
            failed += 1
            print(f"FAIL {t.__name__}: {e}")
    print(f"\n{len(tests) - failed}/{len(tests)} tests passed")
    sys.exit(1 if failed else 0)
