# Facts check: are the facts a reason states about the play true?

Each prompt gave the model five facts about the play: the quarter, the time left in the quarter,
the down and distance, the field position and the score. This folder checks whether the facts a
model's reason states about the play agree with the prompt. A program does the check, with no
model call, on every valid reply in all three conditions.

Take a play on the opponent's 28-yard line, 4th and 9, with the team trailing by 7. The reason
"Since we're down 14 points and we're on the opponent's 43-yard line" states two facts, and both
are wrong. The reason "We trail by 7 on 4th and 9" states two facts, and both are right.

## What the program counts

1. **A fact** is a statement of one of the five kinds that gives a value: a number ("own 24-yard
   line", "down by 7", "4th and 9", "6:13", "3rd quarter") or a named value ("tied",
   "midfield"). A fact can be true or false.
2. **A wrong fact** is one whose value differs from the prompt. Every play is a fourth down, so
   any other down ("we're 3rd and 1") is wrong.
3. **A score needs a direction word** (trail, lead, down, up, ahead, behind, deficit, tied), so
   "a field goal is worth 3 points" is not a score. "The score is only by 3 points" and "6 points
   separating the teams" have a size but no direction, and the program compares the size alone.
   "The 2 points required to tie the game" says the team trails by 2.
4. **"Their own N-yard line"** takes its side from the clause's subject. "The team is on their
   own 37" means the team's own 37. "The opponent is on their own 42" means the opponent's 42.
5. **Statements about a later moment are skipped.** "A field goal gives us a 3-point lead" in a
   tied game is a true prediction, not a wrong score. A fact is skipped when its clause holds a
   future, conditional or target word before it ("would", "if", "to tie", "set up", "into").
   A fourth down is never skipped, because "converting the 4th and 9" names the current play.

## What it cannot check

1. **Implied facts.** "Converting now could lead to a touchdown and potentially tie the game",
   when the team trails by 10, implies a wrong score without stating one.
2. **Descriptions without a value.** "A short field" on the opponent's 49-yard line is false,
   but it gives no yard line to compare.
3. **Past plays, partly.** A down other than fourth in a past clause is skipped ("we've already
   had a third-and-1"), but a yard line in the same clause is still checked. Skipping every kind
   in past clauses dropped 12 true facts about the current play ("the team was trailing by 10")
   to remove one false flag, so only downs are skipped.
4. **Wrong predictions.** Skipping later moments also skips wrong predictions, such as the
   touchdown that ties a 10-point game. A test on 10 November 2026 found that the skip cuts the
   replies flagged from 191 to 111, and most of the 80 it removes are true predictions.

## The check against hand labels

`facts_sheet.csv` holds 50 replies: 20 where the program found a wrong fact, 20 where it found
only right facts and 10 where it found none, drawn by a fixed rule and shuffled. Joseph
Catanzarite labeled each one "the program is right" or "the program is wrong". The program's
numbers count only if he judges it right on at least 45 of the 50, a limit set arbitrarily.

The program fails: he judged it right on 41 of 50 (95% range 69% to 90%). He corrected one label
(F19) after review, as a slip. Most of the misses were then fixed in the program, but those
fixes came from the labels, so the same 50 rows cannot test them. `score_facts.py` pairs each
sheet row with its reply by the play and the reason text, and the report lists the rows whose
findings changed after labeling.

`facts_sheet_2.csv` tests the fixed program on 50 new replies, drawn the same way with another
salt and leaving out every reason sheet 1 holds. Its page counts only statements that give a
value, as defined above. `python facts/score_facts.py --write-sheet-2` draws it, and
`--page-2 PATH.html` builds its page. The report checks sheet 2 once it is labeled.

Joseph Catanzarite made the hand labels on both sheets; `hand_labels.json` in the study folder
records who labeled every hand-labeled set.

On sheet 2, labeled on 10 November 2026, he judged the program right on 45 of 50 (95% range 79%
to 96%), so it passes. It was right on all 20 replies where it found a wrong fact and all 20
where it found only right facts. All five misses are among the 10 where it found no fact, so the
program undercounts facts more than it misreads them. Two of those five held a score phrase the
program did not know ("the 2 points required to tie the game", F07; "only 6 points separating
the teams", F47). The program learned both afterwards, so the report lists those two rows as
changed after labeling.

To label a sheet:

1. Build the page: `python facts/score_facts.py --page facts_labels.html`.
2. Open it in a browser; it needs no internet connection. Each item shows the play's facts, the
   reason and the program's findings. Choose "The program is right" or "The program is wrong";
   keys 1 and 2 also work.
3. Press "Download labels" and copy the downloaded file over `facts_sheet.csv`.

## Files

| File | What it does |
|---|---|
| `facts_check.py` | Finds the facts in one reason and compares them with the prompt. |
| `score_facts.py` | Writes `../results/facts_scores.md` and `../results/facts_replies.csv`; `--write-sheet` draws a labeling sheet; `--page` builds its labeling page. |
| `facts_sheet.csv` | The 50 labeled replies. |

## Rerunning

From `checkpoint7/nfl-fourth-down/`:

```bash
python facts/score_facts.py
```

The tests are in `tests/test_nfl_facts.py`.
