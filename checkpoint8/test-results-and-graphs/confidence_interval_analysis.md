# Confidence intervals for comparisons against Test A

Only B-A, C-A, D-A and E-A are tested. Negative values favor B/C/D/E over A. The notebook
plots A-B, A-C, A-D and A-E by reversing estimates and interval endpoints, so positive
means improvement. A-A is the zero reference, not an extra hypothesis test. No comparisons
against B/C/D are performed, and F and large baselines are excluded.

The single Holm family contains **40 paired play-level tests**, one for each of the
four Test A contrasts across ten model configurations.

```sh
python3 checkpoint8/test-results-and-graphs/confidence_interval_analysis.py
```

Each result uses 100,000 resamples and a reproducible seed. The point estimates,
pointwise 95% intervals, and raw play-level p-values are retained. Holm-adjusted
p-values and Bonferroni intervals use the 40-test family.

## Fixed-mix estimand

For each model/comparison, use only plays with both valid-only, position-balanced scenario
scores. Compute the mean paired difference separately for close, between, and clear plays,
then average those three means with weights 1/3 each. Thus category balance is held fixed
even when matched counts differ. The weights describe an equal-category mix. Two- and three-action
plays follow their observed proportions within each category. `n_close`, `n_between`, `n_clear` and the three weights document the target.
Baseline/treatment means use the SAME paired subset and weights, so their difference equals
`mean_difference_pp`. For complete 100/100/100 samples this equals the simple per-play mean.

Invalid replies were excluded before the input's scenario aggregation. A play lacking a
valid score for either scenario is omitted from that comparison, not assigned a penalty.
Different models/comparisons can consequently use different subsets of plays.

## Resampling

Resample matched plays with replacement within each category, keeping the original
matched count and combining category means with equal weights. Each draw retains the
paired Test A and comparison scores for a play. The bootstrap treats plays as
independent sampling units, so uncertainty estimates omit within-game dependence.
Estimates are conditional on the observed valid replies and nfl4th reference values.

## Intervals and significance

- `ci95_lower_pp` / `ci95_upper_pp`: pointwise 95% basic-bootstrap intervals, not Holm-adjusted.
- `p_value_bootstrap`: approximate two-sided equal-tail null-centered bootstrap test, with
  a plus-one correction. The smallest raw p is 2/100001; tail counts are recorded.
- `p_value_holm`: Holm adjustment across the 40 paired play-level tests. `significant_holm_0_05`
  requires adjusted p < .05. Correlation among comparisons does not invalidate Holm itself.
- `simultaneous_ci_lower_pp` / `simultaneous_ci_upper_pp`: conservative nominal 95%
  Bonferroni familywise basic-bootstrap intervals, using individual confidence 1-.05/40.
  These are not Holm intervals; about 63 draws fall in each extreme tail at 100,000 resamples.
  Their Monte Carlo precision is lower than that of pointwise intervals.

Bootstrap inference is approximate. A pointwise interval can exclude zero without passing
Holm, and Bonferroni intervals can include zero even when Holm rejects. Statistical significance and the size of the estimated effect answer different questions.
