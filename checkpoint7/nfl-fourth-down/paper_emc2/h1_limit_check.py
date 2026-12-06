"""How much does H1 depend on its limit of 0.25 points? (Lu's question of 4 December: 'why 0.25?') Saved replies only.

    python paper_emc2/h1_limit_check.py        (writes results/emc2_h1_limit_check_449.md)

For every limit from 0.05 to 1.50 points: the one-sided test of each small model against each large model in Condition B
(every play counts the same, 100,000 bootstrap samples, Holm over the 20 tests, bar 0.05). A model passes when it passes
against both large models.
"""
import sys
from pathlib import Path
import numpy as np
STUDY = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(STUDY / "equal_weights"), str(STUDY)]
import score_equal_weights as ew  # noqa: E402  (its play_redraws counts every play the same, study log entry 81)
from printed_page import Page  # noqa: E402

page = Page("How H1 depends on its limit of 0.25 points, 449 plays",
            "Written by `paper_emc2/h1_limit_check.py` (study log entry 82) from the saved replies, with no model "
            "calls; the method is in its docstring. It backs the sentence that the result is the same for any limit "
            "from 0.20 to 0.73 points: Gemma 4 26B A4B passes from 0.20, and the next model from 0.74.")
key, info, sources = ew.load(449)
values = ew.all_values(sources, info)
figs, point = {}, {}
for m in ew.small_models():
    small = values[(m, "B") if (m, "B") in values else (m, "components")][0]
    for big in ew.LARGE_MODELS:
        large = values[(big, ew.H1_LARGE_COND)][0]
        both = sorted(set(small) & set(large))
        point[m, big], figs[m, big] = ew.play_redraws({c: small[c] - large[c] for c in both}, info[1])
passing = {}
for limit in np.arange(0.05, 1.501, 0.01):
    keys = list(figs)
    q = ew.holm([((figs[k] >= limit).sum() + 1) / (len(figs[k]) + 1) for k in keys])
    ok = {k: v < 0.05 for k, v in zip(keys, q)}
    for m in ew.small_models():
        if all(ok[m, b] for b in ew.LARGE_MODELS):
            passing.setdefault(m, round(float(limit), 2))
page.say("smallest limit at which a model passes against both large models:")
for m, v in sorted(passing.items(), key=lambda t: t[1]):
    page.say(f"  {m:40s} {v:.2f}   differences " + ", ".join(f"{b.split('/')[1]} {point[m, b]:+.2f}" for b in ew.LARGE_MODELS))
page.write("emc2_h1_limit_check_449.md")
