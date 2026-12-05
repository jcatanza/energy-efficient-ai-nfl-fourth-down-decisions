# The paper's own figures: every play the same, every order, bars of 0.05

Written by `equal_weights/score_equal_weights.py` (study log entries 80 and 81). The method and the decisions behind it are in the script's docstring. Every figure is the win probability given up per play, in percentage points, against nfl4th's best action: the mean over the 150 close, 150 between and 149 clear plays, every play counting the same. Each 95% range and p-value comes from 100,000 redraws of the plays, one at a time within each kind, so each kind keeps its share of the plays. A small model's value on a play is the mean over every order the design asks for; a large model's is its usual-order value.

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

Does the model+condition give up less than 1.0 point per play? The p-value is the share of redraws at or above 1.0, with the plus-one correction. One Holm family over the 54 model+conditions; a row passes when its adjusted p-value is under 0.05. 27 of 54 pass. "Plays" counts the plays with a valid reply in every order the row needs (449 at most); for the large models, the usual order.

| Model | Condition | Plays | Figure (95% range) | p before Holm | Adjusted p (Holm over 54) | Under 1.0? |
|---|---|---|---|---|---|---|
| Gemma 3 4B | Condition A | 449 | 1.44 (1.25 to 1.65) | 1.0000 | 1.0000 | no |
| Gemma 3 4B | Condition B | 449 | 1.15 (0.98 to 1.34) | 0.9540 | 1.0000 | no |
| Gemma 3 4B | Condition C | 449 | 0.86 (0.70 to 1.03) | 0.0537 | 1.0000 | no |
| Gemma 3 4B | Condition D | 449 | 2.06 (1.84 to 2.28) | 1.0000 | 1.0000 | no |
| Gemma 3 4B | Condition E | 449 | 2.06 (1.85 to 2.28) | 1.0000 | 1.0000 | no |
| Qwen 2.5 7B | Condition A | 449 | 3.14 (2.90 to 3.39) | 1.0000 | 1.0000 | no |
| Qwen 2.5 7B | Condition B | 449 | 1.27 (1.08 to 1.48) | 0.9978 | 1.0000 | no |
| Qwen 2.5 7B | Condition C | 449 | 0.72 (0.58 to 0.88) | 0.0004 | 0.0126 | yes |
| Qwen 2.5 7B | Condition D | 449 | 0.83 (0.67 to 1.01) | 0.0331 | 0.8265 | no |
| Qwen 2.5 7B | Condition E | 449 | 0.49 (0.36 to 0.64) | 0.000010 | 0.0005 | yes |
| Llama 3.1 8B | Condition A | 449 | 2.21 (2.02 to 2.42) | 1.0000 | 1.0000 | no |
| Llama 3.1 8B | Condition B | 449 | 1.15 (1.00 to 1.32) | 0.9715 | 1.0000 | no |
| Llama 3.1 8B | Condition C | 449 | 0.93 (0.78 to 1.10) | 0.1989 | 1.0000 | no |
| Llama 3.1 8B | Condition D | 449 | 1.83 (1.63 to 2.04) | 1.0000 | 1.0000 | no |
| Llama 3.1 8B | Condition E | 449 | 0.90 (0.78 to 1.04) | 0.0735 | 1.0000 | no |
| Ministral 8B | Condition A | 449 | 1.90 (1.71 to 2.10) | 1.0000 | 1.0000 | no |
| Ministral 8B | Condition B | 449 | 0.80 (0.66 to 0.96) | 0.0086 | 0.2319 | no |
| Ministral 8B | Condition C | 449 | 0.32 (0.21 to 0.46) | 0.000010 | 0.0005 | yes |
| Ministral 8B | Condition D | 449 | 1.79 (1.59 to 1.99) | 1.0000 | 1.0000 | no |
| Ministral 8B | Condition E | 449 | 1.09 (0.92 to 1.27) | 0.8509 | 1.0000 | no |
| Qwen3.5-9B, reasoning on | Condition A | 445 | 0.90 (0.76 to 1.04) | 0.0797 | 1.0000 | no |
| Qwen3.5-9B, reasoning on | Condition B | 449 | 0.72 (0.61 to 0.83) | 0.000010 | 0.0005 | yes |
| Qwen3.5-9B, reasoning on | Condition C | 449 | 0.32 (0.20 to 0.47) | 0.000010 | 0.0005 | yes |
| Qwen3.5-9B, reasoning on | Condition D | 449 | 0.28 (0.17 to 0.41) | 0.000010 | 0.0005 | yes |
| Qwen3.5-9B, reasoning on | Condition E | 449 | 0.26 (0.16 to 0.39) | 0.000010 | 0.0005 | yes |
| Granite 4.2 8B | Condition A | 449 | 1.48 (1.32 to 1.64) | 1.0000 | 1.0000 | no |
| Granite 4.2 8B | Condition B | 449 | 0.89 (0.75 to 1.06) | 0.0938 | 1.0000 | no |
| Granite 4.2 8B | Condition C | 449 | 0.33 (0.20 to 0.47) | 0.000010 | 0.0005 | yes |
| Granite 4.2 8B | Condition D | 449 | 0.29 (0.18 to 0.42) | 0.000010 | 0.0005 | yes |
| Granite 4.2 8B | Condition E | 449 | 0.27 (0.17 to 0.40) | 0.000010 | 0.0005 | yes |
| gpt-oss-20b | Condition A | 449 | 1.82 (1.62 to 2.02) | 1.0000 | 1.0000 | no |
| gpt-oss-20b | Condition B | 449 | 0.96 (0.82 to 1.10) | 0.2650 | 1.0000 | no |
| gpt-oss-20b | Condition C | 449 | 0.34 (0.21 to 0.48) | 0.000010 | 0.0005 | yes |
| gpt-oss-20b | Condition D | 449 | 0.28 (0.17 to 0.41) | 0.000010 | 0.0005 | yes |
| gpt-oss-20b | Condition E | 449 | 0.30 (0.20 to 0.43) | 0.000010 | 0.0005 | yes |
| Gemma 4 26B A4B | Condition A | 449 | 0.30 (0.22 to 0.39) | 0.000010 | 0.0005 | yes |
| Gemma 4 26B A4B | Condition B | 449 | 0.25 (0.19 to 0.32) | 0.000010 | 0.0005 | yes |
| Gemma 4 26B A4B | Condition C | 449 | 0.19 (0.13 to 0.26) | 0.000010 | 0.0005 | yes |
| Gemma 4 26B A4B | Condition D | 449 | 0.26 (0.16 to 0.40) | 0.000010 | 0.0005 | yes |
| Gemma 4 26B A4B | Condition E | 449 | 0.26 (0.16 to 0.40) | 0.000010 | 0.0005 | yes |
| Nemotron 3 Nano 30B A3B | Condition A | 449 | 0.98 (0.86 to 1.11) | 0.3839 | 1.0000 | no |
| Nemotron 3 Nano 30B A3B | Condition B | 449 | 1.14 (1.00 to 1.30) | 0.9747 | 1.0000 | no |
| Nemotron 3 Nano 30B A3B | Condition C | 449 | 0.32 (0.20 to 0.47) | 0.000010 | 0.0005 | yes |
| Nemotron 3 Nano 30B A3B | Condition D | 449 | 0.27 (0.17 to 0.40) | 0.000010 | 0.0005 | yes |
| Nemotron 3 Nano 30B A3B | Condition E | 449 | 0.30 (0.20 to 0.43) | 0.000010 | 0.0005 | yes |
| Qwen3.5-9B, reasoning off (control) | Condition A | 449 | 1.10 (0.94 to 1.27) | 0.8742 | 1.0000 | no |
| Qwen3.5-9B, reasoning off (control) | Condition B | 449 | 0.87 (0.72 to 1.04) | 0.0617 | 1.0000 | no |
| Qwen3.5-9B, reasoning off (control) | Condition C | 449 | 0.41 (0.31 to 0.53) | 0.000010 | 0.0005 | yes |
| Qwen3.5-9B, reasoning off (control) | Condition D | 449 | 0.84 (0.70 to 1.00) | 0.0255 | 0.6620 | no |
| Qwen3.5-9B, reasoning off (control) | Condition E | 449 | 0.63 (0.51 to 0.78) | 0.000020 | 0.0006 | yes |
| Claude Opus 5.5 | Large Models Baseline 1 | 449 | 0.16 (0.11 to 0.21) | 0.000010 | 0.0005 | yes |
| Claude Opus 5.5 | Large Models Baseline 2 | 449 | 0.16 (0.11 to 0.22) | 0.000010 | 0.0005 | yes |
| GPT-5.6 Sol | Large Models Baseline 1 | 449 | 0.31 (0.21 to 0.42) | 0.000010 | 0.0005 | yes |
| GPT-5.6 Sol | Large Models Baseline 2 | 449 | 0.30 (0.21 to 0.40) | 0.000010 | 0.0005 | yes |

