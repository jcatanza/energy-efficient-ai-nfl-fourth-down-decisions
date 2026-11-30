"""System G's scores so far: reliability, G against C, and G against expected points alone.

System G (condition "risk", system_g/build_g_inputs.py) gives a small model system C's prompt
plus Lu Zhu's expected points for each action and two risk labels. This page scores every
model+system whose G run holds every play in every order, with the method of Table 4
(score_real_mix.py): one value per play, the mean of its per-order means, re-averaged over the
six groups by their real 2026 counts, with a 95% range that redraws whole games 10,000 times.

System G is a separate experiment, so its tests are counted apart from Table 4's 34
model+systems (Joseph Catanzarite, 17 November 2026). Each of its three questions supports its
own claim, so each has its own Holm count:

1. Is each model reliable in G? Ten tests, one G row for each model in systems B to D. A row is
   reliable when its adjusted one-sided p-value is under 0.025, as in Table 4. Expected points
   alone, a benchmark with no model that takes the action with the highest expected points on
   every play, follows as a last row for reference, with no test and no place in the count
   (Joseph Catanzarite, 22 November 2026; study log entry 64; until then it was the eleventh).
2. Does G improve on C? Ten tests, one for each model: each play's G value minus its C value,
   on the plays both have, re-averaged in the same way. A negative difference means G gives up
   less win probability than C.
3. Does each model in G match expected points alone? Ten tests: each play's G value minus
   the value of expected points alone on that play. A positive difference means the model
   gives up more than expected points alone. (Until 17 November it was called "the expected-points rule"; study log entry 50.)

A difference's p-value is two-sided and comes from the same redraws as its range
(score_real_mix.weighted_difference). It is beyond luck when its adjusted p-value is under
0.05, the study's rule for differences.

Until every G run is in, each test still missing enters its count with p = 1. Holm's adjusted
values never rise when an input p-value falls, so the adjusted values printed then are upper
bounds on the final ones: a "yes" stays a "yes". The page says whether any row is still to
come.

The page also says whether one Holm count over Table 4's tests and G's reliability tests would
change any verdict (study log entry 50), so the choice of separate counts can be checked.

    python real_mix/score_system_g.py [--g-results DIR]
"""

import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import score_real_mix as srm  # noqa: E402

sc, st = srm.sc, srm.st
CONDITION, SYSTEM = "risk", "G"
OUT_MD = srm.RESULTS / "system_g_scores.md"
HOLM_ROWS = 10  # G's own count: the ten G rows (expected points alone is a benchmark, untested)
RULE = "Expected points alone (no model)"
# Each order's G replies. The 200 test plays and the between plays share one file list per order;
# the reversed file of the 200 holds only the two-action plays, which is all that order needs.
OPENROUTER_G_FILES = {
    "usual": ("trial_g_200_usual.jsonl", "trial_g_between_usual.jsonl"),
    "reversed": ("trial_g_200_reversed.jsonl", "trial_g_between_reordered.jsonl"),
    "rotation 2": ("trial_g_200_rotation2.jsonl", "trial_g_between_rotation2.jsonl"),
    "rotation 3": ("trial_g_200_rotation3.jsonl", "trial_g_between_rotation3.jsonl"),
}
# Qwen 2.5 7B's G files from Colab carry the same names with "_qwen_colab" added (study log
# entry 48), as its runs of systems B to D do. Qwen3.5-9B's, with its reasoning on and off, add
# "_qwen" (entry 53).
G_SUFFIXES = ("_qwen_colab", "_qwen")
G_FILES = {
    order: names
    + tuple(n.replace(".jsonl", f"{s}.jsonl") for s in G_SUFFIXES for n in names)
    for order, names in OPENROUTER_G_FILES.items()
}


G_INPUTS = srm.STUDY / "system_g" / "g_inputs.json"


def top_expected_points():
    """case_id -> the action with the highest expected points in G's prompt (Lu Zhu's EP v0.1)."""
    blocks = json.loads(G_INPUTS.read_text(encoding="utf-8"))["cases"]
    return {
        case: max(
            b["expected_points_by_action"], key=b["expected_points_by_action"].get
        )
        for case, b in blocks.items()
    }


def expected_points_alone(key, info, counts, top):
    """A reference with no model: take the top expected-points action on every play.

    Returns its re-averaged figure and the number of plays where it is nfl4th's best action.
    """
    n_actions, kinds, games = info
    # The inputs also hold the extra plays (study log entry 78); score only the key's plays.
    cases = sorted(key)
    fig = srm.weighted_figure(
        [key[c]["deficit"][top[c]] for c in cases],
        [srm.group_of(c, n_actions, kinds) for c in cases],
        [games[c] for c in cases],
        {g: counts[g] for g in srm.ALL_SIX},
    )
    return fig, sum(top[c] == key[c]["best"] for c in cases), len(cases)


