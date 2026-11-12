# Wrong decisions in system D

System D's prompt prints nfl4th's win probability for each action. Of the small models' 1041 valid replies, 451 (43%) did not choose the action with the largest printed number.

## By model

| Model | Wrong decisions | Valid replies | Share trying for a first down |
|---|---|---|---|
| qwen-2.5-7b-instruct | 55 | 150 | 81% |
| llama-3.2-3b-instruct | 76 | 150 | 94% |
| llama-3.2-1b-instruct | 82 | 143 | 62% |
| command-r7b-12-2024 | 78 | 150 | 98% |
| gemma-3-4b-it | 57 | 150 | 84% |
| ministral-8b-2512 | 26 | 150 | 63% |
| llama-3.1-8b-instruct | 77 | 148 | 98% |

## By the best action

| Best action | Wrong decisions | Valid replies |
|---|---|---|
| try_for_first_down | 32 | 481 |
| field_goal | 162 | 252 |
| punt | 257 | 308 |

Action chosen in the wrong decisions:

- try_for_first_down: 416
- field_goal: 31
- punt: 4

## Which printed numbers the wrong decisions cite

- cites no percentage: 317
- cites only the chosen action's number: 82
- cites two or more actions' numbers: 46
- cites other numbers: 6

Of the wrong decisions that cite only the chosen action's number, 39 call it a chance of success, making or converting: they read a win probability as the chance that the play works.
