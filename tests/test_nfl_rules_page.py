"""
The rules page's text, as Joseph Catanzarite approved it on 13 November 2026 (study log entry 34).

He withdrew his approval of the first draft the same day, and approved the revised text. The
program that follows the rules is scored on the 2026 plays once, after the text is committed. A
later change of wording would fit the rules to those plays, so the text is frozen: this test pins
its SHA-256 and fails on any change. It freezes the program that follows the rules too.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import hashlib
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES_DIR = ROOT / "checkpoint7" / "nfl-fourth-down" / "rules_page"
PAGE = RULES_DIR / "rules_page.txt"
APPROVED_SHA256 = "d3b0471e764cb137d12d56d9e160882aaaf1ec292c8474f884c1a8291f87e5b3"
# rules_choice() in rules_evidence.py: the program that follows the rules, which the one-time
# score on the 2026 plays runs. It is frozen with the text, so the two cannot drift apart.
PROGRAM_SHA256 = "c5cdb535c36f3013e05be7bca1628504c4c43cbdcf7c47c171a1398bfd06d850"


def text_sha256(path):
    """SHA-256 of the text with Unix line endings, so a checkout that writes CRLF still passes."""
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class RulesPageTest(unittest.TestCase):
    def test_the_text_is_the_approved_one(self):
        self.assertEqual(text_sha256(PAGE), APPROVED_SHA256)

    def test_the_program_is_the_one_scored_against_the_text(self):
        src = (
            (RULES_DIR / "rules_evidence.py")
            .read_text(encoding="utf-8")
            .replace("\r\n", "\n")
        )
        found = re.search(
            r"^def rules_choice\(p\):\n.*?(?=^def withdrawn_choice)", src, re.S | re.M
        )
        self.assertIsNotNone(found)
        self.assertEqual(
            hashlib.sha256(found.group(0).encode("utf-8")).hexdigest(), PROGRAM_SHA256
        )

    def test_a_heading_six_numbered_rules_and_rule_6_first(self):
        lines = PAGE.read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[0], "Rules of thumb for fourth down:")
        self.assertEqual(
            [line.split(".")[0] for line in lines[1:7]], ["1", "2", "3", "4", "5", "6"]
        )
        self.assertEqual(
            lines[7:], ["When rule 6 applies, follow it instead of the other rules."]
        )

    def test_no_numbers_about_chances(self):
        # The page gives no percentages, no chances and no label for any action of any play.
        text = PAGE.read_text(encoding="utf-8").lower()
        self.assertNotIn("%", text)
        self.assertIsNone(
            re.search(r"\b(chance|probability|percent|usually misses)\b", text)
        )


if __name__ == "__main__":
    unittest.main()
