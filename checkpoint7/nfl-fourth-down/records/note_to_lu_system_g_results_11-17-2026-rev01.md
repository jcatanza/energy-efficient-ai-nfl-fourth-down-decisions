System G: results for 8 models

System G gives a small model system C's prompt plus your expected points for each action and your two risk labels. Eight models answered it on all 300 plays, in every order of the actions, three times per prompt. Seven ran on OpenRouter, and Qwen 2.5 7B ran on Colab. Of their 18,048 calls, 17,978 gave a valid reply. Another 37 calls, all from gpt-oss-20b, failed at the host after 21 tries each. Every play still has a valid gpt-oss-20b reply in every order, so the figures lose no play.

Each figure below is the win probability a model gives up per play, in percentage points, against nfl4th's best action. It weights the plays to the real mix of 2026 plays, and lower is better. Brackets hold the 95% range. The two difference columns compare play by play. "The rule" takes the action with the highest expected points and uses no model. It gives up 0.18 (0.12 to 0.25).

| Model | System C | System G | G minus C | G minus the rule | Valid G replies that take the rule's action |
|---|---|---|---|---|---|
| Gemma 3 4B | 0.79 (0.67 to 0.92) | 0.61 (0.51 to 0.72) | −0.18 (−0.28 to −0.09) | +0.43 (+0.32 to +0.54) | 79.4% of 2,256 |
| Qwen 2.5 7B | 0.91 (0.74 to 1.07) | 0.72 (0.60 to 0.85) | −0.18 (−0.30 to −0.07) | +0.54 (+0.42 to +0.67) | 78.7% of 2,255 |
| Llama 3.1 8B | 0.84 (0.73 to 0.95) | 0.82 (0.71 to 0.94) | −0.01 (−0.11 to +0.07) | +0.64 (+0.52 to +0.77) | 73.9% of 2,240 |
| Ministral 8B | 0.55 (0.47 to 0.63) | 0.28 (0.21 to 0.35) | −0.27 (−0.35 to −0.18) | +0.10 (+0.04 to +0.16) | 92.1% of 2,256 |
| Granite 4.2 8B | 0.68 (0.57 to 0.80) | 0.20 (0.14 to 0.26) | −0.49 (−0.61 to −0.37) | +0.02 (+0.00 to +0.03) | 99.3% of 2,255 |
| gpt-oss-20b | 0.68 (0.58 to 0.77) | 0.30 (0.24 to 0.36) | −0.38 (−0.47 to −0.29) | +0.12 (+0.08 to +0.16) | 92.6% of 2,215 |
| Gemma 4 26B A4B | 0.22 (0.16 to 0.28) | 0.17 (0.12 to 0.22) | −0.05 (−0.11 to +0.00) | −0.01 (−0.06 to +0.03) | 95.1% of 2,251 |
| Nemotron 3 Nano 30B A3B | 0.89 (0.75 to 1.03) | 0.19 (0.14 to 0.26) | −0.69 (−0.84 to −0.55) | +0.01 (+0.00 to +0.03) | 99.0% of 2,250 |

System G is a separate experiment, so we count its tests apart from Table 4's 35. Each of the three questions below has its own Holm count. Two models are still to come, and each enters every count as a worst case.

1. **Is each model reliable in G?** All 8 are, and so is the rule. This count holds 11 tests: ten models and the rule. Qwen 2.5 7B and Nemotron 3 Nano fail in system C but pass in G.
2. **Does G improve on C?** It does for 6 of the 8 models. This count holds ten tests. Llama 3.1 8B and Gemma 4 26B A4B show no change beyond luck.
3. **Does a model in G match the rule?** Six of the 8 give up more than the rule, beyond luck. This count also holds ten tests. Gemma 4 26B A4B and Nemotron 3 Nano match the rule, and no model gives up less.
4. **The rule is hard to beat.** Its action is nfl4th's best action on 262 of the 300 plays. Granite 4.2 8B and Nemotron 3 Nano take the rule's action in 99% of their valid replies.
5. **G adds the expected points and the risk labels together.** So this run cannot separate the effect of the labels from the effect of the expected points. A run with only one of the two would separate them.

As with the System H trials, G must beat two marks: the same model in system C, and the expected-points rule alone. Six models beat the first mark. None beats the second, because the best models only match the rule. So far, G's gain comes from the expected points, and the models add nothing measurable beyond them.

The results are on the checkpoint8 branch, in checkpoint7/nfl-fourth-down. The results page is results/system_g_scores.md, and real_mix/score_system_g.py writes it. Study log entries 46 to 49 record the runs and the counts. Qwen3.5-9B, with its reasoning on and off, is answering G now on OpenRouter. I will update the results page when that run finishes.

Two other points concern your files:

1. Your case builder, action_risk/build_nfl_cases.py, now also reads the 100 between plays (pull request #103). Its output for the 200 test plays stays the same, byte for byte.
2. The position-bias page has two small gaps:
    - The flag column misses a clear preference for the later position. The p-value is two-sided, but the flag reads True only for a positive lift. Qwen3.5-9B with reasoning off, in system B with two actions, has a lift of −27.4 points (−32.8 to −22.1). So it picks an action 27.4 points less often when that action comes first. Its adjusted p-value is 0.0054, yet its flag reads False.
    - Two rebuild commands name files that do not exist: checkpoint8/export_results.py and checkpoint8/export_plot_results.py. The scripts are final_report_results.py and model_performance.py, in checkpoint8/test-results-and-graphs.
