"""
Offline tests for figures/make_figures_table4.py: Figures 4 and 5 drawn from Table 4.

The tests check the data behind the two figures, not the pictures: every point is its Table 4
row, the right models appear in each figure, and each cost comes from billed calls.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "figures"))
sys.path.insert(0, str(STUDY / "real_mix"))

try:
    import numpy  # noqa: F401

    import make_figures_table4 as ft

    HAVE_NUMPY = True
except ImportError:
    HAVE_NUMPY = False

TABLE4_CSV = (
    STUDY / "results" / "tables" / "score_real_mix_the_reliability_test_that_counts.csv"
)
QWEN_25 = "qwen/qwen-2.5-7b-instruct"


@unittest.skipUnless(HAVE_NUMPY, "numpy is needed for Table 4's redraws")
class FigureDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.figs, cls.h_fig = ft.table4()
        cls.records = ft.raw_records()
        cls.usage = ft.costs(cls.figs, cls.records)

    def test_every_point_is_its_table_4_row(self):
        with open(TABLE4_CSV, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        col = "Re-averaged with between plays"
        by_name = {(r["Model"], r["System"]): r for r in rows}
        self.assertEqual(len(self.figs), len(rows) - 1)  # every row but System H's
        for (m, cond), (fig, orders) in self.figs.items():
            group = next(g for g in ft.sc.LISTED if m in ft.sc.LISTED[g])
            row = by_name[(ft.sc.NAMES[m], ft.sc.SYSTEM[group][cond])]
            self.assertEqual(orders, row["Orders asked"], m)
            for i, part in enumerate(("figure", "range low", "range high")):
                self.assertEqual(f"{fig[i]:.2f}", row[f"{col} ({part})"], (m, cond))
        h = by_name[("System H", "H")]
        self.assertEqual(f"{self.h_fig[0]:.2f}", h[f"{col} (figure)"])

    def test_figure_4_shows_all_twelve_models(self):
        order = ft.size_order()
        models = [m for _, m in order]
        self.assertEqual(len(models), 12)
        self.assertEqual(set(models), {m for m, _ in self.figs})
        for m in models:
            for cond in ft.CONDS:
                self.assertIn((m, cond), self.figs, m)
        # Qwen3.5-9B with its reasoning off sits with the models that do not reason.
        self.assertIn(("small", ft.CONTROL), order)
        self.assertIn(("reasoning", "qwen/qwen3.5-9b"), order)
        # The ten small models come first; the two large ones last, with no size.
        kinds = [kind for kind, _ in order]
        self.assertEqual(kinds[-2:], ["large", "large"])
        self.assertNotIn("large", kinds[:-2])
        for _, m in order[-2:]:
            self.assertTrue(ft.size_label(m).endswith("size not\npublished"), m)

    def test_figure_5_shows_every_model_and_bills_all_but_the_colab_one(self):
        slots = [m for _, m in ft.billed(self.figs, self.usage)]
        every = {m for m, _ in self.figs}
        self.assertEqual(every - set(slots), {QWEN_25})
        # The model with no bill still has its slot, after the billed ones.
        self.assertEqual(ft.unbilled(self.figs, self.usage), [("small", QWEN_25)])
        self.assertIn("anthropic/claude-opus-5.5", slots)
        costs = [self.usage[(m, "none")]["dollars"] for m in slots]
        self.assertEqual(costs, sorted(costs))  # in order of cost without numbers
        for m in slots:
            for cond in ft.CONDS:
                u = self.usage[(m, cond)]
                self.assertFalse(u["colab"], m)
                self.assertGreater(u["dollars"], 0, (m, cond))
                self.assertGreater(u["priced"], 0, (m, cond))

    def test_each_cost_uses_the_calls_behind_its_figure(self):
        # A balanced figure's cost reads every order; a usual-order figure's reads one.
        records = self.records
        for (m, cond), (_, orders) in self.figs.items():
            n = self.usage[(m, cond)]["calls"]
            usual = sum(
                1
                for r in records["usual"]
                if r["model_id"] == m and r["condition"] == cond
            )
            if orders == "every order":
                self.assertGreater(n, usual, (m, cond))
            else:
                self.assertEqual(n, usual, (m, cond))


class FigureTextTests(unittest.TestCase):
    """The images go to the team before the paper's tables and figures are numbered, so no
    title, legend or footnote may name a table or figure number (study log entry 67)."""

    def test_no_text_in_the_images_names_a_table_or_figure_number(self):
        import ast
        import re

        tree = ast.parse((STUDY / "figures" / "make_figures_table4.py").read_text("utf-8"))
        texts = []
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(
                getattr(t, "id", "") in ("TABLE4_NOTE", "LABEL", "TABLE4_TEXT") for t in node.targets
            ):
                texts += [n.value for n in ast.walk(node) if isinstance(n, ast.Constant)]
            if isinstance(node, ast.FunctionDef) and node.name in ("fig_size", "fig_cost"):
                body = node.body[1:] if ast.get_docstring(node) else node.body
                for stmt in body:
                    texts += [n.value for n in ast.walk(stmt) if isinstance(n, ast.Constant)]
        texts = [t for t in texts if isinstance(t, str)]
        self.assertTrue(any("Every model by size" in t for t in texts))  # the walk saw the titles
        for t in texts:
            self.assertIsNone(re.search(r"\b(Table|Figure) \d", t), t)


if __name__ == "__main__":
    unittest.main()
