"""
Offline tests for checkpoint7/nfl-fourth-down/extra_runs/run_extra_plays.py, the model calls on
the 149 extra plays (study log entry 79). No test calls a model: one runs the script against a
small server on this computer.
"""

import ast
import contextlib
import io
import json
import sys
import tempfile
import threading
import types
import unittest
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

STUDY = Path(__file__).resolve().parents[1] / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "extra_runs"))

import run_extra_plays as rx  # noqa: E402

sys.path.insert(0, str(STUDY / "colab"))
try:
    import make_qwen35_notebook as mq35
    import make_qwen_notebook as mq

    HAVE_NBFORMAT = True
except ImportError:
    HAVE_NBFORMAT = False

# The commit the committed notebooks check out: it holds cases_extra/ (pull request 149).
CASES_COMMIT = "279ffcedfcd4d9d4e9c4f009f9bec6fdda2ef453"


def calls(commands):
    return sum(len(rx.expected_keys(c)) for c in commands)


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.plan = rx.plan()
        self.test = [c for c in self.plan if c["output"].parent.name == "order_test"]
        self.rerun = [c for c in self.plan if c["output"].parent.name == "rerun"]
        self.new = [c for c in self.plan if c not in self.rerun]
        self.large = [
            c for c in self.new if c["model"] in rx.LARGE and c not in self.test
        ]
        self.small = [c for c in self.new if c["model"] in rx.SMALL]

    def test_the_call_counts(self):
        self.assertEqual(
            (calls(self.small), calls(self.large), calls(self.test)), (51213, 1788, 596)
        )
        self.assertEqual(calls(self.rerun), 4512)
        self.assertEqual(calls(self.plan), 58109)

    def test_each_small_model_and_condition_gets_every_order_three_times(self):
        per = Counter()
        for c in self.small:
            for model, _, condition, _ in rx.expected_keys(c):
                per[model, condition] += 1
        self.assertEqual(len(per), 43)
        self.assertEqual(set(per.values()), {1191})
        self.assertEqual(
            {c for m, c in per if m == "qwen/qwen3.5-9b"},
            {"none", "components", "risk_no_labels"},
        )
        self.assertNotIn("qwen/qwen-2.5-7b-instruct", {m for m, _ in per})

    def test_the_order_test_takes_each_play_once_in_one_other_order(self):
        keys = [k for c in self.test for k in rx.expected_keys(c)]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual({k[3] for k in keys}, {1})
        per = Counter((k[0], k[2]) for k in keys)
        self.assertEqual(set(per.values()), {149})
        self.assertEqual(len(per), 4)

    def test_the_rerun_asks_exactly_the_earlier_calls_of_gpt_oss_in_d_and_e(self):
        # A call's key does not name the order, so the comparison goes part by part.
        hosts, total = set(), 0
        self.assertEqual(len(self.rerun), len(rx.RERUN_PARTS))
        for command, part in zip(self.rerun, rx.RERUN_PARTS):
            asked = rx.expected_keys(command)
            path = STUDY / "results" / f"trial_heuristics_{part}.jsonl"
            earlier = {
                key: record
                for key, record in rx.rt.latest_records(path).items()
                if key[0] == "openai/gpt-oss-20b"
            }
            self.assertIn(part, command["output"].name)
            self.assertEqual(asked, set(earlier), part)
            self.assertEqual({k[2] for k in asked}, {"heuristics_b", "heuristics_c"})
            hosts |= {record["provider"] for record in earlier.values()}
            total += len(asked)
        self.assertEqual(total, 4512)
        self.assertEqual(hosts, {"DekaLLM"})

    def test_only_the_new_plays_are_asked_and_files_stay_in_their_folder(self):
        for c in self.new:
            self.assertTrue(c["cases"].startswith("cases_extra/"), c)
            self.assertTrue(all(k[1].startswith("x") for k in rx.expected_keys(c)))
        for c in self.plan:
            self.assertIn(rx.OUT, c["output"].parents)
        self.assertEqual(len({c["output"] for c in self.plan}), len(self.plan))

    def test_the_pilot_asks_only_earlier_plays(self):
        pilot = rx.plan(pilot=True)
        self.assertEqual(calls(pilot), 94)
        for c in pilot:
            self.assertEqual(c["cases"], "cases_200/cases.json")
            self.assertEqual({k[1] for k in rx.expected_keys(c)}, {"c01", "c02"})

    def test_the_hosts_follow_the_earlier_runs(self):
        for c in self.plan:
            args = rx.arguments(c, 4)
            if c["model"] == "ibm-granite/granite-4.2-8b":
                self.assertIn("ibm-granite/granite-4.2-8b=coreweave/bf16", args)
            else:
                self.assertNotIn("--pin", args)
        hosts = dict(rx.rt.ALL_MODELS)
        self.assertEqual(hosts["openai/gpt-oss-20b"], ("deepinfra/bf16",))


