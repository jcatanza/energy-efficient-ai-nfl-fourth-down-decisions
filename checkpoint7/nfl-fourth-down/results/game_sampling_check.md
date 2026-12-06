# Game sampling against play-by-play sampling

Written by `equal_weights/game_sampling_check.py` (study log entries 73 and 81); the method is in its docstring. Both samplings use 100,000 redraws. Lu's comparisons count each kind of play one third, as her files do; the reliability test and H1 count every play the same, as the paper does. Every family's bar is 0.05 after Holm. The 300 plays come from 106 games.

Lu's play-by-play redraws, repeated: the largest gap from her published file is 3.2e-13 in a p-value, 5.0e-12 in a range end and 4.8e-13 in an adjusted p-value.

| Family | Statistical tests | Pass, play by play | Pass, game sampling | Verdicts that change | Game range width over play range width, median (smallest to largest) | Game redraws dropped |
|---|---|---|---|---|---|---|
| H2 (Lu's 40 comparisons against Condition A) | 40 | 30 | 30 | 0 | 1.009 (0.867 to 1.195) | 0 |
| Reliability test | 54 | 26 | 25 | 1 | 1.005 (0.905 to 1.103) | 0 |
| H1 (non-inferiority against each large model) | 20 | 2 | 2 | 0 | 1.022 (0.925 to 1.106) | 0 |

Tests whose verdict changes:

| Family | Test | Figure | Adjusted p, play by play | Passes | Adjusted p, game sampling | Passes |
|---|---|---|---|---|---|---|
| Reliability test | Qwen3.5-9B, reasoning on, Condition B | 0.76 | 0.0310 | yes | 0.0710 | no |
