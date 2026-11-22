# NFL fourth-down study: the results at a glance

Joseph Catanzarite, with Claude Sonnet as research partner, for the team. The results are as of study log entry 44, 16 November 2026. `exec_summary/build_at_a_glance.py` writes this page from the study's scorers.

nfl4th is a public fourth-down model, and its win probabilities are the study's answer key. Each figure is the win probability a choice gives up against nfl4th's best action, in percentage points per play. Lower is better, and 0 means nfl4th's best action every time. A bold figure passes the reliability test before the Holm adjustment: its whole 95% range lies under 1 point.

## Close, between and clear plays

nfl4th gives each action a play offers a chance to win. A play's gap is the difference between the chances of its two best actions, in percentage points. For example, on play c01 nfl4th gives trying for a first down a 56.1% chance to win and a field goal 56.9%. The gap is 0.84 points, so the play is close.

- A close play has a gap under 2 points.
- A between play has a gap of 2 points or more, but under 5.
- A clear play has a gap of 5 points or more.

The study leaves out fourth downs that come when the game is nearly decided. On such a play, nfl4th gives its best action under a 5% or over a 95% chance to win. In 2026, 1,542 fourth downs remain: 851 close, 538 between and 153 clear. The 200 test plays hold 100 close plays and 100 clear ones. The 100 between plays add the kind they lack. Tables 1 and 2 use the 200 test plays, and Tables 3 and 4 use the 100 between plays.

## What the tables show

1. When the prompt holds nfl4th's win probability after each action (system D), 12 of the 16 small models pass the reliability test before the Holm adjustment. The 4 that do not pass are Gemma 3 4B, Qwen 2.5 7B, Llama 3.1 8B and Qwen3.5-0.8B (Tev1 0.8B's base model), and Llama 3.1 8B gives up the most, 2.09 points.
2. With only the game situation, 3 of the 18 language models pass it. They are Gemma 4 26B A4B, Claude Opus 5.5 and GPT-5.6 Sol.
3. System H is a program that follows six heuristics extracted from nfl4th. It is a benchmark, not a test of the hypotheses. One heuristic says, "On 4th and 2 or 3, try for the first down." The study wrote the heuristics from nfl4th's best actions in the 2025 season. System H follows them exactly, uses no language model and gives up 0.26 points. With only the game situation, Claude Opus 5.5 gives up fewer.
4. System C adds the chances of making the first down and the field goal. Those chances help all 4 small models that answer at once. Their average falls from 2.14 points to 0.98.
5. Nimble (Bespoke-Nimble-9B), from Bespoke Labs, is a fine-tuned version of Qwen3.5-9B, adapted to make decisions using LoRA (low-rank adaptation). LoRA trains about 165 MiB of added weights, while Qwen3.5-9B's own weights stay unchanged. Nimble writes no reply: in one pass it gives each offered action a probability and picks the most probable. Switching the added weights off gives back plain Qwen3.5-9B, so the comparison isolates the fine-tuning. With only the game situation Nimble gives up 2.26 points, against 2.95 for Qwen3.5-9B without the added weights. With the success chances it gives up 1.14, against 0.58.
6. Tev1 4B and Tev1 0.8B, from Together AI, are Qwen3.5-4B and Qwen3.5-0.8B retrained in full to make decisions. They are scored the way Nimble is, beside the models they were retrained from. With only the game situation, Tev1 4B and Tev1 0.8B try for a first down on every play, so each gives up 2.57 points, as the rule of always trying does. With the success chances, Tev1 4B gives up 0.75 points, against 0.67 for Qwen3.5-4B. With the win probabilities, Tev1 0.8B gives up 0.49, against 1.24 for Qwen3.5-0.8B.
7. The small models that answer at once take 0.6 to 3.3 seconds per call. Those that reason first take 2.4 to 139.3 seconds. Claude Opus 5.5 costs $7.76 per 1,000 calls, and System H costs nothing to run.
8. Only the Colab runs measured the card's energy, with a monitor that read its power once a second. Per 1,000 decisions, the card used 51.2 Wh for Gemma 4 26B A4B with 4-bit weights. It used 4.4 Wh for Nimble, 4.3 Wh for Nimble's base model, 2.8 Wh for Tev1 4B, 2.8 Wh for Qwen3.5-4B, 1.5 Wh for Tev1 0.8B and 1.5 Wh for Qwen3.5-0.8B. Different cards ran these runs, so the figures compare only roughly.
9. Of the 18 language models that answered the 100 between plays, 3 pass the reliability test before the Holm adjustment with only the game situation. Claude Opus 5.5 gives up the least there, 0.14 points, against 0.21 for System H.

