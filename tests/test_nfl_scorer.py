"""
Offline tests for checkpoint7/nfl-fourth-down/score_trial.py. The scoring tests use small made-up
data with answers worked out by hand. The permutation tests need numpy and are skipped without it.

Run from the repo root:
    python -m unittest discover -s tests -v
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUN_DIR = ROOT / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(RUN_DIR))

import score_trial as st  # noqa: E402

try:
    import numpy  # noqa: F401

    HAVE_NUMPY = True
except ImportError:
    HAVE_NUMPY = False

# Case x: the try is best at 60.0%; the field goal gives up 3.0 points, the punt 8.0.
# Case y (two actions): the field goal is best at 50.0%; the try gives up 1.5 points.
KEY_FILE = {
    "cases": [
        {
            "case_id": "x",
            "kind": "clear",
            "coach_action": "punt",
            "win_probability": {
                "try_for_first_down": 0.60,
                "field_goal": 0.57,
                "punt": 0.52,
            },
        },
        {
            "case_id": "y",
            "kind": "close",
            "coach_action": "punt",
            "win_probability": {"try_for_first_down": 0.485, "field_goal": 0.50},
        },
    ]
}


def make_key():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "key.json"
        p.write_text(json.dumps(KEY_FILE))
        return st.load_key(p)


def rec(case, action, outcome="ok", model="m", cond="none", seed=1):
    return {
        "model_id": model,
        "case_id": case,
        "condition": cond,
        "seed": seed,
        "outcome": outcome,
        "recommended_action": action if outcome == "ok" else None,
    }


class Scoring(unittest.TestCase):
    def setUp(self):
        self.key = make_key()

    def test_key_deficits_and_best_action(self):
        x, y = self.key["x"], self.key["y"]
        self.assertEqual(x["best"], "try_for_first_down")
        self.assertAlmostEqual(x["deficit"]["field_goal"], 3.0)
        self.assertAlmostEqual(x["deficit"]["punt"], 8.0)
        self.assertEqual(y["best"], "field_goal")
        self.assertAlmostEqual(y["deficit"]["try_for_first_down"], 1.5)

    def test_valid_replies(self):
        rows = st.score_calls(
            [
                rec("x", "field_goal"),
                rec("x", "try_for_first_down", seed=2),
                rec("y", "field_goal"),
            ],
            self.key,
        )
        self.assertEqual([r["deficit_pp"] for r in rows], [3.0, 0.0, 0.0])
        self.assertEqual([r["match"] for r in rows], [False, True, True])

    def test_invalid_reply_has_no_deficit_but_a_worst_case(self):
        rows = st.score_calls(
            [rec("x", None, "bad_action"), rec("x", "field_goal", seed=2)], self.key
        )
        self.assertIsNone(rows[0]["deficit_pp"])
        self.assertIsNone(rows[0]["match"])
        self.assertEqual(rows[0]["worst_pp"], 8.0)
        s = st.summarize(rows)
        self.assertEqual((s["calls"], s["valid"]), (2, 1))
        self.assertAlmostEqual(s["deficit"], 3.0)  # valid replies only
        self.assertAlmostEqual(s["deficit_invalid_worst"], 5.5)  # (8.0 + 3.0) / 2
        self.assertAlmostEqual(s["best_share"], 0.0)
        self.assertAlmostEqual(s["best_share_invalid_wrong"], 0.0)

    def test_summary_by_kind(self):
        rows = st.score_calls(
            [rec("x", "punt"), rec("y", "try_for_first_down")], self.key
        )
        self.assertAlmostEqual(st.summarize(rows, "clear")["deficit"], 8.0)
        self.assertAlmostEqual(st.summarize(rows, "close")["deficit"], 1.5)
        self.assertAlmostEqual(st.summarize(rows)["deficit"], 4.75)

    def test_an_action_the_case_does_not_offer_is_refused(self):
        with self.assertRaises(ValueError):
            st.score_calls([rec("y", "punt")], self.key)

    def test_fixed_strategies(self):
        f = st.fixed_strategies(self.key)
        # random pick: x averages (0 + 3 + 8) / 3, y averages (1.5 + 0) / 2
        self.assertAlmostEqual(
            f["Random pick among the offered actions"](None)[0], (11 / 3 + 0.75) / 2
        )
        self.assertEqual(f["Always try for a first down"](None), (0.75, 2))
        self.assertEqual(f["Always kick the field goal"](None)[1], 2)
        self.assertEqual(f["Always punt (plays offering a punt)"](None), (8.0, 1))
        # the coach punted in both plays; the punt is offered only in x
        coach = f["Coach's real choice (plays where it was an offered action)"]
        self.assertEqual(coach(None), (8.0, 1))
        self.assertEqual(coach("close")[1], 0)

    def test_latest_record_wins(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "r.jsonl"
            first = {**rec("x", None, "bad_action"), "call_error": "HTTP 400"}
            again = rec("x", "field_goal")
            p.write_text("".join(json.dumps(r) + "\n" for r in (first, again)))
            got = st.load_latest(p)
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0]["outcome"], "ok")


class ModelOrder(unittest.TestCase):
    def test_models_sort_by_size_then_name(self):
        ids = [
            "meta-llama/llama-3.1-8b-instruct",
            "cohere/command-r7b-12-2024",
            "google/gemma-3-4b-it",
        ]
        rows = [{"model_id": m} for m in ids]
        self.assertEqual(
            st.models_by_size(rows),
            [
                "google/gemma-3-4b-it",
                "cohere/command-r7b-12-2024",
                "meta-llama/llama-3.1-8b-instruct",
            ],
        )


class Holm(unittest.TestCase):
    def test_holm(self):
        # sorted: 0.01*3 = 0.03, 0.02*2 = 0.04, 0.03*1 = 0.03 -> raised to 0.04 to stay in order
        self.assertEqual(
            [round(p, 4) for p in st.holm([0.03, 0.01, 0.02])], [0.04, 0.03, 0.04]
        )
        self.assertEqual(
            st.holm([0.6, 0.9]), [1.0, 1.0]
        )  # the running maximum keeps the order


@unittest.skipUnless(HAVE_NUMPY, "numpy is not installed")
class PairedTest(unittest.TestCase):
    def test_no_difference_gives_p_of_one(self):
        t = st.paired_test(
            {"a": 1.0, "b": 2.0}, {"a": 1.0, "b": 2.0}, n_flips=500, n_boot=500
        )
        self.assertEqual((t["n"], t["diff"], t["p"]), (2, 0.0, 1.0))

    def test_clear_difference_is_small_p_and_interval_excludes_zero(self):
        a = {f"c{i}": 1.0 + 0.01 * i for i in range(30)}
        b = {k: v + 2.0 for k, v in a.items()}
        t = st.paired_test(a, b, n_flips=4000, n_boot=2000)
        self.assertAlmostEqual(t["diff"], -2.0)
        self.assertLess(t["p"], 0.001)
        self.assertLess(t["hi"], 0.0)

    def test_only_plays_in_both_are_used(self):
        t = st.paired_test({"a": 1.0, "b": 5.0}, {"a": 3.0}, n_flips=200, n_boot=200)
        self.assertEqual((t["n"], t["diff"]), (1, -2.0))
        self.assertEqual(st.paired_test({}, {"a": 1.0})["n"], 0)

    def test_same_seed_same_answer(self):
        a = {f"c{i}": float(i % 7) for i in range(20)}
        b = {f"c{i}": float(i % 5) for i in range(20)}
        self.assertEqual(
            st.paired_test(a, b, n_flips=1000, n_boot=500),
            st.paired_test(a, b, n_flips=1000, n_boot=500),
        )


@unittest.skipUnless(HAVE_NUMPY, "numpy is not installed")
class SavedFiles(unittest.TestCase):
    def test_real_results_score_all_3150_calls(self):
        if not (st.RESULTS.exists() and st.KEY.exists()):
            self.skipTest("results or key not present")
        key = st.load_key()
        rows = st.score_calls(st.load_latest(), key)
        self.assertEqual(len(rows), 3150)
        self.assertEqual({r["model_id"] for r in rows} - set(st.SIZE_B), set())
        self.assertEqual(
            sum(r["outcome"] == "ok" for r in rows),
            sum(r["deficit_pp"] is not None for r in rows),
        )
        # a deficit is never negative: no action beats the best one
        self.assertTrue(
            all(r["deficit_pp"] >= 0 for r in rows if r["deficit_pp"] is not None)
        )


if __name__ == "__main__":
    unittest.main()
