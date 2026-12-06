"""
Offline tests for checkpoint7/nfl-fourth-down/paper_emc2/, the EMC2 paper's programs (study log entry 82).

They check that the committed Figure 3 data rebuild from the committed inputs, that the committed pages hold the numbers
the paper quotes, that the README names every program and output, and the two small helpers.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import csv
import io
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
PAPER = STUDY / "paper_emc2"
RESULTS = STUDY / "results"
sys.path.insert(0, str(PAPER))

try:
    import numpy  # noqa: F401
    import pandas  # noqa: F401

    HAVE_PACKAGES = True
except ImportError:
    HAVE_PACKAGES = False

import printed_page  # noqa: E402

HELPERS = {"printed_page.py", "scores449.py"}


def page_block(name):
    """The printed lines inside a page's text block."""
    text = (RESULTS / name).read_text(encoding="utf-8")
    return text.split("```text\n", 1)[1].rsplit("\n```", 1)[0]


class TestPrintedPage(unittest.TestCase):
    def test_a_page_keeps_what_it_prints(self):
        page = printed_page.Page("A title", "A note.")
        out = io.StringIO()
        with redirect_stdout(out):
            page.say({"a": 1})
            page.say("\nnext")
        self.assertEqual(out.getvalue(), "{'a': 1}\n\nnext\n")
        self.assertEqual(page.text(), "# A title\n\nA note.\n\n```text\n{'a': 1}\n\nnext\n```\n")
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            path = page.write("x.md", folder=d)
            self.assertEqual(path.read_text(encoding="utf-8"), page.text())


@unittest.skipUnless(HAVE_PACKAGES, "needs numpy and pandas")
class TestFigure3Data(unittest.TestCase):
    def rebuild(self, script):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "out.csv"
            subprocess.run([sys.executable, str(PAPER / script), str(out)], check=True, capture_output=True,
                           cwd=ROOT)
            return out.read_bytes()

    def test_the_committed_csvs_equal_a_fresh_build(self):
        self.assertEqual(self.rebuild("figure3_condition_b_data.py"),
                         (RESULTS / "emc2_figure3_condition_b_449.csv").read_bytes())
        self.assertEqual(self.rebuild("figure3_data.py"), (RESULTS / "emc2_figure3_data_449.csv").read_bytes())

    def test_figure3_holds_the_54_configurations_of_the_scores(self):
        import scores449

        with (RESULTS / "emc2_figure3_data_449.csv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        scores = scores449.reliability_rows()
        self.assertEqual(len(rows), 54)
        self.assertEqual(sum(float(r["loss"]) < 1 for r in rows), 38)
        self.assertEqual(sum(r["reliably_below_1"] == "True" for r in rows), 27)
        self.assertEqual(sum(r["passes"] for r in scores), 27)
        for r, s in zip(rows, scores):
            self.assertAlmostEqual(float(r["loss"]), s["point"], places=4)


class TestPages(unittest.TestCase):
    def test_c_and_e_against_b_holds_the_results_paragraph(self):
        block = page_block("emc2_c_and_e_against_b_449.md")
        c, e = block.split("loss in B minus loss in E")
        # C lowers the loss for nine of ten, by 0.22 to 0.82; Gemma 4 shows no clear change.
        c_rows = re.findall(r"^  (.+?)\s+([+-]\d\.\d{3}) .*Holm 20: (\d\.\d{4})( \*)?", c, flags=re.M)
        self.assertEqual(len(c_rows), 10)
        better = [float(d) for _, d, _, star in c_rows if star and float(d) > 0]
        self.assertEqual(len(better), 9)
        self.assertEqual((round(min(better), 2), round(max(better), 2)), (0.22, 0.82))
        # E lowers it for seven, by 0.23 to 0.84, and raises it for Gemma 3 4B (0.91) and Ministral 8B (0.29).
        e_rows = re.findall(r"^  (.+?)\s+([+-]\d\.\d{3}) .*Holm 20: (\d\.\d{4})( \*)?", e, flags=re.M)
        better = [float(d) for _, d, _, star in e_rows if star and float(d) > 0]
        worse = {name.strip(): -float(d) for name, d, _, star in e_rows if star and float(d) < 0}
        self.assertEqual(len(better), 7)
        self.assertEqual((round(min(better), 2), round(max(better), 2)), (0.23, 0.84))
        self.assertEqual({k: round(v, 2) for k, v in worse.items()}, {"Gemma 3 4B": 0.91, "Ministral 8B": 0.29})

    def test_h1_limit_holds_from_0_20_to_0_73(self):
        limits = [float(v) for v in re.findall(r"^  \S+\s+(\d\.\d\d)   differences", page_block(
            "emc2_h1_limit_check_449.md"), flags=re.M)]
        self.assertEqual(len(limits), 10)
        self.assertEqual(sorted(limits)[:2], [0.20, 0.74])
        self.assertRegex(page_block("emc2_h1_limit_check_449.md"), r"google/gemma-4-26b-a4b-it\s+0\.20 ")

    def test_order_shift_covers_both_conditions_and_twelve_models(self):
        lines = re.findall(r"^[AB] .* plays \d+ .*$", page_block("emc2_order_shift_small_models_449.md"), flags=re.M)
        self.assertEqual(len(lines), 24)
        self.assertTrue(any(x.startswith("A Gemma 3 4B") and "new choice 60 " in x for x in lines))
        self.assertTrue(any(x.startswith("B Gemma 3 4B") and "new choice 99 " in x for x in lines))

    def test_the_cost_page_says_its_costs_come_from_priced_calls(self):
        text = (RESULTS / "emc2_cost_tokens_449.md").read_text(encoding="utf-8")
        self.assertIn("Each cost per call is the mean billed price over the calls with a recorded price.", text)
        self.assertIn("| Cost per 1,000 calls (USD, mean of priced calls) |", text)
        self.assertIn("cost per 1,000 calls (mean of priced calls)", text)

    def test_no_page_names_a_folder_outside_the_repository(self):
        for name, opening in (
            ("emc2_cost_tokens_449.md", "From checkpoint8/test-results-and-graphs/plays_449/model_performance.csv."),
            ("emc2_notebook_values_449.md", "From the notebooks in checkpoint8/test-results-and-graphs, cells run"),
        ):
            text = (RESULTS / name).read_text(encoding="utf-8")
            self.assertNotIn("/home/", text, name)
            self.assertIn(opening, text, name)


class TestReadme(unittest.TestCase):
    def test_the_readme_names_every_program_and_each_output_exists(self):
        text = (PAPER / "README.md").read_text(encoding="utf-8")
        programs = {p.name for p in PAPER.glob("*.py")} - HELPERS
        self.assertEqual(programs, set(re.findall(r"paper_emc2/(\w+\.py)", text)))
        for out in re.findall(r"`results/(emc2_\w+\.(?:md|csv))`", text):
            self.assertTrue((RESULTS / out).exists(), out)
        self.assertTrue((PAPER / "figure3_449.png").exists())


if __name__ == "__main__":
    unittest.main()
