"""
Offline tests for checkpoint7/nfl-fourth-down/costs/time_expected_points.py: the time of the
expected-points calculation behind Condition C.

The times depend on the computer, so no test measures them again. They check the comparison with
the committed values, and that the committed page is the one the saved result gives.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "costs"))

import time_expected_points as tep  # noqa: E402  (standard library only at import)


class TestComparison(unittest.TestCase):
    EXPECTED = {("g", 1): {"go": 1.0, "fg": 0.5}, ("g", 2): {"punt": -1.0}}

    def test_matching_values_pass_and_are_counted(self):
        computed = {("g", 1): {"go": 1.000001, "fg": 0.5}, ("g", 2): {"punt": -1.0}}
        largest, values = tep.compare(computed, self.EXPECTED)
        self.assertAlmostEqual(largest, 1e-6, places=9)
        self.assertEqual(values, 3)

    def test_a_different_value_play_or_action_stops_the_run(self):
        for computed in (
            {("g", 1): {"go": 1.01, "fg": 0.5}, ("g", 2): {"punt": -1.0}},
            {("g", 1): {"go": 1.0, "fg": 0.5}},
            {("g", 1): {"go": 1.0}, ("g", 2): {"punt": -1.0}},
        ):
            with self.assertRaises(ValueError):
                tep.compare(computed, self.EXPECTED)

    def test_the_committed_values_cover_all_300_plays(self):
        self.assertEqual(len(tep.committed()), 300)

    def test_the_449_play_sets_add_the_149_extra_plays(self):
        with mock.patch.object(tep, "SETS", tep.SETS_449):
            self.assertEqual(len(tep.committed()), 449)
        self.assertEqual(sum(s[2] for s in tep.SETS_449), 449)


class TestRunAndComputer(unittest.TestCase):
    def test_a_missing_data_setting_stops_the_run_before_any_timing(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with mock.patch.object(tep, "load", side_effect=AssertionError("timed")):
                with self.assertRaisesRegex(SystemExit, "NFL_DATA"):
                    tep.run()

    def test_another_computer_is_not_described_as_the_study_computer(self):
        study = {"processor": tep.STUDY_PROCESSOR, "system": "Linux-microsoft-WSL2"}
        other = {"processor": "Apple M3", "system": "macOS-15"}
        self.assertIn("WSL 2", tep.computer_sentences(study))
        self.assertEqual(tep.computer_sentences(other), "No graphics card was used.")


class TestCommittedPage(unittest.TestCase):
    def setUp(self):
        self.result = json.loads(tep.OUT_JSON.read_text(encoding="utf-8"))

    def test_the_page_is_the_one_the_saved_result_gives(self):
        self.assertEqual(tep.OUT_MD.read_text(encoding="utf-8"), tep.page(self.result))

    def test_the_result_holds_three_timed_runs_over_the_300_plays(self):
        self.assertEqual(self.result["plays"], 300)
        self.assertEqual(len(self.result["call_seconds"]), tep.REPEATS)
        self.assertEqual(
            self.result["expected_points_checked"],
            sum(len(v) for v in tep.committed().values()),
        )
        self.assertLessEqual(self.result["largest_difference_points"], tep.TOLERANCE)

    def test_the_449_play_page_is_the_one_its_saved_result_gives(self):
        result = json.loads(tep.OUT_JSON_449.read_text(encoding="utf-8"))
        self.assertEqual(result["plays"], 449)
        self.assertEqual(tep.OUT_MD_449.read_text(encoding="utf-8"), tep.page(result))

    def test_nfl4th_ran_on_the_same_plays_and_its_first_call_is_left_out(self):
        self.assertEqual(set(self.result["nfl4th"]), {"as it comes", "one thread"})
        for times in self.result["nfl4th"].values():
            self.assertEqual(times["plays"], self.result["plays"])
            self.assertEqual(len(tep.computing_calls(times)), tep.REPEATS)


if __name__ == "__main__":
    unittest.main()
