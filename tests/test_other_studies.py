"""
Offline tests for checkpoint7/nfl-fourth-down/paper_emc2/OTHER_STUDIES.md, the hand-written page that restates the
study's side studies under the paper's names. Every number on the page is copied from a results page or the study
log; these tests rebuild each copied row or figure from its source and look for it on the page, so a source that
changes makes a test fail instead of leaving the page stale.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
RESULTS = STUDY / "results"
PAGE = (STUDY / "paper_emc2" / "OTHER_STUDIES.md").read_text(encoding="utf-8")

# The results pages' older names for the prompts: B and C are the paper's Conditions A and B, and D is the
# win-probability prompt that the paper does not use.
OLD = {"A": "B", "B": "C", "WP": "D"}

PAPER_SMALL = (
    "Gemma 3 4B",
    "Qwen 2.5 7B",
    "Llama 3.1 8B",
    "Ministral 8B",
    "Qwen3.5-9B, reasoning on",
    "Granite 4.2 8B",
    "gpt-oss-20b",
    "Gemma 4 26B A4B",
    "Nemotron 3 Nano 30B A3B",
    "Qwen3.5-9B, reasoning off (control)",
)


def source(name):
    return (RESULTS / name).read_text(encoding="utf-8")


def rows(text):
    """Every Markdown table row in the text as a list of cells, header rows included."""
    out = []
    for line in text.splitlines():
        if line.startswith("|") and not line.startswith("|---"):
            out.append([c.strip() for c in line.strip().strip("|").split("|")])
    return out


def first_number(cell):
    return cell.replace("*", "").split()[0]


def line_with(text, *parts):
    return any(all(p in line for p in parts) for line in text.splitlines())


class TestOtherStudiesPage(unittest.TestCase):
    def assertOnPage(self, text):
        self.assertIn(text, PAGE, f"not on OTHER_STUDIES.md: {text}")

    def test_the_page_uses_no_older_system_letters(self):
        self.assertIsNone(re.search(r"\bsystems? [A-H]\b", PAGE, flags=re.IGNORECASE))
        self.assertNotIn("Table 4", PAGE)

    def test_trained_models(self):
        given = {}
        for r in rows(source("ml_baseline_scores.md")):
            if len(r) >= 3 and r[0] in ("System B", "System C") and re.match(r"\d+\.\d+ \(", r[2]):
                given.setdefault((r[1], r[0]), first_number(r[2]))
        for model in ("Gradient-boosted trees", "Logistic regression"):
            self.assertOnPage(f"| {model} | {given[model, 'System B']} | {given[model, 'System C']} |")
        trees = source("trees_table4.md")
        for figure in ("0.07 (0.04 to 0.11)", "0.09 (0.05 to 0.14)", "0.22 (0.13 to 0.32)"):
            self.assertIn(figure, trees)
        self.assertOnPage("0.07 (95% range 0.04 to 0.11)")
        self.assertOnPage("0.09 (0.05 to 0.14)")
        self.assertOnPage("0.22 (0.13 to 0.32)")
        self.assertIn("3,355", source("ml_baseline_scores.md"))
        self.assertOnPage("the 3,355 fourth downs of 2025")
        self.assertIn("under 40 milliseconds", (STUDY / "study_log.md").read_text(encoding="utf-8"))

    def test_decision_models(self):
        names = {
            "Nimble (Bespoke-Nimble-9B)": "Nimble",
            "Qwen3.5-9B, adapter off": "Qwen3.5-9B, Nimble's base model",
            "Tev1 4B": "Tev1 4B",
            "Qwen3.5-4B, its base model": "Qwen3.5-4B, its base model",
            "Tev1 0.8B": "Tev1 0.8B",
            "Qwen3.5-0.8B, its base model": "Qwen3.5-0.8B, its base model",
        }
        given = {}
        for page in ("nimble_scores.md", "tev1_scores.md"):
            for r in rows(source(page)):
                if len(r) >= 4 and r[0] in names and r[1] in OLD.values():
                    given.setdefault((names[r[0]], r[1]), first_number(r[3]))
        for model in names.values():
            cells = " | ".join(given[model, OLD[c]] for c in ("A", "B", "WP"))
            self.assertOnPage(f"| {model} | {cells} |")
        tev1 = source("tev1_scores.md")
        for count in ("217", "51", "296", "140"):
            self.assertIn(count, tev1)
        self.assertOnPage("217 of the 300 plays, against 51")
        self.assertOnPage("296, against 140")
        timing = {r[0]: r for r in rows(source("nimble_scores.md") + "\n" + tev1) if len(r) == 9}
        nimble = timing["Nimble (Bespoke-Nimble-9B)"]
        self.assertOnPage(f"about {float(nimble[2]):.2f} seconds")
        per_decision = float(nimble[5]) / int(nimble[1].replace(",", ""))
        self.assertOnPage(f"about {per_decision:.3f} Wh on the card")
        tev1_times = [float(timing[m][2]) for m in ("Tev1 4B", "Tev1 0.8B")]
        self.assertOnPage(f"{min(tev1_times):.2f} to {max(tev1_times):.2f} seconds")

    def test_training_dates(self):
        log = (STUDY / "study_log.md").read_text(encoding="utf-8")
        table = [
            line
            for line in PAGE.split("## 3.")[1].split("## 4.")[0].splitlines()
            if line.startswith("| ") and not line.startswith("| Model")
        ]
        self.assertEqual(len(table), 7)
        for line in table:
            self.assertIn(line, log)
        exact_2026, control = [], {}
        for r in rows(source("date_test.md")):
            if len(r) == 3 and "/" in r[0]:
                exact_2026.append(r[1].split(",")[0])
                control[r[0]] = r[2]
        self.assertTrue(exact_2026)
        self.assertEqual(set(exact_2026), {"0"})
        self.assertOnPage("No model named both scores of any 2026 game.")
        self.assertEqual(control["anthropic/claude-opus-5.5"].split(",")[0], "3")
        self.assertEqual(control["openai/gpt-5.6-sol"].split(",")[0], "2")
        self.assertOnPage("Claude Opus 5.5 named 3 of the 4 exactly, and GPT-5.6 Sol 2 of 4")

    def scores_200(self):
        table = {}
        for r in rows(source("scores_200.md")):
            if len(r) == 11 and r[0] in PAPER_SMALL:
                table[r[0], r[1]] = r
        return table

    def test_repeated_runs(self):
        table = self.scores_200()
        for model in PAPER_SMALL:
            cells = " | ".join(table[model, OLD[c]][10] for c in ("A", "B", "WP"))
            self.assertOnPage(f"| {model} | {cells} |")

    def test_win_probability_prompt(self):
        table = self.scores_200()
        for model in PAPER_SMALL:
            r = table[model, "D"]
            self.assertOnPage(f"| {model} | {first_number(r[3])} | {r[8]} |")

    def test_heuristic_rules_on_earlier_seasons(self):
        names = {
            "The rules page": "The program that follows the heuristic rules",
            "Try only on 4th and 1, else a field goal at the opponent's 40 or closer, else punt": (
                "Try only on 4th and 1, else a field goal at the opponent's 40 or closer, else punt"
            ),
            "Always try for the first down": "Always try for a first down",
        }
        found = 0
        for r in rows(source("rules_evidence.md")):
            if len(r) == 5 and r[0] in names:
                self.assertOnPage(f"| {names[r[0]]} | {r[1].split(',')[0]} | {r[2].split(',')[0]} |")
                if r[0] == "The rules page":
                    low, low_year = r[3].split(" in ")
                    high, high_year = r[4].split(" in ")
                    self.assertOnPage(f"{low} ({low_year}) to {high} ({high_year})")
                found += 1
        self.assertEqual(found, len(names))

    def test_order_of_the_actions(self):
        reversed_page = source("position_scores_bc.md")
        balanced = source("order_balanced_bc.md")
        for figure in ("0.58 (0.32 to 0.92)", "1.13 (0.78 to 1.49)"):
            self.assertIn(figure, reversed_page)
        for figure in ("0.88 (0.62 to 1.19)", "0.24 (0.15 to 0.34)", "0.22 (0.15 to 0.32)"):
            self.assertIn(figure, balanced)
        self.assertOnPage("0.58 (95% range 0.32 to 0.92)")
        self.assertOnPage("1.13 (0.78 to 1.49) in reverse order and 0.88 (0.62 to 1.19) balanced")
        table = self.scores_200()
        usual = [first_number(table["Gemma 4 26B A4B", s][3]) for s in ("B", "C")]
        self.assertOnPage(f"{usual[0]} and {usual[1]} in Conditions A and B in the usual order")
        self.assertOnPage("0.24 and 0.22 in reverse order")

    def test_risk_labels(self):
        src = source("g_without_labels_scores.md")
        table_3 = src.split("## Table 3.")[1].split("\n## ")[0]
        diffs = {r[0]: r for r in rows(table_3) if len(r) == 4 and r[0] != "Model"}
        self.assertEqual(len(diffs), 10)
        rises = [first_number(r[1]) for r in diffs.values()]
        self.assertTrue(all(x.startswith("+") for x in rises), rises)
        values = sorted(float(x) for x in rises)
        self.assertOnPage(f"all ten small models gave up more, by {values[0]:.2f} to {values[-1]:.2f}")
        beyond = [m for m, r in diffs.items() if r[3].startswith("yes")]
        self.assertEqual(len(beyond), 4)
        self.assertOnPage("beyond chance after the Holm adjustment for four models")
        for model, rise in (
            ("Qwen 2.5 7B", "+0.21 (+0.10 to +0.33)"),
            ("Llama 3.1 8B", "+0.19 (+0.11 to +0.28)"),
            ("gpt-oss-20b", "+0.11 (+0.07 to +0.14)"),
            ("Qwen3.5-9B", "+0.04 (+0.02 to +0.06)"),
        ):
            self.assertTrue(line_with(src, model, rise), f"{model} {rise} not in the source")
            self.assertTrue(line_with(PAGE, model, rise), f"{model} {rise} not on the page")

    def test_real_2026_mix(self):
        src = source("real_mix_scores.md")
        self.assertIn("1,542. By kind: close 851, between 538, clear 153", src)
        self.assertOnPage("1,542 fourth downs: 851 close, 538 between and 153 clear")
        row = next(r for r in rows(src) if len(r) >= 4 and r[:2] == ["Ministral 8B", "B"])
        self.assertOnPage(f"gives up {first_number(row[2])} plainly and {first_number(row[3])} re-averaged")
        self.assertIn("With between plays, re-averaged", src)
        self.assertOnPage(f"Ministral 8B gives up {first_number(row[5])}.")


if __name__ == "__main__":
    unittest.main()
