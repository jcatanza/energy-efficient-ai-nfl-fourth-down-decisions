# A trained model as a baseline

This folder trains two small models to make the fourth-down decision and scores them on the 200 plays of `../cases_200/`. They get the same inputs as the language models in systems B and C, and no win probability. The score is the one the language models get: the win probability given up per play, in percentage points, against nfl4th's published estimates.

The two models are logistic regression and gradient-boosted trees. Logistic regression gives each input one weight per action and adds them up. Gradient-boosted trees add small decision trees one at a time, and each new tree corrects the errors of the trees before it. Both learn from the 2025 fourth downs whose best action has a probability of winning between 5% and 95%. Each training play is weighted by the win probability given up when the second-best action is chosen. The opening comment of `ml_baseline.py` gives the full method.

## How the test plays stay out of training

Data leakage means that information from the test plays reaches a model during training, so its score looks better than it is. Five steps keep the 200 test plays of 2026 out of training, with one exception, which the last step discloses.

1. **The seasons are different.** Training uses only 2025 games (`TRAIN_SEASON` in `ml_baseline.py`), and every test play comes from a 2026 game. So no test play, and no test game, can enter training.
2. **Cross-validation on 2025 alone chooses the settings.** It splits the 2025 plays into five folds and picks each model's settings from them. The 2026 plays never guide that choice.
3. **The folds keep each game whole.** Plays from one game are alike. Suppose a game's first fourth down sat in a training fold and its second in the held-out fold. The held-out score would then look better than it should. So each game falls into exactly one fold (`GroupKFold`, grouped by game).
4. **No input gives the answer away.** The inputs are the game situation and, for system C, the two success probabilities. No win probability is an input, so a model cannot read the best action from its inputs.
5. **We scored the test plays once, with one exception.** A code review found the trees' chosen settings at the edge of the first grid of settings. So we widened the grid once and scored the 2026 plays again. The settings still came from 2025 alone. The trees' held-out 2025 score stayed at 0.10, and their 2026 scores moved by at most 0.01 points.

Two limits remain, and neither is leakage:

- The models learn nfl4th's best actions, and we score them against nfl4th's estimates, so their score is partly circular.
- With system B's inputs, the trees' chosen settings again sit at the edge of the widened grid. They use 3 leaves, the smallest size, and 1,000 rounds, the most. A wider grid might score slightly better.

## Run it

```bash
export NFL_DATA=~/data/thea-nfl
uvx --with pandas --with numpy --with pyarrow --with pyreadr --with scikit-learn python -I ml_baseline/ml_baseline.py
```

Run it from `checkpoint7/nfl-fourth-down/`. Most of its run time goes to choosing the settings. It makes no call over the network. It writes three files:

| File | What it holds |
|---|---|
| `../results/ml_baseline_scores.md` | The scores, the settings chosen and each model's size. A rerun reproduces it exactly. |
| `../results/ml_baseline_time.md` | Training and decision times. They change from run to run. |
| `../results/ml_baseline_choices.csv` | Each model's choice on each of the 200 plays. |

## The trees on Table 4's 300 plays

Table 4 of `../results/real_mix_scores.md` rests on 300 plays: the 200 test plays and the 100 between plays of `../cases_between/`. `score_trees_table4.py` gives the gradient-boosted trees a figure on those 300 plays, re-averaged as Table 4 is. It repeats this folder's training with the same settings. Before it writes anything, it checks that the trees' 400 choices on the 200 test plays equal those in `../results/ml_baseline_choices.csv`. The between plays are new test plays: no setting was chosen with them.

```bash
export NFL_DATA=~/data/thea-nfl
uvx --with scikit-learn==1.9.1 --with numpy==2.5.4 --with pandas==3.1.1 --with pyarrow==26.0.1 --with pyreadr==0.5.9 python -I ml_baseline/score_trees_table4.py
```

The versions are pinned because another scikit-learn may choose differently, or another pyarrow or pyreadr may read the training data differently, and the check would then stop the run. It takes about four minutes and writes `../results/trees_table4.md`, its tables as CSV files in `../results/tables/`, and `../results/trees_table4_choices.csv`. The trees are a benchmark and join no Holm count.

## The two chances for 2025

The chance of making the first down and the chance that the field goal is good come from nfl4th 1.0.7, run on every 2025 fourth down. The result is frozen in `components_2025.csv`, and `components_2025.meta.json` records the R and nfl4th versions. The 2026 chances in the prompts came from the same R script, `../cases/components.R`. To recompute the 2025 file, which needs R 4.3.3, nfl4th 1.0.7 and the internet:

```bash
uvx --with pandas --with pyarrow python -I ml_baseline/ml_baseline.py --refresh-components
```

`NFL_DATA` must hold `nfl4th/pre_computed_go_boost.rds` and `nfl4th/pbp2025.parquet`. The download addresses are in `../scripts/README.md`.
