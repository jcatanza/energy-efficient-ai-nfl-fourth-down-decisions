# NFL fourth-down study: findings, decisions and open items

This log covers the study of fourth-down decisions in National Football League (NFL) games. It records what the study found, what was decided and why, and what is still open. Later reports draw on it.

Each entry names the files that hold its evidence. Paths are relative to `checkpoint7/nfl-fourth-down/`, and the newest entries come first. An entry's numbers are a snapshot of its date. Scripts write the files it names, so those files hold the current values.

## Terms

- **Win probability given up:** the best action's chance of winning minus the chosen action's, in percentage points. 0 means the model chose nfl4th's best action.
- **Critical value:** 1.0 percentage point. Before the Holm adjustment, a model+system passes the reliability test when its whole 95% range lies under it. That is necessary for reliability, not sufficient (see the Holm adjustment below). From 27 November 2026 a row of the paper's reliability test passes when its adjusted one-sided p-value, the share of redraws at or above 1.0, is under 0.05 (entry 73). From 28 November 2026 the adjusted p-value alone gives the verdict, and the 95% range is no longer a requirement (entry 74).

  The scope of 7 November 2026 set 1.0 as a provisional value. Joseph Catanzarite kept it on 10 November 2026, after the 50-play trial and before the study scored any of the 200 test plays. The reason comes from Brill, Yurko and Wyner, "Analytics, have some humility" (*The American Statistician*, 2025). When a play's two best actions differ by under 1 point, a fourth-down model usually cannot tell which is better. They find such a gap on 44% of fourth downs. Two limits go with the reason: they used their own model, not nfl4th, and their paper supports 1.0 without deriving it.
- **Model+system:** one model answering in one system, such as Ministral 8B in system C. Joseph Catanzarite named it on 15 November 2026. Entry 19 calls it a model-and-system cell.
- **Reliability test:** a statistical test. Its one-sided p-value is the share of game redraws at or above the critical value. Joseph named it on 15 November 2026; earlier entries call it the reliable check or the reliable test.
- **95% range:** the middle 95% of 10,000 averages, each computed on a random redraw of the plays. From 11 November the scripts redraw whole games instead of single plays (entry 5). From 27 November 2026 the paper's figures use 100,000 redraws of single plays within each kind (entry 73).
- **Hand labels (a standing rule):** every hand-labeled set names who labeled it in [`hand_labels.json`](hand_labels.json). A test fails when a file holds filled hand labels and is missing there.
- **Retired models (a standing rule):** a model that leaves the study's figures also leaves every new sample, hand-label sheet and judge check. Joseph Catanzarite set this rule on 12 November 2026, after 43 of his 150 hand labels turned out to be Llama 3.2 1B's reasons (entry 30). Sheets already drawn stay as drawn, and their scores leave the model out. [`run_trial.py`](run_trial.py) lists the retired models in `RETIRED`. Llama 3.2 1B was retired on 12 November, because its choices follow its random seed rather than the play (entry 11). Joseph took Llama 3.2 3B and Command R7B out of the study on 15 November 2026 (entry 43).

  On 13 November he asked which models cost the most time or perform much worse. The comparison gave three reasons against these two, from the 200 test plays:
  - Command R7B tries for a first down on 98% of its replies in system B and 99% in system D. It gives up 2.52 points in B, balanced for order, and 2.53 in D. The fixed rule "always try for a first down" gives up 2.57. In D the model sees each action's win probability and still ignores it.
  - Llama 3.2 3B tries for a first down on 84% of its replies in B and 92% in D. It gives up 2.35 in B, balanced for order, and 2.15 in D, and both 95% ranges include 2.57.
  - Llama 3.2 3B is also erratic. In system C its two runs of a play make the same choice only 59% of the time. The other five models of that comparison do so 86% to 98% of the time. They are Gemma 3 4B, Llama 3.1 8B, Ministral 8B, Command R7B and Gemma 4 26B A4B.

  Llama 3.2 3B also cost the most time, because its host refused many calls. A range that includes the rule's figure is a rough check, not a paired test.
- **Model size:** a model's total parameters, with the parameters it uses per token beside them. Joseph Catanzarite chose this measure on 16 November 2026. The two differ for a model that uses only part of itself per token: Gemma 4 26B A4B uses about 3.8 billion parameters per token.
- **Holm adjustment (a standing rule):** a result counts only after allowing for the number of tests made at once. Each test gets a p-value from the same game redraws as its range, and the Holm adjustment raises the p-values within its set. A difference is beyond luck when its adjusted two-sided p-value is under 0.05. A model+system is reliable if, and only if, its adjusted one-sided p-value, the share of redraws at or above the critical value, is under 0.025. Table 4's adjustment counts the 34 model+systems of models still in the study (Joseph, 15 November 2026; entry 43). System G has its own count of 10, its ten model+systems (entry 47). A benchmark, such as System H or expected points alone, tests no hypothesis, so the paper states no verdict for it: it gets no test and no place in a count, and its row gives its figure and range for reference (Joseph, 22 November 2026; entry 64). From 16 to 22 November, Table 4's count also held System H (35, entry 44) and G's held expected points alone (11). Each of its two comparisons, G minus C and G minus expected points alone, has a count of ten (entry 49). H2's paired comparisons, C minus B and D minus B, will share one count, and the paper states the broad idea that extra information helps only as a conclusion, with no p-value (entry 50). The five questions of the heuristic-rules trials each have a count of ten, one for each model of systems B to D (entries 56 and 65). The Phase 2 report set this rule for differences; entry 19 extends it to the reliability test. From 27 November 2026 every family's bar is 0.05, the reliability test's included, and the paper's families are those of entry 73.
- **Match (H1):** a small model matches a large one when an equivalence test puts its play-by-play difference inside -0.25 to +0.25 points, with an adjusted p-value under 0.025 (Joseph Catanzarite, 17 November 2026; entry 55). A difference test that finds nothing does not show a match. The large side is Claude Opus 5.5 in system F, with the same inputs as system C, from 25 November 2026 (entry 71). From 27 November 2026 the bar is 0.05, the small model's value on a play is its mean over every designed order, and a small model matches only when it matches both large models in system F (entry 73). From 28 November 2026 the test is one-sided, a non-inferiority test: the small model matches when it is worse by less than 0.25 points, and no p-value changes (entry 74).
- **Colab runs (a standing rule):** from 12 November 2026, every Colab run records each of these where the runtime allows, and its results file says which it could not record. Joseph set the list, and he added its last three items later the same day.
  - tokens in and out per call
  - latency: the time from sending a request to receiving the whole reply, per call
  - inference cost: compute units used, or the graphics card's hourly price times the time used
  - performance: win probability given up, as for every other run
  - energy use: the graphics card's power draw over the run, read with `nvidia-smi`; a CPU or TPU runtime has no such reading, so its results file says energy was not recorded
  - inference time: the total time the run spent answering
  - the runtime: graphics card, inference server and its version, model file and quantization
  - memory use: peak graphics-card memory and peak system memory
  - speed: the time to the first token of the reply, and the tokens written per second after it
  - reasoning tokens: a reasoning model's hidden working, counted apart from the visible reply
  - cost and energy per valid decision: the run's cost and energy divided by its valid replies, so a model that often fails to reply in the right form is not made to look cheap
- **Systems A to F:** the six systems of the scope directive that Ian, the project supervisor, sent on 9 November 2026.

| System | Who decides | What the prompt holds besides the game situation |
|---|---|---|
| A | nfl4th alone | No prompt; it takes its own best action |
| B | A small model | Nothing |
| C | A small model | The chance of making the first down and the chance the field goal is good |
| D | A small model | nfl4th's win probability after each action |
| E | A large model | Nothing |
| F | A large model | As in C |

- **System G:** a small model with system C's prompt plus three things from Lu Zhu's code: each action's expected points, the need to take risk and the capacity to absorb risk, each label low, neutral or high (entry 45). Its condition is named `risk`.
- **G without labels:** system G's prompt with its two risk-label lines left out, so system C's prompt plus each action's expected points (Joseph Catanzarite, 25 November 2026; entry 72). Its condition is named `risk_no_labels`. The paper's name for it is still to be settled.
- **System H:** the program that follows the six heuristic rules of [`rules_page/rules_page.txt`](rules_page/rules_page.txt), with no language model. Joseph Catanzarite named it on 15 November 2026. Since 17 November it is a benchmark, not a test of the hypotheses (entry 54), and since 22 November its row in Table 4 has no test (entry 64). Earlier entries, the file and function names and some results pages call its heuristic rules "rules" or "heuristics". [`rules_page/system_h_2026-11-15.md`](rules_page/system_h_2026-11-15.md) describes it.
- **Every play the same:** from 2 December 2026 a figure is the mean over its plays, each play counting the same (entry 81). Until then close, between and clear plays counted one third each (entry 73).
- **Heuristic rules:** System H's six rules of thumb. Joseph Catanzarite chose the term on 21 November 2026; it replaces "heuristics" and "six rules". The two trials are "B plus the heuristic rules" (B+H) and "C plus the heuristic rules" (C+H): system B's or system C's prompt with the six heuristic rules added. Entries before 22 November say "heuristics", and the code keeps its names, such as the conditions `heuristics_b` and `heuristics_c`.

## 11 December 2026

### 93. The paper's counts read Figure 2's table

On 11 December 2026 Joseph Catanzarite asked for the page of the paper's counts to read the same table as Figure 2.

- **The change.** [`paper_counts.py`](paper_emc2/paper_counts.py) (entry 91) now counts the 40 comparisons with Condition A from [`results/emc2_figure2_data_449.csv`](results/emc2_figure2_data_449.csv) (entry 92), where every play counts the same. Until then it read Lu Zhu's table, which counts each kind of play one third.
- **What moved.** The counts stay: 30 better and 2 worse, by Condition 6, 9, 7 and 8 better. Gemma 3 4B gives up 0.614 more points in Condition D (was 0.615) and 0.619 in Condition E (was 0.621), each with an adjusted p-value of 0.0008. The paper rounds both to 0.61 and 0.62, as before. [`results/emc2_paper_counts_449.md`](results/emc2_paper_counts_449.md) shows the new figures.
- **The order of the steps.** The paper folder's README now runs Figure 2's two programs as steps 14 and 15, and the counts page as step 16, because it needs step 14's output.
- **The index.** The results index, revision 29, describes the page's new source.

### 92. Figure 2 counts every play the same

Figure 2 was the last part of the paper that gave each kind of play one third of the weight. It was the picture of cell 12 of Lu Zhu's notebook, which reads her table of the 40 comparisons with Condition A, [`checkpoint8/test-results-and-graphs/plays_449/confidence_interval_analysis.csv`](../../checkpoint8/test-results-and-graphs/plays_449/confidence_interval_analysis.csv) (entry 89). Every other figure and test of the paper counts every play the same (entry 81). On 8 December the difference was left as it was, because no quoted number or test result depended on it. On 11 December 2026 Joseph Catanzarite asked for Figure 2 to count every play the same, to name the models as the paper does, and to add a legend entry for filled markers.

- **The numbers.** [`figure2_data.py`](paper_emc2/figure2_data.py) imports Lu Zhu's program and changes only the weight: each kind of play gets its share of the plays. Her matched plays, seeds, resampling within each kind of play, intervals, p-values and Holm adjustment over 40 tests stay. It writes [`results/emc2_figure2_data_449.csv`](results/emc2_figure2_data_449.csv), with her one-third figures beside the new ones.
- **What moved.** No difference moves by more than 0.0051 points (Qwen 2.5 7B in Condition E, 2.6515 to 2.6464), and no test result changes. 32 of the 40 comparisons pass: 30 lower the loss and 2 raise it, Gemma 3 4B in Conditions D and E. At two decimals, three ends of 95% ranges that the paper quotes move by 0.01. For Qwen 2.5 7B, Condition C's range becomes 2.16 to 2.66 (was 2.17 to 2.67), and Condition E's lower end becomes 2.39 (was 2.40). The paper's draft was changed to match.
- **The picture.** [`figure2.py`](paper_emc2/figure2.py) draws Figure 2 with cell 12's layout at the paper's size of 2,100 by 1,500 pixels. With `--as-drawn` it reads Lu Zhu's table and reproduces the picture the paper had before ([`figure2_as_drawn_449.png`](paper_emc2/figure2_as_drawn_449.png)). The paper's version ([`figure2_449.png`](paper_emc2/figure2_449.png)) differs in the data, the model names and the legend, which adds "Filled: Holm-adjusted p < 0.05".
- **Still on the one-third table.** [`paper_counts.py`](paper_emc2/paper_counts.py) (entry 91) counts from Lu Zhu's table. Its two counts, 30 and 2, are the same with either weighting.
- **The index.** The figure catalog lists both pictures, and the results index, revision 28, lists them too.

## 10 December 2026

### 91. Two counts in the paper

On 10 December 2026 the paper gained two counts that no page in the repository stated, though both follow from committed files. Joseph Catanzarite asked for a page that states them.

- **The program.** [`paper_counts.py`](paper_emc2/paper_counts.py) reads two committed files and makes no model calls. It writes [`results/emc2_paper_counts_449.md`](results/emc2_paper_counts_449.md).
- **The comparisons with Condition A.** Lu Zhu's 40 comparisons (ten small models, Conditions B to E, Holm over 40) are in [`checkpoint8/test-results-and-graphs/plays_449/confidence_interval_analysis.csv`](../../checkpoint8/test-results-and-graphs/plays_449/confidence_interval_analysis.csv). With a Holm-adjusted p-value under 0.05, 30 lower the loss and 2 raise it: Gemma 3 4B in Conditions D and E. The Abstract and the Conclusion state this count.
- **Gemma 4 in Condition C.** Of the other 53 configurations of Figure 3 ([`results/emc2_figure3_data_449.csv`](results/emc2_figure3_data_449.csv)), only Claude Opus 5.5 in Conditions A and B gives up less. They cost 26.45 and 30.62 times as much per call. No configuration gives up no more and also costs no more, or also uses no more estimated energy. The Results section states this.
- **The index.** The results index, revision 27, lists the new page.

### 90. Condition E against Condition D

On 10 December 2026 Joseph Catanzarite asked for the comparison of Condition E with Condition D. A review of the paper's draft had found that no test showed what the success probabilities add to the heuristic rules. Condition E is Condition D plus the success probabilities, so this comparison shows that addition alone. It came after the main analysis, and the paper says so.

- **The program.** [`e_against_d.py`](paper_emc2/e_against_d.py) uses the test of [`c_and_e_against_b.py`](paper_emc2/c_and_e_against_b.py) unchanged: paired by play, 100,000 bootstrap samples drawn within each kind of play, the same seed, two-sided p-values. Holm runs over its ten tests as their own family, so no adjusted p-value already in the paper changes. [`c_and_e_against_b.py`](paper_emc2/c_and_e_against_b.py) now writes its page only when it runs as a program; rerun, its page did not change by one byte.
- **The result.** [`results/emc2_e_against_d_449.md`](results/emc2_e_against_d_449.md): adding the success probabilities lowered the loss for four configurations, by 0.21 to 0.93 points, each with an adjusted p-value of 0.0002. They are Llama 3.1 8B, Ministral 8B, Qwen 2.5 7B and Qwen3.5-9B with its reasoning off, and all four answer without reasoning. None of the five reasoning models changed clearly, and neither did Gemma 3 4B. The test was first run outside the repository on 10 December, with the same numbers.
- **The index.** The results index, revision 26, lists the new page.

## 8 December 2026

### 89. The notebook cells behind Figures 1 and 2

The paper's Figures 1 and 2 are pictures of Lu Zhu's, redrawn outside the repository, and no file named the program behind them. On 8 December 2026 the pictures in the paper's draft of that day were compared with her notebook [`graphs.ipynb`](../../checkpoint8/test-results-and-graphs/graphs.ipynb), run with PLAYS=449 by [`notebook_values.py`](paper_emc2/notebook_values.py). The rerun reproduced [`emc2_notebook_values_449.md`](results/emc2_notebook_values_449.md) byte for byte.

- **Figure 1** joins cells 6 (the two large models) and 7 (the ten small models). All 54 of its value labels equal the notebook's bars at two decimals.
- **Figure 2** is cell 12, which saves `plays_449/model_improvement_A_reference.png`. Its 40 points equal the notebook's, 8 of them hollow. Three changes that the paper quotes agree with it: 2.42 and 2.65 points for Qwen 2.5 7B in Conditions C and E, and 1.58 for Ministral 8B in Condition C.
- **The saved pictures.** The notebook's own saved outputs come from its default run on 300 plays: Qwen 2.5 7B gives up 2.96 points in Condition A there, against 3.14 on the 449 plays.

The paper programs' README now names the cells.

### 88. Lu Zhu's folder README in the paper's terms

On 8 December 2026 Joseph Catanzarite approved rewriting [`checkpoint8/README.md`](../../checkpoint8/README.md) in the paper's terms. It called the Conditions "Test A" to "Test E", and it said that the inputs of Test C held two risk labels. Condition C holds the expected points without those labels; the old System G held both. It also described a branch named checkpoint8, which the public repository does not have. The README now names Conditions A to E, says which Condition the expected points serve, and says that her programs still label the Conditions "Test A" to "Test E". Her programs are unchanged.

### 87. A README for the paper folder

The `paper/` folder held 95 files with no guide: 25 revisions of the results index in three formats, outlines, framework files, Methodology drafts, a note to Lu Zhu, the figure catalog and three programs. [`paper/README.md`](paper/README.md) names the newest index and its programs, and marks every other file as a record of its date. The records stay unchanged.

- **Broken links.** The repository's Markdown files hold 37 links to files that are not there. Thirty-six sit in index revisions 1 to 8 and point to figures of Lu Zhu's that the repository no longer holds. One sits in Lu Zhu's efficiency page, which links to `final_report_results.csv` one folder up; that file is hers to fix.
- **The tests.** A new test stops on a broken link anywhere else, and another checks that the paper folder's README names the newest index and every file of the folder.

### 86. Every prompt is saved word for word

Entry 85 listed the full prompts of Conditions C to E as missing. They are not missing. Each play's `prompts` in the case files holds the prompt of every condition, Conditions C to E included, and the reordered case files hold the other orders of the actions.

- **The check.** [`sample_prompts.py`](paper_emc2/sample_prompts.py) looks up the prompt checksum of every saved reply in Conditions A to E. All 217,942 match a saved prompt of their play and condition. On 8 December 2026 a check against Lu Zhu's per-call table also confirmed this for the 145 run files behind the paper's 177,738 calls.
- **What it leaves out.** The judges' runs and the reason-first trial used other prompts by design. The NLI check and the Colab runs of Nimble and Tev1 record no checksum; none of them is in the paper.
- **For a reader.** [`SAMPLE_PROMPTS.md`](paper_emc2/SAMPLE_PROMPTS.md) shows the five prompts of play c02, the first of the 200 plays with three actions. The supplement and this folder's README now point to the case files for every prompt.

### 85. Seven gaps of the public repository mended

A review of the public repository on 8 December 2026 found twelve gaps that a reader would meet. Joseph Catanzarite approved fixing seven of them in one commit.

- **The names of the conditions.** The repository's [`README.md`](../../README.md) and [`SUPPLEMENT.md`](paper_emc2/SUPPLEMENT.md) map the paper's Conditions A to E to the code's `condition` values, the older system letters and Lu Zhu's Test names. [`supplement.py`](paper_emc2/supplement.py) writes the table, and a test checks that the README shows the same one.
- **The study folder's README.** It opens with a table from each part of the paper to its folder. It now names `paper_emc2/`, `equal_weights/`, `energy/`, `nfl4th_sources/`, `openrouter_times/`, `dates/`, `exec_summary/` and `risk_labels/`.
- **Table 2.** The paper has only Table 1 now. The programs, the page and the results index, revision 25, call [`results/emc2_cost_tokens_449.md`](results/emc2_cost_tokens_449.md) the cost page. Entries 82 and 84 keep the old name as records of their date.
- **The large models' Condition A.** The supplement now counts the large models' calls in Conditions A and B, 2,694 each. Its rows add up to 177,738, the replies that the page on invalid replies counts; before, they added up to 175,044.
- **Reproducing the study.** The repository's README says what needs no key: every number, rebuilt from the saved replies. It also says what needs a key, money or a Colab card: the model calls.
- **Three scripts left out.** The scripts README says that `cost_check.py`, `cost_football.py` and `model_dates.py` stay in the team's private repository.
- **Finite costs.** [`colab_cost.py`](paper_emc2/colab_cost.py) now stops on a rate or an inference time that is not a finite number, as an automated reviewer suggested. No saved session holds one, so no cost changed.

Still open: the programs behind Figures 1 and 2, the full prompts of Conditions C to E as text, a citation file, Lu Zhu's "Test" names in [`checkpoint8/README.md`](../../checkpoint8/README.md), and 37 broken links in old records.

## 7 December 2026

### 84. Each Colab session priced at its own rate

On 7 December 2026 Joseph Catanzarite approved one program for the Colab costs of Table 2's page and of Figure 3. The page priced every A100 hour at 6.73 compute units. Figure 3's costs were typed from a hand calculation at each session's own rate (entry 82). The two disagreed for the runs in Conditions D and E.

- **The rates.** Colab's rate per hour changed between sessions. The session files record the rate typed into each: 6.73 units an hour on an A100 with 80 GB on 22 November 2026, 10.99 on the same kind of card on 30 November, and 8.36 on an A100 with 40 GB on 30 November. Two earlier sessions have no such file. The L4 run of entry 43 takes the 2.33 typed into the later L4 sessions of entries 72 and 79, and the A100 run of entry 59 takes the 6.73 that entry gives.
- **The program.** [`colab_cost.py`](paper_emc2/colab_cost.py) prices each session's inference time at its own rate and 0.10 USD a unit. It never guesses a rate: a session with an inference time but no recorded rate stops it, with a message that names the session. [`cost_tokens.py`](paper_emc2/cost_tokens.py) prints its figures on Table 2's page, now with each session's rate, and [`figure3_data.py`](paper_emc2/figure3_data.py) takes Figure 3's Colab costs from it.
- **What changed.** On Table 2's page, Qwen3.5-9B with its reasoning on now costs 0.368 USD per 1,000 calls in Conditions D and E instead of 0.302, and Qwen 2.5 7B costs 0.0127 instead of 0.0106. Figure 3 and its data file did not change, because its costs, rounded to two significant figures, are the same. The paper's text quotes neither figure.

## 6 December 2026

### 83. A public copy without the oil-well work

On 5 and 6 December 2026 Joseph Catanzarite asked for a public repository that holds all the work on the NFL fourth-down study and none of the oil-well data. His plan of 22 November keeps this repository private and unchanged and copies the football files into a new repository with its own history, so no oil-well file appears even in its past commits. At its meeting of 2 December 2026, with Lu Zhu, Louis Pierre, Ian McCulloh and Joseph present, the team had decided to publish a version without the proprietary oil-well data. The new repository is `jcatanza/energy-efficient-ai-nfl-fourth-down-decisions`, under the MIT License, and an email tells the group when it is public.

- **The program.** The program make_public_copy.py, in the folder public_copy at the root of this repository, copies the committed files at a chosen commit into a new folder, byte for byte, and checks each file's git hash against its committed blob. It writes the public README, the license and a notices file from three templates beside it, as committed at the same commit. The notices file credits the nflverse files that the copy holds: the 2026 play-by-play data under CC BY 4.0, and files of nfl4th, nflfastR and fastrmodels under the MIT License, each with its copyright line. Each of those files still matches the SHA-256 checksum that Lu Zhu's download manifest records. The README in that folder shows how to run it. The public copy leaves the folder out, so this entry names its files without links.
- **The rules, agreed on 6 December.** The copy keeps this folder except three scripts in scripts/python (cost_check.py, cost_football.py and model_dates.py), which read oil-well results from `checkpoint5/`. It keeps Lu Zhu's `checkpoint8/`, Louis Pierre's `checkpoint7/evaluation/` with his framework document, every test except the 31 that test only the oil-well work, and the root tooling. It leaves out checkpoints 1 to 6, `jev/`, `documents/`, `glossary/`, summary.md, the root README and the copy program with its test. Every kept file goes in unchanged, except the notebook that a later item names; mentions of the oil-well work stay, because they hold no oil-well data.
- **The first copy.** At commit b5dfb05 the program copied 915 of the 1,454 files (1.3 GB) and left out 539. Committed as a new repository on this computer, the copy passed gitleaks over all 1.30 GB once one false finding was listed in `.gitleaksignore`: line 14 of [`checkpoint8/risk_assessment/nfl_fourth_down_cases.meta.json`](../../checkpoint8/risk_assessment/nfl_fourth_down_cases.meta.json) is the SHA-256 checksum of [`cases_200/key.json`](cases_200/key.json). Its full test suite gave 838 passes and 2 skips: the rebuild that needs `NFL_DATA`, and the runner test's comparison with the oil-well runner, which is not in the copy.
- **The scans of the copy.** A copy made from the commit that added the program found no API key, no OpenRouter account number (the 541 in the replies are already redacted), no university or cloud-drive link and no email address. Two lines of Lu Zhu's `graphs.ipynb` output printed her computer's folder path.
- **A folder path left out; the three email copies kept.** In the two messages that `graphs.ipynb` printed, the copy drops the part of each path that names folders on her computer. That notebook is the only file in the copy that differs from this repository; the public README names it, and the copy stops if the edit no longer finds its text. Early on 6 December Joseph asked to "remove the emails", and the first public copy left out the copies of three emails in `records/` (Ian McCulloh's of 9 and 16 November and Lu Zhu's of 11 November) with their rows in [`records/README.md`](records/README.md). Later that day he explained that he meant the private email addresses only and that the emails' contents stay. The three copies hold no email address in any version, so the copy now keeps them unchanged, with their rows. Both programs now stop if a copied text file, or any past version of one, holds an email address other than a GitHub or Anthropic no-reply address.
- **Each contributor credited.** On 6 December Joseph asked that Lu Zhu and Louis Pierre be listed as contributors, with their contributions tracked. The program make_public_history.py, in the same folder as make_public_copy.py, keeps every commit of this repository that changed a file of the copy, with its author and date, and gives each author a GitHub no-reply address, which links the commit to the author's account and keeps personal email addresses out of the public history. git-filter-repo takes the oil-well files out of every past commit and makes the notebook edit in every past version; a last commit adds the README, the license and the notices. The program stops unless the final files equal the copy byte for byte, no past commit holds another path, every author is mapped and no past version of a file holds a home-folder path.

## 5 December 2026

### 82. The EMC2 paper's programs join the repository

On 5 December 2026 Joseph Catanzarite asked that the repository rebuild every number of the EMC2 paper and its Figure 3. Until then eight of the paper's programs lived outside the repository. They now live in `paper_emc2/`, whose [`README.md`](paper_emc2/README.md) lists them in the order they run.

