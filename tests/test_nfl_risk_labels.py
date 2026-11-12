"""
Offline tests for checkpoint7/nfl-fourth-down/risk_labels/risk_label_tables.py. No model call is
made, and nothing here needs pandas or the NFL data folder.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import json
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "risk_labels"))

import risk_label_tables as rl  # noqa: E402

CASES = json.loads((STUDY / "cases_200" / "cases.json").read_text())["cases"]


def case(case_id):
    return next(c for c in CASES if c["case_id"] == case_id)


class TestRiskLevel(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(rl.risk_level(100), "low")
        self.assertEqual(rl.risk_level(67), "low")
        self.assertEqual(rl.risk_level(66), "medium")
        self.assertEqual(rl.risk_level(34), "medium")
        self.assertEqual(rl.risk_level(33), "high")
        self.assertEqual(rl.risk_level(0), "high")

    def test_example_plays(self):
        self.assertEqual(
            rl.prompt_chances(case("c01")["prompts"]["components"]), (31, 77)
        )
        self.assertEqual(
            rl.prompt_chances(case("c05")["prompts"]["components"]), (57, 80)
        )
        self.assertEqual([rl.risk_level(p) for p in (31, 77)], ["high", "low"])
        self.assertEqual([rl.risk_level(p) for p in (57, 80)], ["medium", "low"])

    def test_prompt_without_chances_fails(self):
        with self.assertRaises(ValueError):
            rl.prompt_chances(case("c01")["prompts"]["none"])


class TestBands(unittest.TestCase):
    def test_band_of(self):
        self.assertEqual(rl.band_of(1, rl.FIELD_BANDS), (1, 10))
        self.assertEqual(rl.band_of(10, rl.FIELD_BANDS), (1, 10))
        self.assertEqual(rl.band_of(11, rl.FIELD_BANDS), (11, 20))
        self.assertEqual(rl.band_of(99, rl.FIELD_BANDS), (51, 99))
        self.assertEqual(rl.band_of(2, rl.TOGO_BANDS), (2, 3))
        self.assertIsNone(rl.band_of(0, rl.TOGO_BANDS))

    def test_bands_cover_every_yard_once(self):
        for bands in (rl.FIELD_BANDS, rl.DRIVE_BANDS):
            for y in range(1, 100):
                self.assertEqual(sum(lo <= y <= hi for lo, hi in bands), 1, (bands, y))

    def test_labels(self):
        self.assertEqual(rl.band_label((1, 1)), "1")
        self.assertEqual(rl.band_label((2, 3)), "2–3")
        self.assertEqual(rl.band_label((51, 99)), "51 or more")

    def test_means_by_band_reads_two_columns_in_one_pass(self):
        rows = [{"y": 5, "a": 1.0, "b": 0.0}, {"y": 6, "a": 0.0, "b": 0.0}]
        got = rl.means_by_band(rows, "y", ("a", "b"), [(1, 10)])
        self.assertEqual(got, [((1, 10), 2, {"a": 0.5, "b": 0.0})])
        self.assertEqual(rl.column(got, "a"), [((1, 10), 2, 0.5)])
        with self.assertRaises(TypeError):
            rl.means_by_band(rows, "y", "a", [(1, 10)])

    def test_average_by_band(self):
        rows = [{"y": 5, "v": 10.0}, {"y": 7, "v": 20.0}, {"y": 15, "v": 40.0}]
        got = rl.average_by_band(rows, "y", "v", [(1, 10), (11, 20), (21, 30)])
        self.assertEqual(got[0], ((1, 10), 2, 15.0))
        self.assertEqual(got[1], ((11, 20), 1, 40.0))
        self.assertEqual(got[2][1], 0)
        self.assertTrue(math.isnan(got[2][2]))


class TestTryExample(unittest.TestCase):
    def test_the_note_example(self):
        ex = rl.try_example(0.52, 0.83, 0.42)
        self.assertEqual(ex["fail"], 0.48)
        self.assertEqual(ex["near"], {"gain": 0.43, "cost": 0.20})
        self.assertEqual(ex["far"], {"gain": 0.22, "cost": 0.40})


class TestBuild(unittest.TestCase):
    def test_empty_band_stops_the_build(self):
        train = [
            {
                "yardline_100": 5,
                "ydstogo": 1,
                "fg_make_pct": 99.0,
                "first_down_pct": 70.0,
            }
        ]
        drives = [{"yardline_100": 5, "touchdown": 1.0, "any_score": 1.0}]
        with self.assertRaisesRegex(ValueError, "no plays in band"):
            rl.build(train, drives, CASES)

    def test_committed_tables_show_the_example_plays(self):
        text = (STUDY / "results" / "risk_label_tables.md").read_text()
        self.assertIn(
            "written by `risk_labels/risk_label_tables.py`".lower(), text.lower()
        )
        self.assertIn(
            "| c01 | 4th and 9 | opponent's 28-yard line | 31%, high risk | 77%, low risk |",
            text,
        )
        self.assertIn(
            "| c05 | 4th and 2 | opponent's 25-yard line | 57%, medium risk | 80%, low risk |",
            text,
        )
        self.assertIn("| 0.52 × 0.83 = 0.43 | 0.52 × 0.42 = 0.22 |", text)

    def test_committed_tables_have_one_row_per_band(self):
        """Tables 1 to 4 must match the band lists, so a change to the bands that is not
        followed by a rerun of the script fails here."""
        text = (STUDY / "results" / "risk_label_tables.md").read_text()
        sections = text.split("\n## ")[1:5]
        expected = [rl.FIELD_BANDS, rl.TOGO_BANDS, rl.FIELD_BANDS, rl.DRIVE_BANDS]
        self.assertEqual(len(sections), 4)
        for section, bands in zip(sections, expected):
            rows = [
                line
                for line in section.splitlines()
                if line.startswith("| ") and not line.startswith("| Yards")
            ]
            self.assertEqual(
                [r.split(" | ")[0][2:] for r in rows],
                [rl.band_label(b) for b in bands],
                section.splitlines()[0],
            )


if __name__ == "__main__":
    unittest.main()
