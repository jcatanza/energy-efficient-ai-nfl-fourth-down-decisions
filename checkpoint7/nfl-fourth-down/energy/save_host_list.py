"""Save where OpenRouter's public list places the hosts that served the study's calls.

The list can change, so the saved file records what it said on the day it was read. An existing
file is never overwritten: a later reading gets a new date and revision in OUT's name.

    python3 energy/save_host_list.py
"""

import csv
import json
import sys
import urllib.request
from pathlib import Path

URL = "https://openrouter.ai/api/v1/providers"
OUT = (
    Path(__file__).resolve().parent.parent
    / "results"
    / "openrouter_hosts_11-30-2026-rev01.csv"
)
# The hosts named in the run records of the replies behind the paper's figures.
HOSTS = (
    "Anthropic",
    "CoreWeave",
    "DeepInfra",
    "DekaLLM",
    "Mistral",
    "Nebius",
    "OpenAI",
    "Parasail",
)


def rows(listing):
    """One row per study host, from the list's "data" entries."""
    by_name = {p["name"]: p for p in listing}
    missing = [h for h in HOSTS if h not in by_name]
    if missing:
        raise ValueError(f"the list lacks {missing}")
    return [
        {
            "host": h,
            "headquarters": by_name[h].get("headquarters") or "not listed",
            "datacenters": " ".join(by_name[h].get("datacenters") or [])
            or "not listed",
        }
        for h in HOSTS
    ]


def main():
    if OUT.exists():
        sys.exit(f"{OUT.name} exists; give OUT a new date and revision")
    with urllib.request.urlopen(URL, timeout=30) as reply:
        found = rows(json.load(reply)["data"])
    with OUT.open("w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(
            f, ["host", "headquarters", "datacenters"], lineterminator="\n"
        )
        out.writeheader()
        out.writerows(found)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
