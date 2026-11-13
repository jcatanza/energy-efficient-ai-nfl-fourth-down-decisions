"""Check the rules page's six fourth-down rules on every season from 2014 to 2025.

The rules page (a pilot for system B) states six rules in words. Joseph Catanzarite approved its
revised text on 13 November 2026, after withdrawing his approval of the draft of 12 November.
The rules were written from nfl4th's best actions on the 3,355 plays of 2025 that the
trained-model baseline learns from: each names the action that gives up the fewest points, on
average, in its situation. This script checks each rule on the 11 seasons before, 2014 to 2024,
which the rules were not written from, and repeats the 2025 figures. No 2026 play is used.

For each play it takes nfl4th's published win probability after each action (the best action
is the one with the highest) and the game situation from that season's play-by-play file. A play
counts when its game is not nearly decided (the best action wins 5% to 95% of the time) and it
offers the try and the field goal, with or without the punt, as in the test plays.

Each rule has a scope and an action: for example, rule 1's scope is every 4th and 1, and its
action is to try for the first down. The tables give the points each action gives up in the
scope, and the share of plays whose best action is the rule's action. A program that follows the
rules literally is scored as well: the win probability it gives up, on average, and the share of
plays on which it picks the best action. Beside it are the withdrawn draft, two exceptions that
were tested and left out, a fixed rule (try only on 4th and 1, else a field goal at the
opponent's 40 or closer, else punt) and always trying for the first down.

    export NFL_DATA=~/data/thea-nfl
    uvx --with pandas --with numpy --with pyarrow --with pyreadr \
        python -I rules_page/rules_evidence.py
"""

import os
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY / "cases"))

import build_cases as bc  # noqa: E402

SEASONS = tuple(range(2014, 2026))
RULES_SEASON = 2025  # the season the rules were written from
OUT_MD = STUDY / "results" / "rules_evidence.md"
TRY, FG, PUNT = bc.TRY, bc.FIELD_GOAL, bc.PUNT
OK_PATTERNS = {(True, True, False), (True, True, True)}


# ---------------------------------------------------------------- the plays


def pbp_path(nfl_data, season):
    d = Path(nfl_data) / "nfl4th"
    if season == RULES_SEASON:
        return d / f"pbp{season}.parquet"
    return d / "pbp_all" / f"play_by_play_{season}.parquet"


def load_plays(nfl_data, seasons=SEASONS):
    """Every play that counts, as dicts: season, game, situation, offered actions, best, deficit."""
    import numpy as np
    import pyreadr

    pub = next(
        iter(
            pyreadr.read_r(
                str(Path(nfl_data) / "nfl4th" / "pre_computed_go_boost.rds")
            ).values()
        )
    )
    pub["season"] = pub.game_id.str[:4].astype(int)
    plays, counts = [], {}
    for season in seasons:
        m = pub[pub.season == season].reset_index(drop=True)
        cols = [bc.WP_COLUMN[a] for a in bc.ACTIONS]
        a = bc.classify(m[cols].to_numpy(dtype=float) * 100)
        keep = a["live"] & np.array([p in OK_PATTERNS for p in a["pattern"]])
        sel = bc.attach_state(
            m[keep].reset_index(drop=True), pbp_path(nfl_data, season)
        )
        counts[season] = {
            "published": len(m),
            "counted": len(sel),
            "games": sel.game_id.nunique(),
        }
        for _, r in sel.iterrows():
            wp = {
                act: float(r[bc.WP_COLUMN[act]])
                for act in bc.ACTIONS
                if not np.isnan(float(r[bc.WP_COLUMN[act]]))
            }
            best = max(wp, key=wp.get)
            plays.append(
                {
                    "season": season,
                    "game_id": r.game_id,
                    "ydstogo": int(r.ydstogo),
                    "yardline_100": int(r.yardline_100),
                    "score_differential": int(r.score_differential),
                    "quarter": int(r.qtr),
                    "quarter_seconds": int(r.quarter_seconds_remaining),
                    "offered": set(wp),
                    "best": best,
                    "deficit": {act: (wp[best] - v) * 100 for act, v in wp.items()},
                }
            )
    return plays, counts


