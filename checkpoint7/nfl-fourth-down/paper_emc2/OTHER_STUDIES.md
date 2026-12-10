# Studies the paper does not report

**This page is not part of the paper's results.** The study ran nine side studies that the paper leaves out. This page restates them under the paper's names, for later use. Every number is as first computed; the study counted none of them again and made no new model call. The checks of the models' rationales have [a page of their own](RATIONALE_CHECKS.md).

## The plays, the names and the scores

The side studies used smaller sets of plays than the paper's 449, under the same play numbers:

- **200 plays**, c01 to c200: 100 close plays and 100 clear plays.
- **300 plays**: the 200 plays and the 100 between plays, b01 to b100.

The paper's 449 plays add 149 extra plays, x01 to x149.

nfl4th is the reference model that scores every choice. "Gives up" means the win probability that a choice loses against nfl4th's best action. It is in percentage points per play, and lower is better. A model passes the reliability test when it gives up less than 1 point per play, beyond chance. The Holm adjustment corrects such tests for being run many times.

Some figures are re-averaged to the real 2026 mix. Each kind of play then weighs as much as it does in real 2026 games (section 9). The paper instead counts every play the same.

The older runs used three prompts. Two of them are the paper's Conditions A and B. The third gave each action's win probability, and the paper does not use it. The linked results pages use older names for the Conditions, and the supplement's table of [the names of the conditions](SUPPLEMENT.md#the-names-of-the-conditions) translates them.

The tables show only the models in the paper, apart from the decision models of section 2. Three small models answered some older runs and later left the study: Llama 3.2 1B, Llama 3.2 3B and Command R7B. Where a figure pools them with other models, this page leaves it out.

## 1. Trained models as a baseline

Two small machine-learning models learned to make the decision: logistic regression and gradient-boosted trees. Each learned nfl4th's best action on the 3,355 fourth downs of 2025 that were not nearly decided. They saw Condition A's game state, or Condition B's game state and success probabilities, and no win probability. Joseph Catanzarite designed the study (study log entries 2 and 58).

On the 200 plays, the trees give up less than either large model did on the same plays.

| Model | Condition A's inputs | Condition B's inputs |
|---|---|---|
| Gradient-boosted trees | 0.09 | 0.08 |
| Logistic regression | 0.42 | 0.34 |

On the 300 plays, re-averaged to the real 2026 mix, the trees give up 0.07 (95% range 0.04 to 0.11) with Condition A's inputs. With Condition B's inputs they give up 0.09 (0.05 to 0.14). The program that follows the heuristic rules gives up 0.22 (0.13 to 0.32). The trees decide all 200 plays in under 40 milliseconds on a laptop processor.

The trees learned from nfl4th's own answers, and the score measures agreement with nfl4th. That gives them an advantage that the language models lack.

## 2. Two kinds of decision model: Nimble and Tev1

A decision model chooses by reading the probability of each action's letter, not by writing a reply. Nimble (Bespoke-Nimble-9B) is an adapter, a small add-on, for Qwen3.5-9B. Tev1 4B and Tev1 0.8B are Together AI's retrainings of Qwen3.5-4B and Qwen3.5-0.8B. Each model and its base model answered each prompt once, on a graphics card rented on Google Colab (study log entries 37, 38 and 42).

The table covers the 200 plays, with the actions in the usual order.

| Model | Condition A | Condition B | The win-probability prompt |
|---|---|---|---|
| Nimble | 2.26 | 1.14 | 0.00 |
| Qwen3.5-9B, Nimble's base model | 2.95 | 0.58 | 0.00 |
| Tev1 4B | 2.57 | 0.75 | 0.00 |
| Qwen3.5-4B, its base model | 2.58 | 0.67 | 0.00 |
| Tev1 0.8B | 2.57 | 2.55 | 0.49 |
| Qwen3.5-0.8B, its base model | 2.65 | 2.56 | 1.24 |

Nimble gives up less than its base model in Condition A and more in Condition B. With the game state only, both Tev1 models try for a first down on every play. So each gives up 2.57, exactly what always trying gives up.

