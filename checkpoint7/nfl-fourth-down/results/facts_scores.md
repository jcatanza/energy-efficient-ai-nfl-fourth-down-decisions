# Facts check: are the facts a reason states about the play true?

A program finds statements of five kinds of fact (score, field position, down and distance, quarter, time left) in each valid reply's reason and compares them with the facts the prompt gave that model. It skips facts inside future, conditional or target phrases. No model call. Ranges are 95% Wilson intervals over replies.

## Check against the hand labels, sheet 1

The labeler judged the program right on 41 of 50 replies (range 69% to 90%), as the labeling page showed its findings. It fails the check, which needs at least 45 (set arbitrarily).

The labeler corrected 1 label after reviewing the scores (F19): it was marked wrong by mistake.

The program changed after labeling, and its findings now differ on 7 rows (F06, F11, F17, F30, F40, F46, F49). Those labels judge the earlier findings. A fix made from these labels cannot be tested on the same rows.

| The program now finds | Replies | Labeler says the program is right |
|---|---|---|
| a wrong fact | 15 | 14 |
| only right facts | 26 | 20 |
| no fact | 9 | 7 |

## Check against the hand labels, sheet 2

Sheet 2 tests the program as fixed after sheet 1 was labeled, on 50 replies whose reasons sheet 1 does not hold. Its page counts only statements that give a value. The labeler judged the program right on 45 of 50 replies (range 79% to 96%). It passes the check, which needs at least 45.

The program changed after labeling, and its findings now differ on 2 rows (F07, F47). Those labels judge the earlier findings, so the result above is for the program as labeled.

| The program now finds | Replies | Labeler says the program is right |
|---|---|---|
| a wrong fact | 21 | 20 |
| only right facts | 21 | 20 |
| no fact | 8 | 5 |

## What the program cannot check

- **Implied facts.** "Converting now could lead to a touchdown and potentially tie the game", when the team trails by 10 (row F18): a touchdown gives 7 points, so the reason implies a wrong score without stating one.
- **Descriptions without a value.** "An opportunistic punt with a short field" from the opponent's 49-yard line (row F47): the field is not short, but the phrase gives no yard line to compare.
- **Statements about a later moment.** "A field goal gives us a 3-point lead" in a tied game is a true prediction, not a wrong score, so the program skips it. Skipping also hides a wrong prediction, such as the one in row F18. A test on 10 November 2026 found that the skip cuts the replies flagged from 191 to 111, and most of the 80 it removes are true predictions.

## Truth by model size

All three conditions together. "Replies with a wrong fact" counts among the replies that state at least one fact.

| Model | Size (billions) | Valid replies | Replies stating a fact | Facts stated | Facts wrong | Replies with a wrong fact | Share | 95% range |
|---|---|---|---|---|---|---|---|---|
| Llama 3.2 1B | 1.24 | 374 | 233 | 409 | 89 | 66 | 28% | 23% to 34% |
| Llama 3.2 3B | 3.21 | 450 | 297 | 462 | 17 | 17 | 6% | 4% to 9% |
| Gemma 3 4B | 4.3 | 450 | 425 | 675 | 10 | 10 | 2% | 1% to 4% |
| Qwen 2.5 7B | 7.6 | 450 | 144 | 181 | 3 | 3 | 2% | 1% to 6% |
| Command R7B | 8.0 | 450 | 128 | 172 | 3 | 3 | 2% | 1% to 7% |
| Llama 3.1 8B | 8.0 | 444 | 302 | 475 | 4 | 4 | 1% | 1% to 3% |
| Ministral 8B | 8.8 | 450 | 362 | 597 | 13 | 13 | 4% | 2% to 6% |
| All seven |  | 3068 | 1891 | 2971 | 139 | 116 | 6% | 5% to 7% |

## By condition

| Condition | Replies stating a fact | Replies with a wrong fact | Share | 95% range |
|---|---|---|---|---|
| Game situation only | 746 | 45 | 6% | 5% to 8% |
| Game situation plus actions' success probabilities | 559 | 34 | 6% | 4% to 8% |
| Game situation plus actions' win probabilities | 586 | 37 | 6% | 5% to 9% |

## By kind of fact

| Kind | Facts stated | Facts wrong |
|---|---|---|
| score | 1349 | 64 |
| field position | 481 | 52 |
| down and distance | 558 | 7 |
| quarter | 107 | 12 |
| time | 476 | 4 |

## Win probability given up

Average win probability given up, in percentage points, among replies that state at least one fact.

| Condition | With a wrong fact: replies | Given up | Only right facts: replies | Given up |
|---|---|---|---|---|
| Game situation only | 45 | 2.25 | 701 | 1.91 |
| Game situation plus actions' success probabilities | 34 | 2.28 | 525 | 1.45 |
| Game situation plus actions' win probabilities | 37 | 3.22 | 549 | 1.28 |
| All three | 116 | 2.57 | 1775 | 1.58 |

## Repeated reasons

Replies whose reason the same model also gave, word for word, on at least one other play. A reason repeated across plays cannot describe any one play's situation.

| Model | Valid replies | Repeated across plays | Share | 95% range |
|---|---|---|---|---|
| Llama 3.2 1B | 374 | 64 | 17% | 14% to 21% |
| Llama 3.2 3B | 450 | 14 | 3% | 2% to 5% |
| Gemma 3 4B | 450 | 2 | under 1% | 0% to 2% |
| Qwen 2.5 7B | 450 | 7 | 2% | 1% to 3% |
| Command R7B | 450 | 18 | 4% | 3% to 6% |
| Llama 3.1 8B | 444 | 0 | 0% | 0% to 1% |
| Ministral 8B | 450 | 0 | 0% | 0% to 1% |
| All seven | 3068 | 105 | 3% | 3% to 4% |
