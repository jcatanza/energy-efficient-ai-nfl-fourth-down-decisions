# Position-bias analysis

## We report position-balanced performance by averaging each play’s results across action orders in which every action occupies each position equally often. This reduces dependence on an arbitrary presentation order; position sensitivity is reported separately.

Open `position_bias.ipynb` and run its four code cells in order. Alternatively copy the
numbered cells from `position_bias.py` into your existing notebook starting at Cell 2.
These cells are self-contained and reload the unfiltered plotting CSV. Your original
`graphs.ipynb` lives in the parent folder. Packages: pandas, numpy, matplotlib.
The bias notebook reads `../model_performance.csv` by locating the repository root, and
all bias CSV/PNG outputs are written into this `position_bias` subfolder.

## Main question and graph

For the SAME action on the SAME play, how much more often does the model choose it
when it is first rather than later? Report the difference in percentage points.
Stable choices of nfl4th's best action yield zero lift, even if that action is naturally
popular. Positive lift indicates first-position preference; negative lift indicates
preference for later positions. All-actions lift is the primary test. Best-action lift
and nonbest-action lift are explanatory secondary views, not separately tested here.
Nonbest refers to nfl4th's reference, not independently verified ground truth.

The first graph has three panels: lift averaged over all offered actions, lift for
nfl4th's best action, and lift averaged over the other actions. Each dot represents
one model/scenario/option-count cell, with a 95% pointwise whole-game bootstrap interval.
These intervals are not simultaneous/multiplicity-adjusted intervals. Consult
`p_holm_approx` in `position_bias.csv` when assessing the primary tests across cells.

## Matching and coverage

The source has 300 distinct plays, but not every model was tested in every order.
Two-action plays require usual and reversed. Three-action plays require usual,
rotation_2, rotation_3: each action appears first once. Reversing three-action plays
is an additional, unbalanced order and is not added to the main lift calculation.

Calls are matched by model, scenario, case, and seed. Each matched seed must have a
valid reply in every required order. Seed effects are averaged within plays, then
plays receive equal weight. Models/plays without required coverage are excluded from
the matched analysis, not assigned zero bias. Large-model E/F runs and some small-model
runs lack the required coverage. The 4-bit Gemma Colab run is kept separate from its API run.
Retired models, the incomplete replaced Qwen API run, and the dedicated usual-order rerun
are excluded. Both the main 200-play and 100-between-play sets are used, without real-mix
weighting. No bootstrap CI represents generalization beyond this selected test design.

Failure rates are reported by order in `position_bias_coverage.csv`. Conditioning on
valid complete sets can select a subset of calls, particularly for unreliable models.
Treat results cautiously if failure rates differ substantially across orders.

## Statistical method

For each matched play/action/seed, subtract its selection rate when later from its
selection rate when first. Average over actions for the primary metric, then over
matched seeds within plays. Bootstrap whole games 10,000 times, retaining all their
plays. Calculate an approximate two-sided null-centered cluster-bootstrap p-value;
Holm-adjust within each exploratory family: the 60 B-D model/scenario/option-count
tests, and the 20 G tests from ten models. G is a separate later experiment, consistent
with checkpoint7's decision to separate G from the original study. The bootstrap runs G
after B-D to preserve B-D's seeded samples. The `test_family` column records the family.
Familywise control is within each family, not across both families together. This is an exploratory
bootstrap test, not an exact randomized experiment or a pre-registered test. The p-value
can be unstable for discrete/degenerate effects and is subject to Monte Carlo error.
Run timing, providers, and service changes remain possible confounders of order effects.

## System G update

The source now contains 22,560 G calls, including failures, from ten models on all 300 plays.
The same complete-valid matched-seed rule is applied to G. Both Qwen3.5-9B reasoning-on/off G runs are now included. The original B-D calls and methods remain unchanged. The new G points
appear in the primary graphs, and G receives its own two-/three-option order-comparison plots.
Its three-option comparison uses the three cyclic orders, because G's reversed files hold
only two-option plays. The point estimates and B-D p-values are not changed merely by adding G.
The new B/C/D reasoning-on coverage adds six B-D comparisons, so its Holm family
now has 60 tests. G has 20. Adjusted p-values may change as each family expands.

## Direct comparison of order names

Cell 4 plots accuracy and decision loss for all orders on matched valid plays/seeds.
For three-action model/scenario cells with any reversed data, it requires all FOUR
orders; otherwise it requires the three cyclic rotations. Consequently these graphs
can have smaller samples than the main bias graph and different coverage across models.
They are descriptive and do not establish a preference for first position by themselves.

## Outputs

- `position_bias.csv`: primary effects, intervals, coverage, approximate raw and Holm p-values.
- `position_bias_per_play.csv`: paired play effects for reproducibility and subgroup analysis.
- `position_bias_coverage.csv`: calls, play counts, and failure rates for every recorded order.
- `position_bias_order_comparison.csv`: matched accuracy and loss by order (Cell 4).
- `position_bias_2_options.png`, `position_bias_3_options.png`: primary graphs (Cell 3).
- `position_bias_orders_<scenario>_<n>.png`: descriptive order comparisons (Cell 4).

Probabilities in the source remain on the 0–1 scale. Selection-rate lifts and accuracy
are converted to percentage points/percent; decision loss already uses percentage points.
