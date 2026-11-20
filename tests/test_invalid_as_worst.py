"""
Offline tests for checkpoint7/nfl-fourth-down/real_mix/invalid_as_worst.py, which rebuilds
Table 4 with each invalid reply counted as its play's worst action. Nothing here rebuilds
Table 4; the tests check the scoring of one play and the committed page.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import csv
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "real_mix"))

import invalid_as_worst as iw  # noqa: E402
import score_real_mix as rm  # noqa: E402

TABLES = STUDY / "results" / "tables"
PAGE_CSV = TABLES / "invalid_as_worst_the_rows.csv"
TABLE4_CSV = TABLES / "score_real_mix_the_reliability_test_that_counts.csv"
MODEL = "mistralai/ministral-8b-2512"


def read_csv(path):
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


class AsWorstTests(unittest.TestCase):
    """One play offers a try (0 given up), a field goal (1.8) and a punt (4.0)."""

    def play(self, outcome, chosen=None, deficit=None):
        return {
            "model_id": MODEL,
            "condition": "C",
            "case_id": "c01",
            "outcome": outcome,
            "chosen": chosen,
            "deficit_pp": deficit,
            "worst_pp": 4.0,
            "match": chosen == "go",
        }

    def test_a_valid_reply_keeps_its_score(self):
        valid = self.play("ok", "fg", 1.8)
        self.assertIs(iw.as_worst([valid])[0], valid)

    def test_an_invalid_reply_scores_the_punts_figure(self):
        for kind in ("empty", "not_json"):
            out = iw.as_worst([self.play(kind)])[0]
            self.assertEqual(out["outcome"], "ok")
            self.assertEqual(out["deficit_pp"], 4.0)
            self.assertIsNone(out["chosen"])
            self.assertFalse(out["match"])
            self.assertEqual((out["model_id"], out["case_id"]), (MODEL, "c01"))

    def test_a_call_error_stops_the_check(self):
        with self.assertRaises(ValueError):
            iw.as_worst([self.play("ok", "fg", 1.8), self.play("call_error")])

    def test_the_input_rows_are_not_changed(self):
        rows = [self.play("empty")]
        iw.as_worst(rows)
        self.assertEqual(rows[0]["outcome"], "empty")
        self.assertIsNone(rows[0]["deficit_pp"])


class HelperTests(unittest.TestCase):
    def test_the_verdict_needs_a_value_under_the_level(self):
        alpha = rm.sc.RELIABLE_ALPHA
        self.assertEqual(iw.verdict(alpha / 2), "yes")
        self.assertEqual(iw.verdict(alpha), "no")

    def test_compare_stops_when_the_rows_differ(self):
        fig = (0.5, 0.4, 0.6, 0.0, 0)
        before = [(MODEL, "C", "every order", fig, 0.01)]
        self.assertEqual(len(iw.compare(before, before)), 1)
        with self.assertRaises(ValueError):
            iw.compare(before, [(MODEL, "D", "every order", fig, 0.01)])

    def test_replies_behind_counts_the_pool_of_the_row(self):
        def reply(cond, outcome):
            return {"model_id": MODEL, "condition": cond, "outcome": outcome}

        rows_200 = [reply("C", "ok"), reply("C", "empty"), reply("D", "ok")]
        between = {"usual": [reply("C", "ok")]}
        both_orders = {"usual": rows_200 + between["usual"], "reversed": [reply("C", "not_json")]}
        self.assertEqual(
            iw.replies_behind(MODEL, "C", "usual order only", rows_200, between, both_orders),
            Counter({"ok": 2, "empty": 1}),
        )
        self.assertEqual(
            iw.replies_behind(MODEL, "C", "every order", rows_200, between, both_orders),
            Counter({"ok": 2, "empty": 1, "not_json": 1}),
        )

    def test_the_report_says_when_no_verdict_changes(self):
        fig = (0.5, 0.4, 0.6, 0.0, 0)
        row = (MODEL, "C", "every order", fig, 0.01)
        text = iw.report([(row, row)], {(MODEL, "C"): Counter({"ok": 9, "empty": 1})})
        self.assertIn("No verdict changes.", text)
        self.assertIn("9 of 10 (90.0%)", text)
        self.assertIn("by kind: empty 1.", text)


class CommittedPageTests(unittest.TestCase):
    """The committed page holds Table 4's 35 rows; one verdict changes."""

    def test_the_page_holds_table_4_as_it_stands(self):
        page, table4 = read_csv(PAGE_CSV), read_csv(TABLE4_CSV)
        self.assertEqual(len(page), 35)
        self.assertEqual(
            [
                (r["Model"], r["System"], r["Table 4 as it stands (figure)"],
                 r["Reliable after Holm, as it stands"])
                for r in page
            ],
            [
                (r["Model"], r["System"], r["Re-averaged with between plays (figure)"],
                 r["Reliable after Holm (adjusted p)"].split()[0])
                for r in table4
            ],
        )

    def test_one_verdict_changes_and_it_is_qwen35_reasoning_on_in_b(self):
        changed = [
            r
            for r in read_csv(PAGE_CSV)
            if r["Reliable after Holm, as it stands"]
            != r["Reliable after Holm, invalid as worst"]
        ]
        self.assertEqual(len(changed), 1)
        row = changed[0]
        self.assertEqual((row["Model"], row["System"]), ("Qwen3.5-9B, reasoning on", "B"))
        self.assertEqual(row["Valid replies"], "2,081 of 2,256 (92.2%)")
        self.assertEqual(
            (row["Table 4 as it stands (figure)"],
             row["Invalid replies as the worst action (figure)"]),
            ("0.73", "1.11"),
        )

    def test_no_committed_figure_falls(self):
        """A fact of these data, not a rule: a play whose every reply was invalid joins the
        average at its worst action's figure, which can lie under the model's mean. It guards
        against scoring an invalid reply at the best action by mistake."""
        for r in read_csv(PAGE_CSV):
            self.assertGreaterEqual(
                float(r["Invalid replies as the worst action (figure)"]),
                float(r["Table 4 as it stands (figure)"]),
                r["Model"],
            )

    def test_system_h_is_unchanged(self):
        row = next(r for r in read_csv(PAGE_CSV) if r["Model"] == "System H")
        self.assertEqual(row["Valid replies"], "-")
        for part in ("figure", "range low", "range high"):
            self.assertEqual(
                row[f"Table 4 as it stands ({part})"],
                row[f"Invalid replies as the worst action ({part})"],
            )

    def test_the_page_counts_559_invalid_replies(self):
        text = iw.OUT_MD.read_text(encoding="utf-8")
        self.assertIn("by kind: empty 254, not_json 305.", text)
        self.assertIn("One verdict changes: Qwen3.5-9B, reasoning on (system B).", text)


if __name__ == "__main__":
    unittest.main()
