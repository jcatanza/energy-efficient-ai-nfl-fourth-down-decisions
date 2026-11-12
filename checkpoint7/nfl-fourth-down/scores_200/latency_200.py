"""Latency of the 200-play calls: median and 90th percentile over calls answered at the first try.

Promised to Lu Zhu on 11 November 2026 (study log entry 24). A call's elapsed_s runs from sending
the request to receiving the whole reply. A call that needed a retry also counts the waits
between attempts, so only calls answered at the first attempt (attempts == 1, no call error)
enter the two figures. Beside them stand the output tokens per call and the billed cost per
1,000 calls, both over all calls of the model and system, as in results/scores_200.md.

The replies are read exactly as the 200-play scorer reads them (score_200.load_group), so Qwen
2.5 7B's calls are those it made on Colab (vLLM on an A100). All other calls went through
OpenRouter to the pinned hosts, so their times include the network and any wait at the host.

    python scores_200/latency_200.py      # writes results/latency_200.md
"""

import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import score_200 as sc  # noqa: E402

OUT_MD = sc.RESULTS / "latency_200.md"


def first_try(r):
    return r.get("attempts") == 1 and r.get("call_error") is None


def p90(values):
    """The 90th percentile, by the inclusive method, so it lies within the observed values."""
    if len(values) < 2:
        return values[0] if values else None
    return statistics.quantiles(values, n=10, method="inclusive")[8]


def latency_rows(recs, group):
    """One row per model and system: counts, the two latency figures, tokens and cost."""
    by = defaultdict(list)
    for r in recs:
        by[(r["model_id"], r["condition"])].append(r)
    rows = []
    for model in sc.LISTED[group]:
        for cond, system in sc.SYSTEM[group].items():
            rs = by.get((model, cond), [])
            if not rs:
                continue
            secs = [
                r["elapsed_s"]
                for r in rs
                if first_try(r) and r.get("elapsed_s") is not None
            ]
            toks = [
                r["output_tokens"] for r in rs if r.get("output_tokens") is not None
            ]
            priced = [r["cost_usd"] for r in rs if r.get("cost_usd") is not None]
            rows.append(
                {
                    "model": model,
                    "system": system,
                    "calls": len(rs),
                    "first_try": len(secs),
                    "median": statistics.median(secs) if secs else None,
                    "p90": p90(secs),
                    "tokens": statistics.fmean(toks) if toks else None,
                    "per_1000": 1000 * statistics.fmean(priced) if priced else None,
                    "priced": len(priced),
                    "colab": all(sc.on_colab(r) for r in rs),
                }
            )
    return rows


def f(x, fmt):
    return "—" if x is None else format(x, fmt)


def report(rows_by_group):
    lines = [
        "# Latency of the 200-play calls",
        "",
        "Written by `scores_200/latency_200.py`; the method is in its opening comment. Seconds run "
        "from sending a request to receiving the whole reply, over the calls answered at the first "
        "attempt. Tokens are over all calls of the model and system. Cost is the billed cost per "
        "1,000 calls, over the calls that carry one: the calls on the first 50 plays were copied "
        'from the first trial, which recorded no cost, and Colab calls have none ("—").',
        "",
    ]
    for group, rows in rows_by_group.items():
        lines += [
            f"## {sc.GROUP_NAMES[group]}",
            "",
            "| Model | System | Answered at the first attempt | Median seconds | 90th percentile seconds | Output tokens per call | Cost per 1,000 calls | Where it ran |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for r in rows:
            lines.append(
                f"| {sc.NAMES[r['model']]} | {r['system']} | {r['first_try']:,} of {r['calls']:,} "
                f"| {f(r['median'], '.2f')} | {f(r['p90'], '.2f')} | {f(r['tokens'], ',.0f')} "
                f"| {'—' if r['per_1000'] is None else '$' + format(r['per_1000'], '.3f')} "
                f"| {'Colab, vLLM on an A100' if r['colab'] else 'OpenRouter'} |"
            )
        lines.append("")
    return "\n".join(lines)


def main():
    rows = {
        g: latency_rows(sc.load_group(g), g) for g in ("small", "reasoning", "large")
    }
    OUT_MD.write_text(report(rows), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
