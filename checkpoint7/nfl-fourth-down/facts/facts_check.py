"""Are the facts a reason states about the play true?

Each prompt gave the model five facts about the play, in fixed forms:

    - Quarter: 1
    - Time left in the quarter: 6:13
    - Down and distance: 4th and 9
    - Field position: opponent's 28-yard line      (or "own 14-yard line", "50-yard line")
    - Score: your team trails by 7 points           (or "leads by", or "tied")

This module finds statements of those five kinds in a reason and compares each with the prompt.
It makes no model call. Any down other than fourth ("we're 3rd and 1") is wrong, because every
play is a fourth down. A score with a size but no direction ("the score is only by 3 points") is
compared by its size alone, as is "6 points separating the teams". "The 2 points required to tie the
game" says the team trails by 2. For example, "Since we're down 14 points and we're on the opponent's
43-yard line" states two facts, and both contradict the play above.

What it skips, on purpose:
  - facts inside a future or conditional clause ("would put us on the opponent's 6-yard line",
    "to tie the game"), because they describe a later moment, not the play;
  - a down other than fourth inside a future or past clause ("set up a 2nd and 5", "we've already
    had a third-and-1");
  - point values that are not the score ("a field goal gives us 3 points"): a score statement
    needs a direction word (trail, lead, down, up, ahead, behind, deficit, tied) next to it.

A clause is a stretch of the reason between , ; : . ! ? or a dash. A fact is skipped when its clause
holds a future, conditional or target word before it ("would", "after", "get the ball", "into").
A fourth down is never skipped: "converting the 4th and 9" names the current play.

"Their own N-yard line" takes its side from the clause's subject. "The team is on their own 37"
means our own 37. "The opponent is on their own 42" means the opponent's 42. The clause counts as
being about the opponent when a word such as "opponent", "opposing", "defense" or "them" comes
before the phrase.
"""

import re

KINDS = ("score", "field position", "down and distance", "quarter", "time")

FUTURE = re.compile(
    r"\b(would|will|could|might|may|if|after|once|until|to tie|to take|to get|to set|set up|"
    r"sets up|setting up|potential(?:ly)?|next|then|gain(?:ing|s)?|convert(?:ing|s)?|"
    r"pin(?:ning|s)?|give(?:s|ing)?|put(?:s|ting)?|leave(?:s)?|leaving|need(?:s)? to|"
    r"tr(?:y|ying) to|get(?:ting)? the ball|reach(?:ing)?|move(?:s)?|moving|toward(?:s)?|into|"
    r"cut(?:s|ting)?)\b",
    re.I,
)
PAST = re.compile(
    r"\b(?:had|was|were|already|earlier|previous(?:ly)?|struggl\w*|shown)\b", re.I
)
OPPONENT = re.compile(r"\b(?:opponents?|opposing|defen[cs]e|them)\b", re.I)
CLAUSE_SPLIT = re.compile(r"[,;:.!?]|\s[-–—]\s|—")

WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "inches": 1,
}  # fmt: skip
ORDINAL = {
    "1st": 1, "first": 1, "2nd": 2, "second": 2, "3rd": 3, "third": 3, "4th": 4, "fourth": 4,
    "final": 4,
}  # fmt: skip

TRUTH_RE = {
    "quarter": re.compile(r"^- Quarter: (\d)$", re.M),
    "time": re.compile(r"^- Time left in the quarter: (\d{1,2}:\d{2})$", re.M),
    "down and distance": re.compile(r"^- Down and distance: 4th and (\d+)$", re.M),
    "field position": re.compile(r"^- Field position: (.+)$", re.M),
    "score": re.compile(r"^- Score: (.+)$", re.M),
}


# ---------------------------------------------------------------- the play's true facts


