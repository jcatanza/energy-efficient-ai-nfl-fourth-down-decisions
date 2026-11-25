"""Score every system on the 200 plays: the numbers for the next report.

Reads the answer key (cases_200/key.json) and the 200-play results in results/, and writes
results/scores_200.md and results/scored_calls_200.csv. It makes no call over the network.

The models fall into three groups:

    small       the seven small non-reasoning models, systems B, C and D. Qwen 2.5 7B's replies
                come from the Colab run, because OpenRouter answered only 1,259 of its 1,800
                calls; colab/compare_servers.py compares the two servers.
    reasoning   five small reasoning models, and Qwen3.5-9B with its reasoning switched off as a
                control, systems B, C and D.
    large       Claude Opus 5.5 and GPT-5.6 Sol, systems E and F.

Rules that need no language model are scored beside them: system A (nfl4th's own best action),
the strategies that ignore the situation, the coaches' real choices, and the trained models of
ml_baseline/.

A model's figure is the mean win probability given up over its valid replies, in percentage
points, as in the earlier reports. A second figure counts each invalid reply as the worst
offered action. A group's figure is the average of its models' figures, with the lowest and
highest model beside it.

Each 95% range redraws whole games 10,000 times, because the 200 plays come from 93 games and
plays from one game are alike. A difference between two systems of one model is paired by play:
each play gives the mean of its valid replies in one system minus the mean in the other, and
the range redraws games over those per-play differences.

A result counts only after the Holm adjustment for many comparisons, as in the Phase 2 report.
Each p-value comes from the same game redraws as the ranges. The Holm adjustment counts only
the models still in the study; the retired models (run_trial.RETIRED: Llama 3.2 1B, Llama 3.2
3B and Command R7B) keep their rows, outside the count. A difference is beyond luck when its
two-sided p-value, adjusted within its set, is under 0.05; the C-minus-B set holds the models
still in the study (F minus E for the large models), and the D-minus-B set the small and
reasoning ones. The reliability test is a statistical test: its one-sided p-value is the share
of redraws at or above the critical value. Before the Holm adjustment a model+system passes
when that p-value is under 0.025, the tail the range's upper end uses. After it, a model+system
is reliable if, and only if, its adjusted p-value, over all model+systems still in the study,
is under 0.025 (Joseph Catanzarite, 15 November 2026; study log open item 11).

A check recomputes Table 1 of the Phase 2 report from these files, on the 50 study plays
(c01 to c50), with Qwen 2.5 7B's OpenRouter replies as that report used them.

    python scores_200/score_200.py
"""

import csv
import json
import math
import statistics
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "ml_baseline"))

import run_trial as rt  # noqa: E402
import score_trial as st  # noqa: E402
import table_csvs  # noqa: E402
from ml_baseline import game_p, game_p_at_least, game_range  # noqa: E402

RESULTS = STUDY / "results"
KEY_200 = STUDY / "cases_200" / "key.json"
OUT_MD = RESULTS / "scores_200.md"
OUT_CSV = RESULTS / "scored_calls_200.csv"
ML_CHOICES = RESULTS / "ml_baseline_choices.csv"
QWEN = "qwen/qwen-2.5-7b-instruct"
STUDY_PLAYS = 50
TRY = "try_for_first_down"

