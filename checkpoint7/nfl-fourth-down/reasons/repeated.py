"""Count reasons that a model repeats on different plays, and write results/repeated_reasons.md.

A reason that appears unchanged on two different plays cannot respond to either play's facts.
Two counts per model, over its valid replies in every condition:

  exact            the same text, ignoring case and spacing;
  numbers masked   the same text once every number is replaced, which catches a template
                   reused with new numbers ("trails by 7" and "trails by 3" then match).

A reply counts when its text also appears on at least one other play. The same text on two
runs of one play does not count.

    python reasons/repeated.py              # the 50 plays: results/repeated_reasons.md
    python reasons/repeated.py --plays 200  # the 200 plays: results/repeated_reasons_200.md

The 200-play count reads the replies exactly as the 200-play scorer does
(scores_200/score_200.py, load_group), so Qwen 2.5 7B's replies come from the Colab file.
"""

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "scores_200"))

import score_trial as st  # noqa: E402

TRIALS = (STUDY / "results" / "trial.jsonl", STUDY / "results" / "trial_large.jsonl")
OUT_MD = STUDY / "results" / "repeated_reasons.md"
OUT_MD_200 = STUDY / "results" / "repeated_reasons_200.md"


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


def report(by_model, title="Reasons repeated on different plays"):
    lines = [
        f"# {title}",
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
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--plays", type=int, choices=(50, 200), default=50)
    args = ap.parse_args()
    by_model = {}
    if args.plays == 50:
        records, out, title = (
            [r for path in TRIALS for r in st.load_latest(path)],
            OUT_MD,
            "Reasons repeated on different plays",
        )
    else:
        import score_200 as sc

        records = [r for g in ("small", "reasoning", "large") for r in sc.load_group(g)]
        out, title = OUT_MD_200, "Reasons repeated on different plays: the 200 plays"
    for r in valid(records):
        by_model.setdefault(r["model_id"], []).append(r)
    out.write_text(report(dict(sorted(by_model.items())), title), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
