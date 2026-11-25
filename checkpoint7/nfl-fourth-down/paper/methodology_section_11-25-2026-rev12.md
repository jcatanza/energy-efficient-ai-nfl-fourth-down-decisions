# Methodology (draft 12, 25 November 2026)

## Executive summary

1. **The score:** each reply chooses one action. Its score is the win probability it gives up, in percentage points, against nfl4th's best action. A score of 0 is best. nfl4th serves as a reproducible reference, not as ground truth.
2. **The plays:** the models answered 200 test plays and 100 between plays, from 106 games of the 2026 season. A play's gap is the difference between nfl4th's chances of winning after its two best actions, in percentage points.

    - A **close** play has a gap under 2 points.
    - A **between** play has a gap of 2 points or more, but under 5.
    - A **clear** play has a gap of 5 points or more.

    For example, on play c33 nfl4th gives a try for a first down a 16.0% chance to win, and a field goal 0.0%. The gap is 16.0 points, so c33 is a clear play. Each kind splits into plays with two actions and plays with three, which makes six kinds of play. Every figure weights each kind by its share of the season's 1,542 fourth downs. That count leaves out fourth downs where the game is nearly decided. A fourth down is nearly decided when nfl4th gives its best action under a 5% or over a 95% chance to win. The six kinds, with their 2026 counts and the plays asked of the models, are:

    - close, two actions: 217 in 2026; 52 test plays;
    - close, three actions: 634 in 2026; 48 test plays;
    - between, two actions: 144 in 2026; 50 between plays;
    - between, three actions: 394 in 2026; 50 between plays;
    - clear, two actions: 49 in 2026; 46 test plays;
    - clear, three actions: 104 in 2026; 54 test plays.

3. **The design:** ten models answer in systems B, C and D, and two large models in E and F. That makes 34 model+systems, each one model in one system. Each model answers each prompt three times. Of the 34 model+systems, 30 also answered with the actions in every order. The same ten models also answer in system G, a separate experiment. G adds expected points and two risk labels to system C's prompt.
4. **The 95% range:** a cluster bootstrap redraws whole games 10,000 times. The range holds the middle 95% of the redrawn figures.
5. **The reliability test:** its p-value is the share of redrawn figures at or above the critical value of 1.0 point. For example, 28 of Llama 3.1 8B's 10,000 redrawn figures in system C reach 1.0, so its p-value is 0.0028.
6. **The Holm adjustment:** it allows for the number of tests made at once. Each claim has its own count of tests. Table 4's count holds the 34 model+systems. System H and expected points alone are benchmarks that test no hypothesis. So the paper states no verdict for them and gives them no test; their figures appear for reference. System G is a separate experiment, and each of its three questions has its own count. A result is reliable if, and only if, its adjusted p-value is under 0.025.
7. **Repeated reasons:** for each model, we count the valid replies whose reason appears unchanged on another play, exactly or with its numbers masked. For example, Qwen 2.5 7B gave one reason, word for word, on 8 different plays in system C. Over all 300 plays, 400 of its 2,700 valid replies repeat a reason word for word. Section 3.5 gives the method.
8. **The result so far:** 22 model+systems have their whole range under 1.0. After the Holm adjustment, 21 of them are reliable. System H, a benchmark with no test, gives up 0.22 (0.13 to 0.32). Llama 3.1 8B in system C gives up 0.84 (0.73 to 0.95), but its adjusted p-value is 0.036. Seven of the 10 models give up less win probability in system C than in system B. Eight models give up less in system D than in B, and two give up more. Each of these differences has an adjusted p-value under 0.05.
9. **System G:** all ten models are reliable in system G. After the Holm adjustment, G improves on system C for eight of them. Eight give up more than expected points alone, a program that takes the action with the highest expected points and ignores the risk labels.

## 3.1 Study design

#### The decision and its reference

On a fourth down, a team chooses among up to three actions: try for a first down, kick a field goal or punt. nfl4th, a published statistical model of fourth downs, gives each action a play offers a chance of winning the game (Baldwin, 2026). We treat nfl4th as a reproducible reference policy, not as ground truth. Its chances are estimates, and the action it rates best can carry real uncertainty (Brill et al., 2025).

#### The value of a reply

Each reply from a model chooses one action. Its value is the win probability it gives up, in percentage points. That is nfl4th's chance of winning after its best action, minus the chance after the chosen action. On play c33, a try for a first down gives a 16.0% chance to win, and a field goal 0.0%. A reply that picks the field goal there gives up 16.0 points. A reply that picks nfl4th's best action gives up 0, so lower is better.

