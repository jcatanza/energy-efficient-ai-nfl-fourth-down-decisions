"""
Offline tests for figures/make_figures_equal_weights.py: Figures 4 and 5 drawn from the paper's
equal-weight figures (study log entry 74).

They check the data behind the two figures, not the pictures: every point is its row of
results/equal_weights_scores.csv, the benchmark line is the heuristic-rules program's row, and
the printed words use the paper's labels.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import csv
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
SCORES = STUDY / "results" / "equal_weights_scores.csv"
sys.path.insert(0, str(STUDY / "figures"))
sys.path.insert(0, str(STUDY / "real_mix"))

try:
    import numpy  # noqa: F401

    import make_figures_equal_weights as fe

    HAVE_NUMPY = True
except ImportError:
    HAVE_NUMPY = False


@unittest.skipUnless(HAVE_NUMPY, "numpy is needed by the figure modules")
class FigureDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.figs, cls.h_fig = fe.equal_weight_figures()
        with SCORES.open(encoding="utf-8", newline="") as f:
            cls.rows = list(csv.DictReader(f))

    def test_every_point_is_its_csv_row(self):
        by_key = {(r["model"], r["condition"]): r for r in self.rows if r["section"] == "reliability"}
        large = set(fe.t4.models_of("large"))
        self.assertEqual(len(self.figs), 24)  # twelve models, two prompts each
        for (m, cond), (fig, orders) in self.figs.items():
            label = {"none": "Condition A", "components": "Condition B"}[cond]
            if m in large:
                label = {"none": "Large Models Baseline 1",
                         "components": "Large Models Baseline 2"}[cond]
            r = by_key[(fe.sc.NAMES[m], label)]
            self.assertEqual(fig, (float(r["figure_pp"]), float(r["ci95_low_pp"]),
                                   float(r["ci95_high_pp"])))
            self.assertEqual(orders, "usual" if m in large else "every order")

    def test_the_benchmark_line_is_the_heuristic_rules_program(self):
        r = next(r for r in self.rows if r["model"] == fe.BENCHMARK)
        self.assertEqual(self.h_fig[0], float(r["figure_pp"]))
        self.assertEqual(f"{self.h_fig[0]:.2f}", "0.24")


class FigureTextTests(unittest.TestCase):
    def test_the_words_use_the_paper_labels(self):
        import ast

        tree = ast.parse((STUDY / "figures" / "make_figures_equal_weights.py").read_text("utf-8"))
        node = next(
            n for n in tree.body
            if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "TEXT" for t in n.targets)
        )
        texts = [c.value for c in ast.walk(node) if isinstance(c, ast.Constant)
                 and isinstance(c.value, str)]
        self.assertTrue(any("Condition A" in t for t in texts))
        for t in texts:
            self.assertIsNone(re.search(r"\b(Table|Figure) \d", t), t)
            self.assertIsNone(re.search(r"\b[Ss]ystems? [A-H]\b", t), t)


if __name__ == "__main__":
    unittest.main()
