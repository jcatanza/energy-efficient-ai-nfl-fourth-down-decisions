"""
Offline tests for checkpoint7/nfl-fourth-down/ml_baseline/score_trees_table4.py, which scores
the gradient-boosted trees on Table 4's 300 plays. No model is trained here, and nothing here
needs scikit-learn; the figure tests need numpy and skip without it.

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
sys.path.insert(0, str(STUDY / "real_mix"))

import ml_baseline as ml  # noqa: E402
import score_real_mix as rm  # noqa: E402
import score_trees_table4 as tt  # noqa: E402

try:
    import numpy  # noqa: F401

    HAVE_NUMPY = True
except ImportError:
    HAVE_NUMPY = False


def committed_rows():
    with open(tt.OUT_CSV, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def values_from_file(system):
    return {
        r["case_id"]: float(r["deficit_pp"])
        for r in committed_rows()
        if r["system"] == system
    }


class ChoicesFileTests(unittest.TestCase):
    """The committed choices file agrees with the answer key and with ml_baseline's choices."""

    def test_it_holds_each_tree_on_the_300_plays(self):
        rows = committed_rows()
        self.assertEqual(len(rows), 300 * len(ml.SYSTEMS))
        for system in ml.SYSTEMS:
            ids = [r["case_id"] for r in rows if r["system"] == system]
            self.assertEqual(len(set(ids)), 300)
            self.assertEqual(sum(i.startswith("c") for i in ids), 200)
            self.assertEqual(sum(i.startswith("b") for i in ids), 100)
        self.assertEqual({r["model"] for r in rows}, {tt.KIND})

    def test_choices_are_offered_and_scored_from_the_key(self):
        test, between = tt.load_plays()
        plays = {p["id"]: p for p in test + between}
        _, (n_actions, kinds, _) = rm.load_info()
        for r in committed_rows():
            p = plays[r["case_id"]]
            self.assertIn(r["chosen"], p["offered"])
            self.assertEqual(r["best"], p["best"])
            self.assertEqual(r["game_id"], p["game_id"])
            self.assertAlmostEqual(
                float(r["deficit_pp"]), p["deficit"][r["chosen"]], places=6
            )
            self.assertEqual(r["match"] == "True", r["chosen"] == p["best"])
            self.assertEqual(r["group"], rm.group_of(p["id"], n_actions, kinds))

    def test_its_test_plays_repeat_ml_baselines_committed_choices(self):
        committed = tt.committed_choices()
        self.assertEqual(len(committed), 200 * len(ml.SYSTEMS))
        for r in committed_rows():
            if r["case_id"].startswith("c"):
                self.assertEqual(committed[(r["system"], r["case_id"])], r["chosen"])


class ReproductionCheckTests(unittest.TestCase):
    """The run stops when a refitted tree chooses differently on a test play."""

    PLAYS = [{"id": "c01"}, {"id": "c02"}, {"id": "b01"}]

    def test_no_miss_when_every_test_play_matches(self):
        chosen = {"B": ({}, ["go", "fg", "punt"])}
        committed = {("B", "c01"): "go", ("B", "c02"): "fg"}
        self.assertEqual(tt.reproduction_misses(chosen, self.PLAYS, committed), [])

    def test_a_changed_choice_and_a_missing_one_are_both_misses(self):
        chosen = {"B": ({}, ["go", "fg", "punt"]), "C": ({}, ["go", "go", "go"])}
        committed = {("B", "c01"): "go", ("B", "c02"): "punt", ("C", "c01"): "go"}
        self.assertEqual(
            tt.reproduction_misses(chosen, self.PLAYS, committed),
            [("B", "c02"), ("C", "c02")],
        )

    def test_between_plays_are_not_compared(self):
        chosen = {"B": ({}, ["go", "fg", "go"])}
        committed = {("B", "c01"): "go", ("B", "c02"): "fg"}
        self.assertEqual(tt.reproduction_misses(chosen, self.PLAYS, committed), [])

    def test_a_committed_play_the_run_did_not_score_is_a_miss(self):
        """If a test play left the key, the run scores 199 plays; the 200th still counts."""
        chosen = {"B": ({}, ["go", "fg", "punt"])}
        committed = {("B", "c01"): "go", ("B", "c02"): "fg", ("B", "c03"): "go"}
        self.assertEqual(
            tt.reproduction_misses(chosen, self.PLAYS, committed), [("B", "c03")]
        )


