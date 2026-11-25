"""Run the NFL fourth-down trial: send each case's prompt to the small models.

The first trial's plan was 50 cases x 3 conditions x 7 models x 3 seeds = 3,150 calls. From
12 November 2026 a run leaves out the retired models (RETIRED below) unless --models names
them, so since 15 November the default plan has 4 models and 1,800 calls on the 50 cases. The script sends
only `prompts[condition]` from cases/cases.json. It never reads key.json, so the answer key
cannot leak into a prompt.

Each reply gets a plain check of two fields and one outcome:

    ok             valid JSON with "recommended_action" (one of the case's actions) and a "rationale"
    empty          the model returned no text
    not_json       the text holds no JSON object
    missing_field  "recommended_action" or "rationale" is absent, or "rationale" is not text
    bad_action     "recommended_action" is not one of the actions the case offers
    call_error     the call failed (network, HTTP error) after the retries

An invalid reply (not "ok") is a result of its own and is never retried. Only failed calls are
retried: timeouts, HTTP 429 and HTTP 5xx, with a wait between attempts. A call that still fails
is recorded as call_error, and --resume repeats it.

Each attempt waits up to 300 seconds for the server to send something (--timeout changes it).
OpenRouter keeps the connection alive while a model thinks, so there the limit only stops a
silent connection: Qwen3.5-9B's replies of up to 1,377 seconds came back. A local vLLM server
sends nothing until the reply is complete, so there the limit caps the whole reply, and a
reasoning model needs a longer one (study log entry 63).

Results go to one JSON Lines file, one record per call, appended as each call finishes. So a
stopped run loses nothing, and --resume sends only the calls that have no record yet.
A repeated call leaves its failed record in the file, so score with latest_records(), which
keeps the last record of each call.

From 14 November 2026 (study log entry 40) a record also keeps generation_id, the ID the server
gave the reply. After the last call of a run on OpenRouter, the runner reads OpenRouter's own
record of every call in the file that has an ID and no times yet, so a stopped run gets its
times on the next run. It adds two of OpenRouter's times, in milliseconds, to the call's record:

    openrouter_latency_ms          the wait until the model wrote its first piece, thinking included
    openrouter_generation_time_ms  OpenRouter's time for the whole call; it overlaps the latency,
                                   so the two are never added

A record OpenRouter has not returned after the last wait keeps generation_id and gets no times.

    export OPENROUTER_API_KEY=...        # or: --key-file PATH to a JSON file holding it
    python run_trial.py --dry-run                      # count the calls, send nothing
    python run_trial.py --limit 1 --output /tmp/t.jsonl     # one test call
    python run_trial.py                                # the whole trial
    python run_trial.py --resume                       # after a stop

The seven models and their provider pins are the ones from the oil work
(checkpoint3/multi_model_runner.py). tests/test_nfl_runner.py checks that they still match.
"""

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES_JSON = HERE / "cases" / "cases.json"
DEFAULT_OUTPUT = HERE / "results" / "trial.jsonl"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
GENERATION_URL = "https://openrouter.ai/api/v1/generation"
# OpenRouter writes its record of a call a few seconds after the call ends, so the runner waits
# before each pass over the calls whose record has not come back yet.
GENERATION_WAITS_S = (3, 5, 10, 20)
# OpenRouter's field -> the name it gets in our record (milliseconds).
OPENROUTER_TIMES = {
    "latency": "openrouter_latency_ms",
    "generation_time": "openrouter_generation_time_ms",
}

