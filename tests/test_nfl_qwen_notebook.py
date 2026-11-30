"""Tests for checkpoint7/nfl-fourth-down/colab/make_qwen_notebook.py (no Colab, no GPU)."""

import ast
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
NFL = HERE.parent / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(NFL / "colab"))
sys.path.insert(0, str(NFL))

try:
    import nbformat  # noqa: F401

    import make_qwen_notebook as mq
except ImportError:  # nbformat is not a project dependency
    mq = None

import run_trial as rt  # noqa: E402

COMMIT = "0123456789abcdef0123456789abcdef01234567"


@unittest.skipIf(mq is None, "nbformat is not installed")
class QwenNotebookTests(unittest.TestCase):
    def setUp(self):
        self.nb = mq.build(COMMIT)
        self.code = [c.source for c in self.nb.cells if c.cell_type == "code"]

    def test_every_code_cell_is_valid_python(self):
        for src in self.code:
            ast.parse(src)

    def test_settings_pin_the_commit_and_the_model(self):
        settings = self.code[0]
        self.assertIn(f'REPO_COMMIT = "{COMMIT}"', settings)
        self.assertIn(f'BUNDLE_FILE = "thea_{COMMIT[:7]}.bundle"', settings)
        self.assertIn(rt.MODELS[0][0], settings)
        self.assertEqual(rt.MODELS[0][0], mq.MODEL_ID)

    def test_the_run_uses_the_local_server_and_resumes(self):
        run = self.code[5]
        self.assertIn('"--server", SERVER_URL', run)
        self.assertIn('"--resume"', run)
        self.assertIn("in JOBS + JOBS:", run)  # a second pass resends the failed calls
        self.assertIn("cases_200/cases.json", self.code[0])

    def run_sets(self):
        scope = {}
        exec(
            self.code[0].replace('"%s"' % COMMIT, '"x"'), scope
        )  # the settings cell is plain Python
        return scope["RUN_SETS"]

    def test_the_usual_run_set_is_the_200_plays(self):
        self.assertEqual(
            self.run_sets()["200 plays, usual order"],
            [("cases_200/cases.json", False, "trial_200_qwen_colab.jsonl", 1800)],
        )

    def test_the_every_order_run_set_matches_the_case_files(self):
        import json

        parts = self.run_sets()["every order and between plays"]
        total = 0
        for cases_file, two_only, name, expected in parts:
            data = json.loads((NFL / cases_file).read_text())
            cases = data if isinstance(data, list) else data["cases"]
            n = (
                sum(1 for c in cases if len(c["actions"]) == 2)
                if two_only
                else len(cases)
            )
            self.assertEqual(n * 3 * 3, expected, name)  # 3 systems x 3 seeds
            total += expected
        self.assertEqual(total, 4968)
        self.assertEqual(len({p[2] for p in parts}), len(parts))  # one file per part

    def test_the_g_run_set_matches_the_case_files_and_holds_g_prompts(self):
        import json

        parts = self.run_sets()["system G, every order"]
        total = 0
        for cases_file, two_only, name, expected in parts:
            data = json.loads((NFL / cases_file).read_text())
            cases = data if isinstance(data, list) else data["cases"]
            if two_only:
                cases = [c for c in cases if len(c["actions"]) == 2]
            self.assertTrue(all("risk" in c["prompts"] for c in cases), cases_file)
            self.assertEqual(len(cases) * 3, expected, name)  # one system x 3 seeds
            self.assertTrue(name.startswith("trial_g_"), name)
            total += expected
        self.assertEqual(total, 2256)
        self.assertEqual(len({p[2] for p in parts}), len(parts))  # one file per part
        # The Colab files are the OpenRouter G files' names with "_qwen_colab" added.
        sys.path.insert(0, str(NFL / "all_replies"))
        import build_all_replies as ar

        colab = {n for n in ar.G_RUN_FILES if n.endswith("_qwen_colab.jsonl")}
        self.assertEqual({p[2] for p in parts}, colab)
        names = {p[2].replace("_qwen_colab", "") for p in parts}
        # Qwen3.5-9B's OpenRouter G files add "_qwen" to the same names (study log entry 53).
        qwen35 = {n.replace(".jsonl", "_qwen.jsonl") for n in names}
        self.assertLessEqual(qwen35, ar.G_RUN_FILES)
        self.assertEqual(names, ar.G_RUN_FILES - colab - qwen35)

    def test_the_heuristics_run_set_matches_the_case_files_and_openrouter(self):
        import json

        parts = self.run_sets()["heuristics trials, every order"]
        g_parts = self.run_sets()["system G, every order"]
        total = 0
        for (cases_file, two_only, name, expected), g in zip(parts, g_parts):
            data = json.loads((NFL / cases_file).read_text())
            cases = data if isinstance(data, list) else data["cases"]
            if two_only:
                cases = [c for c in cases if len(c["actions"]) == 2]
            for cond in ("heuristics_b", "heuristics_c"):
                self.assertTrue(all(cond in c["prompts"] for c in cases), cases_file)
            # Two systems x 3 seeds.
            self.assertEqual(len(cases) * 2 * 3, expected, name)
            # The same plays and orders as system G, in the same sequence.
            self.assertEqual((cases_file, two_only), g[:2], name)
            total += expected
        self.assertEqual(total, 4512)
        self.assertEqual(len({p[2] for p in parts}), len(parts))  # one file per part
        # The OpenRouter drivers write trial_heuristics_<part>_<model>.jsonl for these parts.
        driver = (NFL / "rules_page" / "run_heuristics_trials.sh").read_text()
        driver_parts = re.findall(r"^  run (\w+) --cases", driver, re.M)
        self.assertEqual(
            [f"trial_heuristics_{d}_qwen_colab.jsonl" for d in driver_parts],
            [p[2] for p in parts],
        )
        # The replies table and the scorer expect exactly these Colab files.
        sys.path.insert(0, str(NFL / "all_replies"))
        import build_all_replies as ar

        colab = {n for n in ar.HEURISTICS_RUN_FILES if n.endswith("_qwen_colab.jsonl")}
        self.assertEqual({p[2] for p in parts}, colab)

    def test_the_g_without_labels_run_set_mirrors_g_and_holds_its_prompts(self):
        import json

        parts = self.run_sets()["system G without labels, every order"]
        g_parts = self.run_sets()["system G, every order"]
        self.assertEqual(len(parts), len(g_parts))
        total = 0
        for (cases_file, two_only, name, expected), g in zip(parts, g_parts):
            # The same plays, orders and call counts as system G, in files of their own.
            self.assertEqual((cases_file, two_only, expected), g[:2] + g[3:], name)
            self.assertEqual(name, g[2].replace("trial_g_", "trial_g_no_labels_", 1))
            data = json.loads((NFL / cases_file).read_text())
            cases = data if isinstance(data, list) else data["cases"]
            if two_only:
                cases = [c for c in cases if len(c["actions"]) == 2]
            self.assertTrue(all("risk_no_labels" in c["prompts"] for c in cases), cases_file)
            total += expected
        self.assertEqual(total, 2256)

    def test_only_the_g_and_heuristics_run_sets_name_their_systems(self):
        settings = self.code[0].replace('"%s"' % COMMIT, '"x"')
        for run_set, conditions in (
            ("system G, every order", ["--conditions", "risk"]),
            ("system G without labels, every order", ["--conditions", "risk_no_labels"]),
            (
                "heuristics trials, every order",
                ["--conditions", "heuristics_b", "heuristics_c"],
            ),
            ("every order and between plays", []),
        ):
            scope = {}
            exec(
                re.sub(r'RUN_SET = "[^"]*"', f'RUN_SET = "{run_set}"', settings), scope
            )
            self.assertEqual(scope["CONDITIONS"], conditions, run_set)
        for cell in (self.code[4], self.code[5]):  # the preflight and the full run
            self.assertIn("*CONDITIONS]", cell)

    def test_the_run_starts_and_stops_the_card_monitor(self):
        run = self.code[5]
        self.assertIn("colab/gpu_monitor.py", run)
        self.assertIn("finally:", run)

    def settings_scope(self):
        scope = {}
        exec(self.code[0].replace('"%s"' % COMMIT, '"x"'), scope)
        return scope

    def test_codecarbon_is_pinned_and_installed_apart_from_vllm(self):
        scope = self.settings_scope()
        self.assertEqual(scope["CODECARBON_VERSION"], mq.CODECARBON_VERSION)
        self.assertTrue(scope["USE_CODECARBON"])
        self.assertEqual(scope["CODECARBON_NAME"], "codecarbon_extra_abc")
        install = self.code[2]
        self.assertIn('f"codecarbon=={CODECARBON_VERSION}"', install)
        # A failed CodeCarbon install turns it off instead of stopping the run.
        self.assertIn("USE_CODECARBON = False", install)
        self.assertNotIn("codecarbon", install.split("if USE_CODECARBON:")[0])
        # The shared install step stays free of it: the Gemma 4 notebook reuses it.
        self.assertNotIn("CODECARBON", mq.INSTALL)

    def test_the_saved_codecarbon_file_holds_energy_and_no_location(self):
        keep = set(self.settings_scope()["CODECARBON_KEEP"])
        self.assertTrue({"energy_consumed", "gpu_energy", "duration"} <= keep)
        location = {
            "country_name",
            "country_iso_code",
            "region",
            "longitude",
            "latitude",
            "cloud_provider",
            "cloud_region",
            "on_cloud",
        }
        self.assertFalse(keep & location)

    def test_codecarbon_runs_offline_beside_the_monitor_and_cannot_stop_the_run(self):
        run = self.code[5]
        self.assertIn("OfflineEmissionsTracker(", run)
        self.assertIn('tracking_mode="machine"', run)
        self.assertIn("measure_power_secs=1", run)
        # It starts after the monitor and stops inside the monitor's finally block.
        self.assertLess(run.index("gpu_monitor.py"), run.index("tracker.start()"))
        self.assertGreater(run.index("tracker.stop()"), run.index("finally:"))
        # Both its start and its stop catch every error, so the run's results are never at risk.
        self.assertEqual(run.count("except Exception as err:"), 2)
        # Only the trimmed file goes to Drive; the full file stays on the Colab disk.
        self.assertIn('cc_full = f"{WORK_DIR}/', run)
        self.assertIn('cc_csv = f"{OUT_DIR}/', run)
        # The log is closed in the finally block, since Drive uploads a file only once closed.
        self.assertGreater(run.index("cc_log.close()"), run.index("finally:"))

    def test_the_server_ignores_the_model_download_defaults(self):
        self.assertIn('"--generation-config", "vllm"', self.code[3])

    def test_a_short_commit_is_refused(self):
        with self.assertRaises(SystemExit):
            mq.build("abc1234")

    # Step 8 (study log entry 60): record the cost, save to Drive, then end the runtime once
    # every part is done.
    def run_end_step(self, lines_per_part, extra_line=None, rate=0.0, balance=0.0, started=1800):
        """Run step 8 against a fake google.colab, with a runtime that started `started` seconds
        ago. Return (the calls it made, in order; the session file it wrote).
        extra_line, if given, ends part_a.jsonl, after a blank line."""
        import json
        import tempfile
        import time
        import types
        from unittest import mock

        made = []
        colab = types.ModuleType("google.colab")
        colab.drive = types.SimpleNamespace(flush_and_unmount=lambda: made.append("flush"))
        colab.runtime = types.SimpleNamespace(unassign=lambda: made.append("unassign"))
        google = types.ModuleType("google")
        google.colab = colab
        jobs = [("cases.json", False, "part_a.jsonl", 2), ("cases.json", False, "part_b.jsonl", 1)]
        now = time.time()
        first_file = tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt")
        first_file.write(str(now - started + 120 if started is not None else now))
        first_file.close()
        self.addCleanup(Path(first_file.name).unlink)
        first_file = first_file.name
        scope = {
            "JOBS": jobs, "RUN_SET": "heuristics trials, every order",
            "UNITS_PER_HOUR": rate, "BALANCE_BEFORE": balance, "UNIT_PRICE_USD": 0.10,
            "SESSION_NAME": "session_test.json", "FIRST_STEP_1_FILE": first_file,
            "runtime_start": lambda: None if started is None else now - started,
            "print": lambda *a: None,
        }
        with tempfile.TemporaryDirectory() as out:
            for name, case_ids in lines_per_part.items():
                with open(f"{out}/{name}", "w", encoding="utf-8") as fh:
                    for case_id in case_ids:
                        fh.write(json.dumps({"case_id": case_id, "condition": "x", "seed": 1}) + "\n")
                    if extra_line is not None and name == "part_a.jsonl":
                        fh.write("\n" + extra_line)
            scope["OUT_DIR"] = out
            with mock.patch.dict(sys.modules, {"google": google, "google.colab": colab}):
                exec(self.code[7], scope)
            with open(f"{out}/session_test.json", encoding="utf-8") as fh:
                session = json.load(fh)
        return made, session

    COMPLETE = {"part_a.jsonl": ["c1", "c2"], "part_b.jsonl": ["c1"]}

    def test_step_8_is_the_last_code_cell(self):
        self.assertEqual(len(self.code), 8)
        self.assertTrue(self.code[7].startswith("#@title 8. Record the cost, save to Drive"))

    def test_step_8_saves_to_drive_then_ends_the_runtime_when_every_part_is_complete(self):
        made, session = self.run_end_step(self.COMPLETE)
        self.assertEqual(made, ["flush", "unassign"])
        self.assertTrue(session["every_part_complete"])

    def test_step_8_saves_but_leaves_the_runtime_on_when_a_part_is_short(self):
        # part_b is missing, and part_a's second line repeats a call, so it holds 1 of 2.
        made, session = self.run_end_step({"part_a.jsonl": ["c1", "c1"]})
        self.assertEqual(made, ["flush"])
        self.assertFalse(session["every_part_complete"])

    def test_step_8_still_saves_when_a_line_was_cut_off_and_leaves_the_runtime_on(self):
        made, _ = self.run_end_step(self.COMPLETE, extra_line='{"case_id": "c')
        self.assertEqual(made, ["flush"])

    FAILED = '{"case_id": "c2", "condition": "x", "seed": 1, "call_error": "ReadTimeout"}'
    ANSWERED = '{"case_id": "c2", "condition": "x", "seed": 1, "call_error": null}'

    def test_step_8_leaves_the_runtime_on_when_a_calls_latest_record_is_an_error(self):
        made, session = self.run_end_step(self.COMPLETE, extra_line=self.FAILED)
        self.assertEqual(made, ["flush"])
        self.assertFalse(session["every_part_complete"])

    def test_step_8_counts_a_failed_call_that_a_later_pass_answered(self):
        made, _ = self.run_end_step(self.COMPLETE, extra_line=f"{self.FAILED}\n{self.ANSWERED}")
        self.assertEqual(made, ["flush", "unassign"])

    def repair(self, content):
        """Run step 6's repair on one results file. Return (its new bytes, the copies kept)."""
        import json
        import os
        import tempfile
        import time

        with tempfile.TemporaryDirectory() as out:
            path = Path(out) / "part_a.jsonl"
            path.write_bytes(content)
            scope = {"JOBS": [("cases.json", False, "part_a.jsonl", 2), ("cases.json", False, "none.jsonl", 1)],
                     "OUT_DIR": out, "json": json, "os": os, "time": time, "print": lambda *a: None}
            exec(mq.REPAIR, scope)
            copies = [p.read_bytes() for p in Path(out).glob("*.bak")]
            self.assertEqual(list(Path(out).glob("*.tmp")), [])
            return path.read_bytes(), copies

    GOOD = b'{"case_id": "c1"}\n{"case_id": "c2"}\n'

    def test_step_6_repairs_before_the_card_monitor_starts(self):
        run = self.code[5]
        self.assertLess(run.index(mq.REPAIR), run.index("gpu_monitor.py"))

    def test_the_repair_leaves_a_whole_file_alone(self):
        for content in (self.GOOD, b""):
            self.assertEqual(self.repair(content), (content, []))

    def test_the_repair_removes_a_half_written_line_and_keeps_a_copy(self):
        # The second cut ends inside a two-byte character.
        for half in (b'{"case_id": "c', '{"rationale": "caf\u00e9'.encode()[:-1]):
            self.assertEqual(self.repair(self.GOOD + half), (self.GOOD, [self.GOOD + half]))

    def test_the_repair_ends_a_whole_last_line_that_lacks_its_newline(self):
        # Without it, the runner's next record would join this line.
        self.assertEqual(self.repair(self.GOOD[:-1])[0], self.GOOD)

    def test_step_8_records_the_units_and_cost_at_the_typed_rate(self):
        # Half an hour at 6.73 units an hour is 3.365 units, $0.34 at $0.10 a unit.
        _, session = self.run_end_step(self.COMPLETE, rate=6.73, balance=337.74, started=1800)
        self.assertAlmostEqual(session["hours"], 0.5, places=2)
        self.assertAlmostEqual(session["units"], 3.365, places=2)
        self.assertAlmostEqual(session["cost_usd"], 0.34, places=2)
        self.assertAlmostEqual(session["balance_after_expected"], 334.37, places=1)
        self.assertEqual(session["units_per_hour_typed"], 6.73)
        # Step 1 first ran 2 minutes after the runtime started.
        self.assertEqual(session["minutes_from_runtime_start_to_step_1"], 2.0)

    def test_step_8_says_what_was_not_typed_or_not_recorded(self):
        _, session = self.run_end_step(self.COMPLETE)
        self.assertEqual(session["units_per_hour_typed"], "not typed")
        self.assertEqual(session["balance_before_typed"], "not typed")
        self.assertEqual(session["units"], "not recorded")
        self.assertAlmostEqual(session["hours"], 0.5, places=2)  # the hours need no typing
        _, session = self.run_end_step(self.COMPLETE, rate=6.73, started=None)
        self.assertEqual(session["runtime_start_utc"], "not recorded")
        self.assertEqual(session["units"], "not recorded")

    def test_step_1_names_the_session_file_and_leaves_the_cost_fields_untyped(self):
        scope = self.settings_scope()
        self.assertEqual(scope["SESSION_NAME"], "session_extra_abc.json")
        self.assertEqual((scope["BALANCE_BEFORE"], scope["UNITS_PER_HOUR"]), (0.0, 0.0))

    @unittest.skipUnless(Path("/proc/1/stat").exists(), "needs Linux's /proc")
    def test_step_1_reads_when_the_runtime_started(self):
        import time

        started = self.settings_scope()["runtime_start"]()
        self.assertIsNotNone(started)
        self.assertLess(started, time.time())

if __name__ == "__main__":
    unittest.main()
