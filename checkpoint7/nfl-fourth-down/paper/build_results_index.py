"""Build the index of every results table, document and figure the paper can draw on.

The index lists each results page of results/ with every table on it, each figure of the figure
reference (build_figure_catalog.FIGURES), and each document that holds results. Every entry
names its file, the plays it rests on, whether it is current, the paper section it serves (the
sections of framework revision 7, the framework of record) and the script that writes it. It
writes three versions of one index, beside this script:

  results-tables-documents-and-figures-index_<date>-<rev>.md    a page that reads on GitHub;
  results-tables-documents-and-figures-index_<date>-<rev>.html  the same page, self-contained;
  results-tables-documents-and-figures-index_<date>-<rev>.csv   one row per table, figure and
                                                                document, to sort and filter.

The tables, their headings and their row counts come from the pages themselves
(table_csvs.table_headings). The status, plays, section and description of each page and
document are written below, in PAGES and DOCUMENTS. The build stops when a results page has no
entry, or an entry names a page, script or file that does not exist, so a new page must be
described here before the build passes.

    python paper/build_results_index.py
"""

import csv
import functools
import html
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parent.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(HERE))

import build_figure_catalog as fc  # noqa: E402
import table_csvs as tc  # noqa: E402

BASE = "results-tables-documents-and-figures-index"
REVISION = "12-11-2026-rev29"  # the UTC date, month first, and the revision
OUT = {ext: HERE / f"{BASE}_{REVISION}.{ext}" for ext in ("md", "html", "csv")}
TITLE = "Results tables, documents and figures: an index"
DATE_TEXT = "11 December 2026"  # the same UTC date as REVISION, written out
BYLINE = (
    "Joseph Catanzarite, with Claude as research partner. "
    f"{DATE_TEXT} (UTC), revision {int(REVISION.rsplit('rev', 1)[1])}."
)

# The sections of framework revision 7, the framework of record (study log entry 70). It has
# no section of its own for System G, whose part Lu Zhu writes inside Methodology, and its
# Conclusions hold the notes on limitations.
METHOD = "2. Methodology"
SYSTEM_G = "2. Methodology: System G"
RESULTS = "3. Results"
DISCUSSION = "4. Discussion"
LIMITS = "5. Conclusions"
APPENDICES = "Appendices"
NOT_CITED = "None: cite the newer page"

P300 = "300: the 200 test plays and the 100 between plays"
P449 = "449: the 300 earlier plays and the 149 extra plays"
P200 = "200 test plays"
P50 = "50 plays of the first trial"

