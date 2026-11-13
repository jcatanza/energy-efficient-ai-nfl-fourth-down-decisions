"""Check the draft rules page's six fourth-down rules on every season from 2014 to 2025.

The rules page (a pilot for system B, drafted on 12 November 2026) states six rules in words.
They were written from nfl4th's best actions on the 3,355 plays of 2025 that the trained-model
baseline learns from. This script checks each rule on the 11 seasons before, 2014 to 2024, which
the rules were not written from, and repeats the 2025 figures as a check. No 2026 play is used.

For each play it takes nfl4th's published win probability after each action (the best action
is the one with the highest) and the game situation from that season's play-by-play file. A play
counts when its game is not nearly decided (the best action wins 5% to 95% of the time) and it
offers the try and the field goal, with or without the punt, as in the test plays.

Each rule has a scope and an action: for example, rule 1's scope is every 4th and 1, and its
action is to try for the first down. The tables give the share of plays in the scope whose best
action is the rule's action. A program that follows the rules literally is scored as well: the
win probability it gives up, on average, and the share of plays on which it picks the best
action. Beside it are a conventional rule and always trying for the first down.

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


# (rule, the claim checked, scope, the action the rule names)
CLAIMS = (
    ("1", "4th and 1: try", lambda p: p["ydstogo"] == 1, TRY),
    ("2", "4th and 2 or 3: try", lambda p: 2 <= p["ydstogo"] <= 3, TRY),
    (
        "2",
        "4th and 2 or 3 at the opponent's 20 or closer: try",
        lambda p: 2 <= p["ydstogo"] <= 3 and p["yardline_100"] <= 20,
        TRY,
    ),
    (
        "3",
        "Opponent's 41 to 50, 6 or fewer to go: try",
        lambda p: 41 <= p["yardline_100"] <= 50 and p["ydstogo"] <= 6,
        TRY,
    ),
    (
        "3",
        "Opponent's 41 to 50, 7 to 10 to go: punt (about equal to trying)",
        lambda p: (
            41 <= p["yardline_100"] <= 50
            and 7 <= p["ydstogo"] <= 10
            and PUNT in p["offered"]
        ),
        PUNT,
    ),
    (
        "3",
        "Opponent's 41 to 50, 11 or more to go: punt",
        lambda p: (
            41 <= p["yardline_100"] <= 50
            and p["ydstogo"] >= 11
            and PUNT in p["offered"]
        ),
        PUNT,
    ),
    (
        "4",
        "Opponent's 40 or closer, 4 or more to go: field goal",
        lambda p: p["yardline_100"] <= 40 and p["ydstogo"] >= 4,
        FG,
    ),
    (
        "5",
        "Own side, 4 or more to go: punt",
        lambda p: (
            p["yardline_100"] >= 51 and p["ydstogo"] >= 4 and PUNT in p["offered"]
        ),
        PUNT,
    ),
    (
        "6",
        "Last 5 minutes, trailing by 4 to 8: try",
        lambda p: late_and_trailing(p, 4, 8),
        TRY,
    ),
    (
        "6",
        "Last 5 minutes, trailing by 9 or more: try",
        lambda p: late_and_trailing(p, 9),
        TRY,
    ),
)


def rules_choice(p):
    """The draft rules page, followed literally (rules 1 to 6), as scored on 12 November."""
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


def conventional_choice(p):
    """Try only on 4th and 1; otherwise a field goal at the opponent's 40 or closer, else punt."""
    if p["ydstogo"] == 1:
        return TRY
    if p["yardline_100"] <= 40:
        return FG
    return PUNT if PUNT in p["offered"] else TRY


WAYS = (
    ("The program that follows the rules page", rules_choice),
    (
        "Conventional rule: try only on 4th and 1, else field goal at the 40 or closer, else punt",
        conventional_choice,
    ),
    ("Always try for the first down", lambda p: TRY),
)


# ---------------------------------------------------------------- figures


def claim_share(plays, scope, action):
    """(share of plays in the scope whose best action is the action, plays in the scope)."""
    inside = [p for p in plays if scope(p)]
    if not inside:
        return float("nan"), 0
    return sum(p["best"] == action for p in inside) / len(inside), len(inside)


def way_score(plays, choose):
    """(mean win probability given up, share of plays on which it picks the best action)."""
    given = [p["deficit"][choose(p)] for p in plays]
    return sum(given) / len(given), sum(g == 0 for g in given) / len(given)


def pct(share):
    return "-" if share != share else f"{100 * share:.0f}%"


def report(plays, counts):
    earlier = [p for p in plays if p["season"] < RULES_SEASON]
    by_season = defaultdict(list)
    for p in plays:
        by_season[p["season"]].append(p)
    first, last = min(SEASONS), RULES_SEASON - 1
    lines = [
        "# The draft rules page checked on the 2014 to 2025 seasons",
        "",
        "Written by `rules_page/rules_evidence.py`; the method is in its opening comment. The rules "
        f"were written from the {RULES_SEASON} plays, so {RULES_SEASON} is in-sample and {first} to "
        f"{last} test the rules on seasons they were not written from. No 2026 play is used.",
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
        "## Table 1. Each rule's claim: the share of plays whose best action is the one the rule names",
        "",
        f"| Rule | Claim | {RULES_SEASON} (in-sample) | {first} to {last} together | Lowest season | Highest season |",
        "|---|---|---|---|---|---|",
    ]
    for rule, claim, scope, action in CLAIMS:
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
            f"| {rule} | {claim} | {pct(s25)} of {n25:,} | {pct(se)} of {ne:,} "
            f"| {pct(lo[0][0])} in {lo[1]} ({lo[0][1]:,} plays) "
            f"| {pct(hi[0][0])} in {hi[1]} ({hi[0][1]:,} plays) |"
        )

    lines += [
        "",
        "## Table 2. The same shares, season by season",
        "",
        "| Season | " + " | ".join(f"{r}: {c}" for r, c, _, _ in CLAIMS) + " |",
        "|---|" + "---|" * len(CLAIMS),
    ]
    for s in SEASONS:
        cells = [
            pct(claim_share(by_season[s], scope, a)[0]) for _, _, scope, a in CLAIMS
        ]
        lines.append(f"| {s} | " + " | ".join(cells) + " |")

    lines += [
        "",
        "## Table 3. A program that follows the rules page, and two simpler ways of choosing",
        "",
        "Each cell is the win probability given up, on average in percentage points, then the share "
        "of plays on which the way picks nfl4th's best action.",
        "",
        f"| Way of choosing | {RULES_SEASON} (in-sample) | {first} to {last} together | Lowest season | Highest season |",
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
    lines += [
        "",
        "## Table 4. The program that follows the rules page, season by season",
        "",
        "| Season | Plays | Rules page | Conventional rule | Always try |",
        "|---|---|---|---|---|",
    ]
    for s in SEASONS:
        cells = [f"{way_score(by_season[s], c)[0]:.2f}" for _, c in WAYS]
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
