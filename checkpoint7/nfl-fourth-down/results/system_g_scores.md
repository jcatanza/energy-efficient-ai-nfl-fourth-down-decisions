# System G so far: each model in system G beside system C

Written by `real_mix/score_system_g.py`; the method is in its opening comment. Each cell is the win probability given up, in percentage points, re-averaged to the real mix of 2026 plays; lower is better. A bold cell's whole 95% range lies under 1.0 point. "G minus C" is negative where G gives up less than C.

The replies are in the `results/trial_g_*.jsonl` files. In a file name, "200" marks the 200 test plays and "between" the 100 between plays, so a "200" file and its "between" file together cover all 300 plays. A name ending in `_qwen_colab` holds Qwen 2.5 7B's replies from Colab.

System G is a separate experiment, so it has its own Holm count of 11 rows: ten G rows, one for each model in systems B to D, and the expected-points rule (Joseph Catanzarite, 17 November 2026). Table 4 keeps its 35 rows. G rows still to come: Qwen3.5-9B, reasoning on, Qwen3.5-9B, reasoning off (control). Each enters the Holm adjustment with p = 1, so every adjusted value below is an upper bound on its final value.

| Model | C, as in Table 4 (95% range) | G, every order (95% range) | G minus C (95% range) | Plays left out in G | Passes before Holm (p) | Reliable after Holm over 11, at worst (adjusted p) | Valid G replies that take the top expected points |
|---|---|---|---|---|---|---|---|
| Gemma 3 4B | **0.79 (0.67 to 0.92)** | **0.61 (0.51 to 0.72)** | -0.18 (-0.28 to -0.09) | 0 | yes (p < 0.001) | yes (p < 0.002) | 1,792 of 2,256 (79.4%) |
| Qwen 2.5 7B | 0.91 (0.74 to 1.07) | **0.72 (0.60 to 0.85)** | -0.18 (-0.30 to -0.07) | 0 | yes (p < 0.001) | yes (p < 0.002) | 1,775 of 2,255 (78.7%) |
| Llama 3.1 8B | **0.84 (0.73 to 0.95)** | **0.82 (0.71 to 0.94)** | -0.01 (-0.11 to +0.07) | 0 | yes (p = 0.001) | yes (p = 0.004) | 1,655 of 2,240 (73.9%) |
| Ministral 8B | **0.55 (0.47 to 0.63)** | **0.28 (0.21 to 0.35)** | -0.27 (-0.35 to -0.18) | 0 | yes (p < 0.001) | yes (p < 0.002) | 2,078 of 2,256 (92.1%) |
| Granite 4.2 8B | **0.68 (0.57 to 0.80)** | **0.20 (0.14 to 0.26)** | -0.49 (-0.61 to -0.37) | 0 | yes (p < 0.001) | yes (p < 0.002) | 2,239 of 2,255 (99.3%) |
| gpt-oss-20b | **0.68 (0.58 to 0.77)** | **0.30 (0.24 to 0.36)** | -0.38 (-0.47 to -0.29) | 0 | yes (p < 0.001) | yes (p < 0.002) | 2,052 of 2,215 (92.6%) |
| Gemma 4 26B A4B | **0.22 (0.16 to 0.28)** | **0.17 (0.12 to 0.22)** | -0.05 (-0.11 to +0.00) | 0 | yes (p < 0.001) | yes (p < 0.002) | 2,140 of 2,251 (95.1%) |
| Nemotron 3 Nano 30B A3B | 0.89 (0.75 to 1.03) | **0.19 (0.14 to 0.26)** | -0.69 (-0.84 to -0.55) | 0 | yes (p < 0.001) | yes (p < 0.002) | 2,228 of 2,250 (99.0%) |
| Expected points alone (no model) | - | **0.18 (0.12 to 0.25)** | - | 0 | yes (p < 0.001) | yes (p < 0.002) | - |

The last row is a rule with no model: it takes the action with the highest expected points on each of the 300 plays. That action is nfl4th's best action on 262 of them. The last column counts, over every order, the valid G replies that chose that same action.
