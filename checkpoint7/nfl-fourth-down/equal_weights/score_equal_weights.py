"""The paper's own figures under the design decisions of 25 and 27 November and 2 December 2026.

Joseph Catanzarite and Lu Zhu agreed on 25 November 2026, Joseph decided on 27 November (study
log entry 73), and both agreed on 2 December to count every play the same (entry 81):

    equal weights      every play counts the same, in place of the real 2026 mix of real_mix/.
                       Until 5 December 2026 close, between and clear plays counted one third
                       each. The 300 earlier plays hold 100 of each kind, so their figures are
                       the same either way; on all 449 (150, 150 and 149) a figure moves by at
                       most 0.006 points.
    sampling           each 95% range and p-value comes from redrawing plays one at a time,
                       within each kind, in place of redrawing whole games
    redraws            100,000 for every figure, as in Lu's analysis (10,000 before)
    orders             a small model's value on a play is the mean of its per-order means over
                       every order the design asks for (usual and reversed for two-action plays;
                       usual and both rotations for three-action plays). The large models
                       answered the usual order only; the order test of 27 November
                       (score_order_test.py) found that order does not matter for them.
    conditions         Condition A to E for the ten small models; Test F (repo system D, which
                       gave each action's win probability) is removed; Condition C is Condition B
                       plus each action's expected points, with no risk labels
    bars               every Holm family passes a test when its adjusted p-value is under 0.05

The repo keeps its old letters and condition names; this page uses the paper's labels:

    Condition A    repo system B           condition "none"
    Condition B    repo system C           condition "components"
    Condition C    repo "G without labels" condition "risk_no_labels"
    Condition D    repo "B+H"              condition "heuristics_b"
    Condition E    repo "C+H"              condition "heuristics_c"
    Large Models Baseline 1   repo system E, the large models in condition "none"
    Large Models Baseline 2   repo system F, the large models in condition "components"

What the page computes:

    1. The reliability test: does a model+condition give up less than 1.0 point of win
       probability per play? One-sided; the p-value is the share of redraws at or above 1.0,
       with the plus-one correction. One Holm family over all 54 model+conditions: ten small
       models in Conditions A to E and two large models in both baselines.
    2. H1, the non-inferiority test: is a small model in Condition B worse than a large model in
       Large Models Baseline 2 by less than 0.25 points per play? Each small model against each
       large model, play by play on the plays both have. One-sided: the test's p-value is the
       share of redraws at or above +0.25, with the plus-one correction. One Holm family of 20.
       A small model matches the large models only when it passes against both. (Joseph
       Catanzarite, 28 November 2026, study log entry 74: H1 asks whether a small model is good
       enough, so a small model better than a large one counts for H1. Until then the test was
       two one-sided tests, also asking "better by less than 0.25?"; no redraw of the 20
       differences reached -0.25, so every p-value is unchanged.)
       A check repeats the 20 tests with the large models in Large Models Baseline 1, the game
       situation only; it is not a family of the paper, so the page prints it apart.
    3. The benchmark rows: programs that choose with no language model (nfl4th's best action,
       the heuristic-rules program, expected points alone, and the gradient-boosted trees with
       Condition A's and Condition B's inputs). Each has a figure and a 95% range and no
       statistical test, so no Holm family.

A figure is the mean over its plays, every play counting the same. Each redraw draws each kind's
plays with replacement, as many as the kind holds, and recomputes the figure, so each kind keeps
its share of the plays. H2's 40 comparisons are Lu's (checkpoint8/test-results-and-graphs/);
her files count each kind one third, and game_sampling_check.py repeats them that way, with
kind_thirds_figure, only to compare the two kinds of sampling.

    python equal_weights/score_equal_weights.py                # the 300 earlier plays
    python equal_weights/score_equal_weights.py --plays 449    # all 449 (study log entry 80)
"""

import argparse
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY / "real_mix"))

import score_g_no_labels as gnl  # noqa: E402
import score_heuristics as heur  # noqa: E402
import score_real_mix as srm  # noqa: E402
import score_system_g as sg  # noqa: E402

sc, st = srm.sc, srm.st

N_REDRAWS = 100_000
SEED = srm.SEED
KINDS = ("close", "between", "clear")
ALPHA = 0.05  # every Holm family's bar (Joseph Catanzarite, 27 November 2026)
CRITICAL = 1.0  # the reliability test's line, in points of win probability per play
MARGIN = 0.25  # H1's non-inferiority margin and the order test's equivalence margin, in points

