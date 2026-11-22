"""Re-average each model's score so each group of plays counts as often as in real 2026 games.

The 200 test plays hold 100 close and 100 clear plays, an equal split chosen to measure both kinds.
Real 2026 games that are not nearly decided hold 1,542 fourth downs: 851 close, 538 between and
153 clear. So a plain average over the 200 gives clear plays, where a wrong choice costs the most,
far more than their real share, and it leaves the between plays out. The between set
(cases_between/, study log entry 31) adds 100 between plays. Every model still in the study has
answered them in the usual order (BETWEEN_MODELS): four on 13 November 2026, and on 15 November
the two large models, the five other reasoning models and the control on OpenRouter, and
Qwen 2.5 7B on Colab.

A group is one kind of play (close, between or clear) with two or three actions offered. Each
group's real count comes from the builders' records (the "groups" in the provenance of
cases_200/key.json and cases_between/key.json); none is typed in here. A re-averaged figure is

    sum over groups of (real count x the model's mean win probability given up in the group)
    ---------------------------------------------------------------------------------------
                      sum of the real counts of the groups it covers

For example, a model that gives up 0.42 points on close plays and 4.66 on clear plays has a plain
average of 2.54 over the 100 + 100 plays, but (851 x 0.42 + 153 x 4.66) / 1,004 = 1.07 by kind.

Each table gives, for every model and system:
    plain                     the mean over valid replies on the 200 plays, as in scores_200.md
    close and clear           re-averaged over the four groups of the 200 (the figure every model
                              has, so the one to compare models by); beside it, by kind alone
    with between plays        re-averaged over all six groups; beside it, by kind alone

Each 95% range redraws whole games 10,000 times, with the seed of ml_baseline/. The games of both
sets are redrawn together, because 55 games give plays to both. Each redraw recomputes every
group's mean from the drawn games' plays and re-averages them; a redraw that leaves a group with
no play is dropped and counted. A bold cell passes the reliability test before the Holm
adjustment: its whole range lies under 1.0 point.

The first table uses the usual order of the actions, which every model answered. The second
balances for order, as in entry 23: each play's value is the mean of its per-order means, so
group means are over plays. It covers every model+system that answered every order on both
sets. The third gives the between plays alone.

The fourth is the reliability test that counts (Joseph Catanzarite, 15 November 2026): for each
model+system still in the study, the figure balanced for order and re-averaged with the between
plays, or, where a model did not answer every order, the usual-order figure re-averaged with
the between plays. Its one-sided p-value is the share of redraws at or above the critical
value. The Holm adjustment runs over that table's model+systems, and a model+system is
reliable if, and only if, its adjusted p-value is under 0.025 (study log, open item 11).

Table 4 also shows System H, the program that follows the six heuristic rules with no language
model (rules_page/, study log entries 34 and 35). It has one value per play: the win probability
given up by the action rules_choice() picks. It is a benchmark that tests no hypothesis, so the
paper states no verdict for it, and since 22 November 2026 its row shows its figure and 95% range for reference, with no test and no
verdict, and the Holm adjustment counts only the model+systems (Joseph Catanzarite; study log
entry 64). From 16 to 22 November it was tested and counted like the model+systems. System A,
nfl4th's own best action, gives up exactly 0 on every play, so it needs no test and is not a row.

    python real_mix/score_real_mix.py
"""

import json
import math
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "scores_200"))
sys.path.insert(0, str(STUDY / "ml_baseline"))
sys.path.insert(0, str(STUDY / "position"))
sys.path.insert(0, str(STUDY / "rules_page"))

import rules_evidence as rev  # noqa: E402
import run_trial as rt  # noqa: E402
import score_200 as sc  # noqa: E402
import score_balanced as sb  # noqa: E402
import score_rules_2026 as sr  # noqa: E402
import score_trial as st  # noqa: E402
from ml_baseline import N_BOOT, SEED, game_range  # noqa: E402
import table_csvs  # noqa: E402