# ---------------------------------------------------------------- the rules


def late_and_trailing(p, by_at_least, by_at_most=None):
    late = p["quarter"] == 4 and p["quarter_seconds"] <= 300
    behind = -p["score_differential"]
    return (
        late and behind >= by_at_least and (by_at_most is None or behind <= by_at_most)
    )


def middle(p):
    """Rules 2 to 5 cover a play only when rules 1 and 6 do not: no 4th and 1, no late deficit."""
    return p["ydstogo"] != 1 and not late_and_trailing(p, 4)


# (rule, the situation, scope, the action the rule names)
CLAIMS = (
    ("1", "4th and 1", lambda p: p["ydstogo"] == 1, TRY),
    ("2", "4th and 2 or 3", lambda p: middle(p) and 2 <= p["ydstogo"] <= 3, TRY),
    (
        "3",
        "Opponent's 41 to 50, 4 to 10 to go",
        lambda p: (
            middle(p) and 41 <= p["yardline_100"] <= 50 and 4 <= p["ydstogo"] <= 10
        ),
        TRY,
    ),
    (
        "3",
        "Opponent's 41 to 50, 11 or more to go",
        lambda p: middle(p) and 41 <= p["yardline_100"] <= 50 and p["ydstogo"] >= 11,
        PUNT,
    ),
    (
        "4",
        "Opponent's 40 or closer, 4 or more to go",
        lambda p: middle(p) and p["yardline_100"] <= 40 and p["ydstogo"] >= 4,
        FG,
    ),
    (
        "5",
        "Own 40 to own 49, 4 to 6 to go",
        lambda p: (
            middle(p) and 51 <= p["yardline_100"] <= 60 and 4 <= p["ydstogo"] <= 6
        ),
        TRY,
    ),
    (
        "5",
        "The rest of the own side, 4 or more to go",
        lambda p: (
            middle(p)
            and p["yardline_100"] >= 51
            and p["ydstogo"] >= 4
            and not (p["yardline_100"] <= 60 and p["ydstogo"] <= 6)
        ),
        PUNT,
    ),
    (
        "6",
        "Last five minutes, trailing by 4 or more",
        lambda p: late_and_trailing(p, 4),
        TRY,
    ),
    (
        "6",
        "Last five minutes, trailing by 9 or more",
        lambda p: late_and_trailing(p, 9),
        TRY,
    ),
)


def rules_choice(p):
    """The rules page approved on 13 November 2026, followed literally; rule 6 comes first."""
    y, f = p["ydstogo"], p["yardline_100"]
    punt = PUNT if PUNT in p["offered"] else TRY
    if late_and_trailing(p, 4) or y <= 3:  # rules 6, 1 and 2
        return TRY
    if 41 <= f <= 50:  # rule 3
        return TRY if y <= 10 else punt
    if f <= 40:  # rule 4
        return FG
    if y <= 6 and f <= 60:  # rule 5's exception: own 40 to own 49, 4 to 6 to go
        return TRY
    return punt  # rule 5


def withdrawn_choice(p):
    """The draft of 12 November, whose approval Joseph withdrew on 13 November, for comparison."""
    y, f, s = p["ydstogo"], p["yardline_100"], p["score_differential"]
    late = p["quarter"] == 4 and p["quarter_seconds"] <= 300
    off = p["offered"]
    if y == 1 or (late and s <= -4) or y <= 3:
        return TRY
    if 41 <= f <= 50:
        return TRY if y <= 6 or PUNT not in off else PUNT
    if f <= 40:
        return FG
    return PUNT if PUNT in off else TRY


def short_field_goal_choice(p):
    """Exception tested and left out: a field goal on 4th and 2 or 3 at the opponent's 11 to 20."""
    if middle(p) and 2 <= p["ydstogo"] <= 3 and 11 <= p["yardline_100"] <= 20:
        return FG
    return rules_choice(p)


