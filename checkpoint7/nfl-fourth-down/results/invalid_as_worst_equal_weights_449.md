# Invalid replies scored as the worst action, under the paper's design

Written by `equal_weights/invalid_as_worst_check.py` (study log entries 80 and 81); the method is in its docstring. Each figure is the win probability given up per play, in percentage points, every play counting the same (each kind one third in H2, as in Lu's files), and every order for the small models. Each family uses 100,000 play-by-play redraws and a bar of 0.05 after Holm.

Behind the 54 model+conditions lie 177,738 replies; 898 of them are invalid (0.51%): 539 empty, 359 malformed (not JSON). The paper leaves them out. Here each invalid reply scores first what its play's worst offered action gives up, then the mean over its offered actions (a random action).

H2's p-values computed here from the valid replies differ from Lu's published ones by at most 3.7e-13.

| Family | Statistical tests | Pass, valid replies only | Pass, invalid as worst | Verdicts that change | Pass, invalid as a random action | Verdicts that change |
|---|---|---|---|---|---|---|
| Reliability test | 54 | 27 | 26 | 1 | 27 | 0 |
| H1 (non-inferiority against each large model) | 20 | 2 | 2 | 0 | 2 | 0 |
| H2 (Lu's 40 comparisons against Condition A) | 40 | 32 | 32 | 2 | 32 | 2 |

H1, invalid as the worst action: matches both large models: Gemma 4 26B A4B.
H1, invalid as a random action: matches both large models: Gemma 4 26B A4B.

Tests whose verdict changes under either score:

| Family | Test | Valid only (95% range) | Adjusted p | Invalid as worst | Adjusted p | Invalid as a random action | Adjusted p |
|---|---|---|---|---|---|---|---|
| Reliability test | Qwen3.5-9B, reasoning on, Condition B | 0.72 (0.61 to 0.83) | 0.0005 | 0.89 (0.78 to 1.01) | 0.8926 | 0.79 (0.69 to 0.90) | 0.0055 |
| H2 (Lu's 40 comparisons against Condition A) | Qwen3.5-9B, reasoning on, Condition B minus A | -0.18 (-0.32 to -0.03) | 0.1261 | -0.45 (-0.60 to -0.29) | 0.0008 | -0.27 (-0.41 to -0.14) | 0.0011 |
| H2 (Lu's 40 comparisons against Condition A) | Qwen3.5-9B, reasoning off (control), Condition B minus A | -0.23 (-0.40 to -0.07) | 0.0477 | -0.19 (-0.35 to -0.03) | 0.1408 | -0.20 (-0.37 to -0.05) | 0.0838 |

## The reliability test, row by row

"Plays" counts the plays with a value: valid replies only, then with invalid replies scored. "Under 1.0" gives the verdict after Holm over 54: valid only / invalid as worst / invalid as a random action.

| Model | Condition | Valid replies | Plays | Valid only (95% range) | Invalid as worst (95% range) | Invalid as a random action (95% range) | Under 1.0 |
|---|---|---|---|---|---|---|---|
| Gemma 3 4B | Condition A | 3,447 of 3,447 (100.0%) | 449 / 449 | 1.44 (1.25 to 1.65) | 1.44 (1.25 to 1.65) | 1.44 (1.25 to 1.65) | no / no / no |
| Gemma 3 4B | Condition B | 3,446 of 3,447 (100.0%) | 449 / 449 | 1.15 (0.98 to 1.34) | 1.16 (0.98 to 1.35) | 1.16 (0.98 to 1.35) | no / no / no |
| Gemma 3 4B | Condition C | 3,446 of 3,447 (100.0%) | 449 / 449 | 0.86 (0.70 to 1.03) | 0.86 (0.70 to 1.04) | 0.86 (0.70 to 1.04) | no / no / no |
| Gemma 3 4B | Condition D | 3,447 of 3,447 (100.0%) | 449 / 449 | 2.06 (1.84 to 2.28) | 2.06 (1.84 to 2.28) | 2.06 (1.84 to 2.28) | no / no / no |
| Gemma 3 4B | Condition E | 3,447 of 3,447 (100.0%) | 449 / 449 | 2.06 (1.85 to 2.28) | 2.06 (1.85 to 2.28) | 2.06 (1.85 to 2.28) | no / no / no |
| Qwen 2.5 7B | Condition A | 3,447 of 3,447 (100.0%) | 449 / 449 | 3.14 (2.90 to 3.39) | 3.14 (2.90 to 3.39) | 3.14 (2.90 to 3.39) | no / no / no |
| Qwen 2.5 7B | Condition B | 3,445 of 3,447 (99.9%) | 449 / 449 | 1.27 (1.08 to 1.48) | 1.28 (1.09 to 1.48) | 1.27 (1.08 to 1.48) | no / no / no |
| Qwen 2.5 7B | Condition C | 3,447 of 3,447 (100.0%) | 449 / 449 | 0.72 (0.58 to 0.88) | 0.72 (0.58 to 0.88) | 0.72 (0.58 to 0.88) | yes / yes / yes |
| Qwen 2.5 7B | Condition D | 3,447 of 3,447 (100.0%) | 449 / 449 | 0.83 (0.67 to 1.01) | 0.83 (0.67 to 1.01) | 0.83 (0.67 to 1.01) | no / no / no |
| Qwen 2.5 7B | Condition E | 3,447 of 3,447 (100.0%) | 449 / 449 | 0.49 (0.36 to 0.64) | 0.49 (0.36 to 0.64) | 0.49 (0.36 to 0.64) | yes / yes / yes |
| Llama 3.1 8B | Condition A | 3,390 of 3,447 (98.3%) | 449 / 449 | 2.21 (2.02 to 2.42) | 2.29 (2.10 to 2.50) | 2.23 (2.04 to 2.44) | no / no / no |
| Llama 3.1 8B | Condition B | 3,399 of 3,447 (98.6%) | 449 / 449 | 1.15 (1.00 to 1.32) | 1.22 (1.06 to 1.39) | 1.18 (1.02 to 1.35) | no / no / no |
| Llama 3.1 8B | Condition C | 3,415 of 3,447 (99.1%) | 449 / 449 | 0.93 (0.78 to 1.10) | 0.99 (0.84 to 1.16) | 0.95 (0.80 to 1.12) | no / no / no |
| Llama 3.1 8B | Condition D | 3,436 of 3,447 (99.7%) | 449 / 449 | 1.83 (1.63 to 2.04) | 1.85 (1.65 to 2.06) | 1.84 (1.64 to 2.05) | no / no / no |
| Llama 3.1 8B | Condition E | 3,441 of 3,447 (99.8%) | 449 / 449 | 0.90 (0.78 to 1.04) | 0.91 (0.79 to 1.05) | 0.90 (0.79 to 1.04) | no / no / no |
| Ministral 8B | Condition A | 3,447 of 3,447 (100.0%) | 449 / 449 | 1.90 (1.71 to 2.10) | 1.90 (1.71 to 2.10) | 1.90 (1.71 to 2.10) | no / no / no |
| Ministral 8B | Condition B | 3,446 of 3,447 (100.0%) | 449 / 449 | 0.80 (0.66 to 0.96) | 0.80 (0.66 to 0.96) | 0.80 (0.66 to 0.96) | no / no / no |
| Ministral 8B | Condition C | 3,447 of 3,447 (100.0%) | 449 / 449 | 0.32 (0.21 to 0.46) | 0.32 (0.21 to 0.46) | 0.32 (0.21 to 0.46) | yes / yes / yes |
| Ministral 8B | Condition D | 3,445 of 3,447 (99.9%) | 449 / 449 | 1.79 (1.59 to 1.99) | 1.79 (1.60 to 1.99) | 1.79 (1.60 to 1.99) | no / no / no |
| Ministral 8B | Condition E | 3,447 of 3,447 (100.0%) | 449 / 449 | 1.09 (0.92 to 1.27) | 1.09 (0.92 to 1.27) | 1.09 (0.92 to 1.27) | no / no / no |
| Qwen3.5-9B, reasoning on | Condition A | 3,155 of 3,447 (91.5%) | 445 / 449 | 0.90 (0.76 to 1.04) | 1.34 (1.19 to 1.50) | 1.06 (0.93 to 1.20) | no / no / no |
| Qwen3.5-9B, reasoning on | Condition B | 3,349 of 3,447 (97.2%) | 449 / 449 | 0.72 (0.61 to 0.83) | 0.89 (0.78 to 1.01) | 0.79 (0.69 to 0.90) | yes / no / yes |
| Qwen3.5-9B, reasoning on | Condition C | 3,387 of 3,447 (98.3%) | 449 / 449 | 0.32 (0.20 to 0.47) | 0.44 (0.31 to 0.58) | 0.37 (0.25 to 0.52) | yes / yes / yes |
| Qwen3.5-9B, reasoning on | Condition D | 3,404 of 3,447 (98.8%) | 449 / 449 | 0.28 (0.17 to 0.41) | 0.36 (0.25 to 0.50) | 0.32 (0.21 to 0.45) | yes / yes / yes |
| Qwen3.5-9B, reasoning on | Condition E | 3,416 of 3,447 (99.1%) | 449 / 449 | 0.26 (0.16 to 0.39) | 0.33 (0.22 to 0.46) | 0.29 (0.19 to 0.42) | yes / yes / yes |
| Granite 4.2 8B | Condition A | 3,446 of 3,447 (100.0%) | 449 / 449 | 1.48 (1.32 to 1.64) | 1.48 (1.32 to 1.64) | 1.48 (1.32 to 1.64) | no / no / no |
| Granite 4.2 8B | Condition B | 3,447 of 3,447 (100.0%) | 449 / 449 | 0.89 (0.75 to 1.06) | 0.89 (0.75 to 1.06) | 0.89 (0.75 to 1.06) | no / no / no |
| Granite 4.2 8B | Condition C | 3,447 of 3,447 (100.0%) | 449 / 449 | 0.33 (0.20 to 0.47) | 0.33 (0.20 to 0.47) | 0.33 (0.20 to 0.47) | yes / yes / yes |
| Granite 4.2 8B | Condition D | 3,443 of 3,447 (99.9%) | 449 / 449 | 0.29 (0.18 to 0.42) | 0.29 (0.18 to 0.43) | 0.29 (0.18 to 0.42) | yes / yes / yes |
| Granite 4.2 8B | Condition E | 3,441 of 3,447 (99.8%) | 449 / 449 | 0.27 (0.17 to 0.40) | 0.29 (0.18 to 0.42) | 0.28 (0.17 to 0.41) | yes / yes / yes |
| gpt-oss-20b | Condition A | 3,440 of 3,447 (99.8%) | 449 / 449 | 1.82 (1.62 to 2.02) | 1.83 (1.63 to 2.04) | 1.82 (1.62 to 2.03) | no / no / no |
| gpt-oss-20b | Condition B | 3,441 of 3,447 (99.8%) | 449 / 449 | 0.96 (0.82 to 1.10) | 0.96 (0.82 to 1.11) | 0.96 (0.82 to 1.10) | no / no / no |
| gpt-oss-20b | Condition C | 3,444 of 3,447 (99.9%) | 449 / 449 | 0.34 (0.21 to 0.48) | 0.34 (0.22 to 0.48) | 0.34 (0.21 to 0.48) | yes / yes / yes |
| gpt-oss-20b | Condition D | 3,440 of 3,447 (99.8%) | 449 / 449 | 0.28 (0.17 to 0.41) | 0.29 (0.19 to 0.42) | 0.28 (0.18 to 0.42) | yes / yes / yes |
| gpt-oss-20b | Condition E | 3,442 of 3,447 (99.9%) | 449 / 449 | 0.30 (0.20 to 0.43) | 0.32 (0.21 to 0.45) | 0.31 (0.21 to 0.44) | yes / yes / yes |
| Gemma 4 26B A4B | Condition A | 3,446 of 3,447 (100.0%) | 449 / 449 | 0.30 (0.22 to 0.39) | 0.30 (0.22 to 0.39) | 0.30 (0.22 to 0.39) | yes / yes / yes |
| Gemma 4 26B A4B | Condition B | 3,447 of 3,447 (100.0%) | 449 / 449 | 0.25 (0.19 to 0.32) | 0.25 (0.19 to 0.32) | 0.25 (0.19 to 0.32) | yes / yes / yes |
| Gemma 4 26B A4B | Condition C | 3,446 of 3,447 (100.0%) | 449 / 449 | 0.19 (0.13 to 0.26) | 0.19 (0.13 to 0.27) | 0.19 (0.13 to 0.27) | yes / yes / yes |
| Gemma 4 26B A4B | Condition D | 3,439 of 3,447 (99.8%) | 449 / 449 | 0.26 (0.16 to 0.40) | 0.28 (0.18 to 0.41) | 0.27 (0.17 to 0.40) | yes / yes / yes |
| Gemma 4 26B A4B | Condition E | 3,443 of 3,447 (99.9%) | 449 / 449 | 0.26 (0.16 to 0.40) | 0.28 (0.17 to 0.41) | 0.27 (0.17 to 0.40) | yes / yes / yes |
| Nemotron 3 Nano 30B A3B | Condition A | 3,446 of 3,447 (100.0%) | 449 / 449 | 0.98 (0.86 to 1.11) | 0.98 (0.86 to 1.11) | 0.98 (0.86 to 1.11) | no / no / no |
| Nemotron 3 Nano 30B A3B | Condition B | 3,442 of 3,447 (99.9%) | 449 / 449 | 1.14 (1.00 to 1.30) | 1.15 (1.01 to 1.30) | 1.15 (1.00 to 1.30) | no / no / no |
| Nemotron 3 Nano 30B A3B | Condition C | 3,444 of 3,447 (99.9%) | 449 / 449 | 0.32 (0.20 to 0.47) | 0.32 (0.20 to 0.47) | 0.32 (0.20 to 0.47) | yes / yes / yes |
| Nemotron 3 Nano 30B A3B | Condition D | 3,447 of 3,447 (100.0%) | 449 / 449 | 0.27 (0.17 to 0.40) | 0.27 (0.17 to 0.40) | 0.27 (0.17 to 0.40) | yes / yes / yes |
| Nemotron 3 Nano 30B A3B | Condition E | 3,447 of 3,447 (100.0%) | 449 / 449 | 0.30 (0.20 to 0.43) | 0.30 (0.20 to 0.43) | 0.30 (0.20 to 0.43) | yes / yes / yes |
| Qwen3.5-9B, reasoning off (control) | Condition A | 3,411 of 3,447 (99.0%) | 449 / 449 | 1.10 (0.94 to 1.27) | 1.16 (1.00 to 1.33) | 1.12 (0.96 to 1.29) | no / no / no |
| Qwen3.5-9B, reasoning off (control) | Condition B | 3,396 of 3,447 (98.5%) | 449 / 449 | 0.87 (0.72 to 1.04) | 0.97 (0.82 to 1.14) | 0.92 (0.77 to 1.09) | no / no / no |
| Qwen3.5-9B, reasoning off (control) | Condition C | 3,432 of 3,447 (99.6%) | 449 / 449 | 0.41 (0.31 to 0.53) | 0.44 (0.34 to 0.55) | 0.42 (0.32 to 0.54) | yes / yes / yes |
| Qwen3.5-9B, reasoning off (control) | Condition D | 3,426 of 3,447 (99.4%) | 449 / 449 | 0.84 (0.70 to 1.00) | 0.88 (0.74 to 1.04) | 0.86 (0.71 to 1.02) | no / no / no |
| Qwen3.5-9B, reasoning off (control) | Condition E | 3,419 of 3,447 (99.2%) | 449 / 449 | 0.63 (0.51 to 0.78) | 0.69 (0.57 to 0.84) | 0.66 (0.54 to 0.80) | yes / yes / yes |
| Claude Opus 5.5 | Large Models Baseline 1 | 1,347 of 1,347 (100.0%) | 449 / 449 | 0.16 (0.11 to 0.21) | 0.16 (0.11 to 0.21) | 0.16 (0.11 to 0.21) | yes / yes / yes |
| Claude Opus 5.5 | Large Models Baseline 2 | 1,347 of 1,347 (100.0%) | 449 / 449 | 0.16 (0.11 to 0.22) | 0.16 (0.11 to 0.22) | 0.16 (0.11 to 0.22) | yes / yes / yes |
| GPT-5.6 Sol | Large Models Baseline 1 | 1,347 of 1,347 (100.0%) | 449 / 449 | 0.31 (0.21 to 0.42) | 0.31 (0.21 to 0.42) | 0.31 (0.21 to 0.42) | yes / yes / yes |
| GPT-5.6 Sol | Large Models Baseline 2 | 1,347 of 1,347 (100.0%) | 449 / 449 | 0.30 (0.21 to 0.40) | 0.30 (0.21 to 0.40) | 0.30 (0.21 to 0.40) | yes / yes / yes |

The worst-action score is a bound for the reliability test: a verdict that survives it survives any milder score for invalid replies. In H1 and H2 a score moves both sides of a difference, so there it is a check, not a bound.
