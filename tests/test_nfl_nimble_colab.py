"""
Offline tests for the Nimble Colab run: colab/run_nimble.py and colab/make_nimble_notebook.py.
No Colab, no card and no model: run() gets a stand-in scorer.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import ast
import contextlib
import hashlib
import json
import sys
import tempfile
import unittest
from collections import Counter, defaultdict
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
for sub in ("colab", ""):
    sys.path.insert(0, str(STUDY / sub))

import run_nimble as rn  # noqa: E402
import run_trial as rt  # noqa: E402

sys.path.insert(0, str(STUDY / "scores_200"))
import latency_200 as lat  # noqa: E402

try:
    import nbformat  # noqa: F401

    import make_nimble_notebook as mn
except ImportError:  # nbformat is not a project dependency
    mn = None

JOBS = rn.plan()


def listed_actions(context):
    """The actions in the order the context's "Actions:" list gives them."""
    lines = context.split("\n")
    start = lines.index("Actions:") + 1
    out = []
    for line in lines[start:]:
        if not line.startswith("- "):
            break
        out.append(line[2:].split(":")[0])
    return out


def fake_result(job, pick=0):
    """A result shaped like the helper's ParallelScorer.score()."""
    n = len(job["actions"])
    probs = {
        a: (0.7 if i == pick else 0.3 / (n - 1)) for i, a in enumerate(job["actions"])
    }
    return {
        "output": {rn.FIELD: job["actions"][pick]},
        "fields": {
            rn.FIELD: {
                "prediction": job["actions"][pick],
                "probabilities": probs,
                "logits": {a: float(i) for i, a in enumerate(job["actions"])},
            }
        },
        "temperature": 1.0,
        "temperature_fitted": False,
    }


class FakeScorer:
    def __init__(self, fail=None):
        self.calls = []
        self.adapter_on = True
        self.fail = fail or (lambda job: None)

    def score(self, context, schema):
        job = next(j for j in JOBS if j["context"] == context and j["schema"] == schema)
        self.calls.append((job["case_id"], self.adapter_on))
        error = self.fail(job)
        if error is not None:
            raise error
        return fake_result(job)

    @contextlib.contextmanager
    def disable_adapter(self):
        self.adapter_on = False
        try:
            yield
        finally:
            self.adapter_on = True


class PlanTest(unittest.TestCase):
    def test_counts_match_the_design(self):
        self.assertEqual(len(JOBS), 4512)
        per = Counter((j["model_key"], j["condition"]) for j in JOBS)
        self.assertEqual(set(per.values()), {752})
        per_set = Counter((j["model_key"], j["play_set"]) for j in JOBS)
        self.assertEqual(per_set[("nimble", "200")], 502 * 3)
        self.assertEqual(per_set[("nimble", "between")], 250 * 3)

    def test_each_file_holds_each_prompt_once(self):
        keys = Counter((j["output"], rt.job_key(j)) for j in JOBS)
        self.assertEqual(max(keys.values()), 1)

    def test_models_run_one_after_the_other(self):
        keys = [j["model_key"] for j in JOBS]
        self.assertEqual(keys, ["nimble"] * 2256 + ["base"] * 2256)

    def test_the_context_drops_only_the_reply_format(self):
        for j in JOBS:
            self.assertNotIn("Reply with JSON", j["context"])
            self.assertNotIn("recommended_action", j["context"])
            self.assertIn("Game situation:", j["context"])
            self.assertEqual(listed_actions(j["context"]), j["actions"])
            self.assertEqual(
                j["schema"],
                {
                    rn.FIELD: {
                        "type": "enum",
                        "description": rn.QUESTION,
                        "choices": j["actions"],
                    }
                },
            )

    def test_each_action_holds_each_place_once(self):
        places = defaultdict(Counter)
        for j in JOBS:
            if j["model_key"] == "nimble" and j["condition"] == "none":
                for place, action in enumerate(j["actions"]):
                    places[(j["play_set"], j["case_id"])][(action, place)] += 1
        self.assertEqual(len(places), 300)
        for counts in places.values():
            n = len({a for a, _ in counts})
            self.assertEqual(len(counts), n * n)  # every action in every place
            self.assertEqual(set(counts.values()), {1})

    def test_pilot(self):
        jobs = rn.pilot_plan()
        self.assertEqual(len(jobs), 30)
        self.assertEqual({j["order"] for j in jobs}, {"usual"})
        self.assertEqual(len({j["case_id"] for j in jobs}), rn.PILOT_PLAYS)
        self.assertEqual(
            Counter(j["model_key"] for j in jobs), {"nimble": 15, "base": 15}
        )