def follows_top(rows_by_order, model, top):
    """(valid G replies that chose the top expected-points action, valid G replies), every order."""
    chosen = [
        r["chosen"] == top[r["case_id"]]
        for rows in rows_by_order.values()
        for r in rows
        if r["model_id"] == model
        and r["condition"] == CONDITION
        and r["outcome"] == "ok"
    ]
    return sum(chosen), len(chosen)


def g_models():
    """The models G is planned for: every model still in the study in systems B to D."""
    return [
        m
        for group in ("small", "reasoning")
        for m in sc.LISTED[group]
        if m not in srm.rt.RETIRED
    ]


def play_values(rows_by_order, model, cond, n_actions):
    return srm.balanced_values(rows_by_order, model, cond, n_actions, sorted(n_actions))


DIFF_ROWS = (
    10  # each comparison's own Holm count: one test for each model G is planned for
)


def difference(a_values, b_values, info, counts):
    """a minus b, play by play on the plays both have, re-averaged over the six groups.

    Returns the difference, its 95% range, its two-sided p-value against zero and the redraws
    dropped (score_real_mix.weighted_difference).
    """
    n_actions, kinds, games = info
    both = sorted(set(a_values) & set(b_values))
    return srm.weighted_difference(
        [a_values[c] - b_values[c] for c in both],
        [srm.group_of(c, n_actions, kinds) for c in both],
        [games[c] for c in both],
        {g: counts[g] for g in srm.ALL_SIX},
    )


def two_sided_upper(diff, n_boot=srm.N_BOOT):
    """A difference's two-sided p-value, or its upper bound when no redraw falls on the other
    side of zero. The count then gives p = 0, but the p-value is only known to be under twice
    1 over the redraws kept: under 0.0002 for 10,000."""
    p, kept = diff[3], n_boot - diff[4]
    if math.isnan(p) or p > 0 or kept == 0:
        return p
    return 2 / kept


def signed(fig):
    point, lo, hi = fig[0], fig[1], fig[2]
    return f"{point:+.2f} ({lo:+.2f} to {hi:+.2f})"


def difference_table(rows, missing, label, count=DIFF_ROWS):
    """A table of paired differences with its own Holm count of `count` tests (DIFF_ROWS for G).

    rows holds (model, difference) for each model that has the comparison, and missing counts
    the models that do not have it yet. Each missing test enters at p = 1, so the adjusted
    values are upper bounds on the final ones. As in Table 4, Holm runs over the p-values and
    over their upper bounds; the verdict uses the bound.
    """
    no_p = [sc.NAMES[m] for m, d in rows if math.isnan(d[3])]
    if no_p:
        raise ValueError(f"differences with no p-value: {', '.join(no_p)}")
    if len(rows) + missing != count:
        raise ValueError(f"expected {count} tests, found {len(rows) + missing}")
    ones = [1.0] * missing
    exact = st.holm([d[3] for _, d in rows] + ones)
    bounds = st.holm([two_sided_upper(d) for _, d in rows] + ones)
    lines = [
        f"| Model | {label} (95% range) | Before Holm (p) "
        f"| Beyond luck after Holm over {count}, at worst (adjusted p) |",
        "|---|---|---|---|",
    ]
    for (model, d), q, qb in zip(rows, exact, bounds):
        after = f"{'yes' if qb < sc.DIFF_ALPHA else 'no'} ({srm.adjusted_text(q, qb)})"
        lines.append(
            f"| {sc.NAMES[model]} | {signed(d)} | {sc.p_text(d[3])} | {after} |"
        )
    return "\n".join(lines)


def one_count(t4_upper, g_upper):
    """The verdicts that change when Table 4's tests and G's reliability tests share one count.

    Each argument lists (name, p-value upper bound) pairs, with a missing test at p = 1. Holm
    runs over each list apart, as the pages do, and over both together. Returns the size of the
    single count and the names whose verdict differs between the two.
    """
    # A NaN would drop out of a Holm count and shift the names against the adjusted values.
    no_p = [name for name, p in t4_upper + g_upper if math.isnan(p)]
    if no_p:
        raise ValueError(f"rows with no p-value: {', '.join(no_p)}")
    apart = list(st.holm([p for _, p in t4_upper]))
    apart += list(st.holm([p for _, p in g_upper]))
    rows = t4_upper + g_upper
    together = list(st.holm([p for _, p in rows]))
    changed = [
        name
        for (name, _), a, b in zip(rows, apart, together)
        if (a < sc.RELIABLE_ALPHA) != (b < sc.RELIABLE_ALPHA)
    ]
    return len(rows), changed


