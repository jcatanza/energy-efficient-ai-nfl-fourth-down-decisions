# Figures for the paper: a reference

Written by `paper/build_figure_catalog.py`; edit the captions there, not here.

Every figure in the repository, as a reference for the paper. Each entry says what the figure shows, the data behind it, the script that draws it, the documents that use it, and whether it is current or superseded. Current figures come first. Since 21 November 2026, Lu Zhu's figures name the systems by her own test letters: her Tests A to F are systems B, C, G, B+H, C+H and D, and her Large Models Baselines 1 and 2 are systems E and F.
There are 23 figures: 18 current and 5 superseded.

| # | Figure | Status |
|---|---|---|
| 1 | Figure 4: win probability given up against model size | Current |
| 2 | Figure 5: win probability given up against cost | Current |
| 3 | Small models in systems B, C, G, B+H and C+H (Lu Zhu's Tests A to E) | Current |
| 4 | Small models in B+H (Lu Zhu's Test D) | Current |
| 5 | Small models in C+H (Lu Zhu's Test E) | Current |
| 6 | Small models in system D (Lu Zhu's Small Models Baseline, Test F) | Current |
| 7 | Each small model's improvement over system B, in C, G, B+H and C+H | Current |
| 8 | The two large models in systems E and F (Lu Zhu's Large Models Baselines 1 and 2) | Current |
| 9 | Preference for the first position, 2-action plays | Current |
| 10 | Preference for the first position, 3-action plays | Current |
| 11 | Accuracy and loss by order of the actions, system B (Lu Zhu's Test A), 2-action plays | Current |
| 12 | Accuracy and loss by order of the actions, system B (Lu Zhu's Test A), 3-action plays | Current |
| 13 | Accuracy and loss by order of the actions, system C (Lu Zhu's Test B), 2-action plays | Current |
| 14 | Accuracy and loss by order of the actions, system C (Lu Zhu's Test B), 3-action plays | Current |
| 15 | Accuracy and loss by order of the actions, system G (Lu Zhu's Test C), 2-action plays | Current |
| 16 | Accuracy and loss by order of the actions, system G (Lu Zhu's Test C), 3-action plays | Current |
| 17 | Accuracy and loss by order of the actions, system D (Lu Zhu's Test F), 2-action plays | Current |
| 18 | Accuracy and loss by order of the actions, system D (Lu Zhu's Test F), 3-action plays | Current |
| 19 | Figure 4 of the Phase 3 report: size, on the 200 plays | Superseded by Figure 4 from Table 4 |
| 20 | Figure 5 of the Phase 3 report: cost, on the 200 plays | Superseded by Figure 5 from Table 4 |
| 21 | Figure 1 of the Phase 2 report: size, on the 50 plays | Superseded by Figure 4 from Table 4 |
| 22 | Figure 2 of the Phase 2 report: cost, on the 50 plays | Superseded by Figure 5 from Table 4 |
| 23 | Figure 3 of the Phase 2 report: close and clear plays | Superseded: Table 4 weights close, between and clear plays by the real mix |

## 1. Figure 4: win probability given up against model size

![Figure 4: win probability given up against model size](../../../checkpoint7/nfl-fourth-down/figures/fig4_size_table4.png)

- **What it shows:** The ten small models in systems B and C, in order of size within two groups: the models that answer without reasoning, and the reasoning models. Lines mark the critical value, 1.0, and System H, 0.22.
- **Data:** Table 4: all 300 plays of 2026, re-averaged to the real mix of plays, balanced for the order of the actions where every order was asked; each 95% range redraws whole games.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures_table4.py`
- **Used in:** Planned for the paper's H3 results (outline revision 7); study log entry 57.
- **Status:** Current
- **File:** `checkpoint7/nfl-fourth-down/figures/fig4_size_table4.png`

## 2. Figure 5: win probability given up against cost

![Figure 5: win probability given up against cost](../../../checkpoint7/nfl-fourth-down/figures/fig5_cost_table4.png)

- **What it shows:** Every model billed through OpenRouter, in order of its cost per 1,000 decisions, in systems B and C, or E and F for the two large models. The costs run from $0.017 to $8.21. Qwen 2.5 7B is left out, because its runs on Colab had no bill.
- **Data:** Table 4: all 300 plays of 2026, re-averaged to the real mix of plays, balanced for the order of the actions where every order was asked; each 95% range redraws whole games. Each cost comes from the same calls as its point.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures_table4.py`
- **Used in:** Planned for the paper's H3 results (outline revision 7); study log entry 57.
- **Status:** Current
- **File:** `checkpoint7/nfl-fourth-down/figures/fig5_cost_table4.png`

## 3. Small models in systems B, C, G, B+H and C+H (Lu Zhu's Tests A to E)

![Small models in systems B, C, G, B+H and C+H (Lu Zhu's Tests A to E)](../../../checkpoint8/test-results-and-graphs/model_performance_tests_A_to_E.png)

- **What it shows:** Each small model's mean win probability lost in the five systems, largest model first. Qwen3.5-9B with its reasoning on has no B+H or C+H bars, because it has not answered those trials. Replaces `model_performance_BCDG.png`, deleted on 21 November.
- **Data:** `checkpoint8/test-results-and-graphs/model_performance.csv`, one row per call: both play sets, balanced for the order of the actions, valid replies only. Plays count equally, not by the real 2026 mix, so the figures differ from Table 4's.
- **Drawn by:** `checkpoint8/test-results-and-graphs/graphs.ipynb`, by Lu Zhu, cell 7
- **Used in:** Lu Zhu's graphs notebook.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/model_performance_tests_A_to_E.png`

## 4. Small models in B+H (Lu Zhu's Test D)

![Small models in B+H (Lu Zhu's Test D)](../../../checkpoint8/test-results-and-graphs/model_performance_D.png)

- **What it shows:** Each small model's mean win probability lost in B+H, best first, with its valid calls and plays. A line marks 1.0, which the figure says is not a test.
- **Data:** `checkpoint8/test-results-and-graphs/model_performance.csv`, one row per call: both play sets, balanced for the order of the actions, valid replies only. Plays count equally, not by the real 2026 mix, so the figures differ from Table 4's.
- **Drawn by:** `checkpoint8/test-results-and-graphs/graphs.ipynb`, by Lu Zhu, cell 4, which shows one such chart per test. No code in the repository saves this file.
- **Used in:** Lu Zhu's graphs notebook.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/model_performance_D.png`

## 5. Small models in C+H (Lu Zhu's Test E)

![Small models in C+H (Lu Zhu's Test E)](../../../checkpoint8/test-results-and-graphs/model_performance_E.png)

- **What it shows:** Each small model's mean win probability lost in C+H, best first, with its valid calls and plays. A line marks 1.0, which the figure says is not a test.
- **Data:** `checkpoint8/test-results-and-graphs/model_performance.csv`, one row per call: both play sets, balanced for the order of the actions, valid replies only. Plays count equally, not by the real 2026 mix, so the figures differ from Table 4's.
- **Drawn by:** `checkpoint8/test-results-and-graphs/graphs.ipynb`, by Lu Zhu, cell 4, which shows one such chart per test. No code in the repository saves this file.
- **Used in:** Lu Zhu's graphs notebook.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/model_performance_E.png`

## 6. Small models in system D (Lu Zhu's Small Models Baseline, Test F)

![Small models in system D (Lu Zhu's Small Models Baseline, Test F)](../../../checkpoint8/test-results-and-graphs/model_performance_small_baseline.png)

- **What it shows:** Each small model's mean win probability lost in system D, whose prompt holds nfl4th's win probability after each action, largest model first.
- **Data:** `checkpoint8/test-results-and-graphs/model_performance.csv`, one row per call: both play sets, balanced for the order of the actions, valid replies only. Plays count equally, not by the real 2026 mix, so the figures differ from Table 4's.
- **Drawn by:** `checkpoint8/test-results-and-graphs/graphs.ipynb`, by Lu Zhu, cell 5
- **Used in:** Lu Zhu's graphs notebook.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/model_performance_small_baseline.png`

## 7. Each small model's improvement over system B, in C, G, B+H and C+H

![Each small model's improvement over system B, in C, G, B+H and C+H](../../../checkpoint8/test-results-and-graphs/model_improvement_A_reference.png)

- **What it shows:** How much less win probability each small model gives up in each system than in system B, with pointwise 95% intervals; Lu Zhu labels the four comparisons A-B to A-E. Filled markers have a Holm-adjusted p under 0.05 within her own count of 76 results, which is not one of the study's Holm counts, so the marks are not the study's verdicts. Replaces `model_improvement_BC_BG.png`, deleted on 21 November.
- **Data:** `checkpoint8/test-results-and-graphs/confidence_interval_analysis.csv`, rows that redraw plays: balanced for order, valid replies only, with close, between and clear plays weighted one third each.
- **Drawn by:** `checkpoint8/test-results-and-graphs/graphs.ipynb`, by Lu Zhu, cell 12
- **Used in:** Lu Zhu's graphs notebook.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/model_improvement_A_reference.png`

## 8. The two large models in systems E and F (Lu Zhu's Large Models Baselines 1 and 2)

![The two large models in systems E and F (Lu Zhu's Large Models Baselines 1 and 2)](../../../checkpoint8/test-results-and-graphs/model_performance_large_baselines.png)

- **What it shows:** Claude Opus 5.5's and GPT-5.6 Sol's mean win probability lost in E and F. Replaces `model_performance_EF.png`, deleted on 21 November.
- **Data:** `checkpoint8/test-results-and-graphs/model_performance.csv`: both play sets, the usual order only, because the large models answered only that order; valid replies only.
- **Drawn by:** `checkpoint8/test-results-and-graphs/graphs.ipynb`, by Lu Zhu, cell 6
- **Used in:** Lu Zhu's graphs notebook.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/model_performance_large_baselines.png`

## 9. Preference for the first position, 2-action plays

![Preference for the first position, 2-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_2_options.png)

- **What it shows:** Lift: how much more often a model picks the same action on the same play when that action is listed first rather than later, in percentage points. Three panels: all offered actions, nfl4th's best action, and the other actions. Each dot is one model in one system, with a 95% interval that redraws whole games. The systems are B, C, G and D, labeled with Lu Zhu's Tests A, B, C and F.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.csv`, from the runs in every order of the actions.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_2_options.png`

## 10. Preference for the first position, 3-action plays

![Preference for the first position, 3-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_3_options.png)

- **What it shows:** As the 2-action figure, for plays with three actions.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.csv`, from the runs in every order of the actions.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_3_options.png`

## 11. Accuracy and loss by order of the actions, system B (Lu Zhu's Test A), 2-action plays

![Accuracy and loss by order of the actions, system B (Lu Zhu's Test A), 2-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_A_2.png)

- **What it shows:** For system B and plays with 2 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv`.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_A_2.png`

## 12. Accuracy and loss by order of the actions, system B (Lu Zhu's Test A), 3-action plays

![Accuracy and loss by order of the actions, system B (Lu Zhu's Test A), 3-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_A_3.png)

- **What it shows:** For system B and plays with 3 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv`.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_A_3.png`

## 13. Accuracy and loss by order of the actions, system C (Lu Zhu's Test B), 2-action plays

![Accuracy and loss by order of the actions, system C (Lu Zhu's Test B), 2-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_B_2.png)

- **What it shows:** For system C and plays with 2 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv`.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_B_2.png`

## 14. Accuracy and loss by order of the actions, system C (Lu Zhu's Test B), 3-action plays

![Accuracy and loss by order of the actions, system C (Lu Zhu's Test B), 3-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_B_3.png)

- **What it shows:** For system C and plays with 3 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv`.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_B_3.png`

## 15. Accuracy and loss by order of the actions, system G (Lu Zhu's Test C), 2-action plays

![Accuracy and loss by order of the actions, system G (Lu Zhu's Test C), 2-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_C_2.png)

- **What it shows:** For system G and plays with 2 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv`.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_C_2.png`

## 16. Accuracy and loss by order of the actions, system G (Lu Zhu's Test C), 3-action plays

![Accuracy and loss by order of the actions, system G (Lu Zhu's Test C), 3-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_C_3.png)

- **What it shows:** For system G and plays with 3 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv`.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_C_3.png`

## 17. Accuracy and loss by order of the actions, system D (Lu Zhu's Test F), 2-action plays

![Accuracy and loss by order of the actions, system D (Lu Zhu's Test F), 2-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_F_2.png)

- **What it shows:** For system D and plays with 2 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv`.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_F_2.png`

## 18. Accuracy and loss by order of the actions, system D (Lu Zhu's Test F), 3-action plays

![Accuracy and loss by order of the actions, system D (Lu Zhu's Test F), 3-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_F_3.png)

- **What it shows:** For system D and plays with 3 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv`.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb` and `position_bias.py`, by Lu Zhu
- **Used in:** Written by Lu Zhu's position-bias notebook; her page does not show it.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_F_3.png`

## 19. Figure 4 of the Phase 3 report: size, on the 200 plays

![Figure 4 of the Phase 3 report: size, on the 200 plays](../../../checkpoint7/nfl-fourth-down/figures/fig4_size_200.png)

- **What it shows:** Small models by size in systems B and C, including the three models that later left the study, with the gradient-boosted trees as a reference line.
- **Data:** The 200 test plays alone, in the usual order, weighted equally.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures_200.py`
- **Used in:** `checkpoint7/nfl-fourth-down/nfl_phase3_report_2026-11-11.md`.
- **Status:** Superseded by Figure 4 from Table 4
- **File:** `checkpoint7/nfl-fourth-down/figures/fig4_size_200.png`

## 20. Figure 5 of the Phase 3 report: cost, on the 200 plays

![Figure 5 of the Phase 3 report: cost, on the 200 plays](../../../checkpoint7/nfl-fourth-down/figures/fig5_cost_200.png)

- **What it shows:** Models in order of cost, in systems B and C, or E and F.
- **Data:** The 200 test plays alone, in the usual order, weighted equally.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures_200.py`
- **Used in:** `checkpoint7/nfl-fourth-down/nfl_phase3_report_2026-11-11.md`.
- **Status:** Superseded by Figure 5 from Table 4
- **File:** `checkpoint7/nfl-fourth-down/figures/fig5_cost_200.png`

## 21. Figure 1 of the Phase 2 report: size, on the 50 plays

![Figure 1 of the Phase 2 report: size, on the 50 plays](../../../checkpoint7/nfl-fourth-down/figures/fig1_size.png)

- **What it shows:** The seven small models of the time by size, one series per condition.
- **Data:** The first 50 study plays; each 95% range redraws plays.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures.py`
- **Used in:** `checkpoint7/nfl-fourth-down/nfl_phase2_report_2026-11-10.md` and `nfl_trial_report_for_ian_2026-11-10.md`.
- **Status:** Superseded by Figure 4 from Table 4
- **File:** `checkpoint7/nfl-fourth-down/figures/fig1_size.png`

## 22. Figure 2 of the Phase 2 report: cost, on the 50 plays

![Figure 2 of the Phase 2 report: cost, on the 50 plays](../../../checkpoint7/nfl-fourth-down/figures/fig2_cost.png)

- **What it shows:** All nine models of the time by cost, with the game situation only (B and E).
- **Data:** The first 50 study plays.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures.py`
- **Used in:** `checkpoint7/nfl-fourth-down/nfl_phase2_report_2026-11-10.md` and `nfl_trial_report_for_ian_2026-11-10.md`.
- **Status:** Superseded by Figure 5 from Table 4
- **File:** `checkpoint7/nfl-fourth-down/figures/fig2_cost.png`

## 23. Figure 3 of the Phase 2 report: close and clear plays

![Figure 3 of the Phase 2 report: close and clear plays](../../../checkpoint7/nfl-fourth-down/figures/fig3_kind.png)

- **What it shows:** Figure 1's game-situation series split into close and clear plays, with the two large models added.
- **Data:** The first 50 study plays.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures.py`
- **Used in:** `checkpoint7/nfl-fourth-down/nfl_phase2_report_2026-11-10.md` and `nfl_trial_report_for_ian_2026-11-10.md`.
- **Status:** Superseded: Table 4 weights close, between and clear plays by the real mix
- **File:** `checkpoint7/nfl-fourth-down/figures/fig3_kind.png`
