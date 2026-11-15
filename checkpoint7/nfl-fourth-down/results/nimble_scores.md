# Nimble and its base model on the 2026 plays

Written by `colab/score_nimble.py`; the method is in its opening comment. Each figure is the win probability given up, in percentage points; lower is better. Each 95% range redraws whole games. A model is reliable in a system when the share of redraws at or above the critical value of 1.0 point is under 0.025.

Every one of the 4,512 prompts gave a valid choice. On 92 of them, two actions tied for the highest probability, and on 92 of those the choice is the tied action the prompt lists first. So a tie follows the order of the list, which the figures balanced for order (Table 3) cancel.

## Table 1. The 200 test plays, usual order of the actions

One value per play: each prompt runs once. The p-value of the reliability test is Holm-adjusted over these six results.

| Model | System | Valid | Given up (95% range) | Reliable (Holm-adjusted p) | Best action picked |
|---|---|---|---|---|---|
| Nimble (Bespoke-Nimble-9B) | B | 200 | 2.26 (1.59 to 3.04) | no (1.000) | 58% |
| Nimble (Bespoke-Nimble-9B) | C | 200 | 1.14 (0.76 to 1.55) | no (1.000) | 71% |
| Nimble (Bespoke-Nimble-9B) | D | 200 | 0.00 (0.00 to 0.00) | yes (<0.001) | 100% |
| Qwen3.5-9B, adapter off | B | 200 | 2.95 (2.18 to 3.79) | no (1.000) | 47% |
| Qwen3.5-9B, adapter off | C | 200 | 0.58 (0.35 to 0.84) | yes (0.008) | 76% |
| Qwen3.5-9B, adapter off | D | 200 | 0.00 (0.00 to 0.00) | yes (<0.001) | 100% |

For reference, Qwen3.5-9B writing text on OpenRouter, from the same scoring as `results/scores_200.md` (3 seeds per play):

| Model | System | Valid replies | Given up (95% range) |
|---|---|---|---|
| Qwen3.5-9B on OpenRouter, reasoning on | B | 600 | 0.99 (0.72 to 1.29) |
| Qwen3.5-9B on OpenRouter, reasoning on | C | 599 | 0.73 (0.50 to 1.00) |
| Qwen3.5-9B on OpenRouter, reasoning on | D | 600 | 0.00 (0.00 to 0.00) |
| Qwen3.5-9B on OpenRouter, reasoning off | B | 591 | 1.67 (1.13 to 2.29) |
| Qwen3.5-9B on OpenRouter, reasoning off | C | 592 | 0.74 (0.50 to 1.04) |
| Qwen3.5-9B on OpenRouter, reasoning off | D | 583 | 0.07 (0.01 to 0.15) |

## Table 2. Nimble minus its base model, paired by play

A negative difference means Nimble gives up less. Two-sided p-values, Holm-adjusted over the three systems.

| System | Plays | Difference (95% range) | Holm-adjusted p |
|---|---|---|---|
| B | 200 | -0.68 (-1.13 to -0.26) | 0.002 |
| C | 200 | 0.56 (0.25 to 0.91) | 0.002 |
| D | 200 | 0.00 (0.00 to 0.00) | 1.000 |

## Table 3. Balanced for the order of the actions

One value per play: the mean of its per-order means. The last two columns re-average the plays to the real mix of 2026 plays in games not nearly decided, as `results/real_mix_scores.md` does; a bold cell's whole 95% range lies under 1 point.

| Model | System | 200 test plays | Close and clear plays, re-averaged | With the 100 between plays, re-averaged |
|---|---|---|---|---|
| Nimble (Bespoke-Nimble-9B) | B | 2.32 (1.65 to 3.08) | 1.34 (0.99 to 1.70) | 1.86 (1.50 to 2.23) |
| Nimble (Bespoke-Nimble-9B) | C | 1.30 (0.92 to 1.72) | **0.60 (0.47 to 0.74)** | **0.71 (0.60 to 0.83)** |
| Nimble (Bespoke-Nimble-9B) | D | 0.00 (0.00 to 0.00) | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** |
| Qwen3.5-9B, adapter off | B | 2.53 (1.91 to 3.19) | 1.20 (1.00 to 1.40) | 1.58 (1.36 to 1.81) |
| Qwen3.5-9B, adapter off | C | 1.04 (0.75 to 1.35) | **0.60 (0.47 to 0.73)** | **0.73 (0.61 to 0.86)** |
| Qwen3.5-9B, adapter off | D | 0.00 (0.00 to 0.00) | **0.00 (0.00 to 0.01)** | **0.00 (0.00 to 0.01)** |

## Table 4. The same choice in every order

Plays, of the 300, on which the model picks the same action in every order of the actions: both orders of a two-action play, or all three rotations of a three-action play.

| Model | B | C | D |
|---|---|---|---|
| Nimble (Bespoke-Nimble-9B) | 247 of 300 | 233 of 300 | 299 of 300 |
| Qwen3.5-9B, adapter off | 241 of 300 | 183 of 300 | 299 of 300 |

## Table 5. Time, energy, cost and memory

On one NVIDIA L4, rebuilt from the saved records, monitor samples and segments; each figure equals the notebook's `run_info.json`. Cost counts each model's own run time at the rate the notebook's step 1 held. The whole session, model loading included, took 0.66 hours and cost $0.129.

| Model | Prompts | Median seconds per prompt | 90th percentile | Run time, minutes | Energy, Wh | Above idle per decision, Wh | Cost per 1,000 decisions | Peak card memory, MiB |
|---|---|---|---|---|---|---|---|---|
| Nimble (Bespoke-Nimble-9B) | 2,256 | 0.214 | 0.227 | 8.5 | 10.03 | 0.0023 | $0.012 | 18,732 |
| Qwen3.5-9B, adapter off | 2,256 | 0.230 | 0.240 | 9.0 | 9.71 | 0.0020 | $0.013 | 18,732 |

Output tokens, reasoning tokens, the time to the first token and tokens per second do not apply: the helper writes no text and reads one probability per action in one forward pass.