- **What each backs.** [`cost_tokens.py`](paper_emc2/cost_tokens.py) writes the paper's Table 2 and its cost sentences. [`notebook_values.py`](paper_emc2/notebook_values.py) records what Lu Zhu's notebooks draw, and Figure 3 takes its response times from it. [`figure3_data.py`](paper_emc2/figure3_data.py) and [`figure3.py`](paper_emc2/figure3.py) build Figure 3; [`figure3_condition_b_data.py`](paper_emc2/figure3_condition_b_data.py) checks its Condition B. [`c_and_e_against_b.py`](paper_emc2/c_and_e_against_b.py) backs the Results paragraph on Conditions C and E against Condition B. [`h1_limit_check.py`](paper_emc2/h1_limit_check.py) backs the sentence that H1's result holds for any limit from 0.20 to 0.73 points. [`order_shift_small_models.py`](paper_emc2/order_shift_small_models.py) backs the sentence that the order of the listed actions can influence a small model.
- **The check.** Each program first ran with only its file paths changed, and its output matched the earlier output exactly: every character of each page and CSV, and every pixel of Figure 3. After each later change it matched again, apart from the opening lines of two pages, which now name files inside the repository.
- **What changed.** Figure 3's loss values now come from [`results/equal_weights_scores_449.csv`](results/equal_weights_scores_449.csv) (entry 81) instead of a separate run. The H1 limit check uses the scorer's own bootstrap samples. The three checks that printed their results also write them as pages, and the order program is rewritten in the repository's style with the same logic. Two pages had table rows that fell apart: the Colab table of Table 2's page now writes its Conditions as "A, B, C" instead of "A | B | C", and a chart label with a line break now prints a space. No number changed.
- **Two limits.** Table 2's program reads Lu Zhu's per-call table, which the repository does not keep (148 MB); her `model_performance.py --plays 449` writes it from the committed replies. Figure 3's cost for the Colab runs is typed from a hand calculation, which [`figure3_data.py`](paper_emc2/figure3_data.py) sets out session by session.

### 81. Every play counts the same

On 2 December 2026 Joseph Catanzarite and Lu Zhu agreed that every play counts the same in the paper's figures. Joseph wrote: "I just want us to be consistent in applying it. So we will weight each play equally." Until then the figures of entry 73 counted close, between and clear plays one third each. On 5 December 2026 the programs below changed to match.

- **The method.** A figure is the mean over its plays. Each bootstrap sample still draws plays within each kind, as many as the kind holds, so each kind keeps its share of the plays: 150 close, 150 between and 149 clear of the 449. [`equal_weights/score_equal_weights.py`](equal_weights/score_equal_weights.py) holds the method. The order test, the copying check, the game-sampling check and the invalid-replies check use it, and Figures 4 and 5 are redrawn.
- **The effect on all 449 plays.** No verdict changes. 27 of the 54 model+conditions still pass the reliability test, and in H1 only Gemma 4 26B A4B still matches both large models. The largest change of a figure is 0.006 points. Four printed reliability figures move by 0.01: Gemma 3 4B's in Conditions A, B and E, and Granite 4.2 8B's in Condition B. Two printed H1 differences move by 0.01, both gpt-oss-20b's.
- **The 300 earlier plays.** They hold 100 plays of each kind, so a figure changes only where a model+condition lacks a valid reply on some plays. One row of the reliability test does: Qwen3.5-9B with reasoning on, in Condition A, has 297 plays. Its figure moves from 0.870 to 0.866 and its p-value from 0.080 to 0.074, and it still does not pass.
- **What keeps one third.** Lu Zhu's committed H2 files in checkpoint8 count each kind one third. The game-sampling check and the invalid-replies check rebuild her 40 comparisons with Condition A in the same way, so that they can still be checked against her files.
- **The check.** On 2 December 2026 a separate program computed the every-play figures from the saved replies, before any program here changed. On all 449 plays the changed scorer and order test reproduce every one of its numbers exactly.

## 30 November 2026

### 80. The programs that score all 449 plays

On 30 November 2026 (UTC) Joseph Catanzarite said "Yes, start scoring", and then "change Lu's files as needed to support the results from the new runs". The programs below were written and first tried on stand-in replies, which are not model replies. The OpenRouter runs of entry 79 ended on 30 November 2026 at 16:53 UTC. All 58,109 calls have a reply, after one resend of 2 calls whose connection was reset. The account balance fell by $22.34. No reply behind the 449 plays now comes from DekaLLM. The three Colab sessions ended with no call missing, the last on 1 December 2026 at 00:11 UTC. Their session files record 18.1 compute units, about $1.81 at $0.10 a unit. The 449 pages were then written.

- **The results on 449 plays.** 27 of the 54 model+conditions pass the reliability test ([`results/equal_weights_scores_449.md`](results/equal_weights_scores_449.md)). In H1, only Gemma 4 26B A4B matches both large models. In Lu Zhu's H2 analysis, 32 of the 40 comparisons pass: 30 give up less than Condition A and 2 give up more, both Gemma 3 4B's, in Conditions D and E. Scoring each invalid reply as the worst action takes the reliability passes from 27 to 26 and leaves H1 unchanged ([`results/invalid_as_worst_equal_weights_449.md`](results/invalid_as_worst_equal_weights_449.md)). Redrawing whole games changes one H2 verdict and no other ([`results/game_sampling_check_449.md`](results/game_sampling_check_449.md)).
- **Two card sizes.** The Colab runs of Conditions D and E did not use one size of A100. Qwen 2.5 7B answered the 300 earlier plays on a 40 GB card, judging by its memory use, and the 149 extra plays on an 80 GB card. Its median call took 0.89 seconds on the first and 0.77 on the second. Qwen3.5-9B answered the earlier plays on a 40 GB card and then, after the runtime stopped, on an 80 GB card, and the extra plays on a 40 GB card. The weights and settings were the same, and no test compared the two cards' replies.
- **The data.** [`equal_weights/plays449.py`](equal_weights/plays449.py) joins the 300 earlier plays, the 149 extra plays, gpt-oss-20b's rerun in Conditions D and E, and the Colab files in `results/extra/colab/`. The rerun's replies replace the DekaLLM replies in those two Conditions. A call without a reply stops the load.
- **This study's programs.** `--plays 449` runs [`equal_weights/score_equal_weights.py`](equal_weights/score_equal_weights.py), [`equal_weights/condition_c_copying.py`](equal_weights/condition_c_copying.py), [`equal_weights/score_order_test.py`](equal_weights/score_order_test.py), [`equal_weights/game_sampling_check.py`](equal_weights/game_sampling_check.py) and [`equal_weights/invalid_as_worst_check.py`](equal_weights/invalid_as_worst_check.py). Each writes a page whose name ends in `_449`. [`all_replies/build_all_replies.py`](all_replies/build_all_replies.py) `--extra` writes the new replies' table, and [`ml_baseline/score_trees_table4.py`](ml_baseline/score_trees_table4.py) `--extra` wrote the trees' choices on the new plays after repeating all 600 earlier choices.
- **Energy.** `--plays 449` runs [`energy/estimate_energy.py`](energy/estimate_energy.py), which adds the three Colab sessions on the new plays to the measured table. The sentence approved for the paper names part of gpt-oss-20b's replies as run outside the United States. The rerun replaces those DekaLLM replies, so the 449 page prints no approved wording until a new one is approved.
- **Lu Zhu's programs.** In her results folder of checkpoint8, where [`scenario_labels.py`](../../checkpoint8/test-results-and-graphs/scenario_labels.py) holds the shared option, the report, performance, difference, interval, position and efficiency programs take `--plays 449`, and `graphs.ipynb` and `computational_effeciency_graphs.ipynb` draw the 449 plays when the environment setting `PLAYS` is 449, and the 300 plays without it. The efficiency program takes the card and the units of each new Colab session from that session's file. They read and write in the folder `plays_449`. Two chart titles that said "both play sets" now say "all three play sets" on 449 plays, and one axis widens when a bar passes 3.0. Lu Zhu has not yet reviewed these changes.
- **The 300-play record.** The 300-play pages of this study rebuild unchanged. Lu Zhu's 300-play intervals reproduce exactly; her difference file rewrites two cells that differ only by rounding noise, so the committed file is kept.
- **Open: the Small Models Baseline.** It is not in the paper's design (entry 73), and no model answered it on the new plays (entry 79). Lu Zhu's charts still draw it, so on a 449-play run it covers 300 plays only.

### 79. The programs for the model runs on the 149 new plays

On 30 November 2026 (UTC) Joseph Catanzarite asked for the calling programs and the Colab notebooks for the new plays, with no model call. None was made.

- **OpenRouter.** [`extra_runs/run_extra_plays.py`](extra_runs/run_extra_plays.py) sends 58,109 calls. On the new plays, 51,213 come from nine small models in every order, 1,788 from the two large models in the usual order, and 596 from the order test, in which each large model answers each new play once in one other order. The other 4,512 are the rerun below. Its dry run counts the calls and sends nothing. Its pilot sends two earlier plays to every model and Condition. Replies go to `results/extra/`.
- **Hosts.** Each model keeps the host of its earlier replies. Granite 4.2 8B loses its DeepInfra fallback, because all its earlier replies came from CoreWeave. OpenRouter's public list no longer offered gpt-oss-20b on DekaLLM, which ran its earlier replies in Conditions D and E, so the script sends all its new calls to DeepInfra, the host of its earlier replies in A to C. The other earlier hosts were all offered when checked.
- **A rerun of gpt-oss-20b in Conditions D and E.** On 30 November 2026, before any new call, Joseph Catanzarite decided that gpt-oss-20b answers the 300 earlier plays again in D and E, on DeepInfra, in every order (4,512 calls, estimated at under $0.50). The reason is the host: without the rerun, D and E would mix DekaLLM replies with DeepInfra replies, while A to C are all DeepInfra. The decision came after the earlier replies had been scored. The new replies, in `results/extra/rerun/`, will replace the DekaLLM replies in the figures; the old files stay as the record. The scoring programs do not read the new files yet.
- **Qwen 2.5 7B** answers its 5,955 new calls on Colab: Conditions A to C on an L4 and D and E on an A100, the cards those Conditions ran on before. [`colab/make_qwen_notebook.py`](colab/make_qwen_notebook.py) has one run set for each, and the preflight stops on another card.
- **Qwen3.5-9B with reasoning on** answers D and E on an A100, 2,382 calls, with [`colab/nfl_qwen35_extra_colab.ipynb`](colab/nfl_qwen35_extra_colab.ipynb), which [`colab/make_qwen35_notebook.py`](colab/make_qwen35_notebook.py) writes with `--plays extra`.
- **Both notebooks check out commit 279ffce**, which holds the new cases.
- **Three notebook fixes, added before any Colab call.** An automatic review of the pull request found two faults on 30 November 2026. Qwen 2.5 7B's notebook counted a failed call as complete. Its step 6 now resends failed calls in a second pass, and its step 8 counts only replies. The notebook for Qwen3.5-9B on the new plays only warned about the graphics card. Its step 2 now stops on any card but an A100. A code review found the third fault the same day. A half-written results line stopped a resumed run. Step 6 now removes that line, keeps a copy of the file, and sends the call again.
- **The OpenRouter runs.** On 30 November 2026 (UTC) Joseph Catanzarite gave the go: a trial first, then the full run if all 94 trial replies are valid. The full run is three runs at once, so that a slow model has its own setting. Qwen3.5-9B with reasoning on runs at 48 calls at once, and gpt-oss-20b at 8. The other nine models keep the program's defaults. Each model is in one run only. The program is unchanged; the settings are its options.
- **Next:** the end of the runs, then the scoring of all 449 plays.

### 78. The study grows from 300 plays to 449; the 149 new cases are built

On 30 November 2026 (UTC), after the 300-play results, Joseph Catanzarite decided to use 150 close plays, 150 between plays and every eligible clear play, 149 of them. Before any call on the new plays, Joseph Catanzarite committed to the results of the 449 plays, whatever they are. The paper will not mention the change or show the 300-play results. This log is the record of both. The paper must not say that the sample size was fixed before any result.

- **The rule is unchanged.** In each group the builder takes the eligible plays with the smallest hash, from the same frozen files. The group totals are now 77 and 73 close plays with two and three actions, 75 and 75 between plays, and 46 and 103 clear plays. Each total holds the earlier plays of its group.
- **The new plays** are 25, 25, 25, 25, 0 and 49 in those groups. Every eligible clear play is now in the study, so all new clear plays offer three actions.
- **The files** are in the folder `cases_extra`, with IDs x01 to x149: the cases in [`cases_extra/cases.json`](cases_extra/cases.json) and the answer key in [`cases_extra/key.json`](cases_extra/key.json). The builder [`cases/build_cases.py`](cases/build_cases.py) writes both with `--plays extra`. The two-action plays also come reversed (50 plays), and the three-action plays in both rotations (99 plays), with the same prompts for each Condition as before.
- **Expected points** for the new plays come from Lu Zhu's calculation, unchanged, in [`system_g/extra_cases_with_ep.csv`](system_g/extra_cases_with_ep.csv). On the 102 new plays whose real play was not a field goal, its recomputed current expected points equal the published ones (largest difference 0).
- **Nothing earlier changed.** The 200 and the between set rebuild identically, and no earlier case file differs. Three scoring scripts now score only the plays of their answer key, because the expected-points inputs hold the new plays too: [`real_mix/score_system_g.py`](real_mix/score_system_g.py), [`equal_weights/score_equal_weights.py`](equal_weights/score_equal_weights.py) and [`equal_weights/condition_c_copying.py`](equal_weights/condition_c_copying.py). Their pages rebuild unchanged.
- **No model has seen a new play.** On them, each small model needs 1,191 calls per Condition (every order, three replies each), and each large model 447 (the usual order, three replies). The runs, the order test on the new plays and the scoring of all 449 plays come next.

### 77. On the 300 plays, the expected points and nfl4th each take about 0.013 seconds per play

On 30 November 2026 (UTC) Joseph Catanzarite asked for the time of the expected-points calculation behind Condition C, and then for nfl4th on the same plays, for the cost subsection. [`costs/time_expected_points.py`](costs/time_expected_points.py) runs Lu Zhu's program, unchanged, and nfl4th on all 300 plays on this study's computer, and writes [`results/expected_points_time.md`](results/expected_points_time.md). The times are averages of three runs after loading.

- The expected points took 0.0126 seconds per play on one thread. All 752 computed values agree with the committed values behind the prompts to within 0.0000001 points.
- The full nfl4th run, which includes the success probabilities, took 0.0127 seconds per play as it comes and 0.0149 on one thread.
- Times vary from run to run: an earlier run of the expected points the same evening gave 0.0117 seconds per play.
- nfl4th's time per play depends on the number of plays in a call (0.0351 over 50 plays and 0.0037 over 1,883, [`results/nfl4th_time.md`](results/nfl4th_time.md)), so the two are compared only on the same 300 plays.
- The computer has an Intel Core i7-12700H processor and 16 GB of memory; Linux under Windows had 11.7 GB. No graphics card was used.

### 76. Estimated energy and carbon for all twelve models

Ian's closeout plan of 25 November asks for energy, with measured and estimated figures kept apart. On 30 November 2026 (UTC) Joseph Catanzarite chose EcoLogits estimates for all twelve models, one range of data-centre overhead (power usage effectiveness, PUE, of 1.09 to 1.20) for every model, and carbon from the United States electricity factor (384 g of CO2 equivalent per kWh) for every reply. The paper states that the location is an assumption. [`energy/estimate_energy.py`](energy/estimate_energy.py) writes [`results/energy_estimates.md`](results/energy_estimates.md) and its CSV file.

- The 116,400 replies behind the 54 figures come to an estimated 9.44 to 13.1 kWh.
- In Condition B, Gemma 4 26B A4B takes an estimated 61.7 to 67.9 Wh per 1,000 replies. In Large Models Baseline 2, Claude Opus 5.5 takes 1,150 to 2,280 and GPT-5.6 Sol takes 480 to 1,100. The two large models' sizes are EcoLogits' guesses, because their makers publish none.
- Across Conditions A to E, Qwen3.5-9B with reasoning on takes 221 to 522 Wh per 1,000 replies, against 7.37 to 10.8 with reasoning off. In Condition B the figures are 387 to 426 and 7.57 to 8.34.
- 7,919 of the replies needed more than one attempt: 1,233 retried inside one run, and 6,686 more after a failed call that was sent again in a later round. The estimate counts only the kept attempt.
- Sources give different sizes for Ministral 8B. The estimate uses EcoLogits' 8.02 billion parameters. The study's record, [`models/model_facts.json`](models/model_facts.json), holds the 8.92 billion of the weights files, image encoder included.
- On three Colab runs behind the paper's figures, the measured card energy was 1.1 to 1.9 times EcoLogits' estimate for the cards alone.
- Not every host is in the United States: DekaLLM lists Indonesia (part of gpt-oss-20b), and the hosts of Ministral 8B and Nemotron 3 Nano 30B A3B have French and Dutch headquarters. This comes from OpenRouter's public list of hosts, read on 30 November and saved by [`energy/save_host_list.py`](energy/save_host_list.py) in [`results/openrouter_hosts_11-30-2026-rev01.csv`](results/openrouter_hosts_11-30-2026-rev01.csv).

tests/requirements.txt now pins ecologits 0.12.0, because the committed figures depend on its formula and model list.

## 29 November 2026

### 75. In Condition C, most small models copy the expected points

On 28 November 2026 Joseph Catanzarite decided that this finding goes in the paper, and on 29 November he asked for a repo script for it. [`equal_weights/condition_c_copying.py`](equal_weights/condition_c_copying.py) writes [`results/condition_c_copying.md`](results/condition_c_copying.md). For each small model it counts the share of valid replies that take the action with the most expected points, over every designed order of the actions, in Condition B and in Condition C.

- Four models take that action in 99.4% to 99.9% of their valid replies in Condition C: Qwen3.5-9B with reasoning on, Granite 4.2 8B, gpt-oss-20b and Nemotron 3 Nano 30B A3B. Each gives up 0.30 or 0.31 points per play; expected points alone gives up 0.30.
- Gemma 4 26B A4B takes it in 97.9% of its valid replies and gives up 0.15, half as much as expected points alone.
- In Condition B, whose prompt has no expected points, the ten models take that action in 65.8% to 86.5% of their valid replies.

For those four models, Condition C's figure is what copying the expected points would give. The Discussion must say so before it compares Condition C with the large models.

## 28 November 2026

### 74. H1 becomes one-sided, the adjusted p-value decides, invalid replies are scored, Figures 4 and 5 are redrawn

On 28 November 2026 Joseph Catanzarite decided the following.

- **H1 uses a one-sided non-inferiority test:** is the small model worse than the large model by less than 0.25 points per play? H1 asks whether a small model is good enough, so a small model better than a large one counts for it. The two one-sided tests of entry 55 also asked "better by less than 0.25?". No redraw of the 20 differences reached -0.25, so no p-value changes. The paper describes only the one-sided test.
- **H2 keeps Lu Zhu's two-sided analysis in one Holm family of 40.** One-sided tests in a family of 4 per model would pass 31 improvements instead of 28: Llama 3.1 8B and Ministral 8B in Condition D, and Qwen3.5-9B with reasoning off in Condition B. The model-level answer, 9 of 10 models with a condition that improves them, is the same either way.
- **The adjusted p-value alone gives each verdict, and the 95% range shows the uncertainty.** Under the bar of 0.05 a 95% range under 1.0 is no longer necessary for a pass. Qwen3.5-9B with reasoning off in Condition D gives up 0.83 (0.65 to 1.04) with p = 0.0499 before Holm.
- **The reliability test is one family with a Holm count of 54,** because one claim rests on all 54 tests: the list of model+conditions that give up less than 1.0 point per play. The list answers H2's second question, whether decomposition lowers the smallest model that is good enough. "Holm count" names the number of tests in a family.
- **"Decomposition" stays,** defined in his words: parts outside the language model compute numbers, or supply rules, that the prompt gives to the model.
- **The reliability table,** with each figure's 95% range, goes in the Methodology for now. Joseph will propose to Lu that it become a subsection of the Results.

[`equal_weights/score_equal_weights.py`](equal_weights/score_equal_weights.py) now computes H1's p-value as the share of redraws at or above +0.25, and [`results/equal_weights_scores.md`](results/equal_weights_scores.md) adds a check with the large models in Large Models Baseline 1. The verdicts are the same: Gemma 4 26B A4B matches both large models, at +0.10 against Claude Opus 5.5 and +0.01 against GPT-5.6 Sol, and the other nine match neither.

**Invalid replies** ([`equal_weights/invalid_as_worst_check.py`](equal_weights/invalid_as_worst_check.py), [`results/invalid_as_worst_equal_weights.md`](results/invalid_as_worst_equal_weights.md)). The 54 model+conditions rest on 116,400 replies, and 577 of them (0.50%) are invalid: 344 empty and 233 malformed. The check scores each invalid reply as its play's worst action, and again as a random action, the mean over the play's actions.

| Family | Pass, valid replies only | Pass, worst action | Pass, random action |
|---|---|---|---|
| Reliability test (54) | 26 | 25 | 25 |
| H1 (20) | 2 | 2 | 2 |
| H2 (40) | 30 | 31 | 30 |

Qwen3.5-9B with reasoning on, in Condition B, passes the reliability test only from valid replies: 0.76 (adjusted p 0.031), against 0.88 (1.0) and 0.80 (0.164) with its 52 invalid replies scored. It also fails with game sampling. Under the worst-action score, its Condition B minus Condition A becomes beyond luck (adjusted p 0.0048), because Condition A holds 175 of its invalid replies. The check replaces [`results/invalid_as_worst.md`](results/invalid_as_worst.md), which rebuilt Table 4.

**Figures 4 and 5** are redrawn from [`results/equal_weights_scores.csv`](results/equal_weights_scores.csv) by [`figures/make_figures_equal_weights.py`](figures/make_figures_equal_weights.py), with the paper's labels and the heuristic-rules program's line at 0.24. They still show Conditions A and B and both baselines. [`figures/make_figures_table4.py`](figures/make_figures_table4.py) now takes the printed words as a parameter, and its own two figures stay byte-identical. The results index is rebuilt as revision 16, and the figure catalog marks the Table 4 figures superseded.

### 73. The paper's design is settled: equal weights, play-by-play redraws, every order, bars of 0.05

On 25 November 2026 Joseph Catanzarite and Lu Zhu agreed on the analysis the paper reports. On 27 November Joseph settled the rest. The decisions are these.

- **Equal weights.** Close, between and clear plays count one third each, and the 300 plays hold 100 of each kind. The real 2026 mix of entry 31 and later goes, because Lu did not accept it.
- **Play-by-play redraws.** Each 95% range and p-value redraws plays one at a time within each kind, not whole games.
- **100,000 redraws** for every figure, as in Lu's analysis. The earlier 10,000 came from [`ml_baseline/ml_baseline.py`](ml_baseline/ml_baseline.py) on 10 November and were never put to Joseph as a decision; he called them "a mistake".
- **The risk labels leave the study.** Condition C is system C's prompt plus each action's expected points, the condition `risk_no_labels` of entry 72. System G with its labels is out of the design.
- **System D is removed.** It gave each action's win probability, which is "essentially the answer key, not a test".
- **Each condition is compared with Condition A only.** H2's 40 comparisons, ten models in Conditions B to E, are Lu's, in [`checkpoint8/test-results-and-graphs/confidence_interval_analysis.md`](../../checkpoint8/test-results-and-graphs/confidence_interval_analysis.md).
- **Every Holm family's bar is 0.05:** H1, the reliability test and H2. H1's bar had been 0.025 since entry 55. Joseph: 0.05 is the bar "which we should have used in the first place", Schuirmann's usual level for each one-sided test.
- **Every order for the small models.** A small model's value on a play is the mean of its per-order means: usual and reversed for two-action plays, usual and both rotations for three-action plays. Since entry 55, H1 alone had used the usual order on both sides, because the large models answered only that order. Joseph called that an omission. The order test below found that order does not matter for the large models, so their usual-order replies stand.
- **H1 against both large models.** Each small model in Condition B is compared with Claude Opus 5.5 and with GPT-5.6 Sol in system F, in one Holm family of 20. A small model matches the large models only when it matches each one.

The paper's labels map to the repo's as follows. Lu's pages say "Test A" to "Test E"; the label word is not yet settled with her.

| Paper | Repo | Condition in the replies |
|---|---|---|
| Condition A | system B | `none` |
| Condition B | system C | `components` |
| Condition C | G without labels | `risk_no_labels` |
| Condition D | B+H | `heuristics_b` |
| Condition E | C+H | `heuristics_c` |
| Large Models Baseline 1 | system E | `none`, large models |
| Large Models Baseline 2 | system F | `components`, large models |

[`equal_weights/score_equal_weights.py`](equal_weights/score_equal_weights.py) writes [`results/equal_weights_scores.md`](results/equal_weights_scores.md) and its CSV.

- **The reliability test:** 26 of the 54 model+conditions give up reliably less than 1.0 point per play: ten small models in Conditions A to E and two large models in both baselines, in one Holm family.
- **H1:** Gemma 4 26B A4B in Condition B matches both large models. It gives up +0.07 (-0.01 to +0.16) more than Claude Opus 5.5, adjusted p = 0.0023, and -0.01 (-0.11 to +0.09) against GPT-5.6 Sol, adjusted p = 0.0002. The other nine match neither: +0.58 to +1.11 against Claude Opus 5.5, +0.50 to +1.03 against GPT-5.6 Sol.
- **The benchmark rows,** with no statistical test: the heuristic-rules program gives up 0.24 (0.12 to 0.41), expected points alone 0.30 (0.15 to 0.48), and the gradient-boosted trees 0.08 with Condition A's inputs (0.04 to 0.13) and 0.08 with Condition B's (0.05 to 0.13).
- **Lu's figures reproduced.** All 14,997 per-play values of the ten models in Conditions A to E equal those of Lu's `differences_analysis.csv` to within 1e-10. Both sets leave out the same three plays: Qwen3.5-9B, with its reasoning on, has no valid reply in one order of three plays in Condition A. [`tests/test_equal_weights.py`](../../tests/test_equal_weights.py) checks this.

**The order test** ([`equal_weights/order_test_design.md`](equal_weights/order_test_design.md), fixed before any call): Claude Opus 5.5 and GPT-5.6 Sol, in both baselines, answered all 300 plays once in one other order. That is reversed for the 148 two-action plays and the second rotation for the 152 three-action plays. The 1,200 calls ran on 27 November on Joseph's go, all with a valid reply, for $6.36. [`equal_weights/run_order_test_large.sh`](equal_weights/run_order_test_large.sh) holds the run, and the replies are in `results/order_test_large/`. [`equal_weights/score_order_test.py`](equal_weights/score_order_test.py) writes [`results/order_test_large_scores.md`](results/order_test_large_scores.md).

| Large model and baseline | Shift, new order minus usual (95% range) | Plays with a new choice |
|---|---|---|
| Claude Opus 5.5, Baseline 1 | -0.001 (-0.029 to +0.023) | 3 |
| Claude Opus 5.5, Baseline 2 | +0.009 (-0.049 to +0.063) | 3 |
| GPT-5.6 Sol, Baseline 1 | -0.002 (-0.042 to +0.035) | 2 |
| GPT-5.6 Sol, Baseline 2 | -0.004 (-0.044 to +0.035) | 4 |

Each shift passes the equivalence test with H1's margin of 0.25, adjusted p = 0.00004 in a Holm family of 4. So order does not matter for either model in either baseline. The design set 0.025 for each side; the page gives 0.05, and the verdict holds at both. The test changes the order once per play, so it cannot show that no order matters.

**Game sampling** ([`equal_weights/game_sampling_check.py`](equal_weights/game_sampling_check.py), [`results/game_sampling_check.md`](results/game_sampling_check.md)). Each family is redone once more, redrawing the 106 games whole.

- **H2:** 30 of Lu's 40 comparisons pass either way. The script first repeats her play-by-play redraws, with her seeds; the largest gap from her published p-values is 3.2e-13.
- **H1:** no verdict changes.
- **The reliability test:** one verdict of 54 changes. Qwen3.5-9B, with its reasoning on, in Condition B passes play by play (adjusted p = 0.031) and fails with game sampling (0.071).
- **Range widths,** game sampling over play by play, have medians of 1.009 (H2), 1.005 (reliability) and 1.022 (H1).

