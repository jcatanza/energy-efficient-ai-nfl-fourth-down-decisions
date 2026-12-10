# Condition E against Condition D, 449 plays

Written by `paper_emc2/e_against_d.py` (study log entry 90) from the saved replies, with no model calls; the method is in its docstring. It backs the Results sentence that compares Condition E with Condition D, a comparison added after the main analysis, with Holm over its own family of ten tests.

```text
loss in D minus loss in E (positive: E gives up less); reasoning; plays, mean D, mean E
  Gemma 3 4B                           -0.006 (-0.100 to +0.084)  Holm 10: 1.0000    no   449 2.057 2.062
  Qwen 2.5 7B                          +0.342 (+0.206 to +0.467)  Holm 10: 0.0002 *  no   449 0.834 0.492
  Llama 3.1 8B                         +0.929 (+0.747 to +1.109)  Holm 10: 0.0002 *  no   449 1.831 0.902
  Ministral 8B                         +0.695 (+0.553 to +0.830)  Holm 10: 0.0002 *  no   449 1.787 1.093
  Qwen3.5-9B, reasoning on             +0.014 (-0.013 to +0.032)  Holm 10: 0.9101    yes  449 0.279 0.264
  Granite 4.2 8B                       +0.019 (-0.016 to +0.042)  Holm 10: 0.9101    yes  449 0.288 0.269
  gpt-oss-20b                          -0.023 (-0.048 to +0.004)  Holm 10: 0.4577    yes  449 0.279 0.302
  Gemma 4 26B A4B                      -0.000 (-0.000 to +0.000)  Holm 10: 1.0000    yes  449 0.265 0.265
  Nemotron 3 Nano 30B A3B              -0.028 (-0.058 to +0.003)  Holm 10: 0.4577    yes  449 0.274 0.301
  Qwen3.5-9B, reasoning off (control)  +0.206 (+0.135 to +0.275)  Holm 10: 0.0002 *  no   449 0.840 0.634
```
