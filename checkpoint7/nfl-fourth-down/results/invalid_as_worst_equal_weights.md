# Invalid replies scored as the worst action, under the paper's design

Written by `equal_weights/invalid_as_worst_check.py` (study log entries 74 and 81); the method is in its docstring. Each figure is the win probability given up per play, in percentage points, every play counting the same (each kind one third in H2, as in Lu's files), and every order for the small models. Each family uses 100,000 play-by-play redraws and a bar of 0.05 after Holm.

Behind the 54 model+conditions lie 116,400 replies; 577 of them are invalid (0.50%): 344 empty, 233 malformed (not JSON). The paper leaves them out. Here each invalid reply scores first what its play's worst offered action gives up, then the mean over its offered actions (a random action).

H2's p-values computed here from the valid replies differ from Lu's published ones by at most 3.2e-13.

| Family | Statistical tests | Pass, valid replies only | Pass, invalid as worst | Verdicts that change | Pass, invalid as a random action | Verdicts that change |
|---|---|---|---|---|---|---|
| Reliability test | 54 | 26 | 25 | 1 | 25 | 1 |
| H1 (non-inferiority against each large model) | 20 | 2 | 2 | 0 | 2 | 0 |
| H2 (Lu's 40 comparisons against Condition A) | 40 | 30 | 31 | 1 | 30 | 0 |

H1, invalid as the worst action: matches both large models: Gemma 4 26B A4B.
H1, invalid as a random action: matches both large models: Gemma 4 26B A4B.

Tests whose verdict changes under either score:

| Family | Test | Valid only (95% range) | Adjusted p | Invalid as worst | Adjusted p | Invalid as a random action | Adjusted p |
|---|---|---|---|---|---|---|---|
| Reliability test | Qwen3.5-9B, reasoning on, Condition B | 0.76 (0.62 to 0.91) | 0.0310 | 0.88 (0.74 to 1.04) | 1.0000 | 0.80 (0.67 to 0.95) | 0.1636 |
| H2 (Lu's 40 comparisons against Condition A) | Qwen3.5-9B, reasoning on, Condition B minus A | -0.11 (-0.30 to +0.08) | 1.0000 | -0.39 (-0.59 to -0.18) | 0.0048 | -0.22 (-0.39 to -0.03) | 0.1994 |

## The reliability test, row by row

"Plays" counts the plays with a value: valid replies only, then with invalid replies scored. "Under 1.0" gives the verdict after Holm over 54: valid only / invalid as worst / invalid as a random action.

| Model | Condition | Valid replies | Plays | Valid only (95% range) | Invalid as worst (95% range) | Invalid as a random action (95% range) | Under 1.0 |
|---|---|---|---|---|---|---|---|
| Gemma 3 4B | Condition A | 2,256 of 2,256 (100.0%) | 300 / 300 | 1.58 (1.32 to 1.85) | 1.58 (1.32 to 1.85) | 1.58 (1.32 to 1.85) | no / no / no |
| Gemma 3 4B | Condition B | 2,255 of 2,256 (100.0%) | 300 / 300 | 1.28 (1.04 to 1.54) | 1.29 (1.05 to 1.55) | 1.29 (1.05 to 1.54) | no / no / no |
| Gemma 3 4B | Condition C | 2,255 of 2,256 (100.0%) | 300 / 300 | 0.97 (0.76 to 1.21) | 0.98 (0.76 to 1.22) | 0.98 (0.76 to 1.21) | no / no / no |
| Gemma 3 4B | Condition D | 2,256 of 2,256 (100.0%) | 300 / 300 | 2.12 (1.83 to 2.41) | 2.12 (1.83 to 2.41) | 2.12 (1.83 to 2.41) | no / no / no |
| Gemma 3 4B | Condition E | 2,256 of 2,256 (100.0%) | 300 / 300 | 2.10 (1.84 to 2.38) | 2.10 (1.84 to 2.38) | 2.10 (1.84 to 2.38) | no / no / no |
| Qwen 2.5 7B | Condition A | 2,256 of 2,256 (100.0%) | 300 / 300 | 2.96 (2.65 to 3.28) | 2.96 (2.65 to 3.28) | 2.96 (2.65 to 3.28) | no / no / no |
| Qwen 2.5 7B | Condition B | 2,255 of 2,256 (100.0%) | 300 / 300 | 1.26 (1.02 to 1.52) | 1.26 (1.02 to 1.53) | 1.26 (1.02 to 1.53) | no / no / no |
| Qwen 2.5 7B | Condition C | 2,256 of 2,256 (100.0%) | 300 / 300 | 0.79 (0.61 to 0.99) | 0.79 (0.61 to 0.99) | 0.79 (0.61 to 0.99) | no / no / no |
| Qwen 2.5 7B | Condition D | 2,256 of 2,256 (100.0%) | 300 / 300 | 0.83 (0.63 to 1.06) | 0.83 (0.63 to 1.06) | 0.83 (0.63 to 1.06) | no / no / no |
| Qwen 2.5 7B | Condition E | 2,256 of 2,256 (100.0%) | 300 / 300 | 0.51 (0.34 to 0.71) | 0.51 (0.34 to 0.71) | 0.51 (0.34 to 0.71) | yes / yes / yes |
| Llama 3.1 8B | Condition A | 2,219 of 2,256 (98.4%) | 300 / 300 | 2.05 (1.83 to 2.31) | 2.14 (1.92 to 2.40) | 2.08 (1.86 to 2.34) | no / no / no |
| Llama 3.1 8B | Condition B | 2,219 of 2,256 (98.4%) | 300 / 300 | 1.23 (1.03 to 1.45) | 1.31 (1.10 to 1.53) | 1.25 (1.06 to 1.47) | no / no / no |
| Llama 3.1 8B | Condition C | 2,234 of 2,256 (99.0%) | 300 / 300 | 0.96 (0.77 to 1.18) | 1.04 (0.84 to 1.26) | 0.99 (0.80 to 1.21) | no / no / no |
| Llama 3.1 8B | Condition D | 2,250 of 2,256 (99.7%) | 300 / 300 | 1.77 (1.52 to 2.03) | 1.78 (1.53 to 2.04) | 1.77 (1.52 to 2.03) | no / no / no |
| Llama 3.1 8B | Condition E | 2,253 of 2,256 (99.9%) | 300 / 300 | 0.89 (0.74 to 1.07) | 0.89 (0.74 to 1.07) | 0.89 (0.74 to 1.07) | no / no / no |
| Ministral 8B | Condition A | 2,256 of 2,256 (100.0%) | 300 / 300 | 1.98 (1.73 to 2.24) | 1.98 (1.73 to 2.24) | 1.98 (1.73 to 2.24) | no / no / no |
| Ministral 8B | Condition B | 2,255 of 2,256 (100.0%) | 300 / 300 | 0.85 (0.66 to 1.07) | 0.85 (0.66 to 1.07) | 0.85 (0.66 to 1.07) | no / no / no |
| Ministral 8B | Condition C | 2,256 of 2,256 (100.0%) | 300 / 300 | 0.31 (0.16 to 0.49) | 0.31 (0.16 to 0.49) | 0.31 (0.16 to 0.49) | yes / yes / yes |
| Ministral 8B | Condition D | 2,255 of 2,256 (100.0%) | 300 / 300 | 1.75 (1.50 to 2.00) | 1.75 (1.51 to 2.00) | 1.75 (1.50 to 2.00) | no / no / no |
| Ministral 8B | Condition E | 2,256 of 2,256 (100.0%) | 300 / 300 | 0.98 (0.78 to 1.21) | 0.98 (0.78 to 1.21) | 0.98 (0.78 to 1.21) | no / no / no |
| Qwen3.5-9B, reasoning on | Condition A | 2,081 of 2,256 (92.2%) | 297 / 300 | 0.87 (0.70 to 1.05) | 1.27 (1.08 to 1.47) | 1.02 (0.86 to 1.20) | no / no / no |
| Qwen3.5-9B, reasoning on | Condition B | 2,204 of 2,256 (97.7%) | 300 / 300 | 0.76 (0.62 to 0.91) | 0.88 (0.74 to 1.04) | 0.80 (0.67 to 0.95) | yes / no / no |
| Qwen3.5-9B, reasoning on | Condition C | 2,213 of 2,256 (98.1%) | 300 / 300 | 0.30 (0.15 to 0.48) | 0.42 (0.27 to 0.61) | 0.35 (0.21 to 0.53) | yes / yes / yes |
| Qwen3.5-9B, reasoning on | Condition D | 2,224 of 2,256 (98.6%) | 300 / 300 | 0.24 (0.12 to 0.41) | 0.34 (0.21 to 0.51) | 0.29 (0.17 to 0.46) | yes / yes / yes |
| Qwen3.5-9B, reasoning on | Condition E | 2,233 of 2,256 (99.0%) | 300 / 300 | 0.24 (0.12 to 0.41) | 0.31 (0.18 to 0.48) | 0.27 (0.15 to 0.44) | yes / yes / yes |
| Granite 4.2 8B | Condition A | 2,255 of 2,256 (100.0%) | 300 / 300 | 1.49 (1.29 to 1.70) | 1.49 (1.29 to 1.70) | 1.49 (1.29 to 1.70) | no / no / no |
| Granite 4.2 8B | Condition B | 2,256 of 2,256 (100.0%) | 300 / 300 | 0.93 (0.73 to 1.15) | 0.93 (0.73 to 1.15) | 0.93 (0.73 to 1.15) | no / no / no |
| Granite 4.2 8B | Condition C | 2,256 of 2,256 (100.0%) | 300 / 300 | 0.30 (0.15 to 0.48) | 0.30 (0.15 to 0.48) | 0.30 (0.15 to 0.48) | yes / yes / yes |
| Granite 4.2 8B | Condition D | 2,252 of 2,256 (99.8%) | 300 / 300 | 0.25 (0.13 to 0.42) | 0.26 (0.14 to 0.43) | 0.26 (0.14 to 0.43) | yes / yes / yes |
| Granite 4.2 8B | Condition E | 2,253 of 2,256 (99.9%) | 300 / 300 | 0.24 (0.13 to 0.41) | 0.26 (0.14 to 0.42) | 0.25 (0.14 to 0.42) | yes / yes / yes |
| gpt-oss-20b | Condition A | 2,252 of 2,256 (99.8%) | 300 / 300 | 1.77 (1.53 to 2.03) | 1.78 (1.54 to 2.04) | 1.78 (1.54 to 2.03) | no / no / no |
| gpt-oss-20b | Condition B | 2,252 of 2,256 (99.8%) | 300 / 300 | 1.04 (0.85 to 1.24) | 1.04 (0.86 to 1.24) | 1.04 (0.86 to 1.24) | no / no / no |
| gpt-oss-20b | Condition C | 2,253 of 2,256 (99.9%) | 300 / 300 | 0.31 (0.17 to 0.49) | 0.32 (0.17 to 0.50) | 0.31 (0.17 to 0.50) | yes / yes / yes |
| gpt-oss-20b | Condition D | 2,253 of 2,256 (99.9%) | 300 / 300 | 0.27 (0.15 to 0.44) | 0.27 (0.15 to 0.45) | 0.27 (0.15 to 0.44) | yes / yes / yes |
| gpt-oss-20b | Condition E | 2,250 of 2,256 (99.7%) | 300 / 300 | 0.28 (0.16 to 0.45) | 0.29 (0.17 to 0.46) | 0.29 (0.17 to 0.46) | yes / yes / yes |
| Gemma 4 26B A4B | Condition A | 2,255 of 2,256 (100.0%) | 300 / 300 | 0.28 (0.19 to 0.38) | 0.28 (0.19 to 0.38) | 0.28 (0.19 to 0.38) | yes / yes / yes |
| Gemma 4 26B A4B | Condition B | 2,256 of 2,256 (100.0%) | 300 / 300 | 0.25 (0.18 to 0.33) | 0.25 (0.18 to 0.33) | 0.25 (0.18 to 0.33) | yes / yes / yes |
| Gemma 4 26B A4B | Condition C | 2,255 of 2,256 (100.0%) | 300 / 300 | 0.15 (0.10 to 0.21) | 0.16 (0.10 to 0.22) | 0.15 (0.10 to 0.22) | yes / yes / yes |
| Gemma 4 26B A4B | Condition D | 2,248 of 2,256 (99.6%) | 300 / 300 | 0.24 (0.12 to 0.41) | 0.27 (0.15 to 0.44) | 0.26 (0.14 to 0.43) | yes / yes / yes |
| Gemma 4 26B A4B | Condition E | 2,252 of 2,256 (99.8%) | 300 / 300 | 0.24 (0.12 to 0.41) | 0.26 (0.14 to 0.43) | 0.25 (0.13 to 0.42) | yes / yes / yes |
| Nemotron 3 Nano 30B A3B | Condition A | 2,255 of 2,256 (100.0%) | 300 / 300 | 0.97 (0.83 to 1.12) | 0.98 (0.83 to 1.12) | 0.98 (0.83 to 1.12) | no / no / no |
| Nemotron 3 Nano 30B A3B | Condition B | 2,253 of 2,256 (99.9%) | 300 / 300 | 1.18 (0.99 to 1.38) | 1.18 (1.00 to 1.38) | 1.18 (1.00 to 1.38) | no / no / no |
| Nemotron 3 Nano 30B A3B | Condition C | 2,253 of 2,256 (99.9%) | 300 / 300 | 0.30 (0.15 to 0.48) | 0.30 (0.16 to 0.49) | 0.30 (0.16 to 0.48) | yes / yes / yes |
| Nemotron 3 Nano 30B A3B | Condition D | 2,256 of 2,256 (100.0%) | 300 / 300 | 0.25 (0.13 to 0.42) | 0.25 (0.13 to 0.42) | 0.25 (0.13 to 0.42) | yes / yes / yes |
| Nemotron 3 Nano 30B A3B | Condition E | 2,256 of 2,256 (100.0%) | 300 / 300 | 0.28 (0.16 to 0.44) | 0.28 (0.16 to 0.44) | 0.28 (0.16 to 0.44) | yes / yes / yes |
| Qwen3.5-9B, reasoning off (control) | Condition A | 2,233 of 2,256 (99.0%) | 300 / 300 | 1.16 (0.95 to 1.39) | 1.22 (1.01 to 1.45) | 1.18 (0.97 to 1.41) | no / no / no |
| Qwen3.5-9B, reasoning off (control) | Condition B | 2,224 of 2,256 (98.6%) | 300 / 300 | 0.96 (0.75 to 1.19) | 1.05 (0.85 to 1.29) | 1.00 (0.80 to 1.24) | no / no / no |
| Qwen3.5-9B, reasoning off (control) | Condition C | 2,248 of 2,256 (99.6%) | 300 / 300 | 0.40 (0.28 to 0.55) | 0.42 (0.30 to 0.58) | 0.41 (0.29 to 0.56) | yes / yes / yes |
| Qwen3.5-9B, reasoning off (control) | Condition D | 2,248 of 2,256 (99.6%) | 300 / 300 | 0.83 (0.65 to 1.04) | 0.86 (0.68 to 1.06) | 0.84 (0.66 to 1.05) | no / no / no |
| Qwen3.5-9B, reasoning off (control) | Condition E | 2,234 of 2,256 (99.0%) | 300 / 300 | 0.58 (0.44 to 0.77) | 0.66 (0.51 to 0.84) | 0.62 (0.47 to 0.80) | yes / yes / yes |
| Claude Opus 5.5 | Large Models Baseline 1 | 900 of 900 (100.0%) | 300 / 300 | 0.15 (0.10 to 0.21) | 0.15 (0.10 to 0.21) | 0.15 (0.10 to 0.21) | yes / yes / yes |
| Claude Opus 5.5 | Large Models Baseline 2 | 900 of 900 (100.0%) | 300 / 300 | 0.18 (0.11 to 0.25) | 0.18 (0.11 to 0.25) | 0.18 (0.11 to 0.25) | yes / yes / yes |
| GPT-5.6 Sol | Large Models Baseline 1 | 900 of 900 (100.0%) | 300 / 300 | 0.24 (0.15 to 0.34) | 0.24 (0.15 to 0.34) | 0.24 (0.15 to 0.34) | yes / yes / yes |
| GPT-5.6 Sol | Large Models Baseline 2 | 900 of 900 (100.0%) | 300 / 300 | 0.26 (0.17 to 0.35) | 0.26 (0.17 to 0.35) | 0.26 (0.17 to 0.35) | yes / yes / yes |

The worst-action score is a bound for the reliability test: a verdict that survives it survives any milder score for invalid replies. In H1 and H2 a score moves both sides of a difference, so there it is a check, not a bound.