# One entry per results page: status, plays, paper section, the script that writes it, and what
# it holds. "Superseded by X" names the page to cite instead. Current pages come first.
PAGES = {
    "equal_weights_scores_449.md": {
        "status": "Current",
        "plays": P449,
        "section": f"{RESULTS}: the reliability test, H1 and the benchmark rows",
        "writer": "equal_weights/score_equal_weights.py",
        "holds": "The figures of equal_weights_scores.md on all 449 plays (study log entry 80), every play counting the same (entry 81): the reliability test over 54 model+conditions, H1's 20 non-inferiority tests with the check against Large Models Baseline 1, and the benchmark rows.",
    },
    "emc2_cost_tokens_449.md": {
        "status": "Current",
        "plays": P449,
        "section": f"{RESULTS}: cost, energy and response time (the EMC2 paper's cost sentences and Figure 3)",
        "writer": "paper_emc2/cost_tokens.py",
        "holds": "The EMC2 paper's costs and tokens on all 449 plays (study log entry 82): calls, valid replies, tokens and cost per 1,000 calls in Condition B and Large Models Baseline 2, from Lu Zhu's per-call table; the calls with no recorded price; input tokens and cost by Condition; the Colab sessions' cost.",
    },
    "emc2_notebook_values_449.md": {
        "status": "Current",
        "plays": P449,
        "section": f"{RESULTS}: cost, energy and response time",
        "writer": "paper_emc2/notebook_values.py",
        "holds": "Every bar, point and whisker that Lu Zhu's notebooks draw in the framework document's Figures 1, 2, 3 and 5, on all 449 plays; the EMC2 paper's Figure 3 takes its response times from it (study log entry 82).",
    },
    "emc2_c_and_e_against_b_449.md": {
        "status": "Current",
        "plays": P449,
        "section": f"{RESULTS}: paired improvements, Conditions C and E against Condition B",
        "writer": "paper_emc2/c_and_e_against_b.py",
        "holds": "Conditions C and E against Condition B for the ten small models, one Holm family of 20, every play counting the same: the EMC2 paper's Results paragraph (study log entry 82).",
    },
    "emc2_e_against_d_449.md": {
        "status": "Current",
        "plays": P449,
        "section": f"{RESULTS}: paired improvements, Condition E against Condition D",
        "writer": "paper_emc2/e_against_d.py",
        "holds": "Condition E against Condition D for the ten small models, its own Holm family of 10, every play counting the same: the EMC2 paper's Results sentence on what the success probabilities add to the heuristic rules, a comparison added after the main analysis (study log entry 90).",
    },
    "emc2_paper_counts_449.md": {
        "status": "Current",
        "plays": P449,
        "section": f"{RESULTS}: two counts in the paper",
        "writer": "paper_emc2/paper_counts.py",
        "holds": "Two counts that the EMC2 paper states: Conditions B to E improve the ten small models in 30 of the 40 comparisons with Condition A and worsen them in 2, counted from Figure 2's table, where every play counts the same; no configuration gives up no more than Gemma 4 26B A4B in Condition C for no more cost or estimated energy, and only Claude Opus 5.5 gives up less, at 26 to 31 times the cost (study log entries 91 and 93).",
    },
    "emc2_h1_limit_check_449.md": {
        "status": "Current",
        "plays": P449,
        "section": f"{METHOD}: H1's limit of 0.25 points",
        "writer": "paper_emc2/h1_limit_check.py",
        "holds": "For each small model, the smallest H1 limit at which it passes against both large models: Gemma 4 26B A4B from 0.20 points, the next model from 0.74 (study log entry 82).",
    },
    "emc2_order_shift_small_models_449.md": {
        "status": "Current",
        "plays": P449,
        "section": f"{METHOD}: the order of the actions",
        "writer": "paper_emc2/order_shift_small_models.py",
        "holds": "The large models' order test measured the same way on the ten small models in Conditions A and B: the shift of the mean loss and the plays with a new choice (study log entry 82).",
    },
    "order_test_large_scores_449.md": {
        "status": "Current",
        "plays": P449,
        "section": f"{METHOD}: the order of the actions",
        "writer": "equal_weights/score_order_test.py",
        "holds": "The order test of the large models on all 449 plays (study log entry 80).",
    },
    "game_sampling_check_449.md": {
        "status": "Current",
        "plays": P449,
        "section": f"{METHOD}: sampling",
        "writer": "equal_weights/game_sampling_check.py",
        "holds": "Each family of statistical tests on all 449 plays redone with whole games redrawn (study log entry 80).",
    },
    "condition_c_copying_449.md": {
        "status": "Current",
        "plays": P449,
        "section": f"{DISCUSSION}: Condition C",
        "writer": "equal_weights/condition_c_copying.py",
        "holds": "On all 449 plays, the share of each small model's valid replies that take the action with the most expected points, in Condition B and in Condition C (study log entry 80).",
    },
    "energy_estimates_449.md": {
        "status": "Current",
        "plays": P449,
        "section": f"{RESULTS}: computational efficiency (energy)",
        "writer": "energy/estimate_energy.py",
        "holds": "Estimated energy and carbon of the replies behind the 54 model+conditions on all 449 plays, with the measured Colab sessions (study log entry 80).",
    },
    "invalid_as_worst_equal_weights_449.md": {
        "status": "Current",
        "plays": P449,
        "section": f"{METHOD}: invalid replies",
        "writer": "equal_weights/invalid_as_worst_check.py",
        "holds": "The three families on all 449 plays with each invalid reply scored as the worst and as a random action (study log entry 80).",
    },
    "equal_weights_scores.md": {
        "status": "Current",
        "plays": P300,
        "section": f"{RESULTS}: the reliability test, H1 and the benchmark rows",
        "writer": "equal_weights/score_equal_weights.py",
        "holds": "The paper's own figures under the decisions of 25 and 27 November 2026 "
        "(every play counting the same since 2 December, study log entry 81; play-by-play redraws, 100,000 of them, every order for the small "
        "models, bars of 0.05): the reliability test over 54 model+conditions in one Holm "
        "family, H1's 20 non-inferiority tests against both large models with a check against "
        "Large Models Baseline 1, and the benchmark rows.",
    },
    "order_test_large_scores.md": {
        "status": "Current",
        "plays": P300,
        "section": f"{METHOD}: the order of the actions",
        "writer": "equal_weights/score_order_test.py",
        "holds": "The order test of the large models: each large model in each baseline, all "
        "300 plays once in another order, against its usual order, in one Holm family of 4.",
    },
    "game_sampling_check.md": {
        "status": "Current",
        "plays": P300,
        "section": f"{METHOD}: sampling",
        "writer": "equal_weights/game_sampling_check.py",
        "holds": "Game sampling against play-by-play sampling for H2's 40 comparisons (Lu "
        "Zhu's file, her redraws repeated), the reliability test and H1: range widths and "
        "the verdicts that change.",
    },
    "condition_c_copying.md": {
        "status": "Current",
        "plays": P300,
        "section": f"{DISCUSSION}: Condition C",
        "writer": "equal_weights/condition_c_copying.py",
        "holds": "For each small model, the share of its valid replies that take the action with "
        "the most expected points, in Condition B and in Condition C, beside its Condition C "
        "figure and the figure of expected points alone.",
    },
    "energy_estimates.md": {
        "status": "Current",
        "plays": P300,
        "section": f"{RESULTS}: computational efficiency (energy)",
        "writer": "energy/estimate_energy.py",
        "holds": "Estimated energy and carbon (EcoLogits 0.12.0, one power usage effectiveness "
        "range of 1.09 to 1.20, the United States electricity factor) per 1,000 replies for the 54 "
        "model+conditions, what each estimate assumes about the model, and the card energy "
        "measured on Colab beside the estimate for the same calls.",
    },
    "expected_points_time_449.md": {
        "status": "Current",
        "plays": P449,
        "section": f"{RESULTS}: computational efficiency (time of the added inputs)",
        "writer": "costs/time_expected_points.py --plays 449",
        "holds": "Seconds to compute the expected points behind Condition C, and to run nfl4th, "
        "on all 449 plays on this study's computer, with the expected points checked against the "
        "committed ones.",
    },
    "expected_points_time.md": {
        "status": "Current",
        "plays": P300,
        "section": f"{RESULTS}: computational efficiency (time of the added inputs)",
        "writer": "costs/time_expected_points.py",
        "holds": "Seconds to compute the expected points behind Condition C, and to run nfl4th, "
        "on the same 300 plays on this study's computer, with the expected points checked "
        "against the committed ones.",
    },
    "invalid_as_worst_equal_weights.md": {
        "status": "Current",
        "plays": P300,
        "section": f"{METHOD}: invalid replies",
        "writer": "equal_weights/invalid_as_worst_check.py",
        "holds": "The reliability test, H1 and H2 recomputed with each invalid reply scored as "
        "its play's worst action, and again as a random action, beside the paper's figures from "
        "valid replies, with each model+condition's share of valid replies.",
    },
    "real_mix_scores.md": {
        "status": "Superseded by equal_weights_scores.md: Table 4 used the real 2026 mix, whole-game redraws "
        "and 10,000 redraws (study log entry 73)",
        "plays": P300,
        "section": f"{RESULTS}: Table 4; its other tables, {APPENDICES}",
        "writer": "real_mix/score_real_mix.py",
        "holds": "Each model+system's win probability given up, re-averaged to the real mix "
        "of 2026 plays, and Table 4, the reliability test that counts: 34 model+systems under "
        "one Holm count, with System H beside them for reference.",
    },
    "invalid_as_worst.md": {
        "status": "Superseded by invalid_as_worst_equal_weights.md: it rebuilds Table 4 of "
        "real_mix_scores.md under the real 2026 mix (study log entry 74)",
        "plays": P300,
        "section": f"{METHOD}: invalid replies; {RESULTS}: Table 4",
        "writer": "real_mix/invalid_as_worst.py",
        "holds": "Table 4's rows rebuilt with each invalid reply counted as its play's worst "
        "action, beside Table 4 as it stands, with the share of valid replies behind each row "
        "and whether its verdict changes.",
    },
    "table4_checks.md": {
        "status": "Superseded in part by equal_weights_scores.md: its checks concern Table 4 and the real 2026 "
        "mix",
        "plays": P300,
        "section": APPENDICES,
        "writer": "real_mix/table4_checks.py",
        "holds": "The games behind the two sets of plays, the redraws behind each row of "
        "Table 4, and how much balancing for the order of the actions changes each figure.",
    },
    "equivalence_c_against_f.md": {
        "status": "Superseded by equal_weights_scores.md: H1 now uses equal weights, every order for the small "
        "models and both large models (study log entry 73)",
        "plays": P300,
        "section": f"{RESULTS}: H1",
        "writer": "real_mix/score_equivalence.py",
        "holds": "H1's equivalence test: each small model in system C against Claude Opus 5.5 "
        "in system F, the same inputs, within 0.25 points per play.",
    },
    "equivalence_c_against_e.md": {
        "status": "Superseded by equal_weights_scores.md: H1 now uses equal weights, every order for the small "
        "models and both large models (study log entry 73)",
        "plays": P300,
        "section": f"{RESULTS}: H1",
        "writer": "real_mix/score_equivalence.py",
        "holds": "The check on H1's equivalence test: the same test against Claude Opus 5.5 "
        "in system E, the game situation alone, H1's test until 25 November 2026.",
    },
    "paired_comparisons.md": {
        "status": "Superseded: H2's comparisons are now Lu Zhu's, each condition against "
        "Condition A (checkpoint8/test-results-and-graphs/confidence_interval_analysis.md)",
        "plays": P300,
        "section": f"{RESULTS}: H2",
        "writer": "real_mix/score_paired.py",
        "holds": "H2's paired comparisons, system C against B and system D against B, in one "
        "Holm count of 20.",
    },
    "system_g_scores.md": {
        "status": "Out of the study's design: the risk labels left the study on 25 November "
        "2026 (study log entry 73)",
        "plays": P300,
        "section": f"{SYSTEM_G}; {RESULTS}",
        "writer": "real_mix/score_system_g.py",
        "holds": "System G's three questions, each with its own Holm count: is each model "
        "reliable in G, does G improve on C, and does G match expected points alone.",
    },
    "g_without_labels_scores.md": {
        "status": "Superseded by equal_weights_scores.md: its reliability rows; its comparisons with systems C "
        "and G left the design on 25 November 2026 (study log entry 73)",
        "plays": P300,
        "section": f"{SYSTEM_G}; {RESULTS}",
        "writer": "real_mix/score_g_no_labels.py",
        "holds": "System G without its two risk labels, three questions with their own Holm "
        "counts: is each model reliable in it, do the expected points help (it minus C), and "
        "do the two risk labels help (G minus it).",
    },
    "heuristics_scores.md": {
        "status": "Superseded by equal_weights_scores.md: its reliability rows; its comparisons give way to Lu "
        "Zhu's, each condition against Condition A (study log entry 73)",
        "plays": P300,
        "section": RESULTS,
        "writer": "real_mix/score_heuristics.py",
        "holds": "The heuristics trials, \"B plus the heuristics\" and \"C plus the "
        "heuristics\", for all ten models: reliability, and the heuristics against B, C "
        "and System H.",
    },
    "rules_2026_score.md": {
        "status": "Current",
        "plays": "The 2026 plays: the 200 test plays, the 100 between plays and all 300",
        "section": f"{RESULTS}: the baselines",
        "writer": "rules_page/score_rules_2026.py",
        "holds": "System H, the program that follows the six heuristic rules, and other ways of "
        "choosing that use no language model, scored once on the 2026 plays.",
    },
    "rules_evidence.md": {
        "status": "Current",
        "plays": "The 2014 to 2025 seasons; no 2026 play",
        "section": f"{APPENDICES}: System H's six heuristic rules",
        "writer": "rules_page/rules_evidence.py",
        "holds": "The six heuristic rules checked on seasons they were not written from.",
    },
    "risk_label_tables.md": {
        "status": "Current",
        "plays": "The 2025 season; no 2026 play",
        "section": SYSTEM_G,
        "writer": "risk_labels/risk_label_tables.py",
        "holds": "The 2025 tables behind system G's risk labels: success chances by field "
        "position and yards to go, and the risk levels drawn from them.",
    },
    "ml_baseline_scores.md": {
        "status": "Current",
        "plays": "Trained on 3,355 plays of 2025; scored on the 200 test plays",
        "section": f"{RESULTS}: the baselines",
        "writer": "ml_baseline/ml_baseline.py",
        "holds": "Logistic regression and gradient-boosted trees as a trained baseline: their "
        "training plays, settings and scores.",
    },
    "trees_table4.md": {
        "status": "Superseded by equal_weights_scores.md: its benchmark rows, with equal weights",
        "plays": "Trained on 3,355 plays of 2025; scored on the 200 test plays and the 100 "
        "between plays",
        "section": f"{RESULTS}: the baselines",
        "writer": "ml_baseline/score_trees_table4.py",
        "holds": "The gradient-boosted trees, a benchmark that joins no Holm count, re-averaged "
        "on Table 4's 300 plays with system B's and system C's inputs, beside System H.",
    },
    "ml_baseline_time.md": {
        "status": "Current",
        "plays": "Trained on 3,355 plays of 2025; timed on the 200 test plays",
        "section": f"{RESULTS}: H3, efficiency",
        "writer": "ml_baseline/ml_baseline.py",
        "holds": "Training and decision times of the two trained models.",
    },
    "latency_200.md": {
        "status": "Current",
        "plays": P200,
        "section": f"{RESULTS}: H3, efficiency",
        "writer": "scores_200/latency_200.py",
        "holds": "Seconds, tokens and cost per call for every model and system.",
    },
    "nfl4th_time.md": {
        "status": "Current",
        "plays": "nfl4th's own calls",
        "section": f"{RESULTS}: H3, efficiency",
        "writer": "costs/time_nfl4th.py",
        "holds": "The time and cost of nfl4th, the reference model, on this computer.",
    },
    "repeated_reasons_449.md": {
        "status": "Current",
        "plays": P449,
        "section": f"{RESULTS}: the checks of the reasons; full tables, {APPENDICES}",
        "writer": "reasons/repeated_449.py",
        "holds": "Reasons repeated word for word on different plays, exact and with numbers "
        "masked, for the 54 model/condition configurations of the paper: valid replies in the usual order of "
        "the actions, every condition the model answered.",
    },
    "repeated_reasons_between.md": {
        "status": "Current",
        "plays": "The 100 between plays, and all 300",
        "section": f"{RESULTS}: the checks of the reasons; full tables, {APPENDICES}",
        "writer": "reasons/repeated.py --plays between",
        "holds": "Reasons repeated word for word on different plays, exact and with numbers "
        "masked, in every system from B to F, G and the two heuristics trials, with the retired "
        "models left out; the last table counts each system on its own.",
    },
    "judge_200_scores.md": {
        "status": "Current",
        "plays": P200,
        "section": f"{RESULTS}: the checks of the reasons",
        "writer": "judge/judge_200.py",
        "holds": "Whether each reason argues for the model's own choice, as gpt-oss-120b "
        "judges it. One table still holds the three retired models.",
    },
    "weaker_judge_sheet_3_scores.md": {
        "status": "Current",
        "plays": "Hand-labeled sheet 3, and all three sheets",
        "section": f"{RESULTS}: human labels check the judge",
        "writer": "judge/weaker_judge_sheet.py --score",
        "holds": "Sheet 3, labeled by Joseph Catanzarite, and how the two judges agree with "
        "the hand labels, on the models still in the study.",
    },
    "weaker_judge_scores.md": {
        "status": "Current",
        "plays": "The 100 hand-labeled reasons of sheets 1 and 2",
        "section": f"{APPENDICES}: the judge check",
        "writer": "judge/weaker_judge.py",
        "holds": "A smaller judge, gpt-oss-20b, against the hand labels.",
    },
    "position_scores.md": {
        "status": "Current",
        "plays": P200,
        "section": f"{DISCUSSION}: the order effect",
        "writer": "position/score_position.py",
        "holds": "The position test: system D with the actions in reverse order.",
    },
    "position_scores_bc.md": {
        "status": "Current",
        "plays": P200,
        "section": f"{DISCUSSION}: the order effect",
        "writer": "position/score_position.py",
        "holds": "The position test: systems B and C with the actions in reverse order.",
    },
    "position_date_check.md": {
        "status": "Current",
        "plays": P200,
        "section": APPENDICES,
        "writer": "position/score_position.py",
        "holds": "Systems B and C run again in the usual order on the day of the reversed "
        "run, to separate the order from the date.",
    },
    "fixed_split_ranges.md": {
        "status": "Current",
        "plays": P200,
        "section": APPENDICES,
        "writer": "ranges/fixed_split_check.py",
        "holds": "The 95% ranges with the split of the 200 test plays into groups held fixed.",
    },
    "model_facts.md": {
        "status": "Current",
        "plays": "None: the models themselves",
        "section": METHOD,
        "writer": "models/model_facts.py",
        "holds": "Each model's size in parameters and the number format its host stores the "
        "weights in.",
    },
    "qwen_servers.md": {
        "status": "Current",
        "plays": P200,
        "section": METHOD,
        "writer": "colab/compare_servers.py",
        "holds": "Qwen 2.5 7B on OpenRouter and on Colab, compared on the same calls.",
    },
    "gemma4_colab_scores.md": {
        "status": "Current",
        "plays": P200,
        "section": f"{RESULTS}: H3, a model that fits a laptop",
        "writer": "colab/score_gemma4_colab.py",
        "holds": "Gemma 4 26B A4B with 4-bit weights on Colab against 16-bit weights on "
        "OpenRouter, with the run's hardware and cost.",
    },
    "nimble_scores.md": {
        "status": "Current",
        "plays": P200,
        "section": f"{APPENDICES}: the decision models",
        "writer": "colab/score_nimble.py",
        "holds": "Nimble, a published decision model, and its base model on the 2026 plays.",
    },
    "tev1_scores.md": {
        "status": "Current",
        "plays": P200,
        "section": f"{APPENDICES}: the decision models",
        "writer": "colab/score_tev1.py",
        "holds": "Tev1, a published decision model, and its base models on the 2026 plays.",
    },
    "date_test.md": {
        "status": "Current",
        "plays": "5 games of week 1 of 2026, and 4 control games",
        "section": f"{LIMITS}: what the models could know",
        "writer": "dates/date_test.py",
        "holds": "Whether a model knows a 2026 game's final score, which would mean the test "
        "plays were in its training.",
    },
    "all_replies_runs.md": {
        "status": "Current",
        "plays": "Every run of the study",
        "section": f"{APPENDICES}: the data",
        "writer": "all_replies/build_all_replies.py",
        "holds": "Every model reply of the study, by run, one row per call in three files: "
        "results/all_replies.csv for systems B to F, results/all_replies_g_heuristics.csv for "
        "system G and the two heuristics trials, and results/all_replies_g_no_labels.csv for "
        "G without its two risk labels.",
    },
    "reason_first_scores.md": {
        "status": "Current",
        "plays": P50,
        "section": APPENDICES,
        "writer": "reason_first/compare.py",
        "holds": "Whether asking for the reason before the action changes the decisions.",
    },
    "facts_scores.md": {
        "status": "Current",
        "plays": P50,
        "section": APPENDICES,
        "writer": "facts/score_facts.py",
        "holds": "The facts check: whether the facts a reason states about the play are true.",
    },
    "facts_scores_reason_first.md": {
        "status": "Current",
        "plays": f"{P50}, reason asked first",
        "section": APPENDICES,
        "writer": "facts/score_facts.py --tag reason_first",
        "holds": "The facts check on the reason-first trial.",
    },
    "judge_scores_reason_first.md": {
        "status": "Current",
        "plays": f"{P50}, reason asked first",
        "section": APPENDICES,
        "writer": "judge/score_judge.py --tag reason_first",
        "holds": "Whether each reason argues for the model's choice, on the reason-first trial.",
    },
    "nli_scores.md": {
        "status": "Current",
        "plays": P50,
        "section": APPENDICES,
        "writer": "nli/score_nli.py",
        "holds": "Whether each reason argues for the model's choice, by natural-language "
        "inference, against the hand labels and the judge.",
    },
    "system_d_misses.md": {
        "status": "Current",
        "plays": f"{P50}, with the three retired models",
        "section": f"{DISCUSSION}: system D",
        "writer": "reasons/system_d.py",
        "holds": "How often a model in system D, which prints each action's win probability, "
        "did not choose the action with the largest one.",
    },
    "judge_scores.md": {
        "status": "Superseded in part by judge_200_scores.md: its hand-label checks of "
        "sheets 1 and 2 are current, its 50-play rates are not",
        "plays": P50,
        "section": f"{APPENDICES}: the judge check",
        "writer": "judge/score_judge.py",
        "holds": "The judge's verdicts on the first trial, and its check against the hand "
        "labels of sheets 1 and 2.",
    },
    "at_a_glance.md": {
        "status": "Superseded in part by equal_weights_scores.md: it stands as of study log "
        "entry 44, 16 November, and later results are not in it",
        "plays": "The 200 test plays and the 100 between plays",
        "section": NOT_CITED,
        "writer": "exec_summary/build_at_a_glance.py",
        "holds": "The results at a glance, for the team.",
    },
    "scores_200.md": {
        "status": "Superseded by equal_weights_scores.md",
        "plays": P200,
        "section": NOT_CITED,
        "writer": "scores_200/score_200.py",
        "holds": "Every system on the 200 test plays, before the re-averaging to the real mix.",
    },
    "order_balanced_bc.md": {
        "status": "Superseded by equal_weights_scores.md",
        "plays": P200,
        "section": NOT_CITED,
        "writer": "position/score_balanced.py",
        "holds": "Systems B and C balanced for the order of the actions, on the 200 test plays.",
    },
    "repeated_reasons_200.md": {
        "status": "Superseded by repeated_reasons_between.md",
        "plays": P200,
        "section": NOT_CITED,
        "writer": "reasons/repeated.py --plays 200",
        "holds": "Reasons repeated on different plays, on the 200 test plays.",
    },
    "scores.md": {
        "status": "Superseded by equal_weights_scores.md",
        "plays": P50,
        "section": NOT_CITED,
        "writer": "score_trial.py",
        "holds": "The first trial's scores and tests.",
    },
    "large_scores.md": {
        "status": "Superseded by equal_weights_scores.md",
        "plays": P50,
        "section": NOT_CITED,
        "writer": "large/score_large.py",
        "holds": "Systems E and F, the two large models, on the first trial.",
    },
    "always_try_scores.md": {
        "status": "Superseded by rules_2026_score.md",
        "plays": P50,
        "section": NOT_CITED,
        "writer": "baseline/always_try.py",
        "holds": "Each model against the rule \"always try for a first down\".",
    },
    "cost_time.md": {
        "status": "Superseded by latency_200.md",
        "plays": P50,
        "section": NOT_CITED,
        "writer": "costs/cost_time.py",
        "holds": "Cost and time per decision on the first trial.",
    },
    "play_ranges.md": {
        "status": "Superseded by equal_weights_scores.md",
        "plays": P50,
        "section": NOT_CITED,
        "writer": "ranges/play_ranges.py",
        "holds": "95% ranges by redrawing whole plays.",
    },
    "repeated_reasons.md": {
        "status": "Superseded by repeated_reasons_between.md",
        "plays": P50,
        "section": NOT_CITED,
        "writer": "reasons/repeated.py",
        "holds": "Reasons repeated on different plays, on the first trial.",
    },
}