**Pages replaced.** The results index is rebuilt as revision 15. It lists the three new pages and marks these pages superseded, kept as the record: Table 4 ([`results/real_mix_scores.md`](results/real_mix_scores.md)), both H1 equivalence pages, H2's paired comparisons, the pages of G without labels and of the heuristic-rules trials, and the trees' 300-play page. System G's page is out of the design. The invalid-as-worst check of Table 4 is out of date and not yet redone with equal weights. The figure catalog marks Figures 4 and 5, drawn from Table 4, as superseded and not yet redrawn, and the index marks Methodology draft 12 as out of date in its statistics part.

## 25 November 2026

### 72. G without its two risk labels: the expected points help every model, and the labels help none

On 25 November 2026 Joseph Catanzarite asked for one more condition, "G without labels" (condition `risk_no_labels`): system G's prompt with its two risk-label lines left out, so system C's prompt plus each action's expected points. G's change from C then splits in two. G without labels minus C is the part the expected points give, and G minus G without labels is the part the two labels give. The labels restate the score and the clock, which every prompt already shows; entry 45 gives their rules.

Each of the ten models answered every play in every order, 2,256 calls, on the platform of its G run. Of the 22,560 calls, 22,479 gave a valid reply, 44 an empty one and 37 one that is not JSON, and every call has a reply. [`real_mix/score_g_no_labels.py`](real_mix/score_g_no_labels.py) writes [`results/g_without_labels_scores.md`](results/g_without_labels_scores.md). Each of its three questions has its own Holm count of 10, as G's have (entry 50).

- **Every model is reliable in G without labels,** each with an adjusted p-value under 0.001. Its figures run from 0.14 points per play (Gemma 4 26B A4B) to 0.63 (Llama 3.1 8B).
- **The expected points help every model.** G without labels minus C is negative and beyond luck after Holm for all ten. It runs from -0.08 (-0.14 to -0.01) for Gemma 4 26B A4B, adjusted p = 0.020, to -0.70 (-0.85 to -0.56) for Nemotron 3 Nano 30B A3B.
- **The two risk labels help no model.** G minus G without labels is positive for all ten, from +0.01 to +0.21, so each model gives up more with the labels. The rise is beyond luck after Holm for four: Qwen 2.5 7B +0.21 (+0.10 to +0.33), Llama 3.1 8B +0.19 (+0.11 to +0.28), gpt-oss-20b +0.11 (+0.07 to +0.14) and Qwen3.5-9B with its reasoning on +0.04 (+0.02 to +0.06).
- **Qwen 2.5 7B shows the split.** It gives up 0.91 in C, 0.51 in G without labels and 0.72 in G. The expected points take off 0.40, and the labels give back 0.21.
- **The runs.** Qwen 2.5 7B ran on Colab on an NVIDIA L4, because no A100 was free: 0.4341 hours and 0.93 compute units by the balances before and after (the rate typed into the session, 2.33 units an hour, gives 1.01), and 0.0161 kWh by CodeCarbon. All 2,256 of its calls gave a valid reply. The OpenRouter calls cost $3.46, failed attempts included, and Qwen3.5-9B with its reasoning on took $1.86 of it.
- **gpt-oss-20b's host.** DeepInfra, the host of its G run, refused 578 of its first 600 calls with HTTP 429 ("engine_overloaded"), and each refusal held a call slot for about 125 seconds. The run of the eight OpenRouter models stopped, the other seven ran on, and gpt-oss-20b ran alone afterwards. Joseph first chose DekaLLM, its host in the heuristic-rules trials (entry 54). OpenRouter no longer lists DekaLLM for it, so all 2,116 calls failed at once with HTTP 404, and none was billed. On his second choice it ran on DeepInfra, so every one of its replies comes from DeepInfra, as in G. The failed records stay in the files, and scoring takes each call's latest record.
- **Failed calls resent.** 75 of Qwen3.5-9B's calls, with its reasoning on, got no reply, most with "Connection reset by peer". One resend round, 12:42 to 13:58 UTC, gave each of them a reply.
- **The repeated reasons.** [`results/repeated_reasons_between.md`](results/repeated_reasons_between.md) gains a "G without labels" column in its table of systems. Its two pooled tables leave the condition out, so they keep the figures the paper quotes, such as Qwen 2.5 7B's 15.6% on all 300 plays.
- **The run files** sit in a folder of their own, `results/g_no_labels/`, with the Colab run's monitor, CodeCarbon and session files. Lu Zhu's `final_report_results.py` reads every `results/trial_g_*.jsonl` as a system G file and stops on any other condition, so the new files stay out of that pattern.
- **The replies** go in a third file, [`results/all_replies_g_no_labels.csv`](results/all_replies_g_no_labels.csv), with 22,560 rows. The second file, which Lu Zhu's scripts read, keeps its rows.
- **The results index** is rebuilt as revision 14 and lists the new page. It also lists the preliminary outline's revision 14 as superseded by framework revision 7 (entry 68): the outline's H1 still names system E, a gap that the automated review of pull request 144 pointed out.

### 71. H1 compares system C with Claude Opus 5.5 in system F, the same inputs; system E becomes a check

On 25 November 2026 Joseph Catanzarite decided that H1's equivalence test pairs each small model in system C with Claude Opus 5.5 in system F, not system E. System F gives the large model the same inputs as system C: the game situation and the two success probabilities. Ian's directive of 9 November asks for the comparison "under equivalent conditions", and Lu Zhu's Results draft pairs the two systems the same way. From 17 to 25 November the test used system E, the game situation alone (entry 55).

The figures are in [`results/equivalence_c_against_f.md`](results/equivalence_c_against_f.md). The check against system E keeps entry 55's figures, in [`results/equivalence_c_against_e.md`](results/equivalence_c_against_e.md). [`real_mix/score_equivalence.py`](real_mix/score_equivalence.py) writes both pages.

| Each small model in C minus Claude Opus 5.5 in | Gemma 4 26B A4B (95% range) | Gemma 4 26B A4B before and after Holm over 10 | The other nine models |
|---|---|---|---|
| System F, H1's test | +0.06 (-0.00 to +0.14) | matches (p < 0.001) | none matches |
| System E, the check | +0.06 (+0.01 to +0.13) | matches (p < 0.001) | none matches |

- **No verdict changes.** Claude Opus 5.5 gives up 0.16 points per play in both systems, by Table 4's usual-order figures: 0.16 (0.10 to 0.23) in E and 0.16 (0.11 to 0.23) in F.
- **Against system F, Gemma 4 26B A4B's range includes zero.** A difference test would then find no significant difference, where against E the range excluded zero. In both, the whole range lies inside the margin of -0.25 to +0.25.
- **H3's cost comparison follows the same pairing** (Joseph Catanzarite, 25 November). Over the calls behind Table 4, Gemma 4 26B A4B in system C costs $0.33 per 1,000 decisions, and Claude Opus 5.5 costs $8.21 in system F ($7.11 in system E). [`figures/make_figures_table4.py`](figures/make_figures_table4.py) computes both.
- **Methodology draft 12 replaces draft 11.** Its H1 subsection names system F and gives the reason; nothing else changes. The results index is rebuilt as revision 13, and revision 12 stays as the record.

## 24 November 2026

### 70. The results index follows framework revision 7's sections, in revision 12

On 24 November 2026 Joseph Catanzarite decided that the results index names the sections of framework revision 7, the framework of record (entry 68), instead of the outline's. Each entry's paper section moves as follows.

| Section in index revision 11 (the outline) | Section in index revision 12 (framework revision 7) |
|---|---|
| 3. Methodology | 2. Methodology |
| 6. The JSON Case Format and System G | 2. Methodology: System G |
| 9. Results | 3. Results |
| 10. Discussion | 4. Discussion |
| 11. Limitations | 5. Conclusions |
| 13. Appendices | Appendices |

Revision 7 has no section of its own for System G, so those entries point to Lu Zhu's part of Methodology. Its Conclusions hold the notes on limitations. Its heading reads "5 Conclusions", and the index writes "5. Conclusions", like the other numbered headings. The index is rebuilt as revision 12, and revision 11 stays as the record.

- **The test of framework revision 7 now runs without python-docx.** Sourcery, an automatic reviewer on GitHub, noted on pull request #141 that the checksum test sat in a group skipped when python-docx is missing. The checksum test now has its own group, and only the check that imports the builder still needs python-docx.

### 69. Lu Zhu's efficiency analysis joins the results index, revision 11

On 24 November 2026 Lu Zhu's commit 8d508be added a computational efficiency analysis to her folder. It gives the time per decision, tokens, reasoning tokens and cost per call over 144,126 calls, and energy and memory for six Colab sessions. The same commit stopped keeping `model_performance.csv` in the repo, because her script writes it. The results index stops its build when a page in her folder has no entry, so five of its tests failed until this change.

- **The index lists her new page.** It is [`computational_effeciency_analysis.md`](../../checkpoint8/test-results-and-graphs/computational_effeciency_analysis/computational_effeciency_analysis.md), and it serves the efficiency part of Results (H3).
- **Two entries now say that the repo does not keep their CSV files.** [`final_report_results.py`](../../checkpoint8/test-results-and-graphs/final_report_results.py) writes `final_report_results.csv`, and [`model_performance.py`](../../checkpoint8/test-results-and-graphs/model_performance.py) writes `model_performance.csv`. The first entry's count was out of date, and it now gives her page's 167,598 calls from 90 run files. The figure catalog's three mentions of `model_performance.csv` say the same.
- **One catalog caption is corrected.** The same commit redrew [`model_performance_tests_A_to_E.png`](../../checkpoint8/test-results-and-graphs/model_performance_tests_A_to_E.png) with the B+H and C+H bars of Qwen3.5-9B with its reasoning on, 0.24 in each. The catalog still said the figure lacked them.
- **Methodology draft 11 replaces draft 10 as the current draft.** The index still listed draft 10.
- **The index says "six heuristic rules"** in its five places that said "six heuristics", the term replaced on 21 November.
- **The index is rebuilt as revision 11.** Its byline names the research partner "Claude", as Joseph Catanzarite ruled on 24 November 2026. Revision 10 stays as the record.

## 23 November 2026

### 68. The framework moves to AAAI-27's format, then to Teams as revision 7

On 22 November 2026 outline revision 14 and framework revision 6 moved the paper's page budgets to AAAI-27's format, which the EMC2-12 workshop uses. That format allows 7 pages of content, and up to 2 more pages for references only. Joseph Catanzarite accepted each changed passage first, and Ian confirms the venue on 25 November. Meanwhile the team had edited framework revision 5 on Teams.

On 23 November Joseph made the 21 edits from revision 5 to revision 6 by hand in the Teams copy. Then he downloaded it and asked for it to replace revision 6. It is now [`paper/paper_framework_11-23-2026-rev07.docx`](paper/paper_framework_11-23-2026-rev07.docx), byte for byte the downloaded file.

- **The team edits the framework on Teams from now on.** [`paper/build_paper_framework_docx.py`](paper/build_paper_framework_docx.py) cannot build revision 7, which holds images and the team's own text. Revision 6, the builder and outline revision 14 stay as the record, and a test still rebuilds revision 6 byte for byte. Nobody updates the outline to match revision 7.
- **Revision 7 has five numbered sections.** They are Introduction, Methodology, Results, Discussion and Conclusions, followed by Appendices and References. Introduction now holds Related Work, and Conclusions holds the notes on limitations. The sections on the pipeline, on the JSON case format and System G, and on next steps are gone. The writer lines give no page budgets, and Results holds five images.
- **Eleven of the 21 edits appear word for word.** The other ten belonged to paragraphs that the Teams copy reworded or removed. For example, its budget line says that the team settles the venue at the meeting of 25 November.

## 22 November 2026

### 67. Figures 4 and 5 lose their numbers, and their legends say what each prompt holds

On 22 November 2026 Joseph Catanzarite ruled that notes to the team should not number a table or figure. The paper's tables and figures are not yet chosen. The two images went to Lu Zhu with such a note, so they follow the same rule. The study's records keep the names Figure 4, Figure 5 and Table 4.

- **The titles lose their numbers.** They begin "Every model by size" and "Win probability given up", without "Figure 4." or "Figure 5.".
- **The footnotes no longer name Table 4.** Each point and range is now "the model+system's main result".
- **The legends say what each prompt holds.** "No numbers" becomes "Game situation only", and the second line says "Plus the success probabilities for a 1st down and a field goal". Figure 4's title uses the same words. The letters stay in brackets. Figure 5's axis label changes to match. The 200-play figures of the Phase 3 report keep their old labels, which [`figures/make_figures_200.py`](figures/make_figures_200.py) still draws.
- **A new test guards the rule.** It reads the two figures' titles, legends and footnotes from the script and fails on any table or figure number. It failed when "Figure 4." was put back into a title.

### 66. Figures 4 and 5 show all twelve models

On 22 November 2026 Joseph Catanzarite asked why Figure 4 showed ten models and Figure 5 eleven, when the study has twelve. Both figures now show all twelve. Neither invents the value it lacks, and every point is still its row of Table 4. The script that draws them is [`figures/make_figures_table4.py`](figures/make_figures_table4.py).

- **Figure 4 adds the two large models in a third group.** Anthropic and OpenAI do not publish the sizes of Claude Opus 5.5 and GPT-5.6 Sol. So the two follow the small models, in systems E and F, under the heading "Large models, size not published". The old figure left them out and did not say why.
- **Figure 5 adds Qwen 2.5 7B in a last slot, after a divider.** Its runs were on Colab, which bills the card's time, not each call, so it has no cost per 1,000 decisions. Its tick says "Colab, no bill". The billed models keep their order and their costs.
- **Qwen 2.5 7B gets no cost from its Colab time.** Its every-order run of 4,968 calls used 1.12 compute units, about $0.11 (entry 43). That run does not hold every call behind its Table 4 figures, and an hour of a rented card is not a bill per call.
- **Both legends now say "heuristic rules".** They said "the six heuristics", the term replaced on 21 November.
- **Checks.** Before the change, the script redrew both committed figures byte for byte. The tests now check that Figure 4 holds all twelve models, with the large ones last and no size. They also check that Figure 5's last slot holds Qwen 2.5 7B. The figure catalog's captions say the same.
- **The results index is rebuilt as revision 10,** because it repeats the catalog's captions. Revision 9 stays as the record.

### 65. Qwen3.5-9B with its reasoning on answers B+H and C+H on Colab, so all ten models are in

The figures are in [`results/heuristics_scores.md`](results/heuristics_scores.md), written by [`real_mix/score_heuristics.py`](real_mix/score_heuristics.py). Each of the five questions of entry 54 now has a Holm count of 10, one test for each model of systems B to D. Entry 63 set that count before this run.

- **The run.** On 22 November 2026 Joseph Catanzarite ran the notebook of entry 63 on Colab, at commit 7667d75. All 4,512 calls got a reply: 4,457 valid and 55 empty. Each empty reply used all 16,000 tokens without giving an answer: 32 in B+H and 23 in C+H. No call failed, and no call has more than one record. Every record's prompt matches its case file at commit 7667d75. The replies are in the eight `results/trial_heuristics_*_qwen35_reasoning_colab.jsonl` files. Joseph downloaded the files from Google Drive as one zip, and each file in the repo is byte for byte its copy in the zip.
- **The runtime stopped once.** The first session, on an A100 card with 40 GB, sent 4,274 calls from 01:50:14 to 03:45:53 UTC. Then the runtime disconnected. The notebook's output, as Joseph saw it, had stopped at 600 of rotation 3's 612 calls, but the runner had saved more. A second runtime, on an A100 card with 80 GB, started at 05:57:12 UTC. Step 6 skipped every call that had a reply and sent the last 238, all between plays in rotation 3. Step 8 then found every part complete and ended the runtime at 06:26:01 UTC.
- **Question 1: Qwen3.5-9B is reliable in B+H.** It gives up 0.21 (0.13 to 0.31), against 0.73 (0.61 to 0.85) in B, with an adjusted p-value under 0.001. Seven of the ten models are now reliable in this trial.
- **Question 2: the heuristic rules help it in B,** by -0.52 (-0.65 to -0.38), beyond luck. They now help eight of the ten models in B.
- **Question 3: its difference from System H is not beyond luck.** It gives up 0.01 less than System H (-0.03 to +0.00), with an adjusted p-value of 0.675. It takes System H's action in 2,211 of its 2,224 valid replies (99.4%). Four of the ten models now show no difference from System H beyond luck.
- **Question 4: it is reliable in C+H,** at 0.22 (0.13 to 0.32), against 0.58 (0.49 to 0.68) in C. Nine of the ten are reliable in this trial; Gemma 3 4B is not.
- **Question 5: the heuristic rules help it in C too,** by -0.37 (-0.49 to -0.24), beyond luck. They now help five of the ten in C and hurt two.
- **No other model's verdict changes.** Adding a test never lowers an adjusted p-value, so the tenth test could only turn a "yes" into a "no". None turned. One adjusted value rises: gpt-oss-20b's in question 3, from 0.034 to 0.042, still under 0.05. Every other adjusted value stays as it was.
- **The change of host limits questions 2 and 5** (entry 63). This model's B and C replies came through OpenRouter, almost all from DeepInfra, and its B+H and C+H replies from vLLM on Colab. Part of each difference in these two questions may come from the change of host, so the paper must say so beside these two rows. Questions 1 and 4 score each trial alone, and question 3 compares B+H with System H, which uses no host.
- **The cost.** The run used 20.70 compute units, or $2.07, by Joseph's balances: 627.09 before the first session, 609.64 between the sessions and 606.39 after. The first session used 17.45 units and the second 3.25. Entry 63 estimated 17 to 27 units. The replies hold 15.0 million output tokens, 3,334 a call on average, of which 3,245 are thinking. Entry 63 estimated 20 to 24 million.
- **The Colab figures** come from [`colab/qwen_colab_run_figures.py`](colab/qwen_colab_run_figures.py). Over all 4,512 calls, a call took 442 tokens in, and the median call took 77 seconds. The run lost the first session's monitor and CodeCarbon files. The monitor's file reaches Drive only when the monitor closes it, and CodeCarbon writes to the runtime's own disk until step 6 ends. So energy and memory cover only the second session's 238 calls, on the 80 GB card. The script now reports them as "not recorded" when the monitor's samples do not span every call it counts. Its new `--since` option counts only the calls after a restart.
- **The second session's energy.** Over its 238 calls, 234 of them valid, the card drew 62 W at idle and 363 W on average over 389 seconds. It used 39.08 Wh over the calls, 32.42 Wh above idle, so 499 joules above idle per valid reply. Qwen 2.5 7B used 15.4 joules per valid reply in the same trials (entry 59), but it wrote 63 tokens a reply, against 3,237 here.
- **The second session's time and memory.** The median call took 60.6 seconds. Peak memory on the card was 73,758 MiB, because vLLM reserves most of the card's memory before the first call. These figures may not hold for the whole run, because the first session used a smaller card.
- **CodeCarbon** measured the card's energy as 40.30 Wh over its 461 seconds, in [`results/codecarbon_qwen35_reasoning_heuristics_every_order.csv`](results/codecarbon_qwen35_reasoning_heuristics_every_order.csv). The monitor gives 40.43 Wh over the same seconds, so the two agree within 0.5%. As in entry 59, CodeCarbon did not know the processor. So it estimated the processor's energy, 0.62 Wh, and the memory's, 6.38 Wh. Its log beside the file holds only its start-up warnings. A second log, ending `_before_1795328262.log`, is the first session's, which the restart renamed; it holds the same warnings and no energy figure.
- **The other files.** The card's samples are in [`results/monitor_qwen35_reasoning_heuristics_every_order.csv`](results/monitor_qwen35_reasoning_heuristics_every_order.csv). [`results/server_qwen35_reasoning.json`](results/server_qwen35_reasoning.json) names the card, vLLM 0.31.0, the weights' revision and the server's settings. [`results/session_qwen35_reasoning_heuristics_every_order.json`](results/session_qwen35_reasoning_heuristics_every_order.json) is step 8's record of the second session.
- **The table of all replies and the repeated-reason count** now hold this run's files. [`results/all_replies_g_heuristics.csv`](results/all_replies_g_heuristics.csv) gains 4,512 rows, and [`results/repeated_reasons_between.md`](results/repeated_reasons_between.md) counts the usual-order replies. Qwen3.5-9B repeats no reason on two plays, exactly or with its numbers masked, as in its other systems.
- **Also corrected.** The trials' page still said that System H's test "stays in Table 4", and the README still counted System H in Table 4's adjustment. Entry 64 ended both. The page now gives System H's figure in italics, for reference, with no test.

### 64. The benchmarks lose their verdicts and leave the Holm counts: Table 4 counts 34, system G 10

- **Why.** Lu Zhu pointed out that only the tests that involve a language model need labels, and that System A and System H are not tests. Two Holm counts held a benchmark: Table 4's 35 included System H (entry 44), and system G's 11 included expected points alone (entry 47).
- **Joseph Catanzarite's decision (22 November).** Both counts shrink, and both benchmarks lose their verdicts. Table 4 counts its 34 model+systems, and system G's reliability count its ten G rows. Each benchmark keeps its row for reference: its figure and 95% range, in italics, with no test.
- **The principle.** A Holm adjustment caps the chance of even one false "reliable" verdict among the verdicts a claim states. So a test belongs in a count when the paper states its verdict, whether or not a language model answered. Dropping a benchmark's test from the count while still stating its verdict would understate that chance. A benchmark shown only as a reference figure makes no claim, so its test leaves the count. The decision does both together.
- **Why no verdict can change.** Holm's procedure sorts the p-values, smallest first, and stops at the first failure. Removing a test that it already passed leaves the threshold of every later test unchanged. Every earlier test had passed already, and its threshold only rises. Take three tests at the level of 0.025, with p-values 0.0001 (a benchmark), 0.010 and 0.020. With all three, the thresholds are 0.0083, 0.0125 and 0.025. Without the benchmark, the other two still face 0.0125 and 0.025. Both benchmarks pass at the smallest p-value the redraws can show: System H gives up 0.22 (0.13 to 0.32) and expected points alone 0.18 (0.12 to 0.25), and no redraw of either reaches 1.0.
- **Checked by rerunning the scorers.** All 34 verdicts of Table 4 and all ten of system G are unchanged: 21 model+systems are reliable in Table 4, and all ten models in G. Where no redraw reached 1.0, the printed upper bounds tighten. Table 4's 34 x 0.0001 = 0.0034 still prints "p < 0.004". G's 10 x 0.0001 = 0.0010 now prints "p < 0.001" instead of "p < 0.002". The check of one shared count pools 44 tests instead of 46 and still changes no verdict.
- **A decision after the results.** It came after the results were known. It cannot favor any result, because it can change no verdict, and the paper says when it was made.
- **What stays.** Every comparison of a language model with a benchmark keeps its test: G minus expected points alone, and "B plus the heuristic rules" against System H. H1's, H2's and the heuristic-rules trials' counts do not change.
- **What changed.** [`real_mix/score_real_mix.py`](real_mix/score_real_mix.py), [`real_mix/score_system_g.py`](real_mix/score_system_g.py), [`real_mix/invalid_as_worst.py`](real_mix/invalid_as_worst.py), [`real_mix/table4_checks.py`](real_mix/table4_checks.py), [`ml_baseline/score_trees_table4.py`](ml_baseline/score_trees_table4.py) and [`exec_summary/build_at_a_glance.py`](exec_summary/build_at_a_glance.py), with their pages and table files. In [`table_csvs.py`](table_csvs.py), an italic figure marks a benchmark, and its "(reliable)" column says "-". The headline becomes "21 of 34 model+systems are reliable", with System H's range beside them.

### 63. Qwen3.5-9B with its reasoning on joins the heuristic-rules trials, on Colab: the notebook

[`colab/make_qwen35_notebook.py`](colab/make_qwen35_notebook.py) writes `colab/nfl_qwen35_reasoning_colab.ipynb`, the notebook Joseph Catanzarite runs. The run itself is still to come.

- **Why.** Nine models have answered B+H and C+H (entries 56 and 59). The plan of 17 November left out Qwen3.5-9B with its reasoning on, because it needed 9.4 hours per trial on OpenRouter (entry 54). Lu Zhu noticed the gap, and Joseph Catanzarite approved the run on 22 November.
- **Joseph's decision: Colab, not OpenRouter (22 November).** He first chose OpenRouter, where this model's runs in systems B to D and G took place (entries 51 and 53). A pilot there wrote 11 replies, all valid, at a median of 144 seconds a call. He then moved the run: "let's pivot to Colab for these runs because it's faster and also we get CodeCarbon metrics." The pilot's replies are not used.
- **A limit on questions 2 and 5.** These two questions compare a trial with system B or C play by play ([`results/heuristics_scores.md`](results/heuristics_scores.md)). This model's B and C replies came through OpenRouter, almost all from DeepInfra. Its trial replies will come from vLLM on a Colab card. Both hosts serve the same 16-bit weights at temperature 0.7 with the same seeds. Their software differs, though, and the same seed draws different replies on different servers. So part of each difference may come from the change of host, and the paper must say so beside this model's rows. Questions 1 and 4 score each trial alone. Question 3 compares B+H with System H, which uses no host.
- **The runner waits longer for a local server.** Each attempt waits 300 seconds for the server to send anything. On OpenRouter, 429 of the 4,968 calls of this model's every-order run of systems B to D took longer, the longest 1,377 seconds, and all of them came back. OpenRouter keeps the connection alive while a model thinks, but vLLM sends nothing until a reply is complete. On Colab the 300 seconds would therefore cap each whole reply. At 64 calls at once, a reply of 16,000 tokens may take about 6 minutes, by an estimate, not a measurement. So [`run_trial.py`](run_trial.py) gains `--timeout`. Its default stays 300, so no other run changes, and the notebook passes 3,600.
- **What the notebook changes.** It reuses the Qwen 2.5 7B notebook's steps (entries 48, 59 and 60): the fetch, the installs, the run with the card monitor and CodeCarbon, the summary and step 8. It changes six things:
  - the weights: `Qwen/Qwen3.5-9B` at revision c202236, in bfloat16, the precision of the OpenRouter hosts;
  - the server: vLLM 0.31.0 with its qwen3 reasoning parser, which puts the thinking in its own field;
  - the window: 20,480 tokens, since the longest prompt is 472 tokens and a reply may take 16,000;
  - the pace: 64 calls at once, since about 60 to 80 replies of average length fit in the card's memory, by the model's layer sizes;
  - failed calls: step 6 makes a second pass that resends them, and step 8 counts a call as done only when its latest record is a reply;
  - the names: results go to `MyDrive/thea_runs/nfl_qwen35_reasoning/`, in files ending `_qwen35_reasoning_colab.jsonl`.
- **The preflight checks the thinking.** Its three calls must each get a reply. At least one must carry thinking text, and no answer may hold a `</think>` tag. Otherwise the notebook stops before the run.
- **What the run records.** The records hold tokens in and out and the time of each call. The card monitor records power and memory, and CodeCarbon records energy. [`results/server_qwen35_reasoning.json`](results/server_qwen35_reasoning.json) names the card, the vLLM version, the weights' revision and the server's settings, and step 8's session file records the cost. The run cannot record the time to the first token, because the runner does not stream. If vLLM does not report reasoning tokens apart from the reply, the scoring counts them from the thinking text with the model's tokenizer.
- **Checked before the run.** Hugging Face lists the weights at 19.31 GB, with the architecture `Qwen3_5ForConditionalGeneration`. vLLM 0.31.0 lists that architecture, registers the qwen3 parser and has `--language-model-only`. The chat template starts the thinking unless `enable_thinking` is false, and the runner sends it as true. The notebook has not run anywhere yet, since this computer has no graphics card.
- **The estimate.** This model wrote 4,348 tokens a reply on average in G and 5,224 in its every-order run of B to D, so the run writes about 20 to 24 million tokens. At an estimated 2,000 to 3,000 tokens a second, the calls take about 2 to 3.5 hours, after about half an hour of setup. At 6.73 units an hour, that is about 17 to 27 compute units, or $1.70 to $2.70.
- **Next.** Joseph runs the notebook on an A100. The scoring then adds the tenth model to the trials' page, and each of the five questions' Holm counts grows from nine to ten (open item 28).

