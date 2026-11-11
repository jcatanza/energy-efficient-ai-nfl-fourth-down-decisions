"""
Offline tests for the work before the 200-play report: the position test, the training-date
test, the model facts of the reasoning models, and the run-to-run agreement in score_200.
No model call is made.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
for sub in ("position", "dates", "models", "scores_200"):
    sys.path.insert(0, str(STUDY / sub))

import date_test as dt  # noqa: E402
import make_reordered as mr  # noqa: E402
import model_facts as mfacts  # noqa: E402
import score_200 as sc  # noqa: E402
import score_position as sp  # noqa: E402

TRY, FG, PUNT = "try_for_first_down", "field_goal", "punt"


class TestReorder(unittest.TestCase):
    def setUp(self):
        self.cases = json.loads((STUDY / "cases_200" / "cases.json").read_text())[
            "cases"
        ]

    def test_three_actions_reverse_in_every_block(self):
        c = next(c for c in self.cases if len(c["actions"]) == 3)
        new = mr.reorder_prompt(c["prompts"]["full"], c["actions"], [PUNT, FG, TRY])
        self.assertLess(
            new.index("- punt: kick"), new.index("- try_for_first_down: run")
        )
        self.assertIn('"punt" | "field_goal" | "try_for_first_down"', new)
        self.assertTrue(mr.same_lines_but_reply(c["prompts"]["full"], new))

    def test_committed_file_reverses_every_case(self):
        new = json.loads(mr.OUT.read_text())["cases"]
        self.assertEqual(len(new), 200)
        for old, c in zip(self.cases, new):
            self.assertEqual(c["case_id"], old["case_id"])
            self.assertEqual(c["actions"], list(reversed(old["actions"])))
            self.assertEqual(c["actions"][-1], TRY)
            for cond, p in old["prompts"].items():
                self.assertTrue(mr.same_lines_but_reply(p, c["prompts"][cond]))

    def test_a_block_missing_an_action_stops(self):
        with self.assertRaises(ValueError):
            mr.reorder_prompt("- field_goal: x\n", [TRY, FG], [FG, TRY])


class TestDateTest(unittest.TestCase):
    GAMES = [
        {
            "game_id": "b",
            "season": "2026",
            "game_type": "REG",
            "week": "1",
            "gameday": "2026-09-13",
            "gametime": "13:00",
            "away_team": "BUF",
            "home_team": "HOU",
            "away_score": "20",
            "home_score": "17",
        },
        {
            "game_id": "a",
            "season": "2026",
            "game_type": "REG",
            "week": "1",
            "gameday": "2026-09-09",
            "gametime": "20:20",
            "away_team": "NE",
            "home_team": "SEA",
            "away_score": "10",
            "home_score": "24",
        },
    ]

    def test_first_games_go_by_date(self):
        self.assertEqual(
            [g["game_id"] for g in dt.first_games(self.GAMES, 2026, 1, 2)], ["a", "b"]
        )

    def test_prompt_names_teams_and_date_but_no_score(self):
        p = dt.build_prompt(self.GAMES[1])
        self.assertIn("New England Patriots (away)", p)
        self.assertIn("9 September 2026", p)
        self.assertNotIn("24", p)

    def test_parse_and_score(self):
        self.assertEqual(
            dt.parse('{"away_score": 10, "home_score": 24}'), ("ok", 10, 24)
        )
        self.assertEqual(
            dt.parse('{"away_score": null, "home_score": null}'), ("ok", None, None)
        )
        self.assertEqual(dt.parse("I cannot know that."), ("not_json", None, None))
        games = [("test", self.GAMES[1])]
        recs = [
            {
                "model_id": "m",
                "kind": "test",
                "game_id": "a",
                "outcome": "ok",
                "away_score": 10,
                "home_score": 24,
            },
            {
                "model_id": "n",
                "kind": "test",
                "game_id": "a",
                "outcome": "ok",
                "away_score": 24,
                "home_score": 10,
            },
        ]
        s = dt.score(recs, games)
        self.assertEqual(s["m"]["test"], [1, 1, 1])
        self.assertEqual(s["n"]["test"], [0, 1, 1])  # the scores swapped is not a match

    def test_saved_records_cover_every_model_and_game(self):
        recs = list(dt.latest(dt.OUTPUT).values())
        self.assertEqual(len(recs), 126)
        self.assertNotIn("qwen/qwen-2.5-7b-instruct", {r["model_id"] for r in recs})


class TestModelFacts(unittest.TestCase):
    def test_every_model_in_the_200_play_scores_has_facts(self):
        facts = json.loads((STUDY / "models" / "model_facts.json").read_text())[
            "models"
        ]
        for m in sc.NAMES:
            self.assertIn(m.split("#")[0], facts)

    def test_active_parameters(self):
        self.assertEqual(
            mfacts.active({"parameters": 8e9, "active_parameters": None}), "all"
        )
        self.assertEqual(
            mfacts.active({"parameters": 2.6e10, "active_parameters": 3.8e9}), "3.8"
        )
        self.assertEqual(mfacts.active({"parameters": None}), "not published")

    def test_a_reasoning_model_gets_its_runner_pin_as_host(self):
        self.assertEqual(
            mfacts.host_of("nvidia/nemotron-3-nano-30b-a3b", {}), "nebius/fp8"
        )


class TestRunAgreement(unittest.TestCase):
    def test_pairs_within_a_play(self):
        ok = [
            {"case_id": "c01", "chosen": TRY},
            {"case_id": "c01", "chosen": TRY},
            {"case_id": "c01", "chosen": PUNT},
            {"case_id": "c02", "chosen": FG},
        ]
        self.assertEqual(sc.run_agreement(ok), (1, 3))


class TestScorePosition(unittest.TestCase):
    def test_first_listed_reads_each_case_file(self):
        self.assertTrue(
            all(
                a == TRY
                for a in sp.first_listed(STUDY / "cases_200" / "cases.json").values()
            )
        )
        rev = sp.first_listed(sp.CASES)
        self.assertEqual(set(rev.values()), {PUNT, FG})

    def test_summary_counts_misses_by_action_and_by_place(self):
        first = {"c01": PUNT, "c02": FG}
        rows = [
            {
                "case_id": "c01",
                "outcome": "ok",
                "match": False,
                "chosen": PUNT,
                "deficit_pp": 2.0,
            },
            {
                "case_id": "c01",
                "outcome": "ok",
                "match": False,
                "chosen": TRY,
                "deficit_pp": 1.0,
            },
            {
                "case_id": "c02",
                "outcome": "ok",
                "match": True,
                "chosen": FG,
                "deficit_pp": 0.0,
            },
            {
                "case_id": "c02",
                "outcome": "not_json",
                "match": None,
                "chosen": None,
                "deficit_pp": None,
            },
        ]
        s = sp.summary(rows, first)
        self.assertEqual(
            (s["valid"], s["calls"], s["miss"], s["miss_try"], s["miss_first"]),
            (3, 4, 2, 1, 1),
        )
        self.assertAlmostEqual(s["given"], 1.0)

    def test_saved_run_has_every_call(self):
        recs = sp.st.load_latest(sp.REORDERED)
        self.assertEqual(len(recs), 3600)
        self.assertEqual({r["model_id"] for r in recs}, set(sp.MODELS))


if __name__ == "__main__":
    unittest.main()
