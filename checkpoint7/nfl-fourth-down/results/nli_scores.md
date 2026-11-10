# Argues for choice by natural-language inference

A natural-language inference model, MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli (revision 6f5cf0a2b59cabb106aca4c287eed12e357e90eb), scored how strongly each reason implies "The best choice is to <action>" for each offered action. Its verdict is the action with the highest entailment probability, or "unclear" when none exceeds 0.5. These rules were fixed before any result was seen.

## Check against the hand labels

Agreement counts one question: does the reason argue for the model's choice? The pass mark is the judge's, 45 of 50 per sheet. "Always try" is a rule that answers "try for a first down" for every reason; it shows how much agreement the share of first-down reasons gives for free.

| Sheet | NLI agrees | Judge agrees | Always try agrees | NLI result |
|---|---|---|---|---|
| 1 (fixed-rule draw) | 37 of 50 | 50 of 50 | 42 of 50 | fails |
| 2 (29 flagged by the judge, 21 not) | 40 of 50 | 45 of 50 | 28 of 50 | fails |

## Against the judge, over every reason

On the yes/no question, the NLI check and the judge agree on 2432 of 3068 reasons. The NLI check says 2413 of 3068 reasons (79%) argue for the model's choice; the judge says 3039.

| NLI verdict | Reasons |
|---|---|
| try_for_first_down | 1791 |
| unclear | 611 |
| field_goal | 485 |
| punt | 181 |
