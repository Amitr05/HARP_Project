"""Gated hybrid (H3-gated) mechanism and routing rule.

Logic (see routing_label_spec.md rule 5 and the v2 hybrid note):

Mechanism HybridGated(s1, llm) on a decomposable contract k = (decision d, explanation e):
  1. S1 decides the label on the decision part d (local typed model; free).
  2. Gate: if S1 confidence < TAU_C (or no confidence), ESCALATE: the whole contract goes to S2.
  3. Otherwise S2 writes the explanation e with the label FIXED in the prompt, so the
     explanation cannot contradict the decision.
  4. Output: "<label> — <explanation>" (same format the validator already parses).
  Cost = S1 cost + S2 cost. Escalation cost = S1 attempt + full S2 call.

Routing rule route_hybrid(item, contract):
  - decomposable k:  HYBRID iff d admissible AND difficulty(item) <= TAU_D AND S1 conf >= TAU_C
                     otherwise S2.
  - typed k:         S1 iff admissible AND difficulty <= TAU_D AND S1 conf >= TAU_C, otherwise S2.
  - untyped k:       S2.
"""
import copy
from dataclasses import replace

from adapters import BaseAdapter, MechanismOutput, InadmissibleContract
from bench import Item, Contract, admissible
from harp import difficulty, TAU_D

TAU_C = 0.65


class HybridGated(BaseAdapter):
    name = "Hybrid-gated"

    def __init__(self, s1: BaseAdapter, llm: BaseAdapter, tau_c: float = TAU_C):
        self.s1, self.llm, self.tau_c = s1, llm, tau_c
        self.last_kind = None   # "HYBRID" | "ESCALATED_S2" (for routing logs)

    def predict(self, item: Item, contract: Contract) -> MechanismOutput:
        if not contract.decomposable():
            raise InadmissibleContract("HybridGated expects a decomposable contract")
        dec_c, gen_c = contract.decompose()
        o1 = self.s1.predict(item, dec_c)                    # may raise if decision not typed
        if o1.confidence is None or o1.confidence < self.tau_c:
            o2 = self.llm.predict(item, contract)            # escalate the whole contract
            self.last_kind = "ESCALATED_S2"
            return MechanismOutput(o2.answer, o2.confidence,
                                   o1.cost_usd + o2.cost_usd, o1.latency_ms + o2.latency_ms,
                                   {"kind": "ESCALATED_S2", "s1_label": o1.answer})
        fixed = replace(item, prompt=item.prompt +
                        f"\n\nThe label is already decided as '{o1.answer}'. "
                        f"Write only a short explanation for that label.")
        o2 = self.llm.predict(fixed, gen_c)
        self.last_kind = "HYBRID"
        return MechanismOutput(f"{o1.answer} — {o2.answer}", o1.confidence,
                               o1.cost_usd + o2.cost_usd, o1.latency_ms + o2.latency_ms,
                               {"kind": "HYBRID", "label": o1.answer})


def route_hybrid(item: Item, contract: Contract, s1_conf, tau_d: float = TAU_D,
                 tau_c: float = TAU_C) -> str:
    """Returns S1 | S2 | HYBRID. s1_conf is the local S1 confidence on the decision part."""
    if contract.decomposable():
        dec, _ = contract.decompose()
        if not admissible(dec, item.prompt_tokens()):
            return "S2"
        if difficulty(item) > tau_d:
            return "S2"
        if s1_conf is None or s1_conf < tau_c:
            return "S2"
        return "HYBRID"
    if not admissible(contract, item.prompt_tokens()):
        return "S2"
    if difficulty(item) > tau_d:
        return "S2"
    if s1_conf is None or s1_conf < tau_c:
        return "S2"
    return "S1"


# ---- v3: domain gate -------------------------------------------------------
# System 1 decides only in task families it was trained and validated on. Any other
# task goes to S2 regardless of its format (choice, label set, or explanation).
S1_DOMAIN = {"sentiment", "intent", "nli"}


def route_hybrid_v3(item: Item, contract: Contract, s1_conf, tau_d: float = TAU_D,
                    tau_c: float = TAU_C) -> str:
    if item.family not in S1_DOMAIN:
        return "S2"
    return route_hybrid(item, contract, s1_conf, tau_d, tau_c)
