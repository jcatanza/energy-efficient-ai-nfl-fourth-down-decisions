# Addendum to the Phase 3 report: action order and the Holm adjustment

Joseph Catanzarite, with Claude Sonnet as research partner. This addendum of 11 November 2026 updates the Phase 3 report of the same day, for Ian, the project supervisor, and the team.

Two checks made after the Phase 3 report went out change three of its conclusions. The first reran systems B and C with the actions in reverse order. The second answered Lu Zhu's question of 11 November: were the report's 95% ranges adjusted for making many comparisons at once? They were not. Both checks bear on H1 and H2, the questions that the paper due on 26 November answers. H1 asks whether a small model can match a large one; H2 asks whether the calculations help.

The three changes are these:

1. **The success probabilities help the small non-reasoning models only in the order the prompts used.** With the actions reversed, most of their gain goes.
2. **After the Holm adjustment, the success probabilities change the win probability given up for 7 of 15 models, not 9.**
3. **Finding B under H1 changes.** It said the calculations lower the model size needed. After the Holm adjustment, no small non-reasoning model is reliable, even with the success probabilities. Finding A, that a smaller model with the calculations matches a large one, stands.

## The order of the actions

System B gives a model the game situation only. System C adds the chance of making the first down and the chance the field goal is good. The usual prompts list trying for a first down first.

We reversed the order in the list of actions and in the reply line's choices. In system C we also reversed the two success probabilities, and each number stayed with its own action. The six small non-reasoning models that OpenRouter still serves answered all 200 plays again in both systems: 7,200 calls, $0.18 billed.[^1]

Before the run we fixed one rule. The order matters in a system when the six models' paired difference, reversed minus usual, has a 95% range that excludes zero. By that rule the order matters in B and not in C (Table 1). In C, though, the models moved in opposite directions. Llama 3.2 3B gave up 0.73 points less, while three models gave up 0.54 to 0.79 more.

**Table 1.** Each cell is a change in win probability given up, in percentage points per play, with its 95% range. A negative value means the models give up less.

| Comparison | Six models (the rule fixed in advance) | Five models, without Llama 3.2 1B |
|---|---|---|
| Reversed minus usual order, system B | -0.43 (-0.72 to -0.17) | -0.40 (-0.68 to -0.14) |
| Reversed minus usual order, system C | +0.10 (-0.19 to +0.38) | +0.20 (-0.08 to +0.47) |
| C minus B, usual order | -0.68 (-0.96 to -0.41) | -0.76 (-1.11 to -0.42) |
| C minus B, reversed order | -0.15 (-0.37 to +0.07) | -0.15 (-0.41 to +0.10) |

The last two rows carry the main change. In the usual order the success probabilities lower the win probability given up by 0.68 points. In reverse order they lower it by 0.15 points, and the range includes zero. Ministral 8B is not reliable in system C in reverse order. It gives up 1.13 points (0.78 to 1.49), against 0.58 (0.32 to 0.92) in the usual order.

The same models then answered B and C again in the usual order, on the day of the reversed run. The earlier results reproduced: the new run minus the earlier one is -0.02 points in B and -0.01 in C. So the change comes from the order, not from the date. This test answers the Phase 3 report's limit 3 for these six models. The reasoning models and the large models did not take it.

## The Holm adjustment

A 95% range that excludes zero works as a test, and a report that runs many tests passes some by luck. The Holm adjustment allows for this: it raises each p-value according to the number of tests. The Phase 2 report used it when it compared one model's results in two systems. The Phase 3 report did not, and its limit 6 said so. The results now give a Holm-adjusted p-value beside each range, from the same game redraws (Table 2).[^2]

**Table 2.** Some claims no longer pass after the Holm adjustment.

| Claim in the Phase 3 report | Passes by the range alone | Passes after Holm | No longer passes (adjusted p-value) |
|---|---|---|---|
| H2: the success probabilities change the win probability given up (15 models) | 9 | 7 | Gemma 4 26B A4B (0.085); Nemotron 3 Nano 30B A3B (0.123) |
| Reliable: the whole range lies under the critical value of 1.0 (43 model-and-system results) | 14 | 13 | Ministral 8B in system C (0.297) |

Phase 2 never applied Holm to the reliable check, so that row applies a new rule. It matters where the report picks models out of the set. Finding B rested on one small non-reasoning model that was reliable with the success probabilities, at 8.9 billion parameters. That model is Ministral 8B in system C, so after the adjustment none is. Finding A stands: Gemma 4 26B A4B with the success probabilities stays reliable, with an adjusted p-value under 0.001.

## Two smaller changes

**Llama 3.2 1B leaves the group averages.** Its choices follow its random seed rather than the play. Without it, the small non-reasoning models give up 2.28 points per valid reply in system B, 1.38 in C and 1.62 in D. With it, they give up 2.32, 1.52 and 1.77. Its own figures stay in every per-model table, and no conclusion changes.[^3]

**Every hand-labeled set now names its labeler.** Joseph Catanzarite made all four sets so far: judge sheets 1 and 2 and facts sheets 1 and 2, 50 rows each. A test now fails when someone commits a labeled set without naming its labeler. Lu Zhu declined to make the second labels for judge sheet 2, so Joseph asked Louis.

[^1]: Study log entries 15 and 17; `results/position_scores_bc.md` and `results/position_date_check.md`, written by `position/score_position.py`. We fixed only the rule on reversed minus usual before the results, and we read the comparisons of C minus B afterwards. Testing Gemma 4 26B A4B, on which finding A rests, in reverse order would cost about $0.39.

[^2]: Study log entry 19; `results/scores_200.md`, written by `scores_200/score_200.py`. We chose the sets of 15 and 43 tests after seeing the report's results. So their adjusted p-values are less firm than those of Phase 2, which fixed most of its sets in advance.

[^3]: Study log entries 16 and 20; `hand_labels.json` and `tests/test_nfl_hand_labels.py`.
