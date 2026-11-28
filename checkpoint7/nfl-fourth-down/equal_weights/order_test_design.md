# A small test of whether action order matters to the large models

Design 2, written on 27 November 2026 (UTC) at Joseph Catanzarite's request, before any call is sent. Design 1 tested Large Models Baseline 2 only; Joseph asked to add the same test for Large Models Baseline 1. He declined the full run of both large models in every order (about $29). This design tests his conjecture more cheaply: Claude Opus 5.5 and GPT-5.6 Sol are not sensitive to the order in which the prompt lists the actions.

## The run

- **Models and conditions:** Claude Opus 5.5 and GPT-5.6 Sol, each in Large Models Baseline 1 (repo condition "none": the game status only) and Large Models Baseline 2 (repo condition "components": the game status plus the success probabilities).
- **Plays:** all 300 plays, each asked once in one order other than the usual one. The 148 two-action plays get the reversed order. The 152 three-action plays get the second rotation. The prompts already exist for both conditions, because the small models answered them: the two-action plays of position/cases_reordered.json (98 plays), position/cases_rotation2.json (102), cases_between/cases_reordered.json (50) and cases_between/cases_rotation2.json (50).
- **Replies:** one per prompt (seed 1), with the runner's --seeds option. The usual order already has three replies per play.
- **Calls, cost and time:** 300 calls per model in each baseline, 1,200 in all, against 5,424 for the full run. Each cost uses that model's usual-order price per call in that baseline.

| Model and baseline | Calls | Price per 1,000 calls | Cost |
|---|---|---|---|
| Claude Opus 5.5, Baseline 1 | 300 | $7.12 | about $2.14 |
| Claude Opus 5.5, Baseline 2 | 300 | $8.22 | about $2.47 |
| GPT-5.6 Sol, Baseline 1 | 300 | $2.60 | about $0.78 |
| GPT-5.6 Sol, Baseline 2 | 300 | $3.14 | about $0.94 |
| Total | 1,200 | | about $6.33 |

Each row takes about 4 minutes at 8 calls at once (6.6 to 6.8 seconds per call for Claude Opus 5.5).

## The test, fixed before the run

- **The shift:** for each model in each baseline, its points of win probability given up per play in the other order minus its usual-order figure. The figures are paired play by play, with equal weights for close, between and clear plays. The usual-order value of a play is the mean of its three replies.
- **The range:** 95%, from 100,000 play-by-play redraws, as in H1.
- **The verdict:** order does not matter for a model in a baseline when its shift passes the equivalence test with H1's margin: both one-sided tests, "above -0.25?" and "below +0.25?", at 0.025 each. The four model+baselines form one Holm family of 4.
- **If one fails:** the paper does not claim that order does not matter for that model in that baseline. Any comparison that uses it keeps the usual order on both sides.

## What the existing data say

- **The small models, one other order against the usual one,** Condition B, equal weights, points per play: Qwen 2.5 7B +0.83, Llama 3.1 8B +0.78, Qwen3.5-9B with reasoning off +0.49, Ministral 8B +0.48, Gemma 3 4B -0.21, gpt-oss-20b +0.13, Qwen3.5-9B with reasoning on +0.11, Granite 4.2 8B +0.02, Gemma 4 26B A4B -0.01, Nemotron 3 Nano 30B A3B +0.00. Four of the ten shift by more than 0.25.
- **Reply-to-reply agreement in the usual order:** all three replies choose the same action on 287 of 300 plays for Claude Opus 5.5 in Baseline 1 and 286 in Baseline 2, and on 284 and 276 for GPT-5.6 Sol.
- **A dry run with no change of order:** one usual-order reply (seed 1) minus the mean of all three gives these shifts (95% range). A fresh reply in a new order adds a little more spread, so a model that ignores order should land well inside -0.25 to +0.25.

| Model and baseline | Dry-run shift (95% range) |
|---|---|
| Claude Opus 5.5, Baseline 1 | -0.013 (-0.042 to +0.011) |
| Claude Opus 5.5, Baseline 2 | +0.022 (-0.006 to +0.056) |
| GPT-5.6 Sol, Baseline 1 | -0.031 (-0.070 to +0.003) |
| GPT-5.6 Sol, Baseline 2 | -0.015 (-0.057 to +0.022) |

## What it can and cannot show

- If a model passes in Baseline 2, H1 can compare the small models' figures averaged over every order with that model's usual-order figure. If it passes in Baseline 1, the same holds for comparisons with Condition A and for the main results table's Baseline 1 rows. The paper states the test and its result.
- The test changes the order once per play. It cannot show that no order at all matters.