# The paper section each figure of the figure reference serves.
FIGURE_SECTIONS = {
    "checkpoint7/nfl-fourth-down/paper_emc2/figure2_449.png": f"{RESULTS}: H2 and H3",
    "checkpoint7/nfl-fourth-down/paper_emc2/figure2_as_drawn_449.png": NOT_CITED,
    "checkpoint7/nfl-fourth-down/paper_emc2/figure3_449.png": f"{RESULTS}: cost, energy and response time",
    "checkpoint7/nfl-fourth-down/figures/fig4_size_equal_weights.png": f"{RESULTS}: H2 and H3",
    "checkpoint7/nfl-fourth-down/figures/fig5_cost_equal_weights.png": f"{RESULTS}: H3",
    "checkpoint7/nfl-fourth-down/figures/fig4_size_table4.png": f"{RESULTS}: H3",
    "checkpoint7/nfl-fourth-down/figures/fig5_cost_table4.png": f"{RESULTS}: H3",
    # Lu Zhu's figures since 21 November 2026 (commit 6781b17).
    "checkpoint8/test-results-and-graphs/model_performance_tests_A_to_E.png": RESULTS,
    # Lu Zhu deleted her B+H and C+H charts on 22 November (commit ef73857) and added this one.
    "checkpoint8/test-results-and-graphs/invalid-results-rates.png": f"{METHOD}: invalid replies",
    "checkpoint8/test-results-and-graphs/model_performance_small_baseline.png": f"{RESULTS}: the baselines",
    "checkpoint8/test-results-and-graphs/model_improvement_A_reference.png": (
        f"{RESULTS}: H2, system G and the heuristic-rules trials"
    ),
    # Lu Zhu calls systems E and F baselines; the study treats them as H1's large models.
    "checkpoint8/test-results-and-graphs/model_performance_large_baselines.png": RESULTS,
    "checkpoint8/test-results-and-graphs/position_bias/position_bias_2_options.png": f"{DISCUSSION}: the order effect",
    "checkpoint8/test-results-and-graphs/position_bias/position_bias_3_options.png": f"{DISCUSSION}: the order effect",
    **{
        f"checkpoint8/test-results-and-graphs/position_bias/position_bias_orders_{t}_{n}.png": APPENDICES
        for t in "ABCF"  # the files' letters for systems B, C, G and D
        for n in (2, 3)
    },
    # Lu Zhu's figures redrawn on all 449 plays (study log entry 80).
    "checkpoint8/test-results-and-graphs/plays_449/model_improvement_A_reference.png": (
        f"{RESULTS}: H2, system G and the heuristic-rules trials"
    ),
    **{
        f"checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_{n}_options.png": f"{DISCUSSION}: the order effect"
        for n in (2, 3)
    },
    **{
        f"checkpoint8/test-results-and-graphs/plays_449/position_bias/position_bias_orders_{t}_{n}.png": APPENDICES
        for t in "ABCF"
        for n in (2, 3)
    },
    "checkpoint7/nfl-fourth-down/figures/fig4_size_200.png": NOT_CITED,
    "checkpoint7/nfl-fourth-down/figures/fig5_cost_200.png": NOT_CITED,
    "checkpoint7/nfl-fourth-down/figures/fig1_size.png": NOT_CITED,
    "checkpoint7/nfl-fourth-down/figures/fig2_cost.png": NOT_CITED,
    "checkpoint7/nfl-fourth-down/figures/fig3_kind.png": NOT_CITED,
}

