"""
Offline tests for checkpoint7/nfl-fourth-down/colab/qwen_colab_run_figures.py, on the committed
files of Qwen 2.5 7B's System G run on Colab (study log entry 48) and of its heuristics trials
on Colab (entry 59).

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


class HeuristicsRunFiguresTests(unittest.TestCase):
    """Qwen 2.5 7B's heuristics trials on Colab, the first run with CodeCarbon (entry 59)."""

    MONITOR = RESULTS / "monitor_heuristics_every_order_qwen_colab.csv"

    def setUp(self):
        self.f = qf.figures(
            self.MONITOR, sorted(RESULTS.glob("trial_heuristics_*_qwen_colab.jsonl"))
        )
        self.cc = qf.codecarbon_check(
            self.MONITOR, RESULTS / "codecarbon_heuristics_every_order_qwen_colab.csv"
        )

    def test_the_run_holds_every_call(self):
        self.assertEqual(self.f["calls"], 4512)
        self.assertEqual(self.f["valid replies"], 4512)

    def test_the_figures_the_study_log_quotes(self):
        self.assertEqual(round(self.f["seconds of calls"]), 266)
        self.assertEqual(round(self.f["idle power (W)"]), 61)
        self.assertEqual(round(self.f["mean power during calls (W)"]), 322)
        self.assertEqual(round(self.f["energy during calls (Wh)"], 2), 23.75)
        self.assertEqual(round(self.f["energy above idle (Wh)"], 2), 19.25)
        self.assertEqual(
            round(self.f["energy above idle per valid reply (J)"], 1), 15.4
        )

    def test_codecarbon_and_the_monitor_agree_on_the_card_within_half_a_percent(self):
        self.assertEqual(round(self.cc["CodeCarbon seconds"]), 327)
        self.assertEqual(round(self.cc["CodeCarbon card energy (Wh)"], 2), 24.71)
        monitor = self.cc["monitor card energy over the same seconds (Wh)"]
        self.assertEqual(round(monitor, 2), 24.82)
        # The monitor's samples cover all but about a second of CodeCarbon's window.
        self.assertGreater(self.cc["monitor seconds in that window"], 325)
        self.assertLess(abs(monitor / self.cc["CodeCarbon card energy (Wh)"] - 1), 0.005)
        self.assertEqual(round(self.cc["CodeCarbon processor energy (Wh)"], 2), 0.44)
        self.assertEqual(round(self.cc["CodeCarbon memory energy (Wh)"], 2), 3.44)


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
