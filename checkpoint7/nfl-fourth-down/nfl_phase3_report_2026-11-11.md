# Fourth-down decisions on 200 plays: reasoning models and a trained baseline

Joseph Catanzarite, with Claude Sonnet as research partner. Phase 3 report, draft of 11 November 2026, for review by Ian, the project supervisor.

Using National Football League (NFL) fourth downs for this study was Lu Zhu's idea. The Phase 2 report of 10 November covered 50 plays. This report covers 200 plays, which include those 50.

## Executive Summary

This report extends the Phase 2 evaluation from 50 to 200 fourth-down plays of the 2026 NFL season. It adds five small reasoning models and a trained machine learning model that uses no language model. It answers Ian's three questions for the paper due on 26 November.

The success probabilities for 1st down and field goal attempts help most small models: 8 of 13 give up less win probability with them. One small reasoning model, Gemma 4 26B A4B, decides about as well as Claude Opus 5.5 and GPT-5.6 Sol. It costs about a twentieth as much as Claude Opus 5.5. The small non-reasoning models remain unreliable without numbers. A trained machine learning model with no language model matches the large models, but it learned from nfl4th's own answers.

So Ian's Finding A is supported for one reasoning model, and Finding C is supported on cost. Finding B is not established, because model size does not order the results.

Two limits matter most. Every score measures agreement with nfl4th, not the truth. And when the prompt shows each action's chance of winning, listing the actions in the opposite order changes some small models' choices.

## The questions and the findings

**What we asked:** Ian's direction of 9 November asks three questions, for a paper due on 26 November. Can a small language model decide as well as a large one (H1)? Does splitting the decision into calculations plus a language model help (H2, the primary question)? And does a modular system cost less (H3)?

Phase 2 left two gaps: 50 plays were too few, and no small model was clearly reliable. So we added 150 plays, five small reasoning models, and a trained machine learning model that uses no language model at all.

**How we scored a decision:** A choice's win probability given up is the best action's chance of winning minus the chosen action's. Both chances come from nfl4th, an open-source football model. On play c01, nfl4th gives a 56.9% chance of winning after a field goal attempt and 56.1% after trying for a first down. So a choice to try for a first down has a win probability given up of 0.8 percentage points. A choice to attempt the field goal has 0.

A model's win probability given up is the average over its valid replies: those in the asked form that name one of the play's actions and give a rationale. For short, we say the model gives up that many points; each point is one percentage point of win probability. A model is reliable when its whole 95% range lies under 1.0 point. We set this critical value in phase 1, and Appendix B explains the range.

**What we found:**

1. **The small reasoning models decide best among the small models.** A reasoning model works through the problem in writing before it answers. Gemma 4 26B A4B gives up 0.33 points with the game situation only and 0.23 with the success probabilities. Both figures are reliable and close to the large models' 0.16 to 0.28.
2. **The success probabilities help most small models.** With them, 8 of the 13 small models give up less, and only 1 gives up more. For Qwen3.5-9B, the probabilities without reasoning (0.74) match reasoning (0.73) at about a twentieth of the cost.
3. **The small non-reasoning models are still unreliable without numbers.** On average they give up 2.32 points. Only Ministral 8B becomes reliable, and only when the prompt gives it numbers.
4. **A trained machine learning model with no language model matches the large models.** Gradient-boosted trees give up 0.08 to 0.09 points. But they learned from nfl4th's own answers, so their score is partly circular.
5. **When the prompt shows each action's chance of winning, the order of the actions matters.** Every system D prompt listed trying for a first down first. It did so in the list of actions, in their chances of winning and in the reply's choices. Reversing that order in all three places lowered six small non-reasoning models' win probability given up from 1.79 to 1.45 points.
6. **The large models remain reliable but did worse than on 50 plays.** They give up 0.16 to 0.28 points, against 0.10 to 0.17.

Ian named three findings that would support the project's proposal. This table gives their status.

