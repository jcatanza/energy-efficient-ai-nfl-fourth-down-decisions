"""Judge the rationales of every valid 200-play reply with gpt-oss-120b, twice.

The 50-play rationales were judged by judge/judge_reasons.py (results/judge.jsonl). This script
sends the same judge, with the same prompt and settings, the rationales of the 200-play
replies: the small non-reasoning models, the reasoning models and the control, and the two large
models. It reads the replies exactly as the 200-play scorer does (scores_200/score_200.py,
load_group), so Qwen 2.5 7B's replies come from the Colab file only. The actions come from
cases_200/cases.json. Each reply is judged in runs 1 and 2; results are read from run 1.

    python judge/judge_200.py --dry-run               # count the calls, send nothing
    python judge/judge_200.py --key-file PATH         # about 50,000 calls
    python judge/judge_200.py --key-file PATH --resume
    python judge/judge_200.py --score                 # write results/judge_200_scores.md
"""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(STUDY / "scores_200"))

import judge_reasons as jr  # noqa: E402
import score_200 as sc  # noqa: E402
import score_judge as sj  # noqa: E402
import score_trial as st  # noqa: E402

CASES_200 = STUDY / "cases_200" / "cases.json"
OUTPUT = STUDY / "results" / "judge_200.jsonl"
OUT_MD = STUDY / "results" / "judge_200_scores.md"
GROUPS = ("small", "reasoning", "large")


def replies_200():
    """Every valid 200-play reply of the three groups, as the 200-play scorer reads them."""
    out = []
    for group in GROUPS:
        out += [r for r in sc.load_group(group) if r["outcome"] == "ok"]
    if len({jr.reply_key(r) for r in out}) != len(out):
        raise ValueError("a reply appears in two groups")
    return out


def pct(x):
    return "—" if x is None else f"{100 * x:.1f}%"


def report(replies, verdicts, key):
    """One row per model and system: the shares of run 1's results and the run-to-run agreement."""
    rows = sj.judge_rows(replies, verdicts, key)
    lines = [
        "# Does each 200-play rationale argue for the model's choice?",
        "",
        "Written by `judge/judge_200.py`; the method is in its opening comment. The judge is "
        "gpt-oss-120b. Each share is over the model's valid replies in the system, from run 1. "
        '"Does not argue for its choice" joins "argues for another" and "unclear". Same in '
        "both runs counts the replies whose two runs gave the same verdict.",
        "",
    ]
    for group in GROUPS:
        lines += [
            f"## {sc.GROUP_NAMES[group]}",
            "",
            "| Model | System | Valid replies | Argues for its choice | Does not argue for its choice | Judge failed | Same in both runs |",
            "|---|---|---|---|---|---|---|",
        ]
        for model in sc.LISTED[group]:
            for cond, system in sc.SYSTEM[group].items():
                rs = [
                    r for r in rows if r["model_id"] == model and r["condition"] == cond
                ]
                if not rs:
                    continue
                n, s = sj.shares(rs)
                same, both = sj.self_agreement(rs)
                lines.append(
                    f"| {sc.NAMES[model]} | {system} | {n:,} | {pct(s['argues for choice'])} "
                    f"| {pct(s['does not argue for choice'])} | {pct(s['judge failed'])} "
                    f"| {same:,} of {both:,} |"
                )
        lines.append("")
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
    ap.add_argument("--score", action="store_true", help="write the scores and stop")
    args = ap.parse_args()

    replies = replies_200()
    if args.score:
        text = report(replies, jr.latest_judgements(OUTPUT), st.load_key(sc.KEY_200))
        OUT_MD.write_text(text, encoding="utf-8")
        print(f"wrote {OUT_MD}")
        return
    jobs = jr.plan(replies, jr.actions_of(CASES_200), jr.JUDGE_RUNS)
    if OUTPUT.exists() and OUTPUT.stat().st_size and not (args.resume or args.dry_run):
        ap.error(f"{OUTPUT} already holds results; use --resume to continue")
    if args.resume:
        done = {
            k
            for k, r in jr.latest_judgements(OUTPUT).items()
            if r.get("call_error") is None
        }
        jobs = [j for j in jobs if jr.judge_key(j) not in done]
    print(f"{len(jobs)} judge calls to send ({len(replies)} valid replies)")
    if args.dry_run or not jobs:
        return
    seen = jr.run(jobs, OUTPUT, jr.rt.load_key(args.key_file), args.workers)
    print(f"finished: {dict(seen)}")


if __name__ == "__main__":
    main()
