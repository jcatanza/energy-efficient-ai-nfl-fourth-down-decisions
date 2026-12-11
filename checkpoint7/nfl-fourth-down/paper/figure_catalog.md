# Figures for the paper: a reference

Written by `paper/build_figure_catalog.py`; edit the captions there, not here.

Every figure in the repository, as a reference for the paper. Each entry says what the figure shows, the data behind it, the script that draws it, the documents that use it, and whether it is current or superseded. Current figures come first. The catalog names every system by the study's letters, A to H, B+H and C+H. Since 21 November 2026, Lu Zhu's figure files and the labels inside her images use letters of her own, so each entry's title gives the system the figure shows.
There are 38 figures: 30 current and 8 superseded.

| # | Figure | Status |
|---|---|---|
| 1 | Reduction in win probability lost against Condition A | Current |
| 2 | Win probability lost against cost, estimated energy and response time | Current |
| 3 | Small models in systems B, C, G, B+H and C+H | Current |
| 4 | Invalid replies of the small models | Current |
| 5 | Small models in system D | Current |
| 6 | Each small model's improvement over system B, in C, G, B+H and C+H | Current |
| 7 | The two large models in systems E and F | Current |
| 8 | Preference for the first position, 2-action plays | Current |
| 9 | Preference for the first position, 3-action plays | Current |
| 10 | Accuracy and loss by order of the actions, system B, 2-action plays | Current |
| 11 | Accuracy and loss by order of the actions, system B, 3-action plays | Current |
| 12 | Accuracy and loss by order of the actions, system C, 2-action plays | Current |
| 13 | Accuracy and loss by order of the actions, system C, 3-action plays | Current |
| 14 | Accuracy and loss by order of the actions, system G, 2-action plays | Current |
| 15 | Accuracy and loss by order of the actions, system G, 3-action plays | Current |
| 16 | Accuracy and loss by order of the actions, system D, 2-action plays | Current |
| 17 | Accuracy and loss by order of the actions, system D, 3-action plays | Current |
| 18 | Figure 4: win probability given up against model size | Current |
| 19 | Figure 5: win probability given up against cost | Current |
| 20 | Each small model's improvement over system B, in C, G, B+H and C+H, all 449 plays | Current |
| 21 | Preference for the first position, 2-action plays, all 449 plays | Current |
| 22 | Preference for the first position, 3-action plays, all 449 plays | Current |
| 23 | Accuracy and loss by order of the actions, system B, 2-action plays, all 449 plays | Current |
| 24 | Accuracy and loss by order of the actions, system B, 3-action plays, all 449 plays | Current |
| 25 | Accuracy and loss by order of the actions, system C, 2-action plays, all 449 plays | Current |
| 26 | Accuracy and loss by order of the actions, system C, 3-action plays, all 449 plays | Current |
| 27 | Accuracy and loss by order of the actions, system G, 2-action plays, all 449 plays | Current |
| 28 | Accuracy and loss by order of the actions, system G, 3-action plays, all 449 plays | Current |
| 29 | Accuracy and loss by order of the actions, system D, 2-action plays, all 449 plays | Current |
| 30 | Accuracy and loss by order of the actions, system D, 3-action plays, all 449 plays | Current |
| 31 | Reduction in win probability lost against Condition A, as Lu Zhu drew it | Superseded by the paper's Figure 2, which counts every play the same |
| 32 | Figure 4: win probability given up against model size | Superseded by the equal-weights figure of the same number: drawn from Table 4 under the real 2026 mix (study log entry 74) |
| 33 | Figure 5: win probability given up against cost | Superseded by the equal-weights figure of the same number: drawn from Table 4 under the real 2026 mix (study log entry 74) |
| 34 | Figure 4 of the Phase 3 report: size, on the 200 plays | Superseded by Figure 4 from Table 4 |
| 35 | Figure 5 of the Phase 3 report: cost, on the 200 plays | Superseded by Figure 5 from Table 4 |
| 36 | Figure 1 of the Phase 2 report: size, on the 50 plays | Superseded by Figure 4 from Table 4 |
| 37 | Figure 2 of the Phase 2 report: cost, on the 50 plays | Superseded by Figure 5 from Table 4 |
| 38 | Figure 3 of the Phase 2 report: close and clear plays | Superseded: Table 4 weights close, between and clear plays by the real mix |