def long_field_goal_choice(p):
    """Exception tested and left out: a field goal with 11 or more to go at the opponent's 41 to 45."""
    if middle(p) and p["ydstogo"] >= 11 and 41 <= p["yardline_100"] <= 45:
        return FG
    return rules_choice(p)


def fixed_choice(p):
    """Try only on 4th and 1; otherwise a field goal at the opponent's 40 or closer, else punt."""
    if p["ydstogo"] == 1:
        return TRY
    if p["yardline_100"] <= 40:
        return FG
    return PUNT if PUNT in p["offered"] else TRY


WAYS = (
    ("The rules page", rules_choice),
    ("The withdrawn draft of 12 November", withdrawn_choice),
    (
        "Rules page plus a field goal on 4th and 2 or 3 at the opponent's 11 to 20 (left out)",
        short_field_goal_choice,
    ),
    (
        "Rules page plus a field goal with 11 or more to go at the opponent's 41 to 45 (left out)",
        long_field_goal_choice,
    ),
    (
        "Try only on 4th and 1, else a field goal at the opponent's 40 or closer, else punt",
        fixed_choice,
    ),
    ("Always try for the first down", lambda p: TRY),
)
SEASON_WAYS = (0, 1, 4, 5)  # the ways Table 4 shows season by season


# ---------------------------------------------------------------- figures


def claim_share(plays, scope, action):
    """(share of plays in the scope whose best action is the action, plays in the scope)."""
    inside = [p for p in plays if scope(p)]
    if not inside:
        return float("nan"), 0
    return sum(p["best"] == action for p in inside) / len(inside), len(inside)


def action_losses(plays, scope):
    """Mean points each action gives up in the scope, for the actions every play there offers."""
    inside = [p for p in plays if scope(p)]
    return {
        a: sum(p["deficit"][a] for p in inside) / len(inside)
        for a in (TRY, FG, PUNT)
        if inside and all(a in p["offered"] for p in inside)
    }


def way_score(plays, choose):
    """(mean win probability given up, share of plays on which it picks the best action)."""
    given = [p["deficit"][choose(p)] for p in plays]
    return sum(given) / len(given), sum(g == 0 for g in given) / len(given)


def pct(share):
    return "-" if share != share else f"{100 * share:.0f}%"


NAME = {TRY: "try", FG: "field goal", PUNT: "punt"}


