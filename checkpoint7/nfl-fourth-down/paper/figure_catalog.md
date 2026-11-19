# Figures for the paper: a reference

Written by `paper/build_figure_catalog.py`; edit the captions there, not here.

Every figure in the repository, as a reference for the paper. Each entry says what the figure shows, the data behind it, the script that draws it, the documents that use it, and whether it is current or superseded. Current figures come first.
There are 20 figures: 15 current and 5 superseded.

| # | Figure | Status |
|---|---|---|
| 1 | Figure 4: win probability given up against model size | Current |
| 2 | Figure 5: win probability given up against cost | Current |
| 3 | Small models in systems B, C, D and G | Current |
| 4 | Each small model's improvement over system B, in C and in G | Current |
| 5 | The two large models in systems E and F | Current |
| 6 | Preference for the first position, 2-action plays | Current |
| 7 | Preference for the first position, 3-action plays | Current |
| 8 | Accuracy and loss by order of the actions, system B, 2-action plays | Current |
| 9 | Accuracy and loss by order of the actions, system B, 3-action plays | Current |
| 10 | Accuracy and loss by order of the actions, system C, 2-action plays | Current |
| 11 | Accuracy and loss by order of the actions, system C, 3-action plays | Current |
| 12 | Accuracy and loss by order of the actions, system D, 2-action plays | Current |
| 13 | Accuracy and loss by order of the actions, system D, 3-action plays | Current |
| 14 | Accuracy and loss by order of the actions, system G, 2-action plays | Current |
| 15 | Accuracy and loss by order of the actions, system G, 3-action plays | Current |
| 16 | Figure 4 of the Phase 3 report: size, on the 200 plays | Superseded by Figure 4 from Table 4 |
| 17 | Figure 5 of the Phase 3 report: cost, on the 200 plays | Superseded by Figure 5 from Table 4 |
| 18 | Figure 1 of the Phase 2 report: size, on the 50 plays | Superseded by Figure 4 from Table 4 |
| 19 | Figure 2 of the Phase 2 report: cost, on the 50 plays | Superseded by Figure 5 from Table 4 |
| 20 | Figure 3 of the Phase 2 report: close and clear plays | Superseded: Table 4 weights close, between and clear plays by the real mix |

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

## 3. Small models in systems B, C, D and G

![Small models in systems B, C, D and G](../../../checkpoint8/test-results-and-graphs/model_performance_BCDG.png)

- **What it shows:** Each small model's mean win probability lost in systems B, C, D and G.
- **Data:** `checkpoint8/test-results-and-graphs/model_performance.csv`, one row per call: both play sets, balanced for the order of the actions, valid replies only. Plays count equally, not by the real 2026 mix, so the figures differ from Table 4's.
- **Drawn by:** `checkpoint8/test-results-and-graphs/graphs.ipynb`, by Lu Zhu
- **Used in:** Lu Zhu's graphs notebook.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/model_performance_BCDG.png`

## 4. Each small model's improvement over system B, in C and in G