| Finding | Status | Evidence |
|---|---|---|
| A: a smaller language model with the calculations matches a large one without them | Supported for one reasoning model | Gemma 4 26B A4B with the success probabilities gives up 0.23 (95% range 0.12 to 0.39). Claude Opus 5.5 with the game situation only gives up 0.16 (0.09 to 0.24), and GPT-5.6 Sol 0.28 (0.17 to 0.41). |
| B: the calculations lower the model size needed to reach the critical value | Not established | Without numbers, no small non-reasoning model is reliable; with them, one is, at 8.9 billion parameters. But size does not order the models: larger ones are not reliably better. |
| C: a modular small-model system has a better quality-cost trade-off | Supported on cost; energy not measured | Gemma 4 26B A4B with the probabilities costs $0.34 per 1,000 decisions; Claude Opus 5.5 with the game situation only costs $7.22. |

## What is new since Phase 2

1. **We added 150 plays.** The 200 plays come from 93 games of the 2026 season. Half are close, where the two best actions differ by less than 2 points. Half are clear, where they differ by 5 points or more. The 50 study plays are the first 50, unchanged.
2. **We added five small reasoning models,** plus Qwen3.5-9B with its reasoning switched off as a control. Three of the five are mixtures of experts. They hold 21 to 32 billion parameters but use only 3.5 to 3.8 billion for each token.
3. **We trained two models that use no language model:** logistic regression and gradient-boosted trees. They learned from 3,355 plays of 2025.
4. **Qwen 2.5 7B moved to Colab.** OpenRouter stopped serving it after 1,259 of its 1,800 calls. We reran all 1,800 calls on a graphics processor in Google Colab, with the same prompts and settings.
5. **The 95% ranges now keep each game's plays together.** For each range we draw 10,000 random sets from our plays and keep the middle 95% of their averages. Phase 2 drew single plays; we now draw whole games, so each drawn game brings all its plays. Of the 200 plays, 167 share a game with another play, and plays from one game are alike. So drawing single plays may make the ranges too narrow, and a model could look reliable when it is not. Ian's direction cites Brill, Yurko and Wyner on this dependence.[^2]
6. **We ran two checks.** One asks whether any model knows the 2026 games. The other asks whether the order of the actions in the prompt matters.

Every language model answered every play three times in each of its systems. A small model ran systems B, C and D; a large model ran E and F.

| System | Who decides | Win probability given up per valid reply, with the lowest and highest model in parentheses |
|---|---|---|
| A | nfl4th alone, taking its own best action | 0.00 |
| B | Seven small non-reasoning models, game situation only | 2.32 (1.57 to 2.60) |
| C | The same, plus the success probabilities for 1st down and field goal attempts | 1.52 (0.58 to 2.46) |
| D | The same models, with the game situation and nfl4th's win probability after each action | 1.77 (0.23 to 2.67) |
| B | Five small reasoning models, game situation only | 1.26 (0.33 to 2.08) |
| C | The same, plus the success probabilities | 0.87 (0.23 to 1.36) |
| D | The same models, with the game situation and nfl4th's win probability after each action | 0.00 (0.00 to 0.00) |
| E | Claude Opus 5.5, GPT-5.6 Sol, game situation only | 0.16, 0.28 |
| F | The same, plus the success probabilities | 0.21, 0.27 |
| none | Gradient-boosted trees, with B's inputs or C's | 0.09, 0.08 |
| none | The coaches' real choices, on 186 plays | 0.38 |

**Table 1.** For B, C and D the figure is the average of the group's models. Appendix A gives every model's figures and ranges.

## H2: do the calculations help?

Ian named this the primary comparison: the game situation only (B) against the game situation plus the two success probabilities (C). For each model we paired the two systems play by play. The difference is the play's mean win probability given up in C minus its mean in B.

| What the success probabilities do | Models |
|---|---|
| Lower the win probability given up; the 95% range excludes zero | Qwen 2.5 7B, Command R7B, Llama 3.1 8B, Ministral 8B, Granite 4.2 8B, gpt-oss-20b, Gemma 4 26B A4B, and Qwen3.5-9B with reasoning off |
| Raise it | Nemotron 3 Nano 30B A3B, by 0.37 points |
| No clear change | Llama 3.2 1B, Llama 3.2 3B, Gemma 3 4B, Qwen3.5-9B with reasoning on, and both large models |

The largest gains are 1.96 points for Ministral 8B and 1.60 for Qwen 2.5 7B.

The Qwen3.5-9B pair separates reasoning from the probabilities, because the same model ran with reasoning on and off.

