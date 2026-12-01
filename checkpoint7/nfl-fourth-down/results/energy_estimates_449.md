# Estimated energy and carbon of the replies behind the paper's figures

Written by energy/estimate_energy.py. Do not edit by hand.

These figures are **estimates** from EcoLogits 0.12.0, not measurements. They cover the 177,738 replies behind the 54 model+conditions. All of them together come to 14.3 to 19.7 kWh.

## How one reply is estimated

- EcoLogits takes the model's parameter counts, the reply's output tokens (reasoning tokens included) and the call's elapsed time. Input tokens do not enter the estimate.
- It assumes 16-bit weights, 80 GB cards in servers of eight, and 64 requests served at once. Our hosts may differ in each of these.
- The low end of a range uses a power usage effectiveness (PUE) of 1.09 and the low count of active parameters. The high end uses PUE 1.20 and the high count. PUE is the data centre's total electricity divided by its computers' electricity.
- Carbon is the energy times 384 g of CO2 equivalent per kWh, the United States average, for every reply.
- 'Per 1,000 replies' is the mean over every reply, invalid ones included, times 1,000, as the paper counts cost. The CSV file also divides by valid replies.
- 7,987 replies needed more than one attempt. 1,299 were retried inside one run. 6,688 more followed a failed call that was sent again in a later round. The estimate counts only the attempt that was kept.
- 119 replies report slightly more reasoning tokens than output tokens: 7,227 tokens in all, out of 161,001,474 output tokens. The estimate uses the output tokens as reported.

## Wording for the paper

Not yet approved for the 449 plays. Check each host below before reusing the wording approved for the 300 plays.

Where OpenRouter's public list placed each host on 30 November 2026, saved in [openrouter_hosts_11-30-2026-rev01.csv](openrouter_hosts_11-30-2026-rev01.csv). A headquarters does not show where a call ran.

| Host | Headquarters | Data centres listed |
|---|---|---|
| Anthropic | US | not listed |
| CoreWeave | US | US |
| DeepInfra | US | not listed |
| DekaLLM | ID | ID |
| Mistral | FR | not listed |
| Nebius | NL | not listed |
| OpenAI | US | not listed |
| Parasail | US | not listed |

## Energy and carbon per 1,000 replies

