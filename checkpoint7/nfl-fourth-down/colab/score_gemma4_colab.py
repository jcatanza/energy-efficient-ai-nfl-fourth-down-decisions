"""
score_gemma4_colab.py

Scores the Colab run of Gemma 4 26B A4B with 4-bit weights (study log entries 28 and 29) and
writes results/gemma4_colab_scores.md. It compares the run's decisions with the 16-bit replies
of the same model from OpenRouter (results/trial_reasoning_200_rest.jsonl), play by play, and
gives the run's hardware figures.

The hardware figures are rebuilt from the files the notebook saved in results/colab_gemma4/:
the records, the card monitor's samples, the run step's segments and the server's metrics before
and after the run. Step 8 of the notebook printed the same figures into run_info_awq-4bit_full.json;
the script stops with an error if any rebuilt figure differs from that file. Two inputs were not
saved, so they come from run_info: the session's hours and the idle power. The reasoning token
count also comes from run_info, because it needs the model's tokenizer.

    python colab/score_gemma4_colab.py     # writes results/gemma4_colab_scores.md
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
for p in (STUDY, STUDY / "scores_200", STUDY / "ml_baseline", HERE):
    sys.path.insert(0, str(p))

import colab_metrics as cm  # noqa: E402
import run_trial as rt  # noqa: E402
import score_200 as sc  # noqa: E402
import score_trial as st  # noqa: E402
from ml_baseline import game_p_at_least, game_range  # noqa: E402
import table_csvs  # noqa: E402

RESULTS = STUDY / "results"
RUN_DIR = RESULTS / "colab_gemma4"
TAG = "awq-4bit_full"
OPENROUTER = RESULTS / "trial_reasoning_200_rest.jsonl"
OUT_MD = RESULTS / "gemma4_colab_scores.md"
MODEL = "google/gemma-4-26b-a4b-it"
SYSTEMS = {"none": "B", "components": "C", "full": "D"}
WEIGHTS_GB = 17.2  # the 4-bit build's download, from its Hugging Face page and the notebook's log
CARD_GIB = 40  # the A100's memory: 40,960 MiB, as nvidia-smi reported it in run_info
# The rate Joseph read in Colab's Resources panel on 12 November 2026. The notebook's step 1 held
# a different value; the report gives the cost at both until the two are reconciled.
REPORTED_RATE = 6.73
# Figures rebuilt from the saved files that must equal run_info's.
CHECKED = (
    "calls",
    "valid_replies",
    "input_tokens_total",
    "output_tokens_total",
    "latency_median_s",
    "latency_p90_s",
    "inference_time_s",
    "energy_wh",
    "energy_above_idle_wh",
    "mean_power_during_run_w",
    "peak_gpu_memory_mib",
    "peak_system_memory_mib",
    "ttft_mean_s",
    "ttft_median_s",
    "ttft_p90_s",
    "tokens_per_second_after_first",
)


def rebuild(run_dir=RUN_DIR, tag=TAG):
    """(run_info, rebuilt summary, records). Raises ValueError when a checked figure differs."""
    info = json.loads((run_dir / f"run_info_{tag}.json").read_text(encoding="utf-8"))
    recs = list(
        rt.latest_records(run_dir / f"trial_200_gemma4_colab_{tag}.jsonl").values()
    )
    segments = json.loads(
        (run_dir / f"segments_{tag}.json").read_text(encoding="utf-8")
    )
    weights = tag.rsplit("_", 1)[0]
    end = segments[-1][1]
    summary = cm.summarize(
        recs,
        cm.read_monitor(run_dir / f"monitor_{weights}.csv"),
        segments,
        info["idle_power_w"],
        end - info["session_hours"] * 3600,
        end,
        rate_used(info),
        cost_per_unit(info),
        cm.parse_metrics(
            (run_dir / f"metrics_before_{tag}.txt").read_text(encoding="utf-8")
        ),
        cm.parse_metrics(
            (run_dir / f"metrics_after_{tag}.txt").read_text(encoding="utf-8")
        ),
        [info["reasoning_tokens_total"]],
        info["runtime"],
    )
    check_reproduced(info, summary)
    return info, summary, recs


def differs(a, b):
    """True when two figures disagree; a figure missing from one side only also disagrees."""
    if a is None or b is None:
        return (a is None) != (b is None)
    return abs(a - b) > 1e-6 * max(1.0, abs(a))


def check_reproduced(info, summary, fields=CHECKED):
    bad = [
        f"{k}: run_info {info.get(k)}, rebuilt {summary.get(k)}"
        for k in fields
        if differs(info.get(k), summary.get(k))
    ]
    if bad:
        raise ValueError("rebuilt figures differ from run_info: " + "; ".join(bad))


def rate_used(info):
    """The compute units per hour that step 1 held: units divided by session hours."""
    return info["compute_units"] / info["session_hours"]


def cost_per_unit(info):
    return info["cost_usd"] / info["compute_units"]


def scored(recs, key):
    """{condition: scored rows} for the model's records."""
    mine = [r for r in recs if r["model_id"] == MODEL]
    return {
        c: st.score_calls([r for r in mine if r["condition"] == c], key)
        for c in SYSTEMS
    }