| Qwen3.5-9B | Game situation only (B) | Plus the success probabilities (C) | Cost per 1,000 decisions in C |
|---|---|---|---|
| Reasoning on | 0.99 | 0.73 | $0.87 |
| Reasoning off | 1.67 | 0.74 | $0.037 |

Reasoning helped when the prompt gave no numbers. With the probabilities, the model did as well without reasoning, at about a twentieth of the cost. Here, the calculations replaced the reasoning.

System D prints nfl4th's win probability after each action, so the best action is the one with the largest number. Ian calls D a control, because the prompt reveals the answer. Four of the five reasoning models picked nfl4th's best action on every valid reply, and Qwen3.5-9B missed on 2 of 600. The seven small non-reasoning models missed on 1,844 of 4,158 valid replies. In 1,705 of those misses, they chose to try for a first down.

Trying for a first down is listed first in every prompt. To tell a lean toward the action from a lean toward the first-listed action, six of the models answered D again with the order reversed.

| What their misses did once trying for a first down came last | Models |
|---|---|
| Still tried for a first down: the lean follows the action | Command R7B, Ministral 8B, Llama 3.2 3B, Gemma 3 4B |
| Picked the action now listed first: the lean follows the position | Llama 3.1 8B, and Llama 3.2 1B |

Both causes are real, and they differ by model. Llama 3.2 1B follows its random seed rather than the play, so its row may reflect that habit (Limits, item 4).

An untested method, weight-space programming, might remove the lean toward trying for a first down.[^3] In it, a large model reads a smaller model's weights, the numbers inside it, and edits a few of them without any training. In the main test, GPT-6 Astra's edits raised Qwen3.5-0.8B's score on 500 math problems from 7.9% to 48.1%. Astra's edits to the smaller Gemma 3 270M failed. The authors conclude: "Editing weights could remove an obstacle that hid an ability, but it could not add an ability the model lacked."

The four models with this lean are Command R7B, Ministral 8B, Llama 3.2 3B and Gemma 3 4B. Most of their misses in system D try for a first down, even when the prompt lists it last. If these models can tell which action has the largest chance of winning, the lean hides that ability, and an edit might remove it. If they cannot, an edit would not help.

![Figure 4](figures/fig4_size_200.png)

**Figure 4** shows each small model's win probability given up, without and with the success probabilities. Each dot or square is a model's average, and each vertical bar is its 95% range. Within each group, the models are in order of size. The larger non-reasoning models are not reliably better than the smaller ones.

## H1: can a small model match a large one?

On the 200 plays, a small model is reliable in these systems:

| Model | Reliable in | Win probability given up |
|---|---|---|
| Gemma 4 26B A4B (reasoning) | B, C and D | 0.33, 0.23 and 0.00 |
| Ministral 8B | C and D | 0.58 and 0.23 |
| Qwen3.5-9B, Granite 4.2 8B, gpt-oss-20b, Nemotron 3 Nano (all reasoning) | D only | 0.00 |
| Qwen3.5-9B with reasoning off (the control) | D only | 0.07 |

Both large models are reliable in E and F. Claude Opus 5.5 gives up 0.16 and 0.21, and GPT-5.6 Sol 0.28 and 0.27. Gemma 4 26B A4B's ranges overlap both large models' ranges in B and in C. So on these plays, one small reasoning model decides about as well as the large models. It does so with or without the success probabilities. No small non-reasoning model does.

The two large models gain nothing from the probabilities. F minus E is 0.05 points for Claude Opus 5.5 and minus 0.01 for GPT-5.6 Sol, and both ranges include zero.

## H3: what does a decision cost?

| Kind of model | Cost per 1,000 decisions | Median seconds per call | Output tokens per call |
|---|---|---|---|
| Small, no reasoning | $0.01 to $0.04 | 0.6 to 3.3 | 58 to 96 |
| Small reasoning | $0.10 to $0.80 | 2.4 to 139 | 511 to 5,127 |
| Large | $2.98 (GPT-5.6 Sol), $7.76 (Claude Opus 5.5) | 3.5 to 5.0 | 115 to 338 |
| Gradient-boosted trees | no bill; trained in 1 second or less | under 0.04 for all 200 plays together | none |

