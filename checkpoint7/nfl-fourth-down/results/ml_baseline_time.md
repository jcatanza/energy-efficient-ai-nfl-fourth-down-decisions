# A trained model as a baseline: training and decision times

Measured by `ml_baseline/ml_baseline.py` on 12th Gen Intel(R) Core(TM) i7-12700H, with no graphics processor.
Training uses the 3,355 plays of 2025 and the settings already chosen;
the training time is the fastest of 3 fits.
The decision time is the fastest of five timings of deciding all 200 plays.
Times vary from run to run.

| Inputs | Model | Training time, s | Time to decide the 200 plays, ms |
|---|---|---|---|
| System B | Logistic regression | 0.01 | 0.9 |
| System B | Gradient-boosted trees | 0.99 | 35.5 |
| System C | Logistic regression | 0.03 | 1.3 |
| System C | Gradient-boosted trees | 0.32 | 9.9 |
