"""Offline correctness checks for the deterministic action-EP prototype."""

import unittest
import csv
import json
import hashlib

import numpy as np
import pandas as pd

from checkpoint8.risk_assessment.action_risk import ep_prototype as p
from checkpoint8.risk_assessment.action_risk import build_nfl_cases as builder


class ConstantEP:
    def predict(self, states):
        return np.full(len(states), 4.0)


class FixedGainModel:
    def predict(self, matrix):
        probabilities = np.zeros((1, 76))
        probabilities[0, 10] = 0.5  # Gain zero: failed fourth down.
        probabilities[0, 12] = 0.5  # Gain two: conversion or TD.
        return probabilities


class ActionEPTests(unittest.TestCase):
    def setUp(self):
        self.state = dict(season=2026, home_team="H", away_team="A", posteam="H",
                          roof="outdoors", down=4, ydstogo=2, yardline_100=30,
                          half_seconds_remaining=600, posteam_timeouts_remaining=1,
                          defteam_timeouts_remaining=3, score_differential=-3,
                          spread_line=4, total_line=44)

    def test_turnover_swaps_orientation_teams_and_timeouts(self):
        result = p.post_state(self.state, 70, True, 6)
        self.assertEqual(result["posteam"], "A")
        self.assertEqual(result["posteam_timeouts_remaining"], 3)
        self.assertEqual(result["defteam_timeouts_remaining"], 1)
        self.assertEqual(result["score_differential"], 3)
        self.assertEqual(result["half_seconds_remaining"], 594)
        self.assertEqual(result["yardline_100"], 70)

    def test_branch_signs_and_halftime(self):
        branches = [(None, True, 20), (None, False, 80), (3, True, 0), (-7, False, 0)]
        np.testing.assert_array_equal(p.branch_values(ConstantEP(), self.state, branches, 6), [4, -4, 3, -7])
        np.testing.assert_array_equal(p.branch_values(ConstantEP(), {**self.state, "half_seconds_remaining": 6}, branches, 6), [0, 0, 3, -7])

    def test_made_fg_has_no_kickoff_continuation(self):
        self.assertEqual(p.fg_result(ConstantEP(), self.state, 1)["ep"], 3)
        self.assertEqual(p.fg_result(ConstantEP(), self.state, 0)["ep"], -4)
        self.assertAlmostEqual(p.fg_result(ConstantEP(), self.state, 0.75)["ep"], 1.25)

    def test_conversion_reweights_to_frozen_probability(self):
        result = p.go_result(ConstantEP(), FixedGainModel(), self.state, 0.75)
        self.assertAlmostEqual(result["ep"], 2)
        self.assertEqual(result["ep_if_success"], 4)
        self.assertEqual(result["ep_if_fail"], -4)
        self.assertEqual(result["raw_model_success_prob"], 0.5)

    def test_goal_line_and_terminal_score(self):
        state = {**self.state, "yardline_100": 2, "half_seconds_remaining": 1}
        result = p.go_result(ConstantEP(), FixedGainModel(), state, 0.75)
        self.assertEqual(result["ep"], 5.25)
        self.assertEqual(result["ep_if_success"], 7)

    def test_punt_weights_muff_and_return_td(self):
        table = pd.DataFrame(dict(yardline_100=[30]*3, yardline_after=[20, 20, 100],
                                  pct=[0.8, 0.1, 0.1], muff=[0, 1, 0]))
        result = p.punt_result(ConstantEP(), table, self.state)
        self.assertAlmostEqual(result["ep"], -3.5)
        with self.assertRaises(ValueError):
            p.punt_result(ConstantEP(), table, {**self.state, "yardline_100": 31})

    def test_probability_validation(self):
        for weights in ([0.2, 0.3], [-0.1, 1.1], [np.nan, 1]):
            with self.assertRaises(ValueError):
                p.weighted_summary(weights, [3, -4])

    def test_neutral_venue_does_not_change_nominal_spread(self):
        result = p.model_state({**self.state, "location": "Neutral"})
        self.assertEqual(result["home"], 0)
        self.assertEqual(result["posteam_spread"], 4)

    def test_observed_outcomes_and_labels_are_ignored(self):
        polluted = {**self.state, "epa": 999, "yards_gained": 99,
                    "best_action": "punt", "go_wp": 1.0, "coach_action": "punt"}
        a = p.go_result(ConstantEP(), FixedGainModel(), self.state, 0.75)
        b = p.go_result(ConstantEP(), FixedGainModel(), polluted, 0.75)
        self.assertEqual(a, b)


class FullExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with builder.OUT.open(newline="") as stream:
            cls.rows = list(csv.DictReader(stream))

    def test_original_features_are_preserved(self):
        self.assertEqual(len(self.rows), 200)
        for original, actual in zip(builder.build_rows(), self.rows):
            self.assertEqual(original["case_id"], actual["case_id"])
            for field, value in original.items():
                if field not in {"go_ep", "fg_ep", "punt_ep", "go_ep_status", "fg_ep_status", "punt_ep_status"}:
                    self.assertEqual(str(value), actual[field], (actual["case_id"], field))

    def test_action_coverage_and_conditional_expectations(self):
        self.assertEqual(sum(r["punt_ep"] != "" for r in self.rows), 102)
        for row in self.rows:
            for prefix in ("go", "fg", "punt"):
                if row[f"{prefix}_available"] == "0":
                    for field, value in row.items():
                        if field.startswith(prefix + "_") and any(s in field for s in ("_ep", "_branch_value_sd", "_negative_branch_mass")) and not field.endswith("_status"):
                            self.assertEqual(value, "", (row["case_id"], field))
                    continue
                self.assertTrue(np.isfinite(float(row[f"{prefix}_ep"])))
                self.assertTrue(-7 <= float(row[f"{prefix}_ep"]) <= 7)
                self.assertTrue(0 <= float(row[f"{prefix}_negative_branch_mass"]) <= 1 + 1e-6)
                self.assertGreaterEqual(float(row[f"{prefix}_branch_value_sd"]), 0)
            conv = float(row["first_down_prob"])
            if 0 < conv < 1:
                expected = conv * float(row["go_ep_if_success"]) + (1 - conv) * float(row["go_ep_if_fail"])
                self.assertAlmostEqual(float(row["go_ep"]), expected, places=8)
            fg = float(row["fg_make_prob"])
            expected = fg * 3 + (1 - fg) * float(row["fg_ep_if_miss"])
            self.assertAlmostEqual(float(row["fg_ep"]), expected, places=8)

    def test_five_case_results_and_metadata(self):
        by_id = {r["case_id"]: r for r in self.rows}
        with (p.HERE / "ep_prototype_cases.csv").open(newline="") as stream:
            for example in csv.DictReader(stream):
                for field in ("go_ep", "fg_ep", "punt_ep"):
                    if example[field]:
                        self.assertAlmostEqual(float(by_id[example["case_id"]][field]), float(example[field]), places=8)
        meta = json.loads(builder.OUT.with_suffix(".meta.json").read_text())
        self.assertEqual(meta["csv_sha256"], hashlib.sha256(builder.OUT.read_bytes()).hexdigest())
        self.assertEqual(meta["columns"], len(self.rows[0]))


if __name__ == "__main__":
    unittest.main()