#### Close, between and clear plays

A play's gap is the difference between the chances of its two best actions, in percentage points. For example, on play c01 nfl4th gives trying for a first down a 56.1% chance to win and a field goal 56.9%. The gap is 0.84 points, so the play is close.

- A close play has a gap under 2 points.
- A between play has a gap of 2 points or more, but under 5.
- A clear play has a gap of 5 points or more.

On a close play, the second-best action gives up under 2 points. On a clear play, it gives up 5 or more.

#### The real mix of 2026 plays

We leave out fourth downs that come when the game is nearly decided. On such a play, nfl4th gives its best action under a 5% or over a 95% chance to win. In the 2026 season, 1,542 fourth downs remain: 851 close, 538 between and 153 clear. Table M1 splits them by the number of actions each play offers, and compares them with the plays the models answered.

| Group | Real 2026 plays | Test plays | Between plays |
|---|---|---|---|
| Close, 2 actions | 217 | 52 | 0 |
| Close, 3 actions | 634 | 48 | 0 |
| Between, 2 actions | 144 | 0 | 50 |
| Between, 3 actions | 394 | 0 | 50 |
| Clear, 2 actions | 49 | 46 | 0 |
| Clear, 3 actions | 104 | 54 | 0 |
| All | 1,542 | 200 | 100 |

#### Why the statistics use the real mix

We want each score to describe the decisions that real games present. The plays the models answered do not hold that mix. The 200 test plays hold 100 close and 100 clear plays, an equal split chosen to measure both kinds well. A plain average over them counts clear plays, where a wrong choice costs the most, far above their real share. It also leaves out the between plays entirely.

For example, Ministral 8B in system C gives up 0.58 points per reply on the 200 test plays. With close and clear plays weighted to their real shares, it gives up 0.40. Every statistic in this paper therefore weights the six groups of Table M1 by their real counts (Section 3.3).

#### How the plays were chosen

A fixed rule, which uses no model's output, chose the plays within each group (Appendix A).

#### Systems

A system is one way of making the decision. It sets who decides and what the prompt holds besides the game situation. Table M2 lists the systems.

| System | Who decides | What the prompt holds besides the game situation |
|---|---|---|
| A | nfl4th alone | No prompt; it takes its own best action |
| B | A small model | Nothing |
| C | A small model | The chance of making the first down and the chance the field goal is good |
| D | A small model | nfl4th's win probability after each action |
| E | A large model | Nothing |
| F | A large model | As in C |
| G | A small model | As in C, plus each action's expected points and two labels set by fixed rules: the need to take a risk and the capacity to absorb one, each low, neutral or high |
| H | A program that follows six heuristic rules, with no language model | No prompt |

On play c33, system C adds "Chance of making the first down: 23%" and "Chance the field goal is good: 88%". System D adds the chance of winning after each action: 16.0% after a try for a first down and 0.0% after a field goal.

System G adds expected points: 1.19 for a try for a first down and 2.63 for a field goal. Expected points is the average number of points from the next score before half time, with the other team's points counted as negative. G's labels rate the need to take a risk high, because the team trails by 4 with 22 seconds left. They rate the capacity to absorb one low, because conceding 7 points would leave the team 11 behind.

System H is a benchmark, and it tests none of the hypotheses. Its heuristic rules come from nfl4th's best actions on the 2025 plays, and nfl4th also scores every reply.

The heuristic rules generalize; they do not just memorize 2025. Nobody looked at a 2026 play until a test had frozen the heuristic rules' text. Scored once on the 300 plays of 2026, they gave up 0.24 points per play. The 2025 figures, weighted to the same mix of close, between and clear plays, predict 0.29. The seasons 2014 to 2024 are a weaker test, because their check removed two exceptions from the heuristic rules.

#### Models

Twelve models make up the study. Ten answered in systems B, C and D:

- four small non-reasoning models: Gemma 3 4B, Qwen 2.5 7B, Llama 3.1 8B and Ministral 8B;
- five open-weight reasoning models: Qwen3.5-9B, Granite 4.2 8B, gpt-oss-20b, Gemma 4 26B A4B and Nemotron 3 Nano 30B A3B;
- Qwen3.5-9B with its reasoning switched off, as a control.

A non-reasoning model writes its reply at once. A reasoning model writes hidden working before its visible reply. Two large proprietary models, Claude Opus 5.5 and GPT-5.6 Sol, answered in systems E and F.

