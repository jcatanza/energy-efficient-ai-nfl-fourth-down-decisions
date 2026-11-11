"""Score the NFL fourth-down trial and test the differences against chance.

Reads results/trial.jsonl (from run_trial.py) and cases/key.json (the answer key) and writes
results/scores.md and results/scored_calls.csv.

The scores follow the "Scores" section of the scope:

    win probability given up  the best action's probability of winning minus the chosen action's,
                              in percentage points; 0 means the model chose the best action
                              (the code calls it the deficit: deficit_pp in scored_calls.csv)
    best-action share         the share of replies that name the reference model's best action

The key is the published estimates. Both scores measure agreement with the reference model,
not correctness.

An invalid reply (any outcome except "ok") has no chosen action, so it gives up nothing we can score. The main
tables average over valid replies and show how many replies were valid. A second table counts
each invalid reply as the worst offered action, so a model cannot look better by failing to answer.

Tests against chance. A play is one sample, and the three seeds of a play are not independent, so
the tests work on one number per play: the win probability the model gave up, averaged over its valid replies. Two kinds:

    A  paired, between two conditions of one model: a sign-flip permutation test on the 50
       per-play differences (see CONDITION_NAMES for the three conditions)
    B  paired, one condition of one model against a random pick among the offered actions:
       the same test against what a random pick gives up on each play

A sign-flip test asks: if the condition made no difference, each play's difference could as
likely have had the opposite sign. It flips the signs at random 20,000 times and counts how
often the mean difference is as large as the observed one. The p-value is that share (two-sided).
Each family of tests (21 of them) also gets a Holm-adjusted p-value, which allows for running
many tests at once. A bootstrap interval comes from resampling the plays 10,000 times.

    python score_trial.py                     # write the two files in results/
"""

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results" / "trial.jsonl"
KEY = HERE / "cases" / "key.json"
OUT_DIR = HERE / "results"
CONDITIONS = ("none", "components", "full")
TEST_SEED = (
    20261110  # seeds the random sign flips and resamples; unrelated to a model's seed
)
N_FLIPS = 20000
N_BOOT = 10000
# Parameters in billions, from the oil work's model list (checkpoint3/multi_model_runner.py).
SIZE_B = {
    "meta-llama/llama-3.2-1b-instruct": 1.24,
    "meta-llama/llama-3.2-3b-instruct": 3.21,
    "google/gemma-3-4b-it": 4.30,
    "qwen/qwen-2.5-7b-instruct": 7.6,
    "meta-llama/llama-3.1-8b-instruct": 8.0,
    "cohere/command-r7b-12-2024": 8.0,
    "mistralai/ministral-8b-2512": 8.8,
}
CRITICAL_VALUE_PP = (
    1.0  # set arbitrarily; a model is reliable if it gives up less, on average
)
# The code keeps the short keys none, components and full; the tables print these names.
CONDITION_NAMES = {
    "none": "Game situation only",
    "components": "Game situation plus actions' success probabilities",
    "full": "Game situation plus actions' win probabilities",
}


# ---------------------------------------------------------------- the scores


def load_key(path=KEY):
    """case_id -> best action, kind, deficit in points for each offered action, coach's choice."""
    out = {}
    for k in json.loads(Path(path).read_text(encoding="utf-8"))["cases"]:
        wp = k["win_probability"]
        best = max(wp, key=wp.get)
        out[k["case_id"]] = {
            "best": best,
            "kind": k["kind"],
            "deficit": {a: round((wp[best] - v) * 100, 6) for a, v in wp.items()},
            "coach": k["coach_action"],
        }
    return out


def load_latest(path=RESULTS):
    """One record per call: the last one written (a repeated call leaves its failed record)."""
    latest = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            latest[(r["model_id"], r["case_id"], r["condition"], r["seed"])] = r
    return list(latest.values())


