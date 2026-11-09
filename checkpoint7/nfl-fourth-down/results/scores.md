# Scores of the NFL fourth-down trial

Source: `results/trial.jsonl`, 3150 calls on 50 plays (25 clear, 25 close), scored against `cases/key.json`. Every figure is the win probability given up, in percentage points; lower is better. Both scores measure agreement with the reference model, not correctness.

## Table 1. Scores for each model and condition

Win probability given up and best-action share use valid replies only. "Best action" is the share of valid replies that name the reference model's best action. "Valid" counts the calls with a valid reply out of 150 (50 plays × 3 seeds).

| Model | Size (B) | Condition | Given up, all plays | Given up, clear | Given up, close | Best action | Valid |
|---|---|---|---|---|---|---|---|
| llama-3.2-1b-instruct | 1.24 | Game situation only | 2.93 | 5.36 | 0.55 | 45% | 109/150 |
| llama-3.2-1b-instruct | 1.24 | Game situation plus actions' success probabilities | 2.25 | 4.12 | 0.39 | 51% | 122/150 |
| llama-3.2-1b-instruct | 1.24 | Game situation plus actions' win probabilities | 2.82 | 5.19 | 0.61 | 43% | 143/150 |
| llama-3.2-3b-instruct | 3.21 | Game situation only | 2.61 | 4.77 | 0.45 | 42% | 150/150 |
| llama-3.2-3b-instruct | 3.21 | Game situation plus actions' success probabilities | 2.33 | 4.17 | 0.50 | 51% | 150/150 |
| llama-3.2-3b-instruct | 3.21 | Game situation plus actions' win probabilities | 1.85 | 3.26 | 0.43 | 49% | 150/150 |
| gemma-3-4b-it | 4.3 | Game situation only | 1.40 | 2.31 | 0.48 | 57% | 150/150 |
| gemma-3-4b-it | 4.3 | Game situation plus actions' success probabilities | 1.89 | 3.37 | 0.42 | 56% | 150/150 |
| gemma-3-4b-it | 4.3 | Game situation plus actions' win probabilities | 0.93 | 1.42 | 0.43 | 62% | 150/150 |
| qwen-2.5-7b-instruct | 7.6 | Game situation only | 2.30 | 4.15 | 0.45 | 50% | 150/150 |
| qwen-2.5-7b-instruct | 7.6 | Game situation plus actions' success probabilities | 0.95 | 1.51 | 0.38 | 77% | 150/150 |
| qwen-2.5-7b-instruct | 7.6 | Game situation plus actions' win probabilities | 1.25 | 2.14 | 0.35 | 63% | 150/150 |
| command-r7b-12-2024 | 8.0 | Game situation only | 2.30 | 4.14 | 0.45 | 46% | 150/150 |
| command-r7b-12-2024 | 8.0 | Game situation plus actions' success probabilities | 1.78 | 3.18 | 0.38 | 57% | 150/150 |
| command-r7b-12-2024 | 8.0 | Game situation plus actions' win probabilities | 2.04 | 3.62 | 0.45 | 48% | 150/150 |
| llama-3.1-8b-instruct | 8.0 | Game situation only | 1.58 | 2.59 | 0.57 | 55% | 148/150 |
| llama-3.1-8b-instruct | 8.0 | Game situation plus actions' success probabilities | 1.15 | 1.95 | 0.33 | 72% | 148/150 |
| llama-3.1-8b-instruct | 8.0 | Game situation plus actions' win probabilities | 2.09 | 3.74 | 0.45 | 48% | 148/150 |
| ministral-8b-2512 | 8.8 | Game situation only | 2.03 | 3.61 | 0.46 | 49% | 150/150 |
| ministral-8b-2512 | 8.8 | Game situation plus actions' success probabilities | 0.91 | 1.44 | 0.38 | 73% | 150/150 |
| ministral-8b-2512 | 8.8 | Game situation plus actions' win probabilities | 0.20 | 0.16 | 0.23 | 83% | 150/150 |

## Table 2. Fixed strategies on the same plays

| Strategy | Given up, all plays | Given up, clear plays | Plays used (all / clear) |
|---|---|---|---|
| Random pick among the offered actions | 3.63 | 5.87 | 50 / 25 |
| Always try for a first down | 2.17 | 3.88 | 50 / 25 |
| Always kick the field goal | 5.63 | 7.96 | 50 / 25 |
| Always punt (plays offering a punt) | 4.34 | 7.98 | 25 / 13 |
| Coach's real choice (plays where it was an offered action) | 0.28 | 0.26 | 46 / 23 |

