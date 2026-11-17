"""
Offline tests for real_mix/score_system_g.py, which scores system G beside system C.

The scorer re-averages each model's G replies to the real mix of 2026 plays, as Table 4 does,
compares G with C play by play, applies Holm over 45 rows with each missing G row at p = 1,
and gives a reference with no model: the action with the highest expected points.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "real_mix"))
sys.path.insert(0, str(STUDY / "all_replies"))

import build_all_replies as ar  # noqa: E402
import score_system_g as g  # noqa: E402

try:
    import numpy  # noqa: F401

    HAVE_NUMPY = True
except ImportError:
    HAVE_NUMPY = False

PAGE = STUDY / "results" / "system_g_scores.md"


class GFileTests(unittest.TestCase):
    def test_the_all_replies_list_names_the_files_the_scorer_reads(self):
        read = {name for names in g.G_FILES.values() for name in names}
        self.assertEqual(read, ar.G_PENDING)

    def test_g_is_planned_for_the_ten_models_of_systems_b_to_d(self):
        models = g.g_models()
        self.assertEqual(len(models), 10)
        self.assertIn("qwen/qwen-2.5-7b-instruct", models)
        self.assertIn("qwen/qwen3.5-9b#reasoning-off", models)
        self.assertFalse(set(models) & set(g.srm.rt.RETIRED))
        # G's own Holm count (17 November 2026): its ten rows and the expected-points rule.
        self.assertEqual(g.HOLM_ROWS, len(models) + 1)


class HolmBoundTests(unittest.TestCase):
    def test_a_missing_row_at_p_1_bounds_every_final_adjusted_value(self):
        """Holm never raises an adjusted value when another p-value falls, so p = 1 is the
        worst case for a row still to come."""
        known = [0.0001, 0.001, 0.004, 0.02, 0.3]
        worst = g.st.holm(known + [1.0])
        for p in (0.00005, 0.002, 0.01, 0.5, 1.0):
            final = g.st.holm(known + [p])
            for bound, value in zip(worst, final):
                self.assertLessEqual(value, bound + 1e-12)


class FollowsTopTests(unittest.TestCase):
    def test_only_the_models_valid_g_replies_count(self):
        def row(model, cond, outcome, chosen):
            return {
                "model_id": model,
                "condition": cond,
                "outcome": outcome,
                "case_id": "c01",
                "chosen": chosen,
            }

        rows = {
            "usual": [
                row("m", "risk", "ok", "punt"),
                row("m", "risk", "ok", "field_goal"),
                row("m", "risk", "not_json", None),
                row("m", "components", "ok", "punt"),
                row("x", "risk", "ok", "punt"),
            ],
            "reversed": [row("m", "risk", "ok", "punt")],
        }
        self.assertEqual(g.follows_top(rows, "m", {"c01": "punt"}), (2, 3))


@unittest.skipUnless(HAVE_NUMPY, "numpy is needed for the redraws")
class FigureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key, cls.info = g.srm.load_info()
        cls.counts = g.srm.real_counts()
        cls.top = g.top_expected_points()

    def test_c33s_top_expected_points_is_the_field_goal(self):
        """Play c33: 2.63 after a field goal, 1.19 after a try for a first down."""
        self.assertEqual(self.top["c33"], "field_goal")
        self.assertEqual(self.key["c33"]["best"], "try_for_first_down")

    def test_the_rule_alone_reproduces_lus_figure_and_the_pages(self):
        """0.35 on the 200 test plays, Lu Zhu's figure for her chooser (14 November 2026),
        and 0.18 (0.12 to 0.25) on the real mix, best on 262 of 300 plays."""
        fig, best, plays = g.expected_points_alone(
            self.key, self.info, self.counts, self.top
        )
        self.assertEqual([round(x, 2) for x in fig[:3]], [0.18, 0.12, 0.25])
        self.assertEqual((best, plays), (262, 300))
        test = [self.key[c]["deficit"][self.top[c]] for c in self.top if c[0] == "c"]
        self.assertEqual(len(test), 200)
        self.assertEqual(round(sum(test) / len(test), 2), 0.35)

    def test_g_minus_c_is_the_shift_when_g_is_c_less_a_constant(self):
        c_values = {c: 1.0 + i % 3 for i, c in enumerate(sorted(self.info[0]))}
        g_values = {c: v - 0.25 for c, v in c_values.items()}
        point, lo, hi, _, dropped = g.difference(
            g_values, c_values, self.info, self.counts
        )
        for x in (point, lo, hi):
            self.assertAlmostEqual(x, -0.25)
        self.assertEqual(dropped, 0)


@unittest.skipUnless(HAVE_NUMPY, "numpy is needed for the redraws")
class CommittedPageTests(unittest.TestCase):
    def test_the_committed_page_equals_a_fresh_build(self):
        self.assertEqual(g.report(), PAGE.read_text(encoding="utf-8"))

    def test_the_committed_page_holds_the_figures_the_study_log_quotes(self):
        text = PAGE.read_text(encoding="utf-8")
        for line in (
            "| Llama 3.1 8B | **0.84 (0.73 to 0.95)** | **0.82 (0.71 to 0.94)** "
            "| -0.01 (-0.11 to +0.07) | 0 | yes (p = 0.001) | yes (p = 0.004) "
            "| 1,655 of 2,240 (73.9%) |",
            "| Granite 4.2 8B | **0.68 (0.57 to 0.80)** | **0.20 (0.14 to 0.26)** "
            "| -0.49 (-0.61 to -0.37) | 0 | yes (p < 0.001) | yes (p < 0.002) "
            "| 2,239 of 2,255 (99.3%) |",
            "| Expected points alone (no model) | - | **0.18 (0.12 to 0.25)** | - | 0 "
            "| yes (p < 0.001) | yes (p < 0.002) | - |",
            "its own Holm count of 11 rows",
            "That action is nfl4th's best action on 262 of them.",
        ):
            self.assertIn(line, text)
        # Seven models and the rule: 11 x 0.0001 = 0.0011 prints "p < 0.002".
        self.assertEqual(text.count("| yes (p < 0.001) | yes (p < 0.002) |"), 8)
        self.assertNotIn("over 45", text)


if __name__ == "__main__":
    unittest.main()
