# Reasons repeated on different plays: the between plays, and all 300 plays

A reply counts when its reason also appears on at least one other play of the same table, over the model's valid replies in every condition, in the usual order of the actions. Every condition includes system G and the two heuristics trials, but G without its two risk labels counts only in the last table. "Numbers masked" replaces every number first, so a template reused with new numbers also counts. In the table of all 300 plays, a reason given on a test play and again on a between play counts as repeated. The retired models (Command R7B, Llama 3.2 1B and Llama 3.2 3B) are left out.

## The 100 between plays

| Model | Valid replies | Exact repeats | Repeats with numbers masked |
|---|---|---|---|
| claude-opus-5.5 | 600 | 0 (0.0%) | 0 (0.0%) |
| gemma-3-4b-it | 1800 | 21 (1.2%) | 65 (3.6%) |
| gemma-4-26b-a4b-it | 1800 | 11 (0.6%) | 66 (3.7%) |
| granite-4.2-8b | 1800 | 0 (0.0%) | 0 (0.0%) |
| llama-3.1-8b-instruct | 1780 | 0 (0.0%) | 0 (0.0%) |
| ministral-8b-2512 | 1799 | 0 (0.0%) | 2 (0.1%) |
| nemotron-3-nano-30b-a3b | 1800 | 0 (0.0%) | 0 (0.0%) |
| gpt-5.6-sol | 600 | 0 (0.0%) | 9 (1.5%) |
| gpt-oss-20b | 1795 | 0 (0.0%) | 0 (0.0%) |
| qwen-2.5-7b-instruct | 1800 | 179 (9.9%) | 224 (12.4%) |
| qwen3.5-9b | 1735 | 0 (0.0%) | 0 (0.0%) |
| qwen3.5-9b#reasoning-off | 1776 | 42 (2.4%) | 85 (4.8%) |

## All 300 plays: the 200 test plays and the 100 between plays

| Model | Valid replies | Exact repeats | Repeats with numbers masked |
|---|---|---|---|
| claude-opus-5.5 | 1800 | 0 (0.0%) | 0 (0.0%) |
| gemma-3-4b-it | 5400 | 163 (3.0%) | 398 (7.4%) |
| gemma-4-26b-a4b-it | 5388 | 68 (1.3%) | 331 (6.1%) |
| granite-4.2-8b | 5397 | 0 (0.0%) | 0 (0.0%) |
| llama-3.1-8b-instruct | 5350 | 4 (0.1%) | 19 (0.4%) |
| ministral-8b-2512 | 5399 | 2 (0.0%) | 16 (0.3%) |
| nemotron-3-nano-30b-a3b | 5395 | 9 (0.2%) | 9 (0.2%) |
| gpt-5.6-sol | 1800 | 4 (0.2%) | 61 (3.4%) |
| gpt-oss-20b | 5358 | 0 (0.0%) | 0 (0.0%) |
| qwen-2.5-7b-instruct | 5399 | 844 (15.6%) | 1113 (20.6%) |
| qwen3.5-9b | 5312 | 0 (0.0%) | 0 (0.0%) |
| qwen3.5-9b#reasoning-off | 5334 | 126 (2.4%) | 309 (5.8%) |

## All 300 plays, each system on its own

Each cell counts one system's valid replies alone: the exact repeats, then the repeats with numbers masked, of that system's valid replies. A reason given in two systems on different plays counts in the tables above but not here. B+H is "B plus the heuristics" and C+H is "C plus the heuristics". "G without labels", system G without its two risk labels, counts in this table only, so the two tables above keep the main study's figures.

| Model | B | C | D | G | G without labels | B+H | C+H | E | F |
|---|---|---|---|---|---|---|---|---|---|
| claude-opus-5.5 | - | - | - | - | - | - | - | 0 / 0 of 900 | 0 / 0 of 900 |
| gemma-3-4b-it | 14 / 45 of 900 | 6 / 45 of 900 | 26 / 38 of 900 | 42 / 74 of 900 | 31 / 39 of 900 | 69 / 122 of 900 | 6 / 74 of 900 | - | - |
| gemma-4-26b-a4b-it | 2 / 2 of 899 | 0 / 0 of 900 | 0 / 4 of 899 | 0 / 0 of 899 | 0 / 2 of 900 | 44 / 227 of 895 | 14 / 68 of 896 | - | - |
| granite-4.2-8b | 0 / 0 of 899 | 0 / 0 of 900 | 0 / 0 of 899 | 0 / 0 of 899 | 0 / 0 of 900 | 0 / 0 of 900 | 0 / 0 of 900 | - | - |
| llama-3.1-8b-instruct | 0 / 0 of 887 | 0 / 0 of 888 | 0 / 0 of 884 | 0 / 0 of 893 | 2 / 2 of 892 | 4 / 11 of 898 | 0 / 8 of 900 | - | - |
| ministral-8b-2512 | 0 / 2 of 900 | 0 / 0 of 899 | 0 / 4 of 900 | 0 / 0 of 900 | 0 / 7 of 900 | 2 / 6 of 900 | 0 / 4 of 900 | - | - |
| nemotron-3-nano-30b-a3b | 0 / 0 of 900 | 0 / 0 of 898 | 0 / 0 of 899 | 0 / 0 of 898 | 0 / 0 of 900 | 5 / 5 of 900 | 0 / 0 of 900 | - | - |
| gpt-5.6-sol | - | - | - | - | - | - | - | 4 / 21 of 900 | 0 / 40 of 900 |
| gpt-oss-20b | 0 / 0 of 897 | 0 / 0 of 897 | 0 / 0 of 900 | 0 / 0 of 871 | 0 / 2 of 898 | 0 / 0 of 897 | 0 / 0 of 896 | - | - |
| qwen-2.5-7b-instruct | 93 / 132 of 900 | 168 / 208 of 900 | 139 / 147 of 900 | 276 / 300 of 899 | 152 / 212 of 900 | 87 / 156 of 900 | 81 / 170 of 900 | - | - |
| qwen3.5-9b | 0 / 0 of 858 | 0 / 0 of 890 | 0 / 0 of 896 | 0 / 0 of 891 | 0 / 0 of 881 | 0 / 0 of 885 | 0 / 0 of 892 | - | - |
| qwen3.5-9b#reasoning-off | 15 / 37 of 886 | 0 / 16 of 887 | 0 / 24 of 873 | 8 / 34 of 895 | 4 / 79 of 896 | 74 / 127 of 898 | 29 / 69 of 895 | - | - |
