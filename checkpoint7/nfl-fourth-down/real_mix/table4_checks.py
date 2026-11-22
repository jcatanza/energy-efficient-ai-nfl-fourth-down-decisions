"""The checks behind Table 4 of results/real_mix_scores.md that the methodology section quotes.

It reads the same records and makes the same redraws as real_mix/score_real_mix.py, so every
figure here equals the one in Table 4 or in its Table 1. It writes three parts:

1. The games behind the two sets of plays. Each redraw draws whole games, with replacement,
   from the games that hold the figure's values. For a figure with a value in every game, the
   size of a redraw is the number of games that give plays to either set.
2. The redraws behind each row of Table 4: how many redraws fall at or above the critical value
   of 1.0 point. That count over the redraws kept is the one-sided p-value before the Holm
   adjustment. For example, 28 redraws of 10,000 give p = 0.0028. When no redraw reaches it, the
   p-value is not 0 but under 1 over the redraws kept, so 0 of 10,000 prints as "under 0.0001".
3. How much balancing for order changes each figure. For every model+system that answered
   every order, it gives the balanced figure (Table 4's) minus the usual-order figure (Table 1's),
   both re-averaged with the between plays. A verdict before the Holm adjustment differs when
   one figure's range lies wholly under the critical value and the other's does not.

These figures came first from two read-only scripts of 15 November 2026 (study log entry 44).

    python real_mix/table4_checks.py     # writes results/table4_checks.md
"""

import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import score_real_mix as rm  # noqa: E402

sc, st = rm.sc, rm.st
OUT_MD = rm.RESULTS / "table4_checks.md"
# A change smaller than this counts as no change: the pages print figures to two decimals.
NO_CHANGE = 0.005


def game_counts(games):
    """Plays and games of each set. games maps a case ID to its game; test plays start with
    "c" and between plays with "b"."""
    test = {g for c, g in games.items() if c.startswith("c")}
    between = {g for c, g in games.items() if c.startswith("b")}
    return {
        "test plays": sum(1 for c in games if c.startswith("c")),
        "between plays": sum(1 for c in games if c.startswith("b")),
        "test games": len(test),
        "between games": len(between),
        "both": len(test & between),
        "together": len(test | between),
    }


def redraws_at_or_above(fig, n_boot=rm.N_BOOT):
    """(redraws at or above the critical value, redraws kept) for a figure of weighted_figure."""
    kept = n_boot - fig[4]
    return round(fig[3] * kept), kept


def signed(x):
    """A change with its sign, to two decimals; a change that rounds to zero prints as 0.00."""
    text = f"{x:+.2f}"
    return "0.00" if text in ("+0.00", "-0.00") else text


def order_changes(usual_six, balanced_six, bar=st.CRITICAL_VALUE_PP):
    """(model, condition, usual figure, balanced figure, balanced minus usual, verdict differs)
    for every model+system with a balanced figure, largest change first."""
    out = []
    for (model, cond), (bal, _) in balanced_six.items():
        if (model, cond) not in usual_six:
            raise ValueError(
                f"{model} in {cond} has a balanced figure but no usual-order one"
            )
        usual = usual_six[(model, cond)][0]
        differs = (usual[2] < bar) != (bal[2] < bar)
        out.append((model, cond, usual, bal, bal[0] - usual[0], differs))
    return sorted(out, key=lambda r: (-abs(r[4]), sc.NAMES[r[0]], r[1]))


def system_of():
    """(model, condition) -> its system letter, for the models still in the study."""
    return {(m, c): s for _, m, c, s in rm.model_systems()}


def games_part(counts):
    return "\n".join(
        [
            "## 1. The games behind the two sets of plays",
            "",
            "| What it counts | Number |",
            "|---|---|",
            f"| Test plays | {counts['test plays']} |",
            f"| Between plays | {counts['between plays']} |",
            f"| Games that give test plays | {counts['test games']} |",
            f"| Games that give between plays | {counts['between games']} |",
            f"| Games that give plays to both sets | {counts['both']} |",
            "| Games in all: the games a redraw draws, with replacement, for a figure with a "
            f"value in every game | {counts['together']} |",
            "",
            f"The games in all are {counts['test games']} + {counts['between games']} - "
            f"{counts['both']} = {counts['together']}, because the games that give plays to "
            "both sets count once.",
        ]
    )


def p_value_cell(n, kept, p):
    """The p-value before Holm as the page prints it: under 1 over the redraws kept when n is 0."""
    if kept == 0:
        return "-"
    if n == 0:
        bound = 1 / kept
        places = max(4, 3 - math.floor(math.log10(bound)))  # four significant figures
        return "under " + f"{bound:.{places}f}".rstrip("0").rstrip(".")
    return f"{p:.4f}"


