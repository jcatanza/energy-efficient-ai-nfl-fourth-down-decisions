# Model performance CSV

`model_performance.csv` is the compact plotting version of `final_report_results.csv`:
95,850 rows, 65 columns, approximately 50 MB. No rationale, raw output, reasoning text,
prompt text/hash, or code-version objects are included. The full export is unchanged.

Rebuild: `python3 checkpoint8/export_plot_results.py`.

## What to plot

- Group by `model_id`, `scenario`, `run_id`, and `play_set`. `action_order` distinguishes
  usual/reversed/rotated prompts. `seed` identifies repetitions.
- `scenario` contains B, C, D, E, F. There are no System G calls in the source CSV.
  System A is represented by nfl4th reference columns on each call, not added as fictitious calls.
- `model_decision`, `nfl4th_best_action`, `picked_best`, and `model_decision_win_probability`
  describe the decision. `nfl4th_best_win_probability` is the original reference probability
  of its best action. All probability columns use 0–1, not percent.
- `decision_loss_pp` is the original valid-reply loss in win-probability percentage points;
  lower is better. `strict_decision_loss_pp` uses that loss for successful replies and the
  worst offered action's loss for failed/invalid replies, so all calls have a score.
- `call_failed`, `decision_valid`, `outcome`, and `failure_reason` support failure-rate plots.
  A valid but suboptimal decision is not a call failure.
- `api_cost_usd`, token counts, `elapsed_s`, provider timing, and available Colab averages
  support efficiency plots. Missing values remain blank and are not zero.
- `run_average_*` values are whole-run averages repeated on the run's rows, not measured
  costs/energy for individual calls. Do not treat them as independent call measurements.
  `run_peak_*` values are also repeated run-level metrics; never sum them across calls.
- Model sizes and open-weight status are joined from checkpoint7's saved
  `models/model_facts.json`; proprietary parameter counts remain blank. Sizes describe
  stored weight totals (which can include image encoders), not measured computation.
  Active-parameter size is recorded only where the saved facts provide it.

## Selecting comparable rows

The exclusions of the full export still apply: no Nimble/Tev1 pairs, pilots, or standalone
prototype experiment. Reused prototype calls stay included once in the 200-play study.

The file retains genuine reruns, order variants, historical retired models, and both the
incomplete OpenRouter Qwen run and its Colab replacement. Select appropriate runs and
exclude `model_retired=True` for current-model report charts. Do not pool all rows into a
single average: models have unequal order coverage and repetition counts. For repeated
calls, average within play before aggregating plays. Whole-game uncertainty estimates can
use `game_id`. Real-mix weighting and Holm-adjusted reliability results require the original
analysis methods; simple CSV means do not reproduce those verdicts.

Validation checks preserve all source rows and failure counts, confirm reference best
probabilities equal the maximum offered probabilities, and reconcile each successful
decision's probability difference with its original recorded decision loss.