Costs are OpenRouter's bills, averaged over the calls that carry one, in all of a model's systems. Each prompt is about 170 to 250 input tokens. Reasoning drives the cost: the reasoning models write 500 to 5,000 tokens of working per decision. Qwen3.5-9B with reasoning on takes a median of 139 seconds per call.

Ian asks us to count the cost of the calculations too. In C and F, nfl4th supplies the two success probabilities. It runs on a laptop with no bill, in about 1.8 seconds per call for the 50 study plays. Most of that time is set-up, and a full season of 1,883 plays takes 6.9 seconds.

We did not measure energy. The language models ran on hosts whose hardware we do not control. Qwen 2.5 7B ran on one A100 graphics processor, at a median of 0.6 seconds per call.

![Figure 5](figures/fig5_cost_200.png)

**Figure 5** shows the same win probabilities with the models in order of cost. Under each name are the costs per 1,000 decisions without and with the success probabilities. The slots show the order of the costs, not their distances, which run from under 1 cent to about 8 dollars.

## The trained machine learning model

Joseph Catanzarite designed a baseline with no language model. It learned from the 3,355 fourth downs of 2025 that are not nearly decided. Its inputs are those of B or C, and the answer it learned is nfl4th's best action. Each training play counts in proportion to what a mistake on it would cost.

We chose the models' settings on 2025 alone. A code review then found the trees' chosen settings at the edge of the range we tried, so we widened that range once. The trees' score on held-out 2025 plays stayed at 0.10, and their 2026 scores moved by at most 0.01 points.

| Model | B's inputs | C's inputs |
|---|---|---|
| Logistic regression | 0.42 (0.16 to 0.76) | 0.34 (0.08 to 0.66) |
| Gradient-boosted trees | 0.09 (0.05 to 0.13) | 0.08 (0.05 to 0.12) |

The trees hold 4,500 to 15,000 learned numbers, against 1.2 to 32 billion parameters in the small language models.

This result needs four qualifications:

1. **It is not the decomposition H2 means.** H2 splits the decision into calculations plus a language model's reasoning. The trees replace the language model outright.
2. **It is partly circular.** The trees learned nfl4th's answers, and the score measures agreement with nfl4th.
3. **System A already decides without a language model.** It gives up 0.00 by taking nfl4th's own best action, with no training. Ian made this point in his direction. The trees show something narrower: once trained, they decide without nfl4th or a language model.
4. **They need labeled examples.** Training took under a second. The real requirement is 3,355 plays already labeled by a quantitative model.

So, for this structured decision as we measure it, a language model adds no decision quality. A language model might add value elsewhere. It could explain a decision to a coach, use information outside the five inputs, or decide where no quantitative model exists. We tested none of these.

## What changed from 50 plays

| System | 50 study plays (Phase 2) | 200 plays |
|---|---|---|
| B, seven small non-reasoning models | 2.16 | 2.32 |
| C, the same | 1.61 | 1.52 |
| D, the same | 1.60 | 1.77 |
| E, Claude Opus 5.5 and GPT-5.6 Sol | 0.10 and 0.17 | 0.16 and 0.28 |
| F, the same | 0.12 and 0.16 | 0.21 and 0.27 |

Recomputed from the 200-play files, the 50 study plays reproduce every Phase 2 figure above exactly. The 150 new plays are somewhat harder for the large models. Phase 2's main conclusions hold: the large models are reliable, and the small non-reasoning models are not reliable without numbers. One Phase 2 hope did not hold. Qwen 2.5 7B in C gave up 0.95 on 50 plays, with a range that straddled 1.0. On 200 plays, run on Colab, it gives up 1.00 (0.65 to 1.40), so it is not reliable.

The ranges are narrower. Qwen 2.5 7B's range in C was 0.17 to 2.07 on 50 plays and is 0.65 to 1.40 on 200. The two large models' ranges ran from 0.02 to at most 0.30 on 50 plays, in both E and F. On 200 plays they run from 0.09 to at most 0.41.

## Limits

