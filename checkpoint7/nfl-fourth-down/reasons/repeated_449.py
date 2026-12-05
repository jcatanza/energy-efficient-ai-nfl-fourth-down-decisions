"""Reasons repeated on different plays, all 449 plays: results/repeated_reasons_449.md.

A reason that appears unchanged on two different plays cannot respond to either play's facts.
This program applies repeated.py's two counts to the replies behind the paper's 54
model/condition configurations, valid replies only, in the usual order of the actions (the
order every model answered), over every condition the model answered:

  exact            the same text, ignoring case and spacing;
  numbers masked   the same text once every number is replaced, which catches a template
                   reused with new numbers.

A reply counts when its text also appears on at least one other play. The same text on two runs
of one play does not count. The program reads saved replies only and makes no model call.

    python reasons/repeated_449.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY / "equal_weights"))
sys.path.insert(0, str(HERE))

import plays449  # noqa: E402
import repeated as rp  # noqa: E402

ew, st = plays449.ew, plays449.st
OUT_MD = STUDY / "results" / "repeated_reasons_449.md"


def keep_rationale():
    """Make score_calls() carry each record's stated reason into its scored row; return the
    original, so that the caller can put it back."""
    original = st.score_calls

    def score_calls(records, key):
        rows = original(records, key)
        for row, rec in zip(rows, records, strict=True):
            row["rationale"] = rec.get("rationale") or ""
        return rows

    st.score_calls = score_calls
    return original


def usual_replies(sources):
    """{model: valid usual-order rows} over the conditions of the 54 model/condition configurations."""
    plan = [(m, [c for c, _ in ew.SMALL_CONDITIONS]) for m in ew.small_models()]
    plan += [(m, [c for c, _ in ew.LARGE_BASELINES]) for m in ew.LARGE_MODELS]
    out = {}
    for model, conds in plan:
        out[model] = [
            r
            for cond in conds
            for r in sources[cond]["usual"]
            if r["model_id"] == model
            and r["condition"] == cond
            and r["outcome"] == "ok"
        ]
    return out


def pct(k, n):
    return f"{k:,} ({100 * k / n:.1f}%)"


def page(by_model):
    lines = [
        "# Reasons repeated on different plays, all 449 plays",
        "",
        "Written by [`reasons/repeated_449.py`](../reasons/repeated_449.py); the method is in "
        "its docstring. Do not edit by hand. Valid replies in the usual order of the actions, "
        "every condition the model answered.",
        "",
        "| Model | Valid replies | Exact repeats | Repeats with numbers masked |",
        "|---|---|---|---|",
    ]
    for model, rows in by_model.items():
        n = len(rows)
        ex = len(rp.repeated(rows, rp.exact))
        ma = len(rp.repeated(rows, rp.masked))
        lines.append(f"| {ew.sc.NAMES[model]} | {n:,} | {pct(ex, n)} | {pct(ma, n)} |")
    return "\n".join(lines) + "\n"


def main():
    original = keep_rationale()
    try:
        _, _, sources = plays449.load_sources()
    finally:
        st.score_calls = original  # other scorers in the same process get plain rows
    OUT_MD.write_text(page(usual_replies(sources)), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
