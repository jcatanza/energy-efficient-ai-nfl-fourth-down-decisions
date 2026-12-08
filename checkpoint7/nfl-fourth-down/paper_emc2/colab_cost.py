"""The cost of the Colab runs: the time during which calls ran, priced at each session's own rate.

Colab bills a graphics card by the hour in compute units, at 0.10 USD a unit, and the units an hour changed between
sessions: an A100 with 80 GB ran at 6.73 on 22 November 2026 and at 10.99 on 30 November, and one with 40 GB at 8.36 on
30 November. Each later session's file records the rate typed into it (units_per_hour_typed). Two earlier sessions have
no such file, and RATE_FROM_LOG gives their rate with its source. A session with no recorded inference time has no cost
here: the first Qwen3.5-9B session (study log entry 65), whose runtime disconnected. A session with an inference time
but no rate in either place stops the program, which never guesses a rate. So does a rate that is not a positive, finite
number, or an inference time that is not a finite number of seconds, 0 or more.

cost_tokens.py prints these costs on the cost page (results/emc2_cost_tokens_449.md), and figure3_data.py puts them in
Figure 3.
"""
import csv
import json
import math
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent.parent
USD_PER_UNIT = 0.10
# Rates of the sessions whose session file records none, or that have no session file, in compute units an hour
RATE_FROM_LOG = {
    "qwen25_l4": 2.33,     # entry 43 records no rate; 2.33 is the L4 rate typed into the L4 sessions of entries 72 and 79
    "qwen25_rules": 6.73,  # entry 59: "At the A100's 6.73 units an hour"
}


def sessions(calls_csv):
    """The Colab sessions of the full-precision models in Lu Zhu's efficiency file, each with its rate and cost.

    The 4-bit Gemma 4 session is left out, as the paper does not use it. usd is None when no inference time is recorded.
    """
    rows = []
    with open(calls_csv, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["row_type"] != "colab_session" or "4-bit" in r["model_label"]:
                continue
            name = r["measurement_session"]
            files = [s.strip() for s in r["source_files"].split("|") if re.search(r"/session_[^/]+\.json$", s.strip())]
            if len(files) > 1:
                raise ValueError(f"Colab session {name!r} names {len(files)} session files: {files}")
            if files and not (REPO / files[0]).is_file():
                raise ValueError(f"Colab session {name!r} names a session file that is not in the repository: {files[0]}")
            typed = json.loads((REPO / files[0]).read_text(encoding="utf-8")).get("units_per_hour_typed") if files else None
            # the rate typed into the session wins; RATE_FROM_LOG may list only sessions whose files record no rate
            if typed is not None and name in RATE_FROM_LOG:
                raise ValueError(f"Colab session {name!r} has a rate in its session file and in RATE_FROM_LOG")
            rate = typed if typed is not None else RATE_FROM_LOG.get(name)
            seconds = float(r["inference_time_s"] or "nan")
            seconds = None if math.isnan(seconds) else seconds
            if seconds is not None and not (math.isfinite(seconds) and seconds >= 0):
                raise ValueError(f"Colab session {name!r} has an inference time that is not a finite number of seconds, "
                                 f"0 or more: {seconds!r}")
            if seconds is not None and rate is None:
                raise ValueError(f"Colab session {name!r} has an inference time but no recorded rate in compute units an "
                                 f"hour: add its rate, with its source, to RATE_FROM_LOG in colab_cost.py")
            if rate is not None and (isinstance(rate, bool) or not isinstance(rate, (int, float))
                                   or not (math.isfinite(rate) and rate > 0)):
                raise ValueError(f"Colab session {name!r} has a rate that is not a positive, finite number: {rate!r}")
            rows.append(dict(session=name, model_id=r["model_id"], model=r["model_label"],
                             card="L4" if re.search(r"\bL4\b", r["gpu"]) else "A100", card_recorded=r["gpu"],
                             conditions=[c.strip() for c in r["scenarios_covered"].split("|")],
                             calls=int(float(r["measured_session_calls"])), seconds=seconds, rate=rate,
                             usd=None if seconds is None else seconds / 3600 * rate * USD_PER_UNIT))
    return rows


def per_1000(rows, model_id, conditions, card=None):
    """USD per 1,000 calls of one model in these conditions, over its sessions with a recorded time.

    A session that also ran other conditions counts with the share of its conditions that are among these, for its cost
    and its calls alike. card, if given, keeps only the sessions on that card ("L4" or "A100").
    """
    usd = calls = 0.0
    for s in rows:
        if s["model_id"] != model_id or s["usd"] is None or (card and s["card"] != card):
            continue
        share = sum(c in conditions for c in s["conditions"]) / len(s["conditions"])
        usd += s["usd"] * share
        calls += s["calls"] * share
    return 1000 * usd / calls if calls else float("nan")
