"""
colab_metrics.py

Turns what a Colab run leaves behind into the figures that the study's Colab rule asks for (study
log, Terms). It reads the runner's records, the card monitor's samples (colab/gpu_monitor.py) and
two snapshots of the vLLM server's metrics page, one taken before the run and one after it. The
notebook built by colab/make_gemma4_notebook.py calls summarize(); the offline tests call the rest.

Where each item of the rule comes from:

  tokens in and out per call     the runner's records (input_tokens, output_tokens)
  latency per call               the runner's records (elapsed_s), over calls answered at once
  inference cost                 compute units per hour times the session's hours, both entered
                                 by the person who runs the notebook
  performance                    scored afterwards, offline, as for every other run
  energy                         the card's power draw, sampled each second by gpu_monitor.py
  inference time                 the run step's own segments, one per pass of the step
  runtime                        written by the notebook: card, driver, vLLM, weights, revision
  memory                         peak card memory and peak system memory, from the same samples
  speed                          the server's metrics page: time to first token, and time per
                                 output token after it
  reasoning tokens               counted from each reply's reasoning text with the tokenizer
  cost and energy per valid      run totals divided by the valid replies
  decision
"""

import csv
import math
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scores_200"))

import latency_200 as lat  # noqa: E402

MONITOR_FIELDS = ("time", "power_w", "gpu_mem_mib", "gpu_util_pct", "sys_mem_used_mib")
TTFT = ("vllm:time_to_first_token_seconds",)
# The histogram of the time between output tokens; vLLM renamed it, so either name counts.
PER_TOKEN = ("vllm:inter_token_latency_seconds", "vllm:time_per_output_token_seconds")
_SAMPLE = re.compile(r"^([a-zA-Z_:][a-zA-Z0-9_:]*)(\{[^}]*\})?\s+(\S+)")
_LE = re.compile(r'le="([^"]+)"')


def number(text):
    """A float, or None for a missing or unreadable value such as nvidia-smi's [N/A]."""
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def read_monitor(path):
    """The monitor's samples, oldest first. A sample with a missing reading keeps None there."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = [
            {k: number(row.get(k)) for k in MONITOR_FIELDS} for row in csv.DictReader(f)
        ]
    return sorted((r for r in rows if r["time"] is not None), key=lambda r: r["time"])


def window(samples, start, end):
    return [s for s in samples if start <= s["time"] <= end]


def energy(samples, start, end):
    """(watt-hours, seconds covered) over [start, end], by the trapezoid rule over the power
    readings. None when fewer than two readings fall in the window."""
    pts = [(s["time"], s["power_w"]) for s in window(samples, start, end)]
    pts = [(t, p) for t, p in pts if p is not None]
    if len(pts) < 2:
        return None
    joules = sum((t1 - t0) * (p0 + p1) / 2 for (t0, p0), (t1, p1) in zip(pts, pts[1:]))
    return joules / 3600, pts[-1][0] - pts[0][0]


def mean_power(samples, start, end):
    vals = [
        s["power_w"] for s in window(samples, start, end) if s["power_w"] is not None
    ]
    return statistics.fmean(vals) if vals else None


def peak(samples, windows, field):
    vals = [
        s[field]
        for start, end in windows
        for s in window(samples, start, end)
        if s[field] is not None
    ]
    return max(vals) if vals else None


def parse_metrics(text):
    """{(name, labels): value} from a Prometheus text page. Comment lines are skipped."""
    out = {}
    for line in text.splitlines():
        m = _SAMPLE.match(line)
        if m and not line.startswith("#"):
            value = number(m.group(3))
            if value is not None:
                out[(m.group(1), m.group(2) or "")] = value
    return out


def total(metrics, name):
    vals = [v for (n, _), v in metrics.items() if n == name]
    return sum(vals) if vals else None


def histogram(before, after, base):
    """The change in one histogram between the two snapshots, as (sum, count, buckets). Buckets
    map each upper bound to the change in its cumulative count. None when the page lacks the
    histogram, or when a counter went down because the server restarted between snapshots."""
    sums = total(before, base + "_sum"), total(after, base + "_sum")
    counts = total(before, base + "_count"), total(after, base + "_count")
    if None in sums + counts or sums[1] < sums[0] or counts[1] < counts[0]:
        return None
    buckets = defaultdict(float)
    for (name, labels), value in after.items():
        if name == base + "_bucket":
            le = _LE.search(labels)
            if le:
                buckets[float(le.group(1))] += value - before.get((name, labels), 0.0)
    return sums[1] - sums[0], counts[1] - counts[0], dict(buckets)


def quantile(buckets, count, q):
    """Prometheus's estimate of a quantile: linear inside the bucket that holds the q-th share."""
    if not count or not buckets:
        return None
    rank = q * count
    prev_bound, prev_cum = 0.0, 0.0
    for bound in sorted(buckets):
        cum = buckets[bound]
        if cum >= rank:
            if math.isinf(bound):
                return prev_bound
            if cum == prev_cum:
                return bound
            return prev_bound + (bound - prev_bound) * (rank - prev_cum) / (
                cum - prev_cum
            )
        prev_bound, prev_cum = bound, cum
    return prev_bound


