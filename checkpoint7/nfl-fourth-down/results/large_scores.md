# Systems E and F: the large models

System E is a large model given the game situation only; system F adds the actions' success probabilities. Each model answered the 50 plays three times per condition. Neither model accepts a temperature, so each ran at its default; the output limit was 16,000 tokens.

## Decisions

| Model | System | Valid replies | Win probability given up | Close plays | Clear plays | Best action chosen | Tried for a first down |
|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | E (Game situation only) | 150 of 150 | 0.10 | 0.19 | 0.00 | 91% | 41% |
| Claude Opus 5.5 | F (Game situation plus actions' success probabilities) | 150 of 150 | 0.12 | 0.24 | 0.00 | 88% | 38% |
| GPT-5.6 Sol | E (Game situation only) | 150 of 150 | 0.17 | 0.26 | 0.08 | 88% | 35% |
| GPT-5.6 Sol | F (Game situation plus actions' success probabilities) | 150 of 150 | 0.16 | 0.33 | 0.00 | 85% | 33% |

For scale: always trying for a first down gives up 2.17 points on the 50 plays, and the coaches' real choices give up 0.28 on the 46 plays where the coach took an offered action.

System A, nfl4th with the rule "pick the highest win probability", gives up 0.00 points by construction: it is the reference the scores are measured against. Its action is to try for a first down on 46% of the plays.

## Cost and time

| Model | Calls | Cost in all (US dollars) | Cost per call | Output tokens per call | Seconds per call |
|---|---|---|---|---|---|
| Claude Opus 5.5 | 300 | 2.24 | 0.0075 | 323 | 12.2 |
| GPT-5.6 Sol | 300 | 0.84 | 0.0028 | 107 | 11.1 |

## Tests

Difference = the left side's win probability given up minus the right side's, averaged over the plays both have; negative means the left side gives up less. The p-value is the two-sided sign-flip test; the adjusted p-value applies Holm over these 10 tests. We chose these tests after a first, unadjusted look at the scores.

| Model | Comparison | Plays | Difference | 95% interval | p-value | Adjusted p-value |
|---|---|---|---|---|---|---|
| Claude Opus 5.5 | F against E | 50 | 0.02 | -0.02 to 0.07 | 0.372 | 1.000 |
| Claude Opus 5.5 | E against always try for a first down | 50 | -2.07 | -3.18 to -1.12 | <0.001 | <0.001 |
| Claude Opus 5.5 | E against the coaches | 46 | -0.20 | -0.51 to -0.01 | 0.096 | 0.576 |
| Claude Opus 5.5 | F against always try for a first down | 50 | -2.05 | -3.15 to -1.10 | <0.001 | 0.001 |
| Claude Opus 5.5 | F against the coaches | 46 | -0.17 | -0.49 to 0.02 | 0.207 | 0.830 |
| GPT-5.6 Sol | F against E | 50 | -0.01 | -0.11 to 0.08 | 0.935 | 1.000 |
| GPT-5.6 Sol | E against always try for a first down | 50 | -2.00 | -3.12 to -1.03 | <0.001 | 0.002 |
| GPT-5.6 Sol | E against the coaches | 46 | -0.12 | -0.32 to -0.00 | 0.129 | 0.646 |
| GPT-5.6 Sol | F against always try for a first down | 50 | -2.00 | -3.13 to -1.04 | <0.001 | 0.002 |
| GPT-5.6 Sol | F against the coaches | 46 | -0.13 | -0.42 to 0.04 | 0.625 | 1.000 |