## 20 November 2026

### 62. Invalid replies counted as the worst action: one of Table 4's 35 verdicts changes

[`real_mix/invalid_as_worst.py`](real_mix/invalid_as_worst.py) writes [`results/invalid_as_worst.md`](results/invalid_as_worst.md). It is the second step of the plan for the methodology's gaps, which Joseph Catanzarite approved on 19 November.

- **Why.** Table 4 averages valid replies only, so an empty or malformed reply is left out. A reviewer may ask whether that choice makes a model that often fails to answer look better than it is.
- **How.** The script takes Table 4's own scored replies and gives each invalid one the win probability that its play's worst offered action gives up. Say a play offers a try for a first down (0 points given up), a field goal (1.8) and a punt (4.0): an empty reply there scores 4.0. Table 4's own code then rebuilds its 35 rows and their Holm adjustment.
- **559 invalid replies lie behind Table 4,** out of 74,646: 254 empty and 305 not JSON.
- **One verdict changes.** Qwen3.5-9B with its reasoning on, in system B, rises from 0.73 (0.61 to 0.85) to 1.11 (0.97 to 1.26) points and is no longer reliable after Holm. Only 2,081 of its 2,256 replies there are valid (92.2%), the lowest share of any row.
- **The next largest rises change no verdict.** Qwen3.5-9B rises by 0.14 with its reasoning on in system C (0.58 to 0.72) and with its reasoning off in system D (0.03 to 0.17). With its reasoning off it rises by 0.11 in C (0.55 to 0.66). Llama 3.1 8B rises by 0.08 or 0.09 in each of B, C and D. The figures of 24 of the 35 rows do not change.
- **System H cannot change.** It has one value per play and no reply. It stays in the Holm count, so the count is Table 4's 35.
- **Table 4 itself is unchanged.** The page sets the rebuilt rows beside it. A test checks that the page's "as it stands" figures and verdicts equal the committed Table 4.
- **Joseph Catanzarite's decision (20 November).** Table 4 keeps its figures from valid replies, because the hypotheses ask how well a model decides when it answers. The paper reports this check beside Table 4 and names the one verdict that changes.
- **The results index is rebuilt as revision 4:** 47 pages and 155 tables, 38 of them with a CSV file.

### 61. System G's and the heuristics trials' replies join the table of all replies and the repeated-reason count

[`all_replies/build_all_replies.py`](all_replies/build_all_replies.py) and [`reasons/repeated.py`](reasons/repeated.py) now read the run files of system G and of the two heuristics trials. This closes open items 24 and 27.

- **Two files hold the table.** The new file [`results/all_replies_g_heuristics.csv`](results/all_replies_g_heuristics.csv) has the same columns as [`results/all_replies.csv`](results/all_replies.csv). It holds 63,168 rows from 40 run files, 62,989 of them valid replies, in 27 MB. One file would be about 70 MB, over the 50 MB at which GitHub warns, so Joseph Catanzarite chose two files on 20 November. The first file is unchanged, byte for byte. [`results/all_replies_runs.md`](results/all_replies_runs.md) counts each file's runs in its own section.
- **The system column gains G, B+H and C+H.** One function, `system_of` in [`scores_200/score_200.py`](scores_200/score_200.py), now names every system for both scripts. A test checks that it covers every condition the runner knows.
- **The count now covers every condition.** [`results/repeated_reasons_between.md`](results/repeated_reasons_between.md) adds G's and the heuristics trials' replies in the usual order, from the file lists their scorers read. Over all 300 plays, Qwen 2.5 7B repeats a reason word for word in 844 of its 5,399 valid replies (15.6%), and in 1,113 (20.6%) with the numbers masked. Over systems B to D alone, the figures were 400 of 2,700 (14.8%) and 487 (18.0%).
- **A third table counts each system on its own.** Its cells for systems B to F add up to the earlier figures. Qwen 2.5 7B's repeats in systems B, C and D are 93, 168 and 139, which add up to its earlier 400. Gemma 3 4B's add up to 46, Qwen3.5-9B's with its reasoning off to 15, and GPT-5.6 Sol's to 4, as before.
- **Qwen 2.5 7B repeats most in system G:** 276 of its 899 valid replies there, word for word (30.7%).
- **Three models reuse templates in "B plus the heuristics".** With the numbers masked, they repeat far more in "B plus the heuristics" than in their other systems. Gemma 4 26B A4B repeats 227 of 895 (25.4%), against 68 in "C plus the heuristics" and 4 or fewer in systems B, C, D and G. Qwen3.5-9B with its reasoning off repeats 127 of 898 (14.1%), and Gemma 3 4B 122 of 900 (13.6%).
- **Not yet read.** A heuristic applies to many plays by design, so a reason that quotes one can repeat and still fit each play. No one has read a sample of these repeated reasons yet, so the count cannot say whether they quote the heuristics or ignore the play.
- **Four models repeat no reason in any system:** Granite 4.2 8B, gpt-oss-20b, Qwen3.5-9B with its reasoning on, and Claude Opus 5.5.
- **The results index is rebuilt as revision 3,** because both pages gained a table: 154 tables in all.

## 19 November 2026

### 60. The Colab notebook records its own cost and ends its own runtime

- **Why.** Colab bills a runtime until it disconnects, even when nothing runs. The heuristics session billed 10.65 units, about 95 minutes, for under 6 minutes of work after setup (entry 59).
- **Joseph Catanzarite's decisions (19 November).** He approved a last notebook step that saves to Drive and then ends the runtime. He runs the notebook with Run all, so he also asked that the notebook record the balance and the hourly rate, and he approved the design below. From now on, every Colab notebook ends its runtime after its task.
- **What step 8 does.** [`colab/make_qwen_notebook.py`](colab/make_qwen_notebook.py) adds it after the summary. It counts each part's calls as step 7 does, then writes every file still waiting to reach Drive. When every part has a record for each call, it ends the runtime. When a part is short, it leaves the runtime on, so step 6 can resume.
- **The cost is typed, then timed.** No code can read Colab's balance or hourly rate: they appear only in the resources panel of a connected runtime, and no documented interface returns them. So step 1 has two fields, `BALANCE_BEFORE` and `UNITS_PER_HOUR`, typed from that panel before Run all. Step 8 times the runtime from its first process's start, which is when Colab assigned it, to the moment step 8 ends it. It writes `session_<run set>.json` with both times, the hours, the GPU's name, the typed rate and balance, the units (rate × hours), the cost at $0.10 a unit, and the balance to expect afterwards. The clock stops when the runtime ends, so no idle time is counted; the balances read before and after stay a cross-check.
- **Checked on this computer.** The start time that step 1's `runtime_start` computes equals the start that `ps` reports for the first process, to the second. It is not yet checked on Colab. If Colab hands out a runtime started in advance, that start would come before the assignment. So step 1 also keeps a second clock, the first time it ran on the runtime, and the session file gives the minutes between the two. A gap of more than a few minutes on the first run would show the first clock runs early.
- **A second run of step 8 mounts Drive again.** After an incomplete pass the step has unmounted Drive, so it mounts it before it reads or writes there.
- **The notebook was rebuilt from the script at commit ac677bc.** Apart from nbformat's random cell IDs, the old script reproduces the committed notebook exactly. The rebuild changes only the opening text, the new step and the help table. Eight new tests run steps 1 and 8. Step 8 saves before it ends the runtime, leaves the runtime on when a part is short or a line was cut off mid-write, and records half an hour at 6.73 units an hour as 3.365 units and $0.34. Fields left at 0 read "not typed".
- **Not yet in the run instructions.** The next Colab run needs a new revision of its instructions and a fresh notebook copy in OneDrive.

### 59. Qwen 2.5 7B answers the heuristics trials on Colab, so all nine models are in

The figures are in [`results/heuristics_scores.md`](results/heuristics_scores.md), written by [`real_mix/score_heuristics.py`](real_mix/score_heuristics.py), with the five questions and Holm counts of the plan (entry 54).

- **The run.** On 19 November 2026 Qwen 2.5 7B answered both trials on Colab, on an A100 card with vLLM, at commit ac677bc. All 4,512 calls gave a valid reply, and so did the 3 calls of the preflight. The calls ran from 12:16:12 to 12:20:38 UTC. The replies are in the eight `results/trial_heuristics_*_qwen_colab.jsonl` files, and the card's samples in [`results/monitor_heuristics_every_order_qwen_colab.csv`](results/monitor_heuristics_every_order_qwen_colab.csv). Joseph Catanzarite downloaded the files from Google Drive as one zip. Each file in the repo is byte for byte its copy in the zip.
- **Question 1: Qwen 2.5 7B is reliable in "B plus the heuristics".** It gives up 0.74 (0.58 to 0.91), against 2.57 (2.40 to 2.76) in B, with an adjusted p-value of 0.007. Six of the nine models are now reliable in this trial.
- **Question 2: the heuristics help Qwen 2.5 7B most of all.** "B plus the heuristics" minus B is −1.84 (−2.02 to −1.65), beyond luck. It starts worst: its 2.57 in B is the highest of the nine. The heuristics now help seven of the nine in B.
- **Question 3: Qwen 2.5 7B does not match System H.** It gives up 0.52 more (+0.34 to +0.70), beyond luck. It takes System H's action in 1,552 of its 2,256 valid replies (68.8%), while the three models that match System H take it in 98.9% to 100%.
- **Question 4: Qwen 2.5 7B is reliable in "C plus the heuristics",** at 0.38 (0.28 to 0.48), against 0.91 (0.74 to 1.07) in C. Eight of the nine are reliable in this trial; Gemma 3 4B is not.
- **Question 5: the heuristics help Qwen 2.5 7B in C too,** by −0.53 (−0.71 to −0.34), beyond luck. They now help four of the nine in C and hurt two.
- **No other model's verdict changes.** With no test left at p = 1, nine adjusted values of entry 56 fall. The largest fall is in question 5: Llama 3.1 8B and Qwen3.5-9B with its reasoning off drop from 0.114 to 0.085, still above 0.05. gpt-oss-20b's adjusted value in question 3 drops from 0.042 to 0.034.
- **The Colab figures** come from [`colab/qwen_colab_run_figures.py`](colab/qwen_colab_run_figures.py). Each call took 446 tokens in and wrote 63 out, with a median time of 0.89 seconds. The card drew 61 W at idle and 322 W on average over the 266 seconds of calls. It used 23.75 Wh over the calls, 19.25 Wh above idle, so 15.4 joules above idle per valid reply. Peak memory was 36,988 MiB on the card and 6,744 MiB in the system.
- **CodeCarbon ran for the first time** (entry 53). Its figures are in [`results/codecarbon_heuristics_every_order_qwen_colab.csv`](results/codecarbon_heuristics_every_order_qwen_colab.csv), and its log beside them. It measured the card's energy as 24.71 Wh over 327 seconds, from 12:15:11 to 12:20:39 UTC. The monitor gives 24.82 Wh over the same seconds, so the two agree within 0.5%. CodeCarbon did not know the processor. So it estimated the processor's energy, 0.44 Wh, from a default of 4 W per thread, and the memory's, 3.44 Wh, from a fixed 38 W. Joseph decides whether these figures are useful enough to take CodeCarbon out of future work.
- **Not recorded.** The notebook takes no snapshot of the server's metrics page, so the time to the first token and the time per output token are missing. Qwen 2.5 7B writes no reasoning text.
- **The cost.** The session used 10.65 compute units, from 337.74 to 327.09 as Joseph read the balance, so about $1.07 at $0.10 a unit. At the A100's 6.73 units an hour, that is about 95 minutes. The preflight ran at 12:15:09 UTC and the last call ended at 12:20:38, so the work after setup took under 6 of those minutes. Qwen 2.5 7B's G session used 1.57 units, about 14 minutes, for 2 minutes of calls (entry 48). If setup again took about 12 minutes, a session with this run's 6 minutes would use about 2 units.
- **The job's share: about 2 units, about $0.20 (Joseph Catanzarite's decision, 19 November).** Joseph started the notebook with Run all and then left the page. So Colab's idle timeout, 90 minutes as Joseph gives it, most likely ran from that moment, not from the run's end. That fits the figures: 95 minutes less 90 leaves about 5 minutes before Run all, and the job then ended about 12 minutes after it. The other 8.7 units, about $0.87, paid for the runtime left idle for about 77 minutes. Subtracting a full 90 minutes from the session would leave 4.9 minutes, less than the 5.5 minutes of calls alone. Per valid reply, the job comes to about $0.00004, and the whole session to about $0.00024.
- **Still open.** The trial files join the table of all replies and the repeated-reason count (open item 27).

### 58. The trained trees on Table 4's 300 plays: 0.07 points with system B's inputs, 0.09 with C's

[`ml_baseline/score_trees_table4.py`](ml_baseline/score_trees_table4.py) gives the gradient-boosted trees of entry 2 a figure on Table 4's 300 plays, re-averaged as Table 4 is. It writes [`results/trees_table4.md`](results/trees_table4.md) and [`results/trees_table4_choices.csv`](results/trees_table4_choices.csv). It is the first of the two analyses in the plan for the methodology gaps, which Joseph approved ("Yes, all three", 11:57 UTC, 19 November).

- **The same trees.** The script repeats the training of [`ml_baseline/ml_baseline.py`](ml_baseline/ml_baseline.py): the 3,355 plays of 2025, the same cross-validation and the same settings. It stops unless the trees' 400 choices on the 200 test plays equal the committed ones, and all 400 do. Two runs wrote the same choices file, byte for byte.
- **The between plays are new test plays.** No setting was chosen with them, and the trees chose on them once.
- **The figures.** Re-averaged with the between plays, the trees give up 0.07 points per play (95% range 0.04 to 0.11) with system B's inputs and 0.09 (0.05 to 0.14) with system C's. System H gives up 0.22 (0.13 to 0.32). On the 100 between plays, the trees choose nfl4th's best action on 98% with B's inputs and on 97% with C's.
- **No Holm count changes.** The trees are a benchmark: they learn nfl4th's choices, and nfl4th's estimates score them. Table 4 keeps its 35 rows. If the trees were counted as System H is, Holm would count 37, and none of Table 4's verdicts would change.
- **Figures 4 and 5 can now mark the trees.** Entry 57 left them out because they had no figure on these plays. Redrawing the figures is not part of this change.

### 57. Figures 4 and 5 redrawn from Table 4

[`figures/make_figures_table4.py`](figures/make_figures_table4.py) draws [`figures/fig4_size_table4.png`](figures/fig4_size_table4.png) and [`figures/fig5_cost_table4.png`](figures/fig5_cost_table4.png). The 200-play figures of the Phase 3 report stay as they were, drawn by [`figures/make_figures_200.py`](figures/make_figures_200.py).

- **Each point is its Table 4 row.** All 300 plays of 2026, re-averaged to the real mix, balanced for the order of the actions where every order was asked. A test checks every point and range against Table 4's CSV file. The three retired models are gone, as in Table 4.
- **Figure 4: the ten small models by size, in systems B and C.** Qwen3.5-9B with its reasoning off sits with the models that answer without reasoning, and its tick says so.
- **Figure 5: every model billed through OpenRouter, in order of cost.** Each cost per 1,000 decisions comes from the same calls as its figure. Qwen 2.5 7B is left out, because its runs were on Colab, with no bill. The costs run from $0.017 (Llama 3.1 8B in B) to $8.21 (Claude Opus 5.5 in F) per 1,000 decisions.
- **The reference line is now System H.** The 200-play figures marked the gradient-boosted trees, which have no figure on Table 4's 300 plays. Both new figures mark the critical value and System H, at 0.22.

### 56. The heuristics trials: eight of nine models in; the heuristics help in B, and three models come within 0.02 points of System H

The figures are in [`results/heuristics_scores.md`](results/heuristics_scores.md), written by [`real_mix/score_heuristics.py`](real_mix/score_heuristics.py), with the five questions and Holm counts of the plan (entry 54).

- **The runs (17 November, 14:51 to 22:48 UTC).** The eight OpenRouter models answered both trials: 4,512 calls each, 36,096 in all. At 15:45:27 UTC the OpenRouter key reached its $40 limit, and every later call failed. Joseph Catanzarite raised the limit, and Gemma 4 26B A4B and Granite 4.2 8B resumed at 20:00:47 UTC. Every call now has a final reply, and no call error is left. The runs cost $5.01.
- **Valid replies.** 36,028 of the 36,096 calls gave a valid reply. The other 68 are 52 replies that were not JSON and 16 empty ones; Qwen3.5-9B with its reasoning off has 30 of them.
- **Hosts.** Granite 4.2 8B ran on CoreWeave only, and gpt-oss-20b on DekaLLM only, as the plan set. Gemma 4 26B A4B got 4,485 replies from CoreWeave and 27 from Parasail. Llama 3.1 8B got 4,267 from DeepInfra and 245 from CoreWeave. Each other model had one host.
- **The files.** The drivers wrote one file per model and part. `results/trial_heuristics_<part>.jsonl` joins the eight models' files for each part. The files keep the failed records of the first round, as the runner does, and the scorers read only the latest record of each call.
- **Question 1: reliable in "B plus the heuristics".** Five of the eight are: Gemma 4 26B A4B gives up 0.22, Granite 4.2 8B and Nemotron 3 Nano 0.23, gpt-oss-20b 0.25 and Qwen3.5-9B with its reasoning off 0.68. Gemma 3 4B (1.36), Llama 3.1 8B (1.35) and Ministral 8B (1.21) are not.
- **Question 2: the heuristics help in B for six of the eight, beyond luck.** The gains run from 0.13 points per play (Ministral 8B) to 1.32 (gpt-oss-20b). Gemma 4 26B A4B shows no change beyond luck, −0.05 (−0.13 to +0.03). Gemma 3 4B gets worse: +0.41 (+0.26 to +0.56).
- **Question 3: three models come within 0.02 points of System H.** Granite 4.2 8B, Gemma 4 26B A4B and Nemotron 3 Nano show no difference from System H beyond luck, and each 95% range lies within 0.02 points of zero. A difference test that finds nothing does not by itself show that two figures are the same (methodology section 3.4); here the ranges show how close they are. In "B plus the heuristics" they take System H's action in 98.9% to 100% of their valid replies. gpt-oss-20b gives up 0.03 more, beyond luck (adjusted p = 0.042). The other four give up 0.46 to 1.14 more. No model gives up less than System H, which gives up 0.22 (0.13 to 0.32).
- **Question 4: reliable in "C plus the heuristics".** Seven of the eight are; Gemma 3 4B, at 1.37, is not.
- **Question 5: the heuristics help in C for three, and hurt two.** Granite 4.2 8B, gpt-oss-20b and Nemotron 3 Nano give up 0.43 to 0.64 less than in C. Gemma 3 4B (+0.58) and Ministral 8B (+0.22) give up more. Llama 3.1 8B, Gemma 4 26B A4B and Qwen3.5-9B with its reasoning off show no change beyond luck after Holm.
- **What the results say.** The models that gain most simply apply the heuristics: they take System H's action almost every time, so they give up about what System H gives up. So, as with system G and expected points alone, the gain comes from the heuristics themselves, and no model adds anything measurable beyond them.
- **Qwen 2.5 7B is still to come.** Its run waits for Colab: the notebook's run set "heuristics trials, every order" is ready (pull request #119). Until it is in, each of its five tests enters its count with p = 1, so the adjusted values printed are upper bounds on the final ones.
- **Code.** `score_system_g.difference_table` now takes the size of its Holm count, so the trials' tables reuse it; system G's page is unchanged. The table of all replies names the trial files as pending, as it does G's (open item 27).

## 17 November 2026

### 55. H1's equivalence test: one small model, Gemma 4 26B A4B, matches Claude Opus 5.5

The figures are in [`results/equivalence_c_against_e.md`](results/equivalence_c_against_e.md), written by [`real_mix/score_equivalence.py`](real_mix/score_equivalence.py).

- **The decision (Joseph Catanzarite, 17 November).** H1 says that small models match large ones. A match is tested by an equivalence test with a margin of 0.25 points per play, a quarter of the reliability bar of 1.0. Each of the ten models in system C is tested against Claude Opus 5.5 in system E, and the ten tests share one Holm count (open item 25). The margin was set after Table 4 was seen, and the paper says so.
- **Why one count of ten.** The claim is that the best of the small models matches. It holds if any one test passes, so it is a disjunction, and its count holds every candidate (Rubin, 2021). Claude Opus 5.5 is the stronger of the two large models, so choosing it can only make a match less likely.
- **The method.** For each model, the test takes, play by play, its value in C minus Claude Opus 5.5's value in E. A positive difference means the small model gives up more. Both sides use the usual order only, because the large models answered only that order. A play's value is therefore the mean of its valid usual-order replies, not Table 4's balanced value. The differences are re-averaged to the real mix, with 10,000 redraws of whole games.
- **The pair of one-sided tests (Schuirmann, 1987).** One p-value is the share of redrawn figures at -0.25 or below, and the other is the share at +0.25 or above. The test's p-value is the larger of the two. Schuirmann's usual level is 0.05 for each one-sided test, which matches a 90% range. We use 0.025 for each, which matches the 95% range and the reliability test, so our test is stricter. Source: Schuirmann, D. J. (1987). A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability. *Journal of Pharmacokinetics and Biopharmaceutics, 15*(6), 657–680. https://doi.org/10.1007/BF01068419
- **One model matches.** Gemma 4 26B A4B gives up +0.06 (+0.01 to +0.13) more than Claude Opus 5.5 per play. No redraw reaches either end of the margin, so its adjusted p-value is under 0.001. Its range lies wholly above 0: it gives up a little more than Claude Opus 5.5, but by less than the margin.
- **The other nine do not match, even before Holm.** They give up 0.28 to 0.86 points more per play. The two closest are Ministral 8B, +0.28 (+0.15 to +0.41), p = 0.687, and Qwen3.5-9B with its reasoning off, +0.28 (+0.18 to +0.39), p = 0.716. So the Holm count changes no verdict.
- **A check against Table 1.** All ten models compare all 300 plays. On the same plays, a re-averaged difference nearly equals the difference of the usual-order figures, because Table 1 weights replies and the test weights plays. A test checks the ten rows to within 0.011. Claude Opus 5.5 gives up 0.16 in system E, in the usual order.

### 54. "Heuristics" for System H, System H as a benchmark, and the heuristics trials approved

- **System H's six are "heuristics", not "rules" (Joseph Catanzarite, 17 November).** The live documents now use it; the pages that the heuristics page's own scripts write still say "rules". The file and function names, such as `rules_choice()`, and the frozen page's own text keep their words, because a test pins that text.
- **System H is a benchmark (Joseph Catanzarite, 17 November).** It tests none of the hypotheses, because its heuristics came from nfl4th's choices and nfl4th scores every reply. In the heuristics trials, it plays the part that expected points alone plays for system G. It is the mark that a model given the same information must reach. Its reliability test stays in Table 4.
- **The heuristics generalize.** Nobody looked at a 2026 play until a test had frozen the heuristics' text (entry 34). Scored once on the 300 plays of 2026, they gave up 0.24 points per play. The 2025 figures, weighted to that mix of plays, predict 0.29 (entry 35). The 2014 to 2024 check removed two exceptions, so those seasons are a weaker test.
- **Joseph Catanzarite approved the heuristics trials on 17 November and separated them from the JSON work.** "B plus the heuristics" and "C plus the heuristics" add the heuristics to the current text prompts of systems B and C. All 300 plays come in every order, with three replies per prompt.
- **Nine models answer.** They are the models of systems B to D except Qwen3.5-9B with its reasoning on. That model needs 9.4 hours per trial with 8 calls at once. gpt-oss-20b moves from DeepInfra to DekaLLM at bf16, because DeepInfra refused 52 of its G calls at first (entry 46).
- **The plan fixes five questions before the runs, each with its own Holm count of nine tests.** Two ask whether each model is reliable in each trial (one-sided, level 0.025). Two ask whether each trial beats its system, B or C, play by play (two-sided, level 0.05). One asks whether "B plus the heuristics" matches System H (two-sided, level 0.05). "C plus the heuristics" gets no comparison with System H, because its prompt adds the success probabilities, which System H lacks.
- **Both trials take about 1.4 hours, by the estimate.** That needs one driver per model and per trial, and each host must accept 16 calls at once. They cost about $4 to $5. Qwen 2.5 7B adds about 30 minutes on Colab. The preparation comes first (open item 26).

### 53. Qwen3.5-9B answers system G, so all ten G rows are in; CodeCarbon stays future work

The figures are in [`results/system_g_scores.md`](results/system_g_scores.md), written by [`real_mix/score_system_g.py`](real_mix/score_system_g.py).

- **The run.** Qwen3.5-9B, with its reasoning on and off, answered G on all 300 plays, in every order, three times per prompt, on OpenRouter (open item 24). The calls ran on 17 November from 00:09 to 09:58 UTC. All 4,512 calls have a record, every prompt matches its cases file, and no call failed at the host. The replies are in the eight `results/trial_g_*_qwen.jsonl` files.
- **Valid replies.** With reasoning on, 2,226 of 2,256 replies are valid: 29 are empty, all stopped at the limit of 16,000 output tokens, and 1 is not JSON. With reasoning off, 2,245 are valid and 11 are not JSON. Both rows keep a valid reply for every play in every order.
- **Hosts, length, time and cost.** With reasoning on, DeepInfra served 2,116 calls and Parasail 140. The median reply used 4,065 output tokens, 3,802 of them hidden reasoning, and took 92 seconds. With reasoning off, DeepInfra served 2,103 and Parasail 153, and the median reply used 114 tokens and took 3.4 seconds. The billed cost is $1.74 with reasoning on and $0.13 with it off.
- **Both rows are reliable in G,** with adjusted p-values under 0.002. With reasoning on, Qwen3.5-9B gives up 0.22 (0.17 to 0.28) in G against 0.58 in C; with it off, 0.28 (0.22 to 0.35) against 0.55. All ten G rows and expected points alone are reliable. No row now enters at p = 1, so Llama 3.1 8B's adjusted value falls to 0.001.
- **G improves on C for eight of the ten models.** Qwen3.5-9B's G minus C is -0.36 (-0.47 to -0.26) with reasoning on and -0.27 (-0.35 to -0.19) with it off. Llama 3.1 8B (p = 0.770) and Gemma 4 26B A4B (adjusted 0.144) show no change beyond luck.
- **Eight of the ten give up more than expected points alone.** Qwen3.5-9B gives up +0.04 (+0.02 to +0.07) more with reasoning on, adjusted 0.007, and +0.10 (+0.04 to +0.17) with it off, adjusted 0.006. Gemma 4 26B A4B (p = 0.550) and Nemotron 3 Nano (adjusted 0.063) match it, and no model gives up less. Granite 4.2 8B's adjusted value is now 0.025.
- **Qwen3.5-9B takes the top expected-points action** in 2,148 of its 2,226 valid G replies with reasoning on (96.5%), and in 2,001 of 2,245 with it off (89.1%).
- **One Holm count of 46 would still change no verdict** (entry 50).
- **CodeCarbon (Joseph Catanzarite, 17 November).** The paper treats CodeCarbon as future work, unless a Colab run gives useful figures. Pull request #109 built it into the Qwen Colab notebook, so the next Colab run tries it.
- **Still open.** The G files join the table of all replies and the repeated-reason count in a change of their own (open item 24).

### 52. H2's paired comparisons: systems C and D against B, in one Holm count of 20

