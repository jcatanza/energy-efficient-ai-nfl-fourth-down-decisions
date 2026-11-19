"""Gather every model reply of the NFL fourth-down study into one CSV file.

Lu Zhu asked on 13 November 2026 for the raw results of the experiments in one CSV file. This
script writes results/all_replies.csv, with one row per model call from every run file a scorer
reads, and results/all_replies_runs.md, which counts each run's rows. all_replies/README.md
says what each column holds.

Each row takes the last record written for its call, as the scorers do: a repeated call leaves
its earlier failed record in the run file, and those earlier records are not rows here. Each
call is one row, and the build stops if a call appears twice. So trial.jsonl and
trial_large.jsonl are not read: their calls are the rows of trial_200.jsonl and
trial_large_200.jsonl on c01 to c50. A valid reply is scored against the answer key exactly as
score_trial.py scores it. A check confirms that the small models' rows on c01 to c50 equal
results/scored_calls.csv and that the rows behind results/scores_200.md equal
results/scored_calls_200.csv; the build stops if either differs.

The reply's reason, its full text and any reasoning text stay in the run files, which keeps
this file small enough to open in a spreadsheet. Two kinds of file are left out:
results/date_test.jsonl, which asks the models about game dates and makes no fourth-down
decision, and the baselines that use no language model. The trained models' choices are in
results/ml_baseline_choices.csv, and rules_page/score_rules_2026.py scores the heuristics program.

    python all_replies/build_all_replies.py
"""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "scores_200"))

import score_trial as st  # noqa: E402
import score_200 as s2  # noqa: E402