SMALL_CONDITIONS = (
    ("none", "Condition A"),
    ("components", "Condition B"),
    ("risk_no_labels", "Condition C"),
    ("heuristics_b", "Condition D"),
    ("heuristics_c", "Condition E"),
)
LARGE_MODELS = ("anthropic/claude-opus-5.5", "openai/gpt-5.6-sol")
LARGE_BASELINES = (
    ("none", "Large Models Baseline 1"),
    ("components", "Large Models Baseline 2"),
)
H1_SMALL_COND = "components"  # Condition B
H1_LARGE_COND = "components"  # Large Models Baseline 2
TREES_CSV = srm.RESULTS / "trees_table4_choices.csv"
# The trees' choices on the 149 extra plays, for the run on all 449 (--plays 449).
TREES_EXTRA_CSV = srm.RESULTS / "trees_extra_choices.csv"
TREES_INPUTS = {"B": "Condition A's inputs", "C": "Condition B's inputs"}
OUT_MD = srm.RESULTS / "equal_weights_scores.md"
OUT_CSV = srm.RESULTS / "equal_weights_scores.csv"
CSV_HEAD = [
    "section",
    "model",
    "condition",
    "plays",
    "figure_pp",
    "ci95_low_pp",
    "ci95_high_pp",
    "p_value",
    "p_holm",
    "holm_family_size",
    "passes",
]


# ---------------------------------------------------------------- statistics


def equal_weight_figure(values):
    """The mean of a {case_id: value} map: every play counts the same, whatever its kind."""
    return float(np.mean(list(values.values())))


def kind_thirds_figure(values, kinds_of):
    """The mean of the three kinds' means of a {case_id: value} map, each kind one third.

    Lu Zhu's committed H2 files count the plays this way. The paper no longer does (study log
    entry 81); game_sampling_check.py and invalid_as_worst_check.py use it only to rebuild her
    comparisons with Condition A.
    """
    by_kind = [[v for c, v in values.items() if kinds_of[c] == k] for k in KINDS]
    for k, kind_values in zip(KINDS, by_kind):
        if not kind_values:
            raise ValueError(f"no {k} play: each kind needs one for its third")
    return float(np.mean([np.mean(kind_values) for kind_values in by_kind]))


def play_redraws(values, kinds_of, n=N_REDRAWS, seed=SEED):
    """The figure and n redrawn figures, redrawing plays one at a time within each kind.

    Each redraw draws each kind's plays with replacement, as many as the kind holds, and every
    play counts the same, so each kind keeps its share of the plays. A kind with no play adds
    nothing. Cases are taken in sorted order and kinds in KINDS order, so a given seed always
    gives the same redraws for the same values.
    """
    cases = sorted(values)
    if not cases:
        raise ValueError("no play to redraw")
    unknown = {kinds_of[c] for c in cases} - set(KINDS)
    if unknown:
        raise ValueError(f"plays of no known kind: {sorted(unknown)}")
    total = len(cases)
    rng = np.random.default_rng(seed)
    point, figs = 0.0, np.zeros(n)
    for k in KINDS:
        v = np.array([values[c] for c in cases if kinds_of[c] == k])
        if len(v) == 0:
            continue
        point += v.sum() / total
        figs += (
            v[rng.integers(0, len(v), size=(n, len(v)), dtype=np.int32)].mean(axis=1)
            * len(v)
            / total
        )
    return point, figs