def play_facts(prompt):
    """The five facts the prompt printed, as comparable values.

    score: ("trail", n), ("lead", n) or ("tied", 0)
    field position: ("opp", yards), ("own", yards) or ("mid", 50)
    """
    found = {k: rx.search(prompt) for k, rx in TRUTH_RE.items()}
    missing = [k for k, m in found.items() if m is None]
    if missing:
        raise ValueError(f"the prompt does not state: {missing}")
    field = found["field position"].group(1)
    if field == "50-yard line":
        fp = ("mid", 50)
    else:
        m = re.fullmatch(r"(opponent's|own) (\d+)-yard line", field)
        if not m:
            raise ValueError(f"unexpected field position {field!r}")
        fp = ("opp" if m.group(1) == "opponent's" else "own", int(m.group(2)))
    score = found["score"].group(1)
    if score == "tied":
        sc = ("tied", 0)
    else:
        m = re.fullmatch(r"your team (leads|trails) by (\d+) points?", score)
        if not m:
            raise ValueError(f"unexpected score {score!r}")
        sc = ("lead" if m.group(1) == "leads" else "trail", int(m.group(2)))
    return {
        "quarter": int(found["quarter"].group(1)),
        "time": found["time"].group(1),
        "down and distance": int(found["down and distance"].group(1)),
        "field position": fp,
        "score": sc,
    }


def describe(kind, value):
    """A value in plain words, for the report and the labeling page."""
    if kind == "score":
        d, n = value
        if d == "any":
            return f"{n} points apart (direction not stated)"
        return (
            "tied" if d == "tied" else f"{'leads' if d == 'lead' else 'trails'} by {n}"
        )
    if kind == "field position":
        side, y = value
        return {"opp": f"opponent's {y}", "own": f"own {y}", "mid": "midfield"}.get(
            side, f"{y}-yard line (side not stated)"
        )
    if kind == "down and distance":
        return value[1] if isinstance(value, tuple) else f"4th and {value}"
    if kind == "quarter":
        return f"quarter {value}"
    return str(value)


# ---------------------------------------------------------------- finding stated facts

_N = r"(\d{1,2}|" + "|".join(WORDS) + r")"
PATTERNS = [
    # score, with a direction word
    ("score", "trail", re.compile(r"\b(?:trail(?:s|ing)?|down|behind)\s+by\s+" + _N + r"\b", re.I)),
    ("score", "trail", re.compile(r"\b(?:trail(?:s|ing)?|down|behind)\s+" + _N + r"\s*(?:points?|pts)\b", re.I)),
    ("score", "lead", re.compile(r"\b(?:lead(?:s|ing)?|up|ahead)\s+by\s+" + _N + r"\b", re.I)),
    ("score", "lead", re.compile(r"\b(?:lead(?:s|ing)?|up|ahead)\s+" + _N + r"\s*(?:points?|pts)\b", re.I)),
    ("score", "lead", re.compile(r"\b" + _N + r"[- ]point\s+lead\b", re.I)),
    ("score", "trail", re.compile(r"\b" + _N + r"[- ]point\s+(?:deficit|hole)\b", re.I)),
    ("score", "lead", re.compile(r"\blead\s+of\s+" + _N + r"\b", re.I)),
    ("score", "trail", re.compile(r"\bdeficit\s+of\s+" + _N + r"\b", re.I)),
    ("score", "any", re.compile(r"\b(?:score|game)\s+is\s+(?:only\s+|just\s+)?(?:by\s+)?" + _N + r"\s*(?:points?|pts)\b", re.I)),
    # "the 2 points required to tie the game" says the team trails by 2
    ("score", "trail", re.compile(r"\b" + _N + r"\s*(?:points?|pts)\s+(?:required|needed|necessary)\s+to\s+tie\b", re.I)),
    # "only 6 points separating the teams" gives the size but not the direction
    ("score", "any", re.compile(r"\b" + _N + r"\s*(?:points?|pts)\s+separating\b", re.I)),
    ("score", "any", re.compile(r"\bseparated\s+by\s+(?:only\s+|just\s+)?" + _N + r"\s*(?:points?|pts)\b", re.I)),
    ("score", "tied", re.compile(r"\b(?:tied(?:\s+(?:game|score))?|tie\s+game|score\s+is\s+(?:tied|even))\b", re.I)),
    # field position
    ("field position", "their own", re.compile(r"\btheir\s+own\s+(\d{1,2})[- ]?yard[- ]line\b", re.I)),
    ("field position", "opp", re.compile(r"\b(?:(?:opponent'?s?|opposing\s+team'?s|their)(?:\s+own)?)\s+(\d{1,2})[- ]?yard[- ]line\b", re.I)),
    ("field position", "own", re.compile(r"\b(?:own|our)\s+(\d{1,2})[- ]?yard[- ]line\b", re.I)),
    ("field position", "any", re.compile(r"(?<!opponent's )(?<!opponents )(?<!opponent )(?<!own )(?<!our )(?<!their )\bthe\s+(\d{1,2})[- ]yard[- ]line\b", re.I)),
    ("field position", "mid", re.compile(r"\bmidfield\b", re.I)),
    # down and distance
    ("down and distance", "other down", re.compile(r"\b(?:2nd|3rd|second|third)[- ]+and[- ]+(\d{1,2}|" + "|".join(WORDS) + r"|goal)\b", re.I)),
    ("down and distance", None, re.compile(r"\b(?:4th|fourth)[- ]+and[- ]+(\d{1,2}|" + "|".join(WORDS) + r"|goal)\b", re.I)),
    # quarter
    ("quarter", None, re.compile(r"\b(1st|2nd|3rd|4th|first|second|third|fourth|final)\s+quarter\b", re.I)),
    # time
    ("time", None, re.compile(r"(?<![\d.:])(\d{1,2}:\d{2})(?![\d:])")),
]  # fmt: skip