class ContextTest(unittest.TestCase):
    PROMPT = (
        "Actions:\n- punt: kick.\n- field_goal: kick.\n\nGame situation:\n- Quarter: 4\n\n"
        "Reply with JSON only, in this form:\n"
        '{"recommended_action": "punt" | "field_goal", "rationale": "at most three sentences"}\n'
    )

    def test_cuts_the_last_two_lines_and_the_blank_line(self):
        self.assertEqual(
            rn.context_for(self.PROMPT, ["punt", "field_goal"]),
            "Actions:\n- punt: kick.\n- field_goal: kick.\n\nGame situation:\n- Quarter: 4",
        )

    def test_refuses_a_prompt_whose_reply_line_lists_other_actions(self):
        for actions in (
            ["field_goal", "punt"],
            ["punt"],
            ["punt", "field_goal", "try_for_first_down"],
        ):
            with self.assertRaises(ValueError):
                rn.context_for(self.PROMPT, actions)

    def test_refuses_a_prompt_without_the_reply_lines(self):
        with self.assertRaises(ValueError):
            rn.context_for(
                "Actions:\n- punt: kick.\n\nGame situation:\n- Quarter: 4\n", ["punt"]
            )


class DownloadTest(unittest.TestCase):
    def test_pins_look_like_hashes(self):
        self.assertRegex(rn.ADAPTER_REVISION, r"^[0-9a-f]{40}$")
        self.assertRegex(rn.BASE_REVISION, r"^[0-9a-f]{40}$")
        self.assertEqual(len(rn.PINNED_SHA256), 17)
        for name in (
            "inference.py",
            "serving_schema.py",
            "parallel_schema.py",
            "extended_schema.py",
            "schema_config.json",
            "serving_config.json",
            "adapter_model.safetensors",
        ):
            self.assertRegex(rn.PINNED_SHA256[name], r"^[0-9a-f]{64}$")

    def test_reports_missing_changed_and_unpinned_files(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "a.py").write_text("print(1)\n")
            (d / "b.json").write_text("{}")
            (d / "extra.py").write_text("import os\n")
            (d / ".gitattributes").write_text("")
            (d / ".cache").mkdir()
            (d / ".cache" / "note").write_text("x")
            pins = {
                "a.py": hashlib.sha256(b"print(1)\n").hexdigest(),
                "b.json": "0" * 64,
                "c.py": "1" * 64,
            }
            with mock.patch.object(rn, "PINNED_SHA256", pins):
                problems = rn.verify_download(d)
            self.assertEqual(
                problems, ["missing: c.py", "changed: b.json", "not pinned: extra.py"]
            )
            with mock.patch.object(rn, "PINNED_SHA256", {"a.py": pins["a.py"]}):
                (d / "extra.py").unlink()
                (d / "b.json").unlink()
                self.assertEqual(rn.verify_download(d), [])

    def test_a_missing_contract_is_reported_not_raised(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(len(rn.check_contract(d)), 1)

    def test_contract_must_name_the_pinned_base(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "schema_config.json"
            path.write_text(
                json.dumps(
                    {
                        "model": rn.BASE_REPO,
                        "revision": rn.BASE_REVISION,
                        "max_length": 8192,
                    }
                )
            )
            self.assertEqual(rn.check_contract(d), [])
            path.write_text(
                json.dumps(
                    {
                        "model": "Qwen/Qwen3.5-4B",
                        "revision": rn.BASE_REVISION,
                        "max_length": 8192,
                    }
                )
            )
            self.assertEqual(len(rn.check_contract(d)), 1)


class RecordTest(unittest.TestCase):
    INFO = {
        "adapter_revision": rn.ADAPTER_REVISION,
        "base_revision": rn.BASE_REVISION,
        "code_version": {"commit": "x", "dirty": False},
    }

    def test_a_record_reads_like_the_runners(self):
        job = JOBS[0]
        rec = rn.record_for(job, fake_result(job, pick=1), 0.05, 321, self.INFO)
        self.assertEqual(rec["outcome"], "ok")
        self.assertEqual(rec["recommended_action"], job["actions"][1])
        self.assertEqual(rt.job_key(rec), rt.job_key(job))
        self.assertTrue(lat.first_try(rec))
        self.assertEqual(list(rec["probabilities"]), job["actions"])
        self.assertIsNone(rec["output_tokens"])
        self.assertEqual(rec["input_tokens"], 321)

    def test_an_action_outside_the_play_is_a_bad_action(self):
        job = JOBS[0]
        result = fake_result(job)
        result["output"][rn.FIELD] = "kneel"
        self.assertEqual(
            rn.record_for(job, result, 0.05, 1, self.INFO)["outcome"], "bad_action"
        )


class RunTest(unittest.TestCase):
    INFO = RecordTest.INFO

    def jobs(self):
        return [
            j
            for j in JOBS
            if j["case_id"] in ("c01", "c02")
            and j["order"] == "usual"
            and j["play_set"] == "200"
        ]

    def test_scores_writes_and_resumes(self):
        scorer = FakeScorer()
        jobs = self.jobs()
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(
                rn.run(
                    jobs,
                    scorer,
                    d,
                    lambda j: 300,
                    self.INFO,
                    scorer.disable_adapter,
                    log=lambda *_: None,
                ),
                (len(jobs), 0),
            )
            on = Counter(adapter for _, adapter in scorer.calls)
            self.assertEqual(on, {True: len(jobs) // 2, False: len(jobs) // 2})
            records = rn.read_records(d)
            self.assertEqual(len(records), len(jobs))
            self.assertEqual({r["model_id"] for r in records}, set(rn.MODELS.values()))
            again = FakeScorer()
            self.assertEqual(
                rn.run(
                    jobs,
                    again,
                    d,
                    lambda j: 300,
                    self.INFO,
                    again.disable_adapter,
                    log=lambda *_: None,
                ),
                (0, 0),
            )
            self.assertEqual(again.calls, [])

    def test_a_failed_prompt_is_recorded_and_repeated(self):
        jobs = self.jobs()
        bad = jobs[0]["case_id"], jobs[0]["condition"]
        scorer = FakeScorer(
            fail=lambda j: (
                ValueError("too long")
                if (j["case_id"], j["condition"]) == bad
                else None
            )
        )
        with tempfile.TemporaryDirectory() as d:
            scored, failed = rn.run(
                jobs,
                scorer,
                d,
                lambda j: 300,
                self.INFO,
                scorer.disable_adapter,
                log=lambda *_: None,
            )
            self.assertEqual(failed, 2)  # the same prompt for both models
            errors = [r for r in rn.read_records(d) if r["outcome"] == "call_error"]
            self.assertEqual(len(errors), 2)
            self.assertIn("ValueError: too long", errors[0]["call_error"])
            fixed = FakeScorer()
            self.assertEqual(
                rn.run(
                    jobs,
                    fixed,
                    d,
                    lambda j: 300,
                    self.INFO,
                    fixed.disable_adapter,
                    log=lambda *_: None,
                ),
                (2, 0),
            )

    def test_a_failed_token_count_keeps_the_score(self):
        scorer = FakeScorer()
        jobs = self.jobs()[:1]

        def broken(job):
            raise ValueError("tokenizer")

        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(
                rn.run(
                    jobs,
                    scorer,
                    d,
                    broken,
                    self.INFO,
                    scorer.disable_adapter,
                    log=lambda *_: None,
                ),
                (1, 0),
            )
            (rec,) = rn.read_records(d)
            self.assertEqual(rec["outcome"], "ok")
            self.assertIsNone(rec["input_tokens"])

    def test_stops_after_failures_in_a_row_and_on_card_memory(self):
        class OutOfMemoryError(RuntimeError):
            pass

        jobs = self.jobs()
        with tempfile.TemporaryDirectory() as d:
            always = FakeScorer(fail=lambda j: ValueError("no"))
            with self.assertRaises(RuntimeError):
                rn.run(
                    jobs,
                    always,
                    d,
                    lambda j: 300,
                    self.INFO,
                    always.disable_adapter,
                    log=lambda *_: None,
                )
            self.assertEqual(len(always.calls), rn.MAX_FAILURES_IN_A_ROW)
        with tempfile.TemporaryDirectory() as d:
            full = FakeScorer(fail=lambda j: OutOfMemoryError("CUDA out of memory"))
            with self.assertRaises(OutOfMemoryError):
                rn.run(
                    jobs,
                    full,
                    d,
                    lambda j: 300,
                    self.INFO,
                    full.disable_adapter,
                    log=lambda *_: None,
                )


class SummaryTest(unittest.TestCase):
    def test_not_applicable_items_leave_the_not_recorded_list(self):
        s = {
            "not_recorded": [
                "tokens",
                "energy",
                "time to first token",
                "tokens per second",
                "reasoning tokens",
                "time to first token per call (the server gives only its distribution)",
                "performance (scored afterwards, offline)",
            ]
        }
        rn.mark_not_applicable(s)
        self.assertEqual(
            s["not_recorded"], ["energy", "performance (scored afterwards, offline)"]
        )
        self.assertEqual(len(s["not_applicable"]), 5)

    def test_a_model_is_charged_for_its_run_time(self):
        s = rn.charge_run_time(
            {"inference_time_s": 1800, "valid_replies": 100}, 6.73, 0.10
        )
        self.assertAlmostEqual(s["compute_units"], 3.365)
        self.assertAlmostEqual(s["cost_usd"], 0.3365)
        self.assertAlmostEqual(s["cost_usd_per_valid_decision"], 0.003365)
        self.assertIsNone(
            rn.charge_run_time({"inference_time_s": 10, "valid_replies": 1}, 0.0, 0.1)[
                "cost_usd"
            ]
        )


@unittest.skipIf(mn is None, "nbformat is not installed")
class NotebookTest(unittest.TestCase):
    COMMIT = "0123456789abcdef0123456789abcdef01234567"

    def test_builds_the_same_file_each_time(self):
        a, b = mn.build(self.COMMIT), mn.build(self.COMMIT)
        self.assertEqual(nbformat.writes(a), nbformat.writes(b))
        self.assertEqual([c.id for c in a.cells], [f"cell-{i:02d}" for i in range(10)])

    def test_every_code_cell_parses_and_names_its_step(self):
        nb = mn.build(self.COMMIT)
        code = [c.source for c in nb.cells if c.cell_type == "code"]
        self.assertEqual(len(code), 8)
        for step, source in enumerate(code, 1):
            ast.parse(source)
            self.assertTrue(source.startswith(f"#@title {step}. "), source[:40])
        self.assertIn(self.COMMIT, code[0])
        self.assertIn("nfl_nimble", code[1])
        self.assertNotIn("vllm", "\n".join(code).lower())
        for pin in rn.PIP_PINS:
            self.assertIn(pin, code[2])

    def test_the_helper_is_imported_only_after_the_hash_check(self):
        load = mn.build(self.COMMIT).cells[4].source
        self.assertLess(
            load.index("rn.verify_download(ADAPTER_DIR)"),
            load.index("import inference"),
        )
        self.assertLess(
            load.index('raise RuntimeError("The download differs'),
            load.index("import inference"),
        )

    def test_step_3_removes_torchao_after_the_install(self):
        install = mn.build(self.COMMIT).cells[3].source
        self.assertLess(
            install.index("*PIP_PINS]"), install.index('"uninstall", "-y", "torchao"')
        )

    def test_step_4_clears_compiled_copies_before_the_hash_check(self):
        load = mn.build(self.COMMIT).cells[4].source
        check = load.index("rn.verify_download(ADAPTER_DIR)")
        self.assertLess(load.index("sys.dont_write_bytecode = True"), check)
        self.assertLess(load.index('shutil.rmtree(f"{ADAPTER_DIR}/__pycache__"'), check)

    def test_the_session_start_survives_a_restart(self):
        settings = mn.build(self.COMMIT).cells[1].source
        with tempfile.TemporaryDirectory() as d:
            code = settings.replace('WORK_DIR = "/content"', f"WORK_DIR = {d!r}")
            first, second = {}, {}
            exec(code, first)
            exec(code, second)  # a restarted session: new globals, same disk
            self.assertEqual(first["SESSION_START"], second["SESSION_START"])

    def test_a_committed_notebook_matches_its_generator(self):
        path = STUDY / "colab" / "nfl_nimble_colab.ipynb"
        if not path.exists():
            self.skipTest(
                "the notebook is built after the commit that holds its scripts"
            )
        nb = nbformat.read(path, as_version=4)
        commit = next(
            line.split('"')[1]
            for line in nb.cells[1].source.splitlines()
            if line.startswith("REPO_COMMIT")
        )
        self.assertEqual(nbformat.writes(nb), nbformat.writes(mn.build(commit)))


if __name__ == "__main__":
    unittest.main()
