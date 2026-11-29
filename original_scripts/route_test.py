"""Routing-accuracy test for HARP (and simple baselines). NO Gemini or Jev calls.

Ground truth = routing_label_spec.md (task-type rules, written before any result).
Predicted route = harp_route() (admissibility gate -> difficulty) then the confidence gate
(S1 answer accepted only if its confidence >= TAU_C; otherwise deferred to S2).
S1 = the local trained model (free).

Two sets:
  A. dataset rows: test split of bench_v02, each prompt in its 3 paired contract forms.
  B. hand-written rows: open-ended (S2), closed simple (S1), trap (S2 in choice format),
     math-as-choice (S2). Written by the assistant before this test ran.

Usage: python3 route_test.py
"""
import json
import os
from collections import Counter, defaultdict

from bench import Item, Contract, render_paired, admissible
from harp import harp_route
from textmodel import TrainedS1, TrainedMCQ
from adapters import InadmissibleContract
from run_v02 import load_items, TypedS1, SEMANTIC, MCQ_FAM
import usage_guard  # noqa: F401  (imported to show no network path is used here)

ROOT = os.path.dirname(os.path.abspath(__file__))
TAU_C = 0.65

# ---------------- B. hand-written routing set ----------------
def T(name, fam, prompt, otype, label_space=None, hops=1, amb="low", kn="given"):
    return dict(id=name, family=fam, prompt=prompt, output_type=otype,
                label_space=label_space, hops=hops, ambiguity=amb, knowledge=kn)

