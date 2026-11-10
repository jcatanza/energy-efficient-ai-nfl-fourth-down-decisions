# Each model against "always try for a first down"

The best action is to try for a first down on 23 of 50 plays, to attempt a field goal on 12 and to punt on 15. Always trying gives up 2.17 points on average.

## Share of valid replies that try for a first down

| Model | Game situation only | Game situation plus actions' success probabilities | Game situation plus actions' win probabilities |
|---|---|---|---|
| llama-3.2-1b-instruct | 46% | 71% | 62% |
| llama-3.2-3b-instruct | 86% | 67% | 94% |
| gemma-3-4b-it | 79% | 46% | 84% |
| qwen-2.5-7b-instruct | 84% | 41% | 81% |
| command-r7b-12-2024 | 96% | 88% | 98% |
| llama-3.1-8b-instruct | 86% | 67% | 98% |
| ministral-8b-2512 | 93% | 61% | 63% |
| **All valid replies** | 83% | 63% | 83% |

## Tests against the rule

Difference = the win probability the model gives up minus what always trying gives up, averaged over the plays; negative means the model beats the rule. The p-value is the two-sided sign-flip test; the adjusted p-value applies Holm over these 21 tests. "Model gives up" is the Table 1 figure, the mean over valid replies; the test averages each play's replies first, so the difference need not equal that figure minus the rule's.

| Model | Condition | Plays | Model gives up | Difference | 95% interval | p-value | Adjusted p-value |
|---|---|---|---|---|---|---|---|
| llama-3.2-1b-instruct | Game situation only | 50 | 2.93 | 0.88 | -0.06 to 1.99 | 0.100 | 1.000 |
| llama-3.2-1b-instruct | Game situation plus actions' success probabilities | 50 | 2.25 | 0.16 | -0.29 to 0.74 | 0.636 | 1.000 |
| llama-3.2-1b-instruct | Game situation plus actions' win probabilities | 50 | 2.82 | 0.76 | 0.00 to 1.62 | 0.067 | 0.875 |
| llama-3.2-3b-instruct | Game situation only | 50 | 2.61 | 0.45 | -0.06 to 1.07 | 0.123 | 1.000 |
| llama-3.2-3b-instruct | Game situation plus actions' success probabilities | 50 | 2.33 | 0.17 | -0.44 to 0.84 | 0.632 | 1.000 |
| llama-3.2-3b-instruct | Game situation plus actions' win probabilities | 50 | 1.85 | -0.32 | -0.89 to 0.00 | 0.186 | 1.000 |
| gemma-3-4b-it | Game situation only | 50 | 1.40 | -0.77 | -1.55 to -0.07 | 0.042 | 0.584 |
| gemma-3-4b-it | Game situation plus actions' success probabilities | 50 | 1.89 | -0.27 | -1.43 to 0.94 | 0.656 | 1.000 |
| gemma-3-4b-it | Game situation plus actions' win probabilities | 50 | 0.93 | -1.24 | -2.29 to -0.40 | 0.004 | 0.071 |
| qwen-2.5-7b-instruct | Game situation only | 50 | 2.30 | 0.13 | -0.53 to 0.99 | 0.825 | 1.000 |
| qwen-2.5-7b-instruct | Game situation plus actions' success probabilities | 50 | 0.95 | -1.22 | -2.24 to -0.13 | 0.025 | 0.421 |
| qwen-2.5-7b-instruct | Game situation plus actions' win probabilities | 50 | 1.25 | -0.92 | -1.90 to -0.20 | 0.002 | 0.049 |
| command-r7b-12-2024 | Game situation only | 50 | 2.30 | 0.13 | -0.06 to 0.40 | 0.370 | 1.000 |
| command-r7b-12-2024 | Game situation plus actions' success probabilities | 50 | 1.78 | -0.39 | -0.90 to 0.07 | 0.115 | 1.000 |
| command-r7b-12-2024 | Game situation plus actions' win probabilities | 50 | 2.04 | -0.13 | -0.29 to -0.00 | 0.248 | 1.000 |
| llama-3.1-8b-instruct | Game situation only | 50 | 1.58 | -0.60 | -1.23 to -0.09 | 0.034 | 0.539 |
| llama-3.1-8b-instruct | Game situation plus actions' success probabilities | 50 | 1.15 | -1.03 | -1.97 to -0.01 | 0.039 | 0.580 |
| llama-3.1-8b-instruct | Game situation plus actions' win probabilities | 50 | 2.09 | -0.05 | -0.13 to 0.00 | 0.501 | 1.000 |
| ministral-8b-2512 | Game situation only | 50 | 2.03 | -0.13 | -0.47 to 0.12 | 0.499 | 1.000 |
| ministral-8b-2512 | Game situation plus actions' success probabilities | 50 | 0.91 | -1.25 | -2.25 to -0.18 | 0.017 | 0.313 |
| ministral-8b-2512 | Game situation plus actions' win probabilities | 50 | 0.20 | -1.97 | -3.05 to -1.06 | <0.001 | 0.001 |
