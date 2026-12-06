# Conditions C and E against Condition B, 449 plays

Written by `paper_emc2/c_and_e_against_b.py` (study log entry 82) from the saved replies, with no model calls; the method is in its docstring. It backs the Results paragraph that compares Conditions C and E with Condition B, where the paper uses Holm over the 20 tests.

```text

loss in B minus loss in C (positive: C gives up less); plays, mean B, mean C
  Gemma 3 4B                         +0.295 (+0.190 to +0.393)  Holm 20: 0.0004 *  Holm 10: 0.0002 *  449 1.154 0.860
  Qwen 2.5 7B                        +0.550 (+0.397 to +0.693)  Holm 20: 0.0004 *  Holm 10: 0.0002 *  449 1.273 0.723
  Llama 3.1 8B                       +0.221 (+0.131 to +0.311)  Holm 20: 0.0004 *  Holm 10: 0.0002 *  449 1.153 0.931
  Ministral 8B                       +0.479 (+0.353 to +0.594)  Holm 20: 0.0004 *  Holm 10: 0.0002 *  449 0.801 0.323
  Qwen3.5-9B, reasoning on           +0.399 (+0.275 to +0.528)  Holm 20: 0.0004 *  Holm 10: 0.0002 *  449 0.719 0.321
  Granite 4.2 8B                     +0.569 (+0.430 to +0.699)  Holm 20: 0.0004 *  Holm 10: 0.0002 *  449 0.894 0.326
  gpt-oss-20b                        +0.620 (+0.476 to +0.766)  Holm 20: 0.0004 *  Holm 10: 0.0002 *  449 0.955 0.335
  Gemma 4 26B A4B                    +0.060 (-0.027 to +0.148)  Holm 20: 0.3495    Holm 10: 0.1747    449 0.251 0.192
  Nemotron 3 Nano 30B A3B            +0.823 (+0.669 to +0.983)  Holm 20: 0.0004 *  Holm 10: 0.0002 *  449 1.142 0.320
  Qwen3.5-9B, reasoning off (control) +0.456 (+0.324 to +0.573)  Holm 20: 0.0004 *  Holm 10: 0.0002 *  449 0.868 0.412

loss in B minus loss in E (positive: E gives up less); plays, mean B, mean E
  Gemma 3 4B                         -0.908 (-1.201 to -0.621)  Holm 20: 0.0004 *  Holm 10: 0.0002 *  449 1.154 2.062
  Qwen 2.5 7B                        +0.781 (+0.545 to +1.009)  Holm 20: 0.0004 *  Holm 10: 0.0002 *  449 1.273 0.492
  Llama 3.1 8B                       +0.250 (+0.081 to +0.414)  Holm 20: 0.0215 *  Holm 10: 0.0172 *  449 1.153 0.902
  Ministral 8B                       -0.292 (-0.517 to -0.071)  Holm 20: 0.0344 *  Holm 10: 0.0258 *  449 0.801 1.093
  Qwen3.5-9B, reasoning on           +0.455 (+0.315 to +0.602)  Holm 20: 0.0004 *  Holm 10: 0.0002 *  449 0.719 0.264
  Granite 4.2 8B                     +0.626 (+0.474 to +0.768)  Holm 20: 0.0004 *  Holm 10: 0.0002 *  449 0.894 0.269
  gpt-oss-20b                        +0.654 (+0.485 to +0.826)  Holm 20: 0.0004 *  Holm 10: 0.0002 *  449 0.955 0.302
  Gemma 4 26B A4B                    -0.013 (-0.111 to +0.097)  Holm 20: 0.7637    Holm 10: 0.7637    449 0.251 0.265
  Nemotron 3 Nano 30B A3B            +0.841 (+0.655 to +1.026)  Holm 20: 0.0004 *  Holm 10: 0.0002 *  449 1.142 0.301
  Qwen3.5-9B, reasoning off (control) +0.234 (+0.062 to +0.397)  Holm 20: 0.0344 *  Holm 10: 0.0258 *  449 0.868 0.634
```
