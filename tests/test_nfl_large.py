"""
Offline tests for checkpoint7/nfl-fourth-down/large/score_large.py. No model call is made.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "large"))

import score_large as sl  # noqa: E402

KEY = {
    "c01": {
        "best": "field_goal",
        "kind": "close",
        "deficit": {"try_for_first_down": 0.8, "field_goal": 0.0},
        "coach": "try_for_first_down",
    },
    "c02": {
        "best": "try_for_first_down",
        "kind": "clear",
        "deficit": {"try_for_first_down": 0.0, "punt": 6.0},
        "coach": "qb_kneel",
    },
}
M = "anthropic/claude-opus-5.5"


def record(case, cond, seed, action, cost=0.01):
    return {
        "model_id": M,
        "case_id": case,
        "condition": cond,
        "seed": seed,
        "outcome": "ok",
        "recommended_action": action,
        "cost_usd": cost,
        "output_tokens": 100,
        "elapsed_s": 2.0,
    }


class LargeScoreTests(unittest.TestCase):
    def test_baselines_skip_a_coach_action_not_offered(self):
        b = sl.baselines(KEY)
        self.assertEqual(b["always try for a first down"], {"c01": 0.8, "c02": 0.0})
        self.assertEqual(b["the coaches"], {"c01": 0.8})

    def test_five_tests_per_model_and_holm_never_lowers(self):
        recs = [
            record(c, cond, s, KEY[c]["best"])
            for c in KEY
            for cond in sl.CONDITIONS
            for s in (1, 2)
        ]
        rows = sl.st.score_calls(recs, KEY)
        fam = sl.tests(rows, KEY, [M])
        self.assertEqual(len(fam), 5)
        for t in fam:
            self.assertGreaterEqual(t["p_holm"], t["p"])
        rule = [t for t in fam if t["left"] == "E" and t["right"].startswith("always")][
            0
        ]
        self.assertAlmostEqual(rule["diff"], -0.4)

    def test_report_counts_cost_and_valid_replies(self):
        recs = [
            record(c, cond, 1, KEY[c]["best"]) for c in KEY for cond in sl.CONDITIONS
        ]
        md = sl.report(recs, KEY)
        self.assertIn("| Claude Opus 5.5 | 4 | 0.04 | 0.0100 | 100 | 2.0 |", md)
        self.assertIn("2 of 2", md)

    def test_system_a_gives_up_nothing(self):
        given, tries = sl.system_a(KEY)
        self.assertEqual(given, 0.0)
        self.assertEqual(tries, 0.5)


if __name__ == "__main__":
    unittest.main()