Three further small models, Llama 3.2 1B, Llama 3.2 3B and Command R7B, appear only in Appendix B, with the reasons we removed them.

A model+system is one model answering in one system, such as Ministral 8B in system C. The study holds 34 model+systems. The small and open-weight models answered at temperature 0.7. The two large models accept no temperature setting, so they ran at their defaults. Qwen 2.5 7B ran on our own server on a rented graphics card. Every other model ran through OpenRouter, a service that passes calls to model hosts.

## 3.2 Repeated replies and balance

#### Three replies to each prompt

Each model answers each prompt three times, with seeds 1 to 3. The three replies show how much a model's choice varies. They are not three independent cases, because they share the play, and plays from one game share the game. We therefore average them within the play (Section 3.3), and the 95% range redraws whole games.

#### Every order of the actions

A prompt lists the actions in some order, and a model can favor an action for its place in the list. Ministral 8B in system C gives up 0.58 points on the 200 test plays in the usual order, but 1.13 with the actions reversed. Across the 30 model+systems asked in every order, balancing moved the weighted figure by between −0.64 and +1.03 points. It changed the verdict of the reliability test, before the Holm adjustment, for 4 of them. To balance the order, we asked each play in a set of orders that puts each action once in each place:

- a play with two actions, in its usual order and in the reverse order;
- a play with three actions, in its usual order and in two rotations, so that each action comes first once.

A play's value is then the mean of its per-order means, so each order counts equally. A two-action play has 6 replies in each system, and a three-action play has 9.

#### Valid replies

Every figure leaves out an empty or malformed reply; it does not count such a reply as the worst action. A play's balanced value is the mean of its per-order means, so it needs at least one valid reply in every order. A play that lacks one has no balanced value, and the balanced figure leaves it out.

For example, play c144 offers two actions. In system B, Qwen3.5-9B with its reasoning on gave 3 valid replies in the usual order and 3 empty replies in the reverse order. Each empty reply stopped at 16,000 tokens, the limit set for its length, before it gave an answer. A token is a short piece of text, often part of a word. So c144 has no mean in the reverse order, and Qwen3.5-9B's balanced figure in system B leaves it out.

The balanced figures leave out four plays in all. Qwen3.5-9B with its reasoning on leaves out c144, b97 and c81 in system B, so that figure uses 297 of the 300 plays. Llama 3.1 8B in system D leaves out c16, which got no valid reply in rotation 2. No other balanced figure leaves out a play, in Table 4 or in system G.

#### Unusable replies scored as the most costly action

Every figure leaves out an unusable reply, one that is empty or malformed. The other replies are the valid ones. A model that often fails to answer then looks better than it is, because its failures cost it nothing. So a check scores each unusable reply as the most costly action on its play, and rebuilds Table 4 with Table 4's own code.

For example, a play offers a try for a first down, a field goal and a punt. They give up 0, 1.8 and 4.0 percentage points of win probability. A reply that picks the field goal scores 1.8. In the check, an empty reply scores 4.0, as if the model chose the punt.

No score for an unusable reply can be higher, so the check gives the most these replies can cost a model. If a model stays reliable in the check, its unusable replies cannot explain that verdict. A milder score, such as a random choice among the actions, needs a rule for what a coach does without an answer. The study has no such rule.

Behind Table 4's 34 model+systems lie 74,646 replies, and 559 of them are unusable: 254 empty and 305 malformed. One verdict changes. Qwen3.5-9B with its reasoning on, in system B, rises from 0.73 (0.61 to 0.85) to 1.11 (0.97 to 1.26) points per play. It is then no longer reliable after the Holm adjustment. Of its 2,256 replies there, 175 are unusable (7.8%), the largest share of any row. The other 33 model+systems keep their verdicts, and System H gives no replies, so its row cannot change.

Table 4 keeps its figures from valid replies, because the hypotheses ask how well a model decides when it answers. The text names the one verdict the check changes, and an appendix table gives every row's share of valid replies.

#### Balance among close, between and clear plays

The repeated orders balance the position of the actions. Weights balance the kinds of play: each group enters a figure at its real 2026 share, whatever its share among the plays asked. We asked the 100 between plays so that the third kind has values to weight.

#### Where every order is missing

The two large proprietary models, Claude Opus 5.5 and GPT-5.6 Sol, answered in the usual order only. Asking them in every order would have cost $28.56. Their 4 model+systems, each model in systems E and F, use the usual-order value, weighted in the same way. Their verdicts are less certain. Balancing for order changed the verdict before the Holm adjustment for 4 of the 30 model+systems it could test.

