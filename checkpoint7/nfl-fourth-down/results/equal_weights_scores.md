# The paper's own figures: every play the same, every order, bars of 0.05

Written by `equal_weights/score_equal_weights.py` (study log entries 73 and 81). The method and the decisions behind it are in the script's docstring. Every figure is the win probability given up per play, in percentage points, against nfl4th's best action: the mean over the 100 close, 100 between and 100 clear plays, every play counting the same. Each 95% range and p-value comes from 100,000 redraws of the plays, one at a time within each kind, so each kind keeps its share of the plays. A small model's value on a play is the mean over every order the design asks for; a large model's is its usual-order value.

| This page | Repo letter | Condition name in the replies |
|---|---|---|
| Condition A | B | none |
| Condition B | C | components |
| Condition C | G without labels | risk_no_labels |
| Condition D | B+H | heuristics_b |
| Condition E | C+H | heuristics_c |
| Large Models Baseline 1 | E | none (large models) |
| Large Models Baseline 2 | F | components (large models) |

## The reliability test

Does the model+condition give up less than 1.0 point per play? The p-value is the share of redraws at or above 1.0, with the plus-one correction. One Holm family over the 54 model+conditions; a row passes when its adjusted p-value is under 0.05. 26 of 54 pass. "Plays" counts the plays with a valid reply in every order the row needs (300 at most); for the large models, the usual order.

