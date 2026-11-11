"""Can a smaller judge replace gpt-oss-120b? A check on the 100 hand-labeled reasons.

gpt-oss-20b, the smaller model of the same open-weights family, reads the 100 reasons of the two
hand-label sheets (labels_sheet.csv and labels_sheet_2.csv). It gets the large judge's prompt
and settings: temperature 0, low reasoning effort, at most 1,000 output tokens, and two runs
(seeds 1 and 2). It is pinned to hosts that serve the released 4-bit (fp4) weights.

It is held to the rule set for the large judge. On each sheet, it must agree with Joseph
Catanzarite's labels on at least 45 of the 50 reasons, on one question: does the reason argue
for the model's choice? Results come from run 1, as for the large judge.

The two sheets are rebuilt by the same fixed rules that wrote them, and each reason's text is
checked against the sheet, so a label is never paired with the wrong reason.

    python judge/weaker_judge.py --dry-run               # count the calls, send nothing
    python judge/weaker_judge.py --key-file PATH         # 200 calls, about one cent
    python judge/weaker_judge.py --score                 # write results/weaker_judge_scores.md
"""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(HERE))

import judge_reasons as jr  # noqa: E402
import score_judge as sj  # noqa: E402
import score_trial as st  # noqa: E402

WEAK_MODEL = "openai/gpt-oss-20b"
WEAK_PIN = ("coreweave/fp4", "parasail/fp4")
OUTPUT = STUDY / "results" / "weaker_judge.jsonl"
OUT_MD = STUDY / "results" / "weaker_judge_scores.md"
# Listed prices of the two pinned hosts for gpt-oss-20b on 11 November 2026, in dollars per
# million tokens (input, output), by the provider name a reply carries.
PRICES = {"CoreWeave": (0.03, 0.13), "Parasail": (0.03, 0.15)}


def sheets():
    """The two sheets' replies, rebuilt by their fixed rules, and the large judge's rows."""
    replies = jr.valid_replies()
    rows_large = sj.judge_rows(replies, jr.latest_judgements(sj.JUDGE), st.load_key())
    first = jr.draw_sample(replies)
    second = sj.draw_sample_2(replies, rows_large)
    if {jr.reply_key(r) for r in first} & {jr.reply_key(r) for r in second}:
        raise ValueError("a reply is on both sheets")
    return first, second, rows_large


def plan_jobs(first, second):
    return jr.plan(first + second, jr.actions_of(), jr.JUDGE_RUNS)


def checks(sample, labels, reasons, prefix, rows_large, rows_weak):
    """The label check of one sheet for both judges; label_check guards the pairing."""
    return (
        sj.label_check(sample, labels, rows_large, prefix, reasons),
        sj.label_check(sample, labels, rows_weak, prefix, reasons),
    )


def exact(check):
    return sum(c["judge"] is not None and c["judge"] == c["hand"] for c in check)


def says_choice(row):
    return row["result"] == "argues for choice"


