"""Build the NFL fourth-down cases for the trial.

Picks 50 plays from the 2026 season with a fixed selection seed (or 200, the 100 between
plays, or the 149 extra plays, with --plays), takes the two Components
numbers from the frozen nfl4th results (components_2026.csv), and writes each case as a prompt
in the three conditions. The answer key is the published estimates file.

Run from any folder (see README.md in this folder):

    export NFL_DATA=~/data/thea-nfl
    uvx --with pandas --with numpy --with pyarrow --with pyreadr python -I build_cases.py --out OUTDIR

To recompute components_2026.csv (needs R and the internet), add --refresh-components instead of --out.

The prompt wording comes from ../football_prompt_draft_2026-11-07.txt. This script only fills
in the numbers and drops the punt where the case does not offer it.
"""

import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROMPT_DRAFT = HERE.parent / "football_prompt_draft_2026-11-07.txt"
R_SCRIPT = HERE / "components.R"
COMPONENTS_CSV = (
    HERE / "components_2026.csv"
)  # nfl4th results, frozen; see --refresh-components

SEASON = 2026
SELECTION_SEED = 20261108  # picks the plays; it has nothing to do with a model's seed
# (label, kind, number of actions, plays to take). About half of each kind offers two actions.
STRATA = (
    ("close_2", "close", 2, 13),
    ("close_3", "close", 3, 12),
    ("clear_2", "clear", 2, 12),
    ("clear_3", "clear", 3, 13),
)
# The 200-play set for the next report. It holds the 50 above, because each group takes the plays
# with the smallest hash first. Only 46 clear plays offering two actions are eligible, so that
# group takes all 46 and the clear three-action group takes 54, keeping 100 close and 100 clear.
STRATA_200 = (
    ("close_2", "close", 2, 52),
    ("close_3", "close", 3, 48),
    ("clear_2", "clear", 2, 46),
    ("clear_3", "clear", 3, 54),
)
# The between set (study log entry 31): 100 plays whose gap is 2 points or more but under 5,
# which the 50 and the 200 leave out. Half offer two actions, as in the other sets. Its case IDs
# start with "b", so they never match an ID of the 200.
STRATA_BETWEEN = (
    ("between_2", "between", 2, 50),
    ("between_3", "between", 3, 50),
)
BETWEEN_PREFIX = "b"
# The extra plays (study log entry 78) grow the study from 300 plays to 449: 150 close, 150
# between and all 149 eligible clear plays of the frozen data. Each count below is the group's
# total with the earlier plays. The same rule takes the smallest hashes, so each total holds the
# 200's and the between set's plays of its group; the extra set is the rest. About half of the
# new close and between plays offer two actions. Every eligible two-action clear play was already
# in the 200, so the new clear plays all offer three. The IDs run from x01 in random order.
STRATA_ALL = (
    ("close_2", "close", 2, 77),
    ("close_3", "close", 3, 73),
    ("between_2", "between", 2, 75),
    ("between_3", "between", 3, 75),
    ("clear_2", "clear", 2, 46),
    ("clear_3", "clear", 3, 103),
)
EXTRA_PREFIX = "x"
EARLIER_KEYS = (
    HERE.parent / "cases_200" / "key.json",
    HERE.parent / "cases_between" / "key.json",
)
CLOSE_BELOW, CLEAR_FROM = (
    2.0,
    5.0,
)  # gap between the two best actions, in percentage points
LIVE_LOW, LIVE_HIGH = 5.0, 95.0  # best action's probability of winning, in percent

TRY, FIELD_GOAL, PUNT = "try_for_first_down", "field_goal", "punt"
ACTIONS = (TRY, FIELD_GOAL, PUNT)
WP_COLUMN = {TRY: "go_wp", FIELD_GOAL: "fg_wp", PUNT: "punt_wp"}
CONDITIONS = ("none", "components", "full")

