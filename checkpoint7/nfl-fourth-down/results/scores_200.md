# Scores on the 200 plays

Written by `scores_200/score_200.py`; the method is in that script's opening comment. Win probability given up is in percentage points; a model's figure is the mean over its valid replies, and 0 means nfl4th's best action. Each 95% range redraws whole games (93 games hold the 200 plays).

## Every system on the 200 plays

| System | Who decides | What the prompt holds besides the game situation | Win probability given up per valid reply, with the lowest and highest model in parentheses |
|---|---|---|---|
| A | nfl4th alone | No prompt; it takes the action with its own highest win probability | 0.00 |
| B | All seven small non-reasoning models, the three retired ones included | Nothing | 2.32 (1.57 to 2.60) |
| C | All seven small non-reasoning models, the three retired ones included | The probability of making the first down and of making the field goal | 1.52 (0.58 to 2.46) |
| D | All seven small non-reasoning models, the three retired ones included | nfl4th's win probability after each action | 1.77 (0.23 to 2.67) |
| B | Small non-reasoning models still in the study (4) | Nothing | 2.14 (1.57 to 2.60) |
| C | Small non-reasoning models still in the study (4) | The probability of making the first down and of making the field goal | 0.98 (0.58 to 1.51) |
| D | Small non-reasoning models still in the study (4) | nfl4th's win probability after each action | 1.26 (0.23 to 2.09) |
| B | Five small reasoning models | Nothing | 1.26 (0.33 to 2.08) |
| C | Five small reasoning models | The probability of making the first down and of making the field goal | 0.87 (0.23 to 1.36) |
| D | Five small reasoning models | nfl4th's win probability after each action | 0.00 (0.00 to 0.00) |
| E | Claude Opus 5.5, GPT-5.6 Sol | Nothing | 0.16, 0.28 |
| F | Claude Opus 5.5, GPT-5.6 Sol | The probability of making the first down and of making the field goal | 0.21, 0.27 |
| Trained model | Gradient-boosted trees, no language model | The inputs of B, or of C | 0.09 (B inputs), 0.08 (C inputs) |

For B, C and D the figure is the average of the group's models; for E and F it is each large model's own figure. The reasoning group leaves out the Qwen3.5-9B control with its reasoning switched off; its rows are in the next table. The rows of the small non-reasoning models still in the study leave out the retired ones: Llama 3.2 1B since 11 November 2026, because its choices follow its random seed rather than the play, and Llama 3.2 3B and Command R7B since 15 November. The paper uses these rows.

## Each model

Given up is the mean over valid replies, with its 95% range. The reliability test is a statistical test: its one-sided p-value is the share of game redraws at or above the critical value of 1.0. Before Holm, a model+system passes when that p-value is under 0.025; its range then lies under the critical value. After Holm, a model+system is reliable if, and only if, its p-value, adjusted by Holm over the 34 model+systems of models still in the study, is under 0.025. A range under the critical value is necessary for reliability, but not sufficient. The retired models (Llama 3.2 1B, Llama 3.2 3B and Command R7B) keep their rows, outside the count.

