"""S1S2-Bench core: contracts, admissibility, items, paired-contract renderer, sample data.

Formal spec: s1s2_routing_literature_and_plan.md §12, s1s2_benchmark_algorithm.md Parts I-II.
Admissibility (plan §12.2):
    A(z,k) = 1[k ⊆ K] · 1[Y_k enumerable] · 1[coverage satisfied] · 1[|x| <= W_S1]
with K = {Choice, Score, Noul}.
"""
from dataclasses import dataclass, field
from typing import Optional, List, Tuple, Dict

# ---- contract layer -------------------------------------------------------

TYPED_TYPES = {"choice", "score", "nullable"}
W_S1 = 32000  # Jev state-context window (tokens), vendor docs


@dataclass
class Contract:
    """Output contract k the application demands for a task instance."""
    output_type: str                       # choice | score | nullable | free_text | label_rationale
    label_space: Optional[List[str]] = None
    oos_option: bool = False               # label space carries an explicit out-of-scope label
    coverage_required: bool = False        # application demands abstention/OOS coverage
    max_chars: Optional[int] = None

    def is_typed(self) -> bool:
        return self.output_type in TYPED_TYPES

    def decomposable(self) -> bool:
        return self.output_type == "label_rationale"

    def decompose(self) -> Tuple["Contract", "Contract"]:
        """Split into typed decision contract + generation contract (hybrid H3)."""
        assert self.decomposable()
        dec = Contract("choice", self.label_space, self.oos_option,
                       self.coverage_required)
        gen = Contract("free_text", max_chars=self.max_chars)
        return dec, gen


def admissible(contract: Contract, prompt_tokens: int = 0) -> bool:
    """A(z, k): may a typed S1 mechanism legally express this contract at all?"""
    if not contract.is_typed():
        return False                                       # k ⊄ K
    if contract.output_type in ("choice", "nullable"):
        if not contract.label_space or len(contract.label_space) < 2:
            return False                                   # Y_k not enumerable
        if contract.coverage_required and not contract.oos_option:
            return False                                   # coverage unsatisfied
    return prompt_tokens <= W_S1                           # context fit


# ---- items ----------------------------------------------------------------

