# Tables for the risk and reward labels of system G

Written by `risk_labels/risk_label_tables.py`; do not edit by hand. Every number comes from the 2025 season. The 200 test plays are all from 2026, so none of them is used. Field position is yards to the opponent's goal line, as in the prompts.

## 1. Chance the field goal is good, by field position (3,355 training plays)

| Yards to the opponent's goal line | Kick length | Plays | Average chance the kick is good |
|---|---|---|---|
| 1–10 | 18–27 | 294 | 99% |
| 11–20 | 28–37 | 301 | 94% |
| 21–30 | 38–47 | 340 | 82% |
| 31–40 | 48–57 | 344 | 66% |
| 41–50 | 58–67 | 415 | 30% |
| 51 or more | 68 or more | 1,661 | 0% |

## 2. Chance of making the first down, by yards to go (same plays)

| Yards to go | Plays | Average chance of making the first down |
|---|---|---|
| 1 | 433 | 67% |
| 2–3 | 527 | 52% |
| 4–6 | 775 | 43% |
| 7–10 | 823 | 32% |
| 11 or more | 797 | 15% |

## 3. Chance of making the first down, by field position (same plays)

| Yards to the opponent's goal line | Plays | Average chance of making the first down |
|---|---|---|
| 1–10 | 294 | 43% |
| 11–20 | 301 | 37% |
| 21–30 | 340 | 40% |
| 31–40 | 344 | 39% |
| 41–50 | 415 | 40% |
| 51 or more | 1,661 | 37% |

## 4. Chance the drive scores after a first down (14,267 first-down run and pass plays of the 2025 regular season)

A score means the drive ends in a touchdown or a field goal. A long drive counts once at each spot where it had a first down.

| Yards to the opponent's goal line | First-down plays | Touchdown | Any score |
|---|---|---|---|
| 1–10 | 912 | 76% | 91% |
| 11–20 | 1,082 | 57% | 86% |
| 21–30 | 1,252 | 49% | 83% |
| 31–40 | 1,481 | 39% | 74% |
| 41–50 | 1,703 | 35% | 61% |
| 51–60 | 1,978 | 30% | 52% |
| 61–70 | 2,572 | 26% | 42% |
| 71–80 | 2,070 | 21% | 36% |
| 81–90 | 840 | 20% | 31% |
| 91 or more | 377 | 17% | 25% |

## 5. Gain and cost of a try at 4th and 2 or 3

The chance of converting is the table 2 average, 0.52. The arithmetic uses the rounded shares the tables show. A failed try gives the other team the ball at the same spot.

|  | At the opponent's 30 | At the team's own 30 |
|---|---|---|
| Gain: chance of converting × own chance of scoring after it | 0.52 × 0.83 = 0.43 | 0.52 × 0.42 = 0.22 |
| Cost: chance of failing × the other team's chance of scoring after it | 0.48 × 0.42 = 0.20 | 0.48 × 0.83 = 0.40 |

## Risk levels from the success chances a system C prompt shows

| Chance of success shown in the prompt | Risk level |
|---|---|
| 67% or more | Low |
| 34% to 66% | Medium |
| 33% or less | High |

| Play | Down and distance | Field position | Try for a first down | Field goal |
|---|---|---|---|---|
| c01 | 4th and 9 | opponent's 28-yard line | 31%, high risk | 77%, low risk |
| c05 | 4th and 2 | opponent's 25-yard line | 57%, medium risk | 80%, low risk |
