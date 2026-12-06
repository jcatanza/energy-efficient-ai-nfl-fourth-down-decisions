"""Tests for the scoring of all 449 plays: equal_weights/plays449.py and the --plays 449 run of
score_equal_weights.py. The new replies here are stand-ins, written by the tests."""

import json
import shutil
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1] / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY / "equal_weights"))
sys.path.insert(0, str(STUDY / "colab"))
sys.path.insert(0, str(STUDY / "all_replies"))
sys.path.insert(0, str(STUDY / "energy"))
LU = Path(__file__).resolve().parents[1] / "checkpoint8" / "test-results-and-graphs"
sys.path.insert(0, str(LU))

try:
    import plays449 as p
except ImportError:  # the scorers need numpy and the study's other packages
    p = None
try:
    import make_qwen35_notebook as mq35
    import make_qwen_notebook as mq
except ImportError:  # the notebook builders need nbformat
    mq = None


def write_stand_ins(folder, key):
    """A reply for every planned call and every order-test call, each naming the best action."""
    files = [(f[0], f[3]) for f in p.planned_files(folder)]
    files += [
        (c["output"], p.rx.expected_keys(c))
        for c in p.rx.plan(out=folder)
        if c["output"].parent.name == "order_test"
    ]
    for path, expected in files:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as fh:
            for model, case, condition, seed in sorted(expected):
                record = {
                    "model_id": model,
                    "case_id": case,
                    "condition": condition,
                    "seed": seed,
                    "outcome": "ok",
                    "recommended_action": key[case]["best"],
                    "rationale": "A stand-in.",
                    # A real record's call ID, which tells a call from its twin in another order.
                    "generation_id": f"stand-in-{path.name}-{case}-{condition}-{seed}-{model}",
                    "call_error": None,
                }
                fh.write(json.dumps(record) + "\n")


@unittest.skipIf(p is None, "the scorers' packages are not installed")
class PlanTests(unittest.TestCase):
    def test_every_new_call_but_the_order_test_is_expected(self):
        files = p.planned_files()
        # run_extra_plays.py's 58,109 calls and Colab's 8,337, less the order test's 596.
        self.assertEqual(sum(len(f[3]) for f in files), 58109 + 8337 - 596)
        self.assertEqual(len({f[0] for f in files}), len(files))
        self.assertEqual(Counter(f[2] for f in files)["rerun"], 8)
        self.assertEqual(sum(len(f[3]) for f in files if f[2] == "rerun"), 4512)

    @unittest.skipIf(mq is None, "nbformat is not installed")
    def test_the_colab_files_are_the_notebooks(self):
        run_sets = mq.build("0" * 40).cells[1].source
        sources = run_sets + mq35.build("0" * 40, "extra").cells[1].source
        for path, _, _, expected in p.planned_files():
            if path.parent.name == "colab":
                line = next(x for x in sources.splitlines() if f"'{path.name}'" in x
                            or f'"{path.name}"' in x)
                self.assertIn(str(len(expected)), line, path.name)

    def test_every_record_file_in_the_extra_folder_is_known(self):
        known = {f[0] for f in p.planned_files()}
        known |= {
            c["output"] for c in p.rx.plan() if c["output"].parent.name == "order_test"
        }
        known |= {c["output"] for c in p.rx.plan(pilot=True)}
        found = set(p.EXTRA.rglob("*.jsonl"))
        self.assertEqual(sorted(found - known), [])

    def test_the_449_plays_are_150_close_150_between_and_149_clear(self):
        key, (n_actions, kinds, games) = p.load_info()
        self.assertEqual(len(key), p.N_PLAYS)
        self.assertEqual(
            Counter(kinds.values()), {"close": 150, "between": 150, "clear": 149}
        )
        self.assertEqual(set(games), set(key))
        self.assertEqual(set(n_actions), set(key))


