"""
Offline tests for real_mix/score_heuristics.py, the heuristics trials' five questions, and for
the trial files it reads.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import collections
import json
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "real_mix"))
sys.path.insert(0, str(STUDY / "all_replies"))
sys.path.insert(0, str(STUDY))

import build_all_replies as ar  # noqa: E402
import run_trial as rt  # noqa: E402
import score_heuristics as h  # noqa: E402

try:
    import numpy  # noqa: F401

    HAVE_NUMPY = True
except ImportError:
    HAVE_NUMPY = False

PAGE = STUDY / "results" / "heuristics_scores.md"
# Each part's calls per model: plays x two trials x three seeds (rules_page/run_heuristics_trials.sh).
PART_CALLS = {
    "trial_heuristics_200_usual.jsonl": 1200,
    "trial_heuristics_between_usual.jsonl": 600,
    "trial_heuristics_200_reversed.jsonl": 588,
    "trial_heuristics_200_rotation2.jsonl": 612,
    "trial_heuristics_200_rotation3.jsonl": 612,
    "trial_heuristics_between_reordered.jsonl": 300,
    "trial_heuristics_between_rotation2.jsonl": 300,
    "trial_heuristics_between_rotation3.jsonl": 300,
}


class PlanTests(unittest.TestCase):
    def test_the_plan_names_nine_models_and_each_count_holds_nine_tests(self):
        models = h.models()
        self.assertEqual(len(models), 9)
        self.assertEqual(h.COUNT, len(models))
        self.assertNotIn(
            "qwen/qwen3.5-9b", models
        )  # reasoning on: left out by the plan
        self.assertIn("qwen/qwen3.5-9b#reasoning-off", models)
        self.assertIn("qwen/qwen-2.5-7b-instruct", models)

    def test_each_trial_adds_the_heuristics_to_its_own_system(self):
        self.assertEqual(h.TRIALS["B"], ("heuristics_b", "none"))
        self.assertEqual(h.TRIALS["C"], ("heuristics_c", "components"))
        for cond, _ in h.TRIALS.values():
            self.assertIn(cond, rt.EXTRA_CONDITIONS)

    def test_the_all_replies_list_names_the_files_the_scorer_reads(self):
        read = {name for names in h.FILES.values() for name in names}
        self.assertEqual(read, ar.HEURISTICS_PENDING)
        self.assertEqual(
            {n for names in h.OPENROUTER_FILES.values() for n in names}, set(PART_CALLS)
        )


class TrialFileTests(unittest.TestCase):
    """The committed OpenRouter files: every planned call has a valid-or-final record."""

    def test_every_openrouter_model_has_every_call_and_no_call_error_left(self):
        openrouter = [m for m in h.models() if m != "qwen/qwen-2.5-7b-instruct"]
        for name, calls in PART_CALLS.items():
            latest = {}
            for line in (ar.RESULTS / name).read_text(encoding="utf-8").splitlines():
                if line.strip():
                    r = json.loads(line)
                    latest[rt.job_key(r)] = r
            per_model = collections.Counter(r["model_id"] for r in latest.values())
            self.assertEqual(set(per_model), set(openrouter), name)
            for model in openrouter:
                self.assertEqual(per_model[model], calls, f"{name} {model}")
            errors = [r for r in latest.values() if r["outcome"] == "call_error"]
            self.assertEqual(errors, [], name)
            conds = {r["condition"] for r in latest.values()}
            self.assertEqual(conds, {"heuristics_b", "heuristics_c"}, name)


class SystemHChoiceTests(unittest.TestCase):
    def test_system_h_takes_an_offered_action_whose_deficit_is_its_value(self):
        choice = h.system_h_choices()
        values = h.srm.system_h_values()
        self.assertEqual(set(choice), set(values))
        self.assertEqual(len(choice), 300)
        for path in (h.sc.KEY_200, h.srm.KEY_BETWEEN):
            for p in h.srm.sr.load_2026(path):
                self.assertEqual(p["deficit"][choice[p["id"]]], values[p["id"]])

    def test_follows_counts_only_valid_replies_of_that_model_and_trial(self):
        choice = {"c1": "punt", "c2": "go_for_it"}

        def r(model, cond, case, chosen, outcome="ok"):
            return {
                "model_id": model,
                "condition": cond,
                "case_id": case,
                "chosen": chosen,
                "outcome": outcome,
            }

        rows = {
            "usual": [
                r("m", "heuristics_b", "c1", "punt"),
                r("m", "heuristics_b", "c2", "punt"),
                r("m", "heuristics_b", "c2", None, outcome="not_json"),
                r("m", "heuristics_c", "c1", "punt"),
                r("other", "heuristics_b", "c1", "punt"),
            ],
            "reversed": [r("m", "heuristics_b", "c2", "go_for_it")],
        }
        self.assertEqual(h.follows(rows, "m", "heuristics_b", choice), (2, 3))


class ReliabilityTableTests(unittest.TestCase):
    FIG_PASS = (0.20, 0.10, 0.30, 0.0, 0)  # no redraw reaches the critical value
    FIG_FAIL = (1.30, 1.10, 1.50, 1.0, 0)

    def rows(self, n, fig):
        return [(m, self.FIG_FAIL, fig, 0, (1, 2)) for m in h.models()[:n]]

    def test_the_rows_and_the_waiting_models_must_add_up_to_nine(self):
        with self.assertRaises(ValueError):
            h.reliability_table(self.rows(7, self.FIG_PASS), [], "B")

    def test_a_waiting_model_enters_the_count_at_p_1(self):
        # Eight passes and one model still to come: Holm's first step multiplies the bound
        # 1/10,000 by nine, so every pass stays under 0.025.
        table = h.reliability_table(self.rows(8, self.FIG_PASS), [h.models()[8]], "B")
        self.assertEqual(table.count("| yes (p < 0.001) |"), 8)

    def test_a_row_with_no_p_value_stops_the_table(self):
        nan = (math.nan,) * 5
        with self.assertRaises(ValueError):
            h.reliability_table(self.rows(9, nan), [], "B")


@unittest.skipUnless(HAVE_NUMPY, "numpy is needed for the redraws")
class CommittedPageTests(unittest.TestCase):
    def test_the_committed_page_equals_a_fresh_build(self):
        self.assertEqual(h.report(), PAGE.read_text(encoding="utf-8"))


class CommittedFiguresTests(unittest.TestCase):
    def test_the_committed_page_holds_the_figures_the_study_log_quotes(self):
        text = PAGE.read_text(encoding="utf-8")
        for line in (
            "System H itself gives up **0.22 (0.13 to 0.32)** on the same 300 plays",
            "| Granite 4.2 8B | -0.82 (-1.00 to -0.65) | p < 0.001 | yes (p < 0.002) |",
            "| Gemma 3 4B | +0.41 (+0.26 to +0.56) | p < 0.001 | yes (p < 0.002) |",
            "| gpt-oss-20b | +0.03 (+0.01 to +0.06) | p = 0.008 | yes (p = 0.042) |",
            "| Gemma 4 26B A4B | +0.00 (-0.07 to +0.08) | p = 0.999 | no (p = 1.000) |",
            "Models still to come: Qwen 2.5 7B.",
        ):
            self.assertIn(line, text)


if __name__ == "__main__":
    unittest.main()
