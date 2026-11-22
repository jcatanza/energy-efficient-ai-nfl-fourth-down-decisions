# Each model's score re-averaged to the real mix of 2026 plays

Written by `real_mix/score_real_mix.py`; the method is in its opening comment. Each cell is the win probability given up, in percentage points; lower is better. A bold cell passes the reliability test before the Holm adjustment: its whole 95% range lies under 1.0 point. Ranges redraw whole games of both sets together, 10,000 times; 0 redraws were dropped because they left a group empty.

Real 2026 plays in games not nearly decided: 1,542. By kind: close 851, between 538, clear 153. By kind and number of actions: close with 2 actions 217, close with 3 actions 634, between with 2 actions 144, between with 3 actions 394, clear with 2 actions 49, clear with 3 actions 104. The 200 test plays hold 52, 48, 46, 54 plays in the four close and clear groups, in that order, and the between set 50 and 50. So among close plays, two-action plays make up 52% of the test set but 25% of real plays: 2.0 times their real share.

"Close and clear, re-averaged" weights the four close and clear groups by their real counts (217, 634, 49, 104); "by kind alone" weights close and clear 851 to 153. Every model has this figure, so it is the one to compare models by. "With between plays" adds the two between groups; every model still in the study answered the between plays. The retired models (Llama 3.2 1B, Llama 3.2 3B and Command R7B) are left out of every table.

Tables 1 to 3 come before the Holm adjustment. Table 4 holds the reliability test that counts, adjusted by Holm over its 34 model+systems. Its last row, System H, is a benchmark shown for reference, with no test.

## Table 1. Every model and system, usual order of the actions

One value per valid reply.

