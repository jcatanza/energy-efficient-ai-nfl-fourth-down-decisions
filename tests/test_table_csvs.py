"""
Tests for checkpoint7/nfl-fourth-down/table_csvs.py, which saves every Markdown table of a
registered results page as its own CSV file in results/tables/ (study log entry 39).

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY))

import table_csvs as tc  # noqa: E402


def expected_files():
    files = {}
    for page in tc.PAGES:
        text = (tc.RESULTS / page).read_text(encoding="utf-8")
        files.update(tc.page_csvs(page, text))
    return files


class CommittedCsvFilesTest(unittest.TestCase):
    def test_every_table_of_every_registered_page_has_its_current_csv(self):
        files = expected_files()
        # 35 since 15 November 2026: real_mix_scores.md gained Table 4, the reliability test that counts.
        # 37 since 19 November 2026: trees_table4.md adds its two tables (settings and figures).
        # 38 since 20 November 2026: invalid_as_worst.md adds its one table (the rows).
        self.assertEqual(len(files), 38)
        for name, text in files.items():
            path = tc.TABLES / name
            self.assertTrue(path.exists(), name)
            self.assertEqual(path.read_text(encoding="utf-8"), text, name)

    def test_no_csv_file_is_left_over_from_an_old_table(self):
        on_disk = {p.name for p in tc.TABLES.glob("*.csv")}
        self.assertEqual(on_disk, set(expected_files()))

    def test_the_agreed_example_name(self):
        self.assertIn("build_at_a_glance_language_models.csv", expected_files())

    def test_each_registered_script_writes_its_own_csvs(self):
        for page, script in tc.PAGES.items():
            source = (STUDY / script).read_text(encoding="utf-8")
            self.assertIn("table_csvs.write(OUT_MD, __file__)", source, script)
            self.assertIn(f'"{page}"', source, script)


class SplittingTest(unittest.TestCase):
    def test_a_figure_with_its_range_and_bold_splits_into_four_columns(self):
        rows = tc.table_rows(
            ["Model", "Given up (95% range)", "Seconds"],
            [
                ["A", "**0.58 (0.32 to 0.92)**", "1.2"],
                ["B", "2.58 (2.05 to 3.13)", "0.6"],
                ["C", "not run", "3.0"],
            ],
        )
        self.assertEqual(
            rows,
            [
                [
                    "Model",
                    "Given up (figure)",
                    "Given up (range low)",
                    "Given up (range high)",
                    "Given up (reliable)",
                    "Seconds",
                ],
                ["A", "0.58", "0.32", "0.92", "yes", "1.2"],
                ["B", "2.58", "2.05", "3.13", "no", "0.6"],
                ["C", "not run", "", "", "", "3.0"],
            ],
        )

    def test_an_italic_figure_is_a_reference_with_no_verdict(self):
        # Study log entry 64: a benchmark's figure is shown in italics, with no test.
        rows = tc.table_rows(
            ["Model", "Given up (95% range)"],
            [["Gemma 4", "**0.22 (0.16 to 0.28)**"], ["System H", "_0.22 (0.13 to 0.32)_"]],
        )
        self.assertEqual(rows[1], ["Gemma 4", "0.22", "0.16", "0.28", "yes"])
        self.assertEqual(rows[2], ["System H", "0.22", "0.13", "0.32", "-"])

    def test_a_table_without_bold_gets_no_reliable_column(self):
        rows = tc.table_rows(
            ["Model", "C minus B (95% range)"], [["A", "-0.68 (-1.13 to -0.26)"]]
        )
        self.assertEqual(
            rows,
            [
                [
                    "Model",
                    "C minus B (figure)",
                    "C minus B (range low)",
                    "C minus B (range high)",
                ],
                ["A", "-0.68", "-1.13", "-0.26"],
            ],
        )

    def test_a_points_lost_column_without_ranges_keeps_its_bold_as_reliable(self):
        rows = tc.table_rows(
            ["Model", "B: situation only, percentage points lost", "Cost"],
            [["A", "**0.16**", "$7.76"], ["B", "2.58", "$0.04"]],
        )
        self.assertEqual(
            rows[0],
            [
                "Model",
                "B: situation only, percentage points lost (figure)",
                "B: situation only, percentage points lost (reliable)",
                "Cost",
            ],
        )
        self.assertEqual(
            rows[1:], [["A", "0.16", "yes", "$7.76"], ["B", "2.58", "no", "$0.04"]]
        )

    def test_a_plain_column_keeps_its_text_without_markdown_marks(self):
        rows = tc.table_rows(["Rule", "Plays"], [["`always try`", "200"]])
        self.assertEqual(rows, [["Rule", "Plays"], ["always try", "200"]])


class NamingTest(unittest.TestCase):
    def test_names_drop_the_table_number_and_number_repeated_headings(self):
        text = "\n".join(
            [
                "## Table 2. Each rule, on 300 plays",
                "| a | b |",
                "|---|---|",
                "| 1 | 2 |",
                "",
                "## Counts",
                "| a |",
                "|---|",
                "| 1 |",
                "",
                "| b |",
                "|---|",
                "| 2 |",
            ]
        )
        names = [name for name, _, _ in tc.page_tables(text)]
        self.assertEqual(names, ["each_rule_on_300_plays", "counts_1", "counts_2"])
        # table_headings pairs each name with its heading's text, for the results index.
        self.assertEqual(
            tc.table_headings(text),
            [
                ("each_rule_on_300_plays", "Table 2. Each rule, on 300 plays"),
                ("counts_1", "Counts"),
                ("counts_2", "Counts"),
            ],
        )

    def test_a_table_before_any_heading_is_refused(self):
        with self.assertRaises(ValueError):
            tc.page_tables("| a |\n|---|\n| 1 |\n")

    def test_a_page_its_script_does_not_own_is_refused(self):
        with self.assertRaises(ValueError):
            tc.write(
                tc.RESULTS / "at_a_glance.md", STUDY / "scores_200" / "score_200.py"
            )


if __name__ == "__main__":
    unittest.main()
