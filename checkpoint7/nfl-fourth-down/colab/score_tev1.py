"""Score Together AI's Tev1 models and their Qwen3.5 base models on the 2026 plays (study log
entries 38 and 42).

Joseph Catanzarite ran colab/nfl_tev1_colab.ipynb on a Colab L4 card on 14 November 2026, at
commit b31fdfd. It scored every prompt once with each of four models: Tev1 4B and Tev1 0.8B, and
Qwen3.5-4B and Qwen3.5-0.8B, the models Together AI retrained them from. colab/run_tev1.py says
how: one forward pass per prompt reads the probability of each option's letter. The records, the
card monitor's samples, the run step's segments, top_not_letter.json and run_info.json are in
results/colab_tev1/, copied unchanged from the run's Drive folder: full/ holds the run, pilot/ the
60-prompt pilot before it.

The scoring is colab/score_nimble.py's, with four models in place of two. A model's choice is the
action it gives the highest probability, and the script stops if a record names another one.

The report, results/tev1_scores.md, gives:
  1. the win probability given up on the 200 test plays in the usual order, scored as
     results/scores_200.md scores every model; the reliability test is Holm-adjusted over the
     table's 12 results;
  2. how often each model picks each action there, beside the rule "always try for a first
     down";
  3. each Tev1 model minus its base model, paired by play, Holm-adjusted over the 6 differences;
  4. the figures balanced for the order of the actions, on the 200 plays and re-averaged to the
     real mix of 2026 plays;
  5. how often a model keeps its choice when only the order of the actions changes;
  6. each model's time, energy, cost and memory, rebuilt from the saved files with
     colab/colab_metrics.py. The script stops if a rebuilt figure differs from run_info.json,
     or if a model's most probable next token was ever not an option letter.

    uvx --with numpy python -I colab/score_tev1.py     # writes results/tev1_scores.md
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import score_nimble as sn  # noqa: E402  (puts the study's folders on sys.path)
import run_tev1 as tv  # noqa: E402

cm, g4, rm, rt, sc, st = sn.cm, sn.g4, sn.rm, sn.rt, sn.sc, sn.st
import table_csvs  # noqa: E402

RESULTS = sn.RESULTS
RUN_DIR = RESULTS / "colab_tev1" / "full"
MONITOR = RESULTS / "colab_tev1" / "monitor_full.csv"
OUT_MD = RESULTS / "tev1_scores.md"
TEV1_4B, QWEN_4B, TEV1_08B, QWEN_08B = (
    tv.MODELS[k][0] for k in ("tev1_4b", "qwen_4b", "tev1_0.8b", "qwen_0.8b")
)
NAMES = {
    TEV1_4B: "Tev1 4B",
    QWEN_4B: "Qwen3.5-4B, its base model",
    TEV1_08B: "Tev1 0.8B",
    QWEN_08B: "Qwen3.5-0.8B, its base model",
}
# (Tev1 model, the model it was retrained from), in the order of Table 2.
PAIRS = ((TEV1_4B, QWEN_4B), (TEV1_08B, QWEN_08B))
SYSTEMS = sn.SYSTEMS


def load_records(run_dir=RUN_DIR):
    """{(play set, order): the latest record of each prompt}, one file each (run_tev1)."""
    return {
        (ps, o): list(rt.latest_records(run_dir / tv.output_name(ps, o)).values())
        for ps, o in tv.rn.ORDER_FILES
    }


def check_top_letters(run_dir=RUN_DIR):
    """Stop unless every model's most probable next token was an option letter on every prompt."""
    counts = json.loads((run_dir / "top_not_letter.json").read_text(encoding="utf-8"))
    if set(counts) != set(tv.MODELS) or any(counts.values()):
        raise ValueError(f"top_not_letter.json: {counts}")
    return counts


ACTIONS = ("try_for_first_down", "field_goal", "punt")


def choice_counts(records):
    """{(model, condition): {action: prompts}} on the 200 test plays in the usual order."""
    out = {}
    for r in records:
        if r["outcome"] == "ok" and r["case_id"].startswith("c"):
            counts = out.setdefault(
                (r["model_id"], r["condition"]), dict.fromkeys(ACTIONS, 0)
            )
            counts[r["recommended_action"]] += 1
    return out


