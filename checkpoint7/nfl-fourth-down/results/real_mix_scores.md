# Each model's score re-averaged to the real mix of 2026 plays

Written by `real_mix/score_real_mix.py`; the method is in its opening comment. Each cell is the win probability given up, in percentage points; lower is better. A bold cell is reliable: its whole 95% range lies under 1.0 point. Ranges redraw whole games of both sets together, 10,000 times; 0 redraws were dropped because they left a group empty.

Real 2026 plays in games not nearly decided: 1,542. By kind: close 851, between 538, clear 153. By kind and number of actions: close with 2 actions 217, close with 3 actions 634, between with 2 actions 144, between with 3 actions 394, clear with 2 actions 49, clear with 3 actions 104. The 200 test plays hold 52, 48, 46, 54 plays in the four close and clear groups, in that order, and the between set 50 and 50. So among close plays, two-action plays make up 52% of the test set but 25% of real plays: 2.0 times their real share.

"Close and clear, re-averaged" weights the four close and clear groups by their real counts (217, 634, 49, 104); "by kind alone" weights close and clear 851 to 153. Every model has this figure, so it is the one to compare models by. "With between plays" adds the two between groups and needs the between plays, which only four models answered; Llama 3.2 3B and Command R7B were left out of them (Joseph Catanzarite, 13 November 2026), and so were the models with no figure in that column.

The Holm adjustment is not applied yet: it waits for the choice of which results it counts together (study log, open item 11).

## Table 1. Every model and system, usual order of the actions

One value per valid reply.

| Model | System | Plain, 200 plays | Close and clear, re-averaged | By kind alone | With between plays, re-averaged | By kind alone |
|---|---|---|---|---|---|---|
| Llama 3.2 3B | B | 2.58 (2.05 to 3.13) | 1.17 (0.98 to 1.35) | 1.09 | - | - |
| Llama 3.2 3B | C | 2.46 (1.92 to 3.05) | 1.27 (1.02 to 1.54) | 1.12 | - | - |
| Llama 3.2 3B | D | 2.15 (1.70 to 2.63) | 1.04 (0.87 to 1.20) | 0.93 | - | - |
| Gemma 3 4B | B | 1.57 (1.18 to 1.97) | **0.74 (0.60 to 0.90)** | 0.77 | 0.95 (0.79 to 1.10) | 0.97 |
| Gemma 3 4B | C | 1.51 (1.14 to 1.91) | **0.75 (0.59 to 0.92)** | 0.79 | 0.96 (0.80 to 1.14) | 0.97 |
| Gemma 3 4B | D | 1.09 (0.80 to 1.40) | **0.65 (0.51 to 0.79)** | 0.62 | 0.95 (0.78 to 1.13) | 0.89 |
| Qwen 2.5 7B | B | 2.60 (1.91 to 3.39) | 1.27 (1.03 to 1.52) | 1.11 | - | - |
| Qwen 2.5 7B | C | 1.00 (0.65 to 1.40) | **0.63 (0.42 to 0.85)** | 0.64 | - | - |
| Qwen 2.5 7B | D | 1.64 (1.23 to 2.08) | 0.90 (0.74 to 1.06) | 0.74 | - | - |
| Command R7B | B | 2.53 (1.94 to 3.14) | 1.13 (0.95 to 1.32) | 1.05 | - | - |
| Command R7B | C | 1.87 (1.39 to 2.39) | 0.96 (0.78 to 1.14) | 0.85 | - | - |
| Command R7B | D | 2.53 (1.95 to 3.13) | 1.13 (0.95 to 1.31) | 1.06 | - | - |
| Llama 3.1 8B | B | 1.84 (1.41 to 2.29) | 1.01 (0.82 to 1.19) | 0.92 | 1.32 (1.11 to 1.53) | 1.18 |
| Llama 3.1 8B | C | 0.85 (0.56 to 1.19) | **0.46 (0.34 to 0.60)** | 0.47 | **0.59 (0.47 to 0.72)** | 0.55 |
| Llama 3.1 8B | D | 2.09 (1.61 to 2.61) | 0.99 (0.82 to 1.16) | 0.91 | 1.30 (1.13 to 1.47) | 1.18 |
| Ministral 8B | B | 2.54 (1.94 to 3.16) | 1.13 (0.95 to 1.31) | 1.07 | 1.47 (1.28 to 1.65) | 1.34 |
| Ministral 8B | C | **0.58 (0.32 to 0.92)** | **0.40 (0.28 to 0.54)** | 0.42 | **0.45 (0.35 to 0.56)** | 0.46 |
| Ministral 8B | D | **0.23 (0.14 to 0.35)** | **0.27 (0.18 to 0.37)** | 0.23 | **0.34 (0.25 to 0.43)** | 0.27 |
| Qwen3.5-9B, reasoning on | B | 0.99 (0.72 to 1.29) | **0.53 (0.41 to 0.66)** | 0.52 | - | - |
| Qwen3.5-9B, reasoning on | C | 0.73 (0.50 to 1.00) | **0.47 (0.34 to 0.62)** | 0.49 | - | - |
| Qwen3.5-9B, reasoning on | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 | - | - |
| Granite 4.2 8B | B | 2.08 (1.59 to 2.61) | 1.01 (0.83 to 1.20) | 0.94 | - | - |
| Granite 4.2 8B | C | 1.01 (0.70 to 1.38) | **0.63 (0.49 to 0.80)** | 0.61 | - | - |
| Granite 4.2 8B | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 | - | - |
| gpt-oss-20b | B | 1.91 (1.46 to 2.41) | 1.28 (0.93 to 1.66) | 1.07 | - | - |
| gpt-oss-20b | C | 0.99 (0.73 to 1.27) | **0.56 (0.45 to 0.68)** | 0.62 | - | - |
| gpt-oss-20b | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 | - | - |
| Gemma 4 26B A4B | B | **0.33 (0.18 to 0.58)** | **0.33 (0.21 to 0.46)** | 0.30 | **0.30 (0.21 to 0.39)** | 0.28 |
| Gemma 4 26B A4B | C | **0.23 (0.12 to 0.39)** | **0.22 (0.15 to 0.31)** | 0.26 | **0.23 (0.16 to 0.30)** | 0.27 |
| Gemma 4 26B A4B | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 | **0.00 (0.00 to 0.00)** | 0.00 |
| Nemotron 3 Nano 30B A3B | B | 0.99 (0.74 to 1.26) | **0.65 (0.50 to 0.81)** | 0.59 | - | - |
| Nemotron 3 Nano 30B A3B | C | 1.36 (1.05 to 1.71) | **0.78 (0.63 to 0.93)** | 0.71 | - | - |
| Nemotron 3 Nano 30B A3B | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 | - | - |
| Qwen3.5-9B, reasoning off (control) | B | 1.67 (1.13 to 2.29) | 1.28 (0.88 to 1.70) | 1.04 | - | - |
| Qwen3.5-9B, reasoning off (control) | C | 0.74 (0.50 to 1.04) | **0.40 (0.29 to 0.51)** | 0.48 | - | - |
| Qwen3.5-9B, reasoning off (control) | D | **0.07 (0.01 to 0.15)** | **0.03 (0.01 to 0.06)** | 0.04 | - | - |
| Claude Opus 5.5 | E | **0.16 (0.09 to 0.24)** | **0.18 (0.10 to 0.27)** | 0.21 | - | - |
| Claude Opus 5.5 | F | **0.21 (0.12 to 0.31)** | **0.20 (0.12 to 0.29)** | 0.25 | - | - |
| GPT-5.6 Sol | E | **0.28 (0.17 to 0.41)** | **0.30 (0.20 to 0.41)** | 0.29 | - | - |
| GPT-5.6 Sol | F | **0.27 (0.17 to 0.39)** | **0.32 (0.21 to 0.44)** | 0.32 | - | - |

