# Date check: the usual order of systems B and C run again

Written by `position/score_position.py`. The six models answered systems B and C again in the usual order on 11 November 2026 (`results/trial_200_usual_rerun_bc.jsonl`), the day of the reversed run, with the same prompts, settings and seeds as the earlier runs of 8 to 10 November. If the earlier usual-order results reproduce, the change seen with the actions reversed comes from the order, not from the date. Each cell is a change in win probability given up, in percentage points: the mean over plays of the play's mean in one run minus its mean in the other, with a 95% range redrawing games and a two-sided p-value from the same redraws.

## Today's usual order minus the earlier usual order

| Model | System B | System C |
|---|---|---|
| Llama 3.2 1B | -0.28 (-0.65 to -0.05), p = 0.003 | -0.02 (-0.06 to 0.02), p = 0.394 |
| Llama 3.2 3B | 0.04 (-0.01 to 0.11), p = 0.294 | -0.03 (-0.08 to 0.01), p = 0.227 |
| Gemma 3 4B | 0.03 (0.00 to 0.08), p = 0.100 | -0.02 (-0.05 to 0.01), p = 0.228 |
| Command R7B | -0.06 (-0.13 to 0.01), p = 0.084 | 0.00 (-0.07 to 0.07), p = 0.934 |
| Llama 3.1 8B | 0.09 (-0.03 to 0.21), p = 0.136 | 0.01 (-0.14 to 0.16), p = 0.911 |
| Ministral 8B | 0.00 (-0.04 to 0.04), p = 0.929 | -0.02 (-0.05 to 0.00), p = 0.129 |
| All six, the three retired ones included | -0.02 (-0.07 to 0.03), p = 0.464 | -0.01 (-0.04 to 0.02), p = 0.521 |
| Still in the study (3) | 0.04 (0.00 to 0.08), p = 0.059 | 0.00 (-0.06 to 0.05), p = 0.871 |

## Reversed minus today's usual order, both run on 11 November

| Model | System B | System C |
|---|---|---|
| Llama 3.2 1B | -0.37 (-0.95 to 0.31), p = 0.246 | -0.43 (-1.15 to 0.33), p = 0.233 |
| Llama 3.2 3B | -0.70 (-1.08 to -0.35), p < 0.001 | -0.70 (-1.19 to -0.24), p = 0.002 |
| Gemma 3 4B | 0.28 (-0.02 to 0.59), p = 0.067 | -0.22 (-0.59 to 0.14), p = 0.220 |
| Command R7B | 0.04 (-0.07 to 0.15), p = 0.448 | 0.64 (0.36 to 0.97), p < 0.001 |
| Llama 3.1 8B | -0.32 (-1.00 to 0.35), p = 0.347 | 0.78 (0.30 to 1.27), p = 0.001 |
| Ministral 8B | -1.38 (-1.93 to -0.87), p < 0.001 | 0.56 (0.15 to 0.94), p = 0.008 |
| All six, the three retired ones included | -0.41 (-0.71 to -0.14), p = 0.002 | 0.11 (-0.17 to 0.38), p = 0.461 |
| Still in the study (3) | -0.48 (-0.85 to -0.12), p = 0.008 | 0.36 (0.06 to 0.67), p = 0.017 |

## C minus B in each run

| Model | Earlier usual order | Today's usual order | Reversed order |
|---|---|---|---|
| Llama 3.2 1B | -0.19 (-0.58 to 0.16), p = 0.301 | 0.07 (-0.27 to 0.41), p = 0.656 | 0.01 (-0.01 to 0.04), p = 0.584 |
| Llama 3.2 3B | -0.12 (-0.42 to 0.19), p = 0.469 | -0.19 (-0.49 to 0.12), p = 0.247 | -0.18 (-0.54 to 0.17), p = 0.344 |
| Gemma 3 4B | -0.06 (-0.53 to 0.40), p = 0.819 | -0.11 (-0.58 to 0.34), p = 0.642 | -0.61 (-1.23 to -0.01), p = 0.047 |
| Command R7B | -0.66 (-1.00 to -0.36), p < 0.001 | -0.60 (-0.91 to -0.33), p < 0.001 | 0.00 (-0.04 to 0.04), p = 0.981 |
| Llama 3.1 8B | -0.99 (-1.43 to -0.55), p < 0.001 | -1.07 (-1.56 to -0.59), p < 0.001 | 0.03 (-0.25 to 0.35), p = 0.869 |
| Ministral 8B | -1.96 (-2.60 to -1.34), p < 0.001 | -1.98 (-2.63 to -1.35), p < 0.001 | -0.04 (-0.56 to 0.49), p = 0.879 |
| All six, the three retired ones included | -0.68 (-0.96 to -0.41), p < 0.001 | -0.67 (-0.97 to -0.39), p < 0.001 | -0.15 (-0.37 to 0.07), p = 0.187 |
| Still in the study (3) | -1.00 (-1.46 to -0.56), p < 0.001 | -1.05 (-1.52 to -0.58), p < 0.001 | -0.20 (-0.54 to 0.14), p = 0.248 |

## The same choice on the same play, system and seed

| Model | Valid replies in both runs | Same choice |
|---|---|---|
| Llama 3.2 1B | 909 | 900 of 909 (99%) |
| Llama 3.2 3B | 1,198 | 1,188 of 1,198 (99%) |
| Gemma 3 4B | 1,200 | 1,188 of 1,200 (99%) |
| Command R7B | 1,200 | 1,170 of 1,200 (98%) |
| Llama 3.1 8B | 1,172 | 1,076 of 1,172 (92%) |
| Ministral 8B | 1,200 | 1,188 of 1,200 (99%) |
