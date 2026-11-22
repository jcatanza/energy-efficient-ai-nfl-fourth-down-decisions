"""The heuristics trials' scores: reliability, the heuristics against B and C, and B plus the
heuristics against System H.

The two trials (study log entry 54) give a small model System H's six heuristics, in the frozen
text of the heuristics page, on top of another system's prompt. "B plus the heuristics"
(condition heuristics_b) adds them to system B's prompt, so the model and System H have the same
information: the game situation and the heuristics. "C plus the heuristics" (condition
heuristics_c) adds them to system C's prompt, which also holds the success probabilities. This
page scores every model whose trial run holds every play in every order, with the method of
Table 4 (score_real_mix.py): one value per play, the mean of its per-order means, re-averaged
over the six groups by their real 2026 counts, with a 95% range that redraws whole games 10,000
times.

The plan of 17 November 2026 (revision 2, approved by Joseph Catanzarite) fixed five questions
before the runs. Each supports its own claim, so each has its own Holm count of tests. The plan
named nine models, every model of systems B to D except Qwen3.5-9B with its reasoning on. That
model ran on 22 November (study log entries 63 and 65), so each count now holds ten tests, one
for each model of systems B to D:

1. Is each model reliable in "B plus the heuristics"? One-sided, at level 0.025, as in Table 4.
   System H is a benchmark that tests no hypothesis, so it gets no test (entry 64).
2. Do the heuristics help in B? Each play's value in "B plus the heuristics" minus its value in
   B. A negative difference means the heuristics help.
3. Does a model in "B plus the heuristics" match System H? Each play's value minus System H's
   value on that play. A positive difference means the model gives up more than System H.
4. Is each model reliable in "C plus the heuristics"? As question 1.
5. Do the heuristics help in C? Each play's value in "C plus the heuristics" minus its value in
   C. "C plus the heuristics" gets no comparison with System H, because a model in it has the
   success probabilities, which System H lacks.

A difference's p-value is two-sided and comes from the same redraws as its range
(score_real_mix.weighted_difference); it is beyond luck when its adjusted p-value is under 0.05.
As on system G's page, each test still missing enters its count with p = 1, so the adjusted
values printed then are upper bounds on the final ones, and a "yes" stays a "yes".

    python real_mix/score_heuristics.py [--results DIR]
"""

import argparse
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import score_real_mix as srm  # noqa: E402
import score_system_g as sg  # noqa: E402

sc, st = srm.sc, srm.st
OUT_MD = srm.RESULTS / "heuristics_scores.md"
COUNT = 10  # each question's own Holm count: one test for each model of systems B to D
# Each trial: its condition, the system it adds the heuristics to, and that system's condition.
TRIALS = {
    "B": ("heuristics_b", "none"),
    "C": ("heuristics_c", "components"),
}
# Each order's replies. As for system G, the reversed file of the 200 holds only the two-action
# plays, which is all that order needs. The eight OpenRouter models share one file per part.
OPENROUTER_FILES = {
    "usual": (
        "trial_heuristics_200_usual.jsonl",
        "trial_heuristics_between_usual.jsonl",
    ),
    "reversed": (
        "trial_heuristics_200_reversed.jsonl",
        "trial_heuristics_between_reordered.jsonl",
    ),
    "rotation 2": (
        "trial_heuristics_200_rotation2.jsonl",
        "trial_heuristics_between_rotation2.jsonl",
    ),
    "rotation 3": (
        "trial_heuristics_200_rotation3.jsonl",
        "trial_heuristics_between_rotation3.jsonl",
    ),
}
# Qwen 2.5 7B's files from Colab carry the same names with "_qwen_colab" added
# (colab/make_qwen_notebook.py, run set "heuristics trials, every order"), and Qwen3.5-9B's, with
# its reasoning on, with "_qwen35_reasoning_colab" (colab/make_qwen35_notebook.py, entry 65).
COLAB_SUFFIX = "_qwen_colab"
QWEN35_SUFFIX = "_qwen35_reasoning_colab"
FILES = {
    order: names
    + tuple(
        n.replace(".jsonl", f"{suffix}.jsonl")
        for suffix in (COLAB_SUFFIX, QWEN35_SUFFIX)
        for n in names
    )
    for order, names in OPENROUTER_FILES.items()
}


def models():
    """The ten models of systems B to D, system G's ten."""
    return sg.g_models()


def system_h_choices(key_paths=(sc.KEY_200, srm.KEY_BETWEEN)):
    """case_id -> the action System H takes on the play (score_real_mix.system_h_values)."""
    return {
        p["id"]: srm.rev.rules_choice(p)
        for path in key_paths
        for p in srm.sr.load_2026(path)
    }


