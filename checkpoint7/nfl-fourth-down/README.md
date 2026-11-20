# NFL fourth-down scope

This folder holds the scope for National Football League (NFL) fourth-down decisions as a second domain. Joseph Catanzarite posted it on Teams on 8 November 2026.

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
| `paper/` | The paper's drafts and a note to the team, as Joseph Catanzarite posted them on Teams, frozen copies of those versions: the methodology (draft 10), the paper outline (revision 7) and the note to Lu Zhu, "System G: results for all 10 models". The outline's revision 9 (20 November 2026) is a draft for the team's review, with a draft abstract and a checked bibliography; it is not yet posted. Each file name ends with its date, month first, and its revision. `paper/build_figure_catalog.py` writes `paper/figure_catalog.md`, a reference to every figure in the repository, with what each shows, its data, and whether it is current or superseded. `paper/build_results_index.py` writes the index of results in three versions, Markdown, HTML and CSV, each named `results-tables-documents-and-figures-index_<date>-<revision>`. It lists every results page with each of its tables, every figure and every document that holds results, with the plays each rests on, its status, the paper section it serves and the script that writes it. |
| `records/` | Copies of the study's directions, plans and notes to the team, as written or sent; `records/README.md` lists each one. |
| `cases_200/` | The 200 plays: the 50 cases unchanged, plus 150 more, built by `cases/build_cases.py`. |
| `scores_200/` | The scorer for every system on the 200 plays. It writes `results/scores_200.md`. |
| `cases_between/` | The 100 between plays (a gap of 2 points or more but under 5), IDs b01 to b100, built by `cases/build_cases.py --plays between`, with their actions in every order from `position/make_reordered.py`. |
| `real_mix/` | Re-averages each model's score so each group of plays counts as often as in real 2026 games, balances it for the order of the actions, and runs the reliability test that counts, with the Holm adjustment over the 34 model+systems still in the study and System H. It writes `results/real_mix_scores.md`. `real_mix/table4_checks.py` writes `results/table4_checks.md`: the games behind both sets of plays, the redraws behind each row of Table 4, and how much balancing for order changes each figure. `real_mix/score_paired.py` writes `results/paired_comparisons.md`: H2's paired comparisons, C minus B and D minus B for each model, in one Holm count of 20 (study log entry 52). `real_mix/score_equivalence.py` writes `results/equivalence_c_against_e.md`: H1's equivalence test, each model in C against Claude Opus 5.5 in E, in one Holm count of 10 (study log entry 55). `real_mix/score_heuristics.py` writes `results/heuristics_scores.md`: the heuristics trials' five questions, each in its own Holm count of 9 (study log entry 56). |
| `ranges/fixed_split_check.py` | Computes each 200-play range again with the split of close and clear plays held fixed. It writes `results/fixed_split_ranges.md`. |
| `system_g/` | Builds system G's inputs from Lu Zhu's risk-assessment code in `checkpoint8/risk_assessment` and writes its `risk` prompt into every case file (study log entry 45). `real_mix/score_system_g.py` scores G in three tables, each with its own Holm count, and writes `results/system_g_scores.md` (entries 46, 49, 50 and 53). |
| `rules_page/` | Holds the heuristics page Joseph approved on 13 November 2026 (`rules_page.txt`). It checks the six heuristics on the 2014 to 2025 seasons and writes `results/rules_evidence.md`. It scores the program that follows the heuristics once on the 2026 plays and writes `results/rules_2026_score.md`. `system_h_2026-11-15.md` is the team note that introduces System H, the program that follows the six heuristics. Its file and function names keep the word "rules". |
| `all_replies/` | Gathers every model reply of the study, one row per call, into two files: `results/all_replies.csv` for systems B to F and `results/all_replies_g_heuristics.csv` for system G and the two heuristics trials (study log entry 61). Its README says what each column holds. |
| `ml_baseline/` | The trained-model baseline, with its own README. |
| `colab/` | The Colab notebook for Qwen 2.5 7B, its generator, the comparison of the two servers, and `qwen_colab_run_figures.py`, which gives a run's energy, memory, tokens and times (study log entry 48). |
| `judge/` | The judge of whether a reason argues for its choice, with its own README. |
| `baseline/`, `costs/`, `facts/`, `figures/`, `large/`, `models/`, `nli/`, `ranges/`, `reason_first/`, `reasons/` | The analyses behind the Phase 2 report. Each script's opening comment says what it does. `figures/make_figures_table4.py` draws Figures 4 and 5 again from Table 4 (study log entry 57). |

To rebuild the HTML after an edit, run `./make_report_html.sh scope_nfl_fourth_down_2026-11-07-rev38.md scope_nfl_fourth_down_2026-11-07-rev38.html` from this folder. The script needs pandoc. On 8 November 2026, with pandoc 3.1.3, the build reproduced the posted rev35 HTML byte for byte.
