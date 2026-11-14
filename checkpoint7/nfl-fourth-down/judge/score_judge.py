"""Score the metric "argues for choice" from the judge's verdicts.

Each valid reply in results/trial.jsonl gets one result from the judge's run 1:

    argues for choice    the judge names the action the model chose
    argues for another   the judge names an offered action the model did not choose
    unclear              the judge answers "unclear"
    judge failed         the judge's reply was invalid or its call failed

The tables merge "argues for another" and "unclear" into "does not argue for choice": the second
hand-label sheet showed that the judge cannot reliably tell those two apart.

The report (results/judge_scores.md) gives:
  1. the check against two sheets of 50 hand labels. The check counts agreement on one question:
     does the reason argue for the model's choice, yes or no? The judge's numbers count only if it
     agrees on at least 45 of each 50 (set arbitrarily). The exact-label count is shown as well.
     Sheet 1 (judge/labels_sheet.csv) holds 50 replies drawn by a fixed rule. Sheet 2
     (judge/labels_sheet_2.csv) holds every reply that run 1 did not count as "argues for
     choice", plus enough "argues for choice" replies, drawn by a fixed rule, to make 50, shuffled
     so the labeler cannot tell which are which. `--write-sheet-2` writes it;
  2. how often the judge's runs 1 and 2 give the same verdict;
  3. the share of each result for every model in every condition;
  4. the average win probability given up, for replies that argue for their choice and for those
     that do not;
  5. for the condition with actions' win probabilities, whether the figures each reason cites
     favor its choice (own_numbers.py; no model call);
  6. once a second person has labeled every row of judge/labels_sheet_2_second.csv, how the two
     labelers and the judge agree on sheet 2, counted only on reasons from models still in the
     study (study log entry 41). hand_labels.json names each labeler.

    python judge/score_judge.py
"""

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(HERE))

import judge_reasons as jr  # noqa: E402
import own_numbers as on  # noqa: E402
import score_trial as st  # noqa: E402

JUDGE = STUDY / "results" / "judge.jsonl"
OUT_MD = STUDY / "results" / "judge_scores.md"
OUT_CSV = STUDY / "results" / "judged_replies.csv"
# The second labeler's copy of sheet 2: the same 50 rows in the same order, labeled by someone else.
SHEET2_SECOND = HERE / "labels_sheet_2_second.csv"
HAND_LABELS = STUDY / "hand_labels.json"
PASS_MARK = 45  # of the 50 hand labels; set arbitrarily

RESULTS = ("argues for choice", "argues for another", "unclear", "judge failed")
# The tables print two columns for these: the judge cannot reliably tell "argues for another"
# from "unclear" (second hand-label sheet), so both count as "does not argue for choice".
SHOWN = ("argues for choice", "does not argue for choice", "judge failed")
# The models by their Table 1 names, smallest first.
MODEL_NAMES = {
    "meta-llama/llama-3.2-1b-instruct": "Llama 3.2 1B",
    "meta-llama/llama-3.2-3b-instruct": "Llama 3.2 3B",
    "google/gemma-3-4b-it": "Gemma 3 4B",
    "qwen/qwen-2.5-7b-instruct": "Qwen 2.5 7B",
    "cohere/command-r7b-12-2024": "Command R7B",
    "meta-llama/llama-3.1-8b-instruct": "Llama 3.1 8B",
    "mistralai/ministral-8b-2512": "Ministral 8B",
}


def result_of(verdict, chosen):
    """The result for one reply, from one judge record (or None when the record is missing)."""
    if verdict is None or verdict.get("outcome") != "ok":
        return "judge failed"
    label = verdict["argued_for"]
    if label == jr.UNCLEAR:
        return "unclear"
    return "argues for choice" if label == chosen else "argues for another"


