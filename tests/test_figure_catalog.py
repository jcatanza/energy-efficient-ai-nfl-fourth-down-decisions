"""
Offline tests for checkpoint7/nfl-fourth-down/paper/build_figure_catalog.py, the figure reference.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "checkpoint7" / "nfl-fourth-down" / "paper"
sys.path.insert(0, str(PAPER))

import build_figure_catalog as fc  # noqa: E402


class FigureCatalogTests(unittest.TestCase):
    def test_every_image_in_the_figure_folders_has_exactly_one_entry(self):
        listed = [f["path"] for f in fc.FIGURES]
        self.assertEqual(len(listed), len(set(listed)))
        self.assertEqual(sorted(listed), fc.images())

    def test_every_entry_fills_every_field(self):
        for f in fc.FIGURES:
            for key in ("title", *(k for k, _ in fc.FIELDS)):
                self.assertTrue(f[key].strip(), (f["path"], key))
            self.assertTrue(
                f["status"] == "Current" or f["status"].startswith("Superseded"),
                f["path"],
            )

    def test_current_figures_come_before_superseded_ones(self):
        current = [f["status"] == "Current" for f in fc.FIGURES]
        self.assertEqual(current, sorted(current, reverse=True))

    def test_every_image_link_on_the_page_reaches_its_file(self):
        text = fc.markdown()
        links = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
        self.assertEqual(len(links), len(fc.FIGURES))
        for link in links:
            self.assertTrue((PAPER / link).resolve().is_file(), link)

    def test_the_committed_page_equals_a_fresh_build(self):
        self.assertEqual(fc.markdown(), fc.OUT_MD.read_text(encoding="utf-8"))

    def test_the_html_holds_every_image_inside_it(self):
        page = fc.html_page()
        self.assertEqual(page.count(";base64,"), len(fc.FIGURES))
        self.assertNotIn("../", page)


if __name__ == "__main__":
    unittest.main()
