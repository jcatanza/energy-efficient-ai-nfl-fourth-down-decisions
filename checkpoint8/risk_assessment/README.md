# NFL fourth-down case data

## Folder layout

- `action_risk/`: action-EP calculation scripts, specification, tests, prototype
  outputs and metadata, dependency list, and frozen `source_data/` artifacts.
- `game_status_risk/`: game-status classification script, rules, and tests.
- This folder: shared case CSVs and metadata, `test_cases.json`, and
  `build_json_cases.py`, which combines both assessments.

Existing metadata records the paths and implementation hashes at the time each
artifact was generated. Those historical records are preserved; older paths to
action models now resolve under `action_risk/`. Regeneration records current paths
and hashes. Moving the files does not change the frozen model or case values.

`nfl_fourth_down_cases.csv` contains one row per selected case (200 total), with
58 columns in the existing case order. It now includes calculated action EP.
Rebuild with `python3 checkpoint8/risk_assessment/action_risk/build_nfl_cases.py` from the repository root,
using the dependencies in `action_risk/requirements-ep-prototype.txt` and local frozen
artifacts in `action_risk/source_data/`. The builder verifies unique case/play identifiers,
joins, game states, probability ranges, model parity, agreement with the frozen
key, and reference best actions before writing. No network or training is needed.
`nfl_fourth_down_cases.meta.json` records source and output SHA-256 hashes.

## Columns and sources

- `case_id`, `game_id`, `play_id`: project ID and NFL composite play identifier.
- `season`: derived from game ID. `down`: 4 for every selected case.
- `quarter`, `quarter_seconds`, `ydstogo`, `yardline_100`, `score_differential`:
  original project game state from `checkpoint7/nfl-fourth-down/cases_200/key.json`.
  Field position is yards to the opponent's goal line. Positive score differential
  means the possessing team leads. Quarter seconds are time remaining.
- `half_seconds_remaining`, `game_seconds_remaining`: derived regulation clock
  values, assuming 900-second quarters; these cases are quarters 1–4.
- `time_remaining`: readable quarter clock, such as `6:13 left in the 1st quarter`,
  converted from `quarter` and `quarter_seconds`. The JSON uses this field instead
  of `seconds_remaining_in_game`; numeric CSV times remain available for calculations.
- `available_actions`: pipe-separated original action options.
- `go_available`, `fg_available`, `punt_available`: 1 if offered, otherwise 0.
  Availability follows the experiment's original action set, not a new legality rule.
- `go_wp`, `fg_wp`, `punt_wp`: published reference win probabilities from the key,
  preserving its six-decimal precision. Unavailable actions have blank values.
- `go_wp_recomputed`, `fg_wp_recomputed`, `punt_wp_recomputed`: separately labeled
  recomputed win probabilities from the key; these are not the evaluation labels.
- `first_down_prob`, `fg_make_prob`: success probabilities joined on game/play ID
  from `checkpoint7/nfl-fourth-down/cases/components_2026.csv`, preserving its
  precision. The builder checks these against the rounded values in the key.
- `punt_success_prob`: blank. The sources define no comparable punt-success event
  or probability. `punt_success_prob_status` explains the missing value.
- `go_ep`, `fg_ep`, `punt_ep`: calculated expected signed value of the next scoring
  event before the current half ends, from the original possessing team's
  perspective. `*_ep_status` is `calculated_pretrained_next_score_v0.1` for offered
  actions and `action_unavailable` otherwise. Going-for-it and FG values are
  populated on all 200 cases; punt values on the 102 cases that offer punting.
- `go_ep_if_success`, `go_ep_if_fail`: conditional outcome EP for fourth-down
  conversion success/failure. `fg_ep_if_make`, `fg_ep_if_miss`: corresponding FG
  branches. A made field goal terminates at +3. Undefined conditional values are
  blank; a zero-probability FG make can still have its hypothetical +3 value.
- `go_raw_model_success_prob`: unreweighted conversion probability for diagnosing
  model drift. `first_down_prob` remains the original probability used in the
  probability-weighted action EP calculation.
- `go_branch_value_sd`, `fg_branch_value_sd`, `punt_branch_value_sd`: weighted
  dispersion of branch expected values, not full scoring variance.
