"""
Tests for exec_summary/build_at_a_glance.py, which writes results/at_a_glance.md, the study's
results on one page. The first class checks every figure on the committed page against the
published score files; it reads only text, so it needs no data libraries.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import importlib.util
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
RESULTS = STUDY / "results"
PAGE = RESULTS / "at_a_glance.md"
NIMBLE_NAMES = {
    "Nimble (Bespoke-Nimble-9B)": "Nimble (Bespoke-Nimble-9B)",
    "Qwen3.5-9B, scoring the actions without Nimble": "Qwen3.5-9B, adapter off",
}


def table_after(text, heading):
    """The rows of the first Markdown table after a heading, as lists of cells."""
    lines = text.split(heading, 1)[1].splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("|"))
    rows = []
    for line in lines[start + 2 :]:
        if not line.startswith("|"):
            break
        rows.append([c.strip() for c in line.strip("|").split("|")])
    return rows


def first_number(cell):
    return re.match(r"-?\d+\.\d+", cell.strip("*")).group(0)


def range_top(cell):
    return float(re.search(r"to (-?\d+\.\d+)\)", cell).group(1))


class PageMatchesPublishedFilesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = PAGE.read_text(encoding="utf-8")
        cls.models = table_after(cls.page, "## Table 1.")
        cls.choosers = {r[0]: r for r in table_after(cls.page, "## Table 2.")}
        scores = (RESULTS / "scores_200.md").read_text(encoding="utf-8")
        cls.each = {(r[0], r[1]): r for r in table_after(scores, "## Each model")}
        cls.cost = {r[0]: r for r in table_after(scores, "## Cost and time per call")}
        cls.rules_200 = {r[0]: r for r in table_after(scores, "## Rules that need")}
        nimble = (RESULTS / "nimble_scores.md").read_text(encoding="utf-8")
        cls.nimble = {(r[0], r[1]): r for r in table_after(nimble, "## Table 1.")}
        rules = (RESULTS / "rules_2026_score.md").read_text(encoding="utf-8")
        cls.rules_2026 = {
            r[1]: r
            for r in table_after(rules, "## Table 1.")
            if r[0] == "The 200 test plays"
        }

    def test_every_language_model_figure_and_bold_matches(self):
        letters = {"B": ("B", "E"), "C": ("C", "F"), "D": ("D",)}
        self.assertEqual(len(self.models), 16)
        for name, _kind, b, c, d, secs, cost in self.models:
            for col, cell in zip("BCD", (b, c, d)):
                if name in NIMBLE_NAMES:
                    src = self.nimble[(NIMBLE_NAMES[name], col)][3]
                else:
                    found = [self.each.get((name, s)) for s in letters[col]]
                    found = [f for f in found if f]
                    if not found:
                        self.assertEqual(cell, "not run", (name, col))
                        continue
                    src = found[0][3]
                self.assertEqual(first_number(cell), first_number(src), (name, col))
                self.assertEqual(
                    cell.startswith("**"), range_top(src) < 1.0, (name, col)
                )
            if name not in NIMBLE_NAMES:
                published = self.cost[name]
                self.assertEqual(secs, published[2], name)
                expected = (
                    "Colab, no bill"
                    if published[1].startswith("no bill")
                    else published[1].split(" ")[0]
                )
                self.assertEqual(cost, expected, name)

    def test_every_chooser_matches(self):
        pairs = {
            "Always try for a first down": "Always try for a first down",
            "A random choice among the offered actions, on average": (
                "Random pick among the offered actions"
            ),
            "The coaches' actual choices": (
                "Coach's real choice (plays where it was an offered action)"
            ),
            "Gradient-boosted trees trained on 2025, game situation only": (
                "Gradient-boosted trees, B inputs (ml_baseline)"
            ),
        }
        for mine, theirs in pairs.items():
            row, src = self.choosers[mine], self.rules_200[theirs]
            self.assertEqual(row[1], first_number(src[1]), mine)
            self.assertEqual(row[2], src[2], mine)
        rules = self.choosers["Heuristics extracted from nfl4th"]
        self.assertEqual(
            rules[1], first_number(self.rules_2026["The approved rules"][3])
        )
        fixed = next(
            k for k in self.rules_2026 if k.startswith("Try only on 4th and 1")
        )
        fixed_row = next(
            v for k, v in self.choosers.items() if k.startswith("Simplest heuristics")
        )
        self.assertEqual(fixed_row[1], first_number(self.rules_2026[fixed][3]))

    def test_llama_3_2_1b_is_not_on_the_page_except_in_the_note(self):
        self.assertNotIn("Llama 3.2 1B |", self.page)
        self.assertEqual(self.page.count("Llama 3.2 1B"), 1)


@unittest.skipUnless(importlib.util.find_spec("numpy"), "needs numpy")
class RebuildTest(unittest.TestCase):
    def test_the_committed_page_is_what_the_script_writes(self):
        sys.path.insert(0, str(STUDY / "exec_summary"))
        import build_at_a_glance as ag

        self.assertEqual(ag.build(), PAGE.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