def first_histogram(before, after, names):
    for name in names:
        h = histogram(before, after, name)
        if h is not None:
            return name, h
    return None, None


def speed(before, after):
    """Time to first token (mean, median, 90th percentile) and tokens per second after it, over
    every request the server answered between the snapshots."""
    out = {}
    name, h = first_histogram(before, after, TTFT)
    if h and h[1]:
        s, n, b = h
        out.update(
            ttft_mean_s=s / n,
            ttft_median_s=quantile(b, n, 0.5),
            ttft_p90_s=quantile(b, n, 0.9),
            ttft_source=name,
        )
    name, h = first_histogram(before, after, PER_TOKEN)
    if h and h[1] and h[0] > 0:
        out.update(tokens_per_second_after_first=h[1] / h[0], per_token_source=name)
    return out


def ratio(a, b):
    return a / b if a is not None and b else None


def summarize(
    records,
    samples,
    segments,
    idle_w,
    session_start,
    now,
    cu_per_hour,
    usd_per_cu,
    before,
    after,
    reasoning_counts,
    runtime,
):
    """Every item of the Colab rule, and the list of items the run could not record.

    records: the latest record of each call. segments: (start, end) times of the run step.
    session_start: when this runtime first ran step 1; compute units count from then to now.
    A segment that began before session_start ran on an earlier runtime, whose hours the
    cost leaves out, and the list of items not recorded says so.
    reasoning_counts: the token count of each valid reply's reasoning text.
    """
    session_hours = (now - session_start) / 3600
    valid = [r for r in records if r.get("outcome") == "ok"]
    first = [r["elapsed_s"] for r in records if lat.first_try(r) and r.get("elapsed_s")]
    ins = [r["input_tokens"] for r in records if r.get("input_tokens") is not None]
    outs = [r["output_tokens"] for r in records if r.get("output_tokens") is not None]
    parts = [energy(samples, a, b) for a, b in segments]
    covered = [e for e in parts if e is not None]
    wh = sum(e[0] for e in covered) if covered else None
    span_h = sum(e[1] for e in covered) / 3600 if covered else None
    above = wh - idle_w * span_h if wh is not None and idle_w is not None else None
    compute_units = (
        cu_per_hour * session_hours
        if cu_per_hour and session_hours is not None
        else None
    )
    usd = (
        compute_units * usd_per_cu if compute_units is not None and usd_per_cu else None
    )
    s = {
        "calls": len(records),
        "valid_replies": len(valid),
        "outcomes": dict(Counter(r.get("outcome") for r in records)),
        "input_tokens_total": sum(ins) if ins else None,
        "output_tokens_total": sum(outs) if outs else None,
        "input_tokens_per_call": statistics.fmean(ins) if ins else None,
        "output_tokens_per_call": statistics.fmean(outs) if outs else None,
        "latency_first_attempt_calls": len(first),
        "latency_median_s": statistics.median(first) if first else None,
        "latency_p90_s": lat.p90(first),
        "inference_time_s": sum(b - a for a, b in segments),
        "session_hours": session_hours,
        "compute_units": compute_units,
        "cost_usd": usd,
        "energy_wh": wh,
        "idle_power_w": idle_w,
        "energy_above_idle_wh": above,
        "mean_power_during_run_w": ratio(wh, span_h),
        "peak_gpu_memory_mib": peak(samples, segments, "gpu_mem_mib"),
        "peak_system_memory_mib": peak(samples, segments, "sys_mem_used_mib"),
        "reasoning_tokens_total": sum(reasoning_counts) if reasoning_counts else None,
        "reasoning_tokens_per_valid_reply": ratio(
            sum(reasoning_counts) if reasoning_counts else None, len(valid)
        ),
        "cost_usd_per_valid_decision": ratio(usd, len(valid)),
        "energy_wh_per_valid_decision": ratio(wh, len(valid)),
        "energy_above_idle_wh_per_valid_decision": ratio(above, len(valid)),
        "runtime": runtime,
    }
    s.update(speed(before, after))
    wanted = {
        "tokens": s["output_tokens_total"],
        "latency": s["latency_median_s"],
        "inference cost": s["cost_usd"],
        "energy": s["energy_wh"],
        "energy above idle": s["energy_above_idle_wh"],
        "card memory": s["peak_gpu_memory_mib"],
        "system memory": s["peak_system_memory_mib"],
        "time to first token": s.get("ttft_mean_s"),
        "tokens per second": s.get("tokens_per_second_after_first"),
        "reasoning tokens": s["reasoning_tokens_total"],
    }
    s["not_recorded"] = [k for k, v in wanted.items() if v is None] + [
        "time to first token per call (the server gives only its distribution)",
        "performance (scored afterwards, offline)",
    ]
    if any(start < session_start for start, _ in segments):
        s["not_recorded"].append(
            "compute units of earlier runtimes (the cost counts this runtime only)"
        )
    return s