| Model | Condition | Replies | Mean output tokens per call | Estimated Wh per 1,000 replies | Estimated g CO2e per 1,000 replies |
|---|---|---|---|---|---|
| Gemma 3 4B | Condition A | 3,447 | 94 | 6.13 to 6.75 | 2.36 to 2.59 |
| Gemma 3 4B | Condition B | 3,447 | 93 | 6.03 to 6.64 | 2.32 to 2.55 |
| Gemma 3 4B | Condition C | 3,447 | 100 | 6.68 to 7.36 | 2.57 to 2.83 |
| Gemma 3 4B | Condition D | 3,447 | 97 | 6.06 to 6.67 | 2.33 to 2.56 |
| Gemma 3 4B | Condition E | 3,447 | 104 | 6.46 to 7.12 | 2.48 to 2.74 |
| Qwen 2.5 7B | Condition A | 3,447 | 60 | 4.62 to 5.09 | 1.78 to 1.96 |
| Qwen 2.5 7B | Condition B | 3,447 | 57 | 4.39 to 4.83 | 1.69 to 1.86 |
| Qwen 2.5 7B | Condition C | 3,447 | 60 | 4.81 to 5.29 | 1.85 to 2.03 |
| Qwen 2.5 7B | Condition D | 3,447 | 62 | 3.67 to 4.04 | 1.41 to 1.55 |
| Qwen 2.5 7B | Condition E | 3,447 | 65 | 3.78 to 4.17 | 1.45 to 1.6 |
| Llama 3.1 8B | Condition A | 3,447 | 96 | 6.52 to 7.18 | 2.51 to 2.76 |
| Llama 3.1 8B | Condition B | 3,447 | 94 | 6.33 to 6.96 | 2.43 to 2.68 |
| Llama 3.1 8B | Condition C | 3,447 | 97 | 6.46 to 7.11 | 2.48 to 2.73 |
| Llama 3.1 8B | Condition D | 3,447 | 88 | 6.26 to 6.9 | 2.41 to 2.65 |
| Llama 3.1 8B | Condition E | 3,447 | 92 | 6.59 to 7.26 | 2.53 to 2.79 |
| Ministral 8B | Condition A | 3,447 | 98 | 5.99 to 6.6 | 2.3 to 2.54 |
| Ministral 8B | Condition B | 3,447 | 94 | 5.78 to 6.37 | 2.22 to 2.45 |
| Ministral 8B | Condition C | 3,447 | 96 | 5.86 to 6.45 | 2.25 to 2.48 |
| Ministral 8B | Condition D | 3,447 | 95 | 5.86 to 6.45 | 2.25 to 2.48 |
| Ministral 8B | Condition E | 3,447 | 100 | 6.08 to 6.7 | 2.34 to 2.57 |
| Qwen3.5-9B, reasoning on | Condition A | 3,447 | 6,907 | 488 to 537 | 188 to 207 |
| Qwen3.5-9B, reasoning on | Condition B | 3,447 | 5,513 | 398 to 438 | 153 to 168 |
| Qwen3.5-9B, reasoning on | Condition C | 3,447 | 4,155 | 306 to 337 | 118 to 129 |
| Qwen3.5-9B, reasoning on | Condition D | 3,447 | 3,260 | 223 to 246 | 85.8 to 94.4 |
| Qwen3.5-9B, reasoning on | Condition E | 3,447 | 3,470 | 237 to 261 | 91.3 to 100 |
| Granite 4.2 8B | Condition A | 3,447 | 2,649 | 150 to 165 | 57.6 to 63.4 |
| Granite 4.2 8B | Condition B | 3,447 | 1,689 | 95.8 to 105 | 36.8 to 40.5 |
| Granite 4.2 8B | Condition C | 3,447 | 1,113 | 68.2 to 75.1 | 26.2 to 28.9 |
| Granite 4.2 8B | Condition D | 3,447 | 2,858 | 170 to 188 | 65.5 to 72.1 |
| Granite 4.2 8B | Condition E | 3,447 | 2,575 | 154 to 169 | 59.2 to 65.2 |
| gpt-oss-20b | Condition A | 3,447 | 979 | 52.1 to 57.3 | 20 to 22 |
| gpt-oss-20b | Condition B | 3,447 | 673 | 35.9 to 39.5 | 13.8 to 15.2 |
| gpt-oss-20b | Condition C | 3,447 | 242 | 13.6 to 15 | 5.23 to 5.75 |
| gpt-oss-20b | Condition D | 3,447 | 553 | 29.6 to 32.5 | 11.4 to 12.5 |
| gpt-oss-20b | Condition E | 3,447 | 523 | 28.1 to 30.9 | 10.8 to 11.9 |
| Gemma 4 26B A4B | Condition A | 3,447 | 977 | 57.1 to 62.9 | 22 to 24.2 |
| Gemma 4 26B A4B | Condition B | 3,447 | 1,043 | 62 to 68.2 | 23.8 to 26.2 |
| Gemma 4 26B A4B | Condition C | 3,447 | 800 | 46.7 to 51.4 | 18 to 19.8 |
| Gemma 4 26B A4B | Condition D | 3,447 | 672 | 39.6 to 43.6 | 15.2 to 16.8 |
| Gemma 4 26B A4B | Condition E | 3,447 | 782 | 46.1 to 50.7 | 17.7 to 19.5 |
| Nemotron 3 Nano 30B A3B | Condition A | 3,447 | 692 | 36.4 to 40 | 14 to 15.4 |
| Nemotron 3 Nano 30B A3B | Condition B | 3,447 | 570 | 30 to 33 | 11.5 to 12.7 |
| Nemotron 3 Nano 30B A3B | Condition C | 3,447 | 343 | 19.2 to 21.1 | 7.38 to 8.12 |
| Nemotron 3 Nano 30B A3B | Condition D | 3,447 | 494 | 26.8 to 29.5 | 10.3 to 11.3 |
| Nemotron 3 Nano 30B A3B | Condition E | 3,447 | 520 | 28.2 to 31.1 | 10.9 to 11.9 |
| Qwen3.5-9B, reasoning off (control) | Condition A | 3,447 | 103 | 7.47 to 8.23 | 2.87 to 3.16 |
| Qwen3.5-9B, reasoning off (control) | Condition B | 3,447 | 104 | 7.67 to 8.44 | 2.95 to 3.25 |
| Qwen3.5-9B, reasoning off (control) | Condition C | 3,447 | 117 | 9.08 to 9.99 | 3.49 to 3.84 |
| Qwen3.5-9B, reasoning off (control) | Condition D | 3,447 | 121 | 9.44 to 10.4 | 3.63 to 3.99 |
| Qwen3.5-9B, reasoning off (control) | Condition E | 3,447 | 123 | 9.54 to 10.5 | 3.67 to 4.04 |
| Claude Opus 5.5 | Large Models Baseline 1 | 1,347 | 304 | 974 to 1,940 | 374 to 747 |
| Claude Opus 5.5 | Large Models Baseline 2 | 1,347 | 350 | 1,120 to 2,230 | 430 to 857 |
| GPT-5.6 Sol | Large Models Baseline 1 | 1,347 | 99 | 393 to 904 | 151 to 347 |
| GPT-5.6 Sol | Large Models Baseline 2 | 1,347 | 124 | 483 to 1,110 | 186 to 428 |

