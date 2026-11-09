# Does knowing the probabilities of making a field goal or first down improve a model's fourth-down decisions?

Joseph Catanzarite, with Claude Sonnet as research partner. Draft of 8 November 2026, for Ian's review on Friday 13 November.

Using NFL fourth downs for this study was Lu Zhu's idea. Lu wrote the oil-work cases and answer key, and this study follows that design.

## Executive summary

**What we did:** We tested the project's question in a second domain: do numbers from a calculation let a smaller model decide reliably? The oil-well cases were the first; real NFL fourth-down plays are the second.

**How we did it:** Seven small models (1.2 to 8.8 billion parameters) chose an action on 50 plays from 2026. Each answered three times in each of three conditions. None gives the game situation only; Components adds the first-down and field-goal chances; Full adds each action's chance of winning. We scored each choice by its deficit: the chance of winning it gives up against the best action of nfl4th, a published football model.

**Main results:** Components lowered the deficit for six of the seven models. Without it, no model got under our illustrative bar of 1.0 percentage point; with it, two did. Only one gain is clearly beyond chance.

## Answer

Yes for most models, but the evidence is suggestive and not settled. We gave seven small language models 50 real National Football League (NFL) fourth-down plays from 2026. Each model chose an action: try for the first down, kick a field goal, or punt. We scored each choice against a reference model, nfl4th, an open-source model that estimates the chance of winning after each action.

A model's score is its win probability deficit: the chance of winning that its choice gives up against the reference model's best action. Example: if the best action gives a 47.2% chance of winning and the model's choice gives 45.1%, the deficit is 2.1 percentage points. Lower is better.

We then added two reference-model numbers to the prompt: the chance of making the first down and the chance that the field goal is good. Six of the seven models improved. Without them, no model got under our illustrative bar of 1.0 point. With them, two did. Only one improvement, Qwen's, stays clearly beyond chance after we allow for the many tests we ran.

## What we ran