SMALL = {
    "meta-llama/llama-3.2-1b-instruct": "Llama 3.2 1B",
    "meta-llama/llama-3.2-3b-instruct": "Llama 3.2 3B",
    "google/gemma-3-4b-it": "Gemma 3 4B",
    QWEN: "Qwen 2.5 7B",
    "cohere/command-r7b-12-2024": "Command R7B",
    "meta-llama/llama-3.1-8b-instruct": "Llama 3.1 8B",
    "mistralai/ministral-8b-2512": "Ministral 8B",
}
REASONING = {
    "qwen/qwen3.5-9b": "Qwen3.5-9B, reasoning on",
    "ibm-granite/granite-4.2-8b": "Granite 4.2 8B",
    "openai/gpt-oss-20b": "gpt-oss-20b",
    "google/gemma-4-26b-a4b-it": "Gemma 4 26B A4B",
    "nvidia/nemotron-3-nano-30b-a3b": "Nemotron 3 Nano 30B A3B",
}
CONTROL = {"qwen/qwen3.5-9b#reasoning-off": "Qwen3.5-9B, reasoning off (control)"}
LARGE = {
    "anthropic/claude-opus-5.5": "Claude Opus 5.5",
    "openai/gpt-5.6-sol": "GPT-5.6 Sol",
}
NAMES = {**SMALL, **REASONING, **CONTROL, **LARGE}
# The models each table lists for a group, in order; the control sits with the reasoning models.
LISTED = {
    "small": list(SMALL),
    "reasoning": [*REASONING, *CONTROL],
    "large": list(LARGE),
}
# Which file holds each group's replies. Qwen 2.5 7B is taken from the Colab file only.
SOURCES = {
    "small": [
        ("trial_200.jsonl", lambda m: m in SMALL and m != QWEN),
        ("trial_200_qwen_colab.jsonl", lambda m: m == QWEN),
    ],
    "reasoning": [
        ("trial_reasoning_200_qwen.jsonl", lambda m: m in REASONING),
        ("trial_reasoning_200_rest.jsonl", lambda m: m in REASONING or m in CONTROL),
    ],
    "large": [("trial_large_200.jsonl", lambda m: m in LARGE)],
}
SYSTEM = {
    "small": {"none": "B", "components": "C", "full": "D"},
    "reasoning": {"none": "B", "components": "C", "full": "D"},
    "large": {"none": "E", "components": "F"},
}
# The systems that only small models answer, by condition (run_trial.EXTRA_CONDITIONS): system G
# (study log entry 45) and the two heuristics trials, "B plus the heuristics" and "C plus the
# heuristics" (entry 54), and G without its two risk labels (Joseph Catanzarite, 25 November 2026).
EXTRA_SYSTEMS = {
    "risk": "G",
    "heuristics_b": "B+H",
    "heuristics_c": "C+H",
    "risk_no_labels": "G without labels",
}


def system_of(model_id, condition):
    """The system a call answers in: E and F for the large models; B, C, D, G, "G without
    labels", B+H and C+H for the rest."""
    if condition in EXTRA_SYSTEMS:
        if model_id in LARGE:
            raise ValueError(f"{model_id} is a large model, and {condition} is not its condition")
        return EXTRA_SYSTEMS[condition]
    return SYSTEM["large" if model_id in LARGE else "small"][condition]


GROUP_NAMES = {
    "small": "All seven small non-reasoning models, the three retired ones included",
    "reasoning": "Five small reasoning models",
    "large": "Claude Opus 5.5, GPT-5.6 Sol",
}
# Llama 3.2 1B's choices follow its random seed rather than the play (study log entry 11), so
# from 11 November 2026 the group figures for the paper leave it out. The rows with it stay,
# because the Phase 3 report quotes them.
LLAMA_1B = "meta-llama/llama-3.2-1b-instruct"
DIFF_ALPHA = 0.05  # a Holm-adjusted two-sided p under this is beyond luck
RELIABLE_ALPHA = 0.025  # the one-sided tail the 95% range's upper end uses
IN_STUDY_SMALL = "Small non-reasoning models still in the study"
INPUTS = {
    "none": "Nothing",
    "components": "The probability of making the first down and of making the field goal",
    "full": "nfl4th's win probability after each action",
}
# The Phase 2 report's Table 1 on the 50 study plays, the target of the check.
PHASE2 = {
    ("small", "none"): (2.16, 1.40, 2.93),
    ("small", "components"): (1.61, 0.91, 2.33),
    ("small", "full"): (1.60, 0.20, 2.82),
    ("large", "none"): (0.10, 0.17),
    ("large", "components"): (0.12, 0.16),
}


# ---------------------------------------------------------------- loading