# The decoding settings of the oil work's run of these seven models (temperature 0.7, seeds 1 to 3).
# The scope does not state them. Joseph Catanzarite confirmed them on 8 November 2026.
TEMPERATURE = 0.7
MAX_TOKENS = 1500
SEEDS = (1, 2, 3)
CONDITIONS = ("none", "components", "full")
# System G (Joseph Catanzarite, 16 November 2026): system C's prompt plus Lu Zhu's expected
# points and risk labels, built by system_g/build_g_inputs.py. The two heuristics trials
# (17 November 2026, study log entry 54): system B's or system C's prompt plus System H's
# heuristics page, built by rules_page/build_heuristics_prompts.py. G without its two risk
# labels (Joseph Catanzarite, 25 November 2026): G's prompt with the expected points alone,
# also built by system_g/build_g_inputs.py, to split G's change from system C into its two parts.
# Each runs only when --conditions names it, so a default run still sends systems B, C and D alone.
EXTRA_CONDITIONS = ("risk", "heuristics_b", "heuristics_c", "risk_no_labels")
REQUEST_TIMEOUT_S = 300
RETRY_DELAYS_S = (2, 4, 8, 16, 32, 64)
MAX_RETRY_AFTER_S = 60
DEFAULT_WORKERS = 8

# (OpenRouter model ID, provider pin). The pin is sent as provider={"order": pin,
# "allow_fallbacks": False}, so a call never runs on a host we did not choose.
MODELS = (
    ("qwen/qwen-2.5-7b-instruct", ("phala",)),
    ("google/gemma-3-4b-it", ("deepinfra/bf16", "parasail/bf16")),
    ("meta-llama/llama-3.2-3b-instruct", ("parasail/bf16",)),
    ("meta-llama/llama-3.2-1b-instruct", ("cloudflare",)),
    ("meta-llama/llama-3.1-8b-instruct", ("deepinfra/fp8", "coreweave/bf16")),
    ("mistralai/ministral-8b-2512", ("mistral",)),
    ("cohere/command-r7b-12-2024", ("cohere",)),
)

# Ian's systems E and F: one large proprietary model from each company, each on its own
# company's host. Neither accepts a temperature, so none is sent and each runs at its default.
# Both reason before they answer and are billed for it, so the output limit is raised from
# 1,500 to keep a reply from being cut off. A seed is sent; a host that ignores it ignores it.
LARGE_MODELS = (
    ("anthropic/claude-opus-5.5", ("anthropic",)),
    ("openai/gpt-5.6-sol", ("openai",)),
)
LARGE_MAX_TOKENS = 16000

# Phase 3: small open-weight reasoning models. They accept a temperature, so they keep the
# small models' 0.7; reasoning is switched on explicitly and the output limit is raised so the
# working is not cut off. Each pin is a 16-bit (bf16) host that honours the seed where one exists;
# Nemotron is served only at fp8. The "#reasoning-off" entry is a control: the same Qwen model
# with reasoning switched off. API_MODEL maps such a label to the model OpenRouter knows.
REASONING_MODELS = (
    ("qwen/qwen3.5-9b", ("deepinfra/bf16", "parasail/bf16")),
    ("ibm-granite/granite-4.2-8b", ("coreweave/bf16", "deepinfra/bf16")),
    ("google/gemma-4-26b-a4b-it", ("coreweave/bf16", "parasail/bf16")),
    ("openai/gpt-oss-20b", ("deepinfra/bf16",)),
    ("nvidia/nemotron-3-nano-30b-a3b", ("nebius/fp8",)),
    ("qwen/qwen3.5-9b#reasoning-off", ("deepinfra/bf16", "parasail/bf16")),
)
REASONING_OFF = {"qwen/qwen3.5-9b#reasoning-off"}
API_MODEL = {"qwen/qwen3.5-9b#reasoning-off": "qwen/qwen3.5-9b"}
ALL_MODELS = MODELS + LARGE_MODELS + REASONING_MODELS

# Models that get no new calls. Joseph Catanzarite retired Llama 3.2 1B on 12 November 2026
# (study log entry 27): its choices follow its random seed rather than the play. A retired model
# stays in MODELS, so its earlier replies are still read and scored. A run sends it calls only
# when --models names it. On 15 November 2026 he took Llama 3.2 3B and Command R7B out of the
# study as well; neither is reliable in any system.
RETIRED = {
    "meta-llama/llama-3.2-1b-instruct",
    "meta-llama/llama-3.2-3b-instruct",
    "cohere/command-r7b-12-2024",
}
ACTIVE_MODELS = tuple(m for m in MODELS if m[0] not in RETIRED)

