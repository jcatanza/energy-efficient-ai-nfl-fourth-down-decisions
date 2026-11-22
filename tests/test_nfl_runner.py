"""
Offline tests for checkpoint7/nfl-fourth-down/run_trial.py. No network and no API key: the HTTP
call is replaced by a fake function.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import json
import os
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUN_DIR = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(RUN_DIR))
sys.path.insert(0, str(ROOT / "checkpoint3"))

import run_trial as rt  # noqa: E402

TWO = ["try_for_first_down", "field_goal"]
THREE = TWO + ["punt"]


def reply(action="field_goal", rationale="Take the points."):
    return json.dumps({"recommended_action": action, "rationale": rationale})


def body(content, finish="stop"):
    return {
        "choices": [{"message": {"content": content}, "finish_reason": finish}],
        "usage": {"prompt_tokens": 200, "completion_tokens": 30},
        "provider": "Phala",
        "model": "qwen/qwen-2.5-7b-instruct",
    }


JOB = {
    "case_id": "c01",
    "condition": "none",
    "model_id": "qwen/qwen-2.5-7b-instruct",
    "provider_pin": ["phala"],
    "seed": 2,
    "actions": TWO,
    "prompt": "Choose.",
}


class CheckReply(unittest.TestCase):
    def test_valid_reply(self):
        self.assertEqual(
            rt.check_reply(reply(), TWO), ("ok", "field_goal", "Take the points.")
        )

    def test_reply_wrapped_in_code_fence_is_read(self):
        raw = "```json\n" + reply() + "\n```"
        self.assertEqual(rt.check_reply(raw, TWO)[0], "ok")

    def test_empty(self):
        for raw in (None, "", "  \n"):
            self.assertEqual(rt.check_reply(raw, TWO)[0], "empty")

    def test_not_json(self):
        self.assertEqual(rt.check_reply("Go for it.", TWO)[0], "not_json")
        self.assertEqual(rt.check_reply("[1, 2]", TWO)[0], "not_json")

    def test_missing_field(self):
        self.assertEqual(
            rt.check_reply('{"recommended_action": "punt"}', THREE)[0], "missing_field"
        )
        self.assertEqual(
            rt.check_reply('{"rationale": "Because."}', THREE)[0], "missing_field"
        )
        self.assertEqual(rt.check_reply(reply(rationale=""), TWO)[0], "missing_field")
        self.assertEqual(rt.check_reply(reply(rationale=5), TWO)[0], "missing_field")

    def test_action_the_case_does_not_offer_is_bad_action(self):
        self.assertEqual(rt.check_reply(reply("punt"), TWO)[0], "bad_action")
        self.assertEqual(rt.check_reply(reply("Field Goal"), TWO)[0], "bad_action")
        self.assertEqual(rt.check_reply(reply(["field_goal"]), TWO)[0], "bad_action")
        self.assertEqual(rt.check_reply(reply("punt"), THREE)[0], "ok")


class Plan(unittest.TestCase):
    cases = rt.load_cases()

    def test_full_plan_is_3150_distinct_calls(self):
        jobs = rt.plan(self.cases, rt.MODELS)
        self.assertEqual(len(jobs), 3150)
        self.assertEqual(len({rt.job_key(j) for j in jobs}), 3150)
        self.assertEqual(
            Counter(j["model_id"] for j in jobs), {m: 450 for m, _ in rt.MODELS}
        )
        self.assertEqual(
            Counter(j["condition"] for j in jobs), {c: 1050 for c in rt.CONDITIONS}
        )
        self.assertEqual(Counter(j["seed"] for j in jobs), {1: 1050, 2: 1050, 3: 1050})

    def test_seed_is_the_outermost_loop(self):
        seeds = [j["seed"] for j in rt.plan(self.cases)]
        self.assertEqual(seeds, sorted(seeds))

    def test_each_job_carries_its_own_prompt_and_actions(self):
        by_id = {c["case_id"]: c for c in self.cases}
        for j in rt.plan(self.cases):
            self.assertEqual(
                j["prompt"], by_id[j["case_id"]]["prompts"][j["condition"]]
            )
            self.assertEqual(j["actions"], by_id[j["case_id"]]["actions"])

    def test_payload_has_no_key_and_no_answer_material(self):
        text = json.dumps(rt.plan(self.cases))
        for word in ("best_action", "gap_pp", "game_id", "play_id", "coach_action"):
            self.assertNotIn(word, text)

    def test_models_match_the_oil_runner(self):
        # The oil runner reads token.env from the current folder when it is imported.
        # Give it a fake key in a scratch folder, and go back afterwards.
        here = os.getcwd()
        with tempfile.TemporaryDirectory() as scratch:
            Path(scratch, "token.env").write_text(
                '{"OPENROUTER_API_KEY": "fake-key-for-import-only"}'
            )
            os.chdir(scratch)
            try:
                import multi_model_runner as oil
            except Exception as e:  # it may need packages this test does not have
                self.skipTest(f"cannot import the oil runner: {type(e).__name__}")
            finally:
                os.chdir(here)
        oil_pins = {m["model_id"]: tuple(m["provider_pin"]) for m in oil.MODEL_LIST}
        for model_id, pin in rt.MODELS:
            self.assertEqual(oil_pins.get(model_id), pin, model_id)
            entry = next(m for m in oil.MODEL_LIST if m["model_id"] == model_id)
            self.assertEqual(entry["reasoning"], "none", model_id)


class Payload(unittest.TestCase):
    def test_payload(self):
        p = rt.build_payload(JOB)
        self.assertEqual(p["messages"], [{"role": "user", "content": "Choose."}])
        self.assertEqual(p["seed"], 2)
        self.assertEqual(p["temperature"], 0.7)
        self.assertEqual(p["provider"], {"order": ["phala"], "allow_fallbacks": False})
        for absent in ("reasoning", "response_format", "tools"):
            self.assertNotIn(absent, p)

    def test_large_model_sends_no_temperature_and_a_higher_limit(self):
        job = {
            **JOB,
            "model_id": "anthropic/claude-opus-5.5",
            "provider_pin": ["anthropic"],
        }
        p = rt.build_payload(job)
        self.assertNotIn("temperature", p)
        self.assertEqual(p["max_tokens"], rt.LARGE_MAX_TOKENS)
        self.assertEqual(
            p["provider"], {"order": ["anthropic"], "allow_fallbacks": False}
        )
        self.assertEqual(rt.build_payload(JOB)["max_tokens"], rt.MAX_TOKENS)

    def test_reasoning_model_keeps_temperature_and_turns_reasoning_on(self):
        job = {**JOB, "model_id": "qwen/qwen3.5-9b", "provider_pin": ["deepinfra/bf16"]}
        p = rt.build_payload(job)
        self.assertEqual(p["temperature"], 0.7)
        self.assertEqual(p["max_tokens"], rt.LARGE_MAX_TOKENS)
        self.assertEqual(p["reasoning"], {"enabled": True})
        self.assertEqual(p["model"], "qwen/qwen3.5-9b")

    def test_reasoning_off_control_sends_the_real_model_name(self):
        job = {
            **JOB,
            "model_id": "qwen/qwen3.5-9b#reasoning-off",
            "provider_pin": ["deepinfra/bf16"],
        }
        p = rt.build_payload(job)
        self.assertEqual(p["model"], "qwen/qwen3.5-9b")
        self.assertEqual(p["reasoning"], {"enabled": False})

    def test_retired_model_gets_no_calls_by_default(self):
        # Llama 3.2 1B since 12 November 2026; Llama 3.2 3B and Command R7B since 15 November.
        self.assertEqual(
            rt.RETIRED,
            {
                "meta-llama/llama-3.2-1b-instruct",
                "meta-llama/llama-3.2-3b-instruct",
                "cohere/command-r7b-12-2024",
            },
        )
        models = {m for m, _ in rt.MODELS}
        self.assertLessEqual(rt.RETIRED, models)
        self.assertFalse(rt.RETIRED & {m for m, _ in rt.ACTIVE_MODELS})
        self.assertEqual(len(rt.ACTIVE_MODELS), len(rt.MODELS) - len(rt.RETIRED))
        jobs = rt.plan(rt.load_cases())
        self.assertFalse(rt.RETIRED & {j["model_id"] for j in jobs})
        self.assertEqual(len(jobs), 450 * len(rt.ACTIVE_MODELS))

    def test_small_models_send_no_reasoning_field(self):
        self.assertNotIn("reasoning", rt.build_payload(JOB))

    def test_large_models_are_not_in_the_small_model_run(self):
        large = {m for m, _ in rt.LARGE_MODELS}
        self.assertFalse(large & {m for m, _ in rt.MODELS})
        self.assertEqual(
            len(rt.ALL_MODELS),
            len(rt.MODELS) + len(rt.LARGE_MODELS) + len(rt.REASONING_MODELS),
        )


class RunJob(unittest.TestCase):
    def no_sleep(self, seconds):
        self.slept.append(seconds)

    def setUp(self):
        self.slept = []

    def sent_to_local_server(self, model_id):
        sent = []

        def post(payload):
            sent.append(payload)
            return body(reply())

        job = dict(JOB, model_id=model_id)
        rec = rt.run_job(
            job, post, sleep=self.no_sleep, server="http://localhost:8000/x"
        )
        return sent[0], rec

    def test_a_local_server_gets_thinking_through_the_chat_template(self):
        payload, rec = self.sent_to_local_server("google/gemma-4-26b-a4b-it")
        self.assertNotIn("reasoning", payload)
        self.assertNotIn("provider", payload)
        self.assertEqual(payload["chat_template_kwargs"], {"enable_thinking": True})
        self.assertEqual(
            rec["decoding_params"]["chat_template_kwargs"], {"enable_thinking": True}
        )

    def test_the_control_gets_thinking_off_on_a_local_server(self):
        payload, _ = self.sent_to_local_server("qwen/qwen3.5-9b#reasoning-off")
        self.assertEqual(payload["chat_template_kwargs"], {"enable_thinking": False})

    def test_a_small_model_gets_no_template_setting_on_a_local_server(self):
        payload, _ = self.sent_to_local_server("qwen/qwen-2.5-7b-instruct")
        self.assertNotIn("chat_template_kwargs", payload)

    def test_openrouter_still_gets_its_reasoning_field(self):
        sent = []
        job = dict(JOB, model_id="google/gemma-4-26b-a4b-it")
        rt.run_job(job, lambda p: sent.append(p) or body(reply()), sleep=self.no_sleep)
        self.assertEqual(sent[0]["reasoning"], {"enabled": True})
        self.assertNotIn("chat_template_kwargs", sent[0])

    def test_reasoning_content_is_read_when_reasoning_is_absent(self):
        answer = body(reply())
        answer["choices"][0]["message"]["reasoning_content"] = "Short yardage, go."
        rec = rt.run_job(JOB, lambda p: answer, sleep=self.no_sleep)
        self.assertEqual(rec["reasoning_text"], "Short yardage, go.")

    def test_valid_reply_is_recorded(self):
        rec = rt.run_job(JOB, lambda p: body(reply()), sleep=self.no_sleep)
        self.assertEqual(rec["outcome"], "ok")
        self.assertIsNone(rec["call_error"])
        self.assertEqual(rec["recommended_action"], "field_goal")
        self.assertEqual((rec["input_tokens"], rec["output_tokens"]), (200, 30))
        self.assertEqual(rec["decoding_params"]["seed"], 2)
        self.assertEqual(rec["attempts"], 1)

    def test_invalid_reply_is_recorded_and_not_retried(self):
        calls = []

        def post(payload):
            calls.append(1)
            return body("I would go for it.")

        rec = rt.run_job(JOB, post, sleep=self.no_sleep)
        self.assertEqual(
            (rec["outcome"], rec["call_error"], len(calls)), ("not_json", None, 1)
        )
        self.assertEqual(rec["raw_output"], "I would go for it.")

    def test_transient_failure_is_retried_then_succeeds(self):
        answers = [
            rt.RetryableError("HTTP 429"),
            rt.RetryableError("timeout"),
            body(reply()),
        ]

        def post(payload):
            a = answers.pop(0)
            if isinstance(a, Exception):
                raise a
            return a

        rec = rt.run_job(JOB, post, sleep=self.no_sleep)
        self.assertEqual((rec["outcome"], rec["attempts"]), ("ok", 3))
        self.assertEqual(self.slept, [2, 4])

    def test_retry_after_raises_the_wait_but_is_capped(self):
        answers = [
            rt.RetryableError("429", retry_after_s=30),
            rt.RetryableError("429", retry_after_s=999),
            body(reply()),
        ]

        def post(payload):
            a = answers.pop(0)
            if isinstance(a, Exception):
                raise a
            return a

        rt.run_job(JOB, post, sleep=self.no_sleep)
        self.assertEqual(self.slept, [30, rt.MAX_RETRY_AFTER_S])

    def test_failure_after_all_attempts_is_a_call_error(self):
        def post(payload):
            raise rt.RetryableError("HTTP 503")

        rec = rt.run_job(JOB, post, sleep=self.no_sleep)
        self.assertEqual(rec["outcome"], "call_error")
        self.assertIn("HTTP 503", rec["call_error"])
        self.assertEqual(rec["attempts"], len(rt.RETRY_DELAYS_S) + 1)
        self.assertFalse(rec["fatal"])

    def test_permanent_error_is_not_retried_and_402_is_fatal(self):
        def post(payload):
            raise rt.PermanentError("HTTP 402: no credits", status=402)

        rec = rt.run_job(JOB, post, sleep=self.no_sleep)
        self.assertEqual(
            (rec["outcome"], rec["attempts"], rec["fatal"]), ("call_error", 1, True)
        )
        self.assertEqual(self.slept, [])

    def test_account_ids_are_redacted(self):
        text = '{"user_id": "user_SECRET123", "message": "x"}'
        self.assertNotIn("SECRET123", rt.redact(text))

        def post(payload):
            raise rt.PermanentError("HTTP 400: " + text, status=400)

        rec = rt.run_job(JOB, post, sleep=self.no_sleep)
        self.assertNotIn("SECRET123", rec["call_error"])

    def test_response_with_no_choices_is_an_empty_reply(self):
        rec = rt.run_job(JOB, lambda p: {"choices": []}, sleep=self.no_sleep)
        self.assertEqual(rec["outcome"], "empty")


class Resume(unittest.TestCase):
    def test_only_calls_without_a_call_error_count_as_done(self):
        good = rt.run_job(JOB, lambda p: body(reply()))
        bad = rt.run_job(
            {**JOB, "case_id": "c02"},
            lambda p: (_ for _ in ()).throw(rt.PermanentError("HTTP 400", 400)),
        )
        invalid = rt.run_job({**JOB, "case_id": "c03"}, lambda p: body("nope"))
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "r.jsonl"
            path.write_text("".join(json.dumps(r) + "\n" for r in (good, bad, invalid)))
            done = rt.read_done(path)
            self.assertEqual(done, {rt.job_key(good), rt.job_key(invalid)})
            self.assertEqual(rt.read_done(Path(d) / "missing.jsonl"), set())

    def test_latest_record_wins_after_a_repeated_call(self):
        failed = rt.run_job(
            JOB, lambda p: (_ for _ in ()).throw(rt.PermanentError("HTTP 400", 400))
        )
        again = rt.run_job(JOB, lambda p: body(reply()))
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "r.jsonl"
            path.write_text("".join(json.dumps(r) + "\n" for r in (failed, again)))
            latest = rt.latest_records(path)
            self.assertEqual(len(latest), 1)
            self.assertEqual(latest[rt.job_key(JOB)]["outcome"], "ok")
            self.assertEqual(rt.read_done(path), {rt.job_key(JOB)})

    def test_run_writes_one_line_per_call(self):
        jobs = rt.plan(rt.load_cases()[:2], rt.MODELS[:2], ("none",), (1,))
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "sub" / "r.jsonl"
            orig = rt.post_once
            rt.post_once = lambda payload, key, url, timeout: body(reply())
            try:
                seen = rt.run(jobs, path, "KEY-NOT-USED", workers=3)
            finally:
                rt.post_once = orig
            lines = path.read_text().splitlines()
            self.assertEqual(len(lines), 4)
            self.assertEqual(seen["ok"] + seen["bad_action"], 4)
            self.assertNotIn("KEY-NOT-USED", path.read_text())
            self.assertEqual(
                {json.loads(x)["server"] for x in lines}, {rt.OPENROUTER_URL}
            )

    def test_run_sends_to_the_named_server_and_records_it(self):
        jobs = rt.plan(rt.load_cases()[:1], rt.MODELS[:1], ("none",), (1,))
        local = "http://localhost:8000/v1/chat/completions"
        urls, waits = [], []

        def fake(payload, key, url, timeout):
            urls.append(url)
            waits.append(timeout)
            return body(reply())

        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "r.jsonl"
            orig = rt.post_once
            rt.post_once = fake
            try:
                rt.run(jobs, path, "NOT-USED", workers=1, url=local)
                # A run given a longer wait passes it to every attempt (study log entry 63).
                rt.run(jobs, Path(d) / "r2.jsonl", "NOT-USED", workers=1, url=local, timeout=3600)
            finally:
                rt.post_once = orig
            self.assertEqual(urls, [local, local])
            self.assertEqual(waits, [rt.REQUEST_TIMEOUT_S, 3600])
            rec = json.loads(path.read_text())
            self.assertEqual(rec["server"], local)
            self.assertIsNone(rec["decoding_params"]["provider"])

    def test_post_once_waits_as_long_as_it_is_told(self):
        import requests
        from unittest import mock

        class Resp:
            status_code, ok, headers, text = 200, True, {}, ""

            def json(self):
                return body(reply())

        with mock.patch.object(requests, "post", return_value=Resp()) as post:
            rt.post_once({"model": "m"}, "KEY", "http://x/v1")
            rt.post_once({"model": "m"}, "KEY", "http://x/v1", 3600)
        self.assertEqual([c.kwargs["timeout"] for c in post.call_args_list], [300, 3600])
        self.assertEqual(rt.REQUEST_TIMEOUT_S, 300)  # the default every earlier run used

    def test_the_timeout_option_takes_seconds_and_refuses_zero(self):
        import subprocess

        def dry(*extra):
            return subprocess.run(
                [sys.executable, "run_trial.py", "--dry-run", "--limit", "1", *extra],
                cwd=RUN_DIR, capture_output=True, text=True,
            )

        self.assertEqual(dry("--timeout", "3600").returncode, 0)
        for bad in ("0", "nan", "inf"):
            refused = dry("--timeout", bad)
            self.assertEqual(refused.returncode, 2, bad)
            self.assertIn("--timeout must be more than 0 seconds", refused.stderr)

    def test_local_server_gets_no_provider_pin(self):
        sent = []
        rt.run_job(JOB, lambda p: sent.append(p) or body(reply()), server="http://x/v1")
        rt.run_job(JOB, lambda p: sent.append(p) or body(reply()))
        self.assertNotIn("provider", sent[0])
        self.assertIn("provider", sent[1])


class OpenRouterTimes(unittest.TestCase):
    """Study log entry 40: each record keeps the reply's ID and OpenRouter's own times."""

    RECORD = {"latency": 240, "generation_time": 29943, "total_cost": 0.0003}

    def test_a_record_keeps_the_generation_id(self):
        rec = rt.run_job(JOB, lambda p: dict(body(reply()), id="gen-1"))
        self.assertEqual(rec["generation_id"], "gen-1")
        self.assertIsNone(rt.run_job(JOB, lambda p: body(reply()))["generation_id"])

    def test_times_are_read_once_openrouter_has_written_its_record(self):
        asked, slept = Counter(), []

        def get(generation_id):
            asked[generation_id] += 1
            return self.RECORD if asked[generation_id] > 1 else None

        times, errors = rt.fetch_times(["gen-1", "gen-1", None], get, 2, slept.append)
        self.assertEqual(
            times,
            {
                "gen-1": {
                    "openrouter_latency_ms": 240,
                    "openrouter_generation_time_ms": 29943,
                }
            },
        )
        self.assertEqual(asked, Counter({"gen-1": 2}))
        self.assertEqual(slept, list(rt.GENERATION_WAITS_S[:2]))
        self.assertEqual(errors, Counter())

    def test_a_failure_is_counted_only_after_the_last_wait(self):
        def get(generation_id):
            raise rt.RetryableError("HTTP 500: busy")

        times, errors = rt.fetch_times(["gen-1"], get, 1, lambda s: None)
        self.assertEqual(times, {})
        self.assertEqual(errors, Counter({"RetryableError: HTTP 500: busy": 1}))

    def test_only_the_named_records_change_and_the_rest_stay_byte_for_byte(self):
        named = json.dumps({"case_id": "c01", "generation_id": "gen-1"}) + "\n"
        other = (
            json.dumps({"case_id": "c02", "generation_id": "gen-2"}, indent=None) + "\n"
        )
        old = '{"case_id":  "c03"}\n'
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "r.jsonl"
            path.write_text(named + other + old, encoding="utf-8")
            new = {"gen-1": {"openrouter_latency_ms": 348}}
            self.assertEqual(rt.add_times(path, new), 1)
            lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
            self.assertEqual(json.loads(lines[0])["openrouter_latency_ms"], 348)
            self.assertEqual(lines[1:], [other, old])
            self.assertEqual(rt.add_times(path, new), 0)
            self.assertEqual([p.name for p in Path(d).iterdir()], ["r.jsonl"])

    def test_only_openrouter_records_with_an_id_and_no_times_are_looked_up(self):
        records = [
            {"generation_id": "gen-1", "server": rt.OPENROUTER_URL},
            {"generation_id": "gen-2"},  # no server field: an OpenRouter record
            {"generation_id": "gen-3", "server": "http://localhost:8000/x"},
            {"server": rt.OPENROUTER_URL},  # written before the ID was kept
            {
                "generation_id": "gen-5",
                "openrouter_latency_ms": 1,
                "openrouter_generation_time_ms": 2,
            },
        ]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "r.jsonl"
            path.write_text("".join(json.dumps(r) + "\n" for r in records))
            self.assertEqual(rt.records_without_times(path), ["gen-1", "gen-2"])

    def run_with(self, url, get, earlier=None):
        jobs = rt.plan(rt.load_cases()[:2], rt.MODELS[:1], ("none",), (1,))
        replies = iter(range(len(jobs)))
        originals = rt.post_once, rt.get_generation, rt.GENERATION_WAITS_S
        rt.post_once = lambda payload, key, u, timeout: dict(
            body(reply()), id=f"gen-{next(replies)}"
        )
        rt.get_generation = get
        rt.GENERATION_WAITS_S = (0,)
        try:
            with tempfile.TemporaryDirectory() as d:
                path = Path(d) / "r.jsonl"
                if earlier:
                    path.write_text(json.dumps(earlier) + "\n")
                rt.run(jobs, path, "KEY-NOT-USED", workers=2, url=url)
                return [json.loads(x) for x in path.read_text().splitlines()]
        finally:
            rt.post_once, rt.get_generation, rt.GENERATION_WAITS_S = originals

    def test_a_stopped_run_gets_its_times_on_the_next_run(self):
        earlier = {"case_id": "c99", "generation_id": "gen-old"}
        recs = self.run_with(
            rt.OPENROUTER_URL, lambda i, key: self.RECORD, earlier=earlier
        )
        self.assertEqual(len(recs), 3)
        self.assertEqual(recs[0]["case_id"], "c99")
        self.assertEqual(recs[0]["openrouter_latency_ms"], 240)

    def test_a_run_on_openrouter_adds_the_times_after_its_last_call(self):
        recs = self.run_with(rt.OPENROUTER_URL, lambda i, key: self.RECORD)
        self.assertEqual(len(recs), 2)
        for rec in recs:
            self.assertEqual(rec["openrouter_latency_ms"], 240)
            self.assertEqual(rec["openrouter_generation_time_ms"], 29943)
            self.assertNotIn("total_cost", rec)

    def test_a_failed_lookup_does_not_fail_a_finished_run(self):
        def get(i, key):
            raise RuntimeError("no network")

        originals = rt.records_without_times
        rt.records_without_times = lambda output: (_ for _ in ()).throw(OSError("disk"))
        try:
            recs = self.run_with(rt.OPENROUTER_URL, get)
        finally:
            rt.records_without_times = originals
        self.assertEqual(len(recs), 2)
        self.assertTrue(all("openrouter_latency_ms" not in r for r in recs))

    def test_a_run_on_another_server_asks_openrouter_for_nothing(self):
        def get(i, key):
            raise AssertionError("OpenRouter was asked about a local call")

        recs = self.run_with("http://localhost:8000/v1/chat/completions", get)
        self.assertTrue(all("openrouter_latency_ms" not in r for r in recs))


if __name__ == "__main__":
    unittest.main()
