# The draft rules page checked on the 2014 to 2025 seasons

Written by `rules_page/rules_evidence.py`; the method is in its opening comment. The rules were written from the 2025 plays, so 2025 is in-sample and 2014 to 2024 test the rules on seasons they were not written from. No 2026 play is used.

## Plays counted

| Season | Fourth downs in nfl4th's published file | Plays counted (game not nearly decided, try and field goal offered) | Games |
|---|---|---|---|
| 2014 | 4,086 | 3,171 | 267 |
| 2015 | 4,127 | 3,292 | 267 |
| 2016 | 4,021 | 3,269 | 267 |
| 2017 | 4,180 | 3,312 | 267 |
| 2018 | 3,914 | 3,108 | 267 |
| 2019 | 3,995 | 3,099 | 266 |
| 2020 | 3,782 | 2,925 | 269 |
| 2021 | 4,182 | 3,242 | 285 |
| 2022 | 4,239 | 3,428 | 284 |
| 2023 | 4,425 | 3,531 | 285 |
| 2024 | 4,234 | 3,397 | 285 |
| 2025 | 4,231 | 3,355 | 285 |
| All | 49,416 | 39,129 | 3,294 |

## Table 1. Each rule's claim: the share of plays whose best action is the one the rule names

| Rule | Claim | 2025 (in-sample) | 2014 to 2024 together | Lowest season | Highest season |
|---|---|---|---|---|---|
| 1 | 4th and 1: try | 95% of 433 | 95% of 4,205 | 93% in 2019 (320 plays) | 97% in 2014 (358 plays) |
| 2 | 4th and 2 or 3: try | 75% of 527 | 77% of 5,496 | 74% in 2023 (530 plays) | 81% in 2021 (524 plays) |
| 2 | 4th and 2 or 3 at the opponent's 20 or closer: try | 63% of 115 | 68% of 1,276 | 60% in 2023 (107 plays) | 75% in 2020 (111 plays) |
| 3 | Opponent's 41 to 50, 6 or fewer to go: try | 91% of 213 | 90% of 2,021 | 87% in 2019 (167 plays) | 93% in 2021 (191 plays) |
| 3 | Opponent's 41 to 50, 7 to 10 to go: punt (about equal to trying) | 45% of 118 | 43% of 1,014 | 32% in 2020 (81 plays) | 52% in 2023 (100 plays) |
| 3 | Opponent's 41 to 50, 11 or more to go: punt | 71% of 84 | 83% of 987 | 75% in 2024 (85 plays) | 92% in 2016 (84 plays) |
| 4 | Opponent's 40 or closer, 4 or more to go: field goal | 77% of 861 | 72% of 8,368 | 67% in 2020 (719 plays) | 78% in 2024 (865 plays) |
| 5 | Own side, 4 or more to go: punt | 82% of 1,238 | 83% of 14,779 | 78% in 2020 (1,151 plays) | 85% in 2023 (1,451 plays) |
| 6 | Last 5 minutes, trailing by 4 to 8: try | 92% of 63 | 85% of 612 | 76% in 2017 (62 plays) | 93% in 2019 (58 plays) |
| 6 | Last 5 minutes, trailing by 9 or more: try | 82% of 17 | 80% of 76 | 50% in 2016 (6 plays) | 100% in 2023 (8 plays) |

## Table 2. The same shares, season by season

| Season | 1: 4th and 1: try | 2: 4th and 2 or 3: try | 2: 4th and 2 or 3 at the opponent's 20 or closer: try | 3: Opponent's 41 to 50, 6 or fewer to go: try | 3: Opponent's 41 to 50, 7 to 10 to go: punt (about equal to trying) | 3: Opponent's 41 to 50, 11 or more to go: punt | 4: Opponent's 40 or closer, 4 or more to go: field goal | 5: Own side, 4 or more to go: punt | 6: Last 5 minutes, trailing by 4 to 8: try | 6: Last 5 minutes, trailing by 9 or more: try |
|---|---|---|---|---|---|---|---|---|---|---|
| 2014 | 97% | 79% | 69% | 92% | 49% | 84% | 71% | 84% | 85% | 80% |
| 2015 | 96% | 77% | 67% | 91% | 40% | 86% | 70% | 83% | 88% | 83% |
| 2016 | 95% | 75% | 70% | 88% | 40% | 92% | 70% | 83% | 86% | 50% |
| 2017 | 96% | 75% | 65% | 89% | 37% | 82% | 77% | 85% | 76% | 88% |
| 2018 | 96% | 79% | 74% | 92% | 37% | 90% | 73% | 83% | 91% | 80% |
| 2019 | 93% | 76% | 69% | 87% | 47% | 82% | 69% | 83% | 93% | 67% |
| 2020 | 96% | 80% | 75% | 90% | 32% | 79% | 67% | 78% | 88% | 83% |
| 2021 | 94% | 81% | 69% | 93% | 46% | 79% | 67% | 81% | 83% | 89% |
| 2022 | 97% | 76% | 64% | 91% | 43% | 83% | 74% | 83% | 84% | 75% |
| 2023 | 94% | 74% | 60% | 91% | 52% | 82% | 73% | 85% | 82% | 100% |
| 2024 | 94% | 75% | 67% | 89% | 48% | 75% | 78% | 83% | 81% | 71% |
| 2025 | 95% | 75% | 63% | 91% | 45% | 71% | 77% | 82% | 92% | 82% |

## Table 3. A program that follows the rules page, and two simpler ways of choosing

Each cell is the win probability given up, on average in percentage points, then the share of plays on which the way picks nfl4th's best action.

| Way of choosing | 2025 (in-sample) | 2014 to 2024 together | Lowest season | Highest season |
|---|---|---|---|---|
| The program that follows the rules page | 0.27, 81% | 0.25, 80% | 0.22 in 2022 | 0.29 in 2021 |
| Conventional rule: try only on 4th and 1, else field goal at the 40 or closer, else punt | 0.63, 70% | 0.56, 70% | 0.51 in 2017 | 0.63 in 2020 |
| Always try for the first down | 1.59, 40% | 1.54, 40% | 1.32 in 2020 | 1.67 in 2024 |

## Table 4. The program that follows the rules page, season by season

| Season | Plays | Rules page | Conventional rule | Always try |
|---|---|---|---|---|
| 2014 | 3,171 | 0.23 | 0.57 | 1.45 |
| 2015 | 3,292 | 0.25 | 0.60 | 1.54 |
| 2016 | 3,269 | 0.24 | 0.53 | 1.54 |
| 2017 | 3,312 | 0.24 | 0.51 | 1.63 |
| 2018 | 3,108 | 0.24 | 0.58 | 1.55 |
| 2019 | 3,099 | 0.25 | 0.55 | 1.55 |
| 2020 | 2,925 | 0.28 | 0.63 | 1.32 |
| 2021 | 3,242 | 0.29 | 0.58 | 1.40 |
| 2022 | 3,428 | 0.22 | 0.53 | 1.58 |
| 2023 | 3,531 | 0.23 | 0.54 | 1.65 |
| 2024 | 3,397 | 0.24 | 0.52 | 1.67 |
| 2025 | 3,355 | 0.27 | 0.63 | 1.59 |