![Each small model's improvement over system B, in C and in G](../../../checkpoint8/test-results-and-graphs/model_improvement_BC_BG.png)

- **What it shows:** How much less win probability each small model gives up in system C and in system G than in system B, with 95% intervals and Holm-adjusted significance marks.
- **Data:** `checkpoint8/test-results-and-graphs/confidence_interval_analysis.csv`: balanced for order, valid replies only, with close, between and clear plays weighted one third each.
- **Drawn by:** `checkpoint8/test-results-and-graphs/graphs.ipynb`, by Lu Zhu
- **Used in:** Lu Zhu's graphs notebook.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/model_improvement_BC_BG.png`

## 5. The two large models in systems E and F

![The two large models in systems E and F](../../../checkpoint8/test-results-and-graphs/model_performance_EF.png)

- **What it shows:** Claude Opus 5.5's and GPT-5.6 Sol's mean win probability lost in E and F.
- **Data:** `checkpoint8/test-results-and-graphs/model_performance.csv`: both play sets, the usual order only, because the large models answered only that order.
- **Drawn by:** `checkpoint8/test-results-and-graphs/graphs.ipynb`, by Lu Zhu
- **Used in:** Lu Zhu's graphs notebook.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/model_performance_EF.png`

## 6. Preference for the first position, 2-action plays

![Preference for the first position, 2-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_2_options.png)

- **What it shows:** Lift: how much more often a model picks the same action on the same play when that action is listed first rather than later, in percentage points. Three panels: all offered actions, nfl4th's best action, and the other actions. Each dot is one model in one system, with a 95% interval that redraws whole games.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.csv`, from the runs in every order of the actions.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb`, by Lu Zhu
- **Used in:** Lu Zhu's position-bias page, `position_bias.md`, as a primary graph.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_2_options.png`

## 7. Preference for the first position, 3-action plays

![Preference for the first position, 3-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_3_options.png)

- **What it shows:** As the 2-action figure, for plays with three actions.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.csv`, from the runs in every order of the actions.
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb`, by Lu Zhu
- **Used in:** Lu Zhu's position-bias page, `position_bias.md`, as a primary graph.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_3_options.png`

## 8. Accuracy and loss by order of the actions, system B, 2-action plays

![Accuracy and loss by order of the actions, system B, 2-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_B_2.png)

- **What it shows:** For system B and plays with 2 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv` (cell 4 of the notebook).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb`, by Lu Zhu
- **Used in:** Listed among the outputs of Lu Zhu's position-bias page, not shown there.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_B_2.png`

## 9. Accuracy and loss by order of the actions, system B, 3-action plays

![Accuracy and loss by order of the actions, system B, 3-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_B_3.png)

- **What it shows:** For system B and plays with 3 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv` (cell 4 of the notebook).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb`, by Lu Zhu
- **Used in:** Listed among the outputs of Lu Zhu's position-bias page, not shown there.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_B_3.png`

## 10. Accuracy and loss by order of the actions, system C, 2-action plays

![Accuracy and loss by order of the actions, system C, 2-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_C_2.png)

- **What it shows:** For system C and plays with 2 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv` (cell 4 of the notebook).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb`, by Lu Zhu
- **Used in:** Listed among the outputs of Lu Zhu's position-bias page, not shown there.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_C_2.png`

## 11. Accuracy and loss by order of the actions, system C, 3-action plays

![Accuracy and loss by order of the actions, system C, 3-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_C_3.png)

- **What it shows:** For system C and plays with 3 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv` (cell 4 of the notebook).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb`, by Lu Zhu
- **Used in:** Listed among the outputs of Lu Zhu's position-bias page, not shown there.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_C_3.png`

## 12. Accuracy and loss by order of the actions, system D, 2-action plays

![Accuracy and loss by order of the actions, system D, 2-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_D_2.png)

- **What it shows:** For system D and plays with 2 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv` (cell 4 of the notebook).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb`, by Lu Zhu
- **Used in:** Listed among the outputs of Lu Zhu's position-bias page, not shown there.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_D_2.png`

## 13. Accuracy and loss by order of the actions, system D, 3-action plays

![Accuracy and loss by order of the actions, system D, 3-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_D_3.png)

- **What it shows:** For system D and plays with 3 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv` (cell 4 of the notebook).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb`, by Lu Zhu
- **Used in:** Listed among the outputs of Lu Zhu's position-bias page, not shown there.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_D_3.png`

## 14. Accuracy and loss by order of the actions, system G, 2-action plays

![Accuracy and loss by order of the actions, system G, 2-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_G_2.png)

- **What it shows:** For system G and plays with 2 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv` (cell 4 of the notebook).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb`, by Lu Zhu
- **Used in:** Listed among the outputs of Lu Zhu's position-bias page, not shown there.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_G_2.png`

## 15. Accuracy and loss by order of the actions, system G, 3-action plays

![Accuracy and loss by order of the actions, system G, 3-action plays](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_G_3.png)

- **What it shows:** For system G and plays with 3 actions, each model's accuracy and decision loss in each order of the actions, on the plays and seeds valid in every order. Descriptive: it does not test a preference for the first position.
- **Data:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_order_comparison.csv` (cell 4 of the notebook).
- **Drawn by:** `checkpoint8/test-results-and-graphs/position_bias/position_bias.ipynb`, by Lu Zhu
- **Used in:** Listed among the outputs of Lu Zhu's position-bias page, not shown there.
- **Status:** Current
- **File:** `checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_G_3.png`

## 16. Figure 4 of the Phase 3 report: size, on the 200 plays

![Figure 4 of the Phase 3 report: size, on the 200 plays](../../../checkpoint7/nfl-fourth-down/figures/fig4_size_200.png)

- **What it shows:** Small models by size in systems B and C, including the three models that later left the study, with the gradient-boosted trees as a reference line.
- **Data:** The 200 test plays alone, in the usual order, weighted equally.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures_200.py`
- **Used in:** `checkpoint7/nfl-fourth-down/nfl_phase3_report_2026-11-11.md`.
- **Status:** Superseded by Figure 4 from Table 4
- **File:** `checkpoint7/nfl-fourth-down/figures/fig4_size_200.png`

## 17. Figure 5 of the Phase 3 report: cost, on the 200 plays

![Figure 5 of the Phase 3 report: cost, on the 200 plays](../../../checkpoint7/nfl-fourth-down/figures/fig5_cost_200.png)

- **What it shows:** Models in order of cost, in systems B and C, or E and F.
- **Data:** The 200 test plays alone, in the usual order, weighted equally.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures_200.py`
- **Used in:** `checkpoint7/nfl-fourth-down/nfl_phase3_report_2026-11-11.md`.
- **Status:** Superseded by Figure 5 from Table 4
- **File:** `checkpoint7/nfl-fourth-down/figures/fig5_cost_200.png`

## 18. Figure 1 of the Phase 2 report: size, on the 50 plays

![Figure 1 of the Phase 2 report: size, on the 50 plays](../../../checkpoint7/nfl-fourth-down/figures/fig1_size.png)

- **What it shows:** The seven small models of the time by size, one series per condition.
- **Data:** The first 50 study plays; each 95% range redraws plays.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures.py`
- **Used in:** `checkpoint7/nfl-fourth-down/nfl_phase2_report_2026-11-10.md` and `nfl_trial_report_for_ian_2026-11-10.md`.
- **Status:** Superseded by Figure 4 from Table 4
- **File:** `checkpoint7/nfl-fourth-down/figures/fig1_size.png`

## 19. Figure 2 of the Phase 2 report: cost, on the 50 plays

![Figure 2 of the Phase 2 report: cost, on the 50 plays](../../../checkpoint7/nfl-fourth-down/figures/fig2_cost.png)

- **What it shows:** All nine models of the time by cost, with the game situation only (B and E).
- **Data:** The first 50 study plays.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures.py`
- **Used in:** `checkpoint7/nfl-fourth-down/nfl_phase2_report_2026-11-10.md` and `nfl_trial_report_for_ian_2026-11-10.md`.
- **Status:** Superseded by Figure 5 from Table 4
- **File:** `checkpoint7/nfl-fourth-down/figures/fig2_cost.png`

## 20. Figure 3 of the Phase 2 report: close and clear plays

![Figure 3 of the Phase 2 report: close and clear plays](../../../checkpoint7/nfl-fourth-down/figures/fig3_kind.png)

- **What it shows:** Figure 1's game-situation series split into close and clear plays, with the two large models added.
- **Data:** The first 50 study plays.
- **Drawn by:** `checkpoint7/nfl-fourth-down/figures/make_figures.py`
- **Used in:** `checkpoint7/nfl-fourth-down/nfl_phase2_report_2026-11-10.md` and `nfl_trial_report_for_ian_2026-11-10.md`.
- **Status:** Superseded: Table 4 weights close, between and clear plays by the real mix
- **File:** `checkpoint7/nfl-fourth-down/figures/fig3_kind.png`
