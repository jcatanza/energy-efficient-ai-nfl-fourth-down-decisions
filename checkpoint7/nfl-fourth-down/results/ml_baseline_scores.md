# A trained model as a baseline: fourth-down decisions on the 200 plays

Written by `ml_baseline/ml_baseline.py`; the method is in that script's opening comment.
Win probability given up is in percentage points per play; 0 means nfl4th's best action.
Each 95% range redraws whole games 10,000 times (93 games hold the 200 plays).

## Training plays (2025 season)

| Step | Plays |
|---|---|
| published 2025 plays | 4,231 |
| not nearly decided | 3,355 |
| and offering two or three actions | 3,355 |
| and with both chances from nfl4th (training plays) | 3,355 |

Best action among the training plays: try for a first down 1,351, field goal 787, punt 1,217. Kind: close 1,780, between 1,162, clear 413. Games: 285.

## Scores on the 200 plays of 2026

| Inputs | Model | Given up, 200 plays (95% range) | Best action chosen | Tries for a first down | Given up, close / clear plays | Given up, the 50 study plays (95% range) | Without the weights, 200 plays |
|---|---|---|---|---|---|---|---|
| System B | Logistic regression | 0.42 (0.16 to 0.76) | 84% | 45% | 0.20 / 0.64 | 0.80 (0.06 to 1.85) | 0.42 |
| System B | Gradient-boosted trees | 0.09 (0.05 to 0.13) | 90% | 37% | 0.17 / 0.00 | 0.07 (0.01 to 0.14) | 0.12 |
| System C | Logistic regression | 0.34 (0.08 to 0.66) | 88% | 38% | 0.17 / 0.51 | 0.79 (0.04 to 1.83) | 0.41 |
| System C | Gradient-boosted trees | 0.08 (0.05 to 0.12) | 90% | 38% | 0.16 / 0.00 | 0.07 (0.01 to 0.14) | 0.17 |

The critical value is 1.0. A model is reliable when its whole 95% range lies under it.

## Settings and size

| Inputs | Model | Settings chosen | Held-out given up, 2025 | Learned numbers | Settings without the weights |
|---|---|---|---|---|---|
| System B | Logistic regression | C = 0.01 | 0.32 | 18 weights (3 actions x 5 inputs, plus one constant per action) | C = 0.1 |
| System B | Gradient-boosted trees | max_leaf_nodes = 3, learning_rate = 0.1, max_iter = 1000 | 0.10 | 15,000 (3000 trees: 6,000 split thresholds and 9,000 leaf values) | max_leaf_nodes = 3, learning_rate = 0.1, max_iter = 1000 |
| System C | Logistic regression | C = 1.0 | 0.19 | 24 weights (3 actions x 7 inputs, plus one constant per action) | C = 100.0 |
| System C | Gradient-boosted trees | max_leaf_nodes = 3, learning_rate = 0.1, max_iter = 300 | 0.10 | 4,500 (900 trees: 1,800 split thresholds and 2,700 leaf values) | max_leaf_nodes = 7, learning_rate = 0.03, max_iter = 300 |

Training and decision times are in `results/ml_baseline_time.md`.

## Versions

scikit-learn 1.9.1, numpy 2.5.4, pandas 3.1.1; the two chances for 2025 come from R version 4.3.3 (2024-02-29) with nfl4th 1.0.7 (`ml_baseline/components_2025.csv`, 4,290 fourth downs, 4,231 with numbers). Seed 20261111.
