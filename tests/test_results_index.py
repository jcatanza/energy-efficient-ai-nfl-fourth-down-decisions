"""
Tests for checkpoint7/nfl-fourth-down/paper/build_results_index.py, the index of every results
table, document and figure the paper can draw on.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import csv
import io
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "paper"))
sys.path.insert(0, str(STUDY))

import build_results_index as ri  # noqa: E402
import table_csvs as tc  # noqa: E402


class CommittedIndexTests(unittest.TestCase):
    def test_the_three_committed_versions_equal_a_fresh_build(self):
        for ext, text in ri.build().items():
            self.assertEqual(ri.OUT[ext].read_text(encoding="utf-8"), text, ext)

    def test_the_file_names_carry_the_base_name_the_date_and_the_revision(self):
        for ext, path in ri.OUT.items():
            self.assertEqual(
                path.name, f"results-tables-documents-and-figures-index_12-11-2026-rev29.{ext}"
            )


class CoverageTests(unittest.TestCase):
    def rows(self):
        return list(csv.DictReader(io.StringIO(ri.csv_text())))

    def test_every_results_page_has_an_entry(self):
        self.assertEqual(set(ri.PAGES), {p.name for p in tc.RESULTS.glob("*.md")})

    def test_the_csv_holds_one_row_per_table_figure_and_document(self):
        tables = sum(
            len(tc.page_tables((tc.RESULTS / p).read_text(encoding="utf-8"))) for p in ri.PAGES
        )
        kinds = Counter(r["Kind"] for r in self.rows())
        self.assertEqual(
            kinds,
            {"Table": tables, "Figure": len(ri.fc.FIGURES), "Document": len(ri.DOCUMENTS)},
        )

    def test_every_listed_file_exists(self):
        for r in self.rows():
            for column in ("File", "CSV file"):
                if r[column]:
                    self.assertTrue((ROOT / r[column]).exists(), r[column])

    def test_every_table_csv_of_a_registered_page_is_listed(self):
        listed = {Path(r["CSV file"]).name for r in self.rows() if r["CSV file"]}
        self.assertEqual(listed, {p.name for p in tc.TABLES.glob("*.csv")})

    def test_the_reliability_test_is_current_and_serves_the_results_section(self):
        # Since 27 November 2026 (study log entry 73) the reliability test that counts is the one
        # of equal_weights_scores.md, over 54 model+conditions; Table 4 is kept as the record.
        row = next(
            r for r in self.rows()
            if r["Name"] == "The reliability test" and r["File"].endswith("equal_weights_scores.md")
        )
        self.assertEqual(row["Status"], "Current")
        self.assertEqual(row["Rows"], "54")
        self.assertIn("3. Results", row["Paper section"])
        table4 = next(r for r in self.rows() if r["Name"].startswith("Table 4. The reliability"))
        self.assertTrue(table4["Status"].startswith("Superseded by equal_weights_scores.md"))


class CheckTests(unittest.TestCase):
    def test_a_page_with_no_entry_stops_the_build(self):
        pages = dict(ri.PAGES)
        pages.pop("scores.md")
        with mock.patch.object(ri, "PAGES", pages):
            with self.assertRaises(ValueError):
                ri.check()

    def test_an_entry_naming_a_missing_script_stops_the_build(self):
        pages = {k: dict(v) for k, v in ri.PAGES.items()}
        pages["scores.md"]["writer"] = "no_such_script.py"
        with mock.patch.object(ri, "PAGES", pages):
            with self.assertRaises(ValueError):
                ri.check()

    def test_a_superseded_entry_must_name_a_page_with_an_entry(self):
        pages = {k: dict(v) for k, v in ri.PAGES.items()}
        pages["scores.md"]["status"] = "Superseded by no_such_page.md"
        with mock.patch.object(ri, "PAGES", pages):
            with self.assertRaises(ValueError):
                ri.check()

    def test_a_superseded_entry_must_name_a_current_page(self):
        pages = {k: dict(v) for k, v in ri.PAGES.items()}
        pages["cost_time.md"]["status"] = "Superseded by scores_200.md"  # itself superseded
        with mock.patch.object(ri, "PAGES", pages):
            with self.assertRaises(ValueError):
                ri.check()

    def test_a_team_result_page_with_no_entry_stops_the_build(self):
        docs = [d for d in ri.DOCUMENTS if not d["path"].endswith("differences_analysis.md")]
        with mock.patch.object(ri, "DOCUMENTS", docs):
            with self.assertRaises(ValueError):
                ri.check()

    def test_the_byline_follows_the_revision(self):
        self.assertTrue(ri.BYLINE.endswith("11 December 2026 (UTC), revision 29."))
        # Joseph Catanzarite ruled on 24 November 2026 that the research partner is "Claude".
        self.assertTrue(ri.BYLINE.startswith("Joseph Catanzarite, with Claude as research partner."))

    def test_current_pages_come_first(self):
        order = [ri.is_current(ri.PAGES[p]["status"]) for p in ri.page_order()]
        self.assertEqual(order, sorted(order, reverse=True))


if __name__ == "__main__":
    unittest.main()
