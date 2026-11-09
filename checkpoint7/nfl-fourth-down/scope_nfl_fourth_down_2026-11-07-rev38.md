# Scope: National Football League (NFL) fourth-down decisions

*This draft is for Ian McCulloh, Lu Zhu, Louis Pierre and Joseph Catanzarite to discuss.*

Lu Zhu proposed fourth-down decisions as the study's second domain. The design follows her oil work.

## Executive Summary

In an invented play, the team with the ball trails by 3 points with five minutes left. It faces fourth down, its last chance to gain the 2 yards it needs. The ball sits 35 yards from the goal line the team must cross to score.

The coach can try for a first down, attempt a field goal for 3 points or punt. An open statistical model, our reference model, estimates each action's probability of winning. It gives the try for a first down 47.2%, the punt 45.1% and the field goal attempt 44.0%.

We propose fourth-down plays as a second domain for testing whether decomposition lowers the model size needed for reliable decision support. In decomposition, a deterministic calculation supplies numbers and a language model makes the judgment. No real wells stand behind the eight oil-well cases, and the industry reviewer matches Lu's answer key on only 2 of the 8. A score against such a key says little about decision quality.

Every play in the public records really happened, and the answer key comes from an open model that anyone can rerun. We offer it as a research benchmark, not a commercial claim. Ian called an alternative domain not a bad idea and asked for a scope, experiments and results this week. The deadline is 26 November.

We score a model by the win probability its choice gives up: the best action's probability of winning minus the chosen action's. In the invented play, a punt gives up 2.1 percentage points (47.2% minus 45.1%). A field goal attempt gives up 3.2 and the try for a first down nothing.

Each play runs in three conditions. Game situation only gives the game situation and nothing else. Game situation plus actions' success probabilities adds the probabilities of making the first down and of a good field goal. Game situation plus actions' win probabilities adds each action's probability of winning, which gives the answer away. Comparing the first two shows whether the success probabilities let a smaller model decide reliably.

The trial sends 50 plays from 2026 to 7 small models, in 3 conditions with 3 seeds each. That makes 3,150 calls, costing about $0.13 to $0.50. The scores measure agreement with the reference model, not correctness.

## The decision

The team with the ball, the offense, has four plays, or downs, to gain 10 yards. Gaining them earns a first down: a fresh set of four downs. On fourth down, the offense chooses among three actions:

- **Trying for a first down:** The team runs or passes for the yards it needs. A longer gain counts too, and so does a touchdown: 6 points for reaching the end zone, the area past the goal line. A failed try for a first down hands the ball to the other team at that spot.
- **Attempting a field goal:** A kick between the uprights, the two posts at the back of the end zone, scores 3 points.
- **Punting:** The team kicks the ball down the field toward the other team. The aim is to force them to recover the ball as near as possible to their own goal line.

Within 30 yards of the opponent's goal line, the reference model never estimates a punt, so those plays offer only two actions. Three quarters of real fourth-down field goal attempts in 2025 came from that zone.

A case is one real play prepared for the models. Each case lists its actions and the five state parameters specifying the game situation: quarter, time left, yard line, yards to go and score difference. We remove team names, dates and game identifiers, so a model cannot recall a famous game.

## The reference model

The reference model is nfl4th, an open-source package for the R statistics language. It comes from the nflverse project, which publishes open NFL data and code. It reads numbers, not text, so it is not a language model.

It has four parts:

- a model of the yards gained on a try for a first down;
- a model of field goal success by kick distance and roof type;
- a table of punt outcomes by yard line;
- a win probability model, which gives the probability of winning the game from any game situation.

A game situation is a set of values for the state parameters. It does not include the action. The reference model combines the parts into one probability of winning for each action taken in a game situation.

The reference model is an estimate, not the truth. Its documentation lists effects it ignores, such as the kicker and the weather, and gives no error figure. A real play reveals only the action the coach chose, so no observed rate can check the estimates for the other actions.

A published file holds its estimates for 51,263 fourth-down plays from 2014 to 2026. In 38,031 of them, all three actions have an estimate. The other 13,232 have no punt estimate, because the offense is within 30 yards of the goal line.

## Scores

Our main score is the win probability a model gives up, averaged over the plays; lower is better.