| Model | System | Plain, 200 plays | Close and clear, re-averaged | By kind alone | With between plays, re-averaged | By kind alone |
|---|---|---|---|---|---|---|
| Gemma 3 4B | B | 1.57 (1.18 to 1.97) | **0.74 (0.60 to 0.90)** | 0.77 | 0.95 (0.79 to 1.10) | 0.97 |
| Gemma 3 4B | C | 1.51 (1.14 to 1.91) | **0.75 (0.59 to 0.92)** | 0.79 | 0.96 (0.80 to 1.14) | 0.97 |
| Gemma 3 4B | D | 1.09 (0.80 to 1.40) | **0.65 (0.51 to 0.79)** | 0.62 | 0.95 (0.78 to 1.13) | 0.89 |
| Qwen 2.5 7B | B | 2.60 (1.91 to 3.39) | 1.27 (1.03 to 1.52) | 1.11 | 1.66 (1.38 to 1.96) | 1.36 |
| Qwen 2.5 7B | C | 1.00 (0.65 to 1.40) | **0.63 (0.42 to 0.85)** | 0.64 | **0.63 (0.46 to 0.81)** | 0.65 |
| Qwen 2.5 7B | D | 1.64 (1.23 to 2.08) | 0.90 (0.74 to 1.06) | 0.74 | 1.19 (1.02 to 1.35) | 0.94 |
| Llama 3.1 8B | B | 1.84 (1.41 to 2.29) | 1.01 (0.82 to 1.19) | 0.92 | 1.32 (1.11 to 1.53) | 1.18 |
| Llama 3.1 8B | C | 0.85 (0.56 to 1.19) | **0.46 (0.34 to 0.60)** | 0.47 | **0.59 (0.47 to 0.72)** | 0.55 |
| Llama 3.1 8B | D | 2.09 (1.61 to 2.61) | 0.99 (0.82 to 1.16) | 0.91 | 1.30 (1.13 to 1.47) | 1.18 |
| Ministral 8B | B | 2.54 (1.94 to 3.16) | 1.13 (0.95 to 1.31) | 1.07 | 1.47 (1.28 to 1.65) | 1.34 |
| Ministral 8B | C | **0.58 (0.32 to 0.92)** | **0.40 (0.28 to 0.54)** | 0.42 | **0.45 (0.35 to 0.56)** | 0.46 |
| Ministral 8B | D | **0.23 (0.14 to 0.35)** | **0.27 (0.18 to 0.37)** | 0.23 | **0.34 (0.25 to 0.43)** | 0.27 |
| Qwen3.5-9B, reasoning on | B | 0.99 (0.72 to 1.29) | **0.53 (0.41 to 0.66)** | 0.52 | **0.67 (0.52 to 0.85)** | 0.62 |
| Qwen3.5-9B, reasoning on | C | 0.73 (0.50 to 1.00) | **0.47 (0.34 to 0.62)** | 0.49 | **0.59 (0.47 to 0.72)** | 0.61 |
| Qwen3.5-9B, reasoning on | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 | **0.00 (0.00 to 0.00)** | 0.00 |
| Granite 4.2 8B | B | 2.08 (1.59 to 2.61) | 1.01 (0.83 to 1.20) | 0.94 | 1.27 (1.09 to 1.45) | 1.18 |
| Granite 4.2 8B | C | 1.01 (0.70 to 1.38) | **0.63 (0.49 to 0.80)** | 0.61 | 0.89 (0.73 to 1.05) | 0.80 |
| Granite 4.2 8B | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 | **0.00 (0.00 to 0.00)** | 0.00 |
| gpt-oss-20b | B | 1.91 (1.46 to 2.41) | 1.28 (0.93 to 1.66) | 1.07 | 1.64 (1.33 to 1.98) | 1.33 |
| gpt-oss-20b | C | 0.99 (0.73 to 1.27) | **0.56 (0.45 to 0.68)** | 0.62 | **0.70 (0.60 to 0.80)** | 0.75 |
| gpt-oss-20b | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 | **0.00 (0.00 to 0.00)** | 0.00 |
| Gemma 4 26B A4B | B | **0.33 (0.18 to 0.58)** | **0.33 (0.21 to 0.46)** | 0.30 | **0.30 (0.21 to 0.39)** | 0.28 |
| Gemma 4 26B A4B | C | **0.23 (0.12 to 0.39)** | **0.22 (0.15 to 0.31)** | 0.26 | **0.23 (0.16 to 0.30)** | 0.27 |
| Gemma 4 26B A4B | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 | **0.00 (0.00 to 0.00)** | 0.00 |
| Nemotron 3 Nano 30B A3B | B | 0.99 (0.74 to 1.26) | **0.65 (0.50 to 0.81)** | 0.59 | 0.97 (0.80 to 1.16) | 0.86 |
| Nemotron 3 Nano 30B A3B | C | 1.36 (1.05 to 1.71) | **0.78 (0.63 to 0.93)** | 0.71 | 1.02 (0.87 to 1.18) | 0.91 |
| Nemotron 3 Nano 30B A3B | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 | **0.00 (0.00 to 0.00)** | 0.00 |
| Qwen3.5-9B, reasoning off (control) | B | 1.67 (1.13 to 2.29) | 1.28 (0.88 to 1.70) | 1.04 | 1.55 (1.19 to 1.93) | 1.23 |
| Qwen3.5-9B, reasoning off (control) | C | 0.74 (0.50 to 1.04) | **0.40 (0.29 to 0.51)** | 0.48 | **0.44 (0.35 to 0.54)** | 0.55 |
| Qwen3.5-9B, reasoning off (control) | D | **0.07 (0.01 to 0.15)** | **0.03 (0.01 to 0.06)** | 0.04 | **0.03 (0.01 to 0.05)** | 0.03 |
| Claude Opus 5.5 | E | **0.16 (0.09 to 0.24)** | **0.18 (0.10 to 0.27)** | 0.21 | **0.16 (0.10 to 0.23)** | 0.19 |
| Claude Opus 5.5 | F | **0.21 (0.12 to 0.31)** | **0.20 (0.12 to 0.29)** | 0.25 | **0.16 (0.11 to 0.23)** | 0.20 |
| GPT-5.6 Sol | E | **0.28 (0.17 to 0.41)** | **0.30 (0.20 to 0.41)** | 0.29 | **0.25 (0.17 to 0.34)** | 0.24 |
| GPT-5.6 Sol | F | **0.27 (0.17 to 0.39)** | **0.32 (0.21 to 0.44)** | 0.32 | **0.28 (0.19 to 0.37)** | 0.28 |

## Table 2. Balanced for the order of the actions

One value per play: the mean of its per-order means. The table lists every model+system that answered every order on both sets.

