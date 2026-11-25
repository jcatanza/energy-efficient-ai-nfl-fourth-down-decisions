"""System G without its two risk labels: reliability, and what the expected points and the labels each add.

The condition "risk_no_labels" (system_g/build_g_inputs.py), which the repo calls "G without
labels", gives a small model system G's prompt with its two risk-label lines left out: system C's
prompt plus Lu Zhu's expected points for each action. Joseph Catanzarite asked for it on 25
November 2026, so that G's change from C splits in two: the part the expected points give (G
without labels minus C) and the part the two risk labels give (G minus G without labels). This
page scores it with the method of Table 4 and of real_mix/score_system_g.py: one value per play,
the mean of its per-order means, re-averaged over the six groups by their real 2026 counts, with
a 95% range that redraws whole games 10,000 times.

The condition is part of system G's experiment, so its tests are counted apart from Table 4's.
Each of its three questions supports its own claim, so each has its own Holm count of ten, one
test for each model G is planned for:

1. Is each model reliable in G without labels? A row is reliable when its adjusted one-sided
   p-value is under 0.025, as in Table 4.
2. Do the expected points help? Each play's G-without-labels value minus its C value, on the
   plays both have. A negative difference means the expected points help.
3. Do the two risk labels help? Each play's G value minus its G-without-labels value. A
   negative difference means the labels help.

A difference's p-value is two-sided and comes from the same redraws as its range
(score_real_mix.weighted_difference). It is beyond luck when its adjusted p-value is under 0.05,
the study's rule for differences. Until every run is in, each test still missing enters its count
with p = 1, so the adjusted values printed are upper bounds on the final ones.

    python real_mix/score_g_no_labels.py [--results DIR]
"""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import score_real_mix as srm  # noqa: E402
import score_system_g as sg  # noqa: E402

sc, st = srm.sc, srm.st
CONDITION, SYSTEM = "risk_no_labels", "G without labels"
C_CONDITION, G_CONDITION = "components", sg.CONDITION
OUT_MD = srm.RESULTS / "g_without_labels_scores.md"
HOLM_ROWS = 10  # one test for each model G is planned for, in each of the three counts
# The same parts, orders and hosts as G's files (score_system_g.G_FILES), with "g_no_labels" in
# place of "g": the OpenRouter models share one file per part, Qwen 2.5 7B's files from Colab end
# in _qwen_colab and Qwen3.5-9B's, with its reasoning on and off, end in _qwen. They sit in a
# folder of their own, because Lu Zhu's final_report_results.py reads every results/trial_g_*.jsonl
# as a system G file and stops on any other condition.
FOLDER = "g_no_labels"
FILES = {
    order: tuple(f"{FOLDER}/" + n.replace("trial_g_", "trial_g_no_labels_", 1) for n in names)
    for order, names in sg.G_FILES.items()
}


def follows_top(rows_by_order, model, top, condition):
    """(valid replies that chose the top expected-points action, valid replies), every order."""
    chosen = [
        r["chosen"] == top[r["case_id"]]
        for rows in rows_by_order.values()
        for r in rows
        if r["model_id"] == model and r["condition"] == condition and r["outcome"] == "ok"
    ]
    return sum(chosen), len(chosen)


def figure(values, info, counts):
    """A model's re-averaged figure from its per-play values, as score_system_g's G column."""
    n_actions, kinds, games = info
    cases = sorted(values)
    return srm.weighted_figure(
        [values[c] for c in cases],
        [srm.group_of(c, n_actions, kinds) for c in cases],
        [games[c] for c in cases],
        {g: counts[g] for g in srm.ALL_SIX},
    )