# HTTP statuses that stop the whole run: the key is wrong or the credits are gone.
FATAL_STATUSES = (401, 402)
_ACCOUNT_ID_RE = re.compile(r'("user_id\\*"\s*:\s*\\*")[^"\\]*')


class RetryableError(Exception):
    def __init__(self, message, retry_after_s=None):
        super().__init__(message)
        self.retry_after_s = retry_after_s


class PermanentError(Exception):
    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


def redact(text):
    """Strip OpenRouter account identifiers from response text before it is stored."""
    return _ACCOUNT_ID_RE.sub(r"\1[redacted]", text)


# ---------------------------------------------------------------- the plan


def load_cases(path=CASES_JSON, conditions=CONDITIONS):
    cases = json.loads(Path(path).read_text(encoding="utf-8"))["cases"]
    ids = [c["case_id"] for c in cases]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate case IDs in " + str(path))
    for c in cases:
        for cond in conditions:
            if not isinstance(c["prompts"].get(cond), str) or not c["prompts"][cond]:
                raise ValueError(f"{c['case_id']} has no {cond} prompt")
    return cases


def plan(cases, models=ACTIVE_MODELS, conditions=CONDITIONS, seeds=SEEDS):
    """Every call as a dict. Seed is the outermost loop, so a stopped run holds whole seeds."""
    jobs = []
    for seed in seeds:
        for cond in conditions:
            for case in cases:
                for model_id, pin in models:
                    jobs.append(
                        {
                            "case_id": case["case_id"],
                            "condition": cond,
                            "model_id": model_id,
                            "provider_pin": list(pin),
                            "seed": seed,
                            "actions": list(case["actions"]),
                            "prompt": case["prompts"][cond],
                        }
                    )
    return jobs


def apply_pins(models, overrides):
    """The models with some provider pins replaced, for one run.

    Each override reads MODEL=HOST or MODEL=HOST,HOST. The heuristics trials use it to move
    gpt-oss-20b from DeepInfra, which refused 52 of its system G calls at first, to DekaLLM
    (study log entry 54). The model table above keeps the pins of the earlier runs.
    """
    pins = {}
    for item in overrides:
        model, sep, hosts = item.partition("=")
        hosts = tuple(h.strip() for h in hosts.split(",") if h.strip())
        if not sep or not model or not hosts:
            raise ValueError(f"a pin reads MODEL=HOST[,HOST]: {item!r}")
        if model not in {m for m, _ in models}:
            raise ValueError(f"{model} is not among this run's models")
        pins[model] = hosts
    return tuple((m, pins.get(m, pin)) for m, pin in models)


def job_key(job_or_record):
    r = job_or_record
    return (r["model_id"], r["case_id"], r["condition"], r["seed"])


def latest_records(path):
    """One record per call: the last one written. A repeated call leaves its failed record behind."""
    latest = {}
    p = Path(path)
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                latest[job_key(rec)] = rec
    return latest


def read_done(path):
    """Keys of the calls whose latest record has no call error."""
    return {k for k, r in latest_records(path).items() if r.get("call_error") is None}


# ---------------------------------------------------------------- reading a reply


def _json_object(raw):
    """The first JSON object in the text, or None. Models sometimes wrap it in code fences."""
    try:
        value = json.loads(raw)
    except ValueError:
        start, end = raw.find("{"), raw.rfind("}")
        if start == -1 or end <= start:
            return None
        try:
            value = json.loads(raw[start : end + 1])
        except ValueError:
            return None
    return value if isinstance(value, dict) else None