#### The figure that decides reliability

For Ministral 8B in system C, we computed four figures:

| Figure | Win probability given up | 95% range |
|---|---|---|
| Usual order of the actions | 0.58 | 0.32 to 0.92 |
| Reversed order | 1.13 | 0.78 to 1.49 |
| Balanced across the orders | 0.88 | 0.62 to 1.19 |
| Balanced across the orders, weighted to the real 2026 mix, with the between plays | 0.55 | 0.47 to 0.63 |

Only the fourth decides reliability, because it best approximates real games. It uses the plays in their real mix, and it averages out the order of the actions. That reason does not depend on any figure's value. We chose the weighting after we knew the 200-play results. We report the other three figures for completeness, and no claim of reliability rests on them.

## 3.3 The reliability test statistic

#### Stage 1: values

1. Each valid reply gets its value: the win probability it gives up, in percentage points.
2. For each order of a play's actions, average the values of its valid replies. This is the per-order mean.
3. A play's value is the mean of its per-order means.

#### Stage 2: the weighted figure

4. A group is one kind of play with two or three actions offered. There are six groups (Table M1).
5. A group's mean is the average of its plays' values.
6. The figure weights each group's mean by the group's real 2026 count n:

   figure = (sum over the six groups of n × group mean) / 1,542

For Llama 3.1 8B in system C, the figure is 0.84 points.

#### Stage 3: the 95% range

We repeatedly draw bootstrap samples from the 106 games that the 300 plays come from.

> { Draw 106 games, with replacement. (1) Each drawn game brings the values of all its plays. A game drawn twice brings its values twice. (2) These values together are one bootstrap sample. (3) The figure of Stage 2, computed from the bootstrap sample, is one bootstrap replicate. }

We repeat the process in the brackets 10,000 times. The 95% range runs from the 2.5th percentile to the 97.5th percentile of the 10,000 bootstrap replicates. For Llama 3.1 8B in system C, it runs from 0.73 to 0.95.

The method has a standard name: a cluster bootstrap with a percentile interval (Efron, 1979; Field & Welsh, 2007). A cluster is a group of observations that belong together, here one game.

Plays from one game are alike, so 300 plays are not 300 separate pieces of evidence, but 106 games are. Brill et al. (2026) show that dependence among plays reduces the effective sample size in win-probability estimation. Each bootstrap sample draws 106 games, so that it has the same size as the real sample. We would drop and count a sample that left a group with no play; none did.

#### Stage 4: the reliability test

The reliability test is a statistical test. Its verdict comes from a p-value. Before the Holm adjustment, the 95% range gives the same verdict.

1. The critical value is the bar: 1.0 point of win probability given up.
2. The test counts bootstrap replicates, the 10,000 figures of Stage 3. It counts how many of them are 1.0 or more.
3. That count, divided by 10,000, is the test's p-value. For Llama 3.1 8B in system C, 28 of the 10,000 are 1.0 or more. Its p-value is 0.0028.

   When no replicate reaches 1.0, the p-value is not 0; it is under 1 in 10,000. The tables print every p-value under 0.001 as "< 0.001". After the Holm adjustment, such a value is known only as an upper bound: 34 × 0.0001 = 0.0034, which Table 4 prints as "< 0.004".
4. Before the Holm adjustment, a model+system passes when its p-value is under 0.025. Then fewer than 250 of the 10,000 are 1.0 or more.
5. The 95% range then gives the same verdict. Its top has 250 of the 10,000 above it (Stage 3). Llama 3.1 8B's top is 0.95.
6. The two differ only in a tie. With exactly 250 at 1.0 or more, the range's top can still fall just under 1.0.
7. After the Holm adjustment, a model+system is reliable if, and only if, its adjusted p-value is under 0.025. Holm raises p-values, but it leaves the ranges unchanged, so the range being under 1.0 cannot be used to decide reliability.
8. So a range under 1.0 is necessary for reliability, but it is not sufficient.
9. Of the 34 model+systems, 22 have their whole range under 1.0. After Holm over the 34 model+systems, 21 of those 22 pass.
10. Llama 3.1 8B in system C is the one that fails. Its range is 0.73 to 0.95, but its adjusted p-value is 0.036.
11. A model+system's true figure is the one it would give over all real fourth downs, not only these 300. One whose true figure is exactly 1.0 point still passes by luck about 2.5% of the time.

#### Why the bar is 1.0 point

