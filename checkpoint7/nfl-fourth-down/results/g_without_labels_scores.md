# System G without its risk labels: reliability, and what the expected points and the labels each add

Written by `real_mix/score_g_no_labels.py`; the method is in its opening comment. Each cell is the win probability given up, in percentage points, re-averaged to the real mix of 2026 plays; lower is better.

"G without labels" gives a model system G's prompt with its two risk-label lines left out: system C's prompt plus the expected points of each action. So G's change from C splits in two. G without labels minus C is the part the expected points give, and G minus G without labels is the part the two labels give (Joseph Catanzarite, 25 November 2026).

The replies are in the `results/g_no_labels/trial_g_no_labels_*.jsonl` files, named as system G's files are: "200" marks the 200 test plays and "between" the 100 between plays, a name ending in `_qwen_colab` holds Qwen 2.5 7B's replies from Colab, and one ending in `_qwen` holds Qwen3.5-9B's, with its reasoning on and off. C's and G's replies are those `real_mix/score_system_g.py` reads.

Each of the three tables below answers its own question, so each has its own Holm count of 10 tests, one for each model. Every row is in, so no test enters a count at p = 1.

## Table 1. Is each model reliable in G without labels?

A bold cell's whole 95% range lies under 1.0 point. A row is reliable when its adjusted one-sided p-value is under 0.025. The C and G columns are there for comparison; their tests are on Table 4's page and on system G's page.

| Model | C, as in Table 4 (95% range) | G without labels, every order (95% range) | G, every order (95% range) | Plays left out | Passes before Holm (p) | Reliable after Holm over 10, at worst (adjusted p) | Valid replies that take the top expected points |
|---|---|---|---|---|---|---|---|
| Gemma 3 4B | **0.79 (0.67 to 0.92)** | **0.55 (0.46 to 0.65)** | **0.61 (0.51 to 0.72)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 1,854 of 2,255 (82.2%) |
| Qwen 2.5 7B | 0.91 (0.74 to 1.07) | **0.51 (0.40 to 0.63)** | **0.72 (0.60 to 0.85)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 1,994 of 2,256 (88.4%) |
| Llama 3.1 8B | **0.84 (0.73 to 0.95)** | **0.63 (0.54 to 0.72)** | **0.82 (0.71 to 0.94)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 1,737 of 2,234 (77.8%) |
| Ministral 8B | **0.55 (0.47 to 0.63)** | **0.21 (0.15 to 0.28)** | **0.28 (0.21 to 0.35)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,177 of 2,256 (96.5%) |
| Qwen3.5-9B, reasoning on | **0.58 (0.49 to 0.68)** | **0.18 (0.12 to 0.25)** | **0.22 (0.17 to 0.28)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,211 of 2,213 (99.9%) |
| Granite 4.2 8B | **0.68 (0.57 to 0.80)** | **0.19 (0.13 to 0.25)** | **0.20 (0.14 to 0.26)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,252 of 2,256 (99.8%) |
| gpt-oss-20b | **0.68 (0.58 to 0.77)** | **0.19 (0.13 to 0.26)** | **0.30 (0.24 to 0.36)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,240 of 2,253 (99.4%) |
| Gemma 4 26B A4B | **0.22 (0.16 to 0.28)** | **0.14 (0.09 to 0.20)** | **0.17 (0.12 to 0.22)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,207 of 2,255 (97.9%) |
| Nemotron 3 Nano 30B A3B | 0.89 (0.75 to 1.03) | **0.19 (0.13 to 0.25)** | **0.19 (0.14 to 0.26)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,251 of 2,253 (99.9%) |
| Qwen3.5-9B, reasoning off (control) | **0.55 (0.46 to 0.66)** | **0.25 (0.20 to 0.31)** | **0.28 (0.22 to 0.35)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,025 of 2,248 (90.1%) |

The last column counts, over every order, the valid replies in G without labels that chose the action with the highest expected points in the prompt.

## Table 2. Do the expected points help?

Each difference is a play's value in G without labels minus its value in C, on the plays both have, re-averaged like the figures above. A negative difference means the expected points help. The p-value is two-sided and comes from the same redraws as the range, and a difference is beyond luck when its adjusted p-value is under 0.05.

| Model | G without labels minus C (95% range) | Before Holm (p) | Beyond luck after Holm over 10, at worst (adjusted p) |
|---|---|---|---|
| Gemma 3 4B | -0.24 (-0.34 to -0.16) | p < 0.001 | yes (p < 0.002) |
| Qwen 2.5 7B | -0.40 (-0.55 to -0.25) | p < 0.001 | yes (p < 0.002) |
| Llama 3.1 8B | -0.21 (-0.30 to -0.13) | p < 0.001 | yes (p < 0.002) |
| Ministral 8B | -0.34 (-0.41 to -0.26) | p < 0.001 | yes (p < 0.002) |
| Qwen3.5-9B, reasoning on | -0.40 (-0.51 to -0.29) | p < 0.001 | yes (p < 0.002) |
| Granite 4.2 8B | -0.50 (-0.62 to -0.38) | p < 0.001 | yes (p < 0.002) |
| gpt-oss-20b | -0.49 (-0.59 to -0.38) | p < 0.001 | yes (p < 0.002) |
| Gemma 4 26B A4B | -0.08 (-0.14 to -0.01) | p = 0.020 | yes (p = 0.020) |
| Nemotron 3 Nano 30B A3B | -0.70 (-0.85 to -0.56) | p < 0.001 | yes (p < 0.002) |
| Qwen3.5-9B, reasoning off (control) | -0.30 (-0.39 to -0.23) | p < 0.001 | yes (p < 0.002) |

## Table 3. Do the two risk labels help?

Each difference is a play's value in G minus its value in G without labels. A negative difference means the two risk labels help. The test and the Holm count are as in Table 2.

| Model | G minus G without labels (95% range) | Before Holm (p) | Beyond luck after Holm over 10, at worst (adjusted p) |
|---|---|---|---|
| Gemma 3 4B | +0.06 (+0.00 to +0.13) | p = 0.041 | no (p = 0.206) |
| Qwen 2.5 7B | +0.21 (+0.10 to +0.33) | p < 0.001 | yes (p < 0.002) |
| Llama 3.1 8B | +0.19 (+0.11 to +0.28) | p < 0.001 | yes (p < 0.002) |
| Ministral 8B | +0.07 (+0.02 to +0.13) | p = 0.011 | no (p = 0.064) |
| Qwen3.5-9B, reasoning on | +0.04 (+0.02 to +0.06) | p = 0.003 | yes (p = 0.018) |
| Granite 4.2 8B | +0.01 (-0.01 to +0.03) | p = 0.218 | no (p = 0.435) |
| gpt-oss-20b | +0.11 (+0.07 to +0.14) | p < 0.001 | yes (p < 0.002) |
| Gemma 4 26B A4B | +0.02 (-0.01 to +0.05) | p = 0.131 | no (p = 0.394) |
| Nemotron 3 Nano 30B A3B | +0.01 (-0.00 to +0.02) | p = 0.219 | no (p = 0.435) |
| Qwen3.5-9B, reasoning off (control) | +0.03 (-0.00 to +0.07) | p = 0.065 | no (p = 0.260) |