def report(g_results=srm.RESULTS):
    key, info = srm.load_info()
    n_actions = info[0]
    counts = srm.real_counts()
    rows_200, between, both_orders = srm.load_orders(key)
    _, _, usual_six = srm.usual_table(rows_200, between["usual"], info, counts)
    _, _, balanced_six = srm.balanced_table(both_orders, info, counts)
    g_orders = {
        o: srm.load_files(names, key, g_results) for o, names in G_FILES.items()
    }

    top = top_expected_points()
    ep_fig, ep_best, ep_plays = expected_points_alone(key, info, counts, top)
    rule_values = {c: key[c]["deficit"][top[c]] for c in key}
    done, waiting, against_c, against_rule = [], [], [], []
    for model in g_models():
        if not srm.has_every_order(g_orders, model, CONDITION, n_actions):
            waiting.append(model)
            continue
        g_values, g_missing = play_values(g_orders, model, CONDITION, n_actions)
        cases = sorted(g_values)
        g_fig = srm.weighted_figure(
            [g_values[c] for c in cases],
            [srm.group_of(c, n_actions, info[1]) for c in cases],
            [info[2][c] for c in cases],
            {g: counts[g] for g in srm.ALL_SIX},
        )
        # C's figure as Table 4 takes it: balanced for order where the model answered every
        # order in C, else its usual-order figure. G minus C needs C's per-play values in every
        # order, so that test waits (p = 1) while C has only the usual order.
        if (model, "components") in balanced_six:
            c_fig = balanced_six[(model, "components")][0]
            c_values, _ = play_values(both_orders, model, "components", n_actions)
            against_c.append((model, difference(g_values, c_values, info, counts)))
        else:
            c_fig = usual_six.get((model, "components"), ((math.nan,) * 5, "-"))[0]
        against_rule.append((model, difference(g_values, rule_values, info, counts)))
        done.append(
            (model, c_fig, g_fig, len(g_missing), follows_top(g_orders, model, top))
        )

    # Table 1's Holm count: the finished G rows and p = 1 for each G row still missing. Expected
    # points alone is a benchmark, so it has no test and stays out of the count. A NaN p-value
    # would drop out of the count, so a row without one stops the page.
    figs = [row[2] for row in done]
    no_p = [sc.NAMES[row[0]] for row in done if math.isnan(row[2][3])]
    if no_p:
        raise ValueError(f"rows with no p-value: {', '.join(no_p)}")
    if len(figs) + len(waiting) != HOLM_ROWS:
        raise ValueError(f"expected {HOLM_ROWS} rows, found {len(figs) + len(waiting)}")
    # As in Table 4, Holm runs over the p-values and over their upper bounds; the verdict uses
    # the bound, and where the two differ the table prints "p <" the bound.
    ones = [1.0] * len(waiting)
    exact = st.holm([f[3] for f in figs] + ones)
    bounds = st.holm([srm.p_upper(f) for f in figs] + ones)
    adjusted = list(zip(exact, bounds))

    def verdicts(fig, q, qb):
        before = (
            f"{'yes' if fig[3] < sc.RELIABLE_ALPHA else 'no'} ({sc.p_text(fig[3])})"
        )
        after = (
            f"{'yes' if qb < sc.RELIABLE_ALPHA else 'no'} ({srm.adjusted_text(q, qb)})"
        )
        return before, after

    lines = [
        "| Model | C, as in Table 4 (95% range) | G, every order (95% range) "
        "| Plays left out in G | Passes before Holm (p) "
        f"| Reliable after Holm over {HOLM_ROWS}, at worst (adjusted p) "
        "| Valid G replies that take the top expected points |",
        "|---|---|---|---|---|---|---|",
    ]
    for (model, c_fig, g_fig, left, (agree, valid)), (q, qb) in zip(done, adjusted):
        before, after = verdicts(g_fig, q, qb)
        share = f"{agree:,} of {valid:,} ({agree / valid:.1%})" if valid else "-"
        lines.append(
            f"| {sc.NAMES[model]} | {srm.cell(c_fig)} | {srm.cell(g_fig)} "
            f"| {left} | {before} | {after} | {share} |"
        )
    # The benchmark row: its figure for reference, not bold, with no test and no verdict.
    lines.append(
        f"| {RULE} | - | {srm.reference_cell(ep_fig)} | {len(n_actions) - ep_plays} "
        f"| - | - | - |"
    )
    table_2 = difference_table(
        against_c, len(waiting) + len(done) - len(against_c), "G minus C"
    )
    table_3 = difference_table(
        against_rule, len(waiting), "G minus expected points alone"
    )

    # The check of separate counts: Table 4's tests as its page counts them (the model+systems,
    # without System H), and G's tests in the order of Table 1's count.
    _, t4_rows = srm.reliability_table(
        balanced_six, usual_six, srm.system_h_figure(info, counts)
    )
    t4_upper = [
        (f"{sc.NAMES[m]} in {s}", srm.p_upper(f)) for m, s, _, f, _ in srm.tested(t4_rows)
    ]
    g_upper = [(f"{sc.NAMES[row[0]]} in G", srm.p_upper(row[2])) for row in done]
    g_upper += [(f"{sc.NAMES[m]} in G", 1.0) for m in waiting]
    n_one, changed = one_count(t4_upper, g_upper)
    one_count_line = (
        f"One Holm count over Table 4's {len(t4_upper)} tests and these {HOLM_ROWS}, "
        f"{n_one} in all, would change "
        + (
            f"{len(changed)} verdict{'' if len(changed) == 1 else 's'}: "
            f"{', '.join(changed)}."
            if changed
            else "no verdict."
        )
        + (
            " Each missing G row enters it with p = 1 (study log entry 50)."
            if waiting
            else ""
        )
    )

    missing = ", ".join(sc.NAMES[m] for m in waiting)
    so_far = " so far" if waiting else ""
    still_to_come = (
        f"G rows still to come: {missing}. Each test still missing enters its count with "
        "p = 1, so every adjusted value below is an upper bound on its final value."
        if waiting
        else "Every G row is in, so no test enters a count at p = 1."
    )
    # A model with a G row but only the usual order in C has no G-minus-C test yet.
    have_c = {m for m, _ in against_c}
    no_c = ", ".join(sc.NAMES[row[0]] for row in done if row[0] not in have_c)
    waits_on_c = (
        f" Still without the comparison, because system C lacks every order: {no_c}."
        if no_c
        else ""
    )
    return f"""# System G{so_far}: reliability, G against C, and G against expected points alone

Written by `real_mix/score_system_g.py`; the method is in its opening comment. Each cell is the win probability given up, in percentage points, re-averaged to the real mix of 2026 plays; lower is better.

The replies are in the `results/trial_g_*.jsonl` files. In a file name, "200" marks the 200 test plays and "between" the 100 between plays, so a "200" file and its "between" file together cover all 300 plays. A name ending in `_qwen_colab` holds Qwen 2.5 7B's replies from Colab, and one ending in `_qwen` holds Qwen3.5-9B's, with its reasoning on and off.

System G is a separate experiment, so its tests are counted apart from Table 4's 34 model+systems (Joseph Catanzarite, 17 November 2026). Each of the three tables below answers its own question, so each has its own Holm count. {still_to_come}

## Table 1. Is each model reliable in system G?

A bold cell's whole 95% range lies under {st.CRITICAL_VALUE_PP} point. The Holm count holds {HOLM_ROWS} tests: one G row for each model in systems B to D. A row is reliable when its adjusted p-value is under {sc.RELIABLE_ALPHA}. The last row, expected points alone, is a benchmark that tests no hypothesis: it gives its figure and range for reference, with no test (Joseph Catanzarite, 22 November 2026).

{chr(10).join(lines)}

Expected points alone uses no model: it takes the action with the highest expected points on each of the {ep_plays} plays. That action is nfl4th's best action on {ep_best} of them. The last column counts, over every order, the valid G replies that chose that same action.

{one_count_line}

## Table 2. Does system G improve on system C?

Each difference is a play's G value minus its C value, on the plays both have, re-averaged like the figures above. A negative difference means G gives up less than C. The p-value is two-sided and comes from the same redraws as the range. The Holm count holds {DIFF_ROWS} tests, one for each model, and a difference is beyond luck when its adjusted p-value is under {sc.DIFF_ALPHA}.{waits_on_c}

{table_2}

## Table 3. Does each model in system G match expected points alone?

Each difference is a play's G value minus the value of expected points alone on that play. A positive difference means the model gives up more than expected points alone, so it loses part of the help in its prompt. The test and the Holm count are as in Table 2.

{table_3}
"""


def snapshot_ok(path):
    """True when the file ends with a complete line, so a run still writing it cannot break the read."""
    data = path.read_bytes()
    return not data or data.endswith(b"\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--g-results",
        type=Path,
        default=srm.RESULTS,
        help="the folder that holds the G result files (default: results/)",
    )
    args = ap.parse_args(argv)
    for names in G_FILES.values():
        for name in names:
            path = args.g_results / name
            if path.exists() and not snapshot_ok(path):
                raise SystemExit(f"{path} ends mid-line; a run is still writing it")
    OUT_MD.write_text(report(args.g_results), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
