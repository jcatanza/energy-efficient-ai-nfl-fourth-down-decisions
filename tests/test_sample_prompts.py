"""
Offline tests for checkpoint7/nfl-fourth-down/paper_emc2/sample_prompts.py: every saved reply in the paper's five
Conditions answered a prompt saved word for word in the case files, and SAMPLE_PROMPTS.md shows one play's five
prompts.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "checkpoint7" / "nfl-fourth-down" / "paper_emc2"
SPEC = importlib.util.spec_from_file_location("sample_prompts", FOLDER / "sample_prompts.py")
sp = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sp)


class TestSamplePrompts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sums = sp.saved_prompts()
        cls.counts = sp.check_replies(cls.sums)

    def test_every_saved_reply_in_the_five_conditions_answered_a_saved_prompt(self):
        # check_replies stops on any reply whose prompt is not saved; the paper's 177,738 replies are among these
        self.assertEqual(sum(self.counts.values()), 217942)

    def test_the_committed_page_equals_a_fresh_build(self):
        self.assertEqual(sp.OUT.read_text(encoding="utf-8"), sp.page(self.counts))

    def test_the_page_shows_each_condition_s_prompt_of_the_sample_play(self):
        text = sp.OUT.read_text(encoding="utf-8")
        for paper, cond in sp.CONDITIONS:
            self.assertIn(f"## {paper} (`{cond}`)", text)
        self.assertIn("Rules of thumb for fourth down:", text)                 # Conditions D and E
        self.assertIn("Chance the field goal is good: 70%", text)               # Conditions B, C and E

    def test_a_reply_with_an_unsaved_prompt_or_no_checksum_stops_the_check(self):
        sums = {("c02", "none"): {"a" * 64}}
        with tempfile.TemporaryDirectory() as d:
            results = Path(d) / "results"
            (results / "colab_tev1").mkdir(parents=True)

            def write(rel, rec):
                (results / rel).write_text(json.dumps(rec) + "\n", encoding="utf-8")

            write("trial.jsonl", {"case_id": "c02", "condition": "none", "prompt_sha256": "a" * 64})
            write("colab_tev1/run.jsonl", {"case_id": "c02", "condition": "none"})          # no checksum, left out
            write("judge.jsonl", {"case_id": "c02", "condition": "none", "prompt_sha256": "j" * 64})  # left out
            write("old.jsonl", {"case_id": "c02", "condition": "full", "prompt_sha256": "x" * 64})  # not in the paper
            self.assertEqual(sp.check_replies(sums, results), {"a" * 64: 1})
            write("trial_2.jsonl", {"case_id": "c02", "condition": "none", "prompt_sha256": "b" * 64})
            with self.assertRaisesRegex(ValueError, r"trial_2.jsonl, line 1: no saved prompt of c02 in none"):
                sp.check_replies(sums, results)
            write("trial_2.jsonl", {"case_id": "c02", "condition": "none"})
            with self.assertRaisesRegex(ValueError, r"trial_2.jsonl, line 1: a reply in none with no prompt checksum"):
                sp.check_replies(sums, results)
            (results / "trial_2.jsonl").write_text("{not json\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, r"trial_2.jsonl, line 1: not JSON"):
                sp.check_replies(sums, results)


if __name__ == "__main__":
    unittest.main()
