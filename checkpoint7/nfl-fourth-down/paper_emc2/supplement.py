"""Write the supplement the EMC2 paper names: each model's identifier, host and settings.

    python checkpoint7/nfl-fourth-down/paper_emc2/supplement.py     (writes paper_emc2/SUPPLEMENT.md)

It reads Lu Zhu's per-call table, plays_449/model_performance.csv, the input of cost_tokens.py (step 3 of
this folder's README), with the same calls of the study design: the ten small-model configurations in
Conditions A to E, every order, and the two large models in Conditions A and B (Large Models Baselines 1 and 2 in
Lu Zhu's table), usual order. The host
of each call, its temperature and its output limit come from that table, and the reasoning switch from
run_trial.py's model lists. A host's number format comes from the pin in run_trial.py. For the Colab runs,
the graphics card comes from each run's session or CodeCarbon record (CARDS); the vLLM version and the
weights come from the Colab notebook makers.
Each run's start date is the first saved reply's time stamp. Needs pandas.
"""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd
import re

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
REPO = STUDY.parent.parent
RESULTS = STUDY / "results"
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "colab"))

import make_qwen35_notebook as mq35  # noqa: E402
import make_qwen_notebook as mq  # noqa: E402
import run_trial as rt  # noqa: E402

CSV = REPO / "checkpoint8" / "test-results-and-graphs" / "plays_449" / "model_performance.csv"
OUT = HERE / "SUPPLEMENT.md"
FORMATS = ("bf16", "fp16", "fp8", "fp4", "int8", "int4")
# The paper's configurations, in the order of the cost page (cost_tokens.py).
CONFIGS = [
    ("Gemma 3 4B", "google/gemma-3-4b-it"),
    ("Llama 3.1 8B", "meta-llama/llama-3.1-8b-instruct"),
    ("Qwen3.5-9B, reasoning off", "qwen/qwen3.5-9b#reasoning-off"),
    ("Ministral 8B", "mistralai/ministral-8b-2512"),
    ("gpt-oss-20b", "openai/gpt-oss-20b"),
    ("Nemotron 3 Nano 30B A3B", "nvidia/nemotron-3-nano-30b-a3b"),
    ("Granite 4.2 8B", "ibm-granite/granite-4.2-8b"),
    ("Gemma 4 26B A4B", "google/gemma-4-26b-a4b-it"),
    ("Qwen3.5-9B, reasoning on", "qwen/qwen3.5-9b"),
    ("Qwen 2.5 7B", "qwen/qwen-2.5-7b-instruct"),
    ("GPT-5.6 Sol", "openai/gpt-5.6-sol"),
    ("Claude Opus 5.5", "anthropic/claude-opus-5.5"),
]
LARGE = {"openai/gpt-5.6-sol", "anthropic/claude-opus-5.5"}
# The names of the conditions: the paper's name, what the prompt adds to the game state, the `condition` field of the
# saved replies, the older name of the study log and early files, and the name in Lu Zhu's programs (scenario_labels.py).
NAMES = [
    ("Condition A", "nothing", "none", "system B", "Test A"),
    ("Condition B", "action-success probabilities", "components", "system C", "Test B"),
    ("Condition C", "action-success probabilities and expected points", "risk_no_labels", "system G without labels",
     "Test C"),
    ("Condition D", "heuristic rules", "heuristics_b", "system B+H", "Test D"),
    ("Condition E", "action-success probabilities and heuristic rules", "heuristics_c", "system C+H", "Test E"),
    ("Condition A, large models", "nothing", "none", "system E", "Large Models Baseline 1"),
    ("Condition B, large models", "action-success probabilities", "components", "system F", "Large Models Baseline 2"),
]
COLAB_WEIGHTS = {
    "qwen/qwen-2.5-7b-instruct": (mq.MODEL_HF, "not pinned", mq.VLLM_VERSION),
    "qwen/qwen3.5-9b": (mq35.MODEL_HF, mq35.MODEL_REVISION, mq35.VLLM_VERSION),
}
# The graphics card of each Colab run: (start of the run file's path, end of it, the record that names the card).
# The first match wins. A session record (.json) names it under "gpu", a CodeCarbon record (.csv) under
# "gpu_model"; the earliest Qwen 2.5 7B runs have neither, and study log entry 79 names their card.
EXTRA = RESULTS / "extra" / "colab"
CARDS = [
    ("extra/colab/", "_qwen35_reasoning_colab.jsonl", EXTRA / "session_qwen35_reasoning_extra_de.json"),
    ("", "_qwen35_reasoning_colab.jsonl", RESULTS / "session_qwen35_reasoning_heuristics_every_order.json"),
    ("extra/colab/trial_extra_abc_", "_qwen_colab.jsonl", EXTRA / "session_extra_abc.json"),
    ("extra/colab/trial_extra_de_", "_qwen_colab.jsonl", EXTRA / "session_extra_de.json"),
    ("g_no_labels/", "_qwen_colab.jsonl", RESULTS / "g_no_labels" / "session_g_no_labels_every_order_qwen_colab.json"),
    ("trial_heuristics_", "_qwen_colab.jsonl", RESULTS / "codecarbon_heuristics_every_order_qwen_colab.csv"),
    ("", "_qwen_colab.jsonl", "NVIDIA L4 (study log entry 79)"),
]


