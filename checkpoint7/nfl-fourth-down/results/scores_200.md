# Scores on the 200 plays

Written by `scores_200/score_200.py`; the method is in that script's opening comment. Win probability given up is in percentage points per play; 0 means nfl4th's best action. Each 95% range redraws whole games (93 games hold the 200 plays).

## Every system on the 200 plays

| System | Who decides | What the prompt holds besides the game situation | Win probability given up per play, with the lowest and highest model in parentheses |
|---|---|---|---|
| A | nfl4th alone | No prompt; it takes the action with its own highest win probability | 0.00 |
| B | Seven small non-reasoning models | Nothing | 2.32 (1.57 to 2.60) |
| C | Seven small non-reasoning models | The probability of making the first down and of making the field goal | 1.52 (0.58 to 2.46) |
| D | Seven small non-reasoning models | nfl4th's win probability after each action | 1.77 (0.23 to 2.67) |
| B | Five small reasoning models | Nothing | 1.26 (0.33 to 2.08) |
| C | Five small reasoning models | The probability of making the first down and of making the field goal | 0.87 (0.23 to 1.36) |
| D | Five small reasoning models | nfl4th's win probability after each action | 0.00 (0.00 to 0.00) |
| E | Claude Opus 5.5, GPT-5.6 Sol | Nothing | 0.16, 0.28 |
| F | Claude Opus 5.5, GPT-5.6 Sol | The probability of making the first down and of making the field goal | 0.21, 0.27 |
| Trained model | Gradient-boosted trees, no language model | The inputs of B, or of C | 0.09 (B inputs), 0.08 (C inputs) |

For B, C and D the figure is the average of the group's models; for E and F it is each large model's own figure. The reasoning group leaves out the Qwen3.5-9B control with its reasoning switched off; its rows are in the next table.

## Each model

Given up is the mean over valid replies, with its 95% range. Reliable means the whole range lies under the critical value of 1.0.