## H1: small models in Condition B against the large models in Large Models Baseline 2

Each row is the small model's figure minus the large model's, play by play on the plays both have. The non-inferiority test asks whether the small model is worse than the large model by less than 0.25 points per play. It is one-sided: its p-value is the share of redraws at or above +0.25, with the plus-one correction. One Holm family of 20; a row passes when its adjusted p-value is under 0.05. A small model matches the large models only when it passes against both. Matches both: Gemma 4 26B A4B.

| Small model, Condition B | Large model, Baseline 2 | Plays | Difference (95% range) | p before Holm | Adjusted p (Holm over 20) | Worse by less than 0.25? |
|---|---|---|---|---|---|---|
| Gemma 3 4B | Claude Opus 5.5 | 449 | +0.99 (+0.81 to +1.18) | 1.0000 | 1.0000 | no |
| Gemma 3 4B | GPT-5.6 Sol | 449 | +0.85 (+0.64 to +1.07) | 1.0000 | 1.0000 | no |
| Qwen 2.5 7B | Claude Opus 5.5 | 449 | +1.11 (+0.93 to +1.31) | 1.0000 | 1.0000 | no |
| Qwen 2.5 7B | GPT-5.6 Sol | 449 | +0.97 (+0.79 to +1.17) | 1.0000 | 1.0000 | no |
| Llama 3.1 8B | Claude Opus 5.5 | 449 | +0.99 (+0.83 to +1.16) | 1.0000 | 1.0000 | no |
| Llama 3.1 8B | GPT-5.6 Sol | 449 | +0.85 (+0.67 to +1.04) | 1.0000 | 1.0000 | no |
| Ministral 8B | Claude Opus 5.5 | 449 | +0.64 (+0.50 to +0.80) | 1.0000 | 1.0000 | no |
| Ministral 8B | GPT-5.6 Sol | 449 | +0.50 (+0.33 to +0.68) | 0.9989 | 1.0000 | no |
| Qwen3.5-9B, reasoning on | Claude Opus 5.5 | 449 | +0.56 (+0.44 to +0.68) | 1.0000 | 1.0000 | no |
| Qwen3.5-9B, reasoning on | GPT-5.6 Sol | 449 | +0.42 (+0.27 to +0.57) | 0.9848 | 1.0000 | no |
| Granite 4.2 8B | Claude Opus 5.5 | 449 | +0.73 (+0.58 to +0.90) | 1.0000 | 1.0000 | no |
| Granite 4.2 8B | GPT-5.6 Sol | 449 | +0.59 (+0.41 to +0.79) | 0.9999 | 1.0000 | no |
| gpt-oss-20b | Claude Opus 5.5 | 449 | +0.79 (+0.65 to +0.95) | 1.0000 | 1.0000 | no |
| gpt-oss-20b | GPT-5.6 Sol | 449 | +0.65 (+0.48 to +0.83) | 1.0000 | 1.0000 | no |
| Gemma 4 26B A4B | Claude Opus 5.5 | 449 | +0.09 (+0.02 to +0.16) | 0.000030 | 0.0006 | yes |
| Gemma 4 26B A4B | GPT-5.6 Sol | 449 | -0.05 (-0.16 to +0.05) | 0.000010 | 0.0002 | yes |
| Nemotron 3 Nano 30B A3B | Claude Opus 5.5 | 449 | +0.98 (+0.83 to +1.15) | 1.0000 | 1.0000 | no |
| Nemotron 3 Nano 30B A3B | GPT-5.6 Sol | 449 | +0.84 (+0.65 to +1.03) | 1.0000 | 1.0000 | no |
| Qwen3.5-9B, reasoning off (control) | Claude Opus 5.5 | 449 | +0.71 (+0.55 to +0.88) | 1.0000 | 1.0000 | no |
| Qwen3.5-9B, reasoning off (control) | GPT-5.6 Sol | 449 | +0.57 (+0.39 to +0.76) | 0.9998 | 1.0000 | no |

