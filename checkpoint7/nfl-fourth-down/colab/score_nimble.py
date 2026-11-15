"""Score Nimble and its base model on the 2026 plays (study log entries 33 and 37).

Joseph Catanzarite ran colab/nfl_nimble_colab.ipynb on a Colab L4 card on 13 November 2026. It
scored every prompt once with Bespoke-Nimble-9B and once with its base model, Qwen3.5-9B with the
adapter switched off; colab/run_nimble.py says how. The records, the card monitor's samples, the
run step's segments and run_info.json are in results/colab_nimble/, copied unchanged from the
run's Drive folder: full/ holds the run, pilot/ the 30-prompt pilot before it.

A model's choice is the action it gives the highest probability. A check confirms that every
record names its most probable action, and the script stops if one does not. Each prompt runs
once, so each play, system and order has one value, where the OpenRouter runs average 3 seeds.

The report, results/nimble_scores.md, gives:
  1. the win probability given up on the 200 test plays in the usual order, scored as
     results/scores_200.md scores every model, with Qwen3.5-9B's OpenRouter figures beside it;
  2. Nimble minus its base model, paired by play;
  3. the figures balanced for the order of the actions (study log entry 23), on the 200 plays
     and re-averaged to the real mix of 2026 plays, as real_mix/score_real_mix.py computes them;
  4. how often a model keeps its choice when only the order of the actions changes;
  5. each model's time, energy, cost and memory, rebuilt from the saved files with
     colab/colab_metrics.py. The script stops if a rebuilt figure differs from run_info.json.

    uvx --with numpy python -I colab/score_nimble.py     # writes results/nimble_scores.md
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
for p in (
    STUDY,
    STUDY / "scores_200",
    STUDY / "ml_baseline",
    STUDY / "position",
    STUDY / "real_mix",
    HERE,
):
    sys.path.insert(0, str(p))

import colab_metrics as cm  # noqa: E402
import run_nimble as rn  # noqa: E402
import run_trial as rt  # noqa: E402
import score_200 as sc  # noqa: E402
import score_balanced as sb  # noqa: E402
import score_gemma4_colab as g4  # noqa: E402
import score_real_mix as rm  # noqa: E402
import score_trial as st  # noqa: E402
import table_csvs  # noqa: E402

RESULTS = STUDY / "results"
RUN_DIR = RESULTS / "colab_nimble" / "full"
MONITOR = RESULTS / "colab_nimble" / "monitor_full.csv"
OUT_MD = RESULTS / "nimble_scores.md"
NIMBLE, BASE = rn.MODELS["nimble"], rn.MODELS["base"]
NAMES = {NIMBLE: "Nimble (Bespoke-Nimble-9B)", BASE: "Qwen3.5-9B, adapter off"}
# Qwen3.5-9B's replies on OpenRouter, which write text, for reference (results/scores_200.md).
OPENROUTER = {
    "qwen/qwen3.5-9b": "Qwen3.5-9B on OpenRouter, reasoning on",
    "qwen/qwen3.5-9b#reasoning-off": "Qwen3.5-9B on OpenRouter, reasoning off",
}
SYSTEMS = {"none": "B", "components": "C", "full": "D"}
# run_info.json's figures for each model that the rebuild must reproduce.
CHECKED = (
    "calls",
    "valid_replies",
    "input_tokens_total",
    "latency_first_attempt_calls",
    "latency_median_s",
    "latency_p90_s",
    "inference_time_s",
    "energy_wh",
    "energy_above_idle_wh",
    "mean_power_during_run_w",
    "peak_gpu_memory_mib",
    "peak_system_memory_mib",
    "compute_units",
    "cost_usd",
)


def load_records(run_dir=RUN_DIR):
    """{(play set, order): the latest record of each prompt}, one file each (run_nimble)."""
    return {
        (ps, o): list(rt.latest_records(run_dir / rn.output_name(ps, o)).values())
        for ps, o in rn.ORDER_FILES
    }


def check_choices(records):
    """Stop unless every valid record names its most probable action.

    Returns (ties, first): the prompts where two actions tie for the highest probability, and
    how many of those the record settles on the tied action the prompt lists first."""
    bad, ties, first = [], 0, 0
    for r in records:
        if r["outcome"] != "ok":
            continue
        probs = r["probabilities"]
        top = max(probs.values())
        if probs[r["recommended_action"]] != top:
            bad.append((r["model_id"], r["case_id"], r["condition"]))
        tied = [a for a in r["actions"] if probs[a] == top]
        if len(tied) > 1:
            ties += 1
            first += r["recommended_action"] == tied[0]
    if bad:
        raise ValueError(
            f"{len(bad)} records do not name their most probable action: {bad[:3]}"
        )
    return ties, first


def scored_by_order(records_by_file, key):
    """{order: scored rows of both play sets}."""
    out = {}
    for (_, order), recs in records_by_file.items():
        out.setdefault(order, []).extend(st.score_calls(recs, key))
    return out


def pick(rows, model, condition, prefix=None):
    return [
        r
        for r in rows
        if r["model_id"] == model
        and r["condition"] == condition
        and (prefix is None or r["case_id"].startswith(prefix))
    ]


def usual_table(rows_usual, rows_openrouter, games, names=NAMES, openrouter=OPENROUTER):
    """Table 1 rows: (name, system, (mean, low, high), Holm-adjusted p, valid, best share).

    The Holm adjustment runs over every row of the table; score_tev1.py passes its own models."""
    cells = []
    for model in names:
        for cond, system in SYSTEMS.items():
            rows = pick(rows_usual, model, cond, "c")
            fig, p, n = g4.given_up(rows, games)
            best = st.mean([r["match"] for r in rows if r["outcome"] == "ok"])
            cells.append([names[model], system, fig, p, n, best])
    for c, adj in zip(cells, st.holm([c[3] for c in cells])):
        c[3] = adj
    ref = []
    for model, name in openrouter.items():
        for cond, system in SYSTEMS.items():
            rows = pick(rows_openrouter, model, cond)
            fig, _, n = g4.given_up(rows, games)
            ref.append((name, system, fig, n))
    return cells, ref


def difference_table(rows_usual, games):
    """Table 2 rows: (system, plays, (mean, low, high), Holm-adjusted two-sided p)."""
    out = []
    for cond, system in SYSTEMS.items():
        n, diff, p = sc.paired_game_test(
            pick(rows_usual, NIMBLE, cond, "c"),
            pick(rows_usual, BASE, cond, "c"),
            games,
        )
        out.append([system, n, diff, p])
    for row, adj in zip(out, st.holm([r[3] for r in out])):
        row[3] = adj
    return out


def balanced_table(by_order, info, counts, names=NAMES):
    """Table 3 rows: (name, system, balanced on the 200, close and clear re-averaged, all six)."""
    n_actions, kinds, games = info
    out = []
    for model in names:
        for cond, system in SYSTEMS.items():
            picked = {o: pick(rows, model, cond) for o, rows in by_order.items()}
            values, missing = sb.balanced_play_values(picked, n_actions)
            if missing:
                raise ValueError(f"{model} {cond}: {len(missing)} plays lack an order")
            plain = sb.range_of(
                {c: v for c, v in values.items() if c.startswith("c")}, games
            )
            cases = sorted(values)
            figs = rm.figures_for(
                [values[c] for c in cases],
                [rm.group_of(c, n_actions, kinds) for c in cases],
                [games[c] for c in cases],
                counts,
            )
            out.append((names[model], system, plain, figs["cc"], figs["six"]))
    return out


def order_agreement(by_order, n_actions, names=NAMES):
    """{(model, condition): (plays whose choice is the same in every order, plays with every
    order they need)}."""
    out = {}
    for model in names:
        for cond in SYSTEMS:
            chosen = {}
            for order, rows in by_order.items():
                for r in pick(rows, model, cond):
                    chosen.setdefault(r["case_id"], {})[order] = r["chosen"]
            have = {
                c: sb.orders_of(n)
                for c, n in n_actions.items()
                if all(o in chosen.get(c, {}) for o in sb.orders_of(n))
            }
            same = sum(
                len({chosen[c][o] for o in need}) == 1 for c, need in have.items()
            )
            out[(model, cond)] = (same, len(have))
    return out


def rebuild(run_dir=RUN_DIR, monitor=MONITOR):
    """(run_info, {model: rebuilt figures}). Raises ValueError when a checked figure differs."""
    info = json.loads((run_dir / "run_info.json").read_text(encoding="utf-8"))
    records = rn.read_records(run_dir)
    samples = cm.read_monitor(monitor)
    segments = json.loads((run_dir / "segments.json").read_text(encoding="utf-8"))
    session = info["session"]
    cu_per_hour = session["compute_units"] / session["session_hours"]
    usd_per_cu = session["cost_usd"] / session["compute_units"]
    out = {}
    for name, model in rn.MODELS.items():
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
        one = rn.charge_run_time(one, cu_per_hour, usd_per_cu)
        g4.check_reproduced(info[model], one, CHECKED)
        out[model] = one
    return info, out


def fig_cell(fig):
    mean, lo, hi = fig[0], fig[1], fig[2]
    return f"{mean:.2f} ({lo:.2f} to {hi:.2f})"


def report(cells, ref, diffs, balanced, agree, info, rebuilt, ties):
    session = info["session"]
    lines = [
        "# Nimble and its base model on the 2026 plays",
        "",
        "Written by `colab/score_nimble.py`; the method is in its opening comment. Each figure is "
        "the win probability given up, in percentage points; lower is better. Each 95% range "
        "redraws whole games. A model is reliable in a system when the share of redraws at or "
        f"above the critical value of {st.CRITICAL_VALUE_PP} point is under 0.025.",
        "",
        f"Every one of the {session['calls']:,} prompts gave a valid choice. On {ties[0]} of them, "
        "two actions tied for the highest probability, and on "
        f"{ties[1]} of those the choice is the tied action the prompt lists first. So a tie "
        "follows the order of the list, which the figures balanced for order (Table 3) cancel.",
        "",
        "## Table 1. The 200 test plays, usual order of the actions",
        "",
        "One value per play: each prompt runs once. The p-value of the reliability test is "
        "Holm-adjusted over these six results.",
        "",
        "| Model | System | Valid | Given up (95% range) | Reliable (Holm-adjusted p) "
        "| Best action picked |",
        "|---|---|---|---|---|---|",
    ]
    for name, system, fig, p, n, best in cells:
        verdict = "yes" if p < sc.RELIABLE_ALPHA else "no"
        lines.append(
            f"| {name} | {system} | {n} | {fig_cell(fig)} | {verdict} ({st.pv(p)}) "
            f"| {st.pc(best)} |"
        )
    lines += [
        "",
        "For reference, Qwen3.5-9B writing text on OpenRouter, from the same scoring as "
        "`results/scores_200.md` (3 seeds per play):",
        "",
        "| Model | System | Valid replies | Given up (95% range) |",
        "|---|---|---|---|",
    ]
    for name, system, fig, n in ref:
        lines.append(f"| {name} | {system} | {n:,} | {fig_cell(fig)} |")
    lines += [
        "",
        "## Table 2. Nimble minus its base model, paired by play",
        "",
        "A negative difference means Nimble gives up less. Two-sided p-values, Holm-adjusted over "
        "the three systems.",
        "",
        "| System | Plays | Difference (95% range) | Holm-adjusted p |",
        "|---|---|---|---|",
    ]
    for system, n, diff, p in diffs:
        lines.append(f"| {system} | {n} | {fig_cell(diff)} | {st.pv(p)} |")
    lines += [
        "",
        "## Table 3. Balanced for the order of the actions",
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
            f"| {name} | {system} | {fig_cell(plain)} | {rm.cell(cc)} | {rm.cell(six)} |"
        )
    lines += [
        "",
        "## Table 4. The same choice in every order",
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
        "## Table 5. Time, energy, cost and memory",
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
        "not apply: the helper writes no text and reads one probability per action in one "
        "forward pass.",
    ]
    return "\n".join(lines) + "\n"


def build_report():
    """The report's text, from the committed run files."""
    key, info3 = rm.load_info()
    by_file = load_records()
    every = [r for recs in by_file.values() for r in recs]
    ties = check_choices(every)
    by_order = scored_by_order(by_file, key)
    games = info3[2]
    openrouter = st.score_calls(sc.load_group("reasoning"), key)
    cells, ref = usual_table(by_order["usual"], openrouter, games)
    diffs = difference_table(by_order["usual"], games)
    balanced = balanced_table(by_order, info3, rm.real_counts())
    agree = order_agreement(by_order, info3[0])
    run_info, rebuilt = rebuild()
    return report(cells, ref, diffs, balanced, agree, run_info, rebuilt, ties)


def main():
    OUT_MD.write_text(build_report(), encoding="utf-8")
    table_csvs.write(OUT_MD, __file__)
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