- `go_negative_branch_mass`, `fg_negative_branch_mass`, `punt_negative_branch_mass`:
  probability mass of branches with negative conditional EP. These are not
  probabilities of losing or opponent scoring, and no risk levels are assigned.
- `go_ep_runoff11`, `fg_ep_runoff10`, `punt_ep_runoff13`: sensitivity variants with
  five extra seconds relative to the default elapsed times of 6, 5, and 8 seconds.
- `current_ep_recomputed`: raw pre-decision EP model prediction.
- `current_ep_published`, `ep_validation_play_type`, `current_ep_abs_error`,
  `published_ep_special_case`: validation-only diagnostics from published
  play-by-play. Actual FG attempts have special handling in published EP and
  should not be compared to the raw state prediction as a model-parity test.
- `kind`, `stratum`: original close/clear labels and sampling group.
- `best_action`: highest published WP among the offered actions.
- `gap_pp`, `recomputed_gap_pp`: gap between the two best actions in percentage
  points, using published and recomputed estimates respectively.
- `coach_action`: historical observed action for reference; not a pre-decision input.

All probabilities use 0–1, not percentages. Blank never means zero.
Expected points, win probability, and realized EPA must not be interchanged.

This CSV combines inputs and evaluation labels for analysis. When constructing
prompts, select columns explicitly: reference WPs, best action, gaps, sampling
labels, coach action, game/play identifiers, and the published EP validation
diagnostics should not enter System C/G prompts.
The original checkpoint7 files are unchanged.

## Action-EP development prototype

The source download and inspection are documented in `action_risk/source_data/README.md`.
The same calculation has been applied to all 200 cases. The separate five-case
prototype remains available for review: see [EP_SPEC.md](action_risk/EP_SPEC.md),
[ep_prototype_cases.csv](action_risk/ep_prototype_cases.csv), and `action_risk/ep_prototype.py`.
The EP method remains provisional; all calculation assumptions are documented in
the specification. Reference WPs and best-action answers are unchanged.

## Game-status risk labels

See [GAME_STATUS_RISK.md](game_status_risk/GAME_STATUS_RISK.md) for deterministic risk-need and
risk-capacity rules, thresholds, interpretations, and limitations. Run
`python3 checkpoint8/risk_assessment/game_status_risk/game_status_risk.py` to create the separate
`nfl_fourth_down_cases_with_game_risk.csv` export with per-case explanations.
The original case CSV remains unchanged. This script uses only Python's standard
library and does not require the EP model dependencies.

## Model-facing JSON test cases

`test_cases.json` is one JSON object with a shared `system_prompt` followed by a
`cases` array containing all 200 cases in their original order. Rebuild it with
`python3 checkpoint8/risk_assessment/build_json_cases.py`.
Each case contains only `case_id`, `game_status`, `available_actions`, and
`risk_assessment`. The export explicitly selects inputs; game/play IDs, reference
win probabilities, best actions, sampling labels, and observed coach actions are
excluded. Risk levels and reasons are recomputed with `game_status_risk/game_status_risk.py`.
The applicable rule version is `score_clock_capacity_v1`; version tracking stays
outside the model-facing cases.

Probabilities in the JSON export are percentage strings with one decimal place
(for example, `"33.3%"`); the source CSV retains probabilities on the 0–1 scale.
A punt has an empty action
object because the sources define no comparable punt-success probability.
Expected points are rounded to two decimal places in the JSON export only;
the calculations and source CSV retain their original precision. They describe the next scoring event
before the current half ends, not win probability. The definition is included
in each case so cases can be read independently. This export includes mean
action EP, not conditional EP or branch-dispersion summaries.

The shared prompt defines the task and three possible actions, without specifying
a win-probability maximization objective. Send `system_prompt` as the system message and
each individual case as the user message; the JSON key alone does not assign
an API message role. The exporter does not run any model calls.

Responses follow checkpoint7's action-first JSON format: `recommended_action`
followed by `rationale` (a nonempty explanation of at most three sentences), with
no Markdown fences or surrounding text. Action names are `try_for_first_down`,
`field_goal`, and `punt` in both the case inputs and responses; the recommendation
must be one of that case's `available_actions`. These names and response fields
match checkpoint7's existing response parser and scoring labels.