| Model | System | Valid replies | Given up (95% range) | Passes before Holm (p) | Reliable after Holm (adjusted p) | Invalid counted as worst | Best action chosen | Tries for a first down | Close / clear plays | Same decision in two runs |
|---|---|---|---|---|---|---|---|---|---|---|
| Llama 3.2 1B | B | 430 of 600 | 2.59 (2.13 to 3.14) | no (p = 1.000) | outside the count (retired) | 3.95 | 47% | 46% | 0.65 / 4.55 | 12% |
| Llama 3.2 1B | C | 488 of 600 | 2.36 (1.93 to 2.81) | no (p = 1.000) | outside the count (retired) | 3.59 | 48% | 74% | 0.46 / 4.30 | 49% |
| Llama 3.2 1B | D | 570 of 600 | 2.67 (2.20 to 3.20) | no (p = 1.000) | outside the count (retired) | 3.13 | 44% | 59% | 0.81 / 4.69 | 39% |
| Llama 3.2 3B | B | 600 of 600 | 2.58 (2.05 to 3.13) | no (p = 1.000) | outside the count (retired) | 2.58 | 44% | 84% | 0.44 / 4.72 | 83% |
| Llama 3.2 3B | C | 598 of 600 | 2.46 (1.92 to 3.05) | no (p = 1.000) | outside the count (retired) | 2.46 | 52% | 62% | 0.54 / 4.37 | 59% |
| Llama 3.2 3B | D | 600 of 600 | 2.15 (1.70 to 2.63) | no (p = 1.000) | outside the count (retired) | 2.15 | 48% | 92% | 0.39 / 3.91 | 92% |
| Gemma 3 4B | B | 600 of 600 | 1.57 (1.18 to 1.97) | no (p = 0.999) | no (p = 1.000) | 1.57 | 57% | 77% | 0.42 / 2.72 | 99% |
| Gemma 3 4B | C | 600 of 600 | 1.51 (1.14 to 1.91) | no (p = 0.997) | no (p = 1.000) | 1.51 | 60% | 42% | 0.48 / 2.53 | 98% |
| Gemma 3 4B | D | 600 of 600 | 1.09 (0.80 to 1.40) | no (p = 0.728) | no (p = 1.000) | 1.09 | 63% | 78% | 0.41 / 1.78 | 98% |
| Qwen 2.5 7B | B | 600 of 600 | 2.60 (1.91 to 3.39) | no (p = 1.000) | no (p = 1.000) | 2.60 | 51% | 72% | 0.46 / 4.75 | 92% |
| Qwen 2.5 7B | C | 600 of 600 | 1.00 (0.65 to 1.40) | no (p = 0.485) | no (p = 1.000) | 1.00 | 75% | 28% | 0.48 / 1.52 | 91% |
| Qwen 2.5 7B | D | 600 of 600 | 1.64 (1.23 to 2.08) | no (p = 0.999) | no (p = 1.000) | 1.64 | 58% | 84% | 0.35 / 2.93 | 94% |
| Command R7B | B | 600 of 600 | 2.53 (1.94 to 3.14) | no (p = 1.000) | outside the count (retired) | 2.53 | 44% | 98% | 0.41 / 4.66 | 97% |
| Command R7B | C | 600 of 600 | 1.87 (1.39 to 2.39) | no (p = 1.000) | outside the count (retired) | 1.87 | 53% | 88% | 0.40 / 3.35 | 95% |
| Command R7B | D | 600 of 600 | 2.53 (1.95 to 3.13) | no (p = 1.000) | outside the count (retired) | 2.53 | 43% | 99% | 0.41 / 4.65 | 98% |
| Llama 3.1 8B | B | 592 of 600 | 1.84 (1.41 to 2.29) | no (p = 1.000) | no (p = 1.000) | 1.94 | 54% | 83% | 0.52 / 3.16 | 88% |
| Llama 3.1 8B | C | 592 of 600 | 0.85 (0.56 to 1.19) | no (p = 0.172) | no (p = 1.000) | 0.94 | 74% | 58% | 0.30 / 1.38 | 86% |
| Llama 3.1 8B | D | 588 of 600 | 2.09 (1.61 to 2.61) | no (p = 1.000) | no (p = 1.000) | 2.19 | 49% | 94% | 0.39 / 3.81 | 92% |
| Ministral 8B | B | 600 of 600 | 2.54 (1.94 to 3.16) | no (p = 1.000) | no (p = 1.000) | 2.54 | 44% | 94% | 0.42 / 4.66 | 95% |
| Ministral 8B | C | 600 of 600 | 0.58 (0.32 to 0.92) | yes (p = 0.010) | no (p = 0.208) | 0.58 | 76% | 50% | 0.35 / 0.82 | 92% |
| Ministral 8B | D | 600 of 600 | 0.23 (0.14 to 0.35) | yes (p < 0.001) | yes (p < 0.001) | 0.23 | 83% | 60% | 0.23 / 0.24 | 91% |
| Qwen3.5-9B, reasoning on | B | 600 of 600 | 0.99 (0.72 to 1.29) | no (p = 0.462) | no (p = 1.000) | 0.99 | 72% | 60% | 0.31 / 1.67 | 76% |
| Qwen3.5-9B, reasoning on | C | 599 of 600 | 0.73 (0.50 to 1.00) | no (p = 0.025) | no (p = 0.502) | 0.75 | 73% | 45% | 0.39 / 1.08 | 82% |
| Qwen3.5-9B, reasoning on | D | 600 of 600 | 0.00 (0.00 to 0.00) | yes (p < 0.001) | yes (p < 0.001) | 0.00 | 100% | 43% | 0.00 / 0.00 | 99% |
| Granite 4.2 8B | B | 599 of 600 | 2.08 (1.59 to 2.61) | no (p = 1.000) | no (p = 1.000) | 2.10 | 50% | 91% | 0.43 / 3.74 | 88% |
| Granite 4.2 8B | C | 600 of 600 | 1.01 (0.70 to 1.38) | no (p = 0.507) | no (p = 1.000) | 1.01 | 69% | 50% | 0.43 / 1.59 | 84% |
| Granite 4.2 8B | D | 599 of 600 | 0.00 (0.00 to 0.00) | yes (p < 0.001) | yes (p < 0.001) | 0.02 | 100% | 43% | 0.00 / 0.00 | 100% |
| gpt-oss-20b | B | 599 of 600 | 1.91 (1.46 to 2.41) | no (p = 1.000) | no (p = 1.000) | 1.93 | 62% | 49% | 0.70 / 3.13 | 67% |
| gpt-oss-20b | C | 599 of 600 | 0.99 (0.73 to 1.27) | no (p = 0.457) | no (p = 1.000) | 1.00 | 67% | 36% | 0.45 / 1.54 | 81% |
| gpt-oss-20b | D | 600 of 600 | 0.00 (0.00 to 0.00) | yes (p < 0.001) | yes (p < 0.001) | 0.00 | 100% | 42% | 0.00 / 0.00 | 100% |
| Gemma 4 26B A4B | B | 599 of 600 | 0.33 (0.18 to 0.58) | yes (p < 0.001) | yes (p < 0.001) | 0.33 | 82% | 38% | 0.29 / 0.38 | 90% |
| Gemma 4 26B A4B | C | 600 of 600 | 0.23 (0.12 to 0.39) | yes (p < 0.001) | yes (p < 0.001) | 0.23 | 84% | 33% | 0.27 / 0.19 | 91% |
| Gemma 4 26B A4B | D | 599 of 600 | 0.00 (0.00 to 0.00) | yes (p < 0.001) | yes (p < 0.001) | 0.02 | 100% | 43% | 0.00 / 0.00 | 100% |
| Nemotron 3 Nano 30B A3B | B | 600 of 600 | 0.99 (0.74 to 1.26) | no (p = 0.468) | no (p = 1.000) | 0.99 | 66% | 73% | 0.41 / 1.57 | 84% |
| Nemotron 3 Nano 30B A3B | C | 598 of 600 | 1.36 (1.05 to 1.71) | no (p = 0.989) | no (p = 1.000) | 1.37 | 62% | 58% | 0.43 / 2.29 | 78% |
| Nemotron 3 Nano 30B A3B | D | 599 of 600 | 0.00 (0.00 to 0.00) | yes (p < 0.001) | yes (p < 0.001) | 0.02 | 100% | 43% | 0.00 / 0.00 | 100% |
| Qwen3.5-9B, reasoning off (control) | B | 591 of 600 | 1.67 (1.13 to 2.29) | no (p = 0.994) | no (p = 1.000) | 1.78 | 69% | 40% | 0.77 / 2.58 | 77% |
| Qwen3.5-9B, reasoning off (control) | C | 592 of 600 | 0.74 (0.50 to 1.04) | no (p = 0.043) | no (p = 0.817) | 0.80 | 76% | 33% | 0.36 / 1.12 | 74% |
| Qwen3.5-9B, reasoning off (control) | D | 583 of 600 | 0.07 (0.01 to 0.15) | yes (p < 0.001) | yes (p < 0.001) | 0.23 | 98% | 43% | 0.03 / 0.10 | 97% |
| Claude Opus 5.5 | E | 600 of 600 | 0.16 (0.09 to 0.24) | yes (p < 0.001) | yes (p < 0.001) | 0.16 | 86% | 36% | 0.23 / 0.08 | 96% |
| Claude Opus 5.5 | F | 600 of 600 | 0.21 (0.12 to 0.31) | yes (p < 0.001) | yes (p < 0.001) | 0.21 | 85% | 30% | 0.27 / 0.14 | 96% |
| GPT-5.6 Sol | E | 600 of 600 | 0.28 (0.17 to 0.41) | yes (p < 0.001) | yes (p < 0.001) | 0.28 | 82% | 31% | 0.30 / 0.27 | 95% |
| GPT-5.6 Sol | F | 600 of 600 | 0.27 (0.17 to 0.39) | yes (p < 0.001) | yes (p < 0.001) | 0.27 | 82% | 27% | 0.34 / 0.20 | 94% |