def game_redraws(
    values, kinds_of, games_of, n=N_REDRAWS, seed=SEED, batch=10_000, thirds=False
):
    """The figure and n redrawn figures, redrawing whole games with replacement.

    Each redraw draws as many games as the values cover and recomputes each kind's mean over the
    drawn games' plays. Each kind's mean then counts by the kind's share of the plays, as in
    play_redraws, so the figure counts every play the same and the mix of kinds stays fixed.
    With thirds=True each kind counts one third, as in Lu Zhu's committed H2 files
    (kind_thirds_figure). A redraw that leaves a kind with no play is NaN (dropped).
    """
    cases = sorted(values)
    if not cases:
        raise ValueError("no play to redraw")
    game_ids = sorted({games_of[c] for c in cases})
    index = {g: i for i, g in enumerate(game_ids)}
    n_games = len(game_ids)
    sums = np.zeros((len(KINDS), n_games))
    counts = np.zeros((len(KINDS), n_games))
    for c in cases:
        k = KINDS.index(kinds_of[c])
        sums[k, index[games_of[c]]] += values[c]
        counts[k, index[games_of[c]]] += 1
    present = counts.sum(axis=1) > 0  # a kind with no play at all is left out
    shares = counts.sum(axis=1) / counts.sum()  # each kind's share of the plays
    rng = np.random.default_rng(seed)
    figs = np.empty(n)
    for start in range(0, n, batch):
        m = min(batch, n - start)
        draws = rng.integers(0, n_games, size=(m, n_games))
        offsets = draws + (np.arange(m) * n_games)[:, None]
        weights = np.bincount(offsets.ravel(), minlength=m * n_games).reshape(m, n_games)
        s, c = weights @ sums.T, weights @ counts.T
        means = s / np.where(c > 0, c, 1)
        if thirds:
            ok = (c > 0).all(axis=1)
            figs[start : start + m] = np.where(ok, means.mean(axis=1), np.nan)
        else:
            ok = (c[:, present] > 0).all(axis=1)
            figs[start : start + m] = np.where(ok, means @ shares, np.nan)
    point = kind_thirds_figure(values, kinds_of) if thirds else equal_weight_figure(values)
    return point, figs


def share(count, kept):
    """A share of redraws with the plus-one correction, so it is never 0."""
    return (count + 1) / (kept + 1)


def upper_p(figs, line=CRITICAL):
    """One-sided p-value for "the figure is under the line": redraws at or above it."""
    kept = figs[~np.isnan(figs)]
    return share(int((kept >= line).sum()), len(kept))


def noninferiority_p(figs, margin=MARGIN):
    """One-sided p-value for "the difference is under +margin": redraws at or above it."""
    return upper_p(figs, margin)


def equivalence_p(figs, margin=MARGIN):
    """The two one-sided tests' p-value: the larger share at or beyond -margin and +margin."""
    kept = figs[~np.isnan(figs)]
    below = share(int((kept <= -margin).sum()), len(kept))
    above = share(int((kept >= margin).sum()), len(kept))
    return max(below, above)


def percentile_range(figs):
    kept = figs[~np.isnan(figs)]
    lo, hi = np.percentile(kept, [2.5, 97.5])
    return float(lo), float(hi)


def holm(p_values):
    return st.holm(list(p_values))


# ---------------------------------------------------------------- data


def load_sources():
    """The key, the play information and each condition's scored replies by order."""
    key, info = srm.load_info()
    _, _, both_orders = srm.load_orders(key)
    nl_orders = {o: srm.load_files(names, key) for o, names in gnl.FILES.items()}
    h_orders = {o: srm.load_files(names, key) for o, names in heur.FILES.items()}
    sources = {
        "none": both_orders,
        "components": both_orders,
        "risk_no_labels": nl_orders,
        "heuristics_b": h_orders,
        "heuristics_c": h_orders,
    }
    return key, info, sources


def small_models():
    """The ten small models of Conditions A to E, in the study's order."""
    return list(sg.g_models())


def small_values(sources, model, cond, n_actions):
    """case_id -> the mean of the play's per-order means over every order the design asks for.

    A play with no valid reply in one of its orders is left out, and returned as missing.
    """
    return srm.balanced_values(sources[cond], model, cond, n_actions, sorted(n_actions))


def large_values(sources, model, cond):
    """case_id -> the mean of the large model's valid usual-order replies on the play."""
    rows = [
        r
        for r in sources[cond]["usual"]
        if r["model_id"] == model and r["condition"] == cond
    ]
    return sc.per_play_means(rows)


def all_values(sources, info):
    """{(model, cond): (values, missing plays)} for the 54 model+conditions."""
    n_actions = info[0]
    out = {}
    for model in small_models():
        for cond, _ in SMALL_CONDITIONS:
            out[(model, cond)] = small_values(sources, model, cond, n_actions)
    for model in LARGE_MODELS:
        for cond, _ in LARGE_BASELINES:
            values = large_values(sources, model, cond)
            out[(model, cond)] = (values, sorted(set(n_actions) - set(values)))
    return out


