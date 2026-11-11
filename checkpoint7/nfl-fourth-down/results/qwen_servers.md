# Qwen 2.5 7B on two servers: OpenRouter and vLLM on Colab

Written by `colab/compare_servers.py`; the method is in that script's opening comment.
Win probability given up is in percentage points per reply; 0 means nfl4th's best action.
Each 95% range redraws whole games 10,000 times.

## Colab, all 200 plays

| System | Valid replies | Given up (95% range) | Best action chosen |
|---|---|---|---|
| B | 600 of 600 | 2.60 (1.91 to 3.39) | 51% |
| C | 600 of 600 | 1.00 (0.65 to 1.40) | 75% |
| D | 600 of 600 | 1.64 (1.23 to 2.08) | 58% |

## The two servers on the same calls

OpenRouter gave a valid reply to 1,259 of its 1,800 calls, and Colab to 1,800 of 1,800. Both gave one to 1,259 calls. The table compares those calls only.

| System | Calls | Same decision on both servers | Same decision in two runs, Colab | Same decision in two runs, OpenRouter | Given up, Colab | Given up, OpenRouter | Colab minus OpenRouter (95% range) | Range excludes zero |
|---|---|---|---|---|---|---|---|---|
| B | 450 | 404 of 450 (90%) | 277 of 300 (92%) | 289 of 300 (96%) | 2.63 | 2.45 | 0.18 (-0.05 to 0.44) | no |
| C | 450 | 415 of 450 (92%) | 273 of 300 (91%) | 287 of 300 (96%) | 1.11 | 0.83 | 0.28 (0.11 to 0.48) | yes |
| D | 359 | 342 of 359 (95%) | 197 of 209 (94%) | 200 of 209 (96%) | 1.48 | 1.58 | -0.10 (-0.20 to 0.00) | yes |
| All | 1,259 | 1,161 of 1,259 (92%) | 747 of 809 (92%) | 776 of 809 (96%) | 1.76 | 1.63 | 0.13 (0.03 to 0.26) | yes |

A difference whose 95% range includes zero is not distinguishable from no difference on these plays. The table makes four comparisons, and the ranges do not allow for that: with several ranges, one may exclude zero by chance.
