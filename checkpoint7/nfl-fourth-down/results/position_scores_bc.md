# Position test: systems B and C with the actions in reverse order

Written by `position/score_position.py`; the method and the reading rule are in that script's opening comment. Given up is in percentage points per valid reply. In system C the two success probabilities are reversed with the actions.

## System B

| Model | Order | Valid replies | Misses | Misses that try for a first down | Misses that pick the first-listed action | Given up |
|---|---|---|---|---|---|---|
| Llama 3.2 1B | usual | 430 of 600 | 230 | 114 of 230 (50%) | 114 of 230 (50%) | 2.59 |
| Llama 3.2 1B | reversed | 491 of 600 | 223 | 46 of 223 (21%) | 177 of 223 (79%) | 2.01 |
| Llama 3.2 3B | usual | 600 of 600 | 337 | 284 of 337 (84%) | 284 of 337 (84%) | 2.58 |
| Llama 3.2 3B | reversed | 600 of 600 | 278 | 214 of 278 (77%) | 48 of 278 (17%) | 1.91 |
| Gemma 3 4B | usual | 600 of 600 | 258 | 231 of 258 (90%) | 231 of 258 (90%) | 1.57 |
| Gemma 3 4B | reversed | 599 of 600 | 284 | 204 of 284 (72%) | 79 of 284 (28%) | 1.88 |
| Command R7B | usual | 600 of 600 | 337 | 331 of 337 (98%) | 331 of 337 (98%) | 2.53 |
| Command R7B | reversed | 600 of 600 | 340 | 340 of 340 (100%) | 0 of 340 (0%) | 2.52 |
| Llama 3.1 8B | usual | 592 of 600 | 272 | 248 of 272 (91%) | 248 of 272 (91%) | 1.84 |
| Llama 3.1 8B | reversed | 592 of 600 | 220 | 11 of 220 (5%) | 187 of 220 (85%) | 1.59 |
| Ministral 8B | usual | 600 of 600 | 334 | 309 of 334 (93%) | 309 of 334 (93%) | 2.54 |
| Ministral 8B | reversed | 600 of 600 | 207 | 161 of 207 (78%) | 45 of 207 (22%) | 1.16 |
| All six, the three retired ones included | usual | 3,422 of 3,600 | 1,768 | 1,517 of 1,768 (86%) | 1,517 of 1,768 (86%) | 2.26 |
| All six, the three retired ones included | reversed | 3,482 of 3,600 | 1,552 | 976 of 1,552 (63%) | 536 of 1,552 (35%) | 1.84 |
| Still in the study (3) | usual | 1,792 of 1,800 | 864 | 788 of 864 (91%) | 788 of 864 (91%) | 1.98 |
| Still in the study (3) | reversed | 1,791 of 1,800 | 711 | 376 of 711 (53%) | 311 of 711 (44%) | 1.54 |

## System C

| Model | Order | Valid replies | Misses | Misses that try for a first down | Misses that pick the first-listed action | Given up |
|---|---|---|---|---|---|---|
| Llama 3.2 1B | usual | 488 of 600 | 253 | 198 of 253 (78%) | 198 of 253 (78%) | 2.36 |
| Llama 3.2 1B | reversed | 494 of 600 | 226 | 49 of 226 (22%) | 177 of 226 (78%) | 1.90 |
| Llama 3.2 3B | usual | 598 of 600 | 287 | 167 of 287 (58%) | 167 of 287 (58%) | 2.46 |
| Llama 3.2 3B | reversed | 600 of 600 | 261 | 137 of 261 (52%) | 113 of 261 (43%) | 1.74 |
| Gemma 3 4B | usual | 600 of 600 | 241 | 117 of 241 (49%) | 117 of 241 (49%) | 1.51 |
| Gemma 3 4B | reversed | 599 of 600 | 230 | 72 of 230 (31%) | 151 of 230 (66%) | 1.27 |
| Command R7B | usual | 600 of 600 | 282 | 278 of 282 (99%) | 278 of 282 (99%) | 1.87 |
| Command R7B | reversed | 600 of 600 | 341 | 340 of 341 (100%) | 1 of 341 (0%) | 2.52 |
| Llama 3.1 8B | usual | 592 of 600 | 154 | 122 of 154 (79%) | 122 of 154 (79%) | 0.85 |
| Llama 3.1 8B | reversed | 585 of 600 | 228 | 1 of 228 (0%) | 217 of 228 (95%) | 1.63 |
| Ministral 8B | usual | 600 of 600 | 141 | 94 of 141 (67%) | 94 of 141 (67%) | 0.58 |
| Ministral 8B | reversed | 600 of 600 | 192 | 0 of 192 (0%) | 184 of 192 (96%) | 1.13 |
| All six, the three retired ones included | usual | 3,478 of 3,600 | 1,358 | 976 of 1,358 (72%) | 976 of 1,358 (72%) | 1.58 |
| All six, the three retired ones included | reversed | 3,478 of 3,600 | 1,478 | 599 of 1,478 (41%) | 843 of 1,478 (57%) | 1.69 |
| Still in the study (3) | usual | 1,792 of 1,800 | 536 | 333 of 536 (62%) | 333 of 536 (62%) | 0.98 |
| Still in the study (3) | reversed | 1,784 of 1,800 | 650 | 73 of 650 (11%) | 552 of 650 (85%) | 1.34 |

## Reversed minus usual

Each cell is a change in win probability given up, in percentage points: the mean over plays of the play's mean in reversed order minus its mean in the usual order, with a 95% range redrawing games, and the two-sided p-value from the same redraws. A negative value means the model gives up less with trying for a first down listed last. For a single model still in the study, the Holm adjustment allows for the 6 tests of those models; a retired model's tests stay outside the count. The pooled rows of all six are the tests fixed in advance.

