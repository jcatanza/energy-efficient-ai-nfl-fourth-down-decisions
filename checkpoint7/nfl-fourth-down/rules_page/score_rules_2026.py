"""Score the approved rules page's program once on the 2026 plays.

Joseph Catanzarite approved the rules page on 13 November 2026 (study log entry 34). The program
that follows it, rules_choice() in rules_evidence.py, was frozen with the text in the same commit.
He then chose to score the program once on both sets of 2026 plays: the 200 test plays and the
100 between plays. No language model reads the rules page here. The program reads only each
play's game situation and the actions it offers.

The figures read the answer keys' published win probabilities as score_trial.py reads them, so
they match the language models' scores exactly. "Points given up" is the win probability lost
against nfl4th's best action, in percentage points. Each 95% range redraws whole games 10,000
times, as the trained-model baseline does. Beside the approved rules are the fixed rule (try only
on 4th and 1, else a field goal at the opponent's 40 or closer, else punt) and always trying for
the first down.

The 2026 sets were drawn by kind of play (close, between, clear), so their mix of kinds differs
from a season's. Table 3 therefore splits the approved rules by kind on the 2025 plays they were
written from, and weights the 2025 figures to the 2026 mix of kinds.

    export NFL_DATA=~/data/thea-nfl
    uvx --with numpy --with pandas --with pyarrow --with pyreadr \
        python -I rules_page/score_rules_2026.py
"""

import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(STUDY / "ml_baseline"))
sys.path.append(str(STUDY))

import rules_evidence as rev  # noqa: E402
import ml_baseline as mb  # noqa: E402
import build_cases as bc  # noqa: E402
import table_csvs  # noqa: E402

TRY, FG, PUNT = rev.TRY, rev.FG, rev.PUNT
PAGE = HERE / "rules_page.txt"
OUT_MD = STUDY / "results" / "rules_2026_score.md"
SETS = (
    ("The 200 test plays", STUDY / "cases_200" / "key.json"),
    ("The 100 between plays", STUDY / "cases_between" / "key.json"),
)
KINDS = ("close", "between", "clear")
STATE = ("quarter", "quarter_seconds", "ydstogo", "yardline_100", "score_differential")
WAYS = (
    ("The approved rules", rev.rules_choice),
    (
        "Try only on 4th and 1, else a field goal at the opponent's 40 or closer, else punt",
        rev.fixed_choice,
    ),
    ("Always try for the first down", lambda p: TRY),
)
RULES = ("1", "2", "3", "4", "5", "5, the exception", "6")


def page_sha256(path=PAGE):
    """SHA-256 of the text with Unix line endings, as tests/test_nfl_rules_page.py computes it."""
    text = Path(path).read_text(encoding="utf-8").replace("\r\n", "\n")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def kind_of(p):
    """close, between or clear, from the gap between the two best actions (build_cases)."""
    gap = sorted(p["deficit"].values())[1]
    if gap < bc.CLOSE_BELOW:
        return "close"
    return "clear" if gap >= bc.CLEAR_FROM else "between"


def load_2026(path):
    """The plays of one key file, in the form rules_evidence.load_plays gives the rules."""
    plays = []
    for t in mb.load_test(path):
        p = {s: t["x"][s] for s in STATE}
        p.update(
            id=t["id"],
            game_id=t["game_id"],
            kind=t["kind"],
            offered=set(t["offered"]),
            best=t["best"],
            deficit=t["deficit"],
        )
        if kind_of(p) != p["kind"]:
            raise ValueError(
                f"{t['id']}: the key says {p['kind']}, the gap says {kind_of(p)}"
            )
        plays.append(p)
    return plays


def rule_of(p):
    """The rule that decides the play, in the order rules_choice() applies the rules."""
    y, f = p["ydstogo"], p["yardline_100"]
    if rev.late_and_trailing(p, 4):
        return "6"
    if y == 1:
        return "1"
    if y <= 3:
        return "2"
    if 41 <= f <= 50:
        return "3"
    if f <= 40:
        return "4"
    if y <= 6 and f <= 60:
        return "5, the exception"
    return "5"


def names_a_missing_punt(p):
    """True when the rule says punt but the play offers no punt, so the program tries instead."""
    rule = rule_of(p)
    says_punt = rule == "5" or (rule == "3" and p["ydstogo"] >= 11)
    return says_punt and PUNT not in p["offered"]


def mean(values):
    return sum(values) / len(values) if values else float("nan")


def score(plays, choose):
    """Points given up with the 95% range, share of best actions, and points by kind of play."""
    given = [p["deficit"][choose(p)] for p in plays]
    m, lo, hi = mb.game_range(given, [p["game_id"] for p in plays])
    by_kind = {
        k: mean([g for g, p in zip(given, plays) if p["kind"] == k]) for k in KINDS
    }
    return {
        "mean": m,
        "lo": lo,
        "hi": hi,
        "best": mean([g == 0 for g in given]),
        "by_kind": by_kind,
    }