RESULTS = STUDY / "results"
KEY_BETWEEN = STUDY / "cases_between" / "key.json"
OUT_MD = RESULTS / "real_mix_scores.md"
# The models that answered the between plays in the usual order: the first four on
# 13 November 2026, the rest on 15 November.
BETWEEN_MODELS = {
    "google/gemma-3-4b-it",
    "meta-llama/llama-3.1-8b-instruct",
    "mistralai/ministral-8b-2512",
    "google/gemma-4-26b-a4b-it",
    "qwen/qwen-2.5-7b-instruct",
    "qwen/qwen3.5-9b",
    "ibm-granite/granite-4.2-8b",
    "openai/gpt-oss-20b",
    "nvidia/nemotron-3-nano-30b-a3b",
    "qwen/qwen3.5-9b#reasoning-off",
    "anthropic/claude-opus-5.5",
    "openai/gpt-5.6-sol",
}
# Each order's between-play replies, file by file. A model+system appears in one file per order.
BETWEEN_FILES = {
    "usual": (
        "trial_between_usual.jsonl",
        "trial_between_usual_gemma4.jsonl",
        "trial_between_usual_large.jsonl",
        "trial_between_usual_reasoning_rest.jsonl",
        "trial_between_usual_reasoning_qwen.jsonl",
        "trial_between_usual_qwen_colab.jsonl",
    ),
    "reversed": (
        "trial_between_reordered.jsonl",
        "trial_between_reordered_gemma4.jsonl",
        "trial_between_reordered_more_models.jsonl",
        "trial_between_reordered_qwen_colab.jsonl",
        "trial_between_reordered_reasoning_qwen.jsonl",
    ),
    "rotation 2": (
        "trial_between_rotation2.jsonl",
        "trial_between_rotation2_gemma4.jsonl",
        "trial_between_rotation2_more_models.jsonl",
        "trial_between_rotation2_qwen_colab.jsonl",
        "trial_between_rotation2_reasoning_qwen.jsonl",
    ),
    "rotation 3": (
        "trial_between_rotation3.jsonl",
        "trial_between_rotation3_gemma4.jsonl",
        "trial_between_rotation3_more_models.jsonl",
        "trial_between_rotation3_qwen_colab.jsonl",
        "trial_between_rotation3_reasoning_qwen.jsonl",
    ),
}
# The 200 test plays in the orders other than the usual one (the usual order comes from
# score_200's own files). Reversed files may hold three-action plays too; the balanced value
# uses the reversed order only for two-action plays (score_balanced.orders_of).
ORDERS_200 = {
    "reversed": (
        "trial_200_position_bc.jsonl",
        "trial_200_position_bc_gemma4.jsonl",
        "trial_200_position.jsonl",
        "trial_200_reversed_more_models.jsonl",
        "trial_200_reversed_qwen_colab.jsonl",
        "trial_200_reversed_reasoning_qwen.jsonl",
    ),
    "rotation 2": (
        "trial_200_rotation2_bc.jsonl",
        "trial_200_rotation2_more_models.jsonl",
        "trial_200_rotation2_qwen_colab.jsonl",
        "trial_200_rotation2_reasoning_qwen.jsonl",
    ),
    "rotation 3": (
        "trial_200_rotation3_bc.jsonl",
        "trial_200_rotation3_more_models.jsonl",
        "trial_200_rotation3_qwen_colab.jsonl",
        "trial_200_rotation3_reasoning_qwen.jsonl",
    ),
}
SYSTEM_H = "System H"  # Table 4's name for the heuristics program; not a model ID
CLOSE_CLEAR = ("close_2", "close_3", "clear_2", "clear_3")
ALL_SIX = ("close_2", "close_3", "between_2", "between_3", "clear_2", "clear_3")


# ---------------------------------------------------------------- the real counts


