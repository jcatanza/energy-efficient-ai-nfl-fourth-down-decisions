"""Rebuild the paper's Table 2 (mean tokens per call and cost, Condition B) from Lu Zhu's per-call table.

Reads model_performance.csv, the per-call table Lu's model_performance.py writes
(checkpoint8/test-results-and-graphs for 300 plays, its plays_449/ folder for 449 plays).
It keeps only the calls of the study design: two-action plays in the usual and reversed
orders, three-action plays in the usual order and its two rotations. The large models
answered only in the usual order. It also counts the calls with no recorded price in
Conditions A and B, for the limits paragraph of the cost subsection.

    python paper_emc2/cost_tokens.py        (449 plays; writes results/emc2_cost_tokens_449.md)
    python paper_emc2/cost_tokens.py RESULTS_DIR {300,449} OUT.md

The repository does not keep model_performance.csv (148 MB on 449 plays). Lu Zhu's
checkpoint8/test-results-and-graphs/model_performance.py --plays 449 writes it from the committed replies.
The Colab rows price each session's inference time at 0.10 USD a compute unit. Needs pandas.
"""

import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent
LU = REPO / "checkpoint8" / "test-results-and-graphs"


def shown(path):
    """A path as the page prints it: inside the repository when it is there."""
    path = Path(path).resolve()
    return str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path)


