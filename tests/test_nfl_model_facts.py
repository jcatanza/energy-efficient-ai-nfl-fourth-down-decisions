"""
Offline tests for checkpoint7/nfl-fourth-down/models/model_facts.py and its facts file.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "models"))
sys.path.insert(0, str(STUDY))

import model_facts as mf  # noqa: E402
import run_trial as rt  # noqa: E402
import score_trial as st  # noqa: E402


class ModelFactsTests(unittest.TestCase):
    def setUp(self):
        self.facts = json.loads(mf.FACTS.read_text(encoding="utf-8"))["models"]

    def test_every_run_model_has_facts(self):
        # The reasoning-off control shares Qwen3.5-9B's weights, so it has no entry of its own.
        run = {m for m, _ in rt.ALL_MODELS if m not in rt.REASONING_OFF}
        self.assertEqual(set(self.facts), run)

    def test_quantization_from_host_tag(self):
        self.assertEqual(mf.quantization("deepinfra/fp8"), "fp8")
        self.assertIsNone(mf.quantization("phala"))
        self.assertIsNone(mf.quantization("mistral/eu"))

    def test_sizes_agree_with_table_1_except_ministral(self):
        for m, b in st.SIZE_B.items():
            got = self.facts[m]["parameters"] / 1e9
            if m == "mistralai/ministral-8b-2512":
                self.assertAlmostEqual(got, 8.92, places=2)
            else:
                self.assertAlmostEqual(got, b, delta=0.05)

    def test_open_weights_match_published_sizes(self):
        for f in self.facts.values():
            self.assertEqual(f["open_weights"], f["parameters"] is not None)


if __name__ == "__main__":
    unittest.main()
