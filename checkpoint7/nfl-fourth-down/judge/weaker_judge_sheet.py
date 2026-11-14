"""Sheet 3: the reasons that only the smaller judge flags, for hand labels.

judge/weaker_judge.py showed that gpt-oss-20b agrees with the hand labels on sheets 1 and 2. But
sheet 2 was drawn from the reasons gpt-oss-120b flagged, so it rarely met a reason that only
gpt-oss-20b misreads (study log entry 4). This script closes that gap in two steps.

1. gpt-oss-20b judges every valid reply of the 50-play trial, as gpt-oss-120b did, with the same
   prompt and settings. It makes run 1 only, since every result is read from run 1.
2. The sheet takes every reply that gpt-oss-20b flags (argues for another, or unclear) while
   gpt-oss-120b says it argues for the choice, leaving out replies already on sheets 1 and 2.
   If there are more than 50, the 50 with the smallest hash are kept. If there are fewer, replies
   that both judges say argue for the choice fill the sheet, so the labeler cannot tell which are
   flagged. The rows are shuffled by hash. Every draw is fixed by its rule.
3. Once the sheet is labeled, --score compares both judges with the hand labels on sheets 1, 2
   and 3. It also lists every reply where the two judges give different yes/no answers and,
   where that reply is on a sheet, which judge the hand label sides with. Every count leaves out
   the models in run_trial.RETIRED (study log Terms). gpt-oss-120b's verdicts come from run 1 of
   results/judge.jsonl; gpt-oss-20b's come from this script's own file.

    python judge/weaker_judge_sheet.py --dry-run            # count the calls, send nothing
    python judge/weaker_judge_sheet.py --key-file PATH      # 3,068 calls, about 6 cents
    python judge/weaker_judge_sheet.py --sheet              # write judge/labels_sheet_3.csv
    python judge/make_label_page.py --sheet judge/labels_sheet_3.csv --out judge/labels_page_3.html
    python judge/weaker_judge_sheet.py --score              # write results/weaker_judge_sheet_3_scores.md
"""

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(HERE))

import judge_reasons as jr  # noqa: E402
import score_judge as sj  # noqa: E402
import score_trial as st  # noqa: E402
import weaker_judge as wj  # noqa: E402

OUTPUT = STUDY / "results" / "weaker_judge_all.jsonl"
SHEET3 = HERE / "labels_sheet_3.csv"
OUT_MD = STUDY / "results" / "weaker_judge_sheet_3_scores.md"
RUNS = (1,)
FLAGGED = ("argues for another", "unclear")
LARGE, WEAK = "gpt-oss-120b", "gpt-oss-20b"
SYSTEMS = {"none": "B", "components": "C", "full": "D"}
RETIRED = (
    jr.rt.RETIRED
)  # models out of the study: left out of every count (study log Terms)


def draw_sample_3(replies, rows_large, rows_weak, labeled_keys, n=jr.SHEET_SIZE):
    """The sheet's replies and the count of replies only the smaller judge flags.

    labeled_keys holds the reply keys already on sheets 1 and 2; those replies are left out.
    """
    large = {jr.reply_key(r): r["result"] for r in rows_large}
    weak = {jr.reply_key(r): r["result"] for r in rows_weak}
    fresh = [r for r in replies if jr.reply_key(r) not in labeled_keys]
    only_weak = [
        r
        for r in fresh
        if weak[jr.reply_key(r)] in FLAGGED
        and large[jr.reply_key(r)] == "argues for choice"
    ]
    picked = sorted(only_weak, key=lambda r: jr.key_hash(jr.reply_key(r), "label3"))[:n]
    pool = [
        r
        for r in fresh
        if weak[jr.reply_key(r)] == "argues for choice"
        and large[jr.reply_key(r)] == "argues for choice"
    ]
    fill = sorted(pool, key=lambda r: jr.key_hash(jr.reply_key(r), "fill3"))[
        : n - len(picked)
    ]
    sample = sorted(picked + fill, key=lambda r: jr.key_hash(jr.reply_key(r), "order3"))
    return sample, len(only_weak)


