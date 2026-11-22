"""
Offline tests for checkpoint7/nfl-fourth-down/colab/qwen_colab_run_figures.py, on the committed
files of Qwen 2.5 7B's System G run on Colab (study log entry 48) and of its heuristics trials
on Colab (entry 59).

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "colab"))

import qwen_colab_run_figures as qf  # noqa: E402

RESULTS = STUDY / "results"


class Qwen35HeuristicsRunFiguresTests(unittest.TestCase):
    """Qwen3.5-9B's heuristics run on Colab, with its reasoning on (study log entry 65).

    The runtime stopped after 4,274 calls and restarted at 05:57:12 UTC for the last 238. The
    first session's monitor and CodeCarbon files were lost, so energy covers the restart only.
    """

    MONITOR = RESULTS / "monitor_qwen35_reasoning_heuristics_every_order.csv"
    RESTART = datetime(2026, 11, 22, 5, 57, 12, tzinfo=timezone.utc).timestamp()

    def setUp(self):
        self.paths = sorted(RESULTS.glob("trial_heuristics_*_qwen35_reasoning_colab.jsonl"))
        self.whole = qf.figures(self.MONITOR, self.paths)
        self.restart = qf.figures(self.MONITOR, self.paths, since=self.RESTART)
        self.cc = qf.codecarbon_check(
            self.MONITOR, RESULTS / "codecarbon_qwen35_reasoning_heuristics_every_order.csv"
        )

    def test_the_whole_run_has_no_energy_because_the_monitor_covers_the_restart_only(self):
        self.assertEqual(self.whole["calls"], 4512)
        self.assertEqual(self.whole["valid replies"], 4457)
        self.assertEqual(self.whole["energy"], qf.NOT_RECORDED)
        self.assertEqual(self.whole["peak card memory (MiB)"], qf.NOT_RECORDED)
        self.assertEqual(round(self.whole["tokens out per call"]), 3334)
        self.assertEqual(round(self.whole["median latency per call (s)"], 1), 77.0)

    def test_the_figures_the_study_log_quotes_for_the_restart(self):
        f = self.restart
        self.assertEqual((f["calls"], f["valid replies"]), (238, 234))
        self.assertEqual(round(f["seconds of calls"]), 389)
        self.assertEqual(round(f["idle power (W)"]), 62)
        self.assertEqual(round(f["mean power during calls (W)"]), 363)
        self.assertEqual(round(f["energy during calls (Wh)"], 2), 39.08)
        self.assertEqual(round(f["energy above idle (Wh)"], 2), 32.42)
        self.assertEqual(round(f["energy above idle per valid reply (J)"]), 499)
        self.assertEqual(f["peak card memory (MiB)"], 73758)
        self.assertEqual(round(f["tokens out per call"]), 3237)
        self.assertEqual(round(f["median latency per call (s)"], 1), 60.6)

    def test_codecarbon_and_the_monitor_agree_on_the_card_within_half_a_percent(self):
        self.assertEqual(round(self.cc["CodeCarbon seconds"]), 461)
        self.assertEqual(round(self.cc["CodeCarbon card energy (Wh)"], 2), 40.30)
        monitor = self.cc["monitor card energy over the same seconds (Wh)"]
        self.assertEqual(round(monitor, 2), 40.43)
        self.assertLess(abs(monitor / self.cc["CodeCarbon card energy (Wh)"] - 1), 0.005)

    def test_a_time_after_every_call_is_refused(self):
        with self.assertRaises(ValueError):
            qf.figures(self.MONITOR, self.paths, since=self.RESTART + 86400)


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
