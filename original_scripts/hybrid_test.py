"""Offline test of the gated hybrid: routing accuracy, decision accuracy on HYBRID routes,
escalation rate, and a mechanism smoke test. NO network calls (stub explanation writer).

Labels: v2 hybrid rules (routing_label_spec.md, section 'v2'). v2 was defined AFTER the v1
routing run, because v1 labelled explanation contracts S2 without a hybrid option. v1 results
are kept in logs/routing_test_summary.md and are reported next to v2.
"""
import json
import os
from collections import Counter

from bench import Item, Contract, render_paired
from adapters import BaseAdapter, MechanismOutput, validate
from textmodel import TrainedS1, TrainedMCQ
from adapters import InadmissibleContract
from run_v02 import load_items, TypedS1, SEMANTIC, MCQ_FAM
from harp import harp_route
from hybrid import HybridGated, route_hybrid, route_hybrid_v3, TAU_C

ROOT = os.path.dirname(os.path.abspath(__file__))

# (prompt, output options, gold label or "", v2 label)
HAND = [
    ("Classify the sentiment of this review and explain briefly: 'The delivery was fast and the box was intact.'", ["positive", "negative", "neutral"], "positive", "HYBRID"),
    ("Classify the sentiment and say why: 'The battery died within a day.'", ["positive", "negative"], "negative", "HYBRID"),
    ("Which support queue should handle this, and why? 'I forgot my password.'", ["account", "billing", "technical"], "account", "HYBRID"),
    ("Which support queue should handle this, and why? 'I was charged twice for one order.'", ["account", "billing", "technical"], "billing", "HYBRID"),
    ("Which banking intent is this, with a short reason? 'My card was declined at the shop.'", ["card_declined", "transfer_failed", "balance_query", "other"], "card_declined", "HYBRID"),
    ("Is this message spam? Explain in one line. 'You won a free cruise, click now!!!'", ["spam", "not_spam"], "spam", "HYBRID"),
    ("Is this ticket urgent? Give a reason. 'The whole site is down for all customers.'", ["urgent", "not_urgent"], "urgent", "HYBRID"),
    ("Premise: 'A man is playing guitar.' Hypothesis: 'A person is making music.' Entailment, neutral or contradiction? Explain briefly.", ["entailment", "neutral", "contradiction"], "entailment", "HYBRID"),
    ("Premise: 'The shop is closed today.' Hypothesis: 'The shop is open today.' Entailment, neutral or contradiction? Give a reason.", ["entailment", "neutral", "contradiction"], "contradiction", "HYBRID"),
    ("Which topic is this headline, and why? 'Sensex rises 2% on bank gains.'", ["sports", "politics", "business"], "business", "HYBRID"),
    ("Which language is this sentence in, with a reason? 'Main ghar ja raha hoon.'", ["English", "Hindi"], "Hindi", "HYBRID"),
    ("Is this comment toxic? Explain. 'Go away, nobody wants you here.'", ["toxic", "not_toxic"], "toxic", "HYBRID"),
    ("Classify the sentiment and explain: 'Absolutely loved the staff and the food.'", ["positive", "negative", "neutral"], "positive", "HYBRID"),
    ("Which support queue, and why? 'My refund has not arrived after 10 days.'", ["account", "billing", "technical"], "billing", "HYBRID"),
    ("Which support queue should handle this? Justify. 'The app crashes when I open settings.'", ["account", "billing", "technical"], "technical", "HYBRID"),
    ("Is this message spam? Justify briefly. 'Your meeting moved to 3 pm, see you there.'", ["spam", "not_spam"], "not_spam", "HYBRID"),
    ("Classify the sentiment and say why: 'Worst purchase of my year, total waste.'", ["positive", "negative"], "negative", "HYBRID"),
    ("Which language is this sentence in? Explain. 'The bus leaves at nine.'", ["English", "Hindi"], "English", "HYBRID"),
    ("Is this comment toxic? Explain. 'Thanks for the helpful answer.'", ["toxic", "not_toxic"], "not_toxic", "HYBRID"),
    ("Which topic is this headline, and why? 'Local team wins the district final.'", ["sports", "politics", "business"], "sports", "HYBRID"),
    # judgement + explanation: must NOT be hybrid
    ("Which colour should my website use to feel trustworthy? Explain your choice.", ["red", "blue", "green"], "", "S2"),
    ("Which of these two job offers should I take, and why?", ["offer_1", "offer_2"], "", "S2"),
    ("Which holiday destination is best for me, and why?", ["Goa", "Ladakh", "Kerala"], "", "S2"),
    ("Which tone fits my apology email best, and why?", ["formal", "casual"], "", "S2"),
    ("Which name is better for my new cafe, and why?", ["Brew Lane", "Chai Corner"], "", "S2"),
    ("Which of these three stocks should I buy for retirement, and why?", ["A", "B", "C"], "", "S2"),
    ("Which laptop should I buy for video editing, and why?", ["model_x", "model_y"], "", "S2"),
    ("Which dinner menu would impress my in-laws, and why?", ["biryani", "pasta", "dosa"], "", "S2"),
    # multi-step reasoning + explanation: S2
    ("A shop sells pens at Rs 12 each. I buy 7 and pay with Rs 100. Which is my change, and why? [16, 20, 24, 84]", ["16", "20", "24", "84"], "16", "S2"),
    ("A train travels 60 km in 45 minutes. Its speed in km/h, and why? [60, 80, 90, 120]", ["60", "80", "90", "120"], "80", "S2"),
]