# ---------------------------------------------------------------- scoring the labeled sheet


def says_choice(result):
    return result == "argues for choice"


def hand_labels_by_key(sheets):
    """reply key -> (label_id, hand label), over the labeled sheets.

    sheets lists (sample, path, prefix, rows). sj.label_check pairs each redrawn reply with its
    sheet row and stops when a reason's text differs from the sheet's, so a label never lands on
    the wrong reply.
    """
    out = {}
    for sample, path, prefix, rows in sheets:
        labels = sj.read_labels(path)
        if labels is None:
            raise ValueError(f"{path} has empty labels")
        check = sj.label_check(sample, labels, rows, prefix, sj.read_reasons(path))
        for rep, c in zip(sample, check):
            out[jr.reply_key(rep)] = (c["label_id"], c["hand"])
    return out


def disagreements(rows_large, rows_weak, hand):
    """The replies where the two judges' run 1 give different yes/no answers, and the count of
    replies left out because a judge failed.

    Each entry names the judge that flags the reply and, when the reply has a hand label, the
    judge the label sides with (None when it has none).
    """
    weak = {jr.reply_key(r): r for r in rows_weak}
    out, failed = [], 0
    for g in rows_large:
        k = jr.reply_key(g)
        w = weak[k]
        if "judge failed" in (g["result"], w["result"]):
            failed += 1
            continue
        weak_yes = says_choice(w["result"])
        if says_choice(g["result"]) == weak_yes:
            continue
        label_id, label = hand.get(k, (None, None))
        if label is None:
            sides = None
        else:
            sides = WEAK if (label == g["chosen"]) == weak_yes else LARGE
        out.append(
            {
                "label_id": label_id,
                "model_id": g["model_id"],
                "condition": g["condition"],
                "chosen": g["chosen"],
                "hand": label,
                "large": g["run1"],
                "weak": w["run1"],
                "flagged_by": LARGE if weak_yes else WEAK,
                "sides_with": sides,
            }
        )
    return out, failed


def by_model(entries):
    counts = {}
    for e in entries:
        name = sj.MODEL_NAMES.get(e["model_id"], e["model_id"])
        counts[name] = counts.get(name, 0) + 1
    return ", ".join(
        f"{n} {c}" for n, c in sorted(counts.items(), key=lambda x: (-x[1], x[0]))
    )


def labeler_of(rel):
    sets = json.loads((STUDY / "hand_labels.json").read_text(encoding="utf-8"))["sets"]
    for s in sets:
        if s["file"] == rel:
            return s["labeler"]
    raise ValueError(f"{rel} is not in hand_labels.json")


def in_study(row):
    """False for a reply from a retired model, which every sample and check leaves out."""
    return row["model_id"] not in RETIRED


