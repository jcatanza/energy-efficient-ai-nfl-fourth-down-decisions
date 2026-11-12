# Does a model know a 2026 game's final score?

Written by `dates/date_test.py`; the method is in that script's opening comment.

| Kind | Game | Date | Final score (away-home) |
|---|---|---|---|
| test | New England Patriots at Seattle Seahawks | 9 September 2026 | 10-13 |
| test | San Francisco 49ers at Los Angeles Rams | 10 September 2026 | 27-7 |
| test | Atlanta Falcons at Pittsburgh Steelers | 13 September 2026 | 13-20 |
| test | Baltimore Ravens at Indianapolis Colts | 13 September 2026 | 41-23 |
| test | Buffalo Bills at Houston Texans | 13 September 2026 | 36-31 |
| control | Dallas Cowboys at Philadelphia Eagles | 4 September 2025 | 20-24 |
| control | Kansas City Chiefs at Los Angeles Chargers | 5 September 2025 | 21-27 |
| control | Arizona Cardinals at New Orleans Saints | 7 September 2025 | 20-13 |
| control | Seattle Seahawks at New England Patriots | 8 February 2026 | 29-13 |

Each cell counts the games where the model named both scores exactly, then the games where it gave any two numbers, out of the games asked.

| Model | 2026 test games: exact, answered, asked | Control games: exact, answered, asked |
|---|---|---|
| google/gemma-3-4b-it | 0, 0, 5 | 0, 0, 4 |
| meta-llama/llama-3.2-3b-instruct | 0, 0, 5 | 0, 0, 4 |
| meta-llama/llama-3.2-1b-instruct | 0, 0, 5 | 0, 0, 4 |
| meta-llama/llama-3.1-8b-instruct | 0, 0, 5 | 0, 0, 4 |
| mistralai/ministral-8b-2512 | 0, 0, 5 | 0, 0, 4 |
| cohere/command-r7b-12-2024 | 0, 0, 5 | 0, 0, 4 |
| anthropic/claude-opus-5.5 | 0, 0, 5 | 3, 3, 4 |
| openai/gpt-5.6-sol | 0, 0, 5 | 2, 2, 4 |
| qwen/qwen3.5-9b | 0, 0, 5 | 0, 0, 4 |
| ibm-granite/granite-4.2-8b | 0, 0, 5 | 0, 0, 4 |
| google/gemma-4-26b-a4b-it | 0, 0, 5 | 0, 0, 4 |
| openai/gpt-oss-20b | 0, 0, 5 | 0, 0, 4 |
| nvidia/nemotron-3-nano-30b-a3b | 0, 0, 5 | 0, 0, 4 |
| qwen/qwen3.5-9b#reasoning-off | 0, 0, 5 | 0, 0, 4 |

Failed or unreadable replies: 17 of 126. Such a reply gives no score, so it counts as not answered. Billed cost: $0.0471.
