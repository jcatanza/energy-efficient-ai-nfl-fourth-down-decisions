# Deterministic action EP: development specification v0.1

Status: provisional method applied to all 200 cases with user approval. The main
`nfl_fourth_down_cases.csv` now includes action EP, conditional outcome EP,
branch-risk summaries, sensitivity variants, and validation diagnostics. Original
identifiers, game states, probabilities, reference labels, and checkpoint7 files
are unchanged. The separate five-case development output and its hash/validation
metadata remain available for inspection.

## Quantity being estimated

Use expected signed value of the **next scoring event before the current half
ends**, from the team currently making the decision. This is the nflfastR EP
model's horizon, not total points over the rest of the game or win probability.
Scoring values are +7/-7 for touchdowns (the model's fixed convention, not a
prediction of the conversion decision), +3/-3 for field goals, +2/-2 for
safeties, and 0 for no score before halftime.

For each action a, enumerate outcomes j and compute:

`action_ep = sum(probability_j * value_j)`

For a non-scoring transition, value is the EP prediction for the hypothetical
post-play state. Negate it if the opponent possesses the ball. Swap possession,
home advantage, field orientation, and team timeout counts consistently. At
neutral venues set EP home advantage to zero. If the half expires without a
score, value is zero; never roll the prediction into the next half.

A made field goal terminates the branch at +3, a touchdown at +7. **Do not add
post-kickoff continuation EP**: that would mix horizons and double-count future
scoring relative to the next-score definition. Scores on a play that expires
the clock still count; runoff ends only non-scoring continuation branches.

## Models and inputs

Frozen downloaded artifacts:

| Artifact | Purpose | Source |
|---|---|---|
| `source_data/ep_model.rda` | Seven-class scoring-event probabilities | https://github.com/nflverse/fastrmodels/blob/master/data/ep_model.rda |
| `source_data/fd_model.rds` | Probabilities of gains -10 through 65 yards | https://github.com/nflverse/nfl4th/releases/download/model_archive/fd_model.rds |
| `source_data/punt_data.rds` | Weighted punt outcomes by starting yardline | https://github.com/nflverse/nfl4th/blob/master/data-raw/punt_data.rds |

The Python implementation matches the official EP feature order, era flags,
roof flags, and signed scoring weights. Source definitions:

- https://github.com/nflverse/nflfastR/blob/master/R/ep_wp_calculators.R
- https://github.com/nflverse/nflfastR/blob/master/R/helper_add_ep_wp.R
- https://github.com/nflverse/nflfastR/blob/master/R/helper_add_nflscrapr_mutations.R
- https://github.com/nflverse/nfl4th/blob/master/R/decision_functions.R
- https://github.com/nflverse/nfl4th/blob/master/R/helpers.R

Only a whitelist of pre-decision fields from the downloaded 2026 parquet enters
predictions. These include venue, nominal home team, season, timeouts, spread,
and total line needed by the models. They need not appear in anonymous LLM prompts.
The case CSV supplies frozen conversion/FG success probabilities and action
availability; best-action labels, reference WPs, coach choices, actual gains,
EPA, and observed scoring outcomes are never action-model inputs.

## Going for it

Use all 76 predicted gain bins, folding gains beyond the goal line into the TD
outcome. Conditional success/failure gain distributions come from the downloaded
model. Reweight their total masses to equal the original case's `first_down_prob`.
This preserves System C's numerical input while allowing for model-version drift.
Report the model's unreweighted conversion probability separately for diagnosis.

Successful non-TD branches become first down at the new spot. Failed attempts
transfer possession at the predicted ending spot, not necessarily the original
line of scrimmage. Gains reaching the team's own goal line are treated as a
safety (-2). New distance is min(10, distance to goal). Default elapsed time is
six seconds with no additional clock runoff.

Outputs include `go_ep`, `go_ep_if_success`, and `go_ep_if_fail`. Undefined
conditional expectations (zero branch probability) are missing, never zero.

## Field goal

`fg_ep = fg_make_prob * 3 + (1 - fg_make_prob) * fg_ep_if_miss`

