# The NFL fourth-down study

This folder holds the study of National Football League (NFL) fourth-down decisions behind the EMC2 workshop paper. It keeps the 449 plays, the prompts, the programs that sent the model calls, the saved replies, the scorers and the study's record, `study_log.md`. The repository's `README.md` maps the paper's Conditions A to E to the names in the code and in older files.

## From the paper to its folders

| Part of the paper | Where it is |
|---|---|
| The 449 plays | `cases_200/`, `cases_between/` and `cases_extra/`, each with `cases.json` and `chosen_cases.md`, built by `cases/build_cases.py` |
| nfl4th, the reference (version 1.0.7) | `nfl4th_sources/` |
| The prompts of Conditions A to E, word for word | The case files of the three play folders, with the other orders of the actions in `position/` for the first 200 plays; `paper_emc2/SAMPLE_PROMPTS.md` shows one play's five prompts |
| The expected points of Condition C | `system_g/`, from Lu Zhu's `checkpoint8/risk_assessment/` |
| The heuristic rules of Conditions D and E, and the rules benchmark | `rules_page/` |
| The model calls | `run_trial.py` (OpenRouter), `extra_runs/` (the 149 extra plays) and `colab/` (the Colab notebooks) |
| The saved replies | `results/`; `all_replies/` gathers them into two tables |
| The reliability test, H1 and the benchmarks | `equal_weights/score_equal_weights.py`, which writes `results/equal_weights_scores_449.md` |
| The invalid replies | `equal_weights/invalid_as_worst_check.py`, which writes `results/invalid_as_worst_equal_weights_449.md` |
| H2 against Condition A, and Figures 1 and 2 | Lu Zhu's programs in `checkpoint8/test-results-and-graphs/`; `paper_emc2/README.md` names the notebook cells that draw the two figures |
| Conditions C and E against Condition B, the H1 limit, cost, tokens, response times and Figure 3 | `paper_emc2/`, whose README gives the order of its programs |
| The order of the listed actions | `paper_emc2/order_shift_small_models.py`; the large models: `equal_weights/score_order_test.py` |
| Plays from the same game | `equal_weights/game_sampling_check.py`, which writes `results/game_sampling_check_449.md` |
| Estimated energy | `energy/estimate_energy.py`, which writes `results/energy_estimates_449.md` |
| Each model's identifier, host and settings | `paper_emc2/SUPPLEMENT.md` |

## Every file, from the start of the study

The folder began as the scope for fourth-down decisions as a second domain, which Joseph Catanzarite posted on Teams on 8 November 2026. Many of the older files below describe plans that the paper replaced: three conditions, 50 cases, systems B to H, Table 4 and the Phase 2 report.

