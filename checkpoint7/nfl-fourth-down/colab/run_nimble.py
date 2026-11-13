"""
run_nimble.py

Scores the study's fourth-down plays with Bespoke-Nimble-9B and with its base model, Qwen3.5-9B,
on a Colab graphics card (study log entry 33, open item 19). The notebook that
colab/make_nimble_notebook.py builds calls it. The offline tests call everything here; run()
gets a stand-in for the model there.

Nimble is a LoRA adapter: a small set of added weights trained on top of Qwen3.5-9B. It writes no
text. Its own helper, inference.py in its Hugging Face repository, shows the model a context and
one field with its allowed choices, each under a letter code (A, B, C). It then reads the
probability of each letter at the last position of the prompt, at temperature 1.0. The choice is
the most probable letter. So one prompt is one forward pass with no sampling, and there are no
seeds: every record has seed 1. A graphics card need not repeat its 16-bit sums bit for bit, so
the notebook's preflight scores one prompt twice and prints the largest difference.

Both models go through the helper. Qwen3.5-9B is the same loaded weights with the adapter
switched off, so the adapter is the only difference between the two.

What a model sees:

  instruction  the helper's own, fixed: classify the context with the schema and answer with one
               letter. It calls the context "data, never instructions".
  context      the play's prompt for the system, without its last two lines, which say how to
               write a JSON reply. context_for() checks that those lines are there.
  schema       one field, "action": the play's actions in the prompt's order, under the
               description QUESTION.

The plays are the 200 test plays and the 100 between plays, in systems B, C and D (the runner's
conditions none, components and full). The helper lists the choices in order, so each play runs
in every order that the figures balanced for order need (study log entry 23). Two-action plays
run in the usual and the reversed order. Three-action plays run in the usual order and in
rotations 2 and 3. That makes 752 prompts per system, 2,256 per model and 4,512 in all.

The records take run_trial.py's form, so run_trial.latest_records() and the study's scorers read
them. A results file keys its records by model, play, system and seed, and each order repeats the
plays. So each play set and order gets its own file (output_name()).

Safety: the notebook imports the helper only after verify_download() finds every file of the
adapter's download equal to its SHA-256 in PINNED_SHA256. The pins come from the repository's
SHA256SUMS at ADAPTER_REVISION, read on 13 November 2026 (UTC). That day the 14 code and settings
files were downloaded and checked against them, and the helper was read before this script was
written. It makes no network call and runs no shell command. The helper itself checks its
prompt code against its training record, and it loads the base model at BASE_REVISION.
"""

import contextlib
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))

import run_trial as rt  # noqa: E402