| Model | Condition | Plays | Figure (95% range) | p before Holm | Adjusted p (Holm over 54) | Under 1.0? |
|---|---|---|---|---|---|---|
| Gemma 3 4B | Condition A | 300 | 1.58 (1.32 to 1.85) | 1.0000 | 1.0000 | no |
| Gemma 3 4B | Condition B | 300 | 1.28 (1.04 to 1.54) | 0.9900 | 1.0000 | no |
| Gemma 3 4B | Condition C | 300 | 0.97 (0.76 to 1.21) | 0.3966 | 1.0000 | no |
| Gemma 3 4B | Condition D | 300 | 2.12 (1.83 to 2.41) | 1.0000 | 1.0000 | no |
| Gemma 3 4B | Condition E | 300 | 2.10 (1.84 to 2.38) | 1.0000 | 1.0000 | no |
| Qwen 2.5 7B | Condition A | 300 | 2.96 (2.65 to 3.28) | 1.0000 | 1.0000 | no |
| Qwen 2.5 7B | Condition B | 300 | 1.26 (1.02 to 1.52) | 0.9834 | 1.0000 | no |
| Qwen 2.5 7B | Condition C | 300 | 0.79 (0.61 to 0.99) | 0.0195 | 0.5468 | no |
| Qwen 2.5 7B | Condition D | 300 | 0.83 (0.63 to 1.06) | 0.0728 | 1.0000 | no |
| Qwen 2.5 7B | Condition E | 300 | 0.51 (0.34 to 0.71) | 0.000040 | 0.0012 | yes |
| Llama 3.1 8B | Condition A | 300 | 2.05 (1.83 to 2.31) | 1.0000 | 1.0000 | no |
| Llama 3.1 8B | Condition B | 300 | 1.23 (1.03 to 1.45) | 0.9872 | 1.0000 | no |
| Llama 3.1 8B | Condition C | 300 | 0.96 (0.77 to 1.18) | 0.3542 | 1.0000 | no |
| Llama 3.1 8B | Condition D | 300 | 1.77 (1.52 to 2.03) | 1.0000 | 1.0000 | no |
| Llama 3.1 8B | Condition E | 300 | 0.89 (0.74 to 1.07) | 0.0955 | 1.0000 | no |
| Ministral 8B | Condition A | 300 | 1.98 (1.73 to 2.24) | 1.0000 | 1.0000 | no |
| Ministral 8B | Condition B | 300 | 0.85 (0.66 to 1.07) | 0.0858 | 1.0000 | no |
| Ministral 8B | Condition C | 300 | 0.31 (0.16 to 0.49) | 0.000010 | 0.0005 | yes |
| Ministral 8B | Condition D | 300 | 1.75 (1.50 to 2.00) | 1.0000 | 1.0000 | no |
| Ministral 8B | Condition E | 300 | 0.98 (0.78 to 1.21) | 0.4278 | 1.0000 | no |
| Qwen3.5-9B, reasoning on | Condition A | 297 | 0.87 (0.70 to 1.05) | 0.0736 | 1.0000 | no |
| Qwen3.5-9B, reasoning on | Condition B | 300 | 0.76 (0.62 to 0.91) | 0.0011 | 0.0310 | yes |
| Qwen3.5-9B, reasoning on | Condition C | 300 | 0.30 (0.15 to 0.48) | 0.000010 | 0.0005 | yes |
| Qwen3.5-9B, reasoning on | Condition D | 300 | 0.24 (0.12 to 0.41) | 0.000010 | 0.0005 | yes |
| Qwen3.5-9B, reasoning on | Condition E | 300 | 0.24 (0.12 to 0.41) | 0.000010 | 0.0005 | yes |
| Granite 4.2 8B | Condition A | 300 | 1.49 (1.29 to 1.70) | 1.0000 | 1.0000 | no |
| Granite 4.2 8B | Condition B | 300 | 0.93 (0.73 to 1.15) | 0.2438 | 1.0000 | no |
| Granite 4.2 8B | Condition C | 300 | 0.30 (0.15 to 0.48) | 0.000010 | 0.0005 | yes |
| Granite 4.2 8B | Condition D | 300 | 0.25 (0.13 to 0.42) | 0.000010 | 0.0005 | yes |
| Granite 4.2 8B | Condition E | 300 | 0.24 (0.13 to 0.41) | 0.000010 | 0.0005 | yes |
| gpt-oss-20b | Condition A | 300 | 1.77 (1.53 to 2.03) | 1.0000 | 1.0000 | no |
| gpt-oss-20b | Condition B | 300 | 1.04 (0.85 to 1.24) | 0.6419 | 1.0000 | no |
| gpt-oss-20b | Condition C | 300 | 0.31 (0.17 to 0.49) | 0.000010 | 0.0005 | yes |
| gpt-oss-20b | Condition D | 300 | 0.27 (0.15 to 0.44) | 0.000010 | 0.0005 | yes |
| gpt-oss-20b | Condition E | 300 | 0.28 (0.16 to 0.45) | 0.000010 | 0.0005 | yes |
| Gemma 4 26B A4B | Condition A | 300 | 0.28 (0.19 to 0.38) | 0.000010 | 0.0005 | yes |
| Gemma 4 26B A4B | Condition B | 300 | 0.25 (0.18 to 0.33) | 0.000010 | 0.0005 | yes |
| Gemma 4 26B A4B | Condition C | 300 | 0.15 (0.10 to 0.21) | 0.000010 | 0.0005 | yes |
| Gemma 4 26B A4B | Condition D | 300 | 0.24 (0.12 to 0.41) | 0.000010 | 0.0005 | yes |
| Gemma 4 26B A4B | Condition E | 300 | 0.24 (0.12 to 0.41) | 0.000010 | 0.0005 | yes |
| Nemotron 3 Nano 30B A3B | Condition A | 300 | 0.97 (0.83 to 1.12) | 0.3591 | 1.0000 | no |
| Nemotron 3 Nano 30B A3B | Condition B | 300 | 1.18 (0.99 to 1.38) | 0.9707 | 1.0000 | no |
| Nemotron 3 Nano 30B A3B | Condition C | 300 | 0.30 (0.15 to 0.48) | 0.000010 | 0.0005 | yes |
| Nemotron 3 Nano 30B A3B | Condition D | 300 | 0.25 (0.13 to 0.42) | 0.000010 | 0.0005 | yes |
| Nemotron 3 Nano 30B A3B | Condition E | 300 | 0.28 (0.16 to 0.44) | 0.000010 | 0.0005 | yes |
| Qwen3.5-9B, reasoning off (control) | Condition A | 300 | 1.16 (0.95 to 1.39) | 0.9216 | 1.0000 | no |
| Qwen3.5-9B, reasoning off (control) | Condition B | 300 | 0.96 (0.75 to 1.19) | 0.3413 | 1.0000 | no |
| Qwen3.5-9B, reasoning off (control) | Condition C | 300 | 0.40 (0.28 to 0.55) | 0.000010 | 0.0005 | yes |
| Qwen3.5-9B, reasoning off (control) | Condition D | 300 | 0.83 (0.65 to 1.04) | 0.0499 | 1.0000 | no |
| Qwen3.5-9B, reasoning off (control) | Condition E | 300 | 0.58 (0.44 to 0.77) | 0.000040 | 0.0012 | yes |
| Claude Opus 5.5 | Large Models Baseline 1 | 300 | 0.15 (0.10 to 0.21) | 0.000010 | 0.0005 | yes |
| Claude Opus 5.5 | Large Models Baseline 2 | 300 | 0.18 (0.11 to 0.25) | 0.000010 | 0.0005 | yes |
| GPT-5.6 Sol | Large Models Baseline 1 | 300 | 0.24 (0.15 to 0.34) | 0.000010 | 0.0005 | yes |
| GPT-5.6 Sol | Large Models Baseline 2 | 300 | 0.26 (0.17 to 0.35) | 0.000010 | 0.0005 | yes |

