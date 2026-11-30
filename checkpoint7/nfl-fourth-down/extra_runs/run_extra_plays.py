"""The model calls on the 149 extra plays (study log entry 79).

The runs repeat the design of the 300 earlier plays on the plays of cases_extra/:

- Nine small models through OpenRouter, in every action order, three runs of each prompt. Eight
  answer Conditions A to E. Qwen3.5-9B with its reasoning on answers A to C here; its D and E
  run on Colab, as before (colab/make_qwen35_notebook.py --plays extra).
- Qwen 2.5 7B answers all five Conditions on Colab (colab/make_qwen_notebook.py), so no call of
  it goes through this script.
- The two large models answer Conditions A and B in the usual order, three runs of each play.
- The order test: each large model answers each play once more in Conditions A and B, in one
  other order (two-action plays reversed, three-action plays in rotation 2), seed 1.
- One rerun on the 300 earlier plays: gpt-oss-20b answers them again in Conditions D and E, in
  every order, into results/extra/rerun/. DekaLLM, which ran its earlier D and E replies, no
  longer offers it, so without the rerun those two Conditions would mix two hosts. Joseph
  Catanzarite decided this on 30 November 2026. The new replies replace the DekaLLM replies in
  the figures, and the old files stay as the record.

In a case file, Condition A is "none", B is "components", C is "risk_no_labels", D is
"heuristics_b" and E is "heuristics_c". Each model keeps the host of its earlier replies. Granite
4.2 8B loses its DeepInfra fallback, because all its earlier replies came from CoreWeave.
gpt-oss-20b runs on DeepInfra, as in its earlier Conditions A to C (DekaLLM's listing was
checked on 30 November 2026).

Each model has one driver, and the drivers run at once. A driver sends one run_trial.py command
for each action order, and writes one file for each, in results/extra/. Every command resumes, so
a stopped run is continued by running this script again. A failed call is sent again that way.
If OpenRouter refuses the key or the credits run out (HTTP 401 or 402), every driver stops after
its current command.

Run from checkpoint7/nfl-fourth-down:

    uvx --with-requirements ../../tests/requirements.txt \\
        python extra_runs/run_extra_plays.py --dry-run
    ... python extra_runs/run_extra_plays.py --pilot --key-file KEY.json
    ... python extra_runs/run_extra_plays.py --key-file KEY.json

--dry-run counts the calls and sends nothing. --pilot sends two earlier plays (c01 and c02),
seed 1, to every model and Condition, into results/extra/pilot/: it shows that each host
answers, and no model sees a new play.
"""

import argparse
import json
import re
import subprocess
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))

import run_trial as rt  # noqa: E402

OUT = STUDY / "results" / "extra"
ALL_CONDITIONS = (
    "none",
    "components",
    "risk_no_labels",
    "heuristics_b",
    "heuristics_c",
)
LARGE_CONDITIONS = ("none", "components")
# model -> the Conditions it answers through OpenRouter
SMALL = {
    "google/gemma-3-4b-it": ALL_CONDITIONS,
    "meta-llama/llama-3.1-8b-instruct": ALL_CONDITIONS,
    "mistralai/ministral-8b-2512": ALL_CONDITIONS,
    "qwen/qwen3.5-9b": ALL_CONDITIONS[:3],
    "ibm-granite/granite-4.2-8b": ALL_CONDITIONS,
    "openai/gpt-oss-20b": ALL_CONDITIONS,
    "google/gemma-4-26b-a4b-it": ALL_CONDITIONS,
    "nvidia/nemotron-3-nano-30b-a3b": ALL_CONDITIONS,
    "qwen/qwen3.5-9b#reasoning-off": ALL_CONDITIONS,
}
LARGE = tuple(model for model, _ in rt.LARGE_MODELS)
# Hosts that differ from run_trial.py's table for these runs.
PINS = {"ibm-granite/granite-4.2-8b": "coreweave/bf16"}
# part name -> case file in cases_extra/. The reversed file holds only the two-action plays, and
# each rotation file only the three-action plays.
ORDERS = {
    "usual": "cases.json",
    "reversed": "cases_reordered.json",
    "rotation2": "cases_rotation2.json",
    "rotation3": "cases_rotation3.json",
}
ORDER_TEST_PARTS = ("reversed", "rotation2")
SMALL_WORKERS = 16
# OpenRouter reserves credit for the 16,000 tokens each large-model call may write. The earlier
# order test stopped for lack of credit at 16 large-model calls at once and ran at 8, so each of
# the two large models gets 4.
LARGE_WORKERS = 4
PILOT_CASES = ("c01", "c02")
# The rerun on the earlier plays: this model, these Conditions, every order of the 300 plays.
RERUN_MODEL = "openai/gpt-oss-20b"
RERUN_CONDITIONS = ("heuristics_b", "heuristics_c")
# part name -> (case file, only its two-action plays?). The names are the earlier runs'.
RERUN_PARTS = {
    "200_usual": ("cases_200/cases.json", False),
    "between_usual": ("cases_between/cases.json", False),
    "200_reversed": ("position/cases_reordered.json", True),
    "200_rotation2": ("position/cases_rotation2.json", False),
    "200_rotation3": ("position/cases_rotation3.json", False),
    "between_reordered": ("cases_between/cases_reordered.json", False),
    "between_rotation2": ("cases_between/cases_rotation2.json", False),
    "between_rotation3": ("cases_between/cases_rotation3.json", False),
}


