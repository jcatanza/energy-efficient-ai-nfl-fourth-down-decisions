"""Compare each model with the rule "always try for a first down" and write
results/always_try_scores.md.

Most of the 50 plays favor trying for a first down (23 of 50), and most replies choose it. A
model that always tried would therefore score well without reading the situation. This script
asks, for each model and condition:

  1. what share of its valid replies chose to try for a first down;
  2. how much win probability it gave up, against the 2.17 points the rule gives up;
  3. whether the difference is beyond chance, by the same play-by-play sign-flip test that
     score_trial.py uses against a random pick, with the Holm adjustment over the 21 tests
     (7 models times 3 conditions). These rules were fixed before the results were seen.

    python baseline/always_try.py
"""

import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))

import score_trial as st  # noqa: E402

ALWAYS = "try_for_first_down"
OUT_MD = STUDY / "results" / "always_try_scores.md"


def always_deficit(key, action=ALWAYS):
    """case_id -> the win probability the rule gives up on that play."""
    return {c: k["deficit"][action] for c, k in key.items() if action in k["deficit"]}


def try_share(rows, model, cond, action=ALWAYS):
    """Share of one model's valid replies in one condition that chose the action."""
    chosen = [
        r["chosen"]
        for r in rows
        if r["model_id"] == model and r["condition"] == cond and r["outcome"] == "ok"
    ]
    return chosen.count(action) / len(chosen) if chosen else None


def tests(rows, key, models):
    """One paired test per model and condition against the rule, Holm-adjusted together."""
    means = st.per_case_means(rows)
    rule = always_deficit(key)
    fam = []
    for m in models:
        for cond in st.CONDITIONS:
            t = st.paired_test(means.get((m, cond), {}), rule)
            fam.append({"model": m, "cond": cond, **t})
    ok = [i for i, t in enumerate(fam) if t["p"] is not None]
    for i, p in zip(ok, st.holm([fam[i]["p"] for i in ok])):
        fam[i]["p_holm"] = p
    return fam


def report(rows, key):
    models = st.models_by_size(rows)
    rule = always_deficit(key)
    best = Counter(k["best"] for k in key.values())
    lines = []
    w = lines.append
    w('# Each model against "always try for a first down"')
    w("")
    w(
        f"The best action is to try for a first down on {best[ALWAYS]} of {len(key)} plays, "
        f"to attempt a field goal on {best['field_goal']} and to punt on {best['punt']}. "
        f"Always trying gives up {st.f2(st.mean(rule.values()))} points on average."
    )
    w("")
    w("## Share of valid replies that try for a first down")
    w("")
    w("| Model | " + " | ".join(st.CONDITION_NAMES[c] for c in st.CONDITIONS) + " |")
    w("|---|" + "---|" * len(st.CONDITIONS))
    for m in models:
        w(
            f"| {st.short(m)} | "
            + " | ".join(st.pc(try_share(rows, m, c)) for c in st.CONDITIONS)
            + " |"
        )
    all_valid = [r for r in rows if r["outcome"] == "ok"]
    w(
        "| **All valid replies** | "
        + " | ".join(
            st.pc(
                st.mean(
                    1.0 if r["chosen"] == ALWAYS else 0.0
                    for r in all_valid
                    if r["condition"] == c
                )
            )
            for c in st.CONDITIONS
        )
        + " |"
    )
    w("")
    w("## Tests against the rule")
    w("")
    w(
        "Difference = the win probability the model gives up minus what always trying gives "
        "up, averaged over the plays; negative means the model beats the rule. The p-value is "
        "the two-sided sign-flip test; the adjusted p-value applies Holm over these 21 tests. "
        '"Model gives up" is the Table 1 figure, the mean over valid replies; the test averages '
        "each play's replies first, so the difference need not equal that figure minus the rule's."
    )
    w("")
    w(
        "| Model | Condition | Plays | Model gives up | Difference | 95% interval "
        "| p-value | Adjusted p-value |"
    )
    w("|---|---|---|---|---|---|---|---|")
    for t in tests(rows, key, models):
        mine = [
            r
            for r in rows
            if r["model_id"] == t["model"] and r["condition"] == t["cond"]
        ]
        given = st.summarize(mine)["deficit"]
        w(
            f"| {st.short(t['model'])} | {st.CONDITION_NAMES[t['cond']]} | {t['n']} "
            f"| {st.f2(given)} | {st.f2(t['diff'])} | {st.f2(t['lo'])} to {st.f2(t['hi'])} "
            f"| {st.pv(t['p'])} | {st.pv(t.get('p_holm'))} |"
        )
    return "\n".join(lines) + "\n"


def main():
    key = st.load_key()
    rows = st.score_calls(st.load_latest(), key)
    OUT_MD.write_text(report(rows, key), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