def provenance_groups(key_paths=(sc.KEY_200, KEY_BETWEEN)):
    """group -> its record in the builders' provenance: real count ("in_frame") and plays taken."""
    out = {}
    for path in key_paths:
        groups = json.loads(Path(path).read_text(encoding="utf-8"))["provenance"][
            "groups"
        ]
        for label, g in groups.items():
            if label in out and out[label] != g:
                raise ValueError(f"{label}: two key files disagree about the group")
            out[label] = g
    return out


def real_counts(key_paths=(sc.KEY_200, KEY_BETWEEN)):
    """group -> the number of 2026 plays in games not nearly decided, from the builders' records."""
    return {label: g["in_frame"] for label, g in provenance_groups(key_paths).items()}


def by_kind(counts, labels):
    """The same counts summed over the number of actions: kind -> count."""
    out = defaultdict(int)
    for label in labels:
        out[label.split("_")[0]] += counts[label]
    return dict(out)


# ---------------------------------------------------------------- the re-averaged figure


def weighted_redraws(values, groups, games, weights, n_boot=N_BOOT, seed=SEED):
    """The re-averaged figure, its figures over redraws of whole games, and the redraws dropped.

    values, groups and games pair up, one entry per reply (or per play). weights maps each
    group to its real count. A redraw that leaves a group with no play is dropped. Returns
    None when a weighted group has no value at all.
    """
    import numpy as np

    if not (len(values) == len(groups) == len(games)):
        raise ValueError("values, groups and games must pair up")
    # Only the groups being weighted take part, so a game with no play in them is not redrawn.
    kept_rows = [
        (v, grp, g) for v, grp, g in zip(values, groups, games) if grp in weights
    ]
    values, groups, games = (
        ([x[i] for x in kept_rows] for i in range(3)) if kept_rows else ([], [], [])
    )
    labels = sorted(weights)
    missing = [g for g in labels if g not in set(groups)]
    if missing:
        return None
    names = sorted(set(games))
    col = {g: i for i, g in enumerate(names)}
    row = {g: i for i, g in enumerate(labels)}
    sums = np.zeros((len(labels), len(names)))
    counts = np.zeros((len(labels), len(names)))
    for v, grp, g in zip(values, groups, games):
        sums[row[grp], col[g]] += v
        counts[row[grp], col[g]] += 1
    w = np.array([weights[g] for g in labels], dtype=float)
    point = float((w * sums.sum(axis=1) / counts.sum(axis=1)).sum() / w.sum())
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(names), size=(n_boot, len(names)))
    s, c = sums[:, idx].sum(axis=2), counts[:, idx].sum(axis=2)
    kept = (c > 0).all(axis=0)
    figures = (w[:, None] * s[:, kept] / c[:, kept]).sum(axis=0) / w.sum()
    return point, figures, int((~kept).sum())


def weighted_figure(values, groups, games, weights, n_boot=N_BOOT, seed=SEED):
    """Re-average values by group, with a 95% range that redraws whole games.

    values, groups and games pair up, one entry per reply (or per play). weights maps each
    group to its real count. Returns the figure, the range's ends, the share of redraws at or
    above the critical value, and the number of redraws dropped because they left a group
    empty. When a weighted group has no value, every number is NaN, so the table says "no
    data" for that cell instead of stopping. With one group, the figure and range equal
    ml_baseline's game_range on the same values, because the redraws are the same.
    """
    import numpy as np

    drawn = weighted_redraws(values, groups, games, weights, n_boot, seed)
    if drawn is None:
        nan = float("nan")
        return nan, nan, nan, nan, 0
    point, figures, dropped = drawn
    lo, hi = np.percentile(figures, [2.5, 97.5])
    p_over = float((figures >= st.CRITICAL_VALUE_PP).mean())
    return point, float(lo), float(hi), p_over, dropped


