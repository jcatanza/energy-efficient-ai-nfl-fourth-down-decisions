"""A small trained model as a baseline for the NFL fourth-down decision.

Trains two kinds of model on the 2025 fourth downs and scores them on the 200 plays of
cases_200/ (2026 season), with the same answer key and the same score as the language models:

    logistic regression       gives each input one weight per action and adds them up
    gradient-boosted trees    adds small decision trees one at a time; each new tree is fitted
                              to the errors of the trees before it (scikit-learn's
                              HistGradientBoostingClassifier)

Each kind is trained once per set of inputs:

    system B inputs   the game situation: quarter, seconds left in the quarter, yards to go,
                      yards to the opponent's goal line and the score difference
    system C inputs   the same five, plus the chance of making the first down and the chance
                      that the field goal is good, rounded to whole percents as the prompt
                      shows them

No win probability is an input. A training play's label is the action with the highest win
probability in nfl4th's published estimates, the source of the answer key. Each training play
is weighted by its gap: the win probability given up by the second-best offered action, in
percentage points. A mistake on a play with a large gap costs more, so that play counts more.
A check trains the same models without the weights, choosing their settings the same way.

Training plays are the 2025 fourth downs whose best action has a probability of winning
between 5% and 95%, the "not nearly decided" rule of the 2026 cases. Unlike the cases, close,
between and clear plays all train the model, and the recomputed nfl4th file does not need to
agree with the published one, because it supplies only the two chances.

The settings of each model are chosen on the 2025 plays alone, by five-fold cross-validation
that keeps each game in one fold. The settings that give up the least win probability on the
held-out plays win. The 2026 plays are used once, for the final score.

The model gives each offered action a probability and takes the highest, so a play that
offers two actions never gets a punt.

A 95% range redraws whole games, not plays, because plays from one game are alike: the 200
plays come from 93 games.

    export NFL_DATA=~/data/thea-nfl
    uvx --with pandas --with numpy --with pyarrow --with pyreadr --with scikit-learn \\
        python -I ml_baseline/ml_baseline.py
    # to recompute components_2025.csv (needs R 4.3.3, nfl4th 1.0.7 and the internet):
    uvx --with pandas --with pyarrow python -I ml_baseline/ml_baseline.py --refresh-components
"""

import argparse
import csv
import json
import math
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY / "cases"))
sys.path.insert(0, str(STUDY))

import build_cases as bc  # noqa: E402
import score_trial as st  # noqa: E402

TRAIN_SEASON = 2025
COMPONENTS_CSV = HERE / "components_2025.csv"  # nfl4th results, frozen
KEY_200 = STUDY / "cases_200" / "key.json"
OUT_MD = STUDY / "results" / "ml_baseline_scores.md"
OUT_CSV = STUDY / "results" / "ml_baseline_choices.csv"
OUT_TIME = STUDY / "results" / "ml_baseline_time.md"
ACTIONS = bc.ACTIONS  # try for a first down, field goal, punt
TRY = bc.TRY
OK_PATTERNS = {
    (True, True, False),
    (True, True, True),
}  # try and field goal, or all three
SEED = (
    20261111  # seeds the trees and the resampling; unrelated to a language model's seed
)
N_BOOT = 10000
N_FOLDS = 5
STUDY_PLAYS = 50  # c01 to c50 are the 50 plays of the earlier reports
INPUTS_B = (
    "quarter",
    "quarter_seconds",
    "ydstogo",
    "yardline_100",
    "score_differential",
)
INPUTS_C = INPUTS_B + ("first_down_pct", "fg_make_pct")
SYSTEMS = {"B": INPUTS_B, "C": INPUTS_C}
KINDS = ("logistic", "trees")
KIND_NAMES = {"logistic": "Logistic regression", "trees": "Gradient-boosted trees"}
# Each grid runs from the simplest model to the most flexible; a tie goes to the simpler one.
GRIDS = {
    "logistic": [{"C": c} for c in (0.01, 0.1, 1.0, 10.0, 100.0)],
    "trees": [
        {"max_leaf_nodes": n, "learning_rate": lr, "max_iter": it}
        for n in (3, 5, 7, 15)
        for lr in (0.03, 0.1, 0.3)
        for it in (100, 300, 1000)
    ],
}
FIT_REPEATS = 3  # the training time is the fastest of this many fits


