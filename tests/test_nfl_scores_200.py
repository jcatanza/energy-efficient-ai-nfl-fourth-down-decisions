"""
Offline tests for checkpoint7/nfl-fourth-down/scores_200/score_200.py. No model call is made.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "scores_200"))

import score_200 as sc  # noqa: E402


def row(case, cond, given, ok=True):
    return {
        "case_id": case,
        "condition": cond,
        "outcome": "ok" if ok else "not_json",
        "deficit_pp": given,
    }


class TestPieces(unittest.TestCase):
    def test_paired_difference_uses_play_means_and_common_plays(self):
        games = {"c01": "g1", "c02": "g2", "c03": "g3"}
        a = [row("c01", "x", 1.0), row("c01", "x", 3.0), row("c02", "x", 0.0)]
        b = [row("c01", "y", 1.0), row("c02", "y", 1.0), row("c03", "y", 9.0)]
        n, (mean, lo, hi) = sc.paired_difference(a, b, games)
        self.assertEqual(n, 2)  # c03 has no reply in a
        self.assertAlmostEqual(mean, 0.0)  # (2 - 1) and (0 - 1)
        self.assertLessEqual(lo, mean)
        self.assertGreaterEqual(hi, mean)

    def test_invalid_replies_do_not_enter_play_means(self):
        means = sc.per_play_means(
            [row("c01", "x", 2.0), row("c01", "x", None, ok=False)]
        )
        self.assertEqual(means, {"c01": 2.0})

    def test_labels(self):
        self.assertEqual(sc.reliable((0.5, 0.2, 0.99)), "yes")
        self.assertEqual(sc.reliable((0.5, 0.2, 1.0)), "no")
        self.assertEqual(sc.excludes_zero((-0.1, -0.2, -0.01)), "yes")
        self.assertEqual(sc.excludes_zero((0.1, -0.2, 0.3)), "no")
        self.assertEqual(sc.f2(-0.001), "0.00")


class TestTheFiles(unittest.TestCase):
    def test_every_model_has_all_its_calls_and_no_call_twice(self):
        expected = {"small": 1800, "reasoning": 1800, "large": 1200}
        for group, n in expected.items():
            calls = Counter(r["model_id"] for r in sc.load_group(group))
            self.assertEqual(set(calls), set(sc.LISTED[group]), group)
            self.assertTrue(all(v == n for v in calls.values()), (group, calls))

    def test_qwen_2_5_comes_from_colab(self):
        recs = [r for r in sc.load_group("small") if r["model_id"] == sc.QWEN]
        self.assertTrue(all(sc.on_colab(r) for r in recs))

    def test_the_phase_2_table_is_reproduced(self):
        self.assertEqual(sc.check_phase2(), sc.PHASE2)


if __name__ == "__main__":
    unittest.main()
