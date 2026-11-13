"""
Offline tests for rules_page/score_rules_2026.py, which scores the approved rules page's program
once on the 2026 plays. Apart from one test that reads the two key files without scoring them,
these tests use hand-made plays, not the data.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "checkpoint7" / "nfl-fourth-down" / "rules_page"))

import score_rules_2026 as sr  # noqa: E402
from test_nfl_rules_page import APPROVED_SHA256  # noqa: E402

TRY, FG, PUNT = sr.TRY, sr.FG, sr.PUNT


def play(
    ydstogo,
    yardline,
    score=0,
    quarter=2,
    seconds=600,
    offered=(TRY, FG, PUNT),
    deficit=None,
    game="g1",
    kind="close",
):
    deficit = deficit or {a: (0.0 if a == TRY else 1.0) for a in offered}
    return {
        "ydstogo": ydstogo,
        "yardline_100": yardline,
        "score_differential": score,
        "quarter": quarter,
        "quarter_seconds": seconds,
        "offered": set(offered),
        "best": min(deficit, key=deficit.get),
        "deficit": deficit,
        "game_id": game,
        "kind": kind,
    }


class RuleOfTest(unittest.TestCase):
    def test_the_rule_named_gives_the_program_s_action_on_every_situation(self):
        for offered in ((TRY, FG, PUNT), (TRY, FG)):
            punt = PUNT if PUNT in offered else TRY
            for late in (False, True):
                for y in range(1, 21):
                    for f in range(1, 100):
                        p = play(
                            y,
                            f,
                            score=-7 if late else 0,
                            quarter=4,
                            seconds=200,
                            offered=offered,
                        )
                        rule = sr.rule_of(p)
                        expected = {
                            "1": TRY,
                            "2": TRY,
                            "6": TRY,
                            "5, the exception": TRY,
                            "4": FG,
                            "5": punt,
                            "3": TRY if y <= 10 else punt,
                        }[rule]
                        self.assertEqual(
                            sr.rev.rules_choice(p), expected, (y, f, late, rule)
                        )

    def test_rule_6_comes_before_rule_1_and_the_rest(self):
        self.assertEqual(sr.rule_of(play(1, 30, score=-4, quarter=4, seconds=300)), "6")
        self.assertEqual(sr.rule_of(play(1, 30, score=-3, quarter=4, seconds=300)), "1")
        self.assertEqual(sr.rule_of(play(8, 30, score=-4, quarter=4, seconds=301)), "4")

    def test_rule_5_s_exception_is_own_40_to_own_49_with_4_to_6_to_go(self):
        self.assertEqual(sr.rule_of(play(5, 60)), "5, the exception")
        self.assertEqual(sr.rule_of(play(5, 51)), "5, the exception")
        self.assertEqual(sr.rule_of(play(5, 61)), "5")
        self.assertEqual(sr.rule_of(play(7, 55)), "5")

    def test_a_missing_punt_is_counted_only_where_a_rule_says_punt(self):
        two = (TRY, FG)
        self.assertTrue(sr.names_a_missing_punt(play(12, 45, offered=two)))
        self.assertTrue(sr.names_a_missing_punt(play(8, 70, offered=two)))
        self.assertFalse(sr.names_a_missing_punt(play(8, 45, offered=two)))
        self.assertFalse(sr.names_a_missing_punt(play(12, 45)))
        self.assertFalse(sr.names_a_missing_punt(play(5, 55, offered=two)))


class KindTest(unittest.TestCase):
    def test_close_below_2_clear_from_5(self):
        def kind(gap):
            return sr.kind_of(play(2, 30, deficit={TRY: 0.0, FG: gap, PUNT: 9.0}))

        self.assertEqual(kind(1.99), "close")
        self.assertEqual(kind(2.0), "between")
        self.assertEqual(kind(4.99), "between")
        self.assertEqual(kind(5.0), "clear")


class ScoreTest(unittest.TestCase):
    def test_mean_best_share_and_kinds(self):
        plays = [
            play(2, 30, deficit={TRY: 0.0, FG: 3.0}, game="a", kind="between"),
            play(8, 30, deficit={TRY: 0.0, FG: 4.0}, game="b", kind="between"),
            play(9, 80, deficit={TRY: 1.0, FG: 6.0, PUNT: 0.0}, game="b", kind="close"),
        ]
        s = sr.score(plays, sr.rev.rules_choice)  # try, field goal, punt
        self.assertAlmostEqual(s["mean"], 4.0 / 3)
        self.assertAlmostEqual(s["best"], 2 / 3)
        self.assertAlmostEqual(s["by_kind"]["between"], 2.0)
        self.assertEqual(s["by_kind"]["close"], 0.0)
        self.assertNotEqual(
            s["by_kind"]["clear"], s["by_kind"]["clear"]
        )  # no clear plays
        self.assertLessEqual(s["lo"], s["mean"])
        self.assertLessEqual(s["mean"], s["hi"])

    def test_the_report_names_the_hash_and_weights_2025_to_the_2026_mix(self):
        sets = [
            ("Set A", [play(2, 30, deficit={TRY: 0.0, FG: 3.0}, kind="between")]),
            (
                "Set B",
                [play(8, 30, deficit={TRY: 0.0, FG: 1.0}, game="g2", kind="close")],
            ),
        ]
        plays_2025 = [
            play(2, 30, deficit={TRY: 0.0, FG: 3.0}),  # between, rules give up 0
            play(8, 30, deficit={TRY: 0.0, FG: 1.5}),  # close, rules give up 1.5
            play(8, 30, deficit={TRY: 0.0, FG: 0.5}),  # close, rules give up 0.5
        ]
        text = sr.report(sets, plays_2025, "abc123")
        self.assertIn("SHA-256 `abc123`", text)
        self.assertIn(
            "| All 300 plays of 2026 | The approved rules | 1 / 1 / 0 | 0.50", text
        )
        # close 1.0 and between 0.0 in 2025, each half of the 2026 plays: 0.50
        self.assertIn(
            "| all, 2025 weighted to the 2026 mix | 3 | 0.50 | 2 | 0.50 |", text
        )


class KeyFilesTest(unittest.TestCase):
    def test_both_key_files_load_with_the_kinds_their_gaps_give(self):
        sizes = [len(sr.load_2026(path)) for _, path in sr.SETS]
        self.assertEqual(sizes, [200, 100])

    def test_the_page_hash_is_the_approved_one(self):
        self.assertEqual(sr.page_sha256(), APPROVED_SHA256)


def _can_rebuild():
    try:
        import pandas  # noqa: F401
        import pyarrow  # noqa: F401
        import pyreadr  # noqa: F401
    except ImportError:
        return False
    return "NFL_DATA" in os.environ


class ResultFileTest(unittest.TestCase):
    """The one-time score of 13 November 2026 (study log entry 35)."""

    def test_the_result_names_the_approved_text(self):
        text = sr.OUT_MD.read_text(encoding="utf-8")
        self.assertIn(f"SHA-256 `{APPROVED_SHA256}`", text)

    @unittest.skipUnless(_can_rebuild(), "needs NFL_DATA, pandas, pyarrow and pyreadr")
    def test_the_scorer_rebuilds_the_committed_result(self):
        sets = [(name, sr.load_2026(path)) for name, path in sr.SETS]
        plays_2025, _ = sr.rev.load_plays(
            os.environ["NFL_DATA"], seasons=[sr.rev.RULES_SEASON]
        )
        self.assertEqual(
            sr.report(sets, plays_2025, sr.page_sha256()),
            sr.OUT_MD.read_text(encoding="utf-8"),
        )


if __name__ == "__main__":
    unittest.main()