# Each pair is (the example text in the prompt draft, the same text with a slot).
BASE_SLOTS = (
    ("- Quarter: 4\n", "- Quarter: {quarter}\n"),
    ("- Time left in the quarter: 5:00\n", "- Time left in the quarter: {time_left}\n"),
    ("- Down and distance: 4th and 2\n", "- Down and distance: 4th and {ydstogo}\n"),
    (
        "- Field position: opponent's 35-yard line\n",
        "- Field position: {field_position}\n",
    ),
    ("- Score: your team trails by 3 points\n", "- Score: {score}\n"),
)
COMPONENTS_SLOTS = (
    (
        "- Chance of making the first down: 55%\n",
        "- Chance of making the first down: {first_down_pct}%\n",
    ),
    (
        "- Chance the field goal is good: 52%\n",
        "- Chance the field goal is good: {field_goal_pct}%\n",
    ),
)
FULL_SLOTS = (
    ("- try_for_first_down: 47.2%\n", "- try_for_first_down: {wp_try}%\n"),
    ("- field_goal: 44.0%\n", "- field_goal: {wp_field_goal}%\n"),
    ("- punt: 45.1%\n", "- punt: {wp_punt}%\n"),
)
PUNT_ACTION_LINE = "- punt: kick the ball to the other team.\n"
PUNT_JSON_PART = ' | "punt"'
PUNT_FULL_LINE = "- punt: {wp_punt}%\n"
SECTION_RE = re.compile(r"^=== (BASE|COMPONENTS|FULL|NONE) ===\n", re.M)


# ---------------------------------------------------------------- prompt text (no data needed)


def _swap_once(text, old, new):
    n = text.count(old)
    if n != 1:
        raise ValueError(f"expected exactly one {old!r} in the prompt draft, found {n}")
    return text.replace(old, new)


def load_templates(path):
    """Read the prompt draft and turn its example numbers into slots."""
    parts = SECTION_RE.split(Path(path).read_text(encoding="utf-8"))
    names, bodies = parts[1::2], parts[2::2]
    if parts[0] != "" or sorted(names) != ["BASE", "COMPONENTS", "FULL", "NONE"]:
        raise ValueError(
            "the prompt draft must hold the sections BASE, COMPONENTS, FULL, NONE"
        )
    sec = dict(zip(names, bodies))
    base, comp, full = sec["BASE"], sec["COMPONENTS"], sec["FULL"]
    for old, new in BASE_SLOTS:
        base = _swap_once(base, old, new)
    for old, new in COMPONENTS_SLOTS:
        comp = _swap_once(comp, old, new)
    for old, new in FULL_SLOTS:
        full = _swap_once(full, old, new)
    if base.count("{CONDITION_BLOCK}\n") != 1:
        raise ValueError(
            "the BASE section must hold the line {CONDITION_BLOCK} exactly once"
        )
    return {"base": base, "none": sec["NONE"], "components": comp, "full": full}


def fmt_time(seconds):
    m, s = divmod(int(seconds), 60)
    return f"{m}:{s:02d}"


def fmt_field_position(yardline_100):
    """yardline_100 counts the yards to the opponent's goal line."""
    y = int(yardline_100)
    if not 1 <= y <= 99:
        raise ValueError(f"yardline_100 out of range: {yardline_100}")
    if y < 50:
        return f"opponent's {y}-yard line"
    if y == 50:
        return "50-yard line"
    return f"own {100 - y}-yard line"


def fmt_score(score_differential):
    d = int(score_differential)
    if d == 0:
        return "tied"
    n = abs(d)
    return f"your team {'leads' if d > 0 else 'trails'} by {n} {'point' if n == 1 else 'points'}"


def pct0(p):
    return f"{100 * p:.0f}"


def pct1(p):
    return f"{100 * p:.1f}"


def _fill(text, values):
    for slot, value in values.items():
        text = text.replace("{" + slot + "}", str(value))
    return text


