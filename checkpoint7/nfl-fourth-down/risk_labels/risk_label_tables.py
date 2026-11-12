"""Tables for the risk and reward labels proposed for system G, from the 2025 season only.

Lu Zhu proposed system G: system C plus a label of low, medium or high risk for each action.
By 12 November 2026 Joseph Catanzarite had suggested a first rule: a field goal's risk follows the
field position around 40 yards, and a try for a first down's risk follows it around 25 yards.
This script checks that rule against data and writes the tables in results/risk_label_tables.md.

Every number comes from the 2025 season, the training season of the trained-model baseline. The
200 test plays are all from 2026, so none of them is used. The five tables are:

1. nfl4th's chance that the field goal is good, by field position, on the 3,355 training plays.
2. nfl4th's chance of making the first down, by yards to go, on the same plays.
3. The same chance by field position.
4. The chance that a drive scores after a first down, by field position, from the 2025
   regular-season play-by-play.
5. A worked example of the gain and the cost of a try at 4th and 2 or 3, at two field positions.

It also gives the rule that puts each success chance shown in a system C prompt into one of three
risk levels, applied to plays c01 and c05.

Field position is yards to the opponent's goal line (nflfastR's yardline_100), as in the prompts.
The chances in tables 1 to 3 are the whole percentages a prompt would show (ml_baseline.shown_pct).

    export NFL_DATA=~/data/thea-nfl
    python risk_labels/risk_label_tables.py     # writes results/risk_label_tables.md
"""

import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY / "ml_baseline"))

CASES = STUDY / "cases_200" / "cases.json"
OUT_MD = STUDY / "results" / "risk_label_tables.md"
EXAMPLE_PLAYS = ("c01", "c05")

# A field goal is kicked from about 7 yards behind the line, and the goalposts stand at the back
# of the 10-yard end zone, so the kick is about 17 yards longer than the field position.
KICK_EXTRA_YARDS = 17

FIELD_BANDS = [(1, 10), (11, 20), (21, 30), (31, 40), (41, 50), (51, 99)]
TOGO_BANDS = [(1, 1), (2, 3), (4, 6), (7, 10), (11, 99)]
DRIVE_BANDS = [(lo, lo + 9) for lo in range(1, 91, 10)] + [(91, 99)]

# Risk levels for a success chance shown as a whole percentage, the same for every action.
LOW_FROM = 67  # 67% or more: low risk
HIGH_UP_TO = 33  # 33% or less: high risk; 34% to 66%: medium

# The worked example: a try at 4th and 2 or 3, at the opponent's 30 and at the team's own 30.
EXAMPLE_TOGO = (2, 3)
EXAMPLE_NEAR = (21, 30)  # band of the opponent's 30 (yardline_100 = 30)
EXAMPLE_FAR = (61, 70)  # band of the team's own 30 (yardline_100 = 70)


def band_label(band):
    lo, hi = band
    if hi == 99:
        return f"{lo} or more"
    return str(lo) if lo == hi else f"{lo}–{hi}"


def band_of(value, bands):
    """The band that holds value, or None when no band does."""
    for band in bands:
        if band[0] <= value <= band[1]:
            return band
    return None


def means_by_band(rows, key, values, bands):
    """In one pass over rows: for each band of rows[key], the count of rows and a dict with the
    mean of each column named in values."""
    if isinstance(values, str):
        raise TypeError("values must be a tuple of column names, not one string")
    sums = {b: [0, dict.fromkeys(values, 0.0)] for b in bands}
    for r in rows:
        b = band_of(r[key], bands)
        if b is not None:
            sums[b][0] += 1
            for v in values:
                sums[b][1][v] += r[v]
    nan = float("nan")
    return [
        (b, n, {v: (s[v] / n if n else nan) for v in values})
        for b, (n, s) in sums.items()
    ]


def column(means, value):
    """One column of a means_by_band result, as (band, count, mean) triples."""
    return [(b, n, m[value]) for b, n, m in means]


def average_by_band(rows, key, value, bands):
    """For each band of rows[key], the count of rows and the mean of rows[value]."""
    return column(means_by_band(rows, key, (value,), bands), value)


def pct(x):
    """A share from 0 to 1 as a whole percentage."""
    return round(x * 100)