## Table 3. Invalid replies counted as the worst offered action

Only models with an invalid reply are listed. The invalid reply counts as the offered action that gives up the most and as a miss for the best-action share.

| Model | Condition | Invalid calls | Given up (valid only) | Given up (invalid = worst) | Best action (valid only) | Best action (invalid = miss) |
|---|---|---|---|---|---|---|
| llama-3.2-1b-instruct | Game situation only | 41 | 2.93 | 4.49 | 45% | 33% |
| llama-3.2-1b-instruct | Game situation plus actions' success probabilities | 28 | 2.25 | 3.80 | 51% | 41% |
| llama-3.2-1b-instruct | Game situation plus actions' win probabilities | 7 | 2.82 | 3.28 | 43% | 41% |
| llama-3.1-8b-instruct | Game situation only | 2 | 1.58 | 1.74 | 55% | 54% |
| llama-3.1-8b-instruct | Game situation plus actions' success probabilities | 2 | 1.15 | 1.18 | 72% | 71% |
| llama-3.1-8b-instruct | Game situation plus actions' win probabilities | 2 | 2.09 | 2.14 | 48% | 47% |

## Table 4. Reliable models: those that give up less than the critical value

The critical value is 1.0 percentage point, set arbitrarily; the real value is an open question. A model is listed if the win probability it gives up, averaged over all 50 plays, is smaller than the critical value.

| Condition | Reliable models (smallest first) |
|---|---|
| Game situation only | no model |
| Game situation plus actions' success probabilities | qwen-2.5-7b-instruct, ministral-8b-2512 |
| Game situation plus actions' win probabilities | gemma-3-4b-it, ministral-8b-2512 |

## Tests A, all 50 plays: one condition against another, same model

Difference = the win probability given up in the left condition minus the right one, over the plays; negative means the model gives up less in the left condition. p is the sign-flip p-value, Holm is the same p-value adjusted for the 21 tests of this table. The tests use valid replies only, so a model with many invalid replies (see Table 3) is tested on the plays it answered.

| Model | Left | Right | Plays | Difference | 95% interval | p | Holm |
|---|---|---|---|---|---|---|---|
| llama-3.2-1b-instruct | Game situation plus actions' success probabilities | Game situation only | 50 | -0.71 | -1.74 to 0.07 | 0.119 | 1.000 |
| llama-3.2-1b-instruct | Game situation plus actions' win probabilities | Game situation only | 50 | -0.11 | -0.65 to 0.38 | 0.686 | 1.000 |
| llama-3.2-1b-instruct | Game situation plus actions' win probabilities | Game situation plus actions' success probabilities | 50 | 0.60 | 0.11 to 1.27 | 0.019 | 0.348 |
| llama-3.2-3b-instruct | Game situation plus actions' success probabilities | Game situation only | 50 | -0.28 | -0.71 to 0.14 | 0.217 | 1.000 |
| llama-3.2-3b-instruct | Game situation plus actions' win probabilities | Game situation only | 50 | -0.76 | -1.59 to -0.09 | 0.044 | 0.703 |
| llama-3.2-3b-instruct | Game situation plus actions' win probabilities | Game situation plus actions' success probabilities | 50 | -0.49 | -1.36 to 0.25 | 0.261 | 1.000 |
| gemma-3-4b-it | Game situation plus actions' success probabilities | Game situation only | 50 | 0.50 | -0.38 to 1.49 | 0.320 | 1.000 |
| gemma-3-4b-it | Game situation plus actions' win probabilities | Game situation only | 50 | -0.47 | -1.47 to 0.22 | 0.409 | 1.000 |
| gemma-3-4b-it | Game situation plus actions' win probabilities | Game situation plus actions' success probabilities | 50 | -0.97 | -2.28 to 0.14 | 0.134 | 1.000 |
| qwen-2.5-7b-instruct | Game situation plus actions' success probabilities | Game situation only | 50 | -1.35 | -2.28 to -0.56 | 0.002 | 0.032 |
| qwen-2.5-7b-instruct | Game situation plus actions' win probabilities | Game situation only | 50 | -1.05 | -2.22 to -0.15 | 0.044 | 0.703 |
| qwen-2.5-7b-instruct | Game situation plus actions' win probabilities | Game situation plus actions' success probabilities | 50 | 0.30 | -1.05 to 1.49 | 0.661 | 1.000 |
| command-r7b-12-2024 | Game situation plus actions' success probabilities | Game situation only | 50 | -0.52 | -1.04 to -0.13 | 0.004 | 0.081 |
| command-r7b-12-2024 | Game situation plus actions' win probabilities | Game situation only | 50 | -0.26 | -0.57 to -0.02 | 0.122 | 1.000 |
| command-r7b-12-2024 | Game situation plus actions' win probabilities | Game situation plus actions' success probabilities | 50 | 0.26 | -0.10 to 0.63 | 0.178 | 1.000 |
| llama-3.1-8b-instruct | Game situation plus actions' success probabilities | Game situation only | 50 | -0.43 | -1.10 to 0.43 | 0.330 | 1.000 |
| llama-3.1-8b-instruct | Game situation plus actions' win probabilities | Game situation only | 50 | 0.56 | 0.04 to 1.19 | 0.072 | 0.934 |
| llama-3.1-8b-instruct | Game situation plus actions' win probabilities | Game situation plus actions' success probabilities | 50 | 0.98 | -0.03 to 1.92 | 0.048 | 0.703 |
| ministral-8b-2512 | Game situation plus actions' success probabilities | Game situation only | 50 | -1.12 | -2.07 to -0.08 | 0.025 | 0.427 |
| ministral-8b-2512 | Game situation plus actions' win probabilities | Game situation only | 50 | -1.84 | -2.90 to -0.98 | <0.001 | 0.001 |
| ministral-8b-2512 | Game situation plus actions' win probabilities | Game situation plus actions' success probabilities | 50 | -0.72 | -1.85 to 0.07 | 0.262 | 1.000 |