## What the extra numbers change, model by model

Each difference is paired by play and is in percentage points per play; a negative value means the model gives up less with the extra numbers. Excludes zero is the check before allowing for many comparisons. A difference is beyond luck when its two-sided p-value, from the same game redraws as the range and adjusted by Holm within its column, is under 0.05. The Holm adjustment counts the models still in the study: 12 tests in the C-minus-B column and 10 in the D-minus-B column. The retired models keep their rows, outside the count.

| Model | C minus B (95% range) | Excludes zero | Beyond luck after Holm (adjusted p) | D minus B (95% range) | Excludes zero | Beyond luck after Holm (adjusted p) | Plays compared (C, D) |
|---|---|---|---|---|---|---|---|
| Llama 3.2 1B | -0.19 (-0.58 to 0.16) | no | outside the count (retired) | 0.20 (-0.08 to 0.46) | no | outside the count (retired) | 200, 200 |
| Llama 3.2 3B | -0.12 (-0.42 to 0.19) | no | outside the count (retired) | -0.43 (-0.66 to -0.19) | yes | outside the count (retired) | 200, 200 |
| Gemma 3 4B | -0.06 (-0.53 to 0.40) | no | no (p = 1.000) | -0.48 (-0.84 to -0.16) | yes | yes (p = 0.002) | 200, 200 |
| Qwen 2.5 7B | -1.60 (-2.44 to -0.87) | yes | yes (p < 0.001) | -0.96 (-1.40 to -0.58) | yes | yes (p < 0.001) | 200, 200 |
| Command R7B | -0.66 (-1.00 to -0.36) | yes | outside the count (retired) | 0.00 (-0.08 to 0.09) | no | outside the count (retired) | 200, 200 |
| Llama 3.1 8B | -0.99 (-1.43 to -0.55) | yes | yes (p < 0.001) | 0.27 (0.01 to 0.54) | yes | yes (p = 0.044) | 200, 200 |
| Ministral 8B | -1.96 (-2.60 to -1.34) | yes | yes (p < 0.001) | -2.30 (-2.94 to -1.70) | yes | yes (p < 0.001) | 200, 200 |
| Qwen3.5-9B, reasoning on | -0.26 (-0.55 to 0.05) | no | no (p = 0.285) | -0.99 (-1.28 to -0.72) | yes | yes (p < 0.001) | 200, 200 |
| Granite 4.2 8B | -1.09 (-1.61 to -0.58) | yes | yes (p < 0.001) | -2.10 (-2.62 to -1.59) | yes | yes (p < 0.001) | 200, 200 |
| gpt-oss-20b | -0.92 (-1.40 to -0.46) | yes | yes (p = 0.001) | -1.91 (-2.40 to -1.45) | yes | yes (p < 0.001) | 200, 200 |
| Gemma 4 26B A4B | -0.10 (-0.21 to -0.02) | yes | no (p = 0.064) | -0.33 (-0.58 to -0.18) | yes | yes (p < 0.001) | 200, 200 |
| Nemotron 3 Nano 30B A3B | 0.37 (0.06 to 0.69) | yes | no (p = 0.088) | -0.99 (-1.26 to -0.74) | yes | yes (p < 0.001) | 200, 200 |
| Qwen3.5-9B, reasoning off (control) | -0.96 (-1.52 to -0.49) | yes | yes (p < 0.001) | -1.63 (-2.24 to -1.11) | yes | yes (p < 0.001) | 200, 200 |
| Claude Opus 5.5 (F minus E) | 0.05 (0.00 to 0.12) | no | no (p = 0.285) | - | - | - | 200, - |
| GPT-5.6 Sol (F minus E) | -0.01 (-0.06 to 0.03) | no | no (p = 1.000) | - | - | - | 200, - |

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

