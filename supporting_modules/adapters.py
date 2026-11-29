"""Mechanism adapters + contract validator.

Mock adapters make the whole pipeline runnable TODAY without API keys.
MockS1 = typed decision model stand-in (Jev-shaped): typed contracts ONLY.
MockLLM = generative stand-in: any contract, but priced/latency like real LLMs.
JevAdapter / LLMAdapter are the real-API slots (interface stable, fill in with keys).
"""
import hashlib
import random
import re
from dataclasses import dataclass, field
from typing import Optional, Dict

from bench import Contract, Item, admissible


class InadmissibleContract(Exception):
    """Mechanism structurally cannot express this contract (k ⊄ K for S1)."""


@dataclass
class MechanismOutput:
    answer: str
    confidence: Optional[float]
    cost_usd: float
    latency_ms: float
    meta: Dict = field(default_factory=dict)


def _rng(*key) -> random.Random:
    """Deterministic RNG across processes (hash() is salted; md5 is not)."""
    h = hashlib.md5(":".join(str(k) for k in key).encode()).hexdigest()
    return random.Random(int(h[:16], 16))


class BaseAdapter:
    name = "base"

    def predict(self, item: Item, contract: Contract) -> MechanismOutput:
        raise NotImplementedError


class MockS1(BaseAdapter):
    """Typed decision model stand-in. Answers ONLY typed contracts.

    Simulated unit economics follow the public vendor table [59]:
    $0.0004/call, ~250 ms median.
    """
    name = "MockS1"

    BASE_ACC = {"intent": 0.95, "sentiment": 0.90, "nli": 0.82,
                "factoid": 0.80, "multihop": 0.62, "math": 0.70}

    def __init__(self, price_per_call: float = 0.0004, latency_ms: float = 250.0, seed: int = 0):
        self.price = price_per_call
        self.latency = latency_ms
        self.seed = seed

    def _acc(self, item: Item) -> float:
        a = self.BASE_ACC.get(item.family, 0.75)
        a -= 0.07 * (item.hops - 1)
        a -= 0.10 if item.ambiguity == "high" else 0.0
        a -= 0.08 if item.knowledge == "external" else 0.0
        return max(0.30, min(0.99, a))

    def predict(self, item: Item, contract: Contract) -> MechanismOutput:
        if not contract.is_typed():
            raise InadmissibleContract(f"MockS1 cannot express '{contract.output_type}'")
        rng = _rng(self.seed, item.id, contract.output_type)
        correct = rng.random() < self._acc(item)
        if contract.output_type in ("choice", "nullable"):
            ls = contract.label_space or []
            if len(ls) < 2:
                raise InadmissibleContract("label space not enumerable")
            if correct:
                ans = item.gold_label
            else:
                wrong = [l for l in ls if l != item.gold_label] or ls
                ans = rng.choice(wrong)
            if correct:
                conf = 0.62 + 0.35 * rng.random()
            else:
                # overconfident sometimes — the "confidently wrong" failure mode
                conf = (0.80 + 0.15 * rng.random()) if rng.random() < 0.35 else 0.40 + 0.30 * rng.random()
        else:  # score
            gold = float(item.gold_label) if _is_float(item.gold_label) else 0.5
            ans = f"{gold:.2f}" if correct else f"{min(1.0, max(0.0, gold + rng.choice([-0.3, -0.2, 0.2, 0.3]))):.2f}"
            conf = 0.60 + 0.30 * rng.random() if correct else 0.45 + 0.25 * rng.random()
        return MechanismOutput(ans, round(conf, 3), self.price, self.latency,
                               {"mock": True, "kind": "S1"})


