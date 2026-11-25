# H1's equivalence test: each small model in system C against Claude Opus 5.5 in system F

Written by `real_mix/score_equivalence.py`; the method is in its opening comment. Each cell is a difference in the win probability given up, in percentage points per play, re-averaged to the real mix of 2026 plays. A positive difference means the small model gives up more than Claude Opus 5.5.

System F gives Claude Opus 5.5 the same inputs as system C: the game situation and the two success probabilities. H1 uses this pairing from 25 November 2026, because Ian's directive asks for the comparison under equivalent conditions (study log entry 71). The check against system E is on [`equivalence_c_against_e.md`](equivalence_c_against_e.md).

Both sides use the usual order only, because the large models answered only that order, and each difference uses the plays where both have a valid reply (of 300). A model matches when its difference lies inside -0.25 to +0.25 points. The test is the pair of one-sided tests used for equivalence, each at level 0.025, and its p-value is the larger of the two. The claim is that the best of the small models matches, so the 10 tests share one Holm count, and a model matches when its adjusted p-value is under 0.025.

Of the 10 models in system C, these match Claude Opus 5.5 in system F after the Holm adjustment: 1 (Gemma 4 26B A4B). These match before it only: none. These do not match: 9 (Gemma 3 4B; Qwen 2.5 7B; Llama 3.1 8B; Ministral 8B; Qwen3.5-9B, reasoning on; Granite 4.2 8B; gpt-oss-20b; Nemotron 3 Nano 30B A3B; Qwen3.5-9B, reasoning off (control)).

| Model | C minus Claude Opus 5.5 in F (95% range) | Plays compared | Before Holm (p) | Matches after Holm over 10, at worst (adjusted p) |
|---|---|---|---|---|
| Gemma 3 4B | +0.80 (+0.62 to +0.99) | 300 | no (p = 1.000) | no (p = 1.000) |
| Qwen 2.5 7B | +0.46 (+0.29 to +0.64) | 300 | no (p = 0.995) | no (p = 1.000) |
| Llama 3.1 8B | +0.43 (+0.29 to +0.57) | 300 | no (p = 0.992) | no (p = 1.000) |
| Ministral 8B | +0.28 (+0.16 to +0.41) | 300 | no (p = 0.698) | no (p = 1.000) |
| Qwen3.5-9B, reasoning on | +0.43 (+0.28 to +0.58) | 300 | no (p = 0.992) | no (p = 1.000) |
| Granite 4.2 8B | +0.72 (+0.54 to +0.91) | 300 | no (p = 1.000) | no (p = 1.000) |
| gpt-oss-20b | +0.53 (+0.42 to +0.66) | 300 | no (p = 1.000) | no (p = 1.000) |
| Gemma 4 26B A4B | +0.06 (-0.00 to +0.14) | 300 | yes (p < 0.001) | yes (p < 0.001) |
| Nemotron 3 Nano 30B A3B | +0.86 (+0.67 to +1.04) | 300 | no (p = 1.000) | no (p = 1.000) |
| Qwen3.5-9B, reasoning off (control) | +0.28 (+0.18 to +0.39) | 300 | no (p = 0.716) | no (p = 1.000) |