def judge_rows(replies, verdicts, key, prompts=None):
    """One row per valid reply: the choice, both runs' verdicts, the result, what it gave up and,
    in the condition with actions' win probabilities, what its cited figures favor.

    prompts maps case_id to that condition's prompt; without it the figures column stays empty.
    """
    given_up = {jr.reply_key(r): r["deficit_pp"] for r in st.score_calls(replies, key)}
    rows = []
    for r in sorted(replies, key=jr.reply_key):
        k = jr.reply_key(r)
        v1, v2 = verdicts.get((*k, 1)), verdicts.get((*k, 2))
        rows.append(
            {
                "model_id": r["model_id"],
                "case_id": r["case_id"],
                "condition": r["condition"],
                "seed": r["seed"],
                "chosen": r["recommended_action"],
                "run1": v1.get("argued_for")
                if v1 and v1.get("outcome") == "ok"
                else None,
                "run2": v2.get("argued_for")
                if v2 and v2.get("outcome") == "ok"
                else None,
                "result": result_of(v1, r["recommended_action"]),
                "given_up_pp": given_up[k],
                "figures": (
                    on.result_of(
                        r["rationale"], r["recommended_action"], prompts[r["case_id"]]
                    )
                    if prompts is not None and r["condition"] == on.CONDITION
                    else None
                ),
            }
        )
    return rows


def shares(rows):
    n = len(rows)
    c = Counter(r["result"] for r in rows)
    out = {res: (c[res] / n if n else None) for res in RESULTS}
    out["does not argue for choice"] = (
        (c["argues for another"] + c["unclear"]) / n if n else None
    )
    return n, out


def self_agreement(rows):
    """(same, both): replies where both runs gave a valid verdict, and how many of them agree."""
    both = [r for r in rows if r["run1"] is not None and r["run2"] is not None]
    return sum(r["run1"] == r["run2"] for r in both), len(both)


