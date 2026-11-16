"""Systems B and C balanced for the order of the actions, and Gemma 4 26B A4B in reverse order.

Part 1 (study log entry 23). In a figure balanced for order, each action holds each place in the
list equally often, so the pull of a place cancels out. Each play's balanced value is the mean of
its per-order means: for the 98 two-action plays, the usual and the reversed order; for the 102
three-action plays, the usual order and rotations 2 and 3. A per-order mean averages a group's
valid replies on the play. The six small non-reasoning models that OpenRouter still serves gave
every order (results/trial_200.jsonl, trial_200_position_bc.jsonl, trial_200_rotation2_bc.jsonl and
trial_200_rotation3_bc.jsonl). Entry 23 set the question before the run: what do B and C give up,
and what is C minus B, when the order is balanced? The single-model rows are read after the
results, with the Holm adjustment over the tests of the three models still in the study; the
tests of the three retired models (run_trial.RETIRED) stay outside the count, and the pooled row
of models still in the study leaves them out (study log entry 43). A pooled per-order mean averages
the valid replies of all its models, so a model that often fails in one order weighs less in
that order; in rotation 3, Llama 3.2 1B gave 204 invalid replies.

Part 2 (study log entry 15, open item 7). Gemma 4 26B A4B, on which the Phase 3 report's
finding A rests, answered B and C with the actions reversed
(results/trial_200_position_bc_gemma4.jsonl). Its usual-order replies are in
results/trial_reasoning_200_rest.jsonl. The part gives its win probability given up in each order,
whether it stays reliable, and C minus B in each order.

    python position/score_balanced.py     # writes results/order_balanced_bc.md
"""

import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "scores_200"))
sys.path.insert(0, str(STUDY / "ml_baseline"))
sys.path.insert(0, str(HERE))

import score_200 as sc  # noqa: E402
import score_position as sp  # noqa: E402
import score_trial as st  # noqa: E402
from ml_baseline import game_p, game_p_at_least, game_range  # noqa: E402

RESULTS = STUDY / "results"
ORDERS = {
    "usual": RESULTS / "trial_200.jsonl",
    "reversed": RESULTS / "trial_200_position_bc.jsonl",
    "rotation 2": RESULTS / "trial_200_rotation2_bc.jsonl",
    "rotation 3": RESULTS / "trial_200_rotation3_bc.jsonl",
}
TWO_ACTION_ORDERS = ("usual", "reversed")
THREE_ACTION_ORDERS = ("usual", "rotation 2", "rotation 3")
GEMMA = "google/gemma-4-26b-a4b-it"
GEMMA_USUAL = RESULTS / "trial_reasoning_200_rest.jsonl"
GEMMA_REVERSED = RESULTS / "trial_200_position_bc_gemma4.jsonl"
OUT_MD = RESULTS / "order_balanced_bc.md"


def orders_of(n_actions):
    return TWO_ACTION_ORDERS if n_actions == 2 else THREE_ACTION_ORDERS


def balanced_play_values(rows_by_order, n_actions):
    """case_id -> the mean of its per-order means, for plays that have every order it needs.

    rows_by_order maps an order to scored rows. Returns the values and the plays left out.
    """
    means = {o: sc.per_play_means(rows) for o, rows in rows_by_order.items()}
    values, missing = {}, []
    for case, n in n_actions.items():
        need = orders_of(n)
        got = [means[o].get(case) for o in need if o in means]
        if len(got) == len(need) and all(v is not None for v in got):
            values[case] = sum(got) / len(got)
        else:
            missing.append(case)
    return values, missing


def range_of(values, games):
    plays = sorted(values)
    return game_range([values[c] for c in plays], [games[c] for c in plays])


def paired(a, b, games):
    plays = sorted(set(a) & set(b))
    diffs = [a[c] - b[c] for c in plays]
    ids = [games[c] for c in plays]
    return len(plays), game_range(diffs, ids), game_p(diffs, ids)