def given_up(rows, games):
    """((mean, low, high), one-sided p of the reliability test, valid replies)."""
    ok = [r for r in rows if r["outcome"] == "ok"]
    vals, ids = [r["deficit_pp"] for r in ok], [games[r["case_id"]] for r in ok]
    return (
        game_range(vals, ids),
        game_p_at_least(vals, ids, st.CRITICAL_VALUE_PP),
        len(ok),
    )


def same_choice(a, b):
    """(same, compared): calls whose valid replies chose the same action, paired by play and seed."""
    ka = {(r["case_id"], r["seed"]): r["chosen"] for r in a if r["outcome"] == "ok"}
    kb = {(r["case_id"], r["seed"]): r["chosen"] for r in b if r["outcome"] == "ok"}
    both = ka.keys() & kb.keys()
    return sum(ka[k] == kb[k] for k in both), len(both)


def decision_table(colab, orr, games):
    """The rows of the decision table, with Holm adjustments over the three systems."""
    rows = []
    for cond, system in SYSTEMS.items():
        t_o, _, _ = given_up(orr[cond], games)
        t_c, p_c, n_c = given_up(colab[cond], games)
        n, diff, p_d = sc.paired_game_test(colab[cond], orr[cond], games)
        rows.append(
            {
                "system": system,
                "openrouter": t_o,
                "colab": t_c,
                "colab_valid": n_c,
                "reliable_p": p_c,
                "diff": diff,
                "diff_p": p_d,
                "plays": n,
                "same": same_choice(colab[cond], orr[cond]),
            }
        )
    for r, a in zip(rows, st.holm([r["reliable_p"] for r in rows])):
        r["reliable_p_holm"] = a
    for r, a in zip(rows, st.holm([r["diff_p"] for r in rows])):
        r["diff_p_holm"] = a
    return rows


def f2(x):
    return "—" if x is None else f"{x:,.2f}"