# ---------------------------------------------------------------- plays


def shown_pct(p):
    """The whole percent the prompt shows for probability p (build_cases.pct0)."""
    return float(bc.pct0(p))


def make_play(play_id, game_id, kind, wp, state, first_down_prob, fg_make_prob):
    """One play: its inputs, offered actions, best action and each action's deficit in pp.

    wp maps each offered action to its probability of winning (0 to 1). The deficit uses the
    rounding of score_trial.load_key, so the scores match the language models' exactly.
    """
    best = max(wp, key=wp.get)
    deficit = {a: round((wp[best] - v) * 100, 6) for a, v in wp.items()}
    return {
        "id": play_id,
        "game_id": game_id,
        "kind": kind,
        "offered": tuple(a for a in ACTIONS if a in wp),
        "best": best,
        "deficit": deficit,
        "gap": sorted(deficit.values())[1],
        "x": {
            **state,
            "first_down_pct": shown_pct(first_down_prob),
            "fg_make_pct": shown_pct(fg_make_prob),
        },
    }


def load_test(path=KEY_200):
    """The 200 plays of cases_200, checked against score_trial's reading of the same key."""
    key = st.load_key(path)
    plays = []
    for k in json.loads(Path(path).read_text(encoding="utf-8"))["cases"]:
        s = k["state"]
        state = {
            "quarter": s["quarter"],
            "quarter_seconds": s["quarter_seconds"],
            "ydstogo": s["ydstogo"],
            "yardline_100": s["yardline_100"],
            "score_differential": s["score_differential"],
        }
        p = make_play(
            k["case_id"],
            k["game_id"],
            k["kind"],
            k["win_probability"],
            state,
            k["first_down_prob"],
            k["fg_make_prob"],
        )
        ref = key[k["case_id"]]
        if p["best"] != ref["best"] or p["deficit"] != ref["deficit"]:
            raise ValueError(f"{k['case_id']}: the key reads differently here")
        plays.append(p)
    return plays


def load_train(nfl_data, components_csv=COMPONENTS_CSV):
    """The 2025 training plays and the counts behind them."""
    import numpy as np
    import pandas as pd
    import pyreadr

    d = Path(nfl_data) / "nfl4th"
    pub = next(iter(pyreadr.read_r(str(d / "pre_computed_go_boost.rds")).values()))
    pub = pub[pub.game_id.str[:4] == str(TRAIN_SEASON)].reset_index(drop=True)
    comp = pd.read_csv(components_csv)
    m = pub.merge(
        comp,
        on=["game_id", "play_id"],
        how="left",
        suffixes=("", "_re"),
        validate="1:1",
    )
    cols = [bc.WP_COLUMN[a] for a in ACTIONS]
    a = bc.classify(m[cols].to_numpy(dtype=float) * 100)
    ok_pattern = np.array([p in OK_PATTERNS for p in a["pattern"]])
    has_chances = (m.first_down_prob.notna() & m.fg_make_prob.notna()).to_numpy()
    keep = a["live"] & ok_pattern & has_chances
    counts = {
        "published 2025 plays": len(m),
        "not nearly decided": int(a["live"].sum()),
        "and offering two or three actions": int((a["live"] & ok_pattern).sum()),
        "and with both chances from nfl4th (training plays)": int(keep.sum()),
    }
    m["kind"] = a["kind"]
    sel = bc.attach_state(m[keep].reset_index(drop=True), d / "pbp2025.parquet")
    plays = []
    for _, r in sel.iterrows():
        wp = {}
        for act in ACTIONS:
            v = float(r[bc.WP_COLUMN[act]])
            if not math.isnan(v):
                wp[act] = v
        state = {
            "quarter": int(r.qtr),
            "quarter_seconds": int(r.quarter_seconds_remaining),
            "ydstogo": int(r.ydstogo),
            "yardline_100": int(r.yardline_100),
            "score_differential": int(r.score_differential),
        }
        plays.append(
            make_play(
                f"{r.game_id}/{int(r.play_id)}",
                r.game_id,
                r.kind,
                wp,
                state,
                float(r.first_down_prob),
                float(r.fg_make_prob),
            )
        )
    return plays, counts


