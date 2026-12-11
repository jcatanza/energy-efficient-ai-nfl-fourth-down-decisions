"""Two counts that the EMC2 paper states, rebuilt from two committed files, with no model calls.

1. The Abstract: against Condition A, the prompt additions of Conditions B to E significantly improve the ten small
   models in 30 of 40 comparisons and worsen them in two. The 40 comparisons are those of Figure 2, in
   results/emc2_figure2_data_449.csv (step 14 of the README): Lu Zhu's method, paired by play, with every play
   counting the same, and Holm over all 40. A comparison counts as better or worse when its Holm-adjusted p-value is
   under 0.05, by the sign of its mean difference; the program checks the first against the file's column
   significant_holm_0_05 and the second against its treatment and baseline means. Until 11 December 2026 it read Lu Zhu's own table, which counts each kind of play one
   third; the counts are the same (study log entry 93).
2. The Results: no model/condition configuration gives up no more than Gemma 4 26B A4B in Condition C and also costs
   no more, or also uses no more estimated energy; only Claude Opus 5.5 gives up less, at 26 to 31 times the cost.
   The 54 configurations are those of Figure 3, in results/emc2_figure3_data_449.csv (step 6 of the README). Energy is
   an estimated range, so a configuration counts as using no more energy whenever its low estimate is at or below
   Gemma 4's high one; that makes the check harder to pass, not easier.

    python paper_emc2/paper_counts.py        (writes results/emc2_paper_counts_449.md)

Added on 10 December 2026 (study log entry 91); reads Figure 2's table since 11 December 2026 (entry 93).
"""
import csv
import sys
from pathlib import Path

PAPER = Path(__file__).resolve().parent
STUDY = PAPER.parent
ROOT = STUDY.parent.parent
sys.path[:0] = [str(STUDY / 'equal_weights'), str(STUDY), str(PAPER)]
import score_equal_weights as ew  # noqa: E402
from printed_page import Page  # noqa: E402

FIGURE2 = STUDY / 'results' / 'emc2_figure2_data_449.csv'
FIGURE3 = STUDY / 'results' / 'emc2_figure3_data_449.csv'
NAME = 'emc2_paper_counts_449.md'
CONDITIONS = 'BCDE'
WORDS = {0: 'none', 1: 'one', 2: 'two', 3: 'three'}  # how the paper writes small counts


def comparisons(path=FIGURE2):
    """(condition, model id, mean difference in points, Holm-adjusted p) of each comparison with Condition A."""
    with open(path, encoding='utf-8-sig', newline='') as f:
        rows = [r for r in csv.DictReader(f) if r['comparison'].endswith('-A')]
    out = []
    for r in rows:
        p = float(r['p_value_holm'])
        assert (p < 0.05) == (r['significant_holm_0_05'] == 'True'), r['model_id'] + ' ' + r['comparison']
        d = float(r['mean_difference_pp'])  # the treatment's loss minus Condition A's
        means = float(r['treatment_mean_loss_pp']) - float(r['baseline_mean_loss_pp'])
        assert d != 0 and abs(d - means) < 1e-9, r['model_id'] + ' ' + r['comparison']  # the sign, from the means
        out.append((r['comparison'][0], r['model_id'], d, p))
    assert len(out) == 40 and {c for c, *_ in out} == set(CONDITIONS), len(out)
    return out


def configurations(path=FIGURE3):
    with open(path, encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 54, len(rows)
    return rows


def build():
    rows, configs = comparisons(), configurations()
    g = next(r for r in configs if r['model'] == 'Gemma 4 26B A4B' and r['condition'] == 'C')
    loss, cost, low, high = (float(g[k]) for k in ('loss', 'cost_usd_per_1000', 'wh_per_1000_low', 'wh_per_1000_high'))
    others = [r for r in configs if r is not g]
    less = [r for r in others if float(r['loss']) < loss]
    ratios = [float(r['cost_usd_per_1000']) / cost for r in less]
    (only,) = {r['model'] for r in less}  # the note names one model; it stops here if more give up less
    better = sum(1 for _, _, d, p in rows if p < 0.05 and d < 0)
    worse = sum(1 for _, _, d, p in rows if p < 0.05 and d > 0)
    page = Page('Two counts in the paper, 449 plays',
                f'Written by `paper_emc2/paper_counts.py` (study log entries 91 and 93) from two committed files, '
                f'with no model calls; the method is in its docstring. It backs two statements of the paper. The Abstract counts '
                f'{better} of the {len(rows)} comparisons with Condition A as better and {WORDS.get(worse, worse)} as '
                f'worse. The Results say that only {only} '
                f'gives up less than Gemma 4 26B A4B in Condition C, at {min(ratios):.0f} to {max(ratios):.0f} times the '
                f'cost.')

    page.say('1. Conditions B to E against Condition A, ten small models, Holm over 40 at 0.05 (Figure 2, every play '
             'the same)')
    page.say('  condition  better  worse  no clear change')
    total = [0, 0, 0]
    for c in CONDITIONS:
        better = sum(1 for k, _, d, p in rows if k == c and p < 0.05 and d < 0)
        worse = sum(1 for k, _, d, p in rows if k == c and p < 0.05 and d > 0)
        none = sum(1 for k, *_ in rows if k == c) - better - worse
        total = [a + b for a, b in zip(total, (better, worse, none))]
        page.say(f'  {c:9s}  {better:6d}  {worse:5d}  {none:15d}')
    page.say(f'  {"all":9s}  {total[0]:6d}  {total[1]:5d}  {total[2]:15d}')
    for k, m, d, p in rows:
        if p < 0.05 and d > 0:
            page.say(f'  worse: {ew.sc.NAMES[m]} in Condition {k}, {d:+.3f} points per play (adjusted p {p:.4f})')

    page.say()
    page.say(f'2. Gemma 4 26B A4B in Condition C against the other {len(others)} configurations of Figure 3')
    page.say(f'  Gemma 4 26B A4B in Condition C: {loss:.3f} points per play; per 1,000 calls {cost:.3f} USD '
             f'and {low:.1f} to {high:.1f} Wh')
    for r, ratio in zip(less, ratios):
        page.say(f'  gives up less: {r["model"]} in Condition {r["condition"]}, {float(r["loss"]):.3f} points; '
                 f'{float(r["cost_usd_per_1000"]):.3f} USD ({ratio:.2f} times), '
                 f'{float(r["wh_per_1000_low"]):.1f} to {float(r["wh_per_1000_high"]):.1f} Wh')
    no_more = [r for r in others if float(r['loss']) <= loss]
    cheaper = [f'{r["model"]} in Condition {r["condition"]}' for r in no_more if float(r['cost_usd_per_1000']) <= cost]
    leaner = [f'{r["model"]} in Condition {r["condition"]}' for r in no_more if float(r['wh_per_1000_low']) <= high]
    page.say(f'  gives up no more and costs no more: {", ".join(cheaper) or "none"}')
    page.say(f'  gives up no more and uses no more energy (low estimate at or below {high:.1f} Wh): '
             f'{", ".join(leaner) or "none"}')
    return page


if __name__ == '__main__':
    build().write(NAME)