def score_calls(records, key):
    """One row per call: deficit and match for a valid reply, None for an invalid one."""
    rows = []
    for r in records:
        k = key[r["case_id"]]
        valid = r["outcome"] == "ok"
        chosen = r.get("recommended_action") if valid else None
        if valid and chosen not in k["deficit"]:
            raise ValueError(
                f"{r['case_id']}: {chosen!r} passed the reply check but is not offered"
            )
        rows.append(
            {
                "model_id": r["model_id"],
                "case_id": r["case_id"],
                "condition": r["condition"],
                "seed": r["seed"],
                "kind": k["kind"],
                "outcome": r["outcome"],
                "chosen": chosen,
                "best": k["best"],
                "deficit_pp": k["deficit"][chosen] if valid else None,
                "worst_pp": max(k["deficit"].values()),
                "match": (chosen == k["best"]) if valid else None,
            }
        )
    return rows


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None


def summarize(rows, kind=None):
    """Mean deficit and best-action share over the valid replies, and the counts."""
    rows = [r for r in rows if kind is None or r["kind"] == kind]
    valid = [r for r in rows if r["outcome"] == "ok"]
    return {
        "calls": len(rows),
        "valid": len(valid),
        "deficit": mean(r["deficit_pp"] for r in valid),
        "deficit_invalid_worst": mean(
            r["deficit_pp"] if r["outcome"] == "ok" else r["worst_pp"] for r in rows
        ),
        "best_share": mean(1.0 if r["match"] else 0.0 for r in valid),
        "best_share_invalid_wrong": mean(1.0 if r["match"] else 0.0 for r in rows),
    }


def fixed_strategies(key):
    """Average deficit over the plays for strategies that ignore the situation."""

    def avg(fn, kind=None):
        vals = [
            fn(k)
            for k in key.values()
            if (kind is None or k["kind"] == kind) and fn(k) is not None
        ]
        return (mean(vals), len(vals))

    def always(action):
        return lambda k: k["deficit"].get(action)

    return {
        "Random pick among the offered actions": lambda kind: avg(
            lambda k: mean(k["deficit"].values()), kind
        ),
        "Always try for a first down": lambda kind: avg(
            always("try_for_first_down"), kind
        ),
        "Always kick the field goal": lambda kind: avg(always("field_goal"), kind),
        "Always punt (plays offering a punt)": lambda kind: avg(always("punt"), kind),
        "Coach's real choice (plays where it was an offered action)": lambda kind: avg(
            lambda k: k["deficit"].get(k["coach"]), kind
        ),
    }


# ---------------------------------------------------------------- tests against chance


def per_case_means(rows):
    """(model, condition) -> {case_id: mean deficit over the valid replies}."""
    acc = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["outcome"] == "ok":
            acc[(r["model_id"], r["condition"])][r["case_id"]].append(r["deficit_pp"])
    return {k: {c: mean(v) for c, v in d.items()} for k, d in acc.items()}


def paired_test(a, b, seed=TEST_SEED, n_flips=N_FLIPS, n_boot=N_BOOT):
    """Compare per-play values a and b (dicts by case_id) on the plays both have.

    Returns n, the mean of a minus b, a 95% bootstrap interval for it, and the two-sided
    sign-flip p-value.
    """
    import numpy as np

    cases = sorted(set(a) & set(b))
    d = np.array([a[c] - b[c] for c in cases], dtype=float)
    n = len(d)
    if n == 0:
        return {"n": 0, "diff": None, "lo": None, "hi": None, "p": None}
    rng = np.random.default_rng(seed)
    obs = abs(d.mean())
    signs = rng.choice((-1.0, 1.0), size=(n_flips, n))
    flipped = np.abs((signs * d).mean(axis=1))
    p = (int((flipped >= obs - 1e-12).sum()) + 1) / (n_flips + 1)
    boot = d[rng.integers(0, n, size=(n_boot, n))].mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"n": n, "diff": float(d.mean()), "lo": float(lo), "hi": float(hi), "p": p}


def holm(pvalues):
    """Holm's adjustment: sort the p-values, scale the smallest by m, the next by m-1, and so on.

    A missing p-value (None or NaN: a test with no data) stays NaN and does not count toward m.
    """
    real = [i for i, p in enumerate(pvalues) if p is not None and not math.isnan(p)]
    order = sorted(real, key=lambda i: pvalues[i])
    adjusted, running = [float("nan")] * len(pvalues), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(real) - rank) * pvalues[i]))
        adjusted[i] = running
    return adjusted


