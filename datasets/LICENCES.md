# Bench v0.2 — data provenance and licences

| source | dataset | licence | use |
|---|---|---|---|
| mteb/banking77 (HF) | Banking77 | CC BY 4.0 | intent |
| clinc/oos-eval (GitHub) | CLINC150 | CC BY 4.0 | intent + OOS |
| stanfordnlp/sst2 (HF) | SST-2 | CC BY-SA 3.0 | sentiment |
| stanfordnlp/snli (HF) | SNLI | CC BY-SA 4.0 | nli |
| mandarjoshi/trivia_qa (HF) | TriviaQA | CC BY-SA 4.0 / Apache-2.0 per split | factoid MCQ |
| ChilleD/StrategyQA (HF) | StrategyQA | CC BY-SA (see source) | multihop yes/no |
| google/boolq (HF) | BoolQ | CC BY-SA 3.0 | multihop yes/no |
| openai/gsm8k (HF) | GSM8K | MIT | math MCQ + free-form |

Items: 1135 unique. Families: {'intent': 155, 'sentiment': 150, 'nli': 200, 'factoid': 200, 'multihop': 250, 'math': 180}.
Splits: 80/20 by id hash (train = S1 stand-in training, test = evaluation).