def weighted_difference(values, groups, games, weights, n_boot=N_BOOT, seed=SEED):
    """A re-averaged difference, its 95% range and its two-sided p-value against zero.

    values holds one difference per play. The p-value comes from the same redraws as the range:
    twice the smaller share of redrawn figures on either side of zero, at most 1, as
    ml_baseline.game_p gives for a plain mean. Returns the figure, the range's ends, the
    p-value and the redraws dropped; every number is NaN when a weighted group has no value.
    """
    import numpy as np

    drawn = weighted_redraws(values, groups, games, weights, n_boot, seed)
    if drawn is None:
        nan = float("nan")
        return nan, nan, nan, nan, 0
    point, figures, dropped = drawn
    lo, hi = np.percentile(figures, [2.5, 97.5])
    p = float(min(1.0, 2 * min((figures <= 0).mean(), (figures >= 0).mean())))
    return point, float(lo), float(hi), p, dropped


# ---------------------------------------------------------------- loading


def scored(records, key, retired=rt.RETIRED):
    return [r for r in st.score_calls(records, key) if r["model_id"] not in retired]


def load_files(names, key, results=RESULTS):
    """The scored rows of models still in the study, from every file of the list that exists."""
    recs = []
    for name in names:
        path = results / name
        if path.exists():
            recs += st.load_latest(path)
    return scored(recs, key)


def load_between(order, key, results=RESULTS):
    return load_files(BETWEEN_FILES[order], key, results)


def model_systems():
    """(group, model, condition, system) for every model+system still in the study, in table order."""
    return [
        (group, model, cond, system)
        for group in ("small", "reasoning", "large")
        for model in sc.LISTED[group]
        if model not in rt.RETIRED
        for cond, system in sc.SYSTEM[group].items()
    ]


def has_every_order(rows_by_order, model, cond, n_actions, sets=("c", "b")):
    """True when the model+system was asked every play of the given sets ("c" for the 200 test
    plays, "b" for the between plays) in every order that play needs (score_balanced.orders_of).
    A record of any outcome counts as asked, so an invalid reply leaves a play out of the
    balanced figure without taking the model+system out of the table."""
    asked = {
        o: {
            r["case_id"]
            for r in rows
            if r["model_id"] == model and r["condition"] == cond
        }
        for o, rows in rows_by_order.items()
    }
    for case, n in n_actions.items():
        if case[0] in sets and any(
            case not in asked.get(o, ()) for o in sb.orders_of(n)
        ):
            return False
    return True


def group_of(case_id, n_actions, kinds):
    return f"{kinds[case_id]}_{n_actions[case_id]}"


# ---------------------------------------------------------------- tables


def cell(fig, bold_if_reliable=True):
    point, lo, hi = fig[0], fig[1], fig[2]
    if point != point:  # NaN: no valid value
        return "no data"
    text = f"{point:.2f} ({lo:.2f} to {hi:.2f})"
    return f"**{text}**" if bold_if_reliable and hi < st.CRITICAL_VALUE_PP else text


def reference_cell(fig):
    """A benchmark's figure: in italics, never bold, because a benchmark has no test."""
    text = cell(fig, False)
    return text if text == "no data" else f"_{text}_"


def figures_for(values, groups, games, counts):
    """The re-averaged figures over close and clear, and over all six groups when present."""
    have = set(groups)
    out = {
        "cc": weighted_figure(
            values, groups, games, {g: counts[g] for g in CLOSE_CLEAR}
        ),
        "cc_kind": weighted_figure(
            values,
            [g.split("_")[0] for g in groups],
            games,
            by_kind(counts, CLOSE_CLEAR),
        )[0],
    }
    if {"between_2", "between_3"} <= have:
        out["six"] = weighted_figure(
            values, groups, games, {g: counts[g] for g in ALL_SIX}
        )
        out["six_kind"] = weighted_figure(
            values, [g.split("_")[0] for g in groups], games, by_kind(counts, ALL_SIX)
        )[0]
    return out