# Documents that hold results, as paths from the repository root. Current ones come first.
S7 = "checkpoint7/nfl-fourth-down"
S8 = "checkpoint8/test-results-and-graphs"
TEAM_RESULTS = ROOT / S8
DOCUMENTS = [
    {
        "path": f"{S7}/study_log.md",
        "title": "The study log",
        "status": "Current",
        "section": "Every section",
        "holds": "Every decision and result of the study, entry by entry, with its figures "
        "and the pages behind them.",
    },
    {
        "path": f"{S7}/paper/methodology_section_11-25-2026-rev12.md",
        "title": "Methodology, draft 12",
        "status": "Out of date in part: its statistics part predates the decisions of study "
        "log entry 73 (equal weights, play-by-play redraws, bars of 0.05)",
        "section": METHOD,
        "holds": "The methodology draft: the score, the plays, the systems, the reliability "
        "test and the Holm counts, with the benchmarks outside the counts, and H1 against "
        "Claude Opus 5.5 in system F.",
    },
    {
        "path": f"{S7}/paper/methodology_section_11-22-2026-rev11.md",
        "title": "Methodology, draft 11",
        "status": "Superseded by methodology_section_11-25-2026-rev12.md",
        "section": METHOD,
        "holds": "The methodology draft: the score, the plays, the systems, the reliability "
        "test and the Holm counts, with the benchmarks outside the counts.",
    },
    {
        "path": f"{S7}/paper/methodology_section_11-17-2026-rev10.md",
        "title": "Methodology, draft 10",
        "status": "Superseded by methodology_section_11-22-2026-rev11.md",
        "section": METHOD,
        "holds": "The methodology draft: the score, the plays, the systems, the reliability "
        "test and the Holm counts.",
    },
    {
        "path": f"{S7}/paper/paper_outline_preliminary_11-22-2026-rev14.md",
        "title": "Preliminary paper outline, revision 14",
        "status": "Superseded by framework revision 7, the framework of record since 24 "
        "November 2026 (study log entry 68)",
        "section": "Every section",
        "holds": "The last outline of the paper, a record: its H1 still pairs system C with "
        "Claude Opus 5.5 in system E, as H1 did until 25 November 2026.",
    },
    {
        "path": f"{S7}/paper/figure_catalog.md",
        "title": "Figures for the paper: a reference",
        "status": "Current",
        "section": "Every section with a figure",
        "holds": "Every figure, with what it shows, its data and the script that draws it.",
    },
    {
        "path": f"{S7}/paper/note_to_lu_system_g_ten_models_11-17-2026-rev01.md",
        "title": "System G: results for all 10 models",
        "status": "Current",
        "section": f"{SYSTEM_G}; {RESULTS}",
        "holds": "System G's three questions for all ten models, written for Lu Zhu.",
    },
    {
        "path": f"{S7}/rules_page/system_h_2026-11-15.md",
        "title": "System H: A Heuristics-based Decision Method",
        "status": "Current",
        "section": f"{APPENDICES}: System H's six heuristic rules",
        "holds": "The six heuristic rules System H follows, and its result on the 2026 plays.",
    },
    {
        "path": f"{S8}/final_report_results.md",
        "title": "Consolidated decision results (Lu Zhu)",
        "status": "Current",
        "section": f"{APPENDICES}: the data",
        "holds": "final_report_results.csv, which final_report_results.py writes and the "
        "repo does not keep: 167,598 decision calls from 90 run files, one row each.",
    },
    {
        "path": f"{S8}/model_performance.md",
        "title": "Model performance CSV (Lu Zhu)",
        "status": "Current",
        "section": RESULTS,
        "holds": "model_performance.csv, which model_performance.py writes and the repo no "
        "longer keeps: the compact version of the consolidated results that the graphs are "
        "drawn from.",
    },
    {
        "path": f"{S8}/computational_effeciency_analysis/computational_effeciency_analysis.md",
        "title": "Computational efficiency analysis (Lu Zhu)",
        "status": "Current",
        "section": f"{RESULTS}: H3, efficiency",
        "holds": "Time per decision, tokens, reasoning tokens and cost per call for 144,126 "
        "calls in 493 groups, and six Colab session rows with energy and memory.",
    },
    {
        "path": f"{S8}/differences_analysis.md",
        "title": "Aggregated paired differences (Lu Zhu)",
        "status": "Current",
        "section": f"{RESULTS}: H2 and system G",
        "holds": "Each model's C minus B, G minus B and G minus C, play by play.",
    },
    {
        "path": f"{S8}/confidence_interval_analysis.md",
        "title": "Paired uncertainty analysis with fixed play-category weights (Lu Zhu)",
        "status": "Current",
        "section": f"{RESULTS}: H2 and system G",
        "holds": "95% ranges for C minus B, G minus B and G minus C, redrawing games and "
        "plays: 60 rows.",
    },
    {
        "path": f"{S8}/position_bias/position_bias.md",
        "title": "Position-bias analysis (Lu Zhu)",
        "status": "Current",
        "section": f"{DISCUSSION}: the order effect",
        "holds": "How often each model picks the action listed first, and its graphs.",
    },
    {
        "path": f"{S7}/records/team_summary_11-19-2026-rev02.md",
        "title": "What changed after the Phase 3 addendum",
        "status": "Superseded in part: it stands as of 13 November",
        "section": NOT_CITED,
        "holds": "A summary for Ian and the team of the changes after the Phase 3 addendum.",
    },
    {
        "path": f"{S7}/records/note_to_lu_system_g_results_11-17-2026-rev01.md",
        "title": "System G: results for 8 models",
        "status": "Superseded by note_to_lu_system_g_ten_models_11-17-2026-rev01.md",
        "section": NOT_CITED,
        "holds": "System G's results before the last two models were in.",
    },
    {
        "path": f"{S7}/records/codecarbon_note_to_team_11-15-2026-rev01.md",
        "title": "CodeCarbon: a note to the team",
        "status": "Superseded in part by study log entry 59, where CodeCarbon first ran",
        "section": NOT_CITED,
        "holds": "The proposal to measure energy with CodeCarbon on Colab.",
    },
    {
        "path": f"{S7}/nfl_phase3_addendum_2026-11-11.md",
        "title": "Addendum to the Phase 3 report: action order and the Holm adjustment",
        "status": "Superseded by equal_weights_scores.md",
        "section": NOT_CITED,
        "holds": "The order of the actions and the Holm adjustment on the 200 test plays.",
    },
    {
        "path": f"{S7}/nfl_phase3_report_2026-11-11.md",
        "title": "Fourth-down decisions on 200 plays: reasoning models and a trained baseline",
        "status": "Superseded by equal_weights_scores.md",
        "section": NOT_CITED,
        "holds": "The Phase 3 report on the 200 test plays; an HTML edition sits beside it.",
    },
    {
        "path": f"{S7}/nfl_phase2_report_2026-11-10.md",
        "title": "Model evaluation: fourth-down decisions, their cost, and the rationales",
        "status": "Superseded by the 200- and 300-play pages",
        "section": NOT_CITED,
        "holds": "The Phase 2 report on the 50 plays; an HTML edition sits beside it.",
    },
    {
        "path": f"{S7}/nfl_trial_report_for_ian_2026-11-10.md",
        "title": "Trial report for Ian, 10 November",
        "status": "Superseded by the Phase 2 report",
        "section": NOT_CITED,
        "holds": "The first trial's report, with two large models and always trying; an HTML "
        "edition sits beside it.",
    },
    {
        "path": f"{S7}/nfl_trial_report_for_ian_2026-11-08.md",
        "title": "Trial report for Ian, 8 November",
        "status": "Superseded by the report of 10 November",
        "section": NOT_CITED,
        "holds": "The first draft of the first trial's report; an HTML edition sits beside it.",
    },
]