def follows(rows_by_order, model, cond, choice):
    """(valid replies that took System H's action, valid replies), over every order."""
    took = [
        r["chosen"] == choice[r["case_id"]]
        for rows in rows_by_order.values()
        for r in rows
        if r["model_id"] == model and r["condition"] == cond and r["outcome"] == "ok"
    ]
    return sum(took), len(took)


def figure(values, info, counts):
    n_actions, kinds, games = info
    cases = sorted(values)
    return srm.weighted_figure(
        [values[c] for c in cases],
        [srm.group_of(c, n_actions, kinds) for c in cases],
        [games[c] for c in cases],
        {g: counts[g] for g in srm.ALL_SIX},
    )


def reliability_table(done, waiting, system):
    """The table of one trial's reliability tests, with its own Holm count of COUNT tests.

    done holds (model, base figure, trial figure, plays left out, (took H's action, valid)) for
    each finished model; each model still waiting enters the count at p = 1. As in Table 4,
    Holm runs over the p-values and over their upper bounds, and the verdict uses the bound.
    """
    no_p = [sc.NAMES[row[0]] for row in done if math.isnan(row[2][3])]
    if no_p:
        raise ValueError(f"rows with no p-value: {', '.join(no_p)}")
    if len(done) + len(waiting) != COUNT:
        raise ValueError(f"expected {COUNT} rows, found {len(done) + len(waiting)}")
    ones = [1.0] * len(waiting)
    exact = st.holm([row[2][3] for row in done] + ones)
    bounds = st.holm([srm.p_upper(row[2]) for row in done] + ones)
    lines = [
        f"| Model | {system}, as in Table 4 (95% range) "
        f"| {system} plus the heuristics, every order (95% range) "
        "| Plays left out | Passes before Holm (p) "
        f"| Reliable after Holm over {COUNT}, at worst (adjusted p) "
        "| Valid replies that take System H's action |",
        "|---|---|---|---|---|---|---|",
    ]
    for (model, base, fig, left, (took, valid)), q, qb in zip(done, exact, bounds):
        before = (
            f"{'yes' if fig[3] < sc.RELIABLE_ALPHA else 'no'} ({sc.p_text(fig[3])})"
        )
        after = (
            f"{'yes' if qb < sc.RELIABLE_ALPHA else 'no'} ({srm.adjusted_text(q, qb)})"
        )
        share = f"{took:,} of {valid:,} ({took / valid:.1%})" if valid else "-"
        lines.append(
            f"| {sc.NAMES[model]} | {srm.cell(base)} | {srm.cell(fig)} | {left} "
            f"| {before} | {after} | {share} |"
        )
    return "\n".join(lines)


def trial_scores(
    system, trial_orders, both_orders, tables, h_values, choice, info, counts
):
    """One trial's rows: the reliability rows, the waiting models, and its two lists of
    differences (against its own system, and against System H)."""
    n_actions = info[0]
    cond, base_cond = TRIALS[system]
    usual_six, balanced_six = tables
    done, waiting, against_base, against_h = [], [], [], []
    for model in models():
        if not srm.has_every_order(trial_orders, model, cond, n_actions):
            waiting.append(model)
            continue
        values, missing = sg.play_values(trial_orders, model, cond, n_actions)
        # The base system's figure as Table 4 takes it; the paired test needs its per-play
        # values in every order, so that test waits (p = 1) while the base has only one order.
        if (model, base_cond) in balanced_six:
            base_fig = balanced_six[(model, base_cond)][0]
            base_values, _ = sg.play_values(both_orders, model, base_cond, n_actions)
            against_base.append(
                (model, sg.difference(values, base_values, info, counts))
            )
        else:
            base_fig = usual_six.get((model, base_cond), ((math.nan,) * 5, "-"))[0]
        against_h.append((model, sg.difference(values, h_values, info, counts)))
        done.append(
            (
                model,
                base_fig,
                figure(values, info, counts),
                len(missing),
                follows(trial_orders, model, cond, choice),
            )
        )
    return done, waiting, against_base, against_h