def usual_table(rows_200, rows_between, info, counts):
    """Table 1: every model in every system, usual order, one value per valid reply."""
    n_actions, kinds, games = info
    head = (
        "| Model | System | Plain, 200 plays | Close and clear, re-averaged "
        "| By kind alone | With between plays, re-averaged | By kind alone |\n"
        "|---|---|---|---|---|---|---|"
    )
    lines, dropped, six_figs = [head], 0, {}
    ids_200 = info_200_ids(n_actions)
    valid = defaultdict(list)
    for r in rows_200 + rows_between:
        if r["outcome"] == "ok":
            valid[(r["model_id"], r["condition"])].append(r)
    for group in ("small", "reasoning", "large"):
        for model in sc.LISTED[group]:
            if model in rt.RETIRED:
                continue
            for cond, system in sc.SYSTEM[group].items():
                ok = valid.get((model, cond), [])
                if not ok:
                    continue
                plain_ok = [r for r in ok if r["case_id"] in ids_200]
                plain = game_range(
                    [r["deficit_pp"] for r in plain_ok],
                    [games[r["case_id"]] for r in plain_ok],
                )
                vals = [r["deficit_pp"] for r in ok]
                grps = [group_of(r["case_id"], n_actions, kinds) for r in ok]
                ids = [games[r["case_id"]] for r in ok]
                f = figures_for(vals, grps, ids, counts)
                dropped += f["cc"][4] + (f["six"][4] if "six" in f else 0)
                if "six" in f:
                    six_figs[(model, cond)] = (f["six"], "-")
                six = (
                    (cell(f["six"]), f"{f['six_kind']:.2f}")
                    if "six" in f
                    else ("-", "-")
                )
                lines.append(
                    f"| {sc.NAMES[model]} | {system} | {cell(plain)} | {cell(f['cc'])} "
                    f"| {f['cc_kind']:.2f} | {six[0]} | {six[1]} |"
                )
    return "\n".join(lines), dropped, six_figs


def info_200_ids(n_actions):
    return {c for c in n_actions if c.startswith("c")}


def balanced_values(rows_by_order, model, cond, n_actions, cases):
    """case_id -> mean of its per-order means, for one model and system, over the given plays."""
    picked = {
        o: [r for r in rows if r["model_id"] == model and r["condition"] == cond]
        for o, rows in rows_by_order.items()
    }
    values, missing = sb.balanced_play_values(picked, {c: n_actions[c] for c in cases})
    return values, missing


def balanced_table(rows_by_order, info, counts):
    """Table 2: every model+system that answered every order on both sets, per play.

    Also returns each such model+system's re-averaged figure with the between plays, for Table 4.
    """
    n_actions, kinds, games = info
    head = (
        "| Model | System | Plain, 200 plays | Close and clear, re-averaged "
        "| By kind alone | With between plays, re-averaged | By kind alone | Plays left out |\n"
        "|---|---|---|---|---|---|---|---|"
    )
    lines, dropped, six_figs = [head], 0, {}
    for group, model, cond, system in model_systems():
        if not has_every_order(rows_by_order, model, cond, n_actions):
            continue
        values, missing = balanced_values(
            rows_by_order, model, cond, n_actions, sorted(n_actions)
        )
        c200 = sorted(c for c in values if c.startswith("c"))
        plain = game_range([values[c] for c in c200], [games[c] for c in c200])
        cases = sorted(values)
        f = figures_for(
            [values[c] for c in cases],
            [group_of(c, n_actions, kinds) for c in cases],
            [games[c] for c in cases],
            counts,
        )
        dropped += f["cc"][4] + (f["six"][4] if "six" in f else 0)
        six = (cell(f["six"]), f"{f['six_kind']:.2f}") if "six" in f else ("-", "-")
        if "six" in f:
            six_figs[(model, cond)] = (f["six"], str(len(missing)))
        lines.append(
            f"| {sc.NAMES[model]} | {system} | {cell(plain)} "
            f"| {cell(f['cc'])} | {f['cc_kind']:.2f} | {six[0]} | {six[1]} | {len(missing)} |"
        )
    return "\n".join(lines), dropped, six_figs