# ---------------------------------------------------------------- choosing and scoring


def choose_offered(probs, offered):
    """The offered action with the highest model probability; a tie goes to the earlier action."""
    return max(offered, key=lambda a: (probs.get(a, 0.0), -ACTIONS.index(a)))


def game_means(values, games, n_boot=N_BOOT, seed=SEED):
    """Mean of values, and the n_boot means when whole games are redrawn.

    Each redraw takes as many games as there are, at random with replacement, and averages
    every play of the drawn games (a game drawn twice counts twice). With no values, the mean
    is NaN and there are no redrawn means, so a table can say there is no data instead of
    printing a number.
    """
    import numpy as np

    if len(values) != len(games):
        raise ValueError(
            f"{len(values)} values but {len(games)} game labels; they must pair up"
        )
    if not len(values):
        return float("nan"), np.array([])
    by_game = defaultdict(list)
    for v, g in zip(values, games):
        by_game[g].append(v)
    names = sorted(by_game)
    sums = np.array([sum(by_game[g]) for g in names])
    counts = np.array([len(by_game[g]) for g in names], dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(names), size=(n_boot, len(names)))
    means = sums[idx].sum(axis=1) / counts[idx].sum(axis=1)
    return float(sums.sum() / counts.sum()), means


def game_range(values, games, n_boot=N_BOOT, seed=SEED):
    """Mean of values, and the middle 95% of the means when whole games are redrawn."""
    import numpy as np

    mean, means = game_means(values, games, n_boot, seed)
    if not means.size:
        return mean, float("nan"), float("nan")
    lo, hi = np.percentile(means, [2.5, 97.5])
    return mean, float(lo), float(hi)


def game_p(values, games, n_boot=N_BOOT, seed=SEED):
    """Two-sided p-value that the mean is zero, from the same game redraws as game_range.

    It is twice the smaller share of redrawn means on either side of zero, at most 1. With
    10,000 redraws the smallest value it can give above zero is 0.0002. With no values it is
    NaN, so that no data can never read as a significant result.
    """
    _, means = game_means(values, games, n_boot, seed)
    if not means.size:
        return float("nan")
    return float(min(1.0, 2 * min((means <= 0).mean(), (means >= 0).mean())))


def game_p_at_least(values, games, bound, n_boot=N_BOOT, seed=SEED):
    """One-sided p-value that the mean is at or above bound, from the same game redraws.

    It is the share of redrawn means at or above bound. The reliability test uses it with the
    critical value as the bound: a 95% range whose upper end lies under the bound has a value
    of at most 0.025. With no values it is NaN.
    """
    _, means = game_means(values, games, n_boot, seed)
    if not means.size:
        return float("nan")
    return float((means >= bound).mean())


def matrices(plays, inputs):
    import numpy as np

    X = np.array([[p["x"][f] for f in inputs] for p in plays], dtype=float)
    y = np.array([ACTIONS.index(p["best"]) for p in plays])
    w = np.array([p["gap"] for p in plays], dtype=float)
    return X, y, w