def check_reply(raw, actions):
    """Return (outcome, recommended_action, rationale). See the outcomes in the module docstring."""
    if not isinstance(raw, str) or not raw.strip():
        return "empty", None, None
    obj = _json_object(raw)
    if obj is None:
        return "not_json", None, None
    action, rationale = obj.get("recommended_action"), obj.get("rationale")
    if (
        "recommended_action" not in obj
        or not isinstance(rationale, str)
        or not rationale.strip()
    ):
        return "missing_field", None, None
    if not isinstance(action, str) or action not in actions:
        return "bad_action", action if isinstance(action, str) else None, rationale
    return "ok", action, rationale


# ---------------------------------------------------------------- one call


def build_payload(job):
    """What is sent: the prompt as the only message, plain sampling settings and the provider pin.

    There is no system message and no JSON mode. Only the reasoning models get a reasoning field.
    """
    payload = {
        "model": job["model_id"],
        "messages": [{"role": "user", "content": job["prompt"]}],
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
        "seed": job["seed"],
        "provider": {"order": job["provider_pin"], "allow_fallbacks": False},
    }
    if job["model_id"] in {m for m, _ in LARGE_MODELS}:
        del payload["temperature"]
        payload["max_tokens"] = LARGE_MAX_TOKENS
    if job["model_id"] in {m for m, _ in REASONING_MODELS}:
        payload["model"] = API_MODEL.get(job["model_id"], job["model_id"])
        payload["max_tokens"] = LARGE_MAX_TOKENS
        payload["reasoning"] = {"enabled": job["model_id"] not in REASONING_OFF}
    return payload


def post_once(payload, api_key, url=OPENROUTER_URL, timeout=REQUEST_TIMEOUT_S):
    """One HTTP attempt to url (OpenRouter unless --server names another).

    timeout is the longest wait, in seconds, for the server to send anything.
    Raises RetryableError for transient failures, PermanentError otherwise.
    """
    import requests

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
    except (requests.Timeout, requests.ConnectionError) as e:
        raise RetryableError(type(e).__name__)
    if resp.status_code == 429 or resp.status_code >= 500:
        wait = resp.headers.get("Retry-After")
        raise RetryableError(
            f"HTTP {resp.status_code}: {redact(resp.text[:500])}",
            float(wait) if wait and wait.isdigit() else None,
        )
    if not resp.ok:
        raise PermanentError(
            f"HTTP {resp.status_code}: {redact(resp.text[:500])}", resp.status_code
        )
    try:
        body = resp.json()
    except ValueError:
        raise RetryableError("the response was not JSON")
    if "choices" not in body and isinstance(body.get("error"), dict):
        code = body["error"].get("code")
        message = (
            f"upstream error {code}: {redact(str(body['error'].get('message'))[:300])}"
        )
        if isinstance(code, int) and (code == 429 or code >= 500):
            raise RetryableError(message)
        raise PermanentError(message)
    return body


def call_with_retry(post, payload, sleep=time.sleep):
    """Return (body, attempts). Retry transient failures; raise the last error when they run out."""
    attempts = len(RETRY_DELAYS_S) + 1
    for attempt in range(1, attempts + 1):
        try:
            return post(payload), attempt
        except RetryableError as e:
            if attempt == attempts:
                e.attempts = attempt
                raise
            wait = RETRY_DELAYS_S[attempt - 1]
            if e.retry_after_s is not None:
                wait = max(wait, min(e.retry_after_s, MAX_RETRY_AFTER_S))
            sleep(wait)
        except Exception as e:
            e.attempts = attempt
            raise


