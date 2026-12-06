"""Does redrawing whole games instead of single plays change the paper's main results?

The paper redraws plays one at a time within each kind (Joseph Catanzarite and Lu Zhu, 25
November 2026). Plays from one game can be linked (the same teams, coaches, weather and score),
so this check redoes each family of statistical tests once more, redrawing the 106 games whole,
with replacement, and compares the two:

    1. H2: Lu's 40 comparisons (ten models in Conditions B to E, each against Condition A),
       from her own per-play file checkpoint8/test-results-and-graphs/differences_analysis.csv.
       First it repeats her play-by-play redraws exactly (her seeds, her batches, her two-sided
       null-centred p-value and her basic-bootstrap range) and checks them against her
       confidence_interval_analysis.csv. Then it redraws whole games with the same seeds.
    2. The reliability test over the 54 model+conditions of score_equal_weights.py.
    3. H1's 20 non-inferiority tests of score_equal_weights.py.

For each family it gives the median, smallest and largest ratio of the game range's width to the
play-by-play range's width, and every test whose verdict at Holm's 0.05 bar changes. A redraw of
games that leaves a kind with no play is dropped and counted. In Lu's comparisons each kind
counts one third, as in her files; in the reliability test and H1 each kind counts by its share
of the plays, so every play counts the same, as in the paper (study log entry 81).

    python equal_weights/game_sampling_check.py
    python equal_weights/game_sampling_check.py --plays 449    # all 449 (study log entry 80)

With --plays 449 it reads Lu's files in plays_449/ and writes results/game_sampling_check_449.md.
"""

import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import score_equal_weights as ew  # noqa: E402

srm, sc = ew.srm, ew.sc
LU = ew.STUDY.parent.parent / "checkpoint8" / "test-results-and-graphs"
LU_PLAYS = LU / "differences_analysis.csv"
LU_RESULTS = LU / "confidence_interval_analysis.csv"
LU_SEED = 20261118  # BASE_SEED of Lu's confidence_interval_analysis.py
LU_LEGACY = {"B-A": "C-B", "C-A": "G without labels-B", "D-A": "B+H-B", "E-A": "C+H-B"}
OUT_MD = srm.RESULTS / "game_sampling_check.md"


# ---------------------------------------------------------------- Lu's method, repeated


def lu_seed(model_id, model_label, comparison, level):
    label = f"{LU_SEED}|{model_id}|{model_label}|{LU_LEGACY[comparison]}|{level}"
    return int.from_bytes(hashlib.sha256(label.encode()).digest()[:8], "little")


def lu_play_redraws(strata, repetitions, seed, batch_size=2000):
    """Lu's bootstrap(), step for step: the same draws in the same order."""
    rng = np.random.default_rng(seed)
    estimates = np.empty(repetitions)
    for start in range(0, repetitions, batch_size):
        end = min(start + batch_size, repetitions)
        values = np.zeros(end - start)
        for stratum in strata:
            draws = rng.integers(0, len(stratum), size=(len(values), len(stratum)))
            values += stratum[draws].mean(axis=1) / len(strata)
        estimates[start:end] = values
    return estimates


def lu_p(samples, observed):
    """Lu's two-sided null-centred p-value with the plus-one correction."""
    kept = samples[~np.isnan(samples)]
    null = kept - observed
    tail = min(int((null <= observed).sum()), int((null >= observed).sum()))
    return min(1.0, 2 * (tail + 1) / (len(kept) + 1))


def basic_range(samples, observed):
    kept = samples[~np.isnan(samples)]
    lo, hi = np.quantile(kept, [0.025, 0.975])
    return float(2 * observed - hi), float(2 * observed - lo)


def lu_files(plays=300):
    """(Lu's per-play file, her results file): beside her programs for the 300 plays, in
    plays_449/ for all 449."""
    if plays == 300:
        return LU_PLAYS, LU_RESULTS
    return tuple(LU / "plays_449" / path.name for path in (LU_PLAYS, LU_RESULTS))