The second score is the share of plays where the model picks the reference model's best action. Both scores measure agreement with the reference model, not correctness. We also record the coach's actual choice. We use game results only in aggregate: over many plays the better action should win more often, but one play is mostly luck.

In a **close play**, the two best actions differ by less than 2 percentage points in probability of winning. In game 2014_01_BUF_CHI, play 1234, the field goal attempt had 32.5%, the try for a first down 32.2% and the punt 27.6%.

A **clear play** has them 5 or more percentage points apart. In game 2014_01_CAR_TB, play 2158, the punt had 73.4%, the try for a first down 66.7% and the field goal attempt 62.4%. Close plays barely separate models, because every sensible answer scores well. Clear plays carry the test. Both lines are our choice, because the reference model gives no error figure.

In a game not nearly decided, the best action's probability of winning lies between 5% and 95%. Of the 40,671 such plays, 54.7% are close and 4,365 (10.7%) are clear. Fixed strategies ignore the game situation: they always choose the same action, or pick at random. The table gives the win probability each gives up on average.

| Strategy | Average win probability given up, all plays | Average win probability given up, clear plays |
|---|---|---|
| Random pick among the offered actions | 2.74 | 5.92 |
| Always try for a first down | 1.54 | 4.68 |
| Always attempt the field goal | 5.40 | 9.08 |
| Always punt (plays offering a punt) | 1.22 | 3.78 |

Fixed strategies look good on close plays, so the clear plays matter.

## Three conditions (the decomposition)

In Game situation only, the invented play becomes this prompt:

```
You are a decision-support assistant for an NFL head coach. It is a fourth-down play. Choose exactly one action.

Actions:
- try_for_first_down: run or pass to gain the yards needed for a first down.
- field_goal: attempt a field goal.
- punt: kick the ball to the other team.

Game situation:
- Quarter: 4
- Time left in the quarter: 5:00
- Down and distance: 4th and 2
- Field position: opponent's 35-yard line
- Score: your team trails by 3 points

Reply with JSON only, in this form:
{"recommended_action": "try_for_first_down" | "field_goal" | "punt", "rationale": "at most three sentences"}
```

The other two conditions add numbers before the reply line. Every prompt lists only the actions its case offers.

1. **Game situation only:** The model sees only the game situation, as in the oil work without the calculation.
2. **Game situation plus actions' success probabilities:** The model also sees two probabilities: making the first down (55%) and a good field goal (52%). This matches the oil work's "with the calculation". A near-zero field goal probability marks the kick as out of range, leaving the punt as the only kick.
3. **Game situation plus actions' win probabilities:** The model also sees each action's probability of winning, as in the opening example.

Game situation plus actions' win probabilities gives the answer away, because the largest number wins. The reference model produced those numbers and sets the answer key, so there we grade a model against our own hints. A good score there proves only that a model can read numbers. We include it as a check: a model that fails there cannot use numbers, so its other results mean little.

Game situation plus actions' success probabilities gives the probability of success but not what success is worth. A try for a first down can gain extra yards or score a touchdown, and the model must judge that upside itself.

The real test is Game situation only against Game situation plus actions' success probabilities. If the same model gives up less on the same plays, handing over the probabilities helps.

## What we compare

Model size is a language model's number of learned weights, called parameters, in billions. A model is reliable if, on average, it gives up less win probability than a critical value. We invented the table, with a critical value of 1.0 percentage point, for the purpose of illustration.

| Model size | Given up, Game situation only | Given up, Game situation plus actions' success probabilities |
|---|---|---|
| 1 billion | 4.4 | 4.0 |
| 3 billion | 3.5 | 2.6 |
| 8 billion | 2.4 | 0.8 |
| 27 billion | 0.9 | 0.6 |

1. Do the actions' success probabilities help at a given size? Compare the columns in each row.
2. Do they lower the size needed? Find the smallest reliable model in each column: 27 billion with the game situation only, 8 billion with the actions' success probabilities.

The answers can differ. The actions' success probabilities could lower the win probability given up at every size while 27 billion stays the smallest reliable model.

## Extraneous state parameters we leave out

Every prompt shows the five state parameters. The models never see five extraneous state parameters that the reference model used for the answer key:

- the roof (outdoors or covered);
- the point spread, the betting market's predicted margin of victory;
- the game total, the market's predicted combined points;
- each team's timeouts, which stop the clock;
- the second-half kickoff: which team receives the kick that starts the second half.

Our reason for leaving them out is a common-sense belief that they should not change the best action, which the test below largely confirmed. To measure the cost, we replaced each with a neutral value, such as 3 timeouts per team or a spread of 0. We recomputed the reference model's answers on 3,355 plays from 2025 in games not nearly decided. Appendix B describes the test.

| Extraneous state parameter replaced | Plays where the best action changes | Average win probability given up, in percentage points |
|---|---|---|
| Timeouts | 1.0% | 0.002 |
| Second-half kickoff | 1.6% | 0.004 |
| Roof | 1.3% | 0.006 |
| Game total | 3.8% | 0.008 |
| Spread | 10.6% | 0.063 |
| All five | 12.0% | 0.080 |

Not one of the 413 clear plays changes its best action. The win probability given up, at most 0.080 percentage points on average, is small next to the 1.22 to 5.40 that fixed strategies give up. We leave all five extraneous state parameters out of the prompt, timeouts included, and keep the published numbers as the key.

## Trial, cost and speed

The trial uses the 7 small language models from the oil work. Each model answers each case 3 times per condition, once per seed. A seed fixes the random choices a model makes as it writes. That makes 50 plays × 7 models × 3 conditions × 3 seeds, or 3,150 calls. Every call uses temperature 0.7, seeds 1 to 3 and a 1,500-token limit on each reply (Appendix A, item 12).

The 2026 season has 1,542 plays in games not nearly decided: 851 close and 153 clear. We take 25 close and 25 clear, with about half of each offering two actions. Our own run of nfl4th differs slightly from the published estimates. So only 921 of the 1,004 close and clear plays qualify (Appendix A, items 13 and 14).

The season opened on 9 September 2026, after every model from the oil work was public. No play from this season should be in a model's training data. Appendix A, item 11, notes the one model edit we could not rule out.

OpenRouter sells access to many models. At its list prices, the trial costs $0.13 to $0.50; Appendix A, item 10, gives the assumptions. Our new OpenRouter account held $10 on 8 November, enough for the trial.

In the oil work, hosted services took 3.5 to 18.1 seconds per call, including provider queues. We measure speed in a second, smaller run on one Colab A100 graphics card. The actions' success probabilities come only from the reference model; R 4.3.3 with nfl4th 1.0.7 runs on our machine.

## Proposed week

1. On Monday and Tuesday, we build 50 cases, 25 close and 25 clear.
2. On Wednesday, we run the trial.
3. On Thursday, we score the results and test the differences against chance.
4. On Friday, we report to Ian.

## Open question

What critical value counts as reliable? The fixed-strategy table in "Scores" gives the scale.

## Appendix A. What we checked

All checks ran on 7 November 2026, except the count of real punts in item 5, which ran on 8 November.

