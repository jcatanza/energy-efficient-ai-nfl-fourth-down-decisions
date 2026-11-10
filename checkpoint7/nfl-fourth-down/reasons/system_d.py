"""Why system D decides wrongly, written to results/system_d_misses.md.

In system D the prompt prints nfl4th's win probability for each offered action, so the best
action carries the largest number. A wrong decision there cannot come from missing information.
This script counts, over the small models' valid replies in system D:

  1. wrong decisions by model, with each model's share of replies that try for a first down;
  2. wrong decisions by the best action, and by the action chosen instead;
  3. which printed percentages each rationale cites: none, only the chosen action's, two or more,
     and how many wrong decisions cite only the chosen action's number while calling it a
     chance of success, that is, read a win probability as the chance the play works.

    python reasons/system_d.py
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))

import score_trial as st  # noqa: E402

CASES = STUDY / "cases" / "cases.json"
OUT_MD = STUDY / "results" / "system_d_misses.md"
TRY = "try_for_first_down"
SUCCESS_WORDS = re.compile(
    r"(chance|probability)\s+of\s+(success|making|converting|gaining)"
    r"|success rate|chance of (a )?first down",
    re.I,
)


def shown(prompt):
    """action -> the win probability the system D prompt prints for it, in percent."""
    block = prompt.split("after each action:")[1]
    return {a: float(v) for a, v in re.findall(r"- (\w+): ([\d.]+)%", block)}


def citation(text, printed, chosen):
    """Which printed numbers a rationale cites."""
    nums = {float(x) for x in re.findall(r"(\d+(?:\.\d+)?)%", text)}
    cited = {a for a, v in printed.items() if v in nums}
    if not nums:
        return "cites no percentage"
    if cited == {chosen}:
        return "cites only the chosen action's number"
    if len(cited) >= 2:
        return "cites two or more actions' numbers"
    return "cites other numbers"


def analyse(rows, rationales, printed):
    d = [r for r in rows if r["condition"] == "full" and r["outcome"] == "ok"]
    wrong = [r for r in d if not r["match"]]
    out = {"valid": len(d), "wrong": len(wrong)}
    out["by_model"] = {
        m: (
            sum(not r["match"] for r in rs),
            len(rs),
            sum(r["chosen"] == TRY for r in rs) / len(rs),
        )
        for m in dict.fromkeys(r["model_id"] for r in d)
        for rs in [[r for r in d if r["model_id"] == m]]
    }
    out["by_best"] = {
        b: (sum(not r["match"] for r in rs), len(rs))
        for b in (TRY, "field_goal", "punt")
        for rs in [[r for r in d if r["best"] == b]]
    }
    out["chosen_when_wrong"] = Counter(r["chosen"] for r in wrong)
    cites = Counter()
    success = 0
    for r in wrong:
        text = rationales[st_key(r)]
        kind = citation(text, printed[r["case_id"]], r["chosen"])
        cites[kind] += 1
        if kind == "cites only the chosen action's number" and SUCCESS_WORDS.search(
            text
        ):
            success += 1
    out["cites_when_wrong"] = cites
    out["read_as_success"] = success
    return out


def st_key(r):
    return (r["model_id"], r["case_id"], r["condition"], r["seed"])


def report(a):
    lines = [
        "# Wrong decisions in system D",
        "",
        f"System D's prompt prints nfl4th's win probability for each action. Of the small "
        f"models' {a['valid']} valid replies, {a['wrong']} ({100 * a['wrong'] / a['valid']:.0f}%) "
        "did not choose the action with the largest printed number.",
        "",
        "## By model",
        "",
        "| Model | Wrong decisions | Valid replies | Share trying for a first down |",
        "|---|---|---|---|",
    ]
    for m, (w, n, t) in a["by_model"].items():
        lines.append(f"| {st.short(m)} | {w} | {n} | {100 * t:.0f}% |")
    lines += [
        "",
        "## By the best action",
        "",
        "| Best action | Wrong decisions | Valid replies |",
        "|---|---|---|",
    ]
    for b, (w, n) in a["by_best"].items():
        lines.append(f"| {b} | {w} | {n} |")
    lines += ["", "Action chosen in the wrong decisions:", ""]
    lines += [f"- {k}: {v}" for k, v in a["chosen_when_wrong"].most_common()]
    lines += ["", "## Which printed numbers the wrong decisions cite", ""]
    lines += [f"- {k}: {v}" for k, v in a["cites_when_wrong"].most_common()]
    lines += [
        "",
        f"Of the wrong decisions that cite only the chosen action's number, "
        f"{a['read_as_success']} call it a chance of success, making or converting: they read a "
        "win probability as the chance that the play works.",
    ]
    return "\n".join(lines) + "\n"


def main():
    key = st.load_key()
    records = st.load_latest()
    rows = st.score_calls(records, key)
    rationales = {st_key(r): r.get("rationale") or "" for r in records}
    cases = json.loads(CASES.read_text(encoding="utf-8"))["cases"]
    printed = {c["case_id"]: shown(c["prompts"]["full"]) for c in cases}
    OUT_MD.write_text(report(analyse(rows, rationales, printed)), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