def h2_rows(n=ew.N_REDRAWS, plays=300):
    plays_file, results_file = lu_files(plays)
    data = pd.read_csv(plays_file, encoding="utf-8-sig")
    published = pd.read_csv(results_file, encoding="utf-8-sig", dtype={"bootstrap_seed": str})
    rows = []
    for (model_id, model_label), model in data.groupby(["model_id", "model_label"], sort=True):
        for comparison in LU_LEGACY:
            frame = model.loc[model[comparison].notna()]
            means = frame.groupby("case_kind")[comparison].mean().reindex(ew.KINDS)
            observed = float(means.mean())
            strata = [
                frame.loc[frame["case_kind"].eq(k), comparison].to_numpy() for k in ew.KINDS
            ]
            play = lu_play_redraws(strata, n, lu_seed(model_id, model_label, comparison, "play"))
            values = dict(zip(frame["case_id"], frame[comparison]))
            kinds = dict(zip(frame["case_id"], frame["case_kind"]))
            games = dict(zip(frame["case_id"], frame["game_id"]))
            _, game = ew.game_redraws(
                values,
                kinds,
                games,
                n,
                lu_seed(model_id, model_label, comparison, "game"),
                thirds=True,
            )
            pub = published[
                (published["model_id"] == model_id) & (published["comparison"] == comparison)
            ].iloc[0]
            rows.append(
                dict(
                    name=f"{sc.NAMES[model_id]}, {comparison[0]} minus A",
                    point=observed,
                    play_p=lu_p(play, observed),
                    play_range=basic_range(play, observed),
                    game_p=lu_p(game, observed),
                    game_range=basic_range(game, observed),
                    dropped=int(np.isnan(game).sum()),
                    published_p=float(pub["p_value_bootstrap"]),
                    published_range=(float(pub["ci95_lower_pp"]), float(pub["ci95_upper_pp"])),
                    published_holm=float(pub["p_value_holm"]),
                )
            )
    return rows


# ---------------------------------------------------------------- our two families


def our_rows(values, info, n=ew.N_REDRAWS):
    """The reliability rows and H1 rows, each redrawn both ways."""
    _, kinds_of, games_of = info
    rel, h1 = [], []
    for (model, cond), (vals, _) in values.items():
        _, play = ew.play_redraws(vals, kinds_of, n)
        point, game = ew.game_redraws(vals, kinds_of, games_of, n)
        rel.append(
            dict(
                name=f"{sc.NAMES[model]}, {ew.label_of(model, cond)}",
                point=point,
                play_p=ew.upper_p(play),
                play_range=ew.percentile_range(play),
                game_p=ew.upper_p(game),
                game_range=ew.percentile_range(game),
                dropped=int(np.isnan(game).sum()),
            )
        )
    for model in ew.small_models():
        small = values[(model, ew.H1_SMALL_COND)][0]
        for large_model in ew.LARGE_MODELS:
            large = values[(large_model, ew.H1_LARGE_COND)][0]
            diffs = {c: small[c] - large[c] for c in sorted(set(small) & set(large))}
            _, play = ew.play_redraws(diffs, kinds_of, n)
            point, game = ew.game_redraws(diffs, kinds_of, games_of, n)
            h1.append(
                dict(
                    name=f"{sc.NAMES[model]} minus {sc.NAMES[large_model]}",
                    point=point,
                    play_p=ew.noninferiority_p(play),
                    play_range=ew.percentile_range(play),
                    game_p=ew.noninferiority_p(game),
                    game_range=ew.percentile_range(game),
                    dropped=int(np.isnan(game).sum()),
                )
            )
    return rel, h1


# ---------------------------------------------------------------- comparison and page


def compare(rows):
    """Adds both adjusted p-values and verdicts; returns the width ratios and the changes."""
    for side in ("play", "game"):
        for r, q in zip(rows, ew.holm(r[f"{side}_p"] for r in rows)):
            r[f"{side}_q"] = q
            r[f"{side}_passes"] = q < ew.ALPHA
    ratios = [
        (r["game_range"][1] - r["game_range"][0]) / (r["play_range"][1] - r["play_range"][0])
        for r in rows
    ]
    changes = [r for r in rows if r["play_passes"] != r["game_passes"]]
    return ratios, changes


