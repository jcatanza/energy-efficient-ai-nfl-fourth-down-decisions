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
        self.assertEqual(names, ar.G_PENDING - colab)

    def test_only_the_g_run_set_names_system_g(self):
        settings = self.code[0].replace('"%s"' % COMMIT, '"x"')
        for run_set, conditions in (
            ("system G, every order", ["--conditions", "risk"]),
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

    def test_the_server_ignores_the_model_download_defaults(self):
        self.assertIn('"--generation-config", "vllm"', self.code[3])

    def test_a_short_commit_is_refused(self):
        with self.assertRaises(SystemExit):
            mq.build("abc1234")


if __name__ == "__main__":
    unittest.main()