| Model | System | Valid replies | Given up (95% range) | Reliable | Invalid counted as worst | Best action chosen | Tries for a first down | Close / clear plays |
|---|---|---|---|---|---|---|---|---|
| Llama 3.2 1B | B | 430 of 600 | 2.59 (2.13 to 3.14) | no | 3.95 | 47% | 46% | 0.65 / 4.55 |
| Llama 3.2 1B | C | 488 of 600 | 2.36 (1.93 to 2.81) | no | 3.59 | 48% | 74% | 0.46 / 4.30 |
| Llama 3.2 1B | D | 570 of 600 | 2.67 (2.20 to 3.20) | no | 3.13 | 44% | 59% | 0.81 / 4.69 |
| Llama 3.2 3B | B | 600 of 600 | 2.58 (2.05 to 3.13) | no | 2.58 | 44% | 84% | 0.44 / 4.72 |
| Llama 3.2 3B | C | 598 of 600 | 2.46 (1.92 to 3.05) | no | 2.46 | 52% | 62% | 0.54 / 4.37 |
| Llama 3.2 3B | D | 600 of 600 | 2.15 (1.70 to 2.63) | no | 2.15 | 48% | 92% | 0.39 / 3.91 |
| Gemma 3 4B | B | 600 of 600 | 1.57 (1.18 to 1.97) | no | 1.57 | 57% | 77% | 0.42 / 2.72 |
| Gemma 3 4B | C | 600 of 600 | 1.51 (1.14 to 1.91) | no | 1.51 | 60% | 42% | 0.48 / 2.53 |
| Gemma 3 4B | D | 600 of 600 | 1.09 (0.80 to 1.40) | no | 1.09 | 63% | 78% | 0.41 / 1.78 |
| Qwen 2.5 7B | B | 600 of 600 | 2.60 (1.91 to 3.39) | no | 2.60 | 51% | 72% | 0.46 / 4.75 |
| Qwen 2.5 7B | C | 600 of 600 | 1.00 (0.65 to 1.40) | no | 1.00 | 75% | 28% | 0.48 / 1.52 |
| Qwen 2.5 7B | D | 600 of 600 | 1.64 (1.23 to 2.08) | no | 1.64 | 58% | 84% | 0.35 / 2.93 |
| Command R7B | B | 600 of 600 | 2.53 (1.94 to 3.14) | no | 2.53 | 44% | 98% | 0.41 / 4.66 |
| Command R7B | C | 600 of 600 | 1.87 (1.39 to 2.39) | no | 1.87 | 53% | 88% | 0.40 / 3.35 |
| Command R7B | D | 600 of 600 | 2.53 (1.95 to 3.13) | no | 2.53 | 43% | 99% | 0.41 / 4.65 |
| Llama 3.1 8B | B | 592 of 600 | 1.84 (1.41 to 2.29) | no | 1.94 | 54% | 83% | 0.52 / 3.16 |
| Llama 3.1 8B | C | 592 of 600 | 0.85 (0.56 to 1.19) | no | 0.94 | 74% | 58% | 0.30 / 1.38 |
| Llama 3.1 8B | D | 588 of 600 | 2.09 (1.61 to 2.61) | no | 2.19 | 49% | 94% | 0.39 / 3.81 |
| Ministral 8B | B | 600 of 600 | 2.54 (1.94 to 3.16) | no | 2.54 | 44% | 94% | 0.42 / 4.66 |
| Ministral 8B | C | 600 of 600 | 0.58 (0.32 to 0.92) | yes | 0.58 | 76% | 50% | 0.35 / 0.82 |
| Ministral 8B | D | 600 of 600 | 0.23 (0.14 to 0.35) | yes | 0.23 | 83% | 60% | 0.23 / 0.24 |
| Qwen3.5-9B, reasoning on | B | 600 of 600 | 0.99 (0.72 to 1.29) | no | 0.99 | 72% | 60% | 0.31 / 1.67 |
| Qwen3.5-9B, reasoning on | C | 599 of 600 | 0.73 (0.50 to 1.00) | no | 0.75 | 73% | 45% | 0.39 / 1.08 |
| Qwen3.5-9B, reasoning on | D | 600 of 600 | 0.00 (0.00 to 0.00) | yes | 0.00 | 100% | 43% | 0.00 / 0.00 |
| Granite 4.2 8B | B | 599 of 600 | 2.08 (1.59 to 2.61) | no | 2.10 | 50% | 91% | 0.43 / 3.74 |
| Granite 4.2 8B | C | 600 of 600 | 1.01 (0.70 to 1.38) | no | 1.01 | 69% | 50% | 0.43 / 1.59 |
| Granite 4.2 8B | D | 599 of 600 | 0.00 (0.00 to 0.00) | yes | 0.02 | 100% | 43% | 0.00 / 0.00 |
| gpt-oss-20b | B | 599 of 600 | 1.91 (1.46 to 2.41) | no | 1.93 | 62% | 49% | 0.70 / 3.13 |
| gpt-oss-20b | C | 599 of 600 | 0.99 (0.73 to 1.27) | no | 1.00 | 67% | 36% | 0.45 / 1.54 |
| gpt-oss-20b | D | 600 of 600 | 0.00 (0.00 to 0.00) | yes | 0.00 | 100% | 42% | 0.00 / 0.00 |
| Gemma 4 26B A4B | B | 599 of 600 | 0.33 (0.18 to 0.58) | yes | 0.33 | 82% | 38% | 0.29 / 0.38 |
| Gemma 4 26B A4B | C | 600 of 600 | 0.23 (0.12 to 0.39) | yes | 0.23 | 84% | 33% | 0.27 / 0.19 |
| Gemma 4 26B A4B | D | 599 of 600 | 0.00 (0.00 to 0.00) | yes | 0.02 | 100% | 43% | 0.00 / 0.00 |
| Nemotron 3 Nano 30B A3B | B | 600 of 600 | 0.99 (0.74 to 1.26) | no | 0.99 | 66% | 73% | 0.41 / 1.57 |
| Nemotron 3 Nano 30B A3B | C | 598 of 600 | 1.36 (1.05 to 1.71) | no | 1.37 | 62% | 58% | 0.43 / 2.29 |
| Nemotron 3 Nano 30B A3B | D | 599 of 600 | 0.00 (0.00 to 0.00) | yes | 0.02 | 100% | 43% | 0.00 / 0.00 |
| Qwen3.5-9B, reasoning off (control) | B | 591 of 600 | 1.67 (1.13 to 2.29) | no | 1.78 | 69% | 40% | 0.77 / 2.58 |
| Qwen3.5-9B, reasoning off (control) | C | 592 of 600 | 0.74 (0.50 to 1.04) | no | 0.80 | 76% | 33% | 0.36 / 1.12 |
| Qwen3.5-9B, reasoning off (control) | D | 583 of 600 | 0.07 (0.01 to 0.15) | yes | 0.23 | 98% | 43% | 0.03 / 0.10 |
| Claude Opus 5.5 | E | 600 of 600 | 0.16 (0.09 to 0.24) | yes | 0.16 | 86% | 36% | 0.23 / 0.08 |
| Claude Opus 5.5 | F | 600 of 600 | 0.21 (0.12 to 0.31) | yes | 0.21 | 85% | 30% | 0.27 / 0.14 |
| GPT-5.6 Sol | E | 600 of 600 | 0.28 (0.17 to 0.41) | yes | 0.28 | 82% | 31% | 0.30 / 0.27 |
| GPT-5.6 Sol | F | 600 of 600 | 0.27 (0.17 to 0.39) | yes | 0.27 | 82% | 27% | 0.34 / 0.20 |