def render_prompts(templates, case):
    """Return {condition: prompt} for one case.

    case needs: actions, quarter, quarter_seconds, ydstogo, yardline_100, score_differential,
    first_down_prob, fg_make_prob and wp (action -> probability of winning, from the key).
    """
    actions = tuple(case["actions"])
    if actions not in (ACTIONS, ACTIONS[:2]):
        raise ValueError(f"unexpected action list {actions}")
    two = len(actions) == 2
    if case["quarter"] not in (1, 2, 3, 4):
        raise ValueError(f"quarter {case['quarter']} is not 1 to 4")
    numbers = [case["first_down_prob"], case["fg_make_prob"]]
    numbers += [case["wp"][a] for a in actions]
    if not all(math.isfinite(x) for x in numbers):
        raise ValueError(f"a probability is missing or not finite: {numbers}")
    base = _fill(
        templates["base"],
        {
            "quarter": case["quarter"],
            "time_left": fmt_time(case["quarter_seconds"]),
            "ydstogo": int(case["ydstogo"]),
            "field_position": fmt_field_position(case["yardline_100"]),
            "score": fmt_score(case["score_differential"]),
        },
    )
    full = templates["full"]
    if two:
        base = _swap_once(base, PUNT_ACTION_LINE, "")
        base = _swap_once(base, PUNT_JSON_PART, "")
        full = _swap_once(full, PUNT_FULL_LINE, "")
    wp = case["wp"]
    blocks = {
        "none": templates["none"],
        "components": _fill(
            templates["components"],
            {
                "first_down_pct": pct0(case["first_down_prob"]),
                "field_goal_pct": pct0(case["fg_make_prob"]),
            },
        ),
        "full": _fill(
            full,
            {
                "wp_try": pct1(wp[TRY]),
                "wp_field_goal": pct1(wp[FIELD_GOAL]),
                "wp_punt": pct1(wp[PUNT]) if not two else "",
            },
        ),
    }
    return {c: _swap_once(base, "{CONDITION_BLOCK}\n", blocks[c]) for c in CONDITIONS}


# ---------------------------------------------------------------- choosing the plays