@dataclass
class Item:
    id: str
    family: str                    # intent|sentiment|nli|factoid|multihop|math
    prompt: str
    gold_label: str                # gold answer under typed rendering
    gold_text: str                 # gold answer under free-form rendering
    label_space: Optional[List[str]] = None
    hops: int = 1
    ambiguity: str = "low"         # low|high
    knowledge: str = "given"       # given|external
    oos: bool = False
    stake: str = "low"             # low|high (risk layer)

    def prompt_tokens(self) -> int:
        return max(1, len(self.prompt) // 4)


VariantMap = Dict[str, Tuple[Contract, str]]


def render_paired(item: Item) -> VariantMap:
    """Paired-contract trick: same item, three contracts. Returns {ctype: (contract, gold)}."""
    ls = item.label_space
    cov = item.family == "intent"          # intent workloads require OOS coverage
    oos = bool(ls) and ("OOS" in ls)
    return {
        "label_only": (
            Contract("choice", ls, oos_option=oos, coverage_required=cov),
            item.gold_label,
        ),
        "label_rationale": (
            Contract("label_rationale", ls, oos_option=oos, coverage_required=cov),
            item.gold_label,
        ),
        "free_form": (
            Contract("free_text"),
            item.gold_text,
        ),
    }


# ---- built-in sample data (offline-capable seed set; public datasets replace it later) ----

INTENT_LS = ["order_status", "billing_error", "human_agent", "refund_request",
             "product_question", "account_access", "delivery_delay", "cancel_order",
             "feedback", "complaint", "other", "OOS"]
SENT_LS = ["positive", "negative", "mixed"]
NLI_LS = ["entailment", "neutral", "contradiction"]
MCQ_LS = ["A", "B", "C", "D"]
YN_LS = ["yes", "no"]

SAMPLE_ITEMS: List[Item] = [
    # intent (4)
    Item("int-01", "intent", "Where is my order right now?", "order_status",
         "Your order status can be checked in the tracking page.", INTENT_LS, 1),
    Item("int-02", "intent", "My card was charged twice this month.", "billing_error",
         "You appear to have been double charged; billing can reverse it.", INTENT_LS, 1),
    Item("int-03", "intent", "Can I speak to a human agent please?", "human_agent",
         "Connecting you to a human agent.", INTENT_LS, 1),
    Item("int-04", "intent", "Tell me a joke about penguins.", "OOS",
         "Why don't penguins like talking to strangers? They find it ice-olating.",
         INTENT_LS, 1, oos=True),
    # sentiment (3)
    Item("sen-01", "sentiment", "The battery lasts forever but the screen flickers constantly.",
         "mixed", "The battery life is excellent, but the screen flickers constantly.",
         SENT_LS, 1, ambiguity="high"),
    Item("sen-02", "sentiment", "Absolutely love this — best purchase all year.",
         "positive", "The reviewer loves the product and calls it the best purchase of the year.",
         SENT_LS, 1),
    Item("sen-03", "sentiment", "It broke after two days. Waste of money.",
         "negative", "The product broke after two days and the reviewer calls it a waste of money.",
         SENT_LS, 1),
    # nli (3)
    Item("nli-01", "nli", "Premise: A man is playing a guitar on stage. Hypothesis: A musician is performing.",
         "entailment", "The premise entails the hypothesis: the man on stage is a performing musician.",
         NLI_LS, 1),
    Item("nli-02", "nli", "Premise: Two dogs run through a park. Hypothesis: The dogs are chasing a cat.",
         "neutral", "The premise neither entails nor contradicts the hypothesis.",
         NLI_LS, 1, ambiguity="high"),
    Item("nli-03", "nli", "Premise: The store is closed on Sundays. Hypothesis: The store opens every day.",
         "contradiction", "The hypothesis contradicts the premise: the store is not open every day.",
         NLI_LS, 1),
    # factoid MCQ (4)
    Item("fac-01", "factoid", "What is the capital of Australia? A) Sydney B) Melbourne C) Canberra D) Perth",
         "C", "Canberra", MCQ_LS, 1),
    Item("fac-02", "factoid", "Which planet is known as the Red Planet? A) Venus B) Mars C) Jupiter D) Mercury",
         "B", "Mars", MCQ_LS, 1),
    Item("fac-03", "factoid", "Who wrote '1984'? A) Huxley B) Orwell C) Bradbury D) Atwood",
         "B", "George Orwell", MCQ_LS, 1),
    Item("fac-04", "factoid", "What is the chemical symbol for gold? A) Go B) Gd C) Au D) Ag",
         "C", "Au", MCQ_LS, 1),
    # multi-hop reasoning (5) — the hard-but-typed cells
    Item("mh-01", "multihop", "Did Aristotle use a laptop? Answer yes or no.",
         "no", "No — Aristotle lived in ancient Greece, long before laptops existed.",
         YN_LS, 2),
    Item("mh-02", "multihop", "Was the creator of the iPhone born in the same century as the first powered airplane flight? Answer yes or no.",
         "yes", "Yes — Steve Jobs was born in 1955 and the Wright brothers flew in 1903, both in the 20th century.",
         YN_LS, 2),
    Item("mh-03", "multihop", "Is the Eiffel Tower taller than the Statue of Liberty? Answer yes or no.",
         "yes", "Yes — the Eiffel Tower is about 330 m tall versus about 93 m for the Statue of Liberty.",
         YN_LS, 1),
    Item("mh-04", "multihop", "Did any country land a spacecraft on the Moon before 1950? Answer yes or no.",
         "no", "No — the first Moon landing was in 1969.", YN_LS, 2,
         knowledge="external"),
    Item("mh-05", "multihop", "Would a violinist born in 1990 have been alive when the Berlin Wall fell? Answer yes or no.",
         "yes", "Yes — the Berlin Wall fell in 1989 and the violinist was born in 1990, so by 1990 they were alive; the question asks about being alive *after* the event, which holds.",
         YN_LS, 2, ambiguity="high"),
    # math (5) — MCQ elicitation + free-form gold
    Item("mth-01", "math", "What is 2 + 3? A) 4 B) 5 C) 6 D) 7", "B", "5", MCQ_LS, 1),
    Item("mth-02", "math", "A book costs $12. You buy 3 books with a 10% discount. What is the total? A) $32.40 B) $36.00 C) $33.00 D) $34.20",
         "A", "32.40", MCQ_LS, 2),
    Item("mth-03", "math", "If x + 7 = 12, what is x? A) 4 B) 5 C) 6 D) 19", "B", "5", MCQ_LS, 1),
    Item("mth-04", "math", "A train travels 120 km in 2 hours, then 180 km in 3 hours. What is its average speed in km/h? A) 55 B) 60 C) 65 D) 70",
         "B", "60", MCQ_LS, 2),
    Item("mth-05", "math", "What is 15% of 80? A) 10 B) 12 C) 15 D) 20", "B", "12", MCQ_LS, 1),
]


def load_sample() -> List[Item]:
    return list(SAMPLE_ITEMS)