The scope of 7 November 2026 set 1.0 point as a provisional value, before any model ran. We kept it on 10 November, after the 50-play pilot but before any of the 200 test plays was scored. Brill et al. (2025) find that when a play's two best actions differ by under 1 point, a fourth-down model usually cannot tell them apart. Demanding less than 1 point would demand more precision than the reference model has. Their paper supports the value but does not derive it, and their model is not nfl4th.

## 3.4 The Holm adjustment

#### Why many tests need a p-value adjustment

1. Take an invented case: 34 model+systems that all truly sit at 1.0.
2. Each one passes by luck 2.5% of the time.
3. If the tests were unrelated, at least one of the 34 would pass about 58% of the time. That is 1 − 0.975^34.
4. So a list of "the model+systems that passed" would probably hold a wrong "reliable" mark.

A wrong "reliable" mark means a model+system marked reliable that truly gives up 1.0 point or more.

#### Holm's version

The simplest p-value adjustment, Bonferroni's, demands a p-value under 0.025 / m from each of m tests. Holm's version is less strict and gives the same guarantee (Holm, 1979).

1. Sort the p-values, smallest first.
2. The smallest must be under 0.025 / m.
3. If it passes, the next must be under 0.025 / (m − 1), and so on.
4. At the first failure, stop. That test and all later ones fail.

The tables print the same rule as an adjusted p-value.

1. Multiply the smallest p-value by m, the next by m − 1, and so on.
2. An adjusted value never drops below the one before it, and never exceeds 1.
3. A result passes when its adjusted p-value is under 0.025.

Appendix C explains both adjustments and proves Holm's guarantee.

#### Which tests the Holm adjustment counts

The mathematics does not say. The guarantee always reads: "at most a 2.5% chance of any wrong mark among the tests counted together." So the count depends on which claim the study protects. Table M3 shows Llama 3.1 8B in system C under four counts.

| Tests counted together | Number of tests | Multiplier | Adjusted p-value | Under 0.025? | The claim it protects |
|---|---|---|---|---|---|
| Its own test alone | 1 | 1 | 0.0028 | yes | "This model+system, chosen in advance, is reliable." |
| Llama 3.1 8B's three systems | 3 | 3 | 0.0084 | yes | "Llama 3.1 8B is reliable in these systems." |
| The four small non-reasoning models in system C | 4 | 2 | 0.0056 | yes | "One small non-reasoning model is reliable in system C." |
| All 34 model+systems | 34 | 13 | 0.036 | no | "Every reliable mark in the table is right." |

In the last row, 21 model+systems have smaller p-values and pass first. So the multiplier is 34 − 21 = 13.

Statisticians disagree about which tests to count together. Some count every test in a study, and some never adjust at all (Rubin, 2021, reviews both views). A middle view, which Table M3 follows, ties the count to the claim.

A claim needs an adjustment when it stands if any one of several tests passes. Its count then holds every test relevant to that claim, and no other test (Rubin, 2021). Statisticians call the tests of one count a family. The chance of at least one wrong mark among them is the family-wise error rate.

#### The count in this study

The Holm adjustment counts the 34 model+systems, one test each. It counts them for three reasons.

1. Replies are not tests. A model+system's replies make one figure, one range and one test. More replies narrow the range but add no tests.
2. We test only the fourth figure of Section 3.2. Each test that could support a claim of reliability is like one lottery ticket. Holding more tickets raises the chance of a lucky pass, and the Holm adjustment allows for every ticket held. Each model+system holds one ticket.
3. The paper's claims pick from the whole table. It lists the reliable model+systems, and its finding on model size names the smallest models that pass. A count over the whole table protects every reliable mark at once.

System H and System A are benchmarks that test none of the hypotheses, so the paper states no verdict for either. A test belongs in a Holm count when the paper states its verdict (Rubin, 2021). Table 4 shows System H's figure and range, 0.22 (0.13 to 0.32), in italics, for reference only. Its test therefore stays out of the count. Had the paper kept a "reliable" mark for System H, its test would have had to stay in. Dropping it while keeping the mark would understate the chance of a wrong mark.

System A takes nfl4th's best action, so it gives up exactly 0 on every play, in any sample. No sample can move its figure, so it has nothing to test.

Until 22 November, Table 4 also tested System H and counted it, for 35 tests. We left it out after we saw the results, but the change cannot favor any result, because it changes no verdict. Holm's procedure passed System H's test. Every test after it in the sorted order keeps its threshold. Every test before it passed already, and its threshold only rises, so it still passes.

