"""Write the 200 cases with the actions in reverse order, for the position tests of systems B to D.

In every prompt of cases_200/, trying for a first down is listed first. In system D the small
non-reasoning models miss nfl4th's best action on 1,844 of 4,158 valid replies, and 1,705 of
those misses try for a first down. The lean may be toward trying for a first down, or toward
whichever action comes first. This script writes a copy of the cases with the order reversed,
so trying for a first down comes last:

    two actions     field_goal, try_for_first_down
    three actions   punt, field_goal, try_for_first_down

It reverses all three places a prompt lists the actions: the list of actions, the win
probabilities (system D) and the reply format. In system C it also puts the two success
probabilities, which name an event rather than an action, in the new order of their actions,
so the field goal's chance comes before the first down's. Nothing else changes. A check
confirms that each new prompt holds exactly the lines of the old one, apart from the
reply-format line. The system B and D prompts are the same as before this step was added, so
the system D test of 11 November 2026 still runs on this file's prompts.

    python position/make_reordered.py      # writes position/cases_reordered.json and
                                           # the two rotation files below

For figures balanced for order (study log entry 23), the 102 three-action plays also need the
two rotations of the usual order in which each action comes first once:

    rotation 2      field_goal, punt, try_for_first_down    (position/cases_rotation2.json)
    rotation 3      punt, try_for_first_down, field_goal    (position/cases_rotation3.json)

Each rotation file holds only the three-action plays, reordered by the same function.

System G's "risk" prompts are not reordered here: this script reorders the prompts of systems B
to D only. system_g/build_g_inputs.py builds each file's "risk" prompt from its system C prompt,
so run it after this script.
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
USUAL_THREE = ["try_for_first_down", "field_goal", "punt"]
ROTATIONS = {2: HERE / "cases_rotation2.json", 3: HERE / "cases_rotation3.json"}


ESTIMATES = {
    "try_for_first_down": "- Chance of making the first down: ",
    "field_goal": "- Chance the field goal is good: ",
}


def reply_part(actions):
    return " | ".join(f'"{a}"' for a in actions)


def reorder_estimates(lines, new_order):
    """The lines with system C's block of success probabilities in the new order of their actions."""
    lines = list(lines)
    idx = [
        i
        for i, line in enumerate(lines)
        if any(line.startswith(p) for p in ESTIMATES.values())
    ]
    if not idx:
        return lines
    if idx != list(range(idx[0], idx[0] + len(idx))):
        raise ValueError("the success probabilities are not one block")
    by_action = {
        a: lines[i] for a, p in ESTIMATES.items() for i in idx if lines[i].startswith(p)
    }
    if len(by_action) != len(idx):
        raise ValueError("a success probability appears more than once")
    order = [a for a in new_order if a in by_action]
    if len(order) != len(by_action):
        raise ValueError(
            "a success probability names an action the play does not offer"
        )
    lines[idx[0] : idx[-1] + 1] = [by_action[a] for a in order]
    return lines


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
    text = "\n".join(reorder_estimates(lines, new_order))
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


def rotation(actions, number):
    """Rotation 1 is the usual order; rotation k starts with the action listed k-th."""
    if list(actions) != USUAL_THREE:
        raise ValueError(f"not a three-action play in the usual order: {actions}")
    k = number - 1
    return list(actions[k:]) + list(actions[:k])


def reordered_cases(cases, order_of=lambda actions: list(reversed(actions))):
    out = []
    for c in cases:
        new_order = order_of(c["actions"])
        prompts = {}
        for cond, p in c["prompts"].items():
            if cond not in rt.CONDITIONS:
                continue
            q = reorder_prompt(p, c["actions"], new_order)
            if not same_lines_but_reply(p, q) or q == p:
                raise ValueError(
                    f"{c['case_id']} {cond}: the reordering changed more than the order"
                )
            prompts[cond] = q
        out.append({"case_id": c["case_id"], "actions": new_order, "prompts": prompts})
    return out


def rotated_cases(cases, number):
    """The three-action plays with their actions in the given rotation."""
    three = [c for c in cases if len(c["actions"]) == 3]
    return reordered_cases(three, lambda actions: rotation(actions, number))


def write_cases(data, cases, path, note):
    out = {k: v for k, v in data.items() if k != "cases"}
    out["note"] = note
    out["cases"] = cases
    path.write_text(
        json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"wrote {len(cases)} cases to {path}")


def main(argv=None):
    import argparse

    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument(
        "--source",
        default=str(SOURCE),
        help="the cases.json to reorder (default: cases_200/cases.json)",
    )
    ap.add_argument(
        "--out-dir",
        help="write the three files here instead of position/ (used for cases_between/)",
    )
    ap.add_argument(
        "--reverse-two-action-only",
        action="store_true",
        help="put only the two-action plays in the reversed file: for figures balanced for "
        "order, a three-action play needs its rotations, not its reverse",
    )
    args = ap.parse_args(argv)
    src = Path(args.source)
    # The files in position/ belong to the 200 plays: only the default run may write them.
    if not args.out_dir and (
        src.resolve() != SOURCE.resolve() or args.reverse_two_action_only
    ):
        ap.error(
            "--source and --reverse-two-action-only need --out-dir, so that the 200 plays' "
            "files in position/ are not overwritten"
        )
    name = src.parent.name
    out_dir = Path(args.out_dir) if args.out_dir else None
    out = out_dir / OUT.name if out_dir else OUT
    rotations = (
        {n: out_dir / p.name for n, p in ROTATIONS.items()} if out_dir else ROTATIONS
    )
    data = json.loads(src.read_text(encoding="utf-8"))
    source = rt.load_cases(src)
    to_reverse = source
    reversed_note = f"{name} with the actions in reverse order"
    if args.reverse_two_action_only:
        to_reverse = [c for c in source if len(c["actions"]) == 2]
        reversed_note = (
            f"the two-action plays of {name} with the actions in reverse order"
        )
    write_cases(
        data,
        reordered_cases(to_reverse),
        out,
        f"{reversed_note}; written by position/make_reordered.py",
    )
    for number, path in rotations.items():
        write_cases(
            data,
            rotated_cases(source, number),
            path,
            f"the three-action plays of {name} in rotation {number}; written by "
            "position/make_reordered.py",
        )


if __name__ == "__main__":
    main()