def report_balanced(rows, n_actions, games):
    """rows[order][condition] holds the six models' scored rows."""
    # The group of models still in the study comes before the group of all six (entries 16, 43).
    groups = [*sp.MODELS, "kept", None]
    lines = [
        "# Systems B and C balanced for the order of the actions",
        "",
        "Written by `position/score_balanced.py`; the method is in its opening comment. Each "
        "cell is the win probability given up per play, in percentage points: the mean over "
        "plays of each play's mean over its orders, with a 95% range redrawing whole games. A "
        f"bold cell passes the reliability test before the Holm adjustment: its whole range lies "
        f"under {st.CRITICAL_VALUE_PP:.1f}.",
        "",
        "| Model | System B | System C | C minus B | Plays |",
        "|---|---|---|---|---|",
    ]
    tests = {}
    out_rows = []
    for m in groups:
        vals = {}
        left_out = set()
        for cond in sp.SYSTEMS_BC:
            per_order = {
                o: [r for r in rows[o][cond] if sp.in_group(r, m)] for o in ORDERS
            }
            vals[cond], missing = balanced_play_values(per_order, n_actions)
            left_out |= set(missing)
        cells = []
        for cond in sp.SYSTEMS_BC:
            t = range_of(vals[cond], games)
            cell = sc.rng(t)
            cells.append(f"**{cell}**" if t[2] < st.CRITICAL_VALUE_PP else cell)
        n, diff, p = paired(vals["components"], vals["none"], games)
        tests[m] = p
        out_rows.append((m, cells, n, diff, p, len(left_out)))
    adjusted = dict(zip(sp.KEPT, st.holm([tests[m] for m in sp.KEPT])))
    for m, cells, n, diff, p, left in out_rows:
        cell = f"{sc.rng(diff)}, {sc.p_text(p)}"
        if m in adjusted:
            cell += f", Holm-adjusted {sc.p_text(adjusted[m])}"
        elif m in sp.rt.RETIRED:
            cell += f", {sp.OUTSIDE}"
        lines.append(
            f"| {sp.group_name(m)} | {cells[0]} | {cells[1]} | {cell} | {n} of 200"
            + (f", {left} left out for a missing order" if left else "")
            + " |"
        )
    lines.append("")
    return "\n".join(lines)


def report_gemma(usual, reversed_, games):
    """usual and reversed_ map B's and C's conditions to Gemma 4 26B A4B's scored rows."""
    lines = [
        "# Gemma 4 26B A4B in systems B and C with the actions reversed",
        "",
        "Each given-up cell is the win probability given up per valid reply, with its 95% range "
        "redrawing games, and the one-sided p-value of the reliability test (the share of "
        "redraws at or above the critical value). Each difference is paired by play.",
        "",
        "| System | Order | Valid replies | Given up | Passes before Holm |",
        "|---|---|---|---|---|",
    ]
    for cond, system in sp.SYSTEMS_BC.items():
        for label, src in (("usual", usual), ("reversed", reversed_)):
            ok = [r for r in src[cond] if r["outcome"] == "ok"]
            vals, ids = [r["deficit_pp"] for r in ok], [games[r["case_id"]] for r in ok]
            t = game_range(vals, ids)
            p1 = game_p_at_least(vals, ids, st.CRITICAL_VALUE_PP)
            lines.append(
                f"| {system} | {label} | {len(ok):,} of {len(src[cond]):,} | {sc.rng(t)} "
                f"| {'yes' if t[2] < st.CRITICAL_VALUE_PP else 'no'} ({sc.p_text(p1)}) |"
            )
    lines += [
        "",
        "| Difference | Change in win probability given up |",
        "|---|---|",
    ]
    for cond, system in sp.SYSTEMS_BC.items():
        n, diff, p = sc.paired_game_test(reversed_[cond], usual[cond], games)
        lines.append(
            f"| System {system}, reversed minus usual | {sc.rng(diff)} over {n} plays, {sc.p_text(p)} |"
        )
    for label, src in (("usual", usual), ("reversed", reversed_)):
        n, diff, p = sc.paired_game_test(src["components"], src["none"], games)
        lines.append(
            f"| C minus B, {label} order | {sc.rng(diff)} over {n} plays, {sc.p_text(p)} |"
        )
    lines.append("")
    return "\n".join(lines)


def gemma_rows(path, key):
    recs = [r for r in st.load_latest(path) if r["model_id"] == GEMMA]
    return {
        c: st.score_calls([r for r in recs if r["condition"] == c], key)
        for c in sp.SYSTEMS_BC
    }


def main():
    key = st.load_key(sc.KEY_200)
    games = sc.games_of()
    n_actions = {c: len(k["deficit"]) for c, k in key.items()}
    rows = defaultdict(dict)
    for order, path in ORDERS.items():
        for cond in sp.SYSTEMS_BC:
            rows[order][cond] = sp.rows_of(path, key, cond)
    text = report_balanced(rows, n_actions, games)
    text += "\n" + report_gemma(
        gemma_rows(GEMMA_USUAL, key), gemma_rows(GEMMA_REVERSED, key), games
    )
    OUT_MD.write_text(text, encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
