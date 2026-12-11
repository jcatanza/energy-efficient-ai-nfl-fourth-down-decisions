# Results tables, documents and figures: an index

Joseph Catanzarite, with Claude as research partner. 11 December 2026 (UTC), revision 29.

Written by `paper/build_results_index.py`; edit the entries there, not here. The same script writes the HTML and CSV versions beside this file.

Every results page, every table on those pages, every figure and every document of the NFL fourth-down study that holds results the paper can use. Each entry names its file, the plays it rests on, whether it is current, the paper section it serves and the script that writes it. The sections are those of framework revision 7, which the team edits on Teams.

It lists 71 results pages (50 current) holding 212 tables; 38 of the tables also have a CSV file in `results/tables/`. It also lists 38 figures and 22 documents.

## How to read the status

- **Current:** the latest result on its question.
- **Superseded by a named page:** a later page answers the same question, on more plays or with only the models still in the study. Cite that page instead.
- **Superseded in part:** some of its results are newer elsewhere; the entry says which.

The plays say what each result rests on. Table 4 rests on 300 plays: the 200 test plays and the 100 between plays. Other results rest on the 200 test plays alone, or on the 50 plays of the first trial.

## Results pages and their tables

Current pages come first. Each table's CSV file, where one exists, splits every figure and its 95% range into separate columns.

### 1. [`equal_weights_scores_449.md`](../results/equal_weights_scores_449.md): The paper's own figures: every play the same, every order, bars of 0.05

- **Status:** Current.
- **Plays:** 449: the 300 earlier plays and the 149 extra plays.
- **Paper section:** 3. Results: the reliability test, H1 and the benchmark rows.
- **Written by:** `equal_weights/score_equal_weights.py`.
- **What it holds:** The figures of equal_weights_scores.md on all 449 plays (study log entry 80), every play counting the same (entry 81): the reliability test over 54 model+conditions, H1's 20 non-inferiority tests with the check against Large Models Baseline 1, and the benchmark rows.

| Table | Rows | CSV file |
|---|---|---|
| The paper's own figures: every play the same, every order, bars of 0.05 | 7 | none |
| The reliability test | 54 | none |
| H1: small models in Condition B against the large models in Large Models Baseline 2 | 20 | none |
| A check: the large models in Large Models Baseline 1 | 20 | none |
| Benchmark rows | 5 | none |

### 2. [`emc2_cost_tokens_449.md`](../results/emc2_cost_tokens_449.md): Cost and tokens per call, 449 plays

