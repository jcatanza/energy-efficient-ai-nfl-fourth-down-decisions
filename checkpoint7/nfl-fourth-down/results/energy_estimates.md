# Estimated energy and carbon of the replies behind the paper's figures

Written by energy/estimate_energy.py. Do not edit by hand.

These figures are **estimates** from EcoLogits 0.12.0, not measurements. They cover the 116,400 replies behind the 54 model+conditions. All of them together come to 9.44 to 13.1 kWh.

## How one reply is estimated

- EcoLogits takes the model's parameter counts, the reply's output tokens (reasoning tokens included) and the call's elapsed time. Input tokens do not enter the estimate.
- It assumes 16-bit weights, 80 GB cards in servers of eight, and 64 requests served at once. Our hosts may differ in each of these.
- The low end of a range uses a power usage effectiveness (PUE) of 1.09 and the low count of active parameters. The high end uses PUE 1.20 and the high count. PUE is the data centre's total electricity divided by its computers' electricity.
- Carbon is the energy times 384 g of CO2 equivalent per kWh, the United States average, for every reply.
- 'Per 1,000 replies' is the mean over every reply, invalid ones included, times 1,000, as the paper counts cost. The CSV file also divides by valid replies.
- 7,919 replies needed more than one attempt. 1,233 were retried inside one run. 6,686 more followed a failed call that was sent again in a later round. The estimate counts only the attempt that was kept.
- 79 replies report slightly more reasoning tokens than output tokens: 3,829 tokens in all, out of 104,557,672 output tokens. The estimate uses the output tokens as reported.

## Wording for the paper (approved 30 November 2026 UTC)

