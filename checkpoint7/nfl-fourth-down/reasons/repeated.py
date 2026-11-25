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


SYSTEM_ORDER = ("B", "C", "D", "G", "G without labels", "B+H", "C+H", "E", "F")


def by_system_table(records, system_of, retired=frozenset()):
    """One row per model, one column per system: the exact and masked repeats within that
    system's valid replies alone, as "exact / masked of valid replies"."""
    cells = {}
    for m, rs in by_model_of(records, retired).items():
        for r in rs:
            cells.setdefault(m, {}).setdefault(system_of(m, r["condition"]), []).append(r)
    unknown = {s for row in cells.values() for s in row} - set(SYSTEM_ORDER)
    if unknown:
        raise ValueError(f"systems with no column: {sorted(unknown)}")
    systems = [s for s in SYSTEM_ORDER if any(s in row for row in cells.values())]
    lines = [
        "| Model | " + " | ".join(systems) + " |",
        "|---|" + "---|" * len(systems),
    ]
    for m, row in cells.items():
        out = []
        for s in systems:
            rs = row.get(s)
            out.append(
                f"{len(repeated(rs, exact))} / {len(repeated(rs, masked))} of {len(rs)}"
                if rs
                else "-"
            )
        lines.append(f"| {st.short(m)} | " + " | ".join(out) + " |")
    return lines


def report_between(
    records_200, records_between, retired=rt.RETIRED, names=None, system_of=None, extra=()
):
    """The page of the between count: the between plays alone, then all 300 plays, and, given
    system_of, all 300 plays again with each system counted on its own.

    extra holds replies that count only in that last table: G without its two risk labels, so
    the two pooled tables keep the figures the paper quotes (25 November 2026; study
    log entry 72)."""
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
        "actions. Every condition includes system G and the two heuristics trials"
        + (", but G without its two risk labels counts only in the last table. " if extra else ". ")
        +         '"Numbers masked" replaces every number first, so a template reused with new '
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
    if system_of is not None:
        lines += [
            "",
            "## All 300 plays, each system on its own",
            "",
            "Each cell counts one system's valid replies alone: the exact repeats, then the "
            "repeats with numbers masked, of that system's valid replies. A reason given in two "
            "systems on different plays counts in the tables above but not here. B+H is "
            '"B plus the heuristics" and C+H is "C plus the heuristics".'
            + (
                ' "G without labels", system G without its two risk labels, counts in this '
                "table only, so the two tables above keep the main study's figures."
                if extra
                else ""
            ),
            "",
            *by_system_table(records_200 + records_between + list(extra), system_of, retired),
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
        # System G's replies and the heuristics trials', in the usual order, from the file lists
        # their scorers read (study log entry 61).
        import score_g_no_labels as nl
        import score_heuristics as sh
        import score_system_g as sg

        for name in sg.G_FILES["usual"] + sh.FILES["usual"]:
            if "_200_" in name:
                records_200 += st.load_latest(rm.RESULTS / name)
            elif "_between_" in name:
                records_between += st.load_latest(rm.RESULTS / name)
            else:
                raise ValueError(f"{name} names neither the 200 test plays nor the between plays")
        # G without its risk labels counts in the table of systems only (entry 72).
        extra = []
        for name in nl.FILES["usual"]:
            if "_200_" not in name and "_between_" not in name:
                raise ValueError(f"{name} names neither the 200 test plays nor the between plays")
            extra += st.load_latest(rm.RESULTS / name)
        OUT_MD_BETWEEN.write_text(
            report_between(
                records_200, records_between, names=sc.NAMES, system_of=sc.system_of,
                extra=extra,
            ),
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
