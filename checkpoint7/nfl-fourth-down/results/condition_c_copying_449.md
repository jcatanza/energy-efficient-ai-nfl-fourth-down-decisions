# Condition C: how often the small models take the action with the most expected points

Written by [`equal_weights/condition_c_copying.py`](../equal_weights/condition_c_copying.py) (study log entry 75). Do not edit by hand.

Condition C gives the model Condition B's prompt plus each action's expected points. Expected points alone, the benchmark that always takes the action with the most expected points, gives up 0.32 points of win probability per play. The table gives the share of each small model's valid replies that take that same action, in Condition B (no expected points in the prompt) and in Condition C. The shares count every designed order of the actions, as the paper's figures do, and each valid reply counts once, so a three-action play, shown in three orders, weighs more than a two-action play. The last column is the model's Condition C figure from [`equal_weights_scores_449.md`](equal_weights_scores_449.md), in points of win probability given up per play.

| Small model | Condition B: share taking the top expected-points action | Condition C: share taking it | Valid replies in Condition C | Condition C figure |
|---|---|---|---|---|
| Gemma 3 4B | 72.5% | 82.5% | 3,446 | 0.86 |
| Qwen 2.5 7B | 75.6% | 88.9% | 3,447 | 0.72 |
| Llama 3.1 8B | 71.0% | 79.2% | 3,415 | 0.93 |
| Ministral 8B | 79.7% | 96.6% | 3,447 | 0.32 |
| Qwen3.5-9B, reasoning on | 76.2% | 99.9% | 3,387 | 0.32 |
| Granite 4.2 8B | 75.6% | 99.8% | 3,447 | 0.33 |
| gpt-oss-20b | 72.9% | 99.4% | 3,444 | 0.34 |
| Gemma 4 26B A4B | 86.1% | 97.9% | 3,446 | 0.19 |
| Nemotron 3 Nano 30B A3B | 64.6% | 99.9% | 3,444 | 0.32 |
| Qwen3.5-9B, reasoning off (control) | 78.1% | 90.1% | 3,432 | 0.41 |

4 of the 10 small models take the top expected-points action in 99% or more of their valid replies in Condition C: Qwen3.5-9B, reasoning on; Granite 4.2 8B; gpt-oss-20b; Nemotron 3 Nano 30B A3B. A model that always took it would give up the same 0.32 as expected points alone.