def difference_table(rows_usual, games):
    """Table 2 rows: (Tev1 model, system, plays, (mean, low, high), Holm-adjusted p)."""
    out = []
    for tev1, base in PAIRS:
        for cond, system in SYSTEMS.items():
            n, diff, p = sc.paired_game_test(
                sn.pick(rows_usual, tev1, cond, "c"),
                sn.pick(rows_usual, base, cond, "c"),
                games,
            )
            out.append([NAMES[tev1], system, n, diff, p])
    for row, adj in zip(out, st.holm([r[4] for r in out])):
        row[4] = adj
    return out


def rebuild(run_dir=RUN_DIR, monitor=MONITOR):
    """(run_info, {model: rebuilt figures}). Raises ValueError when a checked figure differs."""
    info = json.loads((run_dir / "run_info.json").read_text(encoding="utf-8"))
    records = [r for recs in load_records(run_dir).values() for r in recs]
    samples = cm.read_monitor(monitor)
    segments = json.loads((run_dir / "segments.json").read_text(encoding="utf-8"))
    session = info["session"]
    cu_per_hour = session["compute_units"] / session["session_hours"]
    usd_per_cu = session["cost_usd"] / session["compute_units"]
    out = {}
    for name, (model, _, _) in tv.MODELS.items():
        mine = segments[name]
        one = cm.summarize(
            [r for r in records if r["model_id"] == model],
            samples,
            mine,
            info[model]["idle_power_w"],
            mine[0][0],
            mine[-1][1],
            cu_per_hour,
            usd_per_cu,
            {},
            {},
            [],
            session["runtime"],
        )
        one = tv.rn.charge_run_time(one, cu_per_hour, usd_per_cu)
        g4.check_reproduced(info[model], one, sn.CHECKED)
        out[model] = one
    return info, out


