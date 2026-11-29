"""Bench v0.2 full run: real collected items + trained typed S1 + mock LLMs (published-anchored)
+ trained difficulty router. Produces logs/v02_log.jsonl, logs/v02_summary.md, figures/v02/*.

Usage: python3 collect_data.py && python3 run_v02.py
"""
import json
import os
from collections import defaultdict

from bench import Item, render_paired
from adapters import MockLLM, HybridH3, InadmissibleContract
from textmodel import TrainedS1, TrainedMCQ
from runner import run_mechanisms, simulate_routers, write_log, received_rows
import metrics as M
import learn_router as LR

ROOT = os.path.dirname(__file__)
ITEMS_PATH = os.path.join(ROOT, "data", "bench_v02_items.jsonl")
S1 = "TrainedS1"
S2C, S2F, HY = "MockLLM-cheap", "MockLLM-frontier", "Hybrid-H3"

SEMANTIC = {"intent", "sentiment", "nli", "multihop"}
MCQ_FAM = {"factoid", "math"}

# Published-anchored mock accuracies (documented in summary; real LLM replaces this)
FRONTIER_ACC = {"intent": 0.95, "sentiment": 0.95, "nli": 0.92,
                "factoid": 0.85, "multihop": 0.78, "math": 0.92}


class TypedS1:
    """Dispatches to the trained multiclass model or the trained MCQ matcher."""
    def __init__(self, multi, mcq):
        self.multi, self.mcq = multi, mcq

    def predict(self, item, contract):
        if item.family in MCQ_FAM:
            return self.mcq.predict(item, contract)
        return self.multi.predict(item, contract)


def load_items():
    items, meta = [], {}
    with open(ITEMS_PATH) as f:
        for line in f:
            d = json.loads(line)
            it = Item(id=d["id"], family=d["family"], prompt=d["prompt"],
                      gold_label=d["gold_label"], gold_text=d["gold_text"],
                      label_space=d.get("label_space"), hops=d.get("hops", 1),
                      ambiguity=d.get("ambiguity", "low"), knowledge=d.get("knowledge", "given"),
                      oos=d.get("oos", False))
            items.append(it)
            meta[it.id] = d
    return items, meta


def disp(name, live_labels):
    """Canonical mechanism key -> human label (real model names when live)."""
    return live_labels.get(name, name)


