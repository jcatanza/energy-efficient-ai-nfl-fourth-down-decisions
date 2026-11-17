"""
Offline tests for the work before the 200-play report: the position test, the training-date
test, the model facts of the reasoning models, and the run-to-run agreement in score_200.
No model call is made.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import hashlib
import json
import math
import sys
import unittest
import warnings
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

    def test_system_c_success_probabilities_follow_the_new_order(self):
        for c in self.cases[:5]:
            old = c["prompts"]["components"]
            new = mr.reorder_prompt(old, c["actions"], list(reversed(c["actions"])))
            self.assertLess(
                new.index("- Chance the field goal is good: "),
                new.index("- Chance of making the first down: "),
            )
            self.assertTrue(mr.same_lines_but_reply(old, new))

    def test_committed_file_flips_c_and_keeps_the_d_test_prompts(self):
        new = json.loads(mr.OUT.read_text())["cases"]
        for c in new:
            p = c["prompts"]["components"]
            self.assertLess(
                p.index("- Chance the field goal is good: "),
                p.index("- Chance of making the first down: "),
            )
        recorded = {
            (r["case_id"], r["prompt_sha256"])
            for r in map(
                json.loads,
                (STUDY / "results" / "trial_200_position.jsonl")
                .read_text()
                .splitlines(),
            )
        }
        now = {
            (c["case_id"], hashlib.sha256(c["prompts"]["full"].encode()).hexdigest())
            for c in new
        }
        self.assertEqual(now, recorded)

    def test_a_success_probability_given_twice_stops(self):
        lines = [
            "- Chance of making the first down: 31%",
            "- Chance of making the first down: 40%",
        ]
        with self.assertRaises(ValueError):
            mr.reorder_estimates(lines, [FG, TRY])

    def test_prompts_without_success_probabilities_are_untouched(self):
        lines = ["Actions:", "- field_goal: attempt a field goal."]
        self.assertEqual(mr.reorder_estimates(lines, [FG, TRY]), lines)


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


class TestRotations(unittest.TestCase):
    def setUp(self):
        self.cases = json.loads((STUDY / "cases_200" / "cases.json").read_text())[
            "cases"
        ]

    def test_rotation_puts_each_action_first_once(self):
        usual = [TRY, FG, PUNT]
        self.assertEqual(mr.rotation(usual, 1), usual)
        self.assertEqual(mr.rotation(usual, 2), [FG, PUNT, TRY])
        self.assertEqual(mr.rotation(usual, 3), [PUNT, TRY, FG])
        with self.assertRaises(ValueError):
            mr.rotation([TRY, FG], 2)

    def test_committed_rotation_files_match_the_function(self):
        for number, path in mr.ROTATIONS.items():
            got = json.loads(path.read_text())["cases"]
            # System G's and the heuristics trials' prompts come from their own builders
            # (system_g/build_g_inputs.py, rules_page/build_heuristics_prompts.py).
            got = [{**c, "prompts": b_to_d(c["prompts"])} for c in got]
            want = mr.rotated_cases(self.cases, number)
            self.assertEqual(len(got), 102)
            self.assertEqual(got, want)
            self.assertTrue(all(c["actions"][0] == want[0]["actions"][0] for c in got))


def b_to_d(prompts):
    """The prompts of systems B to D, leaving out system G's and the heuristics trials'."""
    return {k: v for k, v in prompts.items() if k in ("none", "components", "full")}


class TestBestActionSplit(unittest.TestCase):
    def test_split_counts_plays_try_share_and_given_up(self):
        rows = [
            {
                "case_id": "c01",
                "best": TRY,
                "outcome": "ok",
                "chosen": TRY,
                "deficit_pp": 0.0,
            },
            {
                "case_id": "c01",
                "best": TRY,
                "outcome": "ok",
                "chosen": FG,
                "deficit_pp": 2.0,
            },
            {
                "case_id": "c02",
                "best": FG,
                "outcome": "ok",
                "chosen": TRY,
                "deficit_pp": 3.0,
            },
            {
                "case_id": "c02",
                "best": FG,
                "outcome": "not_json",
                "chosen": None,
                "deficit_pp": None,
            },
        ]
        s = sp.best_action_split(rows)
        self.assertEqual(s["try"], {"plays": 1, "try_share": 0.5, "given": 1.0})
        self.assertEqual(s["other"], {"plays": 1, "try_share": 1.0, "given": 3.0})
        self.assertEqual(sp.split_cell(s["try"]), "try 50%, gives up 1.00")
        empty = sp.best_action_split([dict(rows[3], best=TRY)])
        self.assertEqual(sp.split_cell(empty["try"]), "no valid replies")

    def test_committed_scores_hold_the_entry_21_table(self):
        text = (STUDY / "results" / "position_scores_bc.md").read_text()
        self.assertIn(
            "| B | 85 where trying is best | try 88%, gives up 0.52 | try 65%, gives up 1.30 |",
            text,
        )
        self.assertIn(
            "| C | 115 where another action is best | try 49%, gives up 2.16 | try 30%, gives up 1.36 |",
            text,
        )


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

    def test_holm_keeps_order_and_never_falls(self):
        self.assertEqual(sc.st.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])

    def test_p_is_one_when_every_difference_is_zero(self):
        self.assertEqual(sc.game_p([0.0, 0.0, 0.0], ["g1", "g2", "g3"]), 1.0)

    def test_p_is_small_when_every_difference_is_positive(self):
        p = sc.game_p([1.0, 2.0, 1.5, 0.5], ["g1", "g2", "g3", "g4"])
        self.assertLess(p, 0.001)

    def test_saved_usual_order_rerun_has_every_call(self):
        if not sp.RERUN_BC.exists():
            self.skipTest("the same-day rerun has not been saved yet")
        recs = sp.st.load_latest(sp.RERUN_BC)
        self.assertEqual(len(recs), 7200)
        self.assertEqual({r["condition"] for r in recs}, set(sp.SYSTEMS_BC))

    def test_saved_b_and_c_run_has_every_call(self):
        if not sp.REORDERED_BC.exists():
            self.skipTest("the systems B and C run has not been saved yet")
        recs = sp.st.load_latest(sp.REORDERED_BC)
        self.assertEqual(len(recs), 7200)
        self.assertEqual({r["model_id"] for r in recs}, set(sp.MODELS))
        self.assertEqual({r["condition"] for r in recs}, set(sp.SYSTEMS_BC))


class TestRetiredModelsInThePositionTest(unittest.TestCase):
    """The pooled row of models still in the study, and the Holm count, leave out every retired
    model (study log entry 43); the rows of all six stay, because the reading rules use them."""

    def test_kept_holds_the_three_models_still_in_the_study(self):
        self.assertEqual(
            [sc.NAMES[m] for m in sp.KEPT],
            ["Gemma 3 4B", "Llama 3.1 8B", "Ministral 8B"],
        )
        self.assertFalse(set(sp.KEPT) & sp.rt.RETIRED)
        self.assertEqual(len(sp.MODELS), 6)

    def test_in_group_reads_the_kept_group(self):
        kept, retired = sp.KEPT[0], next(iter(sp.rt.RETIRED))
        self.assertTrue(sp.in_group({"model_id": kept}, "kept"))
        self.assertFalse(sp.in_group({"model_id": retired}, "kept"))
        self.assertTrue(sp.in_group({"model_id": retired}, None))

    def test_committed_pages_count_only_the_models_still_in_the_study(self):
        bc = (STUDY / "results" / "position_scores_bc.md").read_text()
        self.assertIn("allows for the 6 tests of those models", bc)
        self.assertEqual(bc.count(sp.OUTSIDE), 6)  # three retired models, two systems
        balanced = (STUDY / "results" / "order_balanced_bc.md").read_text()
        self.assertEqual(balanced.count(sp.OUTSIDE), 3)
        for page in ("position_scores", "position_scores_bc", "position_date_check"):
            text = (STUDY / "results" / f"{page}.md").read_text()
            self.assertIn("| Still in the study (3) |", text)
            self.assertNotIn("without Llama 3.2 1B", text)


class TestNoData(unittest.TestCase):
    """With no values the game redraws give NaN, never a number, and the tables say so."""

    def test_range_is_nan_without_warnings(self):
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            mean, lo, hi = sc.game_range([], [])
        self.assertTrue(math.isnan(mean) and math.isnan(lo) and math.isnan(hi))

    def test_p_is_nan_not_zero(self):
        # Before the fix this was 0.0, which printed as "p < 0.001" on no data.
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            self.assertTrue(math.isnan(sc.game_p([], [])))

    def test_values_and_games_must_pair_up(self):
        with self.assertRaisesRegex(ValueError, "3 values but 2 game labels"):
            sc.game_range([1.0, 2.0, 3.0], ["g1", "g2"])

    def test_paired_test_with_no_shared_plays(self):
        n, (mean, lo, hi), p = sc.paired_game_test([], [], {})
        self.assertEqual(n, 0)
        self.assertTrue(all(math.isnan(x) for x in (mean, lo, hi, p)))

    def test_tables_print_words_not_nan(self):
        nan = float("nan")
        self.assertEqual(sc.rng((nan, nan, nan)), "no valid replies")
        self.assertEqual(sc.p_text(nan), "no p-value")
        self.assertEqual(sc.rng((1.234, 0.5, 2.0)), "1.23 (0.50 to 2.00)")
        self.assertEqual(sc.rng((-0.004, -0.5, 0.5)), "0.00 (-0.50 to 0.50)")
        self.assertEqual(sc.p_text(0.0004), "p < 0.001")

    def test_holm_leaves_out_a_test_with_no_data(self):
        adj = sc.st.holm([0.01, float("nan"), 0.04])
        self.assertAlmostEqual(adj[0], 0.02)
        self.assertTrue(math.isnan(adj[1]))
        self.assertAlmostEqual(adj[2], 0.04)


if __name__ == "__main__":
    unittest.main()
