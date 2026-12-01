"""The order test of the large models (27 November 2026): does the order of the actions matter?

Design: equal_weights/order_test_design.md, written before any call. Run file:
equal_weights/run_order_test_large.sh, replies in results/order_test_large/ (1,200 calls).

For each large model (Claude Opus 5.5, GPT-5.6 Sol) in each baseline (Large Models Baseline 1,
condition "none"; Large Models Baseline 2, condition "components"), the prompt listed all 300
plays' actions once in one order other than the usual one: reversed for the 148 two-action
plays, the second rotation for the 152 three-action plays, one reply each (seed 1). The shift
is, play by play, the new-order reply's win probability given up minus the mean of the play's
usual-order replies, re-averaged with equal weights for close, between and clear plays. Its 95%
range comes from 100,000 redraws of the plays, one at a time within each kind. The equivalence
test's p-value is the larger of the shares of redrawn shifts at or below -0.25 and at or above
+0.25, with the plus-one correction. One Holm family of 4. Order does not matter for a
model+baseline when its adjusted p-value is under 0.05.

The design set 0.025 for each side; on 27 November every family's bar became 0.05 (study log
entry 73). The page gives the verdict at 0.05 and says whether it holds at 0.025.

With --plays 449 it adds the 149 extra plays: their usual-order replies and their 596 new-order
calls in results/extra/order_test/ (study log entry 80).

    python equal_weights/score_order_test.py [--plays 449]
"""

import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import score_equal_weights as ew  # noqa: E402

srm, sc = ew.srm, ew.sc
ALPHA = ew.ALPHA
DESIGN_ALPHA = 0.025  # the design's bar for each side, fixed before the run
BASELINES = ew.LARGE_BASELINES
FILES = [
    "order_test_large/trial_order_test_200_reversed_large.jsonl",
    "order_test_large/trial_order_test_200_rotation2_large.jsonl",
    "order_test_large/trial_order_test_between_reordered_large.jsonl",
    "order_test_large/trial_order_test_between_rotation2_large.jsonl",
]
OUT_MD = srm.RESULTS / "order_test_large_scores.md"


def scores(n=ew.N_REDRAWS, plays=300, extra=None):
    """The rows of the page, for the 300 earlier plays or for all 449."""
    key, info, sources = ew.load(plays, extra)
    kinds_of = info[1]
    usual_rows = [
        r for cond, _ in BASELINES for r in sources[cond]["usual"] if r["condition"] == cond
    ]
    new_rows = srm.load_files(FILES, key)
    if plays == 449:
        import plays449

        new_rows += plays449.load_order_test(key, extra or plays449.EXTRA)
    outcomes = Counter(r["outcome"] for r in new_rows)
    rows = []
    for model in ew.LARGE_MODELS:
        for cond, label in BASELINES:
            mine = [r for r in usual_rows if r["model_id"] == model and r["condition"] == cond]
            usual = sc.per_play_means(mine)
            usual_choice = defaultdict(Counter)
            for r in mine:
                if r["outcome"] == "ok":
                    usual_choice[r["case_id"]][r["chosen"]] += 1
            new = {
                r["case_id"]: r
                for r in new_rows
                if r["model_id"] == model and r["condition"] == cond and r["outcome"] == "ok"
            }
            cases = sorted(set(usual) & set(new))
            if len(cases) != len(key):
                raise ValueError(
                    f"{sc.NAMES[model]}, {label}: {len(cases)} of {len(key)} plays have both a "
                    "usual-order and a new-order valid reply; the rule needs every play"
                )
            shifts = {c: new[c]["deficit_pp"] - usual[c] for c in cases}
            point, figs = ew.play_redraws(shifts, kinds_of, n)
            lo, hi = ew.percentile_range(figs)
            rows.append(
                dict(
                    model=model,
                    label=label,
                    plays=len(cases),
                    usual=ew.equal_weight_figure({c: usual[c] for c in cases}, kinds_of),
                    new=ew.equal_weight_figure({c: new[c]["deficit_pp"] for c in cases}, kinds_of),
                    point=point,
                    lo=lo,
                    hi=hi,
                    p=ew.equivalence_p(figs),
                    # A play's choice changed when the new-order reply picks an action that none
                    # of its usual-order replies picked; "split" counts plays whose usual
                    # replies disagree among themselves.
                    changed=sum(new[c]["chosen"] not in usual_choice[c] for c in cases),
                    split=sum(len(usual_choice[c]) > 1 for c in cases),
                )
            )
    for r, q in zip(rows, ew.holm(r["p"] for r in rows)):
        r["q"] = q
    return rows, len(new_rows), outcomes


def page(rows, n_records, outcomes, plays=300):
    scores_page = ew.results_path(ew.OUT_MD, plays).name
    holds = all(r["q"] < ALPHA for r in rows)
    strict = all(r["q"] < DESIGN_ALPHA for r in rows)
    out = [
        "# The order test of the large models",
        "",
        "Written by `equal_weights/score_order_test.py` (study log entry "
        f"{'73' if plays == 300 else '80'}); the method is in its docstring and the design"
        + (", fixed before any call," if plays == 300 else "")
        + " is `equal_weights/order_test_design.md`. "
        f"The new-order replies are {n_records:,} calls: "
        + ", ".join(f"{v:,} {k}" for k, v in sorted(outcomes.items()))
        + ". Each figure is the win probability given up per play, in percentage points, "
        "with equal weights for close, between and clear plays. The shift is the new order "
        "minus the usual order, play by play.",
        "",
        "| Large model and baseline | Plays | Usual order | New order | Shift (95% range) "
        "| p before Holm | Adjusted p (Holm over 4) | Order does not matter? "
        "| Plays with a new choice | Plays whose usual replies disagree |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        out.append(
            f"| {sc.NAMES[r['model']]}, {r['label']} | {r['plays']} | {r['usual']:.2f} "
            f"| {r['new']:.2f} | {r['point']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f}) "
            f"| {ew.p_text(r['p'])} | {ew.p_text(r['q'])} | {'yes' if r['q'] < ALPHA else 'no'} "
            f"| {r['changed']} | {r['split']} |"
        )
    out += [
        "",
        (
            "Order does not matter for either large model in either baseline: every adjusted "
            "p-value is under 0.05"
            if holds
            else "Order matters for at least one model+baseline: not every adjusted p-value is "
            "under 0.05"
        )
        + (
            ", and under the design's 0.025 as well."
            if strict
            else "; the verdict at the design's 0.025 differs."
        ),
        "",
        "The test changes the order once per play, so it cannot show that no order at all "
        "matters. It supports the paper's use of the large models' usual-order replies against "
        f"the small models' replies over every order (H1 in results/{scores_page}).",
    ]
    return "\n".join(out) + "\n"


def main(argv=None):
    plays = ew.plays_option(__doc__.split("\n")[0], argv)
    rows, n_records, outcomes = scores(plays=plays)
    out = ew.results_path(OUT_MD, plays)
    out.write_text(page(rows, n_records, outcomes, plays), encoding="utf-8")
    print(f"wrote {out.relative_to(ew.STUDY)}")


if __name__ == "__main__":
    main()
