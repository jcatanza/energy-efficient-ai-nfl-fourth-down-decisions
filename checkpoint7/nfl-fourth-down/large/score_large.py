"""Score Ian's systems E and F, the two large models, and write results/large_scores.md.

System E is a large model with the game situation only; system F adds the actions' success
probabilities. The models are Claude Opus 5.5 and GPT-5.6 Sol; run_trial.py lists their
settings. The replies are in results/trial_large.jsonl.

The report gives, for each model and condition:
  1. valid replies, the win probability given up (the Table 1 figure, the mean over valid
     replies), the share that chose the best action and the share that tried for a first down;
  2. the same figure on the close and the clear plays;
  3. cost and time per call;
  4. paired tests, by the sign-flip test of score_trial.py, Holm-adjusted together over the
     10 tests: F against E for each model, and each model and condition against always trying
     for a first down and against the coaches' real choices.

The tests were chosen after a first, unadjusted look at the scores; results/large_scores.md says so.

    python large/score_large.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))

import score_trial as st  # noqa: E402

TRIAL = STUDY / "results" / "trial_large.jsonl"
OUT_MD = STUDY / "results" / "large_scores.md"
CONDITIONS = ("none", "components")
ALWAYS = "try_for_first_down"
NAMES = {
    "anthropic/claude-opus-5.5": "Claude Opus 5.5",
    "openai/gpt-5.6-sol": "GPT-5.6 Sol",
}
SYSTEM = {"none": "E", "components": "F"}


def baselines(key):
    """Per-play win probability given up by always trying and by the coaches' real choice."""
    rule = {c: k["deficit"][ALWAYS] for c, k in key.items() if ALWAYS in k["deficit"]}
    coach = {
        c: k["deficit"][k["coach"]]
        for c, k in key.items()
        if k["coach"] in k["deficit"]
    }
    return {"always try for a first down": rule, "the coaches": coach}


def system_a(key):
    """System A: nfl4th with the rule "pick the highest win probability". It always takes the
    key's best action, so it gives up 0 points on every play by construction. Returns the mean
    given up and the share of plays where that action is trying for a first down."""
    given = [k["deficit"][k["best"]] for k in key.values()]
    tries = [k["best"] == ALWAYS for k in key.values()]
    return st.mean(given), sum(tries) / len(tries)


def share(rows, action):
    valid = [r for r in rows if r["outcome"] == "ok"]
    return sum(r["chosen"] == action for r in valid) / len(valid) if valid else None


def tests(rows, key, models):
    """The 10 paired tests, Holm-adjusted together."""
    means = st.per_case_means(rows)
    base = baselines(key)
    fam = []
    for m in models:
        t = st.paired_test(means.get((m, "components"), {}), means.get((m, "none"), {}))
        fam.append({"model": m, "left": "F", "right": "E", **t})
        for cond in CONDITIONS:
            for name, b in base.items():
                t = st.paired_test(means.get((m, cond), {}), b)
                fam.append({"model": m, "left": SYSTEM[cond], "right": name, **t})
    ok = [i for i, t in enumerate(fam) if t["p"] is not None]
    for i, p in zip(ok, st.holm([fam[i]["p"] for i in ok])):
        fam[i]["p_holm"] = p
    return fam


def report(records, key):
    rows = st.score_calls(records, key)
    models = [m for m in NAMES if any(r["model_id"] == m for r in rows)]
    by = {(r["model_id"], r["case_id"], r["condition"], r["seed"]): r for r in records}
    lines = []
    w = lines.append
    w("# Systems E and F: the large models")
    w("")
    w(
        "System E is a large model given the game situation only; system F adds the actions' "
        "success probabilities. Each model answered the 50 plays three times per condition. "
        "Neither model accepts a temperature, so each ran at its default; the output limit was "
        "16,000 tokens."
    )
    w("")
    w("## Decisions")
    w("")
    w(
        "| Model | System | Valid replies | Win probability given up | Close plays | Clear plays "
        "| Best action chosen | Tried for a first down |"
    )
    w("|---|---|---|---|---|---|---|---|")
    for m in models:
        for cond in CONDITIONS:
            mine = [r for r in rows if r["model_id"] == m and r["condition"] == cond]
            s = st.summarize(mine)
            w(
                f"| {NAMES[m]} | {SYSTEM[cond]} ({st.CONDITION_NAMES[cond]}) "
                f"| {s['valid']} of {s['calls']} | {st.f2(s['deficit'])} "
                f"| {st.f2(st.summarize(mine, 'close')['deficit'])} "
                f"| {st.f2(st.summarize(mine, 'clear')['deficit'])} "
                f"| {st.pc(s['best_share'])} | {st.pc(share(mine, ALWAYS))} |"
            )
    base = baselines(key)
    w("")
    w(
        f"For scale: always trying for a first down gives up "
        f"{st.f2(st.mean(base['always try for a first down'].values()))} points on the 50 plays, "
        f"and the coaches' real choices give up {st.f2(st.mean(base['the coaches'].values()))} "
        f"on the {len(base['the coaches'])} plays where the coach took an offered action."
    )
    a_given, a_try = system_a(key)
    w("")
    w(
        f'System A, nfl4th with the rule "pick the highest win probability", gives up '
        f"{st.f2(a_given)} points by construction: it is the reference the scores are measured "
        f"against. Its action is to try for a first down on {st.pc(a_try)} of the plays."
    )
    w("")
    w("## Cost and time")
    w("")
    w(
        "| Model | Calls | Cost in all (US dollars) | Cost per call | Output tokens per call "
        "| Seconds per call |"
    )
    w("|---|---|---|---|---|---|")
    for m in models:
        rs = [r for k, r in by.items() if k[0] == m]
        cost = sum(r.get("cost_usd") or 0 for r in rs)
        w(
            f"| {NAMES[m]} | {len(rs)} | {cost:.2f} | {cost / len(rs):.4f} "
            f"| {st.mean(r.get('output_tokens') or 0 for r in rs):.0f} "
            f"| {st.mean(r['elapsed_s'] for r in rs):.1f} |"
        )
    w("")
    w("## Tests")
    w("")
    w(
        "Difference = the left side's win probability given up minus the right side's, averaged "
        "over the plays both have; negative means the left side gives up less. The p-value is "
        "the two-sided sign-flip test; the adjusted p-value applies Holm over these 10 tests. "
        "We chose these tests after a first, unadjusted look at the scores."
    )
    w("")
    w(
        "| Model | Comparison | Plays | Difference | 95% interval | p-value | Adjusted p-value |"
    )
    w("|---|---|---|---|---|---|---|")
    for t in tests(rows, key, models):
        w(
            f"| {NAMES[t['model']]} | {t['left']} against {t['right']} | {t['n']} "
            f"| {st.f2(t['diff'])} | {st.f2(t['lo'])} to {st.f2(t['hi'])} "
            f"| {st.pv(t['p'])} | {st.pv(t.get('p_holm'))} |"
        )
    return "\n".join(lines) + "\n"


def main():
    key = st.load_key()
    OUT_MD.write_text(report(st.load_latest(TRIAL), key), encoding="utf-8")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
