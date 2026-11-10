# Does knowing the success probabilities of a field goal attempt and a first down attempt improve a model's fourth-down decisions?

Joseph Catanzarite, with Claude Sonnet as research partner. Draft of 10 November 2026, for Ian's review on Friday 13 November. It adds two large models, a comparison with always trying for a first down and an appendix on whether each model's written reason supports its decision.

Using NFL fourth downs for this study was Lu Zhu's idea. Lu wrote the oil-work cases and answer key, and this study follows that design.

## Executive summary

**What we did:** After the oil-well cases, we turned to NFL fourth-down plays. Does adding the success probabilities or the win probabilities associated with each action let a smaller model decide more reliably on the best action?

**How we did it:** Seven small models (1.2 to 8.8 billion parameters) chose actions on 50 plays from 2026, three times per condition. The first condition gives the game situation only. The second adds the field goal and first down success probabilities. The third adds each offered action's associated win probability instead. We scored each choice by the win probability it gives up. That is the best action's chance of winning minus the chosen action's, as nfl4th, a football model, estimates them.

**Main results:** With the actions' success probabilities added, six of the seven models gave up less win probability on average. Giving up less means that, on average, the model's choices are more consistent with the best action. Across the seven models, the average share of choices that named the best action rose from 49% to 62%.

A fixed rule sets the bar higher than chance. Always trying for a first down gives up 2.17 points, because that action is best on 23 of the 50 plays. With the game situation only, the seven models average 2.16, no better than the rule. With the actions' success probabilities, five models give up less than the rule. After the Holm adjustment, none does so by more than luck would explain.

Two large models, Claude Opus 5.5 and GPT-5.6 Sol, gave up only 0.10 to 0.17 points, far under the critical value. They did not need the actions' success probabilities: with them, neither changed by more than 0.02 points. Both beat always trying for a first down by about 2 points.

A model counts as reliable if, on average, it gives up less win probability than a critical value, here arbitrarily set to one percentage point. With the game situation only, no model was reliable, i.e. gave up less than the critical value of one percentage point of win probability. With the actions' success probabilities added, Qwen 2.5 7B and Ministral 8B were reliable. Only Qwen 2.5 7B gave up so much less that luck alone would rarely explain it. Fifty plays cannot settle whether the two are reliable, though: the 95% range of each average includes the critical value.

## What we ran

