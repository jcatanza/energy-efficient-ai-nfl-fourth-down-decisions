# Deterministic game-status risk classifications v1

These are proposed policy descriptors, not calibrated probabilities, optimal-action
recommendations, or empirically validated risk classes. No LLM, training, network,
reference win probabilities, best-action labels, or observed play outcomes enter
the calculation. Inputs are the deciding team's score differential (positive =
leading) and regulation game seconds remaining. Expired games and overtime are
unsupported. Both inputs must be finite integers.

## Risk need

Need means pressure to accept uncertainty to recover a deficit. Apply the following
rules in order; the first matching rule determines both label and explanation.
Threshold comparisons are inclusive as shown. A deficit of exactly 17 qualifies,
rather than requiring more than 17.

| Priority | Condition | Level | Interpretation |
|---|---|---|---|
| 1 | Score differential > 0 | low | No current deficit to recover |
| 2 | Score differential = 0 | neutral | Score and clock alone establish no catch-up pressure |
| 3 | Deficit >= 17 points | high | Large deficit creates high catch-up pressure at any time |
| 4 | Any deficit and time <= 300 seconds | high | Limited time makes recovery urgent |
| 5 | Deficit >= 9 and time <= 900 seconds | high | Substantial deficit with limited recovery time |
| 6 | All other deficits | neutral | None of the high-pressure thresholds is reached |

For example, down 16 with 901 seconds is neutral; down 17 is high. Down 9
with exactly 900 seconds is high; down 8 is neutral unless 300 seconds or less
remain. The labels are ordinal, not evenly spaced numeric quantities.

## Risk capacity

Capacity means **score-cushion resilience to one fixed adverse scenario**:
conceding seven points without an intervening own score. Compute
`stressed_margin = score_differential - 7`.

| Original score differential | Stressed margin | Level | Interpretation |
|---|---|---|---|
| >= 8 | > 0 | high | Team would still lead after conceding seven points |
| = 7 | = 0 | neutral | Team would be tied after conceding seven points |
| <= 6 | < 0 | low | Team would trail after conceding seven points |

Seven points is an explicit stress-test assumption, not the predicted consequence
of every failed action. Capacity deliberately measures the score cushion only;
it does not measure recovery probability, remaining possessions, or timeout value.
Clock affects need, not capacity in this version. A team leading by one has low
need AND low capacity; a team trailing late has high need and low capacity.
Capacity therefore is not simply the inverse of need. High capacity is not a
recommendation to take risk, and low capacity is not a prohibition.

## Outputs and reproduction

Run from the repository root with standard-library Python (no dependencies):

```sh
python3 checkpoint8/risk_assessment/game_status_risk/game_status_risk.py
python3 -m unittest discover -s checkpoint8/risk_assessment/game_status_risk -p 'test_game_status_risk.py' -v
```

The script preserves the source CSV and writes
`nfl_fourth_down_cases_with_game_risk.csv`, retaining every original column and
adding:

- `game_status_risk_need`, `game_status_risk_capacity`: low/neutral/high.
- `game_status_risk_need_rule`, `game_status_risk_capacity_rule`: stable rule IDs.
- `game_status_risk_need_reason`, `game_status_risk_capacity_reason`: explanations
  containing actual state values and the triggering threshold.
- `game_status_margin_after_adverse_score`: signed margin after the stress test.
- `game_status_risk_rule_version`: `score_clock_capacity_v1`.

Override file paths with `--input` and `--output`. Thresholds are named constants
at the top of `game_status_risk.py`. If thresholds or rule meanings change, update
the version, this document, boundary tests, and regenerate the export. Freeze the
rules before evaluation rather than tuning them against reference best actions.
The original case CSV and its metadata remain unchanged; their hashes do not
cover this separate export. Regenerate this export after rebuilding the source.

These coarse rules ignore field position, timeouts, and the ability of an offered
action to produce the needed score. Need and capacity complement action EP and
branch dispersion; they must not be treated as an automatic fourth-down policy.
The original source CSV includes evaluation labels: when constructing prompts,
select permitted columns explicitly rather than passing the entire export.
