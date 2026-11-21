# Confidence intervals for comparisons against Test A

Only B-A, C-A, D-A and E-A are tested. Negative values favor B/C/D/E over A. The notebook
plots A-B, A-C, A-D and A-E by reversing estimates and interval endpoints, so positive
means improvement. A-A is the zero reference, not an extra hypothesis test. No comparisons
against B/C/D are performed, and F and large baselines are excluded.

There are **38 available model/comparison pairs and 76 results** across game- and play-level
resampling. The full grid has 80 slots, but reasoning-on Qwen's D/E comparisons are missing
(two pairs × two methods), not zero-valued. The single Holm family covers all 76 reported
results. `planned_result_slots` records 80, while `holm_family_size` records 76.

```sh
python3 checkpoint8/test-results-and-graphs/confidence_interval_analysis.py
```

Each result uses 100,000 accepted resamples and reproducible seeds. The retained point
estimates, ordinary 95% intervals and raw p-values are unchanged from the broader analysis.
Holm-adjusted p-values and Bonferroni intervals are recomputed for the smaller family.

## Fixed-mix estimand

For each model/comparison, use only plays with both valid-only, position-balanced scenario
scores. Compute the mean paired difference separately for close, between, and clear plays,
then average those three means with weights 1/3 each. Thus category balance is held fixed
even when matched counts differ or game resampling changes category frequencies. This is
not the observed real-game mix, and it does not separately fix two-/three-action proportions
within categories. `n_close`, `n_between`, `n_clear` and the three weights document the target.
Baseline/treatment means use the SAME paired subset and weights, so their difference equals
`mean_difference_pp`. For complete 100/100/100 samples this equals the simple per-play mean.

Invalid replies were excluded before the input's scenario aggregation. A play lacking a
valid score for either scenario is omitted from that comparison, not assigned a penalty.
Different models/comparisons can consequently use different subsets of plays.

## Resampling

- **game:** draw the matched number of distinct games with replacement, carrying along all
  matched plays for each selected game and repeating them if that game is drawn repeatedly.
  Recompute means within category, then combine at fixed 1/3 weights. A draw missing a whole
  category is discarded and replaced; counts of these draws are recorded. The number of
  plays per resample varies; min/max are recorded.
- **play:** independently resample plays with replacement within each category, taking the
  original matched category count from that category. Combine category means at 1/3 weights.
  Counts stay fixed, while grouping by game is not preserved.

These analyze game/play sampling uncertainty conditional on the observed model replies.
They do not resample repeated LLM calls or add uncertainty about nfl4th's reference itself.

## Intervals and significance

- `ci95_lower_pp` / `ci95_upper_pp`: pointwise 95% basic-bootstrap intervals, not Holm-adjusted.
- `p_value_bootstrap`: approximate two-sided equal-tail null-centered bootstrap test, with
  a plus-one correction. The smallest raw p is 2/100001; tail counts are recorded.
- `p_value_holm`: Holm adjustment across the 76 available results. `significant_holm_0_05`
  requires adjusted p < .05. Correlation among comparisons does not invalidate Holm itself.
- `simultaneous_ci_lower_pp` / `simultaneous_ci_upper_pp`: conservative nominal 95%
  Bonferroni familywise basic-bootstrap intervals, using individual confidence 1-.05/76.
  These are not Holm intervals; about 33 draws fall in each extreme tail at 100,000 resamples.
  Their Monte Carlo precision is lower than that of pointwise intervals.

Bootstrap inference is approximate. A pointwise interval can exclude zero without passing
Holm, and Bonferroni intervals can include zero even when Holm rejects. The analysis assesses
sampled games/plays conditional on observed valid replies; it does not resample LLM calls or
model uncertainty in nfl4th. Significant differences need not be practically large.