We converted the estimated energy to carbon dioxide equivalent with one factor, the United States average in EcoLogits (384 g per kWh). This figure counts the electricity used, not the manufacture of the hardware. The US location is an assumption, because we did not verify where any call ran. Ministral 8B, Nemotron 3 Nano 30B A3B and part of gpt-oss-20b ran on hosts based outside the United States.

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
| Gemma 3 4B | Condition A | 2,256 | 94 | 6.1 to 6.72 | 2.35 to 2.58 |
| Gemma 3 4B | Condition B | 2,256 | 93 | 6.01 to 6.62 | 2.31 to 2.54 |
| Gemma 3 4B | Condition C | 2,256 | 100 | 6.78 to 7.46 | 2.6 to 2.87 |
| Gemma 3 4B | Condition D | 2,256 | 97 | 5.86 to 6.45 | 2.25 to 2.48 |
| Gemma 3 4B | Condition E | 2,256 | 104 | 6.25 to 6.88 | 2.4 to 2.65 |
| Qwen 2.5 7B | Condition A | 2,256 | 60 | 4.48 to 4.93 | 1.72 to 1.89 |
| Qwen 2.5 7B | Condition B | 2,256 | 57 | 4.25 to 4.68 | 1.63 to 1.8 |
| Qwen 2.5 7B | Condition C | 2,256 | 60 | 4.82 to 5.3 | 1.85 to 2.04 |
| Qwen 2.5 7B | Condition D | 2,256 | 62 | 3.7 to 4.07 | 1.42 to 1.57 |
| Qwen 2.5 7B | Condition E | 2,256 | 64 | 3.79 to 4.17 | 1.46 to 1.6 |
| Llama 3.1 8B | Condition A | 2,256 | 97 | 7.09 to 7.81 | 2.73 to 3 |
| Llama 3.1 8B | Condition B | 2,256 | 94 | 6.84 to 7.53 | 2.63 to 2.9 |
| Llama 3.1 8B | Condition C | 2,256 | 97 | 6.97 to 7.67 | 2.68 to 2.95 |
| Llama 3.1 8B | Condition D | 2,256 | 88 | 6.93 to 7.63 | 2.66 to 2.93 |
| Llama 3.1 8B | Condition E | 2,256 | 92 | 7.27 to 8 | 2.79 to 3.08 |
| Ministral 8B | Condition A | 2,256 | 98 | 6.14 to 6.75 | 2.36 to 2.6 |
| Ministral 8B | Condition B | 2,256 | 95 | 5.95 to 6.55 | 2.29 to 2.52 |
| Ministral 8B | Condition C | 2,256 | 96 | 6.03 to 6.64 | 2.32 to 2.55 |
| Ministral 8B | Condition D | 2,256 | 96 | 6.04 to 6.65 | 2.32 to 2.56 |
| Ministral 8B | Condition E | 2,256 | 100 | 6.26 to 6.89 | 2.41 to 2.65 |
| Qwen3.5-9B, reasoning on | Condition A | 2,256 | 6,887 | 474 to 522 | 182 to 201 |
| Qwen3.5-9B, reasoning on | Condition B | 2,256 | 5,505 | 387 to 426 | 149 to 164 |
| Qwen3.5-9B, reasoning on | Condition C | 2,256 | 4,161 | 309 to 340 | 119 to 131 |
| Qwen3.5-9B, reasoning on | Condition D | 2,256 | 3,232 | 221 to 243 | 85 to 93.6 |
| Qwen3.5-9B, reasoning on | Condition E | 2,256 | 3,436 | 235 to 259 | 90.3 to 99.4 |
| Granite 4.2 8B | Condition A | 2,256 | 2,659 | 149 to 164 | 57.4 to 63.1 |
| Granite 4.2 8B | Condition B | 2,256 | 1,709 | 96.4 to 106 | 37 to 40.8 |
| Granite 4.2 8B | Condition C | 2,256 | 1,112 | 70.5 to 77.6 | 27.1 to 29.8 |
| Granite 4.2 8B | Condition D | 2,256 | 2,840 | 173 to 190 | 66.3 to 73 |
| Granite 4.2 8B | Condition E | 2,256 | 2,507 | 153 to 169 | 58.9 to 64.9 |
| gpt-oss-20b | Condition A | 2,256 | 977 | 52 to 57.2 | 20 to 22 |
| gpt-oss-20b | Condition B | 2,256 | 672 | 35.9 to 39.6 | 13.8 to 15.2 |
| gpt-oss-20b | Condition C | 2,256 | 248 | 14.1 to 15.6 | 5.44 to 5.99 |
| gpt-oss-20b | Condition D | 2,256 | 504 | 30.5 to 33.5 | 11.7 to 12.9 |
| gpt-oss-20b | Condition E | 2,256 | 477 | 29.3 to 32.3 | 11.3 to 12.4 |
| Gemma 4 26B A4B | Condition A | 2,256 | 941 | 55.9 to 61.5 | 21.5 to 23.6 |
| Gemma 4 26B A4B | Condition B | 2,256 | 1,038 | 61.7 to 67.9 | 23.7 to 26.1 |
| Gemma 4 26B A4B | Condition C | 2,256 | 766 | 44.6 to 49.1 | 17.1 to 18.9 |
| Gemma 4 26B A4B | Condition D | 2,256 | 652 | 39.4 to 43.4 | 15.2 to 16.7 |
| Gemma 4 26B A4B | Condition E | 2,256 | 744 | 45.6 to 50.2 | 17.5 to 19.3 |
| Nemotron 3 Nano 30B A3B | Condition A | 2,256 | 694 | 35.5 to 39.1 | 13.7 to 15 |
| Nemotron 3 Nano 30B A3B | Condition B | 2,256 | 573 | 29.5 to 32.4 | 11.3 to 12.5 |
| Nemotron 3 Nano 30B A3B | Condition C | 2,256 | 341 | 19 to 20.9 | 7.29 to 8.03 |
| Nemotron 3 Nano 30B A3B | Condition D | 2,256 | 495 | 26.4 to 29 | 10.1 to 11.2 |
| Nemotron 3 Nano 30B A3B | Condition E | 2,256 | 512 | 27.4 to 30.2 | 10.5 to 11.6 |
| Qwen3.5-9B, reasoning off (control) | Condition A | 2,256 | 103 | 7.37 to 8.11 | 2.83 to 3.12 |
| Qwen3.5-9B, reasoning off (control) | Condition B | 2,256 | 104 | 7.57 to 8.34 | 2.91 to 3.2 |
| Qwen3.5-9B, reasoning off (control) | Condition C | 2,256 | 117 | 9.21 to 10.1 | 3.54 to 3.9 |
| Qwen3.5-9B, reasoning off (control) | Condition D | 2,256 | 120 | 9.63 to 10.6 | 3.7 to 4.08 |
| Qwen3.5-9B, reasoning off (control) | Condition E | 2,256 | 122 | 9.78 to 10.8 | 3.76 to 4.14 |
| Claude Opus 5.5 | Large Models Baseline 1 | 900 | 310 | 1,000 to 1,990 | 385 to 767 |
| Claude Opus 5.5 | Large Models Baseline 2 | 900 | 357 | 1,150 to 2,280 | 441 to 877 |
| GPT-5.6 Sol | Large Models Baseline 1 | 900 | 99 | 400 to 919 | 154 to 353 |
| GPT-5.6 Sol | Large Models Baseline 2 | 900 | 121 | 480 to 1,100 | 185 to 423 |

## What each estimate assumes about the model