CSV_FIELDS = [
    "Kind",
    "Name",
    "Page",
    "File",
    "CSV file",
    "Rows",
    "Plays",
    "Status",
    "Paper section",
    "Written by",
    "What it holds",
]


def is_current(status):
    return status == "Current"


def superseded_by(status):
    """The .md file a status names after "by", or None."""
    if is_current(status) or " by " not in status:
        return None
    named = status.split(" by ", 1)[1].split(":")[0].split(",")[0].split()[0]
    return named if named.endswith(".md") else None


def results_pages():
    """Every results page on disk."""
    return sorted(p.name for p in tc.RESULTS.glob("*.md"))


def check():
    """Stop when an entry is missing, or names something that does not exist."""
    fc.check()
    problems = []
    on_disk = set(results_pages())
    if set(PAGES) != on_disk:
        problems.append(
            f"pages with no entry: {sorted(on_disk - set(PAGES))}; "
            f"entries with no page: {sorted(set(PAGES) - on_disk)}"
        )
    for page, info in PAGES.items():
        script = STUDY / info["writer"].split()[0]
        if not script.exists():
            problems.append(f"{page}: no script {script.relative_to(STUDY)}")
        named = superseded_by(info["status"])
        if named and named not in PAGES:
            problems.append(f"{page}: names {named}, which has no entry")
        elif named and not is_current(PAGES[named]["status"]):
            problems.append(f"{page}: names {named}, which is not current itself")
    figures = {f["path"] for f in fc.FIGURES}
    if set(FIGURE_SECTIONS) != figures:
        problems.append(
            f"figures with no section: {sorted(figures - set(FIGURE_SECTIONS))}; "
            f"sections with no figure: {sorted(set(FIGURE_SECTIONS) - figures)}"
        )
    doc_names = {Path(d["path"]).name for d in DOCUMENTS}
    for doc in DOCUMENTS:
        if not (ROOT / doc["path"]).exists():
            problems.append(f"no document {doc['path']}")
        named = superseded_by(doc["status"])
        if named and named not in PAGES and named not in doc_names:
            problems.append(f"{doc['path']}: names {named}, which has no entry")
    # Every result page of the team's checkpoint8 folder is a document here; its README is not.
    team_pages = {
        p.relative_to(ROOT).as_posix()
        for p in TEAM_RESULTS.rglob("*.md")
        if p.name != "README.md"
    }
    missing = sorted(team_pages - {d["path"] for d in DOCUMENTS})
    if missing:
        problems.append(f"checkpoint8 result pages with no entry: {missing}")
    if problems:
        raise ValueError("; ".join(problems))