def sha256_of(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rank_hash(label, game_id, play_id):
    """A number per play that depends only on the selection seed, so the pick never changes."""
    key = f"{SELECTION_SEED}|{label}|{game_id}|{int(play_id)}"
    return hashlib.sha256(key.encode()).hexdigest()


def classify(w):
    """w holds win probabilities in percent, one row per play, columns try, field goal, punt.

    A missing value means the action is not offered. Returns the best action's column number,
    its probability, the gap to the second best, whether the game is not nearly decided, the
    kind (close, clear or between) and which actions are offered.
    """
    import numpy as np

    have = ~np.isnan(w)
    filled = np.where(have, w, -np.inf)
    srt = np.sort(filled, axis=1)[:, ::-1]
    with np.errstate(invalid="ignore"):
        best, gap = srt[:, 0], srt[:, 0] - srt[:, 1]
    live = (best >= LIVE_LOW) & (best <= LIVE_HIGH)
    kind = np.select(
        [gap < CLOSE_BELOW, gap >= CLEAR_FROM], ["close", "clear"], "between"
    )
    return {
        "pick": filled.argmax(axis=1),
        "best": best,
        "gap": gap,
        "live": live,
        "kind": kind,
        "offered": have.sum(axis=1),
        "pattern": [tuple(row) for row in have],
    }


def load_frame(estimates_rds, components_csv, kinds=("close", "clear")):
    """Return (frame, n): the 2026 plays in games not nearly decided whose kind is in `kinds`,
    and how many there are. The 50 and the 200 take close and clear; the between set takes
    between.

    The answer key is the published file. The recomputed file (nfl4th 1.0.7 on our machine)
    supplies the Components numbers. The two sources differ a little, so a play is eligible
    only if both give the same offered actions, best action and kind.
    """
    import numpy as np
    import pandas as pd
    import pyreadr

    pub = next(iter(pyreadr.read_r(str(estimates_rds)).values()))
    pub = pub[pub.game_id.str[:4] == str(SEASON)].reset_index(drop=True)
    comp = pd.read_csv(components_csv)
    m = pub.merge(
        comp,
        on=["game_id", "play_id"],
        how="left",
        suffixes=("", "_re"),
        validate="1:1",
    )
    cols = [WP_COLUMN[a] for a in ACTIONS]
    a = classify(m[cols].to_numpy(dtype=float) * 100)
    b = classify(m[[c + "_re" for c in cols]].to_numpy(dtype=float) * 100)
    m["best"], m["gap"], m["n_opt"], m["kind"] = (
        a["best"],
        a["gap"],
        a["offered"],
        a["kind"],
    )
    in_frame = a["live"] & np.isin(a["kind"], list(kinds))
    ok_actions = [
        (n == 2 and p == (True, True, False)) or (n == 3)
        for n, p in zip(a["offered"], a["pattern"])
    ]
    if not all(ok for ok, f in zip(ok_actions, in_frame) if f):
        raise ValueError(
            "a play offers neither (try, field goal) nor all three actions"
        )
    same = (
        (a["pick"] == b["pick"])
        & (a["kind"] == b["kind"])
        & b["live"]
        & [p == q for p, q in zip(a["pattern"], b["pattern"])]
    )
    m["eligible"] = in_frame & same
    m["re_gap"] = b["gap"]
    frame = m[in_frame].reset_index(drop=True)
    return frame, int(in_frame.sum())


def pick_cases(frame, strata=STRATA, keep_ids=None, prefix="c"):
    """Take the eligible plays of each group with the smallest hash; then order them all.

    keep_ids maps (game_id, play_id) to an existing case ID. Those plays keep their IDs, and the
    others are numbered after them, in the same hash order. Without keep_ids, the IDs are the
    prefix and a number from 01.
    """
    import pandas as pd

    parts, sizes = [], {}
    for label, kind, n_act, k in strata:
        in_group = (frame.kind == kind) & (frame.n_opt == n_act)
        cand = frame[in_group & frame.eligible].copy()
        sizes[label] = {"in_frame": int(in_group.sum()), "eligible": len(cand)}
        if len(cand) < k:
            raise ValueError(f"group {label} has {len(cand)} eligible plays, need {k}")
        cand["h"] = [rank_hash(label, g, p) for g, p in zip(cand.game_id, cand.play_id)]
        part = cand.sort_values("h").head(k).copy()
        part["stratum"] = label
        parts.append(part)
    sel = pd.concat(parts, ignore_index=True)
    sel["order_h"] = [
        rank_hash("order", g, p) for g, p in zip(sel.game_id, sel.play_id)
    ]
    sel = sel.sort_values("order_h").reset_index(drop=True)
    if not keep_ids:
        sel["case_id"] = [f"{prefix}{i + 1:02d}" for i in range(len(sel))]
        return sel, sizes
    old = [keep_ids.get((g, int(p))) for g, p in zip(sel.game_id, sel.play_id)]
    missing = set(keep_ids.values()) - {c for c in old if c}
    if missing:
        raise ValueError(f"the larger set lost existing cases: {sorted(missing)}")
    n = len(keep_ids)
    new_ids = iter(f"c{i:02d}" for i in range(n + 1, len(sel) + 1))
    sel["case_id"] = [c if c else next(new_ids) for c in old]
    sel["sort_key"] = [int(c[1:]) for c in sel.case_id]
    sel = sel.sort_values("sort_key").drop(columns="sort_key").reset_index(drop=True)
    return sel, sizes


def earlier_plays(keys=EARLIER_KEYS):
    """(game_id, play_id) of the 200 and the 100 between plays."""
    return {
        (c["game_id"], int(c["play_id"]))
        for path in keys
        for c in json.loads(Path(path).read_text(encoding="utf-8"))["cases"]
    }


def pick_extra(frame, earlier, strata=STRATA_ALL, prefix=EXTRA_PREFIX):
    """The plays that take each group from the earlier sets up to its total in `strata`.

    Returns (frame, sizes) like pick_cases. Each size's "take" is the number of new plays.
    """
    everything, sizes = pick_cases(frame, strata, prefix=prefix)
    old = [
        (g, int(p)) in earlier for g, p in zip(everything.game_id, everything.play_id)
    ]
    if sum(old) != len(earlier):
        raise ValueError(
            f"the totals hold {sum(old)} of the {len(earlier)} earlier plays"
        )
    sel = everything[[not o for o in old]].reset_index(drop=True)
    sel["case_id"] = [f"{prefix}{i + 1:02d}" for i in range(len(sel))]
    for label, _, _, total in strata:
        take = int((sel.stratum == label).sum())
        sizes[label] = {"take": take, "total_with_earlier": total, **sizes[label]}
    return sel, sizes


def test3_subset(sel):
    """One close play with two actions, one clear play with two, one clear play with three."""
    rows = [sel[sel.stratum == s].iloc[0] for s in ("close_2", "clear_2", "clear_3")]
    return sel.loc[[r.name for r in rows]].reset_index(drop=True)


def attach_state(sel, pbp_parquet):
    """Add the game situation and the coach's actual play from the play-by-play file."""
    import pandas as pd

    cols = ["game_id", "play_id", "qtr", "quarter_seconds_remaining", "ydstogo"]
    cols += ["yardline_100", "score_differential", "down", "play_type"]
    pbp = pd.read_parquet(pbp_parquet, columns=cols)
    pbp = pbp.assign(play_key=pbp.play_id.astype(int)).drop(columns=["play_id"])
    sel = sel.assign(play_key=sel.play_id.astype(int))
    out = sel.merge(pbp, on=["game_id", "play_key"], how="left", validate="1:1")
    for col in ("qtr", "quarter_seconds_remaining", "ydstogo", "yardline_100"):
        if out[col].isna().any() or (out[col] != out[col].round()).any():
            raise ValueError(f"{col} is missing or not a whole number")
    if out.score_differential.isna().any() or (out.down != 4).any():
        raise ValueError("a chosen play has no score or is not a fourth down")
    return out


# ---------------------------------------------------------------- Components numbers from R


def refresh_components(nfl_data, out_csv, parquet=None):
    """Run nfl4th on every fourth down of one play-by-play file and freeze the result in out_csv.

    The file is the 2026 season unless `parquet` names another; ml_baseline/ml_baseline.py
    passes the 2025 file. Needs R 4.3.3 with nfl4th 1.0.7 in ~/R/library and an internet
    connection: the package reads the schedule (roof, spread, total) from the nflverse site
    while it runs.
    """
    import pandas as pd

    if parquet is None:
        parquet = (
            Path(nfl_data) / "nfl4th" / "pbp_all" / f"play_by_play_{SEASON}.parquet"
        )
    fourth = pd.read_parquet(parquet).query("down == 4")
    with tempfile.TemporaryDirectory(prefix="nfl_cases_") as work:
        src, out, meta = (
            Path(work) / n for n in ("plays.csv", "components.csv", "meta.json")
        )
        fourth.to_csv(src, index=False)
        done = subprocess.run(
            ["Rscript", str(R_SCRIPT), str(src), str(out), str(meta)],
            capture_output=True,
            text=True,
        )
        if done.returncode != 0:
            sys.exit(f"Rscript failed:\n{done.stdout}\n{done.stderr}")
        comp = pd.read_csv(out).sort_values(["game_id", "play_id"])
        r_meta = json.loads(meta.read_text())
    comp.to_csv(out_csv, index=False)
    info = {
        **r_meta,
        "rows": len(comp),
        "rows_with_numbers": int(comp.go_wp.notna().sum()),
    }
    Path(out_csv).with_suffix(".meta.json").write_text(
        json.dumps(info, indent=2) + "\n"
    )
    print(f"wrote {out_csv}: {info}")


# ---------------------------------------------------------------- build everything


def coach_action(play_type):
    return {"pass": TRY, "run": TRY, "field_goal": FIELD_GOAL, "punt": PUNT}.get(
        play_type, str(play_type)
    )


def existing_ids(key_path=HERE / "key.json"):
    """(game_id, play_id) -> case ID of the 50 cases."""
    cases = json.loads(Path(key_path).read_text(encoding="utf-8"))["cases"]
    return {(c["game_id"], int(c["play_id"])): c["case_id"] for c in cases}


def build(nfl_data, out_dir, test3, components_csv, plays=50):
    d = Path(nfl_data) / "nfl4th"
    rds = d / "pre_computed_go_boost.rds"
    parquet = d / "pbp_all" / f"play_by_play_{SEASON}.parquet"
    between, extra = plays == "between", plays == "extra"
    kinds = {"between": ("between",), "extra": ("close", "between", "clear")}.get(
        plays, ("close", "clear")
    )
    frame, n_frame = load_frame(rds, components_csv, kinds)
    if extra:
        strata = STRATA_ALL
        sel, sizes = pick_extra(frame, earlier_plays())
    else:
        strata = {50: STRATA, 200: STRATA_200, "between": STRATA_BETWEEN}[plays]
        keep = existing_ids() if plays == 200 else None
        sel, sizes = pick_cases(frame, strata, keep, BETWEEN_PREFIX if between else "c")
    if test3:
        sel = test3_subset(sel)
    sel = attach_state(sel, parquet)

    templates = load_templates(PROMPT_DRAFT)
    cases, key = [], []
    for _, r in sel.iterrows():
        actions = list(ACTIONS if r.n_opt == 3 else ACTIONS[:2])
        wp = {a: float(r[WP_COLUMN[a]]) for a in actions}
        best = max(wp, key=wp.get)
        re_wp = {a: float(r[WP_COLUMN[a] + "_re"]) for a in actions}
        prompts = render_prompts(
            templates,
            {
                "actions": actions,
                "quarter": int(r.qtr),
                "quarter_seconds": r.quarter_seconds_remaining,
                "ydstogo": r.ydstogo,
                "yardline_100": r.yardline_100,
                "score_differential": r.score_differential,
                "first_down_prob": float(r.first_down_prob),
                "fg_make_prob": float(r.fg_make_prob),
                "wp": {**wp, **({} if PUNT in wp else {PUNT: None})},
            },
        )
        cases.append({"case_id": r.case_id, "actions": actions, "prompts": prompts})
        key.append(
            {
                "case_id": r.case_id,
                "kind": r.kind,
                "stratum": r.stratum,
                "best_action": best,
                "gap_pp": round(float(r.gap), 4),
                "win_probability": {a: round(v, 6) for a, v in wp.items()},
                "first_down_prob": round(float(r.first_down_prob), 6),
                "fg_make_prob": round(float(r.fg_make_prob), 6),
                "recomputed_win_probability": {
                    a: round(v, 6) for a, v in re_wp.items()
                },
                "recomputed_gap_pp": round(float(r.re_gap), 4),
                "coach_action": coach_action(r.play_type),
                "game_id": r.game_id,
                "play_id": int(r.play_id),
                "state": {
                    "quarter": int(r.qtr),
                    "quarter_seconds": int(r.quarter_seconds_remaining),
                    "ydstogo": int(r.ydstogo),
                    "yardline_100": int(r.yardline_100),
                    "score_differential": int(r.score_differential),
                },
            }
        )
    largest = max(
        abs(k["win_probability"][a] - k["recomputed_win_probability"][a]) * 100
        for k in key
        for a in k["win_probability"]
    )
    meta_path = Path(components_csv).with_suffix(".meta.json")
    provenance = {
        "season": SEASON,
        "selection_seed": SELECTION_SEED,
        "selection_method": "In each group, take the eligible plays with the smallest SHA-256 "
        "of 'seed|group|game_id|play_id'; order the cases by the same hash with group 'order'.",
        "eligible_means": "The published file and the recomputed file offer the same actions "
        "and agree on the best action, on "
        + (
            "close, between or clear"
            if extra
            else "between"
            if between
            else "close or clear"
        )
        + ", and on not nearly decided.",
        "plays_in_frame": n_frame,
        "groups": {s[0]: {"take": s[3], **sizes[s[0]]} for s in strata},
        **(
            {"earlier_keys_sha256": {p.parent.name: sha256_of(p) for p in EARLIER_KEYS}}
            if extra
            else {}
        ),
        "test3": test3,
        "estimates_sha256": sha256_of(rds),
        "play_by_play_sha256": sha256_of(parquet),
        "components_sha256": sha256_of(components_csv),
        "prompt_draft": PROMPT_DRAFT.name,
        "prompt_draft_sha256": sha256_of(PROMPT_DRAFT),
        "largest_difference_published_vs_recomputed_pp": round(largest, 4),
        "components_run": json.loads(meta_path.read_text()),
    }
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    dump = dict(indent=2, ensure_ascii=False)
    (out / "cases.json").write_text(
        json.dumps({"prompt_draft": PROMPT_DRAFT.name, "cases": cases}, **dump) + "\n"
    )
    (out / "key.json").write_text(
        json.dumps({"provenance": provenance, "cases": key}, **dump) + "\n"
    )
    table = make_table(key)
    (out / "chosen_cases.md").write_text(table_file_text(key))
    print(table)
    print(f"\nplays in the frame: {n_frame}; groups: {provenance['groups']}")
    print(
        f"largest published-vs-recomputed difference among the chosen plays: {largest:.4f} pp"
    )


TABLE_TITLE = "# The {n} NFL fourth-down cases: review table"
TABLE_LEGEND = """Columns:

- **acts**: the number of actions offered. 2 means try for the first down and attempt a field goal. 3 adds the punt.
- **best**: the answer key. It is the action with the highest win probability in the reference model's published estimates.
- **gap pp**: the win probability of the best action minus that of the second-best action, in percentage points. Under 2 is close. 5 or more is clear.
- **first down chance %**: the chance of making the first down. It is one of the two Components numbers.
- **field goal chance %**: the chance that the field goal is good. It is the other Components number.
- **coaches' actual play**: the real play. `no_play` means a penalty cancelled it.
- **coaches' win probability given up (pp)**: the win probability of the best action minus that of the coaches' actual play, in percentage points. A dash means the actual play was not one of the offered actions."""


def coach_deficit_pp(k):
    """The best action's win probability minus the coach's actual play, in points; None if not offered."""
    wp = k["win_probability"]
    if k["coach_action"] not in wp:
        return None
    return (max(wp.values()) - wp[k["coach_action"]]) * 100


def make_table(key):
    head = (
        "| id | kind | acts | Q | time | to go | ball on | score | best | gap pp "
        "| try for a first down / field goal attempt / punt win % | first down chance % | field goal chance % "
        "| coaches' actual play | coaches' win probability given up (pp) |"
    )
    lines = [head, "|" + "---|" * 15]
    for k in key:
        s, wp = k["state"], k["win_probability"]
        wps = " / ".join(pct1(wp[a]) if a in wp else "-" for a in ACTIONS)
        cd = coach_deficit_pp(k)
        lines.append(
            f"| {k['case_id']} | {k['kind']} | {len(wp)} | {s['quarter']} "
            f"| {fmt_time(s['quarter_seconds'])} | {s['ydstogo']} "
            f"| {fmt_field_position(s['yardline_100'])} | {fmt_score(s['score_differential'])} "
            f"| {k['best_action']} | {k['gap_pp']:.2f} | {wps} "
            f"| {pct0(k['first_down_prob'])} | {pct0(k['fg_make_prob'])} "
            f"| {k['coach_action']} | {'-' if cd is None else f'{cd:.2f}'} |"
        )
    return "\n".join(lines)


def table_file_text(key):
    """What chosen_cases.md holds: a title, the legend, then the table."""
    legend = TABLE_LEGEND
    if any(k["kind"] == "between" for k in key):
        legend = legend.replace(
            "5 or more is clear.", "5 or more is clear. From 2 up to 5 is between."
        )
    return (
        TABLE_TITLE.format(n=len(key))
        + "\n\n"
        + legend
        + "\n\n"
        + make_table(key)
        + "\n"
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", help="folder for cases.json, key.json, chosen_cases.md")
    ap.add_argument(
        "--test3", action="store_true", help="build only 3 plays, as a trial run"
    )
    ap.add_argument(
        "--refresh-components",
        action="store_true",
        help="run nfl4th in R on every 2026 fourth down and rewrite components_2026.csv",
    )
    ap.add_argument(
        "--components", default=str(COMPONENTS_CSV), help="the frozen R results"
    )
    ap.add_argument(
        "--plays",
        choices=("50", "200", "between", "extra"),
        default="50",
        help="50 (the study), 200 (which keeps the 50 and their IDs) or between "
        "(100 plays with a gap from 2 up to 5 points, IDs b01 to b100) or extra "
        "(the 149 plays that bring the study to 449, IDs x01 to x149)",
    )
    args = ap.parse_args()
    args.plays = int(args.plays) if args.plays.isdigit() else args.plays
    if "NFL_DATA" not in os.environ:
        sys.exit(
            "Set NFL_DATA to the data folder first, for example: export NFL_DATA=~/data/thea-nfl"
        )
    if args.refresh_components and (args.out or args.test3):
        ap.error("--refresh-components cannot be combined with --out or --test3")
    if args.test3 and args.plays in ("between", "extra"):
        ap.error(
            "--test3 picks close and clear plays of the 50, so it cannot build this set"
        )
    if args.test3 and args.out and Path(args.out).resolve() == HERE:
        ap.error(
            "--test3 would overwrite the 50 cases in this folder; use another --out"
        )
    if args.plays != 50 and args.out and Path(args.out).resolve() == HERE:
        ap.error(
            f"--plays {args.plays} would overwrite the 50 cases in this folder; use another --out"
        )
    if args.refresh_components:
        refresh_components(os.environ["NFL_DATA"], args.components)
    elif args.out:
        build(os.environ["NFL_DATA"], args.out, args.test3, args.components, args.plays)
    else:
        ap.error("give --out FOLDER to build the cases, or --refresh-components")


if __name__ == "__main__":
    main()
