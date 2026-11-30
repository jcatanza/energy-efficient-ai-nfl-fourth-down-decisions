"""
Offline tests for the two heuristics trials (study log entry 54).

rules_page/build_heuristics_prompts.py writes two prompts into every case file: "heuristics_b",
system B's prompt plus the frozen heuristics page, and "heuristics_c", system C's prompt plus the
same page. run_trial.py runs them only when --conditions names them, and its --pin option moves
one model to another host for one run. These tests check that the committed case files equal a
fresh build, that each prompt is its base prompt with the page added once, and that a pin
override changes only the model it names.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "rules_page"))

import build_heuristics_prompts as bh  # noqa: E402
import run_trial as rt  # noqa: E402


class PromptTests(unittest.TestCase):
    def test_every_case_file_holds_both_prompts_built_from_its_own_b_and_c(self):
        page = bh.page_text()
        total = 0
        for path in bh.CASE_FILES:
            for case in json.loads(path.read_text(encoding="utf-8"))["cases"]:
                for cond, base in bh.CONDITIONS.items():
                    prompt = case["prompts"][cond]
                    self.assertEqual(
                        prompt.count(page), 1, (path.name, case["case_id"])
                    )
                    # Taking the page block out gives back the base prompt exactly.
                    self.assertEqual(
                        prompt.replace("\n\n" + page, "", 1),
                        case["prompts"][base],
                        (path.name, case["case_id"], cond),
                    )
                    total += 1
        # Four files each for the 200 test plays, the 100 between plays and the 149 extra plays,
        # two prompts for each case.
        self.assertEqual(
            total, 2 * (200 + 200 + 102 + 102 + 100 + 50 + 50 + 50 + 149 + 50 + 99 + 99)
        )

    def test_the_page_comes_after_the_situation_and_before_the_reply_format(self):
        page = bh.page_text()
        case = json.loads(bh.CASE_FILES[0].read_text(encoding="utf-8"))["cases"][0]
        b, c = case["prompts"]["heuristics_b"], case["prompts"]["heuristics_c"]
        self.assertLess(b.index("Game situation:"), b.index(page))
        self.assertLess(c.index("Estimates from a statistical model:"), c.index(page))
        for prompt in (b, c):
            self.assertLess(prompt.index(page), prompt.index(bh.REPLY))
        self.assertTrue(page.startswith("Rules of thumb for fourth down:"))

    def test_the_committed_case_files_equal_a_fresh_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            copies = []
            for i, path in enumerate(bh.CASE_FILES):
                copy = Path(tmp) / f"{i}_{path.name}"
                shutil.copy(path, copy)
                copies.append(copy)
            bh.add_prompts(files=copies)
            for path, copy in zip(bh.CASE_FILES, copies):
                self.assertEqual(copy.read_bytes(), path.read_bytes(), path.name)

    def test_a_prompt_without_one_reply_format_or_with_the_page_stops_the_build(self):
        page = bh.page_text()
        with self.assertRaises(ValueError):
            bh.with_heuristics("no reply format here", page)
        with self.assertRaises(ValueError):
            bh.with_heuristics("x" + bh.REPLY + "y" + bh.REPLY, page)
        built = bh.with_heuristics("situation" + bh.REPLY + " ...", page)
        with self.assertRaises(ValueError):
            bh.with_heuristics(built, page)


class RunnerTests(unittest.TestCase):
    def test_the_trials_run_only_when_named(self):
        for cond in bh.CONDITIONS:
            self.assertNotIn(cond, rt.CONDITIONS)
            self.assertIn(cond, rt.EXTRA_CONDITIONS)
        for path in bh.CASE_FILES:
            cases = rt.load_cases(path, tuple(bh.CONDITIONS))
            self.assertTrue(cases)

    def test_a_pin_override_changes_only_the_model_it_names(self):
        models = tuple(
            m
            for m in rt.ALL_MODELS
            if m[0] in ("openai/gpt-oss-20b", "google/gemma-3-4b-it")
        )
        pinned = dict(rt.apply_pins(models, ["openai/gpt-oss-20b=dekallm/bf16"]))
        self.assertEqual(pinned["openai/gpt-oss-20b"], ("dekallm/bf16",))
        self.assertEqual(
            pinned["google/gemma-3-4b-it"], dict(models)["google/gemma-3-4b-it"]
        )
        # The model table keeps the pin of the earlier runs.
        self.assertEqual(dict(rt.ALL_MODELS)["openai/gpt-oss-20b"], ("deepinfra/bf16",))
        two = dict(
            rt.apply_pins(models, ["openai/gpt-oss-20b=dekallm/bf16, parasail/fp4"])
        )
        self.assertEqual(two["openai/gpt-oss-20b"], ("dekallm/bf16", "parasail/fp4"))

    def test_a_bad_or_unknown_pin_is_refused(self):
        models = tuple(m for m in rt.ALL_MODELS if m[0] == "openai/gpt-oss-20b")
        for bad in ("openai/gpt-oss-20b", "openai/gpt-oss-20b=", "=dekallm/bf16"):
            with self.assertRaises(ValueError):
                rt.apply_pins(models, [bad])
        with self.assertRaises(ValueError):
            rt.apply_pins(models, ["google/gemma-3-4b-it=deepinfra/bf16"])

    def test_the_plan_sends_the_pinned_host(self):
        models = rt.apply_pins(
            tuple(m for m in rt.ALL_MODELS if m[0] == "openai/gpt-oss-20b"),
            ["openai/gpt-oss-20b=dekallm/bf16"],
        )
        cases = rt.load_cases(bh.CASE_FILES[0], tuple(bh.CONDITIONS))[:2]
        jobs = rt.plan(cases, models, tuple(bh.CONDITIONS), (1,))
        self.assertEqual(len(jobs), 4)
        self.assertEqual({tuple(j["provider_pin"]) for j in jobs}, {("dekallm/bf16",)})
        self.assertEqual({j["condition"] for j in jobs}, set(bh.CONDITIONS))


if __name__ == "__main__":
    unittest.main()