def slug(model):
    return re.sub(r"[/#]", "_", model)


def plan(pilot=False, out=OUT):
    """Every run_trial.py command, as a dict. Commands of one driver run one after another."""
    commands = []

    def add(model, name, cases, conditions, seeds, case_ids=None):
        commands.append(
            {
                "model": model,
                "cases": cases,
                "conditions": tuple(conditions),
                "seeds": tuple(seeds),
                "case_ids": case_ids,
                "output": out / name,
            }
        )

    if pilot:
        for model, conditions in list(SMALL.items()) + [
            (m, LARGE_CONDITIONS) for m in LARGE
        ]:
            add(
                model,
                f"pilot/pilot_{slug(model)}.jsonl",
                "cases_200/cases.json",
                conditions,
                (1,),
                PILOT_CASES,
            )
        return commands
    for model, conditions in SMALL.items():
        for part, file in ORDERS.items():
            add(
                model,
                f"trial_extra_{part}_{slug(model)}.jsonl",
                f"cases_extra/{file}",
                conditions,
                rt.SEEDS,
            )
    for model in LARGE:
        add(
            model,
            f"trial_extra_usual_{slug(model)}.jsonl",
            "cases_extra/cases.json",
            LARGE_CONDITIONS,
            rt.SEEDS,
        )
        for part in ORDER_TEST_PARTS:
            add(
                model,
                f"order_test/trial_extra_order_test_{part}_{slug(model)}.jsonl",
                f"cases_extra/{ORDERS[part]}",
                LARGE_CONDITIONS,
                (1,),
            )
    for part, (cases, two_only) in RERUN_PARTS.items():
        add(
            RERUN_MODEL,
            f"rerun/trial_heuristics_{part}_{slug(RERUN_MODEL)}.jsonl",
            cases,
            RERUN_CONDITIONS,
            rt.SEEDS,
            two_action_ids(cases) if two_only else None,
        )
    return commands


def two_action_ids(cases):
    document = json.loads((STUDY / cases).read_text("utf-8"))
    return tuple(c["case_id"] for c in document["cases"] if len(c["actions"]) == 2)


def case_ids_of(command):
    if command["case_ids"]:
        return list(command["case_ids"])
    return [
        c["case_id"]
        for c in json.loads((STUDY / command["cases"]).read_text("utf-8"))["cases"]
    ]


def expected_keys(command):
    """run_trial.job_key of every call the command asks for."""
    return {
        (command["model"], case, condition, seed)
        for case in case_ids_of(command)
        for condition in command["conditions"]
        for seed in command["seeds"]
    }


