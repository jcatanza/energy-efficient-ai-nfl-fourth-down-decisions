# How H1 depends on its limit of 0.25 points, 449 plays

Written by `paper_emc2/h1_limit_check.py` (study log entry 82) from the saved replies, with no model calls; the method is in its docstring. It backs the sentence that the result is the same for any limit from 0.20 to 0.73 points: Gemma 4 26B A4B passes from 0.20, and the next model from 0.74.

```text
smallest limit at which a model passes against both large models:
  google/gemma-4-26b-a4b-it                0.20   differences claude-opus-5.5 +0.09, gpt-5.6-sol -0.05
  qwen/qwen3.5-9b                          0.74   differences claude-opus-5.5 +0.56, gpt-5.6-sol +0.42
  mistralai/ministral-8b-2512              0.87   differences claude-opus-5.5 +0.64, gpt-5.6-sol +0.50
  qwen/qwen3.5-9b#reasoning-off            0.95   differences claude-opus-5.5 +0.71, gpt-5.6-sol +0.57
  ibm-granite/granite-4.2-8b               0.96   differences claude-opus-5.5 +0.73, gpt-5.6-sol +0.59
  openai/gpt-oss-20b                       1.00   differences claude-opus-5.5 +0.79, gpt-5.6-sol +0.65
  nvidia/nemotron-3-nano-30b-a3b           1.18   differences claude-opus-5.5 +0.98, gpt-5.6-sol +0.84
  meta-llama/llama-3.1-8b-instruct         1.19   differences claude-opus-5.5 +0.99, gpt-5.6-sol +0.85
  google/gemma-3-4b-it                     1.20   differences claude-opus-5.5 +0.99, gpt-5.6-sol +0.85
  qwen/qwen-2.5-7b-instruct                1.28   differences claude-opus-5.5 +1.11, gpt-5.6-sol +0.97
```