| File | What it is |
|---|---|
| `scope_nfl_fourth_down_2026-11-07-rev38.md` | The current scope, as Markdown. Edit this file. Rev38 uses the agreed names: win probability given up, critical value, the three condition names, and the actions in full. |
| `scope_nfl_fourth_down_2026-11-07-rev38.html` | The current edition, built from the Markdown. Do not edit it by hand. |
| `scope_nfl_fourth_down_2026-11-07-rev37.md`, `.html` | Rev37 credits Lu Zhu with the idea. Posted on Teams on 8 November 2026. |
| `scope_nfl_fourth_down_2026-11-07-rev36.md`, `.html` | Rev36 states the run settings and the 921-play frame. Posted on Teams on 8 November 2026. |
| `scope_nfl_fourth_down_2026-11-07-rev35.md`, `.html` | The first edition posted on Teams, on 8 November 2026. Kept for the record. |
| `nfl_trial_report_for_ian_2026-11-08.md`, `.html` | The report on the trial. The Markdown is the source, and the HTML is built from it. |
| `make_report_html.sh`, `report_html.css`, `report_wide.css` | The build script and its stylesheets. The wide stylesheet is for pages with a wide table. |
| `cases/` | The 50 cases, their builder and the review table (`chosen_cases.md` and its HTML). |
| `run_trial.py`, `score_trial.py`, `results/` | The trial runner, the scorer, and the raw and scored results. |
| `football_prompt_draft_2026-11-07.txt` | The prompt the models will see in each of the three conditions. |
| `scripts/` | The scripts behind the scope's numbers, with their own README. |
| `study_log.md` | Findings, decisions and open items, newest first. Start here when writing a report. |
| `paper/` | [`paper/README.md`](paper/README.md) sorts this folder into current files and records. The paper's drafts and a note to the team, as Joseph Catanzarite posted them on Teams, frozen copies of those versions: the methodology (draft 10), the paper outline (revision 7) and the note to Lu Zhu, "System G: results for all 10 models". The outline's revision 9 (20 November 2026) is a draft for the team's review, with a draft abstract and a checked bibliography; it is not yet posted. Each file name ends with its date, month first, and its revision. `paper/build_figure_catalog.py` writes `paper/figure_catalog.md`, a reference to every figure in the repository, with what each shows, its data, and whether it is current or superseded. `paper/build_results_index.py` writes the index of results in three versions, Markdown, HTML and CSV, each named `results-tables-documents-and-figures-index_<date>-<revision>`. It lists every results page with each of its tables, every figure and every document that holds results, with the plays each rests on, its status, the paper section it serves and the script that writes it. `paper/build_paper_framework_docx.py` writes `paper/paper_framework_<date>-<revision>.docx` from the outline: the Word file the team writes the paper in, with each section's heading, writer, page budget, job, the outline's notes in grey and a placeholder for the draft. Since 23 November 2026 the team edits the framework on Teams: `paper/paper_framework_11-23-2026-rev07.docx` is the Teams copy and the current framework, and the builder no longer builds it (study log entry 68). |
| `records/` | Copies of the study's directions, plans and notes to the team, as written or sent; `records/README.md` lists each one. |
| `cases_200/` | The 200 plays: the 50 cases unchanged, plus 150 more, built by `cases/build_cases.py`. |
| `scores_200/` | The scorer for every system on the 200 plays. It writes `results/scores_200.md`. |
| `cases_between/` | The 100 between plays (a gap of 2 points or more but under 5), IDs b01 to b100, built by `cases/build_cases.py --plays between`, with their actions in every order from `position/make_reordered.py`. |
| `cases_extra/` | The 149 plays that bring the study to 449 (150 close, 150 between, all 149 eligible clear plays), IDs x01 to x149, built by `cases/build_cases.py --plays extra`, with their actions in every order (study log entry 78). |
| `extra_runs/` | Sends the OpenRouter calls on the 149 extra plays (`run_extra_plays.py`, with a dry run that sends nothing); replies go to `results/extra/` (study log entry 79). |
| `real_mix/` | Re-averages each model's score so each group of plays counts as often as in real 2026 games, balances it for the order of the actions, and runs the reliability test that counts, with the Holm adjustment over the 34 model+systems still in the study. System H, a benchmark, keeps its figure for reference, with no test (study log entry 64). It writes `results/real_mix_scores.md`. `real_mix/table4_checks.py` writes `results/table4_checks.md`: the games behind both sets of plays, the redraws behind each row of Table 4, and how much balancing for order changes each figure. `real_mix/score_paired.py` writes `results/paired_comparisons.md`: H2's paired comparisons, C minus B and D minus B for each model, in one Holm count of 20 (study log entry 52). `real_mix/score_equivalence.py` writes `results/equivalence_c_against_f.md`: H1's equivalence test, each model in C against Claude Opus 5.5 in F, the same inputs, in one Holm count of 10 (study log entries 55 and 71). It also writes `results/equivalence_c_against_e.md`, the same test against E as a check. `real_mix/score_heuristics.py` writes `results/heuristics_scores.md`: the heuristics trials' five questions, each in its own Holm count of 10 (study log entries 56 and 65). `real_mix/invalid_as_worst.py` writes `results/invalid_as_worst.md`: Table 4 rebuilt with each invalid reply counted as its play's worst action (study log entry 62). |
| `ranges/fixed_split_check.py` | Computes each 200-play range again with the split of close and clear plays held fixed. It writes `results/fixed_split_ranges.md`. |
| `system_g/` | Builds system G's inputs from Lu Zhu's risk-assessment code in `checkpoint8/risk_assessment` and writes its `risk` prompt into every case file (study log entry 45). `real_mix/score_system_g.py` scores G in three tables, each with its own Holm count, and writes `results/system_g_scores.md` (entries 46, 49, 50 and 53). Its condition `risk_no_labels`, G without its two risk labels, splits G's change from C into the part the expected points give and the part the labels give; `real_mix/score_g_no_labels.py` writes `results/g_without_labels_scores.md` (entry 72). |
| `rules_page/` | Holds the heuristics page Joseph approved on 13 November 2026 (`rules_page.txt`). It checks the six heuristics on the 2014 to 2025 seasons and writes `results/rules_evidence.md`. It scores the program that follows the heuristics once on the 2026 plays and writes `results/rules_2026_score.md`. `system_h_2026-11-15.md` is the team note that introduces System H, the program that follows the six heuristics. Its file and function names keep the word "rules". |
| `all_replies/` | Gathers every model reply of the study, one row per call, into two files: `results/all_replies.csv` for systems B to F and `results/all_replies_g_heuristics.csv` for system G and the two heuristics trials (study log entry 61). Its README says what each column holds. |
| `ml_baseline/` | The trained-model baseline, with its own README. |
| `colab/` | The Colab notebook for Qwen 2.5 7B, its generator, the comparison of the two servers, and `qwen_colab_run_figures.py`, which gives a run's energy, memory, tokens and times (study log entry 48). |
| `judge/` | The judge of whether a reason argues for its choice, with its own README. |
| `paper_emc2/` | The programs behind every number of the EMC2 paper and its Figure 3, and the supplement, with their own README (study log entries 82 and 84). |
| `equal_weights/` | The scorer behind the paper's tests, every play counting the same (study log entries 80 and 81), and its checks: invalid replies scored as the worst action, plays redrawn by whole games, and the large models' order test. |
| `energy/` | Estimated energy and carbon of the replies, from EcoLogits 0.12.0, beside the card energy measured on Colab. `save_host_list.py` saves where OpenRouter's public list places the hosts. |
| `nfl4th_sources/` | The nfl4th files that the study pinned, behind the answer key and the success chances, with their own README. |
| `openrouter_times/` | Three OpenRouter calls that show what OpenRouter's own call times measure (14 November 2026). |
| `dates/` | A test of training data: does a model know the final score of a 2026 game? |
| `exec_summary/` | Writes `results/at_a_glance.md`, the model results on one page (13 November 2026). |
| `risk_labels/` | Tables for the risk and reward labels proposed for system G, from the 2025 season. |
| `baseline/`, `costs/`, `facts/`, `figures/`, `large/`, `models/`, `nli/`, `ranges/`, `reason_first/`, `reasons/` | The analyses behind the Phase 2 report. Each script's opening comment says what it does. `figures/make_figures_table4.py` draws Figures 4 and 5 again from Table 4 (study log entry 57). |

To rebuild the HTML after an edit, run `./make_report_html.sh scope_nfl_fourth_down_2026-11-07-rev38.md scope_nfl_fourth_down_2026-11-07-rev38.html` from this folder. The script needs pandoc. On 8 November 2026, with pandoc 3.1.3, the build reproduced the posted rev35 HTML byte for byte.
