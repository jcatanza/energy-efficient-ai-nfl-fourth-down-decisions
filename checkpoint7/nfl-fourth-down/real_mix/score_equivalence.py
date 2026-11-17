"""H1's equivalence test: each small model in system C against Claude Opus 5.5 in system E.

H1 says that small models match large ones. A difference test that finds nothing does not show
that two figures are the same, so a match needs an equivalence test (methodology section 3.4).
For each of the ten models still in the study, the test takes, play by play, the model's value
in system C minus Claude Opus 5.5's value in system E, on the plays both have. A positive
difference means the small model gives up more win probability than Claude Opus 5.5.

For example, a model that gives up 0.30 points on a play where Claude Opus 5.5 gives up 0.10
has a difference of +0.20 on that play.

Both sides use the usual order only, because the large models answered only that order. A
play's value is therefore the mean of its valid replies in the usual order, not Table 4's
balanced value. The differences are re-averaged over the six groups by their real 2026 counts,
with a 95% range that redraws whole games 10,000 times (score_real_mix.weighted_redraws).
Claude Opus 5.5 is the stronger of the two large models, so choosing it can only make a match
less likely.

The margin is 0.25 points per play, a quarter of the reliability bar of 1.0 point (Joseph
Catanzarite, 17 November 2026, after Table 4 was seen). The test is the pair of one-sided tests
used for equivalence. One asks whether the difference lies above -0.25, and its p-value is the
share of redrawn figures at -0.25 or below. The other asks whether it lies under +0.25, and its
p-value is the share at +0.25 or above. The test's p-value is the larger of the two. Before the
Holm adjustment, a model matches when that p-value is under 0.025; its 95% range then lies
inside -0.25 to +0.25. The two can differ only in a tie, with exactly 250 of the 10,000 redraws
at one end of the margin or beyond. As in the reliability test, a count of 0 gives only an upper bound,
1 over the redraws kept.

The claim is that the best of the small models matches, which holds if any one test passes, so
the ten tests share one Holm count (Rubin, 2021; Joseph Catanzarite, 17 November 2026). A model
matches when its adjusted p-value is under 0.025.

    python real_mix/score_equivalence.py
"""

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import score_real_mix as srm  # noqa: E402
import score_system_g as sg  # noqa: E402
from score_paired import listed  # noqa: E402

sc, st = srm.sc, srm.st
OUT_MD = srm.RESULTS / "equivalence_c_against_e.md"
LARGE = "anthropic/claude-opus-5.5"
LARGE_COND = "none"  # system E for the large models
SMALL_COND = "components"  # system C for the small models
MARGIN = 0.25  # points of win probability per play
HOLM_TESTS = 10  # H1's one count: each model in C against Claude Opus 5.5 in E


def models():
    """The ten models of systems B to D still in the study (the ones score_system_g uses)."""
    return sg.g_models()


def usual_values(rows, model, cond):
    """case_id -> the mean value of the model+system's valid replies in the usual order."""
    sums, counts = {}, {}
    for r in rows:
        if r["model_id"] == model and r["condition"] == cond and r["outcome"] == "ok":
            c = r["case_id"]
            sums[c] = sums.get(c, 0.0) + r["deficit_pp"]
            counts[c] = counts.get(c, 0) + 1
    return {c: sums[c] / counts[c] for c in sums}


def equivalence(a_values, b_values, info, counts, margin=MARGIN):
    """a minus b, play by play on the plays both have, re-averaged over the six groups.

    Returns the difference, its 95% range, the equivalence p-value (the larger share of redrawn
    figures at or beyond -margin and +margin) and the redraws dropped. Every number is NaN when
    a weighted group has no value.
    """
    import numpy as np

    n_actions, kinds, games = info
    both = sorted(set(a_values) & set(b_values))
    drawn = srm.weighted_redraws(
        [a_values[c] - b_values[c] for c in both],
        [srm.group_of(c, n_actions, kinds) for c in both],
        [games[c] for c in both],
        {g: counts[g] for g in srm.ALL_SIX},
    )
    if drawn is None:
        nan = float("nan")
        return nan, nan, nan, nan, 0
    point, figures, dropped = drawn
    lo, hi = np.percentile(figures, [2.5, 97.5])
    p_below = float((figures <= -margin).mean())
    p_above = float((figures >= margin).mean())
    return point, float(lo), float(hi), max(p_below, p_above), dropped