def _sheet_rows(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if (
        len({r["label_id"] for r in rows}) != jr.SHEET_SIZE
        or len(rows) != jr.SHEET_SIZE
    ):
        raise ValueError(
            f"the sheet has {len(rows)} rows, expected {jr.SHEET_SIZE} distinct IDs"
        )
    return rows


def read_labels(path=jr.SHEET):
    """label_id -> hand label, or None while any row is empty.

    A label that is not one of the row's offered actions or "unclear" stops the script.
    """
    rows = _sheet_rows(path)
    labels = {r["label_id"]: (r["your_label"] or "").strip() for r in rows}
    if not all(labels.values()):
        return None
    bad = {
        r["label_id"]: labels[r["label_id"]]
        for r in rows
        if labels[r["label_id"]] not in [*r["offered_actions"].split(" / "), jr.UNCLEAR]
    }
    if bad:
        raise ValueError(
            f"labels that are not an offered action or {jr.UNCLEAR!r}: {bad}"
        )
    return labels


def read_reasons(path=jr.SHEET):
    """label_id -> the reason text the sheet showed, for checking the pairing in label_check."""
    return {r["label_id"]: r["reason"] for r in _sheet_rows(path)}


def label_check(sample, labels, rows, prefix="L", reasons=None):
    """Compare the hand labels with the judge (run 1) and with the models' choices.

    The sheet holds no reply key, so the draw is recomputed and the i-th reply is paired with
    row {prefix}{i:02d}. reasons (label_id -> the sheet's reason text) guards that pairing: if a
    rerun of the judge or a changed trial file shifts the draw, the texts differ and this stops.
    """
    by_key = {jr.reply_key(r): r for r in rows}
    out = []
    for i, rep in enumerate(sample, 1):
        lid = f"{prefix}{i:02d}"
        if reasons is not None and reasons[lid].strip() != rep["rationale"].strip():
            raise ValueError(
                f"{lid}: the sheet's reason is not the reply the draw gives; the draw has changed "
                "since the sheet was written, so its labels cannot be scored"
            )
        row = by_key[jr.reply_key(rep)]
        out.append(
            {
                "label_id": lid,
                "hand": labels[lid],
                "judge": row["run1"],
                "chosen": row["chosen"],
                "result": row["result"],
                "model_id": rep["model_id"],
            }
        )
    return out


def draw_sample_2(replies, rows, n=jr.SHEET_SIZE):
    """The second check's replies: every flagged one plus fixed-rule "argues for choice" ones.

    Flagged means run 1 gave "argues for another" or "unclear". The "argues for choice" replies
    come from those not on the first sheet, smallest hash first. The result is shuffled by hash.
    """
    result = {jr.reply_key(r): r["result"] for r in rows}
    first = {jr.reply_key(r) for r in jr.draw_sample(replies)}
    flagged = [
        r
        for r in replies
        if result[jr.reply_key(r)] in ("argues for another", "unclear")
    ]
    need = n - len(flagged)
    if need < 0:
        raise ValueError(f"{len(flagged)} flagged replies do not fit on a sheet of {n}")
    pool = [
        r
        for r in replies
        if result[jr.reply_key(r)] == "argues for choice"
        and jr.reply_key(r) not in first
    ]
    support = sorted(pool, key=lambda r: jr.key_hash(jr.reply_key(r), "label2"))[:need]
    return sorted(
        flagged + support, key=lambda r: jr.key_hash(jr.reply_key(r), "order2")
    )


# ---------------------------------------------------------------- the report


def yes_no_agreement(check):
    """Reasons where the hand label and the judge agree on one question only: does the reason
    argue for the model's choice? "argues for another" and "unclear" both count as no. A failed
    judge call (judge None) never counts as agreement."""
    return sum(
        c["judge"] is not None
        and (c["hand"] == c["chosen"]) == (c["judge"] == c["chosen"])
        for c in check
    )


def verdict_lines(check):
    """The pass/fail sentence (yes/no agreement) and the exact-label count, for one sheet."""
    yes_no = yes_no_agreement(check)
    exact = sum(c["hand"] == c["judge"] for c in check)
    verdict = "passes" if yes_no >= PASS_MARK else "fails"
    return [
        f"On the question the headline counts (does the reason argue for the model's choice, yes "
        f"or no?), the judge agrees with the hand labels on {yes_no} of {len(check)} reasons. It "
        f"{verdict} the check, which needs at least {PASS_MARK} (set arbitrarily).",
        "",
        f'The judge gives the exact same label (an action or "unclear") on {exact} of {len(check)}.',
        "",
    ]


def check2_lines(check2):
    lines = ["### Second sheet: the judge's flagged reasons", ""]
    if check2 is None:
        lines += ["The second labeling sheet is not filled in yet.", ""]
        return lines
    lines += verdict_lines(check2)
    lines.append(
        "| Judge's run 1 said | Reasons | Yes/no answer agrees | Exact label agrees |"
    )
    lines.append("|---|---|---|---|")
    for res in ("argues for choice", "argues for another", "unclear"):
        sub = [c for c in check2 if c["result"] == res]
        if sub:
            lines.append(
                f"| {res} | {len(sub)} | {yes_no_agreement(sub)} "
                f"| {sum(c['hand'] == c['judge'] for c in sub)} |"
            )
    miss = [c for c in check2 if c["hand"] != c["judge"]]
    if miss:
        lines += [
            "",
            "| Label | Hand label | Judge | Model's choice |",
            "|---|---|---|---|",
        ]
        lines += [
            f"| {c['label_id']} | {c['hand']} | {c['judge']} | {c['chosen']} |"
            for c in miss
        ]
    lines.append("")
    return lines


def labeler_of(path):
    """The labeler hand_labels.json names for a sheet, given as a path in the study folder."""
    rel = Path(path).resolve().relative_to(STUDY).as_posix()
    for s in json.loads(HAND_LABELS.read_text(encoding="utf-8"))["sets"]:
        if s["file"] == rel:
            return s["labeler"]
    raise ValueError(f"{rel} is not in hand_labels.json")


def second_labeler_lines(first, second, first_by=None, second_by=None):
    """Sheet 2 labeled twice: both labelers and the judge, on reasons from models still in the study.

    first and second are label_check results for the same draw, row for row. A reason from a
    retired model (run_trial.RETIRED) is left out of every count, as every sample and check of
    the study leaves it out. The pass mark applies to a whole sheet of 50, so these counts get no
    verdict.
    """
    first_by = first_by or labeler_of(jr.SHEET2)
    second_by = second_by or labeler_of(SHEET2_SECOND)
    if [c["label_id"] for c in first] != [c["label_id"] for c in second]:
        raise ValueError("the two copies of sheet 2 do not pair row for row")
    pairs = [
        (a, b) for a, b in zip(first, second) if a["model_id"] not in jr.rt.RETIRED
    ]
    a_rows, b_rows = [a for a, _ in pairs], [b for _, b in pairs]
    n, left_out = len(pairs), len(first) - len(pairs)

    def says_yes(label, c):
        return label == c["chosen"]

    both_yes_no = sum(
        says_yes(a["hand"], a) == says_yes(b["hand"], b) for a, b in pairs
    )
    both_exact = sum(a["hand"] == b["hand"] for a, b in pairs)
    split = [
        (a, b)
        for a, b in pairs
        if b["judge"] is not None and says_yes(b["hand"], b) != says_yes(b["judge"], b)
    ]
    sides = sum(says_yes(a["hand"], a) == says_yes(a["judge"], a) for a, _ in split)
    lines = [
        "### Second sheet, labeled a second time",
        "",
        f"{second_by} labeled sheet 2 independently. The counts below leave out the {left_out} "
        f"reasons from retired models, so they cover {n} reasons. The pass mark of {PASS_MARK} "
        "applies to a whole sheet of 50, so these counts get no verdict.",
        "",
        "| Pair | Yes/no answer agrees | Exact label agrees |",
        "|---|---|---|",
        f"| {first_by} and the judge | {yes_no_agreement(a_rows)} of {n} "
        f"| {sum(c['hand'] == c['judge'] for c in a_rows)} of {n} |",
        f"| {second_by} and the judge | {yes_no_agreement(b_rows)} of {n} "
        f"| {sum(c['hand'] == c['judge'] for c in b_rows)} of {n} |",
        f"| {first_by} and {second_by} | {both_yes_no} of {n} | {both_exact} of {n} |",
        "",
    ]
    if split:
        lines += [
            f"On the {len(split)} reasons where {second_by} and the judge give different yes/no "
            f"answers, {first_by} gives the judge's answer on {sides}.",
            "",
            f"| Label | Model | Model's choice | {second_by} | Judge | {first_by} |",
            "|---|---|---|---|---|---|",
        ]
        lines += [
            f"| {b['label_id']} | {MODEL_NAMES.get(b['model_id'], b['model_id'])} "
            f"| {b['chosen']} | {b['hand']} | {b['judge']} | {a['hand']} |"
            for a, b in split
        ]
        lines.append("")
    return lines


def other_trial_report(rows):
    """The report for a trial other than the main one: the hand labels were drawn from the main
    trial, so the section that checks them is replaced by a note."""
    text = report(rows, None)
    head = "## Check against the hand labels\n"
    start = text.index(head)
    end = text.index("\n## ", start + len(head))
    note = (
        "## Check against the hand labels\n\nThe hand labels were drawn from the main trial "
        "(`results/trial.jsonl`), so they are checked in `judge_scores.md`, not here. The judge "
        "and its settings are the same.\n"
    )
    text = text[:start] + note + text[end:]
    head = "## The judge against itself\n"
    start = text.index(head)
    end = text.index("\n## ", start + len(head))
    note = (
        "## The judge against itself\n\nThis trial was judged once (run 1), so there is no "
        "second run to compare.\n"
    )
    return text[:start] + note + text[end:]


def report(rows, check, check2=None, second=None):
    lines = []
    w = lines.append
    w("# Argues for choice: does the reason argue for the action the model chose?")
    w("")
    w(
        f"Judge: {jr.JUDGE_MODEL} (open weights), temperature 0, low reasoning effort. It saw only "
        "the reason and the offered actions. Results come from its run 1."
    )
    w("")
    w("## Check against the hand labels")
    w("")
    w(
        "The check counts agreement on one question: does the reason argue for the model's choice? "
        '"Argues for another" and "unclear" both answer no. The second sheet showed that the judge '
        "cannot reliably tell those two apart, so the report does not split them. Joseph "
        "Catanzarite chose this yes/no test after the second sheet's labels were seen, on the "
        "principle that the headline result is itself a yes/no share; he states that seeing the "
        "labels did not influence the choice. The exact-label count is given for each sheet."
    )
    w("")
    w("### First sheet: 50 reasons drawn by a fixed rule")
    w("")
    if check is None:
        w(
            "The labeling sheet is not filled in yet, so the judge's numbers below do not count yet."
        )
    else:
        for line in verdict_lines(check)[:-1]:
            w(line)
        hand_for = sum(c["hand"] == c["chosen"] for c in check)
        w("")
        w(
            f"By the hand labels, {hand_for} of {len(check)} reasons argue for the model's choice."
        )
        miss = [c for c in check if c["hand"] != c["judge"]]
        if miss:
            w("")
            w("| Label | Hand label | Judge | Model's choice |")
            w("|---|---|---|---|")
            for c in miss:
                w(
                    f"| {c['label_id']} | {c['hand']} | {c['judge'] or 'judge failed'} | {c['chosen']} |"
                )
    w("")
    lines.extend(check2_lines(check2))
    if check2 is not None and second is not None:
        lines.extend(second_labeler_lines(check2, second))
    w("## The judge against itself")
    w("")
    same, both = self_agreement(rows)
    w(
        f"Runs 1 and 2 give the same verdict on {same} of {both} reasons that got a valid verdict in both runs."
    )
    w("")
    w("## Results by condition")
    w("")
    w(
        "| Condition | Replies | Argues for choice | Does not argue for choice | Judge failed |"
    )
    w("|---|---|---|---|---|")
    for c in st.CONDITIONS:
        n, s = shares([r for r in rows if r["condition"] == c])
        w(
            f"| {st.CONDITION_NAMES[c]} | {n} | "
            + " | ".join(st.pc(s[x]) for x in SHOWN)
            + " |"
        )
    n, s = shares(rows)
    w(f"| All three | {n} | " + " | ".join(st.pc(s[x]) for x in SHOWN) + " |")
    w("")
    w("## Results by model and condition")
    w("")
    w(
        "| Model | Condition | Replies | Argues for choice | Does not argue for choice | Judge failed |"
    )
    w("|---|---|---|---|---|---|")
    for m, name in MODEL_NAMES.items():
        for c in st.CONDITIONS:
            n, s = shares(
                [r for r in rows if r["model_id"] == m and r["condition"] == c]
            )
            if n:
                w(
                    f"| {name} | {st.CONDITION_NAMES[c]} | {n} | "
                    + " | ".join(st.pc(s[x]) for x in SHOWN)
                    + " |"
                )
    w("")
    w("## Win probability given up")
    w("")
    w(
        "Average win probability given up, in percentage points, for replies whose reason argues for "
        "their choice and for those that do not (judge failures left out)."
    )
    w("")
    w(
        "| Condition | Argues for choice: replies | Given up | Does not: replies | Given up |"
    )
    w("|---|---|---|---|---|")
    for c in (*st.CONDITIONS, None):
        sub = [r for r in rows if c is None or r["condition"] == c]
        yes = [r["given_up_pp"] for r in sub if r["result"] == "argues for choice"]
        no = [
            r["given_up_pp"]
            for r in sub
            if r["result"] in ("argues for another", "unclear")
        ]
        name = st.CONDITION_NAMES[c] if c else "All three"
        w(
            f"| {name} | {len(yes)} | {st.f2(st.mean(yes))} | {len(no)} | {st.f2(st.mean(no))} |"
        )
    w("")
    w("## Do the cited figures favor the choice?")
    w("")
    w(
        f"Condition: {st.CONDITION_NAMES[on.CONDITION]}. Each percentage in a reason is looked up among "
        "the win probabilities the prompt printed. A reply is comparable when its reason cites the "
        'chosen action\'s figure and at least one other. It counts as "favor another" when another '
        "cited figure is higher, whether the reason contradicts itself or gives a figure to the "
        "wrong action."
    )
    w("")
    w(
        "| Model | Replies | Comparable | Cited figures favor choice | Cited figures favor another | Given up: favor choice | Given up: favor another |"
    )
    w("|---|---|---|---|---|---|---|")
    full = [
        r for r in rows if r["condition"] == on.CONDITION and r["figures"] is not None
    ]
    for m, name in (*MODEL_NAMES.items(), (None, "All seven")):
        sub = [r for r in full if m is None or r["model_id"] == m]
        if not sub:
            continue
        yes = [
            r["given_up_pp"]
            for r in sub
            if r["figures"] == "cited figures favor choice"
        ]
        no = [
            r["given_up_pp"]
            for r in sub
            if r["figures"] == "cited figures favor another"
        ]
        w(
            f"| {name} | {len(sub)} | {len(yes) + len(no)} | {len(yes)} | {len(no)} "
            f"| {st.f2(st.mean(yes))} | {st.f2(st.mean(no))} |"
        )
    w("")
    return "\n".join(lines)


def write_csv(rows, path=OUT_CSV):
    with Path(path).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--judge", default=str(JUDGE))
    ap.add_argument("--trial", default=str(jr.TRIAL))
    ap.add_argument(
        "--write-sheet-2",
        action="store_true",
        help="write judge/labels_sheet_2.csv and stop",
    )
    ap.add_argument(
        "--tag",
        help="score another trial: write judge_scores_TAG.md and judged_replies_TAG.csv; the "
        "hand labels, drawn from the main trial, are not checked",
    )
    args = ap.parse_args()
    replies = jr.valid_replies(args.trial)
    verdicts = jr.latest_judgements(args.judge)
    prompts = {c["case_id"]: c["prompts"][on.CONDITION] for c in jr.rt.load_cases()}
    rows = judge_rows(replies, verdicts, st.load_key(), prompts)
    if args.write_sheet_2:
        sample2 = draw_sample_2(replies, rows)
        path = jr.write_sheet(sample2, jr.actions_of(), jr.SHEET2, prefix="M")
        print(f"wrote {len(sample2)} rows to {path}")
        return
    if args.tag:
        out_md = OUT_MD.with_name(f"judge_scores_{args.tag}.md")
        out_csv = OUT_CSV.with_name(f"judged_replies_{args.tag}.csv")
        out_md.write_text(other_trial_report(rows), encoding="utf-8")
        write_csv(rows, out_csv)
        print(f"wrote {out_md} and {out_csv}")
        return
    labels = read_labels()
    check = (
        None
        if labels is None
        else label_check(
            jr.draw_sample(replies), labels, rows, "L", read_reasons(jr.SHEET)
        )
    )
    check2 = None
    if jr.SHEET2.exists():
        labels2 = read_labels(jr.SHEET2)
        if labels2 is not None:
            check2 = label_check(
                draw_sample_2(replies, rows),
                labels2,
                rows,
                "M",
                read_reasons(jr.SHEET2),
            )
    second = None
    if check2 is not None and SHEET2_SECOND.exists():
        labels_second = read_labels(SHEET2_SECOND)
        if labels_second is not None:
            second = label_check(
                draw_sample_2(replies, rows),
                labels_second,
                rows,
                "M",
                read_reasons(SHEET2_SECOND),
            )
    OUT_MD.write_text(report(rows, check, check2, second), encoding="utf-8")
    write_csv(rows)
    print(f"wrote {OUT_MD} and {OUT_CSV}")


if __name__ == "__main__":
    main()
