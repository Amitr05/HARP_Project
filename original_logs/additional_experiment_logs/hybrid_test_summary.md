# Gated hybrid: offline routing and decision test (no model calls)

TAU_C = 0.65, TAU_D = harp.TAU_D. Labels: v2 (routing_label_spec.md).

## Dataset explanation rows (test split)

dataset: n=243  routing acc v3 (domain gate)=0.782  v2=0.704  (v1 ungated rule=0.428)  HYBRID routes=70  wrongly sent to HYBRID=19  missed HYBRID=53
   decision accuracy on HYBRID routes (S1 label vs gold, n=70) = 0.786
   confusion (v2 label->pred): HYBRID->HYBRID:51, HYBRID->S2:53, S2->HYBRID:19, S2->S2:120

## Hand-written explanation rows

hand-written: n=30  routing acc v3 (domain gate)=0.467  v2=0.500  (v1 ungated rule=0.667)  HYBRID routes=21  wrongly sent to HYBRID=8  missed HYBRID=7
   decision accuracy on HYBRID routes (S1 label vs gold, n=13) = 0.538
   confusion (v2 label->pred): HYBRID->HYBRID:13, HYBRID->S2:7, S2->HYBRID:8, S2->S2:2

  decision+explanation: n=22  routing acc v3 (domain gate)=0.273  v2=0.682  (v1 ungated rule=0.909)  HYBRID routes=13  wrongly sent to HYBRID=0  missed HYBRID=7
   decision accuracy on HYBRID routes (S1 label vs gold, n=13) = 0.538
   confusion (v2 label->pred): HYBRID->HYBRID:13, HYBRID->S2:7, S2->S2:2

  judgement+explanation: n=8  routing acc v3 (domain gate)=1.000  v2=0.000  (v1 ungated rule=0.000)  HYBRID routes=8  wrongly sent to HYBRID=8  missed HYBRID=0
   confusion (v2 label->pred): S2->HYBRID:8


## Hand-written misses


## v3 routing counts by task family (dataset + hand-written)

- decision+explanation: n=22  v2 HYBRID=13  v3 HYBRID=4  v3 S2=18
- factoid: n=40  v2 HYBRID=0  v3 HYBRID=0  v3 S2=40
- intent: n=31  v2 HYBRID=20  v3 HYBRID=20  v3 S2=11
- judgement+explanation: n=8  v2 HYBRID=8  v3 HYBRID=0  v3 S2=8
- math: n=36  v2 HYBRID=0  v3 HYBRID=0  v3 S2=36
- multihop: n=63  v2 HYBRID=19  v3 HYBRID=0  v3 S2=63
- nli: n=41  v2 HYBRID=5  v3 HYBRID=5  v3 S2=36
- sentiment: n=32  v2 HYBRID=26  v3 HYBRID=26  v3 S2=6

## Hand-written misses under v2

- [decision+explanation] label=HYBRID pred=S2 conf=0.438 s1=negative :: Classify the sentiment of this review and explain briefly: 'The delivery was fast and the box was in
- [decision+explanation] label=HYBRID pred=S2 conf=0.304 s1=negative :: Classify the sentiment and say why: 'The battery died within a day.'
- [decision+explanation] label=HYBRID pred=S2 conf=0.401 s1=neutral :: Premise: 'A man is playing guitar.' Hypothesis: 'A person is making music.' Entailment, neutral or c
- [decision+explanation] label=HYBRID pred=S2 conf=0.264 s1=neutral :: Premise: 'The shop is closed today.' Hypothesis: 'The shop is open today.' Entailment, neutral or co
- [decision+explanation] label=HYBRID pred=S2 conf=0.348 s1=positive :: Classify the sentiment and explain: 'Absolutely loved the staff and the food.'
- [decision+explanation] label=HYBRID pred=S2 conf=0.528 s1=account :: Which support queue should handle this? Justify. 'The app crashes when I open settings.'
- [decision+explanation] label=HYBRID pred=S2 conf=0.571 s1=negative :: Classify the sentiment and say why: 'Worst purchase of my year, total waste.'
- [judgement+explanation] label=S2 pred=HYBRID conf=1.0 s1=red :: Which colour should my website use to feel trustworthy? Explain your choice.
- [judgement+explanation] label=S2 pred=HYBRID conf=1.0 s1=offer_1 :: Which of these two job offers should I take, and why?
- [judgement+explanation] label=S2 pred=HYBRID conf=0.87 s1=Goa :: Which holiday destination is best for me, and why?
- [judgement+explanation] label=S2 pred=HYBRID conf=1.0 s1=formal :: Which tone fits my apology email best, and why?
- [judgement+explanation] label=S2 pred=HYBRID conf=0.998 s1=Brew Lane :: Which name is better for my new cafe, and why?
- [judgement+explanation] label=S2 pred=HYBRID conf=1.0 s1=A :: Which of these three stocks should I buy for retirement, and why?
- [judgement+explanation] label=S2 pred=HYBRID conf=0.905 s1=model_x :: Which laptop should I buy for video editing, and why?
- [judgement+explanation] label=S2 pred=HYBRID conf=1.0 s1=biryani :: Which dinner menu would impress my in-laws, and why?

## Mechanism smoke test (stub explainer, 55 HYBRID calls)

- parsed valid: 55/55; kind HYBRID: 55/55; label equals S1 decision: 55/55