def literal(cell, name):
    """The value a notebook cell assigns to name."""
    for node in ast.parse(cell).body:
        if (
            isinstance(node, ast.Assign)
            and getattr(node.targets[0], "id", None) == name
        ):
            return ast.literal_eval(node.value)
    raise AssertionError(f"no {name} in the cell")


def sources(notebook):
    return [(c["cell_type"], "".join(c["source"])) for c in notebook["cells"]]


@unittest.skipUnless(HAVE_NBFORMAT, "needs nbformat")
class NotebookTests(unittest.TestCase):
    def expected(self, jobs, conditions):
        for cases_file, two_only, name, expected in jobs:
            self.assertTrue(cases_file.startswith("cases_extra/"), cases_file)
            cases = json.loads((STUDY / cases_file).read_text(encoding="utf-8"))[
                "cases"
            ]
            self.assertFalse(two_only)
            self.assertEqual(expected, len(cases) * len(conditions) * 3, name)
        self.assertEqual(len({j[2] for j in jobs}), 4)
        return sum(j[3] for j in jobs)

    def test_qwen_2_5_has_the_five_conditions_in_two_run_sets(self):
        settings = mq.build(CASES_COMMIT).cells[1].source
        run_sets = literal(settings, "RUN_SETS")
        abc = self.expected(
            run_sets["extra plays, Conditions A to C"], rx.ALL_CONDITIONS[:3]
        )
        de = self.expected(
            run_sets["extra plays, Conditions D and E"], rx.ALL_CONDITIONS[3:]
        )
        self.assertEqual((abc, de), (3573, 2382))
        self.assertIn('RUN_SET = "extra plays, Conditions A to C"', settings)
        self.assertIn(
            '"--conditions", "none", "components", "risk_no_labels"]', settings
        )
        self.assertIn('"extra plays, Conditions A to C": "L4"', settings)
        self.assertIn('"extra plays, Conditions D and E": "A100"', settings)
        self.assertIn(
            "assert CARD_NEEDED in card", mq.build(CASES_COMMIT).cells[5].source
        )

    def test_qwen3_5_has_conditions_d_and_e_in_their_own_folder(self):
        cells = mq35.build(CASES_COMMIT, "extra").cells
        code = "\n".join(c.source for c in cells if c.cell_type == "code")
        settings = cells[1].source
        self.assertEqual(
            self.expected(literal(settings, "JOBS"), rx.ALL_CONDITIONS[3:]), 2382
        )
        self.assertIn("/nfl_qwen35_extra", code)
        self.assertNotIn("/nfl_qwen35_reasoning", code)
        self.assertIn(
            'MONITOR_NAME = "monitor_qwen35_reasoning_extra_de.csv"', settings
        )
        self.assertIn("runtime.unassign()", code)

    def run_card_check(self, card):
        """Run the check with nvidia-smi answering `card`; None means there is no nvidia-smi."""
        answer = FileNotFoundError() if card is None else None
        with mock.patch(
            "subprocess.run",
            side_effect=answer,
            return_value=types.SimpleNamespace(stdout=f"{card}\n"),
        ):
            exec(mq35.EXTRA_CARD_CHECK, {})

    def test_the_extra_notebook_stops_on_any_card_but_an_a100_before_it_installs(self):
        fetch = mq35.build(CASES_COMMIT, "extra").cells[2].source
        self.assertIn(mq35.EXTRA_CARD_CHECK, fetch)
        self.assertLess(fetch.index(mq35.EXTRA_CARD_CHECK), fetch.index("drive.mount("))
        self.assertNotIn(
            mq35.EXTRA_CARD_CHECK, mq35.build(CASES_COMMIT).cells[2].source
        )
        self.run_card_check("NVIDIA A100-SXM4-40GB")
        for card in ("Tesla T4", "NVIDIA L4", "", None):
            with self.assertRaisesRegex(AssertionError, "need an A100"):
                self.run_card_check(card)

    def test_the_extra_notebooks_repair_a_half_written_line(self):
        self.assertIn(mq.REPAIR, mq35.build(CASES_COMMIT, "extra").cells[6].source)
        self.assertIn(mq.REPAIR, mq.build(CASES_COMMIT).cells[6].source)
        self.assertNotIn(mq.REPAIR, mq35.build(CASES_COMMIT).cells[6].source)

    def test_the_runner_and_the_notebooks_cover_every_new_small_model_call(self):
        small = sum(
            len(rx.expected_keys(c))
            for c in rx.plan()
            if c["model"] in rx.SMALL and c["cases"].startswith("cases_extra/")
        )
        run_sets = literal(mq.build(CASES_COMMIT).cells[1].source, "RUN_SETS")
        colab = [
            *run_sets["extra plays, Conditions A to C"],
            *run_sets["extra plays, Conditions D and E"],
            *literal(mq35.build(CASES_COMMIT, "extra").cells[1].source, "JOBS"),
        ]
        # Ten small models, five Conditions, 1,191 calls each.
        self.assertEqual(small + sum(job[3] for job in colab), 10 * 5 * 1191)

    def test_the_committed_notebooks_are_fresh_builds(self):
        for file, built in (
            ("nfl_qwen_colab.ipynb", mq.build(CASES_COMMIT)),
            ("nfl_qwen35_extra_colab.ipynb", mq35.build(CASES_COMMIT, "extra")),
        ):
            saved = json.loads((STUDY / "colab" / file).read_text(encoding="utf-8"))
            self.assertEqual(
                sources(saved), [(c.cell_type, c.source) for c in built.cells], file
            )