def between_alone_table(rows_by_order, info):
    """Table 3: the between plays alone, usual order (per reply) and balanced for order (per play)."""
    n_actions, _, games = info
    cases = sorted(c for c in n_actions if c.startswith("b"))
    head = (
        "| Model | System | Valid replies, usual order | Usual order "
        "| Balanced for order | Plays left out |\n|---|---|---|---|---|---|"
    )
    lines = [head]
    for group, model, cond, system in model_systems():
        if model not in BETWEEN_MODELS:
            continue
        usual = [
            r
            for r in rows_by_order["usual"]
            if r["model_id"] == model
            and r["condition"] == cond
            and r["case_id"] in cases
        ]
        ok = [r for r in usual if r["outcome"] == "ok"]
        if not usual:
            continue
        plain = game_range(
            [r["deficit_pp"] for r in ok], [games[r["case_id"]] for r in ok]
        )
        if has_every_order(rows_by_order, model, cond, n_actions, sets=("b",)):
            values, missing = balanced_values(
                rows_by_order, model, cond, n_actions, cases
            )
            bal = cell(
                game_range(
                    [values[c] for c in sorted(values)],
                    [games[c] for c in sorted(values)],
                )
            )
            left = str(len(missing))
        else:
            bal, left = "not every order", "-"
        lines.append(
            f"| {sc.NAMES[model]} | {system} | {len(ok)} of {len(usual)} | {cell(plain)} "
            f"| {bal} | {left} |"
        )
    return "\n".join(lines)


def system_h_values(key_paths=(sc.KEY_200, KEY_BETWEEN)):
    """case_id -> the win probability System H gives up on the play, in percentage points.

    System H takes the action rules_choice() picks from the play's game situation and offered
    actions; its value is that action's deficit in the answer key, as for a model's reply.
    """
    out = {}
    for path in key_paths:
        for p in sr.load_2026(path):
            choice = rev.rules_choice(p)
            if choice not in p["deficit"]:
                raise ValueError(
                    f"System H picks {choice} on {p['id']}, which the play does not offer"
                )
            out[p["id"]] = p["deficit"][choice]
    return out


def system_h_figure(info, counts, values=None):
    """System H's figure re-averaged over all six groups, with its range and p-value."""
    n_actions, kinds, games = info
    values = system_h_values() if values is None else values
    cases = sorted(values)
    return figures_for(
        [values[c] for c in cases],
        [group_of(c, n_actions, kinds) for c in cases],
        [games[c] for c in cases],
        counts,
    )["six"]


def p_upper(fig, n_boot=N_BOOT):
    """A figure's p-value, or its upper bound when no redraw reaches the critical value.

    A count of 0 gives p = 0, but the p-value is only known to be under 1 over the redraws
    kept: under 0.0001 for 10,000.
    """
    p, kept = fig[3], n_boot - fig[4]
    if math.isnan(p) or p > 0 or kept == 0:
        return p
    return 1 / kept


def adjusted_text(q, bound):
    """An adjusted p-value as Table 4 prints it.

    Where a count of 0 enters the Holm adjustment, only an upper bound is known, so the table
    prints that bound, rounded up to three decimals: 34 x 0.0001 = 0.0034 prints "p < 0.004".
    """
    if math.isnan(q) or q == bound:
        return sc.p_text(q)
    if bound < 0.001:
        return "p < 0.001"
    return f"p < {math.ceil(round(bound * 1000, 6)) / 1000:.3f}"


