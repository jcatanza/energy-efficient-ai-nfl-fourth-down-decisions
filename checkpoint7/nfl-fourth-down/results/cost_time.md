# Cost and time per decision

Cost comes from each call's tokens and the price of the host the model ran on, as OpenRouter listed it on 10 November 2026 (costs/prices_2026-11-10.json). Time is the elapsed time of each call, retries included. Every call counts, valid or not.

| Model | Host | Calls | Input tokens per call | Output tokens per call | Cost per decision (US dollars) | Cost per 1,000 decisions | Median seconds | 90th-percentile seconds | Given up, game situation only |
|---|---|---|---|---|---|---|---|---|---|
| command-r7b-12-2024 | cohere | 450 | 199 | 70 | 0.000018 | 0.02 | 1.2 | 1.5 | 2.30 |
| gemma-3-4b-it | deepinfra/bf16 | 450 | 205 | 94 | 0.000020 | 0.02 | 1.7 | 3.3 | 1.40 |
| llama-3.1-8b-instruct | deepinfra/fp8 | 450 | 180 | 96 | 0.000007 | 0.01 | 2.9 | 3.6 | 1.58 |
| llama-3.2-1b-instruct | cloudflare | 450 | 181 | 73 | 0.000019 | 0.02 | 0.9 | 1.2 | 2.93 |
| llama-3.2-3b-instruct | parasail/bf16 | 450 | 181 | 90 | 0.000039 | 0.04 | 0.5 | 1.6 | 2.61 |
| ministral-8b-2512 | mistral | 450 | 180 | 97 | 0.000042 | 0.04 | 1.5 | 2.4 | 2.03 |
| qwen-2.5-7b-instruct | phala | 450 | 203 | 56 | 0.000031 | 0.03 | 0.8 | 1.1 | 2.30 |
| claude-opus-5.5 | anthropic | 300 | 248 | 323 | 0.007456 | 7.46 | 5.1 | 36.5 | 0.10 |
| gpt-5.6-sol | openai | 300 | 169 | 107 | 0.002811 | 2.81 | 4.0 | 35.3 | 0.17 |

## Check against the billed cost

| Model | Computed from tokens | Billed by OpenRouter |
|---|---|---|
| claude-opus-5.5 | 2.237 | 2.237 |
| gpt-5.6-sol | 0.843 | 0.843 |
