"""Count each invalid reply as the worst action, rebuild Table 4, and report what changes.

Every figure of real_mix/score_real_mix.py averages valid replies only: an empty or malformed
reply is left out, not counted as the worst action. A reviewer may ask whether that choice
makes a model that often fails to answer look better than it is. This check answers the
question with Table 4's own code. It takes the same scored replies, gives each invalid one
the win probability that the play's worst offered action gives up (score_trial's
"worst_pp"), and rebuilds Table 4's 34 model+systems and their Holm adjustment unchanged in
every other way.

For example, a play offers a try for a first down (0 given up), a field goal (1.8) and a punt
(4.0). A valid reply that picks the field goal scores 1.8. An empty reply is left out of
Table 4; here it scores 4.0, the punt's figure, the most that play can cost.

The page gives each row of Table 4 twice, as it stands and with invalid replies counted as the
worst action, with the share of valid replies behind it and whether its verdict changes.
System H has one value per play and no reply, so its row cannot change. It is a benchmark, so,
as in Table 4, it has no verdict and no place in the Holm count (study log entry 64).

    python real_mix/invalid_as_worst.py

It writes results/invalid_as_worst.md and its table as a CSV file (table_csvs.py).
"""

import math
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(HERE))

import score_real_mix as rm  # noqa: E402
import table_csvs  # noqa: E402

OUT_MD = rm.RESULTS / "invalid_as_worst.md"


def as_worst(rows):
    """The same scored rows, with each invalid reply scored as the play's worst action.

    A call error is a failed request, not a reply, so it stops the check rather than count
    against the model."""
    errors = sum(1 for r in rows if r["outcome"] == "call_error")
    if errors:
        raise ValueError(f"{errors} call errors: resend them before this check")
    return [
        r
        if r["outcome"] == "ok"
        else {
            **r,
            "outcome": "ok",
            "chosen": None,
            "deficit_pp": r["worst_pp"],
            "match": False,
        }
        for r in rows
    ]


def table4_rows(rows_200, between, both_orders, info, counts):
    """Table 4's rows, built as score_real_mix.report builds them."""
    _, _, usual_six = rm.usual_table(rows_200, between["usual"], info, counts)
    _, _, balanced_six = rm.balanced_table(both_orders, info, counts)
    _, rows = rm.reliability_table(
        balanced_six, usual_six, rm.system_h_figure(info, counts)
    )
    return rows


def replies_behind(model, cond, orders, rows_200, between, both_orders):
    """The outcomes of the replies a Table 4 row rests on: every order, or the usual order."""
    if orders == "every order":
        pool = [r for rows in both_orders.values() for r in rows]
    else:
        pool = rows_200 + between["usual"]
    return Counter(
        r["outcome"] for r in pool if r["model_id"] == model and r["condition"] == cond
    )


def name_of(model):
    """A Table 4 row's model as the table prints it."""
    return rm.SYSTEM_H if model == rm.SYSTEM_H else rm.sc.NAMES[model]


def verdict(q):
    """A row's verdict after Holm; System H, a benchmark with no test, has none."""
    if math.isnan(q):
        return "-"
    return "yes" if q < rm.sc.RELIABLE_ALPHA else "no"


def compare(before, after):
    """Pair Table 4's rows as they stand with the rows rebuilt; they must name the same rows."""
    if [r[:3] for r in before] != [r[:3] for r in after]:
        raise ValueError("the rebuilt Table 4 does not hold the same rows")
    return list(zip(before, after))


def report(pairs, outcomes):
    n_rows = sum(1 for b, _ in pairs if b[0] != rm.SYSTEM_H)
    changed = [b for b, a in pairs if verdict(b[4]) != verdict(a[4])]
    lines = [
        "| Model | System | Orders asked | Valid replies | Table 4 as it stands (95% range) "
        "| Invalid replies as the worst action (95% range) | Reliable after Holm, as it stands "
        "| Reliable after Holm, invalid as worst |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for (m, s, o, fb, qb), (_, _, _, fa, qa) in pairs:
        name = name_of(m)
        c = outcomes.get((m, s))
        share = (
            "-"
            if c is None
            else f"{c['ok']:,} of {sum(c.values()):,} ({c['ok'] / sum(c.values()):.1%})"
        )
        # A benchmark's figures are in italics, as in Table 4: for reference, with no test.
        show = rm.reference_cell if m == rm.SYSTEM_H else (lambda f: rm.cell(f, False))
        lines.append(
            f"| {name} | {s} | {o} | {share} | {show(fb)} | {show(fa)} "
            f"| {verdict(qb)} | {verdict(qa)} |"
        )
    kinds = Counter()
    for c in outcomes.values():
        kinds.update({k: v for k, v in c.items() if k != "ok"})
    kinds_text = ", ".join(f"{k} {v:,}" for k, v in sorted(kinds.items())) or "none"
    names = ", ".join(f"{name_of(m)} (system {s})" for m, s, *_ in changed)
    changed_text = (
        "No verdict changes."
        if not changed
        else f"One verdict changes: {names}."
        if len(changed) == 1
        else f"{len(changed)} verdicts change: {names}."
    )
    return f"""# Invalid replies counted as the worst action: Table 4 rebuilt

Written by `real_mix/invalid_as_worst.py`; the method is in that script's opening comment.
Win probability given up is in percentage points per play; 0 means nfl4th's best action.

## The result

Table 4 averages valid replies only. Here each invalid reply instead scores the win probability that its play's worst offered action gives up, and Table 4's {n_rows} model+systems and their Holm adjustment are rebuilt in the same way. {changed_text}

Invalid replies behind Table 4's rows, by kind: {kinds_text}.

## The rows

{chr(10).join(lines)}

"Valid replies" counts the replies each row rests on: every order on both sets of plays, or the usual order only, as Table 4 says. System H has one value per play and no reply, so its row cannot change. It is a benchmark, so, as in Table 4, it has no verdict and stays out of the Holm count of {n_rows}. Ranges and Holm are as in Table 4: each 95% range redraws whole games 10,000 times, and a row is reliable if, and only if, its adjusted p-value, or that value's upper bound, is under {rm.sc.RELIABLE_ALPHA}.
"""


def main():
    key, info = rm.load_info()
    counts = rm.real_counts()
    rows_200, between, both_orders = rm.load_orders(key)
    before = table4_rows(rows_200, between, both_orders, info, counts)
    w200 = as_worst(rows_200)
    wbetween = {o: as_worst(rows) for o, rows in between.items()}
    wboth = {o: as_worst(rows) for o, rows in both_orders.items()}
    after = table4_rows(w200, wbetween, wboth, info, counts)
    cond_of = {(m, s): c for _, m, c, s in rm.model_systems()}
    outcomes = {
        (m, s): replies_behind(m, cond_of[(m, s)], o, rows_200, between, both_orders)
        for m, s, o, _, _ in before
        if m != rm.SYSTEM_H
    }
    OUT_MD.write_text(report(compare(before, after), outcomes), encoding="utf-8")
    table_csvs.write(OUT_MD, __file__)
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
