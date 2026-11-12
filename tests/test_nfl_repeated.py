"""
Offline tests for checkpoint7/nfl-fourth-down/reasons/repeated.py. No model call is made.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "checkpoint7" / "nfl-fourth-down" / "reasons"))

import repeated as rp  # noqa: E402


def reply(case, text):
    return {"case_id": case, "rationale": text, "outcome": "ok"}


class RepeatedTests(unittest.TestCase):
    def test_same_text_on_one_play_does_not_count(self):
        rs = [reply("c01", "Kick it."), reply("c01", "kick  it.")]
        self.assertEqual(rp.repeated(rs, rp.exact), [])

    def test_same_text_on_two_plays_counts_both(self):
        rs = [reply("c01", "Kick it."), reply("c02", "KICK it."), reply("c03", "Punt.")]
        self.assertEqual(len(rp.repeated(rs, rp.exact)), 2)

    def test_masking_catches_a_reused_template(self):
        rs = [
            reply("c01", "We trail by 7, so go."),
            reply("c02", "We trail by 3.5, so go."),
        ]
        self.assertEqual(rp.repeated(rs, rp.exact), [])
        self.assertEqual(len(rp.repeated(rs, rp.masked)), 2)

    def test_committed_200_play_count_lists_every_model(self):
        text = rp.OUT_MD_200.read_text(encoding="utf-8")
        self.assertTrue(
            text.startswith("# Reasons repeated on different plays: the 200 plays")
        )
        rows = [
            line
            for line in text.splitlines()
            if line.startswith("| ") and "Model" not in line
        ]
        self.assertEqual(len(rows), 15)  # 7 small, 5 reasoning, the control, 2 large


if __name__ == "__main__":
    unittest.main()