## Table 1. Language models

System B gives the game situation only. C adds the chances of making the first down and the field goal, and D adds nfl4th's win probability after each action. The large models answered B and C, which the study calls E and F for them. The rows run from the fewest percentage points lost in system C to the most.

| Model | Kind | B: situation only, percentage points lost | C: plus success chances, percentage points lost | D: plus win probabilities, percentage points lost | Seconds per call | Cost per 1,000 calls | Energy per 1,000 decisions, Wh | Energy above idle per 1,000 decisions, Wh |
|---|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | Large | **0.16** | **0.21** | not run | 5.0 | $7.76 | not measured | not measured |
| Gemma 4 26B A4B | Small, reasons first | **0.33** | **0.23** | **0.00** | 9.3 | $0.28 | not measured | not measured |
| GPT-5.6 Sol | Large | **0.28** | **0.27** | not run | 3.5 | $2.98 | not measured | not measured |
| Gemma 4 26B A4B, 4-bit weights on Colab | Small, reasons first | **0.35** | **0.31** | **0.00** | 7.6 | Colab, no bill | 51.2 | 41.0 |
| Qwen3.5-9B, scoring the actions without Nimble | Small, scores the actions | 2.95 | **0.58** | **0.00** | 0.2 | Colab, no bill | 4.3 | 2.0 |
| Ministral 8B | Small, answers at once | 2.54 | **0.58** | **0.23** | 1.4 | $0.04 | not measured | not measured |
| Qwen3.5-4B (Tev1 4B's base model) | Small, scores the actions | 2.58 | 0.67 | **0.00** | 0.1 | Colab, no bill | 2.8 | 1.6 |
| Qwen3.5-9B, reasoning on | Small, reasons first | 0.99 | 0.73 | **0.00** | 139.3 | $0.80 | not measured | not measured |
| Qwen3.5-9B, reasoning off (control) | Small, reasoning switched off | 1.67 | 0.74 | **0.07** | 4.2 | $0.04 | not measured | not measured |
| Tev1 4B | Small, scores the actions | 2.57 | 0.75 | **0.00** | 0.1 | Colab, no bill | 2.8 | 1.6 |
| Llama 3.1 8B | Small, answers at once | 1.84 | 0.85 | 2.09 | 3.3 | $0.01 | not measured | not measured |
| gpt-oss-20b | Small, reasons first | 1.91 | 0.99 | **0.00** | 5.9 | $0.10 | not measured | not measured |
| Qwen 2.5 7B | Small, answers at once | 2.60 | 1.00 | 1.64 | 0.6 | Colab, no bill | not measured | not measured |
| Granite 4.2 8B | Small, reasons first | 2.08 | 1.01 | **0.00** | 14.8 | $0.26 | not measured | not measured |
| Nimble (Bespoke-Nimble-9B) | Small, scores the actions | 2.26 | 1.14 | **0.00** | 0.2 | Colab, no bill | 4.4 | 2.3 |
| Nemotron 3 Nano 30B A3B | Small, reasons first | 0.99 | 1.36 | **0.00** | 2.4 | $0.13 | not measured | not measured |
| Gemma 3 4B | Small, answers at once | 1.57 | 1.51 | 1.09 | 1.2 | $0.02 | not measured | not measured |
| Tev1 0.8B | Small, scores the actions | 2.57 | 2.55 | **0.49** | 0.1 | Colab, no bill | 1.5 | 0.7 |
| Qwen3.5-0.8B (Tev1 0.8B's base model) | Small, scores the actions | 2.65 | 2.56 | 1.24 | 0.1 | Colab, no bill | 1.5 | 0.7 |

## Table 2. Choosers that use no language model

| Chooser | Percentage points lost | Plays |
|---|---|---|
| nfl4th's best action (system A) | 0.00 | 200 |
| Gradient-boosted trees trained on 2025, game situation only | 0.09 | 200 |
| System H | 0.26 | 200 |
| The coaches' actual choices | 0.38 | 186 |
| Simplest heuristics: try for 1st down only on 4th and 1, else attempt a field goal at the opponent's 40 or closer, else punt | 0.75 | 200 |
| Always try for a first down | 2.57 | 200 |
| A random choice among the offered actions, on average | 3.34 | 200 |

## Table 3. Language models on the 100 between plays

Only these models answered the between plays, in the usual order of the actions. The rows run from the fewest percentage points lost in system C to the most.

| Model | B: situation only, percentage points lost | C: plus success chances, percentage points lost | D: plus win probabilities, percentage points lost |
|---|---|---|---|
| Claude Opus 5.5 | **0.14** | **0.11** | not run |
| GPT-5.6 Sol | **0.15** | **0.22** | not run |
| Gemma 4 26B A4B | **0.25** | **0.29** | **0.00** |
| Ministral 8B | 1.86 | **0.53** | **0.35** |
| Qwen3.5-9B, reasoning off (control) | 1.58 | **0.69** | **0.02** |
| Qwen 2.5 7B | 1.84 | **0.69** | 1.30 |
| Qwen3.5-9B, scoring the actions without Nimble | 2.46 | 0.71 | **0.00** |
| Llama 3.1 8B | 1.66 | **0.71** | 1.69 |
| Qwen3.5-4B (Tev1 4B's base model) | 1.67 | 0.76 | **0.00** |
| Nimble (Bespoke-Nimble-9B) | 2.33 | 0.76 | **0.00** |
| Qwen3.5-9B, reasoning on | 0.81 | 0.81 | **0.00** |
| gpt-oss-20b | 1.82 | 1.00 | **0.00** |
| Tev1 4B | 1.84 | 1.11 | **0.00** |
| Granite 4.2 8B | 1.64 | 1.16 | **0.00** |
| Nemotron 3 Nano 30B A3B | 1.37 | 1.29 | **0.00** |
| Gemma 3 4B | 1.32 | 1.31 | 1.40 |
| Tev1 0.8B | 1.84 | 1.82 | 1.04 |
| Qwen3.5-0.8B (Tev1 0.8B's base model) | 2.23 | 2.00 | 1.09 |

## Table 4. Choosers that use no language model, on the 100 between plays

| Chooser | Percentage points lost | Plays |
|---|---|---|
| System H | 0.21 | 100 |
| The coaches' actual choices | 0.50 | 91 |
| Simplest heuristics: try for 1st down only on 4th and 1, else attempt a field goal at the opponent's 40 or closer, else punt | 0.74 | 100 |
| Always try for a first down | 1.84 | 100 |
| A random choice among the offered actions, on average | 2.64 | 100 |

## Notes

- A valid reply names an offered action in the requested form. A model's figure averages its valid replies over three runs with different random seeds. Nimble, the Tev1 models and their base models score each prompt once, so their figures have one value per play.
- The reliability test here comes before the Holm adjustment, a correction for running many tests at once. A model+system is reliable if, and only if, its p-value after the adjustment is under 0.025; a bold figure is necessary for that, not sufficient. The verdicts after the adjustment, over the 34 model+systems still in the study, are in `results/real_mix_scores.md`, Table 4. System H, a benchmark, is shown there for reference, with no test (study log entry 64).
- Every prompt here lists trying for a first down first. Ministral 8B in system C passes here. It fails after the Holm adjustment over the plain figures, and with the order of the actions balanced before re-averaging (study log entries 19 and 26).
- Seconds per call are wall-clock times on different servers, so they compare only roughly.
- A monitor read the card's power once a second, so energy exists only for the Colab runs. Gemma 4 26B A4B with 4-bit weights ran on an A100 card, and Nimble, the Tev1 models and their base models on an L4. OpenRouter reports no energy. Idle is the power the card draws while it holds the model in memory but makes no decisions. Energy above idle leaves that out, so it is the extra energy the decisions themselves cost.
- The Colab row of Gemma 4 26B A4B runs the same model with 4-bit weights, so the findings count Gemma 4 26B A4B once.
- Qwen 2.5 7B's figures come from its run on Colab, because OpenRouter answered too few of its calls. Nimble's Colab time cost about $0.012 per 1,000 decisions.
- The coaches' figure covers only the plays where the coach's real choice was one of the offered actions.
- Llama 3.2 1B left the study, because its choices follow its random seed rather than the play.
- The full figures, with their 95% ranges, are in `results/scores_200.md`, `results/nimble_scores.md`, `results/tev1_scores.md` and `results/rules_2026_score.md`. Every model reply is a row of `results/all_replies.csv`.