RESULTS = STUDY / "results"
OUT_CSV = RESULTS / "all_replies.csv"
OUT_MD = RESULTS / "all_replies_runs.md"
STUDY_50, TEST_200, BETWEEN_100 = (
    "50 study plays",
    "200 test plays",
    "100 between plays",
)
# The 50 study plays are c01 to c50 of the 200 test plays, with the same key entries (a test
# checks this), so both read the 200-play key.
KEYS = {
    STUDY_50: STUDY / "cases_200" / "key.json",
    TEST_200: STUDY / "cases_200" / "key.json",
    BETWEEN_100: STUDY / "cases_between" / "key.json",
}
NIMBLE_ORDERS = {
    "usual": "usual order",
    "reversed": "actions in reverse order",
    "rotation 2": "actions in rotation 2",
    "rotation 3": "actions in rotation 3",
}
# (run file in results/, the plays it asks about, the run's name), in the order they ran.
# trial.jsonl (the trial of 8 November) and trial_large.jsonl (the large models on the 50 plays)
# are left out: trial_200.jsonl and trial_large_200.jsonl hold the same calls, with the same
# timestamps, as their rows on c01 to c50.
COPIED_INTO = {
    "trial.jsonl": "trial_200.jsonl",
    "trial_large.jsonl": "trial_large_200.jsonl",
}
# The record files in results/ that hold no model's fourth-down reply: the judges' verdicts on
# the reasons, the natural-language-inference check of the reasons, and the date test.
NOT_REPLIES = {
    "judge.jsonl",
    "judge_200.jsonl",
    "judge_reason_first.jsonl",
    "weaker_judge.jsonl",
    "weaker_judge_all.jsonl",
    "nli.jsonl",
    "date_test.jsonl",
}
# System G's run files (condition "risk", study log entries 46, 48 and 53): the seven OpenRouter
# models', Qwen 2.5 7B's from Colab (ending in _qwen_colab) and Qwen3.5-9B's (ending in _qwen).
# Every G run is in. The files are not in RUNS yet: they join it, and so the table of all
# replies and the repeated-reason count, in a change of their own (open item 24). Until then
# real_mix/score_system_g.py alone reads them.
G_PENDING = {
    f"trial_g_{plays}_{order}{host}.jsonl"
    for plays, orders in (
        ("200", ("usual", "reversed", "rotation2", "rotation3")),
        ("between", ("usual", "reordered", "rotation2", "rotation3")),
    )
    for order in orders
    for host in ("", "_qwen_colab", "_qwen")
}
# The heuristics trials' run files (conditions heuristics_b and heuristics_c, study log entries 54
# and 56): the eight OpenRouter models' replies, one file per part, and Qwen 2.5 7B's from Colab
# (ending in _qwen_colab) once its run is in. Like G's files, they join RUNS in a change of their
# own; until then real_mix/score_heuristics.py alone reads them.
HEURISTICS_PENDING = {
    f"trial_heuristics_{plays}_{order}{host}.jsonl"
    for plays, orders in (
        ("200", ("usual", "reversed", "rotation2", "rotation3")),
        ("between", ("usual", "reordered", "rotation2", "rotation3")),
    )
    for order in orders
    for host in ("", "_qwen_colab")
}
RUNS = (
    ("trial_reason_first.jsonl", STUDY_50, "Reason before choice"),
    ("trial_large_pilot.jsonl", STUDY_50, "Large models, pilot"),
    ("trial_200.jsonl", TEST_200, "Small models"),
    ("trial_200_qwen_colab.jsonl", TEST_200, "Qwen 2.5 7B on Colab"),
    ("trial_reasoning_pilot.jsonl", TEST_200, "Reasoning models, pilot"),
    ("trial_reasoning_200_qwen.jsonl", TEST_200, "Reasoning models"),
    ("trial_reasoning_200_rest.jsonl", TEST_200, "Reasoning models"),
    ("trial_large_200.jsonl", TEST_200, "Large models"),
    ("trial_200_position.jsonl", TEST_200, "System D, actions in reverse order"),
    (
        "trial_200_position_bc.jsonl",
        TEST_200,
        "Systems B and C, actions in reverse order",
    ),
    (
        "trial_200_position_bc_gemma4.jsonl",
        TEST_200,
        "Systems B and C, actions in reverse order",
    ),
    (
        "trial_200_rotation2_bc.jsonl",
        TEST_200,
        "Systems B and C, actions in rotation 2",
    ),
    (
        "trial_200_rotation3_bc.jsonl",
        TEST_200,
        "Systems B and C, actions in rotation 3",
    ),
    (
        "trial_200_usual_rerun_bc.jsonl",
        TEST_200,
        "Systems B and C, usual order, asked again on 11 November",
    ),
    (
        "colab_gemma4/trial_200_gemma4_colab_awq-4bit_pilot.jsonl",
        TEST_200,
        "Gemma 4 26B A4B on Colab, 4-bit, pilot",
    ),
    (
        "colab_gemma4/trial_200_gemma4_colab_awq-4bit_full.jsonl",
        TEST_200,
        "Gemma 4 26B A4B on Colab, 4-bit",
    ),
    ("trial_between_usual.jsonl", BETWEEN_100, "Usual order"),
    ("trial_between_usual_gemma4.jsonl", BETWEEN_100, "Usual order"),
    ("trial_between_reordered.jsonl", BETWEEN_100, "Actions in reverse order"),
    ("trial_between_reordered_gemma4.jsonl", BETWEEN_100, "Actions in reverse order"),
    ("trial_between_rotation2.jsonl", BETWEEN_100, "Actions in rotation 2"),
    ("trial_between_rotation2_gemma4.jsonl", BETWEEN_100, "Actions in rotation 2"),
    ("trial_between_rotation3.jsonl", BETWEEN_100, "Actions in rotation 3"),
    ("trial_between_rotation3_gemma4.jsonl", BETWEEN_100, "Actions in rotation 3"),
    # 15 November 2026: the between plays for every model still in the study, and the orders of
    # the every-order test that the models lacked (study log entry 43).
    ("trial_between_usual_large.jsonl", BETWEEN_100, "Usual order"),
    ("trial_between_usual_reasoning_rest.jsonl", BETWEEN_100, "Usual order"),
    ("trial_between_usual_reasoning_qwen.jsonl", BETWEEN_100, "Usual order"),
    ("trial_between_usual_qwen_colab.jsonl", BETWEEN_100, "Usual order, Qwen 2.5 7B on Colab"),
    ("trial_between_reordered_more_models.jsonl", BETWEEN_100, "Actions in reverse order"),
    ("trial_between_rotation2_more_models.jsonl", BETWEEN_100, "Actions in rotation 2"),
    ("trial_between_rotation3_more_models.jsonl", BETWEEN_100, "Actions in rotation 3"),
    (
        "trial_between_reordered_qwen_colab.jsonl",
        BETWEEN_100,
        "Actions in reverse order, Qwen 2.5 7B on Colab",
    ),
    (
        "trial_between_rotation2_qwen_colab.jsonl",
        BETWEEN_100,
        "Actions in rotation 2, Qwen 2.5 7B on Colab",
    ),
    (
        "trial_between_rotation3_qwen_colab.jsonl",
        BETWEEN_100,
        "Actions in rotation 3, Qwen 2.5 7B on Colab",
    ),
    ("trial_200_reversed_more_models.jsonl", TEST_200, "Actions in reverse order"),
    ("trial_200_rotation2_more_models.jsonl", TEST_200, "Actions in rotation 2"),
    ("trial_200_rotation3_more_models.jsonl", TEST_200, "Actions in rotation 3"),
    (
        "trial_200_reversed_qwen_colab.jsonl",
        TEST_200,
        "Actions in reverse order, Qwen 2.5 7B on Colab",
    ),
    (
        "trial_200_rotation2_qwen_colab.jsonl",
        TEST_200,
        "Actions in rotation 2, Qwen 2.5 7B on Colab",
    ),
    (
        "trial_200_rotation3_qwen_colab.jsonl",
        TEST_200,
        "Actions in rotation 3, Qwen 2.5 7B on Colab",
    ),
    # 16 November 2026: Qwen3.5-9B with reasoning on, in the three orders it lacked
    # (study log entry 51).
    (
        "trial_between_reordered_reasoning_qwen.jsonl",
        BETWEEN_100,
        "Actions in reverse order, Qwen3.5-9B with reasoning on",
    ),
    (
        "trial_between_rotation2_reasoning_qwen.jsonl",
        BETWEEN_100,
        "Actions in rotation 2, Qwen3.5-9B with reasoning on",
    ),
    (
        "trial_between_rotation3_reasoning_qwen.jsonl",
        BETWEEN_100,
        "Actions in rotation 3, Qwen3.5-9B with reasoning on",
    ),
    (
        "trial_200_reversed_reasoning_qwen.jsonl",
        TEST_200,
        "Actions in reverse order, Qwen3.5-9B with reasoning on",
    ),
    (
        "trial_200_rotation2_reasoning_qwen.jsonl",
        TEST_200,
        "Actions in rotation 2, Qwen3.5-9B with reasoning on",
    ),
    (
        "trial_200_rotation3_reasoning_qwen.jsonl",
        TEST_200,
        "Actions in rotation 3, Qwen3.5-9B with reasoning on",
    ),
    # Nimble and its base model score each prompt once on Colab, with no text and no seeds
    # (colab/run_nimble.py; study log entry 37).
    (
        "colab_nimble/pilot/nimble_200_usual.jsonl",
        TEST_200,
        "Nimble and its base model on Colab, pilot",
    ),
    *(
        (
            f"colab_nimble/full/nimble_{ps}_{order.replace(' ', '')}.jsonl",
            TEST_200 if ps == "200" else BETWEEN_100,
            f"Nimble and its base model on Colab, {NIMBLE_ORDERS[order]}",
        )
        for ps in ("200", "between")
        for order in ("usual", "reversed", "rotation 2", "rotation 3")
    ),
    # Tev1 4B, Tev1 0.8B and their Qwen3.5 base models, scored the same way on Colab
    # (colab/run_tev1.py; study log entry 42).
    (
        "colab_tev1/pilot/tev1_200_usual.jsonl",
        TEST_200,
        "Tev1 and its base models on Colab, pilot",
    ),
    *(
        (
            f"colab_tev1/full/tev1_{ps}_{order.replace(' ', '')}.jsonl",
            TEST_200 if ps == "200" else BETWEEN_100,
            f"Tev1 and its base models on Colab, {NIMBLE_ORDERS[order]}",
        )
        for ps in ("200", "between")
        for order in ("usual", "reversed", "rotation 2", "rotation 3")
    ),
)
# Qwen 2.5 7B's OpenRouter replies on the 200 plays: OpenRouter answered only 1,259 of its
# 1,800 calls, so results/scores_200.md takes this model's replies from the Colab run instead.
RENAMED = {
    (
        "trial_200.jsonl",
        s2.QWEN,
    ): "Qwen 2.5 7B on OpenRouter, replaced by the Colab run",
}
STATE = ("quarter", "quarter_seconds", "ydstogo", "yardline_100", "score_differential")
FIELDS = (
    "plays",
    "run",
    "run_file",
    "case_id",
    "game_id",
    "play_id",
    "kind",
    *STATE,
    "actions_offered",
    "best",
    "coach_action",
    "model_id",
    "system",
    "condition",
    "seed",
    "outcome",
    "chosen",
    "picked_best",
    "win_prob_given_up_pp",
    "worst_offered_pp",
    "input_tokens",
    "output_tokens",
    "reasoning_tokens",
    "cost_usd",
    "elapsed_s",
    "attempts",
    "provider",
    "server",
    "finish_reason",
    "timestamp",
    "generation_id",
    "openrouter_latency_ms",
    "openrouter_generation_time_ms",
)
# The record fields copied as they are; a record without one leaves the cell empty. The last
# three are OpenRouter's call ID and its two times, which runs record from 14 November 2026
# (run_trial.py, study log entry 40); earlier records leave them empty.
FROM_RECORD = (
    "input_tokens",
    "output_tokens",
    "reasoning_tokens",
    "cost_usd",
    "elapsed_s",
    "attempts",
    "provider",
    "server",
    "finish_reason",
    "timestamp",
    "generation_id",
    "openrouter_latency_ms",
    "openrouter_generation_time_ms",
)
# The columns score_trial.score_calls gives, renamed here to the study's words.
SCORED = {
    "model_id": "model_id",
    "case_id": "case_id",
    "condition": "condition",
    "seed": "seed",
    "kind": "kind",
    "outcome": "outcome",
    "chosen": "chosen",
    "best": "best",
    "deficit_pp": "win_prob_given_up_pp",
    "worst_pp": "worst_offered_pp",
    "match": "picked_best",
}


