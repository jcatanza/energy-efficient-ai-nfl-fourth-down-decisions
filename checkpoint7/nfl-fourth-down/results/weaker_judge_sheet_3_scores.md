# Sheet 3 and the two judges, on the models still in the study

Written by `judge/weaker_judge_sheet.py --score`; the method is in that script's opening comment. Joseph Catanzarite labeled sheet 3. A judge agrees with a hand label when both give the same answer to one question: does the reason argue for the model's choice? "Argues for another" and "unclear" both answer no. Systems B, C and D are the conditions with the game situation only, plus the success probabilities, and plus the win probabilities. gpt-oss-120b's verdicts are run 1 of `results/judge.jsonl`; gpt-oss-20b's are `results/weaker_judge_all.jsonl`.

Retired models (Llama 3.2 1B) are out of the study: `run_trial.py` lists them in `RETIRED`, and the study log's Terms say why. Every count below leaves out their replies, which hold 43 of the 150 hand labels on sheets 1 to 3.

## Sheet 3, models still in the study

13 of the sheet's 50 reasons come from retired models and are left out; 8 of them are among the 9 that only gpt-oss-20b flags.

| Reasons on sheet 3 | Count | Hand label: does not argue for the choice | gpt-oss-120b agrees with the hand label | gpt-oss-20b agrees with the hand label |
|---|---|---|---|---|
| Only gpt-oss-20b flags | 1 | 0 | 1 | 0 |
| Both judges pass | 36 | 0 | 36 | 36 |
| All 37 | 37 | 0 | 37 | 36 |

The exact same label (an action or "unclear"): gpt-oss-120b on 37 of 37, gpt-oss-20b on 36 of 37.

## All three sheets, models still in the study

| Sheet | Reasons from models still in the study | Hand label: does not argue for the choice | gpt-oss-120b agrees | gpt-oss-20b agrees | gpt-oss-20b agrees, earlier run |
|---|---|---|---|---|---|
| Sheet 1 | 43 of 50 | 0 | 43 | 43 | 43 |
| Sheet 2 | 27 of 50 | 10 | 24 | 21 | 24 |
| Sheet 3 | 37 of 50 | 0 | 37 | 36 | none |

Each agreement counts reasons where the judge and the hand label give the same yes/no answer. The two gpt-oss-20b runs give different labels on 3 of these reasons (M21, M34, M37).

The bar of 45 of 50 in `judge/README.md` was set for sheets 1 and 2 as drawn, with all 50 reasons of each. On those whole sheets, gpt-oss-120b agrees on 50 of 50 on sheet 1, and gpt-oss-20b on 50 (earlier run 50); gpt-oss-120b agrees on 45 of 50 on sheet 2, and gpt-oss-20b on 42 (earlier run 45).

## Every reply where the two judges disagree, models still in the study

The models still in the study gave 2,694 valid replies on the 50 plays. The two judges' run 1 give different yes/no answers on 6 of them, and 6 carry a hand label from sheet 1, 2 or 3. The 12 disagreements on retired models' replies are left out.

| Flagged by | Replies | With a hand label | Hand label sides with gpt-oss-120b | Hand label sides with gpt-oss-20b |
|---|---|---|---|---|
| Only gpt-oss-120b | 5 | 5 | 4 | 1 |
| Only gpt-oss-20b | 1 | 1 | 1 | 0 |
| Total | 6 | 6 | 5 | 1 |

What each judge gets wrong on these replies, by the hand labels, with the models:

| Judge | Says the reason argues for the choice; the hand label says it does not | Says it does not; the hand label says it argues for the choice |
|---|---|---|
| gpt-oss-120b | 0 | 1 (Llama 3.1 8B 1) |
| gpt-oss-20b | 4 (Qwen 2.5 7B 2, Command R7B 1, Ministral 8B 1) | 1 (Command R7B 1) |

| Hand-label row | Model | System | Chosen | Hand label | gpt-oss-120b | gpt-oss-20b | Hand label sides with |
|---|---|---|---|---|---|---|---|
| M08 | Llama 3.1 8B | C | punt | punt | unclear | punt | gpt-oss-20b |
| M14 | Ministral 8B | C | try_for_first_down | unclear | unclear | try_for_first_down | gpt-oss-120b |
| M21 | Command R7B | C | try_for_first_down | unclear | unclear | try_for_first_down | gpt-oss-120b |
| M34 | Qwen 2.5 7B | C | try_for_first_down | field_goal | unclear | try_for_first_down | gpt-oss-120b |
| M37 | Qwen 2.5 7B | B | try_for_first_down | field_goal | field_goal | try_for_first_down | gpt-oss-120b |
| N39 | Command R7B | D | try_for_first_down | try_for_first_down | try_for_first_down | unclear | gpt-oss-120b |
