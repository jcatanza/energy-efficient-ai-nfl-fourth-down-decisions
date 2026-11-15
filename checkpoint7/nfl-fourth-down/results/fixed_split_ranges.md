# The 95% range with the split of the 200 test plays held fixed

Written by `ranges/fixed_split_check.py`; the method is in its opening comment. Each cell is the win probability given up per valid reply, in percentage points, with its 95% range. The four groups hold close with 2 actions 52, close with 3 actions 48, clear with 2 actions 46, clear with 3 actions 54 of the 200 plays. "Passes" is the reliability test before the Holm adjustment.

| Model | System | Plain (95% range) | Split fixed by kind | Split fixed by four groups | Passes: plain / by kind / four groups |
|---|---|---|---|---|---|
| Gemma 3 4B | B | 1.57 (1.18 to 1.97) | 1.57 (1.24 to 1.90) | 1.57 (1.26 to 1.88) | no / no / no |
| Gemma 3 4B | C | 1.51 (1.14 to 1.91) | 1.51 (1.15 to 1.92) | 1.51 (1.15 to 1.92) | no / no / no |
| Gemma 3 4B | D | 1.09 (0.80 to 1.40) | 1.09 (0.82 to 1.37) | 1.09 (0.82 to 1.37) | no / no / no |
| Qwen 2.5 7B | B | 2.60 (1.91 to 3.39) | 2.60 (1.98 to 3.30) | 2.60 (2.06 to 3.18) | no / no / no |
| Qwen 2.5 7B | C | 1.00 (0.65 to 1.40) | 1.00 (0.65 to 1.40) | 1.00 (0.65 to 1.40) | no / no / no |
| Qwen 2.5 7B | D | 1.64 (1.23 to 2.08) | 1.64 (1.28 to 2.01) | 1.64 (1.34 to 1.92) | no / no / no |
| Llama 3.1 8B | B | 1.84 (1.41 to 2.29) | 1.84 (1.48 to 2.20) | 1.84 (1.48 to 2.21) | no / no / no |
| Llama 3.1 8B | C | 0.85 (0.56 to 1.19) | 0.84 (0.56 to 1.19) | 0.84 (0.56 to 1.20) | no / no / no |
| Llama 3.1 8B | D | 2.09 (1.61 to 2.61) | 2.10 (1.71 to 2.49) | 2.10 (1.73 to 2.47) | no / no / no |
| Ministral 8B | B | 2.54 (1.94 to 3.16) | 2.54 (2.09 to 2.98) | 2.54 (2.09 to 2.96) | no / no / no |
| Ministral 8B | C | 0.58 (0.32 to 0.92) | 0.58 (0.32 to 0.93) | 0.58 (0.32 to 0.93) | yes / yes / yes |
| Ministral 8B | D | 0.23 (0.14 to 0.35) | 0.23 (0.15 to 0.35) | 0.23 (0.15 to 0.35) | yes / yes / yes |
| Qwen3.5-9B, reasoning on | B | 0.99 (0.72 to 1.29) | 0.99 (0.73 to 1.28) | 0.99 (0.73 to 1.28) | no / no / no |
| Qwen3.5-9B, reasoning on | C | 0.73 (0.50 to 1.00) | 0.73 (0.49 to 1.02) | 0.74 (0.50 to 1.02) | no / no / no |
| Qwen3.5-9B, reasoning on | D | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | yes / yes / yes |
| Granite 4.2 8B | B | 2.08 (1.59 to 2.61) | 2.09 (1.69 to 2.47) | 2.09 (1.70 to 2.47) | no / no / no |
| Granite 4.2 8B | C | 1.01 (0.70 to 1.38) | 1.01 (0.71 to 1.39) | 1.01 (0.71 to 1.38) | no / no / no |
| Granite 4.2 8B | D | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | yes / yes / yes |
| gpt-oss-20b | B | 1.91 (1.46 to 2.41) | 1.91 (1.47 to 2.39) | 1.91 (1.49 to 2.35) | no / no / no |
| gpt-oss-20b | C | 0.99 (0.73 to 1.27) | 0.99 (0.73 to 1.28) | 0.99 (0.75 to 1.25) | no / no / no |
| gpt-oss-20b | D | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | yes / yes / yes |
| Gemma 4 26B A4B | B | 0.33 (0.18 to 0.58) | 0.33 (0.18 to 0.58) | 0.33 (0.18 to 0.56) | yes / yes / yes |
| Gemma 4 26B A4B | C | 0.23 (0.12 to 0.39) | 0.23 (0.12 to 0.40) | 0.23 (0.12 to 0.39) | yes / yes / yes |
| Gemma 4 26B A4B | D | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | yes / yes / yes |
| Nemotron 3 Nano 30B A3B | B | 0.99 (0.74 to 1.26) | 0.99 (0.75 to 1.24) | 0.99 (0.75 to 1.24) | no / no / no |
| Nemotron 3 Nano 30B A3B | C | 1.36 (1.05 to 1.71) | 1.36 (1.06 to 1.70) | 1.36 (1.06 to 1.70) | no / no / no |
| Nemotron 3 Nano 30B A3B | D | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | yes / yes / yes |
| Qwen3.5-9B, reasoning off (control) | B | 1.67 (1.13 to 2.29) | 1.67 (1.14 to 2.29) | 1.67 (1.15 to 2.24) | no / no / no |
| Qwen3.5-9B, reasoning off (control) | C | 0.74 (0.50 to 1.04) | 0.74 (0.50 to 1.05) | 0.74 (0.50 to 1.04) | no / no / no |
| Qwen3.5-9B, reasoning off (control) | D | 0.07 (0.01 to 0.15) | 0.07 (0.01 to 0.15) | 0.07 (0.01 to 0.15) | yes / yes / yes |
| Claude Opus 5.5 | E | 0.16 (0.09 to 0.24) | 0.16 (0.09 to 0.24) | 0.16 (0.09 to 0.24) | yes / yes / yes |
| Claude Opus 5.5 | F | 0.21 (0.12 to 0.31) | 0.21 (0.12 to 0.31) | 0.21 (0.12 to 0.31) | yes / yes / yes |
| GPT-5.6 Sol | E | 0.28 (0.17 to 0.41) | 0.28 (0.17 to 0.42) | 0.28 (0.17 to 0.41) | yes / yes / yes |
| GPT-5.6 Sol | F | 0.27 (0.17 to 0.39) | 0.27 (0.17 to 0.40) | 0.27 (0.17 to 0.39) | yes / yes / yes |

## Summary

- Model+systems: 34. With the plain range, 14 pass.
- Verdicts that differ between the three ways: none.
- Width with the split fixed by kind, as a share of the plain width, over the 30 ranges wider than zero: median 0.992, smallest 0.725, largest 1.051.
- Width with the split fixed by four groups, as a share of the plain width, over the 30 ranges wider than zero: median 0.969, smallest 0.683, largest 1.029.
