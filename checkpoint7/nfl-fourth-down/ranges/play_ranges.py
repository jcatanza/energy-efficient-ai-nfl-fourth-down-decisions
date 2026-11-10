"""95% ranges for the averages in Tables 1 and 2, by resampling whole plays; written to
results/play_ranges.md.

For one model and condition, the average win probability given up is the mean over its valid
replies (the Table 1 figure). To see how much that average depends on which 50 plays we drew:

  1. draw 50 plays at random from the 50, with replacement;
  2. take all the model's valid replies on the drawn plays (a play drawn twice counts twice)
     and average them;
  3. repeat 10,000 times; the middle 95% of those averages is the range.

The three runs of one play stay together, because they are not independent. The same is done
for the share of valid replies that chose the best action.

    python ranges/play_ranges.py
"""

import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))

import score_trial as st  # noqa: E402

TRIALS = (STUDY / "results" / "trial.jsonl", STUDY / "results" / "trial_large.jsonl")
OUT_MD = STUDY / "results" / "play_ranges.md"
N_BOOT = 10000
SEED = 20261110  # seeds the resampling; unrelated to a model's seed


def by_play(rows):
    """case_id -> (sum given up, sum best matches, valid replies) over valid replies."""
    acc = defaultdict(lambda: [0.0, 0.0, 0])
    for r in rows:
        if r["outcome"] == "ok":
            a = acc[r["case_id"]]
            a[0] += r["deficit_pp"]
            a[1] += 1.0 if r["match"] else 0.0
            a[2] += 1
    return acc


def play_range(rows, plays, n_boot=N_BOOT, seed=SEED):
    """Point estimates and 95% ranges for the mean given up and the best-action share.

    `plays` is every play of the study, so a play with no valid reply can still be drawn and
    adds nothing. Returns None when the rows hold no valid reply.
    """
    import numpy as np

    acc = by_play(rows)
    sums = np.array([acc[c][0] if c in acc else 0.0 for c in plays])
    best = np.array([acc[c][1] if c in acc else 0.0 for c in plays])
    counts = np.array([acc[c][2] if c in acc else 0 for c in plays], dtype=float)
    if counts.sum() == 0:
        return None
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(plays), size=(n_boot, len(plays)))
    n = counts[idx].sum(axis=1)
    ok = n > 0
    given = sums[idx].sum(axis=1)[ok] / n[ok]
    share = best[idx].sum(axis=1)[ok] / n[ok]
    lo_g, hi_g = np.percentile(given, [2.5, 97.5])
    lo_s, hi_s = np.percentile(share, [2.5, 97.5])
    return {
        "given": float(sums.sum() / counts.sum()),
        "given_lo": float(lo_g),
        "given_hi": float(hi_g),
        "share": float(best.sum() / counts.sum()),
        "share_lo": float(lo_s),
        "share_hi": float(hi_s),
    }


def report(results):
    lines = [
        "# 95% ranges by resampling whole plays",
        "",
        "Each range is the middle 95% of 10,000 averages, each over the valid replies on 50 "
        "plays drawn at random, with replacement, from the 50. The three runs of a play stay "
        "together. Given up is in percentage points of win probability.",
        "",
        "| Model | Condition | Given up | 95% range | Best action chosen | 95% range |",
        "|---|---|---|---|---|---|",
    ]
    for (m, cond), r in results.items():
        lines.append(
            f"| {st.short(m)} | {st.CONDITION_NAMES[cond]} | {st.f2(r['given'])} "
            f"| {st.f2(r['given_lo'])} to {st.f2(r['given_hi'])} | {st.pc(r['share'])} "
            f"| {st.pc(r['share_lo'])} to {st.pc(r['share_hi'])} |"
        )
    return "\n".join(lines) + "\n"


def main():
    key = st.load_key()
    plays = sorted(key)
    results = {}
    for path in TRIALS:
        rows = st.score_calls(st.load_latest(path), key)
        models = (
            st.models_by_size(rows)
            if path == TRIALS[0]
            else sorted({r["model_id"] for r in rows})
        )
        for m in models:
            for cond in st.CONDITIONS:
                mine = [
                    r for r in rows if r["model_id"] == m and r["condition"] == cond
                ]
                r = play_range(mine, plays)
                if r is not None:
                    results[(m, cond)] = r
    OUT_MD.write_text(report(results), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