1. **We measure agreement with nfl4th, not the truth.** Brill, Yurko and Wyner[^1] found that on 44% of fourth downs, the two best actions differ by under 1 point. So a gap below about 1 point does not show that one model decides better. The trees' 0.08 against Claude Opus 5.5's 0.16 is such a gap.
2. **The plays are half close and half clear by design.** The averages describe that mix, not a typical season.
3. **The order of the actions affects the small non-reasoning models.** Every prompt lists the actions in one order, so their figures in all systems may lean on it. Rerunning B and C in random order would measure this.
4. **Llama 3.2 1B follows its seed, not the play.** In its first run it tried for a first down on all 597 of its valid replies. Its figures describe that habit, not judgment.
5. **Qwen 2.5 7B changed servers.** Both servers answered 1,259 of the same calls. On those, it made the same choice 92% of the time, as often as two of its own runs agree. But its Colab replies gave up 0.13 points more per reply (95% range 0.03 to 0.26).
6. **The ranges do not allow for many comparisons.** With 15 models, some ranges will exclude zero by chance.
7. **No model knew the 2026 games.** None named the final score of any of five 2026 games. The large models named some 2025 scores exactly, so the question can detect knowledge. The small models gave no scores at all. For them, the test shows only that they do not recall recent games.
8. **The rationales on the 200 plays are not yet judged.** A smaller judge, gpt-oss-20b, agreed with the hand labels as often as the larger one did (Appendix C). Judging all 200-play rationales would cost about $5.
9. **We did not measure energy.** One reasoning model run on Colab would give time, memory and hardware figures on hardware we control.

## Appendix A: every model on the 200 plays

Each cell gives the win probability given up per valid reply, with its 95% range. A bold cell is reliable. Sizes are in billions of parameters; for a mixture of experts, the active parameters follow in parentheses.

| Model | Size | Game situation only (B or E) | Plus success probabilities (C or F) | Game situation plus win probabilities (D) | Same choice in two runs, B / C / D |
|---|---|---|---|---|---|
| Llama 3.2 1B | 1.24 | 2.59 (2.13 to 3.14) | 2.36 (1.93 to 2.81) | 2.67 (2.20 to 3.20) | 12% / 49% / 39% |
| Llama 3.2 3B | 3.21 | 2.58 (2.05 to 3.13) | 2.46 (1.92 to 3.05) | 2.15 (1.70 to 2.63) | 83% / 59% / 92% |
| Gemma 3 4B | 4.30 | 1.57 (1.18 to 1.97) | 1.51 (1.14 to 1.91) | 1.09 (0.80 to 1.40) | 99% / 98% / 98% |
| Qwen 2.5 7B | 7.62 | 2.60 (1.91 to 3.39) | 1.00 (0.65 to 1.40) | 1.64 (1.23 to 2.08) | 92% / 91% / 94% |
| Command R7B | 8.03 | 2.53 (1.94 to 3.14) | 1.87 (1.39 to 2.39) | 2.53 (1.95 to 3.13) | 97% / 95% / 98% |
| Llama 3.1 8B | 8.03 | 1.84 (1.41 to 2.29) | 0.85 (0.56 to 1.19) | 2.09 (1.61 to 2.61) | 88% / 86% / 92% |
| Ministral 8B | 8.92 | 2.54 (1.94 to 3.16) | **0.58 (0.32 to 0.92)** | **0.23 (0.14 to 0.35)** | 95% / 92% / 91% |
| Qwen3.5-9B, reasoning on | 9.65 | 0.99 (0.72 to 1.29) | 0.73 (0.50 to 1.00) | **0.00 (0.00 to 0.00)** | 76% / 82% / 99% |
| Qwen3.5-9B, reasoning off | 9.65 | 1.67 (1.13 to 2.29) | 0.74 (0.50 to 1.04) | **0.07 (0.01 to 0.15)** | 77% / 74% / 97% |
| Granite 4.2 8B | 8.79 | 2.08 (1.59 to 2.61) | 1.01 (0.70 to 1.38) | **0.00 (0.00 to 0.00)** | 88% / 84% / 100% |
| gpt-oss-20b | 20.91 (3.6) | 1.91 (1.46 to 2.41) | 0.99 (0.73 to 1.27) | **0.00 (0.00 to 0.00)** | 67% / 81% / 100% |
| Gemma 4 26B A4B | 25.81 (3.8) | **0.33 (0.18 to 0.58)** | **0.23 (0.12 to 0.39)** | **0.00 (0.00 to 0.00)** | 90% / 91% / 100% |
| Nemotron 3 Nano 30B A3B | 31.58 (3.5) | 0.99 (0.74 to 1.26) | 1.36 (1.05 to 1.71) | **0.00 (0.00 to 0.00)** | 84% / 78% / 100% |
| Claude Opus 5.5 | not published | **0.16 (0.09 to 0.24)** | **0.21 (0.12 to 0.31)** | not run | 96% / 96% |
| GPT-5.6 Sol | not published | **0.28 (0.17 to 0.41)** | **0.27 (0.17 to 0.39)** | not run | 95% / 94% |

