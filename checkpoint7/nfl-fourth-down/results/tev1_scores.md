# Tev1 and its base models on the 2026 plays

Written by `colab/score_tev1.py`; the method is in its opening comment. Each figure is the win probability given up, in percentage points; lower is better. Each 95% range redraws whole games. A model is reliable in a system when the share of redraws at or above the critical value of 1.0 point is under 0.025.

Tev1 4B and Tev1 0.8B are Together AI's decision models, full retrainings of Qwen3.5-4B and Qwen3.5-0.8B. Like Nimble, they write no reply here: one forward pass gives each option's letter a probability, and the most probable letter is the choice.

Every one of the 9,024 prompts gave a valid choice, and on every prompt each model's most probable next token was an option letter. On 288 prompts, two actions tied for the highest probability, and on 288 of those the choice is the tied action the prompt lists first. The figures balanced for order (Table 4) cancel that.

## Table 1. The 200 test plays, usual order of the actions

One value per play: each prompt runs once. The p-value of the reliability test is Holm-adjusted over these 12 results.

| Model | System | Valid | Given up (95% range) | Reliable (Holm-adjusted p) | Best action picked |
|---|---|---|---|---|---|
| Tev1 4B | B | 200 | 2.57 (1.98 to 3.18) | no (1.000) | 42% |
| Tev1 4B | C | 200 | 0.75 (0.47 to 1.11) | no (0.608) | 72% |
| Tev1 4B | D | 200 | 0.00 (0.00 to 0.00) | yes (<0.001) | 100% |
| Qwen3.5-4B, its base model | B | 200 | 2.58 (1.98 to 3.20) | no (1.000) | 46% |
| Qwen3.5-4B, its base model | C | 200 | 0.67 (0.38 to 1.02) | no (0.294) | 74% |
| Qwen3.5-4B, its base model | D | 200 | 0.00 (0.00 to 0.00) | yes (<0.001) | 100% |
| Tev1 0.8B | B | 200 | 2.57 (1.98 to 3.18) | no (1.000) | 42% |
| Tev1 0.8B | C | 200 | 2.55 (1.96 to 3.16) | no (1.000) | 43% |
| Tev1 0.8B | D | 200 | 0.49 (0.31 to 0.69) | yes (<0.001) | 77% |
| Qwen3.5-0.8B, its base model | B | 200 | 2.65 (2.13 to 3.18) | no (1.000) | 40% |
| Qwen3.5-0.8B, its base model | C | 200 | 2.56 (2.07 to 3.07) | no (1.000) | 41% |
| Qwen3.5-0.8B, its base model | D | 200 | 1.24 (0.88 to 1.64) | no (1.000) | 66% |

## Table 2. The actions each model picks, 200 test plays, usual order

Prompts on which the model picks each action. The rule "always try for a first down" gives up 2.57 points on these plays.

| Model | System | Try for a first down | Field goal | Punt |
|---|---|---|---|---|
| Tev1 4B | B | 200 | 0 | 0 |
| Tev1 4B | C | 83 | 80 | 37 |
| Tev1 4B | D | 86 | 53 | 61 |
| Qwen3.5-4B, its base model | B | 178 | 21 | 1 |
| Qwen3.5-4B, its base model | C | 115 | 45 | 40 |
| Qwen3.5-4B, its base model | D | 85 | 53 | 62 |
| Tev1 0.8B | B | 200 | 0 | 0 |
| Tev1 0.8B | C | 199 | 1 | 0 |
| Tev1 0.8B | D | 131 | 28 | 41 |
| Qwen3.5-0.8B, its base model | B | 95 | 105 | 0 |
| Qwen3.5-0.8B, its base model | C | 90 | 110 | 0 |
| Qwen3.5-0.8B, its base model | D | 19 | 102 | 79 |

With only the game situation (system B), Tev1 4B and Tev1 0.8B try for a first down on all 200 plays, so the figure in Table 1 is the figure of the rule.

## Table 3. Each Tev1 model minus its base model, paired by play

A negative difference means the Tev1 model gives up less. Two-sided p-values, Holm-adjusted over the 6 differences.

| Tev1 model | System | Plays | Difference (95% range) | Holm-adjusted p |
|---|---|---|---|---|
| Tev1 4B | B | 200 | -0.00 (-0.29 to 0.25) | 1.000 |
| Tev1 4B | C | 200 | 0.08 (-0.12 to 0.29) | 1.000 |
| Tev1 4B | D | 200 | 0.00 (0.00 to 0.00) | 1.000 |
| Tev1 0.8B | B | 200 | -0.07 (-0.66 to 0.53) | 1.000 |
| Tev1 0.8B | C | 200 | -0.01 (-0.63 to 0.63) | 1.000 |
| Tev1 0.8B | D | 200 | -0.75 (-1.16 to -0.34) | <0.001 |

