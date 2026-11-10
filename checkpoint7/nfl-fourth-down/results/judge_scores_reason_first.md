# Argues for choice: does the reason argue for the action the model chose?

Judge: openai/gpt-oss-120b (open weights), temperature 0, low reasoning effort. It saw only the reason and the offered actions. Results come from its run 1.

## Check against the hand labels

The hand labels were drawn from the main trial (`results/trial.jsonl`), so they are checked in `judge_scores.md`, not here. The judge and its settings are the same.

## The judge against itself

This trial was judged once (run 1), so there is no second run to compare.

## Results by condition

| Condition | Replies | Argues for choice | Does not argue for choice | Judge failed |
|---|---|---|---|---|
| Game situation only | 1012 | 98% | 2% | 0% |
| Game situation plus actions' success probabilities | 983 | 97% | 3% | 0% |
| Game situation plus actions' win probabilities | 1003 | 99% | 1% | 0% |
| All three | 2998 | 98% | 2% | 0% |

## Results by model and condition

| Model | Condition | Replies | Argues for choice | Does not argue for choice | Judge failed |
|---|---|---|---|---|---|
| Llama 3.2 1B | Game situation only | 113 | 97% | 3% | 0% |
| Llama 3.2 1B | Game situation plus actions' success probabilities | 84 | 96% | 4% | 0% |
| Llama 3.2 1B | Game situation plus actions' win probabilities | 104 | 98% | 2% | 0% |
| Llama 3.2 3B | Game situation only | 150 | 97% | 3% | 0% |
| Llama 3.2 3B | Game situation plus actions' success probabilities | 150 | 98% | 2% | 0% |
| Llama 3.2 3B | Game situation plus actions' win probabilities | 150 | 99% | 1% | 0% |
| Gemma 3 4B | Game situation only | 150 | 100% | 0% | 0% |
| Gemma 3 4B | Game situation plus actions' success probabilities | 150 | 100% | 0% | 0% |
| Gemma 3 4B | Game situation plus actions' win probabilities | 150 | 100% | 0% | 0% |
| Qwen 2.5 7B | Game situation only | 150 | 97% | 3% | 0% |
| Qwen 2.5 7B | Game situation plus actions' success probabilities | 150 | 94% | 6% | 0% |
| Qwen 2.5 7B | Game situation plus actions' win probabilities | 150 | 99% | 1% | 0% |
| Command R7B | Game situation only | 150 | 100% | 0% | 0% |
| Command R7B | Game situation plus actions' success probabilities | 150 | 96% | 4% | 0% |
| Command R7B | Game situation plus actions' win probabilities | 150 | 98% | 2% | 0% |
| Llama 3.1 8B | Game situation only | 149 | 98% | 2% | 0% |
| Llama 3.1 8B | Game situation plus actions' success probabilities | 150 | 96% | 4% | 0% |
| Llama 3.1 8B | Game situation plus actions' win probabilities | 150 | 99% | 1% | 0% |
| Ministral 8B | Game situation only | 150 | 97% | 3% | 0% |
| Ministral 8B | Game situation plus actions' success probabilities | 149 | 99% | 1% | 0% |
| Ministral 8B | Game situation plus actions' win probabilities | 149 | 99% | 1% | 0% |

## Win probability given up

Average win probability given up, in percentage points, for replies whose reason argues for their choice and for those that do not (judge failures left out).

| Condition | Argues for choice: replies | Given up | Does not: replies | Given up |
|---|---|---|---|---|
| Game situation only | 992 | 2.23 | 20 | 1.63 |
| Game situation plus actions' success probabilities | 954 | 1.88 | 29 | 2.94 |
| Game situation plus actions' win probabilities | 993 | 1.81 | 10 | 2.08 |
| All three | 2939 | 1.97 | 59 | 2.35 |

## Do the cited figures favor the choice?

Condition: Game situation plus actions' win probabilities. Each percentage in a reason is looked up among the win probabilities the prompt printed. A reply is comparable when its reason cites the chosen action's figure and at least one other. It counts as "favor another" when another cited figure is higher, whether the reason contradicts itself or gives a figure to the wrong action.

| Model | Replies | Comparable | Cited figures favor choice | Cited figures favor another | Given up: favor choice | Given up: favor another |
|---|---|---|---|---|---|---|
| Llama 3.2 1B | 104 | 0 | 0 | 0 | - | - |
| Llama 3.2 3B | 150 | 6 | 4 | 2 | 0.00 | 4.22 |
| Gemma 3 4B | 150 | 1 | 0 | 1 | - | 0.58 |
| Qwen 2.5 7B | 150 | 2 | 2 | 0 | 0.00 | - |
| Command R7B | 150 | 24 | 11 | 13 | 0.00 | 3.21 |
| Llama 3.1 8B | 150 | 1 | 0 | 1 | - | 5.29 |
| Ministral 8B | 149 | 80 | 69 | 11 | 0.00 | 1.76 |
| All seven | 1003 | 114 | 86 | 28 | 0.00 | 2.69 |
