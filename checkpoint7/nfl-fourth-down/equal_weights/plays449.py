"""The data of all 449 plays: the 300 earlier ones and the 149 extra ones (study log entry 80).

score_equal_weights.py reads the 300 earlier plays through its load_sources(). This module adds
the extra plays and gives the scorers the same three things for all 449: the answer key, the play
information and, for each condition, the scored replies by order.

It changes one thing among the earlier replies. gpt-oss-20b answered the 300 earlier plays again
in Conditions D and E (repo "B+H" and "C+H") on DeepInfra (study log entry 79). Its new replies,
in results/extra/rerun/, replace its earlier DekaLLM replies in those two conditions. The earlier
files stay as the record.

The new replies live in results/extra/:

    trial_extra_*.jsonl      the OpenRouter runs of extra_runs/run_extra_plays.py
    rerun/                   the gpt-oss-20b rerun of the same program
    order_test/              the large models' second order; score_order_test.py reads it
    colab/                   the files of the three Colab sessions (Qwen 2.5 7B in Conditions A
                             to E, Qwen3.5-9B with reasoning on in D and E)

A call that has no reply stops the load. An invalid reply is a reply: the scorers leave it out
of the averages, as for the earlier plays.
"""

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
for folder in ("real_mix", "extra_runs"):
    sys.path.insert(0, str(STUDY / folder))

import run_extra_plays as rx  # noqa: E402
import score_equal_weights as ew  # noqa: E402

srm, sc, st, rt = ew.srm, ew.sc, ew.st, rx.rt

KEY_EXTRA = STUDY / "cases_extra" / "key.json"
KEY_PATHS = (sc.KEY_200, srm.KEY_BETWEEN, KEY_EXTRA)
EXTRA = srm.RESULTS / "extra"
N_PLAYS = 449
# A part of a file's name -> the order's name in the scorers.
ORDER_OF = {
    "usual": "usual",
    "reversed": "reversed",
    "reordered": "reversed",
    "rotation2": "rotation 2",
    "rotation3": "rotation 3",
}
QWEN25 = "qwen/qwen-2.5-7b-instruct"
QWEN35 = "qwen/qwen3.5-9b"
RERUN_CONDITIONS = rx.RERUN_CONDITIONS
# (model, conditions, the file's name with the order left open): colab/make_qwen_notebook.py's two
# run sets for the extra plays and colab/make_qwen35_notebook.py's extra notebook.
COLAB_RUNS = (
    (QWEN25, rx.ALL_CONDITIONS[:3], "trial_extra_abc_{part}_qwen_colab.jsonl"),
    (QWEN25, rx.ALL_CONDITIONS[3:], "trial_extra_de_{part}_qwen_colab.jsonl"),
    (
        QWEN35,
        rx.ALL_CONDITIONS[3:],
        "trial_extra_de_{part}_qwen35_reasoning_colab.jsonl",
    ),
)


def planned_files(extra=EXTRA):
    """Every file that holds new replies the equal-weight scorers use: a list of
    (path, order, group, expected calls). group is "new" (the extra plays) or "rerun"."""
    files = []
    for command in rx.plan(out=extra):
        name = command["output"].relative_to(extra)
        if name.parts[0] == "order_test":
            continue  # the large models' other order is not part of their value
        group = "rerun" if name.parts[0] == "rerun" else "new"
        if group == "rerun":
            # trial_heuristics_<set>_<order>_<model>: the set is "200" or "between".
            part = name.name.split("_")[3]
        else:
            part = name.name.split("_")[2]
        files.append(
            (command["output"], ORDER_OF[part], group, rx.expected_keys(command))
        )
    for model, conditions, pattern in COLAB_RUNS:
        for part, case_file in rx.ORDERS.items():
            command = {
                "model": model,
                "cases": f"cases_extra/{case_file}",
                "conditions": conditions,
                "seeds": rt.SEEDS,
                "case_ids": None,
            }
            files.append(
                (
                    extra / "colab" / pattern.format(part=part),
                    ORDER_OF[part],
                    "new",
                    rx.expected_keys(command),
                )
            )
    return files


def read_file(path, expected):
    """(the file's latest records of the expected calls, the calls that have no reply).

    A record of a call the file should not hold is an error.
    """
    records = st.load_latest(path) if path.exists() else []
    replied = {}
    for r in records:
        call = rt.job_key(r)
        if call not in expected:
            raise ValueError(f"{path.name}: a call it should not hold: {call}")
        if r.get("call_error") is None and r["outcome"] != "call_error":
            replied[call] = r
    return list(replied.values()), expected - set(replied)