@unittest.skipIf(p is None, "the scorers' packages are not installed")
class LoadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key, _ = p.load_info()
        cls.root = Path(tempfile.mkdtemp())
        write_stand_ins(cls.root, cls.key)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.root)

    def damaged(self, change):
        """A copy of the stand-ins with change(lines) applied to one file."""
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder)
        shutil.copytree(self.root, folder, dirs_exist_ok=True)
        path = p.planned_files(folder)[0][0]
        lines = path.read_text("utf-8").splitlines()
        path.write_text("".join(f"{x}\n" for x in change(lines)), "utf-8")
        return folder

    def test_a_call_without_a_reply_stops_the_load(self):
        folder = self.damaged(lambda lines: lines[1:])
        with self.assertRaisesRegex(ValueError, "1 calls have no reply"):
            p.load_new(self.key, folder)
        _, gaps = p.load_new(self.key, folder, partial=True)
        self.assertEqual(list(gaps.values()), [1])

    def test_a_failed_latest_record_is_no_reply(self):
        def fail(lines):
            record = json.loads(lines[0])
            record.update(outcome="call_error", call_error="ReadTimeout")
            return [*lines, json.dumps(record)]

        with self.assertRaisesRegex(ValueError, "1 calls have no reply"):
            p.load_new(self.key, self.damaged(fail))

    def test_a_call_the_file_should_not_hold_is_an_error(self):
        def stray(lines):
            record = json.loads(lines[0])
            record["seed"] = 99
            return [*lines, json.dumps(record)]

        with self.assertRaisesRegex(ValueError, "should not hold"):
            p.load_new(self.key, self.damaged(stray))

    def test_all_449_plays_are_scored_and_the_rerun_replaces_the_earlier_replies(self):
        ew = p.ew
        result = ew.scores(n=200, plays=449, extra=self.root)
        rel = {(r["model"], r["cond"]): r for r in result["reliability"]}
        self.assertEqual(len(rel), 54)
        # A play is left out only for an invalid earlier reply: every stand-in is valid. So each
        # row misses as many plays as on the 300, and the rerun's rows miss none.
        earlier = {
            (r["model"], r["cond"]): r for r in ew.scores(n=200)["reliability"]
        }
        for (model, cond), r in rel.items():
            rerun = model == p.rx.RERUN_MODEL and cond in p.RERUN_CONDITIONS
            missed = 0 if rerun else 300 - earlier[(model, cond)]["plays"]
            self.assertEqual(449 - r["plays"], missed, (model, cond))
        self.assertEqual(len(result["h1"]), 20)
        self.assertEqual({r["plays"] for r in result["benchmarks"]}, {449})
        self.assertEqual(len(result["benchmarks"]), 5)
        # Every stand-in names the best action. gpt-oss-20b's earlier D and E replies are
        # replaced by the rerun's stand-ins, so those two give up nothing on all 449 plays.
        for cond in p.RERUN_CONDITIONS:
            self.assertEqual(rel[(p.rx.RERUN_MODEL, cond)]["point"], 0.0)
            # Another model keeps its earlier replies, which are not all the best action.
            self.assertGreater(rel[("google/gemma-3-4b-it", cond)]["point"], 0.0)
        # The rerun leaves gpt-oss-20b's other conditions as they were.
        self.assertGreater(rel[(p.rx.RERUN_MODEL, "none")]["point"], 0.0)
        page = ew.page(result)
        self.assertIn("150 close, 150 between and 149 clear plays", page)
        self.assertIn("(449 at most)", page)
        self.assertIn("study log entry 80", page)

    def test_the_order_test_and_the_copying_check_take_all_449_plays(self):
        import condition_c_copying as copying
        import score_order_test as order

        rows, n_records, _ = order.scores(n=200, plays=449, extra=self.root)
        self.assertEqual({r["plays"] for r in rows}, {449})
        # 1,200 earlier new-order calls and 596 on the extra plays.
        self.assertEqual(n_records, 1200 + 596)
        page = order.page(rows, n_records, Counter(), 449)
        self.assertIn("equal_weights_scores_449.md", page)

        key, info, sources = p.ew.load(449, self.root)
        values = p.ew.all_values(sources, info)
        top = p.ew.sg.top_expected_points()
        shares = copying.copying_rows(sources, values, top, info)
        self.assertEqual(len(shares), 10)
        self.assertIn(
            "equal_weights_scores_449.md",
            copying.page(shares, copying.ep_alone_figure(key, top, info[1]), 449),
        )

    def test_the_reply_table_of_the_new_runs(self):
        import build_all_replies as table

        rows = table.build_extra(self.root)
        self.assertEqual(len(rows), 58109 + 8337 - 596)
        self.assertEqual(set(rows[0]), set(table.FIELDS))
        sets = Counter(r["plays"] for r in rows)
        self.assertEqual(sets["200 test plays"], 3012)
        self.assertEqual(sets["100 between plays"], 1500)
        self.assertEqual(sets["149 extra plays"], 58109 + 8337 - 596 - 4512)
        rerun = [r for r in rows if r["plays"] != "149 extra plays"]
        self.assertEqual({r["system"] for r in rerun}, {"B+H", "C+H"})
        self.assertEqual({r["model_id"] for r in rerun}, {p.rx.RERUN_MODEL})

    def test_lu_zhus_programs_replace_the_same_replies_and_write_apart(self):
        import final_report_results as report
        import scenario_labels

        for model, system, gone in (
            (p.rx.RERUN_MODEL, "B+H", True),
            (p.rx.RERUN_MODEL, "C+H", True),
            (p.rx.RERUN_MODEL, "C", False),
            ("google/gemma-3-4b-it", "B+H", False),
        ):
            row = {"model_id": model, "system": system}
            self.assertEqual(report.replaced_by_rerun(row), gone, row)
        here = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, here)
        self.assertEqual(scenario_labels.results_folder(here, 300), here)
        self.assertEqual(scenario_labels.results_folder(here, 449), here / "plays_449")
        with self.assertRaises(ValueError):
            scenario_labels.results_folder(here, 301)

    def test_the_energy_estimate_rests_on_the_replies_the_scorer_reads(self):
        try:
            import estimate_energy as energy
        except ImportError:
            self.skipTest("ecologits is not installed")
        raw = energy.paper_replies(449, self.root)  # raises if a cell differs from the scorer's
        self.assertEqual(len(raw), 54)
        extra = [
            session["replies"].removeprefix("extra/colab/")
            for session in energy.EXTRA_SESSIONS
        ]
        # Each Colab file of the new runs belongs to exactly one measured session.
        for path, *_ in p.planned_files(self.root):
            if path.parent.name == "colab":
                self.assertEqual(sum(path.match(pattern) for pattern in extra), 1, path.name)
        self.assertIn("Not yet approved", " ".join(energy.paper_wording(449)))
        self.assertIn(energy.PAPER_WORDING, energy.paper_wording(300))

    def test_the_efficiency_program_keeps_the_new_colab_sessions_apart(self):
        sys.path.insert(0, str(LU / "computational_effeciency_analysis"))
        import computational_effeciency_analysis as eff

        sessions = {
            path.name: eff.session_id(f"extra/colab/{path.name}", 0.0, 0.0)
            for path, *_ in p.planned_files()
            if path.parent.name == "colab"
        }
        self.assertEqual(set(sessions.values()), set(eff.EXTRA_SESSIONS))
        for name, session in sessions.items():
            part = "abc" if "_abc_" in name else "de"
            model = "qwen35" if "qwen35" in name else "qwen25"
            self.assertEqual(session, f"extra_{model}_{part}", name)
        # An earlier Colab file keeps its session.
        self.assertEqual(
            eff.session_id("trial_heuristics_200_usual_qwen_colab.jsonl", 0.0, 0.0),
            "qwen25_rules",
        )

    def test_the_checks_read_lu_zhus_files_of_the_same_plays(self):
        import game_sampling_check as gs

        self.assertEqual(gs.lu_files(300), (gs.LU_PLAYS, gs.LU_RESULTS))
        for path, earlier in zip(gs.lu_files(449), gs.lu_files(300)):
            self.assertEqual(path, gs.LU / "plays_449" / earlier.name)

    def test_the_449_files_sit_beside_the_300_ones(self):
        out = p.ew.results_path(p.ew.OUT_MD, 449)
        self.assertEqual(out.name, "equal_weights_scores_449.md")
        self.assertEqual(p.ew.results_path(p.ew.OUT_MD, 300), p.ew.OUT_MD)
        with self.assertRaises(ValueError):
            p.ew.load(301)


if __name__ == "__main__":
    unittest.main()
