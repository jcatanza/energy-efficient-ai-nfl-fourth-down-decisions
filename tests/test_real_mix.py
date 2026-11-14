"""
Offline tests for the between plays (cases_between/) and for real_mix/score_real_mix.py, which
re-averages each model's score so each group of plays counts as often as in real 2026 games.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import contextlib
import io
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "cases"))
sys.path.insert(0, str(STUDY / "real_mix"))

import build_cases as bc  # noqa: E402
import score_real_mix as rm  # noqa: E402

try:
    import numpy  # noqa: F401

    HAVE_NUMPY = True
except ImportError:
    HAVE_NUMPY = False


def load(folder, name):
    return json.loads((STUDY / folder / name).read_text(encoding="utf-8"))["cases"]


class BetweenSetTests(unittest.TestCase):
    def test_strata_take_100_split_evenly(self):
        self.assertEqual(sum(s[3] for s in bc.STRATA_BETWEEN), 100)
        self.assertEqual({s[2]: s[3] for s in bc.STRATA_BETWEEN}, {2: 50, 3: 50})

    def test_cases_are_between_plays_not_in_the_200(self):
        key = load("cases_between", "key.json")
        self.assertEqual(
            [k["case_id"] for k in key], [f"b{i:02d}" for i in range(1, 101)]
        )
        self.assertEqual(Counter(k["kind"] for k in key), {"between": 100})
        self.assertEqual(
            Counter(len(k["win_probability"]) for k in key), {2: 50, 3: 50}
        )
        for k in key:
            self.assertGreaterEqual(k["gap_pp"], bc.CLOSE_BELOW)
            self.assertLess(k["gap_pp"], bc.CLEAR_FROM)
        plays_200 = {
            (k["game_id"], k["play_id"]) for k in load("cases_200", "key.json")
        }
        self.assertFalse(plays_200 & {(k["game_id"], k["play_id"]) for k in key})

    def test_order_files_hold_the_plays_each_order_needs(self):
        cases = {c["case_id"]: c for c in load("cases_between", "cases.json")}
        two = {c for c, v in cases.items() if len(v["actions"]) == 2}
        rev = load("cases_between", "cases_reordered.json")
        self.assertEqual({c["case_id"] for c in rev}, two)
        for c in rev:
            self.assertEqual(
                c["actions"], list(reversed(cases[c["case_id"]]["actions"]))
            )
        for n, first in ((2, "field_goal"), (3, "punt")):
            rot = load("cases_between", f"cases_rotation{n}.json")
            self.assertEqual({c["case_id"] for c in rot}, set(cases) - two)
            self.assertTrue(all(c["actions"][0] == first for c in rot))


class RealCountTests(unittest.TestCase):
    def test_counts_come_from_the_builders_records(self):
        counts = rm.real_counts()
        self.assertEqual(sum(counts[g] for g in rm.ALL_SIX), 1542)
        self.assertEqual(
            rm.by_kind(counts, rm.ALL_SIX), {"close": 851, "between": 538, "clear": 153}
        )
        self.assertEqual(
            rm.by_kind(counts, rm.CLOSE_CLEAR), {"close": 851, "clear": 153}
        )


@unittest.skipUnless(HAVE_NUMPY, "numpy is not installed")
class WeightedFigureTests(unittest.TestCase):
    def test_worked_example(self):
        # Close plays give up 0.40 and 0.44 (mean 0.42); one clear play gives up 4.66.
        fig = rm.weighted_figure(
            [0.40, 0.44, 4.66],
            ["close", "close", "clear"],
            ["g1", "g2", "g3"],
            {"close": 851, "clear": 153},
            n_boot=200,
        )
        self.assertAlmostEqual(fig[0], (851 * 0.42 + 153 * 4.66) / 1004)

    def test_one_group_matches_the_plain_game_range(self):
        from ml_baseline import game_range

        vals = [0.0, 1.0, 2.5, 0.5, 3.0, 0.2]
        games = ["a", "a", "b", "c", "c", "d"]
        fig = rm.weighted_figure(vals, ["x"] * 6, games, {"x": 7})
        point, lo, hi = game_range(vals, games)
        self.assertAlmostEqual(fig[0], point)
        self.assertAlmostEqual(fig[1], lo)
        self.assertAlmostEqual(fig[2], hi)

    def test_groups_left_out_change_nothing(self):
        vals, grps, games = (
            [0.1, 2.0, 0.3, 4.0],
            ["c", "k", "c", "k"],
            ["a", "b", "c", "d"],
        )
        w = {"c": 3, "k": 1}
        base = rm.weighted_figure(vals, grps, games, w)
        more = rm.weighted_figure(
            vals + [9.0, 9.0], grps + ["z", "z"], games + ["e", "a"], w
        )
        self.assertEqual(base, more)

    def test_a_weighted_group_with_no_value_gives_no_data(self):
        fig = rm.weighted_figure([1.0], ["close"], ["g"], {"close": 1, "clear": 1})
        self.assertTrue(all(x != x for x in fig[:4]))  # NaN
        self.assertEqual(rm.cell(fig), "no data")

    def test_reproduces_ministral_8b_in_system_b(self):
        """The plain figure matches scores_200.md, and the kind-alone figure the 1.07 of 13 Nov."""
        key, (n_actions, kinds, games) = rm.load_info()
        rows = [
            r
            for r in rm.scored(rm.sc.load_group("small"), key)
            if r["model_id"] == "mistralai/ministral-8b-2512"
            and r["condition"] == "none"
            and r["outcome"] == "ok"
        ]
        vals = [r["deficit_pp"] for r in rows]
        ids = [games[r["case_id"]] for r in rows]
        self.assertEqual(round(rm.game_range(vals, ids)[0], 2), 2.54)
        kind = rm.weighted_figure(
            vals,
            [kinds[r["case_id"]] for r in rows],
            ids,
            rm.by_kind(rm.real_counts(), rm.CLOSE_CLEAR),
            n_boot=200,
        )
        self.assertEqual(round(kind[0], 2), 1.07)


class ReorderGuardTests(unittest.TestCase):
    def test_other_source_needs_an_out_dir(self):
        sys.path.insert(0, str(STUDY / "position"))
        import make_reordered as mr

        for argv in (
            ["--source", str(STUDY / "cases_between" / "cases.json")],
            ["--reverse-two-action-only"],
        ):
            with self.assertRaises(SystemExit):
                with contextlib.redirect_stderr(io.StringIO()):
                    mr.main(argv)


if __name__ == "__main__":
    unittest.main()