## Tests B, all 50 plays: each model and condition against a random pick

Difference = the win probability the model gives up minus what a random pick among the offered actions gives up; negative means the model beats a random pick.

| Model | Condition | Plays | Difference | 95% interval | p | Holm |
|---|---|---|---|---|---|---|
| llama-3.2-1b-instruct | Game situation only | 50 | -0.59 | -1.28 to 0.20 | 0.129 | 0.189 |
| llama-3.2-1b-instruct | Game situation plus actions' success probabilities | 50 | -1.30 | -2.15 to -0.55 | <0.001 | 0.008 |
| llama-3.2-1b-instruct | Game situation plus actions' win probabilities | 50 | -0.71 | -1.57 to 0.03 | 0.095 | 0.189 |
| llama-3.2-3b-instruct | Game situation only | 50 | -1.02 | -1.93 to -0.19 | 0.022 | 0.067 |
| llama-3.2-3b-instruct | Game situation plus actions' success probabilities | 50 | -1.30 | -2.17 to -0.51 | 0.002 | 0.014 |
| llama-3.2-3b-instruct | Game situation plus actions' win probabilities | 50 | -1.79 | -2.97 to -0.74 | 0.001 | 0.010 |
| gemma-3-4b-it | Game situation only | 50 | -2.24 | -3.17 to -1.34 | <0.001 | 0.001 |
| gemma-3-4b-it | Game situation plus actions' success probabilities | 50 | -1.74 | -2.73 to -0.77 | <0.001 | 0.008 |
| gemma-3-4b-it | Game situation plus actions' win probabilities | 50 | -2.71 | -4.08 to -1.56 | <0.001 | 0.001 |
| qwen-2.5-7b-instruct | Game situation only | 50 | -1.33 | -2.32 to -0.36 | 0.008 | 0.034 |
| qwen-2.5-7b-instruct | Game situation plus actions' success probabilities | 50 | -2.69 | -3.57 to -1.81 | <0.001 | 0.001 |
| qwen-2.5-7b-instruct | Game situation plus actions' win probabilities | 50 | -2.39 | -3.75 to -1.28 | <0.001 | 0.001 |
| command-r7b-12-2024 | Game situation only | 50 | -1.34 | -2.24 to -0.48 | 0.003 | 0.017 |
| command-r7b-12-2024 | Game situation plus actions' success probabilities | 50 | -1.85 | -2.70 to -1.05 | <0.001 | 0.001 |
| command-r7b-12-2024 | Game situation plus actions' win probabilities | 50 | -1.59 | -2.49 to -0.74 | <0.001 | 0.008 |
| llama-3.1-8b-instruct | Game situation only | 50 | -2.07 | -3.00 to -1.18 | <0.001 | 0.001 |
| llama-3.1-8b-instruct | Game situation plus actions' success probabilities | 50 | -2.50 | -3.39 to -1.60 | <0.001 | 0.001 |
| llama-3.1-8b-instruct | Game situation plus actions' win probabilities | 50 | -1.51 | -2.43 to -0.64 | 0.001 | 0.010 |
| ministral-8b-2512 | Game situation only | 50 | -1.60 | -2.52 to -0.70 | <0.001 | 0.008 |
| ministral-8b-2512 | Game situation plus actions' success probabilities | 50 | -2.72 | -3.59 to -1.85 | <0.001 | 0.001 |
| ministral-8b-2512 | Game situation plus actions' win probabilities | 50 | -3.44 | -4.71 to -2.40 | <0.001 | 0.001 |

