# H2's paired comparisons: system C against B, and system D against B

Written by `real_mix/score_paired.py`; the method is in its opening comment. Each cell is a difference in the win probability given up, in percentage points, re-averaged to the real mix of 2026 plays. A negative difference means the added numbers help: the model gives up less in C (or D) than in B.

Every value is balanced for the order of the actions, as in Table 4, and each difference uses the plays where both systems have a valid value (of 300). Both comparisons test one claim, H2, so their 20 tests share one Holm count (study log entry 50). Each p-value is two-sided and comes from the same redraws as the range. A difference is beyond luck when its adjusted p-value is under 0.05.

- **C minus B.** Of the 10 models, beyond luck, system C gives up less than B for 7 (Qwen 2.5 7B; Llama 3.1 8B; Ministral 8B; Qwen3.5-9B, reasoning on; Granite 4.2 8B; gpt-oss-20b; Qwen3.5-9B, reasoning off (control)), and more for none. The difference is within luck for 3 (Gemma 3 4B; Gemma 4 26B A4B; Nemotron 3 Nano 30B A3B).
- **D minus B.** Of the 10 models, beyond luck, system D gives up less than B for 8 (Qwen 2.5 7B; Ministral 8B; Qwen3.5-9B, reasoning on; Granite 4.2 8B; gpt-oss-20b; Gemma 4 26B A4B; Nemotron 3 Nano 30B A3B; Qwen3.5-9B, reasoning off (control)), and more for 2 (Gemma 3 4B; Llama 3.1 8B). The difference is within luck for none.

| Model | Comparison | Difference (95% range) | Plays compared | Before Holm (p) | Beyond luck after Holm over 20, at worst (adjusted p) |
|---|---|---|---|---|---|
| Gemma 3 4B | C minus B | -0.15 (-0.29 to -0.02) | 300 | p = 0.027 | no (p = 0.081) |
| Gemma 3 4B | D minus B | +0.35 (+0.17 to +0.52) | 300 | p < 0.001 | yes (p < 0.004) |
| Qwen 2.5 7B | C minus B | -1.67 (-1.89 to -1.46) | 300 | p < 0.001 | yes (p < 0.004) |
| Qwen 2.5 7B | D minus B | -1.90 (-2.11 to -1.71) | 300 | p < 0.001 | yes (p < 0.004) |
| Llama 3.1 8B | C minus B | -0.93 (-1.09 to -0.77) | 300 | p < 0.001 | yes (p < 0.004) |
| Llama 3.1 8B | D minus B | +0.55 (+0.41 to +0.70) | 299 | p < 0.001 | yes (p < 0.004) |
| Ministral 8B | C minus B | -0.79 (-0.97 to -0.62) | 300 | p < 0.001 | yes (p < 0.004) |
| Ministral 8B | D minus B | -1.16 (-1.30 to -1.01) | 300 | p < 0.001 | yes (p < 0.004) |
| Qwen3.5-9B, reasoning on | C minus B | -0.14 (-0.25 to -0.04) | 297 | p = 0.007 | yes (p = 0.029) |
| Qwen3.5-9B, reasoning on | D minus B | -0.73 (-0.85 to -0.61) | 297 | p < 0.001 | yes (p < 0.004) |
| Granite 4.2 8B | C minus B | -0.37 (-0.49 to -0.24) | 300 | p < 0.001 | yes (p < 0.004) |
| Granite 4.2 8B | D minus B | -1.05 (-1.19 to -0.91) | 300 | p < 0.001 | yes (p < 0.004) |
| gpt-oss-20b | C minus B | -0.89 (-1.10 to -0.68) | 300 | p < 0.001 | yes (p < 0.004) |
| gpt-oss-20b | D minus B | -1.57 (-1.81 to -1.33) | 300 | p < 0.001 | yes (p < 0.004) |
| Gemma 4 26B A4B | C minus B | -0.05 (-0.10 to -0.00) | 300 | p = 0.034 | no (p = 0.081) |
| Gemma 4 26B A4B | D minus B | -0.27 (-0.35 to -0.20) | 300 | p < 0.001 | yes (p < 0.004) |
| Nemotron 3 Nano 30B A3B | C minus B | +0.05 (-0.06 to +0.15) | 300 | p = 0.398 | no (p = 0.398) |
| Nemotron 3 Nano 30B A3B | D minus B | -0.84 (-1.00 to -0.70) | 300 | p < 0.001 | yes (p < 0.004) |
| Qwen3.5-9B, reasoning off (control) | C minus B | -0.36 (-0.49 to -0.22) | 300 | p < 0.001 | yes (p < 0.004) |
| Qwen3.5-9B, reasoning off (control) | D minus B | -0.89 (-1.05 to -0.73) | 300 | p < 0.001 | yes (p < 0.004) |
