# Model evaluation: fourth-down decisions, their cost, and the rationales behind them

Joseph Catanzarite, with Claude Sonnet as research partner. Phase 2 report, draft of 10 November 2026, for review by Ian, the project supervisor.

Using NFL fourth downs for this study was Lu Zhu's idea. The phase 1 report of 8 November describes the plays, the prompts and the seven small models.

## Summary

**What we asked:** Phase 1 tested whether giving seven small language models the success probabilities of each action improves their fourth-down decisions. Ian's direction of 9 November set the next questions, for a paper due on 26 November. Do large proprietary models decide better? What does each decision cost? And does the short rationale each model writes for its decision support that decision?

**How we scored a decision:** A choice's win probability given up is the best action's chance of winning minus the chosen action's. Both chances come from nfl4th, an open-source football model. On play c01, nfl4th gives a 56.9% chance of winning after a field goal attempt and 56.1% after trying for a first down. So trying for a first down gives up 0.8 percentage points.

A model counts as reliable if it gives up less than 1.0 point per play on average. We call that limit the critical value; we set it in phase 1 and kept it.

**What we found:**

1. **Two large models are reliable.** Claude Opus 5.5 and GPT-5.6 Sol gave up 0.10 to 0.17 points per play. When we redrew the 50 plays at random 10,000 times, 95% of their averages fell between 0.02 and 0.30.
2. **No small model is clearly reliable on its own judgment.** With the success probabilities, Qwen 2.5 7B and Ministral 8B gave up 0.95 and 0.91 points. But about 4 in 10 redraws of the plays put each over 1.0. Given the game situation only, the seven small models gave up 2.16 points on average. A rule that always tries for a first down gives up 2.17.
3. **Printing the answer does not fix the small models.** In system D the prompt prints each action's win probability. Yet 43% of the small models' replies chose another action, mostly trying for a first down. Only Ministral 8B is clearly reliable there, at 0.20 points.
4. **The large models cost far more.** Per 1,000 decisions, they cost $2.81 and $7.46; a small model costs 1 to 4 cents.
5. **A rationale almost always argues for its own choice**, in 99% of replies. So a rationale is weak evidence that the choice is good. The smallest model, Llama 3.2 1B, states a wrong fact about the play in 28% of the replies that state one.

## The six systems and the baselines

Ian defined six systems. Each makes the same decision on each of the 50 plays: try for a first down, attempt a field goal or, on 25 plays, punt. They differ in who decides and in what the prompt tells the decider. The game situation is the quarter, time left, down and distance, field position and score.

| System | Who decides | What the prompt holds besides the game situation | Win probability given up per play, percentage points, with the lowest and highest model in parentheses |
|---|---|---|---|
| A | nfl4th alone | No prompt; it takes the action with its own highest win probability | 0.00 |
| B | Seven small non-reasoning models | Nothing | 2.16 (1.40 to 2.93) |
| C | Seven small non-reasoning models | The probability of making the first down and of making the field goal | 1.61 (0.91 to 2.33) |
| D | Seven small non-reasoning models | nfl4th's win probability after each action | 1.60 (0.20 to 2.82) |
| E | Claude Opus 5.5, GPT-5.6 Sol | Nothing | 0.10, 0.17 |
| F | Claude Opus 5.5, GPT-5.6 Sol | As in C | 0.12, 0.16 |

For B, C and D, the figure is the average of the seven models. For E and F, it is each large model's own figure. Each model answered every play three times, and the figure averages its valid replies. A reply is valid when it names one offered action in the required format. All 600 replies of the large models were valid, and 3,068 of the small models' 3,150.

System A gives up nothing by construction, because nfl4th is what we score against. In system D the prompt prints nfl4th's win probability for each action, so the best action carries the largest number. D tests whether a model can read numbers, not whether it can judge football.

Five baselines set a scale. The four fixed rules never read a prompt, so each gives the same result for every system. The coaches' figure comes from the real games.

| Baseline | Win probability given up per play, percentage points |
|---|---|
| The coaches' real choices (46 plays) | 0.28 |
| Always try for a first down | 2.17 |
| A random pick among the offered actions | 3.63 |
| Always punt (the 25 plays that offer it) | 4.34 |
| Always attempt a field goal | 5.63 |

### What the comparisons show

