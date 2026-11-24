# Model performance table and figures

`model_performance.csv` contains 167,598 calls and 72 columns, including all raw decision/loss,
validity, available cost/token/timing fields and model facts needed for plotting. No rationale,
prompt text or reasoning text is included. A score of zero means no loss relative to nfl4th's
best offered action; lower is better. Probability columns use 0–1; loss columns use percentage points.

## Current labels

| Previous checkpoint7 label | Current checkpoint8 label |
|---|---|
| B | Test A |
| C | Test B |
| G | Test C |
| B+H | Test D |
| C+H | Test E |
| D | Test F — Small Models Baseline |
| E | Large Models Baseline 1 |
| F | Large Models Baseline 2 |

`scenario` uses the new labels. `scenario_label` is descriptive; `legacy_scenario` preserves
checkpoint7's original code. Model IDs, case IDs, source filenames and condition codes are unchanged.
There is no new deterministic benchmark call series. F means the Small Models Baseline, not the
second large-model baseline. Component probabilities cover conversion/field-goal success, not a
separate punt-success probability. Test C also contains the original risk assessments and
expected points for actions, not expected points conditional on success.

## Notebook

- Cell 4 plots small-model Tests A–E, using valid replies and balanced action orders.
- Small Models Baseline (Test F) has its own figure, with answer-key win probabilities supplied.
- The combined small-model figure compares A–E and excludes F.
- The large-model figure compares Large Models Baseline 1 and 2, in usual order only.
- Invalid-response rates show only overall failed/total across all selected small-model calls
  in A–F; large-model calls are excluded. Extra order variants and failures stay in that denominator.
- Fonts are enlarged. Counts differ across models, including a separate 4-bit Colab configuration.
- The CI analysis covers the four comparisons against Test A under both resampling methods, with Holm adjustment across 80 available results. The November 22 update includes reasoning-on Qwen in Tests D/E. Existing CI figures retain their displayed comparison subset and use the updated adjusted p-values.

Performance averaging: valid repetitions within order, required orders within play, eligible plays
with equal weight. Two-option plays need usual/reversed; three-option plays need usual and both
rotations. A play missing a valid reply in a required order is omitted. No real-game-mix weights.
Retired models, the dedicated usual-order rerun and replaced Qwen API calls are filtered out.

`decision_loss_pp` excludes invalid replies; `strict_decision_loss_pp` remains available with worst-action
penalties. Missing costs are not zero. `run_average_*` and `run_peak_*` are repeated run-level fields,
not independently measured call quantities. Model weight totals may include image encoders; proprietary
parameter counts remain blank. Active-parameter counts are available only for recorded sparse models.

Rebuild with `final_report_results.py` followed by `model_performance.py` in this directory.
