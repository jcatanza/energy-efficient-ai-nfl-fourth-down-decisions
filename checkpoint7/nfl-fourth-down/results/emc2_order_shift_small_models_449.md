# The large models' order test, repeated on the small models, 449 plays

Written by `paper_emc2/order_shift_small_models.py` (study log entry 82) from the saved replies, with no model calls; the method is in its docstring. It backs the Methodology's sentence that the order of the listed actions can influence a small model.

```text
{'none': {'usual': 35964, 'reversed': 18186, 'rotation 2': 16650, 'rotation 3': 16650}, 'components': {'usual': 35964, 'reversed': 18186, 'rotation 2': 16650, 'rotation 3': 16650}}
A Claude Opus 5.5                        plays 449  shift -0.010 (-0.034 to +0.009)  all replies -0.010  new choice 4 (1%)
A GPT-5.6 Sol                            plays 449  shift +0.015 (-0.033 to +0.075)  all replies +0.015  new choice 5 (1%)
A Gemma 3 4B                             plays 449  shift +0.117 (-0.043 to +0.289)  all replies +0.162  new choice 60 (13%)
A Qwen 2.5 7B                            plays 449  shift +3.194 (+2.723 to +3.686)  all replies +3.065  new choice 324 (72%)
A Llama 3.1 8B                           plays 449  shift +0.634 (+0.183 to +1.093)  all replies +1.119  new choice 294 (65%)
A Ministral 8B                           plays 449  shift -0.013 (-0.199 to +0.182)  all replies +0.043  new choice 80 (18%)
A Qwen3.5-9B, reasoning on               plays 445  shift +0.032 (-0.244 to +0.316)  all replies +0.043  new choice 72 (16%)
A Granite 4.2 8B                         plays 449  shift -0.525 (-0.784 to -0.263)  all replies -0.596  new choice 91 (20%)
A gpt-oss-20b                            plays 449  shift +0.418 (+0.118 to +0.723)  all replies +0.405  new choice 78 (17%)
A Gemma 4 26B A4B                        plays 449  shift -0.106 (-0.230 to -0.009)  all replies -0.083  new choice 22 (5%)
A Nemotron 3 Nano 30B A3B                plays 449  shift -0.134 (-0.327 to +0.074)  all replies -0.135  new choice 44 (10%)
A Qwen3.5-9B, reasoning off (control)    plays 449  shift -0.885 (-1.196 to -0.584)  all replies -0.772  new choice 44 (10%)
B Claude Opus 5.5                        plays 449  shift +0.026 (-0.020 to +0.073)  all replies +0.026  new choice 6 (1%)
B GPT-5.6 Sol                            plays 449  shift -0.021 (-0.067 to +0.023)  all replies -0.021  new choice 6 (1%)
B Gemma 3 4B                             plays 449  shift -0.204 (-0.428 to +0.025)  all replies -0.199  new choice 99 (22%)
B Qwen 2.5 7B                            plays 449  shift +0.575 (+0.319 to +0.834)  all replies +0.839  new choice 60 (13%)
B Llama 3.1 8B                           plays 449  shift +0.808 (+0.481 to +1.144)  all replies +0.670  new choice 193 (43%)
B Ministral 8B                           plays 449  shift +0.368 (+0.189 to +0.562)  all replies +0.342  new choice 90 (20%)
B Qwen3.5-9B, reasoning on               plays 449  shift +0.091 (-0.064 to +0.244)  all replies +0.104  new choice 32 (7%)
B Granite 4.2 8B                         plays 449  shift -0.142 (-0.313 to +0.044)  all replies -0.085  new choice 37 (8%)
B gpt-oss-20b                            plays 449  shift +0.102 (-0.041 to +0.246)  all replies +0.099  new choice 25 (6%)
B Gemma 4 26B A4B                        plays 449  shift -0.005 (-0.087 to +0.063)  all replies -0.013  new choice 13 (3%)
B Nemotron 3 Nano 30B A3B                plays 449  shift -0.076 (-0.225 to +0.070)  all replies -0.018  new choice 25 (6%)
B Qwen3.5-9B, reasoning off (control)    plays 449  shift +0.376 (+0.226 to +0.531)  all replies +0.342  new choice 17 (4%)
```
