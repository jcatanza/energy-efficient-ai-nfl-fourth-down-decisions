"""
Offline tests for checkpoint7/nfl-fourth-down/reasons/system_d.py. No model call is made.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "checkpoint7" / "nfl-fourth-down" / "reasons"))

import system_d as sd  # noqa: E402

PRINTED = {"try_for_first_down": 44.8, "punt": 51.2}


class SystemDTests(unittest.TestCase):
    def test_reads_the_printed_numbers(self):
        prompt = "Estimated chance of winning the game after each action:\n- try_for_first_down: 44.8%\n- punt: 51.2%\n\nReply"
        self.assertEqual(sd.shown(prompt), PRINTED)

    def test_citation_kinds(self):
        self.assertEqual(
            sd.citation("Go for it.", PRINTED, "try_for_first_down"),
            "cites no percentage",
        )
        self.assertEqual(
            sd.citation("A 44.8% chance.", PRINTED, "try_for_first_down"),
            "cites only the chosen action's number",
        )
        self.assertEqual(
            sd.citation("44.8% against 51.2%.", PRINTED, "try_for_first_down"),
            "cites two or more actions' numbers",
        )

    def test_success_wording(self):
        self.assertTrue(
            sd.SUCCESS_WORDS.search("a reasonable chance of making a first down")
        )
        self.assertFalse(sd.SUCCESS_WORDS.search("the chance of winning is higher"))


if __name__ == "__main__":
    unittest.main()
