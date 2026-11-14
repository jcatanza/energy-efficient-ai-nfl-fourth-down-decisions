# The rules page checked on the 2014 to 2025 seasons

Written by `rules_page/rules_evidence.py`; the method is in its opening comment. The rules were written from the 2025 plays, so 2014 to 2024 test them on seasons they were not written from. No 2026 play is used.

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

## Table 1. Points given up in each rule's situation

Each cell is the win probability an action gives up there, on average in percentage points, for 2025 / 2014 to 2024. The next-best action is the other action, offered on every play of the situation, that gives up the fewest points. Rules 2 to 5 leave out the plays that rules 1 and 6 cover.

| Rule | Situation | Plays, 2025 / 2014 to 2024 | The rule's action | Next-best action |
|---|---|---|---|---|
| 1 | 4th and 1 | 433 / 4,205 | try: 0.06 / 0.11 | field goal: 7.04 / 7.45 |
| 2 | 4th and 2 or 3 | 514 / 5,368 | try: 0.40 / 0.29 | field goal: 5.25 / 5.47 |
| 3 | Opponent's 41 to 50, 4 to 10 to go | 209 / 1,902 | try: 0.45 / 0.34 | punt: 1.52 / 1.23 |
| 3 | Opponent's 41 to 50, 11 or more to go | 83 / 968 | punt: 0.75 / 0.20 | try: 2.27 / 2.06 |
| 4 | Opponent's 40 or closer, 4 or more to go | 832 / 8,125 | field goal: 0.23 / 0.33 | try: 2.42 / 2.20 |
| 5 | Own 40 to own 49, 4 to 6 to go | 112 / 1,097 | try: 0.42 / 0.42 | punt: 0.83 / 0.87 |
| 5 | The rest of the own side, 4 or more to go | 1,105 / 13,526 | punt: 0.14 / 0.14 | try: 2.48 / 2.36 |
| 6 | Last five minutes, trailing by 4 or more | 80 / 688 | try: 0.25 / 0.27 | field goal: 8.20 / 8.38 |

## Table 2. Each rule's action: the share of plays on which it is nfl4th's best

| Rule | Situation | 2025 | 2014 to 2024 together | Lowest season | Highest season |
|---|---|---|---|---|---|
| 1 | 4th and 1: try | 95% of 433 | 95% of 4,205 | 93% in 2019 (320 plays) | 97% in 2014 (358 plays) |
| 2 | 4th and 2 or 3: try | 75% of 514 | 77% of 5,368 | 73% in 2023 (517 plays) | 80% in 2021 (515 plays) |
| 3 | Opponent's 41 to 50, 4 to 10 to go: try | 62% of 209 | 66% of 1,902 | 58% in 2024 (180 plays) | 73% in 2018 (190 plays) |
| 3 | Opponent's 41 to 50, 11 or more to go: punt | 71% of 83 | 84% of 968 | 76% in 2024 (84 plays) | 92% in 2016 (83 plays) |
| 4 | Opponent's 40 or closer, 4 or more to go: field goal | 79% of 832 | 73% of 8,125 | 68% in 2021 (742 plays) | 79% in 2024 (839 plays) |
| 5 | Own 40 to own 49, 4 to 6 to go: try | 57% of 112 | 59% of 1,097 | 50% in 2023 (108 plays) | 68% in 2020 (94 plays) |
| 5 | The rest of the own side, 4 or more to go: punt | 88% of 1,105 | 87% of 13,526 | 83% in 2020 (1,042 plays) | 89% in 2023 (1,329 plays) |
| 6 | Last five minutes, trailing by 4 or more: try | 90% of 80 | 84% of 688 | 77% in 2017 (70 plays) | 92% in 2019 (61 plays) |
| 6 | Last five minutes, trailing by 9 or more: try | 82% of 17 | 80% of 76 | 50% in 2016 (6 plays) | 100% in 2023 (8 plays) |

## Table 3. A program that follows the rules page, and other ways of choosing

Each cell is the win probability given up, on average in percentage points, then the share of plays on which the way picks nfl4th's best action.

| Way of choosing | 2025 | 2014 to 2024 together | Lowest season | Highest season |
|---|---|---|---|---|
| The rules page | 0.24, 81% | 0.22, 81% | 0.21 in 2018 | 0.26 in 2021 |
| The withdrawn draft of 12 November | 0.27, 81% | 0.25, 80% | 0.22 in 2022 | 0.29 in 2021 |
| Rules page plus a field goal on 4th and 2 or 3 at the opponent's 11 to 20 (left out) | 0.24, 81% | 0.23, 81% | 0.21 in 2018 | 0.26 in 2021 |
| Rules page plus a field goal with 11 or more to go at the opponent's 41 to 45 (left out) | 0.23, 81% | 0.25, 81% | 0.22 in 2024 | 0.28 in 2021 |
| Try only on 4th and 1, else a field goal at the opponent's 40 or closer, else punt | 0.63, 70% | 0.56, 70% | 0.51 in 2017 | 0.63 in 2020 |
| Always try for the first down | 1.59, 40% | 1.54, 40% | 1.32 in 2020 | 1.67 in 2024 |

## Table 4. The same ways, season by season

| Season | Plays | The rules page | The withdrawn draft of 12 November | Try only on 4th and 1, else a field goal at the opponent's 40 or closer, else punt | Always try for the first down |
|---|---|---|---|---|---|
| 2014 | 3,171 | 0.22 | 0.23 | 0.57 | 1.45 |
| 2015 | 3,292 | 0.23 | 0.25 | 0.60 | 1.54 |
| 2016 | 3,269 | 0.21 | 0.24 | 0.53 | 1.54 |
| 2017 | 3,312 | 0.22 | 0.24 | 0.51 | 1.63 |
| 2018 | 3,108 | 0.21 | 0.24 | 0.58 | 1.55 |
| 2019 | 3,099 | 0.24 | 0.25 | 0.55 | 1.55 |
| 2020 | 2,925 | 0.24 | 0.28 | 0.63 | 1.32 |
| 2021 | 3,242 | 0.26 | 0.29 | 0.58 | 1.40 |
| 2022 | 3,428 | 0.21 | 0.22 | 0.53 | 1.58 |
| 2023 | 3,531 | 0.23 | 0.23 | 0.54 | 1.65 |
| 2024 | 3,397 | 0.22 | 0.24 | 0.52 | 1.67 |
| 2025 | 3,355 | 0.24 | 0.27 | 0.63 | 1.59 |
