"""
Offline tests for checkpoint7/nfl-fourth-down/paper/build_paper_framework_docx.py, which builds
the paper framework (a Word file) from the preliminary paper outline.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import io
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "checkpoint7" / "nfl-fourth-down" / "paper"
sys.path.insert(0, str(PAPER))

try:
    import docx

    import build_paper_framework_docx as fw

    HAVE_DOCX = True
except ImportError:
    HAVE_DOCX = False


@unittest.skipUnless(HAVE_DOCX, "needs python-docx")
class FrameworkTests(unittest.TestCase):
    def setUp(self):
        self.outline = fw.SOURCE.read_text(encoding="utf-8")
        self.doc = docx.Document(str(fw.OUT))

    def headings(self, level):
        return [p.text for p in self.doc.paragraphs if p.style.name == f"Heading {level}"]

    def test_the_committed_file_equals_a_fresh_build(self):
        self.assertEqual(fw.OUT.read_bytes(), fw.build())

    def test_every_section_of_the_outline_has_its_heading_in_order(self):
        rows = fw.section_rows(fw.sections_of(self.outline)["The sections"])
        self.assertEqual(len(rows), 12)
        names = [r[0] for r in rows]
        self.assertEqual(self.headings(1)[1:-1], names)

    def test_every_bibliography_entry_is_carried_over(self):
        entries = [ln for ln in self.outline.split("## Bibliography (draft)")[1]
                   .split("## Still to do")[0].splitlines() if ln.startswith("- ")]
        self.assertEqual(len(entries), 46)  # 44 checked sources and 2 gaps
        bullets = [p.text for p in self.doc.paragraphs if p.style.name == "List Bullet"]
        for e in entries:
            plain = re.sub(r"\*", "", e[2:])
            self.assertIn(plain, bullets)
        self.assertEqual(sum("CITATION NEEDED" in b for b in bullets), 2)

    def test_each_writing_section_has_one_placeholder(self):
        texts = [p.text for p in self.doc.paragraphs]
        # Every section but References, which holds the bibliography instead.
        self.assertEqual(texts.count(fw.PLACEHOLDER), 11)

    def test_notes_start_with_their_section_name(self):
        texts = [p.text for p in self.doc.paragraphs]
        firsts = [texts[i + 1] for i, t in enumerate(texts) if t == "Notes from the outline:"]
        names = ["Methodology", "The JSON Case Format and System G", "Results", "Discussion",
                 "Limitations", "Next Steps", "Appendices"]
        self.assertEqual(len(firsts), len(names))
        for first, name in zip(firsts, names):
            self.assertTrue(first.startswith(name + " "), (name, first[:60]))
        # Section 5 says the labels proposal waits for the team (Joseph, 22 November 2026).
        self.assertIn("A labels proposal for the paper is pending acceptance by the team", firsts[1])

    def test_the_abstract_draft_is_carried_over(self):
        abstract = fw.paragraphs(fw.sections_of(self.outline)["Draft abstract"])
        self.assertIn(abstract[0], [p.text for p in self.doc.paragraphs])

    def test_the_budgets_fill_aaai_s_seven_pages(self):
        # Outline revision 14 moved the budgets to AAAI-27's format (Joseph, 22 November 2026):
        # 7 pages of content, with the appendices and references outside them.
        rows = fw.section_rows(fw.sections_of(self.outline)["The sections"])
        numeric = [float(r[3]) for r in rows if re.fullmatch(r"\d+(\.\d+)?", r[3])]
        self.assertEqual(len(numeric), 9)
        self.assertAlmostEqual(sum(numeric), 7.0)
        bullets = [p.text for p in self.doc.paragraphs if p.style.name == "List Bullet"]
        self.assertTrue(any("AAAI-27's format" in b and "7 pages" in b for b in bullets))
        self.assertFalse(any("8 pages" in b for b in bullets))

    def test_the_byline_follows_the_revision(self):
        self.assertTrue(fw.BYLINE.endswith("22 November 2026 (UTC), revision 6."))
        self.assertIn(fw.BYLINE, [p.text for p in self.doc.paragraphs])

    def test_the_title_is_the_outline_working_title(self):
        # Joseph Catanzarite chose the working title on 22 November 2026 (outline revision 13).
        title = (
            "Can a Small Language Model Match a Large Language Model on NFL Fourth-Down "
            "Decisions With More Information in Its Prompt?"
        )
        self.assertEqual(fw.working_title(self.outline), title)
        first = self.doc.paragraphs[0]
        self.assertEqual((first.style.name, first.text), ("Title", title))

    def test_an_outline_without_one_working_title_stops_the_build(self):
        with self.assertRaises(ValueError):
            fw.build_document(self.outline.replace("**Working title:**", "Title:"))
        line = "**Working title:** " + fw.working_title(self.outline)
        with self.assertRaises(ValueError):
            fw.build_document(self.outline.replace(line, line + "\n\n" + line))
        with self.assertRaises(ValueError):
            fw.working_title("**Working title:** Can *Gemma 4* Match?")

    def test_an_outline_without_a_table_of_sections_stops_the_build(self):
        with self.assertRaises(ValueError):
            fw.build_document(self.outline.replace("## The sections", "## Sections"))

    def test_a_wrapped_note_line_continues_its_bullet(self):
        lines = ["1. **Methodology** covers the plays.", "   - **H1:** small models",
                 "     match large ones.", "", "A closing paragraph."]
        lead, bullets = fw.notes_by_section(lines)["Methodology"]
        self.assertEqual(lead, "**Methodology** covers the plays.")
        self.assertEqual(bullets, ["**H1:** small models match large ones."])

    def test_a_stale_text_fix_stops_the_build(self):
        with self.assertRaises(ValueError):
            fw.build_document(self.outline.replace("Open (a draft is above)", "Open"))

    def test_the_zip_times_are_fixed(self):
        import zipfile

        times = {i.date_time for i in zipfile.ZipFile(io.BytesIO(fw.build())).infolist()}
        self.assertEqual(times, {fw.ZIP_TIME})


class Revision7Tests(unittest.TestCase):
    """Revision 7 is a file to compare byte for byte, not to parse, so these checks run without
    python-docx (Sourcery's review of pull request #141)."""

    REV07 = PAPER / "paper_framework_11-23-2026-rev07.docx"

    def test_revision_7_is_the_teams_copy_byte_for_byte(self):
        # Joseph downloaded the Teams copy on 23 November 2026, and it became the framework of
        # record (study log entry 68). Nothing may replace it.
        import hashlib

        self.assertEqual(
            hashlib.sha256(self.REV07.read_bytes()).hexdigest(),
            "1eebd1f4050a67dc6b5d0f614b17f4b75c69040be55a5aca2fb8c903c4b5972d",
        )

    @unittest.skipUnless(HAVE_DOCX, "needs python-docx to import the builder")
    def test_the_builder_never_writes_revision_7(self):
        self.assertNotEqual(fw.OUT, self.REV07)


if __name__ == "__main__":
    unittest.main()