class StubExplainer(BaseAdapter):
    """Offline stand-in for the S2 explanation writer. Returns a fixed sentence, zero cost."""
    name = "stub-explainer"

    def predict(self, item, contract):
        return MechanismOutput("This follows from the wording of the text.", 1.0, 0.0, 0.0,
                               {"stub": True})


def build_s1():
    items, meta = load_items()
    from run_v02 import SEMANTIC as _S
    class _P:
        def __init__(self, prompt, gold_label, family):
            self.prompt, self.gold_label, self.family = prompt, gold_label, family
    pool = []
    pp = os.path.join(ROOT, "data", "train_pool.jsonl")
    if os.path.exists(pp):
        for line in open(pp):
            d = json.loads(line)
            pool.append(_P(d["prompt"], d["gold_label"], d["family"]))
    train = [i for i in items if meta[i.id].get("split") == "train"]
    allowed = set()
    for i in train:
        if i.family == "intent" and i.label_space:
            allowed.update(i.label_space)
    sem = [i for i in train if i.family in _S]
    for p in pool:
        if p.family in ("intent", "sentiment", "nli"):
            if p.family == "intent" and allowed and p.gold_label not in allowed:
                continue
            sem.append(p)
    typed = TypedS1(TrainedS1().fit(sem), TrainedMCQ().fit([i for i in train if i.family in MCQ_FAM]))
    return items, meta, typed


def dataset_hybrid_rows(items, meta):
    rows = []
    for it in items:
        if meta[it.id].get("split") != "test":
            continue
        contract = render_paired(it)["label_rationale"][0]
        if it.family in ("sentiment", "intent", "nli"):
            label = "HYBRID"
        else:                      # factoid, math, multihop: decision needs knowledge or reasoning
            label = "S2"
        rows.append(dict(source="dataset", kind=it.family, item=it, contract=contract,
                         gold=it.gold_label, label=label))
    return rows


def hand_rows():
    rows = []
    for i, (p, opts, gold, lab) in enumerate(HAND):
        ls = opts
        hops = 2 if p.startswith("A ") or p.startswith("A train") else 1
        # task family, assigned from the TASK (declared before the v3 run, not from outcomes)
        pl = p.lower()
        if hops == 2:
            fam = "math"
        elif "sentiment" in pl or "review" in pl:
            fam = "sentiment"
        elif "premise" in pl:
            fam = "nli"
        elif "support queue" in pl or "banking intent" in pl:
            fam = "intent"
        elif any(k in pl for k in ("spam", "toxic", "urgent", "which language", "topic")):
            fam = "other_closed"          # closed decisions S1 was NOT trained on
        else:
            fam = "judgement"              # colour, offer, holiday, tone, name, stocks, laptop, menu
        it = Item(id=f"hand-{i:02d}", family=fam, prompt=p, gold_label=gold, gold_text="",
                  label_space=ls, hops=hops, ambiguity="low", knowledge="given")
        rows.append(dict(source="handwritten", kind=("decision+explanation" if gold else "judgement+explanation"),
                         item=it, contract=Contract("label_rationale", ls), gold=gold, label=lab))
    return rows


