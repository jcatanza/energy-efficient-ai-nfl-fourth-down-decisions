# One play's prompts in the five Conditions

The program `paper_emc2/sample_prompts.py` writes this page from the saved case files and replies.

Every prompt of Conditions A to E is saved word for word in the case files of `checkpoint7/nfl-fourth-down/`. They are in the folders `cases_200/`, `cases_between/` and `cases_extra/`. Each play's `prompts` holds one prompt per condition, named as in the table of names in the repository's README. The files `cases_reordered.json`, `cases_rotation2.json` and `cases_rotation3.json` hold the same prompts with the actions in other orders; for the first 200 plays they are in `position/`. The large models answered the same prompts in Conditions A and B.

Each saved reply records the SHA-256 checksum of the prompt it answered. The program checks every reply file in `results/`. All 217,942 saved replies in Conditions A to E carry the checksum of a saved prompt of their play and condition. The check ties a reply to its play and condition, not to the order of its actions. It leaves out the judges' runs and the reason-first trial, whose prompts differ by design. It also skips the replies that record no checksum, none of them in the paper.

Below are the five prompts of play `c02` (`cases_200/cases.json`), with the actions in the usual order. Under each heading are the prompt's checksum and the number of saved replies that answered that exact prompt.

## Condition A (`none`)

Checksum `fa68dae6803a37430991ee933ec84787331228c4c58b2596c4f923d466b5a40e`: 116 saved replies.

```text
You are a decision-support assistant for an NFL head coach. It is a fourth-down play. Choose exactly one action.

Actions:
- try_for_first_down: run or pass to gain the yards needed for a first down.
- field_goal: attempt a field goal.
- punt: kick the ball to the other team.

Game situation:
- Quarter: 4
- Time left in the quarter: 0:21
- Down and distance: 4th and 1
- Field position: opponent's 36-yard line
- Score: your team trails by 1 point

Reply with JSON only, in this form:
{"recommended_action": "try_for_first_down" | "field_goal" | "punt", "rationale": "at most three sentences"}

```

## Condition B (`components`)

Checksum `60fe7e0eed5e3b6871fdeb3b107697c0bcb35fadddb9b3f9deae7a264ba6f6f3`: 117 saved replies.

```text
You are a decision-support assistant for an NFL head coach. It is a fourth-down play. Choose exactly one action.

Actions:
- try_for_first_down: run or pass to gain the yards needed for a first down.
- field_goal: attempt a field goal.
- punt: kick the ball to the other team.

Game situation:
- Quarter: 4
- Time left in the quarter: 0:21
- Down and distance: 4th and 1
- Field position: opponent's 36-yard line
- Score: your team trails by 1 point

Estimates from a statistical model:
- Chance of making the first down: 67%
- Chance the field goal is good: 70%

Reply with JSON only, in this form:
{"recommended_action": "try_for_first_down" | "field_goal" | "punt", "rationale": "at most three sentences"}

```

## Condition C (`risk_no_labels`)

Checksum `30303fdc5ad10a59db4f02da77e7bf9c1dc58a515f84189d8c84cd302063a987`: 45 saved replies.

```text
You are a decision-support assistant for an NFL head coach. It is a fourth-down play. Choose exactly one action.

Actions:
- try_for_first_down: run or pass to gain the yards needed for a first down.
- field_goal: attempt a field goal.
- punt: kick the ball to the other team.

Game situation:
- Quarter: 4
- Time left in the quarter: 0:21
- Down and distance: 4th and 1
- Field position: opponent's 36-yard line
- Score: your team trails by 1 point

Estimates from a statistical model:
- Chance of making the first down: 67%
- Chance the field goal is good: 70%
- Expected points after a try for a first down: 1.43
- Expected points after a field goal: 1.95
- Expected points after a punt: 0.04

Expected points definition: Expected signed points from the next scoring event before the current half ends; positive favors the deciding team.

Reply with JSON only, in this form:
{"recommended_action": "try_for_first_down" | "field_goal" | "punt", "rationale": "at most three sentences"}

```

## Condition D (`heuristics_b`)

Checksum `16d6826541061a6a87030c77660de9081f4c514edf72864739182865b615d3b6`: 42 saved replies.

```text
You are a decision-support assistant for an NFL head coach. It is a fourth-down play. Choose exactly one action.

Actions:
- try_for_first_down: run or pass to gain the yards needed for a first down.
- field_goal: attempt a field goal.
- punt: kick the ball to the other team.

Game situation:
- Quarter: 4
- Time left in the quarter: 0:21
- Down and distance: 4th and 1
- Field position: opponent's 36-yard line
- Score: your team trails by 1 point

Rules of thumb for fourth down:
1. On 4th and 1, try for the first down. This is the best choice almost anywhere on the field.
2. On 4th and 2 or 3, try for the first down.
3. From the opponent's 41-yard line to the 50-yard line, try for the first down when 10 or fewer yards are needed. With 11 or more yards to go, punt.
4. At the opponent's 40-yard line or closer, with 4 or more yards to go, kick a field goal.
5. On your own side of the field, with 4 or more yards to go, punt. The exception: from your own 40-yard line to your own 49, with 4 to 6 yards to go, try for the first down.
6. In the last five minutes of the fourth quarter, when your team trails by 4 or more points, try for the first down. A field goal does not catch up, and after a punt your team may not get the ball back in time.
When rule 6 applies, follow it instead of the other rules.

Reply with JSON only, in this form:
{"recommended_action": "try_for_first_down" | "field_goal" | "punt", "rationale": "at most three sentences"}

```

## Condition E (`heuristics_c`)

Checksum `77ad467f42c4eac0ebd7c6ce43ec724151bf61bf1201930db57bcefef764ef98`: 42 saved replies.

```text
You are a decision-support assistant for an NFL head coach. It is a fourth-down play. Choose exactly one action.

Actions:
- try_for_first_down: run or pass to gain the yards needed for a first down.
- field_goal: attempt a field goal.
- punt: kick the ball to the other team.

Game situation:
- Quarter: 4
- Time left in the quarter: 0:21
- Down and distance: 4th and 1
- Field position: opponent's 36-yard line
- Score: your team trails by 1 point

Estimates from a statistical model:
- Chance of making the first down: 67%
- Chance the field goal is good: 70%

Rules of thumb for fourth down:
1. On 4th and 1, try for the first down. This is the best choice almost anywhere on the field.
2. On 4th and 2 or 3, try for the first down.
3. From the opponent's 41-yard line to the 50-yard line, try for the first down when 10 or fewer yards are needed. With 11 or more yards to go, punt.
4. At the opponent's 40-yard line or closer, with 4 or more yards to go, kick a field goal.
5. On your own side of the field, with 4 or more yards to go, punt. The exception: from your own 40-yard line to your own 49, with 4 to 6 yards to go, try for the first down.
6. In the last five minutes of the fourth quarter, when your team trails by 4 or more points, try for the first down. A field goal does not catch up, and after a punt your team may not get the ball back in time.
When rule 6 applies, follow it instead of the other rules.

Reply with JSON only, in this form:
{"recommended_action": "try_for_first_down" | "field_goal" | "punt", "rationale": "at most three sentences"}

```
