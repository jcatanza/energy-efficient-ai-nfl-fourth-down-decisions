"""
Offline tests for real_mix/score_equivalence.py, H1's equivalence test of each small model in
system C against Claude Opus 5.5 in system F, and its check against system E (study log entry 71).

The scorer takes each side's per-play values in the usual order, re-averages the differences to
the real mix of 2026 plays, runs the pair of one-sided tests at a margin of 0.25 points, and
runs one Holm count over the ten tests (methodology section 3.4).

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "real_mix"))

import score_equivalence as eq  # noqa: E402
import score_system_g as g  # noqa: E402

try:
    import numpy  # noqa: F401

    HAVE_NUMPY = True
except ImportError:
    HAVE_NUMPY = False

PAGE = STUDY / "results" / "equivalence_c_against_f.md"
CHECK_PAGE = STUDY / "results" / "equivalence_c_against_e.md"
USUAL_CSV = (
    STUDY
    / "results"
    / "tables"
    / "score_real_mix_every_model_and_system_usual_order_of_the_actions.csv"
)

INSIDE = (0.05, 0.00, 0.10, 0.0, 0)  # no redraw at or beyond either end of the margin
OUTSIDE = (0.40, 0.30, 0.50, 1.0, 0)  # every redraw at or above +0.25


def ten(first=INSIDE, rest=OUTSIDE):
    """Ten rows in table order, the first with `first` and the others with `rest`."""
    rows = [(m, rest, 300) for m in eq.models()]
    rows[0] = (rows[0][0], first, 300)
    return rows


def row(model, cond, case, value, outcome="ok"):
    return {
        "model_id": model,
        "condition": cond,
        "case_id": case,
        "deficit_pp": value,
        "outcome": outcome,
    }


class CountTests(unittest.TestCase):
    def test_the_count_holds_one_test_for_each_of_the_ten_models(self):
        self.assertEqual(eq.models(), g.g_models())
        self.assertEqual(len(eq.models()), 10)
        self.assertEqual(eq.HOLM_TESTS, len(eq.models()))

    def test_the_sides_are_system_c_and_claude_opus_in_system_f(self):
        self.assertEqual(eq.sc.SYSTEM["small"][eq.SMALL_COND], "C")
        self.assertEqual(eq.sc.SYSTEM["reasoning"][eq.SMALL_COND], "C")
        self.assertEqual(eq.sc.SYSTEM["large"][eq.LARGE_COND], "F")
        self.assertEqual(eq.large_system(eq.LARGE_COND), "F")
        self.assertIn(eq.LARGE, eq.sc.LISTED["large"])
        self.assertEqual(eq.MARGIN, 0.25)

    def test_the_check_is_claude_opus_in_system_e_on_its_own_page(self):
        self.assertEqual(eq.large_system(eq.CHECK_COND), "E")
        self.assertEqual(eq.PAGES, {eq.LARGE_COND: PAGE, eq.CHECK_COND: CHECK_PAGE})
        self.assertEqual(eq.OUT_MD, PAGE)

    def test_a_condition_with_no_page_stops_the_report(self):
        with self.assertRaises(ValueError):
            eq.heading("full")

    def test_the_tests_must_add_up_to_ten(self):
        with self.assertRaises(ValueError):
            eq.equivalence_table(ten()[:9])

    def test_a_duplicated_row_in_place_of_a_missing_one_stops_the_table(self):
        rows = ten()
        rows[1] = rows[0]
        with self.assertRaises(ValueError):
            eq.equivalence_table(rows)

    def test_a_test_with_no_p_value_stops_the_table(self):
        nan = float("nan")
        with self.assertRaises(ValueError):
            eq.equivalence_table(ten(first=(nan, nan, nan, nan, 0)))


class UsualValuesTests(unittest.TestCase):
    def test_a_play_value_is_the_mean_of_its_valid_replies_for_that_model_and_system(
        self,
    ):
        rows = [
            row("m", "components", "c1", 0.30),
            row("m", "components", "c1", 0.60),
            row("m", "components", "c1", 9.00, outcome="not_json"),
            row("m", "none", "c1", 5.00),
            row("other", "components", "c1", 7.00),
            row("m", "components", "b2", 0.10),
        ]
        values = eq.usual_values(rows, "m", "components")
        self.assertEqual(sorted(values), ["b2", "c1"])
        self.assertAlmostEqual(values["c1"], 0.45)
        self.assertAlmostEqual(values["b2"], 0.10)

    def test_a_play_with_no_valid_reply_has_no_value(self):
        rows = [row("m", "components", "c1", 0.30, outcome="empty")]
        self.assertEqual(eq.usual_values(rows, "m", "components"), {})


@unittest.skipUnless(HAVE_NUMPY, "numpy is needed for the redraws")
class EquivalenceTests(unittest.TestCase):
    """Twelve plays, two in each of the six groups, each play from its own game."""

    def setUp(self):
        groups = [(k, n) for k in ("close", "between", "clear") for n in (2, 3)]
        cases = [f"c{i}" for i in range(12)]
        self.info = (
            {c: groups[i // 2][1] for i, c in enumerate(cases)},
            {c: groups[i // 2][0] for i, c in enumerate(cases)},
            {c: f"game{i}" for i, c in enumerate(cases)},
        )
        self.counts = {grp: 1 for grp in eq.srm.ALL_SIX}
        self.large = {c: 0.10 for c in cases}

    def test_a_difference_well_inside_the_margin_has_no_redraw_beyond_it(self):
        small = {c: v + 0.10 for c, v in self.large.items()}
        point, lo, hi, p, dropped = eq.equivalence(
            small, self.large, self.info, self.counts
        )
        self.assertAlmostEqual(point, 0.10)
        self.assertAlmostEqual(lo, 0.10)
        self.assertAlmostEqual(hi, 0.10)
        self.assertEqual(p, 0.0)

    def test_a_difference_beyond_the_margin_gives_p_of_1(self):
        small = {c: v + 0.30 for c, v in self.large.items()}
        self.assertEqual(
            eq.equivalence(small, self.large, self.info, self.counts)[3], 1.0
        )
        below = {c: v - 0.30 for c, v in self.large.items()}
        self.assertEqual(
            eq.equivalence(below, self.large, self.info, self.counts)[3], 1.0
        )

    def test_a_difference_exactly_at_the_margin_counts_against_a_match(self):
        # Zero on the large side keeps the difference exactly 0.25 in binary floating point.
        large = {c: 0.0 for c in self.large}
        small = {c: 0.25 for c in self.large}
        self.assertEqual(eq.equivalence(small, large, self.info, self.counts)[3], 1.0)

    def test_only_plays_both_sides_have_are_compared(self):
        small = {c: 0.20 for c in list(self.large)[:-1]}  # one play has no small value
        small["extra"] = 5.0  # a play the large model lacks
        point = eq.equivalence(small, self.large, self.info, self.counts)[0]
        self.assertAlmostEqual(point, 0.10)


class EquivalenceTableTests(unittest.TestCase):
    def test_a_match_prints_its_bound_over_ten(self):
        table, verdicts = eq.equivalence_table(ten())
        # The match: 10 x 0.0001 = 0.001, an upper bound. The others: p = 1.
        self.assertIn(
            "| Gemma 3 4B | +0.05 (+0.00 to +0.10) | 300 | yes (p < 0.001) | yes (p < 0.001) |",
            table,
        )
        self.assertIn(
            "| Qwen 2.5 7B | +0.40 (+0.30 to +0.50) | 300 | no (p = 1.000) | no (p = 1.000) |",
            table,
        )
        self.assertEqual([a for *_, a in verdicts].count(True), 1)

    def test_the_summary_sorts_matches_after_holm_before_it_only_and_none(self):
        rows = ten()
        # 0.003 passes alone; Holm's second step multiplies it by 9, to 0.027.
        rows[1] = (rows[1][0], (0.10, 0.02, 0.18, 0.003, 0), 300)
        _, verdicts = eq.equivalence_table(rows)
        text = eq.summary(verdicts)
        self.assertIn("after the Holm adjustment: 1 (Gemma 3 4B).", text)
        self.assertIn("These match before it only: 1 (Qwen 2.5 7B).", text)
        self.assertIn("These do not match: 8 (Llama 3.1 8B;", text)


@unittest.skipUnless(HAVE_NUMPY, "numpy is needed for the redraws")
class CommittedPageTests(unittest.TestCase):
    def test_the_committed_page_equals_a_fresh_build(self):
        self.assertEqual(eq.report(), PAGE.read_text(encoding="utf-8"))

    def test_the_committed_check_page_equals_a_fresh_build(self):
        self.assertEqual(
            eq.report(large_cond=eq.CHECK_COND), CHECK_PAGE.read_text(encoding="utf-8")
        )


class CommittedFiguresTests(unittest.TestCase):
    def test_the_committed_page_holds_the_figures_the_study_log_quotes(self):
        text = PAGE.read_text(encoding="utf-8")
        for line in (
            "| Gemma 4 26B A4B | +0.06 (-0.00 to +0.14) | 300 | yes (p < 0.001) "
            "| yes (p < 0.001) |",
            "| Ministral 8B | +0.28 (+0.16 to +0.41) | 300 | no (p = 0.698) "
            "| no (p = 1.000) |",
            "| Qwen3.5-9B, reasoning off (control) | +0.28 (+0.18 to +0.39) | 300 "
            "| no (p = 0.716) | no (p = 1.000) |",
        ):
            self.assertIn(line, text)

    def test_the_check_page_keeps_the_figures_of_entry_55(self):
        text = CHECK_PAGE.read_text(encoding="utf-8")
        for line in (
            "| Gemma 4 26B A4B | +0.06 (+0.01 to +0.13) | 300 | yes (p < 0.001) "
            "| yes (p < 0.001) |",
            "| Ministral 8B | +0.28 (+0.15 to +0.41) | 300 | no (p = 0.687) "
            "| no (p = 1.000) |",
            "| Qwen3.5-9B, reasoning off (control) | +0.28 (+0.18 to +0.39) | 300 "
            "| no (p = 0.716) | no (p = 1.000) |",
        ):
            self.assertIn(line, text)

    def test_with_every_play_compared_a_difference_is_the_usual_order_figures_apart(
        self,
    ):
        # Re-averaging is linear, so on the same plays the mean difference nearly equals the
        # difference of the usual-order means; the table weights replies, the test weights
        # plays, and the committed figures carry two decimals, hence 0.011.
        with open(USUAL_CSV, encoding="utf-8", newline="") as f:
            col = "With between plays, re-averaged (figure)"
            fig = {(r["Model"], r["System"]): float(r[col]) for r in csv.DictReader(f)}
        for page, system in ((PAGE, "F"), (CHECK_PAGE, "E")):
            large = fig[("Claude Opus 5.5", system)]
            checked = 0
            for line in page.read_text(encoding="utf-8").splitlines():
                cells = [c.strip() for c in line.split("|")[1:-1]]
                if len(cells) != 5 or cells[2] != "300":
                    continue
                point = float(cells[1].split()[0])
                self.assertAlmostEqual(
                    point, fig[(cells[0], "C")] - large, delta=0.011, msg=line
                )
                checked += 1
            self.assertEqual(checked, 10, msg=page.name)


if __name__ == "__main__":
    unittest.main()
