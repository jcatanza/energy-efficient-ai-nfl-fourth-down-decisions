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

        colab = {n for n in ar.G_PENDING if n.endswith("_qwen_colab.jsonl")}
        self.assertEqual({p[2] for p in parts}, colab)
        names = {p[2].replace("_qwen_colab", "") for p in parts}
        # Qwen3.5-9B's OpenRouter G files add "_qwen" to the same names (study log entry 53).
        qwen35 = {n.replace(".jsonl", "_qwen.jsonl") for n in names}
        self.assertLessEqual(qwen35, ar.G_PENDING)
        self.assertEqual(names, ar.G_PENDING - colab - qwen35)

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

        colab = {n for n in ar.HEURISTICS_PENDING if n.endswith("_qwen_colab.jsonl")}
        self.assertEqual({p[2] for p in parts}, colab)

    def test_only_the_g_and_heuristics_run_sets_name_their_systems(self):
        settings = self.code[0].replace('"%s"' % COMMIT, '"x"')
        for run_set, conditions in (
            ("system G, every order", ["--conditions", "risk"]),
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
        self.assertEqual(scope["CODECARBON_NAME"], "codecarbon_heuristics_every_order")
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

    # Step 8 (study log entry 60): save to Drive, then end the runtime once every part is done.
    def run_end_step(self, lines_per_part, extra_line=None):
        """Run step 8 against a fake google.colab; return the calls it made, in order.
        extra_line, if given, ends part_a.jsonl, after a blank line."""
        import json
        import tempfile
        import types
        from unittest import mock

        made = []
        colab = types.ModuleType("google.colab")
        colab.drive = types.SimpleNamespace(flush_and_unmount=lambda: made.append("flush"))
        colab.runtime = types.SimpleNamespace(unassign=lambda: made.append("unassign"))
        google = types.ModuleType("google")
        google.colab = colab
        jobs = [("cases.json", False, "part_a.jsonl", 2), ("cases.json", False, "part_b.jsonl", 1)]
        with tempfile.TemporaryDirectory() as out:
            for name, case_ids in lines_per_part.items():
                with open(f"{out}/{name}", "w", encoding="utf-8") as fh:
                    for case_id in case_ids:
                        fh.write(json.dumps({"case_id": case_id, "condition": "x", "seed": 1}) + "\n")
                    if extra_line is not None and name == "part_a.jsonl":
                        fh.write("\n" + extra_line)
            with mock.patch.dict(sys.modules, {"google": google, "google.colab": colab}):
                exec(self.code[7], {"JOBS": jobs, "OUT_DIR": out, "print": lambda *a: None})
        return made

    def test_step_8_is_the_last_code_cell(self):
        self.assertEqual(len(self.code), 8)
        self.assertTrue(self.code[7].startswith("#@title 8. Save to Drive and end the runtime"))

    def test_step_8_saves_to_drive_then_ends_the_runtime_when_every_part_is_complete(self):
        made = self.run_end_step({"part_a.jsonl": ["c1", "c2"], "part_b.jsonl": ["c1"]})
        self.assertEqual(made, ["flush", "unassign"])

    def test_step_8_saves_but_leaves_the_runtime_on_when_a_part_is_short(self):
        # part_b is missing, and part_a's second line repeats a call, so it holds 1 of 2.
        made = self.run_end_step({"part_a.jsonl": ["c1", "c1"]})
        self.assertEqual(made, ["flush"])

    def test_step_8_still_saves_when_a_line_was_cut_off_and_leaves_the_runtime_on(self):
        made = self.run_end_step(
            {"part_a.jsonl": ["c1", "c2"], "part_b.jsonl": ["c1"]}, extra_line='{"case_id": "c'
        )
        self.assertEqual(made, ["flush"])


if __name__ == "__main__":
    unittest.main()