For example, take three tests with p-values 0.0001, 0.010 and 0.020. With all three, the thresholds are 0.025 / 3, 0.025 / 2 and 0.025: about 0.0083, 0.0125 and 0.025. Without the first, the other two still face 0.0125 and 0.025. None of System H's 10,000 redrawn figures reaches 1.0. So its p-value is under 1 in 10,000, the smallest the test can show, and it was among the first tests to pass.

Each table prints a result's p-value before the Holm adjustment beside its adjusted value. A reader who chose one model+system in advance can read its test alone. We settled the count after we saw the results. The choice changes one verdict: Llama 3.1 8B in system C. Of the other 33 model+systems, 21 pass under every count, and 12 fail even alone.

#### System G has its own counts

A Holm count holds the tests behind one claim. Table 4's 34 tests support one claim: which model+systems are reliable in systems B to F. System H sits beside them for reference. System G is a separate experiment, which we added after we knew Table 4's results. It asks what happens when the prompt adds expected points and two risk labels. We therefore count its tests apart from Table 4's.

A count should also not grow with each later experiment. In one count, a later experiment whose tests fail would weaken every result reported before it. For example, add ten tests that all fail to Table 4's count of 34. Llama 3.1 8B's multiplier in system C would rise from 13 to 23, and its adjusted p-value from 0.036 to 0.064. Yet the new tests say nothing about Llama 3.1 8B.

Added tests with smaller p-values than a result's do not raise its multiplier, as System H's test did not while Table 4 counted it. Only tests with larger p-values do this harm. Rubin (2021) makes the general point: a count over a whole study guards against wrong answers to a question nobody asks.

System G makes three claims, and each has its own count:

1. **Reliability in G** has ten tests, one for each model in system G. The test and its level, 0.025, are those of Table 4. Expected points alone is a program with no model: it takes the action with the highest expected points. Like System H, it is a benchmark, so its table shows its figure for reference, with no test. Until 22 November it was the count's eleventh test.
2. **G against C** has ten tests, one for each model. Each takes a play's value in G minus its value in C, and re-averages the differences to the real mix. This comparison tests G's own idea: more information in the prompt improves the choices.
3. **G against expected points alone** has ten tests, one for each model. Each takes a play's value in G minus the value of expected points alone on that play. A model that gives up more than expected points alone loses part of the help in its prompt.

Of the three claims, the reliability test says the least. G's prompt shows each action's expected points. Expected points alone, which just takes the largest, gives up 0.18 points per play, far under the bar of 1.0. So a model can pass by copying it, with no judgment of its own. Granite 4.2 8B takes the same action in 99.3% of its valid replies and gives up 0.20. The two comparisons carry G's findings, because each sets a model against a mark it must reach.

The p-value of a difference is two-sided. It is twice the smaller share of redrawn differences on either side of zero. A difference is beyond luck when its adjusted p-value is under 0.05.

The tests of different counts are not statistically independent, because they share the 300 plays and the redraws of games. The Holm adjustment does not need independence, so each count stays valid.

Separate counts have a cost. Each count keeps its own chance of a lucky result under its level: 2.5% for reliability and equivalence tests, and 5% for differences. Across the six counts so far, the chance of any lucky result can reach the sum of the levels. Table 4, G's reliability count and the small-against-large count each have 2.5%, and G's two comparisons and H2's count each have 5%. That sum is 3 × 2.5% + 3 × 5% = 22.5%. The adjustment protects each claim at its own level. That sum matters only for a claim about the whole study, which we do not make (Rubin, 2021).

The study's second hypothesis, H2, says that decomposition improves decisions. Systems C and D test it by adding numbers to system B's prompt: two success chances in C, and win probabilities in D. A critic could count G against C with C against B, because both ask whether added information helps.

Such a count suits only a broad claim: that added information of any kind helps. We make the specific claims instead, and each has its own count (Rubin, 2021). The paper states the broad idea only as a conclusion drawn from the specific results. Such a conclusion has no p-value of its own, so it needs no adjustment (Rubin, 2021).

H2's comparisons, C against B and D against B, share one count of 20 tests, two for each of the ten models. G's comparisons keep their own counts. We test H2's differences as we test G's: each p-value is two-sided, and a difference is beyond luck when its adjusted p-value is under 0.05.