| Model | System B | System C |
|---|---|---|
| Llama 3.2 1B | -0.65 (-1.15 to -0.19) over 200 plays, p = 0.008, outside the Holm count (retired) | -0.45 (-1.16 to 0.30) over 200 plays, p = 0.216, outside the Holm count (retired) |
| Llama 3.2 3B | -0.67 (-1.05 to -0.30) over 200 plays, p < 0.001, outside the Holm count (retired) | -0.73 (-1.23 to -0.25) over 200 plays, p = 0.002, outside the Holm count (retired) |
| Gemma 3 4B | 0.31 (0.02 to 0.62) over 200 plays, p = 0.037, Holm-adjusted p = 0.112 | -0.24 (-0.62 to 0.13) over 200 plays, p = 0.196, Holm-adjusted p = 0.392 |
| Command R7B | -0.02 (-0.15 to 0.09) over 200 plays, p = 0.843, outside the Holm count (retired) | 0.64 (0.35 to 0.98) over 200 plays, p < 0.001, outside the Holm count (retired) |
| Llama 3.1 8B | -0.24 (-0.88 to 0.40) over 200 plays, p = 0.467, Holm-adjusted p = 0.467 | 0.79 (0.31 to 1.28) over 200 plays, p < 0.001, Holm-adjusted p = 0.003 |
| Ministral 8B | -1.38 (-1.92 to -0.87) over 200 plays, p < 0.001, Holm-adjusted p < 0.001 | 0.54 (0.13 to 0.93) over 200 plays, p = 0.009, Holm-adjusted p = 0.038 |
| All six, the three retired ones included | -0.43 (-0.72 to -0.17) over 200 plays, p = 0.001 | 0.10 (-0.19 to 0.38) over 200 plays, p = 0.517 |
| Still in the study (3) | -0.44 (-0.80 to -0.09) over 200 plays, p = 0.012 | 0.36 (0.05 to 0.68) over 200 plays, p = 0.020 |

The two tables below were added after the results were seen, to read each model's pattern. The reading rule fixed in advance is the one for the table above.

## Each model in each order

Each cell is the win probability given up per valid reply, with its 95% range redrawing games. A bold cell passes the reliability test before the Holm adjustment: its whole range lies under the critical value of 1.0.

| Model | B, usual | B, reversed | C, usual | C, reversed |
|---|---|---|---|---|
| Llama 3.2 1B | 2.59 (2.13 to 3.14) | 2.01 (1.52 to 2.65) | 2.36 (1.93 to 2.81) | 1.90 (1.50 to 2.33) |
| Llama 3.2 3B | 2.58 (2.05 to 3.13) | 1.91 (1.53 to 2.31) | 2.46 (1.92 to 3.05) | 1.74 (1.45 to 2.02) |
| Gemma 3 4B | 1.57 (1.18 to 1.97) | 1.88 (1.42 to 2.36) | 1.51 (1.14 to 1.91) | 1.27 (0.89 to 1.68) |
| Command R7B | 2.53 (1.94 to 3.14) | 2.52 (1.95 to 3.10) | 1.87 (1.39 to 2.39) | 2.52 (1.94 to 3.10) |
| Llama 3.1 8B | 1.84 (1.41 to 2.29) | 1.59 (1.18 to 2.03) | 0.85 (0.56 to 1.19) | 1.63 (1.15 to 2.20) |
| Ministral 8B | 2.54 (1.94 to 3.16) | 1.16 (0.81 to 1.55) | **0.58 (0.32 to 0.92)** | 1.13 (0.78 to 1.49) |

## C minus B in each order

Each cell is a change in win probability given up, in percentage points: the mean over plays of the play's mean in C minus its mean in B, both in the same order, with a 95% range redrawing games. A negative value means the success probabilities lower the win probability given up.

| Model | Usual order | Reversed order |
|---|---|---|
| Llama 3.2 1B | -0.19 (-0.58 to 0.16) over 200 plays | 0.01 (-0.01 to 0.04) over 200 plays |
| Llama 3.2 3B | -0.12 (-0.42 to 0.19) over 200 plays | -0.18 (-0.54 to 0.17) over 200 plays |
| Gemma 3 4B | -0.06 (-0.53 to 0.40) over 200 plays | -0.61 (-1.23 to -0.01) over 200 plays |
| Command R7B | -0.66 (-1.00 to -0.36) over 200 plays | 0.00 (-0.04 to 0.04) over 200 plays |
| Llama 3.1 8B | -0.99 (-1.43 to -0.55) over 200 plays | 0.03 (-0.25 to 0.35) over 200 plays |
| Ministral 8B | -1.96 (-2.60 to -1.34) over 200 plays | -0.04 (-0.56 to 0.49) over 200 plays |
| All six, the three retired ones included | -0.68 (-0.96 to -0.41) over 200 plays | -0.15 (-0.37 to 0.07) over 200 plays |
| Still in the study (3) | -1.00 (-1.46 to -0.56) over 200 plays | -0.20 (-0.54 to 0.14) over 200 plays |

## By nfl4th's best action

The six models' replies, split by whether trying for a first down is nfl4th's best action on the play (study log entry 21). Try is the share of valid replies that try for a first down; gives up is the win probability given up per valid reply. This split was made after the results were seen.

| System | Plays | Usual order | Reversed order |
|---|---|---|---|
| B | 85 where trying is best | try 88%, gives up 0.52 | try 65%, gives up 1.30 |
| B | 115 where another action is best | try 77%, gives up 3.56 | try 49%, gives up 2.24 |
| C | 85 where trying is best | try 79%, gives up 0.81 | try 43%, gives up 2.14 |
| C | 115 where another action is best | try 49%, gives up 2.16 | try 30%, gives up 1.36 |
