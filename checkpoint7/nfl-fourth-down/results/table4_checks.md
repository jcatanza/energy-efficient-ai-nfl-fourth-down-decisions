# The checks behind Table 4

Written by `real_mix/table4_checks.py`; the method is in its opening comment. It reads the same records and makes the same redraws as `real_mix/score_real_mix.py`, so each figure equals the one in `results/real_mix_scores.md`. Each figure is the win probability given up per play, in percentage points, re-averaged with the between plays. A bold figure passes the reliability test before the Holm adjustment: its whole 95% range lies under 1.0 point.

## 1. The games behind the two sets of plays

| What it counts | Number |
|---|---|
| Test plays | 200 |
| Between plays | 100 |
| Games that give test plays | 93 |
| Games that give between plays | 68 |
| Games that give plays to both sets | 55 |
| Games in all: the games a redraw draws, with replacement, for a figure with a value in every game | 106 |

The games in all are 93 + 68 - 55 = 106, because the games that give plays to both sets count once.

## 2. The redraws behind each row of Table 4

Each row gives Table 4's figure and how many redraws fall at or above 1.0 point. That count over the redraws kept is the p-value before the Holm adjustment; Table 4 gives the adjusted value. When no redraw reaches it, the p-value is not 0 but under 1 over the redraws kept. System H is a benchmark that tests no hypothesis: its row counts its redraws for reference, with no test and no p-value (study log entry 64).

| Model | System | Orders asked | Figure (95% range) | Redraws at or above 1.0 | p-value before Holm |
|---|---|---|---|---|---|
| Gemma 3 4B | B | every order | 0.95 (0.80 to 1.11) | 2,510 of 10,000 | 0.2510 |
| Gemma 3 4B | C | every order | **0.79 (0.67 to 0.92)** | 2 of 10,000 | 0.0002 |
| Gemma 3 4B | D | every order | 1.29 (1.09 to 1.50) | 9,975 of 10,000 | 0.9975 |
| Qwen 2.5 7B | B | every order | 2.57 (2.40 to 2.76) | 10,000 of 10,000 | 1.0000 |
| Qwen 2.5 7B | C | every order | 0.91 (0.74 to 1.07) | 1,244 of 10,000 | 0.1244 |
| Qwen 2.5 7B | D | every order | **0.68 (0.57 to 0.79)** | 0 of 10,000 | under 0.0001 |
| Llama 3.1 8B | B | every order | 1.77 (1.61 to 1.94) | 10,000 of 10,000 | 1.0000 |
| Llama 3.1 8B | C | every order | **0.84 (0.73 to 0.95)** | 28 of 10,000 | 0.0028 |
| Llama 3.1 8B | D | every order | 2.33 (2.18 to 2.49) | 10,000 of 10,000 | 1.0000 |
| Ministral 8B | B | every order | 1.34 (1.18 to 1.50) | 9,999 of 10,000 | 0.9999 |
| Ministral 8B | C | every order | **0.55 (0.47 to 0.63)** | 0 of 10,000 | under 0.0001 |
| Ministral 8B | D | every order | **0.19 (0.14 to 0.23)** | 0 of 10,000 | under 0.0001 |
| Qwen3.5-9B, reasoning on | B | every order | **0.73 (0.61 to 0.85)** | 0 of 10,000 | under 0.0001 |
| Qwen3.5-9B, reasoning on | C | every order | **0.58 (0.49 to 0.68)** | 0 of 10,000 | under 0.0001 |
| Qwen3.5-9B, reasoning on | D | every order | **0.00 (0.00 to 0.00)** | 0 of 10,000 | under 0.0001 |
| Granite 4.2 8B | B | every order | 1.05 (0.91 to 1.19) | 7,404 of 10,000 | 0.7404 |
| Granite 4.2 8B | C | every order | **0.68 (0.57 to 0.80)** | 0 of 10,000 | under 0.0001 |
| Granite 4.2 8B | D | every order | **0.00 (0.00 to 0.00)** | 0 of 10,000 | under 0.0001 |
| gpt-oss-20b | B | every order | 1.57 (1.33 to 1.81) | 10,000 of 10,000 | 1.0000 |
| gpt-oss-20b | C | every order | **0.68 (0.58 to 0.77)** | 0 of 10,000 | under 0.0001 |
| gpt-oss-20b | D | every order | **0.00 (0.00 to 0.00)** | 0 of 10,000 | under 0.0001 |
| Gemma 4 26B A4B | B | every order | **0.27 (0.20 to 0.35)** | 0 of 10,000 | under 0.0001 |
| Gemma 4 26B A4B | C | every order | **0.22 (0.16 to 0.28)** | 0 of 10,000 | under 0.0001 |
| Gemma 4 26B A4B | D | every order | **0.00 (0.00 to 0.00)** | 0 of 10,000 | under 0.0001 |
| Nemotron 3 Nano 30B A3B | B | every order | 0.84 (0.70 to 1.00) | 281 of 10,000 | 0.0281 |
| Nemotron 3 Nano 30B A3B | C | every order | 0.89 (0.75 to 1.03) | 594 of 10,000 | 0.0594 |
| Nemotron 3 Nano 30B A3B | D | every order | **0.00 (0.00 to 0.00)** | 0 of 10,000 | under 0.0001 |
| Qwen3.5-9B, reasoning off (control) | B | every order | 0.91 (0.75 to 1.08) | 1,493 of 10,000 | 0.1493 |
| Qwen3.5-9B, reasoning off (control) | C | every order | **0.55 (0.46 to 0.66)** | 0 of 10,000 | under 0.0001 |
| Qwen3.5-9B, reasoning off (control) | D | every order | **0.03 (0.01 to 0.04)** | 0 of 10,000 | under 0.0001 |
| Claude Opus 5.5 | E | usual order only | **0.16 (0.10 to 0.23)** | 0 of 10,000 | under 0.0001 |
| Claude Opus 5.5 | F | usual order only | **0.16 (0.11 to 0.23)** | 0 of 10,000 | under 0.0001 |
| GPT-5.6 Sol | E | usual order only | **0.25 (0.17 to 0.34)** | 0 of 10,000 | under 0.0001 |
| GPT-5.6 Sol | F | usual order only | **0.28 (0.19 to 0.37)** | 0 of 10,000 | under 0.0001 |
| System H | H | no model: one value per play | _0.22 (0.13 to 0.32)_ | 0 of 10,000 | - |

