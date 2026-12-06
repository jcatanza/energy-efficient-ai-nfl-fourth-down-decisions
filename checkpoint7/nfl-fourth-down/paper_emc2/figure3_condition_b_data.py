"""Collect Condition B's loss, cost, energy and response time of the twelve models in one CSV: a check on figure3_data.py.

    python paper_emc2/figure3_condition_b_data.py        (writes results/emc2_figure3_condition_b_449.csv)

Loss: results/equal_weights_scores_449.csv, every play counting the same (study log entry 81). Cost: typed from Table 2
of the paper (results/emc2_cost_tokens_449.md, Condition B), as printed there; Qwen 2.5 7B ran on Colab, 0.015 USD per
1,000 calls (see figure3_data.py). Energy: results/energy_estimates_449.csv. Time: the means behind Lu Zhu's
response-time figure (results/emc2_notebook_values_449.md); Qwen 2.5 7B on the L4 card.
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
TIMES = RESULTS / "emc2_notebook_values_449.md"
MODELS = {  # id: (name in the paper, kind, cost in USD per 1,000 calls)
    "google/gemma-3-4b-it": ("Gemma 3 4B", "small", 0.0204),
    "qwen/qwen-2.5-7b-instruct": ("Qwen 2.5 7B", "small", 0.015),
    "meta-llama/llama-3.1-8b-instruct": ("Llama 3.1 8B", "small", 0.0166),
    "mistralai/ministral-8b-2512": ("Ministral 8B", "small", 0.0381),
    "qwen/qwen3.5-9b": ("Qwen3.5-9B, reasoning on", "small", 0.949),
    "qwen/qwen3.5-9b#reasoning-off": ("Qwen3.5-9B, reasoning off", "small", 0.0382),
    "ibm-granite/granite-4.2-8b": ("Granite 4.2 8B", "small", 0.261),
    "openai/gpt-oss-20b": ("gpt-oss-20b", "small", 0.101),
    "google/gemma-4-26b-a4b-it": ("Gemma 4 26B A4B", "small", 0.331),
    "nvidia/nemotron-3-nano-30b-a3b": ("Nemotron 3 Nano 30B A3B", "small", 0.149),
    "openai/gpt-5.6-sol": ("GPT-5.6 Sol", "large", 3.22),
    "anthropic/claude-opus-5.5": ("Claude Opus 5.5", "large", 8.08),
}
loss = {r["model"]: r for r in scores449.reliability_rows() if r["cond"] == "components"}
energy = {r["model_id"]: r for r in csv.DictReader(open(ENERGY)) if r["condition"] in ("Condition B", "Large Models Baseline 2")}
times = {}
for line in open(TIMES, encoding="utf-8"):
    m = re.match(r"\| (?:B|Large Models Baseline 2|LM2|Baseline 2) \| (\S+)(?: \[(\w+)\])? \| ([\d.]+) \|", line)
    if m and m.group(2) != "A100":
        times[m.group(1)] = float(m.group(3))
rows = []
for mid, (name, kind, cost) in MODELS.items():
    short = mid.split("/")[1]
    e = energy[mid]
    rows.append(dict(model=name, kind=kind, loss=round(float(loss[mid]["point"]), 4), loss_low=round(loss[mid]["lo"], 4),
                     loss_high=round(loss[mid]["hi"], 4), cost_usd_per_1000=cost, wh_per_1000_low=float(e["wh_per_1000_low"]),
                     wh_per_1000_high=float(e["wh_per_1000_high"]), seconds=times[short]))
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else RESULTS / "emc2_figure3_condition_b_449.csv"
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, rows[0])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(r)
