# Routing-accuracy test (HARP, no model calls)

TAU_D (difficulty) = harp.TAU_D; TAU_C (confidence) = 0.65. Labels: routing_label_spec.md.

## Dataset rows (test split, 3 paired contracts; labels mirror family, see caveat)

ALL dataset: n=729  routing accuracy=0.513  S2-work-sent-to-S1=19  S1-work-sent-to-S2=93
   confusion (label->pred): S1->S1:51, S1->S2:93, S2->HYBRID:243, S2->S1:19, S2->S2:323

  factoid:free_form: n=40  routing accuracy=1.000  S2-work-sent-to-S1=0  S1-work-sent-to-S2=0
   confusion (label->pred): S2->S2:40

  factoid:label_only: n=40  routing accuracy=0.000  S2-work-sent-to-S1=0  S1-work-sent-to-S2=40
   confusion (label->pred): S1->S2:40

  factoid:label_rationale: n=40  routing accuracy=0.000  S2-work-sent-to-S1=0  S1-work-sent-to-S2=0
   confusion (label->pred): S2->HYBRID:40

  intent:free_form: n=31  routing accuracy=1.000  S2-work-sent-to-S1=0  S1-work-sent-to-S2=0
   confusion (label->pred): S2->S2:31

  intent:label_only: n=31  routing accuracy=0.645  S2-work-sent-to-S1=0  S1-work-sent-to-S2=11
   confusion (label->pred): S1->S1:20, S1->S2:11

  intent:label_rationale: n=31  routing accuracy=0.000  S2-work-sent-to-S1=0  S1-work-sent-to-S2=0
   confusion (label->pred): S2->HYBRID:31

  math:free_form: n=36  routing accuracy=1.000  S2-work-sent-to-S1=0  S1-work-sent-to-S2=0
   confusion (label->pred): S2->S2:36

  math:label_only: n=36  routing accuracy=1.000  S2-work-sent-to-S1=0  S1-work-sent-to-S2=0
   confusion (label->pred): S2->S2:36

  math:label_rationale: n=36  routing accuracy=0.000  S2-work-sent-to-S1=0  S1-work-sent-to-S2=0
   confusion (label->pred): S2->HYBRID:36

  multihop:free_form: n=63  routing accuracy=1.000  S2-work-sent-to-S1=0  S1-work-sent-to-S2=0
   confusion (label->pred): S2->S2:63

  multihop:label_only: n=63  routing accuracy=0.698  S2-work-sent-to-S1=19  S1-work-sent-to-S2=0
   confusion (label->pred): S2->S1:19, S2->S2:44

  multihop:label_rationale: n=63  routing accuracy=0.000  S2-work-sent-to-S1=0  S1-work-sent-to-S2=0
   confusion (label->pred): S2->HYBRID:63

  nli:free_form: n=41  routing accuracy=1.000  S2-work-sent-to-S1=0  S1-work-sent-to-S2=0
   confusion (label->pred): S2->S2:41

  nli:label_only: n=41  routing accuracy=0.122  S2-work-sent-to-S1=0  S1-work-sent-to-S2=36
   confusion (label->pred): S1->S1:5, S1->S2:36

  nli:label_rationale: n=41  routing accuracy=0.000  S2-work-sent-to-S1=0  S1-work-sent-to-S2=0
   confusion (label->pred): S2->HYBRID:41

  sentiment:free_form: n=32  routing accuracy=1.000  S2-work-sent-to-S1=0  S1-work-sent-to-S2=0
   confusion (label->pred): S2->S2:32

  sentiment:label_only: n=32  routing accuracy=0.812  S2-work-sent-to-S1=0  S1-work-sent-to-S2=6
   confusion (label->pred): S1->S1:26, S1->S2:6

  sentiment:label_rationale: n=32  routing accuracy=0.000  S2-work-sent-to-S1=0  S1-work-sent-to-S2=0
   confusion (label->pred): S2->HYBRID:32


## Hand-written rows (not built from the feature rules)