| Model | System | Plain, 200 plays | Close and clear, re-averaged | By kind alone | With between plays, re-averaged | By kind alone | Plays left out |
|---|---|---|---|---|---|---|---|
| Gemma 3 4B | B | 1.68 (1.28 to 2.09) | **0.76 (0.62 to 0.91)** | 0.82 | 0.95 (0.80 to 1.11) | 1.01 | 0 |
| Gemma 3 4B | C | 1.34 (1.00 to 1.70) | **0.67 (0.53 to 0.81)** | 0.75 | **0.79 (0.67 to 0.92)** | 0.90 | 0 |
| Gemma 3 4B | D | 1.34 (1.05 to 1.65) | 1.01 (0.83 to 1.20) | 0.90 | 1.29 (1.09 to 1.50) | 1.13 | 0 |
| Qwen 2.5 7B | B | 3.21 (2.74 to 3.74) | 2.32 (2.12 to 2.54) | 1.86 | 2.57 (2.40 to 2.76) | 2.07 | 0 |
| Qwen 2.5 7B | C | 1.34 (0.99 to 1.71) | 0.84 (0.65 to 1.04) | 0.83 | 0.91 (0.74 to 1.07) | 0.93 | 0 |
| Qwen 2.5 7B | D | 0.86 (0.67 to 1.05) | **0.56 (0.44 to 0.69)** | 0.46 | **0.68 (0.57 to 0.79)** | 0.53 | 0 |
| Llama 3.1 8B | B | 2.06 (1.72 to 2.46) | 1.48 (1.28 to 1.68) | 1.27 | 1.77 (1.61 to 1.94) | 1.53 | 0 |
| Llama 3.1 8B | C | 1.34 (1.06 to 1.65) | **0.78 (0.65 to 0.92)** | 0.77 | **0.84 (0.73 to 0.95)** | 0.85 | 0 |
| Llama 3.1 8B | D | 2.80 (2.47 to 3.15) | 2.12 (1.93 to 2.30) | 1.70 | 2.33 (2.18 to 2.49) | 1.92 | 1 |
| Ministral 8B | B | 2.15 (1.66 to 2.65) | 1.05 (0.89 to 1.19) | 0.97 | 1.34 (1.18 to 1.50) | 1.20 | 0 |
| Ministral 8B | C | 0.88 (0.62 to 1.19) | **0.49 (0.40 to 0.59)** | 0.55 | **0.55 (0.47 to 0.63)** | 0.64 | 0 |
| Ministral 8B | D | **0.13 (0.09 to 0.17)** | **0.17 (0.12 to 0.23)** | 0.14 | **0.19 (0.14 to 0.23)** | 0.15 | 0 |
| Qwen3.5-9B, reasoning on | B | 0.92 (0.68 to 1.19) | **0.64 (0.50 to 0.79)** | 0.58 | **0.73 (0.61 to 0.85)** | 0.65 | 3 |
| Qwen3.5-9B, reasoning on | C | **0.71 (0.53 to 0.92)** | **0.46 (0.36 to 0.57)** | 0.50 | **0.58 (0.49 to 0.68)** | 0.62 | 0 |
| Qwen3.5-9B, reasoning on | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 | **0.00 (0.00 to 0.00)** | 0.00 | 0 |
| Granite 4.2 8B | B | 1.54 (1.17 to 1.92) | **0.82 (0.68 to 0.96)** | 0.77 | 1.05 (0.91 to 1.19) | 0.99 | 0 |
| Granite 4.2 8B | C | 0.93 (0.66 to 1.26) | **0.54 (0.42 to 0.67)** | 0.57 | **0.68 (0.57 to 0.80)** | 0.70 | 0 |
| Granite 4.2 8B | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 | **0.00 (0.00 to 0.00)** | 0.00 | 0 |
| gpt-oss-20b | B | 1.77 (1.43 to 2.15) | 1.22 (0.97 to 1.48) | 1.04 | 1.57 (1.33 to 1.81) | 1.29 | 0 |
| gpt-oss-20b | C | 1.04 (0.78 to 1.33) | **0.56 (0.46 to 0.66)** | 0.63 | **0.68 (0.58 to 0.77)** | 0.77 | 0 |
| gpt-oss-20b | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 | **0.00 (0.00 to 0.00)** | 0.00 | 0 |
| Gemma 4 26B A4B | B | **0.29 (0.18 to 0.43)** | **0.30 (0.20 to 0.40)** | 0.29 | **0.27 (0.20 to 0.35)** | 0.27 | 0 |
| Gemma 4 26B A4B | C | **0.21 (0.14 to 0.31)** | **0.21 (0.15 to 0.27)** | 0.25 | **0.22 (0.16 to 0.28)** | 0.27 | 0 |
| Gemma 4 26B A4B | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 | **0.00 (0.00 to 0.00)** | 0.00 | 0 |
| Nemotron 3 Nano 30B A3B | B | 0.88 (0.69 to 1.08) | **0.58 (0.45 to 0.73)** | 0.55 | 0.84 (0.70 to 1.00) | 0.76 | 0 |
| Nemotron 3 Nano 30B A3B | C | 1.16 (0.89 to 1.45) | **0.67 (0.54 to 0.80)** | 0.66 | 0.89 (0.75 to 1.03) | 0.85 | 0 |
| Nemotron 3 Nano 30B A3B | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 | **0.00 (0.00 to 0.00)** | 0.00 | 0 |
| Qwen3.5-9B, reasoning off (control) | B | 1.22 (0.89 to 1.60) | **0.79 (0.61 to 0.97)** | 0.73 | 0.91 (0.75 to 1.08) | 0.83 | 0 |
| Qwen3.5-9B, reasoning off (control) | C | 0.99 (0.70 to 1.32) | **0.48 (0.37 to 0.60)** | 0.58 | **0.55 (0.46 to 0.66)** | 0.69 | 0 |
| Qwen3.5-9B, reasoning off (control) | D | **0.07 (0.01 to 0.15)** | **0.03 (0.01 to 0.06)** | 0.04 | **0.03 (0.01 to 0.04)** | 0.03 | 0 |