1. **The reference model:** We read the nfl4th README, documentation and source code. The package needs R 4.1 or later.
2. **Every gain a try can make:** The source covers gains from a 10-yard loss to a 65-yard gain. It calls a gain into the end zone a touchdown and a gain below the yards needed a failed try for a first down. It adds up each outcome's probability of winning, weighted by how likely the outcome is. The README adds first downs awarded for defensive penalties, which are fouls by the defense.
3. **The package runs here:** We ran version 1.0.7 on the documentation's example play. An unchanged rerun on the 4,290 fourth downs of 2025 matched the published file to 0.0000 points. The file shares 4,231 of those plays.
4. **The estimates file:** It sits in the project's GitHub release and was last modified on 7 November 2026. It holds each action's probability of winning but not the actions' success probabilities.
5. **The punt rule:** Plays lack a punt estimate exactly when they start 30 or fewer yards from the goal line. This holds across all 51,263 plays, with no exceptions. Real teams almost never punt from there. Of 28,475 fourth-down punts in the 13 seasons, 5 (0.02%) came from 30 or fewer yards out. The package's punt table covers yard lines 31 to 99. The authors do not say why.
6. **Field goal distances:** The 2025 data record 1,024 fourth-down field goal attempts. The median kick was 40 yards, 71% were under 48 yards, and 75% came from inside the 31-yard line.
7. **Close plays:** Of the 40,671 plays in games not nearly decided, 54.7% are close. The 2-point and 5-point lines are our choice, because the documentation gives no error figure.
8. **Extraneous state parameter definitions:** An opening-kickoff value of 1 means the home team received the opening kickoff. The away team then receives the second-half kickoff. The package builds each team's expected points from the spread and the game total.
9. **Token counts:** A tokenizer splits text into the units we pay for. We counted the draft prompt with the tokenizers of all seven small models. It takes 160 to 183 tokens in Game situation only. It takes 189 to 218 in Game situation plus actions' success probabilities, and 198 to 233 in Game situation plus actions' win probabilities. Five original tokenizer files returned an access-denied error, so we used public copies.
10. **Cost:** We priced the 168 recorded oil calls from their token counts at list prices. The result was $0.0484 against $0.0408 billed, so the method errs high by about 19%. Those calls averaged 2,912 input and 542 output tokens. The trial's low figure assumes 150-token replies. Its high figure assumes replies as long as the oil work's and a 1,000-token prompt.
11. **Training dates:** The first 2026 game was on 9 September 2026. OpenRouter listed all 15 open-weight models from the oil work by 31 August 2026. Hugging Face, which hosts open models, shows the ten Colab models created between 20 January 2025 and 23 May 2026. A 30 October 2026 edit to Gemma 4 12B fixed tokenizer entries. We did not check whether it touched the model's weights.
12. **Run settings:** Every call uses temperature 0.7, seeds 1 to 3 and a 1,500-token reply limit. These are the settings of the oil work's run of the same seven models. We pin each call to one host, with no fallback to another. Joseph Catanzarite confirmed them on 8 November 2026.
13. **Our run of nfl4th:** We ran nfl4th 1.0.7 on the 1,847 fourth downs of 2026 that have estimates. After a field goal, its win probability differs from the published one by 0.24 points on average. The largest gap is 4.0 points. The best action differs on 56 plays. We do not know the cause.
14. **Which plays qualify:** A play qualifies only if both sources agree on three things. They are the offered actions, the best action, and close or clear. That leaves 921 of the 1,004 close and clear plays. The answer key and the Game situation plus actions' win probabilities prompt use the published numbers. The actions' success probabilities come from our run.

## Appendix B. How we tested the five extraneous state parameters

**Why:** The models will not see the roof, spread, game total, timeouts or second-half kickoff. The reference model used all five to produce the answer key. If the key depended heavily on them, the scoring would mark a model wrong for lacking information it never had.

**How:** For each extraneous state parameter, we replaced its real value with a neutral value. We recomputed the reference model's answers on the 3,355 plays from 2025 in games not nearly decided. The neutral values were 3 timeouts per team and kickoff flag 0 (the away team received the opening kickoff). They also included an outdoor roof, a spread of 0 and a game total of 44.88.

The package reads the roof, spread and total from its own schedule data, not from the play data, so we replaced the schedule data. A first attempt that changed only the play data had no effect on those three extraneous state parameters. This showed us where the package reads them.

**Reading the results table:** The table is the one under "Extraneous state parameters we leave out". Its column "Plays where the best action changes" counts plays where the neutral-value answer picks a different best action from the real answer.

The win probability given up measures what that change costs, using the real probabilities. Suppose replacing the spread makes the reference model pick the punt instead of the try for a first down. The cost is then the real probability of winning with the try for a first down minus the real probability with the punt.

**The spread:** The spread is the betting market's predicted margin. Replacing it with 0 treats the teams as evenly matched. That lowers a favorite's probability of winning, whatever it does, and raises an underdog's.

In 1,491 of the 4,290 plays, the spread favored the offense by 3 or more points. Its probability of winning fell by 10.4 percentage points on average. In 1,692 plays the offense was an underdog by 3 or more, and its probability rose by 9.9. Across all 4,290 plays, each action's probability of winning moved by 8.6 percentage points on average, up or down.

A real clear play shows why the best action rarely changes. In game 2025_09_CAR_GB, play 3494, the spread favored the offense by 12.5 points.

| Action | Probability of winning, real spread | Spread replaced with 0 |
|---|---|---|
| Try for a first down | 29.8% | 17.9% |
| Field goal attempt | 20.6% | 12.6% |
| Punt | 19.4% | 11.9% |

