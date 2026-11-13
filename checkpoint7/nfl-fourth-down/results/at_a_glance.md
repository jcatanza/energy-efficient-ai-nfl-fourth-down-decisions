# NFL fourth-down study: the results at a glance

Joseph Catanzarite, with Claude Sonnet as research partner, for the team. The results are as of study log entry 37, 13 November 2026. `exec_summary/build_at_a_glance.py` writes this page from the study's scorers.

nfl4th is a public fourth-down model, and its win probabilities are the study's answer key. Each figure is the win probability a choice gives up against nfl4th's best action, in percentage points per play. The plays are the 200 test plays of 2026. Lower is better, and 0 means nfl4th's best action every time. A bold figure is reliable: its whole 95% range lies under 1 point.

## What the tables show

1. When the prompt holds nfl4th's win probability after each action (system D), 9 of the 14 small models are reliable. All 5 that are not reliable answer at once, and Command R7B gives up the most, 2.53 points.
2. With only the game situation, 3 of the 16 language models are reliable. They are Gemma 4 26B A4B, Claude Opus 5.5 and GPT-5.6 Sol.
3. The heuristics extracted from nfl4th are six rules of thumb in plain words. One says, "On 4th and 2 or 3, try for the first down." We wrote them from nfl4th's best actions in the 2025 season. A program that follows them exactly uses no language model and gives up 0.26 points. With only the game situation, Claude Opus 5.5 gives up fewer.
4. System C adds the chances of making the first down and the field goal. Those chances help all 6 small models that answer at once. Their average falls from 2.28 points to 1.38.
5. Nimble is an add-on to Qwen3.5-9B that scores the offered actions without writing a reply. With only the game situation it gives up 2.26 points, against 2.95 for Qwen3.5-9B without the add-on. With the success chances it gives up 1.14, against 0.58.
6. The small models that answer at once take 0.6 to 3.3 seconds per call. Those that reason first take 2.4 to 139.3 seconds. Claude Opus 5.5 costs $7.76 per 1,000 calls, and the heuristics extracted from nfl4th cost nothing to run.

## Table 1. Language models

System B gives the game situation only. C adds the chances of making the first down and the field goal, and D adds nfl4th's win probability after each action. The large models answered B and C, which the study calls E and F for them.

| Model | Kind | B: situation only | C: plus success chances | D: plus win probabilities | Seconds per call | Cost per 1,000 calls |
|---|---|---|---|---|---|---|
| Llama 3.2 3B | Small, answers at once | 2.58 | 2.46 | 2.15 | 1.7 | $0.04 |
| Gemma 3 4B | Small, answers at once | 1.57 | 1.51 | 1.09 | 1.2 | $0.02 |
| Qwen 2.5 7B | Small, answers at once | 2.60 | 1.00 | 1.64 | 0.6 | Colab, no bill |
| Command R7B | Small, answers at once | 2.53 | 1.87 | 2.53 | 1.3 | $0.02 |
| Llama 3.1 8B | Small, answers at once | 1.84 | 0.85 | 2.09 | 3.3 | $0.01 |
| Ministral 8B | Small, answers at once | 2.54 | **0.58** | **0.23** | 1.4 | $0.04 |
| Qwen3.5-9B, reasoning on | Small, reasons first | 0.99 | 0.73 | **0.00** | 139.3 | $0.80 |
| Granite 4.2 8B | Small, reasons first | 2.08 | 1.01 | **0.00** | 14.8 | $0.26 |
| gpt-oss-20b | Small, reasons first | 1.91 | 0.99 | **0.00** | 5.9 | $0.10 |
| Gemma 4 26B A4B | Small, reasons first | **0.33** | **0.23** | **0.00** | 9.3 | $0.28 |
| Nemotron 3 Nano 30B A3B | Small, reasons first | 0.99 | 1.36 | **0.00** | 2.4 | $0.13 |
| Qwen3.5-9B, reasoning off (control) | Small, reasoning switched off | 1.67 | 0.74 | **0.07** | 4.2 | $0.04 |
| Claude Opus 5.5 | Large | **0.16** | **0.21** | not run | 5.0 | $7.76 |
| GPT-5.6 Sol | Large | **0.28** | **0.27** | not run | 3.5 | $2.98 |
| Nimble (Bespoke-Nimble-9B) | Small, scores the actions | 2.26 | 1.14 | **0.00** | 0.2 | Colab, no bill |
| Qwen3.5-9B, scoring the actions without Nimble | Small, scores the actions | 2.95 | **0.58** | **0.00** | 0.2 | Colab, no bill |

## Table 2. Choosers that use no language model

| Chooser | Points given up | Plays |
|---|---|---|
| nfl4th's best action (system A) | 0.00 | 200 |
| Gradient-boosted trees trained on 2025, game situation only | 0.09 | 200 |
| Heuristics extracted from nfl4th | 0.26 | 200 |
| The coaches' actual choices | 0.38 | 186 |
| Simplest heuristics: try for 1st down only on 4th and 1, else attempt a field goal at the opponent's 40 or closer, else punt | 0.75 | 200 |
| Always try for a first down | 2.57 | 200 |
| A random choice among the offered actions, on average | 3.34 | 200 |

## Notes

- A valid reply names an offered action in the requested form. A model's figure averages its valid replies over three runs with different random seeds. Nimble and its base model score each prompt once, so their figures have one value per play.
- The reliable check here comes before the Holm adjustment, a correction for running many tests at once. Which results that adjustment counts together is still open (study log, open item 11).
- Every prompt here lists trying for a first down first. Ministral 8B in system C is reliable here. It is not reliable after the Holm adjustment, or with the order of the actions balanced (study log entries 19 and 26).
- Seconds per call are wall-clock times on different servers, so they compare only roughly.
- Qwen 2.5 7B's figures come from its run on Colab, because OpenRouter answered too few of its calls. Nimble's Colab time cost about $0.012 per 1,000 decisions.
- The coaches' figure covers only the plays where the coach's real choice was one of the offered actions.
- Llama 3.2 1B left the study, because its choices follow its random seed rather than the play.
- The full figures, with their 95% ranges, are in `results/scores_200.md`, `results/nimble_scores.md` and `results/rules_2026_score.md`. Every model reply is a row of `results/all_replies.csv`.