def num(x):
    return "-" if x != x else f"{x:.2f}"


def report(sets, plays_2025, sha):
    """The Markdown report. sets is a list of (name, plays); plays_2025 are the writing plays."""
    every = [p for _, plays in sets for p in plays]
    named = list(sets) + [("All 300 plays of 2026", every)]
    out = [
        "# The approved rules page, scored once on the 2026 plays",
        "",
        "Written by `rules_page/score_rules_2026.py`; the method is in that script's opening "
        "comment.",
        f"The rules page scored here has SHA-256 `{sha}`, the hash "
        "`tests/test_nfl_rules_page.py` pins.",
        "Points given up are percentage points of win probability per play; 0 means nfl4th's "
        "best action.",
        "Each 95% range redraws whole games 10,000 times.",
        "",
        "## Table 1. Each way of choosing, on each set of 2026 plays",
        "",
        "| Plays | Way of choosing | Plays: close / between / clear | Points given up (95% range) "
        "| Best action picked | Points given up: close / between / clear plays |",
        "|---|---|---|---|---|---|",
    ]
    for set_name, plays in named:
        mix = " / ".join(str(sum(p["kind"] == k for p in plays)) for k in KINDS)
        for way_name, choose in WAYS:
            s = score(plays, choose)
            kinds = " / ".join(num(s["by_kind"][k]) for k in KINDS)
            out.append(
                f"| {set_name} | {way_name} | {mix} | {num(s['mean'])} "
                f"({num(s['lo'])} to {num(s['hi'])}) | {rev.pct(s['best'])} | {kinds} |"
            )
    out += [
        "",
        "## Table 2. Each rule on all 300 plays of 2026",
        "",
        "Rule 6 decides a play before the other rules, as the rules page says.",
        "",
        "| Rule | Plays | Points given up by the rule's action | Best action picked |",
        "|---|---|---|---|",
    ]
    for rule in RULES:
        inside = [p for p in every if rule_of(p) == rule]
        if not inside:
            out.append(f"| {rule} | 0 | - | - |")
            continue
        given = [p["deficit"][rev.rules_choice(p)] for p in inside]
        out.append(
            f"| {rule} | {len(inside)} | {num(mean(given))} "
            f"| {rev.pct(sum(g == 0 for g in given) / len(given))} |"
        )
    missing = sum(names_a_missing_punt(p) for p in every)
    out += [
        "",
        f"On {missing} of the 300 plays, a rule says punt but the play offers no punt, so the "
        "program tries for the first down.",
        "",
        "## Table 3. The approved rules by kind of play: 2025 and 2026",
        "",
        "The 2025 plays are the 3,355 the rules were written from. The last row weights each "
        "kind's 2025 figure by its share of the 300 plays of 2026.",
        "",
        "| Kind of play | Plays, 2025 | Points given up, 2025 | Plays, 2026 | Points given up, 2026 |",
        "|---|---|---|---|---|",
    ]
    given_2025 = {k: [] for k in KINDS}
    for p in plays_2025:
        given_2025[kind_of(p)].append(p["deficit"][rev.rules_choice(p)])
    given_2026 = {k: [] for k in KINDS}
    for p in every:
        given_2026[p["kind"]].append(p["deficit"][rev.rules_choice(p)])
    for k in KINDS:
        out.append(
            f"| {k} | {len(given_2025[k]):,} | {num(mean(given_2025[k]))} "
            f"| {len(given_2026[k])} | {num(mean(given_2026[k]))} |"
        )
    weighted = sum(
        len(given_2026[k]) / len(every) * mean(given_2025[k])
        for k in KINDS
        if given_2026[k]
    )
    all_2026 = [g for k in KINDS for g in given_2026[k]]
    out.append(
        f"| all, 2025 weighted to the 2026 mix | {len(plays_2025):,} | {num(weighted)} "
        f"| {len(all_2026)} | {num(mean(all_2026))} |"
    )
    return "\n".join(out) + "\n"


def main():
    if "NFL_DATA" not in os.environ:
        sys.exit(
            "Set NFL_DATA to the data folder first, for example: export NFL_DATA=~/data/thea-nfl"
        )
    plays = [
        (k["game_id"], k["play_id"])
        for _, path in SETS
        for k in json.loads(path.read_text(encoding="utf-8"))["cases"]
    ]
    if len(set(plays)) != len(plays):
        raise ValueError(
            "a play is in both key files; the 300-play rows would count it twice"
        )
    sets = [(name, load_2026(path)) for name, path in SETS]
    plays_2025, _ = rev.load_plays(os.environ["NFL_DATA"], seasons=[rev.RULES_SEASON])
    OUT_MD.write_text(report(sets, plays_2025, page_sha256()), encoding="utf-8")
    table_csvs.write(OUT_MD, __file__)
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