def run_job(job, post, code_version=None, sleep=time.sleep, server=OPENROUTER_URL):
    """Send one call and return its record. Never raises for a failed call.

    A server other than OpenRouter gets no provider pin, which only OpenRouter reads.
    Records written before 10 November 2026 have no "server" field; all of them came
    from OpenRouter, so read the field with rec.get("server", OPENROUTER_URL).

    A vLLM server does not read OpenRouter's reasoning field. It switches a model's
    thinking on or off through the chat template, so the field becomes
    chat_template_kwargs={"enable_thinking": ...} there (Gemma 4 and Qwen3.5 read it).
    """
    payload = build_payload(job)
    if server != OPENROUTER_URL:
        del payload["provider"]
        reasoning = payload.pop("reasoning", None)
        if reasoning is not None:
            payload["chat_template_kwargs"] = {"enable_thinking": reasoning["enabled"]}
    started = time.monotonic()
    rec = {
        "case_id": job["case_id"],
        "condition": job["condition"],
        "model_id": job["model_id"],
        "seed": job["seed"],
        "prompt_sha256": hashlib.sha256(job["prompt"].encode()).hexdigest(),
        "decoding_params": {
            k: payload.get(k)
            for k in (
                "temperature",
                "max_tokens",
                "seed",
                "provider",
                "reasoning",
                "chat_template_kwargs",
            )
        },
        "code_version": code_version,
        "server": server,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    try:
        body, attempts = call_with_retry(post, payload, sleep)
    except Exception as e:
        rec.update(
            outcome="call_error",
            call_error=f"{type(e).__name__}: {redact(str(e))[:500]}",
            fatal=isinstance(e, PermanentError) and e.status in FATAL_STATUSES,
            attempts=getattr(e, "attempts", 1),
            elapsed_s=round(time.monotonic() - started, 2),
        )
        return rec
    choice = (body.get("choices") or [{}])[0]
    message = choice.get("message") or {}
    raw = message.get("content")
    outcome, action, rationale = check_reply(raw, job["actions"])
    usage = body.get("usage") or {}
    rec.update(
        outcome=outcome,
        call_error=None,
        recommended_action=action,
        rationale=rationale,
        raw_output=raw,
        finish_reason=choice.get("finish_reason"),
        attempts=attempts,
        provider=body.get("provider"),
        resolved_model=body.get("model"),
        input_tokens=usage.get("prompt_tokens"),
        output_tokens=usage.get("completion_tokens"),
        reasoning_tokens=(usage.get("completion_tokens_details") or {}).get(
            "reasoning_tokens"
        ),
        cost_usd=usage.get("cost"),
        generation_id=body.get("id"),
        # vLLM renamed reasoning_content to reasoning; OpenRouter uses reasoning.
        reasoning_text=message.get("reasoning") or message.get("reasoning_content"),
        elapsed_s=round(time.monotonic() - started, 2),
    )
    return rec


# ---------------------------------------------------------------- the run


def load_key(key_file=None):
    if os.environ.get("OPENROUTER_API_KEY"):
        return os.environ["OPENROUTER_API_KEY"]
    if key_file:
        return json.loads(Path(key_file).read_text())["OPENROUTER_API_KEY"]
    sys.exit(
        "Set OPENROUTER_API_KEY, or give --key-file PATH to a JSON file that holds it."
    )


def code_version():
    def git(*args):
        done = subprocess.run(
            ["git", *args], cwd=HERE, capture_output=True, text=True, check=True
        )
        return done.stdout.strip()

    try:
        return {
            "commit": git("rev-parse", "HEAD"),
            "dirty": bool(git("status", "--porcelain")),
        }
    except (OSError, subprocess.CalledProcessError):
        return None


def get_generation(generation_id, api_key):
    """OpenRouter's record of one call, or None while OpenRouter has not written it yet."""
    import requests

    resp = requests.get(
        GENERATION_URL,
        params={"id": generation_id},
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=30,
    )
    if resp.status_code == 404:
        return None
    if not resp.ok:
        raise RetryableError(f"HTTP {resp.status_code}: {redact(resp.text[:300])}")
    return resp.json().get("data")


def fetch_times(ids, get, workers=DEFAULT_WORKERS, sleep=time.sleep):
    """({generation ID: {our field: milliseconds}}, {error: count}) for the calls OpenRouter returns.

    get(generation_id) returns OpenRouter's record, or None while it is not ready. Each wait in
    GENERATION_WAITS_S comes before one pass over the IDs still missing.
    """
    found, errors = {}, Counter()
    left = list(dict.fromkeys(i for i in ids if i))

    def one(generation_id):
        try:
            return generation_id, get(generation_id), None
        except Exception as e:
            return generation_id, None, f"{type(e).__name__}: {redact(str(e))[:200]}"

    for wait in GENERATION_WAITS_S:
        if not left:
            break
        sleep(wait)
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            for generation_id, data, error in pool.map(one, left):
                if data:
                    found[generation_id] = {
                        ours: data.get(theirs)
                        for theirs, ours in OPENROUTER_TIMES.items()
                    }
                elif error and wait == GENERATION_WAITS_S[-1]:
                    errors[error] += 1
        left = [i for i in left if i not in found]
    return found, errors


def records_without_times(output):
    """Generation IDs of the OpenRouter records in output that have no OpenRouter times yet.

    A record from before 10 November 2026 has no "server" field and came from OpenRouter, but
    it has no generation ID either, so it is never looked up.
    """
    ids = []
    for line in Path(output).read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            if (
                rec.get("generation_id")
                and rec.get("server", OPENROUTER_URL) == OPENROUTER_URL
                and any(k not in rec for k in OPENROUTER_TIMES.values())
            ):
                ids.append(rec["generation_id"])
    return ids


def add_times(output, times):
    """Write OpenRouter's times into the records of those calls; return how many got them.

    The file is written to a temporary copy and then swapped in, so a stop midway leaves the old
    file whole. A line that gets no times is copied unchanged, byte for byte.
    """
    if not times:
        return 0
    path = Path(output)
    added, lines = 0, []
    for line in path.read_text(encoding="utf-8").splitlines(keepends=True):
        if line.strip():
            rec = json.loads(line)
            new = times.get(rec.get("generation_id"))
            if new and any(k not in rec for k in new):
                rec.update(new)
                line = json.dumps(rec, ensure_ascii=False) + "\n"
                added += 1
        lines.append(line)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text("".join(lines), encoding="utf-8")
    os.replace(temporary, path)
    return added


def run(
    jobs,
    output,
    api_key,
    workers=DEFAULT_WORKERS,
    url=OPENROUTER_URL,
    timeout=REQUEST_TIMEOUT_S,
):
    """Send the jobs on several threads and append each record to output as it arrives.

    Each record notes the server it came from, so replies from OpenRouter and from a
    Colab copy of a model are never mixed up. After the last call on OpenRouter, OpenRouter's
    own times for each call are added to its record (add_times). timeout is each attempt's
    wait, in seconds (post_once).
    """
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    lock, stop = threading.Lock(), threading.Event()
    version = code_version()

    def post(payload):
        return post_once(payload, api_key, url, timeout)

    seen = Counter()

    def work(job):
        if stop.is_set():
            return None
        rec = run_job(job, post, version, server=url)
        with lock:
            with output.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            seen[rec["outcome"]] += 1
            if rec.get("fatal"):
                stop.set()
            n = sum(seen.values())
            if n % 50 == 0 or rec.get("fatal"):
                print(f"  {n}/{len(jobs)} done: {dict(seen)}", flush=True)
        return rec

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(work, jobs))
    if stop.is_set():
        print(
            "Stopped early: the key was refused or the credits ran out (HTTP 401 or 402)."
        )
    elif url == OPENROUTER_URL and output.exists():
        try:
            add_openrouter_times(output, api_key, workers)
        except (
            Exception
        ) as e:  # every call is already saved; a lookup must not fail the run
            print(
                f"OpenRouter's times not added: {type(e).__name__}: {redact(str(e))[:200]}"
            )
    return seen


