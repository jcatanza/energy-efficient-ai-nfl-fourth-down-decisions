"""Count reasons that a model repeats on different plays, and write results/repeated_reasons.md.

A reason that appears unchanged on two different plays cannot respond to either play's facts.
Two counts per model, over its valid replies in every condition:

  exact            the same text, ignoring case and spacing;
  numbers masked   the same text once every number is replaced, which catches a template
                   reused with new numbers ("trails by 7" and "trails by 3" then match).

A reply counts when its text also appears on at least one other play. The same text on two
runs of one play does not count.

    python reasons/repeated.py                  # the 50 plays: results/repeated_reasons.md
    python reasons/repeated.py --plays 200      # the 200 plays: results/repeated_reasons_200.md
    python reasons/repeated.py --plays between  # results/repeated_reasons_between.md

The 200-play count reads the replies exactly as the 200-play scorer does
(scores_200/score_200.py, load_group), so Qwen 2.5 7B's replies come from the Colab file.

The between count has two tables: the 100 between plays alone, and all 300 plays, the 200 test
plays with the 100 between plays. Both use the usual order of the actions, the order every model
answered: the 200-play replies of load_group and the between replies of
real_mix/score_real_mix.py's BETWEEN_FILES["usual"]. They leave out the retired models
(run_trial.RETIRED), as every new check does (study log, Terms: retired models). In the
all-300 table a reason given on a test play and again on a between play counts as repeated.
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

import run_trial as rt  # noqa: E402
import score_trial as st  # noqa: E402

TRIALS = (STUDY / "results" / "trial.jsonl", STUDY / "results" / "trial_large.jsonl")
OUT_MD = STUDY / "results" / "repeated_reasons.md"
OUT_MD_200 = STUDY / "results" / "repeated_reasons_200.md"
OUT_MD_BETWEEN = STUDY / "results" / "repeated_reasons_between.md"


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


def by_model_of(records, retired=frozenset()):
    """model ID -> its valid replies, models sorted by ID, retired models left out."""
    out = {}
    for r in valid(records):
        if r["model_id"] not in retired:
            out.setdefault(r["model_id"], []).append(r)
    return dict(sorted(out.items()))


def table(by_model):
    lines = [
        "| Model | Valid replies | Exact repeats | Repeats with numbers masked |",
        "|---|---|---|---|",
    ]
    for m, rs in by_model.items():
        a, b = len(repeated(rs, exact)), len(repeated(rs, masked))
        lines.append(
            f"| {st.short(m)} | {len(rs)} | {a} ({100 * a / len(rs):.1f}%) "
            f"| {b} ({100 * b / len(rs):.1f}%) |"
        )
    return lines


def report(by_model, title="Reasons repeated on different plays"):
    lines = [
        f"# {title}",
        "",
        "A reply counts when its reason also appears on at least one other play, over the "
        'model\'s valid replies in every condition. "Numbers masked" replaces every number '
        "first, so a template reused with new numbers also counts.",
        "",
        *table(by_model),
    ]
    return "\n".join(lines) + "\n"


def report_between(records_200, records_between, retired=rt.RETIRED, names=None):
    """The page of the between count: the between plays alone, then all 300 plays."""
    left_out = sorted(names[m] if names else st.short(m) for m in retired)
    if len(left_out) > 1:
        left_out = [", ".join(left_out[:-1]) + " and " + left_out[-1]]
    retired_line = (
        f"The retired models ({left_out[0]}) are left out."
        if left_out
        else "No model is retired."
    )
    lines = [
        "# Reasons repeated on different plays: the between plays, and all 300 plays",
        "",
        "A reply counts when its reason also appears on at least one other play of the same "
        "table, over the model's valid replies in every condition, in the usual order of the "
        'actions. "Numbers masked" replaces every number first, so a template reused with new '
        "numbers also counts. In the table of all 300 plays, a reason given on a test play and "
        f"again on a between play counts as repeated. {retired_line}",
        "",
        "## The 100 between plays",
        "",
        *table(by_model_of(records_between, retired)),
        "",
        "## All 300 plays: the 200 test plays and the 100 between plays",
        "",
        *table(by_model_of(records_200 + records_between, retired)),
    ]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--plays", choices=("50", "200", "between"), default="50")
    args = ap.parse_args()
    if args.plays == "between":
        import score_200 as sc

        sys.path.insert(0, str(STUDY / "real_mix"))
        import score_real_mix as rm

        records_200 = [
            r for g in ("small", "reasoning", "large") for r in sc.load_group(g)
        ]
        records_between = [
            r
            for name in rm.BETWEEN_FILES["usual"]
            if (rm.RESULTS / name).exists()
            for r in st.load_latest(rm.RESULTS / name)
        ]
        OUT_MD_BETWEEN.write_text(
            report_between(records_200, records_between, names=sc.NAMES),
            encoding="utf-8",
        )
        print(f"wrote {OUT_MD_BETWEEN}")
        return
    if args.plays == "50":
        records, out, title = (
            [r for path in TRIALS for r in st.load_latest(path)],
            OUT_MD,
            "Reasons repeated on different plays",
        )
    else:
        import score_200 as sc

        records = [r for g in ("small", "reasoning", "large") for r in sc.load_group(g)]
        out, title = OUT_MD_200, "Reasons repeated on different plays: the 200 plays"
    out.write_text(report(by_model_of(records), title), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
