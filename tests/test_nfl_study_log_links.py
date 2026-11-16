"""
Offline tests for the links in checkpoint7/nfl-fourth-down/study_log.md.

Every file the study log names is a link that opens the file on GitHub. A link's target is
relative to the study log's folder, so these tests check that each target is a file there.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
LOG = STUDY / "study_log.md"

# Any link to a file in the repo; web links are left out.
LINK = re.compile(r"\[([^\]]+)\]\((?!https?:)([^)\s]+)\)")
# A file path written as code and not already the text of a link.
PLAIN_PATH = re.compile(r"(?<!\[)`([A-Za-z0-9_./-]+\.(?:md|py|csv|json|txt))`(?!\]\()")


class StudyLogLinkTests(unittest.TestCase):
    def setUp(self):
        self.text = LOG.read_text(encoding="utf-8")

    def test_every_link_opens_a_file(self):
        links = LINK.findall(self.text)
        self.assertGreater(len(links), 0)
        broken = [
            t for _, t in links if not (STUDY / t.split("#")[0]).resolve().is_file()
        ]
        self.assertEqual(broken, [])

    def test_every_link_ends_in_the_file_its_text_names(self):
        for shown, target in LINK.findall(self.text):
            if shown.startswith("`"):
                name = Path(shown.strip("`")).name
                self.assertTrue(target.split("#")[0].endswith(name), (shown, target))

    def test_no_file_in_the_study_folder_is_named_without_a_link(self):
        names = [f.name for f in STUDY.rglob("*") if f.is_file()]
        plain = [
            p
            for p in PLAIN_PATH.findall(self.text)
            if (STUDY / p).is_file()
            or (ROOT / p).is_file()
            or ("/" not in p and names.count(p) == 1)
        ]
        self.assertEqual(plain, [], "write these paths as links: [`path`](path)")


if __name__ == "__main__":
    unittest.main()