The retraining makes Tev1's choices depend far less on the order of the actions. In Condition A, Tev1 4B picks the same action in every order on 217 of the 300 plays, against 51 for its base model. Tev1 0.8B does so on 296, against 140. A Nimble decision takes about 0.21 seconds and uses about 0.004 Wh on the card. A Tev1 decision takes 0.10 to 0.14 seconds.

## 3. Training dates: no model knows a 2026 score

The 2026 season opened on 9 September 2026. OpenRouter and Anthropic list these dates for the models (study log entry 8):

| Model | Date | Source |
|---|---|---|
| GPT-5.6 Sol | training cutoff 16 February 2026 | OpenRouter |
| Claude Opus 5.5 | training cutoff June 2026; listed 22 September 2026 | Anthropic; OpenRouter |
| Qwen3.5-9B | listed 10 March 2026 | OpenRouter |
| Gemma 4 26B A4B | listed 3 April 2026 | OpenRouter |
| Granite 4.2 8B | listed 31 August 2026 | OpenRouter |
| gpt-oss-20b | listed 5 August 2025 | OpenRouter |
| Nemotron 3 Nano 30B A3B | listed 14 December 2025 | OpenRouter |

A date alone does not prove that a model never saw a game. So the study asked each model the final score of 5 games from week 1 of 2026 (study log entry 12). It also asked 4 control games: 3 from week 1 of 2025 and the Super Bowl of February 2026.

No model named both scores of any 2026 game. The control games show that the question works: Claude Opus 5.5 named 3 of the 4 exactly, and GPT-5.6 Sol 2 of 4. The small models gave no score for any game, so for them the test shows only that they do not recall recent games. The test left out Qwen 2.5 7B, because OpenRouter no longer served it.

## 4. Repeated runs of one play

Every model in the paper answered each play three times. The table counts the pairs of valid runs on one play that chose the same action, on the 200 plays (study log entry 11).

| Model | Condition A | Condition B | The win-probability prompt |
|---|---|---|---|
| Gemma 3 4B | 99% | 98% | 98% |
| Qwen 2.5 7B | 92% | 91% | 94% |
| Llama 3.1 8B | 88% | 86% | 92% |
| Ministral 8B | 95% | 92% | 91% |
| Qwen3.5-9B, reasoning on | 76% | 82% | 99% |
| Granite 4.2 8B | 88% | 84% | 100% |
| gpt-oss-20b | 67% | 81% | 100% |
| Gemma 4 26B A4B | 90% | 91% | 100% |
| Nemotron 3 Nano 30B A3B | 84% | 78% | 100% |
| Qwen3.5-9B, reasoning off (control) | 77% | 74% | 97% |

## 5. The heuristic rules on eleven earlier seasons

The heuristic rules of Conditions D and E come from nfl4th's best actions on the 2025 plays. This check scores a program that follows them on 2014 to 2025, with nfl4th's published estimates (study log entry 32). No 2026 play is used.

| Way of choosing | 2025 | 2014 to 2024 together |
|---|---|---|
| The program that follows the heuristic rules | 0.24 | 0.22 |
| Try only on 4th and 1, else a field goal at the opponent's 40 or closer, else punt | 0.63 | 0.56 |
| Always try for a first down | 1.59 | 1.54 |

The rules do not come from 2014 to 2024, and they hold there: season by season, the program gives up 0.21 (2018) to 0.26 (2021). These are nfl4th's verdicts, so the check says nothing about what coaches chose.

## 6. The dropped win-probability prompt

The third prompt of the older runs showed the win probability after each action. The best action was then simply the one with the largest number (study log entries 1 and 6). The table covers the 200 plays.

