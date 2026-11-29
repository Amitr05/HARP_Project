"""HARP routing rule + baselines (R0-R8 core set).

HARP (plan §12.3): lexicographic — admissibility -> difficulty -> confidence.
    route S1 iff A(z,k) and d(z) <= tau_d and p_hat_1 >= tau_c(stakes)
Baselines:
    R0 always-S2, R1 always-S1, R2 random, R3 difficulty-only (ignores contract),
    HARP (R4-style difficulty + contract gate), cascade form uses confidence post-call.
"""
import random
from typing import Callable

from bench import Item, Contract, admissible


def difficulty(item: Item) -> float:
    """d_hat from the content parameter layer (hops, ambiguity, knowledge, length)."""
    d = 0.18 * item.hops \
        + 0.20 * (item.ambiguity == "high") \
        + 0.15 * (item.knowledge == "external") \
        + 0.10 * (item.prompt_tokens() > 200)
    return round(min(1.0, d), 3)


TAU_D = 0.45


def harp_route(item: Item, contract: Contract, tau_d: float = TAU_D) -> str:
    """Contract gate first, difficulty second. Returns S1 | S2 | HYBRID."""
    if not admissible(contract, item.prompt_tokens()):
        return "HYBRID" if contract.decomposable() else "S2"
    return "S1" if difficulty(item) <= tau_d else "S2"


def difficulty_only_route(item: Item, contract: Contract, tau_d: float = TAU_D) -> str:
    """The straw-man: estimates difficulty, ignores the contract. Pays the FVR tax."""
    return "S1" if difficulty(item) <= tau_d else "S2"


# Router registry: pass B calls route_fn(row_meta) — we rebuild a light item/contract
# from row metadata (runner stores what the routers need).
def make_routers(items_by_id, variants_by_key):
    """Builds route_fn(row_proto) closures for the pass-B simulator."""
    from bench import render_paired

    def ctx(proto):
        item = items_by_id[proto.item_id]
        contract = variants_by_key[(proto.item_id, proto.contract_type)][0]
        return item, contract

    def r_harp(proto):
        return harp_route(*ctx(proto))

    def r_difficulty_only(proto):
        return difficulty_only_route(*ctx(proto))

    def r_always_s2(proto):
        return "S2"

    def r_always_s1(proto):
        item, contract = ctx(proto)
        return "HYBRID" if (not admissible(contract) and contract.decomposable()) else "S1"

    def r_random(proto):
        return random.Random(proto.item_id + proto.contract_type).choice(["S1", "S2"])

    return {
        "HARP": r_harp,
        "R3-difficulty-only": r_difficulty_only,
        "R0-always-S2": r_always_s2,
        "R1-always-S1": r_always_s1,
        "R2-random": r_random,
    }