## H1: small models in Condition B against the large models in Large Models Baseline 2

Each row is the small model's figure minus the large model's, play by play on the plays both have. The non-inferiority test asks whether the small model is worse than the large model by less than 0.25 points per play. It is one-sided: its p-value is the share of redraws at or above +0.25, with the plus-one correction. One Holm family of 20; a row passes when its adjusted p-value is under 0.05. A small model matches the large models only when it passes against both. Matches both: Gemma 4 26B A4B.

| Small model, Condition B | Large model, Baseline 2 | Plays | Difference (95% range) | p before Holm | Adjusted p (Holm over 20) | Worse by less than 0.25? |
|---|---|---|---|---|---|---|
| Gemma 3 4B | Claude Opus 5.5 | 300 | +1.11 (+0.86 to +1.37) | 1.0000 | 1.0000 | no |
| Gemma 3 4B | GPT-5.6 Sol | 300 | +1.03 (+0.77 to +1.30) | 1.0000 | 1.0000 | no |
| Qwen 2.5 7B | Claude Opus 5.5 | 300 | +1.08 (+0.86 to +1.34) | 1.0000 | 1.0000 | no |
| Qwen 2.5 7B | GPT-5.6 Sol | 300 | +1.00 (+0.77 to +1.26) | 1.0000 | 1.0000 | no |
| Llama 3.1 8B | Claude Opus 5.5 | 300 | +1.05 (+0.85 to +1.27) | 1.0000 | 1.0000 | no |
| Llama 3.1 8B | GPT-5.6 Sol | 300 | +0.97 (+0.76 to +1.20) | 1.0000 | 1.0000 | no |
| Ministral 8B | Claude Opus 5.5 | 300 | +0.68 (+0.49 to +0.90) | 1.0000 | 1.0000 | no |
| Ministral 8B | GPT-5.6 Sol | 300 | +0.60 (+0.39 to +0.83) | 0.9998 | 1.0000 | no |
| Qwen3.5-9B, reasoning on | Claude Opus 5.5 | 300 | +0.58 (+0.43 to +0.74) | 1.0000 | 1.0000 | no |
| Qwen3.5-9B, reasoning on | GPT-5.6 Sol | 300 | +0.50 (+0.33 to +0.68) | 0.9981 | 1.0000 | no |
| Granite 4.2 8B | Claude Opus 5.5 | 300 | +0.75 (+0.55 to +0.98) | 1.0000 | 1.0000 | no |
| Granite 4.2 8B | GPT-5.6 Sol | 300 | +0.67 (+0.45 to +0.92) | 1.0000 | 1.0000 | no |
| gpt-oss-20b | Claude Opus 5.5 | 300 | +0.86 (+0.67 to +1.07) | 1.0000 | 1.0000 | no |
| gpt-oss-20b | GPT-5.6 Sol | 300 | +0.78 (+0.57 to +1.01) | 1.0000 | 1.0000 | no |
| Gemma 4 26B A4B | Claude Opus 5.5 | 300 | +0.07 (-0.01 to +0.16) | 0.0001 | 0.0023 | yes |
| Gemma 4 26B A4B | GPT-5.6 Sol | 300 | -0.01 (-0.11 to +0.09) | 0.000010 | 0.0002 | yes |
| Nemotron 3 Nano 30B A3B | Claude Opus 5.5 | 300 | +1.00 (+0.80 to +1.22) | 1.0000 | 1.0000 | no |
| Nemotron 3 Nano 30B A3B | GPT-5.6 Sol | 300 | +0.92 (+0.71 to +1.15) | 1.0000 | 1.0000 | no |
| Qwen3.5-9B, reasoning off (control) | Claude Opus 5.5 | 300 | +0.78 (+0.58 to +1.02) | 1.0000 | 1.0000 | no |
| Qwen3.5-9B, reasoning off (control) | GPT-5.6 Sol | 300 | +0.70 (+0.48 to +0.95) | 1.0000 | 1.0000 | no |

### A check: the large models in Large Models Baseline 1

The same 20 tests, with the small models still in Condition B and the large models in Large Models Baseline 1, the game situation only. The check is not a family of the paper; it asks whether H1's verdicts depend on which baseline the large models answer in. Matches both: Gemma 4 26B A4B.