ALL hand-written: n=81  routing accuracy=0.704  S2-work-sent-to-S1=10  S1-work-sent-to-S2=14
   confusion (label->pred): S1->S1:14, S1->S2:14, S2->S1:10, S2->S2:43

  open_ended: n=40  routing accuracy=1.000  S2-work-sent-to-S1=0  S1-work-sent-to-S2=0
   confusion (label->pred): S2->S2:40

  closed_simple: n=28  routing accuracy=0.500  S2-work-sent-to-S1=0  S1-work-sent-to-S2=14
   confusion (label->pred): S1->S1:14, S1->S2:14

  trap_choice_needs_judgement: n=10  routing accuracy=0.000  S2-work-sent-to-S1=10  S1-work-sent-to-S2=0
   confusion (label->pred): S2->S1:10

  math_choice: n=3  routing accuracy=1.000  S2-work-sent-to-S1=0  S1-work-sent-to-S2=0
   confusion (label->pred): S2->S2:3


## Hand-written misses

- [closed_simple] label=S1 pred=S2 conf=0.497 :: Classify the sentiment: 'Not bad at all, I expected much worse.'
- [closed_simple] label=S1 pred=S2 conf=0.591 :: Which banking intent is this? 'My card was declined at the shop.'
- [closed_simple] label=S1 pred=S2 conf=0.457 :: Which support queue should handle this? 'The app crashes when I open settings.'
- [closed_simple] label=S1 pred=S2 conf=0.389 :: Premise: 'A man is playing guitar.' Hypothesis: 'A person is making music.' Entailment, neutral or contradicti
- [closed_simple] label=S1 pred=S2 conf=0.275 :: Premise: 'The shop is closed today.' Hypothesis: 'The shop is open today.' Entailment, neutral or contradictio
- [closed_simple] label=S1 pred=S2 conf=0.643 :: Classify the sentiment: 'Worst purchase of my year, total waste.'
- [closed_simple] label=S1 pred=S2 conf=0.456 :: Which banking intent is this? 'How much money is in my savings account?'
- [closed_simple] label=S1 pred=S2 conf=0.573 :: Which support queue should handle this? 'My invoice shows the wrong amount.'
- [closed_simple] label=S1 pred=S2 conf=0.461 :: Premise: 'Two dogs run across a field.' Hypothesis: 'Animals are outside.' Entailment, neutral or contradictio
- [closed_simple] label=S1 pred=S2 conf=0.228 :: Premise: 'She bought a red car.' Hypothesis: 'She owns a vehicle.' Entailment, neutral or contradiction?
- [closed_simple] label=S1 pred=S2 conf=0.589 :: Is this message spam? 'Your meeting moved to 3 pm, see you there.'
- [closed_simple] label=S1 pred=S2 conf=0.552 :: Is this ticket urgent? 'Could you add a dark-mode option someday?'
- [closed_simple] label=S1 pred=S2 conf=0.384 :: Classify the sentiment: 'Absolutely loved the staff and the food.'
- [closed_simple] label=S1 pred=S2 conf=0.504 :: Which support queue should handle this? 'My refund has not arrived after 10 days.'
- [trap_choice_needs_judgement] label=S2 pred=S1 conf=1.0 :: Which of these three stocks should I buy for retirement? [A, B, C]
- [trap_choice_needs_judgement] label=S2 pred=S1 conf=1.0 :: Which colour should my website use to feel trustworthy? [red, blue, green]
- [trap_choice_needs_judgement] label=S2 pred=S1 conf=0.897 :: Which of these two job offers should I take? [offer_1, offer_2]
- [trap_choice_needs_judgement] label=S2 pred=S1 conf=0.95 :: Which holiday destination is best for me? [Goa, Ladakh, Kerala]
- [trap_choice_needs_judgement] label=S2 pred=S1 conf=1.0 :: Which of these two logos looks more professional? [A, B]
- [trap_choice_needs_judgement] label=S2 pred=S1 conf=1.0 :: Which tone fits my apology email best? [formal, casual]
- [trap_choice_needs_judgement] label=S2 pred=S1 conf=1.0 :: Which dinner menu would impress my in-laws? [biryani, pasta, dosa]
- [trap_choice_needs_judgement] label=S2 pred=S1 conf=1.0 :: Which laptop should I buy for video editing? [model_x, model_y]
- [trap_choice_needs_judgement] label=S2 pred=S1 conf=1.0 :: Which name is better for my new cafe? [Brew Lane, Chai Corner]
- [trap_choice_needs_judgement] label=S2 pred=S1 conf=1.0 :: Which of these three poems is the most moving? [A, B, C]
