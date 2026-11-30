"""Tests for checkpoint7/nfl-fourth-down/colab/make_qwen35_notebook.py (no Colab, no GPU):
Qwen3.5-9B, reasoning on, in the two heuristic-rules trials (study log entry 63)."""

import ast
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
NFL = HERE.parent / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(NFL / "colab"))
sys.path.insert(0, str(NFL))

try:
    import nbformat

    import make_qwen35_notebook as mq35
    import make_qwen_notebook as mq
except ImportError:  # nbformat is not a project dependency
    mq35 = None

import run_trial as rt  # noqa: E402

COMMIT = "0123456789abcdef0123456789abcdef01234567"
LOCAL = "http://localhost:8000/v1/chat/completions"


def settings_scope(source):
    scope = {}
    exec(source.replace('"%s"' % COMMIT, '"x"'), scope)  # the settings cell is plain Python
    return scope


@unittest.skipIf(mq35 is None, "nbformat is not installed")
class Qwen35NotebookTests(unittest.TestCase):
    def setUp(self):
        self.nb = mq35.build(COMMIT)
        self.code = [c.source for c in self.nb.cells if c.cell_type == "code"]
        self.settings = settings_scope(self.code[0])

    def test_every_code_cell_is_valid_python(self):
        for src in self.code:
            ast.parse(src)

    def test_settings_pin_the_commit_the_model_and_its_revision(self):
        self.assertIn(f'REPO_COMMIT = "{COMMIT}"', self.code[0])
        self.assertIn(f'BUNDLE_FILE = "thea_{COMMIT[:7]}.bundle"', self.code[0])
        # The runner's own name for the model with its reasoning on, not the reasoning-off label.
        self.assertIn(self.settings["MODEL_ID"], {m for m, _ in rt.REASONING_MODELS})
        self.assertNotIn(self.settings["MODEL_ID"], rt.REASONING_OFF)
        self.assertEqual(self.settings["MODEL_HF"], "Qwen/Qwen3.5-9B")
        self.assertRegex(self.settings["MODEL_REVISION"], r"^[0-9a-f]{40}$")

    def test_the_runner_sends_the_model_with_thinking_on_and_its_settings(self):
        cases = rt.load_cases(NFL / "cases_200" / "cases.json", ("heuristics_b",))[:1]
        models = tuple(m for m in rt.ALL_MODELS if m[0] == self.settings["MODEL_ID"])
        job = rt.plan(cases, models, ("heuristics_b",), (1,))[0]
        sent = []
        rec = rt.run_job(job, lambda p: sent.append(p) or {"choices": [{"message": {}}]}, server=LOCAL)
        payload = sent[0]
        # The served model name the notebook gives vLLM.
        self.assertEqual(payload["model"], self.settings["MODEL_ID"])
        self.assertEqual(payload["chat_template_kwargs"], {"enable_thinking": True})
        self.assertEqual(payload["max_tokens"], rt.LARGE_MAX_TOKENS)
        self.assertEqual(payload["temperature"], rt.TEMPERATURE)
        self.assertEqual(payload["seed"], 1)
        self.assertNotIn("provider", payload)
        self.assertEqual(rec["server"], LOCAL)

    def test_the_parts_are_the_qwen_notebooks_heuristics_run_set(self):
        qwen = settings_scope(mq.build(COMMIT).cells[1].source)["RUN_SETS"]["heuristics trials, every order"]
        self.assertEqual(
            self.settings["JOBS"],
            [(c, two, n.replace("_qwen_colab.jsonl", mq35.NAME_SUFFIX), e) for c, two, n, e in qwen],
        )

    def test_the_parts_match_the_case_files_and_make_4512_calls(self):
        total = 0
        for cases_file, two_only, name, expected in self.settings["JOBS"]:
            data = json.loads((NFL / cases_file).read_text())
            cases = data if isinstance(data, list) else data["cases"]
            if two_only:
                cases = [c for c in cases if len(c["actions"]) == 2]
            for cond in ("heuristics_b", "heuristics_c"):
                self.assertTrue(all(cond in c["prompts"] for c in cases), cases_file)
            self.assertEqual(len(cases) * 2 * 3, expected, name)  # two trials x 3 seeds
            total += expected
        self.assertEqual(total, 4512)
        self.assertEqual(self.settings["CONDITIONS"], ["--conditions", "heuristics_b", "heuristics_c"])

    def test_the_file_names_never_meet_qwen_2_5_7b_files(self):
        names = [p[2] for p in self.settings["JOBS"]]
        self.assertEqual(len(set(names)), 8)
        sys.path.insert(0, str(NFL / "all_replies"))
        import build_all_replies as ar

        colab_7b = {n for n in ar.HEURISTICS_RUN_FILES if n.endswith("_qwen_colab.jsonl")}
        self.assertFalse(set(names) & colab_7b)
        # Since study log entry 65 the scorers read this run's files.
        self.assertLessEqual(set(names), ar.HEURISTICS_RUN_FILES)
        self.assertTrue(all(n.endswith("_qwen35_reasoning_colab.jsonl") for n in names))
        self.assertIn('/nfl_qwen35_reasoning"', self.code[1])
        self.assertEqual(self.settings["MONITOR_NAME"], "monitor_qwen35_reasoning_heuristics_every_order.csv")
        self.assertEqual(self.settings["CODECARBON_NAME"], "codecarbon_qwen35_reasoning_heuristics_every_order")
        self.assertEqual(self.settings["SESSION_NAME"], "session_qwen35_reasoning_heuristics_every_order.json")

    def test_the_window_holds_the_longest_prompt_and_the_longest_reply(self):
        # The longest heuristic-rules prompt was 472 of this model's tokens on OpenRouter.
        self.assertGreaterEqual(self.settings["MAX_MODEL_LEN"] - rt.LARGE_MAX_TOKENS, 4 * 472)

    def test_the_server_splits_the_thinking_and_serves_16_bit_weights(self):
        server = self.code[3]
        for part in ('"--reasoning-parser", "qwen3"', '"--dtype", "bfloat16"',
                     '"--generation-config", "vllm"', '"--served-model-name", MODEL_ID',
                     'cmd.append("--language-model-only")',
                     "snapshot_download(MODEL_HF, revision=MODEL_REVISION)",
                     'f"{OUT_DIR}/server_qwen35_reasoning.json"'):
            self.assertIn(part, server)

    def test_the_preflight_stops_without_thinking_text(self):
        pre = self.code[4]
        self.assertIn('assert any(r.get("reasoning_text") for r in recs)', pre)
        self.assertIn('"</think>" in', pre)

    def test_the_preflight_and_the_run_wait_an_hour_and_name_both_trials(self):
        # Longer than this model's longest OpenRouter reply, 1,377 seconds.
        self.assertGreater(self.settings["REQUEST_TIMEOUT_S"], 1377)
        for cell in (self.code[4], self.code[5]):
            self.assertIn('"--timeout", str(REQUEST_TIMEOUT_S), *CONDITIONS]', cell)
            self.assertIn('"--server", SERVER_URL', cell)

    def test_the_run_resumes_and_resends_failed_calls_in_a_second_pass(self):
        run = self.code[5]
        self.assertIn('"--resume"', run)
        self.assertIn("in JOBS + JOBS:", run)
        # --resume skips a call only when its latest record is a reply.
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "r.jsonl"
            failed = {"case_id": "c1", "condition": "heuristics_b", "model_id": "m", "seed": 1,
                      "call_error": "RetryableError: ReadTimeout"}
            path.write_text(json.dumps(failed) + "\n")
            self.assertEqual(rt.read_done(path), set())

    def test_the_shared_steps_are_the_qwen_notebooks(self):
        self.assertEqual(self.code[2], mq.INSTALL + mq.INSTALL_CODECARBON)
        self.assertEqual(self.code[6], mq.SUMMARY)
        self.assertEqual(self.code[1].replace("nfl_qwen35_reasoning", "nfl_qwen"), mq.FETCH)
        tail = mq.SETTINGS[mq.SETTINGS.index(mq35.SETTINGS_TAIL_START):]
        self.assertTrue(self.code[0].endswith(tail % {"codecarbon": mq.CODECARBON_VERSION}))
        # The run step differs only in the two changes the builder makes.
        self.assertEqual(self.code[5].count("\n"), mq.RUN.count("\n") + 1)

    def test_a_changed_qwen_step_stops_the_build(self):
        with mock.patch.object(mq, "RUN", mq.RUN.replace('str(WORKERS), *', "8, *")):
            with self.assertRaises(SystemExit):
                mq35.build(COMMIT)
        with mock.patch.object(mq, "SETTINGS", mq.SETTINGS.replace("# CodeCarbon (optional)", "#")):
            with self.assertRaises(SystemExit):
                mq35.build(COMMIT)

    def test_a_short_commit_is_refused(self):
        with self.assertRaises(SystemExit):
            mq35.build("abc1234")

    # Step 8: a call counts as done only when its latest record is a reply.
    def run_end_step(self, records_per_part, rate=0.0, balance=0.0, started=1800):
        """Run step 8 against a fake google.colab. records_per_part maps a part's file name to
        (case ID, call error or None) pairs, in file order. Return (calls made, session file)."""
        import time
        import types

        made = []
        colab = types.ModuleType("google.colab")
        colab.drive = types.SimpleNamespace(flush_and_unmount=lambda: made.append("flush"))
        colab.runtime = types.SimpleNamespace(unassign=lambda: made.append("unassign"))
        google = types.ModuleType("google")
        google.colab = colab
        now = time.time()
        with tempfile.TemporaryDirectory() as out:
            first_file = f"{out}/first_step_1_time"
            Path(first_file).write_text(str(now - started + 120))
            scope = {
                "JOBS": [("cases.json", False, "part_a.jsonl", 2), ("cases.json", False, "part_b.jsonl", 1)],
                "RUN_SET": self.settings["RUN_SET"], "UNITS_PER_HOUR": rate, "BALANCE_BEFORE": balance,
                "UNIT_PRICE_USD": 0.10, "SESSION_NAME": "session_test.json",
                "FIRST_STEP_1_FILE": first_file, "runtime_start": lambda: now - started,
                "print": lambda *a: None, "OUT_DIR": out,
            }
            for name, records in records_per_part.items():
                with open(f"{out}/{name}", "w", encoding="utf-8") as fh:
                    for case_id, error in records:
                        fh.write(json.dumps({"case_id": case_id, "condition": "x", "seed": 1,
                                             "call_error": error}) + "\n")
            with mock.patch.dict(sys.modules, {"google": google, "google.colab": colab}):
                exec(self.code[7], scope)
            session = json.loads(Path(f"{out}/session_test.json").read_text())
        return made, session

    def test_step_8_is_the_last_code_cell(self):
        self.assertEqual(len(self.code), 8)
        self.assertTrue(self.code[7].startswith("#@title 8. Record the cost, save to Drive"))

    def test_step_8_ends_the_runtime_when_every_call_has_a_reply(self):
        made, session = self.run_end_step({"part_a.jsonl": [("c1", None), ("c2", None)],
                                           "part_b.jsonl": [("c1", None)]})
        self.assertEqual(made, ["flush", "unassign"])
        self.assertTrue(session["every_part_complete"])

    def test_step_8_leaves_the_runtime_on_when_a_calls_latest_record_is_an_error(self):
        made, session = self.run_end_step({"part_a.jsonl": [("c1", None), ("c2", "ReadTimeout")],
                                           "part_b.jsonl": [("c1", None)]})
        self.assertEqual(made, ["flush"])
        self.assertFalse(session["every_part_complete"])

    def test_step_8_counts_a_failed_call_that_a_later_pass_answered(self):
        made, _ = self.run_end_step({"part_a.jsonl": [("c1", None), ("c2", "ReadTimeout"), ("c2", None)],
                                     "part_b.jsonl": [("c1", None)]})
        self.assertEqual(made, ["flush", "unassign"])

    def test_step_8_still_records_the_units_and_cost(self):
        # Half an hour at 6.73 units an hour is 3.365 units, $0.34 at $0.10 a unit.
        _, session = self.run_end_step({"part_a.jsonl": [("c1", None), ("c2", None)],
                                        "part_b.jsonl": [("c1", None)]}, rate=6.73, balance=337.74)
        self.assertAlmostEqual(session["units"], 3.365, places=2)
        self.assertAlmostEqual(session["cost_usd"], 0.34, places=2)
        self.assertEqual(session["run_set"], "heuristic rules, every order, reasoning on")

    def test_the_committed_notebook_is_a_fresh_build_of_its_commit(self):
        path = mq35.OUTPUT
        if not path.exists():
            self.skipTest("the notebook is not built yet")
        text = path.read_text(encoding="utf-8")
        commit = re.search(r'REPO_COMMIT = \\"([0-9a-f]{40})\\"', text).group(1)
        fresh = nbformat.writes(mq35.build(commit))
        self.assertEqual(text, fresh if fresh.endswith("\n") else fresh + "\n")


if __name__ == "__main__":
    unittest.main()
