# Invalid replies counted as the worst action: Table 4 rebuilt

Written by `real_mix/invalid_as_worst.py`; the method is in that script's opening comment.
Win probability given up is in percentage points per play; 0 means nfl4th's best action.

## The result

Table 4 averages valid replies only. Here each invalid reply instead scores the win probability that its play's worst offered action gives up, and Table 4's 34 model+systems and their Holm adjustment are rebuilt in the same way. One verdict changes: Qwen3.5-9B, reasoning on (system B).

Invalid replies behind Table 4's rows, by kind: empty 254, not_json 305.

## The rows

| Model | System | Orders asked | Valid replies | Table 4 as it stands (95% range) | Invalid replies as the worst action (95% range) | Reliable after Holm, as it stands | Reliable after Holm, invalid as worst |
|---|---|---|---|---|---|---|---|
| Gemma 3 4B | B | every order | 2,561 of 2,562 (100.0%) | 0.95 (0.80 to 1.11) | 0.95 (0.80 to 1.11) | no | no |
| Gemma 3 4B | C | every order | 2,561 of 2,562 (100.0%) | 0.79 (0.67 to 0.92) | 0.79 (0.68 to 0.92) | yes | yes |
| Gemma 3 4B | D | every order | 2,562 of 2,562 (100.0%) | 1.29 (1.09 to 1.50) | 1.29 (1.09 to 1.50) | no | no |
| Qwen 2.5 7B | B | every order | 2,256 of 2,256 (100.0%) | 2.57 (2.40 to 2.76) | 2.57 (2.40 to 2.76) | no | no |
| Qwen 2.5 7B | C | every order | 2,255 of 2,256 (100.0%) | 0.91 (0.74 to 1.07) | 0.91 (0.75 to 1.08) | no | no |
| Qwen 2.5 7B | D | every order | 2,255 of 2,256 (100.0%) | 0.68 (0.57 to 0.79) | 0.68 (0.57 to 0.79) | yes | yes |
| Llama 3.1 8B | B | every order | 2,522 of 2,562 (98.4%) | 1.77 (1.61 to 1.94) | 1.85 (1.68 to 2.03) | no | no |
| Llama 3.1 8B | C | every order | 2,515 of 2,562 (98.2%) | 0.84 (0.73 to 0.95) | 0.93 (0.81 to 1.05) | no | no |
| Llama 3.1 8B | D | every order | 2,495 of 2,562 (97.4%) | 2.33 (2.18 to 2.49) | 2.42 (2.26 to 2.57) | no | no |
| Ministral 8B | B | every order | 2,562 of 2,562 (100.0%) | 1.34 (1.18 to 1.50) | 1.34 (1.18 to 1.50) | no | no |
| Ministral 8B | C | every order | 2,561 of 2,562 (100.0%) | 0.55 (0.47 to 0.63) | 0.55 (0.47 to 0.64) | yes | yes |
| Ministral 8B | D | every order | 2,562 of 2,562 (100.0%) | 0.19 (0.14 to 0.23) | 0.19 (0.14 to 0.23) | yes | yes |
| Qwen3.5-9B, reasoning on | B | every order | 2,081 of 2,256 (92.2%) | 0.73 (0.61 to 0.85) | 1.11 (0.97 to 1.26) | yes | no |
| Qwen3.5-9B, reasoning on | C | every order | 2,204 of 2,256 (97.7%) | 0.58 (0.49 to 0.68) | 0.72 (0.61 to 0.83) | yes | yes |
| Qwen3.5-9B, reasoning on | D | every order | 2,233 of 2,256 (99.0%) | 0.00 (0.00 to 0.00) | 0.04 (0.02 to 0.08) | yes | yes |
| Granite 4.2 8B | B | every order | 2,255 of 2,256 (100.0%) | 1.05 (0.91 to 1.19) | 1.05 (0.91 to 1.19) | no | no |
| Granite 4.2 8B | C | every order | 2,256 of 2,256 (100.0%) | 0.68 (0.57 to 0.80) | 0.68 (0.57 to 0.80) | yes | yes |
| Granite 4.2 8B | D | every order | 2,255 of 2,256 (100.0%) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | yes | yes |
| gpt-oss-20b | B | every order | 2,252 of 2,256 (99.8%) | 1.57 (1.33 to 1.81) | 1.57 (1.34 to 1.82) | no | no |
| gpt-oss-20b | C | every order | 2,252 of 2,256 (99.8%) | 0.68 (0.58 to 0.77) | 0.68 (0.59 to 0.78) | yes | yes |
| gpt-oss-20b | D | every order | 2,256 of 2,256 (100.0%) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | yes | yes |
| Gemma 4 26B A4B | B | every order | 2,561 of 2,562 (100.0%) | 0.27 (0.20 to 0.35) | 0.27 (0.20 to 0.35) | yes | yes |
| Gemma 4 26B A4B | C | every order | 2,562 of 2,562 (100.0%) | 0.22 (0.16 to 0.28) | 0.22 (0.16 to 0.28) | yes | yes |
| Gemma 4 26B A4B | D | every order | 2,255 of 2,256 (100.0%) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | yes | yes |
| Nemotron 3 Nano 30B A3B | B | every order | 2,255 of 2,256 (100.0%) | 0.84 (0.70 to 1.00) | 0.84 (0.70 to 1.00) | no | no |
| Nemotron 3 Nano 30B A3B | C | every order | 2,253 of 2,256 (99.9%) | 0.89 (0.75 to 1.03) | 0.90 (0.76 to 1.04) | no | no |
| Nemotron 3 Nano 30B A3B | D | every order | 2,254 of 2,256 (99.9%) | 0.00 (0.00 to 0.00) | 0.01 (0.00 to 0.01) | yes | yes |
| Qwen3.5-9B, reasoning off (control) | B | every order | 2,233 of 2,256 (99.0%) | 0.91 (0.75 to 1.08) | 0.96 (0.80 to 1.13) | no | no |
| Qwen3.5-9B, reasoning off (control) | C | every order | 2,224 of 2,256 (98.6%) | 0.55 (0.46 to 0.66) | 0.66 (0.56 to 0.77) | yes | yes |
| Qwen3.5-9B, reasoning off (control) | D | every order | 2,179 of 2,256 (96.6%) | 0.03 (0.01 to 0.04) | 0.17 (0.12 to 0.23) | yes | yes |
| Claude Opus 5.5 | E | usual order only | 900 of 900 (100.0%) | 0.16 (0.10 to 0.23) | 0.16 (0.10 to 0.23) | yes | yes |
| Claude Opus 5.5 | F | usual order only | 900 of 900 (100.0%) | 0.16 (0.11 to 0.23) | 0.16 (0.11 to 0.23) | yes | yes |
| GPT-5.6 Sol | E | usual order only | 900 of 900 (100.0%) | 0.25 (0.17 to 0.34) | 0.25 (0.17 to 0.34) | yes | yes |
| GPT-5.6 Sol | F | usual order only | 900 of 900 (100.0%) | 0.28 (0.19 to 0.37) | 0.28 (0.19 to 0.37) | yes | yes |
| System H | H | no model: one value per play | - | _0.22 (0.13 to 0.32)_ | _0.22 (0.13 to 0.32)_ | - | - |

"Valid replies" counts the replies each row rests on: every order on both sets of plays, or the usual order only, as Table 4 says. System H has one value per play and no reply, so its row cannot change. It is a benchmark, so, as in Table 4, it has no verdict and stays out of the Holm count of 34. Ranges and Holm are as in Table 4: each 95% range redraws whole games 10,000 times, and a row is reliable if, and only if, its adjusted p-value, or that value's upper bound, is under 0.025.
