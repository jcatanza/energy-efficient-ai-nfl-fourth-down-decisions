# System G: reliability, G against C, and G against expected points alone

Written by `real_mix/score_system_g.py`; the method is in its opening comment. Each cell is the win probability given up, in percentage points, re-averaged to the real mix of 2026 plays; lower is better.

The replies are in the `results/trial_g_*.jsonl` files. In a file name, "200" marks the 200 test plays and "between" the 100 between plays, so a "200" file and its "between" file together cover all 300 plays. A name ending in `_qwen_colab` holds Qwen 2.5 7B's replies from Colab, and one ending in `_qwen` holds Qwen3.5-9B's, with its reasoning on and off.

System G is a separate experiment, so its tests are counted apart from Table 4's 34 model+systems (Joseph Catanzarite, 17 November 2026). Each of the three tables below answers its own question, so each has its own Holm count. Every G row is in, so no test enters a count at p = 1.

## Table 1. Is each model reliable in system G?

A bold cell's whole 95% range lies under 1.0 point. The Holm count holds 10 tests: one G row for each model in systems B to D. A row is reliable when its adjusted p-value is under 0.025. The last row, expected points alone, is a benchmark that tests no hypothesis: it gives its figure and range for reference, with no test (Joseph Catanzarite, 22 November 2026).

| Model | C, as in Table 4 (95% range) | G, every order (95% range) | Plays left out in G | Passes before Holm (p) | Reliable after Holm over 10, at worst (adjusted p) | Valid G replies that take the top expected points |
|---|---|---|---|---|---|---|
| Gemma 3 4B | **0.79 (0.67 to 0.92)** | **0.61 (0.51 to 0.72)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 1,792 of 2,256 (79.4%) |
| Qwen 2.5 7B | 0.91 (0.74 to 1.07) | **0.72 (0.60 to 0.85)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 1,775 of 2,255 (78.7%) |
| Llama 3.1 8B | **0.84 (0.73 to 0.95)** | **0.82 (0.71 to 0.94)** | 0 | yes (p = 0.001) | yes (p = 0.001) | 1,655 of 2,240 (73.9%) |
| Ministral 8B | **0.55 (0.47 to 0.63)** | **0.28 (0.21 to 0.35)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,078 of 2,256 (92.1%) |
| Qwen3.5-9B, reasoning on | **0.58 (0.49 to 0.68)** | **0.22 (0.17 to 0.28)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,148 of 2,226 (96.5%) |
| Granite 4.2 8B | **0.68 (0.57 to 0.80)** | **0.20 (0.14 to 0.26)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,239 of 2,255 (99.3%) |
| gpt-oss-20b | **0.68 (0.58 to 0.77)** | **0.30 (0.24 to 0.36)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,052 of 2,215 (92.6%) |
| Gemma 4 26B A4B | **0.22 (0.16 to 0.28)** | **0.17 (0.12 to 0.22)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,140 of 2,251 (95.1%) |
| Nemotron 3 Nano 30B A3B | 0.89 (0.75 to 1.03) | **0.19 (0.14 to 0.26)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,228 of 2,250 (99.0%) |
| Qwen3.5-9B, reasoning off (control) | **0.55 (0.46 to 0.66)** | **0.28 (0.22 to 0.35)** | 0 | yes (p < 0.001) | yes (p < 0.001) | 2,001 of 2,245 (89.1%) |
| Expected points alone (no model) | - | _0.18 (0.12 to 0.25)_ | 0 | - | - | - |

Expected points alone uses no model: it takes the action with the highest expected points on each of the 300 plays. That action is nfl4th's best action on 262 of them. The last column counts, over every order, the valid G replies that chose that same action.

One Holm count over Table 4's 34 tests and these 10, 44 in all, would change no verdict.

## Table 2. Does system G improve on system C?

Each difference is a play's G value minus its C value, on the plays both have, re-averaged like the figures above. A negative difference means G gives up less than C. The p-value is two-sided and comes from the same redraws as the range. The Holm count holds 10 tests, one for each model, and a difference is beyond luck when its adjusted p-value is under 0.05.

| Model | G minus C (95% range) | Before Holm (p) | Beyond luck after Holm over 10, at worst (adjusted p) |
|---|---|---|---|
| Gemma 3 4B | -0.18 (-0.28 to -0.09) | p < 0.001 | yes (p < 0.002) |
| Qwen 2.5 7B | -0.18 (-0.30 to -0.07) | p = 0.001 | yes (p = 0.004) |
| Llama 3.1 8B | -0.01 (-0.11 to +0.07) | p = 0.770 | no (p = 0.770) |
| Ministral 8B | -0.27 (-0.35 to -0.18) | p < 0.001 | yes (p < 0.002) |
| Qwen3.5-9B, reasoning on | -0.36 (-0.47 to -0.26) | p < 0.001 | yes (p < 0.002) |
| Granite 4.2 8B | -0.49 (-0.61 to -0.37) | p < 0.001 | yes (p < 0.002) |
| gpt-oss-20b | -0.38 (-0.47 to -0.29) | p < 0.001 | yes (p < 0.002) |
| Gemma 4 26B A4B | -0.05 (-0.11 to +0.00) | p = 0.072 | no (p = 0.144) |
| Nemotron 3 Nano 30B A3B | -0.69 (-0.84 to -0.55) | p < 0.001 | yes (p < 0.002) |
| Qwen3.5-9B, reasoning off (control) | -0.27 (-0.35 to -0.19) | p < 0.001 | yes (p < 0.002) |

## Table 3. Does each model in system G match expected points alone?

Each difference is a play's G value minus the value of expected points alone on that play. A positive difference means the model gives up more than expected points alone, so it loses part of the help in its prompt. The test and the Holm count are as in Table 2.

| Model | G minus expected points alone (95% range) | Before Holm (p) | Beyond luck after Holm over 10, at worst (adjusted p) |
|---|---|---|---|
| Gemma 3 4B | +0.43 (+0.32 to +0.54) | p < 0.001 | yes (p < 0.002) |
| Qwen 2.5 7B | +0.54 (+0.42 to +0.67) | p < 0.001 | yes (p < 0.002) |
| Llama 3.1 8B | +0.64 (+0.52 to +0.77) | p < 0.001 | yes (p < 0.002) |
| Ministral 8B | +0.10 (+0.04 to +0.16) | p < 0.001 | yes (p < 0.002) |
| Qwen3.5-9B, reasoning on | +0.04 (+0.02 to +0.07) | p = 0.002 | yes (p = 0.007) |
| Granite 4.2 8B | +0.02 (+0.00 to +0.03) | p = 0.008 | yes (p = 0.025) |
| gpt-oss-20b | +0.12 (+0.08 to +0.16) | p < 0.001 | yes (p < 0.002) |
| Gemma 4 26B A4B | -0.01 (-0.06 to +0.03) | p = 0.550 | no (p = 0.550) |
| Nemotron 3 Nano 30B A3B | +0.01 (+0.00 to +0.03) | p = 0.031 | no (p = 0.063) |
| Qwen3.5-9B, reasoning off (control) | +0.10 (+0.04 to +0.17) | p = 0.001 | yes (p = 0.006) |
