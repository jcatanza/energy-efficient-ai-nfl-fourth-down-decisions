"""
Tests for exec_summary/build_at_a_glance.py, which writes results/at_a_glance.md, the study's
results on one page. The first class checks every figure on the committed page against the
published score files; it reads only text, so it needs no data libraries.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import csv
import importlib.util
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
RESULTS = STUDY / "results"
PAGE = RESULTS / "at_a_glance.md"
GEMMA_COLAB = "Gemma 4 26B A4B, 4-bit weights on Colab"
NIMBLE_NAMES = {
    "Nimble (Bespoke-Nimble-9B)": "Nimble (Bespoke-Nimble-9B)",
    "Qwen3.5-9B, scoring the actions without Nimble": "Qwen3.5-9B, adapter off",
}
# The page's name -> (the name in results/tev1_scores.md, the model ID in the run files).
TEV1 = {
    "Tev1 4B": ("Tev1 4B", "togethercomputer/tev1-4b-experimental"),
    "Qwen3.5-4B (Tev1 4B's base model)": (
        "Qwen3.5-4B, its base model",
        "qwen/qwen3.5-4b#tev1-prompt",
    ),
    "Tev1 0.8B": ("Tev1 0.8B", "togethercomputer/tev1-0.8b-experimental"),
    "Qwen3.5-0.8B (Tev1 0.8B's base model)": (
        "Qwen3.5-0.8B, its base model",
        "qwen/qwen3.5-0.8b#tev1-prompt",
    ),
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
        tev1 = (RESULTS / "tev1_scores.md").read_text(encoding="utf-8")
        cls.tev1 = {(r[0], r[1]): r for r in table_after(tev1, "## Table 1.")}
        rules = (RESULTS / "rules_2026_score.md").read_text(encoding="utf-8")
        cls.rules_2026 = {
            r[1]: r
            for r in table_after(rules, "## Table 1.")
            if r[0] == "The 200 test plays"
        }
        cls.rules_between = {
            r[1]: r
            for r in table_after(rules, "## Table 1.")
            if r[0] == "The 100 between plays"
        }
        gemma = (RESULTS / "gemma4_colab_scores.md").read_text(encoding="utf-8")
        cls.gemma_colab = {r[0]: r for r in table_after(gemma, "## Decisions")}
        mix = (RESULTS / "real_mix_scores.md").read_text(encoding="utf-8")
        cls.between_pub = {(r[0], r[1]): r for r in table_after(mix, "## Table 3.")}
        cls.between = table_after(cls.page, "## Table 3.")
        cls.between_choosers = {r[0]: r for r in table_after(cls.page, "## Table 4.")}

    def test_every_language_model_figure_and_bold_matches(self):
        letters = {"B": ("B", "E"), "C": ("C", "F"), "D": ("D",)}
        # 19 since 15 November 2026: Llama 3.2 3B and Command R7B left the study.
        self.assertEqual(len(self.models), 19)
        for name, _kind, b, c, d, secs, cost, _energy, _above in self.models:
            for col, cell in zip("BCD", (b, c, d)):
                if name in NIMBLE_NAMES:
                    src = self.nimble[(NIMBLE_NAMES[name], col)][3]
                elif name in TEV1:
                    src = self.tev1[(TEV1[name][0], col)][3]
                elif name == GEMMA_COLAB:
                    src = self.gemma_colab[col][2]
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
            if name not in NIMBLE_NAMES and name not in TEV1 and name != GEMMA_COLAB:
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

    def test_energy_comes_from_each_run_s_own_record(self):
        energy = {r[0]: (r[7], r[8]) for r in self.models}
        gemma = json.loads(
            (RESULTS / "colab_gemma4" / "run_info_awq-4bit_full.json").read_text()
        )
        nimble = json.loads(
            (RESULTS / "colab_nimble" / "full" / "run_info.json").read_text()
        )
        expected = {
            GEMMA_COLAB: gemma,
            "Nimble (Bespoke-Nimble-9B)": nimble["bespokelabs/bespoke-nimble-9b"],
            "Qwen3.5-9B, scoring the actions without Nimble": nimble[
                "qwen/qwen3.5-9b#adapter-off"
            ],
        }
        tev1 = json.loads(
            (RESULTS / "colab_tev1" / "full" / "run_info.json").read_text()
        )
        expected.update({name: tev1[model] for name, (_, model) in TEV1.items()})
        for name, info in expected.items():
            n = info["valid_replies"]
            want = (
                f"{1000 * info['energy_wh'] / n:.1f}",
                f"{1000 * info['energy_above_idle_wh'] / n:.1f}",
            )
            self.assertEqual(energy[name], want, name)
        others = [v for k, v in energy.items() if k not in expected]
        self.assertEqual(set(others), {("not measured", "not measured")})

    def test_between_plays_match_the_re_averaging_report_and_the_csv(self):
        # 18 since 15 November 2026: every language model still in the study answered the
        # between plays (12), with Nimble, its base model, the two Tev1 models and their bases.
        self.assertEqual(len(self.between), 18)
        runs = (
            "Nimble and its base model on Colab, usual order",
            "Tev1 and its base models on Colab, usual order",
        )
        nimble = {}
        with open(RESULTS / "all_replies.csv", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if (
                    r["plays"] == "100 between plays"
                    and r["run"] in runs
                    and r["outcome"] == "ok"
                ):
                    key = (r["model_id"], r["system"])
                    nimble.setdefault(key, []).append(float(r["win_prob_given_up_pp"]))
        ids = {
            "Nimble (Bespoke-Nimble-9B)": "bespokelabs/bespoke-nimble-9b",
            "Qwen3.5-9B, scoring the actions without Nimble": "qwen/qwen3.5-9b#adapter-off",
            **{name: model for name, (_, model) in TEV1.items()},
        }
        for name, b, c, d in self.between:
            for col, cell in zip("BCD", (b, c, d)):
                if name in ids:
                    vals = nimble[(ids[name], col)]
                    self.assertEqual(
                        first_number(cell), f"{sum(vals) / len(vals):.2f}", (name, col)
                    )
                    continue
                # The large models' systems are E and F, shown in the B and C columns.
                letters = {"B": ("B", "E"), "C": ("C", "F"), "D": ("D",)}[col]
                found = [self.between_pub[(name, s)] for s in letters if (name, s) in self.between_pub]
                if not found:
                    self.assertEqual(cell, "not run", (name, col))
                    continue
                src = found[0][3]
                self.assertEqual(first_number(cell), first_number(src), (name, col))
                self.assertEqual(
                    cell.startswith("**"), range_top(src) < 1.0, (name, col)
                )

    def test_between_choosers_match_the_rules_score_and_the_key(self):
        rows = self.between_choosers
        self.assertEqual(
            rows["Heuristics extracted from nfl4th"][1],
            first_number(self.rules_between["The approved rules"][3]),
        )
        self.assertEqual(
            rows["Always try for a first down"][1],
            first_number(self.rules_between["Always try for the first down"][3]),
        )
        key = json.loads((STUDY / "cases_between" / "key.json").read_text())["cases"]
        coach, rand = [], []
        for k in key:
            wp = k["win_probability"]
            best = max(wp.values())
            rand.append(sum(100 * (best - v) for v in wp.values()) / len(wp))
            if k["coach_action"] in wp:
                coach.append(100 * (best - wp[k["coach_action"]]))
        self.assertEqual(rows["The coaches' actual choices"][2], str(len(coach)))
        self.assertEqual(
            rows["The coaches' actual choices"][1], f"{sum(coach) / len(coach):.2f}"
        )
        self.assertEqual(
            rows["A random choice among the offered actions, on average"][1],
            f"{sum(rand) / len(rand):.2f}",
        )

    def test_the_kinds_of_play_match_the_builder_and_the_real_mix(self):
        sys.path.insert(0, str(STUDY / "cases"))
        import build_cases as bc

        self.assertIn(
            f"- A close play has a gap under {bc.CLOSE_BELOW:g} points.", self.page
        )
        self.assertIn(
            f"- A between play has a gap of {bc.CLOSE_BELOW:g} points or more, "
            f"but under {bc.CLEAR_FROM:g}.",
            self.page,
        )
        self.assertIn(
            f"- A clear play has a gap of {bc.CLEAR_FROM:g} points or more.", self.page
        )
        mix = (RESULTS / "real_mix_scores.md").read_text(encoding="utf-8")
        total, close, between, clear = re.search(
            r"not nearly decided: ([\d,]+)\. By kind: close ([\d,]+), between ([\d,]+), "
            r"clear ([\d,]+)\.",
            mix,
        ).groups()
        self.assertIn(
            f"In 2026, {total} fourth downs remain: {close} close, {between} between "
            f"and {clear} clear.",
            self.page,
        )
        self.assertIn(
            f"nfl4th gives its best action under a {bc.LIVE_LOW:g}% or over a "
            f"{bc.LIVE_HIGH:g}% chance to win.",
            self.page,
        )
        self.assertLess(
            self.page.index("## Close, between and clear plays"),
            self.page.index("between play", self.page.index("## What the tables")),
        )

    def test_llama_3_2_1b_is_not_on_the_page_except_in_the_note(self):
        self.assertNotIn("Llama 3.2 1B |", self.page)
        self.assertEqual(self.page.count("Llama 3.2 1B"), 1)

    def test_tables_1_and_3_run_from_fewest_points_lost_in_system_c(self):
        for heading, rows, c_col in (
            ("Table 1", self.models, 3),
            ("Table 3", self.between, 2),
        ):
            c = [float(first_number(r[c_col])) for r in rows]
            self.assertEqual(c, sorted(c), heading)

    def test_every_points_column_says_percentage_points_lost(self):
        for heading in ("## Table 1.", "## Table 2.", "## Table 3.", "## Table 4."):
            lines = self.page.split(heading, 1)[1].splitlines()
            header = next(line for line in lines if line.startswith("|"))
            self.assertIn("percentage points lost", header.lower(), heading)


@unittest.skipUnless(importlib.util.find_spec("numpy"), "needs numpy")
class RebuildTest(unittest.TestCase):
    def test_the_committed_page_is_what_the_script_writes(self):
        sys.path.insert(0, str(STUDY / "exec_summary"))
        import build_at_a_glance as ag

        self.assertEqual(ag.build(), PAGE.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
