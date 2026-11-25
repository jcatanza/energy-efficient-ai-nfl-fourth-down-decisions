"""
Offline tests for real_mix/score_g_no_labels.py, which scores system G without its two risk labels.

The scorer re-averages each model's replies in G without labels to the real mix of 2026 plays,
as Table 4 does, and gives each of its three questions its own Holm count of ten: reliability,
G without labels minus C (do the expected points help?) and G minus G without labels (do the two
risk labels help?).

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "real_mix"))

import score_g_no_labels as nl  # noqa: E402
import score_system_g as sg  # noqa: E402

try:
    import numpy  # noqa: F401

    HAVE_NUMPY = True
except ImportError:
    HAVE_NUMPY = False

PAGE = STUDY / "results" / "g_without_labels_scores.md"
G_PAGE = STUDY / "results" / "system_g_scores.md"


def table_rows(text, heading):
    """The data rows of the Markdown table under a heading, as lists of cells."""
    part = text.split(heading, 1)[1].split("\n## ", 1)[0]
    rows = [line for line in part.splitlines() if line.startswith("| ")]
    return [[c.strip() for c in r.strip("|").split("|")] for r in rows[1:]]


class FileTests(unittest.TestCase):
    def test_the_files_are_gs_files_with_g_no_labels_in_place_of_g(self):
        self.assertEqual(set(nl.FILES), set(sg.G_FILES))
        for order, names in nl.FILES.items():
            self.assertEqual(
                names,
                tuple(
                    "g_no_labels/" + n.replace("trial_g_", "trial_g_no_labels_", 1)
                    for n in sg.G_FILES[order]
                ),
            )
        self.assertEqual(sum(len(n) for n in nl.FILES.values()), 24)

    def test_the_condition_is_risk_no_labels_and_the_counts_hold_ten(self):
        self.assertEqual((nl.CONDITION, nl.SYSTEM), ("risk_no_labels", "G without labels"))
        self.assertEqual((nl.C_CONDITION, nl.G_CONDITION), ("components", "risk"))
        self.assertEqual(nl.HOLM_ROWS, 10)
        self.assertEqual(len(sg.g_models()), nl.HOLM_ROWS)


class LogicTests(unittest.TestCase):
    def test_only_valid_replies_in_the_condition_count_toward_the_top_action(self):
        rows = {
            "usual": [
                {"model_id": "m", "condition": "risk_no_labels", "outcome": "ok",
                 "case_id": "c1", "chosen": "punt"},
                {"model_id": "m", "condition": "risk_no_labels", "outcome": "empty",
                 "case_id": "c1", "chosen": None},
                {"model_id": "m", "condition": "risk", "outcome": "ok",
                 "case_id": "c1", "chosen": "punt"},
                {"model_id": "other", "condition": "risk_no_labels", "outcome": "ok",
                 "case_id": "c1", "chosen": "punt"},
            ],
            "reversed": [
                {"model_id": "m", "condition": "risk_no_labels", "outcome": "ok",
                 "case_id": "c1", "chosen": "field_goal"},
            ],
        }
        self.assertEqual(nl.follows_top(rows, "m", {"c1": "punt"}, "risk_no_labels"), (1, 2))

    def test_the_rows_must_add_up_to_ten(self):
        with self.assertRaises(ValueError):
            nl.reliability_lines([], ["a"] * 9)


@unittest.skipUnless(HAVE_NUMPY, "numpy is needed to rebuild the page")
class CommittedPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = PAGE.read_text(encoding="utf-8")

    def test_the_committed_page_equals_a_fresh_build(self):
        self.assertEqual(nl.report(), self.text)

    def test_every_row_is_in_and_each_table_counts_ten(self):
        self.assertIn("Every row is in, so no test enters a count at p = 1.", self.text)
        self.assertEqual(self.text.count("after Holm over 10"), 3)
        for heading in ("## Table 1.", "## Table 2.", "## Table 3."):
            self.assertEqual(len(table_rows(self.text, heading)), 10, heading)

    def test_the_c_and_g_columns_equal_system_gs_page(self):
        """C and G come from the files system G's page reads, so their figures must agree."""
        ours = {r[0]: (r[1], r[3]) for r in table_rows(self.text, "## Table 1.")}
        g_text = G_PAGE.read_text(encoding="utf-8")
        theirs = {
            r[0]: (r[1], r[2])
            for r in table_rows(g_text, "## Table 1.")
            if not r[0].startswith("Expected points alone")
        }
        self.assertEqual(ours, theirs)

    def test_the_committed_page_holds_what_study_log_entry_72_says(self):
        t1 = table_rows(self.text, "## Table 1.")
        t2 = table_rows(self.text, "## Table 2.")
        t3 = table_rows(self.text, "## Table 3.")
        # Every model is reliable, and the expected points help all ten beyond luck.
        self.assertTrue(all(r[6].startswith("yes (p < 0.001)") for r in t1))
        self.assertTrue(all(r[1].startswith("-") and r[3].startswith("yes") for r in t2))
        # The labels help none: every G minus G-without-labels is positive, four beyond luck.
        self.assertTrue(all(r[1].startswith("+") for r in t3))
        beyond = {r[0]: r[1] for r in t3 if r[3].startswith("yes")}
        self.assertEqual(
            beyond,
            {
                "Qwen 2.5 7B": "+0.21 (+0.10 to +0.33)",
                "Llama 3.1 8B": "+0.19 (+0.11 to +0.28)",
                "gpt-oss-20b": "+0.11 (+0.07 to +0.14)",
                "Qwen3.5-9B, reasoning on": "+0.04 (+0.02 to +0.06)",
            },
        )
        ep = {r[0]: (r[1], r[3]) for r in t2}
        self.assertEqual(ep["Gemma 4 26B A4B"], ("-0.08 (-0.14 to -0.01)", "yes (p = 0.020)"))
        self.assertEqual(ep["Nemotron 3 Nano 30B A3B"][0], "-0.70 (-0.85 to -0.56)")
        qwen = next(r for r in t1 if r[0] == "Qwen 2.5 7B")
        self.assertEqual(
            [c.strip("*").split()[0] for c in qwen[1:4]], ["0.91", "0.51", "0.72"]
        )
        nl_points = [float(r[2].strip("*").split()[0]) for r in t1]
        self.assertEqual((min(nl_points), max(nl_points)), (0.14, 0.63))

    def test_a_difference_sign_matches_its_columns(self):
        """G without labels minus C, and G minus G without labels, agree in sign with Table 1's
        figures wherever the figures differ by more than rounding."""
        def point(cell):
            return float(re.sub(r"[*_]", "", cell).split()[0])

        t1 = {r[0]: (point(r[1]), point(r[2]), point(r[3])) for r in table_rows(self.text, "## Table 1.")}
        for heading, a, b in (("## Table 2.", 1, 0), ("## Table 3.", 2, 1)):
            for r in table_rows(self.text, heading):
                d = float(r[1].split()[0])
                gap = t1[r[0]][a] - t1[r[0]][b]
                if abs(gap) > 0.02:
                    self.assertEqual(d > 0, gap > 0, (heading, r[0]))


if __name__ == "__main__":
    unittest.main()
