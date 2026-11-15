"""Does holding the split of the 200 test plays fixed change the 95% range of the plain average?

The 200 test plays hold 100 close and 100 clear plays by design (52 close with 2 actions, 48 close
with 3, 46 clear with 2, 54 clear with 3; the builders' records in cases_200/key.json). The plain
range in results/scores_200.md redraws whole games, so a bootstrap sample does not keep that split.
This script computes each range three ways, with the same 10,000 draws of games:

    plain        the average over all valid replies of the drawn games, as scores_200.md
    by kind      the mean of close plays and the mean of clear plays, weighted 100 to 100
    four groups  the four group means, weighted as the 200 plays hold them

The second and third hold the split fixed in every bootstrap sample. A verdict here is the
reliability test before the Holm adjustment: the whole range under the critical value. The check
covers every model+system still in the study, in the usual order of the actions. Joseph
Catanzarite asked for it on 14 November 2026 and approved committing it on 15 November.

    python ranges/fixed_split_check.py     # writes results/fixed_split_ranges.md
"""

import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY / "real_mix"))

import score_real_mix as rm  # noqa: E402  (it adds the other study folders to the path)
from ml_baseline import game_range  # noqa: E402

sc, st, rt = rm.sc, rm.st, rm.rt
OUT_MD = rm.RESULTS / "fixed_split_ranges.md"


def design_groups():
    """The four close and clear groups and how many of the 200 plays each holds."""
    take = {g: v["take"] for g, v in rm.provenance_groups().items()}
    return {g: take[g] for g in rm.CLOSE_CLEAR}


def three_ranges(vals, kinds, groups, games, four):
    """((mean, low, high) plain, by kind, by four groups), from the same draws of games."""
    plain = game_range(vals, games)
    by_kind = rm.weighted_figure(vals, kinds, games, {"close": 100, "clear": 100})[:3]
    by_four = rm.weighted_figure(vals, groups, games, four)[:3]
    return plain, by_kind, by_four


def rows_of(results=rm.RESULTS):
    """(model name, system, the three ranges) for every model+system still in the study."""
    key, (n_actions, kinds, games) = rm.load_info()
    four = design_groups()
    ids_200 = rm.info_200_ids(n_actions)
    valid = defaultdict(list)
    for g in ("small", "reasoning", "large"):
        for r in rm.scored(sc.load_group(g, results), key):
            if r["outcome"] == "ok" and r["case_id"] in ids_200:
                valid[(r["model_id"], r["condition"])].append(r)
    out = []
    for group, model, cond, system in rm.model_systems():
        ok = valid.get((model, cond), [])
        if not ok:
            continue
        out.append((sc.NAMES[model], system, three_ranges(
            [r["deficit_pp"] for r in ok],
            [kinds[r["case_id"]] for r in ok],
            [rm.group_of(r["case_id"], n_actions, kinds) for r in ok],
            [games[r["case_id"]] for r in ok],
            four,
        )))
    return out, four


def passes(fig):
    return fig[2] < st.CRITICAL_VALUE_PP


def report(rows, four):
    lines = [
        "# The 95% range with the split of the 200 test plays held fixed",
        "",
        "Written by `ranges/fixed_split_check.py`; the method is in its opening comment. Each "
        "cell is the win probability given up per valid reply, in percentage points, with its "
        "95% range. The four groups hold "
        + ", ".join(f"{g.replace('_', ' with ')} actions {n}" for g, n in four.items())
        + " of the 200 plays. \"Passes\" is the reliability test before the Holm adjustment.",
        "",
        "| Model | System | Plain (95% range) | Split fixed by kind | Split fixed by four groups "
        "| Passes: plain / by kind / four groups |",
        "|---|---|---|---|---|---|",
    ]
    ratios = {"by kind": [], "by four groups": []}
    changed = []
    for name, system, (plain, kind, four_g) in rows:
        verdicts = [passes(plain), passes(kind), passes(four_g)]
        width = plain[2] - plain[1]
        if width > 0:
            ratios["by kind"].append((kind[2] - kind[1]) / width)
            ratios["by four groups"].append((four_g[2] - four_g[1]) / width)
        if len(set(verdicts)) > 1:
            changed.append(f"{name} in {system}")
        lines.append(
            f"| {name} | {system} | {sc.rng(plain)} | {sc.rng(kind)} | {sc.rng(four_g)} "
            f"| {' / '.join('yes' if v else 'no' for v in verdicts)} |"
        )
    n_pass = sum(passes(p) for _, _, (p, _, _) in rows)
    lines += [
        "",
        "## Summary",
        "",
        f"- Model+systems: {len(rows)}. With the plain range, {n_pass} pass.",
        "- Verdicts that differ between the three ways: "
        + (", ".join(changed) if changed else "none") + ".",
    ]
    for label, rs in ratios.items():
        lines.append(
            f"- Width with the split fixed {label}, as a share of the plain width, over the "
            f"{len(rs)} ranges wider than zero: median {statistics.median(rs):.3f}, smallest "
            f"{min(rs):.3f}, largest {max(rs):.3f}."
        )
    return "\n".join(lines) + "\n", changed


def main():
    rows, four = rows_of()
    text, _ = report(rows, four)
    OUT_MD.write_text(text, encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
