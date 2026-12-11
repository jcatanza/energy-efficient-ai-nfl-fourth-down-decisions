# Two counts in the paper, 449 plays

Written by `paper_emc2/paper_counts.py` (study log entries 91 and 93) from two committed files, with no model calls; the method is in its docstring. It backs two statements of the paper. The Abstract counts 30 of the 40 comparisons with Condition A as better and two as worse. The Results say that only Claude Opus 5.5 gives up less than Gemma 4 26B A4B in Condition C, at 26 to 31 times the cost.

```text
1. Conditions B to E against Condition A, ten small models, Holm over 40 at 0.05 (Figure 2, every play the same)
  condition  better  worse  no clear change
  B               6      0                4
  C               9      0                1
  D               7      1                2
  E               8      1                1
  all            30      2                8
  worse: Gemma 3 4B in Condition D, +0.614 points per play (adjusted p 0.0008)
  worse: Gemma 3 4B in Condition E, +0.619 points per play (adjusted p 0.0008)

2. Gemma 4 26B A4B in Condition C against the other 53 configurations of Figure 3
  Gemma 4 26B A4B in Condition C: 0.192 points per play; per 1,000 calls 0.264 USD and 46.7 to 51.4 Wh
  gives up less: Claude Opus 5.5 in Condition A, 0.158 points; 6.984 USD (26.45 times), 973.6 to 1942.5 Wh
  gives up less: Claude Opus 5.5 in Condition B, 0.161 points; 8.083 USD (30.62 times), 1118.0 to 2230.7 Wh
  gives up no more and costs no more: none
  gives up no more and uses no more energy (low estimate at or below 51.4 Wh): none
```