def load_group(group, results=RESULTS):
    """The latest record of every call of the group's models, from the group's files."""
    recs = []
    for name, keep in SOURCES[group]:
        recs += [r for r in st.load_latest(results / name) if keep(r["model_id"])]
    seen = defaultdict(int)
    for r in recs:
        seen[(r["model_id"], r["case_id"], r["condition"], r["seed"])] += 1
    if any(n > 1 for n in seen.values()):
        raise ValueError(f"{group}: a call appears in two files")
    return recs


def games_of(path=KEY_200):
    return {
        k["case_id"]: k["game_id"]
        for k in json.loads(Path(path).read_text(encoding="utf-8"))["cases"]
    }


def is_study_play(case_id):
    return int(case_id[1:]) <= STUDY_PLAYS


# ---------------------------------------------------------------- scores


def model_scores(rows, games):
    """The figures for one model in one system, from its scored rows."""
    ok = [r for r in rows if r["outcome"] == "ok"]
    if not ok:
        return None
    vals, ids = [r["deficit_pp"] for r in ok], [games[r["case_id"]] for r in ok]
    given = game_range(vals, ids)
    worst = [r["deficit_pp"] if r["outcome"] == "ok" else r["worst_pp"] for r in rows]
    by_kind = {
        kind: st.mean([r["deficit_pp"] for r in ok if r["kind"] == kind])
        for kind in ("close", "clear")
    }
    return {
        "valid": len(ok),
        "calls": len(rows),
        "given": given,
        "p_over": game_p_at_least(vals, ids, st.CRITICAL_VALUE_PP),
        "worst": st.mean(worst),
        "best": sum(r["match"] for r in ok) / len(ok),
        "tries": sum(r["chosen"] == TRY for r in ok) / len(ok),
        "runs_same": run_agreement(ok),
        **by_kind,
    }


def run_agreement(ok):
    """(pairs of runs on one play that chose the same action, pairs), over valid replies."""
    by_play = defaultdict(list)
    for r in ok:
        by_play[r["case_id"]].append(r["chosen"])
    pairs = [(a, b) for chosen in by_play.values() for a, b in combinations(chosen, 2)]
    return sum(a == b for a, b in pairs), len(pairs)


def per_play_means(rows):
    acc = defaultdict(list)
    for r in rows:
        if r["outcome"] == "ok":
            acc[r["case_id"]].append(r["deficit_pp"])
    return {c: st.mean(v) for c, v in acc.items()}


def paired_diffs(rows_a, rows_b, games):
    """Per-play (mean in a) minus (mean in b) on the plays both have, with each play's game."""
    a, b = per_play_means(rows_a), per_play_means(rows_b)
    plays = sorted(set(a) & set(b))
    return [a[c] - b[c] for c in plays], [games[c] for c in plays]


def paired_difference(rows_a, rows_b, games):
    """Mean over plays of (play mean in a) minus (play mean in b), with a game-redraw range."""
    diffs, ids = paired_diffs(rows_a, rows_b, games)
    return len(diffs), game_range(diffs, ids)


def paired_game_test(rows_a, rows_b, games):
    """paired_difference plus the two-sided p-value from the same game redraws."""
    diffs, ids = paired_diffs(rows_a, rows_b, games)
    return len(diffs), game_range(diffs, ids), game_p(diffs, ids)


def split(rows):
    """model -> condition -> rows."""
    out = defaultdict(lambda: defaultdict(list))
    for r in rows:
        out[r["model_id"]][r["condition"]].append(r)
    return out


def group_figure(table, models, condition):
    """(average of the model figures, lowest, highest) for one system of one group."""
    vals = [table[m][condition]["given"][0] for m in models if table[m].get(condition)]
    return st.mean(vals), min(vals), max(vals)


def on_colab(r):
    return "localhost" in str(r.get("server") or "")


