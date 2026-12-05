"""Time the expected-points calculation behind Condition C, and nfl4th on the same plays (the
300 plays, or all 449 with --plays 449), and write results/expected_points_time.json and .md.

The calculation is Lu Zhu's program in checkpoint8/risk_assessment/action_risk, imported and
not changed. This script loads the source data and the models once, then computes the expected
points of every available action on all the plays, 3 times. It checks each result against the
committed values the prompts were built from, so the time belongs to the right calculation.

The program's own full run also repeats parts of the calculation as a sensitivity check and
validates the model against published values. Neither feeds a prompt, so the timed part leaves
both out; the page gives the full run's time beside it.

nfl4th gives the success probabilities. costs/time_nfl4th.R times it on the same plays: it
loads the package, then calls it REPEATS + 1 times. The first call also downloads the schedule,
so the average leaves it out. nfl4th is timed twice, as it comes and with one thread, because
the expected-points program uses one thread. It needs R 4.3.3 with nfl4th 1.0.7 in
~/R/library, an internet connection, and NFL_DATA pointing at the folder that holds
nfl4th/pbp_all/play_by_play_2026.parquet.

With --plays 449 it times all 449 plays of the study, the 300 plus the 149 in cases_extra, and
writes results/expected_points_time_449.json and .md. The 300-play page stays as the record of
study log entry 77.

Run on this computer with the program's pinned packages, from checkpoint7/nfl-fourth-down:

    NFL_DATA=~/data/thea-nfl uvx --with-requirements ../../checkpoint8/risk_assessment/action_risk/requirements-ep-prototype.txt \\
        python costs/time_expected_points.py [--plays 449]
"""

import argparse
import csv
import json
import os
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
RISK = STUDY.parents[1] / "checkpoint8" / "risk_assessment"
OUT_JSON = STUDY / "results" / "expected_points_time.json"
OUT_MD = STUDY / "results" / "expected_points_time.md"
# (key, case file, plays, the committed expected points of those plays)
SETS = (
    (
        STUDY / "cases_200" / "key.json",
        STUDY / "cases_200" / "cases.json",
        200,
        RISK / "nfl_fourth_down_cases.csv",
    ),
    (
        STUDY / "cases_between" / "key.json",
        STUDY / "cases_between" / "cases.json",
        100,
        STUDY / "system_g" / "between_cases_with_ep.csv",
    ),
)
# All 449 plays: the 300 above and the 149 added on 30 November 2026 (study log entry 78).
SETS_449 = SETS + (
    (
        STUDY / "cases_extra" / "key.json",
        STUDY / "cases_extra" / "cases.json",
        149,
        STUDY / "system_g" / "extra_cases_with_ep.csv",
    ),
)
OUT_JSON_449 = STUDY / "results" / "expected_points_time_449.json"
OUT_MD_449 = STUDY / "results" / "expected_points_time_449.md"
REPEATS = 3
# Windows' system page of the study computer, read by Joseph Catanzarite on 30 November 2026. The
# program itself sees only the memory given to Linux under Windows (WSL 2).
INSTALLED_MEMORY_GB = 16
STUDY_PROCESSOR = "12th Gen Intel(R) Core(TM) i7-12700H"
TOLERANCE = 1e-5  # points; the prompts print two decimals
ACTIONS = ("go", "fg", "punt")


def load():
    """The plays of SETS joined to their game states, and the models: everything loaded once."""
    sys.path.insert(0, str(RISK / "action_risk"))
    import build_nfl_cases as cases_builder
    import ep_prototype as ep

    rows = []
    for key, cases_file, expected, _ in SETS:
        rows += cases_builder.build_rows(key, cases_file, expected)
    cases = ep.pd.DataFrame(rows)
    for field in ("first_down_prob", "fg_make_prob"):
        cases[field] = ep.pd.to_numeric(cases[field], errors="raise")
    pbp = ep.pd.read_parquet(
        ep.SOURCE / "play_by_play_2026.parquet", columns=ep.PBP_INPUTS
    )
    joined = cases.merge(
        pbp, on=["game_id", "play_id"], validate="one_to_one", suffixes=("", "_pbp")
    )
    if len(joined) != len(rows):
        raise ValueError("a play has no source game state")
    models = {
        "ep": ep.EPModel(),
        "fd": ep.load_raw_booster(ep.SOURCE / "fd_model.rds"),
        "punt": next(
            iter(ep.pyreadr.read_r(str(ep.SOURCE / "punt_data.rds")).values())
        ),
    }
    return ep, cases, joined, models


