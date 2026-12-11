"""
Offline tests for checkpoint7/nfl-fourth-down/paper_emc2/, the EMC2 paper's programs (study log entry 82).

They check that the committed Figure 3 data rebuild from the committed inputs, that the committed pages hold the numbers
the paper quotes, that the README names every program and output, and the two small helpers.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import csv
import io
import json
import math
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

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

HELPERS = {"colab_cost.py", "printed_page.py", "scores449.py"}
CALLS_449 = (ROOT / "checkpoint8/test-results-and-graphs/plays_449/computational_effeciency_analysis"
             / "computational_effeciency_analysis.csv")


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


class TestColabCost(unittest.TestCase):
    """Each Colab session is priced at its own rate, and Figure 3 and the cost page give the same costs."""

    @classmethod
    def setUpClass(cls):
        import colab_cost

        cls.cc = colab_cost
        cls.rows = colab_cost.sessions(CALLS_449)

    def test_each_session_has_the_rate_its_records_give(self):
        rates = {s["session"]: s["rate"] for s in self.rows}
        self.assertEqual(rates, {"extra_qwen25_abc": 2.33, "extra_qwen25_de": 10.99, "extra_qwen35_de": 8.36,
                                 "qwen25_expected_points": 2.33, "qwen25_l4": 2.33, "qwen25_rules": 6.73,
                                 "qwen35_rules_first": None, "qwen35_rules_restart": 6.73})
        self.assertEqual([s["session"] for s in self.rows if s["usd"] is None], ["qwen35_rules_first"])

    def test_a_shared_session_counts_with_its_share(self):
        rows = [dict(model_id="m", usd=0.3, calls=300, conditions=["A", "B", "C"], card="L4"),
                dict(model_id="m", usd=1.0, calls=100, conditions=["C"], card="A100"),
                dict(model_id="m", usd=None, calls=500, conditions=["C"], card="A100")]
        self.assertAlmostEqual(self.cc.per_1000(rows, "m", ["A", "B"]), 1.0)          # 0.2 USD for 200 calls
        self.assertAlmostEqual(self.cc.per_1000(rows, "m", ["C"]), 1000 * 1.1 / 200)  # 0.1 + 1.0 USD, 100 + 100 calls
        self.assertAlmostEqual(self.cc.per_1000(rows, "m", ["C"], card="L4"), 1.0)
        self.assertTrue(math.isnan(self.cc.per_1000(rows, "x", ["C"])))               # no session of that model

    def test_a_session_with_a_time_but_no_rate_stops_the_program(self):
        cols = ["row_type", "measurement_session", "model_id", "model_label", "source_files", "gpu",
                "scenarios_covered", "measured_session_calls", "inference_time_s"]
        with tempfile.TemporaryDirectory() as d:
            no_key, empty = Path(d) / "session_no_key.json", Path(d) / "session_empty.json"
            no_key.write_text(json.dumps({"hours": 1.0}), encoding="utf-8")
            empty.write_text(json.dumps({"units_per_hour_typed": None}), encoding="utf-8")

            def run(source, seconds):
                calls = Path(d) / "calls.csv"
                with calls.open("w", newline="", encoding="utf-8") as f:
                    w = csv.writer(f)
                    w.writerow(cols)
                    w.writerow(["colab_session", "new_run", "m", "m", source, "NVIDIA A100", "D | E", "100", seconds])
                return self.cc.sessions(calls)

            for source in ("notes.csv", str(no_key), str(empty)):    # no session file, no rate key, an empty rate
                with self.assertRaisesRegex(ValueError, r"'new_run' has an inference time but no recorded rate.*"
                                                        r"RATE_FROM_LOG"):
                    run(source, "500")
            self.assertEqual([(s["rate"], s["usd"]) for s in run("notes.csv", "")], [(None, None)])  # no time: no cost
            with mock.patch.dict(self.cc.RATE_FROM_LOG, {"new_run": 7.2}):                         # the log gives it
                self.assertAlmostEqual(run(str(no_key), "500")[0]["usd"], 500 / 3600 * 7.2 * 0.10)
            with self.assertRaisesRegex(ValueError, "not in the repository"):
                run(str(Path(d) / "session_missing.json"), "500")
            for bad in (0, "8.36", True, float("inf"), float("nan")):   # json writes Infinity and NaN, and reads them
                (Path(d) / "session_bad.json").write_text(json.dumps({"units_per_hour_typed": bad}), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "not a positive, finite number"):
                    run(str(Path(d) / "session_bad.json"), "500")
            (Path(d) / "session_good.json").write_text(json.dumps({"units_per_hour_typed": 6.73}), encoding="utf-8")
            for bad in ("inf", "-inf", "-5"):
                with self.assertRaisesRegex(ValueError, "not a finite number of seconds, 0 or more"):
                    run(str(Path(d) / "session_good.json"), bad)
            (Path(d) / "session_typed.json").write_text(json.dumps({"units_per_hour_typed": 6.73}), encoding="utf-8")
            with mock.patch.dict(self.cc.RATE_FROM_LOG, {"new_run": 6.77}), \
                    self.assertRaisesRegex(ValueError, "in its session file and in RATE_FROM_LOG"):
                run(str(Path(d) / "session_typed.json"), "500")

    def test_figure3_and_the_cost_page_agree(self):
        page = (RESULTS / "emc2_cost_tokens_449.md").read_text(encoding="utf-8")
        quoted = dict(re.findall(r"^\| (Qwen[^|]+?) \| (\d\.\d{4}) \|$", page, flags=re.M))
        d_and_e = "Qwen3.5-9B reasoning on, Conditions D and E, A100 (sessions with a recorded time)"
        self.assertEqual(quoted[d_and_e], "0.3681")
        self.assertEqual(quoted["Qwen 2.5 7B, Conditions D and E, A100"], "0.0127")
        with (RESULTS / "emc2_figure3_data_449.csv").open(encoding="utf-8", newline="") as f:
            figure = {(r["model"], r["condition"]): float(r["cost_usd_per_1000"]) for r in csv.DictReader(f)}
        for model, cond, line in (("Qwen3.5-9B, reasoning on", "D", d_and_e),
                                  ("Qwen3.5-9B, reasoning on", "E", d_and_e),
                                  ("Qwen 2.5 7B", "D", "Qwen 2.5 7B, Conditions D and E, A100"),
                                  ("Qwen 2.5 7B", "C", "Qwen 2.5 7B, Condition C, L4")):
            self.assertEqual(figure[model, cond], float(f"{float(quoted[line]):.2g}"), (model, cond))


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

    def test_e_against_d_holds_the_results_sentence(self):
        block = page_block("emc2_e_against_d_449.md")
        rows = re.findall(r"^  (.+?)\s+([+-]\d\.\d{3}) .*Holm 10: (\d\.\d{4})( \*)?\s+(yes|no)\s", block, flags=re.M)
        self.assertEqual(len(rows), 10)
        # E lowers the loss for four configurations, by 0.21 to 0.93 (adjusted p < 0.001), all without reasoning.
        better = {name.strip(): float(d) for name, d, h, star, _ in rows if star and float(d) > 0 and float(h) < 0.001}
        self.assertEqual(set(better), {"Qwen 2.5 7B", "Llama 3.1 8B", "Ministral 8B",
                                       "Qwen3.5-9B, reasoning off (control)"})
        self.assertEqual((round(min(better.values()), 2), round(max(better.values()), 2)), (0.21, 0.93))
        self.assertEqual({name.strip() for name, _, _, star, _ in rows if star}, set(better))
        # None of the five reasoning models changes clearly.
        reasoning = [name.strip() for name, _, _, star, r in rows if r == "yes"]
        self.assertEqual(len(reasoning), 5)
        self.assertTrue(all(not star for _, _, _, star, r in rows if r == "yes"))

    @unittest.skipUnless(HAVE_PACKAGES, "needs numpy and pandas")
    def test_paper_counts_holds_the_two_counts(self):
        import paper_counts

        with redirect_stdout(io.StringIO()):
            page = paper_counts.build()
        # It counts from Figure 2's table, where every play counts the same (study log entry 93).
        self.assertEqual(paper_counts.FIGURE2.name, "emc2_figure2_data_449.csv")
        # The committed page is what the program writes from the committed files now.
        self.assertEqual((RESULTS / paper_counts.NAME).read_text(encoding="utf-8"), page.text())
        block = page_block(paper_counts.NAME)
        # Against Condition A: 30 of 40 comparisons better, two worse, both Gemma 3 4B (Conditions D and E).
        self.assertRegex(block, re.compile(r"^  all\s+30\s+2\s+8$", re.M))
        self.assertEqual(re.findall(r"worse: (.+) in Condition (\w)", block), [("Gemma 3 4B", "D"), ("Gemma 3 4B", "E")])
        # Only Claude Opus 5.5 gives up less than Gemma 4 in Condition C, at 26 to 31 times the cost.
        less = re.findall(r"gives up less: (.+) in Condition (\w), .*\((\d+\.\d+) times\)", block)
        self.assertEqual([(m, c) for m, c, _ in less], [("Claude Opus 5.5", "A"), ("Claude Opus 5.5", "B")])
        self.assertEqual([round(float(t)) for *_, t in less], [26, 31])
        self.assertIn("gives up no more and costs no more: none", block)
        self.assertRegex(block, r"uses no more energy \(.*\): none")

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
    def test_the_readme_names_the_cells_that_draw_figures_1_and_2(self):
        text = (PAPER / "README.md").read_text(encoding="utf-8")
        self.assertIn("Figure 1 joins the pictures of cells 6 (the large models) and 7 (the small models)", text)
        self.assertIn("Figure 2 is the picture of cell 12", text)
        cells = json.loads((ROOT / "checkpoint8/test-results-and-graphs/graphs.ipynb").read_text(encoding="utf-8"))["cells"]
        source = ["".join(c["source"]) for c in cells]
        self.assertIn('ax.set_title("Large Models Baselines"', source[6])
        self.assertIn("Small-model performance across Tests A–E", source[7])
        self.assertIn('"model_improvement_A_reference.png"', source[12])
        # notebook_values.py records the same cells as the framework document's Figures 1, 2 and 3
        figures = re.search(r"FIGURES = \{(.*?)\n\}", (PAPER / "notebook_values.py").read_text(encoding="utf-8"), re.S).group(1)
        for fig, cell in (("Figure 1", 6), ("Figure 2", 7), ("Figure 3", 12)):
            self.assertIn(f'"{fig}": ("graphs.ipynb", {cell})', figures)

    def test_the_readme_names_every_program_and_each_output_exists(self):
        text = (PAPER / "README.md").read_text(encoding="utf-8")
        programs = {p.name for p in PAPER.glob("*.py")} - HELPERS
        self.assertEqual(programs, set(re.findall(r"paper_emc2/(\w+\.py)", text)))
        for out in re.findall(r"`results/(emc2_\w+\.(?:md|csv))`", text):
            self.assertTrue((RESULTS / out).exists(), out)
        self.assertTrue((PAPER / "figure3_449.png").exists())


@unittest.skipUnless(HAVE_PACKAGES, "needs numpy and pandas")
class TestFigure2(unittest.TestCase):
    CSV = RESULTS / "emc2_figure2_data_449.csv"

    def rows(self):
        with self.CSV.open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    def test_the_committed_csv_equals_a_fresh_build(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "out.csv"
            subprocess.run([sys.executable, str(PAPER / "figure2_data.py"), str(out)], check=True,
                           capture_output=True, cwd=ROOT)
            self.assertEqual(out.read_bytes(), self.CSV.read_bytes())

    def test_every_play_counts_the_same(self):
        import pandas as pd
        plays = pd.read_csv(ROOT / "checkpoint8/test-results-and-graphs/plays_449/differences_analysis.csv",
                            encoding="utf-8-sig")
        for r in self.rows():
            differences = plays.loc[plays["model_id"].eq(r["model_id"]), r["comparison"]].dropna()
            self.assertEqual(len(differences), int(r["matched_plays"]))
            self.assertAlmostEqual(differences.mean(), float(r["mean_difference_pp"]), places=9)

    def test_only_the_weight_moved(self):
        rows = self.rows()
        self.assertEqual(len(rows), 40)
        moves = [abs(float(r["mean_difference_pp"]) - float(r["one_third_mean_difference_pp"])) for r in rows]
        self.assertLess(max(moves), 0.006)
        for r in rows:
            self.assertEqual(r["significant_holm_0_05"] == "True", float(r["one_third_p_value_holm"]) < 0.05)
        passed = [r for r in rows if r["significant_holm_0_05"] == "True"]
        self.assertEqual((len(passed), sum(float(r["mean_difference_pp"]) < 0 for r in passed)), (32, 30))

    def test_the_paper_quotes_the_rounded_ranges(self):
        rows = {(r["model_id"], r["comparison"]): r for r in self.rows()}

        def gain(key):  # A's loss minus the other Condition's, with its 95% range, as Figure 2 shows it
            r = rows[key]
            return tuple(round(-float(r[c]), 2) for c in ("mean_difference_pp", "ci95_upper_pp", "ci95_lower_pp"))
        self.assertEqual(gain(("qwen/qwen-2.5-7b-instruct", "C-A")), (2.42, 2.16, 2.66))
        self.assertEqual(gain(("mistralai/ministral-8b-2512", "C-A")), (1.58, 1.33, 1.83))
        self.assertEqual(gain(("qwen/qwen-2.5-7b-instruct", "E-A")), (2.65, 2.39, 2.90))
        self.assertEqual(gain(("google/gemma-3-4b-it", "D-A"))[0], -0.61)
        self.assertEqual(gain(("google/gemma-3-4b-it", "E-A"))[0], -0.62)

    def test_figure2_names_the_models_as_figure3_does(self):
        import ast
        import struct

        def names(path):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            node = next(n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "NAMES")
            return ast.literal_eval(node.value)
        small, every = names(PAPER / "figure2.py"), names(PAPER / "figure3_data.py")
        self.assertEqual(len(small), 10)
        self.assertEqual(small, {k: every[k] for k in small})
        png = (PAPER / "figure2_449.png").read_bytes()
        self.assertEqual(struct.unpack(">II", png[16:24]), (2100, 1500))


if __name__ == "__main__":
    unittest.main()
