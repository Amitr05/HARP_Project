"""Pilot: end-to-end run on the built-in sample bench (24 items x 3 contracts = 72 rows)
with mock adapters. Produces logs/pilot_log.jsonl + logs/pilot_summary.md + 3 figures.
No API keys needed. Swap MockS1 -> JevAdapter and MockLLM -> LLMAdapter when keys arrive;
everything downstream is unchanged.
"""
import os
from collections import defaultdict

from bench import load_sample, render_paired
from adapters import MockS1, MockLLM, HybridH3
from runner import run_mechanisms, simulate_routers, write_log
from harp import make_routers
import metrics as M

OUT_LOG = "logs/pilot_log.jsonl"
OUT_SUM = "logs/pilot_summary.md"
S1, S2C, S2F, HY = "MockS1", "MockLLM-cheap", "MockLLM-frontier", "Hybrid-H3"


def main():
    os.makedirs("logs", exist_ok=True)
    os.makedirs("figures/pilot", exist_ok=True)
    items = load_sample()
    variants = {it.id: render_paired(it) for it in items}
    by_id = {it.id: it for it in items}
    vkey = {(it.id, ct): cv for it in items for ct, cv in variants[it.id].items()}

    mechs = {
        S1: MockS1(seed=1),
        S2C: MockLLM(S2C, 0.0304, 4000.0, acc_scale=0.93, seed=2),
        S2F: MockLLM(S2F, 0.0836, 11000.0, seed=3),
        HY: HybridH3(MockS1(seed=1), MockLLM(S2F, 0.0836, 11000.0, seed=3)),
    }
    print("== pass A: mechanism outcomes ==")
    rows_a = run_mechanisms(items, lambda it: variants[it.id], mechs)
    print(f"   {len(rows_a)} outcome rows")

    print("== pass B: router simulation ==")
    routers = make_routers(by_id, vkey)
    rows_b = simulate_routers(rows_a, routers, S1, S2F, HY)
    print(f"   {len(rows_b)} router rows")

    write_log(rows_a + rows_b, OUT_LOG)
    print(f"   log -> {OUT_LOG}")

    # ---- summaries -------------------------------------------------------
    lines = ["# S1S2-Bench pilot summary (MOCK ADAPTERS — pipeline validation, not results)",
             "",
             f"Bench: {len(items)} items x 3 paired contracts = {len(items)*3} rows. "
             f"Simulated unit prices follow the public vendor table [59] "
             f"(S1 $0.0004/call, cheap LLM $0.0304, frontier $0.0836).",
             "",
             "## Pass A — mechanisms",
             "",
             "| mechanism | quality | $/1k | p50 ms | p95 ms |",
             "|---|---|---|---|---|"]
    for name in (S1, S2C, S2F, HY):
        s = M.summarize([r for r in rows_a if r.mechanism == name])
        lines.append(f"| {name} | {s['quality']:.3f} | {s['cost_per_1k_usd']:.2f} | "
                     f"{s['latency_p50_ms']:.0f} | {s['latency_p95_ms']:.0f} |")

    oracle = M.oracle_routes(rows_a)
    akey = {(r.item_id, r.contract_type, r.mechanism): r for r in rows_a}
    s2f_rows = [r for r in rows_a if r.mechanism == S2F]
    fs = M.fast_sufficient(rows_a, S1, S2F)

    lines += ["", "## Pass B — routers (retry-tax accounting active)", "",
              "| router | quality | true $/1k | FVR | retry tax $/1k | regret | routing acc | ECE(S1) |",
              "|---|---|---|---|---|---|---|---|"]
    router_names = sorted({r.router for r in rows_b})
    from runner import received_rows
    for rn in router_names:
        rb = [r for r in rows_b if r.router == rn]
        s = M.summarize(received_rows(rb))
        s["cost_per_1k_usd"] = M.summarize(rb)["cost_per_1k_usd"]  # all attempts incl. rejected + retries
        f_ = M.fvr(rb)
        rt = M.retry_tax(rb, 0.0836, 11000.0)
        reg = M.regret(rb, oracle, akey)
        ra = M.routing_accuracy(rb, oracle)
        lines.append(f"| {rn} | {s['quality']:.3f} | {s['cost_per_1k_usd']:.2f} | {f_:.3f} | "
                     f"{1000*rt:.2f} | {reg:.3f} | {ra:.3f} | {M.ece(rows_a, S1):.3f} |")

    over, under = M.over_under_escalation([r for r in rows_b if r.router == "HARP"], fs)
    rho = M.rho_eps(rows_a, S1, S2F)
    lines += ["", "## Fast-sufficiency (rho_eps, eps=0.05)", "",
              "| family | hops | rho_eps |", "|---|---|---|"]
    for (fam, hops), v in sorted(rho.items()):
        lines.append(f"| {fam} | {hops} | {v:.2f} |")
    lines += ["", f"HARP over-escalation: {over:.2%} · under-escalation: {under:.2%}",
              "", "## Notes",
              "- MockS1 is a stand-in with family/hop-dependent accuracy — NOT Jev measurements.",
              "- FVR(HARP)=0 is by construction (unit-tested); FVR(difficulty-only)>0 is the effect under study.",
              "- Replace mock adapters with real API adapters to turn this into actual results."]

    with open(OUT_SUM, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"   summary -> {OUT_SUM}")

    # ---- figures from the same logs --------------------------------------
    import figs
    figs.fig_pareto(rows_a, "figures/pilot/fig04_pareto_pilot.png")
    figs.fig_retry_tax(rows_b, "figures/pilot/fig14_retry_tax_pilot.png")
    figs.fig_heatmap(rows_a, "figures/pilot/fig11_fast_sufficiency_pilot.png")
    print("   figures -> figures/pilot/")
    print("\n" + "\n".join(lines))


if __name__ == "__main__":
    main()