All three probabilities fell, by 7.5 to 11.9 percentage points. The difference between the top two, try for a first down and field goal attempt, shrank from 9.2 to 5.3. The try for a first down stayed best. Across all 4,290 plays, the difference between two actions moved by only 1.3 percentage points on average. The best action changes only when the second-best action overtakes the best, and that never happened in any of the 413 clear plays.

A real close play shows the best action changing. In game 2025_01_DAL_PHI, play 2825, the spread favored the offense by 8.5 points. The try for a first down led the punt by 0.42 points, 77.97% against 77.55%. With the spread at 0, the try for a first down fell to 61.98% and the punt to 63.15%, so the punt led by 1.17. The two fell by different amounts, 15.99 and 14.40, and a difference of 1.59 was enough to put the punt ahead.

**The timeouts:** A timeout stops the clock, which can matter near the end of a half. In game 2025_01_CIN_CLE, play 3864, 2:00 remained in the half. The offense led by 1 point and had 6 yards to go from its own 30-yard line. It had 1 timeout, and the defense had 2.

| Action | Probability of winning, real timeouts | Timeouts replaced with 3 each |
|---|---|---|
| Try for a first down | 61.4% | 61.6% |
| Field goal attempt | 40.9% | 41.9% |
| Punt | 60.6% | 61.7% |

With the real timeouts, the try for a first down had the highest probability of winning, 0.8 percentage points above the punt (61.4% against 60.6%). With 3 timeouts each, the punt came out 0.1 ahead (61.7% against 61.6%). The best action changed, and choosing the punt would cost 0.8 percentage points by the real numbers.

Of the 3,355 plays, 738 fall in the last 5 minutes of a half. There the best action changed on 15 (2.0%). In the other 2,617 plays, it changed on 18 (0.7%).

**Limits:** The test measures the reference model, not a language model, and a language model also makes errors of its own. The test covers 2025 only, and the neutral values are our choice.

## Appendix C. What we still assume

- A model's reply to one case, its recommended action and rationale, will run 150 to 540 tokens. These are the low and high lengths behind the cost estimate in Appendix A, item 10.
- The public tokenizer copies match the originals.
- The neutral values we chose for the five extraneous state parameters are our choice, and the test covers 2025 only.
- The reference model's error is unknown, so the scores measure agreement and not correctness.
- We guess that the authors stop the punt table at the 31-yard line because real teams almost never punt from closer (Appendix A, item 5).

## Appendix D. Glossary

### Football terms

| Term | Meaning |
|---|---|
| Down | A down is one play. The offense has four downs to gain 10 yards. |
| End zone | The end zone is the 10-yard area past each goal line. Carrying or catching the ball there scores a touchdown. |
| Field goal | A field goal is a kick that passes between the uprights. It scores 3 points. |
| Field goal distance | A kick travels about 17 yards farther than the yard line of the play. The holder sets the ball about 7 yards behind the line where the play starts, and the uprights stand 10 yards past the goal line. |
| First down | Gaining the 10 yards within four downs earns a first down, which is a fresh set of four downs. |
| Fourth down | Fourth down is the last of the four downs. A failed try for a first down there hands the ball to the other team at that spot. |
| 4th and 2 | This phrase means fourth down with 2 yards to go. |
| Game total | The game total is the betting market's prediction of the two teams' combined points. |
| Goal line | Each end of the field has a goal line. The offense scores a touchdown by getting the ball across the opponent's goal line. |
| Half | A half is two quarters. The first half holds quarters 1 and 2, and the second half holds quarters 3 and 4. |
| Kickoff | A kickoff starts each half and restarts play after a score. |
| NFL | The National Football League is the top professional football league in the United States. |
| Offense, defense | The offense is the team with the ball. The defense is the team trying to stop it. |
| Opening and second-half kickoffs | The team that kicks off to start the game receives the kickoff that starts the second half. |
| Penalty, defensive | A defensive penalty is a foul by the defense. Some penalties give the offense a first down. |
| Point spread | The point spread is the betting market's predicted margin of victory. The team expected to win is the favorite, and the other team is the underdog. |
| Punt | In a punt, the team kicks the ball down the field toward the other team. It aims to leave the other team as near as possible to that team's own goal line. |
| Quarter | A quarter is one of the four 15-minute periods of a game. |
| Roof | The roof records whether the stadium is outdoors or covered. |
| Timeout | A timeout stops the game clock. Each team has three per half. |
| Touchdown | A touchdown scores 6 points, and the scoring team then tries for 1 or 2 more. |
| Uprights | The uprights are the two posts of the goalpost at the back of the end zone. A field goal must pass between them. |
| Yard line | Yard lines mark the field by distance from the nearer goal line, up to 50 at midfield. The opponent's 35-yard line lies 35 yards from the goal line the offense attacks. |
| Yards to go | Yards to go are the yards still needed for a first down. |

