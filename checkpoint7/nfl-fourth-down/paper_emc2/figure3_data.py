"""Collect loss, cost, energy and response time of all 54 configurations in one CSV, for the EMC2 paper's Figure 3.

    python paper_emc2/figure3_data.py        (writes results/emc2_figure3_data_449.csv; run figure3_condition_b_data.py first)

Loss: results/equal_weights_scores_449.csv, every play counting the same (study log entry 81). Cost: billed prices of
results/emc2_cost_tokens_449.md (Condition B is Table 2 of the paper) and, for the large models in Condition A, Lu Zhu's
449-play efficiency file. Energy: results/energy_estimates_449.csv. Time: results/emc2_notebook_values_449.md.

Colab runs have no bill per call. COLAB below holds their cost, the card's price for the inference time, typed from a
hand calculation on the colab_session rows of the efficiency file at 0.10 USD a compute unit, with each session's rate
in compute units per hour: Qwen 2.5 7B on the L4 (2.33) in Conditions A and B, 0.0149 and 0.0154 from its two sessions,
0.0151 together; in C, 0.0163; in D and E, 0.0158 on an 80 GB A100 (10.99) and 0.0110 on an A100 at that week's rate
(6.73), 0.0127 together; Qwen3.5-9B with reasoning on in D and E, 0.374 from its later 40 GB A100 session (8.36).
All in USD per 1,000 calls; COLAB holds them rounded to two significant figures.
"""
import csv
import re
import sys
from pathlib import Path

import scores449

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
RESULTS = STUDY / "results"
REPO = STUDY.parent.parent
ENERGY = RESULTS / "energy_estimates_449.csv"
CALLS = (REPO / "checkpoint8/test-results-and-graphs/plays_449/computational_effeciency_analysis"
         / "computational_effeciency_analysis.csv")
COSTS, TIMES = RESULTS / "emc2_cost_tokens_449.md", RESULTS / "emc2_notebook_values_449.md"
CONDITION_B = RESULTS / "emc2_figure3_condition_b_449.csv"
LETTER = {"none": "A", "components": "B", "risk_no_labels": "C", "heuristics_b": "D", "heuristics_c": "E"}
LARGE = {"Large Models Baseline 1": "A", "Large Models Baseline 2": "B"}
NAMES = {"google/gemma-3-4b-it": "Gemma 3 4B", "qwen/qwen-2.5-7b-instruct": "Qwen 2.5 7B",
         "meta-llama/llama-3.1-8b-instruct": "Llama 3.1 8B", "mistralai/ministral-8b-2512": "Ministral 8B",
         "qwen/qwen3.5-9b": "Qwen3.5-9B, reasoning on", "qwen/qwen3.5-9b#reasoning-off": "Qwen3.5-9B, reasoning off",
         "ibm-granite/granite-4.2-8b": "Granite 4.2 8B", "openai/gpt-oss-20b": "gpt-oss-20b",
         "google/gemma-4-26b-a4b-it": "Gemma 4 26B A4B", "nvidia/nemotron-3-nano-30b-a3b": "Nemotron 3 Nano 30B A3B",
         "openai/gpt-5.6-sol": "GPT-5.6 Sol", "anthropic/claude-opus-5.5": "Claude Opus 5.5"}
# cost of the Colab runs, USD per 1,000 calls (D and E ran in the same sessions, so they share one figure)
COLAB = {("Qwen 2.5 7B", "A"): 0.015, ("Qwen 2.5 7B", "B"): 0.015, ("Qwen 2.5 7B", "C"): 0.016, ("Qwen 2.5 7B", "D"): 0.013,
         ("Qwen 2.5 7B", "E"): 0.013, ("Qwen3.5-9B, reasoning on", "D"): 0.37, ("Qwen3.5-9B, reasoning on", "E"): 0.37}

cost = dict(COLAB)
part = open(COSTS, encoding="utf-8").read().split("## Small models by condition")[1].split("\n\n| Condition")[0]
for line in part.splitlines():
    cells = [c.strip() for c in line.strip("|").split("|")]
    name = cells[0].replace(" (Colab)", "")
    if name in NAMES.values():
        for letter, value in zip("ABCDE", cells[2::2]):
            if value != "none":
                assert (name, letter) not in cost, (name, letter)
                cost[name, letter] = float(value)
total = {}
for r in csv.DictReader(open(CALLS, encoding="utf-8-sig")):
    if r["row_type"] == "call_group" and r["scenario"] in LARGE:
        n, usd = total.get((r["model_id"], LARGE[r["scenario"]]), (0, 0.0))
        total[r["model_id"], LARGE[r["scenario"]]] = (n + float(r["api_cost_usd_n"]), usd + float(r["api_cost_usd_total"]))
for (mid, letter), (n, usd) in total.items():
    cost[NAMES[mid], letter] = round(1000 * usd / n, 4)

energy = {}
for r in csv.DictReader(open(ENERGY)):
    letter = LARGE.get(r["condition"]) or r["condition"].split()[-1]
    energy[r["model_id"], letter] = (float(r["wh_per_1000_low"]), float(r["wh_per_1000_high"]))
times = {}
for line in open(TIMES, encoding="utf-8"):
    m = re.match(r"\| ([A-E]|Large Models Baseline [12]) \| (\S+)(?: \[(.+?)\])? \| ([\d.]+) \|", line)
    if m:
        times.setdefault((m[2], LARGE.get(m[1], m[1])), {})[m[3] or "OpenRouter"] = float(m[4])

rows = []
for r in scores449.reliability_rows():
    name, letter = NAMES[r["model"]], LETTER[r["cond"]]
    where = times[r["model"].split("/")[1], letter]
    place = "L4" if "L4" in where else next(iter(where))     # Qwen 2.5 7B in A and B ran on both cards; the L4 is used
    low, high = energy[r["model"], letter]
    rows.append(dict(model=name, kind="large" if name in ("GPT-5.6 Sol", "Claude Opus 5.5") else "small", condition=letter,
                     loss=round(float(r["point"]), 4), loss_low=round(r["lo"], 4), loss_high=round(r["hi"], 4),
                     reliably_below_1=bool(r["passes"]), cost_usd_per_1000=cost[name, letter], wh_per_1000_low=low,
                     wh_per_1000_high=high, seconds=where[place], measured_on=place))
assert len(rows) == 54
# Condition B must be the data of the present Figure 3
for o in csv.DictReader(open(CONDITION_B)):
    n = next(r for r in rows if r["model"] == o["model"] and r["condition"] == "B")
    for k in ("loss", "cost_usd_per_1000", "wh_per_1000_low", "wh_per_1000_high", "seconds"):
        assert abs(n[k] - float(o[k])) <= 0.002 * float(o[k]), (o["model"], k, n[k], o[k])
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else RESULTS / "emc2_figure3_data_449.csv"
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, rows[0])
    w.writeheader()
    w.writerows(rows)
below = [r for r in rows if r["loss"] < 1]
print(len(rows), "configurations,", len(below), "below 1 point,", sum(r["reliably_below_1"] for r in rows), "reliably")
