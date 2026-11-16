"""Score the position test: does system D's lean follow the action or its place in the list?

The six small non-reasoning models that OpenRouter still serves answered system D twice on the
200 plays: once with the actions in the usual order, trying for a first down first
(results/trial_200.jsonl), and once in reverse order, trying for a first down last
(results/trial_200_position.jsonl, prompts from position/make_reordered.py). Qwen 2.5 7B is
left out, because OpenRouter no longer serves it.

The reading rule was fixed before the results were seen. A miss is a valid reply that does not
pick nfl4th's best action. If the lean follows the place in the list, the misses in the reversed
prompts mostly pick the action now listed first: the punt on a three-action play, the field
goal on a two-action play. If the lean follows the action, they still mostly try for a first
down.

The same six models then answered systems B and C with the actions reversed
(results/trial_200_position_bc.jsonl, from the same case file). In system C the two success
probabilities are reversed too, so the field goal's chance comes first. The reading rule was
again fixed before the results were seen: the order matters in a system when the paired
difference for all six models, reversed minus usual, has a 95% range that excludes zero. The
misses are read as in system D.

Three of the six models are retired (run_trial.RETIRED: Llama 3.2 1B from 12 November 2026,
Llama 3.2 3B and Command R7B from 15 November; study log entries 27 and 43). Each keeps its own
rows, and the pooled rows of all six stay, because the reading rules above were fixed for them.
A second pooled row holds the three models still in the study: Gemma 3 4B, Llama 3.1 8B and
Ministral 8B. The Holm adjustment counts only their tests; a retired model's tests stay outside
the count.

    python position/score_position.py     # writes results/position_scores.md, and
                                          # results/position_scores_bc.md once B and C have run
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(STUDY / "scores_200"))
sys.path.insert(0, str(STUDY / "ml_baseline"))

import run_trial as rt  # noqa: E402
import score_200 as sc  # noqa: E402
import score_trial as st  # noqa: E402

ORIGINAL = STUDY / "results" / "trial_200.jsonl"
REORDERED = STUDY / "results" / "trial_200_position.jsonl"
REORDERED_BC = STUDY / "results" / "trial_200_position_bc.jsonl"
CASES = HERE / "cases_reordered.json"
OUT_MD = STUDY / "results" / "position_scores.md"
OUT_MD_BC = STUDY / "results" / "position_scores_bc.md"
RERUN_BC = STUDY / "results" / "trial_200_usual_rerun_bc.jsonl"
OUT_MD_DATE = STUDY / "results" / "position_date_check.md"
MODELS = [m for m in sc.SMALL if m != sc.QWEN]
SYSTEMS_BC = {"none": "B", "components": "C"}
# The pooled rows also appear for the models still in the study. From 11 November 2026 that row
# left out Llama 3.2 1B; from 15 November it leaves out all three retired models.
KEPT = [m for m in MODELS if m not in rt.RETIRED]
OUTSIDE = "outside the Holm count (retired)"


def in_group(r, m):
    """m is a model ID, None for all six models, or "kept" for the models still in the study."""
    if m is None:
        return r["model_id"] in MODELS
    if m == "kept":
        return r["model_id"] in KEPT
    return r["model_id"] == m


def group_name(m):
    if m is None:
        return "All six, the three retired ones included"
    if m == "kept":
        return f"Still in the study ({len(KEPT)})"
    return sc.NAMES[m]


def first_listed(path):
    """case_id -> the action listed first in that case file."""
    return {
        c["case_id"]: c["actions"][0]
        for c in json.loads(Path(path).read_text(encoding="utf-8"))["cases"]
    }


def rows_of(path, key, condition="full"):
    recs = [
        r
        for r in st.load_latest(path)
        if r["model_id"] in MODELS and r["condition"] == condition
    ]
    return st.score_calls(recs, key)


def summary(rows, first):
    ok = [r for r in rows if r["outcome"] == "ok"]
    miss = [r for r in ok if not r["match"]]
    return {
        "valid": len(ok),
        "calls": len(rows),
        "miss": len(miss),
        "miss_try": sum(r["chosen"] == sc.TRY for r in miss),
        "miss_first": sum(r["chosen"] == first[r["case_id"]] for r in miss),
        "given": st.mean([r["deficit_pp"] for r in ok]),
    }


def pct(a, b):
    return f"{a:,} of {b:,} ({100 * a / b:.0f}%)" if b else "-"


def best_action_split(rows):
    """Split rows by whether trying for a first down is nfl4th's best action on the play.

    For each part: the number of plays, the share of valid replies that try for a first down,
    and the win probability given up per valid reply (study log entry 21).
    """
    out = {}
    for part, try_is_best in (("try", True), ("other", False)):
        rs = [r for r in rows if (r["best"] == sc.TRY) == try_is_best]
        ok = [r for r in rs if r["outcome"] == "ok"]
        out[part] = {
            "plays": len({r["case_id"] for r in rs}),
            "try_share": (sum(r["chosen"] == sc.TRY for r in ok) / len(ok))
            if ok
            else None,
            "given": st.mean([r["deficit_pp"] for r in ok]),
        }
    return out


def split_cell(s):
    if s["try_share"] is None:
        return "no valid replies"
    return f"try {100 * s['try_share']:.0f}%, gives up {sc.f2(s['given'])}"


def report(orig, reord, games, first_o, first_r):
    lines = [
        "# Position test: system D with the actions in reverse order",
        "",
        "Written by `position/score_position.py`; the method and the reading rule are in that "
        "script's opening comment. Given up is in percentage points per valid reply.",
        "",
        "| Model | Order | Valid replies | Misses | Misses that try for a first down | Misses that pick the first-listed action | Given up |",
        "|---|---|---|---|---|---|---|",
    ]
    for m in [*MODELS, None, "kept"]:
        for label, rows, first in (
            ("usual", orig, first_o),
            ("reversed", reord, first_r),
        ):
            rs = [r for r in rows if in_group(r, m)]
            s = summary(rs, first)
            name = group_name(m)
            lines.append(
                f"| {name} | {label} | {s['valid']:,} of {s['calls']:,} | {s['miss']:,} "
                f"| {pct(s['miss_try'], s['miss'])} | {pct(s['miss_first'], s['miss'])} | {sc.f2(s['given'])} |"
            )
    n, diff = sc.paired_difference(reord, orig, games)
    lines += [
        "",
        "In the usual order the first-listed action is trying for a first down, so the two "
        "middle columns count the same replies there.",
        "",
        f"Reversed minus usual, all six models, paired by play over {n} plays: "
        f"{sc.rng(diff)} percentage points (95% range redrawing games).",
        "",
    ]
    n_kept, diff_kept = sc.paired_difference(
        [r for r in reord if in_group(r, "kept")],
        [r for r in orig if in_group(r, "kept")],
        games,
    )
    lines += [
        f"The same for the {len(KEPT)} models still in the study, over {n_kept} plays: "
        f"{sc.rng(diff_kept)} percentage points.",
        "",
    ]
    return "\n".join(lines)


def report_bc(orig, reord, games, first_o, first_r):
    """orig and reord map each of B's and C's conditions to their scored rows."""
    lines = [
        "# Position test: systems B and C with the actions in reverse order",
        "",
        "Written by `position/score_position.py`; the method and the reading rule are in that "
        "script's opening comment. Given up is in percentage points per valid reply. In "
        "system C the two success probabilities are reversed with the actions.",
    ]
    for cond, system in SYSTEMS_BC.items():
        lines += [
            "",
            f"## System {system}",
            "",
            "| Model | Order | Valid replies | Misses | Misses that try for a first down | Misses that pick the first-listed action | Given up |",
            "|---|---|---|---|---|---|---|",
        ]
        for m in [*MODELS, None, "kept"]:
            for label, rows, first in (
                ("usual", orig[cond], first_o),
                ("reversed", reord[cond], first_r),
            ):
                rs = [r for r in rows if in_group(r, m)]
                s = summary(rs, first)
                name = group_name(m)
                lines.append(
                    f"| {name} | {label} | {s['valid']:,} of {s['calls']:,} | {s['miss']:,} "
                    f"| {pct(s['miss_try'], s['miss'])} | {pct(s['miss_first'], s['miss'])} | {sc.f2(s['given'])} |"
                )
    lines += [
        "",
        "## Reversed minus usual",
        "",
        "Each cell is a change in win probability given up, in percentage points: the mean over "
        "plays of the play's mean in reversed order minus its mean in the usual order, with a "
        "95% range redrawing games, and the two-sided p-value from the same redraws. A negative "
        "value means the model gives up less with trying for a first down listed last. For a "
        f"single model still in the study, the Holm adjustment allows for the {2 * len(KEPT)} "
        "tests of those models; a retired model's tests stay outside the count. The pooled "
        "rows of all six are the tests fixed in advance.",
        "",
        "| Model | System B | System C |",
        "|---|---|---|",
    ]
    tests = {}
    for m in [*MODELS, None, "kept"]:
        for cond in SYSTEMS_BC:
            a = [r for r in reord[cond] if in_group(r, m)]
            b = [r for r in orig[cond] if in_group(r, m)]
            tests[(m, cond)] = sc.paired_game_test(a, b, games)
    keys = [(m, c) for m in KEPT for c in SYSTEMS_BC]
    adjusted = dict(zip(keys, st.holm([tests[k][2] for k in keys])))
    for m in [*MODELS, None, "kept"]:
        cells = []
        for cond in SYSTEMS_BC:
            n, diff, p = tests[(m, cond)]
            cell = f"{sc.rng(diff)} over {n} plays, {sc.p_text(p)}"
            if (m, cond) in adjusted:
                cell += f", Holm-adjusted {sc.p_text(adjusted[(m, cond)])}"
            elif m in rt.RETIRED:
                cell += f", {OUTSIDE}"
            cells.append(cell)
        lines.append(f"| {group_name(m)} | {cells[0]} | {cells[1]} |")
    lines += [
        "",
        "The two tables below were added after the results were seen, to read each model's "
        "pattern. The reading rule fixed in advance is the one for the table above.",
        "",
        "## Each model in each order",
        "",
        "Each cell is the win probability given up per valid reply, with its 95% range "
        f"redrawing games. A bold cell passes the reliability test before the Holm adjustment: "
        f"its whole range lies under the critical "
        f"value of {st.CRITICAL_VALUE_PP:.1f}.",
        "",
        "| Model | B, usual | B, reversed | C, usual | C, reversed |",
        "|---|---|---|---|---|",
    ]
    for m in MODELS:
        cells = []
        for cond in SYSTEMS_BC:
            for rows in (orig[cond], reord[cond]):
                ok = [r for r in rows if r["model_id"] == m and r["outcome"] == "ok"]
                t = sc.game_range(
                    [r["deficit_pp"] for r in ok], [games[r["case_id"]] for r in ok]
                )
                cell = sc.rng(t)
                cells.append(f"**{cell}**" if t[2] < st.CRITICAL_VALUE_PP else cell)
        lines.append(f"| {sc.NAMES[m]} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## C minus B in each order",
        "",
        "Each cell is a change in win probability given up, in percentage points: the mean over "
        "plays of the play's mean in C minus its mean in B, both in the same order, with a 95% "
        "range redrawing games. A negative value means the success probabilities lower the "
        "win probability given up.",
        "",
        "| Model | Usual order | Reversed order |",
        "|---|---|---|",
    ]
    for m in [*MODELS, None, "kept"]:
        cells = []
        for src in (orig, reord):
            c = [r for r in src["components"] if in_group(r, m)]
            b = [r for r in src["none"] if in_group(r, m)]
            n, diff = sc.paired_difference(c, b, games)
            cells.append(f"{sc.rng(diff)} over {n} plays")
        name = group_name(m)
        lines.append(f"| {name} | {cells[0]} | {cells[1]} |")
    lines += [
        "",
        "## By nfl4th's best action",
        "",
        "The six models' replies, split by whether trying for a first down is nfl4th's best "
        "action on the play (study log entry 21). Try is the share of valid replies that try "
        "for a first down; gives up is the win probability given up per valid reply. This "
        "split was made after the results were seen.",
        "",
        "| System | Plays | Usual order | Reversed order |",
        "|---|---|---|---|",
    ]
    for cond, system in SYSTEMS_BC.items():
        usual = best_action_split([r for r in orig[cond] if in_group(r, None)])
        rev = best_action_split([r for r in reord[cond] if in_group(r, None)])
        for part, words in (
            ("try", "where trying is best"),
            ("other", "where another action is best"),
        ):
            lines.append(
                f"| {system} | {usual[part]['plays']} {words} | {split_cell(usual[part])} "
                f"| {split_cell(rev[part])} |"
            )
    lines.append("")
    return "\n".join(lines)


def report_date(old, new, rev, games):
    """old, new and rev map B's and C's conditions to the earlier usual, today's usual and the
    reversed rows."""
    lines = [
        "# Date check: the usual order of systems B and C run again",
        "",
        "Written by `position/score_position.py`. The six models answered systems B and C again "
        "in the usual order on 11 November 2026 (`results/trial_200_usual_rerun_bc.jsonl`), the "
        "day of the reversed run, with the same prompts, settings and seeds as the earlier runs "
        "of 8 to 10 November. If the earlier usual-order results reproduce, the change seen with "
        "the actions reversed comes from the order, not from the date. Each cell is a change "
        "in win probability given up, in percentage points: the mean over plays of the play's "
        "mean in one run minus its mean in the other, with a 95% range redrawing games and a "
        "two-sided p-value from the same redraws.",
    ]
    sections = [
        ("Today's usual order minus the earlier usual order", new, old),
        ("Reversed minus today's usual order, both run on 11 November", rev, new),
    ]
    for title, a_src, b_src in sections:
        lines += [
            "",
            f"## {title}",
            "",
            "| Model | System B | System C |",
            "|---|---|---|",
        ]
        for m in [*MODELS, None, "kept"]:
            cells = []
            for cond in SYSTEMS_BC:
                a = [r for r in a_src[cond] if in_group(r, m)]
                b = [r for r in b_src[cond] if in_group(r, m)]
                n, diff, p = sc.paired_game_test(a, b, games)
                cells.append(f"{sc.rng(diff)}, {sc.p_text(p)}")
            lines.append(f"| {group_name(m)} | {cells[0]} | {cells[1]} |")
    lines += [
        "",
        "## C minus B in each run",
        "",
        "| Model | Earlier usual order | Today's usual order | Reversed order |",
        "|---|---|---|---|",
    ]
    for m in [*MODELS, None, "kept"]:
        cells = []
        for src in (old, new, rev):
            c = [r for r in src["components"] if in_group(r, m)]
            b = [r for r in src["none"] if in_group(r, m)]
            n, diff, p = sc.paired_game_test(c, b, games)
            cells.append(f"{sc.rng(diff)}, {sc.p_text(p)}")
        lines.append(f"| {group_name(m)} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## The same choice on the same play, system and seed",
        "",
        "| Model | Valid replies in both runs | Same choice |",
        "|---|---|---|",
    ]
    for m in MODELS:
        earlier = {
            (r["condition"], r["case_id"], r["seed"]): r["chosen"]
            for cond in SYSTEMS_BC
            for r in old[cond]
            if r["model_id"] == m and r["outcome"] == "ok"
        }
        pairs = [
            (earlier[k], r["chosen"])
            for cond in SYSTEMS_BC
            for r in new[cond]
            if r["model_id"] == m
            and r["outcome"] == "ok"
            and (k := (r["condition"], r["case_id"], r["seed"])) in earlier
        ]
        same = sum(x == y for x, y in pairs)
        lines.append(f"| {sc.NAMES[m]} | {len(pairs):,} | {pct(same, len(pairs))} |")
    lines.append("")
    return "\n".join(lines)


def main():
    key = st.load_key(sc.KEY_200)
    games = sc.games_of()
    orig, reord = rows_of(ORIGINAL, key), rows_of(REORDERED, key)
    first_o = first_listed(sc.STUDY / "cases_200" / "cases.json")
    first_r = first_listed(CASES)
    OUT_MD.write_text(report(orig, reord, games, first_o, first_r), encoding="utf-8")
    print(f"wrote {OUT_MD}")
    if REORDERED_BC.exists():
        orig_bc = {c: rows_of(ORIGINAL, key, c) for c in SYSTEMS_BC}
        reord_bc = {c: rows_of(REORDERED_BC, key, c) for c in SYSTEMS_BC}
        OUT_MD_BC.write_text(
            report_bc(orig_bc, reord_bc, games, first_o, first_r), encoding="utf-8"
        )
        print(f"wrote {OUT_MD_BC}")
        if RERUN_BC.exists():
            new_bc = {c: rows_of(RERUN_BC, key, c) for c in SYSTEMS_BC}
            OUT_MD_DATE.write_text(
                report_date(orig_bc, new_bc, reord_bc, games), encoding="utf-8"
            )
            print(f"wrote {OUT_MD_DATE}")


if __name__ == "__main__":
    main()
