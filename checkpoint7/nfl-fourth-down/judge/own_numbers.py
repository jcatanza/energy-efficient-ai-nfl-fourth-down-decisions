"""Do the figures a reason cites favor the action it chose?

This check runs on the condition "Game situation plus actions' win probabilities", where the
prompt prints one win probability per action, such as "- field_goal: 56.9%". It makes no model
call. It reads each percentage in the reason and looks it up among the figures the prompt
printed; a match names the action the figure belongs to. Looking the value up avoids parsing
which words a number belongs to.

A percentage matches an action when it equals that action's printed figure, or equals the figure
rounded to a whole number when the reason gives a whole number. A percentage that matches two
actions, or none, is ignored. Rounding only, not cutting off the decimal: on the trial's replies,
also accepting cut-off figures changed one result (play c46), and there rounding read it right.

Each reply gets one result:

    cited figures favor choice    the reason cites the chosen action's figure and at least one
                                  other, and no other cited figure is higher
    cited figures favor another   the reason cites the chosen action's figure and a higher figure
                                  of another action
    not comparable                the reason does not cite both the chosen action's figure and
                                  another's

The figures are read as the prompt defined them. So a reason lands in "cited figures favor another"
in two ways: it contradicts itself ("39.7% by converting, higher than the 59.7% ... field goal"),
or it gives a figure to the wrong action ("52.9% vs. 52.7% by converting", where the prompt gave
52.9% to the punt). Either way, the evidence it cites, read correctly, favors another action.

Known limit: in the condition with actions' success probabilities, the two figures (chance of
making the first down, chance the field goal is good) measure different things, so a higher
figure does not favor its action. That condition is not checked.
"""

import re

CONDITION = "full"
RESULTS = (
    "cited figures favor choice",
    "cited figures favor another",
    "not comparable",
)
FIGURE_RE = re.compile(
    r"^- (try_for_first_down|field_goal|punt): (\d+(?:\.\d+)?)%$", re.M
)
PERCENT_RE = re.compile(r"(?<![\d.])(\d+(?:\.\d+)?)\s?%")


def printed_figures(prompt):
    """action -> the win probability the prompt printed, as text with one decimal."""
    figs = dict(FIGURE_RE.findall(prompt))
    if not figs:
        raise ValueError("the prompt prints no win probability per action")
    return figs


def cited_actions(reason, figures):
    """action -> the figure (float) the reason cites for it, from the lookup described above."""
    cited = {}
    for num in PERCENT_RE.findall(reason):
        hits = [
            a
            for a, f in figures.items()
            if num == f or ("." not in num and int(num) == int(float(f) + 0.5))
        ]
        if len(hits) == 1:
            cited[hits[0]] = float(figures[hits[0]])
    return cited


def result_of(reason, chosen, prompt):
    cited = cited_actions(reason, printed_figures(prompt))
    if chosen not in cited or len(cited) < 2:
        return "not comparable"
    mine = cited[chosen]
    if any(v > mine for v in cited.values()):
        return "cited figures favor another"
    return "cited figures favor choice"
