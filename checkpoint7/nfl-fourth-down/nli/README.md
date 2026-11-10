# Argues for choice by natural-language inference

This folder tests whether a small natural-language inference (NLI) model can replace the judge
in `../judge/`. An NLI model reads two texts and gives the probability that the first implies
the second. Here the first text is a model's reason. The second is "The best choice is to
<action>", once for each offered action.

## Rules, fixed before any result was seen

1. Model: MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli, open weights, 184 million parameters,
   run on the processor. Each record in `../results/nli.jsonl` stores the revision used.
2. The verdict is the action with the highest entailment probability, or "unclear" when none
   exceeds 0.5.
3. The check is the judge's: agreement with the hand labels on "does the reason argue for the
   model's choice?", at least 45 of 50 on each of the two sheets in `../judge/`.

## Result

The NLI check fails both sheets: 37 of 50 on sheet 1 and 40 of 50 on sheet 2. The judge scored
50 and 45. A rule that always answers "try for a first down" scores 42 and 28, so on sheet 1 the
NLI check does worse than that rule. It calls 611 of 3,068 reasons "unclear". The full report is
`../results/nli_scores.md`.

## Rerunning

From `checkpoint7/nfl-fourth-down/`, with the processor build of PyTorch:

```bash
UV_TORCH_BACKEND=cpu uvx --with torch --with transformers --with sentencepiece --with protobuf python nli/nli_check.py
python nli/score_nli.py
```

The first command downloads the model, about 0.7 GB, and took about 70 minutes on 8 processor
cores for the 3,068 valid replies of the main trial. The tests are in `tests/test_nfl_nli.py`.