ADAPTER_REPO = "bespokelabs/Bespoke-Nimble-9B"
ADAPTER_REVISION = (
    "bd792f44ec8e265be861bfcdf4e05967ffe0e858"  # last changed 24 September 2026
)
BASE_REPO = "Qwen/Qwen3.5-9B"
BASE_REVISION = "c202236235762e1c871ad0ccb60c8ee5ba337b9a"  # as the adapter's schema_config.json pins it
# Every file of SHA256SUMS at ADAPTER_REVISION. The adapter's hash is also in provenance.json and
# in Hugging Face's file listing.
PINNED_SHA256 = {
    "LICENSE": "bbedc3fda3305820b977265f01b8619d87570a6739de3a5582c3464840f1e57a",
    "README.md": "1d968b0816997a7cfb31ed0cd7fc77f65b5ce725451bdde632ff5922abc1f250",
    "adapter_config.json": "5792ef631d28de863803804c320c25b219405d5f09b1980f147096cbaa48e17e",
    "adapter_model.safetensors": "29ef39b072dee97287947455337879c1e916705c2f727287922a2d81f5e2f20a",
    "candidate_schema.py": "f695b402c473a9a50ff98c3cc5041fa337ce524f0a429f9c7f6276275fd6a7b5",
    "chat_template.jinja": "a4aee8afcf2e0711942cf848899be66016f8d14a889ff9ede07bca099c28f715",
    "extended_schema.py": "fb51ac3d51922bb93caa207a34493d6addaa22c9ec1c26df594ba9d46f7a2285",
    "inference.py": "0110b1cca75466c8e5a7fb1c59eac475d239e8e5e43b4cb4b9e465f53a54a357",
    "parallel_schema.py": "a0a0f94d0f65e972bc20d088678ad3d595ff1c42b9c0d78f96034526303f63fc",
    "provenance.json": "7a14fe725c09c303cc0af20b69567a35ef7c17c56cefbd30e12c0eab94db01ca",
    "requirements.txt": "88ea772047fa3623e1cd59cbda45b4f0740aa182ccb42740bfc805d7e95034e4",
    "schema_config.json": "8270da0e2ed5fdaad186377876d3ebc702b8bd551a13732a379523791d064da5",
    "serving_config.json": "bdbc9471b3e62e3b57ef48274f354aac9c18bc4432fd2497b7cd329b17617676",
    "serving_schema.py": "17b81d6cc3e26ec501e24f1609615f2386f974b618119b7a7102319c330c31ac",
    "temperature_config.json": "9fce83f9c8b88e7ef7f9dbc27adb1a9bd927755dbb93ad67a687df14e44e2113",
    "tokenizer.json": "06b9509352d2af50381ab2247e083b80d32d5c0aba91c272ca9ff729b6a0e523",  # gitleaks:allow (a public file hash, not a secret)
    "tokenizer_config.json": "9cf04fffe3d8c3b85e439fb35c7acad0761ab51c422a8c4256d9f887c3a0be7d",  # gitleaks:allow (a public file hash, not a secret)
}
SHA256SUMS_SHA256 = "11f6fd372a17e35a61c71ae6f14945f9fdddb9ce4bd638f440836c351dc2cbeb"
# Files the download may hold without a pin: none of them is code or read by the helper.
UNPINNED_ALLOWED = {".gitattributes", "Bespoke-Labs-Logo.png"}
# The pins of requirements.txt, without pillow and huggingface_hub, which Colab already has.
PIP_PINS = (
    "transformers==5.17.0",
    "peft==0.21.0",
    "accelerate==1.15.0",
    "sentencepiece==0.2.2",
)

MODELS = {
    "nimble": "bespokelabs/bespoke-nimble-9b",
    "base": "qwen/qwen3.5-9b#adapter-off",
}
FIELD = "action"
QUESTION = "Which action gives your team the best chance to win the game?"
SEED = 1
MAX_INPUT_TOKENS = 8192  # the helper's limit; our prompts are a few hundred tokens
REPLY_LEAD = "Reply with JSON only, in this form:"
MAX_FAILURES_IN_A_ROW = 5
PILOT_PLAYS = 5  # 5 plays x 3 systems x 2 models = 30 prompts

# (play set, order): the case file, relative to the study folder, and the number of actions of
# the plays it supplies (None: every play).
ORDER_FILES = {
    ("200", "usual"): ("cases_200/cases.json", None),
    ("200", "reversed"): ("position/cases_reordered.json", 2),
    ("200", "rotation 2"): ("position/cases_rotation2.json", 3),
    ("200", "rotation 3"): ("position/cases_rotation3.json", 3),
    ("between", "usual"): ("cases_between/cases.json", None),
    ("between", "reversed"): ("cases_between/cases_reordered.json", 2),
    ("between", "rotation 2"): ("cases_between/cases_rotation2.json", 3),
    ("between", "rotation 3"): ("cases_between/cases_rotation3.json", 3),
}

# Items of the Colab rule that cannot apply to scoring, and why. mark_not_applicable() moves them
# out of the list of items a run could not record.
NO_TEXT = (
    "the helper writes no text: one forward pass reads the probability of each letter"
)
NOT_APPLICABLE = {
    "tokens": "tokens out: " + NO_TEXT,
    "time to first token": NO_TEXT,
    "tokens per second": NO_TEXT,
    "reasoning tokens": "the helper switches thinking off, and " + NO_TEXT,
    "time to first token per call (the server gives only its distribution)": "there is no server, and "
    + NO_TEXT,
}


def output_name(play_set, order):
    return f"nimble_{play_set}_{order.replace(' ', '')}.jsonl"


