"""
Offline tests for scores_200/latency_200.py and judge/weaker_judge_sheet.py. No model call is made.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
for sub in ("scores_200", "judge", ""):
    sys.path.insert(0, str(STUDY / sub))

import judge_reasons as jr  # noqa: E402
import latency_200 as lat  # noqa: E402
import weaker_judge_sheet as ws  # noqa: E402


class TestLatency(unittest.TestCase):
    def test_only_first_attempt_calls_count(self):
        self.assertTrue(lat.first_try({"attempts": 1, "call_error": None}))
        self.assertFalse(lat.first_try({"attempts": 2, "call_error": None}))
        self.assertFalse(lat.first_try({"attempts": 1, "call_error": "HTTP 429"}))

    def test_p90_is_inclusive(self):
        self.assertEqual(lat.p90(list(range(1, 12))), 10.0)
        self.assertEqual(lat.p90([3.0]), 3.0)
        self.assertIsNone(lat.p90([]))


def reply(case, seed=1):
    return {"model_id": "m", "case_id": case, "condition": "none", "seed": seed}


def row(r, result):
    return {**r, "result": result}


class TestSheet3(unittest.TestCase):
    def test_takes_only_weak_flags_and_fills_with_double_passes(self):
        reps = [reply(f"c{i:02d}") for i in range(1, 9)]
        large = ["argues for choice"] * 8
        large[1] = "argues for another"  # both judges flag c02: not "only the smaller"
        weak = ["argues for choice"] * 8
        weak[0] = "unclear"  # only the smaller judge flags c01
        weak[1] = "argues for another"
        weak[2] = (
            "argues for another"  # c03 is flagged only by the smaller, but already labeled
        )
        rows_large = [row(r, x) for r, x in zip(reps, large)]
        rows_weak = [row(r, x) for r, x in zip(reps, weak)]
        labeled = {jr.reply_key(reps[2])}
        sample, n_only = ws.draw_sample_3(reps, rows_large, rows_weak, labeled, n=4)
        cases = {r["case_id"] for r in sample}
        self.assertEqual(n_only, 1)
        self.assertEqual(len(sample), 4)
        self.assertIn("c01", cases)
        self.assertNotIn("c02", cases)
        self.assertNotIn("c03", cases)
        self.assertEqual(
            sample, ws.draw_sample_3(reps, rows_large, rows_weak, labeled, n=4)[0]
        )


if __name__ == "__main__":
    unittest.main()