def benchmark_values(key, key_paths=None, trees_csvs=(TREES_CSV,)):
    """{name: case_id -> value} for the programs that choose with no language model.

    key_paths are the answer-key files the heuristic-rules program reads; None means the two of
    the 300 earlier plays. trees_csvs hold the trees' choices.
    """
    top = sg.top_expected_points()
    rules = srm.system_h_values(key_paths) if key_paths else srm.system_h_values()
    out = {
        "nfl4th's best action": {c: 0.0 for c in key},
        "Heuristic-rules program": rules,
        "Expected points alone": {c: key[c]["deficit"][top[c]] for c in key},
    }
    for path in trees_csvs:
        with path.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                name = f"Gradient-boosted trees, {TREES_INPUTS[row['system']]}"
                out.setdefault(name, {})[row["case_id"]] = float(row["deficit_pp"])
    for name, values in out.items():
        if set(values) != set(key):
            raise ValueError(f"{name} covers {len(values)} of the {len(key)} plays")
    return out


# ---------------------------------------------------------------- the three parts


def label_of(model, cond):
    labels = dict(SMALL_CONDITIONS) if model not in LARGE_MODELS else dict(LARGE_BASELINES)
    return labels[cond]


def reliability_rows(values, info, n=N_REDRAWS):
    kinds_of = info[1]
    rows = []
    for (model, cond), (vals, missing) in values.items():
        point, figs = play_redraws(vals, kinds_of, n)
        lo, hi = percentile_range(figs)
        rows.append(
            dict(
                model=model,
                cond=cond,
                plays=len(vals),
                missing=len(missing),
                point=point,
                lo=lo,
                hi=hi,
                p=upper_p(figs),
            )
        )
    for r, q in zip(rows, holm(r["p"] for r in rows)):
        r["q"] = q
        r["passes"] = q < ALPHA
    return rows


def h1_rows(values, info, n=N_REDRAWS, large_cond=H1_LARGE_COND):
    kinds_of = info[1]
    rows = []
    for model in small_models():
        small = values[(model, H1_SMALL_COND)][0]
        for large_model in LARGE_MODELS:
            large = values[(large_model, large_cond)][0]
            both = sorted(set(small) & set(large))
            diffs = {c: small[c] - large[c] for c in both}
            point, figs = play_redraws(diffs, kinds_of, n)
            lo, hi = percentile_range(figs)
            rows.append(
                dict(
                    model=model,
                    large=large_model,
                    plays=len(both),
                    point=point,
                    lo=lo,
                    hi=hi,
                    p=noninferiority_p(figs),
                )
            )
    for r, q in zip(rows, holm(r["p"] for r in rows)):
        r["q"] = q
        r["passes"] = q < ALPHA
    return rows


def h1_matches(rows):
    """model -> True when it passes against every large model."""
    out = {}
    for r in rows:
        out[r["model"]] = out.get(r["model"], True) and r["passes"]
    return out


def benchmark_rows(bench, info, n=N_REDRAWS):
    kinds_of = info[1]
    rows = []
    for name, vals in bench.items():
        if all(v == 0 for v in vals.values()):
            rows.append(dict(name=name, plays=len(vals), point=0.0, lo=0.0, hi=0.0))
            continue
        point, figs = play_redraws(vals, kinds_of, n)
        lo, hi = percentile_range(figs)
        rows.append(dict(name=name, plays=len(vals), point=point, lo=lo, hi=hi))
    return rows


def scores(n=N_REDRAWS, plays=300, extra=None):
    """Every figure of the page, for the 300 earlier plays or for all 449 (see load)."""
    key, info, sources = load(plays, extra)
    if plays == 449:
        import plays449

        bench = benchmark_values(key, plays449.KEY_PATHS, (TREES_CSV, TREES_EXTRA_CSV))
    else:
        bench = benchmark_values(key)
    values = all_values(sources, info)
    return dict(
        reliability=reliability_rows(values, info, n),
        h1=h1_rows(values, info, n),
        h1_baseline1=h1_rows(values, info, n, large_cond="none"),
        benchmarks=benchmark_rows(bench, info, n),
        n=n,
        kind_counts={k: sum(v == k for v in info[1].values()) for k in KINDS},
    )