def n_actions(text):
    for sep in ("/", "|", ";", ","):
        if sep in text:
            return len([p for p in text.split(sep) if p.strip()])
    return 1


def design_calls(d):
    """The calls of the study design, as cost_tokens.py keeps them: Conditions A to E, and A and B for the large models."""
    n = d["actions_offered"].map(n_actions)
    design = ((n == 2) & d["action_order"].isin(["usual", "reversed"])) | (
        (n == 3) & d["action_order"].isin(["usual", "rotation_2", "rotation_3"]))
    design &= ~d["run_file"].str.contains("usual_rerun") & ~d["run_file"].str.contains("colab_gemma4")
    design &= ~((d["model_id"] == "qwen/qwen-2.5-7b-instruct") & (d["run_file"] == "trial_200.jsonl"))
    small = design & d["scenario"].isin(list("ABCDE")) & ~d["model_id"].isin(LARGE)
    large = (d["model_id"].isin(LARGE) & d["scenario"].isin(["Large Models Baseline 1", "Large Models Baseline 2"])
             & (d["action_order"] == "usual"))
    return d[(small | large) & d["model_id"].isin([m for _, m in CONFIGS])]


def names_lines():
    """The table of the condition names, as SUPPLEMENT.md and the repository's README show it."""
    lines = ["| The paper | Added to the game state | `condition` in the saved replies | Older name (study log, early files) "
             "| Lu Zhu's programs |", "|---|---|---|---|---|"]
    return lines + [f"| {paper} | {added} | `{cond}` | {old} | {lu} |" for paper, added, cond, old, lu in NAMES]


def number_format(model, provider):
    """The weights' number format named in the model's pin for this host, or 'not stated'."""
    for m, pins in rt.ALL_MODELS:
        if m == model:
            for pin in pins:
                head, _, tail = pin.partition("/")
                if head == provider.lower():
                    return tail if tail in FORMATS else "not stated"
    raise ValueError(f"no pin for {model} on {provider}")


def colab_card(run_file):
    """The graphics card of a Colab run, from the first record in CARDS that matches its file."""
    for start, end, source in CARDS:
        if run_file.startswith(start) and run_file.endswith(end):
            if isinstance(source, str):
                return source
            if source.suffix == ".json":
                return json.loads(source.read_text(encoding="utf-8"))["gpu"]
            with open(source, encoding="utf-8") as f:
                return next(csv.DictReader(f))["gpu_model"].removeprefix("1 x ")
    raise ValueError(f"no record of the card for {run_file}")