## Table 2. Balanced for the order of the actions, systems B and C

One value per play: the mean of its per-order means. Only these three models answered every order on both sets.

| Model | System | Plain, 200 plays | Close and clear, re-averaged | By kind alone | With between plays, re-averaged | By kind alone | Plays left out |
|---|---|---|---|---|---|---|---|
| Gemma 3 4B | B | 1.68 (1.28 to 2.09) | **0.76 (0.62 to 0.91)** | 0.82 | 0.95 (0.80 to 1.11) | 1.01 | 0 |
| Gemma 3 4B | C | 1.34 (1.00 to 1.70) | **0.67 (0.53 to 0.81)** | 0.75 | **0.79 (0.67 to 0.92)** | 0.90 | 0 |
| Llama 3.1 8B | B | 2.06 (1.72 to 2.46) | 1.48 (1.28 to 1.68) | 1.27 | 1.77 (1.61 to 1.94) | 1.53 | 0 |
| Llama 3.1 8B | C | 1.34 (1.06 to 1.65) | **0.78 (0.65 to 0.92)** | 0.77 | **0.84 (0.73 to 0.95)** | 0.85 | 0 |
| Ministral 8B | B | 2.15 (1.66 to 2.65) | 1.05 (0.89 to 1.19) | 0.97 | 1.34 (1.18 to 1.50) | 1.20 | 0 |
| Ministral 8B | C | 0.88 (0.62 to 1.19) | **0.49 (0.40 to 0.59)** | 0.55 | **0.55 (0.47 to 0.63)** | 0.64 | 0 |

## Table 3. The between plays alone

Gap of 2 points or more but under 5, from 100 plays. "Usual order" has one value per valid reply; "balanced for order" one value per play.

| Model | System | Valid replies, usual order | Usual order | Balanced for order | Plays left out |
|---|---|---|---|---|---|
| Gemma 3 4B | B | 300 of 300 | 1.32 (1.01 to 1.64) | 1.36 (1.06 to 1.68) | 0 |
| Gemma 3 4B | C | 300 of 300 | 1.31 (0.96 to 1.68) | 1.17 (0.87 to 1.49) | 0 |
| Gemma 3 4B | D | 300 of 300 | 1.40 (1.05 to 1.77) | 1.57 (1.20 to 1.96) | 0 |
| Llama 3.1 8B | B | 295 of 300 | 1.66 (1.30 to 2.04) | 2.03 (1.79 to 2.28) | 0 |
| Llama 3.1 8B | C | 296 of 300 | **0.71 (0.50 to 0.94)** | 1.00 (0.80 to 1.20) | 0 |
| Llama 3.1 8B | D | 296 of 300 | 1.69 (1.35 to 2.02) | 2.34 (2.09 to 2.61) | 0 |
| Ministral 8B | B | 300 of 300 | 1.86 (1.50 to 2.21) | 1.64 (1.34 to 1.94) | 0 |
| Ministral 8B | C | 299 of 300 | **0.53 (0.35 to 0.73)** | 0.79 (0.58 to 1.03) | 0 |
| Ministral 8B | D | 300 of 300 | **0.35 (0.21 to 0.50)** | **0.17 (0.11 to 0.23)** | 0 |
| Gemma 4 26B A4B | B | 300 of 300 | **0.25 (0.12 to 0.40)** | **0.25 (0.13 to 0.38)** | 0 |
| Gemma 4 26B A4B | C | 300 of 300 | **0.29 (0.14 to 0.45)** | **0.31 (0.17 to 0.48)** | 0 |
| Gemma 4 26B A4B | D | 300 of 300 | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0 |