if len(sys.argv) == 4:
    results, plays, out = Path(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
elif len(sys.argv) != 1:
    sys.exit(__doc__)
else:
    results, plays, out = LU, 449, HERE.parent / "results" / "emc2_cost_tokens_449.md"
assert plays in (300, 449), plays
csv = results / ("plays_449/" if plays == 449 else "") / "model_performance.csv"
cols = ["scenario", "model_id", "actions_offered", "action_order", "decision_valid", "input_tokens",
        "output_tokens", "reasoning_tokens", "api_cost_usd", "provider", "play_set", "run_file"]
d = pd.read_csv(csv, encoding="utf-8-sig", low_memory=False, usecols=cols)

# Models of the lineup, in Table 2's order (cheapest first, large models last).
ROWS = [
    ("Gemma 3 4B", "google/gemma-3-4b-it"),
    ("Llama 3.1 8B", "meta-llama/llama-3.1-8b-instruct"),
    ("Qwen3.5-9B, reasoning off", "qwen/qwen3.5-9b#reasoning-off"),
    ("Ministral 8B", "mistralai/ministral-8b-2512"),
    ("gpt-oss-20b", "openai/gpt-oss-20b"),
    ("Nemotron 3 Nano 30B A3B", "nvidia/nemotron-3-nano-30b-a3b"),
    ("Granite 4.2 8B", "ibm-granite/granite-4.2-8b"),
    ("Gemma 4 26B A4B", "google/gemma-4-26b-a4b-it"),
    ("Qwen3.5-9B, reasoning on", "qwen/qwen3.5-9b"),
    ("Qwen 2.5 7B (Colab)", "qwen/qwen-2.5-7b-instruct"),
    ("GPT-5.6 Sol", "openai/gpt-5.6-sol"),
    ("Claude Opus 5.5", "anthropic/claude-opus-5.5"),
]
LARGE = {"openai/gpt-5.6-sol", "anthropic/claude-opus-5.5"}


def n_actions(text):
    text = str(text)
    for sep in ("/", "|", ";", ","):
        if sep in text:
            return len([p for p in text.split(sep) if p.strip()])
    return 1


d["n_actions"] = d["actions_offered"].map(n_actions)
assert set(d["n_actions"].unique()) <= {2, 3}, d["n_actions"].unique()
design = ((d["n_actions"] == 2) & d["action_order"].isin(["usual", "reversed"])) | (
    (d["n_actions"] == 3) & d["action_order"].isin(["usual", "rotation_2", "rotation_3"]))
# The 200 test plays have a second usual-order run (trial_200_usual_rerun_bc.jsonl); Lu's
# efficiency table, and revision 22's 2,256 calls per model, use the first run only.
design &= ~d["run_file"].astype(str).str.contains("usual_rerun")
# The Colab 4-bit Gemma 4 run is outside the study design (as in Figure 4's program).
design &= ~d["run_file"].astype(str).str.contains("colab_gemma4")
# Qwen 2.5 7B ran on Colab; its plain trial_200.jsonl usual-order run is outside the design.
design &= ~((d["model_id"] == "qwen/qwen-2.5-7b-instruct") & (d["run_file"] == "trial_200.jsonl"))
small_b = (d["scenario"] == "B") & design
large_b = (d["scenario"] == "Large Models Baseline 2") & (d["action_order"] == "usual")
valid = d["decision_valid"].astype(str).str.lower().isin(["true", "1", "1.0"])


def sig3(x):
    return f"{x:#.3g}" if x < 1000 else f"{x:,.0f}"


lines = [f"# Table 2 rebuilt, {plays} plays", "",
         f"From {shown(csv)}. Condition B for the small models, Large Models Baseline 2 for the large models.", "",
         "Each cost per call is the mean billed price over the calls with a recorded price. "
         "The cost per valid decision applies that mean to all calls and divides by the valid decisions. "
         "The last column counts the calls without a price.", "",
         "| Model | Calls | Valid | Input tokens per call | Output tokens per call | Reasoning tokens per call "
         "| Cost per 1,000 calls (USD, mean of priced calls) | Cost per 1,000 valid decisions (USD) "
         "| Calls with no price |",
         "|---|---|---|---|---|---|---|---|---|"]
for label, model in ROWS:
    rows = d[(d["model_id"] == model) & (large_b if model in LARGE else small_b)]
    n, nv = len(rows), int(valid[rows.index].sum())
    if model not in LARGE:
        assert n == {300: 2256, 449: 3447}[plays], (model, n)
    priced = rows["api_cost_usd"].dropna()
    reasoning = rows["reasoning_tokens"].dropna()
    if model == "qwen/qwen-2.5-7b-instruct":
        cost, cost_valid, reason = "no bill per call", "no bill per call", "not recorded"
    else:
        mean = priced.mean()
        cost, cost_valid = sig3(mean * 1000), sig3(mean * n / nv * 1000)
        reason = f"{reasoning.mean():,.0f}" if len(reasoning) else "not recorded"
    lines.append(f"| {label} | {n:,} | {nv:,} | {rows['input_tokens'].mean():,.0f} | "
                 f"{rows['output_tokens'].mean():,.0f} | {reason} | {cost} | {cost_valid} | {n - len(priced):,} |")

lines += ["", "## Calls with no recorded price, Conditions A and B (design calls, Colab excluded)", "",
          "| Model | Condition | Calls | No price |", "|---|---|---|---|"]
for label, model in ROWS:
    if model in LARGE or model == "qwen/qwen-2.5-7b-instruct":
        continue
    for cond in ("A", "B"):
        rows = d[(d["model_id"] == model) & (d["scenario"] == cond) & design]
        missing = int(rows["api_cost_usd"].isna().sum())
        if missing:
            lines.append(f"| {label} | {cond} | {len(rows):,} | {missing:,} |")
# Paragraph after Table 2: cost and input tokens by condition (design calls, small models).
lines += ["", "## Small models by condition: mean input tokens and cost per 1,000 calls (mean of priced calls)", "",
          "| Model | " + " | ".join(f"{c} input | {c} cost" for c in "ABCDE") + " |",
          "|---|" + "---|---|" * 5]
ranges = {c: [] for c in "ABCDE"}
for label, model in ROWS:
    if model in LARGE:
        continue
    cells = []
    for cond in "ABCDE":
        rows = d[(d["model_id"] == model) & (d["scenario"] == cond) & design]
        mean_in = rows["input_tokens"].mean()
        ranges[cond].append(mean_in)
        priced = rows["api_cost_usd"].dropna()
        cost = sig3(priced.mean() * 1000) if len(priced) and model != "qwen/qwen-2.5-7b-instruct" else "none"
        cells.append(f"{mean_in:,.0f} | {cost}")
    lines.append(f"| {label} | " + " | ".join(cells) + " |")
lines += ["", "| Condition | Lowest mean input tokens | Highest |", "|---|---|---|"]
for cond in "ABCDE":
    lines.append(f"| {cond} | {min(ranges[cond]):,.0f} | {max(ranges[cond]):,.0f} |")

# Colab: the time during which calls ran, priced at 0.10 USD per compute unit.
RATE = {"L4": 2.33, "A100": 6.73}
eff = pd.read_csv(results / ("plays_449/" if plays == 449 else "") / "computational_effeciency_analysis"
                  / "computational_effeciency_analysis.csv", encoding="utf-8-sig", low_memory=False)
col = eff[(eff["row_type"] == "colab_session") & ~eff["model_label"].astype(str).str.contains("4-bit")].copy()
col["card"] = col["gpu"].astype(str).map(lambda g: "L4" if "L4" in g else "A100")
col["usd"] = col["inference_time_s"] / 3600 * col["card"].map(RATE) * 0.10
lines += ["", "## Colab sessions (inference time priced at 0.10 USD per unit)", "",
          "| Model | Card | Card as recorded | Conditions | Calls | Inference seconds | USD |", "|---|---|---|---|---|---|---|"]
for r in col.itertuples():
    lines.append(f"| {r.model_label} | {r.card} | {r.gpu} | {', '.join(c.strip() for c in str(r.scenarios_covered).split('|'))} | {r.measured_session_calls:,.0f} | "
                 f"{r.inference_time_s:,.1f} | {r.usd:.4f} |")


def per_1000(model, conds, card):
    """USD per 1,000 calls over the sessions that hold only these conditions or share them evenly."""
    usd = calls = 0.0
    for r in col[(col["model_label"] == model) & (col["card"] == card)].itertuples():
        covered = [c.strip() for c in str(r.scenarios_covered).split("|")]
        share = [c for c in covered if c in conds]
        if not share or pd.isna(r.inference_time_s):
            continue
        usd += r.usd * len(share) / len(covered)
        calls += r.measured_session_calls * len(share) / len(covered)
    return usd / calls * 1000 if calls else float("nan")


lines += ["", "| Quoted figure | USD per 1,000 calls |", "|---|---|",
          f"| Qwen 2.5 7B, Condition C, L4 | {per_1000('qwen-2.5-7b-instruct', ['C'], 'L4'):.4f} |",
          f"| Qwen 2.5 7B, Conditions D and E, A100 | {per_1000('qwen-2.5-7b-instruct', ['D', 'E'], 'A100'):.4f} |",
          f"| Qwen3.5-9B reasoning on, Conditions D and E, A100 (sessions with a recorded time) | "
          f"{per_1000('qwen3.5-9b', ['D', 'E'], 'A100'):.4f} |"]
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("wrote", out)
