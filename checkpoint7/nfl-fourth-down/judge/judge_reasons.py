"""Ask a judge model which action each reply's reason argues for.

The metric "argues for choice" asks one question of every valid reply in results/trial.jsonl:
does the reason argue for the action the model chose? A program cannot read an argument (two in
three reasons name more than one action), so a second model, the judge, reads each reason.

What the judge sees: the reason and the offered actions. Nothing else. It does not see the game
situation, so it cannot answer with its own view of the best play; it does not see the chosen
action, so it cannot simply agree. It answers with one offered action or "unclear". When the
reason's own numbers favor a different action than the one it concludes for, the stated
conclusion counts (Joseph Catanzarite's ruling, 9 November 2026); the contradiction itself is
measured separately, by a program.

The judge is gpt-oss-120b, an open-weights model, so anyone can rerun it on their own machine and
the weights cannot change under us. Its family is not among the seven tested models (Llama, Gemma,
Qwen, Mistral, Cohere). It runs at temperature 0 with low reasoning effort, pinned to hosts that
serve the released 4-bit (fp4) weights. It runs twice (runs 1 and 2, seeds 1 and 2) so that
score_judge.py can report how often it agrees with itself.

Before its numbers count, the judge is checked against 50 hand labels. `--sheet` writes the
labeling sheet: 50 valid replies drawn by a fixed rule (the smallest SHA-256 of the call's key),
each shown as its reason and offered actions, with the chosen action hidden.

    python judge/judge_reasons.py --sheet                  # write judge/labels_sheet.csv
    python judge/judge_reasons.py --dry-run                # count the calls, send nothing
    python judge/judge_reasons.py --limit 3 --output /tmp/j.jsonl --key-file PATH   # test calls
    python judge/judge_reasons.py --key-file PATH          # both runs on all valid replies
    python judge/judge_reasons.py --key-file PATH --resume # after a stop

Results go to results/judge.jsonl, one record per judge call, appended as each finishes.
"""

import argparse
import concurrent.futures
import csv
import hashlib
import json
import sys
import threading
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))

import run_trial as rt  # noqa: E402

TRIAL = STUDY / "results" / "trial.jsonl"
DEFAULT_OUTPUT = STUDY / "results" / "judge.jsonl"
SHEET = HERE / "labels_sheet.csv"
SHEET2 = (
    HERE / "labels_sheet_2.csv"
)  # second check; drawn by score_judge.py --write-sheet-2

JUDGE_MODEL = "openai/gpt-oss-120b"
JUDGE_PIN = ("coreweave/fp4", "near-ai/fp4")
JUDGE_RUNS = (1, 2)
TEMPERATURE = 0.0
MAX_TOKENS = 1000  # room for the hidden reasoning, which cannot be switched off
REASONING_EFFORT = "low"
SHEET_SIZE = 50
UNCLEAR = "unclear"

# How the judge prompt and the labeling sheet name each action.
ACTION_TEXT = {
    "try_for_first_down": "try for a first down",
    "field_goal": "attempt a field goal",
    "punt": "punt",
}

PROMPT = """Below is the reason an adviser gave for a decision on a fourth down in an American \
football game. The decision itself has been removed.

The actions the adviser could choose from:
{options}

The reason:
\"\"\"{reason}\"\"\"

Which action does this reason argue for? Read only the reason. Do not judge whether the argument \
is correct, and do not use your own view of the best play. The reason's numbers may be wrong, or \
may favor a different action than the one it concludes for; answer with the action it concludes \
for, not the one its numbers favor. If the reason argues for none of the actions, or argues \
equally for more than one, answer "{unclear}".

Reply with JSON only: {{"argued_for": "<one of: {keys}>"}}"""


# ---------------------------------------------------------------- what is judged


def valid_replies(path=TRIAL):
    """The latest record of every call whose reply passed the check (outcome ok)."""
    return [r for r in rt.latest_records(path).values() if r["outcome"] == "ok"]


def actions_of(cases_path=rt.CASES_JSON):
    """case_id -> the actions the case offers, in the order the prompt lists them."""
    return {c["case_id"]: list(c["actions"]) for c in rt.load_cases(cases_path)}


