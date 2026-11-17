"""
Offline tests for real_mix/score_paired.py, H2's paired comparisons of systems C and D with B.

The scorer takes each model's per-play values in B, C and D, balanced for order as in Table 4,
re-averages C minus B and D minus B to the real mix of 2026 plays, and runs one Holm count over
the 20 tests (study log entries 50 and 52).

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

import score_paired as sp  # noqa: E402
import score_system_g as g  # noqa: E402

try:
    import numpy  # noqa: F401

    HAVE_NUMPY = True
except ImportError:
    HAVE_NUMPY = False

PAGE = STUDY / "results" / "paired_comparisons.md"
BALANCED_CSV = (
    STUDY
    / "results"
    / "tables"
    / "score_real_mix_balanced_for_the_order_of_the_actions.csv"
)

CLEAR = (-0.50, -0.60, -0.40, 0.0, 0)  # no redraw at or above zero
NONE = (0.00, -0.10, 0.10, 0.5, 0)


def twenty(first=CLEAR, rest=NONE):
    """Twenty rows in table order, the first with `first` and the others with `rest`."""
    rows = [(m, s, rest, 300) for m in sp.models() for _, s in sp.ADDED]
    rows[0] = (rows[0][0], rows[0][1], first, 300)
    return rows


class CountTests(unittest.TestCase):
    def test_the_count_holds_two_comparisons_for_each_of_the_ten_models(self):
        self.assertEqual(sp.models(), g.g_models())
        self.assertEqual(len(sp.models()), 10)
        self.assertEqual(sp.HOLM_TESTS, 2 * len(sp.models()))
        self.assertEqual([s for _, s in sp.ADDED], ["C", "D"])

    def test_the_tests_must_add_up_to_twenty(self):
        with self.assertRaises(ValueError):
            sp.paired_table(twenty()[:19])

    def test_a_duplicated_row_in_place_of_a_missing_one_stops_the_table(self):
        rows = twenty()
        rows[1] = rows[0]  # two C rows for Gemma 3 4B and no D row
        with self.assertRaises(ValueError):
            sp.paired_table(rows)

    def test_a_difference_with_no_p_value_stops_the_table(self):
        nan = float("nan")
        with self.assertRaises(ValueError):
            sp.paired_table(twenty(first=(nan, nan, nan, nan, 0)))


class PairedTableTests(unittest.TestCase):
    def test_a_clear_difference_prints_its_bound_over_twenty(self):
        table, verdicts = sp.paired_table(twenty())
        # The clear difference: 20 x 0.0002 = 0.004, an upper bound. The others: 19 x 0.5, capped.
        self.assertIn(
            "| Gemma 3 4B | C minus B | -0.50 (-0.60 to -0.40) | 300 | p < 0.001 "
            "| yes (p < 0.004) |",
            table,
        )
        self.assertIn(
            "| Gemma 3 4B | D minus B | +0.00 (-0.10 to +0.10) | 300 | p = 0.500 "
            "| no (p = 1.000) |",
            table,
        )
        self.assertEqual(sum(b for *_, b in verdicts), 1)

    def test_the_summary_sorts_helps_hurts_and_within_luck(self):
        hurt = (0.40, 0.30, 0.50, 0.0, 0)
        rows = twenty()
        rows[1] = (rows[1][0], rows[1][1], hurt, 300)  # Gemma 3 4B, D minus B
        _, verdicts = sp.paired_table(rows)
        text = sp.summary(verdicts)
        self.assertIn(
            "system C gives up less than B for 1 (Gemma 3 4B), and more for none", text
        )
        self.assertIn(
            "system D gives up less than B for none, and more for 1 (Gemma 3 4B)", text
        )
        self.assertIn(
            "The difference is within luck for 9 (Qwen 2.5 7B; Llama 3.1 8B;", text
        )


@unittest.skipUnless(HAVE_NUMPY, "numpy is needed for the redraws")
class CommittedPageTests(unittest.TestCase):
    def test_the_committed_page_equals_a_fresh_build(self):
        self.assertEqual(sp.report(), PAGE.read_text(encoding="utf-8"))


class CommittedFiguresTests(unittest.TestCase):
    def test_the_committed_page_holds_the_figures_the_study_log_quotes(self):
        text = PAGE.read_text(encoding="utf-8")
        for line in (
            "| Qwen 2.5 7B | C minus B | -1.67 (-1.89 to -1.46) | 300 | p < 0.001 "
            "| yes (p < 0.004) |",
            "| Gemma 3 4B | C minus B | -0.15 (-0.29 to -0.02) | 300 | p = 0.027 "
            "| no (p = 0.081) |",
            "| Llama 3.1 8B | D minus B | +0.55 (+0.41 to +0.70) | 299 | p < 0.001 "
            "| yes (p < 0.004) |",
            "| Qwen3.5-9B, reasoning on | C minus B | -0.14 (-0.25 to -0.04) | 297 | p = 0.007 "
            "| yes (p = 0.029) |",
            "| Nemotron 3 Nano 30B A3B | C minus B | +0.05 (-0.06 to +0.15) | 300 | p = 0.398 "
            "| no (p = 0.398) |",
        ):
            self.assertIn(line, text)

    def test_with_every_play_compared_a_difference_is_table_4s_figures_apart(self):
        # Re-averaging is linear, so on the same plays the mean difference equals the
        # difference of the means. The committed figures carry two decimals, hence 0.011.
        with open(BALANCED_CSV, encoding="utf-8", newline="") as f:
            col = "With between plays, re-averaged (figure)"
            fig = {(r["Model"], r["System"]): float(r[col]) for r in csv.DictReader(f)}
        checked = 0
        for line in PAGE.read_text(encoding="utf-8").splitlines():
            cells = [c.strip() for c in line.split("|")[1:-1]]
            if (
                len(cells) != 6
                or not cells[1].endswith(" minus B")
                or cells[3] != "300"
            ):
                continue
            system = cells[1][0]
            point = float(cells[2].split()[0])
            expected = fig[(cells[0], system)] - fig[(cells[0], "B")]
            self.assertAlmostEqual(point, expected, delta=0.011, msg=line)
            checked += 1
        self.assertEqual(checked, 17)  # three rows compare fewer than 300 plays


if __name__ == "__main__":
    unittest.main()
