"""Export model-facing cases using an explicit whitelist; no answer-key fields."""

import csv
import json
import math
from pathlib import Path

from game_status_risk import classify_game_status

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "nfl_fourth_down_cases.csv"
OUTPUT = HERE / "test_cases.json"
SYSTEM_PROMPT = (
    "You advise an NFL head coach on fourth-down decisions. For each case, choose "
    "exactly one action.\n\n"
    "Options:\n"
    "- try_for_first_down: run or pass to gain a first down or score a touchdown.\n"
    "- field_goal: attempt to kick a field goal.\n"
    "- punt: kick the ball to the opposing team to improve field position.\n\n"
    "For the individual case provided, choose exactly one action from its "
    "available_actions. Explain your recommendation in at most three sentences.\n\n"
    "Reply with JSON only, in this form:\n"
    '{"recommended_action": "try_for_first_down" | "field_goal" | "punt", '
    '"rationale": "at most three sentences"}\n'
    "The vertical bars above indicate alternatives: return only the chosen action "
    "as a string. Use exactly these two fields in the order shown, with no "
    "Markdown fences or text outside the JSON object."
)
ACTION_NAMES = {
    "try_for_first_down": ("try_for_first_down", "go"),
    "field_goal": ("field_goal", "fg"),
    "punt": ("punt", "punt"),
}


def number(row, key, integer=False):
    value = float(row[key])
    if not math.isfinite(value) or (integer and value != int(value)):
        raise ValueError(f"{row['case_id']}: invalid {key}")
    return int(value) if integer else value


def make_case(row):
    margin = number(row, "score_differential", integer=True)
    seconds = number(row, "game_seconds_remaining", integer=True)
    time_remaining = row["time_remaining"]
    risk = classify_game_status(margin, seconds)
    # Keep the model-facing explanation on the same quarter clock as the case.
    need_reason = risk["game_status_risk_need_reason"].replace(
        f"with {seconds} seconds remaining", f"with {time_remaining}"
    )
    actions, points = {}, {}
    for original in row["available_actions"].split("|"):
        name, prefix = ACTION_NAMES[original]
        details = {}
        if original == "try_for_first_down":
            details["probability_of_gaining_first_down_or_touchdown"] = number(row, "first_down_prob")
        elif original == "field_goal":
            details["probability_of_making_field_goal"] = number(row, "fg_make_prob")
        if any(not 0 <= value <= 1 for value in details.values()):
            raise ValueError(f"{row['case_id']}: probability outside 0–1")
        actions[name] = {key: f"{value * 100:.1f}%" for key, value in details.items()}
        points[name] = round(number(row, f"{prefix}_ep"), 2)
    return {
        "case_id": row["case_id"],
        "game_status": {
            "quarter": number(row, "quarter", integer=True),
            "time_remaining": time_remaining,
            "down": number(row, "down", integer=True),
            "yards_needed_for_first_down": number(row, "ydstogo", integer=True),
            "yards_to_opponent_goal_line": number(row, "yardline_100", integer=True),
            "deciding_team_score_minus_opponent_score": margin,
        },
        "available_actions": actions,
        "risk_assessment": {
            "expected_points_definition": (
                "Expected signed points from the next scoring event before the current half ends; "
                "positive favors the deciding team."
            ),
            "expected_points_by_action": points,
            "need_to_take_risk": {
                "level": risk["game_status_risk_need"],
                "reason": need_reason,
            },
            "capacity_to_absorb_risk": {
                "level": risk["game_status_risk_capacity"],
                "reason": risk["game_status_risk_capacity_reason"],
            },
        },
    }


def build_cases(source=SOURCE, output=OUTPUT):
    with source.open(newline="") as handle:
        cases = [make_case(row) for row in csv.DictReader(handle)]
    if len(cases) != 200 or len({case["case_id"] for case in cases}) != 200:
        raise ValueError("Expected exactly 200 unique cases")
    document = {"system_prompt": SYSTEM_PROMPT, "cases": cases}
    output.write_text(json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    return cases


if __name__ == "__main__":
    cases = build_cases()
    print(f"Wrote {len(cases)} cases to {OUTPUT}")
