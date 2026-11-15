"""Tests for checkpoint7/nfl-fourth-down/ranges/fixed_split_check.py."""

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "ranges"))

import fixed_split_check as fs  # noqa: E402


class FixedSplitTests(unittest.TestCase):
    def test_the_four_groups_are_the_design_split(self):
        self.assertEqual(
            fs.design_groups(), {"close_2": 52, "close_3": 48, "clear_2": 46, "clear_3": 54}
        )

    def test_the_plain_range_equals_game_range(self):
        vals = [0.0, 1.0, 2.0, 4.0, 0.5, 3.0]
        kinds = ["close", "close", "clear", "clear", "close", "clear"]
        groups = ["close_2", "close_3", "clear_2", "clear_3", "close_2", "clear_3"]
        games = ["g1", "g1", "g2", "g3", "g4", "g4"]
        plain, _, _ = fs.three_ranges(vals, kinds, groups, games, fs.design_groups())
        self.assertEqual(plain, fs.game_range(vals, games))

    def test_a_fixed_split_weights_the_groups_not_the_replies(self):
        # Close replies average 0, clear replies average 3; with 3 close and 1 clear reply the
        # plain mean is 0.75, while the split fixed by kind gives (0 + 3) / 2 = 1.5.
        vals, kinds = [0.0, 0.0, 0.0, 3.0], ["close", "close", "close", "clear"]
        groups, games = ["close_2", "close_2", "close_2", "clear_2"], ["a", "b", "c", "d"]
        plain, kind, _ = fs.three_ranges(vals, kinds, groups, games, {"close_2": 1, "clear_2": 1})
        self.assertAlmostEqual(plain[0], 0.75)
        self.assertAlmostEqual(kind[0], 1.5)

    def test_the_committed_page_finds_no_changed_verdict(self):
        text = (fs.OUT_MD).read_text(encoding="utf-8")
        self.assertIn("Verdicts that differ between the three ways: none.", text)
        self.assertIn("Model+systems: 34.", text)


if __name__ == "__main__":
    unittest.main()