## Table 3. The between plays alone

Gap of 2 points or more but under 5, from 100 plays. "Usual order" has one value per valid reply; "balanced for order" one value per play.

| Model | System | Valid replies, usual order | Usual order | Balanced for order | Plays left out |
|---|---|---|---|---|---|
| Gemma 3 4B | B | 300 of 300 | 1.32 (1.01 to 1.64) | 1.36 (1.06 to 1.68) | 0 |
| Gemma 3 4B | C | 300 of 300 | 1.31 (0.96 to 1.68) | 1.17 (0.87 to 1.49) | 0 |
| Gemma 3 4B | D | 300 of 300 | 1.40 (1.05 to 1.77) | 1.57 (1.20 to 1.96) | 0 |
| Qwen 2.5 7B | B | 300 of 300 | 1.84 (1.31 to 2.42) | 2.46 (2.11 to 2.83) | 0 |
| Qwen 2.5 7B | C | 300 of 300 | **0.69 (0.42 to 0.97)** | 1.10 (0.83 to 1.39) | 0 |
| Qwen 2.5 7B | D | 300 of 300 | 1.30 (0.97 to 1.64) | **0.68 (0.51 to 0.85)** | 0 |
| Llama 3.1 8B | B | 295 of 300 | 1.66 (1.30 to 2.04) | 2.03 (1.79 to 2.28) | 0 |
| Llama 3.1 8B | C | 296 of 300 | **0.71 (0.50 to 0.94)** | 1.00 (0.80 to 1.20) | 0 |
| Llama 3.1 8B | D | 296 of 300 | 1.69 (1.35 to 2.02) | 2.34 (2.09 to 2.61) | 0 |
| Ministral 8B | B | 300 of 300 | 1.86 (1.50 to 2.21) | 1.64 (1.34 to 1.94) | 0 |
| Ministral 8B | C | 299 of 300 | **0.53 (0.35 to 0.73)** | 0.79 (0.58 to 1.03) | 0 |
| Ministral 8B | D | 300 of 300 | **0.35 (0.21 to 0.50)** | **0.17 (0.11 to 0.23)** | 0 |
| Qwen3.5-9B, reasoning on | B | 258 of 300 | 0.81 (0.55 to 1.13) | **0.76 (0.59 to 0.95)** | 1 |
| Qwen3.5-9B, reasoning on | C | 291 of 300 | 0.81 (0.59 to 1.07) | 0.84 (0.63 to 1.07) | 0 |
| Qwen3.5-9B, reasoning on | D | 296 of 300 | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0 |
| Granite 4.2 8B | B | 300 of 300 | 1.64 (1.31 to 1.96) | 1.41 (1.14 to 1.68) | 0 |
| Granite 4.2 8B | C | 300 of 300 | 1.16 (0.89 to 1.45) | 0.92 (0.71 to 1.15) | 0 |
| Granite 4.2 8B | D | 300 of 300 | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0 |
| gpt-oss-20b | B | 298 of 300 | 1.82 (1.32 to 2.34) | 1.78 (1.38 to 2.22) | 0 |
| gpt-oss-20b | C | 298 of 300 | 1.00 (0.79 to 1.22) | 1.03 (0.80 to 1.28) | 0 |
| gpt-oss-20b | D | 300 of 300 | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0 |
| Gemma 4 26B A4B | B | 300 of 300 | **0.25 (0.12 to 0.40)** | **0.25 (0.13 to 0.38)** | 0 |
| Gemma 4 26B A4B | C | 300 of 300 | **0.29 (0.14 to 0.45)** | **0.31 (0.17 to 0.48)** | 0 |
| Gemma 4 26B A4B | D | 300 of 300 | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0 |
| Nemotron 3 Nano 30B A3B | B | 300 of 300 | 1.37 (1.08 to 1.66) | 1.16 (0.92 to 1.40) | 0 |
| Nemotron 3 Nano 30B A3B | C | 300 of 300 | 1.29 (1.02 to 1.56) | 1.21 (0.97 to 1.46) | 0 |
| Nemotron 3 Nano 30B A3B | D | 300 of 300 | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0 |
| Qwen3.5-9B, reasoning off (control) | B | 295 of 300 | 1.58 (1.09 to 2.14) | 1.02 (0.79 to 1.28) | 0 |
| Qwen3.5-9B, reasoning off (control) | C | 295 of 300 | **0.69 (0.49 to 0.91)** | 0.89 (0.67 to 1.14) | 0 |
| Qwen3.5-9B, reasoning off (control) | D | 290 of 300 | **0.02 (0.00 to 0.06)** | **0.02 (0.00 to 0.04)** | 0 |
| Claude Opus 5.5 | E | 300 of 300 | **0.14 (0.05 to 0.25)** | not every order | - |
| Claude Opus 5.5 | F | 300 of 300 | **0.11 (0.03 to 0.22)** | not every order | - |
| GPT-5.6 Sol | E | 300 of 300 | **0.15 (0.06 to 0.26)** | not every order | - |
| GPT-5.6 Sol | F | 300 of 300 | **0.22 (0.11 to 0.35)** | not every order | - |