## Tests A, the 25 clear plays: one condition against another, same model

Difference = the win probability given up in the left condition minus the right one, over the plays; negative means the model gives up less in the left condition. p is the sign-flip p-value, Holm is the same p-value adjusted for the 21 tests of this table. The tests use valid replies only, so a model with many invalid replies (see Table 3) is tested on the plays it answered.

| Model | Left | Right | Plays | Difference | 95% interval | p | Holm |
|---|---|---|---|---|---|---|---|
| llama-3.2-1b-instruct | Game situation plus actions' success probabilities | Game situation only | 25 | -1.27 | -3.18 to 0.26 | 0.176 | 1.000 |
| llama-3.2-1b-instruct | Game situation plus actions' win probabilities | Game situation only | 25 | -0.28 | -1.34 to 0.70 | 0.610 | 1.000 |
| llama-3.2-1b-instruct | Game situation plus actions' win probabilities | Game situation plus actions' success probabilities | 25 | 0.99 | 0.07 to 2.25 | 0.065 | 0.975 |
| llama-3.2-3b-instruct | Game situation plus actions' success probabilities | Game situation only | 25 | -0.60 | -1.44 to 0.20 | 0.183 | 1.000 |
| llama-3.2-3b-instruct | Game situation plus actions' win probabilities | Game situation only | 25 | -1.50 | -3.03 to -0.21 | 0.044 | 0.702 |
| llama-3.2-3b-instruct | Game situation plus actions' win probabilities | Game situation plus actions' success probabilities | 25 | -0.91 | -2.59 to 0.57 | 0.299 | 1.000 |
| gemma-3-4b-it | Game situation plus actions' success probabilities | Game situation only | 25 | 1.05 | -0.68 to 2.97 | 0.286 | 1.000 |
| gemma-3-4b-it | Game situation plus actions' win probabilities | Game situation only | 25 | -0.89 | -2.82 to 0.52 | 0.469 | 1.000 |
| gemma-3-4b-it | Game situation plus actions' win probabilities | Game situation plus actions' success probabilities | 25 | -1.95 | -4.43 to 0.27 | 0.133 | 1.000 |
| qwen-2.5-7b-instruct | Game situation plus actions' success probabilities | Game situation only | 25 | -2.64 | -4.29 to -1.23 | 0.002 | 0.039 |
| qwen-2.5-7b-instruct | Game situation plus actions' win probabilities | Game situation only | 25 | -2.01 | -4.27 to -0.23 | 0.077 | 1.000 |
| qwen-2.5-7b-instruct | Game situation plus actions' win probabilities | Game situation plus actions' success probabilities | 25 | 0.63 | -2.01 to 2.89 | 0.648 | 1.000 |
| command-r7b-12-2024 | Game situation plus actions' success probabilities | Game situation only | 25 | -0.96 | -1.96 to -0.21 | 0.030 | 0.574 |
| command-r7b-12-2024 | Game situation plus actions' win probabilities | Game situation only | 25 | -0.51 | -1.12 to -0.04 | 0.125 | 1.000 |
| command-r7b-12-2024 | Game situation plus actions' win probabilities | Game situation plus actions' success probabilities | 25 | 0.45 | -0.28 to 1.18 | 0.251 | 1.000 |
| llama-3.1-8b-instruct | Game situation plus actions' success probabilities | Game situation only | 25 | -0.60 | -1.89 to 1.11 | 0.518 | 1.000 |
| llama-3.1-8b-instruct | Game situation plus actions' win probabilities | Game situation only | 25 | 1.24 | 0.28 to 2.43 | 0.038 | 0.643 |
| llama-3.1-8b-instruct | Game situation plus actions' win probabilities | Game situation plus actions' success probabilities | 25 | 1.85 | -0.18 to 3.58 | 0.067 | 0.975 |
| ministral-8b-2512 | Game situation plus actions' success probabilities | Game situation only | 25 | -2.16 | -3.85 to -0.11 | 0.031 | 0.574 |
| ministral-8b-2512 | Game situation plus actions' win probabilities | Game situation only | 25 | -3.44 | -5.32 to -1.87 | <0.001 | 0.005 |
| ministral-8b-2512 | Game situation plus actions' win probabilities | Game situation plus actions' success probabilities | 25 | -1.28 | -3.50 to 0.25 | 0.501 | 1.000 |

