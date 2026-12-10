"""
Offline tests for checkpoint7/nfl-fourth-down/paper_emc2/RATIONALE_CHECKS.md, the hand-written page that restates
the checks of the models' rationales under the paper's names. Every number on the page is copied from a results
page; these tests rebuild each copied row or figure from its source page and look for it on the page, so a source
that changes makes a test fail instead of leaving the page stale.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
RESULTS = STUDY / "results"
PAGE = (STUDY / "paper_emc2" / "RATIONALE_CHECKS.md").read_text(encoding="utf-8")

# The four small non-reasoning models in the paper, and the three that left the study.
PAPER_SMALL = ("Gemma 3 4B", "Qwen 2.5 7B", "Llama 3.1 8B", "Ministral 8B")
RETIRED = ("Llama 3.2 1B", "Llama 3.2 3B", "Command R7B")

# The results pages' older names for the prompts, and the paper's Conditions.
FIFTY_PLAY_CONDITION = {
    "Game situation only": "A",
    "Game situation plus actions' success probabilities": "B",
}
TWO_HUNDRED_PLAY_CONDITION = {"B": "A", "C": "B", "E": "A", "F": "B"}


def source(name):
    return (RESULTS / name).read_text(encoding="utf-8")


def table_rows(text, cells):
    """The rows of every Markdown table in the text that have the given number of cells, header rows included."""
    out = []
    for line in text.splitlines():
        if line.startswith("|") and not line.startswith("|---"):
            row = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(row) == cells:
                out.append(row)
    return out


class TestRationaleChecksPage(unittest.TestCase):
    def assertOnPage(self, text):
        self.assertIn(text, PAGE, f"not on RATIONALE_CHECKS.md: {text}")

    def test_the_page_uses_no_older_system_letters(self):
        self.assertIsNone(re.search(r"\bsystems? [B-H]\b", PAGE))

    def test_judge_against_the_hand_labels(self):
        src = source("judge_scores.md")
        first, second = re.findall(r"agrees with the hand labels on (\d+) of 50 reasons", src)
        self.assertOnPage(f"on {first} of 50 on sheet 1 and on {second} of 50 on sheet 2")
        self.assertIn("so they cover 16 reasons", src)
        self.assertOnPage("16 come from models in the paper")
        pairs = [line for line in src.splitlines() if re.match(r"\| (Joseph Catanzarite|Louis Pierre) and ", line)]
        self.assertEqual(len(pairs), 3)
        for line in pairs:
            self.assertOnPage(line)
        nli = source("nli_scores.md")
        flagged, other = re.search(r"\((\d+) flagged by the judge, (\d+) not\)", nli).groups()
        self.assertOnPage(f"the {flagged} rationales that the judge flagged and {other} others")

    def test_judge_on_the_50_plays(self):
        share, counts = {}, set()
        for model, cond, replies, argues, *_ in table_rows(source("judge_scores.md"), 6):
            if model in PAPER_SMALL and cond in FIFTY_PLAY_CONDITION:
                share[model, FIFTY_PLAY_CONDITION[cond]] = argues
                counts.add(int(replies))
        for model in PAPER_SMALL:
            self.assertOnPage(f"| {model} | {share[model, 'A']} | {share[model, 'B']} |")
        self.assertOnPage(" or ".join(str(n) for n in sorted(counts)) + " valid replies")

    def test_judge_on_the_200_plays(self):
        share, counts, models = {}, [], []
        for model, system, valid, argues, *_ in table_rows(source("judge_200_scores.md"), 7):
            if model in RETIRED or system not in TWO_HUNDRED_PLAY_CONDITION:
                continue
            share[model, TWO_HUNDRED_PLAY_CONDITION[system]] = argues
            counts.append(int(valid))
            if model not in models:
                models.append(model)
        self.assertEqual(len(models), 12)
        for model in models:
            self.assertOnPage(f"| {model} | {share[model, 'A']} | {share[model, 'B']} |")
        self.assertOnPage(f"{min(counts)} to {max(counts)} valid replies")

    def test_wrong_choices_on_the_200_plays(self):
        names = {
            "Small non-reasoning models still in the study (4)": "The four small non-reasoning models",
            "Five small reasoning models": "The five small reasoning models",
            "Qwen3.5-9B, reasoning off (control)": "Qwen3.5-9B, reasoning off (control)",
            "Claude Opus 5.5, GPT-5.6 Sol": "Claude Opus 5.5 and GPT-5.6 Sol",
        }
        found = 0
        for group, wrong, _best in table_rows(source("judge_200_scores.md"), 3):
            if group in names:
                self.assertOnPage(f"| {names[group]} | {wrong} |")
                found += 1
        self.assertEqual(found, len(names))

    def test_facts_program(self):
        src = source("facts_scores.md")
        first, second = re.findall(r"judged the program right on (\d+) of 50 replies", src)
        self.assertOnPage(f"the program was right on {first}, below the pass mark of 45")
        self.assertOnPage(f"it was right on {second} of a second sheet of 50")
        changed = re.findall(r"its findings now differ on (\d+) rows", src)[1]
        self.assertOnPage(f"altered its findings on {changed} of those 50 rows")
        rows = {r[0]: r for r in table_rows(src, 9)}
        for model in PAPER_SMALL:
            _m, _size, _valid, stating, _facts, _wrong, replies_wrong, share, span = rows[model]
            self.assertOnPage(f"| {model} | {stating} | {replies_wrong} | {share} | {span} |")

    def test_second_judge(self):
        rows = [r for r in table_rows(source("nli_scores.md"), 5) if r[0][:1] in ("1", "2")]
        self.assertEqual(len(rows), 2)
        self.assertOnPage(f"on {rows[0][1]} on sheet 1 and {rows[1][1]} on sheet 2")

    def test_repeated_rationales_on_the_449_plays(self):
        lines = [
            line
            for line in source("repeated_reasons_449.md").splitlines()
            if line.startswith("| ") and not line.startswith("| Model")
        ]
        self.assertEqual(len(lines), 12)
        for line in lines:
            self.assertOnPage(line)

    def test_rationale_first(self):
        rows = {r[0]: r for r in table_rows(source("reason_first_scores.md"), 8)}
        for model in PAPER_SMALL:
            _m, pairs, different, _seed, action_first, reason_first, diff, span = rows[model]
            self.assertOnPage(
                f"| {model} | {pairs} | {different} | {action_first} | {reason_first} | {diff} ({span}) |"
            )


if __name__ == "__main__":
    unittest.main()
