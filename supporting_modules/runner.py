"""Runner: two-pass evaluation (pass A mechanism outcomes, pass B router simulation),
retry-tax accounting, and the log schema that feeds every metric and figure.

Pass A: run every mechanism on every (item x contract-variant) row -> outcomes.
Pass B: simulate routers over pass-A outcomes (RouterBench-style). If a router sends
an inadmissible row to S1, the attempt is REJECTED and production retries on S2 —
the retry cost/latency is charged to the router (the feasibility-violation tax).
"""
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Optional
import json

from bench import Item, Contract, admissible
from adapters import BaseAdapter, MechanismOutput, InadmissibleContract, validate

MU = 0.0   # latency weight in utility (settable)


@dataclass
class LogRow:
    item_id: str
    family: str
    contract_type: str
    hops: int
    ambiguity: str
    knowledge: str
    mechanism: str           # which mechanism produced the final answer
    router: str              # '—' for pass A, router name for pass B
    route: str               # S1 | S2 | HYBRID | S1->retry:S2
    admissible: bool
    valid: bool
    quality: float
    confidence: Optional[float]
    latency_ms: float
    cost_usd: float
    failure_class: str       # '' | F1..F6
    retry: bool = False
    extra: Dict = field(default_factory=dict)

    def to_json(self):
        return json.dumps(asdict(self))


def quality_score(contract: Contract, parsed: str, gold: str) -> float:
    if contract.output_type in ("choice", "nullable", "label_rationale"):
        return 1.0 if parsed and parsed == gold else 0.0
    if contract.output_type == "score":
        try:
            return max(0.0, 1.0 - abs(float(parsed) - float(gold)))
        except (TypeError, ValueError):
            return 0.0
    # free_text: token-F1 (simple, deterministic)
    p, g = set(parsed.lower().split()), set(gold.lower().split())
    if not p or not g:
        return 0.0
    overlap = len(p & g)
    prec, rec = overlap / len(p), overlap / len(g)
    if prec + rec == 0:
        return 0.0
    return 2 * prec * rec / (prec + rec)


# ---- pass A: mechanism outcomes ------------------------------------------

def run_mechanisms(items: List[Item], variants_of, mechanisms: Dict[str, BaseAdapter]) -> List[LogRow]:
    rows: List[LogRow] = []
    for item in items:
        for ctype, (contract, gold) in variants_of(item).items():
            admis = admissible(contract, item.prompt_tokens())
            for name, mech in mechanisms.items():
                try:
                    out: MechanismOutput = mech.predict(item, contract)
                    valid, parsed = validate(contract, out.answer)
                    q = quality_score(contract, parsed, gold) if valid else 0.0
                    fail = "" if q > 0 else "F2"
                    rows.append(LogRow(
                        item.id, item.family, ctype, item.hops, item.ambiguity,
                        item.knowledge, name, "—", name, admis, valid, round(q, 3),
                        out.confidence, out.latency_ms, out.cost_usd, fail))
                except InadmissibleContract:
                    rows.append(LogRow(
                        item.id, item.family, ctype, item.hops, item.ambiguity,
                        item.knowledge, name, "—", name, admis, False, 0.0,
                        None, 0.0, 0.0, "F1"))
    return rows


# ---- pass B: router simulation -------------------------------------------

def simulate_routers(rows_a: List[LogRow], routers: Dict[str, callable],
                     s1_name: str, s2_name: str, hybrid_name: Optional[str] = None,
                     tau_c: float = 0.65,
                     tau_by_router: Optional[Dict[str, float]] = None) -> List[LogRow]:
    """Routers decide a route per row; we consume pass-A outcomes. Retry-tax accounting here."""
    by_key = {(r.item_id, r.contract_type, r.mechanism): r for r in rows_a}
    rows: List[LogRow] = []
    # reconstruct item/contract context from pass-A rows
    seen = {}
    for r in rows_a:
        seen.setdefault((r.item_id, r.contract_type), r)

    for (item_id, ctype), proto in seen.items():
        for rname, route_fn in routers.items():
            route = route_fn(proto)      # route is decided from row metadata
            tau = (tau_by_router or {}).get(rname, tau_c)
            s1_row = by_key[(item_id, ctype, s1_name)]
            s2_row = by_key[(item_id, ctype, s2_name)]
            hyb_row = by_key.get((item_id, ctype, hybrid_name)) if hybrid_name else None

            if route == "HYBRID" and hyb_row is not None:
                rows.append(_clone(hyb_row, proto, rname, "HYBRID", retry=False))
                continue
            if route == "S1":
                if not proto.admissible:
                    # F1: feasibility violation -> rejected attempt + forced S2 retry
                    rows.append(LogRow(
                        proto.item_id, proto.family, ctype, proto.hops, proto.ambiguity,
                        proto.knowledge, s1_name, rname, "S1", False, False, 0.0,
                        None, s1_row.latency_ms, s1_row.cost_usd, "F1"))
                    rows.append(_clone(s2_row, proto, rname, "S1->retry:S2", retry=True,
                                       fail="F1"))
                    continue
                # confidence gate (cascade form): low confidence is legitimate deferral
                conf = s1_row.confidence or 0.0
                if conf < tau:
                    # cascade deferral: the S1 attempt ran and is paid for, then S2 answers
                    rows.append(LogRow(
                        proto.item_id, proto.family, ctype, proto.hops, proto.ambiguity,
                        proto.knowledge, s2_row.mechanism, rname, "S1->defer:S2",
                        proto.admissible, s2_row.valid, s2_row.quality, s2_row.confidence,
                        s1_row.latency_ms + s2_row.latency_ms,
                        s1_row.cost_usd + s2_row.cost_usd, s2_row.failure_class))
                    continue
                rows.append(_clone(s1_row, proto, rname, "S1", retry=False))
            else:  # S2
                rows.append(_clone(s2_row, proto, rname, "S2", retry=False))
    return rows


def _clone(src: LogRow, proto: LogRow, router: str, route: str, retry: bool,
           fail: str = "") -> LogRow:
    return LogRow(proto.item_id, proto.family, proto.contract_type, proto.hops,
                  proto.ambiguity, proto.knowledge, src.mechanism, router, route,
                  proto.admissible, src.valid, src.quality, src.confidence,
                  src.latency_ms, src.cost_usd, fail or src.failure_class, retry)


def received_rows(rows: List[LogRow]) -> List[LogRow]:
    """Rows the user actually received: excludes rejected S1 attempts (they got the retry instead)."""
    return [r for r in rows
            if not (r.failure_class == "F1" and not r.retry and r.route == "S1"
                    and not r.admissible)]


def write_log(rows: List[LogRow], path: str):
    with open(path, "w") as f:
        for r in rows:
            f.write(r.to_json() + "\n")


def read_log(path: str) -> List[LogRow]:
    out = []
    with open(path) as f:
        for line in f:
            d = json.loads(line)
            out.append(LogRow(**d))
    return out