def page_order():
    """Current pages first, then the others, each in the order PAGES lists them."""
    return sorted(PAGES, key=lambda p: not is_current(PAGES[p]["status"]))


@functools.lru_cache(maxsize=None)
def page_title(page):
    text = (tc.RESULTS / page).read_text(encoding="utf-8")
    return next(line[2:].strip() for line in text.splitlines() if line.startswith("# "))


@functools.lru_cache(maxsize=None)
def tables_of(page):
    """[(heading, rows, CSV file or "")] for each table of a page."""
    text = (tc.RESULTS / page).read_text(encoding="utf-8")
    rows = {name: len(r) for name, _, r in tc.page_tables(text)}
    csvs = set(tc.page_csvs(page, text)) if page in tc.PAGES else set()
    stem = Path(tc.PAGES.get(page, "")).stem
    out = []
    for name, heading in tc.table_headings(text):
        number = name.rsplit("_", 1)[-1]
        if name != tc.slug(f"# {heading}") and number.isdigit():
            heading = f"{heading} ({number})"  # one of several tables under one heading
        csv_name = f"{stem}_{name}.csv"
        out.append((heading, rows[name], f"results/tables/{csv_name}" if csv_name in csvs else ""))
    return out


def study_path(page):
    return f"{S7}/results/{page}"