def report(first, second, rows_large, verdicts):
    key = st.load_key()
    rows_weak = sj.judge_rows(first + second, verdicts, key)
    large_by_key = {
        jr.reply_key(r): r for r in rows_large
    }  # the large judge on every reply
    per_sheet = []
    for name, sample, path, prefix in (
        ("Sheet 1", first, jr.SHEET, "L"),
        ("Sheet 2", second, jr.SHEET2, "M"),
    ):
        labels = sj.read_labels(path)
        if labels is None:
            raise ValueError(f"{path} has empty labels")
        per_sheet.append(
            (
                name,
                *checks(
                    sample,
                    labels,
                    sj.read_reasons(path),
                    prefix,
                    rows_large,
                    rows_weak,
                ),
            )
        )

    lines = [
        "# A smaller judge: gpt-oss-20b on the 100 hand-labeled reasons",
        "",
        "Written by `judge/weaker_judge.py`; the method is in that script's opening comment.",
        "Agreement counts the reasons, of 50 on each sheet, where the judge's run 1 and the hand "
        "label give the same answer to one question: does the reason argue for the model's choice? "
        f"A judge passes a sheet with at least {sj.PASS_MARK} of 50.",
        "",
        "| Sheet | Judge | Agreement with the hand labels (yes/no) | Same exact label | Passes |",
        "|---|---|---|---|---|",
    ]
    passes = {}
    for name, large, weak in per_sheet:
        for judge, check in (("gpt-oss-120b", large), ("gpt-oss-20b", weak)):
            agree = sj.yes_no_agreement(check)
            ok = agree >= sj.PASS_MARK
            passes.setdefault(judge, []).append(ok)
            lines.append(
                f"| {name} | {judge} | {agree} of 50 | {exact(check)} of 50 | {'yes' if ok else 'no'} |"
            )

    both_runs = [
        r for r in rows_weak if r["run1"] is not None and r["run2"] is not None
    ]
    same_runs = sum(r["run1"] == r["run2"] for r in both_runs)
    pairs = [
        (r, large_by_key[jr.reply_key(r)])
        for r in rows_weak
        if r["result"] != "judge failed"
        and large_by_key[jr.reply_key(r)]["result"] != "judge failed"
    ]
    same_judges = sum(says_choice(w) == says_choice(g) for w, g in pairs)
    judged = len(pairs)
    recs = list(verdicts.values())
    failed = sum(r.get("outcome") != "ok" for r in recs)
    tok_in = sum(r.get("input_tokens") or 0 for r in recs)
    tok_out = sum(r.get("output_tokens") or 0 for r in recs)
    unknown = {r.get("provider") for r in recs} - set(PRICES)
    if unknown:
        raise ValueError(f"no listed price for hosts {sorted(map(str, unknown))}")
    cost = (
        sum(
            (r.get("input_tokens") or 0) * PRICES[r["provider"]][0]
            + (r.get("output_tokens") or 0) * PRICES[r["provider"]][1]
            for r in recs
        )
        / 1e6
    )
    hosts = sorted({str(r.get("provider")) for r in recs})
    verdict = (
        "passes on both sheets"
        if all(passes["gpt-oss-20b"])
        else "does not pass on both sheets"
    )
    lines += [
        "",
        f"gpt-oss-20b {verdict}. Sheet 2 was drawn from the reasons gpt-oss-120b flagged, so it "
        "tests the smaller judge mainly where the larger one said no. A reason that only the smaller "
        "judge misreads would rarely reach either sheet.",
        "",
        "| Check | Result |",
        "|---|---|",
        f"| gpt-oss-20b gives the same label in runs 1 and 2 | {same_runs} of {len(both_runs)} reasons |",
        f"| gpt-oss-20b and gpt-oss-120b give the same yes/no answer (run 1) | {same_judges} of {judged} reasons |",
        f"| Failed gpt-oss-20b calls | {failed} of {len(recs)} |",
        f"| Tokens sent and received | {tok_in:,} in, {tok_out:,} out |",
        f"| Cost at the hosts' listed prices (11 November 2026) | ${cost:.4f} |",
        f"| Hosts that answered | {', '.join(hosts)} |",
        "",
    ]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--key-file", help="a JSON file with an OPENROUTER_API_KEY entry")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument(
        "--resume", action="store_true", help="skip calls that already have a record"
    )
    ap.add_argument(
        "--dry-run", action="store_true", help="count the calls and send nothing"
    )
    ap.add_argument("--score", action="store_true", help="write the scores and stop")
    args = ap.parse_args()

    first, second, rows_large = sheets()
    for sample, path, prefix in ((first, jr.SHEET, "L"), (second, jr.SHEET2, "M")):
        # Stops before any call if a rebuilt sheet no longer matches the labeled one.
        labels = sj.read_labels(path)
        if labels is None:
            sys.exit(f"{path} has empty labels; label every reason first")
        sj.label_check(sample, labels, rows_large, prefix, sj.read_reasons(path))
    if args.score:
        OUT_MD.write_text(
            report(first, second, rows_large, jr.latest_judgements(OUTPUT)),
            encoding="utf-8",
        )
        print(f"wrote {OUT_MD}")
        return
    jobs = plan_jobs(first, second)
    if (
        OUTPUT.exists()
        and OUTPUT.stat().st_size
        and not args.resume
        and not args.dry_run
    ):
        ap.error(f"{OUTPUT} already holds results; use --resume to continue")
    if args.resume:
        done = {
            k
            for k, r in jr.latest_judgements(OUTPUT).items()
            if r.get("call_error") is None
        }
        jobs = [j for j in jobs if jr.judge_key(j) not in done]
    print(f"{len(jobs)} judge calls to send to {WEAK_MODEL}")
    if args.dry_run or not jobs:
        return
    seen = jr.run(
        jobs,
        OUTPUT,
        jr.rt.load_key(args.key_file),
        args.workers,
        model=WEAK_MODEL,
        pin=WEAK_PIN,
    )
    print(f"finished: {dict(seen)}")


if __name__ == "__main__":
    main()
