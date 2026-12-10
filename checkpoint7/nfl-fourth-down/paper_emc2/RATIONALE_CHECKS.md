# Checks of the models' rationales

**This page is not part of the paper's results.** Every prompt asks the model for an action and a brief justification, which this page calls the rationale. The study checked these rationales in four ways and also tested asking for the rationale first. The paper reports none of this. This page restates those checks under the paper's names. Every number is as first computed; the study counted none of them again.

## The plays and the names

Most checks used one of two smaller sets of plays. Both sets lie inside the paper's 449 plays, under the same play numbers:

- **50 plays**, c01 to c50: 25 close plays and 25 clear plays.
- **200 plays**, c01 to c200: 100 close plays and 100 clear plays.

The check of repeated rationales covers all 449 plays.

The older runs used three prompts. Two of them are the paper's Conditions A and B. The third gave each action's win probability. The study dropped it as "essentially the answer key", and the paper does not use it. The tables leave out this win-probability prompt unless they say otherwise.

The linked results pages use older names for the Conditions. The supplement's table of [the names of the conditions](SUPPLEMENT.md#the-names-of-the-conditions) translates them.

The tables show only the models in the paper. Three small models answered the older runs and later left the study: Llama 3.2 1B, Llama 3.2 3B and Command R7B. The linked results pages keep their rows.

## 1. Does the rationale argue for the model's choice?

A judge model, gpt-oss-120b (open weights, temperature 0), read each rationale with the offered actions. It named the action that the rationale argues for, or "unclear". It did not see the model's choice or any hidden reasoning.

### The judge against hand labels

Joseph Catanzarite hand-labeled sheets of 50 rationales from the 50-play runs. Each label answers one question: does the rationale argue for the model's choice? The judge agreed with his labels on 50 of 50 on sheet 1 and on 45 of 50 on sheet 2. The pass mark is 45 of 50, set arbitrarily.

Sheet 2 holds the 29 rationales that the judge flagged and 21 others, so it is the harder test. Both sheets include rationales from the three models that later left the study. A third sheet, in the judge's notes, compares this judge with a smaller one.

Louis Pierre labeled sheet 2 a second time, on his own. Of its 50 rationales, 16 come from models in the paper:

| Pair | Same yes/no answer | Same action or "unclear" |
|---|---|---|
| Joseph Catanzarite and the judge | 15 of 16 | 13 of 16 |
| Louis Pierre and the judge | 11 of 16 | 8 of 16 |
| Joseph Catanzarite and Louis Pierre | 12 of 16 | 10 of 16 |

### The judge's results

On the 50 plays, the table gives the share of rationales that argue for the model's choice. It covers the four small non-reasoning models in the paper. Each cell covers 148 or 150 valid replies: 50 plays, three answers each.

| Model | Condition A | Condition B |
|---|---|---|
| Gemma 3 4B | 100% | 100% |
| Qwen 2.5 7B | 99% | 99% |
| Llama 3.1 8B | 100% | 99% |
| Ministral 8B | 100% | 99% |

On the 200 plays, the table gives the same share for every model in the paper. Each cell covers 591 to 600 valid replies.

| Model | Condition A | Condition B |
|---|---|---|
| Gemma 3 4B | 100.0% | 100.0% |
| Qwen 2.5 7B | 98.8% | 99.8% |
| Llama 3.1 8B | 100.0% | 99.8% |
| Ministral 8B | 100.0% | 99.7% |
| Qwen3.5-9B, reasoning on | 100.0% | 99.8% |
| Granite 4.2 8B | 100.0% | 99.8% |
| gpt-oss-20b | 99.7% | 100.0% |
| Gemma 4 26B A4B | 100.0% | 100.0% |
| Nemotron 3 Nano 30B A3B | 100.0% | 100.0% |
| Qwen3.5-9B, reasoning off (control) | 98.8% | 100.0% |
| Claude Opus 5.5 | 99.2% | 99.8% |
| GPT-5.6 Sol | 99.7% | 100.0% |

**A rationale that supports the choice does not show that the choice is right.** On the 200 plays, almost every wrong choice came with a rationale that argued for it. A wrong choice is one that gave up win probability. For the small models, these counts also include the dropped win-probability prompt.

| Models | Wrong choices whose rationale argues for them |
|---|---|
| The four small non-reasoning models | 2,703 of 2,717 (99.5%) |
| The five small reasoning models | 1,871 of 1,874 (99.8%) |
| Qwen3.5-9B, reasoning off (control) | 330 of 334 (98.8%) |
| Claude Opus 5.5 and GPT-5.6 Sol | 383 of 389 (98.5%) |

## 2. Are the facts in the rationale true?

A program looked for five kinds of fact in each rationale. They are the score, the field position, the down and distance, the quarter and the time left. The program compared each one with the prompt. It made no model call.