Cost is the billed OpenRouter cost per 1,000 calls, averaged over the calls that carry a cost; the first trial, copied for the 50 study plays, did not record costs. The Colab run has no bill. Time is the median wall-clock seconds per call, which includes waiting on the host; Qwen 2.5 7B's time is on a Colab A100. Output tokens include any reasoning tokens; each model's own tokenizer counts them, so counts differ between models for the same prompt.

| Model | Cost per 1,000 calls | Median seconds per call | Mean tokens per call: input, output, total |
|---|---|---|---|
| Llama 3.2 1B | $0.02 (1,350 of 1,800 calls priced) | 1.0 | 181, 73, 254 |
| Llama 3.2 3B | $0.04 (1,350 of 1,800 calls priced) | 1.7 | 181, 91, 272 |
| Gemma 3 4B | $0.02 (1,350 of 1,800 calls priced) | 1.2 | 205, 93, 299 |
| Qwen 2.5 7B | no bill (Colab A100) | 0.6 | 203, 58, 261 |
| Command R7B | $0.02 (1,350 of 1,800 calls priced) | 1.3 | 199, 70, 270 |
| Llama 3.1 8B | $0.01 (1,350 of 1,800 calls priced) | 3.3 | 180, 96, 276 |
| Ministral 8B | $0.04 (1,350 of 1,800 calls priced) | 1.4 | 181, 96, 277 |
| Qwen3.5-9B, reasoning on | $0.80 (1,800 of 1,800 calls priced) | 139.3 | 192, 5,127, 5,320 |
| Granite 4.2 8B | $0.26 (1,800 of 1,800 calls priced) | 14.8 | 212, 1,667, 1,879 |
| gpt-oss-20b | $0.10 (1,800 of 1,800 calls priced) | 5.9 | 224, 644, 868 |
| Gemma 4 26B A4B | $0.28 (1,800 of 1,800 calls priced) | 9.3 | 212, 869, 1,081 |
| Nemotron 3 Nano 30B A3B | $0.13 (1,800 of 1,800 calls priced) | 2.4 | 194, 511, 704 |
| Qwen3.5-9B, reasoning off (control) | $0.04 (1,800 of 1,800 calls priced) | 4.2 | 194, 102, 297 |
| Claude Opus 5.5 | $7.76 (1,200 of 1,200 calls priced) | 5.0 | 248, 338, 586 |
| GPT-5.6 Sol | $2.98 (1,200 of 1,200 calls priced) | 3.5 | 169, 115, 284 |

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
| All seven small non-reasoning models, the three retired ones included | $0.20 |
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