We compared two systems by the win probability each gave up, play by play. A p-value is the chance that luck alone, with no real difference, would produce a difference this large. Because we made several comparisons at once, the Holm adjustment raises each p-value to allow for their number. We count a difference as beyond luck when its adjusted p-value is under 0.05. Appendix B explains the method.

1. **Both large models beat always trying for a first down.** In systems E and F, they give up about 2 points less per play (adjusted p-values 0.002 or less).
2. **They give up less than the coaches, but not beyond luck.** The difference is 0.12 to 0.20 points per play (adjusted p-values 0.58 to 1).
3. **The success probabilities add nothing for the large models.** From system E to system F, Claude Opus 5.5 changes by +0.02 points and GPT-5.6 Sol by −0.01 (adjusted p-values 1).
4. **In system B, no small model beats always trying for a first down,** once the adjustment allows for 21 comparisons: 7 models times 3 systems. In system C, five small models give up less than 2.17, but none passes the adjustment. In system D, Ministral 8B and Qwen 2.5 7B pass.

The small models lean on one action. Given the game situation only, 83% of their valid replies try for a first down; Command R7B tries in 96%. The best action, by nfl4th, is to try for a first down on only 23 of the 50 plays. The large models try in 33% to 41% of replies.

![Figure 1](figures/fig3_kind.png)

**Figure 1** splits the results of systems B and E into close and clear plays.

Each dot is a model's average. Each vertical bar is its 95% range, computed on the 25 plays of that kind alone; the next section explains the ranges.

On a close play the two best actions differ by less than 2 points; on a clear play, by 5 or more. On close plays every model gives up under 1 point on average, and so does always trying for a first down (0.45). On clear plays the small models give up 2.3 to 5.4 points and the large models almost nothing. The clear plays separate the models.

## How sure the results are

Each average depends on which 50 plays we drew. To measure that dependence, we drew 50 plays at random from our 50, with replacement, and averaged a model's replies on them. We repeated the draw 10,000 times and kept the middle 95% of the averages as the model's 95% range. The three replies to one play stay together, because they are not independent; Appendix B explains why.

- **The large models are clearly under the critical value.** Their ranges run from 0.02 to at most 0.30 points, in both systems.
- **Two small models are under it on our plays, but not clearly.** In system C, Qwen 2.5 7B gave up 0.95 points (range 0.17 to 2.07) and Ministral 8B 0.91 (range 0.15 to 2.03). Both ranges include 1.0.
- **In system B, no small model's range lies wholly under 1.0.** Gemma 3 4B comes closest, at 0.63 to 2.43.
- **In system D, one small model is clearly under it.** Ministral 8B gave up 0.20 points, with a range of 0.08 to 0.34. System D prints the answer, though, so this shows that Ministral 8B reads numbers well, not that it judges football.

![Figure 2](figures/fig1_size.png)

**Figure 2** shows each small model's average in systems B, C and D, in order of size. Each vertical bar is the model's 95% range over the 50 plays. Larger models do not reliably give up less. In system B, Gemma 3 4B, with 4.3 billion parameters, gives up less than any of the four larger models.

## Cost and time

OpenRouter, a service that passes each call to a company that runs the model, carried all our calls. We priced each call's tokens at the rate OpenRouter listed on 10 November for that company. A token is a piece of a word, the unit a model reads and writes. For the large models OpenRouter also reports the billed cost, and it matches our figure to the tenth of a cent.

| Model | Cost per 1,000 decisions, US dollars | Median seconds per call | Nine calls in ten finish within, seconds |
|---|---|---|---|
| Seven small non-reasoning models | 0.01 to 0.04 | 0.5 to 2.9 | 1.1 to 3.6 |
| GPT-5.6 Sol | 2.81 | 4.0 | 35.3 |
| Claude Opus 5.5 | 7.46 | 5.1 | 36.5 |

A large model costs 70 to 750 times as much per decision as a small one. Even so, 1,000 decisions by Claude Opus 5.5 cost under $8.

Systems A, C and D also need nfl4th's numbers before each decision. nfl4th runs free on our laptop, which has an Intel Core i7-12700H processor. A call takes about 1.7 seconds, plus about 0.003 seconds per play. The first call of a session takes 2 to 3 seconds longer, because nfl4th downloads the game schedule. So a small model's decision in system C or D takes about 2 to 5 seconds, most of it in nfl4th.

![Figure 3](figures/fig2_cost.png)

