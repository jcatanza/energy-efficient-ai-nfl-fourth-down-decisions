# Paired differences against Test A

`differences_analysis.csv` contains 3,000 model/play rows, with valid-only position-balanced
scores for Tests A-E. Only four differences are calculated: **B-A, C-A, D-A and E-A**.
Negative values mean the other test has lower loss than A. The figures reverse signs to
show A-B, A-C, A-D and A-E, so positive values mean improvement. A-A is identically zero
and represented by the zero line rather than a separate test. F and large baselines are excluded.

Average valid repetitions within each play/order, then average required orders equally.
Two actions need usual/reversed; three actions need usual and both rotations. At least one
valid reply is required in every required order. Missing scores and pairs remain blank.
There are 2,997 usable pairs for each comparison. The November 22 update adds reasoning-on
Qwen's D/E runs. That model still has three plays without a usable A score, so its four
comparisons each use 297 matched plays. No comparisons against B/C/D are included.
Earlier scenario scores and previously available pairwise estimates are unchanged.

Each scenario retains `*_loss_pp`, `*_complete`, `*_valid_orders`, `*_total_calls`,
`*_valid_calls`, `*_invalid_calls`. Invalid calls never enter means. Metadata supports
case- and game-level analysis. The CI script weights close, between and clear means equally.

```sh
python3 checkpoint8/test-results-and-graphs/differences_analysis.py
```
