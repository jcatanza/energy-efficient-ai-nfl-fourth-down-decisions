# Does each 200-play rationale argue for the model's choice?

Written by `judge/judge_200.py`; the method is in its opening comment. The judge is gpt-oss-120b. Each share is over the model's valid replies in the system, from run 1. "Does not argue for its choice" joins "argues for another" and "unclear". Same in both runs counts the replies whose two runs gave the same verdict. The three retired models, Llama 3.2 1B, Llama 3.2 3B and Command R7B, keep their own rows; the group of small models still in the study leaves them out.

## All seven small non-reasoning models, the three retired ones included

| Model | System | Valid replies | Argues for its choice | Does not argue for its choice | Judge failed | Same in both runs |
|---|---|---|---|---|---|---|
| Llama 3.2 1B | B | 430 | 90.5% | 9.5% | 0.0% | 423 of 430 |
| Llama 3.2 1B | C | 488 | 96.5% | 3.5% | 0.0% | 483 of 488 |
| Llama 3.2 1B | D | 570 | 95.4% | 4.6% | 0.0% | 569 of 570 |
| Llama 3.2 3B | B | 600 | 99.8% | 0.2% | 0.0% | 600 of 600 |
| Llama 3.2 3B | C | 598 | 99.2% | 0.8% | 0.0% | 598 of 598 |
| Llama 3.2 3B | D | 600 | 99.8% | 0.2% | 0.0% | 599 of 600 |
| Gemma 3 4B | B | 600 | 100.0% | 0.0% | 0.0% | 600 of 600 |
| Gemma 3 4B | C | 600 | 100.0% | 0.0% | 0.0% | 600 of 600 |
| Gemma 3 4B | D | 600 | 100.0% | 0.0% | 0.0% | 600 of 600 |
| Qwen 2.5 7B | B | 600 | 98.8% | 1.2% | 0.0% | 596 of 598 |
| Qwen 2.5 7B | C | 600 | 99.8% | 0.2% | 0.0% | 600 of 600 |
| Qwen 2.5 7B | D | 600 | 99.8% | 0.2% | 0.0% | 599 of 600 |
| Command R7B | B | 600 | 99.5% | 0.5% | 0.0% | 599 of 600 |
| Command R7B | C | 600 | 98.0% | 2.0% | 0.0% | 596 of 600 |
| Command R7B | D | 600 | 99.2% | 0.8% | 0.0% | 599 of 600 |
| Llama 3.1 8B | B | 592 | 100.0% | 0.0% | 0.0% | 592 of 592 |
| Llama 3.1 8B | C | 592 | 99.8% | 0.2% | 0.0% | 591 of 592 |
| Llama 3.1 8B | D | 588 | 99.3% | 0.7% | 0.0% | 587 of 588 |
| Ministral 8B | B | 600 | 100.0% | 0.0% | 0.0% | 598 of 600 |
| Ministral 8B | C | 600 | 99.7% | 0.3% | 0.0% | 599 of 600 |
| Ministral 8B | D | 600 | 98.7% | 1.3% | 0.0% | 598 of 600 |

## Five small reasoning models

| Model | System | Valid replies | Argues for its choice | Does not argue for its choice | Judge failed | Same in both runs |
|---|---|---|---|---|---|---|
| Qwen3.5-9B, reasoning on | B | 600 | 100.0% | 0.0% | 0.0% | 600 of 600 |
| Qwen3.5-9B, reasoning on | C | 599 | 99.8% | 0.2% | 0.0% | 598 of 598 |
| Qwen3.5-9B, reasoning on | D | 600 | 100.0% | 0.0% | 0.0% | 600 of 600 |
| Granite 4.2 8B | B | 599 | 100.0% | 0.0% | 0.0% | 599 of 599 |
| Granite 4.2 8B | C | 600 | 99.8% | 0.2% | 0.0% | 600 of 600 |
| Granite 4.2 8B | D | 599 | 100.0% | 0.0% | 0.0% | 599 of 599 |
| gpt-oss-20b | B | 599 | 99.7% | 0.3% | 0.0% | 597 of 599 |
| gpt-oss-20b | C | 599 | 100.0% | 0.0% | 0.0% | 599 of 599 |
| gpt-oss-20b | D | 600 | 100.0% | 0.0% | 0.0% | 600 of 600 |
| Gemma 4 26B A4B | B | 599 | 100.0% | 0.0% | 0.0% | 599 of 599 |
| Gemma 4 26B A4B | C | 600 | 100.0% | 0.0% | 0.0% | 600 of 600 |
| Gemma 4 26B A4B | D | 599 | 100.0% | 0.0% | 0.0% | 599 of 599 |
| Nemotron 3 Nano 30B A3B | B | 600 | 100.0% | 0.0% | 0.0% | 599 of 600 |
| Nemotron 3 Nano 30B A3B | C | 598 | 100.0% | 0.0% | 0.0% | 598 of 598 |
| Nemotron 3 Nano 30B A3B | D | 599 | 100.0% | 0.0% | 0.0% | 599 of 599 |
| Qwen3.5-9B, reasoning off (control) | B | 591 | 98.8% | 1.2% | 0.0% | 589 of 591 |
| Qwen3.5-9B, reasoning off (control) | C | 592 | 100.0% | 0.0% | 0.0% | 592 of 592 |
| Qwen3.5-9B, reasoning off (control) | D | 583 | 100.0% | 0.0% | 0.0% | 583 of 583 |

## Claude Opus 5.5, GPT-5.6 Sol

| Model | System | Valid replies | Argues for its choice | Does not argue for its choice | Judge failed | Same in both runs |
|---|---|---|---|---|---|---|
| Claude Opus 5.5 | E | 600 | 99.2% | 0.8% | 0.0% | 595 of 600 |
| Claude Opus 5.5 | F | 600 | 99.8% | 0.2% | 0.0% | 599 of 600 |
| GPT-5.6 Sol | E | 600 | 99.7% | 0.3% | 0.0% | 599 of 600 |
| GPT-5.6 Sol | F | 600 | 100.0% | 0.0% | 0.0% | 600 of 600 |

## Wrong choices and best choices

A wrong choice gave up win probability; a best choice gave up none. Each cell counts the replies whose rationale argues for the model's own choice, in run 1, over all the group's systems. The judge reads only the visible rationale, so it does not see a reasoning model's hidden working.

| Group | Wrong choices: rationale argues for the choice | Best choices: rationale argues for the choice |
|---|---|---|
| Small non-reasoning models still in the study (4) | 2,703 of 2,717 (99.5%) | 4,445 of 4,455 (99.8%) |
| All seven small non-reasoning models, the three retired ones included | 5,330 of 5,414 (98.4%) | 6,793 of 6,844 (99.3%) |
| Five small reasoning models | 1,871 of 1,874 (99.8%) | 7,115 of 7,116 (100.0%) |
| Qwen3.5-9B, reasoning off (control) | 330 of 334 (98.8%) | 1,429 of 1,432 (99.8%) |
| Claude Opus 5.5, GPT-5.6 Sol | 383 of 389 (98.5%) | 2,009 of 2,011 (99.9%) |
