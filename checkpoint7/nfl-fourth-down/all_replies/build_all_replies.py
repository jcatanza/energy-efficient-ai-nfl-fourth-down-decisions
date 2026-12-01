"""Gather every model reply of the NFL fourth-down study into three CSV files.

Lu Zhu asked on 13 November 2026 for the raw results of the experiments in one CSV file. This
script writes results/all_replies.csv, with one row per model call from every run file a scorer
reads, and results/all_replies_runs.md, which counts each run's rows. all_replies/README.md
says what each column holds.

System G's replies and the heuristics trials' replies go in a second file with the same
columns, results/all_replies_g_heuristics.csv. One file would be about 70 MB, over the 50 MB at
which GitHub warns, so Joseph Catanzarite chose two files on 20 November 2026. The first file
keeps systems B to F, unchanged. The replies of G without its two risk labels (condition
risk_no_labels, 25 November 2026) go in a third file, results/all_replies_g_no_labels.csv, so the
second file, which Lu Zhu's scripts read, keeps its rows unchanged.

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
The replies of the order test of the large models (ORDER_TEST_FILES) are left out too.

With --extra it writes only results/all_replies_extra.csv, with the same columns: the replies of
the 149 extra plays and of gpt-oss-20b's rerun (study log entry 80). The three files above stay
as they are.

    python all_replies/build_all_replies.py
    python all_replies/build_all_replies.py --extra
"""

import argparse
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
OUT_CSV_G_H = RESULTS / "all_replies_g_heuristics.csv"
OUT_CSV_G_NO_LABELS = RESULTS / "all_replies_g_no_labels.csv"
OUT_MD = RESULTS / "all_replies_runs.md"
# The new runs' replies (--extra): the 149 extra plays and gpt-oss-20b's rerun.
OUT_CSV_EXTRA = RESULTS / "all_replies_extra.csv"
EXTRA_149 = "149 extra plays"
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
# The order test of the large models (study log entry 73): 1,200 replies of Claude Opus 5.5 and
# GPT-5.6 Sol, each play once in one other order, scored by equal_weights/score_order_test.py.
# They stay out of the tables of all replies, so the counts that Lu Zhu's scripts take from those
# tables do not change; equal_weights/score_order_test.py reads them directly.
ORDER_TEST_FILES = {
    "order_test_large/trial_order_test_200_reversed_large.jsonl",
    "order_test_large/trial_order_test_200_rotation2_large.jsonl",
    "order_test_large/trial_order_test_between_reordered_large.jsonl",
    "order_test_large/trial_order_test_between_rotation2_large.jsonl",
}
# The rows of the second file, results/all_replies_g_heuristics.csv: system G's run files
# (condition "risk", study log entries 46, 48 and 53) and the heuristics trials' (conditions
# heuristics_b and heuristics_c, entries 54, 56, 59 and 65). The OpenRouter models share one file
# per part; Qwen 2.5 7B's files from Colab end in _qwen_colab, Qwen3.5-9B's G files, with its
# reasoning on and off, end in _qwen, and its heuristics files from Colab, with its reasoning on,
# end in _qwen35_reasoning_colab. The reversed file of the 200 holds only the two-action
# plays, which is all that order needs.
G_H_ORDERS = {
    "usual": "usual order",
    "reversed": "actions in reverse order",
    "reordered": "actions in reverse order",
    "rotation2": "actions in rotation 2",
    "rotation3": "actions in rotation 3",
}
G_H_HOSTS = {
    "": "",
    "_qwen_colab": ", Qwen 2.5 7B on Colab",
    "_qwen": ", Qwen3.5-9B",
    "_qwen35_reasoning_colab": ", Qwen3.5-9B with its reasoning on, on Colab",
}
G_H_TRIALS = (
    ("g", "System G", ("", "_qwen_colab", "_qwen")),
    ("heuristics", "Heuristics trials", ("", "_qwen_colab", "_qwen35_reasoning_colab")),
)
RUNS_G_H = tuple(
    (
        f"trial_{trial}_{plays}_{order}{host}.jsonl",
        plays_name,
        f"{trial_name}, {G_H_ORDERS[order]}{G_H_HOSTS[host]}",
    )
    for trial, trial_name, hosts in G_H_TRIALS
    for plays, plays_name, orders in (
        ("200", TEST_200, ("usual", "reversed", "rotation2", "rotation3")),
        ("between", BETWEEN_100, ("usual", "reordered", "rotation2", "rotation3")),
    )
    for order in orders
    for host in hosts
)
G_RUN_FILES = {f for f, _, _ in RUNS_G_H if f.startswith("trial_g_")}
HEURISTICS_RUN_FILES = {f for f, _, _ in RUNS_G_H if f.startswith("trial_heuristics_")}
# The rows of the third file: G without its two risk labels, on the same parts, orders and hosts
# as G, in the folder results/g_no_labels/ (real_mix/score_g_no_labels.py reads the same list).
RUNS_G_NO_LABELS = tuple(
    ("g_no_labels/" + f.replace("trial_g_", "trial_g_no_labels_", 1), plays_name,
     run_name.replace("System G", "System G without labels", 1))
    for f, plays_name, run_name in RUNS_G_H
    if f in G_RUN_FILES
)
G_NO_LABELS_RUN_FILES = {f for f, _, _ in RUNS_G_NO_LABELS}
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


