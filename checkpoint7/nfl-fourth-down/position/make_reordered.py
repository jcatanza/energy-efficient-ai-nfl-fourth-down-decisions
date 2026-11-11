"""Write the 200 cases with the actions in reverse order, for the position test of system D.

In every prompt of cases_200/, trying for a first down is listed first. In system D the small
non-reasoning models miss nfl4th's best action on 1,844 of 4,158 valid replies, and 1,705 of
those misses try for a first down. The lean may be toward trying for a first down, or toward
whichever action comes first. This script writes a copy of the cases with the order reversed,
so trying for a first down comes last:

    two actions     field_goal, try_for_first_down
    three actions   punt, field_goal, try_for_first_down

It reverses all three places a prompt lists the actions: the list of actions, the win
probabilities (system D) and the reply format. Nothing else changes. A check confirms that
each new prompt holds exactly the lines of the old one, apart from the reply-format line.

    python position/make_reordered.py      # writes position/cases_reordered.json
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))

import run_trial as rt  # noqa: E402

SOURCE = STUDY / "cases_200" / "cases.json"
OUT = HERE / "cases_reordered.json"


def reply_part(actions):
    return " | ".join(f'"{a}"' for a in actions)


def reorder_prompt(prompt, actions, new_order):
    """The prompt with each block of action lines, and the reply format, in new_order."""
    lines = prompt.split("\n")
    prefixes = {a: f"- {a}: " for a in actions}
    i = 0
    while i < len(lines):
        if any(lines[i].startswith(p) for p in prefixes.values()):
            j = i
            while j < len(lines) and any(
                lines[j].startswith(p) for p in prefixes.values()
            ):
                j += 1
            block = lines[i:j]
            by_action = {
                a: line
                for a in actions
                for line in block
                if line.startswith(prefixes[a])
            }
            if len(block) != len(actions) or len(by_action) != len(actions):
                raise ValueError(
                    f"an action block does not list each action once: {block}"
                )
            lines[i:j] = [by_action[a] for a in new_order]
            i = j
        else:
            i += 1
    text = "\n".join(lines)
    old, new = reply_part(actions), reply_part(new_order)
    if text.count(old) != 1:
        raise ValueError("the reply format does not list the actions exactly once")
    return text.replace(old, new)


def same_lines_but_reply(old, new):
    """True when the two prompts hold the same lines, ignoring the reply-format line."""

    def body(text):
        return sorted(
            line for line in text.split("\n") if '"recommended_action"' not in line
        )

    return body(old) == body(new)


def reordered_cases(cases):
    out = []
    for c in cases:
        new_order = list(reversed(c["actions"]))
        prompts = {}
        for cond, p in c["prompts"].items():
            q = reorder_prompt(p, c["actions"], new_order)
            if not same_lines_but_reply(p, q) or q == p:
                raise ValueError(
                    f"{c['case_id']} {cond}: the reordering changed more than the order"
                )
            prompts[cond] = q
        out.append({"case_id": c["case_id"], "actions": new_order, "prompts": prompts})
    return out


def main():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    cases = reordered_cases(rt.load_cases(SOURCE))
    out = {k: v for k, v in data.items() if k != "cases"}
    out["note"] = (
        "cases_200 with the actions in reverse order; written by position/make_reordered.py"
    )
    out["cases"] = cases
    OUT.write_text(
        json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"wrote {len(cases)} cases to {OUT}")


if __name__ == "__main__":
    main()