def system_of(model_id, condition):
    """The system letter: E and F for the large models, B, C and D for the rest."""
    return s2.SYSTEM["large" if model_id in s2.LARGE else "small"][condition]


def load_plays(path):
    """case_id -> the key's facts for that play; and the key as score_trial.load_key reads it."""
    plays = {}
    for c in json.loads(Path(path).read_text(encoding="utf-8"))["cases"]:
        plays[c["case_id"]] = {
            "game_id": c["game_id"],
            "play_id": c["play_id"],
            **{s: c["state"][s] for s in STATE},
            "actions_offered": " / ".join(sorted(c["win_probability"])),
            "coach_action": c["coach_action"],
        }
    return plays, st.load_key(path)


def rows_of_run(run_file, plays_name, run_name, plays, key):
    """One row per call of one run file, in the file's order of first appearance."""
    records = st.load_latest(RESULTS / run_file)
    for r in records:
        if r["case_id"] not in plays:
            raise ValueError(
                f"{run_file}: {r['case_id']} is not in the {plays_name} key"
            )
        if plays_name == STUDY_50 and int(r["case_id"][1:]) > s2.STUDY_PLAYS:
            raise ValueError(
                f"{run_file}: {r['case_id']} is not one of the 50 study plays"
            )
    rows = []
    for r, scored in zip(records, st.score_calls(records, key)):
        row = {
            "plays": plays_name,
            "run": RENAMED.get((run_file, r["model_id"]), run_name),
            "run_file": run_file,
            **plays[r["case_id"]],
            **{SCORED[k]: v for k, v in scored.items()},
            "system": system_of(r["model_id"], r["condition"]),
            **{k: r.get(k) for k in FROM_RECORD},
        }
        rows.append({f: row[f] for f in FIELDS})
    return rows