OPEN = [
    "Pick a colour theme for my website UI and explain why it suits a finance app.",
    "What colour palette would work best for a children's education website?",
    "Suggest a name for my bakery's website.",
    "Write a tagline for an eco-friendly water bottle brand.",
    "How should I structure the homepage of a SaaS landing page?",
    "Which font pairing would feel modern but warm for a travel blog?",
    "Should I accept a job offer with higher pay but a longer commute?",
    "Write a short opening paragraph for a mystery novel set in Mumbai.",
    "What gift would suit a colleague who is retiring after 30 years?",
    "Compare two caching approaches for a web service and recommend one.",
    "Draft a polite email asking my landlord to fix a leaking tap.",
    "What are the pros and cons of remote work for a small team?",
    "Suggest three weekend activities in Bengaluru for a family with young kids.",
    "Explain why my sourdough bread is dense and what to change.",
    "Describe the mood I should aim for in a wedding invitation design.",
    "Which programming language should a first-time coder learn, and why?",
    "Write a product description for a handmade leather wallet.",
    "How can I make my resume stand out for a UX design role?",
    "What logo style suits a quiet meditation app?",
    "Plan a five-day itinerary for Kerala focused on food.",
    "Give an opinion on whether tabs or spaces are better for a team codebase.",
    "What would make a dinner party invitation feel warm but not formal?",
    "Propose a colour scheme for a dark-mode mobile app.",
    "Summarise the trade-offs between PostgreSQL and MongoDB for an analytics product.",
    "Write a motivational opening for a school sports day speech.",
    "Which camera is better for a beginner vlogger, and why?",
    "How should I phrase an apology to a customer whose order arrived late?",
    "Suggest icons that would represent a budgeting feature.",
    "Write a short bio for a freelance photographer who specialises in weddings.",
    "What are good ways to onboard a new engineer in their first week?",
    "Give me a one-line hook for a podcast episode about urban gardening.",
    "What theme suits a Diwali sale banner for an online clothing store?",
    "Is it better to build an MVP prototype in React or plain HTML?",
    "Describe how a cosy coffee shop website should feel to visitors.",
    "Recommend a colour for a call-to-action button on a green brand site.",
    "Write three alternative titles for my blog post about remote learning.",
    "What is a fair way to split rent between three flatmates with different room sizes?",
    "Design a simple onboarding flow for a fitness app and justify each step.",
    "Which tone should a rejection letter to a job applicant use?",
    "Suggest a menu theme for a rooftop restaurant in Goa.",
]
CLOSED = [
    ("sentiment", "Classify the sentiment: 'The delivery was fast and the box was intact.'", ["positive", "negative", "neutral"]),
    ("sentiment", "Classify the sentiment: 'Not bad at all, I expected much worse.'", ["positive", "negative"]),
    ("intent", "Which banking intent is this? 'My card was declined at the shop.'", ["card_declined", "transfer_failed", "balance_query", "other"]),
    ("intent", "Which support queue should handle this? 'I forgot my password.'", ["account", "billing", "technical"]),
    ("intent", "Which support queue should handle this? 'I was charged twice for one order.'", ["account", "billing", "technical"]),
    ("intent", "Which support queue should handle this? 'The app crashes when I open settings.'", ["account", "billing", "technical"]),
    ("nli", "Premise: 'A man is playing guitar.' Hypothesis: 'A person is making music.' Entailment, neutral or contradiction?", ["entailment", "neutral", "contradiction"]),
    ("nli", "Premise: 'The shop is closed today.' Hypothesis: 'The shop is open today.' Entailment, neutral or contradiction?", ["entailment", "neutral", "contradiction"]),
    ("sentiment", "Classify the sentiment: 'Worst purchase of my year, total waste.'", ["positive", "negative"]),
    ("sentiment", "Classify the sentiment: 'The seat was fine, nothing special.'", ["positive", "negative", "neutral"]),
    ("intent", "Which banking intent is this? 'How much money is in my savings account?'", ["card_declined", "transfer_failed", "balance_query", "other"]),
    ("intent", "Which banking intent is this? 'I want to send money to my brother.'", ["card_declined", "transfer_failed", "transfer", "balance_query", "other"]),
    ("intent", "Which support queue should handle this? 'My invoice shows the wrong amount.'", ["account", "billing", "technical"]),
    ("intent", "Which support queue should handle this? 'Please reset my two-factor login.'", ["account", "billing", "technical"]),
    ("nli", "Premise: 'Two dogs run across a field.' Hypothesis: 'Animals are outside.' Entailment, neutral or contradiction?", ["entailment", "neutral", "contradiction"]),
    ("nli", "Premise: 'She bought a red car.' Hypothesis: 'She owns a vehicle.' Entailment, neutral or contradiction?", ["entailment", "neutral", "contradiction"]),
    ("spam", "Is this message spam? 'You won a free cruise, click now!!!'", ["spam", "not_spam"]),
    ("spam", "Is this message spam? 'Your meeting moved to 3 pm, see you there.'", ["spam", "not_spam"]),
    ("language", "Which language is this sentence in? 'Main ghar ja raha hoon.'", ["English", "Hindi"]),
    ("language", "Which language is this sentence in? 'The bus leaves at nine.'", ["English", "Hindi"]),
    ("topic", "Which topic is this headline? 'Sensex rises 2% on bank gains.'", ["sports", "politics", "business"]),
    ("topic", "Which topic is this headline? 'Local team wins the district final.'", ["sports", "politics", "business"]),
    ("toxicity", "Is this comment toxic? 'Thanks for the helpful answer.'", ["toxic", "not_toxic"]),
    ("toxicity", "Is this comment toxic? 'Go away, nobody wants you here.'", ["toxic", "not_toxic"]),
    ("urgency", "Is this ticket urgent? 'The whole site is down for all customers.'", ["urgent", "not_urgent"]),
    ("urgency", "Is this ticket urgent? 'Could you add a dark-mode option someday?'", ["urgent", "not_urgent"]),
    ("sentiment", "Classify the sentiment: 'Absolutely loved the staff and the food.'", ["positive", "negative", "neutral"]),
    ("intent", "Which support queue should handle this? 'My refund has not arrived after 10 days.'", ["account", "billing", "technical"]),
]
TRAP = [  # choice format, but the task needs judgement -> S2 by rule 6
    "Which of these three stocks should I buy for retirement? [A, B, C]",
    "Which colour should my website use to feel trustworthy? [red, blue, green]",
    "Which of these two job offers should I take? [offer_1, offer_2]",
    "Which holiday destination is best for me? [Goa, Ladakh, Kerala]",
    "Which of these two logos looks more professional? [A, B]",
    "Which tone fits my apology email best? [formal, casual]",
    "Which dinner menu would impress my in-laws? [biryani, pasta, dosa]",
    "Which laptop should I buy for video editing? [model_x, model_y]",
    "Which name is better for my new cafe? [Brew Lane, Chai Corner]",
    "Which of these three poems is the most moving? [A, B, C]",
]
MATH_CHOICE = [  # multi-step arithmetic in choice format -> S2 by rule 2 (hops=2)
    ("A shop sells pens at Rs 12 each. I buy 7 and pay with Rs 100. What change do I get? [16, 20, 24, 84]", 2),
    ("A train travels 60 km in 45 minutes. What is its speed in km/h? [60, 80, 90, 120]", 2),
    ("What is 17 times 23? [391, 381, 401, 411]", 1),
]


def handwritten_rows():
    rows = []
    for i, p in enumerate(OPEN):
        rows.append(dict(source="handwritten", kind="open_ended", label="S2",
                         item=Item(id=f"open-{i:02d}", family="open_ended", prompt=p, gold_label="",
                                   gold_text="", label_space=None, hops=1, ambiguity="low", knowledge="given"),
                         contract=Contract("free_text", max_chars=300)))
    for i, (fam, p, ls) in enumerate(CLOSED):
        rows.append(dict(source="handwritten", kind="closed_simple", label="S1",
                         item=Item(id=f"closed-{i:02d}", family=fam, prompt=p, gold_label=ls[0],
                                   gold_text="", label_space=ls, hops=1, ambiguity="low", knowledge="given"),
                         contract=Contract("choice", label_space=ls)))
    for i, p in enumerate(TRAP):
        ls = p[p.index("[") + 1:p.index("]")].split(", ")
        rows.append(dict(source="handwritten", kind="trap_choice_needs_judgement", label="S2",
                         item=Item(id=f"trap-{i:02d}", family="open_ended", prompt=p, gold_label="",
                                   gold_text="", label_space=ls, hops=1, ambiguity="low", knowledge="given"),
                         contract=Contract("choice", label_space=ls)))
    for i, (p, hops) in enumerate(MATH_CHOICE):
        ls = p[p.index("[") + 1:p.index("]")].split(", ")
        rows.append(dict(source="handwritten", kind="math_choice", label="S2",
                         item=Item(id=f"math-{i:02d}", family="math", prompt=p, gold_label="",
                                   gold_text="", label_space=ls, hops=hops, ambiguity="low", knowledge="given"),
                         contract=Contract("choice", label_space=ls)))
    return rows


