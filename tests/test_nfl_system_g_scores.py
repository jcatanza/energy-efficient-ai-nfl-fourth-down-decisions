"""
Offline tests for real_mix/score_system_g.py, which scores system G beside system C.

The scorer re-averages each model's G replies to the real mix of 2026 plays, as Table 4 does,
compares G with C and with a reference with no model (the action with the highest expected
points), and gives each of G's three questions its own Holm count, with each missing test at
p = 1. It also checks whether one count over Table 4 and G's reliability tests would change a
verdict.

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
        self.assertEqual(read, ar.G_RUN_FILES)

    def test_g_is_planned_for_the_ten_models_of_systems_b_to_d(self):
        models = g.g_models()
        self.assertEqual(len(models), 10)
        self.assertIn("qwen/qwen-2.5-7b-instruct", models)
        self.assertIn("qwen/qwen3.5-9b#reasoning-off", models)
        self.assertFalse(set(models) & set(g.srm.rt.RETIRED))
        # G's own Holm count: its ten rows. Expected points alone, a benchmark, has no test
        # since 22 November 2026 (study log entry 64); until then it was the eleventh.
        self.assertEqual(g.HOLM_ROWS, len(models))
        # Each comparison has one test for each of those models.
        self.assertEqual(g.DIFF_ROWS, len(models))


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
        diff = g.difference(g_values, c_values, self.info, self.counts)
        point, lo, hi, p, dropped = diff
        for x in (point, lo, hi):
            self.assertAlmostEqual(x, -0.25)
        self.assertEqual(dropped, 0)
        # Every redraw lies below zero, so the count gives p = 0 and the bound is 2 in 10,000.
        self.assertEqual(p, 0.0)
        self.assertAlmostEqual(g.two_sided_upper(diff), 0.0002)

    def test_a_difference_centered_on_zero_has_a_large_p_value(self):
        plays = sorted(self.info[0])
        a = {c: 1.0 + (0.5 if i % 2 else -0.5) for i, c in enumerate(plays)}
        b = {c: 1.0 for c in plays}
        point, lo, hi, p, _ = g.difference(a, b, self.info, self.counts)
        self.assertLess(lo, 0)
        self.assertGreater(hi, 0)
        self.assertGreater(p, 0.05)


class DifferenceTableTests(unittest.TestCase):
    """Each comparison has its own Holm count of ten tests (17 November 2026)."""

    CLEAR = (-0.50, -0.60, -0.40, 0.0, 0)  # no redraw at or above zero
    NONE = (0.00, -0.10, 0.10, 0.5, 0)

    def test_a_missing_test_enters_at_p_1_and_the_bound_is_printed(self):
        rows = [
            ("google/gemma-3-4b-it", self.CLEAR),
            ("mistralai/ministral-8b-2512", self.NONE),
        ]
        table = g.difference_table(rows, 8, "G minus C")
        # The clear difference: 10 x 0.0002 = 0.002, an upper bound. The other: 9 x 0.5, capped.
        self.assertIn(
            "| Gemma 3 4B | -0.50 (-0.60 to -0.40) | p < 0.001 | yes (p < 0.002) |",
            table,
        )
        self.assertIn(
            "| Ministral 8B | +0.00 (-0.10 to +0.10) | p = 0.500 | no (p = 1.000) |",
            table,
        )

    def test_the_tests_must_add_up_to_ten(self):
        with self.assertRaises(ValueError):
            g.difference_table([("google/gemma-3-4b-it", self.CLEAR)], 8, "G minus C")

    def test_a_p_value_above_zero_is_its_own_bound(self):
        self.assertEqual(g.two_sided_upper(self.NONE), 0.5)


class OneCountTests(unittest.TestCase):
    """One count over Table 4 and G's reliability tests, against the separate counts."""

    def test_a_verdict_that_one_count_would_flip_is_named(self):
        # Apart, "a" is alone: 0.013 passes. Together it is second of three: 2 x 0.013 = 0.026.
        n, changed = g.one_count([("a", 0.013)], [("c", 0.001), ("d", 1.0)])
        self.assertEqual((n, changed), (3, ["a"]))

    def test_no_flip_when_every_verdict_survives(self):
        n, changed = g.one_count([("a", 0.0001)], [("c", 0.0001), ("d", 1.0)])
        self.assertEqual((n, changed), (3, []))