system_of = s2.system_of  # E and F for the large models; B, C, D, G, B+H and C+H for the rest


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


def rows_of_run(run_file, plays_name, run_name, plays, key, path=None):
    """One row per call of one run file, in the file's order of first appearance. path is where
    the file lies, when that is not RESULTS / run_file."""
    records = st.load_latest(path or RESULTS / run_file)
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


def build(runs=RUNS):
    """Every run's rows, and for each run file the count of records it holds."""
    keys = {path: load_plays(path) for path in set(KEYS.values())}
    rows, records = [], {}
    for run_file, plays_name, run_name in runs:
        rows += rows_of_run(run_file, plays_name, run_name, *keys[KEYS[plays_name]])
        records[run_file] = count_records(run_file)
    stop_if_twice(rows)
    return rows, records


def build_extra(extra=None):
    """One row per call of the new runs of study log entries 79 and 80: the 149 extra plays and
    gpt-oss-20b's rerun on the 300 earlier plays. A call without a reply stops the build."""
    sys.path.insert(0, str(STUDY / "equal_weights"))
    import plays449

    extra = extra or plays449.EXTRA
    plays449.load_new(plays449.load_info()[0], extra)  # stops on any missing reply
    keys = {
        name: load_plays(path)
        for name, path in ((TEST_200, KEYS[TEST_200]), (BETWEEN_100, KEYS[BETWEEN_100]),
                           (EXTRA_149, plays449.KEY_EXTRA))
    }
    rows = []
    for path, order, group, _ in plays449.planned_files(extra):
        run_file = f"extra/{path.relative_to(extra).as_posix()}"
        if group == "rerun":
            plays_name = BETWEEN_100 if "_between_" in path.name else TEST_200
            run_name = f"gpt-oss-20b's rerun in the heuristics trials, {order}"
        else:
            plays_name = EXTRA_149
            run_name = f"Extra plays, {order}"
        rows += rows_of_run(run_file, plays_name, run_name, *keys[plays_name], path=path)
    stop_if_twice(rows)
    return rows


def stop_if_twice(rows):
    """Stop the build if any call appears twice among the rows."""
    seen = Counter(call_of(r) for r in rows)
    twice = [c for c, n in seen.items() if n > 1]
    if twice:
        raise ValueError(f"{len(twice)} calls appear twice, for example {twice[0]}")


def build_both():
    """The rows and record counts of the three files. A call may not appear in two of them."""
    rows, records = build(RUNS)
    rows_g_h, records_g_h = build(RUNS_G_H)
    rows_nl, records_nl = build(RUNS_G_NO_LABELS)
    stop_if_twice(rows + rows_g_h + rows_nl)
    return rows, records, rows_g_h, records_g_h, rows_nl, records_nl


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