def load(plays=300, extra=None):
    """The key, the play information and the sources: of the 300 earlier plays or of all 449.

    extra is the folder of the new replies; None means results/extra/.
    """
    if plays == 300:
        return load_sources()
    if plays == 449:
        import plays449  # it imports this module, so it is imported here

        return plays449.load_sources(extra or plays449.EXTRA)
    raise ValueError(f"plays is 300 or 449, not {plays}")


def results_path(path, plays):
    """The results page for the plays: the _449 file beside the 300-play one."""
    return path if plays == 300 else path.with_name(f"{path.stem}_{plays}{path.suffix}")


def plays_option(description, argv=None):
    """The --plays option the equal-weight scorers share."""
    ap = argparse.ArgumentParser(description=description)
    ap.add_argument(
        "--plays",
        type=int,
        choices=(300, 449),
        default=300,
        help="the 300 earlier plays, or all 449 (writes the _449 files)",
    )
    return ap.parse_args(argv).plays


def plays_text(counts):
    """"100 close, 100 between and 100 clear plays", from {kind: how many}."""
    return (
        f"{counts['close']} close, {counts['between']} between and {counts['clear']} "
        "clear plays"
    )


# ---------------------------------------------------------------- the page


def p_text(p):
    if p < 0.0001:
        return f"{p:.6f}"
    return f"{p:.4f}"


def fig_text(point, lo, hi, signed=False):
    f = "+.2f" if signed else ".2f"
    return f"{point:{f}} ({lo:{f}} to {hi:{f}})"


def h1_lines(rows):
    return [
        f"| {sc.NAMES[r['model']]} | {sc.NAMES[r['large']]} | {r['plays']} "
        f"| {fig_text(r['point'], r['lo'], r['hi'], signed=True)} | {p_text(r['p'])} "
        f"| {p_text(r['q'])} | {'yes' if r['passes'] else 'no'} |"
        for r in rows
    ]