## 1. Reduction in win probability lost against Condition A

![Reduction in win probability lost against Condition A](../../../checkpoint7/nfl-fourth-down/paper_emc2/figure2_449.png)

- **What it shows:** The EMC2 paper's Figure 2, on all 449 plays: for each of the ten small models, Condition A's loss minus the loss in Conditions B to E, with pointwise 95% ranges. A filled marker passes the Holm-adjusted test at 0.05, over all 40 comparisons. The models carry the paper's names.
- **Data:** `checkpoint7/nfl-fourth-down/results/emc2_figure2_data_449.csv`, every play counting the same (study log entry 92).
- **Drawn by:** `checkpoint7/nfl-fourth-down/paper_emc2/figure2.py`
- **Used in:** The EMC2 paper's Figure 2, from 11 December 2026.
- **Status:** Current
- **File:** `checkpoint7/nfl-fourth-down/paper_emc2/figure2_449.png`

## 2. Win probability lost against cost, estimated energy and response time

![Win probability lost against cost, estimated energy and response time](../../../checkpoint7/nfl-fourth-down/paper_emc2/figure3_449.png)

- **What it shows:** The EMC2 paper's Figure 3, on all 449 plays: the 38 of 54 model/condition configurations that give up less than 1 point per play, against cost per 1,000 calls, estimated energy per 1,000 calls and response time. A gray line joins the configurations that no other one beats on both measures of a panel.
- **Data:** `checkpoint7/nfl-fourth-down/results/emc2_figure3_data_449.csv`, every play counting the same (study log entries 81 and 82).
- **Drawn by:** `checkpoint7/nfl-fourth-down/paper_emc2/figure3.py`
- **Used in:** The EMC2 paper's Figure 3.
- **Status:** Current
- **File:** `checkpoint7/nfl-fourth-down/paper_emc2/figure3_449.png`

## 3. Small models in systems B, C, G, B+H and C+H

![Small models in systems B, C, G, B+H and C+H](../../../checkpoint8/test-results-and-graphs/model_performance_tests_A_to_E.png)

- **What it shows:** Each small model's mean win probability lost in the five systems, largest model first. Lu Zhu redrew it on 24 November (8d508be) to add the B+H and C+H bars of Qwen3.5-9B with its reasoning on, from its run of 22 November. Replaces `model_performance_BCDG.png`, deleted on 21 November.
- **Data:** `checkpoint8/test-results-and-graphs/model_performance.csv` (written by `model_performance.py`; not kept in the repo), one row per call: both play sets, balanced for the order of the actions, valid replies only. Plays count equally, not by the real 2026 mix, so the figures differ from Table 4's.
- **Drawn by:** `checkpoint8/test-results-and-graphs/graphs.ipynb`, by Lu Zhu, cell 7
- **Used in:** Lu Zhu's graphs notebook.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/model_performance_tests_A_to_E.png`

## 4. Invalid replies of the small models

![Invalid replies of the small models](../../../checkpoint8/test-results-and-graphs/invalid-results-rates.png)