def report(rows, gains, info, summary, openrouter_cost):
    lines = [
        "# Gemma 4 26B A4B with 4-bit weights on Colab, against 16-bit on OpenRouter",
        "",
        "Written by `colab/score_gemma4_colab.py`; the method is in its opening comment. The Colab "
        f"run used `{info['runtime']['weights']}` on an {info['runtime']['card'].split(',')[0]}, "
        f"vLLM {info['runtime']['vllm']}, with thinking on, at temperature 0.7 with seeds 1 to 3. "
        "OpenRouter served Google's 16-bit weights with the same settings.",
        "",
        "## Decisions",
        "",
        "Each given-up cell is the win probability given up per valid reply, in percentage points, "
        "with its 95% range from 10,000 redraws of whole games. The reliability test is one-sided "
        f"(the share of redraws at or above {st.CRITICAL_VALUE_PP:.1f}); the difference is paired "
        "by play and two-sided. Both are Holm adjusted over the three systems. Same choice counts "
        "the calls, paired by play and seed, whose valid replies chose the same action; at "
        "temperature 0.7 two runs on one server also differ on some calls.",
        "",
        "| System | OpenRouter, 16-bit | Colab, 4-bit | Colab reliable | Colab minus OpenRouter | Same choice |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        reliable = "yes" if r["colab"][2] < st.CRITICAL_VALUE_PP else "no"
        lines.append(
            f"| {r['system']} | {sc.rng(r['openrouter'])} | {sc.rng(r['colab'])} "
            f"| {reliable} (Holm-adjusted {sc.p_text(r['reliable_p_holm'])}) "
            f"| {sc.rng(r['diff'])}, {sc.p_text(r['diff_p'])}, Holm-adjusted "
            f"{sc.p_text(r['diff_p_holm'])} | {r['same'][0]:,} of {r['same'][1]:,} |"
        )
    lines += ["", "| Change from the success probabilities | C minus B |", "|---|---|"]
    for label, (n, diff, p) in gains.items():
        lines.append(f"| {label} | {sc.rng(diff)} over {n} plays, {sc.p_text(p)} |")
    units, hours = info["compute_units"], info["session_hours"]
    used = rate_used(info)
    per_unit = cost_per_unit(info)
    run_h = summary["inference_time_s"] / 3600
    valid = summary["valid_replies"]
    lines += [
        "",
        "## Hardware and cost of the full run",
        "",
        "Every figure except the session's hours, the idle power and the reasoning tokens was "
        "rebuilt from the saved files and matches the notebook's summary.",
        "",
        "| What it counts | Value |",
        "|---|---|",
        f"| Valid replies | {valid:,} of {summary['calls']:,} |",
        f"| Tokens per call | {summary['input_tokens_per_call']:.0f} in, "
        f"{summary['output_tokens_per_call']:.0f} out, of which "
        f"{info['reasoning_tokens_per_valid_reply']:.0f} thinking (per valid reply) |",
        f"| Seconds per call, 16 calls at a time | median {summary['latency_median_s']:.2f}, "
        f"90th percentile {summary['latency_p90_s']:.2f} |",
        f"| Time for all the calls | {summary['inference_time_s'] / 60:.1f} minutes |",
        f"| Time to first token | mean {summary['ttft_mean_s']:.3f} s, "
        f"90th percentile {summary['ttft_p90_s']:.3f} s |",
        f"| Tokens per second in each reply, after the first | "
        f"{summary['tokens_per_second_after_first']:.1f} |",
        f"| Energy during the calls | {f2(summary['energy_wh'])} Wh, "
        f"{f2(summary['energy_above_idle_wh'])} Wh above idle |",
        f"| Energy per valid decision | {summary['energy_wh'] / valid:.3f} Wh, "
        f"{summary['energy_above_idle_wh'] / valid:.3f} Wh above idle |",
        f"| Card power | {info['idle_power_w']:.1f} W idle, "
        f"{summary['mean_power_during_run_w']:.0f} W mean during the calls |",
        f"| Weights | {WEIGHTS_GB} GB as Hugging Face counts it, "
        f"{WEIGHTS_GB * 1e9 / 2**30:.1f} GiB |",
        f"| Peak card memory | {summary['peak_gpu_memory_mib'] / 1024:.1f} GiB of the card's "
        f"{CARD_GIB} GiB; vLLM reserves about 90% of the card in advance, so this is the "
        "reservation, not the need |",
        f"| Peak system memory | {summary['peak_system_memory_mib'] / 1024:.1f} GiB |",
        f"| Session | {hours:.2f} hours, pilot included |",
        f"| Compute units at {used:.2f} per hour, the rate in step 1 | {units:.2f}, "
        f"${units * per_unit:.2f} |",
        f"| Compute units at {REPORTED_RATE:.2f} per hour, the rate Joseph read in the panel | "
        f"{hours * REPORTED_RATE:.2f}, ${hours * REPORTED_RATE * per_unit:.2f} |",
        f"| The calls alone, at the two rates | ${run_h * used * per_unit:.2f} and "
        f"${run_h * REPORTED_RATE * per_unit:.2f} |",
        f"| OpenRouter's bill for the same 1,800 calls, 16-bit | ${openrouter_cost:.2f} |",
        "",
    ]
    return "\n".join(lines)


def main():
    key = st.load_key(sc.KEY_200)
    games = sc.games_of()
    info, summary, recs = rebuild()
    orr_recs = list(rt.latest_records(OPENROUTER).values())
    colab, orr = scored(recs, key), scored(orr_recs, key)
    gains = {
        "OpenRouter, 16-bit": sc.paired_game_test(
            orr["components"], orr["none"], games
        ),
        "Colab, 4-bit": sc.paired_game_test(colab["components"], colab["none"], games),
    }
    cost = sum(r.get("cost_usd") or 0 for r in orr_recs if r["model_id"] == MODEL)
    text = report(decision_table(colab, orr, games), gains, info, summary, cost)
    OUT_MD.write_text(text, encoding="utf-8")
    table_csvs.write(OUT_MD, __file__)
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