@unittest.skipUnless(HAVE_NUMPY, "numpy is needed for the redraws")
class CommittedPageTests(unittest.TestCase):
    def test_the_committed_page_equals_a_fresh_build(self):
        self.assertEqual(g.report(), PAGE.read_text(encoding="utf-8"))

    def test_the_committed_page_holds_the_figures_the_study_log_quotes(self):
        text = PAGE.read_text(encoding="utf-8")
        for line in (
            "| Llama 3.1 8B | **0.84 (0.73 to 0.95)** | **0.82 (0.71 to 0.94)** "
            "| 0 | yes (p = 0.001) | yes (p = 0.001) | 1,655 of 2,240 (73.9%) |",
            "| Granite 4.2 8B | **0.68 (0.57 to 0.80)** | **0.20 (0.14 to 0.26)** "
            "| 0 | yes (p < 0.001) | yes (p < 0.001) | 2,239 of 2,255 (99.3%) |",
            # A benchmark: its figure in italics, with no test and no verdict.
            "| Expected points alone (no model) | - | _0.18 (0.12 to 0.25)_ | 0 | - | - | - |",
            "The Holm count holds 10 tests",
            "That action is nfl4th's best action on 262 of them.",
            # The check of separate counts (study log entry 50).
            "One Holm count over Table 4's 34 tests and these 10, 44 in all, would change "
            "no verdict.",
            # Table 2: G minus C.
            "| Granite 4.2 8B | -0.49 (-0.61 to -0.37) | p < 0.001 | yes (p < 0.002) |",
            "| Llama 3.1 8B | -0.01 (-0.11 to +0.07) | p = 0.770 | no (p = 0.770) |",
            "| Gemma 4 26B A4B | -0.05 (-0.11 to +0.00) | p = 0.072 | no (p = 0.144) |",
            # Table 3: G minus expected points alone.
            "| Gemma 3 4B | +0.43 (+0.32 to +0.54) | p < 0.001 | yes (p < 0.002) |",
            "| Granite 4.2 8B | +0.02 (+0.00 to +0.03) | p = 0.008 | yes (p = 0.025) |",
            "| Gemma 4 26B A4B | -0.01 (-0.06 to +0.03) | p = 0.550 | no (p = 0.550) |",
            # Qwen3.5-9B, the last G rows (study log entry 53).
            "| Qwen3.5-9B, reasoning on | **0.58 (0.49 to 0.68)** | **0.22 (0.17 to 0.28)** "
            "| 0 | yes (p < 0.001) | yes (p < 0.001) | 2,148 of 2,226 (96.5%) |",
            "| Qwen3.5-9B, reasoning on | -0.36 (-0.47 to -0.26) | p < 0.001 | yes (p < 0.002) |",
            "| Qwen3.5-9B, reasoning on | +0.04 (+0.02 to +0.07) | p = 0.002 | yes (p = 0.007) |",
            "| Qwen3.5-9B, reasoning off (control) | +0.10 (+0.04 to +0.17) | p = 0.001 "
            "| yes (p = 0.006) |",
            "Every G row is in, so no test enters a count at p = 1.",
        ):
            self.assertIn(line, text)
        # Nine models with no redraw at 1.0: 10 x 0.0001 = 0.0010 prints "p < 0.001".
        self.assertEqual(text.count("| yes (p < 0.001) | yes (p < 0.001) |"), 9)
        self.assertNotIn("**0.18 (0.12 to 0.25)**", text)  # the benchmark is never bold
        self.assertNotIn("over 45", text)
        self.assertNotIn("still to come", text)
        # Beyond luck after Holm: G improves on C for eight models, and eight give up more than
        # expected points alone; no model gives up less than it beyond luck.
        table_2 = text[text.index("## Table 2") : text.index("## Table 3")]
        table_3 = text[text.index("## Table 3") :]
        self.assertEqual(table_2.count("| yes (p"), 8)
        self.assertEqual(table_3.count("| yes (p"), 8)
        beats_the_rule = [
            row
            for row in table_3.splitlines()
            if "| yes (p" in row and float(row.split("|")[2].split()[0]) < 0
        ]
        self.assertEqual(beats_the_rule, [])


if __name__ == "__main__":
    unittest.main()
