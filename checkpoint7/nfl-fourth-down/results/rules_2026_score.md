# The approved rules page, scored once on the 2026 plays

Written by `rules_page/score_rules_2026.py`; the method is in that script's opening comment.
The rules page scored here has SHA-256 `d3b0471e764cb137d12d56d9e160882aaaf1ec292c8474f884c1a8291f87e5b3`, the hash `tests/test_nfl_rules_page.py` pins.
Points given up are percentage points of win probability per play; 0 means nfl4th's best action.
Each 95% range redraws whole games 10,000 times.

## Table 1. Each way of choosing, on each set of 2026 plays

| Plays | Way of choosing | Plays: close / between / clear | Points given up (95% range) | Best action picked | Points given up: close / between / clear plays |
|---|---|---|---|---|---|
| The 200 test plays | The approved rules | 100 / 0 / 100 | 0.26 (0.09 to 0.51) | 86% | 0.24 / - / 0.28 |
| The 200 test plays | Try only on 4th and 1, else a field goal at the opponent's 40 or closer, else punt | 100 / 0 / 100 | 0.75 (0.45 to 1.12) | 74% | 0.40 / - / 1.10 |
| The 200 test plays | Always try for the first down | 100 / 0 / 100 | 2.57 (1.98 to 3.18) | 42% | 0.41 / - / 4.73 |
| The 100 between plays | The approved rules | 0 / 100 / 0 | 0.21 (0.09 to 0.35) | 91% | - / 0.21 / - |
| The 100 between plays | Try only on 4th and 1, else a field goal at the opponent's 40 or closer, else punt | 0 / 100 / 0 | 0.74 (0.46 to 1.04) | 77% | - / 0.74 / - |
| The 100 between plays | Always try for the first down | 0 / 100 / 0 | 1.84 (1.49 to 2.19) | 38% | - / 1.84 / - |
| All 300 plays of 2026 | The approved rules | 100 / 100 / 100 | 0.24 (0.13 to 0.41) | 88% | 0.24 / 0.21 / 0.28 |
| All 300 plays of 2026 | Try only on 4th and 1, else a field goal at the opponent's 40 or closer, else punt | 100 / 100 / 100 | 0.75 (0.53 to 0.99) | 75% | 0.40 / 0.74 / 1.10 |
| All 300 plays of 2026 | Always try for the first down | 100 / 100 / 100 | 2.33 (1.94 to 2.75) | 41% | 0.41 / 1.84 / 4.73 |

## Table 2. Each rule on all 300 plays of 2026

Rule 6 decides a play before the other rules, as the rules page says.

| Rule | Plays | Points given up by the rule's action | Best action picked |
|---|---|---|---|
| 1 | 53 | 0.43 | 94% |
| 2 | 37 | 0.07 | 92% |
| 3 | 9 | 0.48 | 67% |
| 4 | 93 | 0.31 | 82% |
| 5 | 94 | 0.11 | 93% |
| 5, the exception | 5 | 0.47 | 60% |
| 6 | 9 | 0.23 | 89% |

On 0 of the 300 plays, a rule says punt but the play offers no punt, so the program tries for the first down.

## Table 3. The approved rules by kind of play: 2025 and 2026

The 2025 plays are the 3,355 the rules were written from. The last row weights each kind's 2025 figure by its share of the 300 plays of 2026.

| Kind of play | Plays, 2025 | Points given up, 2025 | Plays, 2026 | Points given up, 2026 |
|---|---|---|---|---|
| close | 1,780 | 0.21 | 100 | 0.24 |
| between | 1,162 | 0.21 | 100 | 0.21 |
| clear | 413 | 0.46 | 100 | 0.28 |
| all, 2025 weighted to the 2026 mix | 3,355 | 0.29 | 300 | 0.24 |
