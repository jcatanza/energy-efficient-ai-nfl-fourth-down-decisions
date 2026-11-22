"""
Offline tests for the between plays (cases_between/) and for real_mix/score_real_mix.py, which
re-averages each model's score so each group of plays counts as often as in real 2026 games.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import contextlib
import io
import json
import math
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
import table4_checks as t4c  # noqa: E402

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


@unittest.skipUnless(HAVE_NUMPY, "numpy is needed for the game redraws")
class SystemHTests(unittest.TestCase):
    """System H is shown in Table 4 for reference, with no test and no place in the Holm count
    (Joseph Catanzarite, 22 November 2026; study log entry 64). From 16 to 22 November it was
    tested and counted."""

    def test_values_reproduce_its_committed_2026_score(self):
        """One value per play: 0.26 on the 200 test plays and 0.21 on the 100 between plays,
        the figures of results/rules_2026_score.md."""
        values = rm.system_h_values()
        self.assertEqual(len(values), 300)
        for prefix, expected in (("c", 0.26), ("b", 0.21)):
            got = [v for c, v in values.items() if c.startswith(prefix)]
            self.assertEqual(round(sum(got) / len(got), 2), expected)

    def test_its_row_is_shown_but_not_counted_toward_holm(self):
        """With System H, the table gains its row, but Holm counts only the model+systems."""
        model, cond = "mistralai/ministral-8b-2512", "components"
        other, ocond = "google/gemma-3-4b-it", "components"

        def fig(p):
            return (0.5, 0.4, 0.6, p, 0)

        balanced = {(model, cond): (fig(0.01), "0"), (other, ocond): (fig(0.03), "0")}
        _, without = rm.reliability_table(balanced, {})
        table, with_h = rm.reliability_table(balanced, {}, fig(0.005))
        self.assertEqual([len(without), len(with_h)], [2, 3])
        self.assertEqual(with_h[-1][0], rm.SYSTEM_H)
        self.assertEqual(rm.tested(with_h), with_h[:2])
        # Holm over the 2 model+systems either way: 0.01 x 2 = 0.02, then max(0.02, 0.03 x 1).
        for rows in (without, with_h):
            adj = {row[0]: row[4] for row in rows}
            self.assertAlmostEqual(adj[model], 0.02)
            self.assertAlmostEqual(adj[other], 0.03)
        # System H has no adjusted p-value and no verdict, and its figure is in italics.
        self.assertTrue(math.isnan(with_h[-1][4]))
        self.assertIn(
            "| System H | H | no model: one value per play | _0.50 (0.40 to 0.60)_ | - | - | - |",
            table,
        )

    def test_it_passes_and_no_redraw_reaches_the_critical_value(self):
        """Re-averaged with the between plays: 0.22 (0.13 to 0.32). No redraw reaches 1.0,
        so the count gives p = 0; the p-value itself is under 1 in 10,000."""
        _, info = rm.load_info()
        point, lo, hi, p, dropped = rm.system_h_figure(info, rm.real_counts())
        self.assertEqual(
            [round(point, 2), round(lo, 2), round(hi, 2)], [0.22, 0.13, 0.32]
        )
        self.assertEqual(p, 0.0)
        self.assertEqual(dropped, 0)


class AdjustedBoundTests(unittest.TestCase):
    """A count of 0 gives only an upper bound for the p-value, before and after Holm."""

    def test_a_count_of_zero_has_one_over_the_redraws_kept_as_its_bound(self):
        self.assertEqual(rm.p_upper((0.2, 0.1, 0.3, 0.0, 0)), 1 / 10_000)
        self.assertEqual(rm.p_upper((0.2, 0.1, 0.3, 0.0, 10)), 1 / 9_990)
        self.assertEqual(rm.p_upper((0.8, 0.7, 0.9, 0.0028, 0)), 0.0028)
        self.assertTrue(math.isnan(rm.p_upper((0.8, 0.7, 0.9, float("nan"), 0))))

    def test_table_4_prints_the_bound_where_a_count_of_zero_enters_holm(self):
        """Three rows: two with a count of 0 and one with p = 0.0028. Holm over the bounds:
        3 x 0.0001 = 0.0003 for both zero rows; 1 x 0.0028 = 0.0028 for the third."""
        rows = {
            ("mistralai/ministral-8b-2512", "components"): (
                (0.5, 0.4, 0.6, 0.0, 0),
                "0",
            ),
            ("google/gemma-3-4b-it", "components"): ((0.5, 0.4, 0.6, 0.0, 0), "0"),
            ("meta-llama/llama-3.1-8b-instruct", "components"): (
                (0.8, 0.7, 0.9, 0.0028, 0),
                "0",
            ),
        }
        table, out = rm.reliability_table(rows, {})
        self.assertEqual(table.count("| yes (p < 0.001) | yes (p < 0.001) |"), 2)
        self.assertIn("| yes (p = 0.003) | yes (p = 0.003) |", table)
        adj = {row[0]: row[4] for row in out}
        self.assertAlmostEqual(adj["mistralai/ministral-8b-2512"], 0.0003)
        self.assertAlmostEqual(adj["meta-llama/llama-3.1-8b-instruct"], 0.0028)

    def test_a_bound_over_0_001_prints_rounded_up(self):
        self.assertEqual(rm.adjusted_text(0.0, 35 * 0.0001), "p < 0.004")
        self.assertEqual(rm.adjusted_text(0.0, 40 * 0.0001), "p < 0.004")
        self.assertEqual(rm.adjusted_text(0.0, 0.0003), "p < 0.001")
        self.assertEqual(rm.adjusted_text(0.036, 0.036), "p = 0.036")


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


class Table4ChecksTests(unittest.TestCase):
    """real_mix/table4_checks.py: the checks behind Table 4 that the methodology quotes."""

    GEMMA = "google/gemma-3-4b-it"

    def test_a_game_that_gives_plays_to_both_sets_counts_once(self):
        games = {"c01": "g1", "c02": "g2", "b01": "g2", "b02": "g3", "b03": "g3"}
        self.assertEqual(
            t4c.game_counts(games),
            {
                "test plays": 2,
                "between plays": 3,
                "test games": 2,
                "between games": 2,
                "both": 1,
                "together": 3,
            },
        )

    def test_the_redraw_count_is_over_the_redraws_kept(self):
        self.assertEqual(
            t4c.redraws_at_or_above((0.84, 0.73, 0.95, 0.0028, 0)), (28, 10_000)
        )
        self.assertEqual(
            t4c.redraws_at_or_above((1.0, 0.9, 1.1, 0.5, 10)), (4_995, 9_990)
        )

    def test_a_count_of_zero_prints_under_one_over_the_redraws_kept(self):
        self.assertEqual(t4c.p_value_cell(0, 10_000, 0.0), "under 0.0001")
        self.assertEqual(t4c.p_value_cell(0, 9_990, 0.0), "under 0.0001001")
        self.assertEqual(t4c.p_value_cell(28, 10_000, 0.0028), "0.0028")
        self.assertEqual(t4c.p_value_cell(0, 100_000, 0.0), "under 0.00001")
        self.assertEqual(t4c.p_value_cell(0, 0, float("nan")), "-")

    def test_a_change_that_rounds_to_zero_has_no_sign(self):
        self.assertEqual(t4c.signed(-0.004), "0.00")
        self.assertEqual(t4c.signed(0.001), "0.00")
        self.assertEqual(t4c.signed(1.03), "+1.03")
        self.assertEqual(t4c.signed(-0.64), "-0.64")

    def test_order_changes_come_largest_first_and_flag_a_changed_verdict(self):
        usual = {
            (self.GEMMA, "components"): ((0.96, 0.80, 1.14, 0.3, 0), "-"),
            (self.GEMMA, "none"): ((0.95, 0.79, 1.10, 0.2, 0), "-"),
        }
        balanced = {
            (self.GEMMA, "none"): ((0.95, 0.80, 1.11, 0.25, 0), "0"),
            (self.GEMMA, "components"): ((0.79, 0.67, 0.92, 0.0, 0), "0"),
        }
        rows = t4c.order_changes(usual, balanced)
        self.assertEqual([r[1] for r in rows], ["components", "none"])
        self.assertAlmostEqual(rows[0][4], -0.17)
        self.assertTrue(rows[0][5])
        self.assertFalse(rows[1][5])

    def test_a_balanced_figure_without_a_usual_one_is_refused(self):
        balanced = {(self.GEMMA, "none"): ((0.95, 0.80, 1.11, 0.25, 0), "0")}
        with self.assertRaises(ValueError):
            t4c.order_changes({}, balanced)

    def test_the_committed_page_holds_the_figures_the_methodology_quotes(self):
        text = (STUDY / "results" / "table4_checks.md").read_text(encoding="utf-8")
        for line in (
            "for a figure with a value in every game | 106 |",
            "The games in all are 93 + 68 - 55 = 106",
            "| Llama 3.1 8B | C | every order | **0.84 (0.73 to 0.95)** | 28 of 10,000 | 0.0028 |",
            # System H, a benchmark: its redraws for reference, with no p-value.
            "| System H | H | no model: one value per play | _0.22 (0.13 to 0.32)_ | 0 of 10,000 "
            "| - |",
            "| Model+systems with every order | 30 |",
            "| Smallest change | -0.64 |",
            "| Median change | 0.00 |",
            "| Largest change | +1.03 |",
            "| Figures raised by balancing | 9 |",
            "| Figures lowered by balancing | 14 |",
            "| Verdicts before Holm that differ (range wholly under 1.0 or not) | 4 |",
        ):
            self.assertIn(line, text)
        self.assertEqual(text.count(" * |"), 4)
        # 21 since study log entry 51: Qwen3.5-9B with reasoning on in B, balanced for order,
        # has no redraw at or above 1.0 point (1 of 10,000 in the usual order alone).
        # 20 since entry 64: System H's row is a reference figure with no test, so no p-value.
        self.assertEqual(text.count("| 0 of 10,000 | under 0.0001 |"), 20)
        self.assertNotIn("| 0.0000 |", text)


if __name__ == "__main__":
    unittest.main()
