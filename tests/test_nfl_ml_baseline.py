"""
Offline tests for checkpoint7/nfl-fourth-down/ml_baseline/ml_baseline.py. No model call is made,
and nothing here needs pandas or scikit-learn.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "ml_baseline"))

import ml_baseline as ml  # noqa: E402

TRY, FG, PUNT = ml.ACTIONS
STATE = {
    "quarter": 1,
    "quarter_seconds": 373,
    "ydstogo": 9,
    "yardline_100": 28,
    "score_differential": -7,
}


class TestPlays(unittest.TestCase):
    def test_shown_pct_matches_the_prompt(self):
        self.assertEqual(ml.shown_pct(0.311229), 31.0)
        self.assertEqual(ml.shown_pct(0.769359), 77.0)

    def test_make_play_two_actions(self):
        p = ml.make_play(
            "c01", "g", "close", {TRY: 0.560996, FG: 0.569371}, STATE, 0.31, 0.77
        )
        self.assertEqual(p["best"], FG)
        self.assertEqual(p["offered"], (TRY, FG))
        self.assertAlmostEqual(p["deficit"][TRY], 0.8375, places=6)
        self.assertEqual(p["deficit"][FG], 0.0)
        self.assertAlmostEqual(p["gap"], 0.8375, places=6)
        self.assertEqual(p["x"]["first_down_pct"], 31.0)

    def test_gap_is_the_second_best_not_the_worst(self):
        p = ml.make_play(
            "x", "g", "clear", {TRY: 0.6, FG: 0.5, PUNT: 0.7}, STATE, 0.5, 0.0
        )
        self.assertEqual(p["best"], PUNT)
        self.assertAlmostEqual(p["gap"], 10.0, places=6)

    def test_load_test_reads_the_200_plays(self):
        plays = ml.load_test()
        self.assertEqual(len(plays), 200)
        self.assertEqual(len({p["game_id"] for p in plays}), 93)
        c01 = plays[0]
        self.assertEqual(c01["id"], "c01")
        self.assertEqual(
            [c01["x"][f] for f in ml.INPUTS_C], [1, 373, 9, 28, -7, 31.0, 77.0]
        )
        self.assertEqual(sum(ml.is_study_play(p) for p in plays), 50)


class TestChoosing(unittest.TestCase):
    def test_never_picks_an_action_the_play_does_not_offer(self):
        probs = {TRY: 0.2, FG: 0.3, PUNT: 0.5}
        self.assertEqual(ml.choose_offered(probs, (TRY, FG)), FG)
        self.assertEqual(ml.choose_offered(probs, (TRY, FG, PUNT)), PUNT)

    def test_a_tie_goes_to_the_earlier_action(self):
        self.assertEqual(ml.choose_offered({TRY: 0.5, FG: 0.5}, (TRY, FG)), TRY)

    def test_pick_setting_prefers_the_simpler_one_on_a_tie(self):
        cv = [(0.2, {"C": 0.01}), (0.1, {"C": 0.1}), (0.1, {"C": 1.0})]
        self.assertEqual(ml.pick_setting(cv), (0.1, {"C": 0.1}))


class TestGameRange(unittest.TestCase):
    def test_equal_values_give_a_range_of_zero_width(self):
        self.assertEqual(
            ml.game_range([2.0, 2.0, 2.0], ["a", "a", "b"], n_boot=200), (2.0, 2.0, 2.0)
        )

    def test_the_mean_weights_plays_not_games(self):
        mean, lo, hi = ml.game_range([0.0, 0.0, 3.0], ["a", "a", "b"], n_boot=2000)
        self.assertAlmostEqual(mean, 1.0)
        self.assertLessEqual(lo, mean)
        self.assertGreaterEqual(hi, mean)
        self.assertGreaterEqual(lo, 0.0)
        self.assertLessEqual(hi, 3.0)


class TestSavedChoices(unittest.TestCase):
    """The committed choices file agrees with the answer key."""

    def test_choices_are_offered_and_scored_from_the_key(self):
        plays = {p["id"]: p for p in ml.load_test()}
        with open(ml.OUT_CSV, encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        self.assertEqual(len(rows), 200 * len(ml.SYSTEMS) * len(ml.KINDS))
        for r in rows:
            p = plays[r["case_id"]]
            self.assertIn(r["chosen"], p["offered"])
            self.assertAlmostEqual(
                float(r["deficit_pp"]), p["deficit"][r["chosen"]], places=6
            )
            self.assertEqual(r["match"] == "True", r["chosen"] == p["best"])


if __name__ == "__main__":
    unittest.main()