class CommittedTable4CheckTests(unittest.TestCase):
    """holm_check stops unless its rebuilt rows are the committed Table 4."""

    MODEL = "mistralai/ministral-8b-2512"

    def rows(self, figure=0.5, q=0.01):
        return [(self.MODEL, "C", "every order", (figure, 0.4, 0.6, 0.0, 0), q)]

    def write_csv(self, figure_text, verdict):
        import tempfile

        fh = tempfile.NamedTemporaryFile(
            "w", suffix=".csv", delete=False, encoding="utf-8", newline=""
        )
        self.addCleanup(Path(fh.name).unlink)
        w = csv.writer(fh)
        w.writerow(
            [
                "Model",
                "System",
                "Re-averaged with between plays (figure)",
                "Reliable after Holm (adjusted p)",
            ]
        )
        w.writerow([rm.sc.NAMES[self.MODEL], "C", figure_text, f"{verdict} (p = 0.010)"])
        fh.close()
        return fh.name

    def test_matching_rows_pass(self):
        tt.check_against_committed(self.rows(), self.write_csv("0.50", "yes"))

    def test_a_changed_figure_or_verdict_stops_it(self):
        with self.assertRaises(ValueError):
            tt.check_against_committed(self.rows(), self.write_csv("0.51", "yes"))
        with self.assertRaises(ValueError):
            tt.check_against_committed(self.rows(q=0.03), self.write_csv("0.50", "yes"))

    def test_the_committed_table_4_csv_has_35_rows(self):
        with open(tt.TABLE4_CSV, encoding="utf-8") as fh:
            self.assertEqual(len(list(csv.DictReader(fh))), 35)


@unittest.skipUnless(HAVE_NUMPY, "needs numpy")
class FigureTests(unittest.TestCase):
    """The figures recompute from the committed choices file."""

    def test_plain_means_on_the_200_repeat_ml_baseline_scores(self):
        """0.09 with system B's inputs and 0.08 with C's, as results/ml_baseline_scores.md."""
        for system, expected in (("B", 0.09), ("C", 0.08)):
            vals = values_from_file(system)
            self.assertEqual(round(tt.plain_mean(vals, "c"), 2), expected)

    def test_the_trees_figures_recompute_from_the_file(self):
        """Re-averaged with the between plays: 0.07 (0.04 to 0.11) with system B's inputs and
        0.09 (0.05 to 0.14) with C's; over close and clear alone, 0.09 (0.06 to 0.13) and
        0.11 (0.06 to 0.16). Both whole ranges lie under 1.0, and no redraw is dropped."""
        _, info = rm.load_info()
        counts = rm.real_counts()
        expected = {
            "B": {"six": [0.07, 0.04, 0.11], "cc": [0.09, 0.06, 0.13], "between": 0.07},
            "C": {"six": [0.09, 0.05, 0.14], "cc": [0.11, 0.06, 0.16], "between": 0.09},
        }
        for system, want in expected.items():
            vals = values_from_file(system)
            figs = tt.figures(vals, info, counts)
            for part in ("six", "cc"):
                self.assertEqual([round(x, 2) for x in figs[part][:3]], want[part])
                self.assertEqual(figs[part][4], 0)
            self.assertEqual(tt.under(figs["six"]), "yes")
            self.assertEqual(round(tt.plain_mean(vals, "b"), 2), want["between"])

    def test_the_report_holds_the_file_figures(self):
        text = tt.OUT_MD.read_text(encoding="utf-8")
        for figure in ("0.07 (0.04 to 0.11)", "0.09 (0.05 to 0.14)", "0.22 (0.13 to 0.32)"):
            self.assertIn(figure, text)
        self.assertIn("Table 4's count keeps its 34 model+systems", text)
        # holm_check: with the trees' two rows, Holm would count 36 (34 + 2; System H left the
        # count in study log entry 64), and no verdict changes.
        self.assertIn("Holm would count 36 tests", text)
        self.assertIn("of Table 4's 34 verdicts none would change", text)

    def test_system_h_keeps_its_table_4_figure(self):
        """The comparison row: 0.22 (0.13 to 0.32), the System H row of Table 4."""
        _, info = rm.load_info()
        fig = tt.figures(rm.system_h_values(), info, rm.real_counts())["six"]
        self.assertEqual(
            [round(x, 2) for x in fig[:3]], [0.22, 0.13, 0.32]
        )


if __name__ == "__main__":
    unittest.main()
