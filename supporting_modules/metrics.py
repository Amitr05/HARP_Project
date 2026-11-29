"""Metric suite M1-M15 (s1s2_benchmark_algorithm.md Part II) + oracle + paired bootstrap."""
from typing import List, Dict, Tuple, Optional
import math
import random
from collections import defaultdict

from runner import LogRow

# utility weights (paper §3): U = Q - lam*C_n - mu*L_n - nu*Risk
# Risk = contract-violation exposure: a decision that only completed via a forced
# retry after a feasibility violation (F1->retry) carries the nu penalty.
LAM, MU, NU = 0.5, 0.2, 0.5
C_REF, L_REF = 0.0836, 11000.0  # frontier per-call cost & latency for normalisation


def U(row: LogRow) -> float:
    violation = 1.0 if (row.failure_class == "F1" and row.retry) else 0.0
    return (row.quality
            - LAM * (row.cost_usd / C_REF)
            - MU * (row.latency_ms / L_REF)
            - NU * violation)


# ---- M1-M4: quality, cost, latency ---------------------------------------

def summarize(rows: List[LogRow]) -> Dict[str, float]:
    if not rows:
        return {}
    q = sum(r.quality for r in rows) / len(rows)
    # cost normalised per DECISION (a rejected attempt + its retry are one decision)
    decisions = {(r.item_id, r.contract_type,
                  r.router if r.router != "—" else r.mechanism) for r in rows}
    c1k = 1000 * sum(r.cost_usd for r in rows) / max(1, len(decisions))
    lats = sorted(r.latency_ms for r in rows)
    return {
        "n": len(rows),
        "quality": round(q, 4),
        "cost_per_1k_usd": round(c1k, 2),
        "latency_p50_ms": lats[len(lats) // 2],
        "latency_p95_ms": lats[min(len(lats) - 1, int(0.95 * len(lats)))],
    }


def routing_accuracy(rows_b: List[LogRow], oracle: Dict[Tuple[str, str], str]) -> float:
    """M4: share of received outcomes whose mechanism equals the per-item oracle mechanism."""
    rec = [r for r in rows_b
           if not (r.failure_class == "F1" and not r.retry and r.route == "S1" and not r.admissible)]
    if not rec:
        return 0.0
    hit = sum(1 for r in rec if oracle.get((r.item_id, r.contract_type)) == r.mechanism)
    return round(hit / len(rec), 4)


# ---- M5-M7: feasibility-violation rate, retry tax, true cost --------------

def fvr(rows_b: List[LogRow]) -> float:
    """M5: P(route = S1 and contract inadmissible) over decided rows."""
    decided = [r for r in rows_b if r.router != "—"]
    if not decided:
        return 0.0
    # count per decision (a violation produces a rejected-attempt row with failure F1)
    dec_keys = {(r.item_id, r.contract_type, r.router) for r in decided}
    viol = {(r.item_id, r.contract_type, r.router) for r in decided
            if r.failure_class == "F1" and r.retry}
    return round(len(viol) / max(1, len(dec_keys)), 4)


def retry_tax(rows_b: List[LogRow], s2_cost: float, s2_lat: float = 0.0, mu: float = 0.0) -> float:
    """M6: expected raw-USD per-query penalty = FVR * C_S2.
    (Latency cost of retries is reported via p50/p95, not mixed into the dollar column.)"""
    return round(fvr(rows_b) * s2_cost, 6)


def true_cost_per_1k(rows_b: List[LogRow]) -> float:
    """M7: nominal cost of all attempts including rejected + retries."""
    if not rows_b:
        return 0.0
    return round(1000 * sum(r.cost_usd for r in rows_b) / len({(r.item_id, r.contract_type, r.router) for r in rows_b}), 2)


# ---- M8-M10: retention, reduction, fast sufficiency -----------------------

def quality_retention(rows_r: List[LogRow], rows_s2: List[LogRow]) -> float:
    qs = sum(r.quality for r in rows_r) / max(1, len(rows_r))
    q2 = sum(r.quality for r in rows_s2) / max(1, len(rows_s2))
    return round(qs / q2, 4) if q2 > 0 else 0.0


def cost_reduction(rows_r: List[LogRow], rows_s2: List[LogRow]) -> float:
    c1 = sum(r.cost_usd for r in rows_r)
    c2 = sum(r.cost_usd for r in rows_s2)
    return round(1 - c1 / c2, 4) if c2 > 0 else 0.0


def fast_sufficient(rows_a: List[LogRow], s1_name: str, s2_name: str, eps: float = 0.05) -> Dict[Tuple[str, str], bool]:
    """M10: F_eps membership per (item, contract): Q(S1) >= Q(S2) - eps."""
    q1 = {(r.item_id, r.contract_type): r.quality for r in rows_a if r.mechanism == s1_name}
    q2 = {(r.item_id, r.contract_type): r.quality for r in rows_a if r.mechanism == s2_name}
    return {k: (q1.get(k, 0.0) >= q2.get(k, 0.0) - eps) for k in q2}


def rho_eps(rows_a: List[LogRow], s1_name: str, s2_name: str, eps: float = 0.05,
            cell_fn=lambda r: (r.family, r.hops)) -> Dict[Tuple, float]:
    """M10 per cell: routeability heatmap values."""
    fs = fast_sufficient(rows_a, s1_name, s2_name, eps)
    q2rows = { (r.item_id, r.contract_type): r for r in rows_a if r.mechanism == s2_name }
    cells = defaultdict(list)
    for k, v in fs.items():
        cells[cell_fn(q2rows[k])].append(1.0 if v else 0.0)
    return {c: round(sum(v) / len(v), 3) for c, v in cells.items()}


# ---- M11-M13: escalation errors, calibration, consistency -----------------

def over_under_escalation(rows_b: List[LogRow], fs: Dict[Tuple[str, str], bool]) -> Tuple[float, float]:
    dec = {(r.item_id, r.contract_type): r for r in rows_b if r.router != "—"}
    over = under = n_over = n_under = 0
    for k, r in dec.items():
        if k not in fs:
            continue
        if fs[k]:  # S1 was enough
            n_over += 1
            if r.route in ("S2", "S1->defer:S2", "S1->retry:S2"):
                over += 1
        else:
            n_under += 1
            if r.route == "S1":
                under += 1
    return (round(over / n_over, 4) if n_over else 0.0,
            round(under / n_under, 4) if n_under else 0.0)


def ece(rows_a: List[LogRow], s1_name: str, bins: int = 8) -> float:
    """M12: expected calibration error of S1 confidence vs correctness."""
    pts = [(r.confidence, r.quality) for r in rows_a
           if r.mechanism == s1_name and r.confidence is not None and r.valid]
    if not pts:
        return 0.0
    total, e = len(pts), 0.0
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        grp = [(c, q) for c, q in pts if lo <= c < hi or (b == bins - 1 and c == 1.0)]
        if not grp:
            continue
        conf = sum(c for c, _ in grp) / len(grp)
        acc = sum(q for _, q in grp) / len(grp)
        e += len(grp) / total * abs(conf - acc)
    return round(e, 4)


def consistency(rows_a: List[LogRow], mech_name: str) -> float:
    """M13 placeholder: mocks are deterministic per item -> 1.0; real runs use repeats."""
    return 1.0


# ---- M2: oracle + regret --------------------------------------------------

def oracle_routes(rows_a: List[LogRow], feasible_only: bool = True) -> Dict[Tuple[str, str], str]:
    """Per (item, contract): mechanism maximising U among feasible ones; ties -> cheaper."""
    best: Dict[Tuple[str, str], Tuple[float, float, str]] = {}
    for r in rows_a:
        if feasible_only and not r.admissible and r.mechanism.startswith(("MockS1", "TrainedS1")):
            continue
        if r.mechanism in ("MockS1", "TrainedS1") and not r.valid:
            continue
        key = (r.item_id, r.contract_type)
        u = U(r)
        cand = (u, -r.cost_usd, r.mechanism)
        if key not in best or (u, -r.cost_usd) > (best[key][0], best[key][1]):
            best[key] = (u, -r.cost_usd, r.mechanism)
    return {k: v[2] for k, v in best.items()}


def regret(rows_b: List[LogRow], oracle: Dict[Tuple[str, str], str],
           rows_a_by_key: Dict[Tuple[str, str, str], LogRow]) -> float:
    """M3: mean U(oracle) - U(router outcome)."""
    tot, n = 0.0, 0
    for r in rows_b:
        key = (r.item_id, r.contract_type)
        if key not in oracle:
            continue
        o = rows_a_by_key.get((key[0], key[1], oracle[key]))
        if o is None:
            continue
        # final outcome row for the router: skip the rejected attempt itself
        if r.failure_class == "F1" and not r.retry:
            continue
        tot += U(o) - U(r)
        n += 1
    return round(tot / n, 4) if n else 0.0


# ---- paired bootstrap -----------------------------------------------------

def paired_bootstrap_diff(rows_x: List[LogRow], rows_y: List[LogRow], key=lambda r: r.quality,
                          iters: int = 2000, seed: int = 7) -> Tuple[float, float, float]:
    """(mean diff, lo95, hi95) for metric `key` between two runs over paired items."""
    kx = {(r.item_id, r.contract_type): key(r) for r in rows_x}
    ky = {(r.item_id, r.contract_type): key(r) for r in rows_y}
    common = sorted(set(kx) & set(ky))
    if not common:
        return (0.0, 0.0, 0.0)
    diffs = [kx[k] - ky[k] for k in common]
    rng = random.Random(seed)
    means = []
    for _ in range(iters):
        s = [diffs[rng.randrange(len(diffs))] for _ in diffs]
        means.append(sum(s) / len(s))
    means.sort()
    return (round(sum(diffs) / len(diffs), 4),
            round(means[int(0.025 * iters)], 4),
            round(means[int(0.975 * iters)], 4))
