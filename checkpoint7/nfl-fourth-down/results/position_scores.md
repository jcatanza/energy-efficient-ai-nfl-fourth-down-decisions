# Position test: system D with the actions in reverse order

Written by `position/score_position.py`; the method and the reading rule are in that script's opening comment. Given up is in percentage points per valid reply.

| Model | Order | Valid replies | Misses | Misses that try for a first down | Misses that pick the first-listed action | Given up |
|---|---|---|---|---|---|---|
| Llama 3.2 1B | usual | 570 of 600 | 321 | 194 of 321 (60%) | 194 of 321 (60%) | 2.67 |
| Llama 3.2 1B | reversed | 526 of 600 | 241 | 57 of 241 (24%) | 184 of 241 (76%) | 1.98 |
| Llama 3.2 3B | usual | 600 of 600 | 310 | 304 of 310 (98%) | 304 of 310 (98%) | 2.15 |
| Llama 3.2 3B | reversed | 599 of 600 | 193 | 156 of 193 (81%) | 36 of 193 (19%) | 1.22 |
| Gemma 3 4B | usual | 600 of 600 | 221 | 215 of 221 (97%) | 215 of 221 (97%) | 1.09 |
| Gemma 3 4B | reversed | 600 of 600 | 234 | 155 of 234 (66%) | 72 of 234 (31%) | 1.41 |
| Command R7B | usual | 600 of 600 | 340 | 340 of 340 (100%) | 340 of 340 (100%) | 2.53 |
| Command R7B | reversed | 600 of 600 | 344 | 344 of 344 (100%) | 0 of 344 (0%) | 2.56 |
| Llama 3.1 8B | usual | 588 of 600 | 299 | 299 of 299 (100%) | 299 of 299 (100%) | 2.09 |
| Llama 3.1 8B | reversed | 581 of 600 | 225 | 2 of 225 (1%) | 206 of 225 (92%) | 1.48 |
| Ministral 8B | usual | 600 of 600 | 102 | 102 of 102 (100%) | 102 of 102 (100%) | 0.23 |
| Ministral 8B | reversed | 600 of 600 | 37 | 35 of 37 (95%) | 2 of 37 (5%) | 0.12 |
| All six, the three retired ones included | usual | 3,558 of 3,600 | 1,593 | 1,454 of 1,593 (91%) | 1,454 of 1,593 (91%) | 1.79 |
| All six, the three retired ones included | reversed | 3,506 of 3,600 | 1,274 | 749 of 1,274 (59%) | 500 of 1,274 (39%) | 1.45 |
| Still in the study (3) | usual | 1,788 of 1,800 | 622 | 616 of 622 (99%) | 616 of 622 (99%) | 1.13 |
| Still in the study (3) | reversed | 1,781 of 1,800 | 496 | 192 of 496 (39%) | 280 of 496 (56%) | 0.99 |

In the usual order the first-listed action is trying for a first down, so the two middle columns count the same replies there.

Reversed minus usual, all six models, paired by play over 200 plays: -0.35 (-0.59 to -0.13) percentage points (95% range redrawing games).

The same for the 3 models still in the study, over 200 plays: -0.14 (-0.41 to 0.12) percentage points.