def csv_rows():
    out = []
    for page in page_order():
        info = PAGES[page]
        for heading, n_rows, csv_file in tables_of(page):
            out.append(
                {
                    "Kind": "Table",
                    "Name": heading,
                    "Page": page_title(page),
                    "File": study_path(page),
                    "CSV file": f"{S7}/{csv_file}" if csv_file else "",
                    "Rows": n_rows,
                    "Plays": info["plays"],
                    "Status": info["status"],
                    "Paper section": info["section"],
                    "Written by": f"{S7}/{info['writer']}",
                    "What it holds": info["holds"],
                }
            )
    for f in fc.FIGURES:
        out.append(
            {
                "Kind": "Figure",
                "Name": f["title"],
                "Page": "",
                "File": f["path"],
                "CSV file": "",
                "Rows": "",
                "Plays": "",
                "Status": f["status"],
                "Paper section": FIGURE_SECTIONS[f["path"]],
                "Written by": f["drawn_by"].replace("`", ""),
                "What it holds": f["shows"],
            }
        )
    for d in DOCUMENTS:
        out.append(
            {
                "Kind": "Document",
                "Name": d["title"],
                "Page": "",
                "File": d["path"],
                "CSV file": "",
                "Rows": "",
                "Plays": "",
                "Status": d["status"],
                "Paper section": d["section"],
                "Written by": "",
                "What it holds": d["holds"],
            }
        )
    return out


def counts():
    n_tables = sum(len(tables_of(p)) for p in PAGES)
    n_csv = sum(1 for p in PAGES for _, _, c in tables_of(p) if c)
    n_current = sum(is_current(PAGES[p]["status"]) for p in PAGES)
    return {
        "pages": len(PAGES),
        "current pages": n_current,
        "tables": n_tables,
        "csv": n_csv,
        "figures": len(fc.FIGURES),
        "documents": len(DOCUMENTS),
    }


def intro_lines():
    c = counts()
    return [
        "Every results page, every table on those pages, every figure and every document of "
        "the NFL fourth-down study that holds results the paper can use. Each entry names its "
        "file, the plays it rests on, whether it is current, the paper section it serves and "
        "the script that writes it. The sections are those of framework revision 7, which the "
        "team edits on Teams.",
        f"It lists {c['pages']} results pages ({c['current pages']} current) holding "
        f"{c['tables']} tables; {c['csv']} of the tables also have a CSV file in "
        f"`results/tables/`. It also lists {c['figures']} figures and {c['documents']} "
        "documents.",
    ]


STATUS_NOTES = [
    ("Current", "the latest result on its question."),
    (
        "Superseded by a named page",
        "a later page answers the same question, on more plays or with only the models "
        "still in the study. Cite that page instead.",
    ),
    ("Superseded in part", "some of its results are newer elsewhere; the entry says which."),
]
PLAYS_NOTE = (
    "The plays say what each result rests on. Table 4 rests on 300 plays: the 200 test plays "
    "and the 100 between plays. Other results rest on the 200 test plays alone, or on the 50 "
    "plays of the first trial."
)


def md_cell(text):
    return str(text).replace("|", "\\|")