**Figure 3** sets each model's win probability given up in systems B and E against its cost per 1,000 decisions. Each vertical bar is the model's 95% range over the 50 plays; the cost has no range, because we measured it directly. The cost axis is logarithmic: each step is ten times the one before.

## Do the rationales support the decisions?

Every reply gives an action and a rationale. The prompt asks for a short explanation of the choice in at most three sentences, and the replies average about 52 words. A rationale is not the working of a reasoning model; the small models here write no working. The scores above judge only the action. We examined the rationales in five ways.

**Does the rationale argue for the chosen action?** A second model, gpt-oss-120b, an open-weight model from OpenAI, read each rationale and named the action it argues for. We call it the judge. It saw only the rationale and the offered actions, so it could neither copy the model's choice nor substitute its own view.

Joseph Catanzarite labeled four sets of 50 rationales by hand: two to check the judge, and two to check the facts program described below.

For the judge, our validation criterion was that it had to agree with him at least 90% of the time, that is, on at least 45 of the 50 rationales in each set. The judge agreed on 50 and 45 rationales in the first and second sets, respectively. By the judge, 3,039 of the rationales in the small models' 3,068 valid replies (99%) argue for the model's own choice.

That share says nothing about whether the choice follows from the numbers. System D shows the gap most starkly. Its prompt prints nfl4th's win probability for each action, so the best action carries the largest number, and every reply should be right. Yet 451 of the small models' 1,041 valid replies in system D (43%) chose another action.

The wrong decisions share one pattern: 416 of the 451 try for a first down. Where a punt is best, the models chose wrongly in 257 of 308 replies. Where trying for a first down is best, they did so in only 32 of 481. Three models try for a first down in 94% to 98% of their system D replies: Llama 3.2 3B, Llama 3.1 8B and Command R7B. Ministral 8B, the best reader of the numbers, errs in 26 of 150.

The rationales suggest why. Of the 451 wrong decisions, 317 cite no percentage at all: the model ignored the numbers. Another 82 cite only the number of the action they chose. Of these, 39 call it a chance of success, as in "a reasonable chance of making a first down (44.8%)". They read a win probability as the chance that the play works. Only 46 compare two or more of the printed numbers.

So we can name three causes. The models lean strongly toward trying for a first down, leave the numbers unread, and misread win probabilities as success rates. What drives the lean is not yet clear. The prompt always lists trying for a first down first, so position alone could draw the choice. Reordering the actions in the prompt would test that.

**Are the facts a rationale states true?** A program compares each fact a rationale states with the prompt: the score, field position, down and distance, quarter and time. On the first facts set it scored 41 of 50, which exposed three faults. After we fixed them, it met the same criterion on the second set, 45 of 50.

Of the small models' 1,891 replies that state a fact, 116 state a wrong one (6%). Llama 3.2 1B states a wrong fact in 66 of its 233 such replies (28%); no other model exceeds 6%. Replies with a wrong fact give up 2.57 points on average, against 1.58 for the rest.

**Does writing the rationale before the decision make the decision more accurate?** The prompt asked for the action first, so each model wrote its rationale after its choice. We reran all 3,150 calls with the rationale first.

The win probability given up rose from 1.72 to 1.97 points per reply. Matched play by play, the rise is 0.24 points (95% range 0.14 to 0.35). Gemma 3 4B, Qwen 2.5 7B and Llama 3.1 8B normally change 3% to 8% of their decisions from one run to the next. With the rationale first, they changed 15% to 27%, and all three gave up more.

**Does a model reuse a rationale on different plays?** A rationale repeated word for word on two plays cannot fit either one. Llama 3.2 1B repeats a rationale in 17% of its valid replies, and in 38% if we ignore the numbers in it. One of its rationales appears on 8 plays and claims that a field goal can score a touchdown. Llama 3.1 8B, Ministral 8B and both large models never repeat one.

**Can a small model on our own machine replace the judge?** We tried a natural-language inference model, DeBERTa-v3-base, with 184 million parameters. It agreed with the hand labels on only 37 and 40 of the two sets of 50, short of the 45 required. A rule that always answers "try for a first down" agrees on 42 of the first 50. So we still need the larger judge.

## Limits

