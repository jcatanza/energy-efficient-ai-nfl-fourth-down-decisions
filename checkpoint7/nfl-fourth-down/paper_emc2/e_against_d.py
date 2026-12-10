"""Condition E against Condition D (the success probabilities added to the heuristic rules), ten small models, 449
plays, every play the same. Saved replies only, no model calls. The test is test() of c_and_e_against_b.py, unchanged:
paired by play, 100,000 bootstrap samples drawn within each kind of play, the same seed, two-sided p-values. Holm runs
over these ten tests as their own family, so no adjusted p-value of the other comparisons changes.

    python paper_emc2/e_against_d.py        (writes results/emc2_e_against_d_449.md)

The comparison was added on 10 December 2026, after the main analysis (study log entry 90).
"""
import sys
from pathlib import Path

PAPER = Path(__file__).resolve().parent
sys.path[:0] = [str(PAPER)]
from c_and_e_against_b import ew, test  # noqa: E402
from printed_page import Page  # noqa: E402

# The five small models that reason, as the paper's Methodology groups them; Qwen3.5-9B's run with reasoning off is not.
REASONING = {'qwen/qwen3.5-9b', 'ibm-granite/granite-4.2-8b', 'openai/gpt-oss-20b', 'google/gemma-4-26b-a4b-it',
             'nvidia/nemotron-3-nano-30b-a3b'}
assert REASONING <= set(ew.small_models()), REASONING - set(ew.small_models())

page = Page("Condition E against Condition D, 449 plays",
            "Written by `paper_emc2/e_against_d.py` (study log entry 90) from the saved replies, with no model calls; "
            "the method is in its docstring. It backs the Results sentence that compares Condition E with Condition D, "
            "a comparison added after the main analysis, with Holm over its own family of ten tests.")
rows = [(m, *test(m, 'D', 'E')) for m in ew.small_models()]
page.say("loss in D minus loss in E (positive: E gives up less); reasoning; plays, mean D, mean E")
for (m, d, lo, hi, p, n, md, me), h in zip(rows, ew.holm(r[4] for r in rows)):
    page.say(f"  {ew.sc.NAMES[m]:36s} {d:+.3f} ({lo:+.3f} to {hi:+.3f})  Holm 10: {h:.4f}{' *' if h < .05 else '  '}"
             f"  {'yes' if m in REASONING else 'no ':3s}  {n} {md:.3f} {me:.3f}")
page.write("emc2_e_against_d_449.md")