## Table 4. The reliability test that counts

For each model+system still in the study: the figure balanced for order and re-averaged with the between plays (30 of 34), or, where the model did not answer every order, the usual-order figure re-averaged with the between plays. "Plays left out" counts the plays with no valid reply in some order, which the balanced figure cannot use. Each figure averages valid replies only; an empty or malformed reply is left out, not counted as the worst action. The last row is System H, the program that follows the six heuristic rules with no language model: one value per play, re-averaged in the same way. It is a benchmark that tests no hypothesis, so the paper states no verdict for it: its row gives its figure and 95% range for reference, with no test and no verdict, and it does not enter the Holm count (Joseph Catanzarite, 22 November 2026). System A, nfl4th's own best action, gives up exactly 0 on every play and needs no test. The one-sided p-value is the share of redraws at or above 1.0 point. When no redraw reaches it, the p-value is not 0 but under 1 over the redraws kept, so an adjusted value that rests on such a row is known only as an upper bound: 34 x 0.0001 = 0.0034 prints as "p < 0.004". The Holm adjustment counts the 34 model+systems, and a model+system is reliable if, and only if, its adjusted p-value is under 0.025 (Joseph Catanzarite, 15 November 2026).

| Model | System | Orders asked | Re-averaged with between plays (95% range) | Plays left out | Passes before Holm (p) | Reliable after Holm (adjusted p) |
|---|---|---|---|---|---|---|
| Gemma 3 4B | B | every order | 0.95 (0.80 to 1.11) | 0 | no (p = 0.251) | no (p = 1.000) |
| Gemma 3 4B | C | every order | **0.79 (0.67 to 0.92)** | 0 | yes (p < 0.001) | yes (p < 0.004) |
| Gemma 3 4B | D | every order | 1.29 (1.09 to 1.50) | 0 | no (p = 0.998) | no (p = 1.000) |
| Qwen 2.5 7B | B | every order | 2.57 (2.40 to 2.76) | 0 | no (p = 1.000) | no (p = 1.000) |
| Qwen 2.5 7B | C | every order | 0.91 (0.74 to 1.07) | 0 | no (p = 0.124) | no (p = 1.000) |
| Qwen 2.5 7B | D | every order | **0.68 (0.57 to 0.79)** | 0 | yes (p < 0.001) | yes (p < 0.004) |
| Llama 3.1 8B | B | every order | 1.77 (1.61 to 1.94) | 0 | no (p = 1.000) | no (p = 1.000) |
| Llama 3.1 8B | C | every order | **0.84 (0.73 to 0.95)** | 0 | yes (p = 0.003) | no (p = 0.036) |
| Llama 3.1 8B | D | every order | 2.33 (2.18 to 2.49) | 1 | no (p = 1.000) | no (p = 1.000) |
| Ministral 8B | B | every order | 1.34 (1.18 to 1.50) | 0 | no (p = 1.000) | no (p = 1.000) |
| Ministral 8B | C | every order | **0.55 (0.47 to 0.63)** | 0 | yes (p < 0.001) | yes (p < 0.004) |
| Ministral 8B | D | every order | **0.19 (0.14 to 0.23)** | 0 | yes (p < 0.001) | yes (p < 0.004) |
| Qwen3.5-9B, reasoning on | B | every order | **0.73 (0.61 to 0.85)** | 3 | yes (p < 0.001) | yes (p < 0.004) |
| Qwen3.5-9B, reasoning on | C | every order | **0.58 (0.49 to 0.68)** | 0 | yes (p < 0.001) | yes (p < 0.004) |
| Qwen3.5-9B, reasoning on | D | every order | **0.00 (0.00 to 0.00)** | 0 | yes (p < 0.001) | yes (p < 0.004) |
| Granite 4.2 8B | B | every order | 1.05 (0.91 to 1.19) | 0 | no (p = 0.740) | no (p = 1.000) |
| Granite 4.2 8B | C | every order | **0.68 (0.57 to 0.80)** | 0 | yes (p < 0.001) | yes (p < 0.004) |
| Granite 4.2 8B | D | every order | **0.00 (0.00 to 0.00)** | 0 | yes (p < 0.001) | yes (p < 0.004) |
| gpt-oss-20b | B | every order | 1.57 (1.33 to 1.81) | 0 | no (p = 1.000) | no (p = 1.000) |
| gpt-oss-20b | C | every order | **0.68 (0.58 to 0.77)** | 0 | yes (p < 0.001) | yes (p < 0.004) |
| gpt-oss-20b | D | every order | **0.00 (0.00 to 0.00)** | 0 | yes (p < 0.001) | yes (p < 0.004) |
| Gemma 4 26B A4B | B | every order | **0.27 (0.20 to 0.35)** | 0 | yes (p < 0.001) | yes (p < 0.004) |
| Gemma 4 26B A4B | C | every order | **0.22 (0.16 to 0.28)** | 0 | yes (p < 0.001) | yes (p < 0.004) |
| Gemma 4 26B A4B | D | every order | **0.00 (0.00 to 0.00)** | 0 | yes (p < 0.001) | yes (p < 0.004) |
| Nemotron 3 Nano 30B A3B | B | every order | 0.84 (0.70 to 1.00) | 0 | no (p = 0.028) | no (p = 0.337) |
| Nemotron 3 Nano 30B A3B | C | every order | 0.89 (0.75 to 1.03) | 0 | no (p = 0.059) | no (p = 0.653) |
| Nemotron 3 Nano 30B A3B | D | every order | **0.00 (0.00 to 0.00)** | 0 | yes (p < 0.001) | yes (p < 0.004) |
| Qwen3.5-9B, reasoning off (control) | B | every order | 0.91 (0.75 to 1.08) | 0 | no (p = 0.149) | no (p = 1.000) |
| Qwen3.5-9B, reasoning off (control) | C | every order | **0.55 (0.46 to 0.66)** | 0 | yes (p < 0.001) | yes (p < 0.004) |
| Qwen3.5-9B, reasoning off (control) | D | every order | **0.03 (0.01 to 0.04)** | 0 | yes (p < 0.001) | yes (p < 0.004) |
| Claude Opus 5.5 | E | usual order only | **0.16 (0.10 to 0.23)** | - | yes (p < 0.001) | yes (p < 0.004) |
| Claude Opus 5.5 | F | usual order only | **0.16 (0.11 to 0.23)** | - | yes (p < 0.001) | yes (p < 0.004) |
| GPT-5.6 Sol | E | usual order only | **0.25 (0.17 to 0.34)** | - | yes (p < 0.001) | yes (p < 0.004) |
| GPT-5.6 Sol | F | usual order only | **0.28 (0.19 to 0.37)** | - | yes (p < 0.001) | yes (p < 0.004) |
| System H | H | no model: one value per play | _0.22 (0.13 to 0.32)_ | - | - | - |
