"""Qwen 2.5 7B on two servers: OpenRouter, and vLLM on Colab.

OpenRouter stopped serving Qwen 2.5 7B on 10 November 2026, after it had answered part of the
1,800 calls on the 200 plays; the rest got HTTP 404. The Colab notebook (nfl_qwen_colab.ipynb)
sent all 1,800 calls to vLLM running the published weights, with the same prompts, temperature
(0.7) and seeds. This script scores the Colab replies, and asks whether the server alone
changes the decisions.

A seed does not give the same random draw on two servers, so a call's two replies are two
separate draws. Their agreement is therefore set beside the agreement between two runs (two
seeds) of one play on one server. Only calls with a valid reply on both servers are compared,
and the run-to-run agreement uses the same calls.

Each 95% range redraws whole games, as in ml_baseline/ml_baseline.py, because plays from one
game are alike.

    python colab/compare_servers.py        # writes results/qwen_servers.md
"""

import json
import math
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "ml_baseline"))

import score_trial as st  # noqa: E402
from ml_baseline import game_range  # noqa: E402

MODEL = "qwen/qwen-2.5-7b-instruct"
KEY_200 = STUDY / "cases_200" / "key.json"
COLAB = STUDY / "results" / "trial_200_qwen_colab.jsonl"
OPENROUTER = STUDY / "results" / "trial_200.jsonl"
OUT_MD = STUDY / "results" / "qwen_servers.md"
SYSTEMS = {"none": "B", "components": "C", "full": "D"}


def scored(path, key):
    """call (case, condition, seed) -> scored row, for every Qwen 2.5 7B call in the file."""
    recs = [r for r in st.load_latest(path) if r["model_id"] == MODEL]
    return {
        (r["case_id"], r["condition"], r["seed"]): r for r in st.score_calls(recs, key)
    }


def games_of(path=KEY_200):
    return {
        k["case_id"]: k["game_id"] for k in json.loads(Path(path).read_text())["cases"]
    }


def valid(rows):
    return {k: r for k, r in rows.items() if r["outcome"] == "ok"}


def mean_range(rows, games):
    """Mean given up over the rows, with the 95% range from redrawing games."""
    vals = [r["deficit_pp"] for r in rows]
    return game_range(vals, [games[r["case_id"]] for r in rows])


def same_share(pairs):
    pairs = list(pairs)
    return sum(a == b for a, b in pairs), len(pairs)


def run_pairs(calls, rows):
    """(chosen, chosen) for every two runs of one play and system, both in `calls`."""
    by_play = {}
    for case, cond, seed in calls:
        by_play.setdefault((case, cond), []).append(seed)
    for (case, cond), seeds in by_play.items():
        for s1, s2 in combinations(sorted(seeds), 2):
            yield rows[(case, cond, s1)]["chosen"], rows[(case, cond, s2)]["chosen"]


def frac(pair):
    n_same, n = pair
    return f"{n_same:,} of {n:,} ({100 * n_same / n:.0f}%)" if n else "-"


def f2(x):
    """Two decimals, without a minus sign on a value that rounds to zero."""
    text = st.f2(x)
    return text[1:] if text == "-0.00" else text


def rng(t):
    """A mean with its 95% range, or "no valid replies" when the mean is NaN (no data)."""
    if math.isnan(t[0]):
        return "no valid replies"
    return f"{f2(t[0])} ({f2(t[1])} to {f2(t[2])})"


def excludes_zero(t):
    return "yes" if t[1] > 0 or t[2] < 0 else "no"


def report(colab, router, games):
    vc, vr = valid(colab), valid(router)
    both = sorted(set(vc) & set(vr))
    lines = [
        "# Qwen 2.5 7B on two servers: OpenRouter and vLLM on Colab",
        "",
        "Written by `colab/compare_servers.py`; the method is in that script's opening comment.",
        "Win probability given up is in percentage points per reply; 0 means nfl4th's best action.",
        "Each 95% range redraws whole games 10,000 times.",
        "",
        "## Colab, all 200 plays",
        "",
        "| System | Valid replies | Given up (95% range) | Best action chosen |",
        "|---|---|---|---|",
    ]
    for cond, system in SYSTEMS.items():
        rows = [r for k, r in vc.items() if k[1] == cond]
        n_all = sum(k[1] == cond for k in colab)
        best = sum(r["match"] for r in rows) / len(rows)
        lines.append(
            f"| {system} | {len(rows):,} of {n_all:,} | {rng(mean_range(rows, games))} | {st.pc(best)} |"
        )
    lines += [
        "",
        "## The two servers on the same calls",
        "",
        f"OpenRouter gave a valid reply to {len(vr):,} of its {len(router):,} calls, and Colab to "
        f"{len(vc):,} of {len(colab):,}. Both gave one to {len(both):,} calls. The table compares "
        "those calls only.",
        "",
        "| System | Calls | Same decision on both servers | Same decision in two runs, Colab | Same decision in two runs, OpenRouter | Given up, Colab | Given up, OpenRouter | Colab minus OpenRouter (95% range) | Range excludes zero |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for cond, system in [*SYSTEMS.items(), (None, "All")]:
        calls = [k for k in both if cond is None or k[1] == cond]
        cross = same_share((vc[k]["chosen"], vr[k]["chosen"]) for k in calls)
        within_c = same_share(run_pairs(calls, vc))
        within_r = same_share(run_pairs(calls, vr))
        gc = mean_range([vc[k] for k in calls], games)
        gr = mean_range([vr[k] for k in calls], games)
        diff = game_range(
            [vc[k]["deficit_pp"] - vr[k]["deficit_pp"] for k in calls],
            [games[k[0]] for k in calls],
        )
        lines.append(
            f"| {system} | {len(calls):,} | {frac(cross)} | {frac(within_c)} | {frac(within_r)} "
            f"| {st.f2(gc[0])} | {st.f2(gr[0])} | {rng(diff)} | {excludes_zero(diff)} |"
        )
    lines += [
        "",
        "A difference whose 95% range includes zero is not distinguishable from no difference on "
        "these plays. The table makes four comparisons, and the ranges do not allow for that: with "
        "several ranges, one may exclude zero by chance.",
        "",
    ]
    return "\n".join(lines)


def main():
    key = st.load_key(KEY_200)
    colab, router = scored(COLAB, key), scored(OPENROUTER, key)
    OUT_MD.write_text(report(colab, router, games_of()), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