def main():
    items, meta, typed = build_s1()
    rows = dataset_hybrid_rows(items, meta) + hand_rows()
    out_rows = []
    for r in rows:
        it, c = r["item"], r["contract"]
        dec, _ = c.decompose()
        conf, s1_label = None, None
        if admissible_dec(dec, it):
            try:
                o = typed.predict(it, dec)
                conf, s1_label = o.confidence, o.answer
            except InadmissibleContract:
                pass
        pred = route_hybrid(it, c, conf)
        pred3 = route_hybrid_v3(it, c, conf)
        r.update(pred=pred, pred_v3=pred3, conf=conf, s1_label=s1_label)
        out_rows.append(r)

    # ungated v1 rule for comparison
    for r in out_rows:
        r["pred_v1"] = harp_route(r["item"], r["contract"])

    def stats(sub, name):
        if not sub:
            return f"{name}: no rows\n"
        n = len(sub)
        acc = sum(r["pred"] == r["label"] for r in sub) / n
        acc_v1 = sum(r["pred_v1"] == r["label"] for r in sub) / n
        hyb = [r for r in sub if r["pred"] == "HYBRID"]
        dec_acc = None
        gold_rows = [r for r in hyb if r.get("gold")]
        if gold_rows:
            dec_acc = sum(r["s1_label"] == r["gold"] for r in gold_rows) / len(gold_rows)
        wrong_hyb = sum(1 for r in hyb if r["label"] != "HYBRID")
        missed_hyb = sum(1 for r in sub if r["label"] == "HYBRID" and r["pred"] != "HYBRID")
        acc3 = sum(r["pred_v3"] == r["label"] for r in sub) / n
        s = (f"{name}: n={n}  routing acc v3 (domain gate)={acc3:.3f}  v2={acc:.3f}  (v1 ungated rule={acc_v1:.3f})  "
             f"HYBRID routes={len(hyb)}  wrongly sent to HYBRID={wrong_hyb}  "
             f"missed HYBRID={missed_hyb}\n")
        if dec_acc is not None:
            s += f"   decision accuracy on HYBRID routes (S1 label vs gold, n={len(gold_rows)}) = {dec_acc:.3f}\n"
        s += "   confusion (v2 label->pred): " + ", ".join(
            f"{a}->{b}:{k}" for (a, b), k in sorted(Counter((r['label'], r['pred']) for r in sub).items())) + "\n"
        return s

    text = ["# Gated hybrid: offline routing and decision test (no model calls)\n",
            f"TAU_C = {TAU_C}, TAU_D = harp.TAU_D. Labels: v2 (routing_label_spec.md).\n",
            "## Dataset explanation rows (test split)\n",
            stats([r for r in out_rows if r["source"] == "dataset"], "dataset"),
            "## Hand-written explanation rows\n",
            stats([r for r in out_rows if r["source"] == "handwritten"], "hand-written"),
            stats([r for r in out_rows if r["kind"] == "decision+explanation"], "  decision+explanation"),
            stats([r for r in out_rows if r["kind"] == "judgement+explanation"], "  judgement+explanation"),
            "\n## Hand-written misses\n"]
    text.append("\n## v3 routing counts by task family (dataset + hand-written)\n")
    for fam, grp in sorted({(r["kind"]): None for r in out_rows}.items()):
        sub = [r for r in out_rows if r["kind"] == fam]
        text.append(f"- {fam}: n={len(sub)}  v2 HYBRID={sum(r['pred']=='HYBRID' for r in sub)}  "
                    f"v3 HYBRID={sum(r['pred_v3']=='HYBRID' for r in sub)}  "
                    f"v3 S2={sum(r['pred_v3']=='S2' for r in sub)}")
    text.append("\n## Hand-written misses under v2\n")
    for r in out_rows:
        if r["source"] == "handwritten" and r["pred"] != r["label"]:
            text.append(f"- [{r['kind']}] label={r['label']} pred={r['pred']} "
                        f"conf={r['conf']} s1={r['s1_label']} :: {r['item'].prompt[:100]}")

    # mechanism smoke test with the stub explainer: output must parse and the label must be S1's
    mech = HybridGated(typed, StubExplainer())
    smoke = []
    for r in out_rows:
        if r["pred_v3"] != "HYBRID":
            continue
        o = mech.predict(r["item"], r["contract"])
        ok, parsed = validate(r["contract"], o.answer)
        smoke.append((ok, o.meta.get("kind"), parsed == r["s1_label"]))
        if len(smoke) >= 60:
            break
    text.append(f"\n## Mechanism smoke test (stub explainer, {len(smoke)} HYBRID calls)\n")
    text.append(f"- parsed valid: {sum(s[0] for s in smoke)}/{len(smoke)}; "
                f"kind HYBRID: {sum(s[1] == 'HYBRID' for s in smoke)}/{len(smoke)}; "
                f"label equals S1 decision: {sum(s[2] for s in smoke)}/{len(smoke)}\n")

    txt = "\n".join(text)
    with open(os.path.join(ROOT, "logs", "hybrid_test_summary.md"), "w") as f:
        f.write(txt + "\n")
    with open(os.path.join(ROOT, "logs", "hybrid_test_rows.jsonl"), "w") as f:
        for r in out_rows:
            f.write(json.dumps({k: v for k, v in r.items() if k not in ("item", "contract")},
                               default=str) + "\n")
    print(txt)


def admissible_dec(dec, it):
    from bench import admissible
    return admissible(dec, it.prompt_tokens())


if __name__ == "__main__":
    main()