The figures are in [`results/paired_comparisons.md`](results/paired_comparisons.md), written by [`real_mix/score_paired.py`](real_mix/score_paired.py).

- **The method.** For each of the ten models of systems B to D, each comparison takes a play's value in C, or in D, minus its value in B, on the plays both have. The values are balanced for order and re-averaged to the real mix with the between plays, as in Table 4. A negative difference means the added numbers help: the model gives up less than in B.
- **One count of 20.** Both comparisons test H2, so their 20 tests share one Holm count (entry 50). As for system G's differences (entry 49), each p-value is two-sided, and a difference is beyond luck when its adjusted p-value is under 0.05. Every model answered every order in B, C and D, so no test enters at p = 1.
- **C helps 7 of the 10 models, and hurts none.** C gives up less than B, beyond luck, for Qwen 2.5 7B, Llama 3.1 8B, Ministral 8B, both Qwen3.5-9B rows, Granite 4.2 8B and gpt-oss-20b. The largest change is Qwen 2.5 7B's, -1.67 (-1.89 to -1.46). Three differences are within luck: Gemma 3 4B at -0.15 (-0.29 to -0.02) and Gemma 4 26B A4B at -0.05 (-0.10 to -0.00), both adjusted 0.081, and Nemotron 3 Nano at +0.05 (-0.06 to +0.15).
- **D helps 8 of the 10 models, and hurts 2.** D gives up more than B, beyond luck, for Gemma 3 4B, +0.35 (+0.17 to +0.52), and Llama 3.1 8B, +0.55 (+0.41 to +0.70). The largest gain is Qwen 2.5 7B's, -1.90 (-2.11 to -1.71).
- **A check against Table 4.** On the same plays, a re-averaged difference equals the difference of the re-averaged figures. So where both systems have all 300 plays, each difference is Table 4's C (or D) figure minus its B figure. A test checks this for those 17 rows at two decimals. The other three compare fewer plays: 297 for both Qwen3.5-9B reasoning-on rows and 299 for Llama 3.1 8B's D minus B.
- **Still without a count:** the comparison of a small model in C with a large model in E (open item 25).

### 51. Qwen3.5-9B with reasoning on answers every order, and its three Table 4 rows now rest on it

The figures are in [`results/real_mix_scores.md`](results/real_mix_scores.md) and [`results/table4_checks.md`](results/table4_checks.md), written by [`real_mix/score_real_mix.py`](real_mix/score_real_mix.py) and [`real_mix/table4_checks.py`](real_mix/table4_checks.py).

- **The run.** Joseph Catanzarite approved it on 16 November, at 8 calls at once and about $5 to $6 (entry 44). Qwen3.5-9B with its reasoning on answered systems B, C and D in the three orders it lacked, with three seeds, on both sets of plays. Its 4,068 calls ran from 01:30 to 21:26 UTC on 16 November.
- **The files.** The three `results/trial_200_*_reasoning_qwen.jsonl` files hold 882 calls on the 98 two-action test plays reversed and 918 on each rotation of the 102 other test plays. Three new `results/trial_between_*_reasoning_qwen.jsonl` files hold 450 calls each, on 50 between plays per order. The usual-order between file dates from 15 November.
- **Every call has a reply record.** Every prompt matches its cases file. 3,874 replies are valid and 194 are empty. Of the empty ones, 191 stopped at the limit of 16,000 output tokens before writing an answer, and 3 ended with an error from the host. The 16 calls that failed at first were sent again and answered.
- **Hosts, length and cost.** DeepInfra served 4,026 calls and Parasail 42. A call used 5,136 output tokens on average at DeepInfra and 6,303 at Parasail, hidden reasoning included. The usual-order runs of 15 November averaged 5,567 on the between plays and 5,127 on the test plays. The billed cost of the 4,068 calls is $3.69, under the $5 to $6 approved.
- **Table 4.** Its three rows for Qwen3.5-9B with reasoning on are now balanced for order. All three stay reliable, with adjusted p-values under 0.004, and Table 4 keeps 22 reliable results of 35.

  | System | Usual order only (95% range) | Every order (95% range) | Plays left out |
  |---|---|---|---|
  | B | 0.67 (0.52 to 0.85) | 0.73 (0.61 to 0.85) | 3 |
  | C | 0.59 (0.47 to 0.72) | 0.58 (0.49 to 0.68) | 0 |
  | D | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 0 |

- **30 of Table 4's 34 model+systems now rest on every order.** The four left are Claude Opus 5.5 and GPT-5.6 Sol in systems E and F. Over the 30, balancing moves a figure by between -0.64 and +1.03 points, and it changes 4 verdicts before Holm, as over the 27 before.
- **System G's page did not change.** Qwen3.5-9B's G replies are still coming (open item 24). Once they are in, its reasoning-on row compares G with this every-order C.
- **The table of all replies** now holds 116,804 rows from 64 run files ([`results/all_replies_runs.md`](results/all_replies_runs.md)).

### 50. How the paper states the broad idea, the source behind the Holm counts, and System H's role

