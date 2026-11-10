"""
Offline tests for checkpoint7/nfl-fourth-down/ranges/play_ranges.py. No model call is made.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "checkpoint7" / "nfl-fourth-down" / "ranges"))

import play_ranges as pr  # noqa: E402


def row(case, given, match, outcome="ok"):
    return {"case_id": case, "deficit_pp": given, "match": match, "outcome": outcome}


class PlayRangeTests(unittest.TestCase):
    def test_point_estimate_is_the_mean_over_valid_replies(self):
        rows = [row("a", 0.0, True), row("a", 0.0, True), row("b", 3.0, False)]
        r = pr.play_range(rows, ["a", "b"], n_boot=200)
        self.assertAlmostEqual(r["given"], 1.0)
        self.assertAlmostEqual(r["share"], 2 / 3)

    def test_invalid_replies_are_skipped(self):
        rows = [row("a", 2.0, False), row("a", None, None, outcome="bad_json")]
        r = pr.play_range(rows, ["a"], n_boot=50)
        self.assertEqual(r["given"], 2.0)

    def test_range_holds_the_estimate_and_is_zero_width_when_plays_agree(self):
        rows = [row(c, 1.5, False) for c in "abcd"]
        r = pr.play_range(rows, list("abcd"), n_boot=200)
        self.assertAlmostEqual(r["given_lo"], 1.5)
        self.assertAlmostEqual(r["given_hi"], 1.5)

    def test_no_valid_reply_gives_none(self):
        self.assertIsNone(pr.play_range([], ["a"], n_boot=10))


if __name__ == "__main__":
    unittest.main()
