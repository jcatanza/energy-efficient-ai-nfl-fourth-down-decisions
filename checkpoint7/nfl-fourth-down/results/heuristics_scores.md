# The heuristics trials: reliability, and the heuristics against B, C and System H

Written by `real_mix/score_heuristics.py`; the method is in its opening comment. Each cell is the win probability given up, in percentage points, re-averaged to the real mix of 2026 plays; lower is better.

The replies are in the `results/trial_heuristics_*.jsonl` files. In a file name, "200" marks the 200 test plays and "between" the 100 between plays, so a "200" file and its "between" file together cover all 300 plays. A name ending in `_qwen_colab` holds Qwen 2.5 7B's replies from Colab, and one ending in `_qwen35_reasoning_colab` holds Qwen3.5-9B's, with its reasoning on, from Colab.

The plan of 17 November 2026 fixed the five questions below before the runs. It named nine models and left out Qwen3.5-9B with its reasoning on, which ran later, on 22 November. Each question now has its own Holm count of 10 tests, one for each model of systems B to D. Every model is in, so no test enters a count at p = 1.

System H, a benchmark that tests no hypothesis, gives up _0.22 (0.13 to 0.32)_ on the same 300 plays, for reference, with no test.

## Question 1. Is each model reliable in "B plus the heuristics"?

A bold cell's whole 95% range lies under 1.0 point. A row is reliable when its adjusted p-value is under 0.025. The last column counts, over every order, the valid replies that chose the action System H takes on that play.

| Model | B, as in Table 4 (95% range) | B plus the heuristics, every order (95% range) | Plays left out | Passes before Holm (p) | Reliable after Holm over 10, at worst (adjusted p) | Valid replies that take System H's action |
|---|---|---|---|---|---|---|
| Gemma 3 4B | 0.95 (0.80 to 1.11) | 1.36 (1.17 to 1.54) | 0 | no (p = 1.000) | no (p = 1.000) | 905 of 2,256 (40.1%) |
| Qwen 2.5 7B | 2.57 (2.40 to 2.76) | **0.74 (0.58 to 0.91)** | 0 | yes (p = 0.002) | yes (p = 0.007) | 1,552 of 2,256 (68.8%) |
| Llama 3.1 8B | 1.77 (1.61 to 1.94) | 1.35 (1.16 to 1.55) | 0 | no (p = 1.000) | no (p = 1.000) | 1,236 of 2,250 (54.9%) |
| Ministral 8B | 1.34 (1.18 to 1.50) | 1.21 (1.04 to 1.38) | 0 | no (p = 0.992) | no (p = 1.000) | 1,044 of 2,255 (46.3%) |
| Qwen3.5-9B, reasoning on | **0.73 (0.61 to 0.85)** | **0.21 (0.13 to 0.31)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,211 of 2,224 (99.4%) |
| Granite 4.2 8B | 1.05 (0.91 to 1.19) | **0.23 (0.14 to 0.32)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,243 of 2,252 (99.6%) |
| gpt-oss-20b | 1.57 (1.33 to 1.81) | **0.25 (0.16 to 0.35)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,230 of 2,253 (99.0%) |
| Gemma 4 26B A4B | **0.27 (0.20 to 0.35)** | **0.22 (0.13 to 0.32)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,248 of 2,248 (100.0%) |
| Nemotron 3 Nano 30B A3B | 0.84 (0.70 to 1.00) | **0.23 (0.14 to 0.32)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,231 of 2,256 (98.9%) |
| Qwen3.5-9B, reasoning off (control) | 0.91 (0.75 to 1.08) | **0.68 (0.53 to 0.85)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 1,633 of 2,248 (72.6%) |

## Question 2. Do the heuristics help in system B?

Each difference is a play's value in "B plus the heuristics" minus its value in B, on the plays both have, re-averaged like the figures above. A negative difference means the heuristics help. The p-value is two-sided and comes from the same redraws as the range. The Holm count holds 10 tests, one for each model, and a difference is beyond luck when its adjusted p-value is under 0.05.

| Model | B plus the heuristics minus B (95% range) | Before Holm (p) | Beyond luck after Holm over 10, at worst (adjusted p) |
|---|---|---|---|
| Gemma 3 4B | +0.41 (+0.26 to +0.56) | p < 0.001 | yes (p < 0.002) |
| Qwen 2.5 7B | -1.84 (-2.02 to -1.65) | p < 0.001 | yes (p < 0.002) |
| Llama 3.1 8B | -0.42 (-0.64 to -0.20) | p < 0.001 | yes (p < 0.002) |
| Ministral 8B | -0.13 (-0.22 to -0.04) | p = 0.003 | yes (p = 0.009) |
| Qwen3.5-9B, reasoning on | -0.52 (-0.65 to -0.38) | p < 0.001 | yes (p < 0.002) |
| Granite 4.2 8B | -0.82 (-1.00 to -0.65) | p < 0.001 | yes (p < 0.002) |
| gpt-oss-20b | -1.32 (-1.57 to -1.08) | p < 0.001 | yes (p < 0.002) |
| Gemma 4 26B A4B | -0.05 (-0.13 to +0.03) | p = 0.218 | no (p = 0.218) |
| Nemotron 3 Nano 30B A3B | -0.62 (-0.80 to -0.44) | p < 0.001 | yes (p < 0.002) |
| Qwen3.5-9B, reasoning off (control) | -0.23 (-0.39 to -0.07) | p = 0.006 | yes (p = 0.012) |

## Question 3. Does each model in "B plus the heuristics" match System H?