- **Joseph Catanzarite's decisions of 17 November.** The paper states the broad idea that extra information helps only as a conclusion drawn from the specific tests, with no p-value of its own. A tested broad claim would need one Holm count over G minus C, C minus B and D minus B. H2's paired comparisons, C minus B and D minus B, will share one count (open item 25).
- **The source.** Rubin (2021, *Synthese* 199, 10969–11000, https://doi.org/10.1007/s11229-021-03276-4) was read in full. A claim needs an adjustment when it stands if any one of several tests passes, and its count holds every test relevant to that claim and no other. Rubin does not require a test chosen in advance; the study keeps that stricter reading for a test read alone. Bender and Lange (2001) could not be reached, so the study does not cite it.
- **One count would change no verdict.** [`real_mix/score_system_g.py`](real_mix/score_system_g.py) now also runs one Holm count over Table 4's 35 tests and G's 11, with each missing G row at p = 1, and the G page states the result. With eight G models scored, no verdict changes: Table 4 keeps 22 reliable results, and the eight G models and the rule still pass.
- **One G verdict depends on the adjustment itself.** Nemotron 3 Nano gives up 0.01 points more than expected points alone, +0.01 (+0.00 to +0.03). Its p-value is 0.031 alone and 0.126 after Holm over ten, so it matches expected points alone after the adjustment.
- **A new name, and System H's role (Joseph Catanzarite, 17 November).** Lu Zhu read "the rule" in the note on system G as System H's six rules. So the program that takes the action with the highest expected points is now called "expected points alone", the name its row already had. System H tests none of the hypotheses. Its rules come from nfl4th's best actions on the 2025 plays, and nfl4th also scores every reply, so it serves only as a reference point. Entries 32 to 35 hold the evidence that the rules generalize: written from 2025 alone, they give up 0.22 points on 2014 to 2024 and 0.24 on 2026.

### 49. System G's three questions each have their own Holm count

The figures are in [`results/system_g_scores.md`](results/system_g_scores.md), written by [`real_mix/score_system_g.py`](real_mix/score_system_g.py).

- **Joseph Catanzarite's decision of 17 November.** A Holm count holds the tests behind one claim. System G makes three claims, so it has three counts, all apart from Table 4's 35 rows. The tests need not be statistically independent: G shares its 300 plays and its redraws with Table 4, and the Holm adjustment is valid under any dependence.
- **The three counts.** Reliability in G keeps its 11 rows (entry 47). "Does G improve on C?" has ten tests, one for each model. "Does a model in G match the expected-points rule?" has ten more.
- **G minus C is the test of G's own idea,** that more information in the prompt improves the choices. H2's comparison, C minus B, keeps its own count.
- **How a difference is tested.** Each play's difference is re-averaged to the real mix, as the figures are. Its two-sided p-value is twice the smaller share of redrawn differences on either side of zero. When no redraw crosses zero, the p-value is only known to be under 2 in 10,000, and the page prints that bound after the adjustment. A difference is beyond luck when its adjusted p-value is under 0.05.
- **G improves on C for six of the eight models scored so far.** They are Gemma 3 4B, Qwen 2.5 7B, Ministral 8B, Granite 4.2 8B, gpt-oss-20b and Nemotron 3 Nano. Llama 3.1 8B shows no change, at -0.01 (-0.11 to +0.07). Gemma 4 26B A4B's -0.05 is not beyond luck: its adjusted p-value is at most 0.287.
- **Six of the eight give up more than the rule that takes the highest expected points.** Llama 3.1 8B gives up 0.64 points more, Qwen 2.5 7B 0.54, Gemma 3 4B 0.43, gpt-oss-20b 0.12, Ministral 8B 0.10 and Granite 4.2 8B 0.02. Gemma 4 26B A4B and Nemotron 3 Nano do not differ from the rule beyond luck. No model gives up less than the rule.
- **The two Qwen3.5-9B rows are still to come.** Each missing test enters its count at p = 1, so today's adjusted values are upper bounds.
- **Table 4 did not change.** [`real_mix/score_real_mix.py`](real_mix/score_real_mix.py) now keeps its redraws in one function that the figures and the differences share, and its page rebuilds byte for byte.
- **The cost of separate counts.** Each count holds its own chance of a lucky result under its level. The methodology must state that the chance across all counts is larger.

### 48. Qwen 2.5 7B answers system G on Colab

- **The run.** On 17 November 2026 Qwen 2.5 7B answered G on Colab, on an A100 card with vLLM, at commit 606fb60. All 2,256 calls have a record: 2,255 valid replies and 1 that was not JSON. The calls ran from 02:20:45 to 02:22:45 UTC. The replies are in the eight `results/trial_g_*_qwen_colab.jsonl` files, and the card's samples in [`results/monitor_g_every_order_qwen_colab.csv`](results/monitor_g_every_order_qwen_colab.csv).
- **Its G row.** Qwen 2.5 7B fails in system C, at 0.91 (0.74 to 1.07), and passes in G, at 0.72 (0.60 to 0.85). G minus C is -0.18 (-0.30 to -0.07). It takes the action with the highest expected points in 78.7% of its 2,255 valid G replies. Under G's own Holm count, its adjusted value is under 0.002 ([`results/system_g_scores.md`](results/system_g_scores.md)).
- **One fewer row now enters Holm at p = 1,** so Llama 3.1 8B's adjusted value in G falls to at most 0.004.
- **The Colab figures** come from [`colab/qwen_colab_run_figures.py`](colab/qwen_colab_run_figures.py). Each call took 349 tokens in and wrote 57 out, with a median time of 0.80 seconds. The card drew 59 W at idle and 295 W on average over the 120 seconds of calls. It used 9.74 Wh over the calls, 7.79 Wh above idle, so 12.4 joules above idle per valid reply. Peak memory was 37,018 MiB on the card and 6,753 MiB in the system.
- **Not recorded.** The notebook takes no snapshot of the server's metrics page, so the time to the first token and the time per output token are missing. Qwen 2.5 7B writes no reasoning text.
- **The cost.** The session used 1.57 compute units, from 347.72 to 346.15 as Joseph read the balance, so about $0.16 at $0.10 a unit. At the A100's 6.73 units an hour, which he also read, that is about 14 minutes; the calls took 2 of them. Per valid reply it comes to about $0.00007.
- **A final retry pass recovered 15 of gpt-oss-20b's 52 failed G calls** (entry 46). It ran on 17 November from 03:08 to 03:22 UTC, on Joseph's go. The other 37 failed again with HTTP 429 at DeepInfra, after 21 tries each in all, and stay recorded as failed. gpt-oss-20b now has 2,215 valid G replies; its figures did not change at two decimals.
- **Eight of G's ten rows are in.** Qwen3.5-9B, with its reasoning on and off, answers G now on OpenRouter (open item 24).

### 47. System G has its own Holm count, and Table 4 keeps its 35

- **Joseph Catanzarite's decision of 17 November.** System G is a separate experiment, so its tests form their own Holm count, apart from Table 4's. This replaces the decision of 16 November that G's ten rows join Table 4 for a count of 45 (entry 45).
- **The count is 11.** It holds the ten G model+systems, one for each model in systems B to D, and the expected-points rule. The rule takes the action with the highest expected points on every play and uses no model. It is tested like System H in Table 4, because its figure also moves with the plays sampled.
- **The reasons.** G asks its own question: does adding expected points and the risk labels help a small model? The study designed it after Table 4's results were in. With its own count, no later experiment changes Table 4's adjusted values.
- **The cost.** Each count holds its chance of a lucky "reliable" mark under 2.5%. Across both counts together, that chance can reach about 5%. The methodology must say so once.
- **No verdict changes.** Table 4's 35 rows keep their adjusted values. Under the count of 11, with the three G rows still to come at p = 1, all seven finished G rows and the rule are reliable. Llama 3.1 8B's adjusted value is now at most 0.006, not 0.024. The six other models and the rule are at most 0.002, from 11 x 0.0001 = 0.0011 ([`results/system_g_scores.md`](results/system_g_scores.md)).

### 46. System G's first scores: seven models, in every order

The figures are in [`results/system_g_scores.md`](results/system_g_scores.md), written by [`real_mix/score_system_g.py`](real_mix/score_system_g.py).

- **The run.** Seven OpenRouter models answered G on all 300 plays, in every order, three times per prompt. They ran on 16 November 2026 from 14:05 to 18:03 UTC. Of the 15,792 calls, 15,708 gave a valid reply, 24 were not JSON, 8 were empty and 52 failed at the host.
- **The 52 failed calls are all gpt-oss-20b's.** DeepInfra, its only pinned host, answered HTTP 429: "temporarily rate-limited upstream". Each call had 7 tries in the run and 7 more in a retry pass on 17 November, from 00:09 to 00:27 UTC. None succeeded; a final pass later that day recovered 15 (entry 48). Every play still has a valid gpt-oss-20b reply in every order, so no play leaves its figure.
- **The method is Table 4's.** Each play's value is the mean of its per-order means, re-averaged to the real mix of 2026 plays, with 10,000 redraws of whole games. "G minus C" takes each play's G value minus its C value and re-averages the differences in the same way.
- **G clearly lowers the figure for 5 of the 7 models.** For Llama 3.1 8B and Gemma 4 26B A4B, the range of G minus C includes 0. Nemotron 3 Nano fails in system C, at 0.89 (0.75 to 1.03), and passes in G, at 0.19 (0.14 to 0.26).
- **All seven G rows are reliable after Holm over 45 rows.** Three G rows are still to come, so each enters at p = 1. Holm never raises an adjusted value when another p-value falls, so these values bound the final ones. Llama 3.1 8B comes closest to the bar, at 0.024 or less. None of Table 4's 35 verdicts changes under the count of 45.
- **Expected points alone match the best models.** A rule with no model that takes the action with the highest expected points gives up 0.18 (0.12 to 0.25). It picks nfl4th's best action on 262 of the 300 plays, and on the 200 test plays it gives up 0.35, as Lu Zhu found. Granite 4.2 8B and Nemotron 3 Nano take that action in 99% of their valid G replies. So far, G's gain comes from the expected points in the prompt.
- **G adds the expected points and the risk labels together,** so this run cannot separate their effects.
- **Still open.** Qwen3.5-9B answers G now, with its reasoning on and off, and Qwen 2.5 7B runs it on Colab (open item 24). The G files join the table of all replies and the repeated-reason count once every G run is in ([`all_replies/build_all_replies.py`](all_replies/build_all_replies.py) names them in `G_PENDING`). On 17 November Joseph decided that G has its own Holm count (entry 47).

## 16 November 2026

### 45. System G's inputs and prompts are built for all 300 plays, in every order

- **What G adds.** System G gives a small model system C's prompt plus three things from Lu Zhu's code in `checkpoint8/risk_assessment` ([its README](../../checkpoint8/risk_assessment/README.md)), as of her commit 63a3b3d of 14 November. They are each action's expected points, the need to take risk and the capacity to absorb risk. Each label is low, neutral or high and comes with her reason. Her rules are version `score_clock_capacity_v1`.
- **Joseph Catanzarite's decisions of 16 November.** G runs on all 300 plays, in every order, with text prompts like those of B to D. Qwen 2.5 7B runs it on Colab, like its other runs. G's ten rows join Table 4, so its Holm count grows from 35 to 45. On OpenRouter, the nine other models cost about $4.60 in every order.
- **The 200 test plays use Lu's inputs as she committed them.** [`system_g/build_g_inputs.py`](system_g/build_g_inputs.py) turns each row of her case CSV into her risk-assessment block with her own function. Every one of the 200 blocks equals the one in her [`test_cases.json`](../../checkpoint8/risk_assessment/test_cases.json).
- **The 100 between plays use her calculation, run here.** Her case builder now takes another key and case file; its defaults are still the 200 test plays. With that change, it writes the 200-play CSV byte for byte as her unchanged code does. Both rebuilds differ from her committed CSV only from the seventh decimal on, by at most 0.0000002 points, which the prompt's two decimals hide. The between plays' figures are in [`system_g/between_cases_with_ep.csv`](system_g/between_cases_with_ep.csv), and all 300 blocks are in [`system_g/g_inputs.json`](system_g/g_inputs.json).
- **Every case file holds a `risk` prompt, 854 in all.** Each is that file's system C prompt with G's lines added after the success chances. The expected-points lines follow the order of the actions, so the order files stay balanced. [`position/make_reordered.py`](position/make_reordered.py) now reorders only the prompts of B to D, so the G script must run after it.
- **The runner sends G only when asked.** A run names it with `--conditions risk`; a run without `--conditions` still sends B, C and D alone.
- **Next** come a pilot of 30 calls and then the full run, after the Qwen run ends (open item 24).

### 44. System H joins Table 4, the pooled rows leave out every retired model, and the decisions of 16 November

The figures are in [`results/real_mix_scores.md`](results/real_mix_scores.md), [`results/table4_checks.md`](results/table4_checks.md) and [`results/repeated_reasons_between.md`](results/repeated_reasons_between.md). The judge and position figures are in [`results/judge_200_scores.md`](results/judge_200_scores.md), [`results/position_scores.md`](results/position_scores.md), [`results/position_scores_bc.md`](results/position_scores_bc.md), [`results/position_date_check.md`](results/position_date_check.md) and [`results/order_balanced_bc.md`](results/order_balanced_bc.md).

- **System H is the 35th row of Table 4, and the Holm adjustment counts it.** Joseph Catanzarite ruled this on 16 November 2026. System H has no reply-to-reply chance, but its figure moves with the plays sampled, so the study tests it like the model+systems. It gives up 0.22 points (0.13 to 0.32), and none of the 10,000 redraws reaches the critical value.
- **22 of the 35 rows are reliable after the Holm adjustment.** They are the 21 model+systems of entry 43 and System H. Llama 3.1 8B in system C still passes before the adjustment, at 0.84 (0.73 to 0.95), and its adjusted p-value stays 0.036. System A, nfl4th's own best action, gives up exactly 0 on every play and needs no test.
- **The results page calls the rules program System H.** The name replaces "heuristics extracted from nfl4th" ([`exec_summary/build_at_a_glance.py`](exec_summary/build_at_a_glance.py)).
- **The pooled rows of the judge page and the position test now leave out all three retired models.** Until now they left out only Llama 3.2 1B (entry 16). The group still in the study holds four small non-reasoning models on the judge page. On the position pages it holds three: Gemma 3 4B, Llama 3.1 8B and Ministral 8B. The rows of all six models stay, because the reading rules fixed in advance use them, and none of their figures changed.
- **The Holm adjustment of the position pages counts only the tests of models still in the study.** The B and C reversal table now counts 6 tests instead of 12, and the balanced table 3 instead of 6. A retired model's cells say "outside the Holm count (retired)".
- **Five verdicts changed.** Each pooled figure below is for the three models still in the study, against the old row of five models.

| Page and comparison | Before: five models | After: three models | What changed |
|---|---|---|---|
| [`position_scores.md`](results/position_scores.md): system D, reversed minus usual | -0.26 (-0.47 to -0.06) | -0.14 (-0.41 to 0.12) | the range now includes zero |
| [`position_scores_bc.md`](results/position_scores_bc.md): system C, reversed minus usual | +0.20 (-0.08 to +0.47), p = 0.165 | +0.36 (0.05 to 0.68), p = 0.020 | the range now excludes zero |
| [`position_date_check.md`](results/position_date_check.md): system C, reversed minus same-day usual | 0.21 (-0.06 to 0.47), p = 0.130 | 0.36 (0.06 to 0.67), p = 0.017 | the range now excludes zero |
| [`position_scores_bc.md`](results/position_scores_bc.md): Ministral 8B, system C, reversed minus usual (+0.54) | adjusted p = 0.056 over 12 tests | adjusted p = 0.038 over 6 tests | now beyond luck |
| [`order_balanced_bc.md`](results/order_balanced_bc.md): Command R7B, C minus B, balanced (-0.34) | passed after Holm | outside the Holm count | no longer counted |

- **The posted Phase 3 addendum stays as written.** Its column "Five models, without Llama 3.2 1B" quotes four figures that changed. Reversed minus usual is now -0.44 (-0.80 to -0.09) in B and +0.36 (0.05 to 0.68) in C. C minus B is now -1.00 (-1.46 to -0.56) in the usual order and -0.20 (-0.54 to 0.14) reversed. Its main column, the six-model rule fixed in advance, did not change. Joseph decided on 16 November that the new figures go in this entry only.
- **Entries 16 and 26 keep their figures as of their dates.** For the models still in the study, entry 26's pooled C minus B balanced is now -0.78 (-1.18 to -0.38), not -0.60. Of the four small non-reasoning models' 2,717 wrong choices, 99.5% have a reason that argues for the choice. For six models it was 99.3% of 4,610. Only Ministral 8B and Llama 3.1 8B pass after Holm in the balanced table.
- **A committed script now writes the checks behind Table 4.** [`real_mix/table4_checks.py`](real_mix/table4_checks.py) replaces two read-only scripts of 15 November, and its figures equal theirs. The two sets of plays come from 93 + 68 - 55 = 106 games, the size of every redraw. For Llama 3.1 8B in C, 28 of the 10,000 redraws reach the critical value. Balancing for order changes the 27 figures by -0.64 to +1.03 points, with a median of 0.00. It raises 8, lowers 13, and changes 4 verdicts before Holm.
- **The repeated-reason count now covers the between plays and all 300 plays.** `reasons/repeated.py --plays between` counts the usual-order replies and leaves out the retired models. Over all 300 plays, Qwen 2.5 7B repeats 400 of its 2,700 reasons word for word. Gemma 3 4B repeats 46 of 2,700, Qwen3.5-9B with reasoning off 15 of 2,646, and GPT-5.6 Sol 4 of 1,800. The other eight models repeat 2 or fewer.
- **The paper reports the repeated-reason count.** Joseph decided on 16 November that the paper describes the count, justifies it and gives its results, with the retired models left out. It takes one column in the table of checks on the reasons, and its full table goes in an appendix.
- **Terms now give the critical value's date and reason, the reasons two models left, and model size.** Joseph chose total parameters as model size on 16 November, with the parameters used per token beside them.
- **The JSON case runner is on hold.** Entry 43 planned that new runs of system G use Lu Zhu's JSON case format. On 16 November Lu and Joseph put the JSON case runner on hold. The format test that Joseph agreed the same day waits with it: one small run comparing her JSON format with text prompts.
- **System G will run on all 300 plays.** Joseph agreed with Lu on 16 November to run system G and add it to the results. He chose all 300 plays, because Table 4 weights six groups and the 200 test plays hold no between plays. With the JSON runner on hold, system G uses text prompts, as systems B to F do (open item 24).
- **Two topics become future work in the paper.** Joseph agreed on 16 November that OpenJev and a wider survey of decision models go there. OpenJev never ran (entry 33).
- **Ian chooses the venue.** Joseph's note to Ian of 15 and 16 November recommends ACL 2027, with FLAIRS-40 as the fallback (open item 5).
- **Qwen3.5-9B with reasoning on is answering every order.** The run asks 4,068 calls in systems B, C and D, on both sets of plays. Joseph approved it on 16 November, at 8 calls at once and about $5 to $6. Its figures get their own entry once it ends (open item 23).

## 15 November 2026

### 43. Between plays and every order for the models still in the study; the Holm adjustment counts 34

Joseph Catanzarite ruled on the Holm question of open item 11 on 15 November 2026. He also asked for the runs that give every model+system the same test. The figures are in [`results/real_mix_scores.md`](results/real_mix_scores.md), [`results/scores_200.md`](results/scores_200.md) and [`results/fixed_split_ranges.md`](results/fixed_split_ranges.md).

- **The between plays now cover every model still in the study.** On OpenRouter, the two large models, the five other reasoning models and the control answered them in the usual order. That made 5,700 calls for $7.33. Qwen 2.5 7B answered on a Colab L4 card. The runs used text prompts, as these models' 200-play runs did. Lu Zhu's JSON format is for the new runs of system G.
- **Qwen3.5-9B with reasoning on returned 54 empty replies on the 900 between-play calls.** 41 fell in system B, 9 in C and 4 in D. Each spent the whole limit of 16,000 output tokens, about 12,500 of them on reasoning. On the 200 test plays this model gave 600 valid replies of 600 in B. Its figures here average valid replies only.
- **The every-order runs added the orders that the test needs.** Two-action plays are asked with the actions reversed, and three-action plays in rotations 2 and 3, each with seeds 1 to 3. On OpenRouter, 20,238 calls cost $2.74. They covered Granite 4.2 8B, Nemotron 3 Nano 30B A3B, gpt-oss-20b and the control in B, C and D on both play sets. They also covered Gemma 4 26B A4B's missing orders on the 200 plays, and Gemma 3 4B, Llama 3.1 8B and Ministral 8B in D. 97 replies were invalid, and one failed call succeeded when retried.
- **Qwen 2.5 7B ran its 4,968 calls on Colab.** The notebook's new run set covers the between plays and every order on both sets. The run used 1.12 compute units, about $0.11, and a monitor read the card's power once a second ([`results/monitor_every_order_qwen_colab.csv`](results/monitor_every_order_qwen_colab.csv)). Two replies were invalid.
- **Joseph left three models out of the every-order runs.** Claude Opus 5.5 and GPT-5.6 Sol would have cost $28.56. Qwen3.5-9B with reasoning on would have taken about 22 hours.
- **The records of the every-order runs say their working copy had changes.** Untracked result files and an edit to the Colab notebook's generator set that flag. [`run_trial.py`](run_trial.py) and every cases file were identical to commit e821c4e, which the records name.
- **Llama 3.2 3B and Command R7B are out of the study.** Joseph ruled this on 15 November, so `run_trial.RETIRED` lists them with Llama 3.2 1B. Four small non-reasoning models remain: Gemma 3 4B, Qwen 2.5 7B, Llama 3.1 8B and Ministral 8B. The judge's sheet-2 counts now cover 16 reasons, not 27 ([`results/judge_scores.md`](results/judge_scores.md)). The figures of entry 41 are therefore out of date.
- **The Holm adjustment counts the 34 model+systems of the models still in the study.** Each table prints every result's p-value before the adjustment beside its adjusted value. A model+system is reliable if, and only if, its adjusted p-value is under 0.025. A range under the critical value is necessary for that, but not sufficient.
- **The test that counts is the one balanced for order and re-averaged with the between plays.** Joseph ruled that it best approximates reality. The study recorded the usual-order, reversed and balanced-only tests for completeness, and no claim of reliability rests on them. The study chose the re-averaging after it knew the 200-play results (entry 31).
- **27 of the 34 model+systems have that test.** By Joseph's decision, the other 7 take the usual-order figure re-averaged with the between plays. They are Claude Opus 5.5 and GPT-5.6 Sol in E and F, and Qwen3.5-9B with reasoning on in B, C and D.
- **21 of the 34 are reliable after the Holm adjustment.** 22 pass before it; Llama 3.1 8B in C passes, at 0.84 (0.73 to 0.95), but its adjusted p-value is 0.036. In system C, two of the four small non-reasoning models are reliable. Ministral 8B gives up 0.55 (0.47 to 0.63), and Gemma 3 4B 0.79 (0.67 to 0.92). None is reliable in system B.
- **On the plain 200-play figures, Ministral 8B in C is still not reliable.** Its adjusted p-value over the 34 is 0.208, against 0.267 over 40.
- **Holding the split of close and clear plays fixed changes no verdict.** [`ranges/fixed_split_check.py`](ranges/fixed_split_check.py) reproduces the check of 14 November. The width with the split fixed by kind has a median of 0.985 of the plain width, and by the four groups 0.947.
- **The table of all replies now has 112,736 rows.** Three new columns hold OpenRouter's call ID and its two times, which runs record from 14 November (entry 40). A call's ID now also tells two calls apart, because two of these runs wrote calls at the same microsecond.
- **The System H note is on Teams.** Joseph posted its permalink on 15 November, so the whole team, Lu Zhu included, has the rules-page plan (open item 20).
- **The terms changed.** "Reliability test" replaces "reliable check", and "model+system" names one model in one system. Every legend now says that a bold figure passes the reliability test before the Holm adjustment.

## 14 November 2026

### 42. With only the game situation, both Tev1 models always try for a first down

Joseph Catanzarite ran `colab/nfl_tev1_colab.ipynb` on a Colab L4 card on 14 November, at commit b31fdfd, after a pilot, a small trial run of 60 prompts. Four models each scored the same 2,256 prompts as Nimble. They are Tev1 4B and Tev1 0.8B, and Qwen3.5-4B and Qwen3.5-0.8B, the models Together AI retrained them from. [`colab/score_tev1.py`](colab/score_tev1.py) writes [`results/tev1_scores.md`](results/tev1_scores.md) from the run files in `results/colab_tev1/`, copied unchanged from the run's Drive folder.

- **Every prompt gave a valid choice, in the models' own format.** All 9,024 prompts gave one, and on every prompt each model's most probable next token was an option letter. On 288 prompts two actions tied for the top probability, and every tie went to the action listed first.
- **With only the game situation, both Tev1 models try for a first down on all 200 test plays.** So each gives up 2.57 points, exactly what the rule "always try for a first down" gives up. Their base models give up 2.58 (Qwen3.5-4B) and 2.65 (Qwen3.5-0.8B). None of the four is reliable in system B.
- **With the success probabilities, Tev1 4B is no better than its base model.** In system C, Tev1 4B gives up 0.75 (95% range 0.47 to 1.11) and Qwen3.5-4B 0.67 (0.38 to 1.02), and neither is reliable. Tev1 0.8B still tries for a first down on 199 of the 200 plays and gives up 2.55.
- **With the win probabilities, Tev1 0.8B beats its base model.** In system D, Tev1 0.8B gives up 0.49 and is reliable, while Qwen3.5-0.8B gives up 1.24 and is not. Paired by play, Tev1 0.8B minus its base model is -0.75 (-1.16 to -0.34), p < 0.001. The other five differences have p = 1.000. Both 4B models give up 0.00 in D.
- **The retraining makes the choices depend far less on the order of the actions.** In system B, Tev1 4B picks the same action in every order on 217 of the 300 plays, against 51 for its base model. Tev1 0.8B does so on 296, against 140. Balanced for order and re-averaged to the real mix of 2026 plays, Tev1 4B gives up 1.65 in B. Its base model gives up 2.51, and neither is reliable. In C both are reliable, at 0.70 and 0.59.
- **The Holm adjustment runs over each table's own results.** Table 1 adjusts the reliable check over its 12 results, and Table 3 adjusts the 6 differences, as [`results/nimble_scores.md`](results/nimble_scores.md) adjusts its own tables.
- **Each Tev1 model runs at its base model's speed and energy.** The median prompt took 0.138 seconds for Tev1 4B, 0.137 for Qwen3.5-4B and 0.099 for both 0.8B models. Per 1,000 decisions, the card used 2.8 Wh for each 4B model and 1.5 Wh for each 0.8B model. The Colab session took 0.50 hours and cost $0.098.
- **The results page and the table of all replies now include the run.** [`results/at_a_glance.md`](results/at_a_glance.md) adds the four models, and [`results/all_replies.csv`](results/all_replies.csv) holds 81,830 rows from 42 run files.

### 41. A second labeler agrees with the judge on 20 of 27 sheet-2 reasons, and with the first labeler on 21

Louis Pierre labeled judge sheet 2 a second time on 13 November, independently, in [`judge/labels_sheet_2_second.csv`](judge/labels_sheet_2_second.csv) (open item 6). Each label names the action a reason argues for, or "unclear". [`judge/score_judge.py`](judge/score_judge.py) now scores the second copy in [`results/judge_scores.md`](results/judge_scores.md), and [`hand_labels.json`](hand_labels.json) names both labelers.

- **The counts cover the 27 reasons from models still in the study.** Llama 3.2 1B wrote the other 23 of the 50, and every check leaves out a retired model (Terms: retired models; entry 27). Its share is large because sheet 2 holds every reason the judge flagged as arguing for another action or as unclear. Llama 3.2 1B wrote 18 of those 29 flagged reasons, from only 374 of the 3,068 valid replies.

| Pair | Yes/no answer agrees | Exact label agrees |
|---|---|---|
| Joseph Catanzarite and the judge | 24 of 27 | 21 of 27 |
| Louis Pierre and the judge | 20 of 27 | 15 of 27 |
| Joseph Catanzarite and Louis Pierre | 21 of 27 | 18 of 27 |

- **The judge is about as close to each labeler as the labelers are to each other.** On the yes/no question, the judge agrees with the two labelers on 22 of 27 on average, and the two labelers agree on 21. Of the 27 reasons, 11 are ones the judge flagged, and the two labelers differ on 6 of the 27.
- **Where Louis and the judge differ, Joseph mostly gives the judge's answer.** They differ on 7 reasons, and Joseph gives the judge's answer on 5.
- **These counts get no verdict.** The pass mark of 45 (set arbitrarily) applies to a whole sheet of 50, and the 27 reasons are not one.

### 40. Each call now keeps its OpenRouter ID and two of OpenRouter's own times

Lu Zhu asked on 13 November which latency figures to keep with our results, and left the choice to Joseph Catanzarite. OpenRouter keeps its own record of every call. Its documentation lists three times in milliseconds, `latency`, `generation_time` and `moderation_latency`, but does not say what each one measures. On 14 November [`openrouter_times/latency_probe.py`](openrouter_times/latency_probe.py) sent three calls to find out, all on play c01 in system C with seed 1. Its results are in [`openrouter_times/probe_2026-11-14.json`](openrouter_times/probe_2026-11-14.json), and the three calls cost $0.0004. A streamed call sends the reply in pieces as the model writes it, so our clock can time the first piece.

| Call | Our clock | OpenRouter's latency | OpenRouter's generation_time |
|---|---|---|---|
| Ministral 8B, sent as [`run_trial.py`](run_trial.py) sends it | whole wait 1.204 s | 348 ms | 854 ms |
| Ministral 8B, streamed | first piece 0.499 s; whole wait 1.276 s | 334 ms | 1,021 ms |
| Gemma 4 26B A4B, reasoning on, streamed | first thinking piece 0.567 s; first answer piece 30.226 s; whole wait 32.360 s | 240 ms | 29,943 ms |

- **`latency` is the wait for the first piece of output, thinking included.** In the two streamed calls our clock saw the first piece 0.17 and 0.33 seconds later, about one trip between us and OpenRouter. For Gemma 4 the latency was 0.24 seconds, but the answer began 30.2 seconds in. So it does not give the time to the recommendation.
- **`generation_time` covers OpenRouter's whole handling of the call, and it overlaps `latency`.** In the second call the two add up to 1.355 seconds, more than the 1.276 seconds our clock measured, so one cannot follow the other. Our clock read 0.35 and 0.26 seconds more than `generation_time` in the two Ministral calls. In the Gemma call the gap was 2.4 seconds, and three calls cannot explain it.
- **The runner now saves the reply's ID and those two times.** [`run_trial.py`](run_trial.py) keeps `generation_id` in each record. After the last call of a run on OpenRouter, it reads OpenRouter's record of each call and adds `openrouter_latency_ms` and `openrouter_generation_time_ms`. The lookups cost nothing and come after the run, so the run takes no longer. `moderation_latency` was empty on all three calls, and the runner does not save it. The judge and the date test call OpenRouter with their own code and save neither time.
- **Records written before 14 November hold no ID.** So the runner cannot read OpenRouter's times for them, and their whole wait per call, `elapsed_s`, stays their latency figure.
- **Reasoning tokens measure the thinking, and the runner already saved them.** The Gemma call wrote 853 reasoning tokens of its 930 output tokens, the same 853 that OpenRouter's record gives. The calls do not stream, so the study records neither the time to the recommendation nor the time the answer took to stream.

### 39. Every table of the results page and its five sources is now also a CSV file

Lu Zhu asked on 14 November for every generated table as a CSV file, named after the script that makes it. Joseph Catanzarite agreed the names and the columns the same day. [`table_csvs.py`](table_csvs.py) reads each table of a registered results page and writes it to `results/tables/`. Each of the six scripts below calls it right after it writes its page.

- **Each name starts with the script's name.** The table's heading follows, in lowercase words joined by underscores. Table 1 of the results page becomes [`build_at_a_glance_language_models.csv`](results/tables/build_at_a_glance_language_models.csv). The name leaves out a leading "Table N.", and several tables under one heading get numbers.
- **A packed cell splits into four columns.** In "**0.58 (0.32 to 0.92)**", 0.58 is the figure, 0.32 to 0.92 its 95% range, and the bold marks it reliable. The CSV gives figure, range low, range high and reliable (yes or no). Bold means reliable on every page that uses it, and a table without bold gets no reliable column. Other cells keep their text, such as "430 of 600" or "yes (p < 0.001)".
- **The CSV keeps the page's figures.** [`table_csvs.py`](table_csvs.py) makes it from the Markdown table, so the two cannot disagree, and its figures carry the page's rounding.
- **Six pages now have CSV files, for 28 tables.** They are [`at_a_glance.md`](results/at_a_glance.md), [`scores_200.md`](results/scores_200.md), [`nimble_scores.md`](results/nimble_scores.md), [`rules_2026_score.md`](results/rules_2026_score.md), [`gemma4_colab_scores.md`](results/gemma4_colab_scores.md) and [`real_mix_scores.md`](results/real_mix_scores.md). The other 31 pages of `results/` hold 96 tables and have no CSV yet (open item 22).
- **A test guards the files.** [`tests/test_table_csvs.py`](../../tests/test_table_csvs.py) fails when a registered page's CSV is missing, out of date or left over from an old table. It also fails when one of the six scripts stops writing its CSV files.

## 13 November 2026

### 38. A runner for Together AI's Tev1 decision models

Joseph Catanzarite approved a Colab run of Together AI's two decision models, Tev1 4B and Tev1 0.8B, on 13 November. Beside them run the Qwen3.5 models that Together AI retrained them from. [`colab/run_tev1.py`](colab/run_tev1.py) scores the prompts, and [`colab/make_tev1_notebook.py`](colab/make_tev1_notebook.py) builds `colab/nfl_tev1_colab.ipynb`. Nothing has run yet.

- **Tev1 is a full retraining, not an add-on.** The repositories `togethercomputer/Tev1-4B-experimental` and `togethercomputer/Tev1-0.8B-experimental` hold complete weights for Qwen3.5-4B and Qwen3.5-0.8B. They hold no helper code and no checksums. The Ollama page of 30 September 2026 calls them adapters, but the repositories' files show otherwise.
- **One method scores all four models.** Each prompt is the chat the Tev1 model cards ask for. It holds their system instruction, then the play, the question and the actions under the letters A, B and C. The runner reads each letter's probability as the first word of the reply and takes the most probable, as Nimble's helper does. It also counts the prompts on which a model's most probable next word is not a letter.
- **The licence of the retrained weights is not final.** The model cards say it "is being finalized", and the Ollama page calls the code MIT. Qwen3.5 is under Apache 2.0. Joseph approved evaluating the models, and the study keeps its own records but no copy of the weights.
- **The runner checks each download before it loads.** It pins each repository's revision. It refuses a download whose files differ from the published list or include any Python file. It also records every file's SHA-256 hash, because the repositories publish none.
- **The run makes 9,024 prompts, the same 2,256 per model as Nimble's.** A pilot, a small trial run of 60 prompts, comes first.

### 37. Nimble beats its base model on the game situation alone, and loses to it with the success probabilities

Joseph Catanzarite ran the Nimble notebook on a Colab L4 card on 13 November. The run used commit 83381ad, and [`colab/run_nimble.py`](colab/run_nimble.py) is the same file at 775f62a. [`colab/score_nimble.py`](colab/score_nimble.py) writes [`results/nimble_scores.md`](results/nimble_scores.md). The run's files are in `results/colab_nimble/`, copied unchanged from its Drive folder. Nimble and its base model, Qwen3.5-9B with the adapter switched off, each scored 2,256 prompts once, and every prompt gave a valid choice.

- **With only the game situation, Nimble gives up less than its base model.** In system B, Nimble gives up 2.26 points (95% range 1.59 to 3.04) and its base model 2.95 (2.18 to 3.79). Paired by play, Nimble minus base is -0.68 (-1.13 to -0.26), with a Holm-adjusted p of 0.002 over the three systems. Neither is reliable in B.
- **With the success probabilities, Nimble gives up more.** In system C, Nimble gives up 1.14 (0.76 to 1.55) and is not reliable. Its base model gives up 0.58 (0.35 to 0.84) and is reliable, with a Holm-adjusted p of 0.008 over the six results. Nimble minus base is +0.56 (0.25 to 0.91), p = 0.002. In system D both give up 0.00.
- **Choosing by probability loses to writing a reply.** Qwen3.5-9B writing text on OpenRouter gives up 0.99 in B with reasoning on and 1.67 with it off. Nimble's 2.26 is worse than both. The methods differ, so this compares two ways of using one base model, not two models.
- **Balanced for order, the picture holds.** Nimble gives up 2.32 in B and 1.30 in C, and its base model 2.53 and 1.04. Re-averaged to the real mix with the between plays, both are reliable in C, at 0.71 and 0.73. Neither is reliable in B, at 1.86 and 1.58.
- **Nimble keeps its choice across orders more often.** It picks the same action in every order on 247 of the 300 plays in B and 233 in C. Its base model does so on 241 and 183. On 92 of the 4,512 prompts two actions tie for the top probability, and every tie goes to the action listed first.
- **Each choice takes about a fifth of a second and very little energy.** The median prompt takes 0.214 seconds for Nimble and 0.230 for its base model. Each decision uses about 0.002 Wh above the card's idle power, against 0.041 Wh for Gemma 4 26B A4B on an A100 (entry 29). In all, the card used about 0.004 Wh per decision for each model, against 0.051 Wh for Gemma 4 26B A4B. The Colab session, model loading included, took 0.66 hours and cost $0.129 at the rate that `colab/nfl_nimble_colab.ipynb` read in its step 1. The card's memory peaked at 18,732 MiB of 23,034.
- **Each prompt ran once, with no seeds.** Each figure has one value per play, where the OpenRouter runs average three seeds. The rows join [`results/all_replies.csv`](results/all_replies.csv) (entry 36), which now holds 72,746 rows from 33 run files.

### 36. Every model reply of the study is now in one CSV file

Lu Zhu asked on 13 November for the raw results of the experiments in one CSV file. [`all_replies/build_all_replies.py`](all_replies/build_all_replies.py) writes [`results/all_replies.csv`](results/all_replies.csv), and [`all_replies/README.md`](all_replies/README.md) says what each column holds. [`results/all_replies_runs.md`](results/all_replies_runs.md) counts each run's rows.

- **The file holds 68,204 rows, one per call, from 24 run files.** Of these, 66,206 are valid replies, from 15 model names. Each row gives the play, its game situation, the model's choice, the win probability it gives up, and the call's tokens, time and cost.
- **Two run files are not read, because later files hold copies of their calls.** The 3,150 calls of `trial.jsonl` are the small models' rows of `trial_200.jsonl` on c01 to c50, with the same timestamps. The 600 calls of `trial_large.jsonl` are rows of `trial_large_200.jsonl` in the same way. Reading both would count 3,750 calls twice, so the build stops if any call appears twice.
- **The build checks itself against the scorers.** The small models' rows on c01 to c50 equal [`results/scored_calls.csv`](results/scored_calls.csv), and the rows behind [`results/scores_200.md`](results/scores_200.md) equal [`results/scored_calls_200.csv`](results/scored_calls_200.csv). Two more runs match their published figures by hand. On Colab, Gemma 4 26B A4B gives up 0.35, 0.31 and 0.00 in systems B, C and D. With the actions reversed on OpenRouter, it gives up 0.24 and 0.22 in B and C.
- **The same model, play, condition and seed can appear in more than one run.** For example, the usual-order run of 11 November repeats calls of the small models' run. A figure must name its runs before it averages rows. Qwen 2.5 7B's OpenRouter rows keep their own run name, because the scores use its Colab run.
- **The file leaves out each reply's reason and full text,** which stay in the run files. It also leaves out the date test, the baselines that use no language model, and Nimble, whose run is not yet scored.

### 35. The program that follows the rules page gives up 0.24 points on the 300 plays of 2026

Joseph chose on 13 November to score the program once on both sets of 2026 plays. They are the 200 test plays and the 100 between plays. [`rules_page/score_rules_2026.py`](rules_page/score_rules_2026.py) holds the scorer, and [`results/rules_2026_score.md`](results/rules_2026_score.md) holds the figures. The scorer went into the repository in commit 74d47fe, before it ran. The result followed in the next commit.

- **On the 200 test plays, the program gives up 0.26 points (95% range 0.09 to 0.51).** It picks nfl4th's best action on 86% of them. On the 100 between plays it gives up 0.21 (0.09 to 0.35) and picks the best on 91%. On all 300 it gives up 0.24 (0.13 to 0.41).
- **The rules held up on 2026.** The 2026 sets hold 100 close, 100 between and 100 clear plays, a different mix from a season's. Weighted to that mix, the 2025 figures predict 0.29 points, and the 2026 plays gave 0.24. On clear plays the program gave up 0.28 in 2026, against 0.46 in 2025.
- **Among the language models scored so far with only the game situation, only Claude Opus 5.5 gives up fewer points on the 200 test plays.** It gives up 0.16, and GPT-5.6 Sol 0.28 (system E). The best small model in system B, Gemma 4 26B A4B, gives up 0.33. The six small non-reasoning models average 2.28. The coaches' real choices give up 0.38 on the 186 plays where their choice was offered, and the trained gradient-boosted trees 0.09. No test of chance compared these figures.
- **Rules 4 and 1 cost the most points.** Rule 4 decides 93 of the 300 plays and gives up 0.31 per play. Rule 1 decides 53 and gives up 0.43 per play. Rules 2 and 5 give up 0.07 and 0.11.
- **The figure shows what a model would score by following every rule exactly.** A model that reads the rules page may misread a rule or ignore one. The pilot, a small trial run with the rules page in the system B prompt, measures how close each model comes to the program's figures.
- **The scorer reads the answer key as the model scorer does.** Always trying for the first down gives up 2.57 on the 200 test plays, the same figure as in [`results/scores_200.md`](results/scores_200.md).
- **No model has read the rules page yet.** Lu Zhu sees the plan first (open item 20).

### 34. Joseph approved a revised rules page, and a test freezes it

[`rules_page/rules_page.txt`](rules_page/rules_page.txt) holds the text, and [`tests/test_nfl_rules_page.py`](../../tests/test_nfl_rules_page.py) pins its SHA-256 hash, a fingerprint of the file's text. The same test pins the program that follows the rules, `rules_choice()` in [`rules_page/rules_evidence.py`](rules_page/rules_evidence.py), so the two cannot drift apart. [`results/rules_evidence.md`](results/rules_evidence.md) holds the figures.

- **Joseph withdrew his approval of the first draft on 13 November.** Rule 4 said that trying was "a close second", which reported how often trying was best, not by how much. Rule 3 said a long field goal "usually misses". The 30% behind that claim was nfl4th's estimated chance that a kick would be good, averaged over plays where teams almost never kicked.
- **Real kicks did better than that estimate.** In 2025, teams tried 48 kicks of 58 to 67 yards, and 28 were good.
- **Each revised rule names one action: the one that gave up the fewest points in its situation in 2025.** Rules 2 to 5 changed. Rules 1 and 6 kept their words, and a last line says that rule 6 comes first. In every situation, the rule's action also gives up the fewest points on 2014 to 2024.
- **The revised rules give up 0.24 points on the 2025 plays and 0.22 on the 35,774 plays of 2014 to 2024.** Only the 2025 plays went into writing them. The first draft gave up 0.27 and 0.25. Season by season, the revised rules give up 0.21 to 0.26.
- **Two exceptions fail on 2014 to 2024, so the rules leave them out.** One is a field goal on 4th and 2 or 3 at the opponent's 11 to 20. It gives up 0.24 on 2025 and 0.23 on 2014 to 2024. The other is a field goal with 11 or more to go at the opponent's 41 to 45. It gives up 0.23 on 2025 but 0.25 on 2014 to 2024. Keeping it would fit the rules to 2025.
- **The seasons 2014 to 2024 stay a check, not a source.** Joseph asked whether NFL rule changes since 2014 make the older seasons misleading. He then agreed to keep them as a check, because nobody wrote the rules from them. The figures show no drift. Nobody checked whether nfl4th's estimates allow for each season's rule changes.
- **No 2026 play has a score yet, and no model has read the rules page.** The program gets its score on the 2026 plays once, after this commit. Lu Zhu sees the plan before any model reads the rules page. At Joseph's request, the note to her gives both figures.

### 33. Two ideas from Joseph, and where each went

The evidence for the first idea is in [`results/rules_evidence.md`](results/rules_evidence.md) (entry 32). The facts about the two models come from their model card and repository, which this repository does not copy. On 12 November Joseph Catanzarite proposed two ideas. The first was to give a small model text on fourth-down logic from before the 2026 season, to see whether its choices improve. The second was to try open-weights models built for decisions.

- **The first idea became the rules page.** Joseph meant the rules to come from NFL play-by-play data, and entry 32 checks them on 2014 to 2025. Kaggle's NFL play-by-play sets, searched on 12 November, cover 2004 to the present, 2009 to 2016 and 2017 to 2024, and the Big Data Bowl adds player tracking. From 2014 on, they hold no play our files lack. Their earlier seasons do not help, because the rules need nfl4th's estimates, and those start in 2014.
- **Nimble is a small add-on to Qwen3.5-9B.** Its model card, read on 12 November, describes Bespoke-Nimble-9B as a LoRA adapter: a small set of added weights trained on top of Qwen3.5-9B. It is under the Apache 2.0 licence and runs with transformers and PEFT. It scores the allowed answer tokens without reasoning, and it takes prompts of up to 8,192 tokens.
- **OpenJev is a server that answers in Jev's format.** Its repository, read on 12 November, says it serves DiffusionGemma 26B-A4B by default. That model has 26 billion weights, of which 4 billion are active, and it runs through vLLM on a card of at least 24 GB.
- **Joseph approved a Colab notebook on 13 November that compares Nimble with Qwen3.5-9B.** In system B, Qwen3.5-9B gives up 0.99 points with reasoning on, at a median of 200 seconds per call (entry 26). With reasoning off it gives up 1.67. Its median call then takes 4.2 seconds over systems B, C and D ([`results/scores_200.md`](results/scores_200.md)).

### 32. The draft rules page holds on the 11 seasons it was not written from

[`rules_page/rules_evidence.py`](rules_page/rules_evidence.py) writes [`results/rules_evidence.md`](results/rules_evidence.md). The rules page is a pilot for system B, drafted on 12 November. It holds six fourth-down rules in words, written from nfl4th's best actions on the 3,355 plays of 2025 that the trained-model baseline learns from. Joseph Catanzarite asked for the rules to come from play-by-play data. On 13 November he chose our own files over Kaggle's play-by-play sets, which hold no play our files lack. So the check uses nfl4th's published estimates for 2014 to 2025 and each season's play-by-play file. No 2026 play is used.

- **The script reproduces the 2025 figures.** It counts the same 3,355 plays and the same plays under each rule. The program that follows the rules gives up 0.27 points, a fixed rule 0.63 and always trying 1.59, as the draft says. The fixed rule tries only on 4th and 1, kicks a field goal at the opponent's 40 or closer, and punts elsewhere.
- **On 2014 to 2024, the program gives up 0.25 points.** Those 35,774 plays were not used to write the rules. Season by season, it gives up 0.22 to 0.29. The fixed rule gives up 0.56 and always trying 1.54. So the in-sample 0.27 overstates the rules only a little.
- **Each rule's claim holds season by season.** On 4th and 1, trying is best on 93% to 97% of plays in every season. On a team's own side with 4 or more to go, punting is best on 78% to 85%. At the opponent's 40 or closer with 4 or more to go, the field goal is best on 67% to 78%.
- **One claim is stronger than 2025 showed, and one rests on few plays.** From the opponent's 41 to 50 with 11 or more to go, punting is best on 83% of the earlier plays, against 71% in 2025. Only 76 plays in the 11 seasons have a team trailing by 9 or more in the last five minutes.
- **These are nfl4th's verdicts.** One model judged every season, so the check shows that the rules match nfl4th on far more plays. It says nothing about what coaches chose. The test on the 200 plays of 2026 happens once, after Joseph approves the rules page.

### 31. The between plays, and each model's score re-averaged to real 2026 games

`cases_between/` holds 100 between plays, and [`real_mix/score_real_mix.py`](real_mix/score_real_mix.py) writes [`results/real_mix_scores.md`](results/real_mix_scores.md). On 13 November Joseph Catanzarite concluded that the study design should not have left out the plays between close and clear. Real 2026 games not nearly decided hold 1,542 fourth downs: 851 close, 538 between and 153 clear. The 200 test plays hold 100 close and 100 clear. So a plain average gives clear plays half the weight, against 10% in real games, and gives between plays none.

- **The between plays follow the rules of the 200.** `cases/build_cases.py --plays between` draws 50 plays with two actions and 50 with three, with IDs b01 to b100. Of the 538 between plays, 504 are eligible. The 100 come from 68 games, and 55 of those games also give plays to the 200. The 50-play and 200-play files rebuild byte for byte.
- **Four models answered them.** Joseph chose Gemma 3 4B, Llama 3.1 8B, Ministral 8B and Gemma 4 26B A4B. He left out Llama 3.2 3B and Command R7B, which score close to always trying for a first down. Llama 3.2 3B's host had also refused most calls in 3 of 5 earlier runs. Their 200-play figures stay.
- **The runs.** Each model answered systems B, C and D with seeds 1 to 3, in every order the balanced figures need (entry 23). That made 9,000 calls, of which 8,954 gave valid replies; Llama 3.1 8B gave 45 of the 46 invalid ones. The runs took 58 minutes and cost $0.72, by the account's usage before and after.
- **Earlier runs' timestamps set the time estimate.** Gemma 4 26B A4B answered 1,200 calls in 47 minutes on 12 November. Llama 3.2 3B answered 31 calls a minute in one run of 11 November. In both runs of 12 November its host refused most calls, and it answered only 4 to 6 a minute. So its 2,250 calls would take from about 1.25 to 9.5 hours. That is one reason Joseph left it out, and it did not run.
- **How the figures are re-averaged.** A group is one kind of play with two or three actions. Each group's real count comes from the builders' records, not from typed numbers. A figure weights each group's mean by its real count. The ranges redraw the games of both sets together.
- **Over close and clear plays, every small model gives up less.** Ministral 8B in B gives up 2.54 points plain and 1.13 re-averaged. 26 of the 40 results are reliable before Holm, against 14 plain. Weighting by the number of actions as well as the kind moves a figure by up to 0.24 points: the Qwen3.5-9B control in B gives up 1.28, against 1.04 by kind alone.
- **The between plays raise the small models' figures again.** On the between plays alone in system B, Gemma 3 4B gives up 1.32, Llama 3.1 8B 1.66 and Ministral 8B 1.86. With them, Gemma 3 4B is reliable in no system: it gives up 0.95 in B, 0.96 in C and 0.95 in D. The four models keep 6 of their 12 reliable results, against 9 over close and clear alone.
- **Gemma 4 26B A4B stays reliable with the between plays.** It gives up 0.30 points in B, 0.23 in C and 0.00 in D. On the between plays alone it gives up 0.25 in B.
- **Balanced for order and re-averaged with the between plays, Ministral 8B is reliable in system C.** It gives up 0.55 (0.47 to 0.63). On the equal split it gave up 0.88 (0.62 to 1.19), which is why finding B failed (entry 26). Two cautions apply. The Holm adjustment waits for open item 11. And the re-averaging was chosen after the 200-play results were known.

## 12 November 2026

### 30. On the models still in the study, the larger judge is the more accurate

Joseph Catanzarite labeled judge sheet 3 on 12 November ([`hand_labels.json`](hand_labels.json)). `judge/weaker_judge_sheet.py --score` writes [`results/weaker_judge_sheet_3_scores.md`](results/weaker_judge_sheet_3_scores.md). Llama 3.2 1B left the study's figures (entries 16 and 27), so the scores leave its reasons out.

- **Llama 3.2 1B's reasons took 43 of the 150 hand labels.** Sheet 3 holds 13 of them, and 8 are among the 9 reasons that only gpt-oss-20b flags. The script that drew sheet 3 took replies from all seven models. Its commit came 11.5 hours after entry 16 took Llama 3.2 1B out of the group averages. Joseph ruled that labeling a cut model's reasons wastes effort, and Terms now holds that rule. He chose not to label replacements, because every unlabeled reason from the models still in the study is one that both judges accept.
- **On the models still in the study, the hand labels side with gpt-oss-120b on 5 of the 6 disagreements.** Those models gave 2,694 valid 50-play replies. The two judges give different yes/no answers on 6 of them, and all 6 have hand labels. With Llama 3.2 1B's reasons, the 18 disagreements split 9 to 9.
- **Sheet 3 holds no failure from the models still in the study.** All 37 of its reasons from those models argue for the choice, by the hand labels. gpt-oss-120b agrees on all 37 and gpt-oss-20b on 36.
- **The two gpt-oss-20b runs differ on 3 reasons of sheet 2.** Both ran at temperature 0. The sheet holds 27 reasons from models still in the study. On them, the run over all replies agrees with the hand labels on 21. The earlier run of entry 4 agrees on 24, as does gpt-oss-120b. On the whole of sheet 2, the earlier run meets the bar of 45 of 50. The run over all replies scores 42 and does not.
- **The larger judge's mistakes fall mostly on Llama 3.2 1B.** Over the 150 hand labels, gpt-oss-120b makes 11 mistakes. In 7 it says a reason argues for the model's choice, but the hand label says it does not. Six of those 7 are Llama 3.2 1B's. A mistake distorts only the share of the model that wrote the reason. The 50-play report pools all seven models, and there the hand labels move the share in system C from 98.8% to 98.5%.

### 29. Gemma 4 26B A4B with 4-bit weights stays reliable on Colab

Joseph ran the notebook of entry 28 on 12 November, on a Colab A100 with 40 GB. He ran the 30-call pilot, then the 1,800 calls, with the community 4-bit weights. Every call gave a valid reply with thinking text. [`colab/score_gemma4_colab.py`](colab/score_gemma4_colab.py) writes [`results/gemma4_colab_scores.md`](results/gemma4_colab_scores.md), and the run's files are in `results/colab_gemma4/`.

- **The 4-bit model is reliable in all three systems, as the 16-bit model was.** It gives up 0.35 points (0.18 to 0.60) in B, 0.31 (0.20 to 0.44) in C and 0.00 in D. On OpenRouter the 16-bit model gave up 0.33, 0.23 and 0.00. After the Holm adjustment over the three systems, each reliable check has p < 0.001.
- **The 4-bit weights change no result beyond luck.** Colab minus OpenRouter, paired by play, is +0.01 in B (p = 0.68) and +0.08 in C (p = 0.37). The two choose the same action on 547 of 599 calls in B, 534 of 600 in C and 599 of 599 in D. At temperature 0.7, two runs on one server also differ on some calls.
- **The small gain from the success probabilities does not repeat.** C minus B is -0.10 on OpenRouter (p = 0.011) and -0.04 on Colab (p = 0.80). Entry 26 found -0.01 with the actions reversed.
- **The run measured every item of the Colab rule.** The 1,800 calls took 20.5 minutes, 16 at a time, with a median of 7.6 seconds per call. Each reply ran at 81 tokens per second after a first token at 0.045 seconds. The card used 92.2 Wh, or 0.051 Wh per valid decision. Above its idle 54.0 W it used 73.8 Wh, or 0.041 Wh per decision. Corrected on 13 November: this bullet first called 0.051 Wh the figure above idle, but it is the card's whole energy per decision. The weights take 17.2 GB. The card's peak of 36.7 GiB is vLLM's reservation, not the model's need.
- **The cost depends on a rate not yet reconciled.** Step 1 held 16.73 compute units per hour, but Joseph read 6.73 in Colab's Resources panel. The session, pilot included, cost $1.80 at the first rate or $0.72 at the second. The calls alone cost $0.57 or $0.23. OpenRouter billed $0.50 for the same 1,800 calls with the 16-bit weights.
- **The monitor's file reached Drive only after the monitor stopped.** Colab's Drive link uploads a file only after the program writing it closes it, and Joseph stopped the monitor by hand. Step 8 now stops it, and step 7 refuses to start while the monitor is not running. The notebook now has fixed cell IDs, so one commit always builds the same file.

### 28. The Colab notebook for Gemma 4 26B A4B

Joseph approved the build on 12 November. [`colab/make_gemma4_notebook.py`](colab/make_gemma4_notebook.py) writes `colab/nfl_gemma4_colab.ipynb`. The notebook serves Gemma 4 26B A4B with vLLM, with thinking on, and runs [`run_trial.py`](run_trial.py) against that server. Gemma 4 26B A4B is the only reasoning model reliable in both B and C, and finding A rests on it.

- **Each of two sets of weights writes its own results file.** The default is a community 4-bit build, `cyankiwi/gemma-4-26B-A4B-it-AWQ-4bit`, at 17.2 GB. It fits the 24 GB limit for a 32 GB MacBook, but its page publishes no accuracy check against the 16-bit model. The other choice is Google's 16-bit weights, `google/gemma-4-26B-A4B-it`, at 51.6 GB. They match the OpenRouter replies but need an 80 GB card. Unsloth's documentation lists Google's quantization-aware 4-bit weights as GGUF files, the format of llama.cpp, and this notebook does not use them.
- **The settings match the OpenRouter run.** The runner sends temperature 0.7, seeds 1 to 3 and at most 16,000 tokens, and the server adds none of the defaults in the download. Google recommends temperature 1.0 for Gemma 4, but the study keeps 0.7 so that the two runs compare.
- **The runner switches thinking on in a new way for a local server.** vLLM does not read OpenRouter's reasoning field. So [`run_trial.py`](run_trial.py) now sends `chat_template_kwargs` with `enable_thinking` to any server other than OpenRouter. Both sets of weights use Google's chat template. The preflight step stops when no reply carries thinking text.
- **Every item of the Colab rule has a source.** [`colab/gpu_monitor.py`](colab/gpu_monitor.py) samples the card's power and memory and the system memory once a second. [`colab/colab_metrics.py`](colab/colab_metrics.py) turns the samples, the records and the server's metrics page into the rule's figures. It subtracts idle power, measured for 60 seconds with the model loaded. The time to first token comes from the server's distribution, not from each call, and the results file says so.
- **A pilot comes first.** Ten plays in the three systems with seed 1 make 30 calls. The full run makes 1,800.

### 27. Llama 3.2 1B gets no new calls

Joseph Catanzarite decided on 12 November 2026 to send Llama 3.2 1B no new calls. Entry 16 took it out of the group averages on 11 November, so its new replies changed no group figure. Three findings say they carry little about the play:

- Its choices follow its random seed rather than the play (entry 11).
- It repeats a rationale from another play on 32.9% of its valid 200-play replies (entry 26).
- In rotation 3 it answered "kick" on 204 calls, all invalid (entry 26).

Its earlier replies stay, and its own figures stay in every per-model table. On 12 November its calls cost about $0.09 of the day's $1.72. The order runs billed $0.02 for its 1,228 calls. The judging cost about $0.07 more, estimated from its share of the judge's tokens, 1.14 million of 19.3 million (5.9%).

[`run_trial.py`](run_trial.py) lists it in `RETIRED`, and a run sends a retired model calls only when `--models` names it. The date test skips it too. [`results/order_balanced_bc.md`](results/order_balanced_bc.md) now gives the five-model row before the six-model row.

### 26. The order test completed, and the 200-play rationales judged

The evidence is in [`results/order_balanced_bc.md`](results/order_balanced_bc.md), which [`position/score_balanced.py`](position/score_balanced.py) writes; in [`results/judge_200_scores.md`](results/judge_200_scores.md), from [`judge/judge_200.py`](judge/judge_200.py); in [`results/latency_200.md`](results/latency_200.md), from [`scores_200/latency_200.py`](scores_200/latency_200.py); and in [`results/repeated_reasons_200.md`](results/repeated_reasons_200.md), from `reasons/repeated.py --plays 200`. The new runs are `results/trial_200_rotation2_bc.jsonl`, `results/trial_200_rotation3_bc.jsonl`, `results/trial_200_position_bc_gemma4.jsonl`, `results/judge_200.jsonl` and `results/weaker_judge_all.jsonl`. Joseph approved each run on 12 November. The runs of that day cost about $1.72 billed, by the key's usage before and after.

- **Balanced for order, the success probabilities still help the small models.** The six models answered B and C in rotations 2 and 3 of the three-action plays: 7,344 calls, $0.22 billed. Each play's figure is the mean of its per-order means (entry 23). C minus B is -0.60 points (95% range -0.90 to -0.30, p < 0.001) for the five models without Llama 3.2 1B. That is the group figure under entry 16; all six give -0.52 (-0.77 to -0.28). The usual order gave -0.68 and the reversed order -0.15, so the reversed test alone overstated the loss. Invalid replies leave the per-order means, so in an order where a model often fails, the other models weigh more.
- **Ministral 8B is not reliable in C once the order is balanced.** It gives up 0.88 points (0.62 to 1.19). Finding B fails on a third check, after the Holm adjustment (entry 19) and the reversed order (entry 15). After Holm over the six models, the success probabilities' gain passes for Ministral 8B (-1.26), Llama 3.1 8B (-0.72) and Command R7B (-0.34).
- **Llama 3.2 1B answers "kick" when the punt is listed first.** In rotation 3 it gave that invalid action on 204 calls: every play in both systems, all with seed 1. Llama 3.2 3B's host refused many calls with HTTP 429, and every refused call was sent again until it was answered.
- **Gemma 4 26B A4B stays reliable in reverse order, so finding A stands.** It gives up 0.24 points (0.15 to 0.34) in B and 0.22 (0.15 to 0.32) in C reversed, against 0.33 and 0.23 in the usual order; all four one-sided p-values are under 0.001. Reversing changes it by -0.10 in B (p = 0.18) and 0.00 in C (p = 0.97). Its small gain from the success probabilities, -0.10 in the usual order, is -0.01 in reverse. The 1,200 calls cost $0.39.
- **Nearly every 200-play rationale argues for the model's own choice.** gpt-oss-120b judged all 25,414 valid replies twice: 50,828 calls, of which 3 came back empty. Each model and system argues for its choice on 98% or more of valid replies, except Llama 3.2 1B in B at 90.5%. A wrong choice is one that gave up win probability, and in every group its rationale argues for it. The shares are 99.3% of 4,610 for the six small non-reasoning models without Llama 3.2 1B and 99.8% of 1,874 for the five reasoning models. The control gives 98.8% of 334, and the two large models 98.5% of 389. The judge reads only the visible rationale, so it does not see a reasoning model's hidden working.
- **The smaller judge agrees with the larger on the 50 plays.** gpt-oss-20b judged all 3,068 valid 50-play replies once. The two judges give the same yes-or-no answer on 3,050. Each flags 29, and 9 are flagged by gpt-oss-20b alone. [`judge/labels_sheet_3.csv`](judge/labels_sheet_3.csv) holds those 9 and 41 that both pass, for Joseph's hand labels (open item 2).
- **Latency, over calls answered at the first attempt.** Ministral 8B in C takes a median of 1.38 seconds and a 90th percentile of 2.05. Qwen3.5-9B with reasoning on takes 200 and 457 seconds in B. Qwen 2.5 7B on Colab takes 0.64 seconds in C.
- **Repeated rationales on the 200 plays.** Llama 3.2 1B repeats a rationale from another play on 32.9% of its valid replies, and on 59.8% with numbers masked. Qwen 2.5 7B does so on 11.4%, and the reasoning models almost never.
- **The split by best action is now scripted.** [`position/score_position.py`](position/score_position.py) writes the table of entry 21 into [`results/position_scores_bc.md`](results/position_scores_bc.md), and the numbers match.

### 25. Risk and reward labels for system G: what the 2025 data say

The evidence is in [`results/risk_label_tables.md`](results/risk_label_tables.md), which [`risk_labels/risk_label_tables.py`](risk_labels/risk_label_tables.py) writes from the 2025 season only. The 200 test plays are all from 2026, so none of them is used. Lu Zhu's system G adds a label of low, medium or high risk for each action to system C, and it is hers to build (entry 24). By 12 November Joseph had suggested a first rule to her: a field goal's risk follows the field position around 40 yards, and a try's risk follows it around 25 yards. On 12 November Joseph sent her this entry's tables in a note. The note also gave his rule for a try's reward and the option of three bins.

- **The field-goal rule fits.** nfl4th's estimated chance that the kick is good falls fastest around 40 yards from the opponent's goal line. It is 66% from 31 to 40 yards out, which means kicks of 48 to 57 yards. It is 30% from 41 to 50 yards out, or kicks of 58 to 67 yards. These are estimates for every play in the band, and on most of those plays nobody kicked. Corrected on 13 November: real 2025 kicks of 58 to 67 yards were good 28 times in 48 (entry 34).
- **Field position hardly changes the chance of a first down.** That chance stays between 37% and 43% in every band of field position. It falls from 67% at 4th and 1 to 15% at 11 yards or more. So a try's risk label should come from yards to go.
- **Field position sets the reward of a try.** Joseph pointed out that a try's gain is roughly the chance of converting times the chance of scoring from the new spot. After a first down, a drive scores 83% of the time from 21 to 30 yards out, but 42% from 61 to 70. At 4th and 2 or 3, the gain is 0.43 at the opponent's 30 and 0.22 at the team's own 30. The cost of failing is 0.20 and 0.40.
- **A simpler option puts the success chances that system C shows into three bins.** Low risk is 67% or more, medium 34% to 66% and high 33% or less, for every action. These labels add no facts to system C, so any gain from them would come from the simpler form alone. That tests Joseph's view, from the team meeting of 11 November, that small models compare numbers poorly.
- **Two cautions apply.** A single label of gain minus cost comes close to nfl4th's verdict, so it would hand over the answer as system D does. The labels also need testing in both action orders, because C's gain over B fell from 0.68 to 0.15 points when the order was reversed (entry 15).

## 11 November 2026

These four entries record what the discussions of 11 November settled. We wrote them on 12 November.

### 24. What the team proposed, and what we took up

- **Louis's framework goes into the paper's methods section.** His pull request #78 proposes eight stages, from building a case to a final pass or fail. It also lists nine kinds of reply failure and six conditions a system must meet. It grades each answer key from A to E by how well someone checked it. On 11 November Joseph decided to use the eight stages and the failure kinds in the paper's methods section. Our scorers stay the code behind the numbers.
- **The framework adds what our measurements lack.** It labels each failed reply by its kind, and it counts a near-tie as agreement. It rescores under both nfl4th sources. Its fifth condition asks the team to fix the set of comparisons before the runs, which covers the gap of entry 19.
- **His evaluation script is out of date.** It reads the 50-play results and passes a model on its average alone. It also types in the model sizes and the old baseline of 2.17 for always trying. Joseph's reply of 11 November asked him to fix these.
- **Lu Zhu's proposal of 11 November is split.** System G adds rule-based risk labels to system C; it and the action-specific expected points are hers to build. The tracking of tokens and cost is ours. Every call records its tokens, and every call since the 50-play trial records its billed cost.
- **Joseph's reply promised Lu two things.** One is latency: the median and the 90th percentile of each call's time, over calls that succeeded on the first attempt. The other is one reasoning model run on Colab.
- **Lu Zhu declined to make the second labels for judge sheet 2.** She does not know enough about football. On 11 November Joseph asked Louis to be the second human scorer (entry 20).

### 23. Balancing the order of the actions: two orders, or three rotations

A figure balanced for order puts each action in each list position equally often, so the pull of a position cancels out. The 98 two-action plays need only the two orders already run, usual and reversed. The 102 three-action plays need three rotations, in which each action comes first once. The rotations are try, field goal, punt; field goal, punt, try; and punt, try, field goal. The reversed order, punt, field goal, try, is not one of them.

- **The job needs two new orders, in systems B and C.** That makes 102 plays × 2 orders × 6 models × 3 seeds × 2 systems: 7,344 calls, about $0.17. The usual-order rerun made 7,200 calls in 38 minutes, so the run should take about 40. The whole job, with prompts, scoring and review, takes 2 to 2.5 hours. Joseph decides whether to run it.
- **A random order per prompt is the wrong tool for evaluation.** Joseph proposed a scrambler that shuffles the actions in each prompt. Balancing does the same job without adding random noise, because every play meets every order equally often.
- **A scrambler could help a deployed system.** It would ask in several orders and take the majority choice. That cancels the pull of a position, at the cost of more calls.

### 22. When the reliable check needs the Holm adjustment, and over which set

When the report reads a 95% range as a verdict, the range works as a test. A range that excludes zero is a test at the 5% level, because a 95% range misses the true value 5% of the time. A range whose upper end lies under the critical value is a test at the 2.5% level. Only the misses above the range count there.

Many tests pass more often by luck. Suppose 10 results each sat exactly at the critical value. Each would pass by luck 2.5% of the time. But at least one of the ten would pass 1 - 0.975^10, or about 22%, of the time.

- **The reliable check needs Holm only for claims that pick models out of the set.** A reader who looks up one model chosen in advance can read its range alone. The Phase 3 report picks from the set twice. Its H1 section lists the reliable models, and finding B rests on the one small non-reasoning model reliable with the success probabilities.
- **The set of 43 is every model in every system it took.** The 7 small non-reasoning models in B, C and D give 21 results. The 5 reasoning models and the Qwen3.5-9B control in B, C and D give 18. The 2 large models in E and F give 4.
- **Finding B changes with either set.** Ministral 8B in system C has a one-sided p-value of 0.0099. Over the 43, thirteen smaller p-values come first, so Holm multiplies it by 30, giving 0.297. Over the 7 small non-reasoning models in system C alone, its p-value is the smallest. So Holm multiplies it by 7, giving 0.069. Both values are above 0.025, so it fails.
- **The set is still Joseph's decision.** We chose both sets after seeing the results, so their adjusted p-values are less firm than those of a set fixed in advance.

### 21. Reversing the order removes the success probabilities' discrimination between plays

This entry splits the runs of entries 15 and 17 by nfl4th's best action. We computed the split in the session of 11 November; [`position/score_position.py`](position/score_position.py) has written it since 12 November (entry 26).

On the 200 plays, trying for a first down is nfl4th's best action on 85, the punt on 62 and the field goal on 53. Among the 3,355 training plays of 2025, trying is best on 1,351, or 40%. So trying is not almost always right, and it is costly when wrong. Always trying gives up 2.57 points per play. Always taking the first action of the reversed order gives up 1.99.

In this table, "try" is the share of the six models' replies that try for a first down. "Gives up" is the win probability given up per reply.

| System | Plays | Usual order | Reversed order |
|---|---|---|---|
| B | 85 where trying is best | try 88%, gives up 0.52 | try 65%, gives up 1.30 |
| B | 115 where another action is best | try 77%, gives up 3.56 | try 49%, gives up 2.24 |
| C | 85 where trying is best | try 79%, gives up 0.81 | try 43%, gives up 2.14 |
| C | 115 where another action is best | try 49%, gives up 2.16 | try 30%, gives up 1.36 |

- **Reversing the order makes the models try for a first down less often.** Command R7B is the exception, because it always tries. The fall hurts on the 85 plays where trying is best and helps on the other 115. In B the gain outweighs the loss, for a net change of -0.43 points. In C the two roughly cancel, for +0.10.
- **In the usual order, the success probabilities discriminate between plays.** Adding them cuts trying from 88% to 79% where trying is best, but from 77% to 49% where it is not.
- **In reverse order they do not.** Adding them cuts trying by about the same amount on both kinds of play: from 65% to 43%, and from 49% to 30%. So the gain of entry 15 disappears.

### 20. Every hand-labeled set now names its labeler

Joseph Catanzarite made every hand label so far: judge sheets 1 and 2 and facts sheets 1 and 2, 50 rows each, all committed on 10 November 2026. On 11 November he asked that every hand-labeled set record who labeled it. [`hand_labels.json`](hand_labels.json) now lists each set with its labeler, and [`tests/test_nfl_hand_labels.py`](../../tests/test_nfl_hand_labels.py) fails when a labeled file is missing from that list.

- **The second labels for judge sheet 2 have no labeler yet.** Lu Zhu declined on 11 November, because she does not know enough about football. The blank copy, [`judge/labels_sheet_2_second.csv`](judge/labels_sheet_2_second.csv), waits for another person.

### 19. The Phase 3 results after the Holm adjustment

The evidence is in [`results/scores_200.md`](results/scores_200.md), which [`scores_200/score_200.py`](scores_200/score_200.py) writes. Lu Zhu asked on 11 November whether the 95% ranges of the Phase 3 report are Holm adjusted. They are not. The Phase 2 report applied the adjustment to its differences, but the 200-play scorer reported ranges only, and the Phase 3 report listed this as limit 6. The scorer now gives Holm-adjusted p-values beside each range.

- **Two of the nine changes from the success probabilities no longer pass.** The range of C minus B excludes zero for 9 of the 15 models, and 7 pass after the adjustment over those 15. Gemma 4 26B A4B (-0.10 points, adjusted p = 0.085) and Nemotron 3 Nano 30B A3B (+0.37, adjusted p = 0.123) do not.
- **One of the fourteen reliable results no longer passes.** Of 43 model-and-system cells, 14 have their whole range under the critical value, and 13 pass after the adjustment over all 43. Ministral 8B in system C does not (0.58, range 0.32 to 0.92, adjusted p = 0.297). Phase 2 never adjusted the reliable test, so this part of the rule is new.
- **The H1 result stands.** Gemma 4 26B A4B in system C stays reliable after the adjustment.
- **The order test already used the rule.** Entries 15 and 17 give Holm-adjusted p-values for the 12 single-model tests.

### 18. With no data, the game redraws now say so

Joseph asked on 11 November that the game-redraw functions in [`ml_baseline/ml_baseline.py`](ml_baseline/ml_baseline.py) fail gracefully on an empty list of results. Checking them showed a worse fault than a crash.

- **Before the fix, no data could read as a significant result.** With no values, `game_p` returned 0.0, which the tables print as "p < 0.001". `game_range` returned "not a number" (NaN) for the mean and the 95% range, with warnings.
- **Mismatched lists were cut short without a word.** When the list of values and the list of games had different lengths, the extra values were dropped.
- **The fix makes the tables say there is no data.** With no values, the mean, the range and the p-value are NaN, and the tables print "no valid replies" and "no p-value". The Holm adjustment leaves out a test with no data. Mismatched lists now stop with an error that gives both lengths.
- **No result changes.** Every model has valid replies on all 200 plays, so no committed result reached the empty case. All four scripts that use these functions were rerun, and every number in their results files is unchanged. Three table descriptions in the order-test files now name the measure, win probability given up.

### 17. The date check: the usual order reproduces, so the order effect stands

The evidence is in [`results/position_date_check.md`](results/position_date_check.md), which [`position/score_position.py`](position/score_position.py) writes from `results/trial_200_usual_rerun_bc.jsonl`. The six models answered systems B and C again in the usual order on 11 November, the day of the reversed run: 7,200 calls, $0.17 billed. The earlier usual-order runs were made on 8 to 10 November.

- **The usual order reproduces.** Today's usual order minus the earlier one is -0.02 points (95% range -0.07 to 0.03) in B and -0.01 (-0.04 to 0.02) in C, for the six models. On the same play, system and seed, each model made the same choice on 92% to 99% of its replies.
- **Run on the same day, the order still matters in B and not on average in C.** Reversed minus today's usual order is -0.41 (-0.71 to -0.14), p = 0.002, in B and +0.11 (-0.17 to 0.38), p = 0.46, in C. So the change of entry 15 comes from the order, not from the date.
- **The success probabilities' gain reproduces in the usual order and mostly goes in reverse.** C minus B is -0.68 in the earlier usual order, -0.67 today and -0.15 (-0.37 to 0.07) in reverse order.
- The p-values here and in [`results/position_scores_bc.md`](results/position_scores_bc.md) come from the same 10,000 game redraws as the 95% ranges (`game_p` in [`ml_baseline/ml_baseline.py`](ml_baseline/ml_baseline.py)). Llama 3.2 1B's B figure moved most between the dates, by -0.28 points; it is out of the group averages (entry 16).

### 16. Llama 3.2 1B leaves the group averages

Joseph Catanzarite decided on 11 November 2026 to leave Llama 3.2 1B out of the group averages, because its choices follow its random seed rather than the play (entry 11). Its own figures stay in every per-model table. [`results/scores_200.md`](results/scores_200.md) and both position-test files now give the group rows without it beside the rows with it, which the Phase 3 report quotes.

| Average of the small non-reasoning models, win probability given up per valid reply | With Llama 3.2 1B (seven models) | Without it (six models) |
|---|---|---|
| System B | 2.32 | 2.28 |
| System C | 1.52 | 1.38 |
| System D | 1.77 | 1.62 |

Leaving it out changes no conclusion of entries 13 and 15. In the position tests, reversed minus usual becomes -0.40 (95% range -0.68 to -0.14) in B, against -0.43 with it; +0.20 (-0.08 to +0.47) in C, against +0.10; and -0.26 (-0.47 to -0.06) in D, against -0.35. C minus B becomes -0.76 (-1.11 to -0.42) in the usual order and -0.15 (-0.41 to +0.10) in reverse order.

### 15. Systems B and C with the actions reversed: the success probabilities' gain mostly goes

The evidence is in [`results/position_scores_bc.md`](results/position_scores_bc.md), which [`position/score_position.py`](position/score_position.py) writes from `results/trial_200_position_bc.jsonl`. The reversed prompts are in [`position/cases_reordered.json`](position/cases_reordered.json), written by [`position/make_reordered.py`](position/make_reordered.py), which now also reverses system C's two success probabilities, so the field goal's chance comes first. The system B and D prompts in that file are unchanged, and the system D results of entry 13 reproduce exactly.

The six small non-reasoning models that OpenRouter still serves answered systems B and C again with the actions in reverse order: 7,200 calls, $0.18 billed. The rule fixed before the results was that the order matters in a system when the six models' paired difference, reversed minus usual, has a 95% range that excludes zero.

- **By that rule, the order matters in B and not in C.** In B, reversing lowered the win probability given up by 0.43 points (95% range 0.17 to 0.72). In C the change was 0.10 points (-0.19 to 0.38). In C, though, the models moved in opposite directions: Llama 3.2 3B gave up 0.73 less, while Command R7B, Llama 3.1 8B and Ministral 8B gave up 0.54 to 0.79 more.
- **The success probabilities' gain mostly goes in reverse order.** This comparison and the next were read after the results were seen. Across the six models, C minus B is -0.68 points (-0.96 to -0.41) in the usual order and -0.15 (-0.37 to 0.07) in reverse order. Ministral 8B's gain falls from 1.96 points to 0.04, and the gains of Llama 3.1 8B (0.99) and Command R7B (0.66) fall to none. Gemma 3 4B is the exception: it gains 0.61 points in reverse order and none in the usual order.
- **Ministral 8B is not reliable in C in reverse order.** It gives up 1.13 (0.78 to 1.49), against 0.58 (0.32 to 0.92) in the usual order. No small non-reasoning model is reliable in B or C in reverse order.
- **The misses follow the action for some models and the position for others, and the split differs by system.** In B, Llama 3.1 8B (85% of its misses) and Llama 3.2 1B (79%) mostly pick the action listed first; the other four mostly still try for a first down, as in D. In C, Ministral 8B (96%), Llama 3.1 8B (95%), Llama 3.2 1B (78%) and Gemma 3 4B (66%) mostly pick the action listed first, Llama 3.2 3B splits (52% try for a first down, 43% pick the first-listed action), and only Command R7B (100%) still tries for a first down.
- **For the reports and the paper:** the Phase 3 report says the success probabilities help the small non-reasoning models and make Ministral 8B reliable. Both hold only in the order the prompts used. The reasoning models and the large models did not take this test. Gemma 4 26B A4B, on which Finding A rests, would cost about $0.39 to test in B and C, and all five reasoning models and the control about $2.29, from their billed costs on the usual order.
- With six models and two systems, some per-model ranges will exclude zero by chance (the report's Limit 6).

### 14. Checks of the rationales: two paused, one done on 50 plays, one dropped

Each check asks whether a model's rationale supports its decision. All four were proposed early on 10 November, before the team turned to Ian's scope directive of 9 November. The decisions are Joseph Catanzarite's, of 10 November 2026.

- **Structured claims: paused.** The reply form would ask the model to list the claims behind its rationale, each tied to one line of the prompt, as in the oil-well study's claims checks. A claim might read `{"claim": "We trail by 7 points", "uses": "score"}`. A program could then check every claim against the prompt, and a claim tied to no line would count as unsupported. On the 50 plays, the estimate was under $0.10 for the seven small non-reasoning models and about $4 more for the two large models. The risk is that a new reply form changes the decisions, as the reason-first rerun showed, and Llama 3.2 1B may break the format. It waits, with the change-the-situation test, until the work due on 19 November is done.
- **Change the situation: paused.** The test changes one fact on each play, such as the score, so that nfl4th's best action changes. The models then answer again, and the test asks whether the decision and the rationale change sensibly. Each changed play needs new win probabilities from nfl4th. On 50 plays, the estimate was about a day of work, under $1 for the seven small non-reasoning models and about $4 more for the two large models. It waits on the same terms as structured claims.
- **Repeated rationales: done on 50 plays.** A rationale that appears word for word on different plays cannot be about any one play. On the 50 plays, 64 of Llama 3.2 1B's 374 valid replies repeat a rationale it gave on another play. Llama 3.1 8B, Ministral 8B and both large models repeat none. The count is in [`results/repeated_reasons.md`](results/repeated_reasons.md), written by [`reasons/repeated.py`](reasons/repeated.py), and in appendix A.5 of the Phase 2 report. Extending it to the 200-play replies and the reasoning models costs nothing and is open.
- **A similarity measure: dropped.** It would score how close each rationale's wording is to a statement of each action. The natural-language inference model, a small model that decides whether one text implies another, is the stronger method of this kind. It agreed with the hand labels on 37 and 40 of 50, under the pass mark of 45, so the similarity measure would very likely fail too.

### 13. The position test: both causes are real, and they differ by model

The evidence is in [`results/position_scores.md`](results/position_scores.md), which [`position/score_position.py`](position/score_position.py) writes. The reversed prompts are in [`position/cases_reordered.json`](position/cases_reordered.json), written by [`position/make_reordered.py`](position/make_reordered.py).

The six small non-reasoning models that OpenRouter still serves answered system D again, with the actions in reverse order. Trying for a first down was now listed last. The rule for reading the result was fixed before it arrived. If the misses now picked whichever action came first, the lean followed the position. If they still tried for a first down, it followed the action.

| What the misses do with trying for a first down listed last | Models, with their misses that do it |
|---|---|
| Still try for a first down: the lean follows the action | Command R7B (344 of 344), Ministral 8B (35 of 37), Llama 3.2 3B (156 of 193), Gemma 3 4B (155 of 234) |
| Pick the action now listed first: the lean follows the position | Llama 3.1 8B (206 of 225), Llama 3.2 1B (184 of 241); Llama 3.2 1B follows its seed (entry 11), so its count may reflect that habit rather than a lean |

- **The order changes the score.** Across the six models, the win probability given up fell from 1.79 to 1.45 points. Paired by play, the change is 0.35 points, with a 95% range of 0.13 to 0.59. It fell for four models, rose for Gemma 3 4B (1.09 to 1.41), and barely moved for Command R7B (2.53 to 2.56).
- **For the reports:** every prompt in the study lists the actions in one fixed order. So the small non-reasoning models' figures in all three systems may depend partly on that order. The reasoning models show no lean in D, so the order matters less for them.
- Qwen 2.5 7B is not in the test, because OpenRouter no longer serves it. The 3,600 calls cost $0.09.

### 12. No model knows a 2026 game's score

The evidence is in [`results/date_test.md`](results/date_test.md) and `results/date_test.jsonl`, which [`dates/date_test.py`](dates/date_test.py) writes.

Each model was asked the final score of 5 games from week 1 of the 2026 season. To check that the question works, each was also asked 4 control games. These were 3 games from week 1 of 2025 and the Super Bowl of February 2026. Qwen 2.5 7B was left out, because OpenRouter no longer serves it.

- **No model named both scores of any 2026 game.**
- **The question can detect knowledge.** Claude Opus 5.5 named 3 of the 4 control scores exactly, and GPT-5.6 Sol 2 of 4. Neither knew the February 2026 Super Bowl.
- **The small models gave no score for any game,** the 2025 ones included. Most answered null for both scores. Another 17 replies declined outside the requested form: 13 in prose, often saying the game had not yet happened, and 4 as a bare null. So for them the test shows only that they do not recall recent games, not why.
- The 126 calls cost $0.05.

### 11. Run-to-run agreement, and a model that follows its seed

The figures are in the "Each model" table of [`results/scores_200.md`](results/scores_200.md). They count the pairs of runs on one play, both valid, that chose the same action.

- Most models agree with themselves on 74% to 100% of such pairs. Exceptions: Llama 3.2 3B in C (59%) and gpt-oss-20b in B (67%).
- **Llama 3.2 1B follows its random seed, not the play.** Its runs agree on 12% of pairs in B, 49% in C and 39% in D. In run 1 it tries for a first down on all 597 of its valid replies, across the three systems. In run 2 most of its replies are invalid. In run 3 it mostly kicks or punts. Its figures therefore measure that habit, not judgment. Every report that shows Llama 3.2 1B should say so.

### 10. Ian's required measurements, filled in

Ian's directive lists required measurements for every system. Three were missing for some models, and two figures needed redrawing:

1. **Size, active parameters, quantization and licence** now cover all 14 models ([`results/model_facts.md`](results/model_facts.md), written by [`models/model_facts.py`](models/model_facts.py) from [`models/model_facts.json`](models/model_facts.json)). Three reasoning models are mixtures of experts, which use only part of their weights for each token. Gemma 4 26B A4B uses 3.8 of its 25.8 billion parameters. The model gpt-oss-20b uses 3.6 of 20.9 billion, and Nemotron 3 Nano 3.5 of 31.6 billion. All five reasoning models have open weights.
2. **Input, output and total tokens per decision** are in the cost table of [`results/scores_200.md`](results/scores_200.md). Each model's own tokenizer counts them.
3. **Run-to-run agreement** is in the "Each model" table (entry 11).
4. **Figures 4 and 5,** quality against size and quality against cost, are in `figures/`, drawn by [`figures/make_figures_200.py`](figures/make_figures_200.py). Each marks the critical value and the gradient-boosted trees. Figure 5 leaves out Qwen 2.5 7B, whose Colab run had no bill.

### 1. Every system scored on the 200 plays

The evidence is in [`results/scores_200.md`](results/scores_200.md) and [`results/scored_calls_200.csv`](results/scored_calls_200.csv), which [`scores_200/score_200.py`](scores_200/score_200.py) writes.

The 200 plays in `cases_200/` hold the 50 study plays unchanged as c01 to c50, plus 150 new ones. Half are close and half clear, and they come from 93 games. Every model answered each play three times in each of its systems.

| System | Who decides | Win probability given up per play (lowest and highest model) |
|---|---|---|
| A | nfl4th alone | 0.00 |
| B | Seven small non-reasoning models | 2.32 (1.57 to 2.60) |
| C | Seven small non-reasoning models | 1.52 (0.58 to 2.46) |
| D | Seven small non-reasoning models | 1.77 (0.23 to 2.67) |
| B | Five small reasoning models | 1.26 (0.33 to 2.08) |
| C | Five small reasoning models | 0.87 (0.23 to 1.36) |
| D | Five small reasoning models | 0.00 (0.00 to 0.00) |
| E | Claude Opus 5.5, GPT-5.6 Sol | 0.16, 0.28 |
| F | Claude Opus 5.5, GPT-5.6 Sol | 0.21, 0.27 |
| None | Gradient-boosted trees (entry 2) | 0.09 with B's inputs, 0.08 with C's |
| None | The coaches' real choices, on 186 plays | 0.38 |

Findings:

1. **B against C is the directive's primary comparison.** The two success chances help 8 of the 13 small models. For those 8, the 95% range of the change excludes zero. They raise it for Nemotron 3 Nano (0.37 points). For the other 4 the range includes zero, and so it does for both large models in F against E.
2. **Few small non-reasoning models are reliable.** Only Ministral 8B is, in C (0.58) and in D (0.23).
3. **Reasoning models do better.** In D, four of the five always pick nfl4th's best action. Qwen3.5-9B misses on 2 of 600 replies. Gemma 4 26B A4B is reliable even in B (0.33) and in C (0.23).
4. **Reasoning helps Qwen3.5-9B mainly without numbers.** Switched on, it gives up 0.99 in B, against 1.67 with reasoning off. In C the two are equal (0.73 and 0.74).
5. **The large models are reliable but do worse than on the 50 plays.** On the 50 plays they gave up 0.10 to 0.17.
6. **The cost per 1,000 calls rises with the kind of model.** It is $0.01 to $0.04 for the small non-reasoning models and $0.10 to $0.80 for the reasoning models. GPT-5.6 Sol costs $2.98, and Claude Opus 5.5 costs $7.76.

**Check:** on c01 to c50, these files reproduce every number of the Phase 2 report's Table 1. Qwen 2.5 7B's replies on the 200 plays come from the Colab run (entry 3).

### 2. A trained model as a baseline

The evidence is in `ml_baseline/` and [`results/ml_baseline_scores.md`](results/ml_baseline_scores.md).

Joseph Catanzarite designed it, and logistic regression and gradient-boosted trees were trained. Each takes system B's five inputs, or C's seven, and no win probability. A training play's label is nfl4th's best action. Each play is weighted by its gap: the win probability given up by the second-best action. Training uses the 3,355 fourth downs of 2025 that are not nearly decided, from 285 games. Five-fold cross-validation chose the settings and kept each game in one fold.

- **Result:** the trees give up 0.09 with B's inputs and 0.08 with C's. That is less than either large model on the same 200 plays. Logistic regression gives up 0.42 and 0.34.
- **Size and speed:** the trees hold 4,500 to 15,000 learned numbers. They decide the 200 plays in under 40 milliseconds on a laptop processor.
- **Caveat:** the trees learned from nfl4th's own answers, and the score measures agreement with nfl4th. That gives them an advantage the language models lack. State this wherever the result appears.
- **Floor:** nfl4th uses five inputs that no model sees. The scope's Appendix B found that hiding them costs at most 0.08 points per play on average. The trees reach that floor.
- **For the hypotheses:** this tests H3 directly. For H1 it gives a point of comparison, not a test, because H1 compares language models. It shows that the decision itself needs no language model. A language model would have to earn its place another way, for example by explaining the decision.
- **The weights help the trees.** Without them, the trees give up 0.12 with B's inputs and 0.17 with C's.
- **Unequal action counts need no correction.** Joseph Catanzarite asked whether a method such as SMOTE should balance the training set. SMOTE adds invented plays of the rarer action, each blended from two real plays. The recommendation was no, for three reasons:
  1. The counts are only mildly unequal. Of the 3,355 training plays, the best action is to try for a first down on 1,351. It is to punt on 1,217 and to kick on 787.
  2. The mistakes do not fall on the rarest action ("Counts for the study log" in [`results/scores_200.md`](results/scores_200.md)). On the 200 plays, the trees with C's inputs miss 4 of the 53 field-goal plays. They miss 2 of the 62 punt plays and 15 of the 85 plays where trying is best. They already choose the field goal on 62 plays, where nfl4th chooses it on 53.
  3. An invented play has no nfl4th win probability. So it has no true label and no gap to weight it by. A blend of plays at a team's own 40 and the opponent's 35 can easily carry the wrong label.

### 3. Qwen 2.5 7B moved to Colab

The evidence is in `colab/`, `results/trial_200_qwen_colab.jsonl` and [`results/qwen_servers.md`](results/qwen_servers.md).

OpenRouter stopped serving Qwen 2.5 7B on 10 November 2026, after 1,259 of its 1,800 calls. The other 541 got HTTP 404. The Colab notebook ran all 1,800 calls on vLLM, an open-source server for language models, with the published weights. It ran on an A100, though the plan named an L4. It used commit d6583b6 and the same prompts, temperature (0.7) and seeds. All 1,800 replies were valid, at 0.7 seconds per call.

On the 1,259 calls both servers answered, the decision is the same on 92%. Two runs on Colab agree just as often (92%), and two runs on OpenRouter agree on 96%. Colab's replies give up 0.13 points more (95% range 0.03 to 0.26), mostly in C (0.28). Reports must say that the server changed.

### 4. A smaller judge

The evidence is in [`judge/weaker_judge.py`](judge/weaker_judge.py) and [`results/weaker_judge_scores.md`](results/weaker_judge_scores.md).

gpt-oss-20b read the 100 hand-labeled reasons with the large judge's prompt and settings. It agrees with the hand labels on 50 of 50 on sheet 1 and 45 of 50 on sheet 2, the same as gpt-oss-120b. The two judges give the same yes-or-no answer on 94 of the 100. The 200 calls cost $0.004.

Sheet 2 was drawn from the reasons gpt-oss-120b flagged, so this check rarely meets a reason that only gpt-oss-20b misreads. **Open:** before gpt-oss-20b replaces gpt-oss-120b, hand-label a sheet of the reasons it alone flags.

### 5. How spread is shown

Joseph Catanzarite asked whether the group cells of the tables should show bootstrapped 95% ranges, not the lowest and highest model. The recommendation was to keep the lowest and highest model. The two answer different questions:

- The lowest and highest model show how far apart the models are. That spread is what a group cell needs to show.
- A model's 95% range shows how far its own average could move with a different draw of plays. The reports give that range for each model.
- A bootstrap over the seven chosen models would treat them as a random sample of all small models. Seven values also give an unreliable range.

**Changed:** ranges now redraw whole games. Of the 200 plays, 167 share a game with another play. Ian's directive asks the study to account for runs that are not independent, and it cites Brill, Yurko and Wyner (2026) on dependence among plays. The Phase 2 report's ranges redrew single plays, so they may be too narrow.

### 6. System D's lean toward trying for a first down

In system D, the prompt shows the win probability after each action, so the best action is the one with the largest number. The small non-reasoning models still choose to try for a first down when another action has the larger number.

| What is counted (seven small non-reasoning models, system D) | 50 study plays | 200 plays |
|---|---|---|
| Valid replies | 1,041 | 4,158 |
| Replies that miss nfl4th's best action | 451 | 1,844 |
| Of those, replies that try for a first down | 416 | 1,705 |

The counts come from the section "Counts for the study log" in [`results/scores_200.md`](results/scores_200.md). Trying for a first down is nfl4th's best action on 85 of the 200 plays. It is also listed first on all 200 plays, so the lean may be toward whichever action comes first. Entry 13 gives the position test, which reorders the actions to tell the two causes apart. The reasoning models show no lean in D: 2,995 of their 2,997 valid replies pick nfl4th's best action.

### 7. Weight-space programming: future work

A blog post of 2 November 2026 by four MIT CSAIL researchers (Takehi, Teoh, Zhang and Khattab) describes it. A large model reads a smaller model's weights and edits them directly to meet a plain-language goal, with no gradient training. Source: https://rikiyat.github.io/blog/weight-space-programming/

- **Headline:** GPT-6 Astra edited 131,072 weights of Qwen3.5-0.8B, about 0.016% of them. The model's score on the MATH-500 problems rose from 7.9% to 48.1%. Astra had a budget of 50 rounds, in each of which the model answered up to 512 practice problems; after 25 rounds the score was 14.1%.
- **Limit:** it failed on Gemma 3 270M. The authors conclude it "could remove an obstacle that hid an ability, but it could not add an ability the model lacked."
- **Editor:** only GPT-6 Astra was tested as the editor. The authors call it "a general-purpose frontier model, used as it is". They released their setup, which ran the editor through a coding tool with a Python sandbox and no graphics processor. Nobody tested Claude as the editor.
- **Status:** it is a blog post from one team, with no paper. No experiment edited a judge or a classifier.
- **Decision:** mention it as future work in the paper, not before 26 November. Entry 6 is the closest fit in this study, if the lean hides an ability the models have.

### 8. Training dates and contamination

Ian asks the study to confirm each model's training dates. He notes that a date alone does not prove a model never saw the data. The 2026 season opened on 9 September 2026.

| Model | Date | Source |
|---|---|---|
| GPT-5.6 Sol | training cutoff 16 February 2026 | OpenRouter |
| Claude Opus 5.5 | training cutoff June 2026; listed 22 September 2026 | Anthropic; OpenRouter |
| Qwen3.5-9B | listed 10 March 2026 | OpenRouter |
| Gemma 4 26B A4B | listed 3 April 2026 | OpenRouter |
| Granite 4.2 8B | listed 31 August 2026 | OpenRouter |
| gpt-oss-20b | listed 5 August 2025 | OpenRouter |
| Nemotron 3 Nano 30B A3B | listed 14 December 2025 | OpenRouter |

Entry 12 gives the direct test, which asked each model for a 2026 game's final score.

### 9. What the runs cost, and what is planned

The 200-play files record these billed costs: $0.20 for the small non-reasoning models, $2.89 for the reasoning models and $12.88 for the two large models. The first figure leaves out Qwen 2.5 7B's OpenRouter calls, and the last includes the large models' first 50 plays ([`results/scores_200.md`](results/scores_200.md)). The large judge's run on the 50 plays came to about $0.55 at the November 2026 list price. The smaller judge's check cost $0.004.

| Planned run | Estimate |
|---|---|
| Judge the rationales of all 200-play replies, twice, with gpt-oss-120b | about $5 |
| Position test for system D, six small models on OpenRouter | about $0.10 |
| Direct training-date test | under $0.10 |
| Reasoning models on all 1,847 plays of 2026 | about $24 |
| Large models on all 1,847 plays | about $121; not recommended, because their ranges already lie far under 1.0 |

## Open items (listed 13 November 2026, updated 22 November)

1. Done on 12 November: the 200-play rationales are judged (entry 26).
2. Done on 12 November: sheet 3 is labeled and scored (entry 30). Joseph decided on 13 November that gpt-oss-120b stays the judge, as the evidence of entry 30 supports. He also decided that the bar of 45 of 50 stays as written for sheets 1 and 2 as drawn. The bar first appears in commit 81d8ca4 of 9 November, the commit that also holds sheet 1's labels, so git cannot show that the bar came first.
3. Run one reasoning model on Colab for Ian's hardware figures. Joseph also promised this to Lu Zhu (entry 24). It must record what the Colab rule in Terms lists, energy included. Done on 12 November for Gemma 4 26B A4B with 4-bit weights (entries 28 and 29). On 12 November Joseph read the rate in Colab's Resources panel. On Colab Pro, the A100 with 40 GB costs 6.73 compute units an hour. A unit costs $0.10, so an hour costs about $0.67. On 17 November, at the next A100 session, he read 6.73 again, so the 16.73 of step 1 was wrong (entry 48). Joseph decided on 13 November that the Colab result goes into the paper, due 26 November.
4. Done on 11 November: pull requests #71 to #76 merged the six stacked branches into checkpoint7, from `jcat/nfl-200-plays` to `jcat/nfl-phase3-report`.
5. Open again. On 13 November Joseph accepted the ICLR 2027 workshop as the venue Ian asks for, with the Connecticut Sports Analytics Symposium poster of 22 March 2027 as the backup. On 15 and 16 November his note to Ian compared six conferences, ICLR 2027 workshops among them. It recommends ACL 2027, with FLAIRS-40 as the fallback, and Ian chooses the venue (entry 44). On 16 November Ian narrowed the choice to ACL 2027, KDD 2027 and the EMC2-12 workshop at AAAI-27. The team decides at the 19 November meeting.
6. Done on 13 November: Louis independently made the second labels for judge sheet 2 ([`judge/labels_sheet_2_second.csv`](judge/labels_sheet_2_second.csv); entries 20 and 24). Louis labeled all 50 rows. Entry 41 scored the 27 from models then still in the study. Two more models left on 15 November (entry 43), so [`results/judge_scores.md`](results/judge_scores.md) now scores 16.
7. Done on 11 November with the actions reversed rather than shuffled, so that every prompt changes (entry 15). Done on 12 November for Gemma 4 26B A4B (entry 26). Joseph decided on 12 November to skip it for the other reasoning models and the control, which would have cost about $1.90.
8. Resume structured claims and the change-the-situation test once the work due on 19 November is done (entry 14).
9. Done on 12 November: the repeated-rationale count covers the 200 plays (entry 26). Since 16 November it also covers the between plays and all 300 plays, with the retired models left out (entry 44).
10. Mention weight-space programming as future work in the paper (entry 7). The Phase 3 report already mentions it, after the position test.
11. Done on 15 November, revised on 22 November: the Holm adjustment counts the 34 model+systems of the models still in the study, and every table prints the p-value before the adjustment beside the adjusted one. The test that counts is balanced for order and re-averaged with the between plays (entry 43). System H joined the count on 16 November, making 35 (entry 44), and left it on 22 November with expected points alone, making 34 again and system G's count 10 (entry 64). System G has three counts of its own (entries 47 and 49), and H2's paired comparisons will share one (entry 50).
12. Done on 12 November: the two extra orders ran, and the figures are balanced for order (entry 26).
13. Report latency. The figures are in [`results/latency_200.md`](results/latency_200.md) (entry 26). Joseph decided on 12 November that they go into the next report rather than to Lu Zhu alone. On 13 November he decided that the next report is the paper, due 26 November.
14. Done on 12 November: the split by best action is in [`position/score_position.py`](position/score_position.py) (entry 26).
15. Done on 12 November: the data-leakage safeguards are listed in [`ml_baseline/README.md`](ml_baseline/README.md) (pull request #82).
16. Done on 13 November: 100 between plays ran for four models, and every model's score is re-averaged to the real mix of 2026 plays (entry 31).
17. Done on 13 November: Joseph kept the critical value at 1.0 point for re-averaged figures. Reports give the plain and the re-averaged figures side by side. Over close and clear plays, 26 of the 40 results pass it, against 14 on the equal split (entry 31).
18. Done on 13 November: the draft rules page is checked on 2014 to 2025 (entry 32), and Joseph approved a revised text the same day (entry 34).
19. Done on 13 November: the Colab notebook compared Nimble with Qwen3.5-9B on an L4 card, and both are scored (entry 37).
20. Done on 13 November: the program that follows the rules page gives up 0.24 points on the 300 plays of 2026 (entry 35). Lu Zhu sees the plan before any model reads the rules page. The team note [`rules_page/system_h_2026-11-15.md`](rules_page/system_h_2026-11-15.md), written on 15 November 2026, describes the rules and the planned trial. It replaces the note to Lu Zhu of the same day. Joseph posted its permalink on Teams on 15 November (entry 43).
21. Done on 14 November: the Tev1 notebook ran on a Colab L4, the pilot and then the full run, and [`colab/score_tev1.py`](colab/score_tev1.py) scores it (entry 42).
22. Save the tables of the other 31 results pages as CSV files, once Lu Zhu names the tables the paper needs (entry 39).
23. Done on 17 November: the run of Qwen3.5-9B with reasoning on in every order is scored, and its files are in [`real_mix/score_real_mix.py`](real_mix/score_real_mix.py). Its three rows of Table 4 now rest on every order (entry 51).
24. Run system G on all 300 plays, in every order (entries 44 to 48). Lu Zhu wrote its rules, and its inputs and prompts are built (entry 45). The seven OpenRouter models are done and scored (entry 46), and so is Qwen 2.5 7B on Colab (entry 48). Qwen3.5-9B, with its reasoning on and off, is done and scored too (entry 53), so all ten G rows are in. Done on 20 November: the G files joined the table of all replies and the repeated-reason count (entry 61). G keeps its own page, with three Holm counts of its own (entries 47 and 49), and Table 4 keeps its 35 rows.
25. Done on 17 November for C minus B and D minus B: model by model, in one shared Holm count of 20 (entries 50 and 52). Done on 17 November for a small model in C against a large model in E: an equivalence test of each of the ten models against Claude Opus 5.5 in E (moved to F on 25 November, with E kept as a check; entry 71), with a margin of 0.25 points, in one Holm count of 10 (entry 55).
26. Done on 17 November: the heuristics trials are prepared and run on the eight OpenRouter models, and scored on 19 November (entries 54 and 56).
27. Done on 20 November: the heuristics trials' files joined the table of all replies and the repeated-reason count, with G's (entry 61). All nine models' runs are in: the eight OpenRouter models (entry 56) and Qwen 2.5 7B on Colab (entry 59).
28. Done on 22 November: Qwen3.5-9B with its reasoning on answered B+H and C+H on Colab and was scored with Holm counts of ten (entries 63 and 65). Its files joined the table of all replies and the repeated-reason count. Still open: the paper must state the change of host beside its rows for questions 2 and 5.

## Where earlier decisions are recorded

| Topic | File |
|---|---|
| Scope, terms and run settings | [`scope_nfl_fourth_down_2026-11-07-rev38.md`](scope_nfl_fourth_down_2026-11-07-rev38.md) |
| The 50-play results and the Phase 2 analysis | [`nfl_phase2_report_2026-11-10.md`](nfl_phase2_report_2026-11-10.md) |
| The judge, its rulings and the hand labels | [`judge/README.md`](judge/README.md) |
| The trained-model method | [`ml_baseline/README.md`](ml_baseline/README.md) and the opening comment of [`ml_baseline/ml_baseline.py`](ml_baseline/ml_baseline.py) |