### A check: the large models in Large Models Baseline 1

The same 20 tests, with the small models still in Condition B and the large models in Large Models Baseline 1, the game situation only. The check is not a family of the paper; it asks whether H1's verdicts depend on which baseline the large models answer in. Matches both: Gemma 4 26B A4B.

| Small model, Condition B | Large model, Baseline 1 | Plays | Difference (95% range) | p before Holm | Adjusted p (Holm over 20) | Worse by less than 0.25? |
|---|---|---|---|---|---|---|
| Gemma 3 4B | Claude Opus 5.5 | 449 | +1.00 (+0.81 to +1.19) | 1.0000 | 1.0000 | no |
| Gemma 3 4B | GPT-5.6 Sol | 449 | +0.85 (+0.62 to +1.07) | 1.0000 | 1.0000 | no |
| Qwen 2.5 7B | Claude Opus 5.5 | 449 | +1.11 (+0.92 to +1.32) | 1.0000 | 1.0000 | no |
| Qwen 2.5 7B | GPT-5.6 Sol | 449 | +0.96 (+0.77 to +1.17) | 1.0000 | 1.0000 | no |
| Llama 3.1 8B | Claude Opus 5.5 | 449 | +0.99 (+0.83 to +1.17) | 1.0000 | 1.0000 | no |
| Llama 3.1 8B | GPT-5.6 Sol | 449 | +0.84 (+0.65 to +1.04) | 1.0000 | 1.0000 | no |
| Ministral 8B | Claude Opus 5.5 | 449 | +0.64 (+0.50 to +0.81) | 1.0000 | 1.0000 | no |
| Ministral 8B | GPT-5.6 Sol | 449 | +0.49 (+0.31 to +0.68) | 0.9964 | 1.0000 | no |
| Qwen3.5-9B, reasoning on | Claude Opus 5.5 | 449 | +0.56 (+0.44 to +0.68) | 1.0000 | 1.0000 | no |
| Qwen3.5-9B, reasoning on | GPT-5.6 Sol | 449 | +0.41 (+0.25 to +0.57) | 0.9730 | 1.0000 | no |
| Granite 4.2 8B | Claude Opus 5.5 | 449 | +0.74 (+0.58 to +0.90) | 1.0000 | 1.0000 | no |
| Granite 4.2 8B | GPT-5.6 Sol | 449 | +0.59 (+0.39 to +0.78) | 0.9997 | 1.0000 | no |
| gpt-oss-20b | Claude Opus 5.5 | 449 | +0.80 (+0.65 to +0.95) | 1.0000 | 1.0000 | no |
| gpt-oss-20b | GPT-5.6 Sol | 449 | +0.65 (+0.46 to +0.83) | 1.0000 | 1.0000 | no |
| Gemma 4 26B A4B | Claude Opus 5.5 | 449 | +0.09 (+0.03 to +0.17) | 0.000050 | 0.0009 | yes |
| Gemma 4 26B A4B | GPT-5.6 Sol | 449 | -0.06 (-0.18 to +0.05) | 0.000010 | 0.0002 | yes |
| Nemotron 3 Nano 30B A3B | Claude Opus 5.5 | 449 | +0.98 (+0.83 to +1.15) | 1.0000 | 1.0000 | no |
| Nemotron 3 Nano 30B A3B | GPT-5.6 Sol | 449 | +0.83 (+0.64 to +1.03) | 1.0000 | 1.0000 | no |
| Qwen3.5-9B, reasoning off (control) | Claude Opus 5.5 | 449 | +0.71 (+0.55 to +0.89) | 1.0000 | 1.0000 | no |
| Qwen3.5-9B, reasoning off (control) | GPT-5.6 Sol | 449 | +0.56 (+0.37 to +0.76) | 0.9996 | 1.0000 | no |

## Benchmark rows

Programs that choose an action with no language model. Each has a figure and a 95% range for reference and no statistical test, so no Holm family. nfl4th's best action gives up 0 on every play by definition. The heuristic-rules program follows the six heuristic rules (rules_page/). Expected points alone takes the action with the highest expected points in Condition C's prompt. The gradient-boosted trees were trained on the 2025 season's fourth downs (ml_baseline/); their choices are those of results/trees_table4_choices.csv.

| Program | Plays | Figure (95% range) |
|---|---|---|
| nfl4th's best action | 449 | 0.00 (0.00 to 0.00) |
| Heuristic-rules program | 449 | 0.26 (0.16 to 0.40) |
| Expected points alone | 449 | 0.32 (0.20 to 0.46) |
| Gradient-boosted trees, Condition A's inputs | 449 | 0.07 (0.05 to 0.11) |
| Gradient-boosted trees, Condition B's inputs | 449 | 0.08 (0.05 to 0.11) |