def risk_level(shown_pct):
    """The risk level of an action whose chance of success the prompt shows as shown_pct."""
    if shown_pct >= LOW_FROM:
        return "low"
    if shown_pct <= HIGH_UP_TO:
        return "high"
    return "medium"


def prompt_chances(prompt):
    """The chance of making the first down and the chance the field goal is good, as shown."""
    first = re.search(r"Chance of making the first down: (\d+)%", prompt)
    fg = re.search(r"Chance the field goal is good: (\d+)%", prompt)
    if not first or not fg:
        raise ValueError("the prompt does not show both success chances")
    return int(first.group(1)), int(fg.group(1))


def try_example(convert, score_near, score_far):
    """Gain and cost of a try at the two places, from the rounded shares the tables show.

    A converted try keeps the ball near the same spot; a failed one gives the other team the ball
    there. At the opponent's 30 the other team would start at its own 30, and the reverse.
    """
    fail = round(1 - convert, 2)
    return {
        "near": {
            "gain": round(convert * score_near, 2),
            "cost": round(fail * score_far, 2),
        },
        "far": {
            "gain": round(convert * score_far, 2),
            "cost": round(fail * score_near, 2),
        },
        "fail": fail,
    }


def load_drive_rows(nfl_data):
    """First-down run and pass plays of the 2025 regular season, with how the drive ended."""
    import pandas as pd

    cols = ["season_type", "down", "play_type", "yardline_100", "fixed_drive_result"]
    d = pd.read_parquet(Path(nfl_data) / "nfl4th" / "pbp2025.parquet", columns=cols)
    d = d[(d.season_type == "REG") & (d.down == 1) & d.play_type.isin(["run", "pass"])]
    d = d.dropna(subset=["yardline_100", "fixed_drive_result"])
    return [
        {
            "yardline_100": int(y),
            "touchdown": float(r == "Touchdown"),
            "any_score": float(r in ("Touchdown", "Field goal")),
        }
        for y, r in zip(d.yardline_100, d.fixed_drive_result)
    ]


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def build(train, drives, cases):
    by_field = means_by_band(
        train, "yardline_100", ("fg_make_pct", "first_down_pct"), FIELD_BANDS
    )
    fg = column(by_field, "fg_make_pct")
    fd_field = column(by_field, "first_down_pct")
    fd_togo = average_by_band(train, "ydstogo", "first_down_pct", TOGO_BANDS)
    by_drive = means_by_band(
        drives, "yardline_100", ("touchdown", "any_score"), DRIVE_BANDS
    )
    td = column(by_drive, "touchdown")
    score = column(by_drive, "any_score")
    for name, averages in (
        ("field goal", fg),
        ("first down by yards to go", fd_togo),
        ("first down by field position", fd_field),
        ("drive scoring", score),
    ):
        for b, n, _ in averages:
            if n == 0:
                raise ValueError(
                    f"no plays in band {band_label(b)} of the {name} table"
                )

    # The example uses exactly the whole percentages tables 2 and 4 print, as shares.
    convert = round(dict((b, m) for b, _, m in fd_togo)[EXAMPLE_TOGO]) / 100
    score_by = dict((b, pct(m) / 100) for b, _, m in score)
    ex = try_example(convert, score_by[EXAMPLE_NEAR], score_by[EXAMPLE_FAR])

    def kick(b):
        lo, hi = b
        return (
            f"{lo + KICK_EXTRA_YARDS} or more"
            if hi == 99
            else f"{lo + KICK_EXTRA_YARDS}–{hi + KICK_EXTRA_YARDS}"
        )

    out = [
        "# Tables for the risk and reward labels of system G",
        "",
        "Written by `risk_labels/risk_label_tables.py`; do not edit by hand. Every number comes from "
        "the 2025 season. The 200 test plays are all from 2026, so none of them is used. Field "
        "position is yards to the opponent's goal line, as in the prompts.",
        "",
        f"## 1. Chance the field goal is good, by field position ({len(train):,} training plays)",
        "",
        table(
            [
                "Yards to the opponent's goal line",
                "Kick length",
                "Plays",
                "Average chance the kick is good",
            ],
            [(band_label(b), kick(b), f"{n:,}", f"{round(m)}%") for b, n, m in fg],
        ),
        "",
        "## 2. Chance of making the first down, by yards to go (same plays)",
        "",
        table(
            ["Yards to go", "Plays", "Average chance of making the first down"],
            [(band_label(b), f"{n:,}", f"{round(m)}%") for b, n, m in fd_togo],
        ),
        "",
        "## 3. Chance of making the first down, by field position (same plays)",
        "",
        table(
            [
                "Yards to the opponent's goal line",
                "Plays",
                "Average chance of making the first down",
            ],
            [(band_label(b), f"{n:,}", f"{round(m)}%") for b, n, m in fd_field],
        ),
        "",
        f"## 4. Chance the drive scores after a first down ({len(drives):,} first-down run and pass "
        "plays of the 2025 regular season)",
        "",
        "A score means the drive ends in a touchdown or a field goal. A long drive counts once at "
        "each spot where it had a first down.",
        "",
        table(
            [
                "Yards to the opponent's goal line",
                "First-down plays",
                "Touchdown",
                "Any score",
            ],
            [
                (band_label(b), f"{n:,}", f"{pct(t)}%", f"{pct(s)}%")
                for (b, n, t), (_, _, s) in zip(td, score)
            ],
        ),
        "",
        "## 5. Gain and cost of a try at 4th and 2 or 3",
        "",
        f"The chance of converting is the table 2 average, {convert:.2f}. The arithmetic "
        "uses the rounded shares the tables show. A failed try gives the other team the ball at the "
        "same spot.",
        "",
        table(
            ["", "At the opponent's 30", "At the team's own 30"],
            [
                (
                    "Gain: chance of converting × own chance of scoring after it",
                    f"{convert:.2f} × {score_by[EXAMPLE_NEAR]:.2f} = {ex['near']['gain']:.2f}",
                    f"{convert:.2f} × {score_by[EXAMPLE_FAR]:.2f} = {ex['far']['gain']:.2f}",
                ),
                (
                    "Cost: chance of failing × the other team's chance of scoring after it",
                    f"{ex['fail']:.2f} × {score_by[EXAMPLE_FAR]:.2f} = {ex['near']['cost']:.2f}",
                    f"{ex['fail']:.2f} × {score_by[EXAMPLE_NEAR]:.2f} = {ex['far']['cost']:.2f}",
                ),
            ],
        ),
        "",
        "## Risk levels from the success chances a system C prompt shows",
        "",
        table(
            ["Chance of success shown in the prompt", "Risk level"],
            [
                (f"{LOW_FROM}% or more", "Low"),
                (f"{HIGH_UP_TO + 1}% to {LOW_FROM - 1}%", "Medium"),
                (f"{HIGH_UP_TO}% or less", "High"),
            ],
        ),
        "",
        table(
            [
                "Play",
                "Down and distance",
                "Field position",
                "Try for a first down",
                "Field goal",
            ],
            [
                (
                    c["case_id"],
                    re.search(
                        r"Down and distance: (.*)", c["prompts"]["components"]
                    ).group(1),
                    re.search(
                        r"Field position: (.*)", c["prompts"]["components"]
                    ).group(1),
                    "{}%, {} risk".format(f, risk_level(f)),
                    "{}%, {} risk".format(g, risk_level(g)),
                )
                for c in cases
                if c["case_id"] in EXAMPLE_PLAYS
                for f, g in [prompt_chances(c["prompts"]["components"])]
            ],
        ),
        "",
    ]
    return "\n".join(out)


def main():
    if "NFL_DATA" not in os.environ:
        sys.exit(
            "Set NFL_DATA to the data folder first, for example: export NFL_DATA=~/data/thea-nfl"
        )
    import ml_baseline as mb

    nfl_data = os.environ["NFL_DATA"]
    plays, _ = mb.load_train(nfl_data)
    train = [p["x"] for p in plays]
    drives = load_drive_rows(nfl_data)
    cases = json.loads(CASES.read_text())["cases"]
    OUT_MD.write_text(build(train, drives, cases))
    print(f"wrote {OUT_MD.relative_to(STUDY)}")


if __name__ == "__main__":
    main()
