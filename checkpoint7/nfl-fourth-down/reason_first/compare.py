"""Does asking for the reason before the action change the decisions?

The main trial's prompts asked for {"recommended_action": ..., "rationale": ...}; the reason-first
trial asked for {"rationale": ..., "recommended_action": ...} and changed nothing else (see
cases/make_reason_first.py). Each reason-first call matches one main-trial call: the same model,
play, condition and seed. This script pairs them and reports, per model:

  1. how many pairs have a valid reply in both trials;
  2. how many of those pairs chose a different action;
  3. as a baseline, how often two seeds of the main trial chose different actions with the
     same prompt, which is the change sampling alone causes;
  4. the mean win probability given up, in percentage points, in each trial, and the mean
     difference (reason-first minus action-first) with a 95% range;
  5. whether the reply really put the reason first (the order of the two fields in the raw text).

The 95% range is the mean difference plus or minus 1.96 standard errors, treating pairs as
independent. Pairs share plays, so the range is somewhat too narrow.

    python reason_first/compare.py
"""

import json
import math
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "judge"))

import judge_reasons as jr  # noqa: E402
import score_trial as st  # noqa: E402
from score_judge import MODEL_NAMES  # noqa: E402

MAIN = STUDY / "results" / "trial.jsonl"
REASON_FIRST = STUDY / "results" / "trial_reason_first.jsonl"
OUT_MD = STUDY / "results" / "reason_first_scores.md"


def scored(path, key):
    """reply key -> (action, win probability given up), for the valid replies in a trial."""
    return {
        jr.reply_key(r): (r["chosen"], r["deficit_pp"])
        for r in st.score_calls(jr.valid_replies(str(path)), key)
    }


def reason_first_share(path):
    """(replies whose raw text puts "rationale" before "recommended_action", valid replies)."""
    first = total = 0
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r.get("outcome") != "ok":
            continue
        raw = r.get("raw_output") or ""
        i, j = raw.find('"rationale"'), raw.find('"recommended_action"')
        total += 1
        first += 0 <= i < j
    return first, total


def seed_change(path, model):
    """(pairs, differing): among valid replies of one trial with the same model, play and
    condition, how many pairs of seeds chose different actions. This is how often the action
    changes from sampling alone, with the prompt unchanged (temperature 0.7)."""
    groups = defaultdict(list)
    for r in jr.valid_replies(str(path)):
        if model is None or r["model_id"] == model:
            groups[(r["model_id"], r["case_id"], r["condition"])].append(
                r["recommended_action"]
            )
    pairs = differ = 0
    for acts in groups.values():
        for i, a in enumerate(acts):
            for b in acts[i + 1 :]:
                pairs += 1
                differ += a != b
    return pairs, differ


def mean_range(xs):
    """(mean, low, high): the mean and a 95% normal range."""
    n = len(xs)
    if n == 0:
        return None
    m = sum(xs) / n
    if n < 2:
        return m, m, m
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    half = 1.96 * sd / math.sqrt(n)
    return m, m - half, m + half


def by_model(main, rf, model):
    keys = [k for k in rf if k in main and (model is None or k[0] == model)]
    changed = sum(main[k][0] != rf[k][0] for k in keys)
    a = [main[k][1] for k in keys]
    b = [rf[k][1] for k in keys]
    return keys, changed, a, b


def report(main, rf, order, noise=None):
    lines = []
    w = lines.append
    w(
        "# Reason first: does asking for the reason before the action change the decisions?"
    )
    w("")
    w(
        "The reason-first trial repeats every call of the main trial with one change: the reply "
        "form asks for the rationale before the recommended action. Each row pairs the two "
        'replies of the same model, play, condition and seed, when both are valid. "Given up" '
        "is the mean win probability given up, in percentage points. The difference is "
        "reason-first minus action-first, so a negative difference means better decisions with "
        "the reason first. The 95% range treats pairs as independent; pairs share plays, so it "
        "is somewhat too narrow."
    )
    w("")
    first, total = order
    w(
        f"{first} of {total} valid reason-first replies put the rationale first in their raw "
        "text."
    )
    w("")
    w(
        '"Seed to seed" is the baseline: among replies of the main trial with the same model, '
        "play and condition, the share of seed pairs that chose different actions. The trial "
        "samples at temperature 0.7, so the action changes this often with the prompt unchanged. "
        "The baseline compares different seeds, while each pair above shares one seed; if the "
        "hosts honor seeds, the baseline overstates the change sampling alone causes in a pair."
    )
    w("")
    w(
        "| Model | Pairs | Different action | Seed to seed | Given up, action first "
        "| Given up, reason first | Difference | 95% range |"
    )
    w("|---|---|---|---|---|---|---|---|")
    for m, name in (*MODEL_NAMES.items(), (None, "All seven")):
        keys, changed, a, b = by_model(main, rf, m)
        base = "-"
        if noise is not None:
            pairs, differ = noise(m)
            base = f"{100 * differ / pairs:.0f}%" if pairs else "-"
        if not keys:
            w(f"| {name} | 0 | - | {base} | - | - | - | - |")
            continue
        d = mean_range([y - x for x, y in zip(a, b)])
        w(
            f"| {name} | {len(keys)} | {changed} ({100 * changed / len(keys):.0f}%) | {base} "
            f"| {sum(a) / len(a):.2f} | {sum(b) / len(b):.2f} | {d[0]:+.2f} "
            f"| {d[1]:+.2f} to {d[2]:+.2f} |"
        )
    return "\n".join(lines) + "\n"


def main():
    key = st.load_key()
    main_scores, rf_scores = scored(MAIN, key), scored(REASON_FIRST, key)
    OUT_MD.write_text(
        report(
            main_scores,
            rf_scores,
            reason_first_share(REASON_FIRST),
            lambda m: seed_change(MAIN, m),
        ),
        encoding="utf-8",
    )
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
