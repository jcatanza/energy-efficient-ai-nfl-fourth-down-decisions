# The EMC2 paper's programs

These programs rebuild the numbers of the EMC2 workshop paper and its Figures 2 and 3 from the saved replies, with no model
calls (study log entry 82). Every figure counts every play the same (entry 81). Run them from the repository's root, in
this order, with the packages of `tests/requirements.txt`; the notebook program also needs matplotlib, ipython and
scipy, and Figure 3 needs matplotlib.

| Step | Command | Writes | Backs in the paper |
|---|---|---|---|
| 1 | `python checkpoint7/nfl-fourth-down/equal_weights/score_equal_weights.py --plays 449` | `results/equal_weights_scores_449.csv` and `.md` | The reliability test, H1 and the benchmarks; the loss in Figure 3 |
| 2 | `python checkpoint8/test-results-and-graphs/model_performance.py --plays 449` | Lu Zhu's per-call table, `plays_449/model_performance.csv` (148 MB, not kept in the repository) | The input of step 3 |
| 3 | `python checkpoint7/nfl-fourth-down/paper_emc2/cost_tokens.py` | `results/emc2_cost_tokens_449.md`, the cost page | The cost sentences and the costs in Figure 3 |
| 4 | `PLAYS=449 python checkpoint7/nfl-fourth-down/paper_emc2/notebook_values.py` | `results/emc2_notebook_values_449.md` | Every bar, point and whisker of Figures 1 and 2; the response times in Figure 3 |
| 5 | `python checkpoint7/nfl-fourth-down/paper_emc2/figure3_condition_b_data.py` | `results/emc2_figure3_condition_b_449.csv` | A check on step 6 |
| 6 | `python checkpoint7/nfl-fourth-down/paper_emc2/figure3_data.py` | `results/emc2_figure3_data_449.csv` | Figure 3's numbers |
| 7 | `python checkpoint7/nfl-fourth-down/paper_emc2/figure3.py` | `paper_emc2/figure3_449.png` and `.pdf` | Figure 3 |
| 8 | `python checkpoint7/nfl-fourth-down/paper_emc2/c_and_e_against_b.py` | `results/emc2_c_and_e_against_b_449.md` | The Results paragraph on Conditions C and E against Condition B |
| 9 | `python checkpoint7/nfl-fourth-down/paper_emc2/e_against_d.py` | `results/emc2_e_against_d_449.md` | The Results sentence on Condition E against Condition D, a comparison added after the main analysis |
| 10 | `python checkpoint7/nfl-fourth-down/paper_emc2/h1_limit_check.py` | `results/emc2_h1_limit_check_449.md` | "The result is the same for any limit from 0.20 to 0.73 points" |
| 11 | `python checkpoint7/nfl-fourth-down/paper_emc2/order_shift_small_models.py` | `results/emc2_order_shift_small_models_449.md` | "The order of the listed actions can influence a small model" |
| 12 | `python checkpoint7/nfl-fourth-down/paper_emc2/supplement.py` | [`SUPPLEMENT.md`](SUPPLEMENT.md) | "The supplement in our public repository lists each model's identifier, host and settings" |
| 13 | `python checkpoint7/nfl-fourth-down/paper_emc2/sample_prompts.py` | [`SAMPLE_PROMPTS.md`](SAMPLE_PROMPTS.md) | Table 1, the five prompt Conditions: one play's prompts, and the check that every saved reply answered a saved prompt |
| 14 | `python checkpoint7/nfl-fourth-down/paper_emc2/paper_counts.py` | `results/emc2_paper_counts_449.md` | "improves small models in 30 of 40 comparisons and worsens them in two" (the Abstract; the Conclusion says it again) and "Only Claude Opus 5.5 gives up less, at 26 to 31 times the cost" (Results) |
| 15 | `python checkpoint7/nfl-fourth-down/paper_emc2/figure2_data.py` | `results/emc2_figure2_data_449.csv` | Figure 2's numbers, every play counting the same, and the Results sentences on the comparisons with Condition A |
| 16 | `python checkpoint7/nfl-fourth-down/paper_emc2/figure2.py` | `paper_emc2/figure2_449.png` and `.pdf` | Figure 2 |

Steps 3 and 6 price the Colab runs with `colab_cost.py`, at each session's own rate (study log entry 84). Steps 8 to 11 need only step 1's inputs, the committed replies, step 13 needs only the committed case files and replies, and step 14 needs only step 6's output and Lu Zhu's committed table of comparisons, `checkpoint8/test-results-and-graphs/plays_449/confidence_interval_analysis.csv`. Step 15 needs only Lu Zhu's committed `plays_449/differences_analysis.csv` and that table, and step 16 needs only step 15's output. The energy estimates come from
`energy/estimate_energy.py --plays 449`.

Figures 1 and 2 come from Lu Zhu's notebook `checkpoint8/test-results-and-graphs/graphs.ipynb`, run with `PLAYS=449`. Figure 1 joins the pictures of cells 6 (the large models) and 7 (the small models). Figure 2 is the picture of cell 12, which saves `plays_449/model_improvement_A_reference.png`. The paper's copy of Figure 1 was redrawn outside the notebook, with the paper's names and layout. Since 11 December 2026 the paper's Figure 2 is drawn by steps 15 and 16 (study log entry 92): cell 12's layout, with every play counting the same, the paper's names and a legend entry for filled markers. `python checkpoint7/nfl-fourth-down/paper_emc2/figure2.py --as-drawn` draws `paper_emc2/figure2_as_drawn_449.png` from Lu Zhu's table instead, which reproduces the picture the paper had before. Step 4 runs those cells unchanged and records what they plot. Its page numbers them as the team's longer working document did. There, Figures 1 and 2 make the paper's Figure 1, and Figure 3 is the paper's Figure 2 (study log entry 89).

The PDFs of Figures 2 and 3 record the time they were drawn, so their bytes change with each run; their pixels and the PNGs do not.

Two pages here have no program: [`RATIONALE_CHECKS.md`](RATIONALE_CHECKS.md) and [`OTHER_STUDIES.md`](OTHER_STUDIES.md). The first restates the checks of the models' rationales, and the second the study's nine other side studies; the paper reports none of them. Each copies its numbers by hand from the results pages it links. The test files `tests/test_rationale_checks.py` and `tests/test_other_studies.py` find each copied number in its source page, so a changed source makes a test fail.