| Model | Gives up | Tries for a first down |
|---|---|---|
| Gemma 3 4B | 1.09 | 78% |
| Qwen 2.5 7B | 1.64 | 84% |
| Llama 3.1 8B | 2.09 | 94% |
| Ministral 8B | 0.23 | 60% |
| Qwen3.5-9B, reasoning on | 0.00 | 43% |
| Granite 4.2 8B | 0.00 | 43% |
| gpt-oss-20b | 0.00 | 42% |
| Gemma 4 26B A4B | 0.00 | 43% |
| Nemotron 3 Nano 30B A3B | 0.00 | 43% |
| Qwen3.5-9B, reasoning off (control) | 0.07 | 43% |

Trying for a first down is nfl4th's best action on 85 of the 200 plays, or 43%. The small non-reasoning models tried far more often, even when another action showed the larger number. The study dropped the prompt as "essentially the answer key".

## 7. The order of the actions

Every prompt of the older runs listed the actions in one fixed order, with trying for a first down first. Reruns in other orders showed that the order changes some small models' choices (study log entries 13, 15, 17, 21, 23 and 26). The paper therefore asks the small models in every order.

On the 200 plays in Condition B, Ministral 8B gives up 0.58 (95% range 0.32 to 0.92) in the usual order. It gives up 1.13 (0.78 to 1.49) in reverse order and 0.88 (0.62 to 1.19) balanced across orders. Gemma 4 26B A4B barely moves: 0.33 and 0.23 in Conditions A and B in the usual order, and 0.24 and 0.22 in reverse order.

A rerun in the usual order, on the day of the reversed run, reproduced the earlier figures. So the change came from the order, not from the date. The linked pages also give figures pooled over several models, and those include the three models that left the study.

## 8. Lu Zhu's risk labels

Lu Zhu designed two lines of risk labels to add to the prompt of Condition C. The labels restate the score and the clock, which every prompt already shows (study log entries 25, 45 and 72). The labels left the study's design on 25 November (entry 73).

On the 300 plays, in every order and re-averaged to the real 2026 mix, the labels helped no model. With them, all ten small models gave up more, by 0.01 to 0.21. The rise is beyond chance after the Holm adjustment for four models:

| Model | Rise with the labels (95% range) |
|---|---|
| Qwen 2.5 7B | +0.21 (+0.10 to +0.33) |
| Llama 3.1 8B | +0.19 (+0.11 to +0.28) |
| gpt-oss-20b | +0.11 (+0.07 to +0.14) |
| Qwen3.5-9B, reasoning on | +0.04 (+0.02 to +0.06) |

## 9. Weighting plays by the real 2026 mix

Real 2026 games that were not nearly decided hold 1,542 fourth downs: 851 close, 538 between and 153 clear (study log entry 31). The 200 plays held 100 close and 100 clear. A plain average therefore gave clear plays half the weight, against 10% in real games, and between plays none.

Re-averaged over the close and clear plays, every small model's figure fell. Ministral 8B in Condition A gives up 2.54 plainly and 1.13 re-averaged. Adding the between plays raised the figures again: Ministral 8B gives up 1.47. The study used re-averaged figures until late November. The paper now counts every play the same (entries 73 and 81).

## Two checks that never ran

The study planned two more checks of the rationales and paused them on 10 November, before any run (study log entry 14). Structured claims would ask the model to tie each claim in its rationale to a line of the prompt. The change-the-situation test would change one fact on each play, such as the score, and ask whether the decision changes sensibly.

## Where the details are

- Trained models: [the 200 plays](../results/ml_baseline_scores.md) and [the 300 plays](../results/trees_table4.md).
- Decision models: [Nimble](../results/nimble_scores.md) and [Tev1](../results/tev1_scores.md).
- Training dates: [the score test](../results/date_test.md) and [the study log](../study_log.md).
- Repeated runs, and the win-probability prompt: [the 200-play scores](../results/scores_200.md).
- The heuristic rules: [the check on 2014 to 2025](../results/rules_evidence.md).
- The order of the actions: [the reversed order](../results/position_scores_bc.md), [the same-day rerun](../results/position_date_check.md) and [balanced across orders](../results/order_balanced_bc.md).
- Risk labels: [Condition C with and without them](../results/g_without_labels_scores.md).
- The real 2026 mix: [its scores](../results/real_mix_scores.md).