- **Status:** Current.
- **Plays:** 449: the 300 earlier plays and the 149 extra plays.
- **Paper section:** 3. Results: cost, energy and response time (the EMC2 paper's cost sentences and Figure 3).
- **Written by:** `paper_emc2/cost_tokens.py`.
- **What it holds:** The EMC2 paper's costs and tokens on all 449 plays (study log entry 82): calls, valid replies, tokens and cost per 1,000 calls in Condition B and Large Models Baseline 2, from Lu Zhu's per-call table; the calls with no recorded price; input tokens and cost by Condition; the Colab sessions' cost.

| Table | Rows | CSV file |
|---|---|---|
| Cost and tokens per call, 449 plays | 12 | none |
| Calls with no recorded price, Conditions A and B (design calls, Colab excluded) | 6 | none |
| Small models by condition: mean input tokens and cost per 1,000 calls (mean of priced calls) (1) | 10 | none |
| Small models by condition: mean input tokens and cost per 1,000 calls (mean of priced calls) (2) | 5 | none |
| Colab sessions (inference time priced at each session's own rate, 0.10 USD per unit) (1) | 8 | none |
| Colab sessions (inference time priced at each session's own rate, 0.10 USD per unit) (2) | 3 | none |

### 3. [`emc2_notebook_values_449.md`](../results/emc2_notebook_values_449.md): Values plotted in the framework document's Figures 1, 2, 3 and 5, PLAYS=449

- **Status:** Current.
- **Plays:** 449: the 300 earlier plays and the 149 extra plays.
- **Paper section:** 3. Results: cost, energy and response time.
- **Written by:** `paper_emc2/notebook_values.py`.
- **What it holds:** Every bar, point and whisker that Lu Zhu's notebooks draw in the framework document's Figures 1, 2, 3 and 5, on all 449 plays; the EMC2 paper's Figure 3 takes its response times from it (study log entry 82).

| Table | Rows | CSV file |
|---|---|---|
| Figure 1, panel 1: Large Models Baselines | 8 | none |
| Figure 2, panel 1: Small-model performance across Tests A–E | 100 | none |
| Figure 3, panel 1: Model performance improvement over Test A | 40 | none |
| Figure 5, panel 1: Response Time Across Large-Model Baselines And Tests A–E | 56 | none |
| Figure 5, the notebook's table of means | 56 | none |

### 4. [`emc2_c_and_e_against_b_449.md`](../results/emc2_c_and_e_against_b_449.md): Conditions C and E against Condition B, 449 plays

- **Status:** Current.
- **Plays:** 449: the 300 earlier plays and the 149 extra plays.
- **Paper section:** 3. Results: paired improvements, Conditions C and E against Condition B.
- **Written by:** `paper_emc2/c_and_e_against_b.py`.
- **What it holds:** Conditions C and E against Condition B for the ten small models, one Holm family of 20, every play counting the same: the EMC2 paper's Results paragraph (study log entry 82).

| Table | Rows | CSV file |
|---|---|---|

### 5. [`emc2_e_against_d_449.md`](../results/emc2_e_against_d_449.md): Condition E against Condition D, 449 plays

- **Status:** Current.
- **Plays:** 449: the 300 earlier plays and the 149 extra plays.
- **Paper section:** 3. Results: paired improvements, Condition E against Condition D.
- **Written by:** `paper_emc2/e_against_d.py`.
- **What it holds:** Condition E against Condition D for the ten small models, its own Holm family of 10, every play counting the same: the EMC2 paper's Results sentence on what the success probabilities add to the heuristic rules, a comparison added after the main analysis (study log entry 90).

| Table | Rows | CSV file |
|---|---|---|

### 6. [`emc2_paper_counts_449.md`](../results/emc2_paper_counts_449.md): Two counts in the paper, 449 plays

- **Status:** Current.
- **Plays:** 449: the 300 earlier plays and the 149 extra plays.
- **Paper section:** 3. Results: two counts in the paper.
- **Written by:** `paper_emc2/paper_counts.py`.
- **What it holds:** Two counts that the EMC2 paper states: Conditions B to E improve the ten small models in 30 of the 40 comparisons with Condition A and worsen them in 2, counted from Figure 2's table, where every play counts the same; no configuration gives up no more than Gemma 4 26B A4B in Condition C for no more cost or estimated energy, and only Claude Opus 5.5 gives up less, at 26 to 31 times the cost (study log entries 91 and 93).

| Table | Rows | CSV file |
|---|---|---|

### 7. [`emc2_h1_limit_check_449.md`](../results/emc2_h1_limit_check_449.md): How H1 depends on its limit of 0.25 points, 449 plays

- **Status:** Current.
- **Plays:** 449: the 300 earlier plays and the 149 extra plays.
- **Paper section:** 2. Methodology: H1's limit of 0.25 points.
- **Written by:** `paper_emc2/h1_limit_check.py`.
- **What it holds:** For each small model, the smallest H1 limit at which it passes against both large models: Gemma 4 26B A4B from 0.20 points, the next model from 0.74 (study log entry 82).

| Table | Rows | CSV file |
|---|---|---|

### 8. [`emc2_order_shift_small_models_449.md`](../results/emc2_order_shift_small_models_449.md): The large models' order test, repeated on the small models, 449 plays

- **Status:** Current.
- **Plays:** 449: the 300 earlier plays and the 149 extra plays.
- **Paper section:** 2. Methodology: the order of the actions.
- **Written by:** `paper_emc2/order_shift_small_models.py`.
- **What it holds:** The large models' order test measured the same way on the ten small models in Conditions A and B: the shift of the mean loss and the plays with a new choice (study log entry 82).

| Table | Rows | CSV file |
|---|---|---|

### 9. [`order_test_large_scores_449.md`](../results/order_test_large_scores_449.md): The order test of the large models

- **Status:** Current.
- **Plays:** 449: the 300 earlier plays and the 149 extra plays.
- **Paper section:** 2. Methodology: the order of the actions.
- **Written by:** `equal_weights/score_order_test.py`.
- **What it holds:** The order test of the large models on all 449 plays (study log entry 80).

| Table | Rows | CSV file |
|---|---|---|
| The order test of the large models | 4 | none |

### 10. [`game_sampling_check_449.md`](../results/game_sampling_check_449.md): Game sampling against play-by-play sampling

- **Status:** Current.
- **Plays:** 449: the 300 earlier plays and the 149 extra plays.
- **Paper section:** 2. Methodology: sampling.
- **Written by:** `equal_weights/game_sampling_check.py`.
- **What it holds:** Each family of statistical tests on all 449 plays redone with whole games redrawn (study log entry 80).

| Table | Rows | CSV file |
|---|---|---|
| Game sampling against play-by-play sampling (1) | 3 | none |
| Game sampling against play-by-play sampling (2) | 1 | none |

### 11. [`condition_c_copying_449.md`](../results/condition_c_copying_449.md): Condition C: how often the small models take the action with the most expected points

- **Status:** Current.
- **Plays:** 449: the 300 earlier plays and the 149 extra plays.
- **Paper section:** 4. Discussion: Condition C.
- **Written by:** `equal_weights/condition_c_copying.py`.
- **What it holds:** On all 449 plays, the share of each small model's valid replies that take the action with the most expected points, in Condition B and in Condition C (study log entry 80).

| Table | Rows | CSV file |
|---|---|---|
| Condition C: how often the small models take the action with the most expected points | 10 | none |

### 12. [`energy_estimates_449.md`](../results/energy_estimates_449.md): Estimated energy and carbon of the replies behind the paper's figures

- **Status:** Current.
- **Plays:** 449: the 300 earlier plays and the 149 extra plays.
- **Paper section:** 3. Results: computational efficiency (energy).
- **Written by:** `energy/estimate_energy.py`.
- **What it holds:** Estimated energy and carbon of the replies behind the 54 model+conditions on all 449 plays, with the measured Colab sessions (study log entry 80).

| Table | Rows | CSV file |
|---|---|---|
| Wording for the paper | 8 | none |
| Energy and carbon per 1,000 replies | 54 | none |
| What each estimate assumes about the model | 12 | none |
| Where EcoLogits' sizes differ from the study's record | 3 | none |
| Effect of EcoLogits' listed generation speeds | 14 | none |
| Measured on Colab beside estimated, for the same calls | 6 | none |

### 13. [`invalid_as_worst_equal_weights_449.md`](../results/invalid_as_worst_equal_weights_449.md): Invalid replies scored as the worst action, under the paper's design

- **Status:** Current.
- **Plays:** 449: the 300 earlier plays and the 149 extra plays.
- **Paper section:** 2. Methodology: invalid replies.
- **Written by:** `equal_weights/invalid_as_worst_check.py`.
- **What it holds:** The three families on all 449 plays with each invalid reply scored as the worst and as a random action (study log entry 80).

| Table | Rows | CSV file |
|---|---|---|
| Invalid replies scored as the worst action, under the paper's design (1) | 3 | none |
| Invalid replies scored as the worst action, under the paper's design (2) | 3 | none |
| The reliability test, row by row | 54 | none |

### 14. [`equal_weights_scores.md`](../results/equal_weights_scores.md): The paper's own figures: every play the same, every order, bars of 0.05

- **Status:** Current.
- **Plays:** 300: the 200 test plays and the 100 between plays.
- **Paper section:** 3. Results: the reliability test, H1 and the benchmark rows.
- **Written by:** `equal_weights/score_equal_weights.py`.
- **What it holds:** The paper's own figures under the decisions of 25 and 27 November 2026 (every play counting the same since 2 December, study log entry 81; play-by-play redraws, 100,000 of them, every order for the small models, bars of 0.05): the reliability test over 54 model+conditions in one Holm family, H1's 20 non-inferiority tests against both large models with a check against Large Models Baseline 1, and the benchmark rows.

| Table | Rows | CSV file |
|---|---|---|
| The paper's own figures: every play the same, every order, bars of 0.05 | 7 | none |
| The reliability test | 54 | none |
| H1: small models in Condition B against the large models in Large Models Baseline 2 | 20 | none |
| A check: the large models in Large Models Baseline 1 | 20 | none |
| Benchmark rows | 5 | none |

### 15. [`order_test_large_scores.md`](../results/order_test_large_scores.md): The order test of the large models

- **Status:** Current.
- **Plays:** 300: the 200 test plays and the 100 between plays.
- **Paper section:** 2. Methodology: the order of the actions.
- **Written by:** `equal_weights/score_order_test.py`.
- **What it holds:** The order test of the large models: each large model in each baseline, all 300 plays once in another order, against its usual order, in one Holm family of 4.

| Table | Rows | CSV file |
|---|---|---|
| The order test of the large models | 4 | none |

### 16. [`game_sampling_check.md`](../results/game_sampling_check.md): Game sampling against play-by-play sampling

- **Status:** Current.
- **Plays:** 300: the 200 test plays and the 100 between plays.
- **Paper section:** 2. Methodology: sampling.
- **Written by:** `equal_weights/game_sampling_check.py`.
- **What it holds:** Game sampling against play-by-play sampling for H2's 40 comparisons (Lu Zhu's file, her redraws repeated), the reliability test and H1: range widths and the verdicts that change.

| Table | Rows | CSV file |
|---|---|---|
| Game sampling against play-by-play sampling (1) | 3 | none |
| Game sampling against play-by-play sampling (2) | 1 | none |

### 17. [`condition_c_copying.md`](../results/condition_c_copying.md): Condition C: how often the small models take the action with the most expected points

- **Status:** Current.
- **Plays:** 300: the 200 test plays and the 100 between plays.
- **Paper section:** 4. Discussion: Condition C.
- **Written by:** `equal_weights/condition_c_copying.py`.
- **What it holds:** For each small model, the share of its valid replies that take the action with the most expected points, in Condition B and in Condition C, beside its Condition C figure and the figure of expected points alone.

| Table | Rows | CSV file |
|---|---|---|
| Condition C: how often the small models take the action with the most expected points | 10 | none |

### 18. [`energy_estimates.md`](../results/energy_estimates.md): Estimated energy and carbon of the replies behind the paper's figures

- **Status:** Current.
- **Plays:** 300: the 200 test plays and the 100 between plays.
- **Paper section:** 3. Results: computational efficiency (energy).
- **Written by:** `energy/estimate_energy.py`.
- **What it holds:** Estimated energy and carbon (EcoLogits 0.12.0, one power usage effectiveness range of 1.09 to 1.20, the United States electricity factor) per 1,000 replies for the 54 model+conditions, what each estimate assumes about the model, and the card energy measured on Colab beside the estimate for the same calls.

| Table | Rows | CSV file |
|---|---|---|
| Wording for the paper (approved 30 November 2026 UTC) | 8 | none |
| Energy and carbon per 1,000 replies | 54 | none |
| What each estimate assumes about the model | 12 | none |
| Where EcoLogits' sizes differ from the study's record | 3 | none |
| Effect of EcoLogits' listed generation speeds | 14 | none |
| Measured on Colab beside estimated, for the same calls | 3 | none |

### 19. [`expected_points_time_449.md`](../results/expected_points_time_449.md): Time of the expected points and of nfl4th on the 449 plays

- **Status:** Current.
- **Plays:** 449: the 300 earlier plays and the 149 extra plays.
- **Paper section:** 3. Results: computational efficiency (time of the added inputs).
- **Written by:** `costs/time_expected_points.py --plays 449`.
- **What it holds:** Seconds to compute the expected points behind Condition C, and to run nfl4th, on all 449 plays on this study's computer, with the expected points checked against the committed ones.

| Table | Rows | CSV file |
|---|---|---|
| Time of the expected points and of nfl4th on the 449 plays | 1 | none |
| nfl4th on the same plays | 2 | none |

### 20. [`expected_points_time.md`](../results/expected_points_time.md): Time of the expected points and of nfl4th on the 300 plays

- **Status:** Current.
- **Plays:** 300: the 200 test plays and the 100 between plays.
- **Paper section:** 3. Results: computational efficiency (time of the added inputs).
- **Written by:** `costs/time_expected_points.py`.
- **What it holds:** Seconds to compute the expected points behind Condition C, and to run nfl4th, on the same 300 plays on this study's computer, with the expected points checked against the committed ones.

| Table | Rows | CSV file |
|---|---|---|
| Time of the expected points and of nfl4th on the 300 plays | 1 | none |
| nfl4th on the same plays | 2 | none |

### 21. [`invalid_as_worst_equal_weights.md`](../results/invalid_as_worst_equal_weights.md): Invalid replies scored as the worst action, under the paper's design

- **Status:** Current.
- **Plays:** 300: the 200 test plays and the 100 between plays.
- **Paper section:** 2. Methodology: invalid replies.
- **Written by:** `equal_weights/invalid_as_worst_check.py`.
- **What it holds:** The reliability test, H1 and H2 recomputed with each invalid reply scored as its play's worst action, and again as a random action, beside the paper's figures from valid replies, with each model+condition's share of valid replies.

| Table | Rows | CSV file |
|---|---|---|
| Invalid replies scored as the worst action, under the paper's design (1) | 3 | none |
| Invalid replies scored as the worst action, under the paper's design (2) | 2 | none |
| The reliability test, row by row | 54 | none |

### 22. [`rules_2026_score.md`](../results/rules_2026_score.md): The approved rules page, scored once on the 2026 plays

- **Status:** Current.
- **Plays:** The 2026 plays: the 200 test plays, the 100 between plays and all 300.
- **Paper section:** 3. Results: the baselines.
- **Written by:** `rules_page/score_rules_2026.py`.
- **What it holds:** System H, the program that follows the six heuristic rules, and other ways of choosing that use no language model, scored once on the 2026 plays.

| Table | Rows | CSV file |
|---|---|---|
| Table 1. Each way of choosing, on each set of 2026 plays | 9 | [`score_rules_2026_each_way_of_choosing_on_each_set_of_2026_plays.csv`](../results/tables/score_rules_2026_each_way_of_choosing_on_each_set_of_2026_plays.csv) |
| Table 2. Each rule on all 300 plays of 2026 | 7 | [`score_rules_2026_each_rule_on_all_300_plays_of_2026.csv`](../results/tables/score_rules_2026_each_rule_on_all_300_plays_of_2026.csv) |
| Table 3. The approved rules by kind of play: 2025 and 2026 | 4 | [`score_rules_2026_the_approved_rules_by_kind_of_play_2025_and_2026.csv`](../results/tables/score_rules_2026_the_approved_rules_by_kind_of_play_2025_and_2026.csv) |

### 23. [`rules_evidence.md`](../results/rules_evidence.md): The rules page checked on the 2014 to 2025 seasons

- **Status:** Current.
- **Plays:** The 2014 to 2025 seasons; no 2026 play.
- **Paper section:** Appendices: System H's six heuristic rules.
- **Written by:** `rules_page/rules_evidence.py`.
- **What it holds:** The six heuristic rules checked on seasons they were not written from.

| Table | Rows | CSV file |
|---|---|---|
| Plays counted | 13 | none |
| Table 1. Points given up in each rule's situation | 8 | none |
| Table 2. Each rule's action: the share of plays on which it is nfl4th's best | 9 | none |
| Table 3. A program that follows the rules page, and other ways of choosing | 6 | none |
| Table 4. The same ways, season by season | 12 | none |

### 24. [`risk_label_tables.md`](../results/risk_label_tables.md): Tables for the risk and reward labels of system G

- **Status:** Current.
- **Plays:** The 2025 season; no 2026 play.
- **Paper section:** 2. Methodology: System G.
- **Written by:** `risk_labels/risk_label_tables.py`.
- **What it holds:** The 2025 tables behind system G's risk labels: success chances by field position and yards to go, and the risk levels drawn from them.

| Table | Rows | CSV file |
|---|---|---|
| 1. Chance the field goal is good, by field position (3,355 training plays) | 6 | none |
| 2. Chance of making the first down, by yards to go (same plays) | 5 | none |
| 3. Chance of making the first down, by field position (same plays) | 6 | none |
| 4. Chance the drive scores after a first down (14,267 first-down run and pass plays of the 2025 regular season) | 10 | none |
| 5. Gain and cost of a try at 4th and 2 or 3 | 2 | none |
| Risk levels from the success chances a system C prompt shows (1) | 3 | none |
| Risk levels from the success chances a system C prompt shows (2) | 2 | none |

### 25. [`ml_baseline_scores.md`](../results/ml_baseline_scores.md): A trained model as a baseline: fourth-down decisions on the 200 plays

- **Status:** Current.
- **Plays:** Trained on 3,355 plays of 2025; scored on the 200 test plays.
- **Paper section:** 3. Results: the baselines.
- **Written by:** `ml_baseline/ml_baseline.py`.
- **What it holds:** Logistic regression and gradient-boosted trees as a trained baseline: their training plays, settings and scores.

| Table | Rows | CSV file |
|---|---|---|
| Training plays (2025 season) | 4 | none |
| Scores on the 200 plays of 2026 | 4 | none |
| Settings and size | 4 | none |

### 26. [`ml_baseline_time.md`](../results/ml_baseline_time.md): A trained model as a baseline: training and decision times

- **Status:** Current.
- **Plays:** Trained on 3,355 plays of 2025; timed on the 200 test plays.
- **Paper section:** 3. Results: H3, efficiency.
- **Written by:** `ml_baseline/ml_baseline.py`.
- **What it holds:** Training and decision times of the two trained models.

| Table | Rows | CSV file |
|---|---|---|
| A trained model as a baseline: training and decision times | 4 | none |

### 27. [`latency_200.md`](../results/latency_200.md): Latency of the 200-play calls

- **Status:** Current.
- **Plays:** 200 test plays.
- **Paper section:** 3. Results: H3, efficiency.
- **Written by:** `scores_200/latency_200.py`.
- **What it holds:** Seconds, tokens and cost per call for every model and system.

| Table | Rows | CSV file |
|---|---|---|
| Seven small non-reasoning models | 21 | none |
| Five small reasoning models | 18 | none |
| Claude Opus 5.5, GPT-5.6 Sol | 4 | none |

### 28. [`nfl4th_time.md`](../results/nfl4th_time.md): Time and cost of nfl4th

- **Status:** Current.
- **Plays:** nfl4th's own calls.
- **Paper section:** 3. Results: H3, efficiency.
- **Written by:** `costs/time_nfl4th.py`.
- **What it holds:** The time and cost of nfl4th, the reference model, on this computer.

| Table | Rows | CSV file |
|---|---|---|
| Time and cost of nfl4th | 2 | none |

### 29. [`repeated_reasons_449.md`](../results/repeated_reasons_449.md): Reasons repeated on different plays, all 449 plays

- **Status:** Current.
- **Plays:** 449: the 300 earlier plays and the 149 extra plays.
- **Paper section:** 3. Results: the checks of the reasons; full tables, Appendices.
- **Written by:** `reasons/repeated_449.py`.
- **What it holds:** Reasons repeated word for word on different plays, exact and with numbers masked, for the 54 model/condition configurations of the paper: valid replies in the usual order of the actions, every condition the model answered.

| Table | Rows | CSV file |
|---|---|---|
| Reasons repeated on different plays, all 449 plays | 12 | none |

### 30. [`repeated_reasons_between.md`](../results/repeated_reasons_between.md): Reasons repeated on different plays: the between plays, and all 300 plays

- **Status:** Current.
- **Plays:** The 100 between plays, and all 300.
- **Paper section:** 3. Results: the checks of the reasons; full tables, Appendices.
- **Written by:** `reasons/repeated.py --plays between`.
- **What it holds:** Reasons repeated word for word on different plays, exact and with numbers masked, in every system from B to F, G and the two heuristics trials, with the retired models left out; the last table counts each system on its own.

| Table | Rows | CSV file |
|---|---|---|
| The 100 between plays | 12 | none |
| All 300 plays: the 200 test plays and the 100 between plays | 12 | none |
| All 300 plays, each system on its own | 12 | none |

### 31. [`judge_200_scores.md`](../results/judge_200_scores.md): Does each 200-play rationale argue for the model's choice?

- **Status:** Current.
- **Plays:** 200 test plays.
- **Paper section:** 3. Results: the checks of the reasons.
- **Written by:** `judge/judge_200.py`.
- **What it holds:** Whether each reason argues for the model's own choice, as gpt-oss-120b judges it. One table still holds the three retired models.

| Table | Rows | CSV file |
|---|---|---|
| All seven small non-reasoning models, the three retired ones included | 21 | none |
| Five small reasoning models | 18 | none |
| Claude Opus 5.5, GPT-5.6 Sol | 4 | none |
| Wrong choices and best choices | 5 | none |

### 32. [`weaker_judge_sheet_3_scores.md`](../results/weaker_judge_sheet_3_scores.md): Sheet 3 and the two judges, on the models still in the study

- **Status:** Current.
- **Plays:** Hand-labeled sheet 3, and all three sheets.
- **Paper section:** 3. Results: human labels check the judge.
- **Written by:** `judge/weaker_judge_sheet.py --score`.
- **What it holds:** Sheet 3, labeled by Joseph Catanzarite, and how the two judges agree with the hand labels, on the models still in the study.

| Table | Rows | CSV file |
|---|---|---|
| Sheet 3, models still in the study | 3 | none |
| All three sheets, models still in the study | 3 | none |
| Every reply where the two judges disagree, models still in the study (1) | 3 | none |
| Every reply where the two judges disagree, models still in the study (2) | 2 | none |
| Every reply where the two judges disagree, models still in the study (3) | 6 | none |

### 33. [`weaker_judge_scores.md`](../results/weaker_judge_scores.md): A smaller judge: gpt-oss-20b on the 100 hand-labeled reasons

- **Status:** Current.
- **Plays:** The 100 hand-labeled reasons of sheets 1 and 2.
- **Paper section:** Appendices: the judge check.
- **Written by:** `judge/weaker_judge.py`.
- **What it holds:** A smaller judge, gpt-oss-20b, against the hand labels.

| Table | Rows | CSV file |
|---|---|---|
| A smaller judge: gpt-oss-20b on the 100 hand-labeled reasons (1) | 4 | none |
| A smaller judge: gpt-oss-20b on the 100 hand-labeled reasons (2) | 6 | none |

### 34. [`position_scores.md`](../results/position_scores.md): Position test: system D with the actions in reverse order

- **Status:** Current.
- **Plays:** 200 test plays.
- **Paper section:** 4. Discussion: the order effect.
- **Written by:** `position/score_position.py`.
- **What it holds:** The position test: system D with the actions in reverse order.

| Table | Rows | CSV file |
|---|---|---|
| Position test: system D with the actions in reverse order | 16 | none |

### 35. [`position_scores_bc.md`](../results/position_scores_bc.md): Position test: systems B and C with the actions in reverse order

- **Status:** Current.
- **Plays:** 200 test plays.
- **Paper section:** 4. Discussion: the order effect.
- **Written by:** `position/score_position.py`.
- **What it holds:** The position test: systems B and C with the actions in reverse order.

| Table | Rows | CSV file |
|---|---|---|
| System B | 16 | none |
| System C | 16 | none |
| Reversed minus usual | 8 | none |
| Each model in each order | 6 | none |
| C minus B in each order | 8 | none |
| By nfl4th's best action | 4 | none |

### 36. [`position_date_check.md`](../results/position_date_check.md): Date check: the usual order of systems B and C run again

- **Status:** Current.
- **Plays:** 200 test plays.
- **Paper section:** Appendices.
- **Written by:** `position/score_position.py`.
- **What it holds:** Systems B and C run again in the usual order on the day of the reversed run, to separate the order from the date.

| Table | Rows | CSV file |
|---|---|---|
| Today's usual order minus the earlier usual order | 8 | none |
| Reversed minus today's usual order, both run on 11 November | 8 | none |
| C minus B in each run | 8 | none |
| The same choice on the same play, system and seed | 6 | none |

### 37. [`fixed_split_ranges.md`](../results/fixed_split_ranges.md): The 95% range with the split of the 200 test plays held fixed

- **Status:** Current.
- **Plays:** 200 test plays.
- **Paper section:** Appendices.
- **Written by:** `ranges/fixed_split_check.py`.
- **What it holds:** The 95% ranges with the split of the 200 test plays into groups held fixed.

| Table | Rows | CSV file |
|---|---|---|
| The 95% range with the split of the 200 test plays held fixed | 34 | none |

### 38. [`model_facts.md`](../results/model_facts.md): The models

- **Status:** Current.
- **Plays:** None: the models themselves.
- **Paper section:** 2. Methodology.
- **Written by:** `models/model_facts.py`.
- **What it holds:** Each model's size in parameters and the number format its host stores the weights in.

| Table | Rows | CSV file |
|---|---|---|
| The models | 14 | none |

### 39. [`qwen_servers.md`](../results/qwen_servers.md): Qwen 2.5 7B on two servers: OpenRouter and vLLM on Colab

- **Status:** Current.
- **Plays:** 200 test plays.
- **Paper section:** 2. Methodology.
- **Written by:** `colab/compare_servers.py`.
- **What it holds:** Qwen 2.5 7B on OpenRouter and on Colab, compared on the same calls.

| Table | Rows | CSV file |
|---|---|---|
| Colab, all 200 plays | 3 | none |
| The two servers on the same calls | 4 | none |

### 40. [`gemma4_colab_scores.md`](../results/gemma4_colab_scores.md): Gemma 4 26B A4B with 4-bit weights on Colab, against 16-bit on OpenRouter

- **Status:** Current.
- **Plays:** 200 test plays.
- **Paper section:** 3. Results: H3, a model that fits a laptop.
- **Written by:** `colab/score_gemma4_colab.py`.
- **What it holds:** Gemma 4 26B A4B with 4-bit weights on Colab against 16-bit weights on OpenRouter, with the run's hardware and cost.

| Table | Rows | CSV file |
|---|---|---|
| Decisions (1) | 3 | [`score_gemma4_colab_decisions_1.csv`](../results/tables/score_gemma4_colab_decisions_1.csv) |
| Decisions (2) | 2 | [`score_gemma4_colab_decisions_2.csv`](../results/tables/score_gemma4_colab_decisions_2.csv) |
| Hardware and cost of the full run | 17 | [`score_gemma4_colab_hardware_and_cost_of_the_full_run.csv`](../results/tables/score_gemma4_colab_hardware_and_cost_of_the_full_run.csv) |

### 41. [`nimble_scores.md`](../results/nimble_scores.md): Nimble and its base model on the 2026 plays

- **Status:** Current.
- **Plays:** 200 test plays.
- **Paper section:** Appendices: the decision models.
- **Written by:** `colab/score_nimble.py`.
- **What it holds:** Nimble, a published decision model, and its base model on the 2026 plays.

| Table | Rows | CSV file |
|---|---|---|
| Table 1. The 200 test plays, usual order of the actions (1) | 6 | [`score_nimble_the_200_test_plays_usual_order_of_the_actions_1.csv`](../results/tables/score_nimble_the_200_test_plays_usual_order_of_the_actions_1.csv) |
| Table 1. The 200 test plays, usual order of the actions (2) | 6 | [`score_nimble_the_200_test_plays_usual_order_of_the_actions_2.csv`](../results/tables/score_nimble_the_200_test_plays_usual_order_of_the_actions_2.csv) |
| Table 2. Nimble minus its base model, paired by play | 3 | [`score_nimble_nimble_minus_its_base_model_paired_by_play.csv`](../results/tables/score_nimble_nimble_minus_its_base_model_paired_by_play.csv) |
| Table 3. Balanced for the order of the actions | 6 | [`score_nimble_balanced_for_the_order_of_the_actions.csv`](../results/tables/score_nimble_balanced_for_the_order_of_the_actions.csv) |
| Table 4. The same choice in every order | 2 | [`score_nimble_the_same_choice_in_every_order.csv`](../results/tables/score_nimble_the_same_choice_in_every_order.csv) |
| Table 5. Time, energy, cost and memory | 2 | [`score_nimble_time_energy_cost_and_memory.csv`](../results/tables/score_nimble_time_energy_cost_and_memory.csv) |

### 42. [`tev1_scores.md`](../results/tev1_scores.md): Tev1 and its base models on the 2026 plays

- **Status:** Current.
- **Plays:** 200 test plays.
- **Paper section:** Appendices: the decision models.
- **Written by:** `colab/score_tev1.py`.
- **What it holds:** Tev1, a published decision model, and its base models on the 2026 plays.

| Table | Rows | CSV file |
|---|---|---|
| Table 1. The 200 test plays, usual order of the actions | 12 | [`score_tev1_the_200_test_plays_usual_order_of_the_actions.csv`](../results/tables/score_tev1_the_200_test_plays_usual_order_of_the_actions.csv) |
| Table 2. The actions each model picks, 200 test plays, usual order | 12 | [`score_tev1_the_actions_each_model_picks_200_test_plays_usual_order.csv`](../results/tables/score_tev1_the_actions_each_model_picks_200_test_plays_usual_order.csv) |
| Table 3. Each Tev1 model minus its base model, paired by play | 6 | [`score_tev1_each_tev1_model_minus_its_base_model_paired_by_play.csv`](../results/tables/score_tev1_each_tev1_model_minus_its_base_model_paired_by_play.csv) |
| Table 4. Balanced for the order of the actions | 12 | [`score_tev1_balanced_for_the_order_of_the_actions.csv`](../results/tables/score_tev1_balanced_for_the_order_of_the_actions.csv) |
| Table 5. The same choice in every order | 4 | [`score_tev1_the_same_choice_in_every_order.csv`](../results/tables/score_tev1_the_same_choice_in_every_order.csv) |
| Table 6. Time, energy, cost and memory | 4 | [`score_tev1_time_energy_cost_and_memory.csv`](../results/tables/score_tev1_time_energy_cost_and_memory.csv) |

### 43. [`date_test.md`](../results/date_test.md): Does a model know a 2026 game's final score?

- **Status:** Current.
- **Plays:** 5 games of week 1 of 2026, and 4 control games.
- **Paper section:** 5. Conclusions: what the models could know.
- **Written by:** `dates/date_test.py`.
- **What it holds:** Whether a model knows a 2026 game's final score, which would mean the test plays were in its training.

| Table | Rows | CSV file |
|---|---|---|
| Does a model know a 2026 game's final score? (1) | 9 | none |
| Does a model know a 2026 game's final score? (2) | 14 | none |

### 44. [`all_replies_runs.md`](../results/all_replies_runs.md): Every model reply of the study, by run

- **Status:** Current.
- **Plays:** Every run of the study.
- **Paper section:** Appendices: the data.
- **Written by:** `all_replies/build_all_replies.py`.
- **What it holds:** Every model reply of the study, by run, one row per call in three files: results/all_replies.csv for systems B to F, results/all_replies_g_heuristics.csv for system G and the two heuristics trials, and results/all_replies_g_no_labels.csv for G without its two risk labels.

| Table | Rows | CSV file |
|---|---|---|
| Systems B to F: results/all_replies.csv | 65 | none |
| System G and the heuristics trials: results/all_replies_g_heuristics.csv | 48 | none |
| G without its two risk labels: results/all_replies_g_no_labels.csv | 24 | none |

### 45. [`reason_first_scores.md`](../results/reason_first_scores.md): Reason first: does asking for the reason before the action change the decisions?

- **Status:** Current.
- **Plays:** 50 plays of the first trial.
- **Paper section:** Appendices.
- **Written by:** `reason_first/compare.py`.
- **What it holds:** Whether asking for the reason before the action changes the decisions.

| Table | Rows | CSV file |
|---|---|---|
| Reason first: does asking for the reason before the action change the decisions? | 8 | none |

### 46. [`facts_scores.md`](../results/facts_scores.md): Facts check: are the facts a reason states about the play true?

- **Status:** Current.
- **Plays:** 50 plays of the first trial.
- **Paper section:** Appendices.
- **Written by:** `facts/score_facts.py`.
- **What it holds:** The facts check: whether the facts a reason states about the play are true.

| Table | Rows | CSV file |
|---|---|---|
| Check against the hand labels, sheet 1 | 3 | none |
| Check against the hand labels, sheet 2 | 3 | none |
| Truth by model size | 8 | none |
| By condition | 3 | none |
| By kind of fact | 5 | none |
| Win probability given up | 4 | none |
| Repeated reasons | 8 | none |

### 47. [`facts_scores_reason_first.md`](../results/facts_scores_reason_first.md): Facts check: are the facts a reason states about the play true?

- **Status:** Current.
- **Plays:** 50 plays of the first trial, reason asked first.
- **Paper section:** Appendices.
- **Written by:** `facts/score_facts.py --tag reason_first`.
- **What it holds:** The facts check on the reason-first trial.

| Table | Rows | CSV file |
|---|---|---|
| Truth by model size | 8 | none |
| By condition | 3 | none |
| By kind of fact | 5 | none |
| Win probability given up | 4 | none |
| Repeated reasons | 8 | none |

### 48. [`judge_scores_reason_first.md`](../results/judge_scores_reason_first.md): Argues for choice: does the reason argue for the action the model chose?

- **Status:** Current.
- **Plays:** 50 plays of the first trial, reason asked first.
- **Paper section:** Appendices.
- **Written by:** `judge/score_judge.py --tag reason_first`.
- **What it holds:** Whether each reason argues for the model's choice, on the reason-first trial.

| Table | Rows | CSV file |
|---|---|---|
| Results by condition | 4 | none |
| Results by model and condition | 21 | none |
| Win probability given up | 4 | none |
| Do the cited figures favor the choice? | 8 | none |

### 49. [`nli_scores.md`](../results/nli_scores.md): Argues for choice by natural-language inference

- **Status:** Current.
- **Plays:** 50 plays of the first trial.
- **Paper section:** Appendices.
- **Written by:** `nli/score_nli.py`.
- **What it holds:** Whether each reason argues for the model's choice, by natural-language inference, against the hand labels and the judge.

| Table | Rows | CSV file |
|---|---|---|
| Check against the hand labels | 2 | none |
| Against the judge, over every reason | 4 | none |

### 50. [`system_d_misses.md`](../results/system_d_misses.md): Wrong decisions in system D

- **Status:** Current.
- **Plays:** 50 plays of the first trial, with the three retired models.
- **Paper section:** 4. Discussion: system D.
- **Written by:** `reasons/system_d.py`.
- **What it holds:** How often a model in system D, which prints each action's win probability, did not choose the action with the largest one.

| Table | Rows | CSV file |
|---|---|---|
| By model | 7 | none |
| By the best action | 3 | none |

### 51. [`real_mix_scores.md`](../results/real_mix_scores.md): Each model's score re-averaged to the real mix of 2026 plays

- **Status:** Superseded by equal_weights_scores.md: Table 4 used the real 2026 mix, whole-game redraws and 10,000 redraws (study log entry 73).
- **Plays:** 300: the 200 test plays and the 100 between plays.
- **Paper section:** 3. Results: Table 4; its other tables, Appendices.
- **Written by:** `real_mix/score_real_mix.py`.
- **What it holds:** Each model+system's win probability given up, re-averaged to the real mix of 2026 plays, and Table 4, the reliability test that counts: 34 model+systems under one Holm count, with System H beside them for reference.

| Table | Rows | CSV file |
|---|---|---|
| Table 1. Every model and system, usual order of the actions | 34 | [`score_real_mix_every_model_and_system_usual_order_of_the_actions.csv`](../results/tables/score_real_mix_every_model_and_system_usual_order_of_the_actions.csv) |
| Table 2. Balanced for the order of the actions | 30 | [`score_real_mix_balanced_for_the_order_of_the_actions.csv`](../results/tables/score_real_mix_balanced_for_the_order_of_the_actions.csv) |
| Table 3. The between plays alone | 34 | [`score_real_mix_the_between_plays_alone.csv`](../results/tables/score_real_mix_the_between_plays_alone.csv) |
| Table 4. The reliability test that counts | 35 | [`score_real_mix_the_reliability_test_that_counts.csv`](../results/tables/score_real_mix_the_reliability_test_that_counts.csv) |

### 52. [`invalid_as_worst.md`](../results/invalid_as_worst.md): Invalid replies counted as the worst action: Table 4 rebuilt

- **Status:** Superseded by invalid_as_worst_equal_weights.md: it rebuilds Table 4 of real_mix_scores.md under the real 2026 mix (study log entry 74).
- **Plays:** 300: the 200 test plays and the 100 between plays.
- **Paper section:** 2. Methodology: invalid replies; 3. Results: Table 4.
- **Written by:** `real_mix/invalid_as_worst.py`.
- **What it holds:** Table 4's rows rebuilt with each invalid reply counted as its play's worst action, beside Table 4 as it stands, with the share of valid replies behind each row and whether its verdict changes.

| Table | Rows | CSV file |
|---|---|---|
| The rows | 35 | [`invalid_as_worst_the_rows.csv`](../results/tables/invalid_as_worst_the_rows.csv) |

### 53. [`table4_checks.md`](../results/table4_checks.md): The checks behind Table 4

- **Status:** Superseded in part by equal_weights_scores.md: its checks concern Table 4 and the real 2026 mix.
- **Plays:** 300: the 200 test plays and the 100 between plays.
- **Paper section:** Appendices.
- **Written by:** `real_mix/table4_checks.py`.
- **What it holds:** The games behind the two sets of plays, the redraws behind each row of Table 4, and how much balancing for the order of the actions changes each figure.

| Table | Rows | CSV file |
|---|---|---|
| 1. The games behind the two sets of plays | 6 | none |
| 2. The redraws behind each row of Table 4 | 35 | none |
| 3. How much balancing for order changes each figure (1) | 8 | none |
| 3. How much balancing for order changes each figure (2) | 30 | none |

### 54. [`equivalence_c_against_f.md`](../results/equivalence_c_against_f.md): H1's equivalence test: each small model in system C against Claude Opus 5.5 in system F

- **Status:** Superseded by equal_weights_scores.md: H1 now uses equal weights, every order for the small models and both large models (study log entry 73).
- **Plays:** 300: the 200 test plays and the 100 between plays.
- **Paper section:** 3. Results: H1.
- **Written by:** `real_mix/score_equivalence.py`.
- **What it holds:** H1's equivalence test: each small model in system C against Claude Opus 5.5 in system F, the same inputs, within 0.25 points per play.

| Table | Rows | CSV file |
|---|---|---|
| H1's equivalence test: each small model in system C against Claude Opus 5.5 in system F | 10 | none |

### 55. [`equivalence_c_against_e.md`](../results/equivalence_c_against_e.md): The check on H1's equivalence test: each small model in system C against Claude Opus 5.5 in system E

- **Status:** Superseded by equal_weights_scores.md: H1 now uses equal weights, every order for the small models and both large models (study log entry 73).
- **Plays:** 300: the 200 test plays and the 100 between plays.
- **Paper section:** 3. Results: H1.
- **Written by:** `real_mix/score_equivalence.py`.
- **What it holds:** The check on H1's equivalence test: the same test against Claude Opus 5.5 in system E, the game situation alone, H1's test until 25 November 2026.

| Table | Rows | CSV file |
|---|---|---|
| The check on H1's equivalence test: each small model in system C against Claude Opus 5.5 in system E | 10 | none |

### 56. [`paired_comparisons.md`](../results/paired_comparisons.md): H2's paired comparisons: system C against B, and system D against B

- **Status:** Superseded: H2's comparisons are now Lu Zhu's, each condition against Condition A (checkpoint8/test-results-and-graphs/confidence_interval_analysis.md).
- **Plays:** 300: the 200 test plays and the 100 between plays.
- **Paper section:** 3. Results: H2.
- **Written by:** `real_mix/score_paired.py`.
- **What it holds:** H2's paired comparisons, system C against B and system D against B, in one Holm count of 20.

| Table | Rows | CSV file |
|---|---|---|
| H2's paired comparisons: system C against B, and system D against B | 20 | none |

### 57. [`system_g_scores.md`](../results/system_g_scores.md): System G: reliability, G against C, and G against expected points alone

- **Status:** Out of the study's design: the risk labels left the study on 25 November 2026 (study log entry 73).
- **Plays:** 300: the 200 test plays and the 100 between plays.
- **Paper section:** 2. Methodology: System G; 3. Results.
- **Written by:** `real_mix/score_system_g.py`.
- **What it holds:** System G's three questions, each with its own Holm count: is each model reliable in G, does G improve on C, and does G match expected points alone.

| Table | Rows | CSV file |
|---|---|---|
| Table 1. Is each model reliable in system G? | 11 | none |
| Table 2. Does system G improve on system C? | 10 | none |
| Table 3. Does each model in system G match expected points alone? | 10 | none |

### 58. [`g_without_labels_scores.md`](../results/g_without_labels_scores.md): System G without its risk labels: reliability, and what the expected points and the labels each add

- **Status:** Superseded by equal_weights_scores.md: its reliability rows; its comparisons with systems C and G left the design on 25 November 2026 (study log entry 73).
- **Plays:** 300: the 200 test plays and the 100 between plays.
- **Paper section:** 2. Methodology: System G; 3. Results.
- **Written by:** `real_mix/score_g_no_labels.py`.
- **What it holds:** System G without its two risk labels, three questions with their own Holm counts: is each model reliable in it, do the expected points help (it minus C), and do the two risk labels help (G minus it).

| Table | Rows | CSV file |
|---|---|---|
| Table 1. Is each model reliable in G without labels? | 10 | none |
| Table 2. Do the expected points help? | 10 | none |
| Table 3. Do the two risk labels help? | 10 | none |

### 59. [`heuristics_scores.md`](../results/heuristics_scores.md): The heuristics trials: reliability, and the heuristics against B, C and System H

- **Status:** Superseded by equal_weights_scores.md: its reliability rows; its comparisons give way to Lu Zhu's, each condition against Condition A (study log entry 73).
- **Plays:** 300: the 200 test plays and the 100 between plays.
- **Paper section:** 3. Results.
- **Written by:** `real_mix/score_heuristics.py`.
- **What it holds:** The heuristics trials, "B plus the heuristics" and "C plus the heuristics", for all ten models: reliability, and the heuristics against B, C and System H.

| Table | Rows | CSV file |
|---|---|---|
| Question 1. Is each model reliable in "B plus the heuristics"? | 10 | none |
| Question 2. Do the heuristics help in system B? | 10 | none |
| Question 3. Does each model in "B plus the heuristics" match System H? | 10 | none |
| Question 4. Is each model reliable in "C plus the heuristics"? | 10 | none |
| Question 5. Do the heuristics help in system C? | 10 | none |

### 60. [`trees_table4.md`](../results/trees_table4.md): The trained trees on Table 4's 300 plays

- **Status:** Superseded by equal_weights_scores.md: its benchmark rows, with equal weights.
- **Plays:** Trained on 3,355 plays of 2025; scored on the 200 test plays and the 100 between plays.
- **Paper section:** 3. Results: the baselines.
- **Written by:** `ml_baseline/score_trees_table4.py`.
- **What it holds:** The gradient-boosted trees, a benchmark that joins no Holm count, re-averaged on Table 4's 300 plays with system B's and system C's inputs, beside System H.

| Table | Rows | CSV file |
|---|---|---|
| Settings chosen on 2025 | 2 | [`score_trees_table4_settings_chosen_on_2025.csv`](../results/tables/score_trees_table4_settings_chosen_on_2025.csv) |
| The figures | 3 | [`score_trees_table4_the_figures.csv`](../results/tables/score_trees_table4_the_figures.csv) |

### 61. [`judge_scores.md`](../results/judge_scores.md): Argues for choice: does the reason argue for the action the model chose?

- **Status:** Superseded in part by judge_200_scores.md: its hand-label checks of sheets 1 and 2 are current, its 50-play rates are not.
- **Plays:** 50 plays of the first trial.
- **Paper section:** Appendices: the judge check.
- **Written by:** `judge/score_judge.py`.
- **What it holds:** The judge's verdicts on the first trial, and its check against the hand labels of sheets 1 and 2.

| Table | Rows | CSV file |
|---|---|---|
| Second sheet: the judge's flagged reasons (1) | 3 | none |
| Second sheet: the judge's flagged reasons (2) | 14 | none |
| Second sheet, labeled a second time (1) | 3 | none |
| Second sheet, labeled a second time (2) | 5 | none |
| Results by condition | 4 | none |
| Results by model and condition | 21 | none |
| Win probability given up | 4 | none |
| Do the cited figures favor the choice? | 8 | none |

### 62. [`at_a_glance.md`](../results/at_a_glance.md): NFL fourth-down study: the results at a glance

- **Status:** Superseded in part by equal_weights_scores.md: it stands as of study log entry 44, 16 November, and later results are not in it.
- **Plays:** The 200 test plays and the 100 between plays.
- **Paper section:** None: cite the newer page.
- **Written by:** `exec_summary/build_at_a_glance.py`.
- **What it holds:** The results at a glance, for the team.

| Table | Rows | CSV file |
|---|---|---|
| Table 1. Language models | 19 | [`build_at_a_glance_language_models.csv`](../results/tables/build_at_a_glance_language_models.csv) |
| Table 2. Choosers that use no language model | 7 | [`build_at_a_glance_choosers_that_use_no_language_model.csv`](../results/tables/build_at_a_glance_choosers_that_use_no_language_model.csv) |
| Table 3. Language models on the 100 between plays | 18 | [`build_at_a_glance_language_models_on_the_100_between_plays.csv`](../results/tables/build_at_a_glance_language_models_on_the_100_between_plays.csv) |
| Table 4. Choosers that use no language model, on the 100 between plays | 5 | [`build_at_a_glance_choosers_that_use_no_language_model_on_the_100_between_plays.csv`](../results/tables/build_at_a_glance_choosers_that_use_no_language_model_on_the_100_between_plays.csv) |

### 63. [`scores_200.md`](../results/scores_200.md): Scores on the 200 plays

- **Status:** Superseded by equal_weights_scores.md.
- **Plays:** 200 test plays.
- **Paper section:** None: cite the newer page.
- **Written by:** `scores_200/score_200.py`.
- **What it holds:** Every system on the 200 test plays, before the re-averaging to the real mix.

| Table | Rows | CSV file |
|---|---|---|
| Every system on the 200 plays | 13 | [`score_200_every_system_on_the_200_plays.csv`](../results/tables/score_200_every_system_on_the_200_plays.csv) |
| Each model | 43 | [`score_200_each_model.csv`](../results/tables/score_200_each_model.csv) |
| What the extra numbers change, model by model | 15 | [`score_200_what_the_extra_numbers_change_model_by_model.csv`](../results/tables/score_200_what_the_extra_numbers_change_model_by_model.csv) |
| Rules that need no language model | 9 | [`score_200_rules_that_need_no_language_model.csv`](../results/tables/score_200_rules_that_need_no_language_model.csv) |
| Cost and time per call | 15 | [`score_200_cost_and_time_per_call.csv`](../results/tables/score_200_cost_and_time_per_call.csv) |
| Counts for the study log (1) | 3 | [`score_200_counts_for_the_study_log_1.csv`](../results/tables/score_200_counts_for_the_study_log_1.csv) |
| Counts for the study log (2) | 4 | [`score_200_counts_for_the_study_log_2.csv`](../results/tables/score_200_counts_for_the_study_log_2.csv) |
| Counts for the study log (3) | 3 | [`score_200_counts_for_the_study_log_3.csv`](../results/tables/score_200_counts_for_the_study_log_3.csv) |
| Check against the Phase 2 report | 5 | [`score_200_check_against_the_phase_2_report.csv`](../results/tables/score_200_check_against_the_phase_2_report.csv) |

### 64. [`order_balanced_bc.md`](../results/order_balanced_bc.md): Systems B and C balanced for the order of the actions

- **Status:** Superseded by equal_weights_scores.md.
- **Plays:** 200 test plays.
- **Paper section:** None: cite the newer page.
- **Written by:** `position/score_balanced.py`.
- **What it holds:** Systems B and C balanced for the order of the actions, on the 200 test plays.

| Table | Rows | CSV file |
|---|---|---|
| Systems B and C balanced for the order of the actions | 8 | none |
| Gemma 4 26B A4B in systems B and C with the actions reversed (1) | 4 | none |
| Gemma 4 26B A4B in systems B and C with the actions reversed (2) | 4 | none |

### 65. [`repeated_reasons_200.md`](../results/repeated_reasons_200.md): Reasons repeated on different plays: the 200 plays

- **Status:** Superseded by repeated_reasons_between.md.
- **Plays:** 200 test plays.
- **Paper section:** None: cite the newer page.
- **Written by:** `reasons/repeated.py --plays 200`.
- **What it holds:** Reasons repeated on different plays, on the 200 test plays.

| Table | Rows | CSV file |
|---|---|---|
| Reasons repeated on different plays: the 200 plays | 15 | none |

### 66. [`scores.md`](../results/scores.md): Scores of the NFL fourth-down trial

- **Status:** Superseded by equal_weights_scores.md.
- **Plays:** 50 plays of the first trial.
- **Paper section:** None: cite the newer page.
- **Written by:** `score_trial.py`.
- **What it holds:** The first trial's scores and tests.

| Table | Rows | CSV file |
|---|---|---|
| Table 1. Scores for each model and condition | 21 | none |
| Table 2. Fixed strategies on the same plays | 5 | none |
| Table 3. Invalid replies counted as the worst offered action | 6 | none |
| Table 4. Reliable models: those that give up less than the critical value | 3 | none |
| Tests A, all 50 plays: one condition against another, same model | 21 | none |
| Tests B, all 50 plays: each model and condition against a random pick | 21 | none |
| Tests A, the 25 clear plays: one condition against another, same model | 21 | none |
| Tests B, the 25 clear plays: each model and condition against a random pick | 21 | none |

### 67. [`large_scores.md`](../results/large_scores.md): Systems E and F: the large models

- **Status:** Superseded by equal_weights_scores.md.
- **Plays:** 50 plays of the first trial.
- **Paper section:** None: cite the newer page.
- **Written by:** `large/score_large.py`.
- **What it holds:** Systems E and F, the two large models, on the first trial.

| Table | Rows | CSV file |
|---|---|---|
| Decisions | 4 | none |
| Cost and time | 2 | none |
| Tests | 10 | none |

### 68. [`always_try_scores.md`](../results/always_try_scores.md): Each model against "always try for a first down"

- **Status:** Superseded by rules_2026_score.md.
- **Plays:** 50 plays of the first trial.
- **Paper section:** None: cite the newer page.
- **Written by:** `baseline/always_try.py`.
- **What it holds:** Each model against the rule "always try for a first down".

| Table | Rows | CSV file |
|---|---|---|
| Share of valid replies that try for a first down | 8 | none |
| Tests against the rule | 21 | none |

### 69. [`cost_time.md`](../results/cost_time.md): Cost and time per decision

- **Status:** Superseded by latency_200.md.
- **Plays:** 50 plays of the first trial.
- **Paper section:** None: cite the newer page.
- **Written by:** `costs/cost_time.py`.
- **What it holds:** Cost and time per decision on the first trial.

| Table | Rows | CSV file |
|---|---|---|
| Cost and time per decision | 9 | none |
| Check against the billed cost | 2 | none |

### 70. [`play_ranges.md`](../results/play_ranges.md): 95% ranges by resampling whole plays

- **Status:** Superseded by equal_weights_scores.md.
- **Plays:** 50 plays of the first trial.
- **Paper section:** None: cite the newer page.
- **Written by:** `ranges/play_ranges.py`.
- **What it holds:** 95% ranges by redrawing whole plays.

| Table | Rows | CSV file |
|---|---|---|
| 95% ranges by resampling whole plays | 25 | none |

### 71. [`repeated_reasons.md`](../results/repeated_reasons.md): Reasons repeated on different plays

- **Status:** Superseded by repeated_reasons_between.md.
- **Plays:** 50 plays of the first trial.
- **Paper section:** None: cite the newer page.
- **Written by:** `reasons/repeated.py`.
- **What it holds:** Reasons repeated on different plays, on the first trial.

| Table | Rows | CSV file |
|---|---|---|
| Reasons repeated on different plays | 9 | none |

## Figures

The figure reference, [`figure_catalog.md`](figure_catalog.md), shows each figure with its full caption.

| # | Figure | File | Status | Paper section |
|---|---|---|---|---|
| 1 | Reduction in win probability lost against Condition A | [`figure2_449.png`](../../../checkpoint7/nfl-fourth-down/paper_emc2/figure2_449.png) | Current | 3. Results: H2 and H3 |
| 2 | Win probability lost against cost, estimated energy and response time | [`figure3_449.png`](../../../checkpoint7/nfl-fourth-down/paper_emc2/figure3_449.png) | Current | 3. Results: cost, energy and response time |
| 3 | Small models in systems B, C, G, B+H and C+H | [`model_performance_tests_A_to_E.png`](../../../checkpoint8/test-results-and-graphs/model_performance_tests_A_to_E.png) | Current | 3. Results |
| 4 | Invalid replies of the small models | [`invalid-results-rates.png`](../../../checkpoint8/test-results-and-graphs/invalid-results-rates.png) | Current | 2. Methodology: invalid replies |
| 5 | Small models in system D | [`model_performance_small_baseline.png`](../../../checkpoint8/test-results-and-graphs/model_performance_small_baseline.png) | Current | 3. Results: the baselines |
| 6 | Each small model's improvement over system B, in C, G, B+H and C+H | [`model_improvement_A_reference.png`](../../../checkpoint8/test-results-and-graphs/model_improvement_A_reference.png) | Current | 3. Results: H2, system G and the heuristic-rules trials |
| 7 | The two large models in systems E and F | [`model_performance_large_baselines.png`](../../../checkpoint8/test-results-and-graphs/model_performance_large_baselines.png) | Current | 3. Results |
| 8 | Preference for the first position, 2-action plays | [`position_bias_2_options.png`](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_2_options.png) | Current | 4. Discussion: the order effect |
| 9 | Preference for the first position, 3-action plays | [`position_bias_3_options.png`](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_3_options.png) | Current | 4. Discussion: the order effect |
| 10 | Accuracy and loss by order of the actions, system B, 2-action plays | [`position_bias_orders_A_2.png`](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_A_2.png) | Current | Appendices |
| 11 | Accuracy and loss by order of the actions, system B, 3-action plays | [`position_bias_orders_A_3.png`](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_A_3.png) | Current | Appendices |
| 12 | Accuracy and loss by order of the actions, system C, 2-action plays | [`position_bias_orders_B_2.png`](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_B_2.png) | Current | Appendices |
| 13 | Accuracy and loss by order of the actions, system C, 3-action plays | [`position_bias_orders_B_3.png`](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_B_3.png) | Current | Appendices |
| 14 | Accuracy and loss by order of the actions, system G, 2-action plays | [`position_bias_orders_C_2.png`](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_C_2.png) | Current | Appendices |
| 15 | Accuracy and loss by order of the actions, system G, 3-action plays | [`position_bias_orders_C_3.png`](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_C_3.png) | Current | Appendices |
| 16 | Accuracy and loss by order of the actions, system D, 2-action plays | [`position_bias_orders_F_2.png`](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_F_2.png) | Current | Appendices |
| 17 | Accuracy and loss by order of the actions, system D, 3-action plays | [`position_bias_orders_F_3.png`](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_F_3.png) | Current | Appendices |
| 18 | Figure 4: win probability given up against model size | [`fig4_size_equal_weights.png`](../../../checkpoint7/nfl-fourth-down/figures/fig4_size_equal_weights.png) | Current | 3. Results: H2 and H3 |
| 19 | Figure 5: win probability given up against cost | [`fig5_cost_equal_weights.png`](../../../checkpoint7/nfl-fourth-down/figures/fig5_cost_equal_weights.png) | Current | 3. Results: H3 |
| 20 | Each small model's improvement over system B, in C, G, B+H and C+H, all 449 plays | [`model_improvement_A_reference.png`](../../../checkpoint8/test-results-and-graphs/plays_449/model_improvement_A_reference.png) | Current | 3. Results: H2, system G and the heuristic-rules trials |
| 21 | Preference for the first position, 2-action plays, all 449 plays | [`position_bias_2_options.png`](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_2_options.png) | Current | 4. Discussion: the order effect |
| 22 | Preference for the first position, 3-action plays, all 449 plays | [`position_bias_3_options.png`](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_3_options.png) | Current | 4. Discussion: the order effect |
| 23 | Accuracy and loss by order of the actions, system B, 2-action plays, all 449 plays | [`position_bias_orders_A_2.png`](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_A_2.png) | Current | Appendices |
| 24 | Accuracy and loss by order of the actions, system B, 3-action plays, all 449 plays | [`position_bias_orders_A_3.png`](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_A_3.png) | Current | Appendices |
| 25 | Accuracy and loss by order of the actions, system C, 2-action plays, all 449 plays | [`position_bias_orders_B_2.png`](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_B_2.png) | Current | Appendices |
| 26 | Accuracy and loss by order of the actions, system C, 3-action plays, all 449 plays | [`position_bias_orders_B_3.png`](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_B_3.png) | Current | Appendices |
| 27 | Accuracy and loss by order of the actions, system G, 2-action plays, all 449 plays | [`position_bias_orders_C_2.png`](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_C_2.png) | Current | Appendices |
| 28 | Accuracy and loss by order of the actions, system G, 3-action plays, all 449 plays | [`position_bias_orders_C_3.png`](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_C_3.png) | Current | Appendices |
| 29 | Accuracy and loss by order of the actions, system D, 2-action plays, all 449 plays | [`position_bias_orders_F_2.png`](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_F_2.png) | Current | Appendices |
| 30 | Accuracy and loss by order of the actions, system D, 3-action plays, all 449 plays | [`position_bias_orders_F_3.png`](../../../checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_F_3.png) | Current | Appendices |
| 31 | Reduction in win probability lost against Condition A, as Lu Zhu drew it | [`figure2_as_drawn_449.png`](../../../checkpoint7/nfl-fourth-down/paper_emc2/figure2_as_drawn_449.png) | Superseded by the paper's Figure 2, which counts every play the same | None: cite the newer page |
| 32 | Figure 4: win probability given up against model size | [`fig4_size_table4.png`](../../../checkpoint7/nfl-fourth-down/figures/fig4_size_table4.png) | Superseded by the equal-weights figure of the same number: drawn from Table 4 under the real 2026 mix (study log entry 74) | 3. Results: H3 |
| 33 | Figure 5: win probability given up against cost | [`fig5_cost_table4.png`](../../../checkpoint7/nfl-fourth-down/figures/fig5_cost_table4.png) | Superseded by the equal-weights figure of the same number: drawn from Table 4 under the real 2026 mix (study log entry 74) | 3. Results: H3 |
| 34 | Figure 4 of the Phase 3 report: size, on the 200 plays | [`fig4_size_200.png`](../../../checkpoint7/nfl-fourth-down/figures/fig4_size_200.png) | Superseded by Figure 4 from Table 4 | None: cite the newer page |
| 35 | Figure 5 of the Phase 3 report: cost, on the 200 plays | [`fig5_cost_200.png`](../../../checkpoint7/nfl-fourth-down/figures/fig5_cost_200.png) | Superseded by Figure 5 from Table 4 | None: cite the newer page |
| 36 | Figure 1 of the Phase 2 report: size, on the 50 plays | [`fig1_size.png`](../../../checkpoint7/nfl-fourth-down/figures/fig1_size.png) | Superseded by Figure 4 from Table 4 | None: cite the newer page |
| 37 | Figure 2 of the Phase 2 report: cost, on the 50 plays | [`fig2_cost.png`](../../../checkpoint7/nfl-fourth-down/figures/fig2_cost.png) | Superseded by Figure 5 from Table 4 | None: cite the newer page |
| 38 | Figure 3 of the Phase 2 report: close and clear plays | [`fig3_kind.png`](../../../checkpoint7/nfl-fourth-down/figures/fig3_kind.png) | Superseded: Table 4 weights close, between and clear plays by the real mix | None: cite the newer page |

## Documents

| # | Document | File | Status | Paper section | What it holds |
|---|---|---|---|---|---|
| 1 | The study log | [`study_log.md`](../../../checkpoint7/nfl-fourth-down/study_log.md) | Current | Every section | Every decision and result of the study, entry by entry, with its figures and the pages behind them. |
| 2 | Methodology, draft 12 | [`methodology_section_11-25-2026-rev12.md`](../../../checkpoint7/nfl-fourth-down/paper/methodology_section_11-25-2026-rev12.md) | Out of date in part: its statistics part predates the decisions of study log entry 73 (equal weights, play-by-play redraws, bars of 0.05) | 2. Methodology | The methodology draft: the score, the plays, the systems, the reliability test and the Holm counts, with the benchmarks outside the counts, and H1 against Claude Opus 5.5 in system F. |
| 3 | Methodology, draft 11 | [`methodology_section_11-22-2026-rev11.md`](../../../checkpoint7/nfl-fourth-down/paper/methodology_section_11-22-2026-rev11.md) | Superseded by methodology_section_11-25-2026-rev12.md | 2. Methodology | The methodology draft: the score, the plays, the systems, the reliability test and the Holm counts, with the benchmarks outside the counts. |
| 4 | Methodology, draft 10 | [`methodology_section_11-17-2026-rev10.md`](../../../checkpoint7/nfl-fourth-down/paper/methodology_section_11-17-2026-rev10.md) | Superseded by methodology_section_11-22-2026-rev11.md | 2. Methodology | The methodology draft: the score, the plays, the systems, the reliability test and the Holm counts. |
| 5 | Preliminary paper outline, revision 14 | [`paper_outline_preliminary_11-22-2026-rev14.md`](../../../checkpoint7/nfl-fourth-down/paper/paper_outline_preliminary_11-22-2026-rev14.md) | Superseded by framework revision 7, the framework of record since 24 November 2026 (study log entry 68) | Every section | The last outline of the paper, a record: its H1 still pairs system C with Claude Opus 5.5 in system E, as H1 did until 25 November 2026. |
| 6 | Figures for the paper: a reference | [`figure_catalog.md`](../../../checkpoint7/nfl-fourth-down/paper/figure_catalog.md) | Current | Every section with a figure | Every figure, with what it shows, its data and the script that draws it. |
| 7 | System G: results for all 10 models | [`note_to_lu_system_g_ten_models_11-17-2026-rev01.md`](../../../checkpoint7/nfl-fourth-down/paper/note_to_lu_system_g_ten_models_11-17-2026-rev01.md) | Current | 2. Methodology: System G; 3. Results | System G's three questions for all ten models, written for Lu Zhu. |
| 8 | System H: A Heuristics-based Decision Method | [`system_h_2026-11-15.md`](../../../checkpoint7/nfl-fourth-down/rules_page/system_h_2026-11-15.md) | Current | Appendices: System H's six heuristic rules | The six heuristic rules System H follows, and its result on the 2026 plays. |
| 9 | Consolidated decision results (Lu Zhu) | [`final_report_results.md`](../../../checkpoint8/test-results-and-graphs/final_report_results.md) | Current | Appendices: the data | final_report_results.csv, which final_report_results.py writes and the repo does not keep: 167,598 decision calls from 90 run files, one row each. |
| 10 | Model performance CSV (Lu Zhu) | [`model_performance.md`](../../../checkpoint8/test-results-and-graphs/model_performance.md) | Current | 3. Results | model_performance.csv, which model_performance.py writes and the repo no longer keeps: the compact version of the consolidated results that the graphs are drawn from. |
| 11 | Computational efficiency analysis (Lu Zhu) | [`computational_effeciency_analysis.md`](../../../checkpoint8/test-results-and-graphs/computational_effeciency_analysis/computational_effeciency_analysis.md) | Current | 3. Results: H3, efficiency | Time per decision, tokens, reasoning tokens and cost per call for 144,126 calls in 493 groups, and six Colab session rows with energy and memory. |
| 12 | Aggregated paired differences (Lu Zhu) | [`differences_analysis.md`](../../../checkpoint8/test-results-and-graphs/differences_analysis.md) | Current | 3. Results: H2 and system G | Each model's C minus B, G minus B and G minus C, play by play. |
| 13 | Paired uncertainty analysis with fixed play-category weights (Lu Zhu) | [`confidence_interval_analysis.md`](../../../checkpoint8/test-results-and-graphs/confidence_interval_analysis.md) | Current | 3. Results: H2 and system G | 95% ranges for C minus B, G minus B and G minus C, redrawing games and plays: 60 rows. |
| 14 | Position-bias analysis (Lu Zhu) | [`position_bias.md`](../../../checkpoint8/test-results-and-graphs/position_bias/position_bias.md) | Current | 4. Discussion: the order effect | How often each model picks the action listed first, and its graphs. |
| 15 | What changed after the Phase 3 addendum | [`team_summary_11-19-2026-rev02.md`](../../../checkpoint7/nfl-fourth-down/records/team_summary_11-19-2026-rev02.md) | Superseded in part: it stands as of 13 November | None: cite the newer page | A summary for Ian and the team of the changes after the Phase 3 addendum. |
| 16 | System G: results for 8 models | [`note_to_lu_system_g_results_11-17-2026-rev01.md`](../../../checkpoint7/nfl-fourth-down/records/note_to_lu_system_g_results_11-17-2026-rev01.md) | Superseded by note_to_lu_system_g_ten_models_11-17-2026-rev01.md | None: cite the newer page | System G's results before the last two models were in. |
| 17 | CodeCarbon: a note to the team | [`codecarbon_note_to_team_11-15-2026-rev01.md`](../../../checkpoint7/nfl-fourth-down/records/codecarbon_note_to_team_11-15-2026-rev01.md) | Superseded in part by study log entry 59, where CodeCarbon first ran | None: cite the newer page | The proposal to measure energy with CodeCarbon on Colab. |
| 18 | Addendum to the Phase 3 report: action order and the Holm adjustment | [`nfl_phase3_addendum_2026-11-11.md`](../../../checkpoint7/nfl-fourth-down/nfl_phase3_addendum_2026-11-11.md) | Superseded by equal_weights_scores.md | None: cite the newer page | The order of the actions and the Holm adjustment on the 200 test plays. |
| 19 | Fourth-down decisions on 200 plays: reasoning models and a trained baseline | [`nfl_phase3_report_2026-11-11.md`](../../../checkpoint7/nfl-fourth-down/nfl_phase3_report_2026-11-11.md) | Superseded by equal_weights_scores.md | None: cite the newer page | The Phase 3 report on the 200 test plays; an HTML edition sits beside it. |
| 20 | Model evaluation: fourth-down decisions, their cost, and the rationales | [`nfl_phase2_report_2026-11-10.md`](../../../checkpoint7/nfl-fourth-down/nfl_phase2_report_2026-11-10.md) | Superseded by the 200- and 300-play pages | None: cite the newer page | The Phase 2 report on the 50 plays; an HTML edition sits beside it. |
| 21 | Trial report for Ian, 10 November | [`nfl_trial_report_for_ian_2026-11-10.md`](../../../checkpoint7/nfl-fourth-down/nfl_trial_report_for_ian_2026-11-10.md) | Superseded by the Phase 2 report | None: cite the newer page | The first trial's report, with two large models and always trying; an HTML edition sits beside it. |
| 22 | Trial report for Ian, 8 November | [`nfl_trial_report_for_ian_2026-11-08.md`](../../../checkpoint7/nfl-fourth-down/nfl_trial_report_for_ian_2026-11-08.md) | Superseded by the report of 10 November | None: cite the newer page | The first draft of the first trial's report; an HTML edition sits beside it. |