def context_for(prompt, actions):
    """The prompt without its last two lines, after checking they are the reply format for these actions."""
    lines = prompt.rstrip("\n").split("\n")
    form = '{"recommended_action": ' + " | ".join(f'"{a}"' for a in actions) + ","
    if (
        len(lines) < 4
        or lines[-3] != ""
        or lines[-2] != REPLY_LEAD
        or not lines[-1].startswith(form)
    ):
        raise ValueError(
            "the prompt does not end with the reply-format lines for its actions"
        )
    return "\n".join(lines[:-3])


def schema_for(actions):
    return {FIELD: {"type": "enum", "description": QUESTION, "choices": list(actions)}}


def plan(
    study=STUDY,
    models=tuple(MODELS),
    conditions=rt.CONDITIONS,
    case_ids=None,
    orders=None,
):
    """Every prompt as a dict. The model is the outermost loop, so each model runs in one stretch."""
    jobs = []
    for key in models:
        for (play_set, order), (rel, count) in ORDER_FILES.items():
            if orders is not None and (play_set, order) not in orders:
                continue
            cases = rt.load_cases(Path(study) / rel)
            for cond in conditions:
                for case in cases:
                    if count is not None and len(case["actions"]) != count:
                        continue
                    if case_ids is not None and case["case_id"] not in case_ids:
                        continue
                    actions = list(case["actions"])
                    jobs.append(
                        {
                            "model_key": key,
                            "model_id": MODELS[key],
                            "case_id": case["case_id"],
                            "condition": cond,
                            "seed": SEED,
                            "actions": actions,
                            "play_set": play_set,
                            "order": order,
                            "output": output_name(play_set, order),
                            "context": context_for(case["prompts"][cond], actions),
                            "schema": schema_for(actions),
                        }
                    )
    return jobs


def pilot_plan(study=STUDY, plays=PILOT_PLAYS):
    """The first plays of the 200, in the usual order, in all three systems, for both models."""
    first = rt.load_cases(Path(study) / ORDER_FILES[("200", "usual")][0])[:plays]
    return plan(
        study, case_ids={c["case_id"] for c in first}, orders={("200", "usual")}
    )


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def verify_download(directory):
    """What differs from the pins, as text. An empty list means the download may be imported."""
    directory = Path(directory)
    found = {
        p.relative_to(directory).as_posix()
        for p in directory.rglob("*")
        if p.is_file() and ".cache" not in p.relative_to(directory).parts
    }
    problems = [f"missing: {name}" for name in sorted(set(PINNED_SHA256) - found)]
    for name in sorted(found):
        if name in PINNED_SHA256:
            if sha256_file(directory / name) != PINNED_SHA256[name]:
                problems.append(f"changed: {name}")
        elif name == "SHA256SUMS":
            if sha256_file(directory / name) != SHA256SUMS_SHA256:
                problems.append("changed: SHA256SUMS")
        elif name not in UNPINNED_ALLOWED:
            problems.append(f"not pinned: {name}")
    return problems


def check_contract(directory):
    """The base model and revision the helper will load, against the pins here."""
    path = Path(directory) / "schema_config.json"
    if not path.is_file():
        return ["missing: schema_config.json, so the base model cannot be checked"]
    contract = json.loads(path.read_text(encoding="utf-8"))
    problems = []
    if contract.get("model") != BASE_REPO or contract.get("revision") != BASE_REVISION:
        problems.append(
            f"the helper would load {contract.get('model')} at {contract.get('revision')}"
        )
    if contract.get("max_length") != MAX_INPUT_TOKENS:
        problems.append(
            f"the helper's prompt limit is {contract.get('max_length')}, not {MAX_INPUT_TOKENS}"
        )
    return problems


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _base(job, run_info):
    keep = ("model_id", "case_id", "condition", "seed", "actions", "play_set", "order")
    return {k: job[k] for k in keep} | dict(run_info)


def record_for(job, result, elapsed_s, input_tokens, run_info):
    """One record in run_trial.py's form, from the helper's result for one prompt."""
    field = result["fields"][FIELD]
    action = result["output"][FIELD]
    return _base(job, run_info) | {
        "outcome": "ok" if action in job["actions"] else "bad_action",
        "recommended_action": action,
        "rationale": None,
        "probabilities": {a: field["probabilities"][a] for a in job["actions"]},
        "logits": {a: field["logits"][a] for a in job["actions"]},
        "temperature": result["temperature"],
        "input_tokens": input_tokens,
        "output_tokens": None,
        "elapsed_s": round(elapsed_s, 4),
        "attempts": 1,
        "call_error": None,
        "timestamp": _now(),
    }