All the small models have open weights. Command R7B's licence forbids commercial use, and the Llama models carry Meta's community licences. The large models are proprietary and reachable only through their companies' services.

## Appendix B: methods

### The 95% range

Draw 93 games at random from the 93, with replacement. Average the valid replies on every play of the drawn games, counting a game drawn twice twice. Repeat 10,000 times, and keep the middle 95% of the averages.

### A paired difference

For each play, take the mean of a model's valid replies in one system minus its mean in the other. Average over the plays, and get the range by redrawing games as above.

### The trained machine learning models

The inputs are B's five: quarter, seconds left in the quarter, yards to go, field position and score difference. C adds its two success probabilities, rounded to whole percents as the prompts show them. For the 2025 plays, nfl4th computed them the same way as for 2026. Five-fold cross-validation on 2025 chose the settings. It held out a fifth of the games at a time and kept the settings that gave up the least. A rerun reproduces the scores exactly.

## Appendix C: three checks

### The two servers for Qwen 2.5 7B

On the 1,259 calls both answered, Colab and OpenRouter made the same choice on 92%. Two Colab runs agree on 92% of play pairs, and two OpenRouter runs on 96%. The difference in win probability given up was largest in C, at 0.28 points.

### A smaller judge

The Phase 2 judge, gpt-oss-120b, decides whether a rationale argues for its model's choice. On the first sheet of hand labels, the smaller gpt-oss-20b agreed on 50 of 50 rationales. On the second it agreed on 45 of 50, as the larger judge did. The two judges agreed with each other on 94 of the 100. The second sheet was drawn from the larger judge's flags, so it rarely tests the smaller judge's own errors.

### The training-date test

We asked 14 language models for the final scores of five week-1 games of 2026 and four control games. Three controls came from week 1 of 2025, and one was the Super Bowl of February 2026. Claude Opus 5.5 named 3 control scores exactly and GPT-5.6 Sol 2. No model named any 2026 score.

## Appendix D: where the files are

Everything is in the team repository, in `checkpoint7/nfl-fourth-down/`. The scores are in `results/scores_200.md`, written by `scores_200/score_200.py`. The trained models are in `ml_baseline/`, the server comparison in `colab/`, the position test in `position/` and the date test in `dates/`. Figures 4 and 5 come from `figures/make_figures_200.py`. The study log, `study_log.md`, records each finding and decision with the file behind it.

[^1]: Ryan S. Brill, Ronald Yurko and Abraham J. Wyner, "Analytics, have some humility: a statistical view of fourth-down decision making", arXiv:2311.03490, version 6, 2025.

[^2]: Ryan S. Brill, Ronald Yurko and Abraham J. Wyner, "Exploring the difficulty of estimating win probability: a simulation study", Journal of Quantitative Analysis in Sports 22(1), 2026, pages 105 to 115, as cited in Ian's direction of 9 November. We did not read this paper; Ian cites it on dependence among plays.

[^3]: Rikiya Takehi, Jayden Teoh, Alex Zhang and Omar Khattab, MIT CSAIL, "Sparks of Weight-Space Programming: LLMs can natively read & write neural network weights", blog post, 2 November 2026, https://rikiyat.github.io/blog/weight-space-programming/. The authors call these "very early results", and no paper accompanies them. GPT-6 Astra was the only editor they tried. The main edit changed 131,072 of the model's 0.8 billion weights, or 0.016%. The 48.1% needed 50 rounds in which the model answered up to 512 practice problems; after 25 rounds the score was 14.1%. We did not test the method in this study.