## What the extra numbers change, model by model

Each difference is paired by play and is in percentage points per play; a negative value means the model gives up less with the extra numbers.

| Model | C minus B (95% range) | Excludes zero | D minus B (95% range) | Excludes zero | Plays compared (C, D) |
|---|---|---|---|---|---|
| Llama 3.2 1B | -0.19 (-0.58 to 0.16) | no | 0.20 (-0.08 to 0.46) | no | 200, 200 |
| Llama 3.2 3B | -0.12 (-0.42 to 0.19) | no | -0.43 (-0.66 to -0.19) | yes | 200, 200 |
| Gemma 3 4B | -0.06 (-0.53 to 0.40) | no | -0.48 (-0.84 to -0.16) | yes | 200, 200 |
| Qwen 2.5 7B | -1.60 (-2.44 to -0.87) | yes | -0.96 (-1.40 to -0.58) | yes | 200, 200 |
| Command R7B | -0.66 (-1.00 to -0.36) | yes | 0.00 (-0.08 to 0.09) | no | 200, 200 |
| Llama 3.1 8B | -0.99 (-1.43 to -0.55) | yes | 0.27 (0.01 to 0.54) | yes | 200, 200 |
| Ministral 8B | -1.96 (-2.60 to -1.34) | yes | -2.30 (-2.94 to -1.70) | yes | 200, 200 |
| Qwen3.5-9B, reasoning on | -0.26 (-0.55 to 0.05) | no | -0.99 (-1.28 to -0.72) | yes | 200, 200 |
| Granite 4.2 8B | -1.09 (-1.61 to -0.58) | yes | -2.10 (-2.62 to -1.59) | yes | 200, 200 |
| gpt-oss-20b | -0.92 (-1.40 to -0.46) | yes | -1.91 (-2.40 to -1.45) | yes | 200, 200 |
| Gemma 4 26B A4B | -0.10 (-0.21 to -0.02) | yes | -0.33 (-0.58 to -0.18) | yes | 200, 200 |
| Nemotron 3 Nano 30B A3B | 0.37 (0.06 to 0.69) | yes | -0.99 (-1.26 to -0.74) | yes | 200, 200 |
| Qwen3.5-9B, reasoning off (control) | -0.96 (-1.52 to -0.49) | yes | -1.63 (-2.24 to -1.11) | yes | 200, 200 |
| Claude Opus 5.5 (F minus E) | 0.05 (0.00 to 0.12) | no | - | - | 200, - |
| GPT-5.6 Sol (F minus E) | -0.01 (-0.06 to 0.03) | no | - | - | 200, - |

## Rules that need no language model

| Rule | Given up per play | Plays |
|---|---|---|
| Random pick among the offered actions | 3.34 | 200 |
| Always try for a first down | 2.57 | 200 |
| Always kick the field goal | 5.44 | 200 |
| Always punt (plays offering a punt) | 1.93 | 102 |
| Coach's real choice (plays where it was an offered action) | 0.38 | 186 |
| Logistic regression, B inputs (ml_baseline) | 0.42 (0.16 to 0.76) | 200 |
| Gradient-boosted trees, B inputs (ml_baseline) | 0.09 (0.05 to 0.13) | 200 |
| Logistic regression, C inputs (ml_baseline) | 0.34 (0.08 to 0.66) | 200 |
| Gradient-boosted trees, C inputs (ml_baseline) | 0.08 (0.05 to 0.12) | 200 |

## Cost and time per call

