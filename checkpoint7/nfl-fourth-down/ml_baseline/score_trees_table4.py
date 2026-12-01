"""Score the gradient-boosted trees on Table 4's 300 plays, re-averaged as Table 4 is.

ml_baseline.py scores the trees on the 200 test plays of cases_200/ only, so the paper's Table 4
and Figures 4 and 5, which rest on 300 plays, leave them out. Table 4's 300 plays are those 200
and the 100 between plays of cases_between/ (study log entry 31). This script gives the trees a
figure on the same 300 plays and in the same way as Table 4 (real_mix/score_real_mix.py).

The trees are not retrained or retuned here. The script repeats ml_baseline.py's own steps:

    1. load the 3,355 training plays of 2025 (ml_baseline.load_train);
    2. choose each tree's settings by the same five-fold cross-validation on 2025 alone;
    3. fit the trees once with those settings and the same weights;
    4. let them choose on the 200 test plays and the 100 between plays.

Before it writes anything, it checks that the trees' 400 choices on the 200 test plays (200 for
system B's inputs, 200 for system C's) equal the choices committed in
results/ml_baseline_choices.csv, one by one. If one differs, it stops and names the plays,
because a figure for the between plays would then come from a different model. The between
plays are 2026 plays and no 2025 setting was chosen with them, so they are new test plays,
scored here for the first time.

Each tree's figure is re-averaged so each group of plays (close, between or clear, with two or
three actions offered) counts as often as in real 2026 games, with the real counts and the
redraws of whole games that Table 4 uses (score_real_mix.figures_for). System H's figure,
computed the same way, sits beside them for comparison.

The trees are a benchmark: they learn nfl4th's choices, and nfl4th's estimates score them. So
they join no Holm count, as System H no longer does (study log entry 64), and Table 4's count of
34 model+systems stays as it is. The table says whether
each 95% range lies wholly under the critical value of 1.0 point, and gives no p-value.

With --extra it writes only results/trees_extra_choices.csv: the same trees' choices on the 149
extra plays of cases_extra/ (study log entry 80), after they repeat all 600 choices of
results/trees_table4_choices.csv.

    export NFL_DATA=~/data/thea-nfl
    uvx --with scikit-learn==1.9.1 --with numpy==2.5.4 --with pandas==3.1.1 \\
        --with pyarrow==26.0.1 --with pyreadr==0.5.9 python -I ml_baseline/score_trees_table4.py

Run it from checkpoint7/nfl-fourth-down/. The scikit-learn, numpy and pandas versions are the
ones results/ml_baseline_scores.md records, and pyarrow and pyreadr, which read the training
data, are the ones of the committed run; another version may choose differently, and the
check above would then stop the run. It makes no call over the network. It writes:

    results/trees_table4.md             the figures
    results/tables/score_trees_table4_*.csv   each table of that page (table_csvs.py)
    results/trees_table4_choices.csv    each tree's choice on each of the 300 plays
"""

import argparse
import csv
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(STUDY / "real_mix"))

import ml_baseline as ml  # noqa: E402
import score_real_mix as rm  # noqa: E402
import table_csvs  # noqa: E402

sc, st = rm.sc, rm.st

KIND = "trees"
OUT_MD = STUDY / "results" / "trees_table4.md"
OUT_CSV = STUDY / "results" / "trees_table4_choices.csv"
# The 149 extra plays (study log entry 80): --extra writes the trees' choices on them.
KEY_EXTRA = STUDY / "cases_extra" / "key.json"
OUT_EXTRA = STUDY / "results" / "trees_extra_choices.csv"
TABLE4_CSV = (
    STUDY / "results" / "tables" / "score_real_mix_the_reliability_test_that_counts.csv"
)
CSV_HEAD = [
    "case_id",
    "game_id",
    "group",
    "system",
    "model",
    "chosen",
    "best",
    "deficit_pp",
    "match",
]


def load_plays():
    """The 300 plays: the 200 test plays, then the 100 between plays, each read by ml_baseline."""
    test = ml.load_test(ml.KEY_200)
    between = ml.load_test(rm.KEY_BETWEEN)
    ids = [p["id"] for p in test + between]
    if len(ids) != len(set(ids)):
        raise ValueError("a play ID appears in both sets")
    return test, between


def committed_choices(path=ml.OUT_CSV):
    """(system, case_id) -> the trees' choice on a test play, as ml_baseline.py committed it."""
    with open(path, encoding="utf-8") as fh:
        return {
            (r["system"], r["case_id"]): r["chosen"]
            for r in csv.DictReader(fh)
            if r["model"] == KIND
        }


