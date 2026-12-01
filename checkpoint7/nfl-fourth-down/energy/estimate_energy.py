"""Estimated energy and carbon of the replies behind the paper's 54 model+conditions.

Every figure here is an ESTIMATE from EcoLogits 0.12.0, except the card energy measured on Colab,
which the last table sets beside the estimate for the same calls. The estimate for one reply
takes the model's parameter counts, the reply's output tokens (reasoning tokens included) and
the call's elapsed time. Input tokens do not enter it.

Choices (Joseph Catanzarite, 30 November 2026 UTC): one data-centre overhead factor (PUE) range,
1.09 to 1.20, for every model, and carbon from the United States electricity factor for every
reply, an assumption the paper states.

The parameter counts come from EcoLogits' own model list where it holds the model, and from
models/model_facts.json otherwise. The generation speeds EcoLogits lists for some models are not
used in the main figures, so one method covers all twelve; a second table shows their effect.

    uv run --no-project --with-requirements ../../tests/requirements.txt \\
        python energy/estimate_energy.py
    ... python energy/estimate_energy.py --plays 449    # all 449 (study log entry 80)

With --plays 449 it writes results/energy_estimates_449.md and its CSV file.
"""

import csv
import json
import statistics
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
for folder in ("equal_weights", "figures", "colab"):
    sys.path.insert(0, str(STUDY / folder))

import score_equal_weights as ew  # noqa: E402  (puts real_mix on the path)
import make_figures_table4 as t4  # noqa: E402
import qwen_colab_run_figures as colab  # noqa: E402
from ecologits.electricity_mix_repository import electricity_mixes  # noqa: E402
from ecologits.impacts import llm  # noqa: E402
from ecologits.model_repository import models as ecologits_models  # noqa: E402

srm, sc, st, gnl, heur = ew.srm, ew.sc, ew.st, ew.gnl, ew.heur

ECOLOGITS_VERSION = "0.12.0"
PUE_LOW, PUE_HIGH = 1.09, 1.20
ZONE = "USA"
RESULTS = srm.RESULTS
OUT_MD = RESULTS / "energy_estimates.md"
OUT_CSV = RESULTS / "energy_estimates.csv"
FACTS = STUDY / "models" / "model_facts.json"
# Written once by energy/save_host_list.py: where OpenRouter listed each host that day.
HOSTS = RESULTS / "openrouter_hosts_11-30-2026-rev01.csv"
MINISTRAL = "mistralai/ministral-8b-2512"

# The study's model ID -> the entry of EcoLogits' list that holds the same model.
LISTED = {
    "anthropic/claude-opus-5.5": ("anthropic", "claude-opus-5-5"),
    "openai/gpt-5.6-sol": ("openai", "gpt-5.6-sol"),
    "google/gemma-4-26b-a4b-it": ("google_genai", "gemma-4-26b-a4b-it"),
    "openai/gpt-oss-20b": ("huggingface_hub", "openai/gpt-oss-20b"),
    "meta-llama/llama-3.1-8b-instruct": (
        "huggingface_hub",
        "meta-llama/Meta-Llama-3.1-8B-Instruct",
    ),
    "mistralai/ministral-8b-2512": ("mistralai", "ministral-8b-2512"),
}

# Each measured Colab session whose calls are behind the paper's figures: the card monitor, the
# reply files it covers, the UTC time the covered calls start at (None: every call) and the label.
# The session of Conditions A and B is left out: it also ran a test the paper no longer reports.
SESSIONS = (
    {
        "label": "Qwen 2.5 7B, Condition C",
        "card": "L4",
        "monitor": "g_no_labels/monitor_g_no_labels_every_order_qwen_colab.csv",
        "replies": "g_no_labels/trial_g_no_labels_*_qwen_colab.jsonl",
        "since": None,
    },
    {
        "label": "Qwen 2.5 7B, Conditions D and E",
        "card": "A100",
        "monitor": "monitor_heuristics_every_order_qwen_colab.csv",
        "replies": "trial_heuristics_*_qwen_colab.jsonl",
        "since": None,
    },
    {
        "label": "Qwen3.5-9B reasoning on, Conditions D and E, calls after the restart",
        "card": "A100",
        "monitor": "monitor_qwen35_reasoning_heuristics_every_order.csv",
        "replies": "trial_heuristics_*_qwen35_reasoning_colab.jsonl",
        "since": "2026-11-22T05:57:12+00:00",
    },
)


