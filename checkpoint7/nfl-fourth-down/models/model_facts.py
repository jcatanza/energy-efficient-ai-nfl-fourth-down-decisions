"""Write results/model_facts.md: size, quantization, host and licence of every model in the study.

Size and licence come from models/model_facts.json; the host and its quantization come from
costs/prices_2026-11-10.json, where a host tag such as "deepinfra/fp8" names the number format
the host stores the weights in. A host tag without one means OpenRouter does not state it.

    python models/model_facts.py
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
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


def report(facts, prices):
    lines = [
        "# The models",
        "",
        "Size is the number of parameters, the model's learned weights, in billions. "
        "Quantization is the number format the host stores the weights in, as OpenRouter "
        "names it; bf16 uses 16 bits per weight and fp8 uses 8.",
        "",
        "| Model | Size (billions) | Host | Quantization | Open weights | Licence |",
        "|---|---|---|---|---|---|",
    ]
    for m, f in facts["models"].items():
        host = prices[m]["host"]
        lines.append(
            f"| {m.split('/')[1]} | {size(f['parameters'])} | {host} "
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