def calculate(ep, joined, models):
    """{(game_id, play_id): {action: expected points}}, with the program's own functions."""
    out = {}
    for _, row in joined.iterrows():
        state = {
            c: row[c + "_pbp"] if c + "_pbp" in row else row[c] for c in ep.PBP_INPUTS
        }
        points = {
            "go": ep.go_result(
                ep=models["ep"],
                fd=models["fd"],
                state=state,
                success_prob=row["first_down_prob"],
            )["ep"],
            "fg": ep.fg_result(models["ep"], state, row["fg_make_prob"])["ep"],
        }
        if row["punt_available"]:
            points["punt"] = ep.punt_result(models["ep"], models["punt"], state)["ep"]
        out[(row["game_id"], int(row["play_id"]))] = points
    return out


def committed():
    """The committed expected points, keyed as calculate() keys them."""
    out = {}
    for *_, path in SETS:
        with path.open(newline="", encoding="utf-8") as stream:
            for row in csv.DictReader(stream):
                out[(row["game_id"], int(row["play_id"]))] = {
                    a: float(row[f"{a}_ep"]) for a in ACTIONS if row[f"{a}_ep"] != ""
                }
    return out


def compare(computed, expected):
    """The largest difference in points; the plays and actions must be the same."""
    if set(computed) != set(expected):
        raise ValueError("the computed plays differ from the committed plays")
    largest, values = 0.0, 0
    for play, points in expected.items():
        if set(computed[play]) != set(points):
            raise ValueError(f"{play}: the computed actions differ")
        for action, value in points.items():
            largest = max(largest, abs(computed[play][action] - value))
            values += 1
    if largest > TOLERANCE:
        raise ValueError(f"expected points differ by up to {largest}")
    return largest, values


def nfl_parquet():
    """The play-by-play file nfl4th is timed on; stops with a message when it is not there."""
    sys.path.insert(0, str(HERE))
    import time_nfl4th as nfl

    nfl_data = os.environ.get("NFL_DATA")
    if not nfl_data:
        sys.exit("set NFL_DATA to the folder that holds nfl4th/pbp_all")
    parquet = (
        Path(nfl_data) / "nfl4th" / "pbp_all" / f"play_by_play_{nfl.SEASON}.parquet"
    )
    if not parquet.is_file():
        sys.exit(f"no play-by-play file at {parquet}")
    return parquet


def time_nfl4th_on_the_plays():
    """{"as it comes": times, "one thread": times} of nfl4th on the plays of SETS."""
    parquet = nfl_parquet()
    import pandas as pd
    import time_nfl4th as nfl

    fourth = pd.read_parquet(parquet).query("down == 4")
    wanted = set()
    for key, *_ in SETS:
        wanted |= nfl.study_plays(key)
    plays = fourth[
        [(g, int(p)) in wanted for g, p in zip(fourth.game_id, fourth.play_id)]
    ]
    if len(plays) != len(wanted):
        sys.exit(f"found {len(plays)} of the {len(wanted)} plays")
    out = {}
    with tempfile.TemporaryDirectory(prefix="nfl4th_time_") as work:
        src = Path(work) / "plays.csv"
        plays.to_csv(src, index=False)
        for label, extra in (
            ("as it comes", {}),
            ("one thread", {"OMP_NUM_THREADS": "1"}),
        ):
            times = Path(work) / "times.json"
            done = subprocess.run(
                ["Rscript", str(nfl.R_SCRIPT), str(src), str(times), str(REPEATS + 1)],
                capture_output=True,
                text=True,
                env={**os.environ, **extra},
            )
            if done.returncode != 0:
                sys.exit(f"Rscript failed:\n{done.stdout}\n{done.stderr}")
            out[label] = json.loads(times.read_text(encoding="utf-8"))
    return out


def computing_calls(times):
    """nfl4th's calls without the first, which also downloads the schedule."""
    return times["call_seconds"][1:]