## What each estimate assumes about the model

| Model | Total parameters, billions | Active parameters, billions | Counts from | Entry | Replies by host |
|---|---|---|---|---|---|
| Gemma 3 4B | 4.3 | 4.3 | the study's model facts | google/gemma-3-4b-it | DeepInfra 16,948, Parasail 287 |
| Qwen 2.5 7B | 7.62 | 7.62 | the study's model facts | Qwen/Qwen2.5-7B-Instruct | our Colab server 17,235 |
| Llama 3.1 8B | 8.03 | 8.03 | EcoLogits' list | huggingface_hub/meta-llama/Meta-Llama-3.1-8B-Instruct | DeepInfra 15,933, CoreWeave 1,302 |
| Ministral 8B | 8.02 | 8.02 | EcoLogits' list | mistralai/ministral-8b-2512 | Mistral 17,235 |
| Qwen3.5-9B, reasoning on | 9.65 | 9.65 | the study's model facts | Qwen/Qwen3.5-9B | DeepInfra 10,121, our Colab server 6,894, Parasail 220 |
| Granite 4.2 8B | 8.79 | 8.79 | the study's model facts | ibm-granite/granite-4.2-8b | CoreWeave 17,235 |
| gpt-oss-20b | 21 | 3.6 | EcoLogits' list | huggingface_hub/openai/gpt-oss-20b | DeepInfra 17,235 |
| Gemma 4 26B A4B | 26 | 4 | EcoLogits' list | google_genai/gemma-4-26b-a4b-it | CoreWeave 17,202, Parasail 33 |
| Nemotron 3 Nano 30B A3B | 31.6 | 3.5 | the study's model facts | nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16 | Nebius 17,235 |
| Qwen3.5-9B, reasoning off (control) | 9.65 | 9.65 | the study's model facts | Qwen/Qwen3.5-9B | DeepInfra 17,103, Parasail 132 |
| Claude Opus 5.5 | 670 | 70 to 200 | EcoLogits' list | anthropic/claude-opus-5-5 | Anthropic 2,694 |
| GPT-5.6 Sol | 900 | 90 to 300 | EcoLogits' list | openai/gpt-5.6-sol | OpenAI 2,694 |

Anthropic and OpenAI publish no sizes for their two models. EcoLogits' counts for them are its own guesses, which it marks 'model architecture not released'.

Qwen3.5-9B's count is the total of its weights files, which include an image encoder that our text prompts do not use.