- **What it shows:** Each small model's share of invalid replies, its failed calls over all its calls, in systems B, C, G, B+H, C+H and D together. Qwen3.5-9B with its reasoning on counts 9,024 calls, without its B+H and C+H run of 22 November. A last bar shows the 4-bit run of Gemma 4 26B A4B on Colab, 1,800 calls scored in study log entry 29. Lu Zhu added it on 22 November, when she deleted `model_performance_D.png` and `model_performance_E.png`, the charts of B+H and C+H alone.
- **Data:** `checkpoint8/test-results-and-graphs/model_performance.csv` (written by `model_performance.py`; not kept in the repo), one row per call, invalid replies included.
- **Drawn by:** `checkpoint8/test-results-and-graphs/graphs.ipynb`, by Lu Zhu, cell 8. No code in the repository saves this file.
- **Used in:** Lu Zhu's graphs notebook.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/invalid-results-rates.png`

## 5. Small models in system D

![Small models in system D](../../../checkpoint8/test-results-and-graphs/model_performance_small_baseline.png)

- **What it shows:** Each small model's mean win probability lost in system D, whose prompt holds nfl4th's win probability after each action, largest model first.
- **Data:** `checkpoint8/test-results-and-graphs/model_performance.csv` (written by `model_performance.py`; not kept in the repo), one row per call: both play sets, balanced for the order of the actions, valid replies only. Plays count equally, not by the real 2026 mix, so the figures differ from Table 4's.
- **Drawn by:** `checkpoint8/test-results-and-graphs/graphs.ipynb`, by Lu Zhu, cell 5
- **Used in:** Lu Zhu's graphs notebook.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/model_performance_small_baseline.png`

## 6. Each small model's improvement over system B, in C, G, B+H and C+H

