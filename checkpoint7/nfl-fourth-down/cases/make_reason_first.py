"""Write cases_reason_first.json: the same cases and prompts, with the reason asked for first.

The trial's prompts end with the reply form

    {"recommended_action": "try_for_first_down" | "field_goal", "rationale": "at most three sentences"}

so a model writes its action before its reason, and the reason can only justify a choice already
made. This script swaps the two fields and changes nothing else:

    {"rationale": "at most three sentences", "recommended_action": "try_for_first_down" | "field_goal"}

Every prompt must hold the old form exactly once, or the script stops. The runner reads the new
file with --cases; the runner's reply check does not depend on the field order.

    python cases/make_reason_first.py
"""

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "cases.json"
TARGET = HERE / "cases_reason_first.json"

FORM_RE = re.compile(
    r'\{"recommended_action": ((?:"[a-z_]+"(?: \| )?)+), "rationale": "at most three sentences"\}'
)


def reason_first(prompt):
    """The prompt with the rationale field placed before the action field."""
    found = FORM_RE.findall(prompt)
    if len(found) != 1:
        raise ValueError(f"expected one reply form in the prompt, found {len(found)}")
    return FORM_RE.sub(
        lambda m: (
            '{"rationale": "at most three sentences", "recommended_action": '
            + m.group(1)
            + "}"
        ),
        prompt,
    )


def build(source=SOURCE):
    data = json.loads(Path(source).read_text(encoding="utf-8"))
    for case in data["cases"]:
        case["prompts"] = {k: reason_first(p) for k, p in case["prompts"].items()}
    data["provenance"] = dict(
        data.get("provenance") or {},
        reason_first=(
            "Built from cases.json by cases/make_reason_first.py: the reply form asks for "
            "the rationale before the recommended action. Nothing else differs."
        ),
    )
    return data


def main():
    data = build()
    TARGET.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"wrote {TARGET} ({len(data['cases'])} cases)")


if __name__ == "__main__":
    main()
