"""Tests for checkpoint7/nfl-fourth-down/colab/make_qwen_notebook.py (no Colab, no GPU)."""

import ast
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
        self.assertIn("cases_200/cases.json", run)

    def test_the_server_ignores_the_model_download_defaults(self):
        self.assertIn('"--generation-config", "vllm"', self.code[3])

    def test_a_short_commit_is_refused(self):
        with self.assertRaises(SystemExit):
            mq.build("abc1234")


if __name__ == "__main__":
    unittest.main()
