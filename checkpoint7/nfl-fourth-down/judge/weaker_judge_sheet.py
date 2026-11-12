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

    python judge/weaker_judge_sheet.py --dry-run            # count the calls, send nothing
    python judge/weaker_judge_sheet.py --key-file PATH      # 3,068 calls, about 6 cents
    python judge/weaker_judge_sheet.py --sheet              # write judge/labels_sheet_3.csv
    python judge/make_label_page.py --sheet judge/labels_sheet_3.csv --out judge/labels_page_3.html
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
import weaker_judge as wj  # noqa: E402

OUTPUT = STUDY / "results" / "weaker_judge_all.jsonl"
SHEET3 = HERE / "labels_sheet_3.csv"
RUNS = (1,)
FLAGGED = ("argues for another", "unclear")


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
    args = ap.parse_args()

    replies = jr.valid_replies()
    if args.sheet:
        key = st.load_key()
        first, second, rows_large = wj.sheets()
        rows_weak = sj.judge_rows(replies, jr.latest_judgements(OUTPUT), key)
        failed = sum(r["result"] == "judge failed" for r in rows_weak)
        if failed:
            sys.exit(f"{failed} replies have no gpt-oss-20b verdict; run with --resume")
        labeled = {jr.reply_key(r) for r in first + second}
        sample, n_only = draw_sample_3(replies, rows_large, rows_weak, labeled)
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