def fit_and_choose(train, plays):
    """system -> (the settings chosen on 2025, the trees' choice on each play)."""
    out = {}
    for system, inputs in ml.SYSTEMS.items():
        _, params = ml.pick_setting(ml.cross_validate(KIND, train, inputs))
        X_tr, y_tr, w_tr = ml.matrices(train, inputs)
        model = ml.fit_model(KIND, params, X_tr, y_tr, w_tr)
        X, _, _ = ml.matrices(plays, inputs)
        out[system] = (params, ml.predict_choices(model, X, plays))
    return out


def reproduction_misses(chosen, plays, committed):
    """The (system, case_id) pairs whose choice differs from the committed one.

    Only plays in the committed file are compared, so the between plays are not checked here.
    A test play with no committed choice counts as a miss.
    """
    misses = []
    for system, (_, choices) in chosen.items():
        for c, p in zip(choices, plays):
            if p["id"].startswith("c") and committed.get((system, p["id"])) != c:
                misses.append((system, p["id"]))
    # A committed choice for a test play this run did not score is a miss too.
    ran = {(s, p["id"]) for s in chosen for p in plays if p["id"].startswith("c")}
    misses += sorted(k for k in committed if k not in ran)
    return misses


def values_by_case(choices, plays):
    """case_id -> the win probability the chosen action gives up, in percentage points."""
    return {p["id"]: p["deficit"][c] for c, p in zip(choices, plays)}


def figures(values, info, counts):
    """The Table 4 figures for one value per play: over close and clear, and over all six groups."""
    n_actions, kinds, games = info
    cases = sorted(values)
    return rm.figures_for(
        [values[c] for c in cases],
        [rm.group_of(c, n_actions, kinds) for c in cases],
        [games[c] for c in cases],
        counts,
    )


def row_name(model):
    """A Table 4 row's model as the table prints it."""
    return rm.SYSTEM_H if model == rm.SYSTEM_H else rm.sc.NAMES[model]


def same_p(a, b):
    """Equal p-values, with two missing values (NaN) counted as equal."""
    return (math.isnan(a) and math.isnan(b)) or a == b


def check_against_committed(t4_rows, path=TABLE4_CSV):
    """Stop unless the rebuilt rows are the committed Table 4: same rows, figures and verdicts."""
    with open(path, encoding="utf-8") as fh:
        committed = [
            (
                r["Model"],
                r["System"],
                r["Re-averaged with between plays (figure)"],
                r["Reliable after Holm (adjusted p)"].split()[0],
            )
            for r in csv.DictReader(fh)
        ]
    alpha = rm.sc.RELIABLE_ALPHA
    # System H, a benchmark with no test, has no verdict: "-" in the table, NaN in the rows.
    rebuilt = [
        (row_name(m), s, f"{fig[0]:.2f}", "-" if math.isnan(q) else "yes" if q < alpha else "no")
        for m, s, _, fig, q in t4_rows
    ]
    if rebuilt != committed:
        diff = [(a, b) for a, b in zip(rebuilt, committed) if a != b][:5]
        raise ValueError(
            f"the rebuilt Table 4 ({len(rebuilt)} rows) is not the committed one "
            f"({len(committed)} rows); first differences: {diff}"
        )


def holm_check(tree_figs, results=rm.RESULTS):
    """Table 4's Holm count, and the rows whose verdict would change if the trees joined it.

    Table 4's rows are rebuilt as score_real_mix.report builds them, with their unrounded
    p-values, and checked against the committed Table 4 (results/tables/), so a change to how
    report() builds the table stops this check instead of passing silently. Each verdict uses
    the upper bound of its adjusted p-value, as Table 4 does.
    """
    key, info = rm.load_info()
    counts = rm.real_counts()
    rows_200, between, both_orders = rm.load_orders(key, results)
    _, _, usual_six = rm.usual_table(rows_200, between["usual"], info, counts)
    _, _, balanced_six = rm.balanced_table(both_orders, info, counts)
    _, t4_rows = rm.reliability_table(
        balanced_six, usual_six, rm.system_h_figure(info, counts)
    )
    check_against_committed(t4_rows)
    t4_rows = rm.tested(t4_rows)  # the model+systems; System H is not tested
    base = [rm.p_upper(fig) for _, _, _, fig, _ in t4_rows]
    if not all(same_p(a, b) for a, b in zip(rm.st.holm(base), (r[4] for r in t4_rows))):
        raise ValueError("Table 4's adjusted p-values do not rebuild")
    joined = rm.st.holm(base + [rm.p_upper(f) for f in tree_figs])[: len(base)]
    alpha = rm.sc.RELIABLE_ALPHA
    changed = [
        (row_name(m), s)
        for (m, s, _, _, q), q2 in zip(t4_rows, joined)
        if (q < alpha) != (q2 < alpha)
    ]
    return len(t4_rows), changed


