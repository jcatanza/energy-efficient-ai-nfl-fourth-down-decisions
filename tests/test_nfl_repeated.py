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


class BetweenCountTests(unittest.TestCase):
    """The between count: the 100 between plays alone, then all 300 plays."""

    @staticmethod
    def rec(model, case, text):
        return {"model_id": model, "case_id": case, "rationale": text, "outcome": "ok"}

    def test_a_reason_on_a_test_play_and_a_between_play_counts_only_in_all_300(self):
        test = [self.rec("x/m", "c01", "Kick it."), self.rec("x/m", "c02", "Punt.")]
        between = [self.rec("x/m", "b01", "Kick it."), self.rec("x/m", "b02", "Go.")]
        text = rp.report_between(test, between, retired={"x/old"})
        alone, together = text.split("## All 300 plays")
        self.assertIn("| m | 2 | 0 (0.0%) | 0 (0.0%) |", alone)
        self.assertIn("| m | 4 | 2 (50.0%) | 2 (50.0%) |", together)

    def test_a_retired_model_is_left_out_of_both_tables(self):
        between = [self.rec("x/old", "b01", "Go."), self.rec("x/old", "b02", "Go.")]
        text = rp.report_between([], between, retired={"x/old", "x/older"})
        self.assertNotIn("| old |", text)
        self.assertIn("The retired models (old and older) are left out.", text)

    def test_one_retired_model_or_none_reads_as_a_sentence(self):
        one = rp.report_between([], [], retired={"x/old"})
        self.assertIn("The retired models (old) are left out.", one)
        none = rp.report_between([], [], retired=set())
        self.assertIn("No model is retired.", none)

    def test_committed_between_page_lists_the_twelve_models_still_in_the_study(self):
        text = rp.OUT_MD_BETWEEN.read_text(encoding="utf-8")
        rows = [
            line
            for line in text.splitlines()
            if line.startswith("| ") and "Model" not in line
        ]
        self.assertEqual(len(rows), 36)  # 12 models in each of the three tables
        for retired in ("command-r7b", "llama-3.2-1b", "llama-3.2-3b"):
            self.assertFalse(any(retired in line for line in rows), retired)

    def test_each_system_is_counted_on_its_own(self):
        system = {"none": "B", "risk": "G"}.get
        recs = [
            dict(self.rec("x/m", "c01", "Kick it."), condition="none"),
            dict(self.rec("x/m", "c02", "Kick it."), condition="risk"),
            dict(self.rec("x/m", "c03", "Go 4."), condition="risk"),
            dict(self.rec("x/m", "c04", "Go 9."), condition="risk"),
        ]
        lines = rp.by_system_table(recs, lambda m, c: system(c))
        self.assertEqual(lines[0], "| Model | B | G |")
        # "Kick it." on two plays, but in two systems: no repeat within either. "Go 4." and
        # "Go 9." match only with the numbers masked.
        self.assertEqual(lines[2], "| m | 0 / 0 of 1 | 0 / 2 of 3 |")
        text = rp.report_between(recs, [], retired=set(), system_of=lambda m, c: system(c))
        self.assertIn("## All 300 plays, each system on its own", text)
        self.assertIn("| m | 4 | 2 (50.0%) | 4 (100.0%) |", text)

    def test_a_system_with_no_column_stops_the_count(self):
        recs = [dict(self.rec("x/m", "c01", "Go."), condition="other")]
        with self.assertRaises(ValueError):
            rp.by_system_table(recs, lambda m, c: "Z")

    def test_committed_page_counts_g_and_the_heuristics_trials(self):
        text = rp.OUT_MD_BETWEEN.read_text(encoding="utf-8")
        by_system = text.split("## All 300 plays, each system on its own")[1]
        self.assertIn("| Model | B | C | D | G | B+H | C+H | E | F |", by_system)
        # Qwen 2.5 7B: its 400 repeats of systems B, C and D (93, 168 and 139) are unchanged,
        # and G adds 276 of 899 (study log entry 61).
        self.assertIn(
            "| qwen-2.5-7b-instruct | 93 / 132 of 900 | 168 / 208 of 900 | 139 / 147 of 900 "
            "| 276 / 300 of 899 | 87 / 156 of 900 | 81 / 170 of 900 | - | - |",
            by_system,
        )
        self.assertIn("| qwen-2.5-7b-instruct | 5399 | 844 (15.6%) | 1113 (20.6%) |", text)


if __name__ == "__main__":
    unittest.main()