![Each small model's improvement over system B, in C, G, B+H and C+H](../../../checkpoint8/test-results-and-graphs/model_improvement_A_reference.png)

- **What it shows:** How much less win probability each small model gives up in systems C, G, B+H and C+H than in system B: one mark per system, with pointwise 95% intervals. Filled markers have a Holm-adjusted p under 0.05 within Lu Zhu's own count of 76 results, which is not one of the study's Holm counts, so the marks are not the study's verdicts. Replaces `model_improvement_BC_BG.png`, deleted on 21 November.
- **Data:** `checkpoint8/test-results-and-graphs/confidence_interval_analysis.csv`, rows that redraw plays: balanced for order, valid replies only, with close, between and clear plays weighted one third each.
- **Drawn by:** `checkpoint8/test-results-and-graphs/graphs.ipynb`, by Lu Zhu, cell 12
- **Used in:** Lu Zhu's graphs notebook.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/model_improvement_A_reference.png`

## 7. The two large models in systems E and F

![The two large models in systems E and F](../../../checkpoint8/test-results-and-graphs/model_performance_large_baselines.png)

- **What it shows:** Claude Opus 5.5's and GPT-5.6 Sol's mean win probability lost in E and F. Replaces `model_performance_EF.png`, deleted on 21 November.
- **Data:** `checkpoint8/test-results-and-graphs/model_performance.csv` (written by `model_performance.py`; not kept in the repo): both play sets, the usual order only, because the large models answered only that order; valid replies only.
- **Drawn by:** `checkpoint8/test-results-and-graphs/graphs.ipynb`, by Lu Zhu, cell 6
- **Used in:** Lu Zhu's graphs notebook.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/model_performance_large_baselines.png`

## 8. Preference for the first position, 2-action plays

![Preference for the first position, 2-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_2_options.png)

- **What it shows:** Lift: how much more often a model picks the same action on the same play when that action is listed first rather than later, in percentage points. Three panels: all offered actions, nfl4th's best action, and the other actions. Each dot is one model in one system, with a 95% interval that redraws whole games. The systems are B, C, G and D.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.csv`, from the runs in every order of the actions.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_2_options.png`

## 9. Preference for the first position, 3-action plays

![Preference for the first position, 3-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_3_options.png)

- **What it shows:** As the 2-action figure, for plays with three actions.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.csv`, from the runs in every order of the actions.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_3_options.png`

## 10. Accuracy and loss by order of the actions, system B, 2-action plays

![Accuracy and loss by order of the actions, system B, 2-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_A_2.png)

- **What it shows:** For system B and plays with 2 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv`.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_A_2.png`

## 11. Accuracy and loss by order of the actions, system B, 3-action plays

![Accuracy and loss by order of the actions, system B, 3-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_A_3.png)

- **What it shows:** For system B and plays with 3 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv`.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_A_3.png`

## 12. Accuracy and loss by order of the actions, system C, 2-action plays

![Accuracy and loss by order of the actions, system C, 2-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_B_2.png)

- **What it shows:** For system C and plays with 2 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv`.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_B_2.png`

## 13. Accuracy and loss by order of the actions, system C, 3-action plays

![Accuracy and loss by order of the actions, system C, 3-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_B_3.png)

- **What it shows:** For system C and plays with 3 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv`.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_B_3.png`

## 14. Accuracy and loss by order of the actions, system G, 2-action plays

![Accuracy and loss by order of the actions, system G, 2-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_C_2.png)

- **What it shows:** For system G and plays with 2 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv`.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_C_2.png`

## 15. Accuracy and loss by order of the actions, system G, 3-action plays

![Accuracy and loss by order of the actions, system G, 3-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_C_3.png)

- **What it shows:** For system G and plays with 3 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv`.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_C_3.png`

## 16. Accuracy and loss by order of the actions, system D, 2-action plays

![Accuracy and loss by order of the actions, system D, 2-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_F_2.png)

- **What it shows:** For system D and plays with 2 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv`.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_F_2.png`

## 17. Accuracy and loss by order of the actions, system D, 3-action plays

![Accuracy and loss by order of the actions, system D, 3-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_F_3.png)

- **What it shows:** For system D and plays with 3 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv`.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_F_3.png`

## 18. Figure 4: win probability given up against model size

![Figure 4: win probability given up against model size](../../../checkpoint7/nfl-fourth-down/figures/fig4_size_equal_weights.png)

- **What it shows:** All twelve models. The ten small models in Conditions A and B come in order of size within two groups: the models that answer without reasoning, and the reasoning models. The two large models in Large Models Baseline 1 and 2 follow in a third group, with no size, because Anthropic and OpenAI do not publish their sizes. Lines mark the critical value, 1.0, and the heuristic-rules program, 0.24.
- **Data:** `checkpoint7/nfl-fourth-down/results/equal_weights_scores.csv`: each model+condition's figure and 95% range, with every play counting the same (study log entry 81), every order for a small model and the usual order for a large one, and 100,000 play-by-play redraws.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures_equal_weights.py`
- **Used in:** Planned for the paper's H2 and H3 results; study log entry 74.
- **Status:** Current
- **File:** `checkpoint7/nfl-fourth-down/figures/fig4_size_equal_weights.png`

## 19. Figure 5: win probability given up against cost

![Figure 5: win probability given up against cost](../../../checkpoint7/nfl-fourth-down/figures/fig5_cost_equal_weights.png)

- **What it shows:** All twelve models. Every model billed through OpenRouter comes in order of its cost per 1,000 decisions, in Conditions A and B, or Large Models Baseline 1 and 2 for the two large models. The costs run from $0.017 to $8.21. Qwen 2.5 7B follows in a last slot, after a divider, with no cost: its runs were on Colab, which bills the card's time, not each call.
- **Data:** `checkpoint7/nfl-fourth-down/results/equal_weights_scores.csv`: each model+condition's figure and 95% range, with every play counting the same (study log entry 81), every order for a small model and the usual order for a large one, and 100,000 play-by-play redraws. Each cost comes from the same calls as its point.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures_equal_weights.py`
- **Used in:** Planned for the paper's H2 and H3 results; study log entry 74.
- **Status:** Current
- **File:** `checkpoint7/nfl-fourth-down/figures/fig5_cost_equal_weights.png`

## 20. Each small model's improvement over system B, in C, G, B+H and C+H, all 449 plays

![Each small model's improvement over system B, in C, G, B+H and C+H, all 449 plays](../../../checkpoint8/test-results-and-graphs/plays_449/model_improvement_A_reference.png)

- **What it shows:** How much less win probability each small model gives up in systems C, G, B+H and C+H than in system B, on all 449 plays: one mark per system, with pointwise 95% intervals. Filled markers have a Holm-adjusted p under 0.05 within Lu Zhu's count of 40 results.
- **Data:** `checkpoint8/test-results-and-graphs/plays_449/confidence_interval_analysis.csv`, rows that redraw plays: balanced for order, valid replies only, with close, between and clear plays weighted one third each. All 449 plays (study log entry 80).
- **Drawn by:** `checkpoint8/test-results-and-graphs/graphs.ipynb`, by Lu Zhu, cell 12
- **Used in:** Not yet used in a document.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/plays_449/model_improvement_A_reference.png`

## 21. Preference for the first position, 2-action plays, all 449 plays

![Preference for the first position, 2-action plays, all 449 plays](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_2_options.png)

- **What it shows:** Lift: how much more often a model picks the same action on the same play when that action is listed first rather than later, in percentage points. Three panels: all offered actions, nfl4th's best action, and the other actions. Each dot is one model in one system, with a 95% interval that redraws whole games. The systems are B, C, G and D. This one is drawn on all 449 plays.
- **Data:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias.csv`, from the runs in every order of the actions. All 449 plays (study log entry 80).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Not yet used in a document.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_2_options.png`

## 22. Preference for the first position, 3-action plays, all 449 plays

![Preference for the first position, 3-action plays, all 449 plays](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_3_options.png)

- **What it shows:** As the 2-action figure, for plays with three actions. This one is drawn on all 449 plays.
- **Data:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias.csv`, from the runs in every order of the actions. All 449 plays (study log entry 80).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Not yet used in a document.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_3_options.png`

## 23. Accuracy and loss by order of the actions, system B, 2-action plays, all 449 plays

![Accuracy and loss by order of the actions, system B, 2-action plays, all 449 plays](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_A_2.png)

- **What it shows:** For system B and plays with 2 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position. This one is drawn on all 449 plays.
- **Data:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_order_comparison.csv`. All 449 plays (study log entry 80).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Not yet used in a document.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_A_2.png`

## 24. Accuracy and loss by order of the actions, system B, 3-action plays, all 449 plays

![Accuracy and loss by order of the actions, system B, 3-action plays, all 449 plays](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_A_3.png)

- **What it shows:** For system B and plays with 3 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position. This one is drawn on all 449 plays.
- **Data:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_order_comparison.csv`. All 449 plays (study log entry 80).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Not yet used in a document.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_A_3.png`

## 25. Accuracy and loss by order of the actions, system C, 2-action plays, all 449 plays

![Accuracy and loss by order of the actions, system C, 2-action plays, all 449 plays](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_B_2.png)

- **What it shows:** For system C and plays with 2 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position. This one is drawn on all 449 plays.
- **Data:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_order_comparison.csv`. All 449 plays (study log entry 80).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Not yet used in a document.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_B_2.png`

## 26. Accuracy and loss by order of the actions, system C, 3-action plays, all 449 plays

![Accuracy and loss by order of the actions, system C, 3-action plays, all 449 plays](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_B_3.png)

- **What it shows:** For system C and plays with 3 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position. This one is drawn on all 449 plays.
- **Data:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_order_comparison.csv`. All 449 plays (study log entry 80).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Not yet used in a document.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_B_3.png`

## 27. Accuracy and loss by order of the actions, system G, 2-action plays, all 449 plays

![Accuracy and loss by order of the actions, system G, 2-action plays, all 449 plays](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_C_2.png)

- **What it shows:** For system G and plays with 2 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position. This one is drawn on all 449 plays.
- **Data:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_order_comparison.csv`. All 449 plays (study log entry 80).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Not yet used in a document.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_C_2.png`

## 28. Accuracy and loss by order of the actions, system G, 3-action plays, all 449 plays

![Accuracy and loss by order of the actions, system G, 3-action plays, all 449 plays](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_C_3.png)

- **What it shows:** For system G and plays with 3 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position. This one is drawn on all 449 plays.
- **Data:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_order_comparison.csv`. All 449 plays (study log entry 80).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Not yet used in a document.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_C_3.png`

## 29. Accuracy and loss by order of the actions, system D, 2-action plays, all 449 plays

![Accuracy and loss by order of the actions, system D, 2-action plays, all 449 plays](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_F_2.png)

- **What it shows:** For system D and plays with 2 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position. This one is drawn on all 449 plays.
- **Data:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_order_comparison.csv`. All 449 plays (study log entry 80).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Not yet used in a document.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_F_2.png`

## 30. Accuracy and loss by order of the actions, system D, 3-action plays, all 449 plays

![Accuracy and loss by order of the actions, system D, 3-action plays, all 449 plays](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_F_3.png)

- **What it shows:** For system D and plays with 3 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position. This one is drawn on all 449 plays.
- **Data:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_order_comparison.csv`. All 449 plays (study log entry 80).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Not yet used in a document.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_F_3.png`

## 31. Reduction in win probability lost against Condition A, as Lu Zhu drew it

![Reduction in win probability lost against Condition A, as Lu Zhu drew it](../../../checkpoint7/nfl-fourth-down/paper_emc2/figure2_as_drawn_449.png)

- **What it shows:** The picture the EMC2 paper had as Figure 2 until 11 December 2026, redrawn from Lu Zhu's table to show that the program reproduces it: each kind of play counting one third, the models' short identifiers and no legend entry for filled markers.
- **Data:** `checkpoint8/test-results-and-graphs/plays_449/confidence_interval_analysis.csv`, each kind of play counting one third (study log entries 89 and 92).
- **Drawn by:** `checkpoint7/nfl-fourth-down/paper_emc2/figure2.py --as-drawn`, after cell 12 of Lu Zhu's notebook
- **Used in:** No current document; the check behind the paper's new Figure 2.
- **Status:** Superseded by the paper's Figure 2, which counts every play the same
- **File:** `checkpoint7/nfl-fourth-down/paper_emc2/figure2_as_drawn_449.png`

## 32. Figure 4: win probability given up against model size

![Figure 4: win probability given up against model size](../../../checkpoint7/nfl-fourth-down/figures/fig4_size_table4.png)

- **What it shows:** All twelve models. The ten small models in systems B and C come in order of size within two groups: the models that answer without reasoning, and the reasoning models. The two large models in systems E and F follow in a third group, with no size, because Anthropic and OpenAI do not publish their sizes. Lines mark the critical value, 1.0, and System H, 0.22.
- **Data:** Table 4: all 300 plays of 2026, re-averaged to the real mix of plays, balanced for the order of the actions where every order was asked; each 95% range redraws whole games.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures_table4.py`
- **Used in:** Planned for the paper's H3 results (outline revision 7); study log entries 57 and 66.
- **Status:** Superseded by the equal-weights figure of the same number: drawn from Table 4 under the real 2026 mix (study log entry 74)
- **File:** `checkpoint7/nfl-fourth-down/figures/fig4_size_table4.png`

## 33. Figure 5: win probability given up against cost

![Figure 5: win probability given up against cost](../../../checkpoint7/nfl-fourth-down/figures/fig5_cost_table4.png)

- **What it shows:** All twelve models. Every model billed through OpenRouter comes in order of its cost per 1,000 decisions, in systems B and C, or E and F for the two large models. The costs run from $0.017 to $8.21. Qwen 2.5 7B follows in a last slot, after a divider, with no cost: its runs were on Colab, which bills the card's time, not each call.
- **Data:** Table 4: all 300 plays of 2026, re-averaged to the real mix of plays, balanced for the order of the actions where every order was asked; each 95% range redraws whole games. Each cost comes from the same calls as its point.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures_table4.py`
- **Used in:** Planned for the paper's H3 results (outline revision 7); study log entries 57 and 66.
- **Status:** Superseded by the equal-weights figure of the same number: drawn from Table 4 under the real 2026 mix (study log entry 74)
- **File:** `checkpoint7/nfl-fourth-down/figures/fig5_cost_table4.png`

## 34. Figure 4 of the Phase 3 report: size, on the 200 plays

![Figure 4 of the Phase 3 report: size, on the 200 plays](../../../checkpoint7/nfl-fourth-down/figures/fig4_size_200.png)

- **What it shows:** Small models by size in systems B and C, including the three models that later left the study, with the gradient-boosted trees as a reference line.
- **Data:** The 200 test plays alone, in the usual order, weighted equally.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures_200.py`
- **Used in:** `checkpoint7/nfl-fourth-down/nfl_phase3_report_2026-11-11.md`.
- **Status:** Superseded by Figure 4 from Table 4
- **File:** `checkpoint7/nfl-fourth-down/figures/fig4_size_200.png`

## 35. Figure 5 of the Phase 3 report: cost, on the 200 plays

![Figure 5 of the Phase 3 report: cost, on the 200 plays](../../../checkpoint7/nfl-fourth-down/figures/fig5_cost_200.png)

- **What it shows:** Models in order of cost, in systems B and C, or E and F.
- **Data:** The 200 test plays alone, in the usual order, weighted equally.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures_200.py`
- **Used in:** `checkpoint7/nfl-fourth-down/nfl_phase3_report_2026-11-11.md`.
- **Status:** Superseded by Figure 5 from Table 4
- **File:** `checkpoint7/nfl-fourth-down/figures/fig5_cost_200.png`

## 36. Figure 1 of the Phase 2 report: size, on the 50 plays

![Figure 1 of the Phase 2 report: size, on the 50 plays](../../../checkpoint7/nfl-fourth-down/figures/fig1_size.png)

- **What it shows:** The seven small models of the time by size, one series per condition.
- **Data:** The first 50 study plays; each 95% range redraws plays.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures.py`
- **Used in:** `checkpoint7/nfl-fourth-down/nfl_phase2_report_2026-11-10.md` and `nfl_trial_report_for_ian_2026-11-10.md`.
- **Status:** Superseded by Figure 4 from Table 4
- **File:** `checkpoint7/nfl-fourth-down/figures/fig1_size.png`

## 37. Figure 2 of the Phase 2 report: cost, on the 50 plays

![Figure 2 of the Phase 2 report: cost, on the 50 plays](../../../checkpoint7/nfl-fourth-down/figures/fig2_cost.png)

- **What it shows:** All nine models of the time by cost, with the game situation only (B and E).
- **Data:** The first 50 study plays.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures.py`
- **Used in:** `checkpoint7/nfl-fourth-down/nfl_phase2_report_2026-11-10.md` and `nfl_trial_report_for_ian_2026-11-10.md`.
- **Status:** Superseded by Figure 5 from Table 4
- **File:** `checkpoint7/nfl-fourth-down/figures/fig2_cost.png`

## 38. Figure 3 of the Phase 2 report: close and clear plays

![Figure 3 of the Phase 2 report: close and clear plays](../../../checkpoint7/nfl-fourth-down/figures/fig3_kind.png)

- **What it shows:** Figure 1's game-situation series split into close and clear plays, with the two large models added.
- **Data:** The first 50 study plays.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures.py`
- **Used in:** `checkpoint7/nfl-fourth-down/nfl_phase2_report_2026-11-10.md` and `nfl_trial_report_for_ian_2026-11-10.md`.
- **Status:** Superseded: Table 4 weights close, between and clear plays by the real mix
- **File:** `checkpoint7/nfl-fourth-down/figures/fig3_kind.png`
