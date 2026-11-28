# The order test of the large models

Written by `equal_weights/score_order_test.py` (study log entry 73); the method is in its docstring and the design, fixed before any call, is `equal_weights/order_test_design.md`. The new-order replies are 1,200 calls: 1,200 ok. Each figure is the win probability given up per play, in percentage points, with equal weights for close, between and clear plays. The shift is the new order minus the usual order, play by play.

| Large model and baseline | Plays | Usual order | New order | Shift (95% range) | p before Holm | Adjusted p (Holm over 4) | Order does not matter? | Plays with a new choice | Plays whose usual replies disagree |
|---|---|---|---|---|---|---|---|---|---|
| Claude Opus 5.5, Large Models Baseline 1 | 300 | 0.15 | 0.15 | -0.001 (-0.029 to +0.023) | 0.000010 | 0.000040 | yes | 3 | 13 |
| Claude Opus 5.5, Large Models Baseline 2 | 300 | 0.18 | 0.18 | +0.009 (-0.049 to +0.063) | 0.000010 | 0.000040 | yes | 3 | 14 |
| GPT-5.6 Sol, Large Models Baseline 1 | 300 | 0.24 | 0.24 | -0.002 (-0.042 to +0.035) | 0.000010 | 0.000040 | yes | 2 | 16 |
| GPT-5.6 Sol, Large Models Baseline 2 | 300 | 0.26 | 0.25 | -0.004 (-0.044 to +0.035) | 0.000010 | 0.000040 | yes | 4 | 24 |

Order does not matter for either large model in either baseline: every adjusted p-value is under 0.05, and under the design's 0.025 as well.

The test changes the order once per play, so it cannot show that no order at all matters. It supports the paper's use of the large models' usual-order replies against the small models' replies over every order (H1 in results/equal_weights_scores.md).