| Model | Total parameters, billions | Active parameters, billions | Counts from | Entry | Replies by host |
|---|---|---|---|---|---|
| Gemma 3 4B | 4.3 | 4.3 | the study's model facts | google/gemma-3-4b-it | DeepInfra 10,993, Parasail 287 |
| Qwen 2.5 7B | 7.62 | 7.62 | the study's model facts | Qwen/Qwen2.5-7B-Instruct | our Colab server 11,280 |
| Llama 3.1 8B | 8.03 | 8.03 | EcoLogits' list | huggingface_hub/meta-llama/Meta-Llama-3.1-8B-Instruct | DeepInfra 9,978, CoreWeave 1,302 |
| Ministral 8B | 8.02 | 8.02 | EcoLogits' list | mistralai/ministral-8b-2512 | Mistral 11,280 |
| Qwen3.5-9B, reasoning on | 9.65 | 9.65 | the study's model facts | Qwen/Qwen3.5-9B | DeepInfra 6,548, our Colab server 4,512, Parasail 220 |
| Granite 4.2 8B | 8.79 | 8.79 | the study's model facts | ibm-granite/granite-4.2-8b | CoreWeave 11,280 |
| gpt-oss-20b | 21 | 3.6 | EcoLogits' list | huggingface_hub/openai/gpt-oss-20b | DeepInfra 6,768, DekaLLM 4,512 |
| Gemma 4 26B A4B | 26 | 4 | EcoLogits' list | google_genai/gemma-4-26b-a4b-it | CoreWeave 11,250, Parasail 30 |
| Nemotron 3 Nano 30B A3B | 31.6 | 3.5 | the study's model facts | nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16 | Nebius 11,280 |
| Qwen3.5-9B, reasoning off (control) | 9.65 | 9.65 | the study's model facts | Qwen/Qwen3.5-9B | DeepInfra 11,148, Parasail 132 |
| Claude Opus 5.5 | 670 | 70 to 200 | EcoLogits' list | anthropic/claude-opus-5-5 | Anthropic 1,800 |
| GPT-5.6 Sol | 900 | 90 to 300 | EcoLogits' list | openai/gpt-5.6-sol | OpenAI 1,800 |

Anthropic and OpenAI publish no sizes for their two models. EcoLogits' counts for them are its own guesses, which it marks 'model architecture not released'.

Qwen3.5-9B's count is the total of its weights files, which include an image encoder that our text prompts do not use.

## Where EcoLogits' sizes differ from the study's record

The estimate uses EcoLogits' count wherever it lists the model. The study's record is models/model_facts.json. Counts are in billions.

| Model | Total, EcoLogits | Total, study's record | Active, EcoLogits (low) | Active, study's record |
|---|---|---|---|---|
| Gemma 4 26B A4B | 26 | 25.8 | 4 | 3.8 |
| gpt-oss-20b | 21 | 20.9 | 3.6 | 3.6 |
| Ministral 8B | 8.02 | 8.92 | 8.02 | 8.92 |

For Ministral 8B, the study's record is the total of the weights files, which include an image encoder that our text prompts do not use. Mistral's model page gives 8.4 billion for the language model alone. With the study's record, the Condition B estimate would be 6 to 6.61 Wh per 1,000 replies instead of 5.95 to 6.55.

## Effect of EcoLogits' listed generation speeds

EcoLogits' own interface also uses a listed speed for some models. The main table does not, so that one method covers all twelve. This table shows both.

| Model | Condition | Wh per 1,000, main method | Wh per 1,000, with the listed speed |
|---|---|---|---|
| Ministral 8B | Condition A | 6.14 to 6.75 | 5.81 to 6.39 |
| Ministral 8B | Condition B | 5.95 to 6.55 | 5.62 to 6.19 |
| Ministral 8B | Condition C | 6.03 to 6.64 | 5.71 to 6.29 |
| Ministral 8B | Condition D | 6.04 to 6.65 | 5.69 to 6.27 |
| Ministral 8B | Condition E | 6.26 to 6.89 | 5.94 to 6.53 |
| Gemma 4 26B A4B | Condition A | 55.9 to 61.5 | 52.4 to 57.7 |
| Gemma 4 26B A4B | Condition B | 61.7 to 67.9 | 58.3 to 64.2 |
| Gemma 4 26B A4B | Condition C | 44.6 to 49.1 | 41.4 to 45.6 |
| Gemma 4 26B A4B | Condition D | 39.4 to 43.4 | 36.4 to 40.1 |
| Gemma 4 26B A4B | Condition E | 45.6 to 50.2 | 41.7 to 45.9 |
| Claude Opus 5.5 | Large Models Baseline 1 | 1,000 to 1,990 | 970 to 1,950 |
| Claude Opus 5.5 | Large Models Baseline 2 | 1,150 to 2,280 | 1,110 to 2,240 |
| GPT-5.6 Sol | Large Models Baseline 1 | 400 to 919 | 388 to 883 |
| GPT-5.6 Sol | Large Models Baseline 2 | 480 to 1,100 | 462 to 1,060 |

## Measured on Colab beside estimated, for the same calls

The measurement is the card's own power reading each second, from the first call to the last. It leaves out the rest of the server and the data centre. The nearest estimate is therefore EcoLogits' figure for the cards alone. All figures are Wh per 1,000 calls.

| Run | Card | Calls | Measured, card | Measured, card above idle | Estimated, card alone | Estimated, whole request with PUE |
|---|---|---|---|---|---|---|
| Qwen 2.5 7B, Condition C | L4 | 2,256 | 5.01 | 2.83 | 2.68 | 4.82 to 5.3 |
| Qwen 2.5 7B, Conditions D and E | A100 | 4,512 | 5.26 | 4.27 | 2.84 | 3.75 to 4.12 |
| Qwen3.5-9B reasoning on, Conditions D and E, calls after the restart | A100 | 238 | 164 | 136 | 149 | 210 to 231 |