def start_date(run_file):
    with open(RESULTS / run_file, encoding="utf-8") as f:
        return json.loads(f.readline())["timestamp"][:10]


def hosts(rows, model):
    """'Host, format (calls)' for each OpenRouter host, and 'Colab, card (calls)' for each Colab card."""
    counts = Counter()
    for (provider, run_file), n in rows.groupby(["provider", "run_file"]).size().items():
        if provider == "-":
            counts[f"Google Colab, {colab_card(run_file)}"] += n
        else:
            counts[f"{provider} through OpenRouter, {number_format(model, provider)}"] += n
    return "; ".join(f"{h} ({n:,})" for h, n in sorted(counts.items(), key=lambda kv: -kv[1]))


def one(values, what):
    values = sorted(set(values) - {"-"})
    return ", ".join(values) if values else what


def settings_row(label, model, rows):
    colab = model in COLAB_WEIGHTS and (rows["provider"] == "-").any()
    if model in LARGE:
        reasoning = "the model's own (no switch sent)"
    elif model in rt.REASONING_OFF:
        reasoning = "off"
    elif model in {m for m, _ in rt.REASONING_MODELS}:
        reasoning = "on"
    else:
        reasoning = "none (not a reasoning model)"
    temperature = one(rows["temperature"], "not sent (the host's default)")
    limit = one([f"{int(float(v)):,}" for v in rows["max_output_tokens"] if v != "-"], "not recorded")
    dates = sorted({start_date(f) for f in rows["run_file"].unique()})
    weights = ""
    if colab:
        hf, revision, vllm = COLAB_WEIGHTS[model]
        weights = f" Colab: weights `{hf}` (revision {revision}), vLLM {vllm}."
    return (f"| {label} | `{rt.API_MODEL.get(model, model)}`{weights} | {hosts(rows, model)} | {temperature} "
            f"| {limit} | {reasoning} | {len(rows):,} | {dates[0]} to {dates[-1]} |")