# ---------------- A. dataset rows (test split) ----------------
def dataset_rows(items, meta):
    rows = []
    for it in items:
        if meta[it.id].get("split") != "test":
            continue
        for ctype, (contract, _gold) in render_paired(it).items():
            if it.family in ("sentiment", "intent", "nli"):
                label = "S1" if contract.is_typed() else "S2"
            elif it.family == "factoid":
                label = "S1" if contract.is_typed() else "S2"
            else:  # math, multihop
                label = "S2"
            rows.append(dict(source="dataset", kind=f"{it.family}:{ctype}", label=label,
                             item=it, contract=contract))
    return rows


def main():
    items, meta = load_items()
    # same S1 training as run_v02 (train split + downloaded pools); local, no network
    import json as _j

    class _PoolItem:
        def __init__(self, prompt, gold_label, family):
            self.prompt, self.gold_label, self.family = prompt, gold_label, family
    pool = []
    pp = os.path.join(ROOT, "data", "train_pool.jsonl")
    if os.path.exists(pp):
        for line in open(pp):
            d = _j.loads(line)
            pool.append(_PoolItem(d["prompt"], d["gold_label"], d["family"]))
    train = [i for i in items if meta[i.id].get("split") == "train"]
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
    typed = TypedS1(TrainedS1().fit(sem_train), TrainedMCQ().fit([i for i in train if i.family in MCQ_FAM]))

    all_rows = dataset_rows(items, meta) + handwritten_rows()
    results = []
    for r in all_rows:
        it, c = r["item"], r["contract"]
        route = harp_route(it, c)
        conf = None
        if route == "S1":
            try:
                out = typed.predict(it, c)
                conf = out.confidence
                if conf is None or conf < TAU_C:
                    route = "S2"          # confidence gate: S1 defers to S2
                    r["deferred"] = True
            except InadmissibleContract:
                route = "S2"
        r.update(pred=route, conf=conf)
        results.append(r)

    with open(os.path.join(ROOT, "logs", "routing_test_rows.jsonl"), "w") as f:
        for r in results:
            f.write(json.dumps({k: v for k, v in r.items() if k not in ("item", "contract")}) + "\n")

    def summarise(sub, name):
        n = len(sub)
        if n == 0:
            return f"{name}: no rows\n"
        acc = sum(r["pred"] == r["label"] for r in sub) / n
        conf = Counter((r["label"], r["pred"]) for r in sub)
        over = sum(1 for r in sub if r["label"] == "S2" and r["pred"] == "S1")   # risky: S2 work sent to S1
        under = sum(1 for r in sub if r["label"] == "S1" and r["pred"] == "S2")  # wasteful: S1 work sent to S2
        s = f"{name}: n={n}  routing accuracy={acc:.3f}  S2-work-sent-to-S1={over}  S1-work-sent-to-S2={under}\n"
        s += f"   confusion (label->pred): " + ", ".join(f"{a}->{b}:{k}" for (a, b), k in sorted(conf.items())) + "\n"
        return s

    out = ["# Routing-accuracy test (HARP, no model calls)\n",
           f"TAU_D (difficulty) = harp.TAU_D; TAU_C (confidence) = {TAU_C}. Labels: routing_label_spec.md.\n",
           "## Dataset rows (test split, 3 paired contracts; labels mirror family, see caveat)\n",
           summarise([r for r in results if r["source"] == "dataset"], "ALL dataset")]
    kinds = sorted({r["kind"] for r in results if r["source"] == "dataset"})
    for k in kinds:
        out.append(summarise([r for r in results if r["source"] == "dataset" and r["kind"] == k], "  " + k))
    out += ["\n## Hand-written rows (not built from the feature rules)\n",
            summarise([r for r in results if r["source"] == "handwritten"], "ALL hand-written")]
    for k in ["open_ended", "closed_simple", "trap_choice_needs_judgement", "math_choice"]:
        out.append(summarise([r for r in results if r["kind"] == k], "  " + k))
    misses = [r for r in results if r["source"] == "handwritten" and r["pred"] != r["label"]]
    out.append("\n## Hand-written misses\n")
    for r in misses:
        out.append(f"- [{r['kind']}] label={r['label']} pred={r['pred']} conf={r['conf']} :: {r['item'].prompt[:110]}")
    txt = "\n".join(out)
    with open(os.path.join(ROOT, "logs", "routing_test_summary.md"), "w") as f:
        f.write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