# ---------------------------------------------------------------- the replies


# The Colab sessions on the 149 extra plays (--plays 449), whose files lie in results/extra/colab/.
EXTRA_SESSIONS = tuple(
    {
        "label": label,
        "card": card,
        "monitor": f"extra/colab/monitor_{name}.csv",
        "replies": f"extra/colab/{replies}",
        "since": None,
    }
    for label, card, name, replies in (
        (
            "Qwen 2.5 7B, Conditions A to C, extra plays",
            "L4",
            "extra_abc",
            "trial_extra_abc_*_qwen_colab.jsonl",
        ),
        (
            "Qwen 2.5 7B, Conditions D and E, extra plays",
            "A100",
            "extra_de",
            "trial_extra_de_*_qwen_colab.jsonl",
        ),
        (
            "Qwen3.5-9B reasoning on, Conditions D and E, extra plays",
            "A100",
            "qwen35_reasoning_extra_de",
            "trial_extra_de_*_qwen35_reasoning_colab.jsonl",
        ),
    )
)


def raw_sources(plays=300, extra=None):
    """{condition: {order: raw records}} from the files the equal-weights scorer reads."""
    if plays == 449:
        import plays449

        rows, _ = plays449.load_raw(extra or plays449.EXTRA)
        return plays449.add_new(raw_sources(), rows)

    def load(names):
        return [
            r
            for n in names
            if (RESULTS / n).exists()
            for r in st.load_latest(RESULTS / n)
        ]

    a_b = t4.raw_records()
    no_labels = {o: load(names) for o, names in gnl.FILES.items()}
    heuristics = {o: load(names) for o, names in heur.FILES.items()}
    return {
        "none": a_b,
        "components": a_b,
        "risk_no_labels": no_labels,
        "heuristics_b": heuristics,
        "heuristics_c": heuristics,
    }


def cells(sources, n_actions):
    """{(model, condition): replies}, the replies each of the paper's 54 figures rests on: every
    designed order for a small model, the usual order for a large one."""
    out = {}
    for model in ew.small_models():
        for cond, _ in ew.SMALL_CONDITIONS:
            out[(model, cond)] = [
                r
                for order, rows in sources[cond].items()
                for r in rows
                if r["model_id"] == model
                and r["condition"] == cond
                and order in srm.sb.orders_of(n_actions[r["case_id"]])
            ]
    for model in ew.LARGE_MODELS:
        for cond, _ in ew.LARGE_BASELINES:
            out[(model, cond)] = [
                r
                for r in sources[cond]["usual"]
                if r["model_id"] == model and r["condition"] == cond
            ]
    return out


def paper_replies(plays=300, extra=None):
    """The 54 cells of raw replies, checked against the replies the scorer reads: the same plays
    with the same outcomes, cell by cell."""
    _, info, scored = ew.load(plays, extra)
    raw = cells(raw_sources(plays, extra), info[0])
    expected = cells(scored, info[0])
    for cell, rows in expected.items():
        want = Counter((r["case_id"], r["outcome"]) for r in rows)
        got = Counter((r["case_id"], r["outcome"]) for r in raw[cell])
        if got != want or not rows:
            raise ValueError(f"{cell}: the raw replies differ from the scored replies")
    return raw


def identity(r):
    """What names one kept record: the call it answers and the time it was sent."""
    keys = ("model_id", "case_id", "condition", "seed", "timestamp")
    return tuple(r.get(k) for k in keys)