## Where EcoLogits' sizes differ from the study's record

The estimate uses EcoLogits' count wherever it lists the model. The study's record is models/model_facts.json. Counts are in billions.

| Model | Total, EcoLogits | Total, study's record | Active, EcoLogits (low) | Active, study's record |
|---|---|---|---|---|
| Gemma 4 26B A4B | 26 | 25.8 | 4 | 3.8 |
| gpt-oss-20b | 21 | 20.9 | 3.6 | 3.6 |
| Ministral 8B | 8.02 | 8.92 | 8.02 | 8.92 |

For Ministral 8B, the study's record is the total of the weights files, which include an image encoder that our text prompts do not use. Mistral's model page gives 8.4 billion for the language model alone. With the study's record, the Condition B estimate would be 5.83 to 6.42 Wh per 1,000 replies instead of 5.78 to 6.37.

## Effect of EcoLogits' listed generation speeds

EcoLogits' own interface also uses a listed speed for some models. The main table does not, so that one method covers all twelve. This table shows both.

| Model | Condition | Wh per 1,000, main method | Wh per 1,000, with the listed speed |
|---|---|---|---|
| Ministral 8B | Condition A | 5.99 to 6.6 | 5.76 to 6.34 |
| Ministral 8B | Condition B | 5.78 to 6.37 | 5.55 to 6.11 |
| Ministral 8B | Condition C | 5.86 to 6.45 | 5.64 to 6.21 |
| Ministral 8B | Condition D | 5.86 to 6.45 | 5.61 to 6.18 |
| Ministral 8B | Condition E | 6.08 to 6.7 | 5.85 to 6.44 |
| Gemma 4 26B A4B | Condition A | 57.1 to 62.9 | 53.9 to 59.3 |
| Gemma 4 26B A4B | Condition B | 62 to 68.2 | 57.9 to 63.8 |
| Gemma 4 26B A4B | Condition C | 46.7 to 51.4 | 43.3 to 47.6 |
| Gemma 4 26B A4B | Condition D | 39.6 to 43.6 | 36.9 to 40.6 |
| Gemma 4 26B A4B | Condition E | 46.1 to 50.7 | 42.9 to 47.2 |
| Claude Opus 5.5 | Large Models Baseline 1 | 974 to 1,940 | 950 to 1,910 |
| Claude Opus 5.5 | Large Models Baseline 2 | 1,120 to 2,230 | 1,090 to 2,200 |
| GPT-5.6 Sol | Large Models Baseline 1 | 393 to 904 | 384 to 879 |
| GPT-5.6 Sol | Large Models Baseline 2 | 483 to 1,110 | 470 to 1,090 |

## Measured on Colab beside estimated, for the same calls

The measurement is the card's own power reading each second, from the first call to the last. It leaves out the rest of the server and the data centre. The nearest estimate is therefore EcoLogits' figure for the cards alone. All figures are Wh per 1,000 calls.

| Run | Card | Calls | Measured, card | Measured, card above idle | Estimated, card alone | Estimated, whole request with PUE |
|---|---|---|---|---|---|---|
| Qwen 2.5 7B, Condition C | L4 | 2,256 | 5.01 | 2.83 | 2.68 | 4.82 to 5.3 |
| Qwen 2.5 7B, Conditions D and E | A100 | 4,512 | 5.26 | 4.27 | 2.84 | 3.75 to 4.12 |
| Qwen3.5-9B reasoning on, Conditions D and E, calls after the restart | A100 | 238 | 164 | 136 | 149 | 210 to 231 |
| Qwen 2.5 7B, Conditions A to C, extra plays | L4 | 3,573 | 4.74 | 2.66 | 2.66 | 4.78 to 5.26 |
| Qwen 2.5 7B, Conditions D and E, extra plays | A100 | 2,382 | 4.94 | 4.09 | 2.86 | 3.69 to 4.07 |
| Qwen3.5-9B reasoning on, Conditions D and E, extra plays | A100 | 2,382 | 128 | 106 | 158 | 235 to 258 |