Cost is the billed OpenRouter cost per 1,000 calls, averaged over the calls that carry a cost; the first trial, copied for the 50 study plays, did not record costs. The Colab run has no bill. Time is the median wall-clock seconds per call, which includes waiting on the host; Qwen 2.5 7B's time is on a Colab A100. Output tokens include any reasoning tokens.

| Model | Cost per 1,000 calls | Median seconds per call | Mean output tokens per call |
|---|---|---|---|
| Llama 3.2 1B | $0.02 (1,350 of 1,800 calls priced) | 1.0 | 73 |
| Llama 3.2 3B | $0.04 (1,350 of 1,800 calls priced) | 1.7 | 91 |
| Gemma 3 4B | $0.02 (1,350 of 1,800 calls priced) | 1.2 | 93 |
| Qwen 2.5 7B | no bill (Colab A100) | 0.6 | 58 |
| Command R7B | $0.02 (1,350 of 1,800 calls priced) | 1.3 | 70 |
| Llama 3.1 8B | $0.01 (1,350 of 1,800 calls priced) | 3.3 | 96 |
| Ministral 8B | $0.04 (1,350 of 1,800 calls priced) | 1.4 | 96 |
| Qwen3.5-9B, reasoning on | $0.80 (1,800 of 1,800 calls priced) | 139.3 | 5,127 |
| Granite 4.2 8B | $0.26 (1,800 of 1,800 calls priced) | 14.8 | 1,667 |
| gpt-oss-20b | $0.10 (1,800 of 1,800 calls priced) | 5.9 | 644 |
| Gemma 4 26B A4B | $0.28 (1,800 of 1,800 calls priced) | 9.3 | 869 |
| Nemotron 3 Nano 30B A3B | $0.13 (1,800 of 1,800 calls priced) | 2.4 | 511 |
| Qwen3.5-9B, reasoning off (control) | $0.04 (1,800 of 1,800 calls priced) | 4.2 | 102 |
| Claude Opus 5.5 | $7.76 (1,200 of 1,200 calls priced) | 5.0 | 338 |
| GPT-5.6 Sol | $2.98 (1,200 of 1,200 calls priced) | 3.5 | 115 |

## Counts for the study log

System D's lean toward trying for a first down, for the seven small non-reasoning models:

| What is counted | 50 study plays | 200 plays |
|---|---|---|
| Valid replies | 1,041 | 4,158 |
| Replies that miss nfl4th's best action | 451 | 1,844 |
| Of those, replies that try for a first down | 416 | 1,705 |

- nfl4th's best action is to try for a first down on 85 of the 200 plays.
- The five reasoning models pick nfl4th's best action on 2,995 of their 2,997 valid replies in D.
- 167 of the 200 plays share a game with another play; the plays come from 93 games.

The trained models' misses on the 200 plays, by nfl4th's best action:

| Model | Inputs | Missed, try for a first down best | Missed, field goal best | Missed, punt best | Field goal chosen |
|---|---|---|---|---|---|
| Gradient-boosted trees | B | 16 of 85 | 4 of 53 | 1 of 62 | 63 (nfl4th: 53) |
| Gradient-boosted trees | C | 15 of 85 | 4 of 53 | 2 of 62 | 62 (nfl4th: 53) |
| Logistic regression | B | 13 of 85 | 14 of 53 | 4 of 62 | 52 (nfl4th: 53) |
| Logistic regression | C | 16 of 85 | 5 of 53 | 3 of 62 | 62 (nfl4th: 53) |

Billed cost recorded in each group's files, over the calls that carry a cost:

| Group | Billed cost |
|---|---|
| Seven small non-reasoning models | $0.20 |
| Five small reasoning models | $2.89 |
| Claude Opus 5.5, GPT-5.6 Sol | $12.88 |

## Check against the Phase 2 report

Table 1 of the Phase 2 report, recomputed from these files on the 50 study plays (c01 to c50), with Qwen 2.5 7B's OpenRouter replies as that report used them:

| Row | Phase 2 report | Recomputed |
|---|---|---|
| small, none | 2.16, 1.40, 2.93 | 2.16, 1.40, 2.93 |
| small, components | 1.61, 0.91, 2.33 | 1.61, 0.91, 2.33 |
| small, full | 1.60, 0.20, 2.82 | 1.60, 0.20, 2.82 |
| large, none | 0.10, 0.17 | 0.10, 0.17 |
| large, components | 0.12, 0.16 | 0.12, 0.16 |

All rows match: yes.