def report(plays, counts):
    earlier = [p for p in plays if p["season"] < RULES_SEASON]
    by_season = defaultdict(list)
    for p in plays:
        by_season[p["season"]].append(p)
    first, last = min(SEASONS), RULES_SEASON - 1
    lines = [
        "# The rules page checked on the 2014 to 2025 seasons",
        "",
        "Written by `rules_page/rules_evidence.py`; the method is in its opening comment. The rules "
        f"were written from the {RULES_SEASON} plays, so {first} to {last} test them on seasons "
        "they were not written from. No 2026 play is used.",
        "",
        "## Plays counted",
        "",
        "| Season | Fourth downs in nfl4th's published file | Plays counted (game not nearly decided, try and field goal offered) | Games |",
        "|---|---|---|---|",
    ]
    for s in SEASONS:
        c = counts[s]
        lines.append(
            f"| {s} | {c['published']:,} | {c['counted']:,} | {c['games']:,} |"
        )
    tot = {
        k: sum(c[k] for c in counts.values()) for k in ("published", "counted", "games")
    }
    lines.append(
        f"| All | {tot['published']:,} | {tot['counted']:,} | {tot['games']:,} |"
    )

    lines += [
        "",
        "## Table 1. Points given up in each rule's situation",
        "",
        "Each cell is the win probability an action gives up there, on average in percentage points, "
        f"for {RULES_SEASON} / {first} to {last}. The next-best action is the other action, offered on "
        "every play of the situation, that gives up the fewest points. Rules 2 to 5 leave out the "
        "plays that rules 1 and 6 cover.",
        "",
        f"| Rule | Situation | Plays, {RULES_SEASON} / {first} to {last} | The rule's action | Next-best action |",
        "|---|---|---|---|---|",
    ]
    for rule, situation, scope, action in CLAIMS[
        :-1
    ]:  # the last claim is a part of rule 6's
        a = action_losses(by_season[RULES_SEASON], scope)
        b = action_losses(earlier, scope)
        others = [x for x in a if x != action and x in b]  # offered in both sets
        nxt = min(others, key=a.get)
        n25 = sum(scope(p) for p in by_season[RULES_SEASON])
        ne = sum(scope(p) for p in earlier)
        lines.append(
            f"| {rule} | {situation} | {n25:,} / {ne:,} "
            f"| {NAME[action]}: {a[action]:.2f} / {b[action]:.2f} "
            f"| {NAME[nxt]}: {a[nxt]:.2f} / {b[nxt]:.2f} |"
        )

    lines += [
        "",
        "## Table 2. Each rule's action: the share of plays on which it is nfl4th's best",
        "",
        f"| Rule | Situation | {RULES_SEASON} | {first} to {last} together | Lowest season | Highest season |",
        "|---|---|---|---|---|---|",
    ]
    for rule, situation, scope, action in CLAIMS:
        s25, n25 = claim_share(by_season[RULES_SEASON], scope, action)
        se, ne = claim_share(earlier, scope, action)
        per = [
            (claim_share(by_season[s], scope, action), s)
            for s in SEASONS
            if s < RULES_SEASON
        ]
        per = [((sh, n), s) for (sh, n), s in per if n]
        lo = min(per, key=lambda t: t[0][0])
        hi = max(per, key=lambda t: t[0][0])
        lines.append(
            f"| {rule} | {situation}: {NAME[action]} | {pct(s25)} of {n25:,} | {pct(se)} of {ne:,} "
            f"| {pct(lo[0][0])} in {lo[1]} ({lo[0][1]:,} plays) "
            f"| {pct(hi[0][0])} in {hi[1]} ({hi[0][1]:,} plays) |"
        )

    lines += [
        "",
        "## Table 3. A program that follows the rules page, and other ways of choosing",
        "",
        "Each cell is the win probability given up, on average in percentage points, then the share "
        "of plays on which the way picks nfl4th's best action.",
        "",
        f"| Way of choosing | {RULES_SEASON} | {first} to {last} together | Lowest season | Highest season |",
        "|---|---|---|---|---|",
    ]
    for name, choose in WAYS:
        g25, b25 = way_score(by_season[RULES_SEASON], choose)
        ge, be = way_score(earlier, choose)
        per = [
            (way_score(by_season[s], choose)[0], s) for s in SEASONS if s < RULES_SEASON
        ]
        lo, hi = min(per), max(per)
        lines.append(
            f"| {name} | {g25:.2f}, {pct(b25)} | {ge:.2f}, {pct(be)} "
            f"| {lo[0]:.2f} in {lo[1]} | {hi[0]:.2f} in {hi[1]} |"
        )
    shown = [WAYS[i] for i in SEASON_WAYS]
    lines += [
        "",
        "## Table 4. The same ways, season by season",
        "",
        "| Season | Plays | " + " | ".join(n for n, _ in shown) + " |",
        "|---|---|" + "---|" * len(shown),
    ]
    for s in SEASONS:
        cells = [f"{way_score(by_season[s], c)[0]:.2f}" for _, c in shown]
        lines.append(f"| {s} | {len(by_season[s]):,} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main():
    if "NFL_DATA" not in os.environ:
        sys.exit(
            "Set NFL_DATA to the data folder first, for example: export NFL_DATA=~/data/thea-nfl"
        )
    plays, counts = load_plays(os.environ["NFL_DATA"])
    OUT_MD.write_text(report(plays, counts), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