class MockLLM(BaseAdapter):
    """Generative stand-in: can express any contract. Priced like a real LLM tier."""

    BASE_ACC = {  # frontier tier; cheap tier scaled down in factory
        "intent": 0.97, "sentiment": 0.93, "nli": 0.90,
        "factoid": 0.92, "multihop": 0.85, "math": 0.88}

    def __init__(self, name: str = "MockLLM-frontier", price_per_call: float = 0.0836,
                 latency_ms: float = 11000.0, acc_scale: float = 1.0, seed: int = 0):
        self.name = name
        self.price = price_per_call
        self.latency = latency_ms
        self.acc_scale = acc_scale
        self.seed = seed

    def _acc(self, item: Item) -> float:
        a = self.BASE_ACC.get(item.family, 0.85) * self.acc_scale
        a -= 0.04 * (item.hops - 1)
        a -= 0.07 if item.ambiguity == "high" else 0.0
        a -= 0.06 if item.knowledge == "external" else 0.0
        return max(0.35, min(0.99, a))

    def predict(self, item: Item, contract: Contract) -> MechanismOutput:
        rng = _rng(self.seed, item.id, contract.output_type, self.name)
        correct = rng.random() < self._acc(item)
        if contract.output_type in ("choice", "nullable"):
            ls = contract.label_space or ["?"]
            ans = f"The answer is {item.gold_label}." if correct else f"The answer is {rng.choice([l for l in ls if l != item.gold_label] or ls)}."
        elif contract.output_type == "label_rationale":
            ls = contract.label_space or ["?"]
            if correct:
                label = item.gold_label
            else:
                label = _rng(self.seed, item.id, "wrong").choice(
                    [l for l in ls if l != item.gold_label] or ls)
            ans = f"{label} — because the question is best resolved by the reasoning above."
        elif contract.output_type == "score":
            gold = float(item.gold_label) if _is_float(item.gold_label) else 0.5
            ans = f"{gold:.2f}" if correct else f"{min(1.0, max(0.0, gold + 0.25)):.2f}"
        else:  # free_text
            ans = item.gold_text if correct else "The available evidence is inconclusive."
        return MechanismOutput(ans, None, self.price, self.latency,
                               {"mock": True, "kind": "LLM"})


class HybridH3(BaseAdapter):
    """Split-contract hybrid: S1 decides (typed), LLM writes the rationale."""
    name = "Hybrid-H3"

    def __init__(self, s1: BaseAdapter, llm: BaseAdapter):
        self.s1, self.llm = s1, llm

    def predict(self, item: Item, contract: Contract) -> MechanismOutput:
        if not contract.decomposable():
            raise InadmissibleContract("HybridH3 expects a decomposable contract")
        dec_c, gen_c = contract.decompose()
        o1 = self.s1.predict(item, dec_c)      # raises if typed part impossible
        o2 = self.llm.predict(item, gen_c)
        return MechanismOutput(f"{o1.answer} — {o2.answer}", o1.confidence,
                               o1.cost_usd + o2.cost_usd, o1.latency_ms + o2.latency_ms,
                               {"mock": True, "kind": "HYBRID"})


class JevAdapter(BaseAdapter):
    """Real TypeSafe Jev API slot — fill in when the key arrives. Interface is frozen."""
    name = "Jev"

    def predict(self, item: Item, contract: Contract) -> MechanismOutput:
        raise NotImplementedError(
            "JevAdapter needs API access (TypeSafe early access). Use MockS1 until then.")


class LLMAdapter(BaseAdapter):
    """Real LLM API slot (OpenAI/Anthropic/open-weight) — fill in when the key arrives."""
    name = "LLM"

    def predict(self, item: Item, contract: Contract) -> MechanismOutput:
        raise NotImplementedError("LLMAdapter needs an API key. Use MockLLM until then.")


# ---- validator ------------------------------------------------------------

def validate(contract: Contract, answer: str):
    """Returns (valid, parsed). Parsed value is what scoring compares to gold."""
    a = (answer or "").strip()
    if contract.output_type in ("choice", "nullable"):
        ls = contract.label_space or []
        if a in ls:
            return True, a
        for l in sorted(ls, key=len, reverse=True):        # longest label first
            if re.search(rf"\b{re.escape(l)}\b", a):
                return True, l
        return False, ""
    if contract.output_type == "score":
        try:
            v = float(a if not re.search(r"[A-Za-z]", a) else re.search(r"[-+]?\d*\.?\d+", a).group(0))
        except (ValueError, AttributeError):
            return False, ""
        return (0.0 <= v <= 1.0), (f"{v:.2f}" if 0.0 <= v <= 1.0 else "")
    if contract.output_type == "free_text":
        return (len(a) > 0), a
    if contract.output_type == "label_rationale":
        dec_c, _ = contract.decompose()
        head = a.split("—", 1)[0].split("-", 1)[0] if ("—" in a or "-" in a) else a
        ok_l, parsed = validate(dec_c, head)
        rationale = a.split("—", 1)[1].strip() if "—" in a else ""
        ok_r = len(rationale) >= 5 or len(a) > 12
        return (ok_l and ok_r), parsed
    return False, ""


def _is_float(s: str) -> bool:
    try:
        float(s)
        return True
    except ValueError:
        return False