def resent_replies(replies, results=RESULTS):
    """The identities of the replies that followed a failed record of the same call in their run
    file: a call sent again in a later round, which the reply's own count of attempts leaves
    out."""
    wanted = {identity(r) for r in replies}
    found = set()
    for path in sorted(results.rglob("*.jsonl")):
        failed = set()
        with path.open(encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                name = identity(r)
                if name in wanted and name[:4] in failed:
                    found.add(name)
                if r.get("outcome") == "call_error":
                    failed.add(name[:4])
    return found


# ---------------------------------------------------------------- the estimate


def model_spec(model):
    """Parameter counts in billions (active as a low and a high value) and their source."""
    if model in LISTED:
        entry = ecologits_models.find_model(*LISTED[model])
        params = entry.architecture.parameters
        total = getattr(params, "total", params)
        active = getattr(params, "active", params)
        deployment = entry.deployment
        return {
            "total": total,
            "active_low": getattr(active, "min", active),
            "active_high": getattr(active, "max", active),
            "source": "EcoLogits' list",
            "entry": "/".join(LISTED[model]),
            "tps": deployment.tps if deployment else None,
            "ttft": deployment.ttft if deployment else None,
            "warnings": [str(getattr(w, "code", w)) for w in entry.warnings or []],
        }
    return study_spec(model)


def study_spec(model):
    """The same, from the study's own record in models/model_facts.json."""
    # "#reasoning-off" marks a way of calling the same weights.
    weights_id = model.split("#")[0]
    facts = json.loads(FACTS.read_text(encoding="utf-8"))["models"][weights_id]
    total = facts["parameters"] / 1e9
    active = (facts.get("active_parameters") or facts["parameters"]) / 1e9
    return {
        "total": total,
        "active_low": active,
        "active_high": active,
        "source": "the study's model facts",
        "entry": facts["weights"],
        "tps": None,
        "ttft": None,
        "warnings": [],
    }


def size_differences():
    """The models whose EcoLogits counts differ from the study's record, where it has one."""
    recorded = json.loads(FACTS.read_text(encoding="utf-8"))["models"]
    out = []
    for model in LISTED:
        if not recorded.get(model, {}).get("parameters"):
            continue
        used, study = model_spec(model), study_spec(model)
        pairs = [
            (used["total"], study["total"]),
            (used["active_low"], study["active_low"]),
        ]
        if any(num(a) != num(b) for a, b in pairs):
            out.append((model, pairs))
    return out


def ministral_with_the_study_size(raw):
    """Condition B's Wh per 1,000 replies for Ministral 8B: as estimated, and with the count of
    the study's record in place of EcoLogits' count."""
    replies = raw[(MINISTRAL, "components")]
    n = len(replies)
    return tuple(
        tuple(1000 * wh / n for wh in bounds(spec, replies)[:2])
        for spec in (model_spec(MINISTRAL), study_spec(MINISTRAL))
    )


def zone_mix():
    return electricity_mixes.find_electricity_mix(zone=ZONE)


def impacts(active, total, tokens, elapsed, pue, tps=None, ttft=None):
    """(energy in Wh, grams of CO2 equivalent from that electricity) for one reply."""
    mix = zone_mix()
    result = llm.compute_llm_impacts(
        model_active_parameter_count=active,
        model_total_parameter_count=total,
        output_token_count=tokens,
        request_latency=elapsed,
        if_electricity_mix_adpe=mix.adpe,
        if_electricity_mix_pe=mix.pe,
        if_electricity_mix_gwp=mix.gwp,
        if_electricity_mix_wue=mix.wue,
        datacenter_pue=pue,
        datacenter_wue=0,
        tps=tps,
        ttft=ttft,
    )
    return result.energy.value * 1000, result.usage.gwp.value * 1000


def bounds(spec, rows, deployment=False):
    """Summed (energy low, energy high, carbon low, carbon high) over the replies. The low end
    takes the low active count and the low PUE; the high end takes both high values."""
    speed = {"tps": spec["tps"], "ttft": spec["ttft"]} if deployment else {}
    total = [0.0, 0.0, 0.0, 0.0]
    for r in rows:
        tokens, elapsed = r.get("output_tokens"), r.get("elapsed_s")
        if tokens is None or elapsed is None:
            raise ValueError(
                f"{r['model_id']} {r['case_id']}: no output tokens or elapsed time"
            )
        for i, (active, pue) in enumerate(
            ((spec["active_low"], PUE_LOW), (spec["active_high"], PUE_HIGH))
        ):
            energy, carbon = impacts(
                active, spec["total"], tokens, elapsed, pue, **speed
            )
            total[i] += energy
            total[2 + i] += carbon
    return total


def estimate_rows(raw):
    rows = []
    for (model, cond), replies in raw.items():
        spec = model_spec(model)
        e_lo, e_hi, c_lo, c_hi = bounds(spec, replies)
        n = len(replies)
        valid = sum(r["outcome"] == "ok" for r in replies)
        rows.append(
            {
                "model_id": model,
                "model": sc.NAMES[model],
                "condition": ew.label_of(model, cond),
                "replies": n,
                "valid_replies": valid,
                "mean_output_tokens": statistics.fmean(
                    r["output_tokens"] for r in replies
                ),
                "wh_per_1000_low": 1000 * e_lo / n,
                "wh_per_1000_high": 1000 * e_hi / n,
                "gco2e_per_1000_low": 1000 * c_lo / n,
                "gco2e_per_1000_high": 1000 * c_hi / n,
                "wh_per_1000_valid_low": 1000 * e_lo / valid,
                "wh_per_1000_valid_high": 1000 * e_hi / valid,
                "total_wh_low": e_lo,
                "total_wh_high": e_hi,
            }
        )
    return rows


def speed_rows(raw):
    """The effect of EcoLogits' listed generation speeds, for the models that have them."""
    rows = []
    for (model, cond), replies in raw.items():
        spec = model_spec(model)
        if spec["tps"] is None:
            continue
        main = bounds(spec, replies)
        listed = bounds(spec, replies, deployment=True)
        n = len(replies)
        rows.append(
            {
                "model": sc.NAMES[model],
                "condition": ew.label_of(model, cond),
                "main": (1000 * main[0] / n, 1000 * main[1] / n),
                "listed": (1000 * listed[0] / n, 1000 * listed[1] / n),
            }
        )
    return rows


# ---------------------------------------------------------------- measured beside estimated


def card_only_wh(spec, rows):
    """EcoLogits' estimate of the cards alone: no server around them and no overhead factor."""
    cards = llm.gpu_required_count(
        llm.model_required_memory(spec["total"], llm.MODEL_QUANTIZATION_BITS),
        llm.GPU_MEMORY,
    )
    return (
        1000
        * cards
        * sum(
            llm.gpu_energy(
                spec["active_low"],
                r["output_tokens"],
                llm.BATCH_SIZE,
                llm.GPU_ENERGY_ALPHA,
                llm.GPU_ENERGY_BETA,
                llm.GPU_ENERGY_GAMMA,
            )
            for r in rows
        )
    )


def session_replies(session):
    paths = sorted(RESULTS.glob(session["replies"]))
    covered = {
        n for files in (*gnl.FILES.values(), *heur.FILES.values()) for n in files
    }
    if session in EXTRA_SESSIONS:
        import plays449

        covered = {
            f"extra/{path.relative_to(plays449.EXTRA).as_posix()}"
            for path, *_ in plays449.planned_files()
        }
    strays = [p for p in paths if p.relative_to(RESULTS).as_posix() not in covered]
    if not paths or strays:
        raise ValueError(
            f"{session['label']}: reply files not behind the paper: {strays}"
        )
    since = session["since"]
    start = datetime.fromisoformat(since).timestamp() if since else None
    rows = colab.records(paths)
    if start is not None:
        rows = [
            r
            for r in rows
            if datetime.fromisoformat(r["timestamp"]).timestamp() >= start
        ]
    return paths, rows, start


def measured_rows(plays=300):
    out = []
    for session in SESSIONS + (EXTRA_SESSIONS if plays == 449 else ()):
        paths, rows, start = session_replies(session)
        figures = colab.figures(RESULTS / session["monitor"], paths, since=start)
        # A monitor that does not cover the calls gives no energy figures at all.
        measured = figures.get("energy during calls (Wh)", colab.NOT_RECORDED)
        if measured == colab.NOT_RECORDED or figures["calls"] != len(rows):
            raise ValueError(f"{session['label']}: no measured energy for its calls")
        spec = model_spec(rows[0]["model_id"])
        e_lo, e_hi, _, _ = bounds(spec, rows)
        n = len(rows)
        out.append(
            {
                "label": session["label"],
                "card": session["card"],
                "calls": n,
                "measured": 1000 * measured / n,
                "above_idle": 1000 * figures["energy above idle (Wh)"] / n,
                "card_only": 1000 * card_only_wh(spec, rows) / n,
                "request": (1000 * e_lo / n, 1000 * e_hi / n),
            }
        )
    return out


# ---------------------------------------------------------------- the page


def num(x):
    """Three significant digits, with thousands separators for large values."""
    if x >= 100:
        return f"{float(f'{x:.3g}'):,.0f}"
    return f"{x:.3g}"


def span(lo, hi):
    return f"{num(lo)} to {num(hi)}" if num(lo) != num(hi) else num(lo)


def table(head, rows):
    return [
        "| " + " | ".join(head) + " |",
        "|" + "---|" * len(head),
        *("| " + " | ".join(str(c) for c in row) + " |" for row in rows),
    ]


PAPER_WORDING = (
    "We converted the estimated energy to carbon dioxide equivalent with one factor, the United "
    "States average in EcoLogits (384 g per kWh). This figure counts the electricity used, not "
    "the manufacture of the hardware. The US location is an assumption, because we did not "
    "verify where any call ran. Ministral 8B, Nemotron 3 Nano 30B A3B and part of gpt-oss-20b "
    "ran on hosts based outside the United States."
)


def paper_wording(plays):
    """The approved wording, which was written for the replies on the 300 plays. The run on all
    449 replaces gpt-oss-20b's DekaLLM replies, so its wording waits for a new approval."""
    if plays == 300:
        return [
            "## Wording for the paper (approved 30 November 2026 UTC)",
            "",
            PAPER_WORDING,
            "",
        ]
    return [
        "## Wording for the paper",
        "",
        "Not yet approved for the 449 plays. Check each host below before reusing the wording "
        "approved for the 300 plays.",
        "",
    ]


def results(plays=300):
    raw = paper_replies(plays)
    replies = [r for rows in raw.values() for r in rows]
    excesses = [(r.get("reasoning_tokens") or 0) - r["output_tokens"] for r in replies]
    resent = resent_replies(replies)
    retried = [(r.get("attempts") or 1) > 1 for r in replies]
    return {
        "raw": raw,
        "rows": estimate_rows(raw),
        "speed": speed_rows(raw),
        "measured": measured_rows(plays),
        "plays": plays,
        "replies": len(replies),
        "retried": sum(retried),
        "resent_only": sum(
            identity(r) in resent and not again for r, again in zip(replies, retried)
        ),
        "ministral": ministral_with_the_study_size(raw),
        "reasoning_over_output": sum(excess > 0 for excess in excesses),
        "excess_tokens": sum(excess for excess in excesses if excess > 0),
        "output_tokens": sum(r["output_tokens"] for r in replies),
    }


def hosts_listed():
    with HOSTS.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def page(result):
    raw, rows = result["raw"], result["rows"]
    total_lo = sum(r["total_wh_low"] for r in rows) / 1000
    total_hi = sum(r["total_wh_high"] for r in rows) / 1000
    mix = zone_mix()
    lines = [
        "# Estimated energy and carbon of the replies behind the paper's figures",
        "",
        "Written by energy/estimate_energy.py. Do not edit by hand.",
        "",
        f"These figures are **estimates** from EcoLogits {ECOLOGITS_VERSION}, not measurements. "
        f"They cover the {result['replies']:,} replies behind the 54 model+conditions. All of "
        f"them together come to {span(total_lo, total_hi)} kWh.",
        "",
        "## How one reply is estimated",
        "",
        "- EcoLogits takes the model's parameter counts, the reply's output tokens (reasoning "
        "tokens included) and the call's elapsed time. Input tokens do not enter the estimate.",
        "- It assumes 16-bit weights, 80 GB cards in servers of eight, and "
        f"{llm.BATCH_SIZE} requests served at once. Our hosts may differ in each of these.",
        "- The low end of a range uses a power usage effectiveness (PUE) of "
        f"{PUE_LOW:.2f} and the low count of active parameters. The high end uses PUE "
        f"{PUE_HIGH:.2f} and the high count. PUE is the data centre's total electricity "
        "divided by its computers' electricity.",
        f"- Carbon is the energy times {mix.gwp * 1000:.0f} g of CO2 equivalent per kWh, the "
        "United States average, for every reply.",
        "- 'Per 1,000 replies' is the mean over every reply, invalid ones included, times "
        "1,000, as the paper counts cost. The CSV file also divides by valid replies.",
        f"- {result['retried'] + result['resent_only']:,} replies needed more than one "
        f"attempt. {result['retried']:,} were retried inside one run. "
        f"{result['resent_only']:,} more followed a failed call that was sent again in a "
        "later round. The estimate counts only the attempt that was kept.",
        f"- {result['reasoning_over_output']:,} replies report slightly more reasoning tokens "
        f"than output tokens: {result['excess_tokens']:,} tokens in all, out of "
        f"{result['output_tokens']:,} output tokens. The estimate uses the output tokens as "
        "reported.",
        "",
        *paper_wording(result.get("plays", 300)),
        "Where OpenRouter's public list placed each host on 30 November 2026, saved in "
        f"[{HOSTS.name}]({HOSTS.name}). A headquarters does not show where a call ran.",
        "",
        *table(
            ["Host", "Headquarters", "Data centres listed"],
            [[h["host"], h["headquarters"], h["datacenters"]] for h in hosts_listed()],
        ),
        "",
        "## Energy and carbon per 1,000 replies",
        "",
        *table(
            [
                "Model",
                "Condition",
                "Replies",
                "Mean output tokens per call",
                "Estimated Wh per 1,000 replies",
                "Estimated g CO2e per 1,000 replies",
            ],
            [
                [
                    r["model"],
                    r["condition"],
                    f"{r['replies']:,}",
                    f"{r['mean_output_tokens']:,.0f}",
                    span(r["wh_per_1000_low"], r["wh_per_1000_high"]),
                    span(r["gco2e_per_1000_low"], r["gco2e_per_1000_high"]),
                ]
                for r in rows
            ],
        ),
        "",
        "## What each estimate assumes about the model",
        "",
    ]
    model_table = []
    for model in [*ew.small_models(), *ew.LARGE_MODELS]:
        spec = model_spec(model)
        hosts = Counter(
            r.get("provider") or "our Colab server"
            for (m, _), cell in raw.items()
            if m == model
            for r in cell
        )
        model_table.append(
            [
                sc.NAMES[model],
                num(spec["total"]),
                span(spec["active_low"], spec["active_high"]),
                spec["source"],
                spec["entry"],
                ", ".join(f"{h} {n:,}" for h, n in hosts.most_common()),
            ]
        )
    lines += [
        *table(
            [
                "Model",
                "Total parameters, billions",
                "Active parameters, billions",
                "Counts from",
                "Entry",
                "Replies by host",
            ],
            model_table,
        ),
        "",
        "Anthropic and OpenAI publish no sizes for their two models. EcoLogits' counts for "
        "them are its own guesses, which it marks 'model architecture not released'.",
        "",
        "Qwen3.5-9B's count is the total of its weights files, which include an image encoder "
        "that our text prompts do not use.",
        "",
        "## Where EcoLogits' sizes differ from the study's record",
        "",
        "The estimate uses EcoLogits' count wherever it lists the model. The study's record is "
        "models/model_facts.json. Counts are in billions.",
        "",
        *table(
            [
                "Model",
                "Total, EcoLogits",
                "Total, study's record",
                "Active, EcoLogits (low)",
                "Active, study's record",
            ],
            [
                [sc.NAMES[model], *(num(x) for pair in pairs for x in pair)]
                for model, pairs in size_differences()
            ],
        ),
        "",
        "For Ministral 8B, the study's record is the total of the weights files, which include "
        "an image encoder that our text prompts do not use. Mistral's model page gives 8.4 "
        "billion for the language model alone. With the study's record, the Condition B "
        f"estimate would be {span(*result['ministral'][1])} Wh per 1,000 replies instead of "
        f"{span(*result['ministral'][0])}.",
        "",
        "## Effect of EcoLogits' listed generation speeds",
        "",
        "EcoLogits' own interface also uses a listed speed for some models. The main table "
        "does not, so that one method covers all twelve. This table shows both.",
        "",
        *table(
            [
                "Model",
                "Condition",
                "Wh per 1,000, main method",
                "Wh per 1,000, with the listed speed",
            ],
            [
                [r["model"], r["condition"], span(*r["main"]), span(*r["listed"])]
                for r in result["speed"]
            ],
        ),
        "",
        "## Measured on Colab beside estimated, for the same calls",
        "",
        "The measurement is the card's own power reading each second, from the first call to "
        "the last. It leaves out the rest of the server and the data centre. The nearest "
        "estimate is therefore EcoLogits' figure for the cards alone. All figures are Wh per "
        "1,000 calls.",
        "",
        *table(
            [
                "Run",
                "Card",
                "Calls",
                "Measured, card",
                "Measured, card above idle",
                "Estimated, card alone",
                "Estimated, whole request with PUE",
            ],
            [
                [
                    r["label"],
                    r["card"],
                    f"{r['calls']:,}",
                    num(r["measured"]),
                    num(r["above_idle"]),
                    num(r["card_only"]),
                    span(*r["request"]),
                ]
                for r in result["measured"]
            ],
        ),
        "",
    ]
    return "\n".join(lines)


CSV_HEAD = [
    "model_id",
    "model",
    "condition",
    "replies",
    "valid_replies",
    "mean_output_tokens",
    "wh_per_1000_low",
    "wh_per_1000_high",
    "gco2e_per_1000_low",
    "gco2e_per_1000_high",
    "wh_per_1000_valid_low",
    "wh_per_1000_valid_high",
]


def write(result, md=OUT_MD, csv_path=OUT_CSV):
    md.write_text(page(result), encoding="utf-8")
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, CSV_HEAD, extrasaction="ignore", lineterminator="\n")
        out.writeheader()
        for row in result["rows"]:
            out.writerow(
                {k: f"{v:.6g}" if isinstance(v, float) else v for k, v in row.items()}
            )


def main(argv=None):
    plays = ew.plays_option(__doc__.split("\n")[0], argv)
    md, csv_path = ew.results_path(OUT_MD, plays), ew.results_path(OUT_CSV, plays)
    write(results(plays), md, csv_path)
    print(f"wrote {md}\nwrote {csv_path}")


if __name__ == "__main__":
    main()
