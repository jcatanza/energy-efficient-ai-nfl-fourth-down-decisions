# Paired uncertainty analysis with fixed play-category weights

`confidence_interval_analysis.csv` reports one row per model, comparison, and resampling
method: ten models × C-B/G-B/G-C × game/play = 60 rows. Input is `differences_analysis.csv`.
No new LLM calls are made, and input files are unchanged. All effect sizes and interval
bounds are in win-probability **percentage points**; negative favors C/G.

Rebuild:

```sh
python3 checkpoint8/confidence_interval_analysis.py
```

Default: 100,000 accepted resamples per result, with deterministic seeds saved in the CSV.
The environment requires pandas and numpy. Sampling is batched to limit memory usage.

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

## Confidence intervals and testing

- `ci95_lower_pp` / `ci95_upper_pp`: ordinary, pointwise 95% **basic bootstrap** intervals.
  If theta is the observed fixed-mix difference and q are bootstrap quantiles, bounds are
  `[2*theta - q(.975), 2*theta - q(.025)]`. These are not Holm-adjusted intervals.
- `p_value_bootstrap`: approximate two-sided, equal-tail null-centered bootstrap p-value.
  The null distribution is the bootstrap estimates minus theta; compare theta against it.
  The smaller tail count gets a plus-one correction and is doubled, capped at 1. Thus
  the minimum reported raw p-value is 2/100001, not zero. Very small p-values have limited
  Monte Carlo resolution; `bootstrap_null_tail_count` makes this visible.
- `p_value_holm`: Holm step-down adjustment over **all 60 reported results**, combining both
  resampling methods to avoid selecting whichever gives significance. `significant_holm_0_05`
  indicates the adjusted p-value is below .05. This is a conservative exploratory family,
  distinct from checkpoint7's pre-existing families and methods.
- `simultaneous_ci_lower_pp` / `simultaneous_ci_upper_pp`: conservative nominal 95%
  familywise **Bonferroni** intervals, using basic-bootstrap individual confidence
  `1 - .05/60 = .9991666667`. These are explicitly NOT called Holm intervals. Holm adjusts
  p-values; naively changing interval levels using their observed Holm rank does not produce
  valid simultaneous intervals. Bonferroni intervals can include zero even when Holm rejects.

Both bootstrap p-values and intervals are approximations, not exact finite-sample guarantees.
The simultaneous bounds use tail probabilities .0004167/.9995833, corresponding to about
42 bootstrap draws per extreme tail with 100,000 draws, so they are less Monte Carlo stable
than the pointwise intervals. More resamples can be requested with `--resamples` if needed.
Statistical significance is not a measure of practical effect size.

Method references: [R p.adjust documentation](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/p.adjust.html)
describes Holm familywise p-value adjustment; [R boot.ci documentation](https://stat.ethz.ch/R-manual/R-devel/library/boot/html/boot.ci.html)
distinguishes basic, percentile, and other bootstrap interval methods.