## Table 4. Balanced for the order of the actions

One value per play: the mean of its per-order means. The last two columns re-average the plays to the real mix of 2026 plays in games not nearly decided, as `results/real_mix_scores.md` does; a bold cell's whole 95% range lies under 1 point.

| Model | System | 200 test plays | Close and clear plays, re-averaged | With the 100 between plays, re-averaged |
|---|---|---|---|---|
| Tev1 4B | B | 2.77 (2.13 to 3.43) | 1.31 (1.12 to 1.51) | 1.65 (1.44 to 1.87) |
| Tev1 4B | C | 0.94 (0.65 to 1.26) | **0.54 (0.41 to 0.68)** | **0.70 (0.58 to 0.83)** |
| Tev1 4B | D | 0.07 (0.02 to 0.12) | **0.07 (0.03 to 0.11)** | **0.07 (0.04 to 0.11)** |
| Qwen3.5-4B, its base model | B | 3.23 (2.78 to 3.70) | 2.29 (2.05 to 2.52) | 2.51 (2.32 to 2.70) |
| Qwen3.5-4B, its base model | C | 0.94 (0.68 to 1.23) | **0.52 (0.42 to 0.62)** | **0.59 (0.51 to 0.68)** |
| Qwen3.5-4B, its base model | D | 0.00 (0.00 to 0.00) | **0.00 (0.00 to 0.00)** | **0.01 (0.00 to 0.02)** |
| Tev1 0.8B | B | 2.66 (2.02 to 3.34) | 1.18 (0.98 to 1.38) | 1.47 (1.28 to 1.67) |
| Tev1 0.8B | C | 2.49 (2.01 to 3.00) | 1.13 (0.97 to 1.31) | 1.44 (1.27 to 1.61) |
| Tev1 0.8B | D | 0.82 (0.62 to 1.03) | **0.52 (0.41 to 0.63)** | **0.78 (0.66 to 0.91)** |
| Qwen3.5-0.8B, its base model | B | 2.60 (2.13 to 3.09) | 1.23 (1.05 to 1.42) | 1.57 (1.40 to 1.74) |
| Qwen3.5-0.8B, its base model | C | 2.57 (2.11 to 3.03) | 1.19 (1.02 to 1.35) | 1.49 (1.33 to 1.66) |
| Qwen3.5-0.8B, its base model | D | 2.05 (1.73 to 2.37) | 0.93 (0.83 to 1.04) | 1.17 (1.07 to 1.27) |

## Table 5. The same choice in every order

Plays, of the 300, on which the model picks the same action in every order of the actions: both orders of a two-action play, or all three rotations of a three-action play.

| Model | B | C | D |
|---|---|---|---|
| Tev1 4B | 217 of 300 | 233 of 300 | 279 of 300 |
| Qwen3.5-4B, its base model | 51 of 300 | 146 of 300 | 298 of 300 |
| Tev1 0.8B | 296 of 300 | 173 of 300 | 184 of 300 |
| Qwen3.5-0.8B, its base model | 140 of 300 | 135 of 300 | 25 of 300 |

## Table 6. Time, energy, cost and memory

On one NVIDIA L4, rebuilt from the saved records, monitor samples and segments; each figure equals the notebook's `run_info.json`. Cost counts each model's own run time at the rate the notebook's step 1 held. The whole session, model loading included, took 0.50 hours and cost $0.098.

| Model | Prompts | Median seconds per prompt | 90th percentile | Run time, minutes | Energy, Wh | Above idle per decision, Wh | Cost per 1,000 decisions | Peak card memory, MiB |
|---|---|---|---|---|---|---|---|---|
| Tev1 4B | 2,256 | 0.138 | 0.141 | 5.3 | 6.35 | 0.0016 | $0.008 | 10,546 |
| Qwen3.5-4B, its base model | 2,256 | 0.137 | 0.141 | 5.3 | 6.35 | 0.0016 | $0.008 | 10,024 |
| Tev1 0.8B | 2,256 | 0.099 | 0.102 | 3.9 | 3.44 | 0.0007 | $0.006 | 2,914 |
| Qwen3.5-0.8B, its base model | 2,256 | 0.099 | 0.101 | 3.9 | 3.44 | 0.0007 | $0.006 | 2,914 |

Output tokens, reasoning tokens, the time to the first token and tokens per second do not apply: the script writes no text and reads one probability per option in one forward pass.