class FakeModel(BaseHTTPRequestHandler):
    seen = []
    refuse = False

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        FakeModel.seen.append(payload)
        if FakeModel.refuse:  # as OpenRouter answers when the credits are gone
            self.send_response(402)
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"{}")
            return
        reply = json.dumps(
            {"recommended_action": "field_goal", "rationale": "a test reply"}
        )
        body = json.dumps(
            {
                "id": "test",
                "provider": "local",
                "model": payload["model"],
                "choices": [{"message": {"content": reply}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 1, "completion_tokens": 1},
            }
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class LocalRunTests(unittest.TestCase):
    def setUp(self):
        FakeModel.seen = []
        FakeModel.refuse = False
        server = ThreadingHTTPServer(("127.0.0.1", 0), FakeModel)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.url = f"http://127.0.0.1:{server.server_address[1]}/v1/chat/completions"
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = Path(folder.name)

    def run_script(self, *extra):
        with contextlib.redirect_stdout(io.StringIO()) as shown:
            code = rx.main(
                [
                    "--pilot",
                    "--server",
                    self.url,
                    "--output-dir",
                    str(self.out),
                    "--models",
                    "ibm-granite/granite-4.2-8b",
                    *extra,
                ]
            )
        return code, shown.getvalue()

    def test_a_run_writes_every_reply_and_a_second_run_sends_nothing(self):
        code, shown = self.run_script()
        self.assertEqual(code, 0, shown)
        self.assertIn("every call has a reply", shown)
        records = rx.rt.latest_records(
            self.out / "pilot" / "pilot_ibm-granite_granite-4.2-8b.jsonl"
        )
        self.assertEqual(len(records), 10)
        self.assertEqual({r["outcome"] for r in records.values()}, {"ok"})
        self.assertEqual(len(FakeModel.seen), 10)
        self.assertEqual(self.run_script()[0], 0)
        self.assertEqual(len(FakeModel.seen), 10)

    def test_a_refused_call_stops_the_later_commands(self):
        FakeModel.refuse = True
        with contextlib.redirect_stdout(io.StringIO()) as shown:
            code = rx.main(
                [
                    "--server",
                    self.url,
                    "--output-dir",
                    str(self.out),
                    "--workers",
                    "1",
                    "--models",
                    "anthropic/claude-opus-5.5",
                ]
            )
        self.assertEqual(code, 1)
        self.assertIn("stopped early", shown.getvalue())
        # The first command's first call is refused; its other two commands send nothing.
        self.assertEqual(len(FakeModel.seen), 1)

    def test_the_large_models_together_send_eight_calls_at_once(self):
        self.assertEqual(rx.LARGE_WORKERS * len(rx.LARGE), 8)

    def test_a_server_needs_its_own_output_folder(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            rx.main(["--pilot", "--server", self.url])


if __name__ == "__main__":
    unittest.main()