def markdown():
    check()
    lines = [
        f"# {TITLE}",
        "",
        BYLINE,
        "",
        "Written by `paper/build_results_index.py`; edit the entries there, not here. The "
        "same script writes the HTML and CSV versions beside this file.",
        "",
        *[line for p in intro_lines() for line in (p, "")],
        "## How to read the status",
        "",
        *[f"- **{label}:** {note}" for label, note in STATUS_NOTES],
        "",
        PLAYS_NOTE,
        "",
        "## Results pages and their tables",
        "",
        "Current pages come first. Each table's CSV file, where one exists, splits every "
        "figure and its 95% range into separate columns.",
    ]
    for i, page in enumerate(page_order(), 1):
        info = PAGES[page]
        lines += [
            "",
            f"### {i}. [`{page}`](../results/{page}): {page_title(page)}",
            "",
            f"- **Status:** {info['status']}.",
            f"- **Plays:** {info['plays']}.",
            f"- **Paper section:** {info['section']}.",
            f"- **Written by:** `{info['writer']}`.",
            f"- **What it holds:** {info['holds']}",
            "",
            "| Table | Rows | CSV file |",
            "|---|---|---|",
        ]
        for heading, n_rows, csv_file in tables_of(page):
            cell = f"[`{Path(csv_file).name}`](../{csv_file})" if csv_file else "none"
            lines.append(f"| {md_cell(heading)} | {n_rows} | {cell} |")
    lines += [
        "",
        "## Figures",
        "",
        "The figure reference, [`figure_catalog.md`](figure_catalog.md), shows each figure "
        "with its full caption.",
        "",
        "| # | Figure | File | Status | Paper section |",
        "|---|---|---|---|---|",
    ]
    for i, f in enumerate(fc.FIGURES, 1):
        rel = (Path("../../..") / f["path"]).as_posix()
        lines.append(
            f"| {i} | {md_cell(f['title'])} | [`{Path(f['path']).name}`]({rel}) "
            f"| {md_cell(f['status'])} | {FIGURE_SECTIONS[f['path']]} |"
        )
    lines += [
        "",
        "## Documents",
        "",
        "| # | Document | File | Status | Paper section | What it holds |",
        "|---|---|---|---|---|---|",
    ]
    for i, d in enumerate(DOCUMENTS, 1):
        rel = (Path("../../..") / d["path"]).as_posix()
        lines.append(
            f"| {i} | {md_cell(d['title'])} | [`{Path(d['path']).name}`]({rel}) "
            f"| {md_cell(d['status'])} | {d['section']} | {md_cell(d['holds'])} |"
        )
    return "\n".join(lines) + "\n"


def html_table(header, rows):
    head = "".join(f"<th>{html.escape(h)}</th>" for h in header)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><tr>{head}</tr>{body}</table>"


def link(href, text):
    return f'<a href="{html.escape(href)}"><code>{html.escape(text)}</code></a>'


def html_page():
    check()
    style = (
        "body{font-family:Arial,Helvetica,sans-serif;max-width:1100px;margin:24px auto;"
        "padding:0 16px;color:#0b0b0b;background:#fcfcfb;line-height:1.45}"
        "code{font-size:90%}table{border-collapse:collapse;margin:8px 0}"
        "td,th{border:1px solid #888;padding:4px 8px;text-align:left;vertical-align:top}"
        "h2{margin-top:40px}h3{margin-top:28px}"
    )
    i = fc.inline
    body = [
        f"<h1>{html.escape(TITLE)}</h1>",
        f"<p>{html.escape(BYLINE)}</p>",
        "<p>Written by <code>paper/build_results_index.py</code>; edit the entries there, "
        "not here. The same script writes the Markdown and CSV versions beside this file.</p>",
        *[f"<p>{i(p)}</p>" for p in intro_lines()],
        "<h2>How to read the status</h2>",
        "<ul>"
        + "".join(f"<li><b>{html.escape(a)}:</b> {i(b)}</li>" for a, b in STATUS_NOTES)
        + "</ul>",
        f"<p>{i(PLAYS_NOTE)}</p>",
        "<h2>Results pages and their tables</h2>",
        "<p>Current pages come first. Each table's CSV file, where one exists, splits every "
        "figure and its 95% range into separate columns.</p>",
    ]
    for n, page in enumerate(page_order(), 1):
        info = PAGES[page]
        rows = [
            [
                html.escape(h),
                str(r),
                link(f"../{c}", Path(c).name) if c else "none",
            ]
            for h, r, c in tables_of(page)
        ]
        body += [
            f"<h3>{n}. {link(f'../results/{page}', page)}: {html.escape(page_title(page))}</h3>",
            "<ul>"
            f"<li><b>Status:</b> {i(info['status'])}.</li>"
            f"<li><b>Plays:</b> {i(info['plays'])}.</li>"
            f"<li><b>Paper section:</b> {i(info['section'])}.</li>"
            f"<li><b>Written by:</b> <code>{html.escape(info['writer'])}</code>.</li>"
            f"<li><b>What it holds:</b> {i(info['holds'])}</li>"
            "</ul>",
            html_table(["Table", "Rows", "CSV file"], rows),
        ]
    body += [
        "<h2>Figures</h2>",
        "<p>The figure reference, <a href=\"figure_catalog.md\"><code>figure_catalog.md</code>"
        "</a>, shows each figure with its full caption.</p>",
        html_table(
            ["#", "Figure", "File", "Status", "Paper section"],
            [
                [
                    str(n),
                    i(f["title"]),
                    link((Path("../../..") / f["path"]).as_posix(), Path(f["path"]).name),
                    i(f["status"]),
                    i(FIGURE_SECTIONS[f["path"]]),
                ]
                for n, f in enumerate(fc.FIGURES, 1)
            ],
        ),
        "<h2>Documents</h2>",
        html_table(
            ["#", "Document", "File", "Status", "Paper section", "What it holds"],
            [
                [
                    str(n),
                    i(d["title"]),
                    link((Path("../../..") / d["path"]).as_posix(), Path(d["path"]).name),
                    i(d["status"]),
                    i(d["section"]),
                    i(d["holds"]),
                ]
                for n, d in enumerate(DOCUMENTS, 1)
            ],
        ),
    ]
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>Results index</title><style>{style}</style></head><body>\n"
        + "\n".join(body)
        + "\n</body></html>\n"
    )


def csv_text():
    check()
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=CSV_FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(csv_rows())
    return buf.getvalue()


def build():
    return {"md": markdown(), "html": html_page(), "csv": csv_text()}


def main():
    for ext, text in build().items():
        OUT[ext].write_text(text, encoding="utf-8")
        print(f"wrote {OUT[ext].relative_to(ROOT)}")


if __name__ == "__main__":
    main()
