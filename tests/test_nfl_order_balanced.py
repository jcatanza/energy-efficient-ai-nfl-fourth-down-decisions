"""
Offline tests for checkpoint7/nfl-fourth-down/position/score_balanced.py. No model call is made.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "position"))

import score_balanced as sb  # noqa: E402


def row(case, given, ok=True):
    return {"case_id": case, "outcome": "ok" if ok else "not_json", "deficit_pp": given}


class TestBalanced(unittest.TestCase):
    def test_each_play_averages_its_own_orders(self):
        rows = {
            "usual": [row("a", 1.0), row("a", 3.0), row("b", 3.0)],
            "reversed": [row("a", 0.0)],
            "rotation 2": [row("b", 6.0)],
            "rotation 3": [row("b", 0.0), row("b", 0.0, ok=False)],
        }
        values, missing = sb.balanced_play_values(rows, {"a": 2, "b": 3})
        self.assertEqual(values, {"a": 1.0, "b": 3.0})  # (2+0)/2 and (3+6+0)/3
        self.assertEqual(missing, [])

    def test_a_play_missing_an_order_is_left_out(self):
        rows = {
            "usual": [row("b", 3.0)],
            "reversed": [],
            "rotation 2": [row("b", 6.0)],
            "rotation 3": [],
        }
        values, missing = sb.balanced_play_values(rows, {"b": 3})
        self.assertEqual(values, {})
        self.assertEqual(missing, ["b"])

    def test_three_action_plays_ignore_the_reversed_order(self):
        self.assertEqual(sb.orders_of(3), ("usual", "rotation 2", "rotation 3"))
        self.assertEqual(sb.orders_of(2), ("usual", "reversed"))


if __name__ == "__main__":
    unittest.main()