def redraws_part(t4_rows):
    lines = [
        "## 2. The redraws behind each row of Table 4",
        "",
        f"Each row gives Table 4's figure and how many redraws fall at or above "
        f"{st.CRITICAL_VALUE_PP} point. That count over the redraws kept is the p-value "
        "before the Holm adjustment; Table 4 gives the adjusted value. When no redraw reaches it, "
        "the p-value is not 0 but under 1 over the redraws kept. System H is a benchmark that tests "
        "no hypothesis: its row counts its redraws for reference, with no test and no p-value "
        "(study log entry 64).",
        "",
        "| Model | System | Orders asked | Figure (95% range) | Redraws at or above "
        f"{st.CRITICAL_VALUE_PP} | p-value before Holm |",
        "|---|---|---|---|---|---|",
    ]
    for model, system, orders, fig, _ in t4_rows:
        n, kept = redraws_at_or_above(fig)
        if model == rm.SYSTEM_H:  # a benchmark: no test, so no bold and no p-value
            lines.append(
                f"| {rm.SYSTEM_H} | {system} | {orders} | {rm.reference_cell(fig)} "
                f"| {n:,} of {kept:,} | - |"
            )
            continue
        lines.append(
            f"| {sc.NAMES[model]} | {system} | {orders} | {rm.cell(fig)} | {n:,} of {kept:,} "
            f"| {p_value_cell(n, kept, fig[3])} |"
        )
    return "\n".join(lines)


def order_part(changes):
    systems = system_of()
    diffs = [r[4] for r in changes]
    differ = [r for r in changes if r[5]]
    bar = st.CRITICAL_VALUE_PP
    lines = [
        "## 3. How much balancing for order changes each figure",
        "",
        f"Each change is the figure balanced for order minus the usual-order figure, for the "
        f"{len(changes)} model+systems that answered every order. Both figures are re-averaged "
        f"with the between plays. A change under {NO_CHANGE} either way counts as none.",
        "",
        "| What it counts | Value |",
        "|---|---|",
        f"| Model+systems with every order | {len(changes)} |",
        f"| Smallest change | {signed(min(diffs))} |",
        f"| Median change | {signed(statistics.median(diffs))} |",
        f"| Mean change | {signed(statistics.mean(diffs))} |",
        f"| Largest change | {signed(max(diffs))} |",
        f"| Figures raised by balancing | {sum(d > NO_CHANGE for d in diffs)} |",
        f"| Figures lowered by balancing | {sum(d < -NO_CHANGE for d in diffs)} |",
        f"| Verdicts before Holm that differ (range wholly under {bar} or not) | {len(differ)} |",
        "",
        "Every model+system with every order, largest change first. A star marks a verdict "
        "that differs.",
        "",
        "| Model | System | Usual order (95% range) | Balanced for order (95% range) | Change |",
        "|---|---|---|---|---|",
    ]
    for model, cond, usual, bal, d, differs in changes:
        lines.append(
            f"| {sc.NAMES[model]} | {systems[(model, cond)]} | {rm.cell(usual)} "
            f"| {rm.cell(bal)} | {signed(d)}{' *' if differs else ''} |"
        )
    return "\n".join(lines)


def report(results=rm.RESULTS):
    key, info = rm.load_info()
    counts = rm.real_counts()
    rows_200, between, both_orders = rm.load_orders(key, results)
    _, _, usual_six = rm.usual_table(rows_200, between["usual"], info, counts)
    _, _, balanced_six = rm.balanced_table(both_orders, info, counts)
    _, t4_rows = rm.reliability_table(
        balanced_six, usual_six, rm.system_h_figure(info, counts)
    )
    return (
        "\n\n".join(
            [
                "# The checks behind Table 4",
                "Written by `real_mix/table4_checks.py`; the method is in its opening comment. It "
                "reads the same records and makes the same redraws as `real_mix/score_real_mix.py`, "
                "so each figure equals the one in `results/real_mix_scores.md`. Each figure is the "
                "win probability given up per play, in percentage points, re-averaged with the "
                "between plays. A bold figure passes the reliability test before the Holm "
                f"adjustment: its whole 95% range lies under {st.CRITICAL_VALUE_PP} point.",
                games_part(game_counts(info[2])),
                redraws_part(t4_rows),
                order_part(order_changes(usual_six, balanced_six)),
            ]
        )
        + "\n"
    )


def main():
    OUT_MD.write_text(report(), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