def run_table(rows):
    """The Markdown table of each run's rows, in the order the runs are read."""
    out = [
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
    return out


def totals(rows, records, n_files):
    """The lines that sum up one file's rows: rows, outcomes and the earlier records left out."""
    valid = sum(r["outcome"] == "ok" for r in rows)
    outcomes = Counter(r["outcome"] for r in rows)
    calls = Counter(r["run_file"] for r in rows)
    left_out = {f: n - calls[f] for f, n in records.items() if n > calls[f]}
    out = [
        "",
        f"In all: {len(rows):,} rows from {n_files} run files, {valid:,} of them valid "
        f"replies, from {len({r['model_id'] for r in rows})} model names.",
        "",
        "Outcomes: "
        + ", ".join(f"`{k}` {v:,}" for k, v in sorted(outcomes.items()))
        + ".",
    ]
    if left_out:
        out += [
            "",
            "A repeated call leaves its earlier failed attempt in the run file. These earlier "
            f"records are not rows: {sum(left_out.values()):,} in all, in "
            + ", ".join(f"`{f}` ({n:,})" for f, n in left_out.items())
            + ".",
        ]
    return out


def report(rows, records, rows_g_h, records_g_h, rows_nl, records_nl):
    """The Markdown count of each run's rows, for the three files."""
    out = [
        "# Every model reply of the study, by run",
        "",
        "Written by `all_replies/build_all_replies.py`. `results/all_replies.csv` holds one row "
        "per call of systems B to F, `results/all_replies_g_heuristics.csv` one row per call "
        "of system G and the heuristics trials, and `results/all_replies_g_no_labels.csv` one "
        "row per call of G without its two risk labels; `all_replies/README.md` says what each "
        "column holds.",
        "A valid reply is one whose outcome is `ok`.",
        "",
        "## Systems B to F: results/all_replies.csv",
        "",
        *run_table(rows),
        *totals(rows, records, len(RUNS)),
        "",
        "Two run files are not read, because each of their calls is already a row: "
        + "; ".join(
            f"`{old}` holds the same calls as the rows of `{new}` on c01 to c50"
            for old, new in COPIED_INTO.items()
        )
        + ".",
        "",
        "## System G and the heuristics trials: results/all_replies_g_heuristics.csv",
        "",
        *run_table(rows_g_h),
        *totals(rows_g_h, records_g_h, len(RUNS_G_H)),
        "",
        "## G without its two risk labels: results/all_replies_g_no_labels.csv",
        "",
        *run_table(rows_nl),
        *totals(rows_nl, records_nl, len(RUNS_G_NO_LABELS)),
    ]
    return "\n".join(out) + "\n"


def write_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--extra", action="store_true",
                    help="only write results/all_replies_extra.csv, the new runs' replies")
    if ap.parse_args(argv).extra:
        rows = build_extra()
        write_csv(rows, OUT_CSV_EXTRA)
        print(f"wrote {len(rows):,} rows to {OUT_CSV_EXTRA}")
        return
    rows, records, rows_g_h, records_g_h, rows_nl, records_nl = build_both()
    check(rows)
    write_csv(rows, OUT_CSV)
    write_csv(rows_g_h, OUT_CSV_G_H)
    write_csv(rows_nl, OUT_CSV_G_NO_LABELS)
    OUT_MD.write_text(
        report(rows, records, rows_g_h, records_g_h, rows_nl, records_nl), encoding="utf-8"
    )
    print(
        f"wrote {len(rows):,} rows to {OUT_CSV}, {len(rows_g_h):,} rows to {OUT_CSV_G_H}, "
        f"{len(rows_nl):,} rows to {OUT_CSV_G_NO_LABELS} and the counts to {OUT_MD}"
    )


if __name__ == "__main__":
    main()