def arguments(command, workers, key_file=None, server=None):
    model = command["model"]
    args = [
        sys.executable,
        "run_trial.py",
        "--cases",
        command["cases"],
        "--output",
        str(command["output"]),
        "--models",
        model,
        "--conditions",
        *command["conditions"],
        "--seeds",
        *map(str, command["seeds"]),
        "--workers",
        str(workers),
        "--resume",
    ]
    if command["case_ids"]:
        args += ["--case-ids", *command["case_ids"]]
    if model in PINS:
        args += ["--pin", f"{model}={PINS[model]}"]
    if key_file:
        args += ["--key-file", str(Path(key_file).resolve())]
    if server:
        args += ["--server", server]
    return args


def missing(command):
    """How many of the command's calls have no reply yet."""
    return len(expected_keys(command) - rt.read_done(command["output"]))


def refused(command):
    """Whether the key was refused or the credits ran out on a call that still has no reply."""
    return any(r.get("fatal") for r in rt.latest_records(command["output"]).values())


def drive(commands, workers, key_file, server, log, stop):
    with log.open("a", encoding="utf-8") as stream:
        for command in commands:
            if stop.is_set():
                stream.write(
                    "=== stopped: the key was refused or the credits ran out\n"
                )
                return
            stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            stream.write(f"=== {stamp} {command['output'].name}\n")
            stream.flush()
            done = subprocess.run(
                arguments(command, workers, key_file, server),
                cwd=STUDY,
                stdout=stream,
                stderr=subprocess.STDOUT,
            )
            if done.returncode:
                stream.write(
                    f"=== FAILED (exit {done.returncode}); run the script again to resume\n"
                )
            if refused(command):
                stop.set()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--key-file", help="a JSON file with an OPENROUTER_API_KEY entry")
    ap.add_argument(
        "--models",
        nargs="+",
        choices=list(SMALL) + list(LARGE),
        help="only these models",
    )
    ap.add_argument(
        "--pilot",
        action="store_true",
        help="two earlier plays for every model and Condition",
    )
    ap.add_argument(
        "--dry-run", action="store_true", help="count the calls and send nothing"
    )
    ap.add_argument("--workers", type=int, help="calls at once for each model")
    ap.add_argument(
        "--server",
        help="another chat-completions address, for a test without OpenRouter",
    )
    ap.add_argument("--output-dir", help="write here instead of results/extra/")
    args = ap.parse_args(argv)
    out = Path(args.output_dir).resolve() if args.output_dir else OUT
    if args.server and not args.output_dir:
        ap.error(
            "--server needs --output-dir, so a test never writes into the study's results"
        )
    commands = plan(args.pilot, out)
    if args.models:
        commands = [c for c in commands if c["model"] in args.models]
    if args.dry_run:
        for c in commands:
            print(
                f"{c['output'].relative_to(out)}: {len(expected_keys(c))} calls, {missing(c)} without a reply"
            )
        print(
            f"{sum(len(expected_keys(c)) for c in commands)} calls in all, "
            f"{sum(map(missing, commands))} without a reply; nothing was sent"
        )
        return 0
    if not args.key_file and not args.server:
        ap.error("a run needs --key-file; --dry-run does not")
    drivers = {}
    for command in commands:
        command["output"].parent.mkdir(parents=True, exist_ok=True)
        drivers.setdefault(command["model"], []).append(command)
    stop = threading.Event()
    threads = []
    for model, own in drivers.items():
        workers = args.workers or (LARGE_WORKERS if model in LARGE else SMALL_WORKERS)
        log = own[0]["output"].parent / f"log_{slug(model)}.txt"
        thread = threading.Thread(
            target=drive, args=(own, workers, args.key_file, args.server, log, stop)
        )
        thread.start()
        threads.append(thread)
        print(f"started {model} (log {log})")
    for thread in threads:
        thread.join()
    left = [(c["output"].name, missing(c)) for c in commands]
    left = [(name, n) for name, n in left if n]
    for name, n in left:
        print(f"{name}: {n} calls without a reply")
    if stop.is_set():
        print(
            "stopped early: the key was refused or the credits ran out (HTTP 401 or 402)"
        )
    print(
        "every call has a reply"
        if not left
        else "run the script again to send the missing calls"
    )
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