def usage(recs):
    """model -> its cost, time and tokens per call.

    The cost per 1,000 calls averages the calls that carry a billed cost. The calls on the 50
    study plays were copied from the first trial, which did not record costs, so they are left
    out; the count of priced calls says how many remain.
    """
    acc = defaultdict(list)
    for r in recs:
        acc[r["model_id"]].append(r)
    out = {}
    for m, rs in acc.items():
        priced = [r["cost_usd"] for r in rs if r.get("cost_usd") is not None]
        secs = [r["elapsed_s"] for r in rs if r.get("elapsed_s") is not None]
        toks = [r["output_tokens"] for r in rs if r.get("output_tokens") is not None]
        ins = [r["input_tokens"] for r in rs if r.get("input_tokens") is not None]
        out[m] = {
            "colab": all(on_colab(r) for r in rs),
            "dollars": 1000 * sum(priced) / len(priced) if priced else None,
            "priced": len(priced),
            "calls": len(rs),
            "secs": statistics.median(secs) if secs else None,
            "tokens": st.mean(toks) if toks else None,
            "input": st.mean(ins) if ins else None,
        }
    return out


def ml_rows(games, path=ML_CHOICES):
    """(inputs system, model kind) -> the per-play rows of the trained models."""
    out = defaultdict(list)
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            out[(r["system"], r["model"])].append(r)
    return {
        k: game_range(
            [float(r["deficit_pp"]) for r in v], [games[r["case_id"]] for r in v]
        )
        for k, v in out.items()
    }


# ---------------------------------------------------------------- text


def f2(x):
    text = st.f2(x)
    return text[1:] if text == "-0.00" else text


def rng(t):
    """A mean with its 95% range, or "no valid replies" when the mean is NaN (no data)."""
    if math.isnan(t[0]):
        return "no valid replies"
    return f"{f2(t[0])} ({f2(t[1])} to {f2(t[2])})"


def p_text(p):
    """A p-value as the tables print it; "no p-value" when it is NaN (no data)."""
    if math.isnan(p):
        return "no p-value"
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def share(pair):
    same, n = pair
    return f"{100 * same / n:.0f}%" if n else "-"


def range_under_bar(t):
    """"yes" when the whole 95% range lies under the critical value: the reliability test passed
    before the Holm adjustment (study log Terms). It is necessary for reliability, not sufficient."""
    return "yes" if t[2] < st.CRITICAL_VALUE_PP else "no"


def excludes_zero(t):
    return "yes" if t[1] > 0 or t[2] < 0 else "no"


def money(u):
    if u["colab"]:
        return "no bill (Colab A100)"
    if u["dollars"] is None:
        return "not recorded"
    return f"${u['dollars']:.2f} ({u['priced']:,} of {u['calls']:,} calls priced)"


def summary_lines(tables, key, ml):
    lines = [
        "## Every system on the 200 plays",
        "",
        "| System | Who decides | What the prompt holds besides the game situation | Win probability given up per valid reply, with the lowest and highest model in parentheses |",
        "|---|---|---|---|",
        "| A | nfl4th alone | No prompt; it takes the action with its own highest win probability | 0.00 |",
    ]
    for group in ("small", "reasoning"):
        models = list(SMALL if group == "small" else REASONING)
        for cond, system in SYSTEM[group].items():
            avg, lo, hi = group_figure(tables[group], models, cond)
            lines.append(
                f"| {system} | {GROUP_NAMES[group]} | {INPUTS[cond]} | {f2(avg)} ({f2(lo)} to {f2(hi)}) |"
            )
        if group == "small":
            for cond, system in SYSTEM[group].items():
                kept = [m for m in models if m not in rt.RETIRED]
                avg, lo, hi = group_figure(tables[group], kept, cond)
                lines.append(
                    f"| {system} | {IN_STUDY_SMALL} ({len(kept)}) | {INPUTS[cond]} | {f2(avg)} ({f2(lo)} to {f2(hi)}) |"
                )
    for cond, system in SYSTEM["large"].items():
        figs = ", ".join(f2(tables["large"][m][cond]["given"][0]) for m in LARGE)
        lines.append(f"| {system} | {GROUP_NAMES['large']} | {INPUTS[cond]} | {figs} |")
    trees_b, trees_c = ml[("B", "trees")], ml[("C", "trees")]
    lines += [
        f"| Trained model | Gradient-boosted trees, no language model | The inputs of B, or of C | {f2(trees_b[0])} (B inputs), {f2(trees_c[0])} (C inputs) |",
        "",
        "For B, C and D the figure is the average of the group's models; for E and F it is each "
        "large model's own figure. The reasoning group leaves out the Qwen3.5-9B control with its "
        "reasoning switched off; its rows are in the next table. The rows of the small "
        "non-reasoning models still in the study leave out the retired ones: Llama 3.2 1B since "
        "11 November 2026, because its choices follow its random seed rather than the play, and "
        "Llama 3.2 3B and Command R7B since 15 November. The paper uses these rows.",
        "",
    ]
    return lines