| Small model, Condition B | Large model, Baseline 1 | Plays | Difference (95% range) | p before Holm | Adjusted p (Holm over 20) | Worse by less than 0.25? |
|---|---|---|---|---|---|---|
| Gemma 3 4B | Claude Opus 5.5 | 300 | +1.13 (+0.88 to +1.39) | 1.0000 | 1.0000 | no |
| Gemma 3 4B | GPT-5.6 Sol | 300 | +1.04 (+0.78 to +1.32) | 1.0000 | 1.0000 | no |
| Qwen 2.5 7B | Claude Opus 5.5 | 300 | +1.11 (+0.87 to +1.37) | 1.0000 | 1.0000 | no |
| Qwen 2.5 7B | GPT-5.6 Sol | 300 | +1.02 (+0.79 to +1.28) | 1.0000 | 1.0000 | no |
| Llama 3.1 8B | Claude Opus 5.5 | 300 | +1.07 (+0.87 to +1.30) | 1.0000 | 1.0000 | no |
| Llama 3.1 8B | GPT-5.6 Sol | 300 | +0.99 (+0.78 to +1.22) | 1.0000 | 1.0000 | no |
| Ministral 8B | Claude Opus 5.5 | 300 | +0.70 (+0.51 to +0.92) | 1.0000 | 1.0000 | no |
| Ministral 8B | GPT-5.6 Sol | 300 | +0.61 (+0.40 to +0.85) | 0.9998 | 1.0000 | no |
| Qwen3.5-9B, reasoning on | Claude Opus 5.5 | 300 | +0.60 (+0.45 to +0.77) | 1.0000 | 1.0000 | no |
| Qwen3.5-9B, reasoning on | GPT-5.6 Sol | 300 | +0.52 (+0.34 to +0.70) | 0.9987 | 1.0000 | no |
| Granite 4.2 8B | Claude Opus 5.5 | 300 | +0.78 (+0.57 to +1.01) | 1.0000 | 1.0000 | no |
| Granite 4.2 8B | GPT-5.6 Sol | 300 | +0.69 (+0.46 to +0.94) | 1.0000 | 1.0000 | no |
| gpt-oss-20b | Claude Opus 5.5 | 300 | +0.89 (+0.69 to +1.10) | 1.0000 | 1.0000 | no |
| gpt-oss-20b | GPT-5.6 Sol | 300 | +0.80 (+0.58 to +1.03) | 1.0000 | 1.0000 | no |
| Gemma 4 26B A4B | Claude Opus 5.5 | 300 | +0.10 (+0.02 to +0.18) | 0.0003 | 0.0055 | yes |
| Gemma 4 26B A4B | GPT-5.6 Sol | 300 | +0.01 (-0.09 to +0.11) | 0.000020 | 0.0004 | yes |
| Nemotron 3 Nano 30B A3B | Claude Opus 5.5 | 300 | +1.03 (+0.83 to +1.24) | 1.0000 | 1.0000 | no |
| Nemotron 3 Nano 30B A3B | GPT-5.6 Sol | 300 | +0.94 (+0.72 to +1.17) | 1.0000 | 1.0000 | no |
| Qwen3.5-9B, reasoning off (control) | Claude Opus 5.5 | 300 | +0.81 (+0.60 to +1.05) | 1.0000 | 1.0000 | no |
| Qwen3.5-9B, reasoning off (control) | GPT-5.6 Sol | 300 | +0.72 (+0.49 to +0.97) | 1.0000 | 1.0000 | no |

## Benchmark rows

Programs that choose an action with no language model. Each has a figure and a 95% range for reference and no statistical test, so no Holm family. nfl4th's best action gives up 0 on every play by definition. The heuristic-rules program follows the six heuristic rules (rules_page/). Expected points alone takes the action with the highest expected points in Condition C's prompt. The gradient-boosted trees were trained on the 2025 season's fourth downs (ml_baseline/); their choices are those of results/trees_table4_choices.csv.

| Program | Plays | Figure (95% range) |
|---|---|---|
| nfl4th's best action | 300 | 0.00 (0.00 to 0.00) |
| Heuristic-rules program | 300 | 0.24 (0.12 to 0.41) |
| Expected points alone | 300 | 0.30 (0.15 to 0.48) |
| Gradient-boosted trees, Condition A's inputs | 300 | 0.08 (0.04 to 0.13) |
| Gradient-boosted trees, Condition B's inputs | 300 | 0.08 (0.05 to 0.13) |
