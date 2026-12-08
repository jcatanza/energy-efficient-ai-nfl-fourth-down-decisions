# Cost and tokens per call, 449 plays

From checkpoint8/test-results-and-graphs/plays_449/model_performance.csv. Condition B for the small models, Large Models Baseline 2 for the large models.

Each cost per call is the mean billed price over the calls with a recorded price. The cost per valid decision applies that mean to all calls and divides by the valid decisions. The last column counts the calls without a price.

| Model | Calls | Valid | Input tokens per call | Output tokens per call | Reasoning tokens per call | Cost per 1,000 calls (USD, mean of priced calls) | Cost per 1,000 valid decisions (USD) | Calls with no price |
|---|---|---|---|---|---|---|---|---|
| Gemma 3 4B | 3,447 | 3,446 | 215 | 93 | 0 | 0.0204 | 0.0205 | 150 |
| Llama 3.1 8B | 3,447 | 3,399 | 191 | 94 | 0 | 0.0166 | 0.0169 | 150 |
| Qwen3.5-9B, reasoning off | 3,447 | 3,396 | 206 | 104 | 0 | 0.0382 | 0.0388 | 0 |
| Ministral 8B | 3,447 | 3,446 | 191 | 94 | 0 | 0.0381 | 0.0381 | 150 |
| gpt-oss-20b | 3,447 | 3,441 | 234 | 673 | 578 | 0.101 | 0.101 | 0 |
| Nemotron 3 Nano 30B A3B | 3,447 | 3,442 | 204 | 570 | 503 | 0.149 | 0.149 | 0 |
| Granite 4.2 8B | 3,447 | 3,447 | 222 | 1,689 | 1,605 | 0.261 | 0.261 | 0 |
| Gemma 4 26B A4B | 3,447 | 3,447 | 222 | 1,043 | 962 | 0.331 | 0.331 | 0 |
| Qwen3.5-9B, reasoning on | 3,447 | 3,349 | 204 | 5,513 | 4,803 | 0.949 | 0.977 | 0 |
| Qwen 2.5 7B (Colab) | 3,447 | 3,445 | 214 | 57 | not recorded | no bill per call | no bill per call | 3,447 |
| GPT-5.6 Sol | 1,347 | 1,347 | 184 | 124 | 64 | 3.22 | 3.22 | 0 |
| Claude Opus 5.5 | 1,347 | 1,347 | 269 | 350 | 199 | 8.08 | 8.08 | 0 |

## Calls with no recorded price, Conditions A and B (design calls, Colab excluded)

| Model | Condition | Calls | No price |
|---|---|---|---|
| Gemma 3 4B | A | 3,447 | 150 |
| Gemma 3 4B | B | 3,447 | 150 |
| Llama 3.1 8B | A | 3,447 | 150 |
| Llama 3.1 8B | B | 3,447 | 150 |
| Ministral 8B | A | 3,447 | 150 |
| Ministral 8B | B | 3,447 | 150 |

## Small models by condition: mean input tokens and cost per 1,000 calls (mean of priced calls)

| Model | A input | A cost | B input | B cost | C input | C cost | D input | D cost | E input | E cost |
|---|---|---|---|---|---|---|---|---|---|---|
| Gemma 3 4B | 182 | 0.0184 | 215 | 0.0204 | 280 | 0.0258 | 444 | 0.0333 | 477 | 0.0355 |
| Llama 3.1 8B | 162 | 0.0142 | 191 | 0.0166 | 251 | 0.0103 | 403 | 0.0148 | 432 | 0.0162 |
| Qwen3.5-9B, reasoning off | 172 | 0.0355 | 206 | 0.0382 | 270 | 0.0556 | 428 | 0.0773 | 462 | 0.0819 |
| Ministral 8B | 160 | 0.0343 | 191 | 0.0381 | 254 | 0.0382 | 408 | 0.0586 | 439 | 0.0623 |
| gpt-oss-20b | 205 | 0.143 | 234 | 0.101 | 295 | 0.0404 | 446 | 0.0878 | 475 | 0.0843 |
| Nemotron 3 Nano 30B A3B | 173 | 0.176 | 204 | 0.149 | 267 | 0.0983 | 421 | 0.144 | 452 | 0.152 |
| Granite 4.2 8B | 189 | 0.404 | 222 | 0.261 | 285 | 0.178 | 443 | 0.448 | 476 | 0.407 |
| Gemma 4 26B A4B | 189 | 0.308 | 222 | 0.331 | 287 | 0.264 | 451 | 0.241 | 484 | 0.277 |
| Qwen3.5-9B, reasoning on | 170 | 1.18 | 204 | 0.949 | 268 | 0.807 | 426 | none | 460 | none |
| Qwen 2.5 7B (Colab) | 183 | none | 214 | none | 277 | none | 431 | none | 462 | none |

| Condition | Lowest mean input tokens | Highest |
|---|---|---|
| A | 160 | 205 |
| B | 191 | 234 |
| C | 251 | 295 |
| D | 403 | 451 |
| E | 432 | 484 |

## Colab sessions (inference time priced at each session's own rate, 0.10 USD per unit)

| Model | Card | Card as recorded | Conditions | Calls | Inference seconds | Units an hour | USD |
|---|---|---|---|---|---|---|---|
| qwen-2.5-7b-instruct | L4 | NVIDIA L4 | A, B, C | 3,573 | 848.6 | 2.33 | 0.0549 |
| qwen-2.5-7b-instruct | A100 | NVIDIA A100-SXM4-80GB | D, E | 2,382 | 123.3 | 10.99 | 0.0376 |
| qwen3.5-9b | A100 | NVIDIA A100-SXM4-40GB | D, E | 2,382 | 3,840.6 | 8.36 | 0.8919 |
| qwen-2.5-7b-instruct | L4 | NVIDIA L4 | C | 2,256 | 568.1 | 2.33 | 0.0368 |
| qwen-2.5-7b-instruct | L4 | NVIDIA L4 | A, B, F | 4,968 | 1,146.4 | 2.33 | 0.0742 |
| qwen-2.5-7b-instruct | A100 | NVIDIA A100 | D, E | 4,512 | 266.3 | 6.73 | 0.0498 |
| qwen3.5-9b | A100 | NVIDIA A100-SXM4-40GB | D, E | 4,274 | not recorded | not recorded | not recorded |
| qwen3.5-9b | A100 | NVIDIA A100-SXM4-80GB | D, E | 238 | 388.8 | 6.73 | 0.0727 |

| Quoted figure | USD per 1,000 calls |
|---|---|
| Qwen 2.5 7B, Condition C, L4 | 0.0160 |
| Qwen 2.5 7B, Conditions D and E, A100 | 0.0127 |
| Qwen3.5-9B reasoning on, Conditions D and E, A100 (sessions with a recorded time) | 0.3681 |
