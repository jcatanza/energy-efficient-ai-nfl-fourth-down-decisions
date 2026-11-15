# Gemma 4 26B A4B with 4-bit weights on Colab, against 16-bit on OpenRouter

Written by `colab/score_gemma4_colab.py`; the method is in its opening comment. The Colab run used `cyankiwi/gemma-4-26B-A4B-it-AWQ-4bit` on an NVIDIA A100-SXM4-40GB, vLLM 0.31.0, with thinking on, at temperature 0.7 with seeds 1 to 3. OpenRouter served Google's 16-bit weights with the same settings.

## Decisions

Each given-up cell is the win probability given up per valid reply, in percentage points, with its 95% range from 10,000 redraws of whole games. The reliability test is one-sided (the share of redraws at or above 1.0); the difference is paired by play and two-sided. Both are Holm adjusted over the three systems. Same choice counts the calls, paired by play and seed, whose valid replies chose the same action; at temperature 0.7 two runs on one server also differ on some calls.

| System | OpenRouter, 16-bit | Colab, 4-bit | Colab reliable | Colab minus OpenRouter | Same choice |
|---|---|---|---|---|---|
| B | 0.33 (0.18 to 0.58) | 0.35 (0.18 to 0.60) | yes (Holm-adjusted p < 0.001) | 0.01 (-0.05 to 0.09), p = 0.681, Holm-adjusted p = 1.000 | 547 of 599 |
| C | 0.23 (0.12 to 0.39) | 0.31 (0.20 to 0.44) | yes (Holm-adjusted p < 0.001) | 0.08 (-0.12 to 0.25), p = 0.372, Holm-adjusted p = 1.000 | 534 of 600 |
| D | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | yes (Holm-adjusted p < 0.001) | 0.00 (0.00 to 0.00), p = 1.000, Holm-adjusted p = 1.000 | 599 of 599 |

| Change from the success probabilities | C minus B |
|---|---|
| OpenRouter, 16-bit | -0.10 (-0.21 to -0.02) over 200 plays, p = 0.011 |
| Colab, 4-bit | -0.04 (-0.31 to 0.15) over 200 plays, p = 0.801 |

## Hardware and cost of the full run

Every figure except the session's hours, the idle power and the reasoning tokens was rebuilt from the saved files and matches the notebook's summary.

| What it counts | Value |
|---|---|
| Valid replies | 1,800 of 1,800 |
| Tokens per call | 212 in, 876 out, of which 797 thinking (per valid reply) |
| Seconds per call, 16 calls at a time | median 7.63, 90th percentile 21.26 |
| Time for all the calls | 20.5 minutes |
| Time to first token | mean 0.045 s, 90th percentile 0.058 s |
| Tokens per second in each reply, after the first | 80.7 |
| Energy during the calls | 92.24 Wh, 73.79 Wh above idle |
| Energy per valid decision | 0.051 Wh, 0.041 Wh above idle |
| Card power | 54.0 W idle, 270 W mean during the calls |
| Weights | 17.2 GB as Hugging Face counts it, 16.0 GiB |
| Peak card memory | 36.7 GiB of the card's 40 GiB; vLLM reserves about 90% of the card in advance, so this is the reservation, not the need |
| Peak system memory | 11.4 GiB |
| Session | 1.07 hours, pilot included |
| Compute units at 16.73 per hour, the rate in step 1 | 17.98, $1.80 |
| Compute units at 6.73 per hour, the rate Joseph read in the panel | 7.23, $0.72 |
| The calls alone, at the two rates | $0.57 and $0.23 |
| OpenRouter's bill for the same 1,800 calls, 16-bit | $0.50 |