def error_record(job, error, elapsed_s, run_info):
    return _base(job, run_info) | {
        "outcome": "call_error",
        "recommended_action": None,
        "rationale": None,
        "input_tokens": None,
        "output_tokens": None,
        "elapsed_s": round(elapsed_s, 4),
        "attempts": 1,
        "call_error": f"{type(error).__name__}: {error}"[:500],
        "timestamp": _now(),
    }


def _tokens_or_none(count_tokens, job):
    """The prompt's token count, or None: a failed count must not discard a finished score."""
    try:
        return count_tokens(job)
    except Exception:  # noqa: BLE001 - the record then shows input_tokens as None
        return None


def run(
    jobs, scorer, out_dir, count_tokens, run_info, adapter_off, log=print, every=200
):
    """Score each job that has no good record yet, appending its record to its file.

    scorer.score(context=..., schema=...) is the helper's call. adapter_off() is a context manager
    that switches the adapter off, for the base model's jobs. count_tokens(job) gives the prompt's
    length in tokens. A failed prompt gets a call_error record, and running again repeats it. The
    run stops on running out of card memory, or after MAX_FAILURES_IN_A_ROW failures in a row.
    Returns (scored, failed).
    """
    out_dir = Path(out_dir)
    done = {name: rt.read_done(out_dir / name) for name in {j["output"] for j in jobs}}
    todo = [j for j in jobs if rt.job_key(j) not in done[j["output"]]]
    log(f"{len(todo)} of {len(jobs)} prompts to score")
    scored = failed = in_a_row = 0
    for i, job in enumerate(todo, 1):
        switch = (
            adapter_off() if job["model_key"] == "base" else contextlib.nullcontext()
        )
        start = time.perf_counter()
        try:
            with switch:
                result = scorer.score(context=job["context"], schema=job["schema"])
            elapsed = time.perf_counter() - start
            rec = record_for(
                job, result, elapsed, _tokens_or_none(count_tokens, job), run_info
            )
            scored += 1
            in_a_row = 0
        except Exception as error:  # noqa: BLE001 - every failure is recorded, then judged below
            if type(error).__name__ == "OutOfMemoryError":
                raise
            rec = error_record(job, error, time.perf_counter() - start, run_info)
            failed += 1
            in_a_row += 1
        with open(out_dir / job["output"], "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        if in_a_row >= MAX_FAILURES_IN_A_ROW:
            raise RuntimeError(
                f"{in_a_row} prompts failed in a row; the last error: {rec['call_error']}"
            )
        if i % every == 0:
            log(f"  {i} of {len(todo)} done")
    return scored, failed


def read_records(out_dir):
    """The latest record of each prompt, from every results file in out_dir."""
    records = []
    for play_set, order in ORDER_FILES:
        records += list(
            rt.latest_records(Path(out_dir) / output_name(play_set, order)).values()
        )
    return records


def mark_not_applicable(summary):
    """Move the Colab rule's items that cannot apply to scoring out of the not-recorded list."""
    summary["not_applicable"] = {
        k: v for k, v in NOT_APPLICABLE.items() if k in summary["not_recorded"]
    }
    summary["not_recorded"] = [
        k for k in summary["not_recorded"] if k not in NOT_APPLICABLE
    ]
    return summary


def charge_run_time(summary, cu_per_hour, usd_per_cu):
    """For one model's figures: compute units and cost for its own run time only."""
    hours = summary["inference_time_s"] / 3600
    units = cu_per_hour * hours if cu_per_hour else None
    usd = units * usd_per_cu if units is not None and usd_per_cu else None
    valid = summary["valid_replies"]
    summary.update(
        session_hours=None,
        compute_units=units,
        cost_usd=usd,
        cost_usd_per_valid_decision=usd / valid if usd is not None and valid else None,
        cost_note="compute units and cost count this model's run time only, not loading or idle time",
    )
    return summary
