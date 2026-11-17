"""H2's paired comparisons: system C minus system B, and system D minus system B, model by model.

H2 says that decomposition improves decisions. Systems C and D test it by adding numbers to
system B's prompt: two success chances in C, and win probabilities in D. Each comparison takes,
play by play, a model's value in C (or D) minus its value in B, on the plays both have. A play's
value is Table 4's: the mean of its per-order means (score_real_mix.balanced_values). The
differences are re-averaged over the six groups by their real 2026 counts, with a 95% range that
redraws whole games 10,000 times (score_real_mix.weighted_difference). A negative difference
means the added numbers help: the model gives up less win probability than in B.

For example, a model that gives up 1.20 points on a play in B and 0.45 on it in C has a C minus
B of -0.75 on that play.

Both comparisons support one claim, H2, so their 20 tests (ten models, two comparisons each)
share one Holm count (Joseph Catanzarite, 17 November 2026; study log entry 50). As for system
G's differences (score_system_g.py), each p-value is two-sided, and a difference is beyond luck
when its adjusted p-value is under 0.05.

Every model in systems B to D answered every order, so no test enters at p = 1. A model+system
without every order stops the page.

    python real_mix/score_paired.py
"""

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import score_real_mix as srm  # noqa: E402
import score_system_g as sg  # noqa: E402

sc, st = srm.sc, srm.st
OUT_MD = srm.RESULTS / "paired_comparisons.md"
BASE = "none"  # system B
ADDED = (("components", "C"), ("full", "D"))
HOLM_TESTS = 20  # H2's one count: C minus B and D minus B for each of the ten models


def models():
    """The models of systems B to D still in the study (the ten score_system_g plans G for)."""
    return sg.g_models()


def comparisons(both_orders, info, counts):
    """(model, system, difference, plays compared) for C minus B and D minus B, in table order.

    difference is score_system_g.difference's tuple: the figure, its 95% range, its two-sided
    p-value and the redraws dropped.
    """
    n_actions = info[0]
    out = []
    for model in models():
        for cond in (BASE, *(c for c, _ in ADDED)):
            if not srm.has_every_order(both_orders, model, cond, n_actions):
                raise ValueError(f"{sc.NAMES[model]} lacks every order in {cond!r}")
        b_values, _ = sg.play_values(both_orders, model, BASE, n_actions)
        for cond, system in ADDED:
            values, _ = sg.play_values(both_orders, model, cond, n_actions)
            compared = len(set(values) & set(b_values))
            diff = sg.difference(values, b_values, info, counts)
            out.append((model, system, diff, compared))
    return out


def paired_table(rows):
    """The table of the 20 differences under one Holm count, and each row's verdict.

    As in Table 4, Holm runs over the p-values and over their upper bounds; the verdict uses the
    bound. Returns the table text and (model, system, difference, beyond luck) for each row.
    """
    no_p = [f"{sc.NAMES[m]} in {s}" for m, s, d, _ in rows if math.isnan(d[3])]
    if no_p:
        raise ValueError(f"differences with no p-value: {', '.join(no_p)}")
    if len(rows) != HOLM_TESTS:
        raise ValueError(f"expected {HOLM_TESTS} tests, found {len(rows)}")
    if {(m, s) for m, s, _, _ in rows} != {(m, s) for m in models() for _, s in ADDED}:
        raise ValueError("each model needs exactly one C minus B and one D minus B")
    exact = st.holm([d[3] for _, _, d, _ in rows])
    bounds = st.holm([sg.two_sided_upper(d) for _, _, d, _ in rows])
    lines = [
        "| Model | Comparison | Difference (95% range) | Plays compared "
        f"| Before Holm (p) | Beyond luck after Holm over {HOLM_TESTS}, at worst (adjusted p) |",
        "|---|---|---|---|---|---|",
    ]
    verdicts = []
    for (model, system, d, compared), q, qb in zip(rows, exact, bounds):
        beyond = qb < sc.DIFF_ALPHA
        after = f"{'yes' if beyond else 'no'} ({srm.adjusted_text(q, qb)})"
        lines.append(
            f"| {sc.NAMES[model]} | {system} minus B | {sg.signed(d)} | {compared} "
            f"| {sc.p_text(d[3])} | {after} |"
        )
        verdicts.append((model, system, d, beyond))
    return "\n".join(lines), verdicts


def listed(names):
    """A count and its names, separated by semicolons because some names hold commas."""
    return f"{len(names)} ({'; '.join(names)})" if names else "none"


def summary(verdicts):
    """One line per comparison: which models it helps, hurts, or leaves within luck."""
    out = []
    for _, system in ADDED:
        mine = [(m, d, b) for m, s, d, b in verdicts if s == system]
        helps = [sc.NAMES[m] for m, d, b in mine if b and d[0] < 0]
        # Every beyond-luck row lands in one list, even a point of exactly 0.
        hurts = [sc.NAMES[m] for m, d, b in mine if b and not d[0] < 0]
        within = [sc.NAMES[m] for m, d, b in mine if not b]
        out.append(
            f"- **{system} minus B.** Of the {len(mine)} models, beyond luck, system {system} "
            f"gives up less than B for {listed(helps)}, and more for {listed(hurts)}. "
            f"The difference is within luck for {listed(within)}."
        )
    return "\n".join(out)


def report(results=srm.RESULTS):
    key, info = srm.load_info()
    counts = srm.real_counts()
    _, _, both_orders = srm.load_orders(key, results)
    table, verdicts = paired_table(comparisons(both_orders, info, counts))
    return f"""# H2's paired comparisons: system C against B, and system D against B

Written by `real_mix/score_paired.py`; the method is in its opening comment. Each cell is a difference in the win probability given up, in percentage points, re-averaged to the real mix of 2026 plays. A negative difference means the added numbers help: the model gives up less in C (or D) than in B.

Every value is balanced for the order of the actions, as in Table 4, and each difference uses the plays where both systems have a valid value (of 300). Both comparisons test one claim, H2, so their {HOLM_TESTS} tests share one Holm count (study log entry 50). Each p-value is two-sided and comes from the same redraws as the range. A difference is beyond luck when its adjusted p-value is under {sc.DIFF_ALPHA}.

{summary(verdicts)}

{table}
"""


def main():
    OUT_MD.write_text(report(), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
