# Supplement to the EMC2 paper

This supplement belongs to the workshop paper "Toward Energy-Efficient AI: Quantitative and Heuristic Prompt Augmentation as an Alternative to Language Model Scale". The program `paper_emc2/supplement.py` writes it from the saved replies.

## The names of the conditions

The paper, the code and the study's older files name the conditions differently. Every prompt also gives the game state and lists the offered actions.

| The paper | Added to the game state | `condition` in the saved replies | Older name (study log, early files) | Lu Zhu's programs |
|---|---|---|---|---|
| Condition A | nothing | `none` | system B | Test A |
| Condition B | action-success probabilities | `components` | system C | Test B |
| Condition C | action-success probabilities and expected points | `risk_no_labels` | system G without labels | Test C |
| Condition D | heuristic rules | `heuristics_b` | system B+H | Test D |
| Condition E | action-success probabilities and heuristic rules | `heuristics_c` | system C+H | Test E |
| Condition A, large models | nothing | `none` | system E | Large Models Baseline 1 |
| Condition B, large models | action-success probabilities | `components` | system F | Large Models Baseline 2 |

The older letters differ from the paper's: system B is Condition A, and system C is Condition B. System G gave Condition C's inputs plus two risk labels; the paper does not use it. System H is the program that follows the six heuristic rules exactly, one of the paper's two benchmarks.

## The models, their hosts and their settings

Each row counts the calls of the study design: for a small-model configuration, Conditions A to E on all 449 plays in every order the design asks for; for a large model, Conditions A and B on all 449 plays in the usual order. Each prompt was sent three times, with seeds 1, 2 and 3. Every call to OpenRouter named the hosts it could run on, with fallbacks to other hosts switched off; the table names the hosts that answered. The number format is the one the host states for the weights; bf16 and fp8 use 16 and 8 bits per weight. The Colab runs served the weights with vLLM on the graphics card named. The last column gives the first and last start date of the run files that hold the configuration's calls.