Seven of the 10 models give up less win probability in system C than in system B, beyond luck, and none gives up more. For example, Ministral 8B gives up 1.34 points per play in B and 0.55 in C. Its C minus B is −0.79 (−0.97 to −0.62). Eight models give up less in system D than in B, and two give up more, all beyond luck. Gemma 3 4B gives up 0.35 points more in D than in B (0.17 to 0.52). Llama 3.1 8B gives up 0.55 more in D than in B (0.41 to 0.70).

A pass in system C and a fail in system B do not by themselves show that C beats B. Gemma 3 4B gives up 0.95 (0.80 to 1.11) in B and fails there, and 0.79 (0.67 to 0.92) in C and passes. Yet its C minus B, −0.15 (−0.29 to −0.02), is within luck after Holm. On the other hand, Ministral 8B's C minus B is beyond luck. H2's finding therefore rests on the paired comparisons, not on which model+systems pass.

Against no adjustment at all, H2's count changes two verdicts. For Gemma 3 4B, a small non-reasoning model, C against B has a p-value of 0.027 alone and 0.081 after Holm. For Gemma 4 26B A4B, an open-weight reasoning model, C against B has a p-value of 0.034 alone and 0.081 after Holm.

We settled the counts before the last two G results arrived. With all ten G rows in, we also tried one count of 44: Table 4's 34 tests and G's ten. No verdict changed. Table 4 keeps its 21 reliable model+systems, and the ten G models still pass. Against no adjustment at all, G's counts change one verdict. Nemotron 3 Nano gives up 0.01 points more than expected points alone, with a p-value of 0.031 alone and 0.063 after Holm.

#### A small model against a large one

H1 says that small models match large ones. Whether its test needs a Holm adjustment depends on how the claim is worded (Rubin, 2021):

| How the claim is worded | Kind of claim | Adjustment |
|---|---|---|
| At least one small model matches the large model | Disjunction: it holds if any one test passes | Holm over every candidate |
| Every small model matches the large model | Conjunction: it holds only if every test passes | None; each test stands alone |
| One named small model matches the large model | Individual test | None |

The third wording fits only a model that we name before we see the results. We would name Gemma 4 26B A4B, the best small model in system C, but only after seeing Table 4. Our claim is therefore that the best of the small models matches, which is a disjunction. Rubin does not require a researcher to choose the test in advance; we add that rule by choice. The second wording fails on our data: Qwen 2.5 7B gives up 0.91 in system C, against 0.16 for Claude Opus 5.5 in system F.

A match needs an equivalence test, because a difference test that finds nothing does not show that two figures are the same. For each of the ten models in system C, the test takes, play by play, its value minus Claude Opus 5.5's value in system F. System F gives Claude Opus 5.5 the same inputs as system C: the game situation and the two success probabilities. Ian's directive asks for the comparison under equivalent conditions. Against system E, the game situation alone, the verdicts are the same. Claude Opus 5.5 is the stronger of the two large models, so choosing it can only make a match less likely. Both sides use the usual order, because the large models answered only that order.

The margin is 0.25 points per play, a quarter of the reliability bar of 1.0 point; we set it after we had seen Table 4. Before the adjustment, a model matches when the 95% range of its re-averaged difference lies inside −0.25 to +0.25. This is the pair of one-sided tests used for equivalence (Schuirmann, 1987), each at level 0.025. The ten tests share one Holm count, and a model matches when its adjusted p-value is under 0.025.

## 3.5 Reasons repeated on different plays

Every reply gives a reason of at most three sentences beside its action. A reason should respond to its play: the score, the clock, the field position and any estimates in the prompt. A reason that appears unchanged on two different plays cannot respond to the facts of either. We therefore count, for each model, the valid replies whose reason also appears on at least one other play.

The count takes two forms:

1. **Exact:** the reason has the same text, ignoring capital letters and spacing.
2. **Numbers masked:** the reason has the same text once we replace every number with one symbol. This form also catches a template: a fixed text reused with new numbers. For example, "trails by 7" and "trails by 3" then match.

The same reason on two replies to one play does not count, because those replies answer the same prompt. The count covers every valid reply in every system a model answered, on all 300 plays, in the usual order of the actions. It leaves out the three models removed from the study.

On 8 different plays, Qwen 2.5 7B gave the same reason in system C, each time choosing to punt:

> Given the low chance of making the first down and the lead, punting is the safer option. It preserves the lead and gives the ball back to the opposing team with a worse field position.

The reason names no number, and nothing in it tells those 8 plays apart. Over all 300 plays, 400 of the model's 2,700 valid replies repeat a reason word for word.