def _num(text):
    t = text.lower()
    return WORDS[t] if t in WORDS else int(t)


def _clause_before(reason, start):
    """The text of the match's clause that comes before the match."""
    head = reason[:start]
    parts = CLAUSE_SPLIT.split(head)
    return parts[-1] if parts else head


def stated_facts(reason, truth):
    """Every fact the reason states about the play: a list of dicts with kind, the text, the
    stated value, the play's value and whether they match. Overlapping matches count once."""
    out, taken = [], []
    for kind, how, rx in PATTERNS:
        for m in rx.finditer(reason):
            if any(m.start() < e and s < m.end() for s, e in taken):
                continue
            # A fourth down is exempt: "converting the 4th and 9" names the current play.
            if (kind != "down and distance" or how == "other down") and FUTURE.search(
                _clause_before(reason, m.start())
            ):
                continue
            # Another down in a clause about the past ("we've already had a third-and-1") or the
            # team's record ("struggling on 3rd and long") is not the current play. Other kinds
            # are not skipped: "the team was trailing by 10" describes the play.
            if how == "other down" and PAST.search(_clause_before(reason, m.start())):
                continue
            if (
                kind == "score"
                and how == "tied"
                and re.search(r"\bto\s*$", reason[: m.start()])
            ):
                continue
            value = _value(kind, how, m, truth)
            if value is None:
                continue
            taken.append((m.start(), m.end()))
            out.append(
                {
                    "kind": kind,
                    "text": m.group(0),
                    "stated": value,
                    "play": truth[kind],
                    "match": _matches(kind, value, truth[kind]),
                    "start": m.start(),
                }
            )
    return sorted(out, key=lambda f: f["start"])


def _value(kind, how, m, truth):
    if kind == "score":
        return ("tied", 0) if how == "tied" else (how, _num(m.group(1)))
    if kind == "field position":
        if how == "mid":
            return ("mid", 50)
        y = int(m.group(1))
        if not 1 <= y <= 50:
            return None
        if how == "their own":
            how = (
                "opp" if OPPONENT.search(_clause_before(m.string, m.start())) else "own"
            )
        return ("mid", 50) if y == 50 else (how, y)
    if kind == "down and distance":
        g = m.group(1).lower()
        if how == "other down":
            # The play is always a fourth down, so any other down is wrong.
            return ("other down", m.group(0))
        if g == "goal":
            side, y = truth["field position"]
            return y if side == "opp" else None
        return _num(g)
    if kind == "quarter":
        return ORDINAL[m.group(1).lower()]
    return m.group(1)


def _matches(kind, stated, play):
    if kind in ("field position", "score") and stated[0] == "any":
        return stated[1] == play[1]
    if kind == "score" and stated[0] == "tied":
        return play[0] == "tied"
    return stated == play


def check_reason(reason, prompt):
    """(facts, n_wrong) for one reason."""
    facts = stated_facts(reason, play_facts(prompt))
    return facts, sum(not f["match"] for f in facts)