def model_lines(tables):
    cells = [
        (m, system, tables[group][m][cond])
        for group in ("small", "reasoning", "large")
        for m in LISTED[group]
        for cond, system in SYSTEM[group].items()
        if tables[group][m].get(cond) is not None
    ]
    adjusted = holm_in_study([(s["p_over"],) for *_, s in cells], [m for m, *_ in cells])
    counted = [q for q in adjusted if q is not None]
    lines = [
        "## Each model",
        "",
        "Given up is the mean over valid replies, with its 95% range. The reliability test is a "
        "statistical test: its one-sided p-value is the share of game redraws at or above the "
        f"critical value of {st.CRITICAL_VALUE_PP:.1f}. Before Holm, a model+system passes when "
        f"that p-value is under {RELIABLE_ALPHA}; its range then lies under the critical value. "
        "After Holm, a model+system is reliable if, and only if, its p-value, adjusted by Holm "
        f"over the {len(counted)} model+systems of models still in the study, is under "
        f"{RELIABLE_ALPHA}. A range under the critical value is necessary for reliability, but not "
        "sufficient. The retired models (Llama 3.2 1B, Llama 3.2 3B and Command R7B) keep their "
        "rows, outside the count.",
        "",
        "| Model | System | Valid replies | Given up (95% range) | Passes before Holm (p) | Reliable after Holm (adjusted p) | Invalid counted as worst | Best action chosen | Tries for a first down | Close / clear plays | Same decision in two runs |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for (m, system, s), q in zip(cells, adjusted):
        before = f"{'yes' if s['p_over'] < RELIABLE_ALPHA else 'no'} ({p_text(s['p_over'])})"
        if q is None:
            after = "outside the count (retired)"
        else:
            after = f"{'yes' if q < RELIABLE_ALPHA else 'no'} ({p_text(q)})"
        lines.append(
            f"| {NAMES[m]} | {system} | {s['valid']:,} of {s['calls']:,} | {rng(s['given'])} "
            f"| {before} | {after} | {f2(s['worst'])} | {st.pc(s['best'])} "
            f"| {st.pc(s['tries'])} | {f2(s['close'])} / {f2(s['clear'])} | {share(s['runs_same'])} |"
        )
    lines.append("")
    return lines


def beyond_luck(q):
    """A Holm-adjusted two-sided p-value as a table cell; None marks a retired model."""
    if q is None:
        return "outside the count (retired)"
    return f"{'yes' if q < DIFF_ALPHA else 'no'} ({p_text(q)})"


def holm_in_study(tests, models):
    """Holm-adjusted p-values for the tests of models still in the study; None for a retired one."""
    keep = [i for i, m in enumerate(models) if m not in rt.RETIRED]
    adj = st.holm([tests[i][-1] for i in keep])
    out = [None] * len(tests)
    for i, q in zip(keep, adj):
        out[i] = q
    return out


def difference_lines(split_rows, games):
    c_tests, d_tests, c_models, d_models = [], [], [], []
    for group in ("small", "reasoning"):
        for m in LISTED[group]:
            c_models.append(m)
            d_models.append(m)
            by = split_rows[group][m]
            c_tests.append(
                (NAMES[m], *paired_game_test(by["components"], by["none"], games))
            )
            d_tests.append((NAMES[m], *paired_game_test(by["full"], by["none"], games)))
    for m in LARGE:
        by = split_rows["large"][m]
        name = f"{NAMES[m]} (F minus E)"
        c_models.append(m)
        c_tests.append((name, *paired_game_test(by["components"], by["none"], games)))
    c_adj = holm_in_study(c_tests, c_models)
    d_adj = holm_in_study(d_tests, d_models)
    c_n = sum(q is not None for q in c_adj)
    d_n = sum(q is not None for q in d_adj)
    lines = [
        "## What the extra numbers change, model by model",
        "",
        "Each difference is paired by play and is in percentage points per play; a negative value "
        "means the model gives up less with the extra numbers. Excludes zero is the check before "
        "allowing for many comparisons. A difference is beyond luck when its two-sided p-value, "
        "from the same game redraws as the range and adjusted by Holm within its column, is under "
        f"{DIFF_ALPHA}. The Holm adjustment counts the models still in the study: {c_n} tests in "
        f"the C-minus-B column and {d_n} in the D-minus-B column. The retired models keep their "
        "rows, outside the count.",
        "",
        "| Model | C minus B (95% range) | Excludes zero | Beyond luck after Holm (adjusted p) | D minus B (95% range) | Excludes zero | Beyond luck after Holm (adjusted p) | Plays compared (C, D) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i, (name, n_c, dc, _) in enumerate(c_tests):
        if i < len(d_tests):
            _, n_d, dd, _ = d_tests[i]
            d_cells, n_text = (
                f"{rng(dd)} | {excludes_zero(dd)} | {beyond_luck(d_adj[i])}",
                f"{n_c}, {n_d}",
            )
        else:
            d_cells, n_text = "- | - | -", f"{n_c}, -"
        lines.append(
            f"| {name} | {rng(dc)} | {excludes_zero(dc)} | {beyond_luck(c_adj[i])} | {d_cells} | {n_text} |"
        )
    lines.append("")
    return lines


def rule_lines(key, ml):
    lines = [
        "## Rules that need no language model",
        "",
        "| Rule | Given up per play | Plays |",
        "|---|---|---|",
    ]
    for name, fn in st.fixed_strategies(key).items():
        val, n = fn(None)
        lines.append(f"| {name} | {f2(val)} | {n} |")
    for (system, kind), t in sorted(ml.items()):
        label = "Gradient-boosted trees" if kind == "trees" else "Logistic regression"
        lines.append(f"| {label}, {system} inputs (ml_baseline) | {rng(t)} | 200 |")
    lines.append("")
    return lines


def usage_lines(recs_by_group):
    lines = [
        "## Cost and time per call",
        "",
        "Cost is the billed OpenRouter cost per 1,000 calls, averaged over the calls that carry a "
        "cost; the first trial, copied for the 50 study plays, did not record costs. The Colab run "
        "has no bill. Time is the median wall-clock seconds per call, which includes waiting on "
        "the host; Qwen 2.5 7B's time is on a Colab A100. Output tokens include any reasoning tokens; "
        "each model's own tokenizer counts them, so counts differ between models for the same prompt.",
        "",
        "| Model | Cost per 1,000 calls | Median seconds per call | Mean tokens per call: input, output, total |",
        "|---|---|---|---|",
    ]
    for group in ("small", "reasoning", "large"):
        u = usage(recs_by_group[group])
        for m in sorted(u, key=lambda m: list(NAMES).index(m)):
            secs, toks, ins = u[m]["secs"], u[m]["tokens"], u[m]["input"]
            tokens = (
                "-"
                if toks is None or ins is None
                else f"{ins:,.0f}, {toks:,.0f}, {ins + toks:,.0f}"
            )
            lines.append(
                f"| {NAMES[m]} | {money(u[m])} | {'-' if secs is None else f'{secs:.1f}'} | {tokens} |"
            )
    lines.append("")
    return lines


def check_phase2(results=RESULTS, key=None):
    """Table 1 of the Phase 2 report, recomputed on the 50 study plays from the 200-play files."""
    key = key or st.load_key(KEY_200)
    recs = [
        r
        for r in st.load_latest(results / "trial_200.jsonl")
        if r["model_id"] in SMALL and is_study_play(r["case_id"])
    ]
    rows = split(st.score_calls(recs, key))
    out = {}
    for cond in ("none", "components", "full"):
        vals = [
            st.mean([r["deficit_pp"] for r in rows[m][cond] if r["outcome"] == "ok"])
            for m in SMALL
        ]
        out[("small", cond)] = tuple(
            round(v, 2) for v in (st.mean(vals), min(vals), max(vals))
        )
    large = [
        r
        for r in st.load_latest(results / "trial_large_200.jsonl")
        if is_study_play(r["case_id"])
    ]
    lrows = split(st.score_calls(large, key))
    for cond in ("none", "components"):
        out[("large", cond)] = tuple(
            round(
                st.mean(
                    [r["deficit_pp"] for r in lrows[m][cond] if r["outcome"] == "ok"]
                ),
                2,
            )
            for m in LARGE
        )
    return out


def check_lines(found):
    ok = found == PHASE2
    lines = [
        "## Check against the Phase 2 report",
        "",
        "Table 1 of the Phase 2 report, recomputed from these files on the 50 study plays (c01 to "
        "c50), with Qwen 2.5 7B's OpenRouter replies as that report used them:",
        "",
        "| Row | Phase 2 report | Recomputed |",
        "|---|---|---|",
    ]
    for k, v in PHASE2.items():
        lines.append(
            f"| {k[0]}, {k[1]} | {', '.join(f2(x) for x in v)} | {', '.join(f2(x) for x in found[k])} |"
        )
    lines += ["", f"All rows match: {'yes' if ok else 'NO'}.", ""]
    return lines


def lean_counts(rows):
    """(valid replies, replies that miss the best action, misses that try for a first down)."""
    ok = [r for r in rows if r["outcome"] == "ok"]
    miss = [r for r in ok if not r["match"]]
    return len(ok), len(miss), sum(r["chosen"] == TRY for r in miss)


def log_lines(rows_by_group, recs_by_group, key, games, results=RESULTS):
    """Counts that the study log cites and that no other table shows."""
    small_d = [r for r in rows_by_group["small"] if r["condition"] == "full"]
    # The 50-play figure uses Qwen 2.5 7B's OpenRouter replies, as the Phase 2 report did.
    first = [
        r
        for r in st.load_latest(results / "trial_200.jsonl")
        if r["model_id"] in SMALL
        and r["condition"] == "full"
        and is_study_play(r["case_id"])
    ]
    fifty = lean_counts(st.score_calls(first, key))
    two_hundred = lean_counts(small_d)
    reason_d = [
        r
        for r in rows_by_group["reasoning"]
        if r["condition"] == "full" and r["model_id"] in REASONING
    ]
    r_ok = [r for r in reason_d if r["outcome"] == "ok"]
    per_game = defaultdict(int)
    for g in games.values():
        per_game[g] += 1
    best_try = sum(k["best"] == TRY for k in key.values())
    lines = [
        "## Counts for the study log",
        "",
        "System D's lean toward trying for a first down, for the seven small non-reasoning models:",
        "",
        "| What is counted | 50 study plays | 200 plays |",
        "|---|---|---|",
        f"| Valid replies | {fifty[0]:,} | {two_hundred[0]:,} |",
        f"| Replies that miss nfl4th's best action | {fifty[1]:,} | {two_hundred[1]:,} |",
        f"| Of those, replies that try for a first down | {fifty[2]:,} | {two_hundred[2]:,} |",
        "",
        f"- nfl4th's best action is to try for a first down on {best_try} of the {len(key)} plays.",
        f"- The five reasoning models pick nfl4th's best action on {sum(r['match'] for r in r_ok):,} "
        f"of their {len(r_ok):,} valid replies in D.",
        f"- {sum(n for n in per_game.values() if n > 1)} of the {len(games)} plays share a game "
        f"with another play; the plays come from {len(per_game)} games.",
        "",
        "The trained models' misses on the 200 plays, by nfl4th's best action:",
        "",
        "| Model | Inputs | Missed, try for a first down best | Missed, field goal best | Missed, punt best | Field goal chosen |",
        "|---|---|---|---|---|---|",
    ]
    with open(ML_CHOICES, encoding="utf-8") as fh:
        ml = list(csv.DictReader(fh))
    for kind, label in (
        ("trees", "Gradient-boosted trees"),
        ("logistic", "Logistic regression"),
    ):
        for system in ("B", "C"):
            rs = [r for r in ml if r["model"] == kind and r["system"] == system]

            def missed(action, rs=rs):
                best = [r for r in rs if r["best"] == action]
                return f"{sum(r['match'] == 'False' for r in best)} of {len(best)}"

            fg = sum(r["chosen"] == "field_goal" for r in rs)
            fg_best = sum(r["best"] == "field_goal" for r in rs)
            lines.append(
                f"| {label} | {system} | {missed(TRY)} | {missed('field_goal')} | {missed('punt')} "
                f"| {fg} (nfl4th: {fg_best}) |"
            )
    lines += [
        "",
        "Billed cost recorded in each group's files, over the calls that carry a cost:",
        "",
        "| Group | Billed cost |",
        "|---|---|",
    ]
    for group, recs in recs_by_group.items():
        total = sum(r.get("cost_usd") or 0 for r in recs)
        lines.append(f"| {GROUP_NAMES[group]} | ${total:.2f} |")
    lines.append("")
    return lines


# ---------------------------------------------------------------- the run


def main():
    key = st.load_key(KEY_200)
    games = games_of()
    recs_by_group = {g: load_group(g) for g in SOURCES}
    rows_by_group = {g: st.score_calls(r, key) for g, r in recs_by_group.items()}
    split_rows = {g: split(rows) for g, rows in rows_by_group.items()}
    tables = {
        g: {
            m: {c: model_scores(rs, games) for c, rs in conds.items()}
            for m, conds in by.items()
        }
        for g, by in split_rows.items()
    }
    ml = ml_rows(games)
    found = check_phase2(key=key)
    lines = [
        "# Scores on the 200 plays",
        "",
        "Written by `scores_200/score_200.py`; the method is in that script's opening comment. "
        "Win probability given up is in percentage points; a model's figure is the mean over its "
        "valid replies, and 0 means nfl4th's best action. "
        f"Each 95% range redraws whole games ({len(set(games.values()))} games hold the 200 plays).",
        "",
        *summary_lines(tables, key, ml),
        *model_lines(tables),
        *difference_lines(split_rows, games),
        *rule_lines(key, ml),
        *usage_lines(recs_by_group),
        *log_lines(rows_by_group, recs_by_group, key, games),
        *check_lines(found),
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    table_csvs.write(OUT_MD, __file__)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(
            [
                "group",
                "system",
                "model_id",
                "case_id",
                "condition",
                "seed",
                "kind",
                "outcome",
                "chosen",
                "best",
                "deficit_pp",
                "worst_pp",
                "match",
            ]
        )
        for g, rows in rows_by_group.items():
            for r in rows:
                w.writerow(
                    [
                        g,
                        SYSTEM[g][r["condition"]],
                        r["model_id"],
                        r["case_id"],
                        r["condition"],
                        r["seed"],
                        r["kind"],
                        r["outcome"],
                        r["chosen"],
                        r["best"],
                        r["deficit_pp"],
                        r["worst_pp"],
                        r["match"],
                    ]
                )
    print(f"wrote {OUT_MD} and {OUT_CSV}")
    if found != PHASE2:
        sys.exit("the check against the Phase 2 report failed; see the last section")


if __name__ == "__main__":
    main()