We count repeats because the reliability test scores only the action. A model can choose well while its reason is a template, and a reader who trusts the reason is then misled. The count needs no judge model and no hand labels, so it adds no error of its own. The results section gives the counts for every model.

## Appendix (draft)

### A. How the plays were chosen

A fixed rule, which uses no model's output, chose the plays. Within each group, it took the eligible plays with the smallest SHA-256 hash. The hash covers the seed (20261108), the group, the game and the play. SHA-256 (Secure Hash Algorithm 256) is a standard function that turns text into a fixed-length number. Ordering plays by it acts as a random draw that anyone can repeat.

A play was eligible when the published nfl4th file and our recomputation offered the same actions. The two also had to agree on the best action, the play's kind and whether the game was nearly decided. The 100 between plays add the kind that the test plays lack. The 300 plays come from 106 games: 93 give test plays, 68 give between plays, and 55 give both.

### B. Three models removed from the study

Llama 3.2 3B and Command R7B both scored close to always trying for a first down, which gives up 2.57 points. Even in system D, whose prompt shows each action's win probability, they tried in 92% and 99% of replies. Llama 3.2 3B was also erratic: it made the same choice in two runs of a play only 59% of the time. Its host also refused many calls, which stretched its runs to as long as 10 hours. We removed both after seeing these results; including them changes no reliability verdict.

Llama 3.2 1B's choices followed its random seed rather than the play. With seed 1 it tried for a first down on all 597 of its valid replies; with seed 3 it mostly kicked or punted. It also repeated a reason from another play in 32.9% of its valid replies. We removed it after seeing these results; including it changes no reliability verdict.

### C. The Bonferroni and Holm adjustments

#### The Bonferroni adjustment

Call the number of tests m.

1. Demand a p-value under 0.025 / m from every test.
2. The chance that at least one of several things happens is at most the sum of their chances.
3. So the chance of any wrong mark is at most m × 0.025 / m = 0.025.
4. This holds however the tests relate to each other.

#### Why Holm's bar may loosen, and the proof

The bar may loosen after each pass for two reasons. If the pass was a true finding, only m − 1 tests can still give a wrong mark. If the pass was a wrong mark, the error already happened, and a looser bar afterwards cannot add to it.

The proof takes four steps.

1. Say m0 of the m model+systems truly sit at 1.0 or above. Only they can get a wrong mark.
2. Look at the smallest p-value among those m0.
3. Before Holm reaches it, at most m − m0 tests pass. So its bar is 0.025 / m0 or stricter.
4. Each of those m0 p-values falls under 0.025 / m0 with a chance of at most 0.025 / m0. So the chance that any does is at most 0.025.

#### Testing different models does not cancel luck

Testing different models does not cancel luck. In an invented case, flip 20 fair coins 10 times each. One coin shows 9 or more heads about 1.1% of the time. At least one of the 20 does so about 19% of the time. Each coin is separate; the false find comes from looking at all 20 and reporting the winner.

## References (draft)

Baldwin, B. (2026). *nfl4th: Functions to calculate optimal fourth down decisions in the National Football League* (Version 1.0.7) [R package]. CRAN. https://doi.org/10.32614/CRAN.package.nfl4th

Brill, R. S., Yurko, R., & Wyner, A. J. (2025). Analytics, have some humility: A statistical view of fourth-down decision making. *The American Statistician, 79*(3), 393–409. https://doi.org/10.1080/00031305.2025.2475801

Brill, R. S., Yurko, R., & Wyner, A. J. (2026). Exploring the difficulty of estimating win probability: A simulation study. *Journal of Quantitative Analysis in Sports, 22*(1), 105–115. https://doi.org/10.1515/jqas-2024-0130

Efron, B. (1979). Bootstrap methods: Another look at the jackknife. *The Annals of Statistics, 7*(1), 1–26. https://doi.org/10.1214/aos/1176344552

Field, C. A., & Welsh, A. H. (2007). Bootstrapping clustered data. *Journal of the Royal Statistical Society: Series B, 69*(3), 369–390. https://doi.org/10.1111/j.1467-9868.2007.00593.x

Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics, 6*(2), 65–70. https://www.jstor.org/stable/4615733

Rubin, M. (2021). When to adjust alpha during multiple testing: A consideration of disjunction, conjunction, and individual testing. *Synthese, 199*, 10969–11000. https://doi.org/10.1007/s11229-021-03276-4

Schuirmann, D. J. (1987). A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability. *Journal of Pharmacokinetics and Biopharmaceutics, 15*(6), 657–680. https://doi.org/10.1007/BF01068419
