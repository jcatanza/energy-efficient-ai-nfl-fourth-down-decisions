"""
Offline tests for checkpoint7/nfl-fourth-down/paper_emc2/supplement.py, which writes the EMC2 paper's supplement
(SUPPLEMENT.md beside it): each model's identifier, host and settings.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "checkpoint7" / "nfl-fourth-down" / "paper_emc2"
SPEC = importlib.util.spec_from_file_location("supplement", FOLDER / "supplement.py")
sup = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sup)


class TestSupplement(unittest.TestCase):
    def test_every_configuration_of_the_paper_has_a_row(self):
        text = (FOLDER / "SUPPLEMENT.md").read_text(encoding="utf-8")
        self.assertEqual(len(sup.CONFIGS), 12)
        for label, model in sup.CONFIGS:
            self.assertIn(f"| {label} | `{sup.rt.API_MODEL.get(model, model)}`", text)
        self.assertIn("after we had seen first results", text)

    def test_the_number_format_comes_from_the_pin(self):
        self.assertEqual(sup.number_format("meta-llama/llama-3.1-8b-instruct", "DeepInfra"), "fp8")
        self.assertEqual(sup.number_format("meta-llama/llama-3.1-8b-instruct", "CoreWeave"), "bf16")
        self.assertEqual(sup.number_format("mistralai/ministral-8b-2512", "Mistral"), "not stated")
        with self.assertRaises(ValueError):
            sup.number_format("mistralai/ministral-8b-2512", "DeepInfra")

    def test_every_colab_run_has_a_named_card(self):
        runs = sorted(p.relative_to(sup.RESULTS).as_posix() for p in sup.RESULTS.rglob("*.jsonl")
                      if p.name.endswith(("_qwen_colab.jsonl", "_qwen35_reasoning_colab.jsonl")))
        self.assertGreater(len(runs), 30)
        for run in runs:
            self.assertIn("NVIDIA", sup.colab_card(run), run)
        self.assertEqual(sup.colab_card("extra/colab/trial_extra_de_usual_qwen35_reasoning_colab.jsonl"),
                         "NVIDIA A100-SXM4-40GB")
        self.assertEqual(sup.colab_card("trial_heuristics_200_usual_qwen_colab.jsonl"), "NVIDIA A100-SXM4-40GB")


if __name__ == "__main__":
    unittest.main()