def report(cells, choices, always_try, diffs, balanced, agree, info, rebuilt, ties):
    session = info["session"]
    cell = sn.fig_cell
    lines = [
        "# Tev1 and its base models on the 2026 plays",
        "",
        "Written by `colab/score_tev1.py`; the method is in its opening comment. Each figure is "
        "the win probability given up, in percentage points; lower is better. Each 95% range "
        "redraws whole games. A model is reliable in a system when the share of redraws at or "
        f"above the critical value of {st.CRITICAL_VALUE_PP} point is under 0.025.",
        "",
        "Tev1 4B and Tev1 0.8B are Together AI's decision models, full retrainings of Qwen3.5-4B "
        "and Qwen3.5-0.8B. Like Nimble, they write no reply here: one forward pass gives each "
        "option's letter a probability, and the most probable letter is the choice.",
        "",
        f"Every one of the {session['calls']:,} prompts gave a valid choice, and on every prompt "
        "each model's most probable next token was an option letter. On "
        f"{ties[0]} prompts, two actions tied for the highest probability, and on {ties[1]} of "
        "those the choice is the tied action the prompt lists first. The figures balanced for "
        "order (Table 4) cancel that.",
        "",
        "## Table 1. The 200 test plays, usual order of the actions",
        "",
        "One value per play: each prompt runs once. The p-value of the reliability test is "
        f"Holm-adjusted over these {len(cells)} results.",
        "",
        "| Model | System | Valid | Given up (95% range) | Reliable (Holm-adjusted p) "
        "| Best action picked |",
        "|---|---|---|---|---|---|",
    ]
    for name, system, fig, p, n, best in cells:
        verdict = "yes" if p < sc.RELIABLE_ALPHA else "no"
        lines.append(
            f"| {name} | {system} | {n} | {cell(fig)} | {verdict} ({st.pv(p)}) "
            f"| {st.pc(best)} |"
        )
    plays = sum(choices[(next(iter(NAMES)), "none")].values())
    always = [
        NAMES[m] for m in NAMES if choices[(m, "none")]["try_for_first_down"] == plays
    ]
    lines += [
        "",
        "## Table 2. The actions each model picks, 200 test plays, usual order",
        "",
        'Prompts on which the model picks each action. The rule "always try for a first down" '
        f"gives up {always_try:.2f} points on these plays.",
        "",
        "| Model | System | Try for a first down | Field goal | Punt |",
        "|---|---|---|---|---|",
    ]
    for model, name in NAMES.items():
        for cond, system in SYSTEMS.items():
            c = choices[(model, cond)]
            lines.append(
                f"| {name} | {system} | {c['try_for_first_down']} | {c['field_goal']} "
                f"| {c['punt']} |"
            )
    if always:
        lines += [
            "",
            f"With only the game situation (system B), {' and '.join(always)} "
            f"{'try' if len(always) > 1 else 'tries'} for a first down on all {plays} plays, "
            "so the figure in Table 1 is the figure of the rule.",
        ]
    lines += [
        "",
        "## Table 3. Each Tev1 model minus its base model, paired by play",
        "",
        "A negative difference means the Tev1 model gives up less. Two-sided p-values, "
        f"Holm-adjusted over the {len(diffs)} differences.",
        "",
        "| Tev1 model | System | Plays | Difference (95% range) | Holm-adjusted p |",
        "|---|---|---|---|---|",
    ]
    for name, system, n, diff, p in diffs:
        lines.append(f"| {name} | {system} | {n} | {cell(diff)} | {st.pv(p)} |")
    lines += [
        "",
        "## Table 4. Balanced for the order of the actions",
        "",
        "One value per play: the mean of its per-order means. The last two columns re-average the "
        "plays to the real mix of 2026 plays in games not nearly decided, as "
        "`results/real_mix_scores.md` does; a bold cell's whole 95% range lies under 1 point.",
        "",
        "| Model | System | 200 test plays | Close and clear plays, re-averaged "
        "| With the 100 between plays, re-averaged |",
        "|---|---|---|---|---|",
    ]
    for name, system, plain, cc, six in balanced:
        lines.append(
            f"| {name} | {system} | {cell(plain)} | {rm.cell(cc)} | {rm.cell(six)} |"
        )
    lines += [
        "",
        "## Table 5. The same choice in every order",
        "",
        "Plays, of the 300, on which the model picks the same action in every order of the "
        "actions: both orders of a two-action play, or all three rotations of a three-action play.",
        "",
        "| Model | B | C | D |",
        "|---|---|---|---|",
    ]
    for model, name in NAMES.items():
        row = " | ".join(
            f"{agree[(model, c)][0]} of {agree[(model, c)][1]}" for c in SYSTEMS
        )
        lines.append(f"| {name} | {row} |")
    card = session["runtime"]["card"].split(",")[0]
    lines += [
        "",
        "## Table 6. Time, energy, cost and memory",
        "",
        f"On one {card}, rebuilt from the saved records, monitor samples and segments; each "
        "figure equals the notebook's `run_info.json`. Cost counts each model's own run time at "
        f"the rate the notebook's step 1 held. The whole session, model loading included, took "
        f"{session['session_hours']:.2f} hours and cost ${session['cost_usd']:.3f}.",
        "",
        "| Model | Prompts | Median seconds per prompt | 90th percentile | Run time, minutes "
        "| Energy, Wh | Above idle per decision, Wh | Cost per 1,000 decisions | Peak card memory, MiB |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for model, name in NAMES.items():
        r = rebuilt[model]
        lines.append(
            f"| {name} | {r['calls']:,} | {r['latency_median_s']:.3f} | {r['latency_p90_s']:.3f} "
            f"| {r['inference_time_s'] / 60:.1f} | {r['energy_wh']:.2f} "
            f"| {r['energy_above_idle_wh'] / r['valid_replies']:.4f} "
            f"| ${1000 * r['cost_usd'] / r['valid_replies']:.3f} "
            f"| {r['peak_gpu_memory_mib']:,.0f} |"
        )
    lines += [
        "",
        "Output tokens, reasoning tokens, the time to the first token and tokens per second do "
        "not apply: the script writes no text and reads one probability per option in one "
        "forward pass.",
    ]
    return "\n".join(lines) + "\n"


def build_report():
    """The report's text, from the committed run files."""
    check_top_letters()
    key, info3 = rm.load_info()
    by_file = load_records()
    every = [r for recs in by_file.values() for r in recs]
    ties = sn.check_choices(every)
    by_order = sn.scored_by_order(by_file, key)
    games = info3[2]
    cells, _ = sn.usual_table(by_order["usual"], [], games, NAMES, {})
    choices = choice_counts(by_file[("200", "usual")])
    fixed = st.fixed_strategies(st.load_key(sc.KEY_200))
    always_try, _ = fixed["Always try for a first down"](None)
    diffs = difference_table(by_order["usual"], games)
    balanced = sn.balanced_table(by_order, info3, rm.real_counts(), NAMES)
    agree = sn.order_agreement(by_order, info3[0], NAMES)
    run_info, rebuilt = rebuild()
    return report(
        cells, choices, always_try, diffs, balanced, agree, run_info, rebuilt, ties
    )


def main():
    OUT_MD.write_text(build_report(), encoding="utf-8")
    table_csvs.write(OUT_MD, __file__)
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