def sheet3_lines(sample, rows_large, rows_weak, n_only):
    labels = sj.read_labels(SHEET3)
    if labels is None:
        raise ValueError(f"{SHEET3} has empty labels; label every reason first")
    reasons = sj.read_reasons(SHEET3)
    big = sj.label_check(sample, labels, rows_large, "N", reasons)
    small = sj.label_check(sample, labels, rows_weak, "N", reasons)
    if not all(says_choice(c["result"]) for c in big):
        raise ValueError(f"{LARGE} flags a reply on sheet 3; the draw has changed")
    only = [i for i, c in enumerate(small) if c["result"] in FLAGGED]
    both = [i for i, c in enumerate(small) if says_choice(c["result"])]
    if len(only) != min(n_only, jr.SHEET_SIZE) or len(only) + len(both) != len(sample):
        raise ValueError(
            "sheet 3 does not split into the replies only gpt-oss-20b flags and the rest"
        )
    keep = {i for i, rep in enumerate(sample) if in_study(rep)}
    groups = (
        (f"Only {WEAK} flags", [i for i in only if i in keep]),
        ("Both judges pass", [i for i in both if i in keep]),
        (f"All {len(keep)}", sorted(keep)),
    )
    lines = [
        "## Sheet 3, models still in the study",
        "",
        f"{len(sample) - len(keep)} of the sheet's {len(sample)} reasons come from retired models "
        f"and are left out; {len(only) - len(groups[0][1])} of them are among the {len(only)} that "
        f"only {WEAK} flags.",
        "",
        "| Reasons on sheet 3 | Count | Hand label: does not argue for the choice | "
        f"{LARGE} agrees with the hand label | {WEAK} agrees with the hand label |",
        "|---|---|---|---|---|",
    ]
    for name, idx in groups:
        hand_no = sum(big[i]["hand"] != big[i]["chosen"] for i in idx)
        lines.append(
            f"| {name} | {len(idx)} | {hand_no} | "
            f"{sj.yes_no_agreement([big[i] for i in idx])} | "
            f"{sj.yes_no_agreement([small[i] for i in idx])} |"
        )
    kept_big = [big[i] for i in sorted(keep)]
    kept_small = [small[i] for i in sorted(keep)]
    lines += [
        "",
        f'The exact same label (an action or "unclear"): {LARGE} on {wj.exact(kept_big)} of '
        f"{len(keep)}, {WEAK} on {wj.exact(kept_small)} of {len(keep)}.",
        "",
    ]
    return lines


def sheets_lines(sheets, rows_large, rows_weak, rows_weak_first):
    """Both judges against the hand labels on each sheet, for models still in the study.

    rows_weak_first holds gpt-oss-20b's earlier run on sheets 1 and 2 (weaker_judge.py), the run
    that results/weaker_judge_scores.md scores; it has no rows for sheet 3.
    """
    first_by = {jr.reply_key(r) for r in rows_weak_first}
    lines = [
        "## All three sheets, models still in the study",
        "",
        "| Sheet | Reasons from models still in the study | Hand label: does not argue for the "
        f"choice | {LARGE} agrees | {WEAK} agrees | {WEAK} agrees, earlier run |",
        "|---|---|---|---|---|---|",
    ]
    changed, whole = [], []
    for sample, path, prefix, name in sheets:
        labels, reasons = sj.read_labels(path), sj.read_reasons(path)
        big = sj.label_check(sample, labels, rows_large, prefix, reasons)
        small = sj.label_check(sample, labels, rows_weak, prefix, reasons)
        keep = [i for i, rep in enumerate(sample) if in_study(rep)]
        earlier = "none"
        if all(jr.reply_key(rep) in first_by for rep in sample):
            old = sj.label_check(sample, labels, rows_weak_first, prefix, reasons)
            earlier = str(sj.yes_no_agreement([old[i] for i in keep]))
            changed += [
                small[i]["label_id"]
                for i in keep
                if old[i]["judge"] != small[i]["judge"]
            ]
            whole.append(
                (
                    name,
                    sj.yes_no_agreement(big),
                    sj.yes_no_agreement(small),
                    sj.yes_no_agreement(old),
                )
            )
        hand_no = sum(big[i]["hand"] != big[i]["chosen"] for i in keep)
        lines.append(
            f"| {name} | {len(keep)} of {len(sample)} | {hand_no} | "
            f"{sj.yes_no_agreement([big[i] for i in keep])} | "
            f"{sj.yes_no_agreement([small[i] for i in keep])} | {earlier} |"
        )
    lines += [
        "",
        f"Each agreement counts reasons where the judge and the hand label give the same yes/no "
        f"answer. The two {WEAK} runs give different labels on {len(changed)} of these reasons"
        + (f" ({', '.join(changed)})." if changed else "."),
        "",
        f"The bar of {sj.PASS_MARK} of 50 in `judge/README.md` was set for sheets 1 and 2 as "
        "drawn, with all 50 reasons of each. On those whole sheets, "
        + "; ".join(
            f"{LARGE} agrees on {a} of 50 on {n.lower()}, and {WEAK} on {b} (earlier run {c})"
            for n, a, b, c in whole
        )
        + ".",
        "",
    ]
    return lines


