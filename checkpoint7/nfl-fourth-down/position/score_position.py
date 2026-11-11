"""Score the position test: does system D's lean follow the action or its place in the list?

The six small non-reasoning models that OpenRouter still serves answered system D twice on the
200 plays: once with the actions in the usual order, trying for a first down first
(results/trial_200.jsonl), and once in reverse order, trying for a first down last
(results/trial_200_position.jsonl, prompts from position/make_reordered.py). Qwen 2.5 7B is
left out, because OpenRouter no longer serves it.

The reading rule was fixed before the results were seen. A miss is a valid reply that does not
pick nfl4th's best action. If the lean follows the place in the list, the misses in the reversed
prompts mostly pick the action now listed first: the punt on a three-action play, the field
goal on a two-action play. If the lean follows the action, they still mostly try for a first
down.

    python position/score_position.py     # writes results/position_scores.md
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "scores_200"))

import score_200 as sc  # noqa: E402
import score_trial as st  # noqa: E402

ORIGINAL = STUDY / "results" / "trial_200.jsonl"
REORDERED = STUDY / "results" / "trial_200_position.jsonl"
CASES = HERE / "cases_reordered.json"
OUT_MD = STUDY / "results" / "position_scores.md"
MODELS = [m for m in sc.SMALL if m != sc.QWEN]


def first_listed(path):
    """case_id -> the action listed first in that case file."""
    return {
        c["case_id"]: c["actions"][0]
        for c in json.loads(Path(path).read_text(encoding="utf-8"))["cases"]
    }


def rows_of(path, key):
    recs = [
        r
        for r in st.load_latest(path)
        if r["model_id"] in MODELS and r["condition"] == "full"
    ]
    return st.score_calls(recs, key)


def summary(rows, first):
    ok = [r for r in rows if r["outcome"] == "ok"]
    miss = [r for r in ok if not r["match"]]
    return {
        "valid": len(ok),
        "calls": len(rows),
        "miss": len(miss),
        "miss_try": sum(r["chosen"] == sc.TRY for r in miss),
        "miss_first": sum(r["chosen"] == first[r["case_id"]] for r in miss),
        "given": st.mean([r["deficit_pp"] for r in ok]),
    }


def pct(a, b):
    return f"{a:,} of {b:,} ({100 * a / b:.0f}%)" if b else "-"


def report(orig, reord, games, first_o, first_r):
    lines = [
        "# Position test: system D with the actions in reverse order",
        "",
        "Written by `position/score_position.py`; the method and the reading rule are in that "
        "script's opening comment. Given up is in percentage points per valid reply.",
        "",
        "| Model | Order | Valid replies | Misses | Misses that try for a first down | Misses that pick the first-listed action | Given up |",
        "|---|---|---|---|---|---|---|",
    ]
    for m in [*MODELS, None]:
        for label, rows, first in (
            ("usual", orig, first_o),
            ("reversed", reord, first_r),
        ):
            rs = [r for r in rows if m is None or r["model_id"] == m]
            s = summary(rs, first)
            name = "All six" if m is None else sc.NAMES[m]
            lines.append(
                f"| {name} | {label} | {s['valid']:,} of {s['calls']:,} | {s['miss']:,} "
                f"| {pct(s['miss_try'], s['miss'])} | {pct(s['miss_first'], s['miss'])} | {sc.f2(s['given'])} |"
            )
    n, diff = sc.paired_difference(reord, orig, games)
    lines += [
        "",
        "In the usual order the first-listed action is trying for a first down, so the two "
        "middle columns count the same replies there.",
        "",
        f"Reversed minus usual, all six models, paired by play over {n} plays: "
        f"{sc.rng(diff)} percentage points (95% range redrawing games).",
        "",
    ]
    return "\n".join(lines)


def main():
    key = st.load_key(sc.KEY_200)
    games = sc.games_of()
    orig, reord = rows_of(ORIGINAL, key), rows_of(REORDERED, key)
    first_o = first_listed(sc.STUDY / "cases_200" / "cases.json")
    first_r = first_listed(CASES)
    OUT_MD.write_text(report(orig, reord, games, first_o, first_r), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