def reliability_table(balanced_six, usual_six, system_h=None):
    """Table 4: the reliability test that counts, with the Holm adjustment over its model+systems.

    Each model+system still in the study takes its figure balanced for order and re-averaged
    with the between plays when it has one, and otherwise its usual-order figure re-averaged
    with the between plays. System H, when given, joins as the last row: a benchmark, shown with
    its figure and range but with no test, no verdict and no place in the Holm count (study log
    entry 64). Returns the table and its rows, for the tests. Each model+system's row ends with
    its adjusted p-value, or that value's upper bound where a count of 0 enters the adjustment;
    System H's row ends with NaN.
    """
    rows = []
    for group, model, cond, system in model_systems():
        if (model, cond) in balanced_six:
            rows.append((model, system, "every order", *balanced_six[(model, cond)]))
        elif (model, cond) in usual_six:
            rows.append((model, system, "usual order only", *usual_six[(model, cond)]))
    adjusted = st.holm([fig[3] for _, _, _, fig, _ in rows])
    # Holm over the upper bounds gives each adjusted value's upper bound; the verdict uses it.
    bounds = st.holm([p_upper(fig) for _, _, _, fig, _ in rows])
    head = (
        "| Model | System | Orders asked | Re-averaged with between plays (95% range) "
        "| Plays left out | Passes before Holm (p) | Reliable after Holm (adjusted p) |\n"
        "|---|---|---|---|---|---|---|"
    )
    lines = [head]
    for (model, system, orders, fig, left), q, qb in zip(rows, adjusted, bounds):
        before = (
            f"{'yes' if fig[3] < sc.RELIABLE_ALPHA else 'no'} ({sc.p_text(fig[3])})"
        )
        after = f"{'yes' if qb < sc.RELIABLE_ALPHA else 'no'} ({adjusted_text(q, qb)})"
        lines.append(
            f"| {sc.NAMES[model]} | {system} | {orders} | {cell(fig)} | {left} | {before} | {after} |"
        )
    out = [(m, s, o, f, q) for (m, s, o, f, _), q in zip(rows, bounds)]
    if system_h is not None:
        # A benchmark: its figure for reference, not bold, with no test and no verdict.
        lines.append(
            f"| {SYSTEM_H} | H | no model: one value per play | {reference_cell(system_h)} | - | - | - |"
        )
        out.append((SYSTEM_H, "H", "no model: one value per play", system_h, math.nan))
    return "\n".join(lines), out


def tested(t4_rows):
    """Table 4's rows that the Holm adjustment counts: the model+systems, without System H."""
    return [row for row in t4_rows if row[0] != SYSTEM_H]


# ---------------------------------------------------------------- main


def load_info():
    key = {**st.load_key(sc.KEY_200), **st.load_key(KEY_BETWEEN)}
    n_actions = {c: len(k["deficit"]) for c, k in key.items()}
    kinds = {c: k["kind"] for c, k in key.items()}
    games = {**sc.games_of(sc.KEY_200), **sc.games_of(KEY_BETWEEN)}
    return key, (n_actions, kinds, games)


def load_orders(key, results=RESULTS):
    """The scored replies of the models still in the study: the 200 test plays in the usual
    order, the between plays by order, and both sets together by order."""
    rows_200 = [
        r
        for g in ("small", "reasoning", "large")
        for r in scored(sc.load_group(g, results), key)
    ]
    between = {o: load_between(o, key, results) for o in BETWEEN_FILES}
    orders_200 = {"usual": rows_200}
    orders_200.update(
        {o: load_files(names, key, results) for o, names in ORDERS_200.items()}
    )
    both_orders = {o: orders_200[o] + between[o] for o in BETWEEN_FILES}
    return rows_200, between, both_orders


