# Condition C: how often the small models take the action with the most expected points

Written by [`equal_weights/condition_c_copying.py`](../equal_weights/condition_c_copying.py) (study log entry 75). Do not edit by hand.

Condition C gives the model Condition B's prompt plus each action's expected points. Expected points alone, the benchmark that always takes the action with the most expected points, gives up 0.30 points of win probability per play. The table gives the share of each small model's valid replies that take that same action, in Condition B (no expected points in the prompt) and in Condition C. The shares count every designed order of the actions, as the paper's figures do, and each valid reply counts once, so a three-action play, shown in three orders, weighs more than a two-action play. The last column is the model's Condition C figure from [`equal_weights_scores.md`](equal_weights_scores.md), in points of win probability given up per play.

| Small model | Condition B: share taking the top expected-points action | Condition C: share taking it | Valid replies in Condition C | Condition C figure |
|---|---|---|---|---|
| Gemma 3 4B | 72.7% | 82.2% | 2,255 | 0.97 |
| Qwen 2.5 7B | 76.0% | 88.4% | 2,256 | 0.79 |
| Llama 3.1 8B | 69.4% | 77.8% | 2,234 | 0.96 |
| Ministral 8B | 80.0% | 96.5% | 2,256 | 0.31 |
| Qwen3.5-9B, reasoning on | 76.9% | 99.9% | 2,213 | 0.30 |
| Granite 4.2 8B | 76.8% | 99.8% | 2,256 | 0.30 |
| gpt-oss-20b | 73.4% | 99.4% | 2,253 | 0.31 |
| Gemma 4 26B A4B | 86.5% | 97.9% | 2,255 | 0.15 |
| Nemotron 3 Nano 30B A3B | 65.8% | 99.9% | 2,253 | 0.30 |
| Qwen3.5-9B, reasoning off (control) | 78.4% | 90.1% | 2,248 | 0.40 |

4 of the 10 small models take the top expected-points action in 99% or more of their valid replies in Condition C: Qwen3.5-9B, reasoning on; Granite 4.2 8B; gpt-oss-20b; Nemotron 3 Nano 30B A3B. A model that always took it would give up the same 0.30 as expected points alone.