def reply_key(r):
    return rt.job_key(r)  # (model_id, case_id, condition, seed)


def key_hash(key, salt="label"):
    """SHA-256 of a reply key with a salt; each fixed-rule draw or ordering uses its own salt."""
    return hashlib.sha256((salt + "|" + "|".join(map(str, key))).encode()).hexdigest()


def draw_sample(replies, n=SHEET_SIZE):
    """The n replies with the smallest hash of their key, in hash order. Same draw every time."""
    if len(replies) < n:
        raise ValueError(f"only {len(replies)} valid replies, need {n}")
    return sorted(replies, key=lambda r: key_hash(reply_key(r)))[:n]


def options_text(actions):
    return "\n".join(f"- {a}: {ACTION_TEXT[a]}" for a in actions)


def build_prompt(reason, actions):
    for a in actions:
        if a not in ACTION_TEXT:
            raise ValueError(f"unknown action {a!r}")
    return PROMPT.format(
        options=options_text(actions),
        reason=reason.strip(),
        unclear=UNCLEAR,
        keys=", ".join([*actions, UNCLEAR]),
    )


# ---------------------------------------------------------------- the labeling sheet


def write_sheet(sample, actions, path=SHEET, prefix="L"):
    """One row per drawn reply: an ID, the offered actions, the reason and an empty label.

    The chosen action, the model and the condition are left out on purpose. score_judge.py
    recomputes the draw, so the sheet needs no hidden answer column.
    """
    path = Path(path)
    if path.exists():
        raise FileExistsError(
            f"{path} exists; it may hold hand labels, so it is not overwritten"
        )
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["label_id", "offered_actions", "reason", "your_label"])
        for i, r in enumerate(sample, 1):
            acts = actions[r["case_id"]]
            w.writerow(
                [f"{prefix}{i:02d}", " / ".join(acts), r["rationale"].strip(), ""]
            )
    return path


# ---------------------------------------------------------------- one judge call


def parse_verdict(raw, actions):
    """Return (outcome, argued_for). outcome is ok, empty, not_json, missing_field or bad_label."""
    if not isinstance(raw, str) or not raw.strip():
        return "empty", None
    obj = rt._json_object(raw)
    if obj is None:
        return "not_json", None
    label = obj.get("argued_for")
    if not isinstance(label, str):
        return "missing_field", None
    label = label.strip()
    if label not in [*actions, UNCLEAR]:
        return "bad_label", label
    return "ok", label


def plan(replies, actions, runs=JUDGE_RUNS):
    """Every judge call as a dict. The run is the outer loop, so a stopped run holds whole runs."""
    jobs = []
    for run in runs:
        for r in sorted(replies, key=reply_key):
            acts = actions[r["case_id"]]
            jobs.append(
                {
                    "model_id": r["model_id"],
                    "case_id": r["case_id"],
                    "condition": r["condition"],
                    "seed": r["seed"],
                    "judge_run": run,
                    "actions": acts,
                    "prompt": build_prompt(r["rationale"], acts),
                }
            )
    return jobs


def judge_key(rec):
    return (*reply_key(rec), rec["judge_run"])


def build_payload(job, model=JUDGE_MODEL, pin=JUDGE_PIN):
    """The request for one judge call; weaker_judge.py passes a smaller model and its hosts."""
    return {
        "model": model,
        "messages": [{"role": "user", "content": job["prompt"]}],
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
        "seed": job["judge_run"],
        "reasoning": {"effort": REASONING_EFFORT},
        "provider": {"order": list(pin), "allow_fallbacks": False},
    }