1. **The reference model has its own error.** We score against nfl4th, not against the truth. Brill, Yurko and Wyner[^1] found that on 44% of fourth downs the two best actions differ by less than 1 point. On those plays, their model is confident of the better action only about 20% of the time. That is why the critical value is 1.0 and not lower.
2. **Fifty plays are few.** Only differences that survive the Holm adjustment are beyond luck, and two small models' ranges straddle the critical value.
3. **The large models ran differently.** Neither accepts a temperature, the setting that controls how much replies vary, so each ran at its default. The small models ran at 0.7. The large models could also reason before replying, within 16,000 tokens.
4. **We chose the large models' tests after a first look at their scores.** Their p-values are therefore less firm than the small models' tests, which we fixed in advance.
5. **One person labeled the rationales.** Lu Zhu is labeling the judge's second set independently, so we will learn how often two people agree.
6. **Prices date from 10 November.** The small models ran on 8 November, so a price change between those dates would not show.

## What remains

1. **Lu Zhu's labels:** they will give a fair target for the judge's agreement.
2. **A run on a Colab graphics processor:** one small reasoning model on hardware we control, for time and hardware figures. It would take about 2½ to 3 hours, mostly waiting.
3. **Two paused tests:** asking for structured claims, and changing one fact of a play to see whether the rationale follows. Both wait until the next report.
4. **Small reasoning models:** open-weight models that work through a problem before they answer. Five of them are now answering 200 plays, which include the 50 of this report. The next report will cover them, with every system on all 200 plays.

## Appendix A: the models

| Model | Size, billions of parameters | Open weights | Licence |
|---|---|---|---|
| Llama 3.2 1B | 1.24 | yes | Llama 3.2 Community License |
| Llama 3.2 3B | 3.21 | yes | Llama 3.2 Community License |
| Gemma 3 4B | 4.30 | yes | Gemma Terms of Use |
| Qwen 2.5 7B | 7.62 | yes | Apache 2.0 |
| Command R7B | 8.03 | yes | Creative Commons Attribution-NonCommercial 4.0, no commercial use |
| Llama 3.1 8B | 8.03 | yes | Llama 3.1 Community License |
| Ministral 8B | 8.8 | yes | Apache 2.0 |
| Claude Opus 5.5 | not published | no | Proprietary |
| GPT-5.6 Sol | not published | no | Proprietary |

Anyone may download a model with open weights and run it on their own computer. The two large models run only on their makers' services. Ministral 8B's files hold 8.92 billion parameters, but 0.4 billion of them encode images, which our text prompts never use.

## Appendix B: how we report uncertainty

Every result in this report rests on 50 plays and a few replies to each. A different set of plays, or another run of the same models, would give somewhat different numbers. This appendix explains how we measure that uncertainty and how to read it.

Two words recur. A call is one request to a model; its reply is what the model sends back. A reply is valid when it names one offered action in the required format, and only valid replies enter the averages.

### B.1 Why we count each play, not each reply, as one piece of evidence

Each model answered every play three times, so it has 150 calls, and up to 150 valid replies, in each system. The three replies to one play are not three separate pieces of evidence. They answer the same situation, so they usually agree. Counting them as independent would be like asking one person the same question three times and calling it a survey of three people.

So we first average each play's valid replies into one number per play. The 50 per-play numbers are the evidence. When we redraw at random to measure uncertainty, we redraw whole plays, keeping all the replies to a play together. Counting the 150 replies as independent would make every range too narrow.

### B.2 The 95% range of an average

A model's average is its win probability given up, over its valid replies on the 50 plays. To see how much that average depends on which plays we drew, we follow three steps.

1. Draw 50 plays at random from our 50, with replacement, so some plays appear twice and some not at all.
2. Average the model's valid replies on the drawn plays; a play drawn twice counts twice.
3. Repeat 10,000 times, and keep the middle 95% of the averages as the 95% range.

Statisticians call this a bootstrap. For example, Qwen 2.5 7B gave up 0.95 points in system C, with a 95% range of 0.17 to 2.07. The range includes the critical value of 1.0, so 50 plays cannot show whether this model is reliable.

### B.3 Comparing two sets of decisions

A comparison sets two sets of decisions side by side on the same plays: one model in two systems, or one model against a baseline. Pairing by play removes a large source of noise, because some plays are hard for every system and some are easy.

1. On each play, average the model's valid replies in each of the two systems.
2. Subtract one play's average from the other, which gives one difference per play.
3. Average the 50 differences.

Take Qwen 2.5 7B in system C against system B. It gave up less in C on 19 plays, more on 7, and the same on 24. The average difference is −1.35 points; a minus sign means it gave up less in C.

