"""
Offline tests for checkpoint7/nfl-fourth-down/equal_weights/, the paper's own figures under the
design decisions of 25 and 27 November 2026 (study log entry 73) and of 2 December 2026, when
every play came to count the same (entry 81).

They check the statistics on small made-up examples, that the per-play values equal those of Lu
Zhu's checkpoint8/test-results-and-graphs/differences_analysis.csv, that her published p-values
come back when her redraws are repeated, and that the committed pages hold what the scripts
compute.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
LU = ROOT / "checkpoint8" / "test-results-and-graphs"
RESULTS = STUDY / "results"
sys.path.insert(0, str(STUDY / "equal_weights"))

try:
    import numpy as np
    import pandas as pd

    HAVE_PACKAGES = True
except ImportError:
    HAVE_PACKAGES = False

if HAVE_PACKAGES:
    import condition_c_copying as cc
    import game_sampling_check as gs
    import score_equal_weights as ew
    import score_order_test as ot

LETTERS = {"none": "A", "components": "B", "risk_no_labels": "C", "heuristics_b": "D",
           "heuristics_c": "E"}


@unittest.skipUnless(HAVE_PACKAGES, "needs numpy and pandas")
class TestStatistics(unittest.TestCase):
    KINDS = {"a": "close", "b": "close", "c": "between", "d": "clear"}

    def test_every_play_counts_the_same(self):
        # Four plays, every one counting the same: (1 + 3 + 2 + 6) / 4 = 3.
        values = {"a": 1.0, "b": 3.0, "c": 2.0, "d": 6.0}
        self.assertAlmostEqual(ew.equal_weight_figure(values), 3.0)
        point, figs = ew.play_redraws(values, self.KINDS, n=2000, seed=1)
        self.assertAlmostEqual(point, 3.0)
        self.assertEqual(len(figs), 2000)
        # Only the close kind varies: its redrawn mean m runs from 1 (a twice) to 3 (b twice).
        # The close plays are half of the plays, so a redraw is m / 2 + (2 + 6) / 4.
        self.assertAlmostEqual(figs.min(), 1 / 2 + 2)
        self.assertAlmostEqual(figs.max(), 3 / 2 + 2)

    def test_kind_thirds_figure_is_lus(self):
        # Close plays average 2, the between play 2 and the clear play 6: (2 + 2 + 6) / 3.
        values = {"a": 1.0, "b": 3.0, "c": 2.0, "d": 6.0}
        self.assertAlmostEqual(ew.kind_thirds_figure(values, self.KINDS), 10 / 3)
        with self.assertRaises(ValueError):
            ew.kind_thirds_figure({"a": 1.0, "d": 6.0}, self.KINDS)

    def test_equal_kinds_give_the_one_third_redraws(self):
        # With as many plays of each kind, as on the 300 earlier plays when no reply is missing,
        # every play counting the same gives the one-third figure and the same redraws.
        kinds = {"a": "close", "b": "close", "c": "between", "d": "between", "e": "clear",
                 "f": "clear"}
        values = {"a": 0.5, "b": 2.0, "c": 0.0, "d": 1.5, "e": 4.0, "f": 7.0}
        point, figs = ew.play_redraws(values, kinds, n=500, seed=3)
        rng = np.random.default_rng(3)
        thirds = np.zeros(500)
        for k in ew.KINDS:
            v = np.array([values[c] for c in sorted(values) if kinds[c] == k])
            thirds += v[rng.integers(0, len(v), size=(500, len(v)), dtype=np.int32)].mean(axis=1) / 3
        self.assertAlmostEqual(point, ew.kind_thirds_figure(values, kinds))
        np.testing.assert_allclose(figs, thirds, rtol=0, atol=1e-12)

    def test_play_redraws_checks_its_plays(self):
        # A missing kind adds nothing; a play of no known kind, or no play at all, stops it.
        point, figs = ew.play_redraws({"a": 1.0, "d": 4.0}, self.KINDS, n=10, seed=1)
        self.assertAlmostEqual(point, 2.5)
        np.testing.assert_allclose(figs, 2.5)
        with self.assertRaises(ValueError):
            ew.play_redraws({"a": 1.0, "x": 2.0}, {"a": "close", "x": "other"}, n=10)
        with self.assertRaises(ValueError):
            ew.play_redraws({}, self.KINDS, n=10)
        with self.assertRaises(ValueError):
            ew.game_redraws({}, self.KINDS, {}, n=10)

    def test_plus_one_shares(self):
        figs = np.array([0.1, 0.2, 0.3, np.nan])
        # No kept redraw at or above 1.0: (0 + 1) / (3 + 1).
        self.assertEqual(ew.upper_p(figs), 0.25)
        self.assertEqual(ew.upper_p(np.array([1.0, 2.0, 0.5])), 0.75)
        # One at or below -0.25, two at or above +0.25, of four: max(2 / 5, 3 / 5).
        self.assertEqual(ew.equivalence_p(np.array([-0.3, 0.0, 0.25, 0.4])), 0.6)

    def test_noninferiority_p(self):
        # Two of four redraws at or above +0.25: (2 + 1) / (4 + 1). The -0.3 does not count.
        self.assertEqual(ew.noninferiority_p(np.array([-0.3, 0.0, 0.25, 0.4])), 0.6)
        # With no redraw at or below -0.25 it equals the old two-sided equivalence p-value.
        figs = np.array([0.0, 0.25, 0.4])
        self.assertEqual(ew.noninferiority_p(figs), ew.equivalence_p(figs))

    def test_game_redraws(self):
        kinds = {"a": "close", "b": "between", "c": "clear", "d": "close"}
        games = {"a": "g1", "b": "g1", "c": "g1", "d": "g2"}
        values = {"a": 0.0, "b": 0.0, "c": 3.0, "d": 6.0}
        point, figs = ew.game_redraws(values, kinds, games, n=5000, seed=2, batch=700)
        # Every play counts the same: (0 + 0 + 3 + 6) / 4. Each kind's redrawn mean counts by
        # its share of the four plays: close 1/2, between 1/4, clear 1/4.
        self.assertAlmostEqual(point, 9 / 4)
        # Drawing g2 twice leaves no between or clear play: about a quarter of the redraws.
        dropped = np.isnan(figs).mean()
        self.assertGreater(dropped, 0.2)
        self.assertLess(dropped, 0.3)
        kept = figs[~np.isnan(figs)]
        # g1 twice: 0 / 2 + 0 / 4 + 3 / 4 = 0.75; g1 and g2: (0 + 6) / 2 / 2 + 0 + 3 / 4 = 2.25.
        self.assertEqual(sorted(set(np.round(kept, 9))), [0.75, 2.25])

    def test_game_redraws_in_thirds(self):
        # As in Lu's H2 files, each kind one third.
        kinds = {"a": "close", "b": "between", "c": "clear", "d": "close"}
        games = {"a": "g1", "b": "g1", "c": "g1", "d": "g2"}
        values = {"a": 0.0, "b": 0.0, "c": 3.0, "d": 6.0}
        point, figs = ew.game_redraws(values, kinds, games, n=5000, seed=2, batch=700,
                                      thirds=True)
        self.assertAlmostEqual(point, (3.0 + 0.0 + 3.0) / 3)
        # Drawing g2 twice leaves no between or clear play: about a quarter of the redraws.
        dropped = np.isnan(figs).mean()
        self.assertGreater(dropped, 0.2)
        self.assertLess(dropped, 0.3)
        kept = figs[~np.isnan(figs)]
        # Drawing g1 twice gives (0 + 0 + 3) / 3 = 1; g1 and g2 give (3 + 0 + 3) / 3 = 2.
        self.assertEqual(sorted(set(np.round(kept, 9))), [1.0, 2.0])

    def test_holm(self):
        self.assertEqual(
            [round(q, 9) for q in ew.holm([0.01, 0.04, 0.03])], [0.03, 0.06, 0.06]
        )


@unittest.skipUnless(HAVE_PACKAGES, "needs numpy and pandas")
class TestAgainstLu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key, cls.info, sources = ew.load_sources()
        cls.values = ew.all_values(sources, cls.info)
        cls.lu = pd.read_csv(LU / "differences_analysis.csv", encoding="utf-8-sig")
        cls.published = pd.read_csv(
            LU / "confidence_interval_analysis.csv", encoding="utf-8-sig",
            dtype={"bootstrap_seed": str},
        )

    def test_the_benchmarks_score_only_the_keys_plays(self):
        # The expected-points inputs also hold the 149 extra plays (study log entry 78).
        top = ew.sg.top_expected_points()
        self.assertGreater(len(top), len(self.key))
        values = ew.benchmark_values(self.key)
        for name, per_play in values.items():
            self.assertEqual(set(per_play), set(self.key), name)
        self.assertEqual(
            cc.ep_alone_figure(self.key, top),
            ew.equal_weight_figure(values["Expected points alone"]),
        )

    def test_per_play_values_equal_lus(self):
        lu = self.lu.set_index(["model_id", "case_id"])
        compared = 0
        for model in ew.small_models():
            for cond, letter in LETTERS.items():
                ours = self.values[(model, cond)][0]
                theirs = lu.loc[model][f"{letter}_loss_pp"].dropna()
                self.assertEqual(set(ours), set(theirs.index), (model, cond))
                for case, value in theirs.items():
                    self.assertAlmostEqual(ours[case], value, places=9, msg=(model, cond, case))
                    compared += 1
        self.assertEqual(compared, 14_997)

    def test_figures_equal_lus_to_a_hundredth(self):
        # Lu's files count each kind one third, so the comparison does too.
        kinds = self.info[1]
        for _, row in self.published.iterrows():
            treatment = {"B": "components", "C": "risk_no_labels", "D": "heuristics_b",
                         "E": "heuristics_c"}[row["comparison"][0]]
            for cond, theirs in (("none", row["baseline_mean_loss_pp"]),
                                 (treatment, row["treatment_mean_loss_pp"])):
                ours = ew.kind_thirds_figure(self.values[(row["model_id"], cond)][0], kinds)
                self.assertLess(abs(ours - theirs), 0.01, (row["model_id"], cond))

    def test_lus_redraws_repeated(self):
        """Her play-by-play p-value and range for one comparison, from her seed."""
        model, label, comparison = "google/gemma-3-4b-it", "gemma-3-4b-it", "D-A"
        frame = self.lu[(self.lu["model_id"] == model) & self.lu[comparison].notna()]
        observed = float(frame.groupby("case_kind")[comparison].mean().reindex(ew.KINDS).mean())
        strata = [frame.loc[frame["case_kind"].eq(k), comparison].to_numpy() for k in ew.KINDS]
        samples = gs.lu_play_redraws(strata, 100_000, gs.lu_seed(model, label, comparison, "play"))
        pub = self.published[
            (self.published["model_id"] == model) & (self.published["comparison"] == comparison)
        ].iloc[0]
        self.assertAlmostEqual(gs.lu_p(samples, observed), pub["p_value_bootstrap"], places=12)
        lo, hi = gs.basic_range(samples, observed)
        self.assertAlmostEqual(lo, pub["ci95_lower_pp"], places=9)
        self.assertAlmostEqual(hi, pub["ci95_upper_pp"], places=9)

    def test_committed_csv_figures(self):
        """The committed CSV's figures equal the values recomputed here (no redraws)."""
        with (RESULTS / "equal_weights_scores.csv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        rel = [r for r in rows if r["section"] == "reliability"]
        self.assertEqual(len(rel), 54)
        self.assertEqual(sum(r["section"] == "h1" for r in rows), 20)
        self.assertEqual(sum(r["section"] == "benchmark" for r in rows), 5)
        names = {v: k for k, v in ew.sc.NAMES.items()}
        for r in rel:
            model = names[r["model"]]
            cond = next(c for c, label in (ew.SMALL_CONDITIONS if model not in ew.LARGE_MODELS
                                           else ew.LARGE_BASELINES) if label == r["condition"])
            ours = ew.equal_weight_figure(self.values[(model, cond)][0])
            self.assertAlmostEqual(float(r["figure_pp"]), ours, places=5)
        for r in rows:
            if r["section"] in ("reliability", "h1"):
                self.assertEqual(r["passes"] == "True", float(r["p_holm"]) < ew.ALPHA, r)


@unittest.skipUnless(HAVE_PACKAGES, "needs numpy and pandas")
class TestPages(unittest.TestCase):
    def test_h1_verdict_on_the_page(self):
        text = (RESULTS / "equal_weights_scores.md").read_text(encoding="utf-8")
        self.assertIn("One Holm family of 20", text)
        self.assertIn("100,000 redraws", text)
        self.assertIn("Worse by less than 0.25?", text)
        self.assertNotIn("Within 0.25?", text)
        # H1 itself and the check against Large Models Baseline 1 give the same match.
        self.assertEqual(text.count("Matches both: Gemma 4 26B A4B."), 2)
        self.assertIn("### A check: the large models in Large Models Baseline 1", text)

    def test_order_test_page(self):
        text = (RESULTS / "order_test_large_scores.md").read_text(encoding="utf-8")
        lines = [line for line in text.splitlines() if line.startswith("|")]
        header = [c.strip() for c in lines[0].strip("|").split("|")]
        verdict = header.index("Order does not matter?")
        rows = [[c.strip() for c in line.strip("|").split("|")] for line in lines[2:]]
        self.assertEqual(len(rows), 4)
        for cells in rows:
            self.assertEqual(cells[verdict], "yes", cells)
        self.assertIn("1,200 calls: 1,200 ok", text)

    def test_order_test_files_are_complete(self):
        folder = RESULTS / "order_test_large"
        names = sorted(p.name for p in folder.glob("trial_order_test_*_large.jsonl"))
        self.assertEqual(len(names), 4)
        self.assertEqual(
            sorted(Path(f).name for f in ot.FILES), names
        )

    def test_game_sampling_page(self):
        text = (RESULTS / "game_sampling_check.md").read_text(encoding="utf-8")
        self.assertIn("| H2 (Lu's 40 comparisons against Condition A) | 40 | 30 | 30 | 0 |", text)
        self.assertIn("| H1 (non-inferiority against each large model) | 20 | 2 | 2 | 0 |", text)


if __name__ == "__main__":
    unittest.main()
