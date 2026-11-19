System G: results for all 10 models

Qwen3.5-9B has now answered system G, with its reasoning on and off, so all ten models of systems B to D have G results. Like the others, it answered all 300 plays, in every order of the actions, three times per prompt. It ran on OpenRouter, and none of its 4,512 calls failed at the host. With reasoning on, 2,226 of its 2,256 replies are valid; with it off, 2,245 are. Over the ten models, 22,449 of 22,560 calls gave a valid reply. The other 111 are 74 empty or malformed replies and 37 gpt-oss-20b calls that failed at the host.

Each figure below is the win probability a model gives up per play, in percentage points, against nfl4th's best action. It weights the plays to the real mix of 2026 plays, and lower is better. Brackets hold the 95% range. The two difference columns compare play by play. Expected points alone takes the action with the highest expected points, uses no model and ignores the risk labels. It gives up 0.18 (0.12 to 0.25).

My last note called this program "the rule". Its new name keeps it apart from System H's six heuristics.

| Model | System C | System G | G minus C | G minus expected points alone | Valid G replies that take the top expected-points action |
|---|---|---|---|---|---|
| Gemma 3 4B | 0.79 (0.67 to 0.92) | 0.61 (0.51 to 0.72) | −0.18 (−0.28 to −0.09) | +0.43 (+0.32 to +0.54) | 79.4% of 2,256 |
| Qwen 2.5 7B | 0.91 (0.74 to 1.07) | 0.72 (0.60 to 0.85) | −0.18 (−0.30 to −0.07) | +0.54 (+0.42 to +0.67) | 78.7% of 2,255 |
| Llama 3.1 8B | 0.84 (0.73 to 0.95) | 0.82 (0.71 to 0.94) | −0.01 (−0.11 to +0.07) | +0.64 (+0.52 to +0.77) | 73.9% of 2,240 |
| Ministral 8B | 0.55 (0.47 to 0.63) | 0.28 (0.21 to 0.35) | −0.27 (−0.35 to −0.18) | +0.10 (+0.04 to +0.16) | 92.1% of 2,256 |
| Qwen3.5-9B, reasoning on | 0.58 (0.49 to 0.68) | 0.22 (0.17 to 0.28) | −0.36 (−0.47 to −0.26) | +0.04 (+0.02 to +0.07) | 96.5% of 2,226 |
| Granite 4.2 8B | 0.68 (0.57 to 0.80) | 0.20 (0.14 to 0.26) | −0.49 (−0.61 to −0.37) | +0.02 (+0.00 to +0.03) | 99.3% of 2,255 |
| gpt-oss-20b | 0.68 (0.58 to 0.77) | 0.30 (0.24 to 0.36) | −0.38 (−0.47 to −0.29) | +0.12 (+0.08 to +0.16) | 92.6% of 2,215 |
| Gemma 4 26B A4B | 0.22 (0.16 to 0.28) | 0.17 (0.12 to 0.22) | −0.05 (−0.11 to +0.00) | −0.01 (−0.06 to +0.03) | 95.1% of 2,251 |
| Nemotron 3 Nano 30B A3B | 0.89 (0.75 to 1.03) | 0.19 (0.14 to 0.26) | −0.69 (−0.84 to −0.55) | +0.01 (+0.00 to +0.03) | 99.0% of 2,250 |
| Qwen3.5-9B, reasoning off (control) | 0.55 (0.46 to 0.66) | 0.28 (0.22 to 0.35) | −0.27 (−0.35 to −0.19) | +0.10 (+0.04 to +0.17) | 89.1% of 2,245 |

System G is a separate experiment, so its tests stay out of Table 4's Holm count of 35. A Holm count is the set of tests that one Holm adjustment covers. Each of the three questions below has its own count. All ten models now have results, so every adjusted p-value below is final. A difference is beyond luck when its adjusted p-value is under 0.05.

1. **Is each model reliable in G?** All 10 are, and so is expected points alone. This count holds 11 tests: ten models and expected points alone. Qwen 2.5 7B and Nemotron 3 Nano fail in system C but pass in G.
2. **Does G improve on C?** It does for 8 of the 10 models, beyond luck. This count holds ten tests. Llama 3.1 8B and Gemma 4 26B A4B show no change beyond luck.
3. **Does a model in G match expected points alone?** Eight of the 10 give up more, beyond luck. This count also holds ten tests. Gemma 4 26B A4B and Nemotron 3 Nano match it, and no model gives up less.
4. **Expected points alone is hard to beat.** Its action is nfl4th's best action on 262 of the 300 plays. Granite 4.2 8B and Nemotron 3 Nano take its action in 99% of their valid replies. Qwen3.5-9B with reasoning on takes it in 96.5%.
5. **G adds the expected points and the risk labels together.** No model answered a prompt with the expected points but without the labels. So this run cannot tell whether the labels help or hurt a model. Expected points alone, which uses no model, shows only what the expected points achieve by themselves.

G must beat two marks: the same model in system C, and expected points alone. Eight models beat the first mark. None beats the second; Gemma 4 26B A4B and Nemotron 3 Nano only match it. G's gain comes from the expected points, and the models add nothing measurable beyond them.

The results are on the checkpoint8 branch, in checkpoint7/nfl-fourth-down. The results page is results/system_g_scores.md, and real_mix/score_system_g.py writes it. Study log entries 46 to 49 and 53 record the runs and the counts. Next, the G replies join the table of all replies and the count of repeated reasons.