1. **Plays:** We chose 50 plays. 25 are close: the two best actions differ in win probability by less than 2 percentage points. 25 are clear: they differ by 5 or more.
2. **Actions:** 25 of the 50 plays offer two actions (try for first down, attempt field goal). The other 25 add the punt.
3. **Models:** We used the seven small models from the oil work. They range from 1.2 to 8.8 billion parameters (the model's learned weights).
4. **Conditions:** Each play runs in three conditions. The table below names them and says what each prompt holds.
5. **Calls:** 50 plays × 3 conditions × 7 models × 3 seeds make 3,150 calls at temperature 0.7. A seed fixes a model's random choices, so three seeds give three answers per play. Together the calls cost under $0.10.

| Condition | What the prompt holds |
|---|---|
| Game situation only | The quarter, time left, down and distance, field position and score. |
| Game situation plus actions' success probabilities | The game situation, plus the probability of making the first down and the probability that the field goal is good. |
| Game situation plus actions' win probabilities | The game situation, plus the probability of winning after each offered action (try for a first down, attempt a field goal and, when offered, punt), as nfl4th estimates it. |

## Results

Each model chose one action on each play: try for a first down, attempt a field goal, or punt. We scored each choice against a reference model, nfl4th, an open-source model that estimates the chance of winning after each action. A model's score is the win probability its choice gives up: the best action's chance of winning minus the chosen action's. Example: if the best action gives a 47.2% chance of winning and the model's choice gives 45.1%, the choice gives up 2.1 percentage points. Less is better.

Table 1 gives the win probability each model gave up, on average over its valid replies, in percentage points, on all 50 plays. A valid reply names one of the play's actions in the required format; Limits, item 3, gives the counts.

| Model | Size (billions) | Game situation only | Game situation plus actions' success probabilities | Game situation plus actions' win probabilities | Invalid replies (of 450) |
|---|---|---|---|---|---|
| Llama 3.2 1B | 1.24 | 2.93 | 2.25 | 2.82 | 76 |
| Llama 3.2 3B | 3.21 | 2.61 | 2.33 | 1.85 | 0 |
| Gemma 3 4B | 4.3 | 1.40 | 1.89 | 0.93 | 0 |
| Qwen 2.5 7B | 7.6 | 2.30 | 0.95 | 1.25 | 0 |
| Command R7B | 8.0 | 2.30 | 1.78 | 2.04 | 0 |
| Llama 3.1 8B | 8.0 | 1.58 | 1.15 | 2.09 | 6 |
| Ministral 8B | 8.8 | 2.03 | 0.91 | 0.20 | 0 |
| **Average of the seven** | | **2.16** | **1.61** | **1.60** | |

Fixed rules give a scale. They never read a prompt: each one always picks the same action or picks at random, so its result is the same in every condition. These figures therefore apply to every column of Table 1.

On the same 50 plays, a random pick gives up 3.63 percentage points, and always trying for a first down gives up 2.17. Always attempting a field goal gives up 5.63, and always punting, on the 25 plays that offer a punt, gives up 4.34. The coaches' actual play, from the real games, gives up 0.28 points: they took the reference model's best action on 39 of 46 plays.

### Do the actions' success probabilities help at a given size?

With them, six of seven models give up less. Gemma 3 4B is the exception: it gives up 1.89 points with the actions' success probabilities, against 1.40 with the game situation only.

To tell a real improvement from luck, we compare a model's two conditions play by play. Command R7B shows the idea. With the actions' success probabilities, it gave up less on 9 plays, more on none, and the same on 41. If they made no difference, each change would be as likely to go up as down, like a coin toss. Nine tosses all landing the same way happen about 4 times in 1,000, so the p-value is 0.004.

Our test also weighs the size of each change. We made 21 such comparisons: 7 models, each with 3 pairs of conditions. With that many, a few small p-values appear by luck alone. So the Holm adjustment raises each p-value to allow for the number of comparisons. We call an improvement clearly beyond chance when its adjusted p-value is under 0.05, the usual cutoff. Command R7B's rises to 0.081, so it does not count; Qwen 2.5 7B's rises from 0.002 to 0.032, so it does.

Each line below gives a 95% interval: the range of average changes the data support. An interval that includes zero cannot rule out no change. Each change is the figure with the actions' success probabilities minus the figure with the game situation only. So a negative change means the model gave up less.

- Qwen 2.5 7B gave up 0.95 points with the actions' success probabilities and 2.30 with the game situation only. The change is −1.35 (95% interval −2.28 to −0.56). Its adjusted p-value, 0.032, is the only one of the seven under 0.05. On the 25 clear plays alone, the two figures are 1.51 and 4.15.
- Command R7B changed by −0.52 (−1.04 to −0.13). The adjusted p-value is 0.081.
- Ministral 8B changed by −1.12 (−2.07 to −0.08). The adjusted p-value is 0.43.
- Gemma 3 4B changed by +0.50 (−0.38 to 1.49). The adjusted p-value is 1.

### Does it lower the size needed?

The project's second question asks for the smallest model that gives up less than the critical value, on average. Among our seven models, the actions' success probabilities lower that size. With the game situation only, no model gives up less than 1.0 percentage point. With the actions' success probabilities, Qwen 2.5 7B (7.6 billion parameters, 0.95) and Ministral 8B (8.8 billion, 0.91) do.

Size alone predicts little. With the game situation only, Gemma 3 4B gives up less than Qwen 2.5 7B (1.40 against 2.30). Llama 3.1 8B (1.15) and Command R7B (1.78) stay above the critical value even with the actions' success probabilities. Our largest model has 8.8 billion parameters. So with the game situation only, a reliable model must be larger than that, and we cannot say how much larger.

### How sure the averages are

Each average in Tables 1 and 2 depends on which 50 plays we drew. To measure how much, we drew 50 plays at random from our 50, with replacement, and averaged a model's replies on them. We repeated this 10,000 times and kept the middle 95% of the averages as the range. The three runs of a play stay together, because they are not independent.

- **The two small models under the critical value are not clearly under it.** With the actions' success probabilities, Qwen 2.5 7B gave up 0.95 points (95% range 0.17 to 2.07). Ministral 8B gave up 0.91 (0.15 to 2.03). Both ranges include 1.0.
- **The two large models are clearly under it.** In both conditions, their ranges run from 0.02 to at most 0.30 points.
- **With the game situation only, no small model's range lies wholly under 1.0.** Gemma 3 4B comes closest, at 0.63 to 2.43.

![Figure 1](figures/fig1_size.png)

Figure 1 shows each small model's average with its 95% range, in each condition, in order of size. Larger models do not reliably give up less: Gemma 3 4B with the game situation only gives up less than any of the four larger models.

### What the actions' win probabilities show

This condition shows each offered action's probability of winning, so the largest number marks the best action. A good score here proves little, as it only requires the model to choose the action with the highest win probability. With the actions' win probabilities, Ministral 8B gives up only 0.20 points (adjusted p-value 0.001 against the game situation only). Llama 3.1 8B gives up more: 2.09 points with the actions' win probabilities, against 1.58 with the game situation only. We report this condition as a check on whether a model can read numbers, not as a test of judgment.

### Against chance

We also compared each model with a random pick among the offered actions. On each play, a random pick gives up some win probability on average. On play c01, trying for a first down gives a 56.1% chance of winning, and attempting a field goal gives 56.9%. So a random pick gives up 0.42 points on average.

We compared what each model gave up with that figure, play by play, using the same test as above. Before the adjustment, 19 of the 21 model-and-condition results beat a random pick. Llama 3.2 1B does not, with the game situation only or with the actions' win probabilities. After the adjustment, 18 do, because Llama 3.2 3B with the game situation only drops out.

The coaches' actual plays beat a random pick by far more. They gave up 0.28 points on average, against 3.57 for a random pick on the same 46 plays (p-value under 0.001).

### Against always trying for a first down

A random pick is a low bar. Trying for a first down is the best action on 23 of the 50 plays, a field goal on 12 and a punt on 15. So a rule that always tries gives up only 2.17 points. That is about the 2.16 the seven models average with the game situation only.

The models lean the same way. With the game situation only, 83% of valid replies try for a first down; Command R7B tries in 96%. With the actions' success probabilities, the share falls to 63%. With the actions' win probabilities, it returns to 83%.

We compared each model and condition with the rule, play by play, with the same test as above. The Holm adjustment runs over these 21 comparisons. We fixed the rule and the test before we saw the results.

- **Game situation only:** No model beats the rule after the adjustment. Before it, Gemma 3 4B (1.40 points, p-value 0.042) and Llama 3.1 8B (1.58, p-value 0.034) do.
- **Game situation plus actions' success probabilities:** Five models give up less than 2.17, but none passes after the adjustment. Qwen 2.5 7B gives up 0.95 (p-value 0.025, adjusted 0.42). Ministral 8B gives up 0.91 (p-value 0.017, adjusted 0.31).
- **Game situation plus actions' win probabilities:** Two models pass. Ministral 8B gives up 0.20 (adjusted p-value 0.001), and Qwen 2.5 7B gives up 1.25 (adjusted p-value 0.049).

So Qwen 2.5 7B's gain from the actions' success probabilities is beyond chance against its own game-situation-only replies. Fifty plays cannot yet show that it beats a model that always tries.

### Large models: systems E and F

Ian asked for two more systems, both large proprietary models. System E gets the game situation only, and system F adds the actions' success probabilities. We ran Claude Opus 5.5 and GPT-5.6 Sol on the same 50 plays, three times per condition. Neither model accepts a temperature, so each ran at its default. Both reason before they answer, so we raised the output limit from 1,500 to 16,000 tokens.

All 600 replies were valid. Table 2 gives the win probability each model gave up, in percentage points as in Table 1. It also gives the share of replies that chose the best action, and the share that tried for a first down.

| Model | Game situation only (E) | Game situation plus actions' success probabilities (F) | Best action chosen (E, F) | Tried for a first down (E, F) |
|---|---|---|---|---|
| Claude Opus 5.5 | 0.10 | 0.12 | 91%, 88% | 41%, 38% |
| GPT-5.6 Sol | 0.17 | 0.16 | 88%, 85% | 35%, 33% |
| Seven small models, average (B, C) | 2.16 | 1.61 | 49%, 62% | 83%, 63% |
| System A: nfl4th, highest win probability | 0.00 | 0.00 | 100%, 100% | 46%, 46% |

System A is Ian's reference system: nfl4th alone, picking the action with the highest win probability. It gives up 0 points by construction, because nfl4th is what we score against. We kept only plays where our local run of nfl4th and its published estimates agree on the best action (Limits, item 4). So either version gives the same 0. It needs no language model and no run.

1. **Both pass the critical value** of 1.0 point in both conditions, by a wide margin.
2. **The actions' success probabilities add nothing.** Claude changes by +0.02 points and GPT by −0.01 (adjusted p-values 1).
3. **Both beat always trying for a first down,** by about 2 points (adjusted p-values 0.002 or less). They try for a first down in about a third of replies, where the small models try in 83%.
4. **Both give up less than the coaches,** who gave up 0.28 points on 46 plays. The gap is 0.12 to 0.20 points, which luck could explain (adjusted p-values 0.58 to 1).
5. **On the 25 clear plays,** they give up 0.00 to 0.08 points; nearly all their loss comes on close plays.

![Figure 3](figures/fig3_kind.png)

Figure 3 splits the game-situation-only results into close and clear plays. On close plays, every model gives up under 1 point, and so does always trying for a first down (0.45). On clear plays, the small models give up 2.3 to 5.4 points and the large models almost nothing. So the clear plays, where one action is far better, separate the models.

The run cost $3.08: $0.0075 per call for Claude and $0.0028 for GPT. A call took 11 to 12 seconds, against under $0.00003 per small-model call. We chose the 10 tests in this section after a first look at the scores, so the p-values here are less firm than those above.

### Cost and time per decision

Each call records its tokens and elapsed time. We priced the tokens at the rate of the host each model ran on, as OpenRouter listed it on 10 November. For the two large models, OpenRouter also reports the billed cost, and the computed and billed totals agree to the tenth of a cent.

| Model | Cost per 1,000 decisions (US dollars) | Median seconds per call | 90th-percentile seconds per call | Given up, game situation only |
|---|---|---|---|---|
| Seven small models | 0.01 to 0.04 | 0.5 to 2.9 | 1.1 to 3.6 | 1.40 to 2.93 |
| GPT-5.6 Sol | 2.81 | 4.0 | 35.3 | 0.17 |
| Claude Opus 5.5 | 7.46 | 5.1 | 36.5 | 0.10 |

Per 1,000 decisions, GPT-5.6 Sol costs $2.81 and Claude Opus 5.5 costs $7.46, against 1 to 4 cents for a small model. In exchange, a large model gives up at most one eighth as much win probability as the best small model. Even so, 1,000 decisions by Claude Opus 5.5 cost under $8. A large model usually answers in 4 to 5 seconds, but one call in ten takes over 35.

Systems A, C and D also need nfl4th's numbers before each decision, so its time belongs to them. nfl4th runs on our computer, a laptop with an Intel Core i7-12700H, so it charges no fee. After loading, one call on our 50 plays took 1.8 seconds. One call on all 1,883 fourth downs of the season took 6.9 seconds.

So a call has a fixed part of about 1.7 seconds, and each play adds about 0.003 seconds. The first call of a session took 2 to 3 seconds longer, because nfl4th downloads the game schedule from the internet. A small model's decision with nfl4th's numbers therefore takes about 2 to 5 seconds, most of it in nfl4th.

![Figure 2](figures/fig2_cost.png)

Figure 2 sets each model's win probability given up, with the game situation only, against its cost per 1,000 decisions. The cost axis is logarithmic: each step is ten times the one before. The large models cost 70 to 750 times as much per decision and sit far below the critical value.

### The models

Table 3 gives each model's size, how its host stores the weights, and its licence. Size is the number of parameters, the model's learned weights. Quantization is the number format the host stores them in; bf16 uses 16 bits per weight and fp8 uses 8. OpenRouter names it for only three of our hosts.

| Model | Size (billions of parameters) | Quantization on our host | Open weights | Licence |
|---|---|---|---|---|
| Llama 3.2 1B | 1.24 | not stated | yes | Llama 3.2 Community License |
| Llama 3.2 3B | 3.21 | bf16 | yes | Llama 3.2 Community License |
| Gemma 3 4B | 4.30 | bf16 | yes | Gemma Terms of Use |
| Qwen 2.5 7B | 7.62 | not stated | yes | Apache 2.0 |
| Command R7B | 8.03 | not stated | yes | CC BY-NC 4.0, no commercial use |
| Llama 3.1 8B | 8.03 | fp8 | yes | Llama 3.1 Community License |
| Ministral 8B | 8.8 | not stated | yes | Apache 2.0 |
| Claude Opus 5.5 | not published | not stated | no | Proprietary |
| GPT-5.6 Sol | not published | not stated | no | Proprietary |

All seven small models have open weights, so a team could run them on its own computer; Command R7B's licence bars commercial use. The two large models can be used only through their makers' services, and their makers publish neither size. Ministral 8B's weights files hold 8.92 billion parameters, but 0.4 billion of them encode images, which our text prompts never use.

## Limits

1. **Sample size:** For Qwen 2.5 7B, the actions' success probabilities cut the win probability given up by more than luck would explain. It passes even after the Holm adjustment, which allows for running 21 comparisons at once. Two more models, Command R7B and Ministral 8B, have p-values under 0.05 before the adjustment, but not after it. Fifty plays leave the rest uncertain: 12 of the 21 comparisons between conditions have a 95% interval that includes zero.
2. **Meaning of the scores:** They measure agreement with the reference model. We do not know that model's own error.
3. **Invalid replies:** 82 of 3,150 replies were invalid (2.6%). Llama 3.2 1B wrote 75 action names that no case offered, mostly "run for first down". It also wrote 1 reply that was not valid JSON (the code format the prompt requires). Llama 3.1 8B wrote 6 replies that were not valid JSON. The scope treats an invalid reply as its own outcome, so our averages skip it. If each counts as the worst offered action, Llama 3.2 1B gives up 4.49 points instead of 2.93 with the game situation only.
4. **The reference model did not reproduce itself:** Our local run of nfl4th differs from the published estimates. On field goals the gap averages 0.24 percentage points and reaches 4.0. The best action differs on 56 of 1,847 plays. We therefore kept a play only if both sources agree on three things. They are the offered actions, the best action, and close or clear. That leaves 921 of the 1,004 close and clear plays to draw cases from. The scope planned to draw from all 1,004.
5. **Settings:** Temperature 0.7, seeds 1 to 3 and 1,500 output tokens come from the oil run of the same models. The scope does not state them.
6. **Many tests:** We ran 84 tests in four sets of 21. The sets hold the two kinds of test above, on all 50 plays and on the 25 clear plays alone. The Holm adjustment works within each set, and we fixed the sets before we saw the scores. Suppose only the seven tests of the actions' success probabilities against the game situation only formed a set. Then Command R7B's improvement would also pass (adjusted p-value 0.025, against Qwen 2.5 7B's 0.011).

## Decisions for the group

1. **The critical value:** How much win probability may a reliable model give up, on average? We set 1.0 percentage point arbitrarily. At 1.5, Gemma 3 4B gives up less than the critical value with the game situation only. The smallest reliable model would then have 4.3 billion parameters with the game situation only. With the actions' success probabilities, it would have 7.6 billion. So the actions' success probabilities would no longer lower the size needed.
2. **Larger models:** Should we add models between 9 and 30 billion parameters? They would show the smallest model that gives up less than the critical value with the game situation only. Today we know only that it is larger than 8.8 billion. The two large models pass easily, but their makers do not publish their sizes.
3. **More plays:** Should we run more plays? 921 plays qualify, so there is room for more. Running 200 would cost under $0.50 and would make most 95% intervals about half as wide.

## Where the files are

Everything is in the team repository, in `checkpoint7/nfl-fourth-down/` on the `checkpoint7` branch. The 50 cases are in `cases/`, and the raw replies are in `results/trial.jsonl`. The scorer is `score_trial.py`, and Table 1 and every test result above are in `results/scores.md`. The large-model replies are in `results/trial_large.jsonl`, scored by `large/score_large.py` into `results/large_scores.md`. The comparison with always trying is `baseline/always_try.py`, and its table is in `results/always_try_scores.md`. Pull requests #47 to #52 built this folder under `checkpoint6`. It now sits under `checkpoint7`, where the project continues.

The appendix's work is in the same folder. The judge is in `judge/` (pull request #57), the facts check in `facts/` (pull requests #58 and #59), the reason-first rerun in `reason_first/` (pull request #58), the inference test in `nli/` and the count of repeated reasons in `reasons/`. Cost and time are computed by `costs/cost_time.py`, and nfl4th's time by `costs/time_nfl4th.py`. The model facts are in `models/model_facts.json`. The ranges are computed by `ranges/play_ranges.py`. The figures are drawn by `figures/make_figures.py`. Each folder's README says how to rerun it.

## Appendix: does a model's reason support its decision?

Every reply gives an action and a short reason, of about 52 words. The scores above judge only the action. This appendix asks three questions about the reason. Does it argue for the chosen action? Are the facts it states about the play true? And does asking for the reason before the action change the decision? It also tests a cheaper way to answer the first question.

### A.1 Does the reason argue for the chosen action?

A second model, the judge, read each reason and named the action it argues for, or "unclear". The judge is gpt-oss-120b, an open-weight model from a family the trial did not test. It saw only the reason and the offered actions. So it could neither simply agree with the model's choice nor substitute its own view of the play. A program could not do this job, because two in three reasons name more than one action.

Joseph Catanzarite labeled two sheets of 50 reasons by hand. The question was: does the reason argue for the model's choice? The judge's numbers count only if it agrees with him on at least 45 of 50 reasons per sheet. The limit of 45 is set arbitrarily.

| Sheet | Which 50 reasons it holds | Judge agrees on the yes/no question |
|---|---|---|
| 1 | By a fixed rule, from all reasons | 50 of 50 |
| 2 | 29 the judge flagged, 21 it did not | 45 of 50 |

The judge passes on both sheets. It reads every reason twice and gives the same verdict on 3,061 of 3,068.

**Result:** 3,039 of 3,068 reasons (99%) argue for the action the model chose. A reason almost always supports its own decision.

That share says nothing about whether the reason's numbers support the decision. In the condition with the actions' win probabilities, a program looked up each percentage a reason cites among the numbers the prompt printed. 118 reasons cite figures that the program can compare. In 40 of them, the figures favor a different action than the one chosen. Command R7B accounts for 20 of the 40. Those 40 replies give up 3.39 percentage points on average, against 0.24 for the 78 whose figures favor their choice.

### A.2 Are the facts a reason states about the play true?

Each prompt gave five facts: the quarter, time left, down and distance, field position and score. A program finds statements of those five kinds in each reason and compares them with the prompt. It makes no model call. For example, on a play where the team trails by 7, "since we're down 14 points" is a wrong fact.

The program counts only statements that give a value, such as "own 24-yard line", "down by 7" or "tied". It skips statements about a later moment, such as "a field goal gives us a 3-point lead", because those are predictions.

Joseph Catanzarite checked the program against hand labels twice, with the same limit of 45 of 50:

1. On sheet 1, Joseph Catanzarite judged it right on 41 of 50, so it failed. His labels exposed three faults, and we fixed them. For example, "their own 37-yard line" means the team's own side when the team is the subject.
2. Sheet 2 held 50 new reasons. He judged the fixed program right on 45 of 50 (95% range 79% to 96%), so it passed. All five misses were reasons where the program found no fact. So the program misses some statements, and the shares below are, if anything, too low.

**Result:** 116 of the 1,891 replies that state a fact state at least one wrong fact (6%). The smallest model stands apart:

| Model | Size (billions of parameters) | Replies stating a fact | With a wrong fact | Share | 95% range |
|---|---|---|---|---|---|
| Llama 3.2 1B | 1.24 | 233 | 66 | 28% | 23% to 34% |
| Llama 3.2 3B | 3.21 | 297 | 17 | 6% | 4% to 9% |
| Gemma 3 4B | 4.3 | 425 | 10 | 2% | 1% to 4% |
| Qwen 2.5 7B | 7.6 | 144 | 3 | 2% | 1% to 6% |
| Command R7B | 8.0 | 128 | 3 | 2% | 1% to 7% |
| Llama 3.1 8B | 8.0 | 302 | 4 | 1% | 1% to 3% |
| Ministral 8B | 8.8 | 362 | 13 | 4% | 2% to 6% |

Replies with a wrong fact also decide worse. They give up 2.57 percentage points on average, against 1.58 for replies whose facts are all right.

The program cannot check three kinds of statement. One is an implied fact: "a touchdown could tie the game" when the team trails by 10. Another is a description without a value, such as "a short field". The third is a wrong prediction, since the program skips predictions.

### A.3 Does asking for the reason first change the decision?

The prompt asked for the action first and the reason second. So each model wrote its reason after making its choice, and the reason could only justify it. We reran all 3,150 calls with the two fields swapped and nothing else changed. Every model wrote its reason first in every valid reply.

| Measure | Action first | Reason first |
|---|---|---|
| Valid replies, of 3,150 | 3,068 | 2,998 |
| Win probability given up, percentage points per reply | 1.72 | 1.97 |
| Reasons that do not argue for the choice | 29 (0.9%) | 59 (2.0%) |
| Fact-stating replies with a wrong fact | 116 (6%) | 87 (4%) |

**Result:** writing the reason first did not improve the decisions. Win probability given up rose by 0.24 percentage points (95% range 0.14 to 0.35).

The change is clear for the models that rarely change their minds on their own. At temperature 0.7, two seeds of the same model on the same prompt pick different actions some of the time. For Gemma 3 4B, Qwen 2.5 7B and Llama 3.1 8B this happens on only 3% to 8% of pairs.

With the reason first, these three models changed 15% to 27% of their decisions, and all three gave up more win probability. Llama 3.2 1B often broke the reply format when the action came last, and only 301 of its 450 replies were valid.

### A.4 Can a small inference model replace the judge?

The judge, gpt-oss-120b, is a large model reached over the internet. We tested whether a small model on our own machine could do its job.

A natural-language inference model reads two texts and gives the probability that the first implies the second. We used DeBERTa-v3-base, an open-weight model with 184 million parameters. For each reason, it scored the sentence "The best choice is to <action>" once for each offered action. Its verdict is the action with the highest probability, or "unclear" when none is above 0.5. We fixed these rules before seeing any result.

The check is the judge's. The model must agree with the hand labels on whether the reason argues for the model's choice, on at least 45 of 50 per sheet. The last column scores a rule that always answers "try for a first down". Most reasons argue for that action, so the rule shows how much agreement comes for free.

| Sheet | Inference model agrees | Judge agrees | "Always try" agrees |
|---|---|---|---|
| 1 | 37 of 50 | 50 of 50 | 42 of 50 |
| 2 | 40 of 50 | 45 of 50 | 28 of 50 |

**Result:** the inference model fails both sheets. On sheet 1 it agrees less often than the "always try" rule. It calls 611 of 3,068 reasons "unclear", because many reasons weigh two actions before concluding. It cannot replace the judge.

### A.5 Does a model repeat its reasons on different plays?

A reason that appears unchanged on two different plays cannot respond to either play's facts. A program counted, for each model, the valid replies whose reason also appears on another play. It ran twice: on the exact text, and with every number masked, which also catches a template reused with new numbers.

| Model | Valid replies | Exact repeats | Repeats with numbers masked |
|---|---|---|---|
| Llama 3.2 1B | 374 | 64 (17.1%) | 141 (37.7%) |
| Command R7B | 450 | 18 (4.0%) | 30 (6.7%) |
| Llama 3.2 3B | 450 | 14 (3.1%) | 26 (5.8%) |
| Qwen 2.5 7B | 450 | 7 (1.6%) | 7 (1.6%) |
| Gemma 3 4B | 450 | 2 (0.4%) | 2 (0.4%) |
| Llama 3.1 8B, Ministral 8B | 444 and 450 | 0 | 0 |
| Claude Opus 5.5, GPT-5.6 Sol | 300 each | 0 | 0 |

Llama 3.2 1B gave one reason word for word on 8 different plays: "given the low chance of making the first down and the score being close, attempting a field goal is a high-probability play that gives us a better chance of scoring a touchdown." The reason fits no particular play, and a field goal cannot score a touchdown.

### A.6 What the appendix means for the study

1. A reason almost always argues for its own choice. So a reason is weak evidence that the choice is good.
2. The smallest model states wrong facts about the play several times as often as the others. That is a size effect the decision scores alone do not show.
3. Putting the reason first is not a cheap way to improve small models' decisions.
4. A small inference model cannot check the reasons; the larger judge is needed.
5. The smallest model often reuses one reason across plays, up to 38% of its replies once numbers are masked. The large models never do.
