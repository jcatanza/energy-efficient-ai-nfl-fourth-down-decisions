# Game sampling against play-by-play sampling

Written by `equal_weights/game_sampling_check.py` (study log entries 80 and 81); the method is in its docstring. Both samplings use 100,000 redraws. Lu's comparisons count each kind of play one third, as her files do; the reliability test and H1 count every play the same, as the paper does. Every family's bar is 0.05 after Holm. The 449 plays come from 118 games.

Lu's play-by-play redraws, repeated: the largest gap from her published file is 3.7e-13 in a p-value, 4.8e-12 in a range end and 4.6e-13 in an adjusted p-value.

| Family | Statistical tests | Pass, play by play | Pass, game sampling | Verdicts that change | Game range width over play range width, median (smallest to largest) | Game redraws dropped |
|---|---|---|---|---|---|---|
| H2 (Lu's 40 comparisons against Condition A) | 40 | 32 | 31 | 1 | 1.034 (0.890 to 1.138) | 0 |
| Reliability test | 54 | 27 | 27 | 0 | 1.024 (0.935 to 1.202) | 0 |
| H1 (non-inferiority against each large model) | 20 | 2 | 2 | 0 | 1.029 (0.902 to 1.128) | 0 |

Tests whose verdict changes:

| Family | Test | Figure | Adjusted p, play by play | Passes | Adjusted p, game sampling | Passes |
|---|---|---|---|---|---|---|
| H2 (Lu's 40 comparisons against Condition A) | Qwen3.5-9B, reasoning off (control), B minus A | -0.23 | 0.0477 | yes | 0.0558 | no |
