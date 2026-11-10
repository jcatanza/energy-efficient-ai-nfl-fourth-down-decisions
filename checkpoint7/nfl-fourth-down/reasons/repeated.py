"""Count reasons that a model repeats on different plays, and write results/repeated_reasons.md.

A reason that appears unchanged on two different plays cannot respond to either play's facts.
Two counts per model, over its valid replies in every condition:

  exact            the same text, ignoring case and spacing;
  numbers masked   the same text once every number is replaced, which catches a template
                   reused with new numbers ("trails by 7" and "trails by 3" then match).

A reply counts when its text also appears on at least one other play. The same text on two
runs of one play does not count.

    python reasons/repeated.py
"""

import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))

import score_trial as st  # noqa: E402

TRIALS = (STUDY / "results" / "trial.jsonl", STUDY / "results" / "trial_large.jsonl")
OUT_MD = STUDY / "results" / "repeated_reasons.md"


def exact(text):
    return re.sub(r"\s+", " ", text.strip().lower())


def masked(text):
    return re.sub(r"\d+(?:\.\d+)?", "#", exact(text))


def repeated(replies, form):
    """Replies whose text, under `form`, also appears on another play."""
    plays = defaultdict(set)
    for r in replies:
        plays[form(r["rationale"])].add(r["case_id"])
    return [r for r in replies if len(plays[form(r["rationale"])]) > 1]


def valid(records):
    return [r for r in records if r["outcome"] == "ok" and r.get("rationale")]


def report(by_model):
    lines = [
        "# Reasons repeated on different plays",
        "",
        "A reply counts when its reason also appears on at least one other play, over the "
        'model\'s valid replies in every condition. "Numbers masked" replaces every number '
        "first, so a template reused with new numbers also counts.",
        "",
        "| Model | Valid replies | Exact repeats | Repeats with numbers masked |",
        "|---|---|---|---|",
    ]
    for m, rs in by_model.items():
        a, b = len(repeated(rs, exact)), len(repeated(rs, masked))
        lines.append(
            f"| {st.short(m)} | {len(rs)} | {a} ({100 * a / len(rs):.1f}%) "
            f"| {b} ({100 * b / len(rs):.1f}%) |"
        )
    return "\n".join(lines) + "\n"


def main():
    by_model = {}
    for path in TRIALS:
        for r in valid(st.load_latest(path)):
            by_model.setdefault(r["model_id"], []).append(r)
    OUT_MD.write_text(report(dict(sorted(by_model.items()))), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
