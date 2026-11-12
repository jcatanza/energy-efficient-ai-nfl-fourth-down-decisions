"""Cost and time per decision for every model, written to results/cost_time.md.

Cost per call = input tokens x input price + output tokens x output price, with the prices of
the host each model ran on (costs/prices_2026-11-10.json). The small-model records hold no
billed cost; the large-model records do, and the report checks the computed figure against it.

Time per call is the elapsed time the runner recorded: from sending the request to receiving
the whole reply, retries included. It depends on the host and the network as well as the model.

Each model's decision quality, from the same replies, sits beside its cost: the win probability
given up with the game situation only (systems B and E).

    python costs/cost_time.py
"""

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))

import score_trial as st  # noqa: E402

PRICES = HERE / "prices_2026-11-10.json"
TRIALS = {
    "small": STUDY / "results" / "trial.jsonl",
    "large": STUDY / "results" / "trial_large.jsonl",
}
OUT_MD = STUDY / "results" / "cost_time.md"


def load_prices(path=PRICES):
    return json.loads(Path(path).read_text(encoding="utf-8"))["models"]


def call_cost(r, price):
    """Dollars for one call, from its tokens; 0 for a call with no token counts."""
    return (
        (r.get("input_tokens") or 0) * price["input"]
        + (r.get("output_tokens") or 0) * price["output"]
    ) / 1e6


def percentile(xs, q):
    """The q-th percentile by the nearest-rank rule."""
    xs = sorted(xs)
    return xs[max(0, math.ceil(q / 100 * len(xs)) - 1)]


def summary(records, price):
    """Per-model totals: calls, tokens, cost and time."""
    secs = [r["elapsed_s"] for r in records if r.get("elapsed_s") is not None]
    cost = [call_cost(r, price) for r in records]
    billed = [r["cost_usd"] for r in records if r.get("cost_usd") is not None]
    return {
        "calls": len(records),
        "input": st.mean(r.get("input_tokens") or 0 for r in records),
        "output": st.mean(r.get("output_tokens") or 0 for r in records),
        "cost_per_call": st.mean(cost),
        "cost_total": sum(cost),
        "billed_total": sum(billed) if billed else None,
        "median_s": percentile(secs, 50) if secs else None,
        "p90_s": percentile(secs, 90) if secs else None,
    }


def report(by_model, prices, quality):
    lines = []
    w = lines.append
    w("# Cost and time per decision")
    w("")
    w(
        "Cost comes from each call's tokens and the price of the host the model ran on, as "
        "OpenRouter listed it on 10 November 2026 (costs/prices_2026-11-10.json). Time is the "
        "elapsed time of each call, retries included. Every call counts, valid or not."
    )
    w("")
    w(
        "| Model | Host | Calls | Input tokens per call | Output tokens per call "
        "| Cost per decision (US dollars) | Cost per 1,000 decisions | Median seconds "
        "| 90th-percentile seconds | Given up, game situation only |"
    )
    w("|---|---|---|---|---|---|---|---|---|---|")
    for m, s in by_model.items():
        w(
            f"| {st.short(m)} | {prices[m]['host']} | {s['calls']} | {s['input']:.0f} "
            f"| {s['output']:.0f} | {s['cost_per_call']:.6f} "
            f"| {1000 * s['cost_per_call']:.2f} | {s['median_s']:.1f} | {s['p90_s']:.1f} "
            f"| {st.f2(quality.get(m))} |"
        )
    checked = {m: s for m, s in by_model.items() if s["billed_total"] is not None}
    if checked:
        w("")
        w("## Check against the billed cost")
        w("")
        w("| Model | Computed from tokens | Billed by OpenRouter |")
        w("|---|---|---|")
        for m, s in checked.items():
            w(f"| {st.short(m)} | {s['cost_total']:.3f} | {s['billed_total']:.3f} |")
    return "\n".join(lines) + "\n"


def main():
    prices = load_prices()
    key = st.load_key()
    by_model, quality = {}, {}
    for path in TRIALS.values():
        records = st.load_latest(path)
        rows = st.score_calls(records, key)
        for m in sorted({r["model_id"] for r in records}):
            by_model[m] = summary([r for r in records if r["model_id"] == m], prices[m])
            quality[m] = st.summarize(
                [r for r in rows if r["model_id"] == m and r["condition"] == "none"]
            )["deficit"]
    OUT_MD.write_text(report(by_model, prices, quality), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