def reliability_lines(done, waiting):
    """Table 1: each model's three figures and its reliability verdict, Holm over HOLM_ROWS."""
    figs = [row[3] for row in done]
    no_p = [sc.NAMES[row[0]] for row in done if row[3][3] != row[3][3]]
    if no_p:
        raise ValueError(f"rows with no p-value: {', '.join(no_p)}")
    if len(figs) + len(waiting) != HOLM_ROWS:
        raise ValueError(f"expected {HOLM_ROWS} rows, found {len(figs) + len(waiting)}")
    ones = [1.0] * len(waiting)
    exact = st.holm([f[3] for f in figs] + ones)
    bounds = st.holm([srm.p_upper(f) for f in figs] + ones)
    lines = [
        "| Model | C, as in Table 4 (95% range) | G without labels, every order (95% range) "
        "| G, every order (95% range) | Plays left out | Passes before Holm (p) "
        f"| Reliable after Holm over {HOLM_ROWS}, at worst (adjusted p) "
        "| Valid replies that take the top expected points |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for (model, c_fig, g_fig, nl_fig, left, (agree, valid)), q, qb in zip(done, exact, bounds):
        before = f"{'yes' if nl_fig[3] < sc.RELIABLE_ALPHA else 'no'} ({sc.p_text(nl_fig[3])})"
        after = f"{'yes' if qb < sc.RELIABLE_ALPHA else 'no'} ({srm.adjusted_text(q, qb)})"
        share = f"{agree:,} of {valid:,} ({agree / valid:.1%})" if valid else "-"
        lines.append(
            f"| {sc.NAMES[model]} | {srm.cell(c_fig)} | {srm.cell(nl_fig)} | {srm.cell(g_fig)} "
            f"| {left} | {before} | {after} | {share} |"
        )
    return lines


def scores(results=srm.RESULTS):
    """Every finished model's figures and both differences, and the models still waiting."""
    key, info = srm.load_info()
    n_actions = info[0]
    counts = srm.real_counts()
    _, _, both_orders = srm.load_orders(key)
    _, _, balanced_six = srm.balanced_table(both_orders, info, counts)
    g_orders = {o: srm.load_files(names, key) for o, names in sg.G_FILES.items()}
    nl_orders = {o: srm.load_files(names, key, results) for o, names in FILES.items()}
    top = sg.top_expected_points()
    done, waiting, ep_help, label_help = [], [], [], []
    for model in sg.g_models():
        if not srm.has_every_order(nl_orders, model, CONDITION, n_actions):
            waiting.append(model)
            continue
        # Both comparisons go play by play over every order, so C and G must hold every order.
        for orders, cond in ((both_orders, C_CONDITION), (g_orders, G_CONDITION)):
            if not srm.has_every_order(orders, model, cond, n_actions):
                raise ValueError(f"{sc.NAMES[model]} lacks an order in condition {cond}")
        nl_values, nl_missing = sg.play_values(nl_orders, model, CONDITION, n_actions)
        c_values, _ = sg.play_values(both_orders, model, C_CONDITION, n_actions)
        g_values, _ = sg.play_values(g_orders, model, G_CONDITION, n_actions)
        ep_help.append((model, sg.difference(nl_values, c_values, info, counts)))
        label_help.append((model, sg.difference(g_values, nl_values, info, counts)))
        done.append(
            (
                model,
                balanced_six[(model, C_CONDITION)][0],
                figure(g_values, info, counts),
                figure(nl_values, info, counts),
                len(nl_missing),
                follows_top(nl_orders, model, top, CONDITION),
            )
        )
    return done, waiting, ep_help, label_help


def report(results=srm.RESULTS):
    done, waiting, ep_help, label_help = scores(results)
    table_1 = "\n".join(reliability_lines(done, waiting))
    table_2 = sg.difference_table(
        ep_help, len(waiting), "G without labels minus C", count=HOLM_ROWS
    )
    table_3 = sg.difference_table(
        label_help, len(waiting), "G minus G without labels", count=HOLM_ROWS
    )
    so_far = " so far" if waiting else ""
    still_to_come = (
        "Rows still to come: "
        + ", ".join(sc.NAMES[m] for m in waiting)
        + ". Each test still missing enters its count with p = 1, so every adjusted value "
        "below is an upper bound on its final value."
        if waiting
        else "Every row is in, so no test enters a count at p = 1."
    )
    return f"""# System G without its risk labels{so_far}: reliability, and what the expected points and the labels each add

Written by `real_mix/score_g_no_labels.py`; the method is in its opening comment. Each cell is the win probability given up, in percentage points, re-averaged to the real mix of 2026 plays; lower is better.

"G without labels" gives a model system G's prompt with its two risk-label lines left out: system C's prompt plus the expected points of each action. So G's change from C splits in two. G without labels minus C is the part the expected points give, and G minus G without labels is the part the two labels give (Joseph Catanzarite, 25 November 2026).

The replies are in the `results/g_no_labels/trial_g_no_labels_*.jsonl` files, named as system G's files are: "200" marks the 200 test plays and "between" the 100 between plays, a name ending in `_qwen_colab` holds Qwen 2.5 7B's replies from Colab, and one ending in `_qwen` holds Qwen3.5-9B's, with its reasoning on and off. C's and G's replies are those `real_mix/score_system_g.py` reads.

Each of the three tables below answers its own question, so each has its own Holm count of {HOLM_ROWS} tests, one for each model. {still_to_come}

## Table 1. Is each model reliable in G without labels?

A bold cell's whole 95% range lies under {st.CRITICAL_VALUE_PP} point. A row is reliable when its adjusted one-sided p-value is under {sc.RELIABLE_ALPHA}. The C and G columns are there for comparison; their tests are on Table 4's page and on system G's page.

{table_1}

The last column counts, over every order, the valid replies in G without labels that chose the action with the highest expected points in the prompt.

## Table 2. Do the expected points help?

Each difference is a play's value in G without labels minus its value in C, on the plays both have, re-averaged like the figures above. A negative difference means the expected points help. The p-value is two-sided and comes from the same redraws as the range, and a difference is beyond luck when its adjusted p-value is under {sc.DIFF_ALPHA}.

{table_2}

## Table 3. Do the two risk labels help?

Each difference is a play's value in G minus its value in G without labels. A negative difference means the two risk labels help. The test and the Holm count are as in Table 2.

{table_3}
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--results",
        type=Path,
        default=srm.RESULTS,
        help="the folder that holds the G-without-labels result files (default: results/)",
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
