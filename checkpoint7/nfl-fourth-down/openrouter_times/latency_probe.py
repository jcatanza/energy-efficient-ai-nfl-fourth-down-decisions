"""Three OpenRouter calls that show what OpenRouter's own call times measure.

Lu Zhu asked on 13 November 2026 which latency figures to keep with our results. OpenRouter
keeps a record of every call, with three times in milliseconds: latency, generation_time and
moderation_latency. Its documentation does not say what each one measures. This script sends
three calls on play c01 of the 200 test plays, in condition C (plus success chances), with
seed 1, and sets OpenRouter's times beside our own clock:

  1. Ministral 8B, sent exactly as run_trial.py sends it, without streaming. Our clock gives
     the whole wait, as elapsed_s does in the study's records.
  2. Ministral 8B again, streamed. A streamed reply arrives in pieces as the model writes it,
     so our clock also gives the wait for the first piece.
  3. Gemma 4 26B A4B with reasoning on, streamed. Our clock gives the wait for the first
     thinking piece, the wait for the first answer piece and the whole wait.

After each call the script reads OpenRouter's record of it, waiting a few seconds first,
because the record appears only after the call ends. It keeps only the time and token fields
of the record, plus the names of all its fields; account fields are not saved.

Its results are in probe_2026-11-14.json beside it. Study log entry 40 reads them, and
run_trial.py now saves two of the times. To run it again from the repo root (the key is read
from KEY_FILE and never printed):

    uvx --with requests python -I checkpoint7/nfl-fourth-down/openrouter_times/latency_probe.py \\
        KEY_FILE checkpoint7/nfl-fourth-down OUT_JSON
"""

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

GENERATION_URL = "https://openrouter.ai/api/v1/generation"
KEEP = {
    "id",
    "model",
    "provider_name",
    "streamed",
    "cancelled",
    "finish_reason",
    "tokens_prompt",
    "tokens_completion",
    "native_tokens_prompt",
    "native_tokens_completion",
    "native_tokens_reasoning",
    "total_cost",
    "created_at",
}
TIME_WORDS = ("latency", "time", "throughput", "speed")


def kept_fields(data):
    """The time and token fields of OpenRouter's record, and the names of every field."""
    kept = {
        k: v
        for k, v in data.items()
        if k in KEEP or any(word in k.lower() for word in TIME_WORDS)
    }
    kept["all_field_names"] = sorted(data)
    return kept


def generation_record(gen_id, key, rt):
    """OpenRouter's record of one call, and how long the last fetch of it took."""
    import requests

    headers = {"Authorization": f"Bearer {key}"}
    fetch_s, last_error = None, None
    for wait in (3, 5, 10, 20, 30):
        time.sleep(wait)
        started = time.monotonic()
        resp = requests.get(
            GENERATION_URL, params={"id": gen_id}, headers=headers, timeout=30
        )
        fetch_s = round(time.monotonic() - started, 3)
        if resp.ok:
            return kept_fields(resp.json()["data"]), fetch_s, None
        last_error = f"HTTP {resp.status_code}: {rt.redact(resp.text[:300])}"
    return None, fetch_s, last_error


def plain_call(payload, key, rt):
    """Call 1: the runner's own post, timed the way run_job times it."""
    started = time.monotonic()
    body = rt.post_once(payload, key)
    total = time.monotonic() - started
    usage = body.get("usage") or {}
    content = ((body.get("choices") or [{}])[0].get("message") or {}).get("content")
    return {
        "gen_id": body.get("id"),
        "streamed": False,
        "our_total_s": round(total, 3),
        "usage": usage,
        "answer": content,
    }


def streamed_call(payload, key, rt):
    """Calls 2 and 3: the same payload, streamed, with a clock mark at each first piece."""
    import requests

    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    started = time.monotonic()
    marks, gen_id, usage, answer, thinking_chars = {}, None, None, [], 0

    def since():
        return round(time.monotonic() - started, 3)

    with requests.post(
        rt.OPENROUTER_URL,
        headers=headers,
        json=dict(payload, stream=True),
        stream=True,
        timeout=rt.REQUEST_TIMEOUT_S,
    ) as resp:
        marks["our_headers_s"] = since()
        if not resp.ok:
            raise RuntimeError(f"HTTP {resp.status_code}: {rt.redact(resp.text[:300])}")
        for line in resp.iter_lines(chunk_size=64, decode_unicode=True):
            if not line or line.startswith(":"):
                continue
            if not line.startswith("data: "):
                continue
            data = line[len("data: ") :]
            if data == "[DONE]":
                break
            chunk = json.loads(data)
            now = since()
            marks.setdefault("our_first_chunk_s", now)
            gen_id = gen_id or chunk.get("id")
            if chunk.get("usage"):
                usage = chunk["usage"]
            for choice in chunk.get("choices") or []:
                delta = choice.get("delta") or {}
                if delta.get("reasoning"):
                    marks.setdefault("our_first_thinking_s", now)
                    thinking_chars += len(delta["reasoning"])
                if delta.get("content"):
                    marks.setdefault("our_first_answer_s", now)
                    answer.append(delta["content"])
    marks["our_total_s"] = since()
    return {
        "gen_id": gen_id,
        "streamed": True,
        **marks,
        "thinking_characters": thinking_chars,
        "usage": usage,
        "answer": "".join(answer),
    }


def main(argv):
    if len(argv) != 4:
        sys.exit(__doc__)
    key_file, study, out = Path(argv[1]), Path(argv[2]).resolve(), Path(argv[3])
    sys.path.insert(0, str(study))
    import run_trial as rt

    key = rt.load_key(key_file)
    case = rt.load_cases(study / "cases_200" / "cases.json")[0]
    models = dict(rt.ALL_MODELS)

    def payload_for(model_id):
        job = rt.plan(
            [case],
            models=((model_id, models[model_id]),),
            conditions=("components",),
            seeds=(1,),
        )[0]
        return rt.build_payload(job)

    plan = (
        ("1", "mistralai/ministral-8b-2512", plain_call),
        ("2", "mistralai/ministral-8b-2512", streamed_call),
        ("3", "google/gemma-4-26b-a4b-it", streamed_call),
    )
    calls = []
    for label, model_id, send in plan:
        payload = payload_for(model_id)
        record = {
            "call": label,
            "model_id": model_id,
            "case_id": case["case_id"],
            "condition": "components",
            "settings": {
                k: payload.get(k)
                for k in ("max_tokens", "seed", "provider", "reasoning")
            },
            "sent_at": datetime.now(timezone.utc).isoformat(),
        }
        try:
            record.update(send(payload, key, rt))
        except Exception as e:  # keep going: the other calls still teach something
            record["call_error"] = f"{type(e).__name__}: {rt.redact(str(e))[:300]}"
            calls.append(record)
            print(f"call {label}: {record['call_error']}")
            continue
        stats, fetch_s, error = generation_record(record["gen_id"], key, rt)
        record.update(openrouter=stats, record_fetch_s=fetch_s, record_error=error)
        calls.append(record)
        print(f"call {label} done: {model_id}, our total {record['our_total_s']} s")
    out.write_text(
        json.dumps({"script": "latency_probe.py", "calls": calls}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {out}")


if __name__ == "__main__":
    main(sys.argv)
