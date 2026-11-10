# Facts check: are the facts a reason states about the play true?

A program finds statements of five kinds of fact (score, field position, down and distance, quarter, time left) in each valid reply's reason and compares them with the facts the prompt gave that model. It skips facts inside future, conditional or target phrases. No model call. Ranges are 95% Wilson intervals over replies.

## Check against the hand labels, sheet 1

The hand labels were drawn from the main trial (`results/trial.jsonl`), so they are checked in `facts_scores.md`, not here. The program is the same.

## What the program cannot check

- **Implied facts.** "Converting now could lead to a touchdown and potentially tie the game", when the team trails by 10 (row F18): a touchdown gives 7 points, so the reason implies a wrong score without stating one.
- **Descriptions without a value.** "An opportunistic punt with a short field" from the opponent's 49-yard line (row F47): the field is not short, but the phrase gives no yard line to compare.
- **Statements about a later moment.** "A field goal gives us a 3-point lead" in a tied game is a true prediction, not a wrong score, so the program skips it. Skipping also hides a wrong prediction, such as the one in row F18. A test on 10 November 2026 found that the skip cuts the replies flagged from 191 to 111, and most of the 80 it removes are true predictions.

## Truth by model size

All three conditions together. "Replies with a wrong fact" counts among the replies that state at least one fact.

| Model | Size (billions) | Valid replies | Replies stating a fact | Facts stated | Facts wrong | Replies with a wrong fact | Share | 95% range |
|---|---|---|---|---|---|---|---|---|
| Llama 3.2 1B | 1.24 | 301 | 116 | 165 | 56 | 43 | 37% | 29% to 46% |
| Llama 3.2 3B | 3.21 | 450 | 273 | 383 | 10 | 10 | 4% | 2% to 7% |
| Gemma 3 4B | 4.3 | 450 | 421 | 731 | 2 | 2 | under 1% | 0% to 2% |
| Qwen 2.5 7B | 7.6 | 450 | 183 | 251 | 2 | 2 | 1% | 0% to 4% |
| Command R7B | 8.0 | 450 | 269 | 493 | 2 | 2 | 1% | 0% to 3% |
| Llama 3.1 8B | 8.0 | 449 | 308 | 508 | 6 | 6 | 2% | 1% to 4% |
| Ministral 8B | 8.8 | 448 | 358 | 698 | 22 | 22 | 6% | 4% to 9% |
| All seven |  | 2998 | 1928 | 3229 | 100 | 87 | 5% | 4% to 6% |

## By condition

| Condition | Replies stating a fact | Replies with a wrong fact | Share | 95% range |
|---|---|---|---|---|
| Game situation only | 707 | 33 | 5% | 3% to 6% |
| Game situation plus actions' success probabilities | 554 | 23 | 4% | 3% to 6% |
| Game situation plus actions' win probabilities | 667 | 31 | 5% | 3% to 7% |

## By kind of fact

| Kind | Facts stated | Facts wrong |
|---|---|---|
| score | 1512 | 63 |
| field position | 436 | 8 |
| down and distance | 491 | 2 |
| quarter | 203 | 26 |
| time | 587 | 1 |

## Win probability given up

Average win probability given up, in percentage points, among replies that state at least one fact.

| Condition | With a wrong fact: replies | Given up | Only right facts: replies | Given up |
|---|---|---|---|---|
| Game situation only | 33 | 2.14 | 674 | 2.01 |
| Game situation plus actions' success probabilities | 23 | 2.89 | 531 | 1.75 |
| Game situation plus actions' win probabilities | 31 | 2.05 | 636 | 1.71 |
| All three | 87 | 2.30 | 1841 | 1.83 |

## Repeated reasons

Replies whose reason the same model also gave, word for word, on at least one other play. A reason repeated across plays cannot describe any one play's situation.

| Model | Valid replies | Repeated across plays | Share | 95% range |
|---|---|---|---|---|
| Llama 3.2 1B | 301 | 149 | 50% | 44% to 55% |
| Llama 3.2 3B | 450 | 21 | 5% | 3% to 7% |
| Gemma 3 4B | 450 | 5 | 1% | 0% to 3% |
| Qwen 2.5 7B | 450 | 2 | under 1% | 0% to 2% |
| Command R7B | 450 | 20 | 4% | 3% to 7% |
| Llama 3.1 8B | 449 | 2 | under 1% | 0% to 2% |
| Ministral 8B | 448 | 0 | 0% | 0% to 1% |
| All seven | 2998 | 199 | 7% | 6% to 8% |
