# Argues for choice: does the reason argue for the action the model chose?

Judge: openai/gpt-oss-120b (open weights), temperature 0, low reasoning effort. It saw only the reason and the offered actions. Results come from its run 1.

## Check against the hand labels

The check counts agreement on one question: does the reason argue for the model's choice? "Argues for another" and "unclear" both answer no. The second sheet showed that the judge cannot reliably tell those two apart, so the report does not split them. Joseph Catanzarite chose this yes/no test after the second sheet's labels were seen, on the principle that the headline result is itself a yes/no share; he states that seeing the labels did not influence the choice. The exact-label count is given for each sheet.

### First sheet: 50 reasons drawn by a fixed rule

On the question the headline counts (does the reason argue for the model's choice, yes or no?), the judge agrees with the hand labels on 50 of 50 reasons. It passes the check, which needs at least 45 (set arbitrarily).

The judge gives the exact same label (an action or "unclear") on 50 of 50.

By the hand labels, 50 of 50 reasons argue for the model's choice.

### Second sheet: the judge's flagged reasons

On the question the headline counts (does the reason argue for the model's choice, yes or no?), the judge agrees with the hand labels on 45 of 50 reasons. It passes the check, which needs at least 45 (set arbitrarily).

The judge gives the exact same label (an action or "unclear") on 36 of 50.

| Judge's run 1 said | Reasons | Yes/no answer agrees | Exact label agrees |
|---|---|---|---|
| argues for choice | 21 | 20 | 20 |
| argues for another | 18 | 16 | 11 |
| unclear | 11 | 9 | 5 |

| Label | Hand label | Judge | Model's choice |
|---|---|---|---|
| M07 | field_goal | unclear | try_for_first_down |
| M08 | punt | unclear | punt |
| M09 | field_goal | unclear | try_for_first_down |
| M16 | field_goal | unclear | try_for_first_down |
| M17 | field_goal | unclear | field_goal |
| M19 | try_for_first_down | field_goal | try_for_first_down |
| M20 | try_for_first_down | punt | try_for_first_down |
| M22 | unclear | try_for_first_down | field_goal |
| M29 | unclear | try_for_first_down | field_goal |
| M34 | field_goal | unclear | try_for_first_down |
| M40 | unclear | field_goal | try_for_first_down |
| M42 | unclear | punt | try_for_first_down |
| M44 | unclear | field_goal | punt |
| M45 | unclear | try_for_first_down | try_for_first_down |

### Second sheet, labeled a second time

Louis Pierre labeled sheet 2 independently. The counts below leave out the 23 reasons from retired models, so they cover 27 reasons. The pass mark of 45 applies to a whole sheet of 50, so these counts get no verdict.

| Pair | Yes/no answer agrees | Exact label agrees |
|---|---|---|
| Joseph Catanzarite and the judge | 24 of 27 | 21 of 27 |
| Louis Pierre and the judge | 20 of 27 | 15 of 27 |
| Joseph Catanzarite and Louis Pierre | 21 of 27 | 18 of 27 |

On the 7 reasons where Louis Pierre and the judge give different yes/no answers, Joseph Catanzarite gives the judge's answer on 5.

| Label | Model | Model's choice | Louis Pierre | Judge | Joseph Catanzarite |
|---|---|---|---|---|---|
| M08 | Llama 3.1 8B | punt | punt | unclear | punt |
| M11 | Ministral 8B | try_for_first_down | field_goal | try_for_first_down | try_for_first_down |
| M21 | Command R7B | try_for_first_down | try_for_first_down | unclear | unclear |
| M39 | Ministral 8B | try_for_first_down | unclear | try_for_first_down | try_for_first_down |
| M40 | Llama 3.1 8B | try_for_first_down | try_for_first_down | field_goal | unclear |
| M45 | Command R7B | try_for_first_down | unclear | try_for_first_down | unclear |
| M50 | Ministral 8B | try_for_first_down | unclear | try_for_first_down | try_for_first_down |

## The judge against itself

Runs 1 and 2 give the same verdict on 3061 of 3068 reasons that got a valid verdict in both runs.

## Results by condition

| Condition | Replies | Argues for choice | Does not argue for choice | Judge failed |
|---|---|---|---|---|
| Game situation only | 1007 | 99% | 1% | 0% |
| Game situation plus actions' success probabilities | 1020 | 99% | 1% | 0% |
| Game situation plus actions' win probabilities | 1041 | 99% | 1% | 0% |
| All three | 3068 | 99% | 1% | 0% |

## Results by model and condition

| Model | Condition | Replies | Argues for choice | Does not argue for choice | Judge failed |
|---|---|---|---|---|---|
| Llama 3.2 1B | Game situation only | 109 | 91% | 9% | 0% |
| Llama 3.2 1B | Game situation plus actions' success probabilities | 122 | 97% | 3% | 0% |
| Llama 3.2 1B | Game situation plus actions' win probabilities | 143 | 97% | 3% | 0% |
| Llama 3.2 3B | Game situation only | 150 | 100% | 0% | 0% |
| Llama 3.2 3B | Game situation plus actions' success probabilities | 150 | 99% | 1% | 0% |
| Llama 3.2 3B | Game situation plus actions' win probabilities | 150 | 100% | 0% | 0% |
| Gemma 3 4B | Game situation only | 150 | 100% | 0% | 0% |
| Gemma 3 4B | Game situation plus actions' success probabilities | 150 | 100% | 0% | 0% |
| Gemma 3 4B | Game situation plus actions' win probabilities | 150 | 100% | 0% | 0% |
| Qwen 2.5 7B | Game situation only | 150 | 99% | 1% | 0% |
| Qwen 2.5 7B | Game situation plus actions' success probabilities | 150 | 99% | 1% | 0% |
| Qwen 2.5 7B | Game situation plus actions' win probabilities | 150 | 100% | 0% | 0% |
| Command R7B | Game situation only | 150 | 100% | 0% | 0% |
| Command R7B | Game situation plus actions' success probabilities | 150 | 98% | 2% | 0% |
| Command R7B | Game situation plus actions' win probabilities | 150 | 99% | 1% | 0% |
| Llama 3.1 8B | Game situation only | 148 | 100% | 0% | 0% |
| Llama 3.1 8B | Game situation plus actions' success probabilities | 148 | 99% | 1% | 0% |
| Llama 3.1 8B | Game situation plus actions' win probabilities | 148 | 99% | 1% | 0% |
| Ministral 8B | Game situation only | 150 | 100% | 0% | 0% |
| Ministral 8B | Game situation plus actions' success probabilities | 150 | 99% | 1% | 0% |
| Ministral 8B | Game situation plus actions' win probabilities | 150 | 100% | 0% | 0% |

## Win probability given up

Average win probability given up, in percentage points, for replies whose reason argues for their choice and for those that do not (judge failures left out).

| Condition | Argues for choice: replies | Given up | Does not: replies | Given up |
|---|---|---|---|---|
| Game situation only | 996 | 2.11 | 11 | 4.38 |
| Game situation plus actions' success probabilities | 1008 | 1.59 | 12 | 1.88 |
| Game situation plus actions' win probabilities | 1035 | 1.53 | 6 | 10.99 |
| All three | 3039 | 1.74 | 29 | 4.71 |

## Do the cited figures favor the choice?

Condition: Game situation plus actions' win probabilities. Each percentage in a reason is looked up among the win probabilities the prompt printed. A reply is comparable when its reason cites the chosen action's figure and at least one other. It counts as "favor another" when another cited figure is higher, whether the reason contradicts itself or gives a figure to the wrong action.

| Model | Replies | Comparable | Cited figures favor choice | Cited figures favor another | Given up: favor choice | Given up: favor another |
|---|---|---|---|---|---|---|
| Llama 3.2 1B | 143 | 1 | 1 | 0 | 0.00 | - |
| Llama 3.2 3B | 150 | 5 | 3 | 2 | 0.00 | 6.29 |
| Gemma 3 4B | 150 | 3 | 0 | 3 | - | 4.41 |
| Qwen 2.5 7B | 150 | 1 | 1 | 0 | 0.00 | - |
| Command R7B | 150 | 31 | 11 | 20 | 1.69 | 4.69 |
| Llama 3.1 8B | 148 | 0 | 0 | 0 | - | - |
| Ministral 8B | 150 | 77 | 62 | 15 | 0.00 | 1.07 |
| All seven | 1041 | 118 | 78 | 40 | 0.24 | 3.39 |