def report(results=RESULTS):
    key, info = load_info()
    counts = real_counts()
    rows_200, between, both_orders = load_orders(key, results)
    t1, d1, usual_six = usual_table(rows_200, between["usual"], info, counts)
    t2, d2, balanced_six = balanced_table(both_orders, info, counts)
    t3 = between_alone_table(between, info)
    t4, t4_rows = reliability_table(
        balanced_six, usual_six, system_h_figure(info, counts)
    )
    n_every = sum(1 for r in t4_rows if r[2] == "every order")
    n_models = len(tested(t4_rows))
    kind_cc, kind_all = by_kind(counts, CLOSE_CLEAR), by_kind(counts, ALL_SIX)
    total = sum(counts[g] for g in ALL_SIX)
    group_line = ", ".join(
        f"{g.replace('_', ' with ')} actions {counts[g]:,}" for g in ALL_SIX
    )
    take = {g: v["take"] for g, v in provenance_groups().items()}
    taken = ", ".join(str(take[g]) for g in CLOSE_CLEAR)
    set_share = take["close_2"] / (take["close_2"] + take["close_3"])
    real_share = counts["close_2"] / (counts["close_2"] + counts["close_3"])
    return f"""# Each model's score re-averaged to the real mix of 2026 plays

Written by `real_mix/score_real_mix.py`; the method is in its opening comment. Each cell is the win probability given up, in percentage points; lower is better. A bold cell passes the reliability test before the Holm adjustment: its whole 95% range lies under {st.CRITICAL_VALUE_PP} point. Ranges redraw whole games of both sets together, {N_BOOT:,} times; {d1 + d2} redraws were dropped because they left a group empty.

Real 2026 plays in games not nearly decided: {total:,}. By kind: close {kind_all["close"]:,}, between {kind_all["between"]:,}, clear {kind_all["clear"]:,}. By kind and number of actions: {group_line}. The 200 test plays hold {taken} plays in the four close and clear groups, in that order, and the between set {take["between_2"]} and {take["between_3"]}. So among close plays, two-action plays make up {set_share:.0%} of the test set but {real_share:.0%} of real plays: {set_share / real_share:.1f} times their real share.

"Close and clear, re-averaged" weights the four close and clear groups by their real counts ({", ".join(f"{counts[g]:,}" for g in CLOSE_CLEAR)}); "by kind alone" weights close and clear {kind_cc["close"]:,} to {kind_cc["clear"]:,}. Every model has this figure, so it is the one to compare models by. "With between plays" adds the two between groups; every model still in the study answered the between plays. The retired models (Llama 3.2 1B, Llama 3.2 3B and Command R7B) are left out of every table.

Tables 1 to 3 come before the Holm adjustment. Table 4 holds the reliability test that counts, adjusted by Holm over its {n_models} model+systems. Its last row, System H, is a benchmark shown for reference, with no test.

## Table 1. Every model and system, usual order of the actions

One value per valid reply.

{t1}

## Table 2. Balanced for the order of the actions

One value per play: the mean of its per-order means. The table lists every model+system that answered every order on both sets.

{t2}

## Table 3. The between plays alone

Gap of 2 points or more but under 5, from 100 plays. "Usual order" has one value per valid reply; "balanced for order" one value per play.

{t3}

## Table 4. The reliability test that counts

For each model+system still in the study: the figure balanced for order and re-averaged with the between plays ({n_every} of {n_models}), or, where the model did not answer every order, the usual-order figure re-averaged with the between plays. "Plays left out" counts the plays with no valid reply in some order, which the balanced figure cannot use. Each figure averages valid replies only; an empty or malformed reply is left out, not counted as the worst action. The last row is System H, the program that follows the six heuristic rules with no language model: one value per play, re-averaged in the same way. It is a benchmark that tests no hypothesis, so the paper states no verdict for it: its row gives its figure and 95% range for reference, with no test and no verdict, and it does not enter the Holm count (Joseph Catanzarite, 22 November 2026). System A, nfl4th's own best action, gives up exactly 0 on every play and needs no test. The one-sided p-value is the share of redraws at or above {st.CRITICAL_VALUE_PP} point. When no redraw reaches it, the p-value is not 0 but under 1 over the redraws kept, so an adjusted value that rests on such a row is known only as an upper bound: {n_models} x {1 / N_BOOT:g} = {n_models / N_BOOT:g} prints as "{adjusted_text(0.0, n_models / N_BOOT)}". The Holm adjustment counts the {n_models} model+systems, and a model+system is reliable if, and only if, its adjusted p-value is under {sc.RELIABLE_ALPHA} (Joseph Catanzarite, 15 November 2026).

{t4}
"""


def main():
    OUT_MD.write_text(report(), encoding="utf-8")
    table_csvs.write(OUT_MD, __file__)
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