1. **Plays:** We chose 50 plays. 25 are close: the two best actions differ by less than 2 points. 25 are clear: they differ by 5 or more.
2. **Actions:** 25 of the 50 plays offer two actions (try, field goal). The other 25 add the punt.
3. **Models:** We used the seven small models from the oil work. They range from 1.2 to 8.8 billion parameters (the model's learned weights).
4. **Conditions:** None gives only the game situation. Components adds the two numbers above. Full adds the reference model's win probability for each action.
5. **Calls:** 50 plays × 3 conditions × 7 models × 3 seeds make 3,150 calls at temperature 0.7. A seed fixes a model's random choices, so three seeds give three answers per play. Together the calls cost under $0.10.

## Results

Table 1 gives each model's average deficit over its valid replies, in percentage points, on all 50 plays.

| Model | Size (billions) | None | Components | Full | Invalid replies (of 450) |
|---|---|---|---|---|---|
| Llama 3.2 1B | 1.24 | 2.93 | 2.25 | 2.82 | 76 |
| Llama 3.2 3B | 3.21 | 2.61 | 2.33 | 1.85 | 0 |
| Gemma 3 4B | 4.3 | 1.40 | 1.89 | 0.93 | 0 |
| Qwen 2.5 7B | 7.6 | 2.30 | 0.95 | 1.25 | 0 |
| Command R7B | 8.0 | 2.30 | 1.78 | 2.04 | 0 |
| Llama 3.1 8B | 8.0 | 1.58 | 1.15 | 2.09 | 6 |
| Ministral 8B | 8.8 | 2.03 | 0.91 | 0.20 | 0 |
| **Average of the seven** | | **2.16** | **1.61** | **1.60** | |

Fixed rules on the same 50 plays give a scale. A random pick gives up 3.63 points. Always trying for the first down gives up 2.17. Always kicking gives up 5.63. Always punting, on the 25 plays that offer a punt, gives up 4.34. The coaches' actual play gives up 0.28 points, because they took the reference model's best action on 39 of 46 plays.

### Does Components help at a given size?

It lowers the deficit for six of seven models. Gemma is the exception, going from 1.40 to 1.89.

- Qwen 7.6B fell from 2.30 to 0.95, a change of −1.35 points (95% interval −2.28 to −0.56). This is the only change that stays clearly beyond chance after we adjust for 21 tests at once (adjusted p = 0.032). On the 25 clear plays alone, it fell from 4.15 to 1.51.
- Command R7B changed by −0.52 (−1.04 to −0.13). The adjusted p is 0.081.
- Ministral 8.8B changed by −1.12 (−2.07 to −0.08). The adjusted p is 0.43.
- Gemma 4B changed by +0.50 (−0.38 to 1.49). The adjusted p is 1.

The p-value is the chance of seeing a difference this large if the condition made no difference. The adjustment allows for running many tests, which makes any single result look stronger than it is.

### Does it lower the size needed?

Within our range, it does. At a bar of 1.0 point, none of the seven models gets under the bar in None. Qwen (7.6B, 0.95) and Ministral (8.8B, 0.91) get under it in Components.

Size alone predicts little. Gemma at 4.3B beats Qwen at 7.6B in None (1.40 against 2.30). Llama 3.1 8B (1.15) and Command R7B (1.78) miss the bar even in Components. Our largest model is 8.8B, so we can say only that None needs more than 8.8B. We cannot say how much more.

### What Full shows

Full shows each action's win probability, so the largest number wins and a good score proves little. Ministral reaches 0.20 (adjusted p = 0.001 against None). Llama 3.1 8B gets worse, from 1.58 to 2.09. We report Full as a check on whether a model can read numbers, not as a test of judgment.

### Against chance

Against a random pick, 19 of the 21 model-and-condition pairs do better on the raw tests. Llama 3.2 1B does not in None or Full. After the adjustment, 18 of the 21 still beat it.

## Limits

1. **Sample size:** Of the 21 comparisons between conditions on all 50 plays, 12 have a 95% interval that includes zero. Eight have a raw p-value under 0.05, and two stay under it after the adjustment.
2. **Meaning of the scores:** They measure agreement with the reference model. We do not know that model's own error.
3. **Invalid replies:** 82 of 3,150 replies were invalid (2.6%). Llama 3.2 1B wrote 75 action names that no case offered, mostly "run for first down". It also wrote 1 reply that was not valid JSON (the code format the prompt requires). Llama 3.1 8B wrote 6 replies that were not valid JSON. The scope treats an invalid reply as its own outcome, so our averages skip it. If we count each as the worst offered action, the 1B model's None deficit rises from 2.93 to 4.49.
4. **The reference model did not reproduce itself:** Our local run of nfl4th differs from the published estimates. On field goals the gap averages 0.24 points and reaches 4.0. The best action differs on 56 of 1,847 plays. We therefore kept a play only if both sources agree on three things. They are the offered actions, the best action, and close or clear. That leaves 921 of 1,004 plays, which changes the frame in the scope.
5. **Settings:** Temperature 0.7, seeds 1 to 3 and 1,500 output tokens come from the oil run of the same models. The scope does not state them.
6. **Many tests:** We ran 84 tests in four groups of 21. We apply the adjustment within each group.

## Decisions for the group

1. **The bar:** What bar counts as reliable? We invented the 1.0. At a bar of 1.5, Gemma gets under it in None without help. Then the answer to the second question changes.
2. **Larger models:** Should we add models between 9B and 30B? They would show where None reaches the bar. Without them, the second question has only a lower bound.
3. **More plays:** Should we run more plays? The frame holds 1,004 eligible plays. Running 200 would cost under $0.50 and would narrow most intervals by about half.

## Where the files are

Everything is in the team repository, in `checkpoint7/nfl-fourth-down/` on the `checkpoint7` branch. The 50 cases are in `cases/`, and the raw replies are in `results/trial.jsonl`. The scorer is `score_trial.py`, and every table above is in `results/scores.md`. Pull requests #47 to #52 built this folder under `checkpoint6`. It now sits under `checkpoint7`, where the project continues.
