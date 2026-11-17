# Model performance CSV

`model_performance.csv` is the compact plotting version of `final_report_results.csv`:
122,478 rows, 70 columns, approximately 65 MB. No rationale, raw output, reasoning text,
prompt text/hash, or code-version objects are included. Original B-F rows retain all their
original values; 22,560 G calls are included.

Rebuild: `python3 checkpoint8/test-results-and-graphs/model_performance.py`.
Run `final_report_results.py` in the same folder first to refresh the full export.

## What to plot

- Group by `model_id`, `scenario`, `run_id`, and `play_set`. `action_order` distinguishes
  usual/reversed/rotated prompts. `seed` identifies repetitions.
- `scenario` contains B, C, D, E, F, G. G uses condition `risk` and adds expected points
  and risk labels to C. All ten G models are available, including Qwen3.5-9B reasoning on/off.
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
- G's added numeric/category columns are `go_expected_points`, `field_goal_expected_points`,
  `punt_expected_points`, `need_to_take_risk`, and `capacity_to_absorb_risk`.
  They are blank for B-F, since those prompts did not supply this information.
- Qwen's G run averages use energy calculated from its saved monitor and session cost from
  study log entry 48. Cost includes setup/model loading; energy covers the calls only.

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

`graphs.ipynb` now includes G's position-balanced graph using the same 0-3 pp x-axis as
B-D. E/F remain usual-order only. Its notebook outputs have been refreshed from the new CSV.

Validation checks preserve all source rows and failure counts, confirm reference best
probabilities equal the maximum offered probabilities, and reconcile each successful
decision's probability difference with its original recorded decision loss.

The latest refresh adds 8,580 Qwen calls. Qwen3.5-9B reasoning-on now has the
reordered B/C/D runs needed for position-balanced performance graphs; both Qwen3.5-9B
variants now have G bars. Invalid replies retain worst-action strict loss.

## Valid-only graph update

`graphs.ipynb` now uses `decision_loss_pp` from valid replies only for every performance
graph. The CSV retains both original and strict losses; no raw records or flags are removed.
Position-balanced scores require at least one valid reply in every required order per play.
The `n` labels count only valid calls contributing to a plotted score, not plays or all calls.
The new invalid-rate cell uses all selected calls, reports rates by scenario, and places
call-weighted overall rates alongside them. These overall rates reflect each model's available
scenario/order coverage. Performance scores still use equal play weights, not real-game-mix weights.
