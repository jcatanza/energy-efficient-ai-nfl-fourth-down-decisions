# Latency of the 200-play calls

Written by `scores_200/latency_200.py`; the method is in its opening comment. Seconds run from sending a request to receiving the whole reply, over the calls answered at the first attempt. Tokens and cost are over all calls of the model and system. A cost of "—" means no call carried a billed cost (Colab).

## Seven small non-reasoning models

| Model | System | Answered at the first attempt | Median seconds | 90th percentile seconds | Output tokens per call | Cost per 1,000 calls | Where it ran |
|---|---|---|---|---|---|---|---|
| Llama 3.2 1B | B | 600 of 600 | 0.98 | 1.36 | 68 | $0.018 | OpenRouter |
| Llama 3.2 1B | C | 600 of 600 | 1.00 | 1.37 | 70 | $0.019 | OpenRouter |
| Llama 3.2 1B | D | 600 of 600 | 1.10 | 1.48 | 80 | $0.021 | OpenRouter |
| Llama 3.2 3B | B | 578 of 600 | 1.71 | 2.32 | 92 | $0.038 | OpenRouter |
| Llama 3.2 3B | C | 565 of 600 | 1.62 | 2.26 | 91 | $0.039 | OpenRouter |
| Llama 3.2 3B | D | 579 of 600 | 1.55 | 2.26 | 89 | $0.039 | OpenRouter |
| Gemma 3 4B | B | 557 of 600 | 1.33 | 5.00 | 93 | $0.018 | OpenRouter |
| Gemma 3 4B | C | 585 of 600 | 1.09 | 2.94 | 93 | $0.020 | OpenRouter |
| Gemma 3 4B | D | 600 of 600 | 1.11 | 2.10 | 94 | $0.021 | OpenRouter |
| Qwen 2.5 7B | B | 600 of 600 | 0.67 | 0.81 | 60 | — | Colab, vLLM on an A100 |
| Qwen 2.5 7B | C | 600 of 600 | 0.64 | 0.77 | 57 | — | Colab, vLLM on an A100 |
| Qwen 2.5 7B | D | 600 of 600 | 0.63 | 0.74 | 56 | — | Colab, vLLM on an A100 |
| Command R7B | B | 600 of 600 | 1.28 | 1.66 | 69 | $0.017 | OpenRouter |
| Command R7B | C | 600 of 600 | 1.31 | 1.61 | 73 | $0.019 | OpenRouter |
| Command R7B | D | 599 of 600 | 1.32 | 1.67 | 70 | $0.019 | OpenRouter |
| Llama 3.1 8B | B | 600 of 600 | 3.29 | 4.20 | 97 | $0.007 | OpenRouter |
| Llama 3.1 8B | C | 600 of 600 | 3.13 | 4.17 | 94 | $0.008 | OpenRouter |
| Llama 3.1 8B | D | 600 of 600 | 3.42 | 5.10 | 97 | $0.008 | OpenRouter |
| Ministral 8B | B | 600 of 600 | 1.42 | 2.10 | 97 | $0.038 | OpenRouter |
| Ministral 8B | C | 600 of 600 | 1.38 | 2.05 | 95 | $0.042 | OpenRouter |
| Ministral 8B | D | 600 of 600 | 1.36 | 2.00 | 97 | $0.043 | OpenRouter |

## Five small reasoning models

| Model | System | Answered at the first attempt | Median seconds | 90th percentile seconds | Output tokens per call | Cost per 1,000 calls | Where it ran |
|---|---|---|---|---|---|---|---|
| Qwen3.5-9B, reasoning on | B | 600 of 600 | 200.37 | 457.19 | 6,494 | $1.008 | OpenRouter |
| Qwen3.5-9B, reasoning on | C | 600 of 600 | 160.88 | 333.10 | 5,480 | $0.867 | OpenRouter |
| Qwen3.5-9B, reasoning on | D | 600 of 600 | 82.19 | 158.73 | 3,409 | $0.535 | OpenRouter |
| Granite 4.2 8B | B | 600 of 600 | 20.43 | 46.63 | 2,345 | $0.359 | OpenRouter |
| Granite 4.2 8B | C | 600 of 600 | 16.78 | 44.16 | 1,864 | $0.289 | OpenRouter |
| Granite 4.2 8B | D | 600 of 600 | 9.66 | 20.47 | 791 | $0.129 | OpenRouter |
| gpt-oss-20b | B | 493 of 600 | 8.05 | 17.03 | 997 | $0.146 | OpenRouter |
| gpt-oss-20b | C | 484 of 600 | 6.06 | 14.04 | 694 | $0.104 | OpenRouter |
| gpt-oss-20b | D | 530 of 600 | 2.22 | 4.39 | 242 | $0.041 | OpenRouter |
| Gemma 4 26B A4B | B | 600 of 600 | 8.36 | 28.34 | 969 | $0.305 | OpenRouter |
| Gemma 4 26B A4B | C | 600 of 600 | 16.06 | 43.19 | 1,085 | $0.344 | OpenRouter |
| Gemma 4 26B A4B | D | 600 of 600 | 4.54 | 13.49 | 554 | $0.185 | OpenRouter |
| Nemotron 3 Nano 30B A3B | B | 600 of 600 | 2.75 | 4.99 | 656 | $0.168 | OpenRouter |
| Nemotron 3 Nano 30B A3B | C | 600 of 600 | 2.52 | 5.17 | 616 | $0.160 | OpenRouter |
| Nemotron 3 Nano 30B A3B | D | 580 of 600 | 1.74 | 11.09 | 259 | $0.075 | OpenRouter |
| Qwen3.5-9B, reasoning off (control) | B | 600 of 600 | 3.96 | 6.23 | 101 | $0.032 | OpenRouter |
| Qwen3.5-9B, reasoning off (control) | C | 600 of 600 | 4.47 | 7.50 | 105 | $0.037 | OpenRouter |
| Qwen3.5-9B, reasoning off (control) | D | 588 of 600 | 3.87 | 7.51 | 101 | $0.037 | OpenRouter |

## Claude Opus 5.5, GPT-5.6 Sol

| Model | System | Answered at the first attempt | Median seconds | 90th percentile seconds | Output tokens per call | Cost per 1,000 calls | Where it ran |
|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | E | 555 of 600 | 4.68 | 8.37 | 315 | $7.216 | OpenRouter |
| Claude Opus 5.5 | F | 550 of 600 | 5.08 | 9.65 | 361 | $8.300 | OpenRouter |
| GPT-5.6 Sol | E | 517 of 600 | 3.18 | 5.30 | 102 | $2.668 | OpenRouter |
| GPT-5.6 Sol | F | 517 of 600 | 3.32 | 6.03 | 127 | $3.282 | OpenRouter |
