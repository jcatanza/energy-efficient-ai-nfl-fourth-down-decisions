"""The large models' order test, measured the same way on the ten small models. Saved replies only.

For each model in Conditions A and B and on each of the 449 plays: the win probability given up by the first reply in the
other order (field goal first for a three-action play, the two actions reversed for a two-action play) minus the mean of the
usual-order replies. Every play counts the same. 'new choice' counts plays whose new-order reply picks an action that none
of the usual-order replies picked.

    python paper_emc2/order_shift_small_models.py        (writes results/emc2_order_shift_small_models_449.md)
"""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

STUDY = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(STUDY / "equal_weights"), str(STUDY)]

import plays449  # noqa: E402
import score_equal_weights as ew  # noqa: E402
import score_order_test as so  # noqa: E402
from printed_page import Page  # noqa: E402

page = Page("The large models' order test, repeated on the small models, 449 plays",
            "Written by `paper_emc2/order_shift_small_models.py` (study log entry 82) from the saved replies, with no "
            "model calls; the method is in its docstring. It backs the Methodology's sentence that the order of the "
            "listed actions can influence a small model.")
key, info, sources = ew.load(449)
n_actions, kinds = info[0], info[1]
large_new = ew.srm.load_files(so.FILES, key) + plays449.load_order_test(key, plays449.EXTRA)
page.say({c: {o: len(r) for o, r in sources[c].items()} for c in ("none", "components")})


def row(usual, new):
    """Plays, mean shift, its 95% range, the shift over every new-order reply, and the plays with a new choice."""
    u = ew.sc.per_play_means(usual)
    choice = defaultdict(set)
    for r in usual:
        if r["outcome"] == "ok":
            choice[r["case_id"]].add(r["chosen"])
    first, every = {}, defaultdict(list)
    for r in sorted(new, key=lambda r: r["seed"]):
        if r["outcome"] == "ok":
            first.setdefault(r["case_id"], r)
            every[r["case_id"]].append(r["deficit_pp"])
    cs = sorted(set(u) & set(first))
    d = np.array([first[c]["deficit_pp"] - u[c] for c in cs])
    dm = np.array([np.mean(every[c]) - u[c] for c in cs])
    rng = np.random.default_rng(1)
    f = np.zeros(20000)
    for k in ew.KINDS:
        v = np.array([x for x, c in zip(d, cs) if kinds[c] == k])
        f += v[rng.integers(0, len(v), (20000, len(v)))].sum(1) / len(cs)
    new_choice = sum(first[c]["chosen"] not in choice[c] for c in cs)
    return len(cs), d.mean(), *np.quantile(f, [0.025, 0.975]), dm.mean(), new_choice


def of(rows, model, cond):
    return [r for r in rows if r["model_id"] == model and r["condition"] == cond]


for cond, lab in (("none", "A"), ("components", "B")):
    for m in list(ew.LARGE_MODELS) + ew.small_models():
        usual = of(sources[cond]["usual"], m, cond)
        if m in ew.LARGE_MODELS:
            new = of(large_new, m, cond)
        else:
            new = [r for r in of(sources[cond]["reversed"], m, cond) if n_actions[r["case_id"]] == 2] + [
                r for r in of(sources[cond]["rotation 2"], m, cond) if n_actions[r["case_id"]] == 3
            ]
        n, d, lo, hi, dm, ch = row(usual, new)
        page.say(f"{lab} {ew.sc.NAMES.get(m, m):38s} plays {n}  shift {d:+.3f} ({lo:+.3f} to {hi:+.3f})  "
                 f"all replies {dm:+.3f}  new choice {ch} ({100 * ch / n:.0f}%)")
page.write("emc2_order_shift_small_models_449.md")
