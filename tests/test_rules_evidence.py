"""
Offline tests for rules_page/rules_evidence.py, which checks the rules page's six fourth-down
rules (approved 13 November 2026) on the 2014 to 2025 seasons. These tests use hand-made plays, not the data.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "checkpoint7" / "nfl-fourth-down" / "rules_page"))

import rules_evidence as re_  # noqa: E402

TRY, FG, PUNT = re_.TRY, re_.FG, re_.PUNT


def play(
    ydstogo,
    yardline,
    score=0,
    quarter=2,
    seconds=600,
    offered=(TRY, FG, PUNT),
    best=TRY,
):
    deficit = {a: (0.0 if a == best else 1.0) for a in offered}
    return {
        "season": 2020,
        "game_id": "g",
        "ydstogo": ydstogo,
        "yardline_100": yardline,
        "score_differential": score,
        "quarter": quarter,
        "quarter_seconds": seconds,
        "offered": set(offered),
        "best": best,
        "deficit": deficit,
    }


class RulesChoiceTests(unittest.TestCase):
    def test_each_rule(self):
        self.assertEqual(re_.rules_choice(play(1, 80)), TRY)  # rule 1
        self.assertEqual(re_.rules_choice(play(3, 15)), TRY)  # rule 2
        self.assertEqual(re_.rules_choice(play(3, 90)), TRY)  # rule 2, deep in own half
        self.assertEqual(
            re_.rules_choice(play(10, 45)), TRY
        )  # rule 3, 10 or fewer to go
        self.assertEqual(
            re_.rules_choice(play(11, 45)), PUNT
        )  # rule 3, 11 or more to go
        self.assertEqual(re_.rules_choice(play(5, 40)), FG)  # rule 4
        self.assertEqual(re_.rules_choice(play(4, 4)), FG)  # rule 4, inside the 10
        self.assertEqual(
            re_.rules_choice(play(6, 60)), TRY
        )  # rule 5's exception: own 40
        self.assertEqual(
            re_.rules_choice(play(6, 51)), TRY
        )  # rule 5's exception: own 49
        self.assertEqual(re_.rules_choice(play(7, 55)), PUNT)  # rule 5, 7 or more to go
        self.assertEqual(re_.rules_choice(play(5, 61)), PUNT)  # rule 5, own 39
        late = play(8, 70, score=-4, quarter=4, seconds=300)
        self.assertEqual(re_.rules_choice(late), TRY)  # rule 6 comes before rule 5
        late_fg = play(8, 30, score=-4, quarter=4, seconds=300)
        self.assertEqual(re_.rules_choice(late_fg), TRY)  # rule 6 comes before rule 4

    def test_no_punt_offered_means_try(self):
        self.assertEqual(re_.rules_choice(play(11, 45, offered=(TRY, FG))), TRY)

    def test_withdrawn_draft_is_kept_for_comparison(self):
        self.assertEqual(
            re_.withdrawn_choice(play(8, 45)), PUNT
        )  # "about equal": punted
        self.assertEqual(re_.withdrawn_choice(play(6, 60)), PUNT)  # no rule 5 exception
        self.assertEqual(re_.withdrawn_choice(play(6, 45)), TRY)

    def test_the_two_exceptions_left_out(self):
        self.assertEqual(re_.short_field_goal_choice(play(3, 15)), FG)
        self.assertEqual(re_.short_field_goal_choice(play(3, 25)), TRY)
        self.assertEqual(re_.long_field_goal_choice(play(12, 44)), FG)
        self.assertEqual(re_.long_field_goal_choice(play(12, 47)), PUNT)
        late = play(3, 15, score=-5, quarter=4, seconds=100)
        self.assertEqual(re_.short_field_goal_choice(late), TRY)  # rule 6 still first

    def test_fixed_rule(self):
        self.assertEqual(re_.fixed_choice(play(1, 80)), TRY)
        self.assertEqual(re_.fixed_choice(play(2, 40)), FG)
        self.assertEqual(re_.fixed_choice(play(2, 41)), PUNT)
        self.assertEqual(re_.fixed_choice(play(2, 41, offered=(TRY, FG))), TRY)


class FigureTests(unittest.TestCase):
    def test_claim_share_counts_only_the_scope(self):
        plays = [play(1, 50, best=TRY), play(1, 50, best=PUNT), play(5, 50, best=TRY)]
        share, n = re_.claim_share(plays, lambda p: p["ydstogo"] == 1, TRY)
        self.assertEqual((share, n), (0.5, 2))
        share, n = re_.claim_share(plays, lambda p: p["ydstogo"] == 9, TRY)
        self.assertEqual(n, 0)
        self.assertNotEqual(share, share)  # NaN when the scope is empty

    def test_way_score(self):
        plays = [play(1, 80, best=TRY), play(5, 30, best=TRY)]
        given, best_share = re_.way_score(plays, re_.rules_choice)
        self.assertEqual((given, best_share), (0.5, 0.5))

    def test_middle_leaves_out_rules_1_and_6(self):
        self.assertTrue(re_.middle(play(5, 50)))
        self.assertFalse(re_.middle(play(1, 50)))
        self.assertFalse(re_.middle(play(5, 50, score=-4, quarter=4, seconds=200)))

    def test_action_losses_use_only_actions_every_play_offers(self):
        plays = [play(5, 30, offered=(TRY, FG), best=FG), play(5, 45, best=TRY)]
        losses = re_.action_losses(plays, lambda p: True)
        self.assertEqual(losses, {TRY: 0.5, FG: 0.5})
        self.assertEqual(re_.action_losses(plays, lambda p: False), {})

    def test_late_and_trailing(self):
        self.assertTrue(
            re_.late_and_trailing(play(5, 50, score=-8, quarter=4, seconds=10), 4, 8)
        )
        self.assertFalse(
            re_.late_and_trailing(play(5, 50, score=-9, quarter=4, seconds=10), 4, 8)
        )
        self.assertFalse(
            re_.late_and_trailing(play(5, 50, score=-5, quarter=4, seconds=301), 4)
        )


if __name__ == "__main__":
    unittest.main()