def count_records(run_file):
    """The records a run file holds, failed attempts of repeated calls included."""
    with open(RESULTS / run_file, encoding="utf-8") as f:
        return sum(1 for line in f if line.strip())


def build():
    """Every run's rows, and for each run file the count of records it holds."""
    keys = {path: load_plays(path) for path in set(KEYS.values())}
    rows, records = [], {}
    for run_file, plays_name, run_name in RUNS:
        rows += rows_of_run(run_file, plays_name, run_name, *keys[KEYS[plays_name]])
        records[run_file] = count_records(run_file)
    seen = Counter(call_of(r) for r in rows)
    twice = [c for c, n in seen.items() if n > 1]
    if twice:
        raise ValueError(f"{len(twice)} calls appear twice, for example {twice[0]}")
    return rows, records


def call_of(row):
    """What makes a call itself: its model, play, condition, seed, the time it was written and,
    from 14 November 2026, the call ID its server gave it. A copied record keeps its ID, so a
    copy is still caught; two separate calls can share a timestamp to the microsecond, as two
    runs of 15 November did (Nemotron 3 Nano on play c09, rotations 2 and 3)."""
    return tuple(
        as_text(row.get(k))
        for k in ("model_id", "case_id", "condition", "seed", "timestamp", "generation_id")
    )