def run_families(rows, key, models, cases_subset):
    """Family A (conditions of one model) and family B (against a random pick)."""
    means = per_case_means(rows)

    def keep(d):
        return {c: v for c, v in d.items() if c in cases_subset}

    random_pick = {c: mean(key[c]["deficit"].values()) for c in cases_subset}
    fam_a, fam_b = [], []
    for m in models:
        for x, y in (("components", "none"), ("full", "none"), ("full", "components")):
            t = paired_test(keep(means.get((m, x), {})), keep(means.get((m, y), {})))
            fam_a.append({"model": m, "left": x, "right": y, **t})
        for cond in CONDITIONS:
            t = paired_test(keep(means.get((m, cond), {})), random_pick)
            fam_b.append({"model": m, "left": cond, "right": "random pick", **t})
    for fam in (fam_a, fam_b):
        ok = [i for i, t in enumerate(fam) if t["p"] is not None]
        adj = holm([fam[i]["p"] for i in ok])
        for i, p in zip(ok, adj):
            fam[i]["p_holm"] = p
    return fam_a, fam_b


# ---------------------------------------------------------------- the report


def f2(x):
    return "-" if x is None else f"{x:.2f}"


def pc(x):
    return "-" if x is None else f"{100 * x:.0f}%"


def pv(p):
    return "-" if p is None else ("<0.001" if p < 0.001 else f"{p:.3f}")


def short(model_id):
    return model_id.split("/")[1]


def models_by_size(rows):
    # Two models share 8.0B, so the name breaks the tie; a set alone has no fixed order.
    return sorted({r["model_id"] for r in rows}, key=lambda m: (SIZE_B.get(m, 99), m))


