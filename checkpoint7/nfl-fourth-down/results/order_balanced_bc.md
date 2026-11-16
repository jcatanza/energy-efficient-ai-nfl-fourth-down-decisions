# Systems B and C balanced for the order of the actions

Written by `position/score_balanced.py`; the method is in its opening comment. Each cell is the win probability given up per play, in percentage points: the mean over plays of each play's mean over its orders, with a 95% range redrawing whole games. A bold cell passes the reliability test before the Holm adjustment: its whole range lies under 1.0.

| Model | System B | System C | C minus B | Plays |
|---|---|---|---|---|
| Llama 3.2 1B | 2.66 (2.23 to 3.21) | 2.58 (2.19 to 3.05) | -0.08 (-0.22 to 0.04), p = 0.203, outside the Holm count (retired) | 200 of 200 |
| Llama 3.2 3B | 2.35 (1.89 to 2.83) | 2.02 (1.65 to 2.42) | -0.33 (-0.61 to -0.05), p = 0.019, outside the Holm count (retired) | 200 of 200 |
| Gemma 3 4B | 1.68 (1.28 to 2.09) | 1.34 (1.00 to 1.70) | -0.34 (-0.84 to 0.14), p = 0.167, Holm-adjusted p = 0.167 | 200 of 200 |
| Command R7B | 2.52 (1.94 to 3.10) | 2.18 (1.68 to 2.71) | -0.34 (-0.50 to -0.19), p < 0.001, outside the Holm count (retired) | 200 of 200 |
| Llama 3.1 8B | 2.06 (1.72 to 2.46) | 1.34 (1.06 to 1.65) | -0.72 (-1.02 to -0.44), p < 0.001, Holm-adjusted p < 0.001 | 200 of 200 |
| Ministral 8B | 2.15 (1.66 to 2.65) | 0.88 (0.62 to 1.19) | -1.26 (-1.84 to -0.70), p < 0.001, Holm-adjusted p < 0.001 | 200 of 200 |
| Still in the study (3) | 1.97 (1.62 to 2.34) | 1.19 (0.92 to 1.48) | -0.78 (-1.18 to -0.38), p < 0.001 | 200 of 200 |
| All six, the three retired ones included | 2.23 (1.85 to 2.65) | 1.71 (1.45 to 1.99) | -0.52 (-0.77 to -0.28), p < 0.001 | 200 of 200 |

# Gemma 4 26B A4B in systems B and C with the actions reversed

Each given-up cell is the win probability given up per valid reply, with its 95% range redrawing games, and the one-sided p-value of the reliability test (the share of redraws at or above the critical value). Each difference is paired by play.

| System | Order | Valid replies | Given up | Passes before Holm |
|---|---|---|---|---|
| B | usual | 599 of 600 | 0.33 (0.18 to 0.58) | yes (p < 0.001) |
| B | reversed | 600 of 600 | 0.24 (0.15 to 0.34) | yes (p < 0.001) |
| C | usual | 600 of 600 | 0.23 (0.12 to 0.39) | yes (p < 0.001) |
| C | reversed | 600 of 600 | 0.22 (0.15 to 0.32) | yes (p < 0.001) |

| Difference | Change in win probability given up |
|---|---|
| System B, reversed minus usual | -0.10 (-0.27 to 0.03) over 200 plays, p = 0.177 |
| System C, reversed minus usual | 0.00 (-0.18 to 0.13) over 200 plays, p = 0.971 |
| C minus B, usual order | -0.10 (-0.21 to -0.02) over 200 plays, p = 0.011 |
| C minus B, reversed order | -0.01 (-0.11 to 0.08) over 200 plays, p = 0.845 |