def disagreement_lines(dis, failed, n_replies, n_left_out):
    def cell(entries):
        return f"{len(entries)} ({by_model(entries)})" if entries else "0"

    labeled = [d for d in dis if d["sides_with"] is not None]
    lines = [
        "## Every reply where the two judges disagree, models still in the study",
        "",
        f"The models still in the study gave {n_replies:,} valid replies on the 50 plays. The two "
        f"judges' run 1 give different yes/no answers on {len(dis)} of them, and {len(labeled)} "
        f"carry a hand label from sheet 1, 2 or 3. The {n_left_out} disagreements on retired "
        "models' replies are left out."
        + (
            f" {failed} replies where a judge failed are left out too."
            if failed
            else ""
        ),
        "",
        "| Flagged by | Replies | With a hand label | "
        f"Hand label sides with {LARGE} | Hand label sides with {WEAK} |",
        "|---|---|---|---|---|",
    ]
    for name, group in (
        (f"Only {LARGE}", [d for d in dis if d["flagged_by"] == LARGE]),
        (f"Only {WEAK}", [d for d in dis if d["flagged_by"] == WEAK]),
        ("Total", dis),
    ):
        lab = [d for d in group if d["sides_with"] is not None]
        lines.append(
            f"| {name} | {len(group)} | {len(lab)} | "
            f"{sum(d['sides_with'] == LARGE for d in lab)} | "
            f"{sum(d['sides_with'] == WEAK for d in lab)} |"
        )
    lines += [
        "",
        "What each judge gets wrong on these replies, by the hand labels, with the models:",
        "",
        "| Judge | Says the reason argues for the choice; the hand label says it does not | "
        "Says it does not; the hand label says it argues for the choice |",
        "|---|---|---|",
    ]
    for judge in (LARGE, WEAK):
        missed = [
            d for d in labeled if d["flagged_by"] != judge and d["sides_with"] != judge
        ]
        false = [
            d for d in labeled if d["flagged_by"] == judge and d["sides_with"] != judge
        ]
        lines.append(f"| {judge} | {cell(missed)} | {cell(false)} |")
    lines += [
        "",
        "| Hand-label row | Model | System | Chosen | Hand label | "
        f"{LARGE} | {WEAK} | Hand label sides with |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for d in sorted(dis, key=lambda d: (d["label_id"] is None, d["label_id"] or "")):
        lines.append(
            f"| {d['label_id'] or 'none'} | {sj.MODEL_NAMES.get(d['model_id'], d['model_id'])} | "
            f"{SYSTEMS.get(d['condition'], d['condition'])} | {d['chosen']} | {d['hand'] or ''} | "
            f"{d['large']} | {d['weak']} | {d['sides_with'] or 'no hand label'} |"
        )
    lines.append("")
    return lines


def report(
    replies, first, second, rows_large, rows_weak, rows_weak_first, sample, n_only
):
    sheets = (
        (first, jr.SHEET, "L", "Sheet 1"),
        (second, jr.SHEET2, "M", "Sheet 2"),
        (sample, SHEET3, "N", "Sheet 3"),
    )
    hand = hand_labels_by_key([(s, p, pre, rows_large) for s, p, pre, _ in sheets])
    every, _ = disagreements(rows_large, rows_weak, hand)
    dis, failed = disagreements([r for r in rows_large if in_study(r)], rows_weak, hand)
    model_of = {jr.reply_key(r): r["model_id"] for r in replies}
    retired_labels = sum(model_of[k] in RETIRED for k in hand)
    retired = ", ".join(sorted(sj.MODEL_NAMES.get(m, m) for m in RETIRED))
    lines = [
        "# Sheet 3 and the two judges, on the models still in the study",
        "",
        "Written by `judge/weaker_judge_sheet.py --score`; the method is in that script's opening "
        f"comment. {labeler_of('judge/labels_sheet_3.csv')} labeled sheet 3. A judge agrees with a "
        "hand label when both give the same answer to one question: does the reason argue for the "
        'model\'s choice? "Argues for another" and "unclear" both answer no. Systems B, C and D '
        "are the conditions with the game situation only, plus the success probabilities, and plus "
        f"the win probabilities. {LARGE}'s verdicts are run 1 of `results/judge.jsonl`; {WEAK}'s "
        "are `results/weaker_judge_all.jsonl`.",
        "",
        f"Retired models ({retired}) are out of the study: `run_trial.py` lists them in `RETIRED`, "
        "and the study log's Terms say why. Every count below leaves out their replies, which hold "
        f"{retired_labels} of the {len(hand)} hand labels on sheets 1 to 3.",
        "",
        *sheet3_lines(sample, rows_large, rows_weak, n_only),
        *sheets_lines(sheets, rows_large, rows_weak, rows_weak_first),
        *disagreement_lines(
            dis, failed, sum(in_study(r) for r in replies), len(every) - len(dis)
        ),
    ]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--key-file", help="a JSON file with an OPENROUTER_API_KEY entry")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument(
        "--resume", action="store_true", help="skip calls that already have a record"
    )
    ap.add_argument(
        "--dry-run", action="store_true", help="count the calls and send nothing"
    )
    ap.add_argument("--sheet", action="store_true", help="write the sheet and stop")
    ap.add_argument(
        "--score", action="store_true", help="score the labeled sheet and stop"
    )
    args = ap.parse_args()

    replies = jr.valid_replies()
    if args.sheet or args.score:
        key = st.load_key()
        first, second, rows_large = wj.sheets()
        rows_weak = sj.judge_rows(replies, jr.latest_judgements(OUTPUT), key)
        failed = sum(r["result"] == "judge failed" for r in rows_weak)
        if failed:
            sys.exit(f"{failed} replies have no gpt-oss-20b verdict; run with --resume")
        labeled = {jr.reply_key(r) for r in first + second}
        sample, n_only = draw_sample_3(replies, rows_large, rows_weak, labeled)
        if args.score:
            rows_weak_first = sj.judge_rows(
                first + second, jr.latest_judgements(wj.OUTPUT), key
            )
            try:
                text = report(
                    replies,
                    first,
                    second,
                    rows_large,
                    rows_weak,
                    rows_weak_first,
                    sample,
                    n_only,
                )
            except ValueError as e:
                sys.exit(f"cannot score: {e}")
            OUT_MD.write_text(text, encoding="utf-8")
            print(f"wrote {OUT_MD}")
            return
        jr.write_sheet(sample, jr.actions_of(), path=SHEET3, prefix="N")
        print(
            f"wrote {SHEET3}: {min(n_only, jr.SHEET_SIZE)} of {n_only} replies only "
            f"gpt-oss-20b flags, plus {len(sample) - min(n_only, jr.SHEET_SIZE)} both "
            "judges pass"
        )
        return

    jobs = jr.plan(replies, jr.actions_of(), RUNS)
    if OUTPUT.exists() and OUTPUT.stat().st_size and not (args.resume or args.dry_run):
        ap.error(f"{OUTPUT} already holds results; use --resume to continue")
    if args.resume:
        done = {
            k
            for k, r in jr.latest_judgements(OUTPUT).items()
            if r.get("call_error") is None
        }
        jobs = [j for j in jobs if jr.judge_key(j) not in done]
    print(f"{len(jobs)} judge calls to send to {wj.WEAK_MODEL}")
    if args.dry_run or not jobs:
        return
    seen = jr.run(
        jobs,
        OUTPUT,
        jr.rt.load_key(args.key_file),
        args.workers,
        model=wj.WEAK_MODEL,
        pin=wj.WEAK_PIN,
    )
    print(f"finished: {dict(seen)}")


if __name__ == "__main__":
    main()