def plain_mean(values, prefix):
    got = [v for c, v in values.items() if c.startswith(prefix)]
    return sum(got) / len(got)


def best_share(choices, plays, prefix=""):
    pairs = [(c, p) for c, p in zip(choices, plays) if p["id"].startswith(prefix)]
    return sum(c == p["best"] for c, p in pairs) / len(pairs)


def under(fig):
    return "yes" if fig[2] < rm.st.CRITICAL_VALUE_PP else "no"


def report(chosen, plays, info, counts, system_h_values, versions, holm):
    """The results page. holm is holm_check's result: Table 4's rows and the changed verdicts."""
    n_test = sum(p["id"].startswith("c") for p in plays)
    n_between = len(plays) - n_test
    n_rows, changed = holm
    changed_text = (
        "none would change"
        if not changed
        else f"{len(changed)} would change: "
        + ", ".join(f"{m} in {s}" for m, s in changed)
    )
    rows = []
    for system, (params, choices) in chosen.items():
        vals = values_by_case(choices, plays)
        figs = figures(vals, info, counts)
        rows.append(
            (
                f"System {system} inputs",
                "Gradient-boosted trees",
                plain_mean(vals, "c"),
                plain_mean(vals, "b"),
                figs,
                f"{best_share(choices, plays, 'b'):.0%}",
                f"{best_share(choices, plays):.0%}",
            )
        )
    h_figs = figures(system_h_values, info, counts)
    rows.append(
        (
            "Game situation",
            "System H (the six heuristics)",
            plain_mean(system_h_values, "c"),
            plain_mean(system_h_values, "b"),
            h_figs,
            "-",
            "-",
        )
    )
    lines = [
        "| Inputs | Benchmark | Plain mean, 200 test plays | Plain mean, 100 between plays "
        "| Re-averaged, close and clear (95% range) | Re-averaged with between plays (95% range) "
        "| Whole range under 1.0 | Best action chosen, between plays | Best action chosen, 300 plays |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for inputs, name, m200, mb, figs, bb, b300 in rows:
        lines.append(
            f"| {inputs} | {name} | {m200:.2f} | {mb:.2f} | {rm.cell(figs['cc'], False)} "
            f"| {rm.cell(figs['six'], False)} | {under(figs['six'])} | {bb} | {b300} |"
        )
    settings = "\n".join(
        f"| System {s} inputs | "
        + ", ".join(f"{k} = {v}" for k, v in params.items())
        + " |"
        for s, (params, _) in chosen.items()
    )
    # Redraws that left a group empty, one entry per row.
    dropped = {
        f"{name} with {inputs.lower()}": figs["six"][4]
        for inputs, name, _, _, figs, _, _ in rows
    }
    dropped_text = (
        "no redraw left a group empty"
        if not any(dropped.values())
        else "redraws dropped because a group was left empty: "
        + ", ".join(f"{k} {v}" for k, v in dropped.items())
    )
    vtext = ", ".join(f"{k} {v}" for k, v in versions.items())
    return f"""# The trained trees on Table 4's 300 plays

Written by `ml_baseline/score_trees_table4.py`; the method is in that script's opening comment.
Win probability given up is in percentage points per play; 0 means nfl4th's best action.

## What was scored

The gradient-boosted trees of `ml_baseline/ml_baseline.py`, trained on the {ml.TRAIN_SEASON} fourth downs with the settings that script chooses, now also choose on the {n_between} between plays of `cases_between/`. Their {n_test * len(chosen)} choices on the {n_test} test plays ({n_test} for each set of inputs) were first checked against `results/ml_baseline_choices.csv` and match it one by one, so the figures below come from the same trees.

## Settings chosen on {ml.TRAIN_SEASON}

| Inputs | Settings |
|---|---|
{settings}

## The figures

{chr(10).join(lines)}

Each re-averaged figure counts each group of plays as often as in real 2026 games, from the builders' records, as Table 4 does. Each 95% range redraws whole games {ml.N_BOOT:,} times, with the seed of `ml_baseline/`, and {dropped_text}. The plain mean on the 200 test plays repeats `results/ml_baseline_scores.md`. System H's re-averaged figure with the between plays is its Table 4 figure.

The trees are a benchmark. They learn nfl4th's best actions and are scored against nfl4th's estimates, so their figure is partly circular. They join no Holm count: Table 4's count keeps its {n_rows} model+systems, and no verdict in it changes. "Whole range under 1.0" says only whether the 95% range lies under the critical value of 1.0 point; it is not a test.

System H, also a benchmark, is shown in Table 4 for reference, with no test, and stays out of its Holm count (Joseph Catanzarite, 22 November 2026; it counted from 16 to 22 November). If the trees' two rows joined the count, Holm would count {n_rows + len(chosen)} tests, and of Table 4's {n_rows} verdicts {changed_text}. The check rebuilds Table 4's rows with their unrounded p-values (`holm_check` in the script).

## Versions

{vtext}. Seed {ml.SEED}.
"""


def write_choices(chosen, plays, info, path=OUT_CSV):
    n_actions, kinds, _ = info
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(CSV_HEAD)
        for system, (_, choices) in chosen.items():
            for c, p in zip(choices, plays):
                w.writerow(
                    [
                        p["id"],
                        p["game_id"],
                        rm.group_of(p["id"], n_actions, kinds),
                        system,
                        KIND,
                        c,
                        p["best"],
                        p["deficit"][c],
                        c == p["best"],
                    ]
                )


def earlier_misses(chosen, plays, path=OUT_CSV):
    """The (system, case_id) pairs of the 300 earlier plays whose choice differs from the one in
    results/trees_table4_choices.csv, or has none there."""
    with open(path, encoding="utf-8") as fh:
        committed = {(r["system"], r["case_id"]): r["chosen"] for r in csv.DictReader(fh)}
    ran = {
        (system, p["id"]): c
        for system, (_, choices) in chosen.items()
        for c, p in zip(choices, plays)
    }
    return sorted(k for k in set(ran) | set(committed) if ran.get(k) != committed.get(k))


def extra_run(train, plays):
    """Let the same trees choose on the extra plays, after they repeat all 600 earlier choices."""
    extra = ml.load_test(KEY_EXTRA)
    chosen = fit_and_choose(train, plays + extra)
    split = len(plays)
    earlier = {s: (p, c[:split]) for s, (p, c) in chosen.items()}
    misses = earlier_misses(earlier, plays)
    if misses:
        sys.exit(
            f"The trees' choices differ from results/trees_table4_choices.csv on {len(misses)} "
            f"earlier plays, so nothing was written. First ten: {misses[:10]}"
        )
    key = st.load_key(KEY_EXTRA)
    info = (
        {c: len(k["deficit"]) for c, k in key.items()},
        {c: k["kind"] for c, k in key.items()},
        sc.games_of(KEY_EXTRA),
    )
    write_choices(
        {s: (p, c[split:]) for s, (p, c) in chosen.items()}, extra, info, OUT_EXTRA
    )
    print(f"wrote {OUT_EXTRA}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument(
        "--extra",
        action="store_true",
        help="only write the trees' choices on the 149 extra plays",
    )
    args = ap.parse_args(argv)
    if "NFL_DATA" not in os.environ:
        sys.exit(
            "Set NFL_DATA to the data folder first, for example: export NFL_DATA=~/data/thea-nfl"
        )
    train, _ = ml.load_train(os.environ["NFL_DATA"])
    test, between = load_plays()
    plays = test + between
    if args.extra:
        extra_run(train, plays)
        return
    chosen = fit_and_choose(train, plays)
    misses = reproduction_misses(chosen, plays, committed_choices())
    if misses:
        sys.exit(
            f"The trees' choices differ from results/ml_baseline_choices.csv on {len(misses)} "
            f"test plays, so nothing was written. First ten: {misses[:10]}"
        )
    _, info = rm.load_info()
    counts = rm.real_counts()
    tree_figs = [
        figures(values_by_case(choices, plays), info, counts)["six"]
        for _, choices in chosen.values()
    ]
    # The choices file first, so the page and its tables never describe an unwritten file.
    write_choices(chosen, plays, info)
    OUT_MD.write_text(
        report(
            chosen,
            plays,
            info,
            counts,
            rm.system_h_values(),
            ml.versions(),
            holm_check(tree_figs),
        ),
        encoding="utf-8",
    )
    table_csvs.write(OUT_MD, __file__)
    print(f"wrote {OUT_MD}, its tables in results/tables/ and {OUT_CSV}")


if __name__ == "__main__":
    main()
