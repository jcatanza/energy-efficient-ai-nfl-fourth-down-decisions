"""
Offline tests for checkpoint7/nfl-fourth-down/costs/time_nfl4th.py. R is not run.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "checkpoint7" / "nfl-fourth-down" / "costs"))

import time_nfl4th as tn  # noqa: E402


class Nfl4thTimeTests(unittest.TestCase):
    def test_per_play_skips_the_first_call(self):
        p = tn.per_play({"plays": 50, "call_seconds": [4.0, 2.0, 1.0]})
        self.assertEqual(p["first_call_seconds"], 4.0)
        self.assertEqual(p["later_call_seconds"], 1.5)
        self.assertAlmostEqual(p["seconds_per_play"], 0.03)

    def test_one_call_is_used_when_there_is_no_later_call(self):
        p = tn.per_play({"plays": 10, "call_seconds": [2.0]})
        self.assertEqual(p["later_call_seconds"], 2.0)

    def test_the_key_names_fifty_distinct_plays(self):
        self.assertEqual(len(tn.study_plays()), 50)

    def test_machine_reports_cores(self):
        self.assertGreater(tn.machine()["logical_cores"], 0)


if __name__ == "__main__":
    unittest.main()