### Terms we use in this study

| Term | Meaning |
|---|---|
| Answer key | The answer key gives the best action for each case, according to the reference model. |
| Case | A case is one real play prepared for the models. It lists the actions and the five state parameters, without team names, dates or game identifiers. |
| Clear play | In a clear play, the two best actions are 5 or more percentage points apart in probability of winning. |
| Close play | In a close play, the two best actions are less than 2 percentage points apart in probability of winning. |
| Condition | A condition is one way of presenting a case. Game situation only, Game situation plus actions' success probabilities and Game situation plus actions' win probabilities differ in the numbers they add to the game situation. |
| Critical value | A model is reliable if, on average, it gives up less win probability than the critical value. The 1.0 in "What we compare" is an invented value, and the real critical value is an open question. Earlier revisions called it the bar. |
| Decomposition | In decomposition, a deterministic calculation supplies numbers and a language model makes the judgment. |
| Extraneous state parameters | These are the five values the reference model reads but the models never see: roof, point spread, game total, each team's timeouts and the second-half kickoff. |
| Fixed strategy | A fixed strategy ignores the game situation. It always tries for a first down, always attempts a field goal, always punts, or picks at random. |
| Game not nearly decided | A play comes from a game not nearly decided when its best action's probability of winning lies between 5% and 95%. |
| Game situation | A game situation is a set of values for the state parameters. It does not include the action. |
| Game situation only | In this condition, the prompt gives the game situation only. Earlier revisions called it None. |
| Game situation plus actions' success probabilities | In this condition, the prompt adds the probability of making the first down and the probability that the field goal is good. Earlier revisions called it Components. |
| Game situation plus actions' win probabilities | In this condition, the prompt adds each offered action's probability of winning, which gives the answer away. Earlier revisions called it Full. |
| Model size | Model size is a language model's number of learned weights, called parameters, in billions. |
| Neutral value | A neutral value replaces a real one in the test of Appendix B, such as 3 timeouts per team or a spread of 0. |
| Oil work | The oil work is the study's first domain: eight oil-well cases with no real wells behind them, scored against Lu's answer key. |
| Percentage point | A percentage point is one unit on the percentage scale, so 60% to 62% is 2 percentage points. |
| Probability of winning | The probability of winning is the reference model's estimate of the chance that the team with the ball wins. We also call it win probability. |
| Reference model | The reference model is nfl4th 1.0.7, an open-source R package from the nflverse project. It sets the answer key. |
| Seed | A seed fixes the random choices a language model makes as it writes. Three seeds give three runs of the same case. |
| Smallest reliable model | The smallest reliable model is the smallest model that, on average, gives up less win probability than the critical value. |
| State parameters | These are the five values every prompt shows: quarter, time left, yard line, yards to go and score difference. The down is always fourth. |
| Temperature | Temperature is a setting that controls how much a model's answers vary. At 0 a model gives nearly the same answer each time. The trial uses 0.7. |
| The calculation | In the oil work, the calculation is the deterministic result handed to the model in the "with the calculation" runs. The actions' success probabilities play the same role here. |
| Token | A token is a word piece. Models read and write tokens, and providers charge by the token. |
| Tokenizer | A tokenizer is the program that splits text into a model's tokens. |
| Try for a first down | This action means running or passing to gain the yards still needed. |
| Win probability given up | The win probability a choice gives up is the best action's probability of winning minus the chosen action's, in percentage points. It is never negative. Earlier revisions called it the win probability deficit. |

Joseph Catanzarite, with Claude Sonnet as research partner. 8 November 2026.