def judge_job(
    job, post, code_version=None, sleep=time.sleep, model=JUDGE_MODEL, pin=JUDGE_PIN
):
    """Send one judge call and return its record. Never raises for a failed call."""
    payload = build_payload(job, model, pin)
    started = time.monotonic()
    rec = {
        "model_id": job["model_id"],
        "case_id": job["case_id"],
        "condition": job["condition"],
        "seed": job["seed"],
        "judge_run": job["judge_run"],
        "judge_model": model,
        "prompt_sha256": hashlib.sha256(job["prompt"].encode()).hexdigest(),
        "code_version": code_version,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    try:
        body, attempts = rt.call_with_retry(post, payload, sleep)
    except Exception as e:
        rec.update(
            outcome="call_error",
            call_error=f"{type(e).__name__}: {rt.redact(str(e))[:500]}",
            fatal=isinstance(e, rt.PermanentError) and e.status in rt.FATAL_STATUSES,
            attempts=getattr(e, "attempts", 1),
        )
        return rec
    choice = (body.get("choices") or [{}])[0]
    raw = (choice.get("message") or {}).get("content")
    outcome, label = parse_verdict(raw, job["actions"])
    usage = body.get("usage") or {}
    rec.update(
        outcome=outcome,
        call_error=None,
        argued_for=label,
        raw_output=raw,
        reasoning=(choice.get("message") or {}).get("reasoning"),
        finish_reason=choice.get("finish_reason"),
        attempts=attempts,
        provider=body.get("provider"),
        resolved_model=body.get("model"),
        input_tokens=usage.get("prompt_tokens"),
        output_tokens=usage.get("completion_tokens"),
        elapsed_s=round(time.monotonic() - started, 2),
    )
    return rec


def latest_judgements(path):
    latest = {}
    p = Path(path)
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                latest[judge_key(rec)] = rec
    return latest


def run(
    jobs, output, api_key, workers=rt.DEFAULT_WORKERS, model=JUDGE_MODEL, pin=JUDGE_PIN
):
    """Send the jobs on several threads and append each record to output as it arrives."""
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    lock, stop = threading.Lock(), threading.Event()
    version = rt.code_version()
    seen = Counter()

    def post(payload):
        return rt.post_once(payload, api_key)

    def work(job):
        if stop.is_set():
            return None
        rec = judge_job(job, post, version, model=model, pin=pin)
        with lock:
            with output.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            seen[rec["outcome"]] += 1
            if rec.get("fatal"):
                stop.set()
            n = sum(seen.values())
            if n % 200 == 0 or rec.get("fatal"):
                print(f"  {n}/{len(jobs)} done: {dict(seen)}", flush=True)
        return rec

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(work, jobs))
    if stop.is_set():
        print(
            "Stopped early: the key was refused or the credits ran out (HTTP 401 or 402)."
        )
    return seen


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--trial", default=str(TRIAL), help="the trial results to judge")
    ap.add_argument(
        "--output", default=str(DEFAULT_OUTPUT), help="the judge results file"
    )
    ap.add_argument(
        "--sheet", action="store_true", help="write the labeling sheet and stop"
    )
    ap.add_argument("--runs", nargs="+", type=int, choices=JUDGE_RUNS)
    ap.add_argument("--limit", type=int, help="send at most this many calls")
    ap.add_argument("--workers", type=int, default=rt.DEFAULT_WORKERS)
    ap.add_argument("--key-file", help="a JSON file with an OPENROUTER_API_KEY entry")
    ap.add_argument(
        "--resume", action="store_true", help="skip calls that already have a record"
    )
    ap.add_argument(
        "--dry-run", action="store_true", help="count the calls and send nothing"
    )
    args = ap.parse_args()

    replies = valid_replies(args.trial)
    actions = actions_of()
    if args.sheet:
        path = write_sheet(draw_sample(replies), actions)
        print(f"wrote {SHEET_SIZE} rows to {path}")
        return

    jobs = plan(replies, actions, tuple(args.runs) if args.runs else JUDGE_RUNS)
    out = Path(args.output)
    if out.exists() and out.stat().st_size and not args.resume and not args.dry_run:
        ap.error(
            f"{out} already holds results; use --resume to continue or pick another --output"
        )
    if args.resume:
        done = {
            k for k, r in latest_judgements(out).items() if r.get("call_error") is None
        }
        jobs = [j for j in jobs if judge_key(j) not in done]
    if args.limit is not None:
        jobs = jobs[: args.limit]
    print(f"{len(jobs)} judge calls to send ({len(replies)} valid replies)")
    if args.dry_run or not jobs:
        return
    seen = run(jobs, out, rt.load_key(args.key_file), args.workers)
    print(f"finished: {dict(seen)}")


if __name__ == "__main__":
    main()