def add_openrouter_times(output, api_key, workers=DEFAULT_WORKERS):
    """Look up OpenRouter's times for every record in output that lacks them, and add them."""
    ids = records_without_times(output)
    if not ids:
        return 0
    times, errors = fetch_times(ids, lambda i: get_generation(i, api_key), workers)
    added = add_times(output, times)
    print(f"OpenRouter's times added to {added} of {len(ids)} records")
    for error, n in errors.most_common():
        print(f"  {n} records not read: {error}")
    return added


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cases", default=str(CASES_JSON), help="the cases.json to read")
    ap.add_argument(
        "--output", default=str(DEFAULT_OUTPUT), help="the JSON Lines results file"
    )
    ap.add_argument("--models", nargs="+", help="only these model IDs")
    ap.add_argument("--conditions", nargs="+", choices=CONDITIONS + EXTRA_CONDITIONS)
    ap.add_argument(
        "--case-ids", nargs="+", help="only these case IDs, such as c01 c02"
    )
    ap.add_argument("--seeds", nargs="+", type=int)
    ap.add_argument(
        "--pin",
        nargs="+",
        metavar="MODEL=HOST[,HOST]",
        help="replace a model's provider pin for this run only",
    )
    ap.add_argument("--limit", type=int, help="send at most this many calls")
    ap.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    ap.add_argument("--key-file", help="a JSON file with an OPENROUTER_API_KEY entry")
    ap.add_argument(
        "--resume", action="store_true", help="skip calls that already have a record"
    )
    ap.add_argument(
        "--dry-run", action="store_true", help="count the calls and send nothing"
    )
    ap.add_argument(
        "--server",
        default=OPENROUTER_URL,
        help="the chat-completions address to call; for a local vLLM copy of a model,"
        " such as http://localhost:8000/v1/chat/completions (no key needed)",
    )
    ap.add_argument(
        "--timeout",
        type=float,
        default=REQUEST_TIMEOUT_S,
        help="seconds each attempt waits for the server to send anything"
        f" (default {REQUEST_TIMEOUT_S}); a local vLLM server sends nothing until the"
        " reply is complete, so a reasoning model there needs more",
    )
    args = ap.parse_args()
    if not (0 < args.timeout < float("inf")):  # also refuses nan
        ap.error("--timeout must be more than 0 seconds")

    conditions = (
        tuple(dict.fromkeys(args.conditions)) if args.conditions else CONDITIONS
    )
    cases = load_cases(args.cases, conditions)
    if args.case_ids:
        unknown = set(args.case_ids) - {c["case_id"] for c in cases}
        if unknown:
            ap.error(f"unknown case IDs: {sorted(unknown)}")
        cases = [c for c in cases if c["case_id"] in args.case_ids]
    models = ACTIVE_MODELS
    if args.models:
        unknown = set(args.models) - {m for m, _ in ALL_MODELS}
        if unknown:
            ap.error(f"unknown model IDs: {sorted(unknown)}")
        models = tuple(m for m in ALL_MODELS if m[0] in args.models)
    if args.pin:
        try:
            models = apply_pins(models, args.pin)
        except ValueError as error:
            ap.error(str(error))
    seeds = tuple(dict.fromkeys(args.seeds)) if args.seeds else SEEDS
    jobs = plan(cases, models, conditions, seeds)

    out = Path(args.output)
    if out.exists() and out.stat().st_size and not args.resume and not args.dry_run:
        ap.error(
            f"{out} already holds results; use --resume to continue or pick another --output"
        )
    if args.resume:
        done = read_done(out)
        jobs = [j for j in jobs if job_key(j) not in done]
    if args.limit is not None:
        jobs = jobs[: args.limit]

    per_model = Counter(j["model_id"] for j in jobs)
    print(f"{len(jobs)} calls to send; per model: {dict(per_model)}")
    if args.dry_run or not jobs:
        return
    if args.server == OPENROUTER_URL:
        key = load_key(args.key_file)
    else:
        key = "NOT-USED"  # a local vLLM server asks for no key
    seen = run(jobs, out, key, args.workers, url=args.server, timeout=args.timeout)
    print(f"finished: {dict(seen)}")


if __name__ == "__main__":
    main()
