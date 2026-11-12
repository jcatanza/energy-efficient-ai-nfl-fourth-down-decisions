# 95% ranges by resampling whole plays

Each range is the middle 95% of 10,000 averages, each over the valid replies on 50 plays drawn at random, with replacement, from the 50. The three runs of a play stay together. Given up is in percentage points of win probability.

| Model | Condition | Given up | 95% range | Best action chosen | 95% range |
|---|---|---|---|---|---|
| llama-3.2-1b-instruct | Game situation only | 2.93 | 1.76 to 4.68 | 45% | 41% to 49% |
| llama-3.2-1b-instruct | Game situation plus actions' success probabilities | 2.25 | 1.42 to 3.26 | 51% | 43% to 59% |
| llama-3.2-1b-instruct | Game situation plus actions' win probabilities | 2.82 | 1.69 to 4.48 | 43% | 35% to 51% |
| llama-3.2-3b-instruct | Game situation only | 2.61 | 1.62 to 3.76 | 42% | 29% to 54% |
| llama-3.2-3b-instruct | Game situation plus actions' success probabilities | 2.33 | 1.39 to 3.48 | 51% | 40% to 63% |
| llama-3.2-3b-instruct | Game situation plus actions' win probabilities | 1.85 | 1.11 to 2.64 | 49% | 36% to 63% |
| gemma-3-4b-it | Game situation only | 1.40 | 0.63 to 2.43 | 57% | 44% to 71% |
| gemma-3-4b-it | Game situation plus actions' success probabilities | 1.89 | 0.93 to 3.10 | 56% | 42% to 69% |
| gemma-3-4b-it | Game situation plus actions' win probabilities | 0.93 | 0.46 to 1.45 | 62% | 49% to 75% |
| qwen-2.5-7b-instruct | Game situation only | 2.30 | 1.20 to 3.60 | 50% | 36% to 63% |
| qwen-2.5-7b-instruct | Game situation plus actions' success probabilities | 0.95 | 0.17 to 2.07 | 77% | 65% to 87% |
| qwen-2.5-7b-instruct | Game situation plus actions' win probabilities | 1.25 | 0.61 to 1.98 | 63% | 50% to 76% |
| command-r7b-12-2024 | Game situation only | 2.30 | 1.34 to 3.43 | 46% | 33% to 60% |
| command-r7b-12-2024 | Game situation plus actions' success probabilities | 1.78 | 0.91 to 2.88 | 57% | 43% to 69% |
| command-r7b-12-2024 | Game situation plus actions' win probabilities | 2.04 | 1.15 to 3.11 | 48% | 35% to 61% |
| llama-3.1-8b-instruct | Game situation only | 1.58 | 0.81 to 2.61 | 55% | 41% to 68% |
| llama-3.1-8b-instruct | Game situation plus actions' success probabilities | 1.15 | 0.30 to 2.31 | 72% | 60% to 83% |
| llama-3.1-8b-instruct | Game situation plus actions' win probabilities | 2.09 | 1.18 to 3.19 | 48% | 34% to 62% |
| ministral-8b-2512 | Game situation only | 2.03 | 1.15 to 3.10 | 49% | 35% to 62% |
| ministral-8b-2512 | Game situation plus actions' success probabilities | 0.91 | 0.15 to 2.03 | 73% | 61% to 85% |
| ministral-8b-2512 | Game situation plus actions' win probabilities | 0.20 | 0.08 to 0.34 | 83% | 73% to 91% |
| claude-opus-5.5 | Game situation only | 0.10 | 0.02 to 0.19 | 91% | 83% to 97% |
| claude-opus-5.5 | Game situation plus actions' success probabilities | 0.12 | 0.04 to 0.21 | 88% | 79% to 95% |
| gpt-5.6-sol | Game situation only | 0.17 | 0.06 to 0.30 | 88% | 79% to 95% |
| gpt-5.6-sol | Game situation plus actions' success probabilities | 0.16 | 0.06 to 0.28 | 85% | 75% to 94% |
