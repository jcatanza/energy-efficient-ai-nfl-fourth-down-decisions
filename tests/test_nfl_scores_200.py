"""
Offline tests for checkpoint7/nfl-fourth-down/scores_200/score_200.py. No model call is made.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import math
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
        self.assertEqual(sc.range_under_bar((0.5, 0.2, 0.99)), "yes")
        self.assertEqual(sc.range_under_bar((0.5, 0.2, 1.0)), "no")
        self.assertEqual(sc.excludes_zero((-0.1, -0.2, -0.01)), "yes")
        self.assertEqual(sc.excludes_zero((0.1, -0.2, 0.3)), "no")
        self.assertEqual(sc.f2(-0.001), "0.00")


class TestHolm(unittest.TestCase):
    """The Holm rule: p-values from the game redraws, adjusted within each set."""

    def test_holm_skips_a_missing_p_value(self):
        adj = sc.st.holm([0.01, None, float("nan"), 0.04])
        self.assertAlmostEqual(adj[0], 0.02)
        self.assertTrue(math.isnan(adj[1]) and math.isnan(adj[2]))
        self.assertAlmostEqual(adj[3], 0.04)

    def test_one_sided_p_counts_redraws_at_or_above_the_bound(self):
        games = ["g1", "g2", "g3", "g4"]
        self.assertEqual(sc.game_p_at_least([0.1, 0.2, 0.3, 0.2], games, 1.0), 0.0)
        self.assertEqual(sc.game_p_at_least([2.0, 3.0, 2.5, 4.0], games, 1.0), 1.0)
        self.assertTrue(math.isnan(sc.game_p_at_least([], [], 1.0)))

    def test_paired_game_test_matches_paired_difference(self):
        a = [
            {"case_id": c, "outcome": "ok", "deficit_pp": v}
            for c, v in (("p1", 1.0), ("p2", 3.0), ("p3", 2.0))
        ]
        b = [
            {"case_id": c, "outcome": "ok", "deficit_pp": v}
            for c, v in (("p1", 0.5), ("p2", 1.0), ("p3", 2.5))
        ]
        games = {"p1": "g1", "p2": "g2", "p3": "g3"}
        n, rng_t, p = sc.paired_game_test(a, b, games)
        self.assertEqual((n, rng_t), sc.paired_difference(a, b, games))
        self.assertTrue(0.0 <= p <= 1.0)

    def test_beyond_luck_cell(self):
        self.assertEqual(sc.beyond_luck(0.0004), "yes (p < 0.001)")
        self.assertEqual(sc.beyond_luck(0.085), "no (p = 0.085)")

    def test_committed_scores_carry_the_holm_columns(self):
        text = (STUDY / "results" / "scores_200.md").read_text(encoding="utf-8")
        # Holm counts only the models still in the study (Joseph, 15 November 2026): 34 of the 43
        # model+systems; 12 of the 15 C-minus-B tests and 10 of the 13 D-minus-B tests.
        self.assertIn("12 tests in the C-minus-B column and 10 in the D-minus-B column", text)
        self.assertIn("adjusted by Holm over the 34 model+systems of models still in the study", text)
        self.assertIn("reliable if, and only if", text)
        # 3 retired models: 3 rows each in the model table, 2 cells each in the difference table
        self.assertEqual(text.count("outside the count (retired)"), 3 * 3 + 3 * 2)
        self.assertNotIn("do not allow for making many comparisons", sc.__doc__)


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
