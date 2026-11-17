"""
Offline tests for checkpoint7/nfl-fourth-down/colab/qwen_colab_run_figures.py, on the committed
files of Qwen 2.5 7B's System G run on Colab (study log entry 48).

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "colab"))

import qwen_colab_run_figures as qf  # noqa: E402

RESULTS = STUDY / "results"


class GRunFiguresTests(unittest.TestCase):
    def setUp(self):
        self.f = qf.figures(
            RESULTS / "monitor_g_every_order_qwen_colab.csv",
            sorted(RESULTS.glob("trial_g_*_qwen_colab.jsonl")),
        )

    def test_the_run_holds_every_call(self):
        self.assertEqual(self.f["calls"], 2256)
        self.assertEqual(self.f["valid replies"], 2255)

    def test_the_figures_the_study_log_quotes(self):
        self.assertEqual(round(self.f["seconds of calls"]), 120)
        self.assertEqual(round(self.f["idle power (W)"]), 59)
        self.assertEqual(round(self.f["energy above idle (Wh)"], 2), 7.79)
        self.assertEqual(
            round(self.f["energy above idle per valid reply (J)"], 1), 12.4
        )

    def test_energy_above_idle_is_less_than_the_total(self):
        self.assertLess(
            self.f["energy above idle (Wh)"], self.f["energy during calls (Wh)"]
        )


if __name__ == "__main__":
    unittest.main()
