# The trained trees on Table 4's 300 plays

Written by `ml_baseline/score_trees_table4.py`; the method is in that script's opening comment.
Win probability given up is in percentage points per play; 0 means nfl4th's best action.

## What was scored

The gradient-boosted trees of `ml_baseline/ml_baseline.py`, trained on the 2025 fourth downs with the settings that script chooses, now also choose on the 100 between plays of `cases_between/`. Their 400 choices on the 200 test plays (200 for each set of inputs) were first checked against `results/ml_baseline_choices.csv` and match it one by one, so the figures below come from the same trees.

## Settings chosen on 2025

| Inputs | Settings |
|---|---|
| System B inputs | max_leaf_nodes = 3, learning_rate = 0.1, max_iter = 1000 |
| System C inputs | max_leaf_nodes = 3, learning_rate = 0.1, max_iter = 300 |

## The figures

| Inputs | Benchmark | Plain mean, 200 test plays | Plain mean, 100 between plays | Re-averaged, close and clear (95% range) | Re-averaged with between plays (95% range) | Whole range under 1.0 | Best action chosen, between plays | Best action chosen, 300 plays |
|---|---|---|---|---|---|---|---|---|
| System B inputs | Gradient-boosted trees | 0.09 | 0.07 | 0.09 (0.06 to 0.13) | 0.07 (0.04 to 0.11) | yes | 98% | 92% |
| System C inputs | Gradient-boosted trees | 0.08 | 0.09 | 0.11 (0.06 to 0.16) | 0.09 (0.05 to 0.14) | yes | 97% | 92% |
| Game situation | System H (the six heuristics) | 0.26 | 0.21 | 0.22 (0.11 to 0.36) | 0.22 (0.13 to 0.32) | yes | - | - |

Each re-averaged figure counts each group of plays as often as in real 2026 games, from the builders' records, as Table 4 does. Each 95% range redraws whole games 10,000 times, with the seed of `ml_baseline/`, and no redraw left a group empty. The plain mean on the 200 test plays repeats `results/ml_baseline_scores.md`. System H's re-averaged figure with the between plays is its Table 4 figure.

The trees are a benchmark. They learn nfl4th's best actions and are scored against nfl4th's estimates, so their figure is partly circular. They join no Holm count: Table 4's count keeps its 34 model+systems, and no verdict in it changes. "Whole range under 1.0" says only whether the 95% range lies under the critical value of 1.0 point; it is not a test.

System H, also a benchmark, is shown in Table 4 for reference, with no test, and stays out of its Holm count (Joseph Catanzarite, 22 November 2026; it counted from 16 to 22 November). If the trees' two rows joined the count, Holm would count 36 tests, and of Table 4's 34 verdicts none would change. The check rebuilds Table 4's rows with their unrounded p-values (`holm_check` in the script).

## Versions

scikit-learn 1.9.1, numpy 2.5.4, pandas 3.1.1. Seed 20261111.