Missed-kick opponent distance to the original team's goal is
`min(80, max(1, 100 - original_yardline_100 - 8))`, following nfl4th's simplified
missed-kick state construction. Swap possession and timeouts. Default elapsed
time is five seconds. Blocks, returns, and fakes are not separately represented;
all failures use the ordinary-miss branch. The eight-yard kick spot is an
approximation, not a claim that every kick is held exactly there.

## Punt

Take the probability-weighted expectation over the official punt table at the
current yardline. Ordinary outcomes give the opponent possession; muff/recovery
outcomes give the original team possession at the table's resulting spot.
Return-TD branches terminate at -7. Default elapsed time is eight seconds.
No invented punt-success probability is used. Omit the action where the project
does not offer it; fail explicitly if an offered action has no outcome table.

## Risk-related outputs

Along with conditional failure EP, report:

- `*_branch_value_sd`: weighted dispersion of branch **expected values**.
- `*_negative_branch_mass`: probability mass of branches whose expected value
  is negative from the original team's perspective.

Neither is a full scoring variance, a calibrated risk class, or the actual
probability the opponent scores next. A full scoring variance or opponent-next-
score probability would require propagating the seven-class probabilities
through all outcome branches. No High/Medium/Low thresholds are set here.

## Validation and interpretation

The five development IDs were chosen for coverage: c01, c02, c03, c05, c08.
They are development examples and should not be used to tune rules for a final
evaluation on the same plays. Branch probability masses must sum to one.
Unit checks cover perspective signs, timeouts, halftime, score termination,
probability bounds, and missing action distributions. Extra-five-second runoff
variants show sensitivity to one explicit approximation.

Current-state EP from the Python port is compared with published EP on all
selected **non-field-goal rows** (130 cases). The guard requires error below
0.0001 points. Published EP on actual field-goal attempts is special-cased by
nflfastR using the observed action; it is not a raw state-model parity target.
It remains a pre-outcome estimate but can condition on the coach's chosen action.
This is why simply copying published `ep` into every alternative is inappropriate.

Reproduction of state predictions validates the EP port, not counterfactual
action calibration. Predicted action outcomes remain model assumptions.
Fresh downloads differ from the original frozen dataset; source hashes are
recorded and original reference WPs are never replaced.

Limitations: fixed action times, no joint time/gain model, no separate interception
or fumble-return model for going for it, simplified safeties and conversions,
historical punt table and no punter/returner-specific adjustment. Do not claim
full equivalence with nfl4th or contemporary real-world optimal decisions. Model
training dates and the historical punt table's suitability need review before
final evaluation; deterministic does not mean unbiased or leakage-free training.
Next-score EP does not encode the objective of winning: a late punt can have
better EP than a desperate scoring attempt yet leave almost no chance to win.
Keep time/score context and reference WP evaluation separate from EP labels.

## Reproduce

Install numpy, pandas, pyarrow, pyreadr (and its narwhals dependency), and
`xgboost==2.1.4` in an environment of your choice. macOS XGBoost requires libomp.
Models are extracted from the verified raw-vector R serialization layouts;
the reader rejects incompatible layouts rather than executing R code.

For the temporary dependencies installed during this session:

```sh
PYTHONPATH=/private/tmp/thea-ep-prototype-deps:/private/tmp/thea-nfl-rds-reader python3 checkpoint8/risk_assessment/action_risk/ep_prototype.py
PYTHONPATH=/private/tmp/thea-ep-prototype-deps:/private/tmp/thea-nfl-rds-reader python3 -m unittest discover -s checkpoint8/risk_assessment/action_risk -p 'test_ep_prototype.py' -v
```

No network is needed to rerun. Source/output hashes and XGBoost version are
recorded in `ep_prototype_cases.meta.json`. Temporary dependency paths may be
cleaned by the OS; recreate an environment to rerun later.

For the full 200-case export, run the same command with
`checkpoint8/risk_assessment/action_risk/build_nfl_cases.py` instead of `checkpoint8/risk_assessment/action_risk/ep_prototype.py`.
The builder reconstructs all original columns from the frozen checkpoint7 inputs
and calculates EP before writing. `nfl_fourth_down_cases.meta.json` records
source/model hashes, implementation hashes, XGBoost version, and validation.