## Tests B, the 25 clear plays: each model and condition against a random pick

Difference = the win probability the model gives up minus what a random pick among the offered actions gives up; negative means the model beats a random pick.

| Model | Condition | Plays | Difference | 95% interval | p | Holm |
|---|---|---|---|---|---|---|
| llama-3.2-1b-instruct | Game situation only | 25 | -0.35 | -1.60 to 1.18 | 0.675 | 0.909 |
| llama-3.2-1b-instruct | Game situation plus actions' success probabilities | 25 | -1.62 | -3.20 to -0.25 | 0.047 | 0.327 |
| llama-3.2-1b-instruct | Game situation plus actions' win probabilities | 25 | -0.62 | -2.28 to 0.76 | 0.454 | 0.909 |
| llama-3.2-3b-instruct | Game situation only | 25 | -1.10 | -2.85 to 0.44 | 0.218 | 0.655 |
| llama-3.2-3b-instruct | Game situation plus actions' success probabilities | 25 | -1.70 | -3.38 to -0.21 | 0.047 | 0.327 |
| llama-3.2-3b-instruct | Game situation plus actions' win probabilities | 25 | -2.61 | -4.83 to -0.61 | 0.024 | 0.216 |
| gemma-3-4b-it | Game situation only | 25 | -3.56 | -5.20 to -1.97 | <0.001 | 0.009 |
| gemma-3-4b-it | Game situation plus actions' success probabilities | 25 | -2.50 | -4.37 to -0.64 | 0.017 | 0.183 |
| gemma-3-4b-it | Game situation plus actions' win probabilities | 25 | -4.45 | -6.89 to -2.36 | <0.001 | 0.003 |
| qwen-2.5-7b-instruct | Game situation only | 25 | -1.72 | -3.62 to 0.16 | 0.090 | 0.360 |
| qwen-2.5-7b-instruct | Game situation plus actions' success probabilities | 25 | -4.36 | -5.68 to -2.93 | <0.001 | 0.002 |
| qwen-2.5-7b-instruct | Game situation plus actions' win probabilities | 25 | -3.73 | -6.25 to -1.67 | <0.001 | 0.009 |
| command-r7b-12-2024 | Game situation only | 25 | -1.73 | -3.43 to -0.13 | 0.057 | 0.327 |
| command-r7b-12-2024 | Game situation plus actions' success probabilities | 25 | -2.69 | -4.23 to -1.21 | 0.001 | 0.019 |
| command-r7b-12-2024 | Game situation plus actions' win probabilities | 25 | -2.25 | -3.91 to -0.65 | 0.014 | 0.166 |
| llama-3.1-8b-instruct | Game situation only | 25 | -3.32 | -4.92 to -1.73 | <0.001 | 0.006 |
| llama-3.1-8b-instruct | Game situation plus actions' success probabilities | 25 | -3.92 | -5.41 to -2.35 | <0.001 | 0.003 |
| llama-3.1-8b-instruct | Game situation plus actions' win probabilities | 25 | -2.07 | -3.78 to -0.43 | 0.027 | 0.216 |
| ministral-8b-2512 | Game situation only | 25 | -2.27 | -3.99 to -0.58 | 0.019 | 0.187 |
| ministral-8b-2512 | Game situation plus actions' success probabilities | 25 | -4.43 | -5.74 to -3.01 | <0.001 | 0.002 |
| ministral-8b-2512 | Game situation plus actions' win probabilities | 25 | -5.71 | -7.85 to -4.11 | <0.001 | 0.001 |
