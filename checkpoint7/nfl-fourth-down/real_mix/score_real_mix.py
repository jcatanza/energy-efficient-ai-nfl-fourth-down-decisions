"""Re-average each model's score so each group of plays counts as often as in real 2026 games.

The 200 test plays hold 100 close and 100 clear plays, an equal split chosen to measure both kinds.
Real 2026 games that are not nearly decided hold 1,542 fourth downs: 851 close, 538 between and
153 clear. So a plain average over the 200 gives clear plays, where a wrong choice costs the most,
far more than their real share, and it leaves the between plays out. The between set
(cases_between/, study log entry 31) adds 100 between plays, which four models answered:
Gemma 3 4B, Llama 3.1 8B, Ministral 8B and Gemma 4 26B A4B.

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
    with between plays        re-averaged over all six groups, for the four models that answered
                              the between plays; beside it, by kind alone

Each 95% range redraws whole games 10,000 times, with the seed of ml_baseline/. The games of both
sets are redrawn together, because 55 games give plays to both. Each redraw recomputes every
group's mean from the drawn games' plays and re-averages them; a redraw that leaves a group with
no play is dropped and counted. A bold cell is reliable: its whole range lies under 1.0 point.
The Holm adjustment waits for Joseph's choice of the set of results (study log, open item 11).

The first table uses the usual order of the actions, which every model answered. The second
balances for order, as in entry 23: each play's value is the mean of its per-order means, so
group means are over plays. It covers systems B and C of the three small models, the only ones
that answered every order on both sets. The third gives the between plays alone.

    python real_mix/score_real_mix.py
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "scores_200"))
sys.path.insert(0, str(STUDY / "ml_baseline"))
sys.path.insert(0, str(STUDY / "position"))

import run_trial as rt  # noqa: E402
import score_200 as sc  # noqa: E402
import score_balanced as sb  # noqa: E402
import score_trial as st  # noqa: E402
from ml_baseline import N_BOOT, SEED, game_range  # noqa: E402
import table_csvs  # noqa: E402

RESULTS = STUDY / "results"
KEY_BETWEEN = STUDY / "cases_between" / "key.json"
OUT_MD = RESULTS / "real_mix_scores.md"
BETWEEN_MODELS = {
    "google/gemma-3-4b-it",
    "meta-llama/llama-3.1-8b-instruct",
    "mistralai/ministral-8b-2512",
    "google/gemma-4-26b-a4b-it",
}
BALANCED_MODELS = sorted(BETWEEN_MODELS - {sb.GEMMA})
# Each order's between-play replies: the three small models' file, then Gemma 4's.
BETWEEN_FILES = {
    "usual": ("trial_between_usual.jsonl", "trial_between_usual_gemma4.jsonl"),
    "reversed": (
        "trial_between_reordered.jsonl",
        "trial_between_reordered_gemma4.jsonl",
    ),
    "rotation 2": (
        "trial_between_rotation2.jsonl",
        "trial_between_rotation2_gemma4.jsonl",
    ),
    "rotation 3": (
        "trial_between_rotation3.jsonl",
        "trial_between_rotation3_gemma4.jsonl",
    ),
}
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
        nan = float("nan")
        return nan, nan, nan, nan, 0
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
    lo, hi = np.percentile(figures, [2.5, 97.5])
    p_over = float((figures >= st.CRITICAL_VALUE_PP).mean())
    return point, float(lo), float(hi), p_over, int((~kept).sum())


# ---------------------------------------------------------------- loading


def scored(records, key, retired=rt.RETIRED):
    return [r for r in st.score_calls(records, key) if r["model_id"] not in retired]


def load_between(order, key, results=RESULTS):
    recs = []
    for name in BETWEEN_FILES[order]:
        path = results / name
        if path.exists():
            recs += st.load_latest(path)
    return scored(recs, key)


def group_of(case_id, n_actions, kinds):
    return f"{kinds[case_id]}_{n_actions[case_id]}"


# ---------------------------------------------------------------- tables


def cell(fig, bold_if_reliable=True):
    point, lo, hi = fig[0], fig[1], fig[2]
    if point != point:  # NaN: no valid value
        return "no data"
    text = f"{point:.2f} ({lo:.2f} to {hi:.2f})"
    return f"**{text}**" if bold_if_reliable and hi < st.CRITICAL_VALUE_PP else text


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
    lines, dropped = [head], 0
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
                six = (
                    (cell(f["six"]), f"{f['six_kind']:.2f}")
                    if "six" in f
                    else ("-", "-")
                )
                lines.append(
                    f"| {sc.NAMES[model]} | {system} | {cell(plain)} | {cell(f['cc'])} "
                    f"| {f['cc_kind']:.2f} | {six[0]} | {six[1]} |"
                )
    return "\n".join(lines), dropped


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
    """Table 2: systems B and C of the three small models, balanced for order, per play."""
    n_actions, kinds, games = info
    head = (
        "| Model | System | Plain, 200 plays | Close and clear, re-averaged "
        "| By kind alone | With between plays, re-averaged | By kind alone | Plays left out |\n"
        "|---|---|---|---|---|---|---|---|"
    )
    lines, dropped = [head], 0
    for model in BALANCED_MODELS:
        for cond in ("none", "components"):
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
            lines.append(
                f"| {sc.NAMES[model]} | {sc.SYSTEM['small'][cond]} | {cell(plain)} "
                f"| {cell(f['cc'])} | {f['cc_kind']:.2f} | {six[0]} | {six[1]} | {len(missing)} |"
            )
    return "\n".join(lines), dropped


def between_alone_table(rows_by_order, info):
    """Table 3: the between plays alone, usual order (per reply) and balanced for order (per play)."""
    n_actions, _, games = info
    cases = sorted(c for c in n_actions if c.startswith("b"))
    head = (
        "| Model | System | Valid replies, usual order | Usual order "
        "| Balanced for order | Plays left out |\n|---|---|---|---|---|---|"
    )
    lines = [head]
    for model in sorted(BETWEEN_MODELS, key=lambda m: list(sc.NAMES).index(m)):
        group = "reasoning" if model == sb.GEMMA else "small"
        for cond, system in sc.SYSTEM[group].items():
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
            values, missing = balanced_values(
                rows_by_order, model, cond, n_actions, cases
            )
            bal = game_range(
                [values[c] for c in sorted(values)], [games[c] for c in sorted(values)]
            )
            lines.append(
                f"| {sc.NAMES[model]} | {system} | {len(ok)} of {len(usual)} | {cell(plain)} "
                f"| {cell(bal)} | {len(missing)} |"
            )
    return "\n".join(lines)


# ---------------------------------------------------------------- main


def load_info():
    key = {**st.load_key(sc.KEY_200), **st.load_key(KEY_BETWEEN)}
    n_actions = {c: len(k["deficit"]) for c, k in key.items()}
    kinds = {c: k["kind"] for c, k in key.items()}
    games = {**sc.games_of(sc.KEY_200), **sc.games_of(KEY_BETWEEN)}
    return key, (n_actions, kinds, games)


def report(results=RESULTS):
    key, info = load_info()
    counts = real_counts()
    rows_200 = [
        r
        for g in ("small", "reasoning", "large")
        for r in scored(sc.load_group(g, results), key)
    ]
    between = {o: load_between(o, key, results) for o in BETWEEN_FILES}
    orders_200 = {o: scored(st.load_latest(p), key) for o, p in sb.ORDERS.items()}
    both_orders = {o: orders_200[o] + between[o] for o in BETWEEN_FILES}
    t1, d1 = usual_table(rows_200, between["usual"], info, counts)
    t2, d2 = balanced_table(both_orders, info, counts)
    t3 = between_alone_table(between, info)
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

Written by `real_mix/score_real_mix.py`; the method is in its opening comment. Each cell is the win probability given up, in percentage points; lower is better. A bold cell is reliable: its whole 95% range lies under {st.CRITICAL_VALUE_PP} point. Ranges redraw whole games of both sets together, {N_BOOT:,} times; {d1 + d2} redraws were dropped because they left a group empty.

Real 2026 plays in games not nearly decided: {total:,}. By kind: close {kind_all["close"]:,}, between {kind_all["between"]:,}, clear {kind_all["clear"]:,}. By kind and number of actions: {group_line}. The 200 test plays hold {taken} plays in the four close and clear groups, in that order, and the between set {take["between_2"]} and {take["between_3"]}. So among close plays, two-action plays make up {set_share:.0%} of the test set but {real_share:.0%} of real plays: {set_share / real_share:.1f} times their real share.

"Close and clear, re-averaged" weights the four close and clear groups by their real counts ({", ".join(f"{counts[g]:,}" for g in CLOSE_CLEAR)}); "by kind alone" weights close and clear {kind_cc["close"]:,} to {kind_cc["clear"]:,}. Every model has this figure, so it is the one to compare models by. "With between plays" adds the two between groups and needs the between plays, which only four models answered; Llama 3.2 3B and Command R7B were left out of them (Joseph Catanzarite, 13 November 2026), and so were the models with no figure in that column.

The Holm adjustment is not applied yet: it waits for the choice of which results it counts together (study log, open item 11).

## Table 1. Every model and system, usual order of the actions

One value per valid reply.

{t1}

## Table 2. Balanced for the order of the actions, systems B and C

One value per play: the mean of its per-order means. Only these three models answered every order on both sets.

{t2}

## Table 3. The between plays alone

Gap of 2 points or more but under 5, from 100 plays. "Usual order" has one value per valid reply; "balanced for order" one value per play.

{t3}
"""


def main():
    OUT_MD.write_text(report(), encoding="utf-8")
    table_csvs.write(OUT_MD, __file__)
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
