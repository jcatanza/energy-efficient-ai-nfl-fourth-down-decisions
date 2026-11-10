"""Score the natural-language inference (NLI) check and write results/nli_scores.md.

The report gives:
  1. the check against the two hand-labeled sheets in judge/, on the judge's yes/no question
     (does the reason argue for the model's choice?), with the same pass mark of 45 of 50;
  2. as a baseline, how often a rule that always answers "try for a first down" would agree
     with the same hand labels, since most reasons argue for that action;
  3. how often the NLI verdict and the judge's run 1 agree on the yes/no question, over every
     reason;
  4. the share of reasons the NLI check says argue for the model's choice.

The sheets hold no reply key, so each sheet's draw is recomputed exactly as score_judge.py does
it, and its reason-text guard stops the run if a row no longer matches its reply.

    python nli/score_nli.py
"""

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "judge"))

import judge_reasons as jr  # noqa: E402
import own_numbers as on  # noqa: E402
import score_judge as sj  # noqa: E402
import score_trial as st  # noqa: E402

NLI = STUDY / "results" / "nli.jsonl"
OUT_MD = STUDY / "results" / "nli_scores.md"
ALWAYS = "try_for_first_down"


def load_nli(path=NLI):
    """reply key -> the NLI record."""
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        out[(r["model_id"], r["case_id"], r["condition"], r["seed"])] = r
    return out


def yes_no(verdict, chosen):
    """Does a verdict say the reason argues for the model's choice?"""
    return verdict == chosen


def sheet_rows(sample, check, nli):
    """Per sheet row: hand label, chosen action, judge verdict and NLI verdict."""
    out = []
    for rep, c in zip(sample, check):
        out.append({**c, "nli": nli[jr.reply_key(rep)]["verdict"]})
    return out


def agreement(rows, who):
    """Rows where `who` (a verdict key, or a fixed action) agrees with the hand label on the
    yes/no question."""
    n = 0
    for r in rows:
        verdict = r[who] if who in r else who
        n += yes_no(verdict, r["chosen"]) == yes_no(r["hand"], r["chosen"])
    return n


def report(sheets, rows, nli, revision):
    lines = []
    w = lines.append
    w("# Argues for choice by natural-language inference")
    w("")
    w(
        "A natural-language inference model, MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli "
        f'(revision {revision}), scored how strongly each reason implies "The best choice is '
        'to <action>" for each offered action. Its verdict is the action with the highest '
        'entailment probability, or "unclear" when none exceeds 0.5. These rules were fixed '
        "before any result was seen."
    )
    w("")
    w("## Check against the hand labels")
    w("")
    w(
        "Agreement counts one question: does the reason argue for the model's choice? The pass "
        'mark is the judge\'s, 45 of 50 per sheet. "Always try" is a rule that answers "try for '
        'a first down" for every reason; it shows how much agreement the share of first-down '
        "reasons gives for free."
    )
    w("")
    w("| Sheet | NLI agrees | Judge agrees | Always try agrees | NLI result |")
    w("|---|---|---|---|---|")
    for name, srows in sheets:
        a = agreement(srows, "nli")
        w(
            f"| {name} | {a} of {len(srows)} | {agreement(srows, 'judge')} of {len(srows)} "
            f"| {agreement(srows, ALWAYS)} of {len(srows)} "
            f"| {'passes' if a >= sj.PASS_MARK else 'fails'} |"
        )
    w("")
    w("## Against the judge, over every reason")
    w("")
    both = [r for r in rows if r["run1"] is not None]
    same = sum(
        yes_no(nli[jr.reply_key(r)]["verdict"], r["chosen"])
        == yes_no(r["run1"], r["chosen"])
        for r in both
    )
    nli_for = sum(yes_no(nli[jr.reply_key(r)]["verdict"], r["chosen"]) for r in rows)
    verdicts = Counter(nli[jr.reply_key(r)]["verdict"] for r in rows)
    w(
        f"On the yes/no question, the NLI check and the judge agree on {same} of {len(both)} "
        f"reasons. The NLI check says {nli_for} of {len(rows)} reasons "
        f"({100 * nli_for / len(rows):.0f}%) argue for the model's choice; the judge says "
        f"{sum(r['result'] == 'argues for choice' for r in rows)}."
    )
    w("")
    w("| NLI verdict | Reasons |")
    w("|---|---|")
    for v, n in verdicts.most_common():
        w(f"| {v} | {n} |")
    return "\n".join(lines) + "\n"


def main():
    nli = load_nli()
    replies = jr.valid_replies(str(jr.TRIAL))
    verdicts = jr.latest_judgements(str(sj.JUDGE))
    prompts = {c["case_id"]: c["prompts"][on.CONDITION] for c in jr.rt.load_cases()}
    rows = sj.judge_rows(replies, verdicts, st.load_key(), prompts)
    sample1 = jr.draw_sample(replies)
    check1 = sj.label_check(
        sample1, sj.read_labels(), rows, "L", sj.read_reasons(jr.SHEET)
    )
    sample2 = sj.draw_sample_2(replies, rows)
    check2 = sj.label_check(
        sample2, sj.read_labels(jr.SHEET2), rows, "M", sj.read_reasons(jr.SHEET2)
    )
    sheets = [
        ("1 (fixed-rule draw)", sheet_rows(sample1, check1, nli)),
        ("2 (29 flagged by the judge, 21 not)", sheet_rows(sample2, check2, nli)),
    ]
    revision = next(iter(nli.values()))["revision"]
    OUT_MD.write_text(report(sheets, rows, nli, revision), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