def report(rows, key):
    models = models_by_size(rows)
    by = defaultdict(list)
    for r in rows:
        by[(r["model_id"], r["condition"])].append(r)
    n_cases = len(key)
    n_clear = sum(1 for k in key.values() if k["kind"] == "clear")
    out = []
    w = out.append
    w("# Scores of the NFL fourth-down trial\n")
    w(
        f"Source: `results/trial.jsonl`, {len(rows)} calls on {n_cases} plays ({n_clear} clear, "
        f"{n_cases - n_clear} close), scored against `cases/key.json`. Every figure is the "
        "win probability given up, in percentage points; lower is better. Both scores measure agreement "
        "with the reference model, not correctness.\n"
    )

    w("## Table 1. Scores for each model and condition\n")
    w(
        'Win probability given up and best-action share use valid replies only. "Best action" is the share of valid '
        'replies that name the reference model\'s best action. "Valid" counts the calls with a '
        "valid reply out of 150 (50 plays × 3 seeds).\n"
    )
    w(
        "| Model | Size (B) | Condition | Given up, all plays | Given up, clear | Given up, close | Best action | Valid |"
    )
    w("|---|---|---|---|---|---|---|---|")
    for m in models:
        for c in CONDITIONS:
            rs = by[(m, c)]
            s, sc, so = summarize(rs), summarize(rs, "clear"), summarize(rs, "close")
            w(
                f"| {short(m)} | {SIZE_B.get(m, '?')} | {CONDITION_NAMES[c]} | {f2(s['deficit'])} | {f2(sc['deficit'])} "
                f"| {f2(so['deficit'])} | {pc(s['best_share'])} | {s['valid']}/{s['calls']} |"
            )

    w("\n## Table 2. Fixed strategies on the same plays\n")
    w(
        "| Strategy | Given up, all plays | Given up, clear plays | Plays used (all / clear) |"
    )
    w("|---|---|---|---|")
    for name, fn in fixed_strategies(key).items():
        (a, na), (c, nc) = fn(None), fn("clear")
        w(f"| {name} | {f2(a)} | {f2(c)} | {na} / {nc} |")

    w("\n## Table 3. Invalid replies counted as the worst offered action\n")
    w(
        "Only models with an invalid reply are listed. The invalid reply counts as the offered "
        "action that gives up the most and as a miss for the best-action share.\n"
    )
    w(
        "| Model | Condition | Invalid calls | Given up (valid only) | Given up (invalid = worst) | Best action (valid only) | Best action (invalid = miss) |"
    )
    w("|---|---|---|---|---|---|---|")
    for m in models:
        for c in CONDITIONS:
            s = summarize(by[(m, c)])
            if s["valid"] < s["calls"]:
                w(
                    f"| {short(m)} | {CONDITION_NAMES[c]} | {s['calls'] - s['valid']} | {f2(s['deficit'])} "
                    f"| {f2(s['deficit_invalid_worst'])} | {pc(s['best_share'])} "
                    f"| {pc(s['best_share_invalid_wrong'])} |"
                )

    w(
        "\n## Table 4. Reliable models: those that give up less than the critical value\n"
    )
    w(
        f"The critical value is {CRITICAL_VALUE_PP:.1f} percentage point, set arbitrarily; the "
        "real value is an open question. A model is listed if the win probability it gives up, "
        "averaged over all 50 plays, is smaller than the critical value.\n"
    )
    w("| Condition | Reliable models (smallest first) |")
    w("|---|---|")
    for c in CONDITIONS:
        under = [
            short(m)
            for m in models
            if (summarize(by[(m, c)])["deficit"] or 99) < CRITICAL_VALUE_PP
        ]
        w(f"| {CONDITION_NAMES[c]} | {', '.join(under) if under else 'no model'} |")

    all_cases = set(key)
    clear_cases = {c for c, k in key.items() if k["kind"] == "clear"}
    for title, subset in (
        ("all 50 plays", all_cases),
        (f"the {n_clear} clear plays", clear_cases),
    ):
        fam_a, fam_b = run_families(rows, key, models, subset)
        w(f"\n## Tests A, {title}: one condition against another, same model\n")
        w(
            "Difference = the win probability given up in the left condition minus the right one, "
            "over the plays; negative means the model gives up less in the left condition. p is the sign-flip p-value, "
            "Holm is the same p-value adjusted for the 21 tests of this table. The tests use valid "
            "replies only, so a model with many invalid replies (see Table 3) is tested on the plays it answered.\n"
        )
        w("| Model | Left | Right | Plays | Difference | 95% interval | p | Holm |")
        w("|---|---|---|---|---|---|---|---|")
        for t in fam_a:
            w(
                f"| {short(t['model'])} | {CONDITION_NAMES[t['left']]} | {CONDITION_NAMES[t['right']]} | {t['n']} | {f2(t['diff'])} "
                f"| {f2(t['lo'])} to {f2(t['hi'])} | {pv(t['p'])} | {pv(t.get('p_holm'))} |"
            )
        w(f"\n## Tests B, {title}: each model and condition against a random pick\n")
        w(
            "Difference = the win probability the model gives up minus what a random pick among "
            "the offered actions gives up; negative means the model beats a random pick.\n"
        )
        w("| Model | Condition | Plays | Difference | 95% interval | p | Holm |")
        w("|---|---|---|---|---|---|---|")
        for t in fam_b:
            w(
                f"| {short(t['model'])} | {CONDITION_NAMES[t['left']]} | {t['n']} | {f2(t['diff'])} "
                f"| {f2(t['lo'])} to {f2(t['hi'])} | {pv(t['p'])} | {pv(t.get('p_holm'))} |"
            )
    return "\n".join(out) + "\n"


def write_calls_csv(rows, path):
    fields = list(rows[0])
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--results", default=str(RESULTS))
    ap.add_argument("--key", default=str(KEY))
    ap.add_argument("--out-dir", default=str(OUT_DIR))
    args = ap.parse_args()
    key = load_key(args.key)
    rows = score_calls(load_latest(args.results), key)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "scores.md").write_text(report(rows, key), encoding="utf-8")
    write_calls_csv(rows, out / "scored_calls.csv")
    print(
        f"scored {len(rows)} calls; wrote {out / 'scores.md'} and {out / 'scored_calls.csv'}"
    )


if __name__ == "__main__":
    main()