**The 95% range of a difference** comes from the same bootstrap as in B.2, applied to the 50 differences. For Qwen it runs from −2.28 to −0.56. It excludes zero, so the direction of the change is clear on these plays.

**The p-value** asks how often luck alone would give a difference this large. If system C made no difference, each play's difference would be as likely positive as negative. A sign-flip test uses that idea.

Here is an invented example with three plays, whose differences are −1.0, −0.6 and +0.4. Their sum is −1.2. Flipping the signs in every possible way gives eight sums: 2.0, 1.2, 0.8, 0, 0, −0.8, −1.2 and −2.0. Four of the eight lie at least 1.2 from zero, so the p-value is 4 in 8, or 0.5. Three plays are far too few to rule out luck.

With 50 plays there are too many sign patterns to list, so the test draws 20,000 of them at random. The p-value is the share at least as far from zero as the real result. For Qwen it is 0.0016.

We chose this test over the more common t-test for one reason. The t-test assumes that the differences roughly follow a bell-shaped curve. Ours do not: for Qwen, 24 of the 50 are exactly zero, and a few are large. The sign-flip test makes no such assumption.

### B.4 Allowing for many comparisons: the Holm adjustment

Each p-value guards against luck in one comparison. But we made many. The main set compares 7 models in 3 pairs of systems, 21 comparisons in all. At a cutoff of 0.05, about one in twenty comparisons would pass by luck alone, so 21 comparisons could produce a false pass.

The Holm adjustment allows for this. It sorts the 21 p-values from smallest to largest. It multiplies the smallest by 21, the next by 20, and so on; an adjusted value never falls below the one before it. In the main set, Ministral 8B's change from system B to D has the smallest p-value. Qwen's 0.0016 is second, so it becomes 0.0016 × 20 = 0.032, still under 0.05. Command R7B's 0.004 is third and becomes 0.081, so it no longer passes.

We adjust each set of tests on its own. Phase 1 fixed four sets of 21 before seeing any score. They compare systems with each other, and each system with a random pick, on all 50 plays and on the 25 clear plays alone. Phase 2 added 21 comparisons with always trying for a first down, fixed before we computed them. We chose the 10 tests of the large models after a first look at their scores, so their adjusted p-values are less firm.

### B.5 How to read the results

| What the report shows | What it means |
|---|---|
| A model's 95% range lies wholly under the critical value of 1.0 | The model is reliable, even allowing for which plays we drew |
| The range includes 1.0 | Fifty plays cannot tell whether the model is reliable |
| The 95% range of a difference excludes zero | The direction of the change is clear on these plays, before allowing for many comparisons |
| An adjusted p-value under 0.05 | The difference is beyond luck, even allowing for many comparisons |
| A p-value under 0.05 that rises above 0.05 after adjustment | The difference could be one of the passes that luck produces among many comparisons |

### B.6 What the uncertainty leaves out

The ranges and p-values cover two sources of variation: which plays we drew, and how a model's replies vary from run to run. They leave out the error of nfl4th itself, the model we score every decision against. On close plays that error can exceed the difference between the two best actions (the first item under Limits). They also leave out other prompt wordings and other seasons.

### B.7 Settings

Each range uses 10,000 redraws, and each p-value 20,000 sign patterns. The random choices of plays and of signs start from a fixed number, 20261110, called a seed, so every rerun gives the same numbers. With 20,000 patterns, the smallest possible p-value is 1 in 20,001, about 0.00005; the report prints any value under 0.001 as "under 0.001". The test and the adjustment are in `score_trial.py`, and the ranges of averages in `ranges/play_ranges.py`.

## Appendix C: where the files are

Everything is in the team repository, in `checkpoint7/nfl-fourth-down/` on the `checkpoint7` branch. The large models' replies are in `results/trial_large.jsonl`, scored by `large/score_large.py`. The baselines are in `baseline/`, the ranges in `ranges/`, cost and time in `costs/` and the model facts in `models/`. The checks on rationales are in `judge/`, `facts/`, `reason_first/`, `reasons/` and `nli/`, and the figures in `figures/`. Each script writes its table to `results/`, and each folder's notes file, called README, says how to rerun it.

[^1]: Ryan S. Brill, Ronald Yurko and Abraham J. Wyner, "Analytics, have some humility: a statistical view of fourth-down decision making", arXiv:2311.03490, version 6, 2025.
