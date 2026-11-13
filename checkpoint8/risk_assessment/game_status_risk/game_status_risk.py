"""Deterministic regulation-game risk labels. See GAME_STATUS_RISK.md."""

import argparse
import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULE_VERSION = "score_clock_capacity_v1"
# Inclusive thresholds, expressed in points and seconds remaining.
LARGE_DEFICIT = 17
LATE_SECONDS = 900
LATE_DEFICIT = 9
URGENT_SECONDS = 300
ADVERSE_POINTS = 7


def classify_game_status(score_differential, game_seconds_remaining):
    """Classify from the deciding team's perspective; no action or label inputs."""
    for name, value in (("score_differential", score_differential),
                        ("game_seconds_remaining", game_seconds_remaining)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be a finite integer")
        if not math.isfinite(value) or value != int(value):
            raise ValueError(f"{name} must be a finite integer")
    margin = int(score_differential)
    seconds = int(game_seconds_remaining)
    if not 0 < seconds <= 3600:
        raise ValueError("Requires 1–3600 seconds remaining in regulation; overtime is unsupported")
    deficit = max(0, -margin)

    # First matching rule wins; reasons report the exact triggering threshold.
    if margin > 0:
        need, rule = "low", "leading"
        reason = f"Leading by {margin} points; no current deficit to recover."
    elif margin == 0:
        need, rule = "neutral", "tied"
        reason = "The score is tied; score and clock alone establish no catch-up pressure."
    elif deficit >= LARGE_DEFICIT:
        need, rule = "high", "large_deficit"
        reason = (f"Trailing by {deficit} points, at least {LARGE_DEFICIT}; "
                  "the large deficit creates high catch-up pressure regardless of the clock.")
    elif seconds <= URGENT_SECONDS:
        need, rule = "high", "urgent_deficit"
        reason = (f"Trailing by {deficit} points with {seconds} seconds remaining "
                  f"(at most {URGENT_SECONDS}); limited time creates high catch-up pressure.")
    elif seconds <= LATE_SECONDS and deficit >= LATE_DEFICIT:
        need, rule = "high", "late_deficit"
        reason = (f"Trailing by {deficit} points (at least {LATE_DEFICIT}) with "
                  f"{seconds} seconds remaining (at most {LATE_SECONDS}); "
                  "the deficit and limited time create high catch-up pressure.")
    else:
        need, rule = "neutral", "manageable_deficit"
        reason = (f"Trailing by {deficit} points with {seconds} seconds remaining; "
                  f"the deficit is below {LARGE_DEFICIT}, more than {URGENT_SECONDS} seconds remain, "
                  f"and the combined deficit >= {LATE_DEFICIT} / time <= {LATE_SECONDS} rule is not met.")

    stressed_margin = margin - ADVERSE_POINTS
    if stressed_margin > 0:
        capacity, capacity_rule = "high", "still_leading_after_adverse_score"
        capacity_reason = f"After conceding {ADVERSE_POINTS} points, the team would still lead by {stressed_margin}; a score cushion remains."
    elif stressed_margin == 0:
        capacity, capacity_rule = "neutral", "tied_after_adverse_score"
        capacity_reason = f"After conceding {ADVERSE_POINTS} points, the team would be tied; the lead absorbs exactly the assumed adverse score."
    else:
        capacity, capacity_rule = "low", "trailing_after_adverse_score"
        capacity_reason = f"After conceding {ADVERSE_POINTS} points, the team would trail by {-stressed_margin}; no lead would remain to protect."

    return {
        "game_status_risk_need": need,
        "game_status_risk_need_rule": rule,
        "game_status_risk_need_reason": reason,
        "game_status_risk_capacity": capacity,
        "game_status_risk_capacity_rule": capacity_rule,
        "game_status_risk_capacity_reason": capacity_reason,
        "game_status_margin_after_adverse_score": stressed_margin,
        "game_status_risk_rule_version": RULE_VERSION,
    }


def export_cases(source, destination):
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve():
        raise ValueError("Output must differ from the source CSV")
    with source.open(newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames
        if not fields or not {"score_differential", "game_seconds_remaining"} <= set(fields):
            raise ValueError("Missing required game-state columns")
        rows = []
        for line, row in enumerate(reader, start=2):
            try:
                labels = classify_game_status(float(row["score_differential"]),
                                              float(row["game_seconds_remaining"]))
            except (ValueError, TypeError) as exc:
                raise ValueError(f"CSV line {line}: {exc}") from exc
            rows.append({**row, **labels})
    extra = list(classify_game_status(0, 3600))
    if set(extra) & set(fields):
        raise ValueError("Source already contains classification columns")
    with destination.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields + extra)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE.parent / "nfl_fourth_down_cases.csv")
    parser.add_argument("--output", type=Path, default=HERE.parent / "nfl_fourth_down_cases_with_game_risk.csv")
    args = parser.parse_args()
    count = export_cases(args.input, args.output)
    print(f"Wrote {count} classified cases to {args.output}")