def run():
    nfl_parquet()  # before any timing, so a missing setting does not waste a run
    start = time.perf_counter()
    ep, cases, joined, models = load()
    load_seconds = time.perf_counter() - start
    calls = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        computed = calculate(ep, joined, models)
        calls.append(time.perf_counter() - start)
    largest, values = compare(computed, committed())
    start = time.perf_counter()
    ep.calculate_cases(cases)
    full_seconds = time.perf_counter() - start
    sys.path.insert(0, str(HERE))
    from time_nfl4th import machine

    return {
        "run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "machine": machine(),
        "xgboost": ep.xgb.__version__,
        "plays": len(computed),
        "expected_points_checked": values,
        "largest_difference_points": largest,
        "load_seconds": load_seconds,
        "call_seconds": calls,
        "full_program_seconds": full_seconds,
        "nfl4th": time_nfl4th_on_the_plays(),
    }


def seconds_per_play(result):
    return statistics.fmean(result["call_seconds"]) / result["plays"]


def computer_sentences(machine):
    """What the program cannot see for itself is stated only for the study computer."""
    study = machine.get("processor") == STUDY_PROCESSOR and (
        "microsoft" in machine.get("system", "").lower()
    )
    known = (
        f"The computer has {INSTALLED_MEMORY_GB} GB of memory installed. The runs used "
        "Linux under Windows (WSL 2), which had the smaller amount given above. "
    )
    return (known if study else "") + "No graphics card was used."


def page(result):
    m = result["machine"]
    mean = statistics.fmean(result["call_seconds"])
    return "\n".join(
        [
            f"# Time of the expected points and of nfl4th on the {result['plays']} plays",
            "",
            "Written by costs/time_expected_points.py. Do not edit by hand.",
            "",
            f"Lu Zhu's expected-points program with xgboost {result['xgboost']} on one thread, "
            f"on {m.get('processor', 'an unrecorded processor')} with "
            f"{m['logical_cores']} logical cores and {m.get('memory_gb', '?')} GB of memory. "
            f"Run {result['run_utc']}. It runs on this computer, so it has no fee per call.",
            "",
            "| Plays | Loading once (seconds) | Calculation, average of "
            f"{len(result['call_seconds'])} (seconds) | Seconds per play | "
            "The program's full run (seconds) |",
            "|---|---|---|---|---|",
            f"| {result['plays']} | {result['load_seconds']:.1f} | {mean:.2f} | "
            f"{seconds_per_play(result):.4f} | {result['full_program_seconds']:.1f} |",
            "",
            f"All {result['expected_points_checked']:,} computed values agree with the "
            f"committed values behind the prompts to within "
            f"{result['largest_difference_points']:.1e} points.",
            "",
            computer_sentences(m),
            "",
            "## nfl4th on the same plays",
            "",
            "The expected-points calculation takes each play's success probabilities from "
            "nfl4th as given. This table times the full nfl4th run that gives them. Its first "
            "call also downloads the schedule, so the average leaves it out. Times on other "
            "numbers of plays are in [nfl4th_time.md](nfl4th_time.md).",
            "",
            "| nfl4th run | Plays | Loading the package (seconds) | Computing calls, "
            "average (seconds) | Seconds per play |",
            "|---|---|---|---|---|",
            *(
                f"| {label} | {n['plays']} | {n['load_seconds']:.1f} | "
                f"{statistics.fmean(computing_calls(n)):.2f} | "
                f"{statistics.fmean(computing_calls(n)) / n['plays']:.4f} |"
                for label, n in result["nfl4th"].items()
            ),
            "",
        ]
    )


def write(result, json_path=OUT_JSON, md_path=OUT_MD):
    json_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(page(result), encoding="utf-8")


def main(argv=None):
    global SETS
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--plays", choices=("300", "449"), default="300")
    args = parser.parse_args(argv)
    if args.plays == "449":
        saved, SETS = SETS, SETS_449
        try:
            result = run()
        finally:
            SETS = saved  # the 300-play sets stay the module's default
        write(result, OUT_JSON_449, OUT_MD_449)
    else:
        result = run()
        write(result)
    print(page(result))


if __name__ == "__main__":
    main()
