# Position-bias analysis

Reports now use Test A (game status), B (component probabilities), C (expected points/risk),
and F (Small Models Baseline). The large models are named Large Models Baseline 1 and 2.
Only labels have changed in the saved analysis; effect estimates and p-values are unchanged.
The original experiment covers A/B/C/F; new Test D/E bias analysis has not been added.

The analysis compares the same action on the same play when first versus later. Positive
lift means increased selection when first. Complete valid matched seeds are required, then
seeds are averaged within plays. Two-action plays use usual/reversed; three-action plays
use the three cyclic orders. Extra reversals are descriptive only. Invalid-rate coverage
is reported separately. The separate 4-bit variant and usual-only large baselines lack
some required order coverage and are not assigned zero bias.

The original family of 60 tests is now named `Tests A, B, F`; the later 20-test family is
`Test C`. Whole-game bootstrap intervals and approximate null-centered p-values retain
these original family assignments. Run-order confounding and validity-based selection
remain limitations. Intervals are pointwise; Holm affects the p-values. Case IDs and source
filenames retain their original identifiers. The generator preserves historical group order.

The notebook reads the parent `model_performance.csv` and writes CSVs/PNGs here. Saved
confidence intervals are reused to redraw the renamed figures; no bootstrap calculations
are required for this reporting-label update. Future inference changes can be handled separately.