def load_raw(extra=EXTRA, partial=False):
    """({group: {order: raw records}}, {file name: calls without a reply}).

    With partial=False a missing reply stops the load, so no figure rests on an unfinished run.
    """
    rows = {
        group: {order: [] for order in srm.BETWEEN_FILES} for group in ("new", "rerun")
    }
    gaps = {}
    for path, order, group, expected in planned_files(extra):
        records, missing = read_file(path, expected)
        if missing:
            gaps[str(path.relative_to(extra))] = len(missing)
        rows[group][order] += records
    if gaps and not partial:
        total = sum(gaps.values())
        raise ValueError(
            f"{total} calls have no reply, in {len(gaps)} files; the first: "
            + ", ".join(f"{name} ({n})" for name, n in list(gaps.items())[:5])
        )
    return rows, gaps


def load_new(key, extra=EXTRA, partial=False):
    """load_raw() with each record scored against the key."""
    raw, gaps = load_raw(extra, partial)
    rows = {
        group: {order: srm.scored(records, key) for order, records in by_order.items()}
        for group, by_order in raw.items()
    }
    return rows, gaps


def load_order_test(key, extra=EXTRA):
    """The scored replies of the large models' second order on the extra plays: one per call."""
    rows = []
    for command in rx.plan(out=extra):
        if command["output"].parent.name != "order_test":
            continue
        records, missing = read_file(command["output"], rx.expected_keys(command))
        if missing:
            raise ValueError(f"{command['output'].name}: {len(missing)} calls have no reply")
        rows += srm.scored(records, key)
    return rows


def load_info():
    """The answer key and the play information of all 449 plays."""
    key, (n_actions, kinds, games) = srm.load_info()
    extra_key = st.load_key(KEY_EXTRA)
    if set(key) & set(extra_key):
        raise ValueError("a case ID is in two answer keys")
    key.update(extra_key)
    n_actions.update({c: len(k["deficit"]) for c, k in extra_key.items()})
    kinds.update({c: k["kind"] for c, k in extra_key.items()})
    games.update(sc.games_of(KEY_EXTRA))
    return key, (n_actions, kinds, games)


def replaced(row):
    """Whether the rerun replaces this earlier reply."""
    return row["model_id"] == rx.RERUN_MODEL and row["condition"] in RERUN_CONDITIONS


def merge(earlier, new, rerun):
    """The scored replies by order of one condition's source: the earlier rows, less those the
    rerun replaces, then the rerun's rows and the extra plays' rows. The inputs are not changed."""
    return {
        order: [r for r in earlier[order] if not replaced(r)]
        + rerun[order]
        + new[order]
        for order in earlier
    }


def load_sources(extra=EXTRA, partial=False):
    """The key, the play information and each condition's scored replies by order, as
    score_equal_weights.load_sources() gives them for the 300 earlier plays."""
    _, _, earlier = ew.load_sources()
    key, info = load_info()
    rows, _ = load_new(key, extra, partial)
    sources = add_new(earlier, rows)
    check_once(sources)
    return key, info, sources


def add_new(earlier, rows):
    """{condition: {order: rows}} of all 449 plays, from that of the 300 earlier ones and the new
    rows of load_new() or load_raw()."""
    sources = {}
    for cond, by_order in earlier.items():
        # The rerun answered only the heuristic-rules conditions; its rows join those sources.
        rerun = rows["rerun"] if cond in RERUN_CONDITIONS else {o: [] for o in by_order}
        new = {o: [r for r in v if r["condition"] == cond] for o, v in rows["new"].items()}
        picked = {o: [r for r in v if r["condition"] == cond] for o, v in rerun.items()}
        sources[cond] = merge(by_order, new, picked)
    return sources


def check_once(sources):
    """Each model answers a play in one condition and order at most once for each seed."""
    for cond, by_order in sources.items():
        for order, rows in by_order.items():
            seen = Counter(
                (r["model_id"], r["case_id"], r["seed"])
                for r in rows
                if r["condition"] == cond
            )
            twice = [call for call, n in seen.items() if n > 1]
            if twice:
                raise ValueError(f"{cond}, {order}: a call appears twice: {twice[0]}")


def main():
    key, _ = load_info()
    _, gaps = load_new(key, partial=True)
    print(json.dumps({"plays": len(key), "files_with_gaps": len(gaps),
                      "calls_without_a_reply": sum(gaps.values())}))
    for name, n in sorted(gaps.items()):
        print(f"{name}: {n}")


if __name__ == "__main__":
    main()