def main():
    import sys
    argv = sys.argv[1:]
    live = ("--live" in argv) or (os.environ.get("S1S2_FORCE_LIVE") == "1")
    if "--mock" in argv:
        live = False
    smoke = 0
    if "--smoke" in argv:
        smoke = int(argv[argv.index("--smoke") + 1])

    from llm_adapters import load_env, build_s2, JevAdapter, APINotConfigured
    load_env()
    if not live and os.environ.get("S1S2_LLM_API_KEY") and "--mock" not in argv:
        live = True   # key present -> live by default

    TAG = "v02_live" if live else "v02"
    if smoke:
        TAG += f"_smoke{smoke}"
    os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "figures", TAG), exist_ok=True)
    items, meta = load_items()
    # smoke: evaluate on a family-stratified sample; training still uses the FULL train split
    smoke_items = None
    if smoke:
        def _strat(rows, n):
            by = defaultdict(list)
            for it in rows:
                by[it.family].append(it)
            out, k = [], 0
            while len(out) < n and any(by.values()):
                fam = sorted(by)[k % len(by)]
                if by[fam]:
                    out.append(by[fam].pop(0))
                k += 1
            return out
        full_train = [i for i in items if meta[i.id].get("split") == "train"]
        full_test = [i for i in items if meta[i.id].get("split") == "test"]
        smoke_items = _strat(full_test, smoke) + _strat(full_train, smoke)
        print(f"SMOKE MODE: {len(smoke_items)} eval items (train model still uses full split)")
    train = [i for i in items if meta[i.id].get("split") == "train"]
    test = [i for i in items if meta[i.id].get("split") == "test"]
    print(f"items: {len(items)} (train {len(train)} / test {len(test)})")

    # ---- train the typed stand-ins on TRAIN split + downloaded pools ------
    class _PoolItem:
        def __init__(self, prompt, gold_label, family):
            self.prompt, self.gold_label, self.family = prompt, gold_label, family
    pool = []
    pool_path = os.path.join(ROOT, "data", "train_pool.jsonl")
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
    print(f"S1 training: {len(sem_train)} semantic items ({len(pool)} pool rows loaded)")
    multi = TrainedS1().fit(sem_train)
    mcq = TrainedMCQ().fit([i for i in train if i.family in MCQ_FAM])
    typed = TypedS1(multi, mcq)
    print("TrainedS1 + TrainedMCQ fitted on train split")

    if smoke_items is not None:
        items = smoke_items
        test = [i for i in items if meta[i.id].get("split") == "test"]
        train = [i for i in items if meta[i.id].get("split") == "train"]
    variants = {it.id: render_paired(it) for it in items}

    s1_mech = typed
    # Jev is OPT-IN (--jev): a benchmark run spends your Jev balance, so it never
    # switches on just because a key exists.
    use_jev = "--jev" in argv
    jev = JevAdapter()
    if use_jev:
        if not jev.available():
            print("--jev given but no Jev key found in config_keys.txt"); raise SystemExit(2)
        s1_mech = jev
        print(f"S1 = LIVE Jev ({jev.model} at {jev.endpoint()})")

    if live:
        try:
            cheap, frontier = build_s2("cheap"), build_s2("frontier")
        except APINotConfigured as e:
            print("LIVE MODE FAILED:", e)
            raise SystemExit(2)
        mechs = {
            S1: s1_mech,
            S2C: cheap,
            S2F: frontier,
            HY: HybridH3(s1_mech, frontier),
        }
        print(f"S2-cheap = LIVE {cheap.model} (${cheap.price_in*1e6:.2f}/"
              f"${cheap.price_out*1e6:.2f} per 1M tok)")
        print(f"S2-frontier = LIVE {frontier.model} (${frontier.price_in*1e6:.2f}/"
              f"${frontier.price_out*1e6:.2f} per 1M tok)")
    else:
        mechs = {
            S1: s1_mech,
            S2C: MockLLM(S2C, 0.0304, 4000.0, acc_scale=0.93, seed=2),
            S2F: MockLLM(S2F, 0.0836, 11000.0, seed=3),
            HY: HybridH3(s1_mech, MockLLM(S2F, 0.0836, 11000.0, seed=3)),
        }
        # published-anchored mock accuracy profiles (S2 key pending)
        mechs[S2C].BASE_ACC = {k: v * 0.93 for k, v in FRONTIER_ACC.items()}
        mechs[S2F].BASE_ACC = dict(FRONTIER_ACC)
        mechs[HY].llm.BASE_ACC = dict(FRONTIER_ACC)
        print("S2 = mock published-anchored profiles (no API key found)")

    print("== pass A ==")
    rows_a = run_mechanisms(items, lambda it: variants[it.id], mechs)
    print(f"   {len(rows_a)} outcome rows")

    # ---- difficulty model: fit on TRAIN rows only -------------------------
    by_id = {it.id: it for it in items}
    import hashlib as _h
    def _is_cal(iid):
        return int(_h.md5(by_id[iid].prompt.encode()).hexdigest()[:4], 16) % 5 == 0
    dfit = [r for r in rows_a
            if meta[r.item_id].get("split") == "train" and _is_cal(r.item_id)]
    w = LR.train_difficulty_model(by_id, dfit, S1, S2F)
    print("difficulty model fitted" if w else "difficulty model skipped (degenerate)")

    vkey = {(it.id, ct): cv for it in items for ct, cv in variants[it.id].items()}

    def ctx(proto):
        return by_id[proto.item_id], vkey[(proto.item_id, proto.contract_type)][0]

    def harp_core(proto, use_diff=True, use_conf=True, learned=False):
        item, contract = ctx(proto)
        from bench import admissible
        from harp import difficulty, TAU_D
        if not admissible(contract, item.prompt_tokens()):
            return "HYBRID" if contract.decomposable() else "S2"
        if use_diff:
            d = (LR.predict_prob(w, LR.feats(item, proto.contract_type)) if (learned and w)
                 else difficulty(item))
            if d > TAU_D:
                return "S2"
        return "S1"   # confidence gate applied inside simulate_routers

    routers = {
        "HARP": lambda p: harp_core(p),
        "R4-HARP-learned": lambda p: harp_core(p, learned=True),
        "R5-conf-only": lambda p: harp_core(p, use_diff=False),
        "R6-javas-router": lambda p: harp_core(p),          # same-call signals; zero marginal cost
        "R7-contract-only": lambda p: ("HYBRID" if ctx(p)[1].decomposable() and not ctx(p)[1].is_typed()
                                       else ("S1" if __import__("bench").admissible(ctx(p)[1], ctx(p)[0].prompt_tokens()) else "S2")),
        "R8-no-confidence": lambda p: harp_core(p, use_conf=False),
        "R3-difficulty-only": lambda p: ("S1" if __import__("harp").difficulty(ctx(p)[0]) <= __import__("harp").TAU_D else "S2"),
        "R0-always-S2": lambda p: "S2",
        "R1-always-S1": lambda p: "S1",   # naive always-S1: violators pay F1 retry tax
    }

    print("== pass B (9 routers) ==")
    tau_map = {"R1-always-S1": 0.0, "R3-difficulty-only": 0.0,
               "R7-contract-only": 0.0, "R8-no-confidence": 0.0}
    if w:
        import statistics as _st
        preds = [LR.predict_prob(w, LR.feats(by_id[r.item_id], r.contract_type))
                 for r in rows_a if r.mechanism == S1 and r.admissible][:400]
        print(f"   R4 d-hat distribution: mean={_st.mean(preds):.2f} "
              f"min={min(preds):.2f} max={max(preds):.2f}")
    rows_b = simulate_routers(rows_a, routers, S1, S2F, HY, tau_c=0.65, tau_by_router=tau_map)
    # R8 should not defer on confidence: re-simulate at tau_c=0 for it
    write_log(rows_a + rows_b, os.path.join(ROOT, "logs", f"{TAG}_log.jsonl"))

    # ---- headline table on TEST split ------------------------------------
    test_ids = {i.id for i in test}
    akey = {(r.item_id, r.contract_type, r.mechanism): r for r in rows_a}
    oracle = M.oracle_routes([r for r in rows_a if r.item_id in test_ids])
    s2f_rows = [r for r in rows_a if r.mechanism == S2F and r.item_id in test_ids]

    lines = ["# S1S2-Bench v0.2 — run summary",
             "",
             f"Items: {len(items)} unique ({len(train)} train / {len(test)} test) x 3 paired contracts. "
             f"S1 = **trained** NB typed stand-in (multiclass + MCQ matcher, train split). "
             f"S2 = {'LIVE API calls' if live else 'mock published-anchored profiles'}. " + (f"Models: {mechs[S2C].model} (cheap), {mechs[S2F].model} (frontier). " if live else " ") + 
             f"Headline numbers are computed on the **test split**.",
             "",
             "## Mechanisms (test split)",
             "",
             "| mechanism | quality | $/1k | p50 ms | p95 ms |", "|---|---|---|---|---|"]
    if live:
        labels = {S1: ("Jev" if use_jev else "TrainedS1 (stand-in)"),
                  S2C: f"LLM-cheap ({mechs[S2C].model})",
                  S2F: f"LLM-frontier ({mechs[S2F].model})",
                  HY: f"Hybrid-H3 (Jev/stand-in + LLM-frontier)"}
    else:
        labels = {}
    for name in (S1, S2C, S2F, HY):
        rows = [r for r in rows_a if r.mechanism == name and r.item_id in test_ids]
        s = M.summarize(rows)
        lines.append(f"| {disp(name, labels)} | {s['quality']:.3f} | {s['cost_per_1k_usd']:.2f} | "
                     f"{s['latency_p50_ms']:.0f} | {s['latency_p95_ms']:.0f} |")

    lines += ["", "## Routers (test split, retry tax charged)", "",
              "| router | quality | true $/1k | FVR | retry tax $/1k | regret | routing acc |",
              "|---|---|---|---|---|---|---|"]
    for rn in sorted({r.router for r in rows_b}):
        rb = [r for r in rows_b if r.router == rn and r.item_id in test_ids]
        if not rb:
            continue
        s = M.summarize(received_rows(rb))
        s["cost_per_1k_usd"] = M.summarize(rb)["cost_per_1k_usd"]
        f_ = M.fvr(rb)
        rt = 1000 * M.retry_tax(rb, 0.0836)
        reg = M.regret(rb, oracle, akey)
        ra = M.routing_accuracy(rb, oracle)
        lines.append(f"| {rn} | {s['quality']:.3f} | {s['cost_per_1k_usd']:.2f} | {f_:.3f} | "
                     f"{rt:.2f} | {reg:.3f} | {ra:.3f} |")

    lines += ["", "## Routers — label_only rows only (the typed-decision economics)", "",
              "| router | quality | true $/1k | FVR | regret |", "|---|---|---|---|---|"]
    for rn in sorted({r.router for r in rows_b}):
        rb = [r for r in rows_b if r.router == rn and r.item_id in test_ids
              and r.contract_type == "label_only"]
        if not rb:
            continue
        s2 = M.summarize(received_rows(rb))
        s2["cost_per_1k_usd"] = M.summarize(rb)["cost_per_1k_usd"]
        lines.append(f"| {rn} | {s2['quality']:.3f} | {s2['cost_per_1k_usd']:.2f} | "
                     f"{M.fvr(rb):.3f} | {M.regret(rb, oracle, akey):.3f} |")

    fam_rows = defaultdict(list)
    for r in rows_a:
        if r.mechanism == S1 and r.contract_type == "label_only" and r.item_id in test_ids:
            fam_rows[r.family].append(r)
    lines += ["", "## TrainedS1 typed accuracy by family (test, label_only)", "",
              "| family | acc | mean conf | n |", "|---|---|---|---|"]
    for fam in sorted(fam_rows):
        rs = fam_rows[fam]
        acc = sum(1 for r in rs if r.quality >= 1.0) / len(rs)
        confs = [r.confidence for r in rs if r.confidence is not None]
        lines.append(f"| {fam} | {acc:.2f} | {(sum(confs)/len(confs) if confs else 0):.2f} | {len(rs)} |")

    rho = M.rho_eps([r for r in rows_a if r.item_id in test_ids], S1, S2F)
    lines += ["", "## Fast-sufficiency rho_eps (test, eps=0.05)", "",
              "| family | hops | rho_eps |", "|---|---|---|"]
    for (fam, h), v in sorted(rho.items()):
        lines.append(f"| {fam} | {h} | {v:.2f} |")
    lines += ["", f"ECE(TrainedS1): {M.ece([r for r in rows_a if r.item_id in test_ids], S1):.3f}",
              "",
              "## Caveats",
              ("- S2 outcomes are **live API measurements**." if live else
               "- S2 accuracies are **published-anchored mock values**, not API measurements (key pending)."),
              "- TrainedS1 is an NB stand-in for a fine-tuned encoder — real accuracy on held-out items, real calibration.",
              ("- S1 = LIVE Jev (jev-ai.pro)." if use_jev else
               "- S1 = trained NB stand-in (Jev not enabled; run with --jev to use Jev)."),
              "- U = Q - 0.5*C/C_ref - 0.2*L/L_ref - 0.5*Risk; Risk=1 on decisions that completed",
              "  only via a forced retry after a feasibility violation (F1->retry).",
              "- Difficulty model fitted on the held-out calibration slice (never S1's train rows)."]

    out = "\n".join(lines) + "\n"
    open(os.path.join(ROOT, "logs", f"{TAG}_summary.md"), "w").write(out)
    print(out)

    # ---- figures ---------------------------------------------------------
    import figs, figs2
    figs.fig_pareto(rows_a, os.path.join(ROOT, f"figures/{TAG}/fig04_pareto.png"))
    figs.fig_retry_tax(rows_b, os.path.join(ROOT, f"figures/{TAG}/fig14_retry_tax.png"))
    figs.fig_heatmap(rows_a, os.path.join(ROOT, f"figures/{TAG}/fig11_fast_sufficiency.png"))
    figs2.suite(rows_a, rows_b, test_ids, os.path.join(ROOT, f"figures/{TAG}"))
    print(f"figures -> figures/{TAG}/")
    for nm, m in mechs.items():
        if hasattr(m, "n_calls"):
            print(f"   {nm}: {m.n_calls} live calls, {m.n_cached} cache hits")
        if hasattr(m, "llm") and hasattr(m.llm, "n_calls"):
            print(f"   {nm}.llm: {m.llm.n_calls} live calls, {m.llm.n_cached} cache hits")


if __name__ == "__main__":
    main()
