# Aggregated paired differences

`differences_analysis.csv` has one row per model/play, with B, C and G scenario scores
and `C-B`, `G-B`, `G-C` differences in win-probability percentage points. Negative
differences favor C/G. Scores use the original nfl4th reference and valid replies only.

Current coverage: 3,000 model/play rows across ten models, with 2,997 usable C-B pairs,
2,997 G-B pairs and 3,000 G-C pairs. Three Qwen3.5-9B reasoning-on plays lack a valid
B reply in some required order, leaving their B score and B comparisons blank.

Rebuild from the repository root:

```sh
python3 checkpoint8/differences_analysis.py
```

Input: `checkpoint8/test-results-and-graphs/model_performance.csv`. This file retains
the same call-level scores as the full export, without response text. No raw input is changed.

## Aggregation

1. Apply the same run selection as `graphs.ipynb`: current models, primary runs, Qwen's
   Colab replacement, and no dedicated usual-order rerun. Separate Gemma's 4-bit variant.
2. Retain two-option usual/reversed orders and three-option usual/rotation_2/rotation_3.
   Extra three-option reversals are not part of this balanced calculation.
3. Exclude invalid replies, then average remaining repetitions for each model/play/scenario/order.
4. Average those order means equally. Require at least one valid reply in every required
   order; otherwise leave that scenario's score blank. No matching by seed across scenarios
   is required after averaging repetitions separately.
5. Subtract the scenario averages for each play. A difference is blank if either scenario
   has no usable balanced score. A genuine zero difference is recorded as zero.

These are per-play differences, **not call-level differences**. They are the appropriate
inputs for an equally weighted paired-play analysis; game-clustered resampling can use
`game_id`. No real-game-mix weights, confidence intervals, p-values or Holm adjustments
are applied in this CSV. Matched-pair subsets can differ between the three comparisons.

## Coverage fields

`B_loss_pp`, `C_loss_pp`, `G_loss_pp` are the scenario averages. Each scenario also has:

- `*_complete`: every required order has at least one valid reply.
- `*_valid_orders`: number of orders with a valid reply.
- `*_total_calls`, `*_valid_calls`, `*_invalid_calls`: counts within the selected required
  orders, before dropping incomplete scenario scores. Invalid calls never enter the average.

Models/cases with no complete scenario at all are omitted. This excludes Gemma's
usual-only 4-bit Colab configuration from balanced comparisons. Model size, case type,
action count, game/play IDs, and nfl4th's best action/probability are retained for grouping
and uncertainty analysis. Missing scenario scores are not replaced by penalties or zeros.

The full call export has had the earlier three call-level difference columns removed.