def as_text(value):
    """The cell as csv.DictWriter writes it, for comparing with a committed CSV file."""
    return "" if value is None else str(value)


def differences(rows, committed_csv, keep):
    """Rows (kept by keep) that differ from a committed scorer CSV, as a list of messages."""

    def key(d):
        return (d["model_id"], d["case_id"], d["condition"], as_text(d["seed"]))

    ours = {}
    for r in rows:
        if keep(r):
            k = key(r)
            if k in ours:
                return [f"{k} appears twice"]
            ours[k] = r
    with open(committed_csv, encoding="utf-8", newline="") as f:
        theirs = list(csv.DictReader(f))
    out = []
    if len(ours) != len(theirs):
        out.append(f"{len(ours)} rows here, {len(theirs)} in {committed_csv.name}")
    for t in theirs:
        mine = ours.get(key(t))
        if mine is None:
            out.append(f"{key(t)} is missing")
            continue
        for old, new in SCORED.items():
            if as_text(mine[new]) != t[old]:
                out.append(
                    f"{key(t)} {old}: {t[old]!r} there, {as_text(mine[new])!r} here"
                )
    return out[:10]


def in_trial(row):
    """True for the rows of the trial of 8 November: the small models' rows on c01 to c50."""
    return (
        row["run_file"] == "trial_200.jsonl"
        and int(row["case_id"][1:]) <= s2.STUDY_PLAYS
    )


def in_scores_200(row):
    """True for the rows results/scores_200.md scores, chosen as score_200.SOURCES chooses."""
    return any(
        row["run_file"] == run_file and keep(row["model_id"])
        for sources in s2.SOURCES.values()
        for run_file, keep in sources
    )


def check(rows):
    """Stop the build if the rows disagree with the scorers' own CSV files."""
    problems = differences(rows, RESULTS / "scored_calls.csv", in_trial) + differences(
        rows, RESULTS / "scored_calls_200.csv", in_scores_200
    )
    if problems:
        raise ValueError("the rows disagree with the scorers:\n" + "\n".join(problems))


def report(rows, records):
    """The Markdown count of each run's rows."""
    out = [
        "# Every model reply of the study, by run",
        "",
        "Written by `all_replies/build_all_replies.py`. `results/all_replies.csv` holds one row "
        "per call; `all_replies/README.md` says what each column holds.",
        "A valid reply is one whose outcome is `ok`.",
        "",
        "| Plays | Run | Run file | Models | Plays asked | Rows (calls) | Valid replies |",
        "|---|---|---|---|---|---|---|",
    ]
    groups = {}
    for r in rows:
        groups.setdefault((r["plays"], r["run"], r["run_file"]), []).append(r)
    for (plays_name, run, run_file), g in groups.items():
        out.append(
            f"| {plays_name} | {run} | `{run_file}` | {len({r['model_id'] for r in g})} "
            f"| {len({r['case_id'] for r in g})} | {len(g):,} "
            f"| {sum(r['outcome'] == 'ok' for r in g):,} |"
        )
    valid = sum(r["outcome"] == "ok" for r in rows)
    outcomes = Counter(r["outcome"] for r in rows)
    calls = Counter(r["run_file"] for r in rows)
    left_out = {f: n - calls[f] for f, n in records.items() if n > calls[f]}
    out += [
        "",
        f"In all: {len(rows):,} rows from {len(RUNS)} run files, {valid:,} of them valid "
        f"replies, from {len({r['model_id'] for r in rows})} model names.",
        "",
        "Outcomes: "
        + ", ".join(f"`{k}` {v:,}" for k, v in sorted(outcomes.items()))
        + ".",
        "",
        "A repeated call leaves its earlier failed attempt in the run file. These earlier "
        f"records are not rows: {sum(left_out.values()):,} in all, in "
        + ", ".join(f"`{f}` ({n:,})" for f, n in left_out.items())
        + ".",
        "",
        "Two run files are not read, because each of their calls is already a row: "
        + "; ".join(
            f"`{old}` holds the same calls as the rows of `{new}` on c01 to c50"
            for old, new in COPIED_INTO.items()
        )
        + ".",
    ]
    return "\n".join(out) + "\n"


def write_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


def main():
    rows, records = build()
    check(rows)
    write_csv(rows, OUT_CSV)
    OUT_MD.write_text(report(rows, records), encoding="utf-8")
    print(f"wrote {len(rows):,} rows to {OUT_CSV} and the counts to {OUT_MD}")


if __name__ == "__main__":
    main()