On a first sheet of 50 hand-labeled replies, the program was right on 41, below the pass mark of 45. After a fix, it was right on 45 of a second sheet of 50. A later change altered its findings on 2 of those 50 rows.

The table covers the 50 plays, with Conditions A and B and the dropped win-probability prompt together.

| Model | Replies stating a fact | Replies with a wrong fact | Share | 95% range |
|---|---|---|---|---|
| Gemma 3 4B | 425 | 10 | 2% | 1% to 4% |
| Qwen 2.5 7B | 144 | 3 | 2% | 1% to 6% |
| Llama 3.1 8B | 302 | 4 | 1% | 1% to 3% |
| Ministral 8B | 362 | 13 | 4% | 2% to 6% |

The results page does not split these counts by condition for each model.

## 3. A second judge that failed its test

A natural-language inference model, DeBERTa-v3-base-mnli-fever-anli, scored which action each rationale implies. It agreed with the hand labels on 37 of 50 on sheet 1 and 40 of 50 on sheet 2. Both fall below the pass mark of 45. The study did not use it.

## 4. Rationales repeated across plays

A rationale that a model gives on two different plays cannot describe the situation of either play. This check covers all 449 plays, in every Condition the model answered and in the usual order of the actions. "Exact" ignores case and spacing. "Numbers masked" first replaces every number, so a template reused with new numbers also counts.

| Model | Valid replies | Exact repeats | Repeats with numbers masked |
|---|---|---|---|
| Gemma 3 4B | 6,735 | 261 (3.9%) | 637 (9.5%) |
| Qwen 2.5 7B | 6,735 | 1,096 (16.3%) | 1,640 (24.4%) |
| Llama 3.1 8B | 6,689 | 8 (0.1%) | 22 (0.3%) |
| Ministral 8B | 6,733 | 4 (0.1%) | 35 (0.5%) |
| Qwen3.5-9B, reasoning on | 6,560 | 0 (0.0%) | 0 (0.0%) |
| Granite 4.2 8B | 6,734 | 0 (0.0%) | 0 (0.0%) |
| gpt-oss-20b | 6,722 | 0 (0.0%) | 2 (0.0%) |
| Gemma 4 26B A4B | 6,725 | 126 (1.9%) | 569 (8.5%) |
| Nemotron 3 Nano 30B A3B | 6,732 | 17 (0.3%) | 25 (0.4%) |
| Qwen3.5-9B, reasoning off (control) | 6,674 | 243 (3.6%) | 634 (9.5%) |
| Claude Opus 5.5 | 2,694 | 0 (0.0%) | 0 (0.0%) |
| GPT-5.6 Sol | 2,694 | 9 (0.3%) | 101 (3.7%) |

## 5. Asking for the rationale before the action

The paper's prompts ask for the action first. On the 50 plays, the study repeated every call with one change: the reply form asked for the rationale first. The table shows the four small non-reasoning models in the paper. Each pair holds the two replies of one model, play, prompt and seed. The counts join Conditions A and B and the dropped win-probability prompt. "Given up" is the mean win probability given up, in percentage points.

| Model | Pairs | Pairs with different actions | Given up, action first | Given up, rationale first | Difference (95% range) |
|---|---|---|---|---|---|
| Gemma 3 4B | 450 | 95 (21%) | 1.40 | 2.23 | +0.82 (+0.52 to +1.12) |
| Qwen 2.5 7B | 450 | 123 (27%) | 1.50 | 2.17 | +0.67 (+0.38 to +0.97) |
| Llama 3.1 8B | 443 | 66 (15%) | 1.60 | 2.04 | +0.44 (+0.22 to +0.66) |
| Ministral 8B | 448 | 81 (18%) | 1.05 | 1.20 | +0.15 (-0.05 to +0.34) |

Asking for the rationale first made three of the four models give up more win probability. For Ministral 8B the range includes zero. The ranges treat the pairs as independent, but pairs share plays, so the ranges are somewhat too narrow.

## Where the details are

- The judge: [its notes](../judge/README.md), [the 50 plays](../results/judge_scores.md) and [the 200 plays](../results/judge_200_scores.md).
- The facts program: [its notes](../facts/README.md) and [its results](../results/facts_scores.md).
- The second judge: [its notes](../nli/README.md) and [its results](../results/nli_scores.md).
- Repeated rationales: [all 449 plays](../results/repeated_reasons_449.md).
- Rationale first: [its notes](../reason_first/README.md), [the decisions](../results/reason_first_scores.md), and the judge's and the facts program's scores of the [rationale-first replies](../results/judge_scores_reason_first.md) and [their facts](../results/facts_scores_reason_first.md).
- Who labeled each sheet: [the list of labelers](../hand_labels.json).