def fit_model(kind, params, X, y, w):
    """Fit one model; w is None for the check without weights."""
    if kind == "logistic":
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler

        model = make_pipeline(
            StandardScaler(), LogisticRegression(C=params["C"], max_iter=10000)
        )
        model.fit(X, y, logisticregression__sample_weight=w)
        return model
    from sklearn.ensemble import HistGradientBoostingClassifier

    model = HistGradientBoostingClassifier(
        random_state=SEED, early_stopping=False, **params
    )
    model.fit(X, y, sample_weight=w)
    return model


def predict_choices(model, X, plays):
    proba = model.predict_proba(X)
    classes = [ACTIONS[int(c)] for c in model.classes_]
    return [
        choose_offered(dict(zip(classes, row)), p["offered"])
        for row, p in zip(proba, plays)
    ]


def cross_validate(kind, plays, inputs, weighted=True):
    """[(mean given up on held-out plays, settings)] for each setting in the grid."""
    from sklearn.model_selection import GroupKFold

    X, y, w = matrices(plays, inputs)
    groups = [p["game_id"] for p in plays]
    folds = list(GroupKFold(n_splits=N_FOLDS).split(X, y, groups))
    out = []
    for params in GRIDS[kind]:
        given = [0.0] * len(plays)
        for tr, te in folds:
            model = fit_model(kind, params, X[tr], y[tr], w[tr] if weighted else None)
            for i, c in zip(te, predict_choices(model, X[te], [plays[j] for j in te])):
                given[i] = plays[i]["deficit"][c]
        out.append((sum(given) / len(given), params))
    return out


def pick_setting(cv):
    """The setting with the smallest held-out mean; a tie goes to the earlier, simpler one."""
    best = min(range(len(cv)), key=lambda i: (round(cv[i][0], 9), i))
    return cv[best]


def model_size(kind, model):
    """How many numbers the fitted model learned, as text."""
    if kind == "logistic":
        lr = model[-1]
        n = int(lr.coef_.size + lr.intercept_.size)
        return (
            n,
            f"{n} weights ({lr.coef_.shape[0]} actions x {lr.coef_.shape[1]} inputs, plus one constant per action)",
        )
    try:  # scikit-learn keeps the trees in a private attribute
        nodes = [t.nodes for step in model._predictors for t in step]
    except AttributeError as e:
        raise RuntimeError(
            "this scikit-learn version stores its trees differently; update model_size"
        ) from e
    leaves = sum(int(n["is_leaf"].sum()) for n in nodes)
    splits = sum(len(n) for n in nodes) - leaves
    return (
        splits + leaves,
        f"{splits + leaves:,} ({len(nodes)} trees: {splits:,} split thresholds and {leaves:,} leaf values)",
    )


def time_decisions(model, X, plays, repeats=5):
    """Fastest of `repeats` timings, in milliseconds, of deciding every play in X."""
    best = math.inf
    for _ in range(repeats):
        t0 = time.perf_counter()
        predict_choices(model, X, plays)
        best = min(best, time.perf_counter() - t0)
    return best * 1000


# ---------------------------------------------------------------- the run


def evaluate(train, test):
    results = []
    for system, inputs in SYSTEMS.items():
        X_tr, y_tr, w_tr = matrices(train, inputs)
        X_te, _, _ = matrices(test, inputs)
        for kind in KINDS:
            cv_mean, params = pick_setting(cross_validate(kind, train, inputs))
            train_s = math.inf
            for _ in range(FIT_REPEATS):
                t0 = time.perf_counter()
                model = fit_model(kind, params, X_tr, y_tr, w_tr)
                train_s = min(train_s, time.perf_counter() - t0)
            choices = predict_choices(model, X_te, test)
            # The check without weights chooses its own settings the same way.
            _, plain_params = pick_setting(
                cross_validate(kind, train, inputs, weighted=False)
            )
            plain = fit_model(kind, plain_params, X_tr, y_tr, None)
            plain_choices = predict_choices(plain, X_te, test)
            size_n, size_text = model_size(kind, model)
            results.append(
                {
                    "system": system,
                    "kind": kind,
                    "params": params,
                    "cv_mean": cv_mean,
                    "choices": choices,
                    "plain_choices": plain_choices,
                    "plain_params": plain_params,
                    "size_n": size_n,
                    "size_text": size_text,
                    "train_s": train_s,
                    "decide_ms": time_decisions(model, X_te, test),
                }
            )
    return results