Each difference is a play's value in "B plus the heuristics" minus System H's value on that play. The model and System H then have the same information. A positive difference means the model gives up more than System H. The test and the Holm count are as in question 2. A difference that is not beyond luck does not by itself show that the two are the same; its range shows how close they are.

| Model | B plus the heuristics minus System H (95% range) | Before Holm (p) | Beyond luck after Holm over 10, at worst (adjusted p) |
|---|---|---|---|
| Gemma 3 4B | +1.14 (+0.92 to +1.35) | p < 0.001 | yes (p < 0.002) |
| Qwen 2.5 7B | +0.52 (+0.34 to +0.70) | p < 0.001 | yes (p < 0.002) |
| Llama 3.1 8B | +1.13 (+0.92 to +1.35) | p < 0.001 | yes (p < 0.002) |
| Ministral 8B | +0.99 (+0.79 to +1.19) | p < 0.001 | yes (p < 0.002) |
| Qwen3.5-9B, reasoning on | -0.01 (-0.03 to +0.00) | p = 0.169 | no (p = 0.675) |
| Granite 4.2 8B | +0.00 (-0.01 to +0.02) | p = 0.537 | no (p = 1.000) |
| gpt-oss-20b | +0.03 (+0.01 to +0.06) | p = 0.008 | yes (p = 0.042) |
| Gemma 4 26B A4B | +0.00 (-0.00 to +0.00) | p = 0.785 | no (p = 1.000) |
| Nemotron 3 Nano 30B A3B | +0.00 (-0.01 to +0.02) | p = 0.410 | no (p = 1.000) |
| Qwen3.5-9B, reasoning off (control) | +0.46 (+0.31 to +0.62) | p < 0.001 | yes (p < 0.002) |

## Question 4. Is each model reliable in "C plus the heuristics"?

As in question 1, with system C's prompt, which also holds the success probabilities.

| Model | C, as in Table 4 (95% range) | C plus the heuristics, every order (95% range) | Plays left out | Passes before Holm (p) | Reliable after Holm over 10, at worst (adjusted p) | Valid replies that take System H's action |
|---|---|---|---|---|---|---|
| Gemma 3 4B | **0.79 (0.67 to 0.92)** | 1.37 (1.19 to 1.56) | 0 | no (p = 1.000) | no (p = 1.000) | 927 of 2,256 (41.1%) |
| Qwen 2.5 7B | 0.91 (0.74 to 1.07) | **0.38 (0.28 to 0.48)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 1,814 of 2,256 (80.4%) |
| Llama 3.1 8B | **0.84 (0.73 to 0.95)** | **0.66 (0.55 to 0.78)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 1,602 of 2,253 (71.1%) |
| Ministral 8B | **0.55 (0.47 to 0.63)** | **0.77 (0.63 to 0.92)** | 0 | yes (p = 0.002) | yes (p = 0.003) | 1,462 of 2,256 (64.8%) |
| Qwen3.5-9B, reasoning on | **0.58 (0.49 to 0.68)** | **0.22 (0.13 to 0.32)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,226 of 2,233 (99.7%) |
| Granite 4.2 8B | **0.68 (0.57 to 0.80)** | **0.22 (0.14 to 0.33)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,238 of 2,253 (99.3%) |
| gpt-oss-20b | **0.68 (0.58 to 0.77)** | **0.24 (0.16 to 0.35)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,213 of 2,250 (98.4%) |
| Gemma 4 26B A4B | **0.22 (0.16 to 0.28)** | **0.22 (0.13 to 0.32)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,252 of 2,252 (100.0%) |
| Nemotron 3 Nano 30B A3B | 0.89 (0.75 to 1.03) | **0.25 (0.16 to 0.35)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,215 of 2,256 (98.2%) |
| Qwen3.5-9B, reasoning off (control) | **0.55 (0.46 to 0.66)** | **0.43 (0.33 to 0.54)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 1,709 of 2,234 (76.5%) |

## Question 5. Do the heuristics help in system C?

Each difference is a play's value in "C plus the heuristics" minus its value in C. A negative difference means the heuristics help. The test and the Holm count are as in question 2. This trial gets no comparison with System H, because a model in it has the success probabilities, which System H lacks.

| Model | C plus the heuristics minus C (95% range) | Before Holm (p) | Beyond luck after Holm over 10, at worst (adjusted p) |
|---|---|---|---|
| Gemma 3 4B | +0.58 (+0.39 to +0.76) | p < 0.001 | yes (p < 0.002) |
| Qwen 2.5 7B | -0.53 (-0.71 to -0.34) | p < 0.001 | yes (p < 0.002) |
| Llama 3.1 8B | -0.18 (-0.33 to -0.02) | p = 0.028 | no (p = 0.085) |
| Ministral 8B | +0.22 (+0.08 to +0.37) | p = 0.002 | yes (p = 0.009) |
| Qwen3.5-9B, reasoning on | -0.37 (-0.49 to -0.24) | p < 0.001 | yes (p < 0.002) |
| Granite 4.2 8B | -0.46 (-0.58 to -0.33) | p < 0.001 | yes (p < 0.002) |
| gpt-oss-20b | -0.43 (-0.55 to -0.32) | p < 0.001 | yes (p < 0.002) |
| Gemma 4 26B A4B | +0.00 (-0.07 to +0.08) | p = 0.999 | no (p = 0.999) |
| Nemotron 3 Nano 30B A3B | -0.64 (-0.80 to -0.47) | p < 0.001 | yes (p < 0.002) |
| Qwen3.5-9B, reasoning off (control) | -0.12 (-0.23 to -0.01) | p = 0.032 | no (p = 0.085) |
