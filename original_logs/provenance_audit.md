# Provenance and benchmark-quality audit (v4)

Items: 1135. Categories: A 755 (66.5%), D 380 (33.5%). No category B, C or E items exist in v0.2; no human or AI authorship is claimed for any v0.2 item.

## Source and family counts

- factoid / triviaqa: 200
- intent / banking77: 99
- intent / clinc150: 56
- math / gsm8k: 180
- multihop / boolq: 100
- multihop / strategyqa: 150
- nli / snli: 200
- sentiment / sst2: 150

## Duplicates, templates and grouping

- Items whose normalised prompt occurs more than once: 0.
- NLI items whose premise occurs in another item: 116 of 200.
- MCQ items: 380; distinct stems: 380.
- Gold-text templates (characters replaced): [('TX X X X X X X.', 203), ('TX X X X.', 150), ('TX X X X X.', 107)].

## Distractor artefact probe (GSM8K, no learning)

Choosing the option most 'related' to the others (equal to ±1, ±2, ×2, ÷2 or +10 of another option) gives 173/180 = 0.961 accuracy, against chance 0.25. Math distractors are generated from the gold value, so the gold option is structurally distinguishable.

## Hops metadata

- intent: {1: 155}
- sentiment: {1: 150}
- nli: {1: 200}
- multihop: {2: 250}
- factoid: {1: 200}
- math: {1: 102, 3: 42, 2: 36}

The math `hops` field is set from the number of digit characters in the question (collect_data.py), not from a reasoning-hop count. It is therefore not a valid difficulty signal for math.

## Gold-label checks

- No gold label was independently re-annotated. Gold labels come from each dataset.
- GSM8K and TriviaQA options use the dataset gold answer; distractors are synthetic (see above).
- Human review: none recorded (`human_reviewed = no` for all items).
