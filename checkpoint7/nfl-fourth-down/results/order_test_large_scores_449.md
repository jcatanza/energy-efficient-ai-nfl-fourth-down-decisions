# The order test of the large models

Written by `equal_weights/score_order_test.py` (study log entry 80); the method is in its docstring and the design is `equal_weights/order_test_design.md`. The new-order replies are 1,796 calls: 1,796 ok. Each figure is the win probability given up per play, in percentage points, with equal weights for close, between and clear plays. The shift is the new order minus the usual order, play by play.

| Large model and baseline | Plays | Usual order | New order | Shift (95% range) | p before Holm | Adjusted p (Holm over 4) | Order does not matter? | Plays with a new choice | Plays whose usual replies disagree |
|---|---|---|---|---|---|---|---|---|---|
| Claude Opus 5.5, Large Models Baseline 1 | 449 | 0.16 | 0.15 | -0.010 (-0.034 to +0.009) | 0.000010 | 0.000040 | yes | 4 | 15 |
| Claude Opus 5.5, Large Models Baseline 2 | 449 | 0.16 | 0.19 | +0.026 (-0.021 to +0.073) | 0.000010 | 0.000040 | yes | 6 | 23 |
| GPT-5.6 Sol, Large Models Baseline 1 | 449 | 0.31 | 0.32 | +0.015 (-0.034 to +0.076) | 0.000010 | 0.000040 | yes | 5 | 25 |
| GPT-5.6 Sol, Large Models Baseline 2 | 449 | 0.30 | 0.28 | -0.021 (-0.068 to +0.024) | 0.000010 | 0.000040 | yes | 6 | 38 |

Order does not matter for either large model in either baseline: every adjusted p-value is under 0.05, and under the design's 0.025 as well.

The test changes the order once per play, so it cannot show that no order at all matters. It supports the paper's use of the large models' usual-order replies against the small models' replies over every order (H1 in results/equal_weights_scores_449.md).