def tests(usual_rows, info, counts):
    """(model, equivalence tuple, plays compared) for each of the ten models, in table order."""
    large = usual_values(usual_rows, LARGE, LARGE_COND)
    if not large:
        raise ValueError(f"no valid replies from {sc.NAMES[LARGE]} in system E")
    out = []
    for model in models():
        small = usual_values(usual_rows, model, SMALL_COND)
        compared = len(set(small) & set(large))
        out.append((model, equivalence(small, large, info, counts), compared))
    return out


def equivalence_table(rows):
    """The table of the ten tests under one Holm count, and each row's verdict.

    As in Table 4, Holm runs over the p-values and over their upper bounds; the verdict uses
    the bound. Returns the table text and (model, equivalence tuple, matches before Holm,
    matches after Holm) for each row.
    """
    no_p = [sc.NAMES[m] for m, e, _ in rows if math.isnan(e[3])]
    if no_p:
        raise ValueError(f"tests with no p-value: {', '.join(no_p)}")
    if len(rows) != HOLM_TESTS:
        raise ValueError(f"expected {HOLM_TESTS} tests, found {len(rows)}")
    if [m for m, _, _ in rows] != models():
        raise ValueError(
            "each of the ten models needs exactly one test, in table order"
        )
    exact = st.holm([e[3] for _, e, _ in rows])
    bounds = st.holm([srm.p_upper(e) for _, e, _ in rows])
    lines = [
        "| Model | C minus Claude Opus 5.5 in E (95% range) | Plays compared "
        f"| Before Holm (p) | Matches after Holm over {HOLM_TESTS}, at worst (adjusted p) |",
        "|---|---|---|---|---|",
    ]
    verdicts = []
    for (model, e, compared), q, qb in zip(rows, exact, bounds):
        before = srm.p_upper(e) < sc.RELIABLE_ALPHA
        after = qb < sc.RELIABLE_ALPHA
        lines.append(
            f"| {sc.NAMES[model]} | {sg.signed(e)} | {compared} "
            f"| {'yes' if before else 'no'} ({sc.p_text(e[3])}) "
            f"| {'yes' if after else 'no'} ({srm.adjusted_text(q, qb)}) |"
        )
        verdicts.append((model, e, before, after))
    return "\n".join(lines), verdicts


def summary(verdicts):
    """Which models match after Holm, which only before it, and which do not match."""
    after = [sc.NAMES[m] for m, _, _, a in verdicts if a]
    before_only = [sc.NAMES[m] for m, _, b, a in verdicts if b and not a]
    neither = [sc.NAMES[m] for m, _, b, _ in verdicts if not b]
    return (
        f"Of the {len(verdicts)} models in system C, these match Claude Opus 5.5 in system E "
        f"after the Holm adjustment: {listed(after)}. These match before it only: "
        f"{listed(before_only)}. These do not match: {listed(neither)}."
    )


def report(results=srm.RESULTS):
    key, info = srm.load_info()
    counts = srm.real_counts()
    _, _, both_orders = srm.load_orders(key, results)
    table, verdicts = equivalence_table(tests(both_orders["usual"], info, counts))
    return f"""# H1's equivalence test: each small model in system C against Claude Opus 5.5 in system E

Written by `real_mix/score_equivalence.py`; the method is in its opening comment. Each cell is a difference in the win probability given up, in percentage points per play, re-averaged to the real mix of 2026 plays. A positive difference means the small model gives up more than Claude Opus 5.5.

Both sides use the usual order only, because the large models answered only that order, and each difference uses the plays where both have a valid reply (of 300). A model matches when its difference lies inside -{MARGIN} to +{MARGIN} points. The test is the pair of one-sided tests used for equivalence, each at level {sc.RELIABLE_ALPHA}, and its p-value is the larger of the two. The claim is that the best of the small models matches, so the {HOLM_TESTS} tests share one Holm count, and a model matches when its adjusted p-value is under {sc.RELIABLE_ALPHA}.

{summary(verdicts)}

{table}
"""


def main():
    OUT_MD.write_text(report(), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