| Configuration | Identifier | Host and number format (calls) | Temperature | Output limit (tokens) | Reasoning | Calls | Run files started |
|---|---|---|---|---|---|---|---|
| Gemma 3 4B | `google/gemma-3-4b-it` | DeepInfra through OpenRouter, bf16 (16,948); Parasail through OpenRouter, bf16 (287) | 0.7 | 1,500 | none (not a reasoning model) | 17,235 | 2026-11-08 to 2026-11-30 |
| Llama 3.1 8B | `meta-llama/llama-3.1-8b-instruct` | DeepInfra through OpenRouter, fp8 (15,933); CoreWeave through OpenRouter, bf16 (1,302) | 0.7 | 1,500 | none (not a reasoning model) | 17,235 | 2026-11-08 to 2026-11-30 |
| Qwen3.5-9B, reasoning off | `qwen/qwen3.5-9b` | DeepInfra through OpenRouter, bf16 (17,103); Parasail through OpenRouter, bf16 (132) | 0.7 | 16,000 | off | 17,235 | 2026-11-10 to 2026-11-30 |
| Ministral 8B | `mistralai/ministral-8b-2512` | Mistral through OpenRouter, not stated (17,235) | 0.7 | 1,500 | none (not a reasoning model) | 17,235 | 2026-11-08 to 2026-11-30 |
| gpt-oss-20b | `openai/gpt-oss-20b` | DeepInfra through OpenRouter, bf16 (17,235) | 0.7 | 16,000 | on | 17,235 | 2026-11-10 to 2026-11-30 |
| Nemotron 3 Nano 30B A3B | `nvidia/nemotron-3-nano-30b-a3b` | Nebius through OpenRouter, fp8 (17,235) | 0.7 | 16,000 | on | 17,235 | 2026-11-10 to 2026-11-30 |
| Granite 4.2 8B | `ibm-granite/granite-4.2-8b` | CoreWeave through OpenRouter, bf16 (17,235) | 0.7 | 16,000 | on | 17,235 | 2026-11-10 to 2026-11-30 |
| Gemma 4 26B A4B | `google/gemma-4-26b-a4b-it` | CoreWeave through OpenRouter, bf16 (17,202); Parasail through OpenRouter, bf16 (33) | 0.7 | 16,000 | on | 17,235 | 2026-11-10 to 2026-11-30 |
| Qwen3.5-9B, reasoning on | `qwen/qwen3.5-9b` Colab: weights `Qwen/Qwen3.5-9B` (revision c202236235762e1c871ad0ccb60c8ee5ba337b9a), vLLM 0.31.0. | DeepInfra through OpenRouter, bf16 (10,121); Google Colab, NVIDIA A100-SXM4-80GB (4,512); Google Colab, NVIDIA A100-SXM4-40GB (2,382); Parasail through OpenRouter, bf16 (220) | 0.7 | 16,000 | on | 17,235 | 2026-11-10 to 2026-11-30 |
| Qwen 2.5 7B | `qwen/qwen-2.5-7b-instruct` Colab: weights `Qwen/Qwen2.5-7B-Instruct` (revision not pinned), vLLM 0.31.0. | Google Colab, NVIDIA L4 (5,829); Google Colab, NVIDIA L4 (study log entry 79) (4,512); Google Colab, NVIDIA A100-SXM4-40GB (4,512); Google Colab, NVIDIA A100-SXM4-80GB (2,382) | 0.7 | 1,500 | none (not a reasoning model) | 17,235 | 2026-11-11 to 2026-12-01 |
| GPT-5.6 Sol | `openai/gpt-5.6-sol` | OpenAI through OpenRouter, not stated (2,694) | not sent (the host's default) | 16,000 | the model's own (no switch sent) | 2,694 | 2026-11-10 to 2026-11-30 |
| Claude Opus 5.5 | `anthropic/claude-opus-5.5` | Anthropic through OpenRouter, not stated (2,694) | not sent (the host's default) | 16,000 | the model's own (no switch sent) | 2,694 | 2026-11-10 to 2026-11-30 |

The rows add up to 177,738 calls. The page on invalid replies, `checkpoint7/nfl-fourth-down/results/invalid_as_worst_equal_weights_449.md`, counts the same 177,738 replies behind the paper's 54 configurations.

## How the H1 limit was chosen

We set the 1-point cut-off of the reliability test on 7 November 2026, before any model ran, and kept it on 10 November, before any of the 200 test plays was scored. We chose the H1 limit, a quarter of that cut-off, on 17 November 2026, after we had seen first results. With any limit from 0.20 to 0.73 points, Gemma 4 is the only small model that passes against both large models (`paper_emc2/h1_limit_check.py`).

## Where the prompts, replies and code are

| What | Where |
|---|---|
| Every prompt of Conditions A to E, word for word, play by play | the case files in `checkpoint7/nfl-fourth-down/` `cases_200/`, `cases_between/` and `cases_extra/`, with the other orders of the actions in `position/` for the first 200 plays |
| One play's five prompts, and the check that every saved reply answered a saved prompt | `checkpoint7/nfl-fourth-down/paper_emc2/SAMPLE_PROMPTS.md` |
| The programs that built the prompts of Conditions C to E | `checkpoint7/nfl-fourth-down/system_g/` and `checkpoint7/nfl-fourth-down/rules_page/` |
| Every saved reply, with its prompt's checksum, host, settings and time | `checkpoint7/nfl-fourth-down/results/` |
| The program that sent every call | `checkpoint7/nfl-fourth-down/run_trial.py` |
| The Colab notebooks and their makers | `checkpoint7/nfl-fourth-down/colab/` |
| The programs behind every number of the paper | `checkpoint7/nfl-fourth-down/paper_emc2/` (its README gives the order) |
| The study's record of every decision, run and check | `checkpoint7/nfl-fourth-down/study_log.md` |

## Checks of the models' rationales

Every prompt also asks for a brief justification, its rationale. The study checked these rationales in four ways and also tested asking for the rationale first. The paper reports none of this. [A separate page](RATIONALE_CHECKS.md) restates this work under the paper's names, with the plays that each part covers.

## Studies the paper does not report

The study also ran nine side studies that the paper leaves out. Among them are trained models, two kinds of decision model and a check of the models' training dates. [A separate page](OTHER_STUDIES.md) restates them under the paper's names, with the plays that each one covers.