def summary_line(family, rows, ratios, changes):
    passes_play = sum(r["play_passes"] for r in rows)
    passes_game = sum(r["game_passes"] for r in rows)
    return (
        f"| {family} | {len(rows)} | {passes_play} | {passes_game} | {len(changes)} "
        f"| {np.median(ratios):.3f} ({min(ratios):.3f} to {max(ratios):.3f}) "
        f"| {sum(r['dropped'] for r in rows)} |"
    )


def change_lines(family, changes):
    # The reliability test's figure is a level; H1's and H2's are differences, so they carry a sign.
    f = ".2f" if family.startswith("Reliability") else "+.2f"
    return [
        f"| {family} | {r['name']} | {r['point']:{f}} | {ew.p_text(r['play_q'])} "
        f"| {'yes' if r['play_passes'] else 'no'} | {ew.p_text(r['game_q'])} "
        f"| {'yes' if r['game_passes'] else 'no'} |"
        for r in changes
    ]


def reproduction(rows):
    """The largest gaps between the repeated play-by-play redraws and Lu's published file."""
    p_gap = max(abs(r["play_p"] - r["published_p"]) for r in rows)
    range_gap = max(
        max(abs(a - b) for a, b in zip(r["play_range"], r["published_range"])) for r in rows
    )
    holm_gap = max(abs(r["play_q"] - r["published_holm"]) for r in rows)
    return p_gap, range_gap, holm_gap


def scores(n=ew.N_REDRAWS, plays=300, extra=None):
    h2 = h2_rows(n, plays)
    _, info, sources = ew.load(plays, extra)
    rel, h1 = our_rows(ew.all_values(sources, info), info, n)
    games = len(set(info[2].values()))
    return dict(h2=h2, reliability=rel, h1=h1, n=n, plays=plays, games=games)


def page(result):
    families = (
        ("H2 (Lu's 40 comparisons against Condition A)", result["h2"]),
        ("Reliability test", result["reliability"]),
        ("H1 (non-inferiority against each large model)", result["h1"]),
    )
    compared = [(name, rows, *compare(rows)) for name, rows in families]
    p_gap, range_gap, holm_gap = reproduction(result["h2"])
    changes = [line for name, _, _, ch in compared for line in change_lines(name, ch)]
    out = [
        "# Game sampling against play-by-play sampling",
        "",
        "Written by `equal_weights/game_sampling_check.py` (study log entries "
        f"{'73' if result['plays'] == 300 else '80'} and 81); the method is "
        f"in its docstring. Both samplings use {result['n']:,} redraws. Lu's comparisons count "
        "each kind of play one third, as her files do; the reliability test and H1 count every "
        "play the same, as the paper does. Every family's bar is 0.05 after Holm. The "
        f"{result['plays']} plays come from {result['games']} games.",
        "",
        "Lu's play-by-play redraws, repeated: the largest gap from her published file is "
        f"{p_gap:.1e} in a p-value, {range_gap:.1e} in a range end and {holm_gap:.1e} in an "
        "adjusted p-value.",
        "",
        "| Family | Statistical tests | Pass, play by play | Pass, game sampling "
        "| Verdicts that change | Game range width over play range width, median (smallest to "
        "largest) | Game redraws dropped |",
        "|---|---|---|---|---|---|---|",
        *[summary_line(name, rows, ratios, ch) for name, rows, ratios, ch in compared],
        "",
    ]
    if changes:
        out += [
            "Tests whose verdict changes:",
            "",
            "| Family | Test | Figure | Adjusted p, play by play | Passes | Adjusted p, game "
            "sampling | Passes |",
            "|---|---|---|---|---|---|---|",
            *changes,
        ]
    else:
        out.append("No verdict changes in any family.")
    return "\n".join(out) + "\n"


def main(argv=None):
    plays = ew.plays_option(__doc__.split("\n")[0], argv)
    result = scores(plays=plays)
    out = ew.results_path(OUT_MD, plays)
    out.write_text(page(result), encoding="utf-8")
    print(f"wrote {out.relative_to(ew.STUDY)}")


if __name__ == "__main__":
    main()
