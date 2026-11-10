"""
Offline tests for checkpoint7/nfl-fourth-down/facts/: the facts check and its scorer. No model
call is made.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import csv
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
FACTS_DIR = ROOT / "checkpoint7" / "nfl-fourth-down" / "facts"
sys.path.insert(0, str(FACTS_DIR))

import facts_check as fc  # noqa: E402
import score_facts as sf  # noqa: E402


def prompt(
    quarter=1,
    time="6:13",
    dist=9,
    field="opponent's 28-yard line",
    score="your team trails by 7 points",
):
    return (
        "The game situation:\n"
        f"- Quarter: {quarter}\n"
        f"- Time left in the quarter: {time}\n"
        f"- Down and distance: 4th and {dist}\n"
        f"- Field position: {field}\n"
        f"- Score: {score}\n"
    )


def found(reason, **kw):
    """(text, match) for each fact the program finds."""
    facts, _ = fc.check_reason(reason, prompt(**kw))
    return [(f["text"], f["match"]) for f in facts]


class PlayFactsTests(unittest.TestCase):
    def test_reads_the_five_facts(self):
        t = fc.play_facts(prompt())
        self.assertEqual(t["quarter"], 1)
        self.assertEqual(t["time"], "6:13")
        self.assertEqual(t["down and distance"], 9)
        self.assertEqual(t["field position"], ("opp", 28))
        self.assertEqual(t["score"], ("trail", 7))

    def test_reads_own_side_midfield_lead_and_tie(self):
        self.assertEqual(
            fc.play_facts(prompt(field="own 14-yard line"))["field position"],
            ("own", 14),
        )
        self.assertEqual(
            fc.play_facts(prompt(field="50-yard line"))["field position"], ("mid", 50)
        )
        self.assertEqual(
            fc.play_facts(prompt(score="your team leads by 1 point"))["score"],
            ("lead", 1),
        )
        self.assertEqual(fc.play_facts(prompt(score="tied"))["score"], ("tied", 0))

    def test_stops_when_a_fact_is_missing(self):
        with self.assertRaises(ValueError):
            fc.play_facts("- Quarter: 1\n")


class StatedFactsTests(unittest.TestCase):
    def test_flags_a_wrong_score_and_field_position(self):
        self.assertEqual(
            found(
                "Since we're down 14 points and we're on the opponent's 43-yard line, go."
            ),
            [("down 14 points", False), ("opponent's 43-yard line", False)],
        )

    def test_accepts_true_facts(self):
        self.assertEqual(
            found("We trail by 7 on the opponent's 28-yard line on 4th and 9 in the 1st quarter."),
            [("trail by 7", True), ("opponent's 28-yard line", True), ("4th and 9", True),
             ("1st quarter", True)],
        )  # fmt: skip

    def test_skips_a_later_moment(self):
        self.assertEqual(found("A punt would put them on their own 6-yard line."), [])
        self.assertEqual(found("A field goal gives us a 3-point lead."), [])
        self.assertEqual(found("We need a touchdown to tie the game."), [])

    def test_a_fourth_down_is_never_skipped(self):
        self.assertEqual(
            found("We should try converting the 4th and 9."), [("4th and 9", True)]
        )

    def test_point_values_without_a_direction_word_are_not_the_score(self):
        self.assertEqual(found("A field goal is worth 3 points."), [])

    def test_their_own_takes_its_side_from_the_subject(self):
        self.assertEqual(
            found("The team is at their own 37-yard line.", field="own 37-yard line"),
            [("their own 37-yard line", True)],
        )
        self.assertEqual(
            found(
                "The opponent is on their own 42-yard line.",
                field="opponent's 42-yard line",
            ),
            [("their own 42-yard line", True)],
        )

    def test_another_down_is_wrong_unless_past_or_future(self):
        self.assertEqual(
            found("We're 3rd and 1, so it is short."), [("3rd and 1", False)]
        )
        self.assertEqual(found("A first down would set up a 2nd and 1."), [])
        self.assertEqual(found("We've already had a third-and-1."), [])
        # Only the down is skipped in a past clause; "the team was trailing by 7" is the play.
        self.assertEqual(
            found("The team was trailing by 7."), [("trailing by 7", True)]
        )

    def test_a_score_without_direction_is_compared_by_size(self):
        self.assertEqual(
            found("The score is only by 7 points."),
            [("score is only by 7 points", True)],
        )
        self.assertEqual(
            found("The score is only by 3 points."),
            [("score is only by 3 points", False)],
        )

    def test_points_required_to_tie_means_trailing_by_that_many(self):
        self.assertEqual(
            found("That is more than the 2 points required to tie the game."),
            [("2 points required to tie", False)],
        )
        self.assertEqual(
            found("We have the 7 points needed to tie the game."),
            [("7 points needed to tie", True)],
        )

    def test_points_separating_is_compared_by_size(self):
        self.assertEqual(
            found("With only 7 points separating the teams, kick."),
            [("7 points separating", True)],
        )
        self.assertEqual(
            found("The teams are separated by just 6 points."),
            [("separated by just 6 points", False)],
        )

    def test_within_is_not_read_as_an_exact_score(self):
        self.assertEqual(found("The game is within 3 points."), [])

    def test_a_side_free_yard_line_is_compared_by_number(self):
        self.assertEqual(
            found("We are at the 28-yard line."), [("the 28-yard line", True)]
        )
        self.assertEqual(
            found("We are at the 30-yard line."), [("the 30-yard line", False)]
        )

    def test_check_reason_counts_wrong_facts(self):
        _, n = fc.check_reason(
            "Down 14 points, on the opponent's 28-yard line.", prompt()
        )
        self.assertEqual(n, 1)


def row(
    case="c01",
    model="m/a",
    reason="Down 14 points.",
    n_facts=1,
    n_wrong=1,
    seed=1,
    **kw,
):
    p = prompt(**kw)
    facts, _ = fc.check_reason(reason, p)
    return {
        "model_id": model, "case_id": case, "condition": "none", "seed": seed,
        "n_facts": len(facts) if n_facts is None else n_facts, "n_wrong": n_wrong,
        "facts": facts, "repeated": False, "given_up_pp": 0.0, "rationale": reason, "prompt": p,
    }  # fmt: skip


class ScoreFactsTests(unittest.TestCase):
    def test_wilson_interval(self):
        lo, hi = sf.wilson(41, 50)
        self.assertAlmostEqual(lo, 0.692, places=3)
        self.assertAlmostEqual(hi, 0.902, places=3)
        self.assertIsNone(sf.wilson(0, 0))

    def test_stratum(self):
        self.assertEqual(sf.stratum(row(n_facts=0, n_wrong=0)), "none")
        self.assertEqual(sf.stratum(row(n_wrong=0)), "right")
        self.assertEqual(sf.stratum(row()), "wrong")

    def test_draw_sheet_takes_20_20_10_and_is_repeatable(self):
        rows = []
        for i in range(30):
            rows.append(row(case=f"w{i}"))
            rows.append(row(case=f"r{i}", n_wrong=0))
            rows.append(row(case=f"n{i}", n_facts=0, n_wrong=0))
        a, b = sf.draw_sheet(rows), sf.draw_sheet(list(reversed(rows)))
        self.assertEqual([r["case_id"] for r in a], [r["case_id"] for r in b])
        self.assertEqual(sorted(sf.stratum(r) for r in a).count("wrong"), 20)
        self.assertEqual(sorted(sf.stratum(r) for r in a).count("none"), 10)

    def test_draw_sheet_leaves_out_excluded_reasons_and_uses_its_salt(self):
        rows = []
        for i in range(40):
            rows.append(row(case=f"w{i}", reason=f"Down {i + 10} points."))
            rows.append(row(case=f"r{i}", n_wrong=0, reason=f"Trail by {i}."))
            rows.append(row(case=f"n{i}", n_facts=0, n_wrong=0, reason=f"Punt {i}."))
        first = sf.draw_sheet(rows)
        seen = {(sf.play_text(r["prompt"]), r["rationale"].strip()) for r in first}
        second = sf.draw_sheet(rows, salt="facts2", exclude=seen)
        self.assertFalse(
            seen & {(sf.play_text(r["prompt"]), r["rationale"].strip()) for r in second}
        )
        self.assertEqual(len(second), 50)

    def test_draw_sheet_stops_when_a_group_is_short(self):
        with self.assertRaises(ValueError):
            sf.draw_sheet([row()])

    def test_play_text(self):
        self.assertEqual(
            sf.play_text(prompt()),
            "Quarter 1, 6:13 left, 4th and 9, opponent's 28-yard line, your team trails by 7",
        )
        self.assertIn("score tied", sf.play_text(prompt(score="tied")))

    def test_findings_text(self):
        self.assertIn("WRONG: the play is trails by 7", sf.findings_text(row()))
        self.assertIn("no fact", sf.findings_text(row(reason="Punt.", n_facts=None)))

    def _sheet(self, rows, labels):
        d = tempfile.mkdtemp()
        path = Path(d) / "sheet.csv"
        sf.write_sheet(rows, path)
        with path.open(encoding="utf-8", newline="") as f:
            out = list(csv.DictReader(f))
        for r, lab in zip(out, labels):
            r["your_label"] = lab
        with path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, list(out[0]))
            w.writeheader()
            w.writerows(out)
        return path

    def test_write_sheet_refuses_to_overwrite(self):
        path = self._sheet([row()], ["right"])
        with self.assertRaises(FileExistsError):
            sf.write_sheet([row()], path)

    def test_read_sheet_needs_50_rows_and_two_labels(self):
        rows = [row(case=f"c{i:02d}") for i in range(50)]
        self.assertIsNone(sf.read_sheet(self._sheet(rows, [""] + ["right"] * 49)))
        with self.assertRaises(ValueError):
            sf.read_sheet(self._sheet(rows, ["maybe"] + ["right"] * 49))
        with self.assertRaises(ValueError):
            sf.read_sheet(self._sheet(rows[:49], ["right"] * 49))
        self.assertEqual(len(sf.read_sheet(self._sheet(rows, ["right"] * 50))), 50)

    @mock.patch.object(sf, "CORRECTED", {})
    def test_label_check_pairs_by_play_and_reason_and_marks_changes(self):
        rows = [
            row(case=f"c{i:02d}", reason=f"Down {i} points.", dist=i % 9 + 1)
            for i in range(50)
        ]
        sheet = sf.read_sheet(self._sheet(rows, ["wrong"] * 50))
        sheet["F01"]["findings"] = "an older finding"
        check = {c["label_id"]: c for c in sf.label_check(list(reversed(rows)), sheet)}
        self.assertTrue(check["F01"]["changed"])
        self.assertFalse(check["F02"]["changed"])
        self.assertEqual(check["F01"]["hand"], "wrong")

    @mock.patch.object(sf, "CORRECTED", {})
    def test_label_check_stops_on_an_unpaired_row(self):
        rows = [row(case=f"c{i:02d}", reason=f"Down {i} points.") for i in range(50)]
        sheet = sf.read_sheet(self._sheet(rows, ["right"] * 50))
        sheet["F01"]["reason"] = "A reason no reply gave."
        with self.assertRaises(ValueError):
            sf.label_check(rows, sheet)

    def test_label_check_stops_when_a_correction_names_another_reply(self):
        rows = [row(case=f"c{i:02d}", reason=f"Down {i} points.") for i in range(50)]
        sheet = sf.read_sheet(self._sheet(rows, ["right"] * 50))
        with mock.patch.object(sf, "CORRECTED", {"F19": "Given the low chance"}):
            with self.assertRaises(ValueError):
                sf.label_check(rows, sheet)

    def test_report_states_the_check_and_the_limits(self):
        check = [{"label_id": f"F{i:02d}", "stratum": "right", "hand": "right", "changed": i == 1}
                 for i in range(1, 51)]  # fmt: skip
        text = sf.report([row()], check)
        self.assertIn("right on 50 of 50", text)
        self.assertIn("passes the check", text)
        self.assertIn("findings now differ on 1 row (F01)", text)
        self.assertIn("## What the program cannot check", text)
        self.assertIn("not filled in yet", sf.report([row()], None))

    def test_pc(self):
        self.assertEqual(sf.pc(0.004), "under 1%")
        self.assertEqual(sf.pc(0.0), "0%")
        self.assertEqual(sf.pc(None), "-")

    def test_build_page_uses_its_own_storage_and_file_name(self):
        rows = [row(case=f"c{i:02d}") for i in range(50)]
        page = sf.build_page(self._sheet(rows, [""] * 50))
        self.assertIn("thea-facts-check-labels-v1", page)
        self.assertIn("nfl_facts_check_labels_filled.csv", page)
        self.assertIn("Is the program right about the facts", page)
        self.assertIn("The program is wrong", page)

    def test_sheet_2_page_has_its_own_storage_file_name_and_rule(self):
        rows = [row(case=f"c{i:02d}") for i in range(50)]
        path = self._sheet(rows, [""] * 50)
        with mock.patch.object(sf, "SHEET2", path):
            page = sf.build_page(path)
        self.assertIn("thea-facts-check-labels-2", page)
        self.assertIn("nfl_facts_check_labels_2_filled.csv", page)
        self.assertIn("statements that give a value", page)

    def test_report_shows_sheet_2_when_labeled(self):
        check2 = [{"label_id": f"F{i:02d}", "stratum": "none", "hand": "right", "changed": False}
                  for i in range(1, 51)]  # fmt: skip
        text = sf.report([row()], None, check2)
        self.assertIn("## Check against the hand labels, sheet 2", text)
        self.assertIn("right on 50 of 50", text)

    def test_a_sheet_without_a_label_column_is_refused(self):
        import make_label_page as mlp

        path = Path(tempfile.mkdtemp()) / "s.csv"
        path.write_text(
            "label_id,options,reason\nF01,right / wrong,Punt.\n", encoding="utf-8"
        )
        with self.assertRaises(ValueError):
            mlp.read_rows(path)


if __name__ == "__main__":
    unittest.main()