def summarize(choices, plays):
    given = [p["deficit"][c] for c, p in zip(choices, plays)]
    games = [p["game_id"] for p in plays]
    mean, lo, hi = game_range(given, games)
    return {
        "mean": mean,
        "lo": lo,
        "hi": hi,
        "best_share": sum(c == p["best"] for c, p in zip(choices, plays)) / len(plays),
        "try_share": sum(c == TRY for c in choices) / len(plays),
    }


def subset(choices, plays, keep):
    pairs = [(c, p) for c, p in zip(choices, plays) if keep(p)]
    return [c for c, _ in pairs], [p for _, p in pairs]


def is_study_play(p):
    return int(p["id"][1:]) <= STUDY_PLAYS


def versions():
    import numpy
    import pandas
    import sklearn

    return {
        "scikit-learn": sklearn.__version__,
        "numpy": numpy.__version__,
        "pandas": pandas.__version__,
    }


def report(results, train, counts, test):
    f2 = st.f2
    meta = json.loads(COMPONENTS_CSV.with_suffix(".meta.json").read_text())
    best_counts = Counter(p["best"] for p in train)
    kind_counts = Counter(p["kind"] for p in train)
    lines = [
        "# A trained model as a baseline: fourth-down decisions on the 200 plays",
        "",
        "Written by `ml_baseline/ml_baseline.py`; the method is in that script's opening comment.",
        "Win probability given up is in percentage points per play; 0 means nfl4th's best action.",
        f"Each 95% range redraws whole games {N_BOOT:,} times "
        f"({len({p['game_id'] for p in test})} games hold the 200 plays).",
        "",
        "## Training plays (2025 season)",
        "",
        "| Step | Plays |",
        "|---|---|",
    ]
    lines += [f"| {k} | {v:,} |" for k, v in counts.items()]
    lines += [
        "",
        f"Best action among the training plays: try for a first down {best_counts[TRY]:,}, "
        f"field goal {best_counts[bc.FIELD_GOAL]:,}, punt {best_counts[bc.PUNT]:,}. "
        f"Kind: close {kind_counts['close']:,}, between {kind_counts['between']:,}, "
        f"clear {kind_counts['clear']:,}. Games: {len({p['game_id'] for p in train})}.",
        "",
        "## Scores on the 200 plays of 2026",
        "",
        "| Inputs | Model | Given up, 200 plays (95% range) | Best action chosen | Tries for a first down | Given up, close / clear plays | Given up, the 50 study plays (95% range) | Without the weights, 200 plays |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in results:
        s = summarize(r["choices"], test)
        close = summarize(*subset(r["choices"], test, lambda p: p["kind"] == "close"))
        clear = summarize(*subset(r["choices"], test, lambda p: p["kind"] == "clear"))
        fifty = summarize(*subset(r["choices"], test, is_study_play))
        plain = summarize(r["plain_choices"], test)
        lines.append(
            f"| System {r['system']} | {KIND_NAMES[r['kind']]} | {f2(s['mean'])} ({f2(s['lo'])} to {f2(s['hi'])}) "
            f"| {st.pc(s['best_share'])} | {st.pc(s['try_share'])} | {f2(close['mean'])} / {f2(clear['mean'])} "
            f"| {f2(fifty['mean'])} ({f2(fifty['lo'])} to {f2(fifty['hi'])}) | {f2(plain['mean'])} |"
        )
    lines += [
        "",
        f"The critical value is {st.CRITICAL_VALUE_PP:.1f}. A model is reliable when its whole 95% range lies under it.",
        "",
        "## Settings and size",
        "",
        "| Inputs | Model | Settings chosen | Held-out given up, 2025 | Learned numbers | Settings without the weights |",
        "|---|---|---|---|---|---|",
    ]
    for r in results:
        settings = ", ".join(f"{k} = {v}" for k, v in r["params"].items())
        lines.append(
            f"| System {r['system']} | {KIND_NAMES[r['kind']]} | {settings} | {f2(r['cv_mean'])} "
            f"| {r['size_text']} | {', '.join(f'{k} = {v}' for k, v in r['plain_params'].items())} |"
        )
    lines += ["", f"Training and decision times are in `results/{OUT_TIME.name}`."]
    v = versions()
    lines += [
        "",
        "## Versions",
        "",
        f"scikit-learn {v['scikit-learn']}, numpy {v['numpy']}, pandas {v['pandas']}; "
        f"the two chances for 2025 come from {meta['r_version']} with nfl4th {meta['nfl4th_version']} "
        f"(`ml_baseline/components_2025.csv`, {meta['rows']:,} fourth downs, "
        f"{meta['rows_with_numbers']:,} with numbers). Seed {SEED}.",
        "",
    ]
    return "\n".join(lines)


def cpu_name():
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    import platform

    return platform.processor() or "unknown processor"


def time_report(results, n_train):
    """The timings, kept apart from the scores because they change from run to run."""
    lines = [
        "# A trained model as a baseline: training and decision times",
        "",
        f"Measured by `ml_baseline/ml_baseline.py` on {cpu_name()}, with no graphics processor.",
        f"Training uses the {n_train:,} plays of {TRAIN_SEASON} and the settings already chosen;",
        f"the training time is the fastest of {FIT_REPEATS} fits.",
        "The decision time is the fastest of five timings of deciding all 200 plays.",
        "Times vary from run to run.",
        "",
        "| Inputs | Model | Training time, s | Time to decide the 200 plays, ms |",
        "|---|---|---|---|",
    ]
    for r in results:
        lines.append(
            f"| System {r['system']} | {KIND_NAMES[r['kind']]} | {r['train_s']:.2f} | {r['decide_ms']:.1f} |"
        )
    return "\n".join(lines) + "\n"


def write_choices(results, test, path=OUT_CSV):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(
            [
                "case_id",
                "game_id",
                "kind",
                "system",
                "model",
                "chosen",
                "best",
                "deficit_pp",
                "match",
            ]
        )
        for r in results:
            for c, p in zip(r["choices"], test):
                w.writerow(
                    [
                        p["id"],
                        p["game_id"],
                        p["kind"],
                        r["system"],
                        r["kind"],
                        c,
                        p["best"],
                        p["deficit"][c],
                        c == p["best"],
                    ]
                )


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--refresh-components",
        action="store_true",
        help="rerun nfl4th on the 2025 fourth downs (needs R and the internet)",
    )
    args = ap.parse_args()
    if "NFL_DATA" not in os.environ:
        sys.exit(
            "Set NFL_DATA to the data folder first, for example: export NFL_DATA=~/data/thea-nfl"
        )
    nfl_data = os.environ["NFL_DATA"]
    if args.refresh_components:
        parquet = Path(nfl_data) / "nfl4th" / f"pbp{TRAIN_SEASON}.parquet"
        bc.refresh_components(nfl_data, COMPONENTS_CSV, parquet=parquet)
        return
    train, counts = load_train(nfl_data)
    test = load_test()
    results = evaluate(train, test)
    OUT_MD.write_text(report(results, train, counts, test), encoding="utf-8")
    OUT_TIME.write_text(time_report(results, len(train)), encoding="utf-8")
    write_choices(results, test)
    print(f"wrote {OUT_MD}, {OUT_TIME} and {OUT_CSV}")


if __name__ == "__main__":
    main()