def report(results=srm.RESULTS):
    key, info = srm.load_info()
    counts = srm.real_counts()
    rows_200, between, both_orders = srm.load_orders(key)
    _, _, usual_six = srm.usual_table(rows_200, between["usual"], info, counts)
    _, _, balanced_six = srm.balanced_table(both_orders, info, counts)
    trial_orders = {o: srm.load_files(n, key, results) for o, n in FILES.items()}
    h_values = srm.system_h_values()
    h_fig = srm.system_h_figure(info, counts, h_values)
    choice = system_h_choices()

    scores = {
        s: trial_scores(
            s,
            trial_orders,
            both_orders,
            (usual_six, balanced_six),
            h_values,
            choice,
            info,
            counts,
        )
        for s in TRIALS
    }
    b_done, b_waiting, b_against_b, b_against_h = scores["B"]
    c_done, c_waiting, c_against_c, _ = scores["C"]
    waiting = sorted(set(b_waiting) | set(c_waiting), key=models().index)

    def missing_base(done, against):
        have = {m for m, _ in against}
        return [sc.NAMES[row[0]] for row in done if row[0] not in have]

    def waits_line(names, system):
        if not names:
            return ""
        return (
            f" Still without the comparison, because system {system} lacks every order: "
            f"{', '.join(names)}."
        )

    so_far = " so far" if waiting else ""
    still_to_come = (
        f"Models still to come: {', '.join(sc.NAMES[m] for m in waiting)}. Each test still "
        "missing enters its count with p = 1, so every adjusted value below is an upper bound "
        "on its final value."
        if waiting
        else "Every model is in, so no test enters a count at p = 1."
    )
    diff_rule = (
        "The p-value is two-sided and comes from the same redraws as the range. The Holm "
        f"count holds {COUNT} tests, one for each model, and a difference is beyond luck when "
        f"its adjusted p-value is under {sc.DIFF_ALPHA}."
    )
    table_2 = sg.difference_table(
        b_against_b, COUNT - len(b_against_b), "B plus the heuristics minus B", COUNT
    )
    table_3 = sg.difference_table(
        b_against_h,
        COUNT - len(b_against_h),
        "B plus the heuristics minus System H",
        COUNT,
    )
    table_5 = sg.difference_table(
        c_against_c, COUNT - len(c_against_c), "C plus the heuristics minus C", COUNT
    )
    return f"""# The heuristics trials{so_far}: reliability, and the heuristics against B, C and System H

Written by `real_mix/score_heuristics.py`; the method is in its opening comment. Each cell is the win probability given up, in percentage points, re-averaged to the real mix of 2026 plays; lower is better.

The replies are in the `results/trial_heuristics_*.jsonl` files. In a file name, "200" marks the 200 test plays and "between" the 100 between plays, so a "200" file and its "between" file together cover all 300 plays. A name ending in `_qwen_colab` holds Qwen 2.5 7B's replies from Colab, and one ending in `_qwen35_reasoning_colab` holds Qwen3.5-9B's, with its reasoning on, from Colab.

The plan of 17 November 2026 fixed the five questions below before the runs. It named nine models and left out Qwen3.5-9B with its reasoning on, which ran later, on 22 November. Each question now has its own Holm count of {COUNT} tests, one for each model of systems B to D. {still_to_come}

System H, a benchmark that tests no hypothesis, gives up {srm.reference_cell(h_fig)} on the same 300 plays, for reference, with no test.

## Question 1. Is each model reliable in "B plus the heuristics"?

A bold cell's whole 95% range lies under {st.CRITICAL_VALUE_PP} point. A row is reliable when its adjusted p-value is under {sc.RELIABLE_ALPHA}. The last column counts, over every order, the valid replies that chose the action System H takes on that play.

{reliability_table(b_done, b_waiting, "B")}

## Question 2. Do the heuristics help in system B?

Each difference is a play's value in "B plus the heuristics" minus its value in B, on the plays both have, re-averaged like the figures above. A negative difference means the heuristics help. {diff_rule}{waits_line(missing_base(b_done, b_against_b), "B")}

{table_2}

## Question 3. Does each model in "B plus the heuristics" match System H?

Each difference is a play's value in "B plus the heuristics" minus System H's value on that play. The model and System H then have the same information. A positive difference means the model gives up more than System H. The test and the Holm count are as in question 2. A difference that is not beyond luck does not by itself show that the two are the same; its range shows how close they are.

{table_3}

## Question 4. Is each model reliable in "C plus the heuristics"?

As in question 1, with system C's prompt, which also holds the success probabilities.

{reliability_table(c_done, c_waiting, "C")}

## Question 5. Do the heuristics help in system C?

Each difference is a play's value in "C plus the heuristics" minus its value in C. A negative difference means the heuristics help. The test and the Holm count are as in question 2. This trial gets no comparison with System H, because a model in it has the success probabilities, which System H lacks.{waits_line(missing_base(c_done, c_against_c), "C")}

{table_5}
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--results",
        type=Path,
        default=srm.RESULTS,
        help="the folder that holds the trial files (default: results/)",
    )
    args = ap.parse_args(argv)
    for names in FILES.values():
        for name in names:
            path = args.results / name
            if path.exists() and not sg.snapshot_ok(path):
                raise SystemExit(f"{path} ends mid-line; a run is still writing it")
    OUT_MD.write_text(report(args.results), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
