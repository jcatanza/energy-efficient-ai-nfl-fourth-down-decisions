"""Write results/model_facts.md: size, quantization, host and licence of every model in the study.

Size and licence come from models/model_facts.json; the host and its quantization come from
costs/prices_2026-11-10.json, where a host tag such as "deepinfra/fp8" names the number format
the host stores the weights in. A host tag without one means OpenRouter does not state it.

    python models/model_facts.py
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))

import run_trial as rt  # noqa: E402

FACTS = HERE / "model_facts.json"
PRICES = STUDY / "costs" / "prices_2026-11-10.json"
OUT_MD = STUDY / "results" / "model_facts.md"
FORMATS = ("bf16", "fp16", "fp8", "fp4", "int8", "int4")


def quantization(host):
    """The number format named in a host tag, or None when the tag names none."""
    tail = host.split("/")[-1] if "/" in host else ""
    return tail if tail in FORMATS else None


def size(parameters):
    return "not published" if parameters is None else f"{parameters / 1e9:.2f}"


def active(f):
    """Active parameters per token: all of them for a dense model, fewer for a mixture of experts."""
    if f["parameters"] is None:
        return "not published"
    a = f.get("active_parameters")
    return "all" if a is None else f"{a / 1e9:.1f}"


def host_of(model_id, prices):
    """The host the price list names, or, for a model added after it, the hosts it is pinned to.

    A pin may name two hosts, and a call goes to whichever OpenRouter routes it to, so every
    pinned host is listed. The quantization is read from the first; the pins of each model
    share one format.
    """
    if model_id in prices:
        return prices[model_id]["host"]
    pins = dict(rt.ALL_MODELS)[model_id]
    if len({quantization(h) for h in pins}) != 1:
        raise ValueError(
            f"{model_id}: its pinned hosts store the weights in different formats"
        )
    return " or ".join(pins)


def report(facts, prices):
    lines = [
        "# The models",
        "",
        "Size is the number of parameters, the model's learned weights, in billions. "
        "Quantization is the number format the host stores the weights in, as OpenRouter "
        "names it; bf16 uses 16 bits per weight and fp8 uses 8.",
        "",
        "| Model | Size (billions) | Active per token (billions) | Host | Quantization | Open weights | Licence |",
        "|---|---|---|---|---|---|---|",
    ]
    for m, f in facts["models"].items():
        host = host_of(m, prices)
        lines.append(
            f"| {m.split('/')[1]} | {size(f['parameters'])} | {active(f)} | {host} "
            f"| {quantization(host) or 'not stated'} | {'yes' if f['open_weights'] else 'no'} "
            f"| {f['licence']} |"
        )
    lines += ["", facts["note"], "", f"Source: {facts['source']}"]
    return "\n".join(lines) + "\n"


def main():
    facts = json.loads(FACTS.read_text(encoding="utf-8"))
    prices = json.loads(PRICES.read_text(encoding="utf-8"))["models"]
    OUT_MD.write_text(report(facts, prices), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