## 3. How much balancing for order changes each figure

Each change is the figure balanced for order minus the usual-order figure, for the 30 model+systems that answered every order. Both figures are re-averaged with the between plays. A change under 0.005 either way counts as none.

| What it counts | Value |
|---|---|
| Model+systems with every order | 30 |
| Smallest change | -0.64 |
| Median change | 0.00 |
| Mean change | +0.04 |
| Largest change | +1.03 |
| Figures raised by balancing | 9 |
| Figures lowered by balancing | 14 |
| Verdicts before Holm that differ (range wholly under 1.0 or not) | 4 |

Every model+system with every order, largest change first. A star marks a verdict that differs.

| Model | System | Usual order (95% range) | Balanced for order (95% range) | Change |
|---|---|---|---|---|
| Llama 3.1 8B | D | 1.30 (1.13 to 1.47) | 2.33 (2.18 to 2.49) | +1.03 |
| Qwen 2.5 7B | B | 1.66 (1.38 to 1.96) | 2.57 (2.40 to 2.76) | +0.91 |
| Qwen3.5-9B, reasoning off (control) | B | 1.55 (1.19 to 1.93) | 0.91 (0.75 to 1.08) | -0.64 |
| Qwen 2.5 7B | D | 1.19 (1.02 to 1.35) | **0.68 (0.57 to 0.79)** | -0.51 * |
| Llama 3.1 8B | B | 1.32 (1.11 to 1.53) | 1.77 (1.61 to 1.94) | +0.45 |
| Gemma 3 4B | D | 0.95 (0.78 to 1.13) | 1.29 (1.09 to 1.50) | +0.34 |
| Qwen 2.5 7B | C | **0.63 (0.46 to 0.81)** | 0.91 (0.74 to 1.07) | +0.28 * |
| Llama 3.1 8B | C | **0.59 (0.47 to 0.72)** | **0.84 (0.73 to 0.95)** | +0.24 |
| Granite 4.2 8B | B | 1.27 (1.09 to 1.45) | 1.05 (0.91 to 1.19) | -0.22 |
| Granite 4.2 8B | C | 0.89 (0.73 to 1.05) | **0.68 (0.57 to 0.80)** | -0.21 * |
| Gemma 3 4B | C | 0.96 (0.80 to 1.14) | **0.79 (0.67 to 0.92)** | -0.17 * |
| Ministral 8B | D | **0.34 (0.25 to 0.43)** | **0.19 (0.14 to 0.23)** | -0.15 |
| Nemotron 3 Nano 30B A3B | C | 1.02 (0.87 to 1.18) | 0.89 (0.75 to 1.03) | -0.13 |
| Nemotron 3 Nano 30B A3B | B | 0.97 (0.80 to 1.16) | 0.84 (0.70 to 1.00) | -0.13 |
| Ministral 8B | B | 1.47 (1.28 to 1.65) | 1.34 (1.18 to 1.50) | -0.13 |
| Qwen3.5-9B, reasoning off (control) | C | **0.44 (0.35 to 0.54)** | **0.55 (0.46 to 0.66)** | +0.11 |
| Ministral 8B | C | **0.45 (0.35 to 0.56)** | **0.55 (0.47 to 0.63)** | +0.10 |
| gpt-oss-20b | B | 1.64 (1.33 to 1.98) | 1.57 (1.33 to 1.81) | -0.08 |
| Qwen3.5-9B, reasoning on | B | **0.67 (0.52 to 0.85)** | **0.73 (0.61 to 0.85)** | +0.05 |
| Gemma 4 26B A4B | B | **0.30 (0.21 to 0.39)** | **0.27 (0.20 to 0.35)** | -0.03 |
| gpt-oss-20b | C | **0.70 (0.60 to 0.80)** | **0.68 (0.58 to 0.77)** | -0.02 |
| Gemma 4 26B A4B | C | **0.23 (0.16 to 0.30)** | **0.22 (0.16 to 0.28)** | -0.01 |
| Qwen3.5-9B, reasoning on | C | **0.59 (0.47 to 0.72)** | **0.58 (0.49 to 0.68)** | -0.01 |
| Qwen3.5-9B, reasoning off (control) | D | **0.03 (0.01 to 0.05)** | **0.03 (0.01 to 0.04)** | 0.00 |
| Qwen3.5-9B, reasoning on | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 |
| Gemma 3 4B | B | 0.95 (0.79 to 1.10) | 0.95 (0.80 to 1.11) | 0.00 |
| Gemma 4 26B A4B | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 |
| Granite 4.2 8B | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 |
| Nemotron 3 Nano 30B A3B | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 |
| gpt-oss-20b | D | **0.00 (0.00 to 0.00)** | **0.00 (0.00 to 0.00)** | 0.00 |
