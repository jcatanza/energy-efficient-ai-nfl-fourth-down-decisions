# Reason first: does asking for the reason before the action change the decisions?

The reason-first trial repeats every call of the main trial with one change: the reply form asks for the rationale before the recommended action. Each row pairs the two replies of the same model, play, condition and seed, when both are valid. "Given up" is the mean win probability given up, in percentage points. The difference is reason-first minus action-first, so a negative difference means better decisions with the reason first. The 95% range treats pairs as independent; pairs share plays, so it is somewhat too narrow.

2998 of 2998 valid reason-first replies put the rationale first in their raw text.

"Seed to seed" is the baseline: among replies of the main trial with the same model, play and condition, the share of seed pairs that chose different actions. The trial samples at temperature 0.7, so the action changes this often with the prompt unchanged. The baseline compares different seeds, while each pair above shares one seed; if the hosts honor seeds, the baseline overstates the change sampling alone causes in a pair.

| Model | Pairs | Different action | Seed to seed | Given up, action first | Given up, reason first | Difference | 95% range |
|---|---|---|---|---|---|---|---|
| Llama 3.2 1B | 248 | 109 (44%) | 62% | 2.57 | 2.13 | -0.44 | -1.06 to +0.19 |
| Llama 3.2 3B | 450 | 75 (17%) | 19% | 2.26 | 2.15 | -0.11 | -0.34 to +0.12 |
| Gemma 3 4B | 450 | 95 (21%) | 3% | 1.40 | 2.23 | +0.82 | +0.52 to +1.12 |
| Qwen 2.5 7B | 450 | 123 (27%) | 4% | 1.50 | 2.17 | +0.67 | +0.38 to +0.97 |
| Command R7B | 450 | 51 (11%) | 5% | 2.04 | 1.92 | -0.12 | -0.30 to +0.06 |
| Llama 3.1 8B | 443 | 66 (15%) | 8% | 1.60 | 2.04 | +0.44 | +0.22 to +0.66 |
| Ministral 8B | 448 | 81 (18%) | 7% | 1.05 | 1.20 | +0.15 | -0.05 to +0.34 |
| All seven | 2939 | 600 (20%) | 13% | 1.72 | 1.97 | +0.24 | +0.14 to +0.35 |
