"""
Offline tests for checkpoint7/nfl-fourth-down/baseline/always_try.py. No model call is made.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "baseline"))

import always_try as at  # noqa: E402

KEY = {
    "c01": {
        "best": "field_goal",
        "kind": "close",
        "deficit": {"try_for_first_down": 0.8, "field_goal": 0.0},
    },
    "c02": {
        "best": "try_for_first_down",
        "kind": "clear",
        "deficit": {"try_for_first_down": 0.0, "punt": 6.0},
    },
}


def row(model, case, cond, chosen, outcome="ok"):
    return {
        "model_id": model,
        "case_id": case,
        "condition": cond,
        "outcome": outcome,
        "chosen": chosen,
        "deficit_pp": KEY[case]["deficit"][chosen] if outcome == "ok" else None,
    }


class AlwaysTryTests(unittest.TestCase):
    def test_rule_deficit_per_play(self):
        self.assertEqual(at.always_deficit(KEY), {"c01": 0.8, "c02": 0.0})

    def test_try_share_skips_invalid_and_other_models(self):
        rows = [
            row("a/m", "c01", "none", "try_for_first_down"),
            row("a/m", "c02", "none", "punt"),
            row("a/m", "c01", "none", None, outcome="bad_json"),
            row("a/other", "c01", "none", "try_for_first_down"),
        ]
        self.assertEqual(at.try_share(rows, "a/m", "none"), 0.5)
        self.assertIsNone(at.try_share(rows, "a/m", "full"))

    def test_a_model_that_always_tries_ties_the_rule(self):
        rows = [row("a/m", c, "none", "try_for_first_down") for c in KEY]
        t = [x for x in at.tests(rows, KEY, ["a/m"]) if x["cond"] == "none"][0]
        self.assertEqual(t["n"], 2)
        self.assertAlmostEqual(t["diff"], 0.0)

    def test_a_model_that_picks_the_best_action_beats_the_rule(self):
        rows = [
            row("a/m", "c01", "none", "field_goal"),
            row("a/m", "c02", "none", "try_for_first_down"),
        ]
        t = [x for x in at.tests(rows, KEY, ["a/m"]) if x["cond"] == "none"][0]
        self.assertAlmostEqual(t["diff"], -0.4)


if __name__ == "__main__":
    unittest.main()