def main():
    cols = ["model_id", "scenario", "provider", "run_file", "gpu", "actions_offered", "action_order",
            "temperature", "max_output_tokens", "case_id", "seed"]
    d = pd.read_csv(CSV, encoding="utf-8-sig", low_memory=False, usecols=cols, dtype=str).fillna("-")
    d = design_calls(d)
    seeds = d.groupby(["model_id", "scenario", "case_id", "action_order"])["seed"].agg(lambda s: tuple(sorted(s)))
    assert (seeds == ("1", "2", "3")).all(), seeds[seeds != ("1", "2", "3")].head()
    lines = [
        "# Supplement to the EMC2 paper",
        "",
        "This supplement belongs to the workshop paper \"Toward Energy-Efficient AI: Quantitative and Heuristic "
        "Prompt Augmentation as an Alternative to Language Model Scale\". The program "
        "`paper_emc2/supplement.py` writes it from the saved replies.",
        "",
        "## The names of the conditions",
        "",
        "The paper, the code and the study's older files name the conditions differently. Every prompt also gives "
        "the game state and lists the offered actions.",
        "",
        *names_lines(),
        "",
        "The older letters differ from the paper's: system B is Condition A, and system C is Condition B. System G "
        "gave Condition C's inputs plus two risk labels; the paper does not use it. System H is the program that "
        "follows the six heuristic rules exactly, one of the paper's two benchmarks.",
        "",
        "## The models, their hosts and their settings",
        "",
        "Each row counts the calls of the study design: for a small-model configuration, Conditions A to E on "
        "all 449 plays in every order the design asks for; for a large model, Conditions A and B on all 449 "
        "plays in the usual order. Each prompt was sent three times, with seeds 1, 2 and 3. Every call to OpenRouter named "
        "the hosts it could run on, with fallbacks to other hosts switched off; the table names the hosts that "
        "answered. The number format is the one the host states for the weights; bf16 and fp8 use 16 and 8 bits "
        "per weight. The Colab runs served the weights with vLLM on the graphics card named. The last column gives "
        "the first and last start date of the run files that hold the configuration's calls.",
        "",
        "| Configuration | Identifier | Host and number format (calls) | Temperature | Output limit (tokens) "
        "| Reasoning | Calls | Run files started |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for label, model in CONFIGS:
        lines.append(settings_row(label, model, d[d["model_id"] == model]))
    invalid_page = (RESULTS / "invalid_as_worst_equal_weights_449.md").read_text(encoding="utf-8")
    if f"Behind the 54 model+conditions lie {len(d):,} replies" not in invalid_page:
        found = re.search(r"Behind the 54 model\+conditions lie ([\d,]+) replies", invalid_page)
        raise ValueError(f"the supplement counts {len(d):,} calls, but the page on invalid replies counts "
                         f"{found.group(1) if found else 'no number'}")
    lines += [
        "",
        f"The rows add up to {len(d):,} calls. The page on invalid replies, "
        "`checkpoint7/nfl-fourth-down/results/invalid_as_worst_equal_weights_449.md`, counts the same "
        f"{len(d):,} replies behind the paper's 54 configurations.",
        "",
        "## How the H1 limit was chosen",
        "",
        "We set the 1-point cut-off of the reliability test on 7 November 2026, before any model ran, and kept "
        "it on 10 November, before any of the 200 test plays was scored. We chose the H1 limit, a quarter of "
        "that cut-off, on 17 November 2026, after we had seen first results. With any limit from 0.20 to 0.73 "
        "points, Gemma 4 is the only small model that passes against both large models "
        "(`paper_emc2/h1_limit_check.py`).",
        "",
        "## Where the prompts, replies and code are",
        "",
        "| What | Where |",
        "|---|---|",
        "| Every prompt of Conditions A to E, word for word, play by play | the case files in "
        "`checkpoint7/nfl-fourth-down/` `cases_200/`, `cases_between/` and `cases_extra/`, with the other orders "
        "of the actions in `position/` for the first 200 plays |",
        "| One play's five prompts, and the check that every saved reply answered a saved prompt "
        "| `checkpoint7/nfl-fourth-down/paper_emc2/SAMPLE_PROMPTS.md` |",
        "| The programs that built the prompts of Conditions C to E | `checkpoint7/nfl-fourth-down/system_g/` and"
        " `checkpoint7/nfl-fourth-down/rules_page/` |",
        "| Every saved reply, with its prompt's checksum, host, settings and time | `checkpoint7/nfl-fourth-down/results/` |",
        "| The program that sent every call | `checkpoint7/nfl-fourth-down/run_trial.py` |",
        "| The Colab notebooks and their makers | `checkpoint7/nfl-fourth-down/colab/` |",
        "| The programs behind every number of the paper | `checkpoint7/nfl-fourth-down/paper_emc2/` (its README gives the order) |",
        "| The study's record of every decision, run and check | `checkpoint7/nfl-fourth-down/study_log.md` |",
        "",
        "## Checks of the models' rationales",
        "",
        "Every prompt also asks for a brief justification, its rationale. The study checked these rationales in four "
        "ways and also tested asking for the rationale first. The paper reports none of this. "
        "[A separate page](RATIONALE_CHECKS.md) restates this work under the paper's names, with the plays that "
        "each part covers.",
        "",
        "## Studies the paper does not report",
        "",
        "The study also ran nine side studies that the paper leaves out. Among them are trained models, two kinds "
        "of decision model and a check of the models' training dates. [A separate page](OTHER_STUDIES.md) restates "
        "them under the paper's names, with the plays that each one covers.",
        "",
    ]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT.relative_to(REPO)}: {len(CONFIGS)} configurations, {len(d):,} calls")


if __name__ == "__main__":
    main()