def page(result):
    rel, h1, bench, n = result["reliability"], result["h1"], result["benchmarks"], result["n"]
    passed = sum(r["passes"] for r in rel)
    matches = h1_matches(h1)
    matched = [sc.NAMES[m] for m, ok in matches.items() if ok]
    h1_b1 = result["h1_baseline1"]
    counts = result["kind_counts"]
    total = sum(counts.values())
    matched_b1 = [sc.NAMES[m] for m, ok in h1_matches(h1_b1).items() if ok]
    out = [
        "# The paper's own figures: every play the same, every order, bars of 0.05",
        "",
        "Written by `equal_weights/score_equal_weights.py` (study log entries "
        f"{'73' if total == 300 else '80'} and 81). The method and "
        "the decisions behind it are in the script's docstring. Every figure is the win "
        "probability given up per play, in percentage points, against nfl4th's best action: "
        f"the mean over the {plays_text(counts)}, every play counting the same. Each 95% range "
        f"and p-value comes from {n:,} redraws of the plays, one at a time within each kind, so "
        "each kind keeps its share of the plays. A small model's value on "
        "a play is the mean over every order the design asks for; a large model's is its "
        "usual-order value.",
        "",
        "| This page | Repo letter | Condition name in the replies |",
        "|---|---|---|",
        "| Condition A | B | none |",
        "| Condition B | C | components |",
        "| Condition C | G without labels | risk_no_labels |",
        "| Condition D | B+H | heuristics_b |",
        "| Condition E | C+H | heuristics_c |",
        "| Large Models Baseline 1 | E | none (large models) |",
        "| Large Models Baseline 2 | F | components (large models) |",
        "",
        "## The reliability test",
        "",
        "Does the model+condition give up less than 1.0 point per play? The p-value is the "
        "share of redraws at or above 1.0, with the plus-one correction. One Holm family over "
        f"the {len(rel)} model+conditions; a row passes when its adjusted p-value is under "
        f"0.05. {passed} of {len(rel)} pass. \"Plays\" counts the plays with a valid reply in "
        f"every order the row needs ({total} at most); for the large models, the usual order.",
        "",
        "| Model | Condition | Plays | Figure (95% range) | p before Holm "
        f"| Adjusted p (Holm over {len(rel)}) | Under 1.0? |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rel:
        out.append(
            f"| {sc.NAMES[r['model']]} | {label_of(r['model'], r['cond'])} | {r['plays']} "
            f"| {fig_text(r['point'], r['lo'], r['hi'])} | {p_text(r['p'])} | {p_text(r['q'])} "
            f"| {'yes' if r['passes'] else 'no'} |"
        )
    out += [
        "",
        "## H1: small models in Condition B against the large models in Large Models Baseline 2",
        "",
        "Each row is the small model's figure minus the large model's, play by play on the plays "
        "both have. The non-inferiority test asks whether the small model is worse than the large "
        "model by less than 0.25 points per play. It is one-sided: its p-value is the share of "
        "redraws at or above +0.25, with the plus-one correction. One Holm family of "
        f"{len(h1)}; a row passes when its adjusted p-value is under 0.05. A small model matches "
        "the large models only when it passes against both. "
        + (
            f"Matches both: {', '.join(matched)}."
            if matched
            else "No small model matches both."
        ),
        "",
        "| Small model, Condition B | Large model, Baseline 2 | Plays | Difference (95% range) "
        f"| p before Holm | Adjusted p (Holm over {len(h1)}) | Worse by less than 0.25? |",
        "|---|---|---|---|---|---|---|",
        *h1_lines(h1),
        "",
        "### A check: the large models in Large Models Baseline 1",
        "",
        "The same 20 tests, with the small models still in Condition B and the large models in "
        "Large Models Baseline 1, the game situation only. The check is not a family of the "
        "paper; it asks whether H1's verdicts depend on which baseline the large models answer "
        "in. "
        + (
            f"Matches both: {', '.join(matched_b1)}."
            if matched_b1
            else "No small model matches both."
        ),
        "",
        "| Small model, Condition B | Large model, Baseline 1 | Plays | Difference (95% range) "
        f"| p before Holm | Adjusted p (Holm over {len(h1_b1)}) | Worse by less than 0.25? |",
        "|---|---|---|---|---|---|---|",
        *h1_lines(h1_b1),
    ]
    out += [
        "",
        "## Benchmark rows",
        "",
        "Programs that choose an action with no language model. Each has a figure and a 95% "
        "range for reference and no statistical test, so no Holm family. nfl4th's best action "
        "gives up 0 on every play by definition. The heuristic-rules program follows the six "
        "heuristic rules (rules_page/). Expected points alone takes the action with the highest "
        "expected points in Condition C's prompt. The gradient-boosted trees were trained on the "
        "2025 season's fourth downs (ml_baseline/); their choices are those of "
        "results/trees_table4_choices.csv.",
        "",
        "| Program | Plays | Figure (95% range) |",
        "|---|---|---|",
    ]
    for r in bench:
        out.append(f"| {r['name']} | {r['plays']} | {fig_text(r['point'], r['lo'], r['hi'])} |")
    return "\n".join(out) + "\n"


def csv_rows(result):
    rel, h1, bench = result["reliability"], result["h1"], result["benchmarks"]
    out = []
    for r in rel:
        out.append(
            ["reliability", sc.NAMES[r["model"]], label_of(r["model"], r["cond"]), r["plays"],
             r["point"], r["lo"], r["hi"], r["p"], r["q"], len(rel), r["passes"]]
        )
    for r in h1:
        out.append(
            ["h1", sc.NAMES[r["model"]], f"Condition B minus {sc.NAMES[r['large']]} in Large "
             "Models Baseline 2", r["plays"], r["point"], r["lo"], r["hi"], r["p"], r["q"],
             len(h1), r["passes"]]
        )
    for r in bench:
        out.append(
            ["benchmark", r["name"], "", r["plays"], r["point"], r["lo"], r["hi"], "", "", "", ""]
        )
    return out


def write(result, md=OUT_MD, csv_path=OUT_CSV):
    md.write_text(page(result), encoding="utf-8")
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(CSV_HEAD)
        for row in csv_rows(result):
            w.writerow(
                [f"{v:.6f}" if isinstance(v, float) and not math.isnan(v) else v for v in row]
            )


def main(argv=None):
    plays = plays_option(__doc__.split("\n")[0], argv)
    result = scores(plays=plays)
    md, csv_path = results_path(OUT_MD, plays), results_path(OUT_CSV, plays)
    write(result, md, csv_path)
    print(f"wrote {md.relative_to(STUDY)} and {csv_path.relative_to(STUDY)}")
    print(json.dumps({"reliable": sum(r["passes"] for r in result["reliability"]),
                      "h1_matches": [sc.NAMES[m] for m, ok in h1_matches(result["h1"]).items()
                                     if ok]}))


if __name__ == "__main__":
    main()
